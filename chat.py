import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask(history):
    system = {"role": "system", "content": "You are a helpful assistant. Answer in under 100 words, in plain text."}
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[system] + history[-10:],
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    if os.path.exists("history.json"):
        with open("history.json", "r", encoding="utf-8") as file:
            history = json.load(file)
    else:
        history = []

    while True:
        question = input("You: ")
        if question.lower() == "quit":
            break
        history.append({"role": "user", "content": question})
        try:
            answer = ask(history)
        except Exception as error:
            print("Something went wrong:", error)
            history.pop()
            continue
        history.append({"role": "assistant", "content": answer})
        print("Bot:", answer)
        history = history[-50:]
        with open("history.json", "w", encoding="utf-8") as file:
            json.dump(history, file, indent=2)