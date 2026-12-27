"""
Customer support agent that asks a person before it issues a refund.

The tools come from customer_support_agent.py. The difference is the graph: it pauses
when Claude asks for a refund, and carries on only after someone answers. The pause is
saved, so you can close the program and decide later.
"""
import argparse
import json
import operator
from typing import Annotated, Sequence, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.graph import END, StateGraph
from langgraph.types import Command, interrupt

from src.common.claude import message_text
from src.common.memory import open_memory
from src.frameworks.langgraph_agents.ecommerce_customer_support.customer_support_agent import TOOLS, llm

tools_by_name = {t.name: t for t in TOOLS}

# Tools that must not run until a person says yes.
NEEDS_APPROVAL = {"issue_refund"}

SYSTEM_PROMPT = (
    "You are a helpful e-commerce support agent.\n"
    "First call the one business tool that fits the request, and wait for its result.\n"
    "Then call send_customer_message to tell the customer what actually happened, and stop.\n"
    "Refunds are reviewed by a person. If one is declined, do not request it again and do "
    "not say it was issued. Tell the customer politely, including the reason if there is one.\n\n"
    "ORDER: "
)


class AgentState(TypedDict):
    order: dict
    messages: Annotated[Sequence[BaseMessage], operator.add]


def call_model(state):
    prompt = SystemMessage(SYSTEM_PROMPT + json.dumps(state["order"], ensure_ascii=False))
    return {"messages": [llm.invoke([prompt, *state["messages"]])]}


def should_continue(state):
    return "continue" if state["messages"][-1].tool_calls else "end"


def run_tool(call):
    try:
        return str(tools_by_name[call["name"]].invoke(call["args"])), "success"
    except Exception as error:
        return f"{type(error).__name__}: {error}", "error"


def call_tools(state):
    calls = state["messages"][-1].tool_calls

    # Ask about every refund before running anything. After a pause, LangGraph starts this
    # function again from the top, so anything done before the pause would happen twice.
    declined = {}
    for call in calls:
        if call["name"] in NEEDS_APPROVAL:
            decision = interrupt({"tool": call["name"], "args": call["args"], "order": state["order"]})
            if decision.get("approved") is not True:
                declined[call["id"]] = decision.get("reason") or "no reason given"

    results = []
    for call in calls:
        if call["id"] in declined:
            output, status = f"Declined by a person. Reason: {declined[call['id']]}", "error"
        elif declined:
            # Claude may have asked for a "your refund is on its way" message alongside it.
            output, status = "Not run, because the refund requested with it was declined.", "error"
        else:
            output, status = run_tool(call)
            if call["name"] in NEEDS_APPROVAL:
                output = f"Approved by a person. Result: {output}"  # so Claude can say so
        results.append(ToolMessage(output, tool_call_id=call["id"], status=status))
    return {"messages": results}


def build_graph(memory):
    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("action", call_tools)
    workflow.set_entry_point("agent")
    workflow.add_conditional_edges("agent", should_continue, {"continue": "action", "end": END})
    workflow.add_edge("action", "agent")
    return workflow.compile(checkpointer=memory)


def pending_approvals(graph, config):
    return [i.value for task in graph.get_state(config).tasks for i in task.interrupts]


def ask_person(request):
    """Return the person's decision, or None to leave it waiting."""
    print("\n--- Approval needed ---")
    print(f"Refund: {request['args']}")
    print(f"Order:  {request['order']}")
    answer = input("Approve? Type yes, no, or later: ").strip().lower()
    if answer in ("yes", "y"):
        return {"approved": True}
    if answer in ("no", "n"):
        return {"approved": False, "reason": input("Reason (optional): ").strip()}
    return None


def run(graph, config, turn):
    """Run until the agent finishes. Returns False if a refund is still waiting."""
    if turn is not None:
        graph.invoke(turn, config)
    while graph.get_state(config).next:
        pending = pending_approvals(graph, config)
        if not pending:  # the last run was cut off partway, so carry on
            graph.invoke(None, config)
            continue
        decision = ask_person(pending[0])
        if decision is None:
            return False
        graph.invoke(Command(resume=decision), config)
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("message", nargs="?", help="what the customer says, in quotes")
    parser.add_argument("--thread", default="ticket-1", help="name of the conversation")
    args = parser.parse_args()

    memory = open_memory()
    graph = build_graph(memory)
    config = {"configurable": {"thread_id": args.thread}}
    saved = graph.get_state(config)
    shown = len(saved.values.get("messages", []))
    print(f"Conversation '{args.thread}': {shown} saved messages")

    finished = run(graph, config, None)
    unsent = args.message and not finished
    message = args.message or (None if saved.next else "My mug arrived broken. Refund?")
    if finished and message:
        order = {"order_id": "A12345", "status": "Delivered", "total": 19.99}
        finished = run(graph, config, {"order": order, "messages": [HumanMessage(message)]})

    print()
    for m in graph.get_state(config).values["messages"][shown:]:
        print(f"{m.type}: {message_text(m)}")
        for call in getattr(m, "tool_calls", []):
            print(f"   asks for {call['name']}({call['args']})")
    if not finished:
        print(f"\nThe refund is still waiting. To decide, run this again with --thread {args.thread}")
    if unsent:
        print("Your new message was not sent. Send it again after deciding.")
    memory.conn.close()


if __name__ == "__main__":
    main()
