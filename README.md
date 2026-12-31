# Voice Study Assistant

Ask a question by typing or speaking, and get a short AI answer.

**Live demo:** (https://python-ai-chatbot-41kr.onrender.com)

The free server sleeps when idle, so the first load can take about a minute.

## Features
- Ask by typing or speaking in the browser
- REST API built with FastAPI
- Rate limiting and private history per browser
- Automated tests with pytest
- Terminal chatbot with memory (`chat.py`)

## Tech
Python, FastAPI, Groq (LLM and Whisper), SQLite, pytest, Render

## Run locally (Windows)

1. Clone the repository and open its folder
2. Create and activate a virtual environment:

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install the libraries: `pip install -r requirements.txt`
4. Create a `.env` file containing `GROQ_API_KEY=your_key`
5. Start the server: `uvicorn main:app --reload`
6. Open http://127.0.0.1:8000