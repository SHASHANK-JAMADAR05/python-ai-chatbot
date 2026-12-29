import os
from transcribe import transcribe
from chat import ask

path = input("Audio file name: ")

if not os.path.exists(path):
    print("File not found:", path)
else:
    try:
        question = transcribe(path)
        print("You:", question)
        answer = ask([{"role": "user", "content": question}])
        print("Bot:", answer)
    except Exception as error:
        print("Something went wrong:", error)