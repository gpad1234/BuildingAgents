from functools import lru_cache

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

from src.common.claude import make_llm, message_text, run_tool_loop

# Define tools using concise function definitions
@tool
def multiply(x: float, y: float) -> float:
    """Multiply 'x' times 'y'."""
    return x * y

@tool
def exponentiate(x: float, y: float) -> float:
    """Raise 'x' to the 'y'."""
    return x**y

@tool
def add(x: float, y: float) -> float:
    """Add 'x' and 'y'."""
    return x + y

tools = [multiply, exponentiate, add]
tools_by_name = {item.name: item for item in tools}


@lru_cache(maxsize=1)
def get_llm():
    """Create the model on first use, so importing this file needs no API key."""
    return make_llm("calculator")


def run_calculator(query, enabled_tools=None, instructions=""):
    """Run the calculator example and return its tool trace and final response."""
    names = list(tools_by_name) if enabled_tools is None else enabled_tools
    if not names or any(name not in tools_by_name for name in names):
        raise ValueError("Select at least one valid calculator tool.")
    enabled = [tools_by_name[name] for name in names]
    messages = [HumanMessage(content=query)]
    if instructions:
        messages.insert(0, SystemMessage(content=instructions))

    new_messages = run_tool_loop(get_llm().bind_tools(enabled), messages, enabled)

    results = {m.tool_call_id: m.content for m in new_messages if isinstance(m, ToolMessage)}
    calls = [
        {"name": call["name"], "args": call["args"], "result": results[call["id"]]}
        for m in new_messages
        for call in getattr(m, "tool_calls", [])
        if call["id"] in results
    ]
    return {"answer": message_text(new_messages[-1]), "tool_calls": calls}


if __name__ == "__main__":
    result = run_calculator("What is 393 * 12.25? Also, what is 11 + 49?")
    for call in result["tool_calls"]:
        print(call["name"])
        print(call["args"])
        print(call["result"])
    print(result["answer"])
