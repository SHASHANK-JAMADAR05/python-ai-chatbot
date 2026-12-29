import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def transcribe(path):
    with open(path, "rb") as audio:
        result = client.audio.transcriptions.create(
            file=(os.path.basename(path), audio.read()),
            model="whisper-large-v3-turbo",
        )
    return result.text

if __name__ == "__main__":
    path = input("Audio file name: ")

    if not os.path.exists(path):
        print("File not found:", path)
    else:
        try:
            text = transcribe(path)
            print(text)
            with open("transcript.txt", "w", encoding="utf-8") as file:
                file.write(text)
        except Exception as error:
            print("Transcription failed:", error)