import os
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_community.chat_models import ChatOllama
from langchain_ollama import ChatOllama
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import StateGraph, START,END
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage


# llm = ChatOllama(model="llama3.2:1b")
# llm = ChatOllama(model="phi3")

class State(TypedDict):
    # Annotated allows attaching metadata (add_messages) to the list type
    messages: Annotated[list, add_messages]

@tool
def run_command(cmd: str):
    """Takes a command line prompt and executes it on the user's machine and
    returns the output of the command.
    you can even execute commands and help user with the output of the command
    Example: run_command(cmd="ls") where ls is the command to list the files.
    """
    result = os.system(command=cmd)
    return result


llm = ChatOllama(model="llama3.2:1b")
llm_with_tool =llm.bind_tools(tools=[run_command])

def chatbot(state: State):
    system_prompt = SystemMessage(content="""
    You are an AI Coding assistant who takes an input form user and based on
    tools you choose the correct tool and execute the commands.
            
    Always make sure to keep your generated codes and files in chat_gpt/ folder
""")
    message = llm_with_tool([system_prompt] + state["messages"]) #✅
    assert len(message.tool_calls)<=1
    return {"messages":[message]}

tool_node = ToolNode(tools=[run_command])
graph_builder = StateGraph(State)

graph_builder.add_node("chatbot",chatbot)
graph_builder.add_node("tools",tool_node)

graph_builder.add_edge(START,"chatbot")
graph_builder.add_conditional_edges(
    "chatbot",
    tools_condition,
)
graph_builder.add_edge("tools","chatbot")
graph_builder.add_edge("chatbot",END)

# without any memory
graph = graph_builder.compile() #✅

# creates a new graph with given checkpointer
def create_chat_graph(checkpointer):
    return graph_builder.compile(checkpointer=checkpointer)