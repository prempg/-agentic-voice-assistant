# 🤖 Agentic Voice Assistant — LLM + Voice + File System + Memory

![AI Voice Assistant Banner](assets/banner.png)

## 🧠 What is this?
A fully local, voice-enabled AI Agent that you can talk to using your microphone. It listens to your voice, understands your intent, responds back on your speaker, and can even create files and execute terminal commands on your machine — all powered by a local LLM with persistent memory across conversations.

**💬 You say:** "Create a Python file that prints hello world"
**🤖 Agent:** Creates the file in your current directory + speaks the response aloud

## ✨ Features
* 🎙️ **Voice Input** — Speak to the agent using your microphone
* 🔊 **Voice Output** — Agent responds on your speaker (Indian English voice)
* 🗂️ **File System Access** — Agent can create files in your working directory
* 💻 **Terminal Command Execution** — Agent can run shell commands safely
* 🧠 **Persistent Memory** — Remembers past conversations using MongoDB
* 🔒 **100% Local** — No OpenAI API needed; runs on your own machine via Ollama
* 🐳 **Dockerized** — Easy to deploy anywhere using Docker Compose

## 🏗️ Architecture
```
Your Voice (Microphone)
        ↓
SpeechRecognition (Google STT)
        ↓
LangGraph StateGraph Agent
        ↓
LangChain + Ollama (qwen2.5:3b) ← Local LLM
        ↓
  ┌─────────────────────┐
  │  Tool Router (Regex) │
  │  • Create File       │
  │  • Run Command       │
  │  • Normal Chat       │
  └─────────────────────┘
        ↓
MongoDB (Conversation Memory)
        ↓
Edge-TTS → Speaker Output
```

## 🛠️ Tech Stack

| Category | Technology |
| :--- | :--- |
| **Language** | Python 3.12 |
| **LLM Framework** | LangGraph, LangChain |
| **Local LLM** | Ollama (qwen2.5:3b) |
| **Voice Input** | SpeechRecognition |
| **Voice Output** | Edge-TTS (en-IN-PrabhatNeural) |
| **Memory / DB** | MongoDB + LangGraph MongoDBSaver |
| **Containerization** | Docker + Docker Compose |
| **Async** | Asyncio |

## 🚀 Getting Started

### Prerequisites
* Python 3.12+
* Docker & Docker Compose
* Ollama installed → [ollama.ai](https://ollama.ai)

### Pull the model
```bash
ollama pull qwen2.5:3b
```

### Run with Docker Compose
```bash
git clone https://github.com/YOUR_USERNAME/agentic-voice-assistant.git
cd agentic-voice-assistant
docker-compose up --build
```

### Run Locally (without Docker)
```bash
pip install -r requirements.txt
python main.py
```

## 💬 Example Interactions

| You Say | Agent Does |
| :--- | :--- |
| "What is RAG?" | Explains RAG and speaks the answer |
| "Create a file hello.py with print hello world" | Creates `hello.py` in your CWD |
| "List all files in this folder" | Runs `ls` / `dir` and reads output |
| "Remember my name is Prem" | Stores in MongoDB memory |

## 📁 Project Structure
```text
agentic-voice-assistant/
├── main.py                  # Entry point
├── agent.py                 # LangGraph StateGraph agent
├── voice_input.py           # SpeechRecognition handler
├── voice_output.py          # Edge-TTS handler
├── tools/
│   ├── file_tool.py         # File creation logic
│   └── command_tool.py      # Terminal command execution
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🔮 Future Improvements
- [ ] Add web search tool
- [ ] Multi-language voice support
- [ ] GUI interface with Streamlit
- [ ] Support for more Ollama models

## 👨‍💻 Author
**Prem Kumar Singh**
* 📧 priyanshusingh1307@gmail.com
* 🔗 [LinkedIn](https://www.linkedin.com/in/prem-kumar-singh1)
* 🐙 [GitHub](https://github.com/prempg)

⭐ If you found this useful, please star this repo!
