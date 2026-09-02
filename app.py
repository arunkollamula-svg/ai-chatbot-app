import os
import time

from dotenv import load_dotenv
from flask import Flask, Response, jsonify, render_template, request, stream_with_context
from google import genai
from google.genai.errors import APIError  # Import the APIError handler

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
    history = data.get("history",)

    if not message:
        return jsonify({"error": "Message is required"}), 400

    # Format conversation history matching the structure for google-genai SDK
    genai_history = [
        {"role": turn["role"], "parts": [{"text": turn["text"]}]}
        for turn in history
        if turn.get("role") in ("user", "model") and turn.get("text")
    ]

    def generate():
        max_retries = 3
        delay = 2  # Starting delay in seconds

        for attempt in range(max_retries):
            try:
                # Initialize the chat session with history inside the retry block
                chat = client.chats.create(model="gemini-3.6-flash", history=genai_history)
                
                # Request and iterate through the response stream
                for chunk in chat.send_message_stream(message):
                    if chunk.text:
                        yield chunk.text
                return  # Streaming completed successfully, exit the generator loop

            except APIError as e:
                # Catch 503 Service Unavailable / High Demand overloads
                if e.code == 503 and attempt < max_retries - 1:
                    time.sleep(delay)
                    delay *= 2  # Double the wait time for exponential backoff
                    continue
                else:
                    # Final attempt failed or ran into a non-transient API issue (e.g., 400, 403)
                    yield f"\n\n[System Error: The AI service is currently experiencing high demand Please wait a moment and try sending your message again]"
                    return
            except Exception as e:
                # Gracefully intercept any unhandled exceptions to avoid breaking the streaming layout
                yield f"\n\n[Unexpected system error: {str(e)}]"
                return

    return Response(stream_with_context(generate()), mimetype="text/plain")


if __name__ == "__main__":
    # Configured to host on port 8080 and listen globally (0.0.0.0)
    app.run(host="0.0.0.0", port=8080, debug=True)
