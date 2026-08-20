# AI Chatbot — Gemini Chat

A ChatGPT-style web chat interface backed by Google's Gemini API. Built with a Flask backend and a vanilla JS frontend — no frontend framework required.

## Features

- Streaming responses — replies appear token-by-token as they're generated, instead of waiting for the full response.
- Markdown rendering — bold text, lists, links, and code blocks render properly (via [marked](https://marked.js.org/) + [DOMPurify](https://github.com/cure53/DOMPurify)).
- Multi-turn conversation — each request sends the client-side conversation history to the server, so context carries across turns.
- Auto-resizing textarea, typing indicator, dark theme.

## Tech stack

| Layer      | Tech                                  |
|------------|----------------------------------------|
| Backend    | [Flask](https://flask.palletsprojects.com/), [google-genai](https://pypi.org/project/google-genai/) SDK |
| Frontend   | HTML, CSS, vanilla JavaScript          |
| Model      | `gemini-3.6-flash`                     |
| Deployment | [Vercel](https://vercel.com/) (Python serverless runtime) |

## Project structure

```
.
├── app.py                 # Flask app + /api/chat streaming endpoint
├── main.py                # Standalone CLI version (no web UI)
├── templates/
│   └── index.html         # Chat page markup
├── static/
│   ├── style.css          # Dark, ChatGPT-style theme
│   └── script.js          # Streaming fetch, markdown render, chat history
├── api/
│   └── index.py           # Vercel serverless entrypoint (imports app.py)
├── vercel.json             # Vercel build/routing config
└── requirements.txt
```

## Running locally

**1. Clone the repo**

```bash
git clone https://github.com/arunkollamula-svg/AI-Chatbot.git
cd AI-Chatbot
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Set your Gemini API key**

Create a `.env` file in the project root (this file is gitignored and never committed):

```
GEMINI_API_KEY=your-api-key-here
```

Get a key from [Google AI Studio](https://aistudio.google.com/apikey).

**4. Run the app**

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

> There's also a bare-bones CLI version — run `python main.py` to chat in the terminal instead.

## Deploying to Vercel

1. Import this repository at [vercel.com/new](https://vercel.com/new).
2. In **Environment Variables**, add `GEMINI_API_KEY` with your key.
3. Deploy. `vercel.json` and `api/index.py` handle routing the Flask app through Vercel's Python runtime — no other configuration needed.

## How it works

- The frontend keeps the conversation history in memory (`history` array in `script.js`) and sends it with every request.
- The backend (`app.py`) creates a fresh `client.chats` session per request, seeded with that history, then streams the reply back as plain text chunks (`chat.send_message_stream`).
- This keeps the backend stateless — a requirement for serverless platforms like Vercel, where there's no guarantee two requests hit the same running instance.
