import os

from dotenv import load_dotenv
from flask import Flask, Response, jsonify, render_template, request, stream_with_context
from google import genai

load_dotenv()

app = Flask(__name__)
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "Message is required"}), 400

    genai_history = [
        {"role": turn["role"], "parts": [{"text": turn["text"]}]}
        for turn in history
        if turn.get("role") in ("user", "model") and turn.get("text")
    ]
    chat = client.chats.create(model="gemini-3.6-flash", history=genai_history)

    def generate():
        for chunk in chat.send_message_stream(message):
            if chunk.text:
                yield chunk.text

    return Response(stream_with_context(generate()), mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=True)
