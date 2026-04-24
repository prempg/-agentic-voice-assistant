import os
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage


# ---------------- STATE ----------------
class State(TypedDict):
    messages: Annotated[list, add_messages]


# ---------------- TOOLS ----------------
@tool
def run_command(cmd: str):
    """Takes a command line prompt and executes it on the user's machine and
    returns the output of the command.
    Example: run_command(cmd="ls") where ls is the command to list the files.
    """
    result = os.popen(cmd).read()
    return result if result else "Command executed (no output)"


# ---------------- LLM ----------------
llm = ChatOllama(model="qwen2.5:3b")
llm_with_tools = llm.bind_tools(tools=[run_command])


# ---------------- CHATBOT ----------------
def chatbot(state: State):
    system_prompt = SystemMessage(content="""
You are an AI Coding assistant. Based on user input, use the available tools 
to execute commands and write code.

RULES:
- Always save files inside the chat_gpt/ folder
- After completing the task, give a SHORT 1-2 line summary of what you did
- Do NOT read out long code or commands
- Example summary: "Maine add_numbers.py file banai aur chat_gpt/ mein save kar di."
""")

    message = llm_with_tools.invoke([system_prompt] + state["messages"])
    assert len(message.tool_calls) <= 1
    return {"messages": [message]}


# ---------------- SUMMARY NODE ----------------
def summarizer(state: State):
    """Tool calls ke baad ek short summary generate karta hai."""
    summary_prompt = SystemMessage(content="""
You are a helpful assistant. Look at the conversation and give a SHORT 1-2 sentence 
summary of what was just done. 

RULES:
- Speak naturally, like you're talking to the user
- Do NOT repeat code or commands
- Keep it under 20 words
- Example: "Maine do numbers add karne ki file bana di aur save kar di."
""")

    summary_llm = ChatOllama(model="llama3.2:1b", temperature=0)
    message = summary_llm.invoke([summary_prompt] + state["messages"])
    return {"messages": [message]}


# ---------------- ROUTING ----------------
def should_summarize(state: State):
    """Agar last message tool result hai toh summarize karo."""
    messages = state["messages"]
    last = messages[-1]
    if hasattr(last, "type") and last.type == "tool":
        return "summarizer"
    return END


# ---------------- GRAPH ----------------
graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tools", ToolNode(tools=[run_command]))
graph_builder.add_node("summarizer", summarizer)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", tools_condition)
graph_builder.add_edge("tools", "chatbot")
graph_builder.add_conditional_edges("chatbot", should_summarize)

graph = graph_builder.compile()


# ---------------- MEMORY SUPPORT ----------------
def create_chat_graph(checkpointer):
    g = StateGraph(State)

    g.add_node("chatbot", chatbot)
    g.add_node("tools", ToolNode(tools=[run_command]))
    g.add_node("summarizer", summarizer)

    g.add_edge(START, "chatbot")
    g.add_conditional_edges("chatbot", tools_condition)
    g.add_edge("tools", "chatbot")
    g.add_conditional_edges("chatbot", should_summarize)

    return g.compile(checkpointer=checkpointer)