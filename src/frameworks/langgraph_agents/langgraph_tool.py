import operator
from typing import Annotated, Sequence, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool
from langgraph.graph import END, StateGraph

from src.common.claude import make_llm, message_text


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


tools = [add, subtract, exponentiate]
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
    result = tools_by_name[tool_call["name"]].invoke(tool_call["args"])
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
graph = workflow.compile()

result = graph.invoke(
    {
        "messages": [
            HumanMessage(
                "what's 3 plus 5 raised to the 2.743. also what's 17.24 - 918.1241"
            )
        ]
    }
)

print("Conversation Messages:")
for idx, message in enumerate(result["messages"], start=1):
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
