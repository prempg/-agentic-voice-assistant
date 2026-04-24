from dotenv import load_dotenv
import speech_recognition as sr
from langgraph.checkpoint.mongodb import MongoDBSaver 
import asyncio
from openai import AsyncOpenAI
from openai.helpers import LocalAudioPlayer

load_dotenv()

openai = AsyncOpenAI()

MONGODB_URI = "mongodb://admin:admin@localhost:27017"
config = {"configurable": {"thread_id": "2"}}

from .graph import create_chat_graph


def main():
    with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:
        graph = create_chat_graph(checkpointer=checkpointer)

        r = sr.Recognizer()

        try:
            with sr.Microphone() as source:
                print("🎤 Listening... (say 'exit' to stop)")

                r.adjust_for_ambient_noise(source)
                r.pause_threshold = 2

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

                        for event in graph.stream(
                            {"messages": [{"role": "user", "content": text}]},
                            config,
                            stream_mode="values"
                        ):
                            if "messages" in event:
                                event["messages"][-1].pretty_print()

                    except sr.WaitTimeoutError:
                        print("⌛ Listening timeout...")
                    except sr.UnknownValueError:
                        print("❌ Could not understand")
                    except sr.RequestError:
                        print("❌ Internet issue")

        except Exception as e:
            print("⚠️ Error:", str(e))

async def speak(text: str):
    async with openai.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice='coral',
        input=text,
        instruction="Speak in a cheerful and positive tone.",
        response_format="pcm"
    ) as response:
        await LocalAudioPlayer().play(response)


if __name__ == "__main__":
    asyncio.run(speak(text="this is a simple voice, hi piyush"))
# if __name__ == "__main__":
#     main()