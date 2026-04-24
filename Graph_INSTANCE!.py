import os
import re
import subprocess
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import SystemMessage
from langchain_ollama import ChatOllama


# ---------------- STATE ----------------
class State(TypedDict):
    messages: Annotated[list, add_messages]


# ---------------- SAFE TOOLS ----------------
def run_command(cmd: str):
    try:
        return subprocess.check_output(cmd, shell=True, text=True)
    except Exception as e:
        return str(e)


def write_file(path: str, content: str):
    os.makedirs("chat_gpt", exist_ok=True)
    full_path = os.path.join("chat_gpt", path)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"✅ Saved at {full_path}"


# ---------------- LLM ----------------
llm = ChatOllama(model="qwen2.5:3b", temperature=0)


# ---------------- CHATBOT ----------------
def chatbot(state: State):

    system_prompt = SystemMessage(content="""You are a coding assistant. You MUST follow the output format EXACTLY. No exceptions.

RULES:
- No explanations
- No JSON
- No extra text
- Only use the formats below

FORMAT FOR CODE:
FILE: filename.py
CODE:
```python
<code only>
```

FORMAT FOR COMMAND:
COMMAND: <shell command>

---
EXAMPLE 1:
User: write a function to add two numbers
Your response:
FILE: add_numbers.py
CODE:
```python
def add(a, b):
    return a + b
```

EXAMPLE 2:
User: run the file add_numbers.py
Your response:
COMMAND: python add_numbers.py

---
DO NOT write anything else. No "Here is...", no "You can save...", no JSON blocks.""")

    response = llm.invoke([system_prompt] + state["messages"])
    text = response.content

    print("\nAI OUTPUT:\n", text)

    # ---------------- EXTRACT FILE (strict format) ----------------
    file_match = re.search(r"FILE:\s*(.+)", text)
    code_match = re.search(r"CODE:\s*```python\s*(.*?)```", text, re.DOTALL)

    if file_match and code_match:
        file_name = file_match.group(1).strip()
        code = code_match.group(1).strip()
        result = write_file(file_name, code)
        return {
            "messages": [
                response,
                {"role": "assistant", "content": result}
            ]
        }

    # ---------------- FALLBACK: raw ```python block ----------------
    raw_code_match = re.search(r"```python\s*(.*?)```", text, re.DOTALL)

    if raw_code_match:
        code = raw_code_match.group(1).strip()

        # filename dhundho response mein, warna default rakho
        name_match = re.search(r"`?(\w+\.py)`?", text)
        file_name = name_match.group(1).strip() if name_match else "output.py"

        result = write_file(file_name, code)
        return {
            "messages": [
                response,
                {"role": "assistant", "content": result}
            ]
        }

    # ---------------- COMMAND ----------------
    cmd_match = re.search(r"COMMAND:\s*(.*)", text)

    if cmd_match:
        cmd = cmd_match.group(1).strip()
        result = run_command(cmd)
        return {
            "messages": [
                response,
                {"role": "assistant", "content": str(result)}
            ]
        }

    return {"messages": [response]}


# ---------------- GRAPH ----------------
graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

graph = graph_builder.compile()


# ---------------- MEMORY SUPPORT ----------------
def create_chat_graph(checkpointer):
    g = StateGraph(State)
    g.add_node("chatbot", chatbot)
    g.add_edge(START, "chatbot")
    g.add_edge("chatbot", END)
    return g.compile(checkpointer=checkpointer)