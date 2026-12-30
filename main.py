import os
import shutil
import tempfile
from fastapi.responses import FileResponse
import uuid
from fastapi import Depends, FastAPI, Request, Response, UploadFile
from pydantic import BaseModel
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from chat import ask
from database import init_db, save_chat, get_chats
from transcribe import transcribe

LIMIT = os.getenv("LIMIT", "3/minute")

limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
init_db()


def get_visitor(request: Request, response: Response):
    visitor_id = request.cookies.get("visitor_id")
    if not visitor_id:
        visitor_id = str(uuid.uuid4())
        response.set_cookie("visitor_id", visitor_id, httponly=True, samesite="lax", max_age=2592000)
    return visitor_id


class Question(BaseModel):
    text: str


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/ask")
@limiter.limit(LIMIT)
def ask_question(request: Request, question: Question, visitor_id: str = Depends(get_visitor)):
    answer = ask([{"role": "user", "content": question.text}])
    save_chat(visitor_id, question.text, answer)
    return {"answer": answer}


@app.post("/ask-audio")
@limiter.limit(LIMIT)
def ask_audio(request: Request, file: UploadFile, visitor_id: str = Depends(get_visitor)):
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
        shutil.copyfileobj(file.file, temp)
    try:
        question = transcribe(temp.name)
        answer = ask([{"role": "user", "content": question}])
    finally:
        os.remove(temp.name)
    save_chat(visitor_id, question, answer)
    return {"question": question, "answer": answer}


@app.get("/history")
def history(visitor_id: str = Depends(get_visitor)):
    return get_chats(visitor_id)