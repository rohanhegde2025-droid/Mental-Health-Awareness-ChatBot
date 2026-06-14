import csv
import os
from datetime import datetime

from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv

from crisis_filter import is_crisis_message, CRISIS_RESPONSE
from llm_client import get_llm_reply

load_dotenv(override=True)

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "mindcare-dev-secret-key")

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "chat_logs.csv")
os.makedirs(LOG_DIR, exist_ok=True)

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "user_message", "type", "bot_reply"])

MAX_HISTORY_TURNS = 12  # number of user+model turn-pairs to keep in context


def log_interaction(user_message, msg_type, bot_reply):
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(), user_message, msg_type, bot_reply])


@app.route("/")
def home():
    session["history"] = []
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"reply": "Please type something so I can help.", "type": "empty"})

    # --- Safety layer: always checked first, independent of the LLM ---
    if is_crisis_message(user_message):
        log_interaction(user_message, "crisis", CRISIS_RESPONSE)
        # Don't add crisis turns to the LLM history; keep the supportive
        # conversational thread separate from the fixed safety response.
        return jsonify({"reply": CRISIS_RESPONSE, "type": "crisis"})

    # --- Normal conversation via LLM ---
    history = session.get("history", [])

    reply = get_llm_reply(history, user_message)

    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": reply})

    # Trim history to avoid unbounded growth
    max_items = MAX_HISTORY_TURNS * 2
    if len(history) > max_items:
        history = history[-max_items:]

    session["history"] = history

    log_interaction(user_message, "chat", reply)

    return jsonify({"reply": reply, "type": "chat"})


if __name__ == "__main__":
    app.run(debug=True)
