from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_core.messages import HumanMessage, SystemMessage

from src.common.claude import make_llm, message_text, run_tool_loop

api_wrapper = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=300)
tool = WikipediaQueryRun(api_wrapper=api_wrapper)

# Initialize Claude and bind the tool
llm_with_tools = make_llm("wikipedia").bind_tools([tool])

# Without the instruction, Claude may answer from memory and skip the lookup
messages = [
    SystemMessage("Look facts up on Wikipedia before answering, and base your answer on what you find."),
    HumanMessage("What was the most impressive thing about Buzz Aldrin?"),
]

# Run the lookups Claude asks for until it has an answer
new_messages = run_tool_loop(llm_with_tools, messages, [tool])

for message in new_messages:
    for tool_call in getattr(message, "tool_calls", []):
        print(tool_call["name"], tool_call["args"])
    if message.type == "tool":
        print(message.content)
        print()

print(message_text(new_messages[-1]))
