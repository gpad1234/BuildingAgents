from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, MessagesState, START

from src.common.claude import make_llm, message_text

llm = make_llm("short_term_memory")


def call_model(state: MessagesState):
    response = llm.invoke(state["messages"])
    return {"messages": response}


def show(message):
    print(f"{message.type}: {message_text(message)}")


builder = StateGraph(MessagesState)
builder.add_node("call_model", call_model)
builder.add_edge(START, "call_model")
graph = builder.compile()

# Fails to maintain state across the conversation
input_message = {"type": "user", "content": "hi! I'm bob"}
for chunk in graph.stream({"messages": [input_message]}, stream_mode="values"):
    show(chunk["messages"][-1])

input_message = {"type": "user", "content": "what's my name?"}
for chunk in graph.stream({"messages": [input_message]}, stream_mode="values"):
    show(chunk["messages"][-1])

from langgraph.checkpoint.memory import MemorySaver

# Memory is now persisted across the graph
memory = MemorySaver()
graph = builder.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "1"}}
input_message = {"type": "user", "content": "hi! I'm bob"}
for chunk in graph.stream({"messages": [input_message]}, config, stream_mode="values"):
    show(chunk["messages"][-1])

# Same thread_id, so Claude can see the earlier message
input_message = {"type": "user", "content": "what's my name?"}
for chunk in graph.stream({"messages": [input_message]}, config, stream_mode="values"):
    show(chunk["messages"][-1])
