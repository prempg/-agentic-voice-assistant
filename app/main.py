import asyncio
import speech_recognition as sr
from langgraph.checkpoint.mongodb import MongoDBSaver

from .graph import create_chat_graph

import edge_tts
import uuid
from playsound import playsound


# ---------------- CONFIG ----------------
MONGODB_URI = "mongodb://admin:admin@localhost:27017"
config = {"configurable": {"thread_id": "2"}}

VOICE = "en-IN-PrabhatNeural"


# ---------------- VOICE FIX ----------------
async def _speak(text: str):
    file_name = f"voice_{uuid.uuid4().hex}.mp3"

    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(file_name)

    playsound(file_name)   # 🔥 FIXED (no popup)


def speak(text: str):
    asyncio.run(_speak(text))


# ---------------- FILTER (IMPORTANT) ----------------
def should_speak(text: str) -> bool:
    if not text:
        return False

    if "Saved at" in text:
        return False

    if "FILE saved" in text:
        return False

    if "COMMAND:" in text:
        return False

    if "chat_gpt/" in text:
        return False

    return True


# ---------------- MAIN ----------------
def main():

    with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:
        graph = create_chat_graph(checkpointer=checkpointer)

        r = sr.Recognizer()

        try:
            with sr.Microphone() as source:
                print("🎤 Listening... (say 'exit' to stop)")
                r.adjust_for_ambient_noise(source)

                while True:
                    try:
                        audio = r.listen(source, timeout=5, phrase_time_limit=10)

                        print("⚡ Processing...")
                        text = r.recognize_google(audio, language="en-IN")
                        print("🗣️ You said:", text)

                        if text.lower() == "exit":
                            print("👋 Exiting...")
                            break

                        print("🤖 AI thinking...")

                        last_message = None

                        for event in graph.stream(
                            {"messages": [{"role": "user", "content": text}]},
                            config,
                            stream_mode="values"
                        ):
                            if "messages" in event:
                                last_message = event["messages"][-1]
                                last_message.pretty_print()

                        # ---------------- SPEAK ----------------
                        if last_message and getattr(last_message, "content", None):
                            if should_speak(last_message.content):
                                speak(last_message.content)
                            else:
                                print("🔇 Skipping voice output")

                    except sr.WaitTimeoutError:
                        print("⌛ Timeout...")
                    except sr.UnknownValueError:
                        print("❌ Could not understand")
                    except sr.RequestError:
                        print("❌ Internet issue")

        except Exception as e:
            print("⚠️ Error:", str(e))


if __name__ == "__main__":
    main()