# Python AI Chatbot

A terminal chatbot built with Python and the Groq API.

## Features
- Chat with an AI model from the terminal
- Remembers the conversation, even after restarting
- Keeps running if a request fails
- API key stored safely in a `.env` file

## Setup (Windows)

1. Clone the repository and open its folder
2. Create and activate a virtual environment:

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install the libraries: `pip install -r requirements.txt`
4. Create a `.env` file containing `GROQ_API_KEY=your_key`
5. Run: `python chat.py`

Type `quit` to exit.