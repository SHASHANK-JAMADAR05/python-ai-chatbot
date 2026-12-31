import os
import tempfile
import uuid

from fastapi import Depends, FastAPI, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from chat import ask
from database import delete_chats, get_messages, get_threads, init_db, save_chat
from transcribe import transcribe

LIMIT = os.getenv("LIMIT", "3/minute")
MAX_AUDIO_BYTES = 5 * 1024 * 1024  # 5 MB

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
    text: str = Field(min_length=1, max_length=2000)
    thread_id: str | None = Field(default=None, max_length=64)


def answer_in_thread(visitor_id, thread_id, question):
    """Send the question to the model together with the last few turns of this chat."""
    history = []
    for message in get_messages(visitor_id, thread_id, limit=4):
        history.append({"role": "user", "content": message["question"]})
        history.append({"role": "assistant", "content": message["answer"]})
    history.append({"role": "user", "content": question})
    return ask(history)


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/ask")
@limiter.limit(LIMIT)
def ask_question(request: Request, question: Question, visitor_id: str = Depends(get_visitor)):
    thread_id = question.thread_id or str(uuid.uuid4())
    answer = answer_in_thread(visitor_id, thread_id, question.text)
    save_chat(visitor_id, thread_id, question.text, answer)
    return {"thread_id": thread_id, "answer": answer}


@app.post("/ask-audio")
@limiter.limit(LIMIT)
def ask_audio(
    request: Request,
    file: UploadFile,
    thread_id: str | None = Form(default=None, max_length=64),
    visitor_id: str = Depends(get_visitor),
):
    data = file.file.read(MAX_AUDIO_BYTES + 1)
    if len(data) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio file is too large")

    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
        temp.write(data)
    try:
        question = transcribe(temp.name).strip()
    finally:
        os.remove(temp.name)
    if not question:
        raise HTTPException(status_code=422, detail="No speech was heard")

    thread_id = thread_id or str(uuid.uuid4())
    answer = answer_in_thread(visitor_id, thread_id, question)
    save_chat(visitor_id, thread_id, question, answer, is_voice=True)
    return {"thread_id": thread_id, "question": question, "answer": answer}


@app.get("/threads")
def threads(visitor_id: str = Depends(get_visitor)):
    return get_threads(visitor_id)


@app.get("/threads/{thread_id}")
def thread_messages(thread_id: str, visitor_id: str = Depends(get_visitor)):
    return get_messages(visitor_id, thread_id)


@app.delete("/history")
def clear_history(visitor_id: str = Depends(get_visitor)):
    delete_chats(visitor_id)
    return {"message": "History cleared"}
