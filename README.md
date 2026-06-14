# MindCare - Mental Health Awareness Chatbot (Gemini-powered)

A conversational mental health awareness chatbot with a Flask backend, an
HTML/CSS/JS frontend, and Google Gemini for natural, context-aware
conversation. A separate, always-on rule-based safety layer detects
crisis language and responds with helpline information without involving
the LLM.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Get a free Gemini API key from https://aistudio.google.com/app/apikey

3. Copy `.env.example` to `.env` and add your key:
   ```
   cp .env.example .env
   ```
   Then edit `.env`:
   ```
   GEMINI_API_KEY=your_actual_key_here
   ```

4. Run the app:
   ```
   python app.py
   ```

5. Open your browser at `http://127.0.0.1:5000`

## Project Structure

```
mindcare-chatbot/
├── app.py              # Flask backend, /chat API, session history, logging
├── crisis_filter.py    # Deterministic crisis-keyword safety layer (runs first, no LLM)
├── llm_client.py       # Gemini API wrapper + system prompt
├── requirements.txt
├── .env.example        # Template for API key configuration
├── templates/
│   └── index.html       # Chat UI
├── static/
│   ├── style.css
│   └── script.js
└── logs/
    └── chat_logs.csv     # Auto-created, logs timestamp/message/type/reply
```

## How it works

1. Every incoming message is first checked against `crisis_filter.py`.
   If it matches crisis-related language (suicide, self-harm, etc.), the
   bot immediately returns a fixed response with helpline numbers -
   this never goes through the LLM, so it cannot be altered or missed.

2. Otherwise, the message goes to Gemini (`gemini-2.0-flash`) along with
   the recent conversation history (stored in the Flask session), guided
   by a system prompt that keeps it empathetic, on-topic, and safe
   (no diagnoses, no self-harm methods, gentle redirects to professional
   help).

3. Conversation history is capped (last ~12 turn-pairs) to keep requests
   small and responsive.

## Switching LLM providers

To use a different LLM (e.g. Grok via xAI's API), edit `llm_client.py`:
- Replace the `google-generativeai` import and `_get_model`/`get_llm_reply`
  with calls to the new provider's SDK/REST API.
- Keep the same function signature `get_llm_reply(history, user_message) -> str`
  so `app.py` doesn't need to change.
- Keep the `SYSTEM_PROMPT` content - just pass it however that provider
  expects (system message, system_instruction, etc.).

## Extending

- Tune `SYSTEM_PROMPT` in `llm_client.py` to adjust tone, scope, or add
  more specific coping techniques.
- Add more crisis keywords/phrases to `CRISIS_KEYWORDS` in `crisis_filter.py`.
- Swap CSV logging for a database (SQLite/PostgreSQL) for analytics.
- Add user accounts / persistent chat history across sessions.

## Disclaimer

This chatbot is for awareness and first-contact support only. It is not a
diagnostic or treatment tool, and the LLM-generated responses are not
reviewed by a professional. If you or someone you know is in crisis,
contact local emergency services or a mental health helpline immediately.
