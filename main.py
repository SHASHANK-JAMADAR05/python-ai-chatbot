import os
from database import init_db, save_chat, get_chats
import shutil
import tempfile
from fastapi import UploadFile
from transcribe import transcribe
from fastapi import FastAPI
from pydantic import BaseModel
from chat import ask

app = FastAPI()
init_db()

class Question(BaseModel):
    text: str

@app.get("/")
def home():
    return {"message": "Study assistant is running"}

@app.post("/ask")
def ask_question(question: Question):
    answer = ask([{"role": "user", "content": question.text}])
    save_chat(question.text, answer)
    return {"answer": answer}
@app.post("/ask-audio")

    
def ask_audio(file: UploadFile):
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
        shutil.copyfileobj(file.file, temp)
    try:
        question = transcribe(temp.name)
        answer = ask([{"role": "user", "content": question}])
    finally:
        os.remove(temp.name)
    save_chat(question, answer)
    return {"question": question, "answer": answer}
@app.get("/history")
def history():
    return get_chats()