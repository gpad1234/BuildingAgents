import argparse
import operator
from typing import Annotated, Sequence, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool
from langgraph.graph import END, StateGraph

from src.common.claude import make_llm, message_text
from src.common.memory import open_memory


# 1. Tools: ordinary functions. Claude sees the name, description, and argument types.
@tool
def add(x: float, y: float) -> float:
    """Add 'x' and 'y'."""
    return x + y


@tool
def subtract(x: float, y: float) -> float:
    """Subtract 'y' from 'x'."""
    return x - y


@tool
def exponentiate(x: float, y: float) -> float:
    """Raise 'x' to the 'y'."""
    return x**y


@tool
def divide(x: float, y: float) -> float:
    """Divide 'x' by 'y'."""
    return x / y


tools = [add, subtract, exponentiate, divide]
tools_by_name = {t.name: t for t in tools}

# 2. Model: Claude, told which tools it may ask for.
llm_with_tools = make_llm("langgraph_tool").bind_tools(tools)


# 3. State: the conversation so far. operator.add means new messages are appended.
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]


# 4. Nodes and routing: each node reads the state and returns new messages.
def should_continue(state):
    return "continue" if state["messages"][-1].tool_calls else "end"


def call_model(state, config):
    return {"messages": [llm_with_tools.invoke(state["messages"], config=config)]}


def _invoke_tool(tool_call):
    try:
        result = tools_by_name[tool_call["name"]].invoke(tool_call["args"])
    except Exception as error:
        # Tell Claude what went wrong instead of crashing, so it can explain or retry.
        return ToolMessage(
            f"{type(error).__name__}: {error}",
            tool_call_id=tool_call["id"],
            status="error",
        )
    return ToolMessage(str(result), tool_call_id=tool_call["id"])


tool_executor = RunnableLambda(_invoke_tool)


def call_tools(state):
    last_message = state["messages"][-1]
    return {"messages": tool_executor.batch(last_message.tool_calls)}


# 5. Graph: agent -> action -> agent -> ... until Claude stops asking for tools.
workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("action", call_tools)
workflow.set_entry_point("agent")
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "action",
        "end": END,
    },
)
workflow.add_edge("action", "agent")

# 6. Memory: the checkpointer saves the messages after each step, filed under a thread_id.
# They go in a database file in the project folder, so they are still there next time.
memory = open_memory()
graph = workflow.compile(checkpointer=memory)


def show(idx, message):
    if isinstance(message, HumanMessage):
        print(f"{idx}. Human: {message.content}")
    elif isinstance(message, AIMessage):
        print(f"{idx}. AI: {message_text(message)}")
        for call in message.tool_calls:
            print(f"   asks for {call['name']}({call['args']}) [{call['id']}]")
    elif isinstance(message, ToolMessage):
        print(f"{idx}. Tool ({message.tool_call_id}): {message.content}")
    else:
        print(f"{idx}. Unknown Message Type: {message}")


# Ask your own questions by adding them after the command, each in its own quotes.
# Use --thread NAME to start or continue a separate conversation.
parser = argparse.ArgumentParser()
parser.add_argument("questions", nargs="*")
parser.add_argument("--thread", default="1")
args = parser.parse_args()
questions = args.questions or [
    "what's 3 plus 5 raised to the 2.743. also what's 17.24 - 918.1241",
    "now double the first answer",
]
config = {"configurable": {"thread_id": args.thread}}

saved = graph.get_state(config)
shown = len(saved.values.get("messages", []))
print(f"Conversation '{args.thread}': {shown} saved messages")

# If the last run was cut off partway, finish it first (None means "carry on").
turns = [None] if saved.next else []
turns += [{"messages": [HumanMessage(question)]} for question in questions]

for turn in turns:
    # Send only the new question; the checkpointer adds the earlier messages.
    result = graph.invoke(turn, config)
    for idx, message in enumerate(result["messages"][shown:], start=shown + 1):
        show(idx, message)
    shown = len(result["messages"])

memory.conn.close()
