"""
AI support chatbot - portfolio demo.

A small Flask web app that puts a Claude-powered chat assistant on a web page.
The bot answers questions grounded in a knowledge base file (knowledge.md), so
it only speaks about the business it was given - the exact pattern clients ask
for when they want "ChatGPT/Claude for our website / our docs".

Demonstrates: LLM API integration, grounded (RAG-style) answering, conversation
state, a JSON chat endpoint, and a minimal front end - no build step required.

Run:
    pip install -r requirements.txt
    copy .env.example .env   # then paste your Anthropic API key into .env
    python app.py            # open http://localhost:5000

Swap providers: the /chat handler is the only place that talks to the model.
Point it at the OpenAI SDK instead and everything else stays the same.
"""

import os

import anthropic
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv(override=True)

app = Flask(__name__)

MODEL = os.getenv("MODEL", "claude-sonnet-5")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))


def load_knowledge() -> str:
    path = os.path.join(os.path.dirname(__file__), "knowledge.md")
    try:
        with open(path, encoding="utf-8") as fp:
            return fp.read()
    except FileNotFoundError:
        return ""


KNOWLEDGE = load_knowledge()

SYSTEM_PROMPT = (
    "You are a friendly support assistant for the business described below. "
    "Answer using ONLY the knowledge base. If the answer is not in it, say you "
    "don't have that information and suggest contacting the business directly. "
    "Keep answers short and helpful.\n\n"
    "=== KNOWLEDGE BASE ===\n" + KNOWLEDGE
)


def get_client() -> anthropic.Anthropic | None:
    key = os.getenv("ANTHROPIC_API_KEY")
    return anthropic.Anthropic(api_key=key) if key else None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])
    if not messages:
        return jsonify({"error": "No messages provided"}), 400

    client = get_client()
    if client is None:
        return jsonify(
            {"error": "ANTHROPIC_API_KEY is not set. Add it to your .env file."}
        ), 503

    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=messages,
        )
        reply = "".join(b.text for b in resp.content if b.type == "text")
        return jsonify({"reply": reply})
    except Exception as exc:  # surface a clean error to the front end
        return jsonify({"error": f"Model request failed: {exc}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
