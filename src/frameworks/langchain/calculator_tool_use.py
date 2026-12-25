from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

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


def run_calculator(query, enabled_tools=None, instructions=""):
    """Run the calculator example and return its tool trace and final response."""
    names = list(tools_by_name) if enabled_tools is None else enabled_tools
    if not names or any(name not in tools_by_name for name in names):
        raise ValueError("Select at least one valid calculator tool.")
    llm = ChatOpenAI(model_name="gpt-4o", temperature=0)
    llm_with_tools = llm.bind_tools([tools_by_name[name] for name in names])
    messages = [HumanMessage(content=query)]
    if instructions:
        messages.insert(0, SystemMessage(content=instructions))

    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)
    calls = []
    for tool_call in ai_msg.tool_calls:
        name = tool_call["name"].lower()
        if name not in names:
            raise ValueError(f"Model requested an unavailable tool: {name}")
        tool_msg = tools_by_name[name].invoke(tool_call)
        calls.append({"name": name, "args": tool_call["args"], "result": str(tool_msg.content)})
        messages.append(tool_msg)

    final_response = llm_with_tools.invoke(messages)
    return {"answer": final_response.content, "tool_calls": calls}


if __name__ == "__main__":
    result = run_calculator("What is 393 * 12.25? Also, what is 11 + 49?")
    for call in result["tool_calls"]:
        print(call["name"])
        print(call["args"])
        print(call["result"])
    print(result["answer"])