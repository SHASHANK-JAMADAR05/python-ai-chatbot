import os
import shutil
import tempfile
from fastapi import UploadFile
from transcribe import transcribe
from fastapi import FastAPI
from pydantic import BaseModel
from chat import ask

app = FastAPI()

class Question(BaseModel):
    text: str

@app.get("/")
def home():
    return {"message": "Study assistant is running"}

@app.post("/ask")
def ask_question(question: Question):
    answer = ask([{"role": "user", "content": question.text}])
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
    return {"question": question, "answer": answer}