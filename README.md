# AI Voice Assistant

Ask a question by typing or speaking, and get a short answer from an AI model.

**[▶ Try the live demo](https://python-ai-chatbot-41kr.onrender.com/)**

> The free server sleeps when idle, so the first load can take about a minute. There is a daily question limit.

![Python](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688)
![SQLite](https://img.shields.io/badge/SQLite-database-003B57)
![Tests](https://img.shields.io/badge/tests-pytest-green)

## Screenshots

![Home screen](screenshots/home.png)
![Voice mode](screenshots/voice.png)
![Settings](screenshots/settings.png)

## Features

- Type a question, or speak it and hear the answer
- Separate conversations that keep context for follow-up questions
- Search and clear your chat history
- Dark and light themes, and a choice of voices
- Private history for each browser, with no login
- Rate limiting to protect the free API quota

## How it works

```mermaid
flowchart LR
    A[Browser] -->|text or audio| B[FastAPI]
    B -->|audio| C[Whisper on Groq]
    C -->|transcript| B
    B -->|question and recent messages| D[LLM on Groq]
    D -->|answer| B
    B --> E[(SQLite)]
    B -->|answer| A
```

## Tech stack

| Part | Tool |
|---|---|
| Backend | Python, FastAPI |
| Speech to text | Whisper (Groq API) |
| Language model | gpt-oss-20b (Groq API) |
| Database | SQLite |
| Rate limiting | slowapi |
| Tests | pytest |
| Frontend | HTML, CSS, JavaScript |
| Hosting | Render |

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/ask` | Ask a typed question |
| POST | `/ask-audio` | Ask with an audio file |
| GET | `/threads` | List your conversations |
| GET | `/threads/{thread_id}` | Open one conversation |
| DELETE | `/history` | Delete your conversations |

## Run locally (Windows)

```
git clone https://github.com/SHASHANK-JAMADAR05/python-ai-chatbot.git
cd python-ai-chatbot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file containing `GROQ_API_KEY=your_key`, then run:

```
uvicorn main:app --reload
```

Open http://127.0.0.1:8000. Run the tests with `python -m pytest`.

## Limitations

- Chat history is lost when the free server restarts or sleeps
- The transcript appears after you stop speaking, not while you speak
- Clearing cookies removes access to your earlier chats
