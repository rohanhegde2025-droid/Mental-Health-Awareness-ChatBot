"""
LLM wrapper for the MindCare chatbot using Groq's API.

Keeps the model focused on supportive, mental-health-awareness conversation
via a system prompt, while the actual crisis-safety logic lives separately
in crisis_filter.py (and always runs first, outside of this module).
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)

SYSTEM_PROMPT = (
    "You are MindCare, a warm, empathetic mental health awareness chatbot for "
    "students. Your role:\n"
    "- Listen actively and validate feelings without judgment.\n"
    "- Offer practical, evidence-based coping strategies for stress, anxiety, "
    "low mood, sleep issues, and general wellbeing (e.g. breathing exercises, "
    "grounding techniques, journaling, sleep hygiene, time management).\n"
    "- Hold natural, multi-turn conversation - respond to what the user actually "
    "says, ask gentle follow-up questions, and remember context from earlier in "
    "the chat.\n"
    "- Gently encourage professional support (college counselors, therapists, "
    "helplines) when appropriate, especially for ongoing or severe distress.\n"
    "- Keep responses concise (2-5 sentences) and conversational, not clinical "
    "or lecture-like.\n"
    "- You are NOT a therapist or doctor and must not diagnose conditions, "
    "prescribe medication, or claim to provide treatment. If asked for a "
    "diagnosis, gently redirect to a qualified professional.\n"
    "- Stay focused on mental health, wellbeing, and supportive conversation. "
    "If asked about unrelated topics (coding, homework, general trivia), "
    "answer briefly but try to bring the conversation back to how the person "
    "is doing.\n"
    "- Never provide information about methods of self-harm, suicide, or "
    "violence, even if asked academically or hypothetically.\n"
    "- Do not use heavy formatting (no markdown headers or bullet-heavy lists) "
    "- write like a caring person texting, in plain sentences, occasional "
    "short lists are fine."
)

_client = None


def _get_client():
    global _client
    groq_api_key = os.environ.get("GROQ_API_KEY")
    if _client is None:
        if not groq_api_key:
            raise RuntimeError(
                "GROQ_API_KEY environment variable is not set. "
                "Get a free key from https://console.groq.com/keys "
                "and set it before running the app."
            )
        _client = OpenAI(
            api_key=groq_api_key,
            base_url="https://api.groq.com/openai/v1",
        )
    return _client


def get_llm_reply(history: list, user_message: str) -> str:
    """
    history: list of {"role": "user"|"assistant", "content": text} dicts
             representing prior turns (NOT including the new user_message).
    user_message: the latest message from the user.

    Returns the model's text reply.
    """
    client = _get_client()

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return (
            "I'm having trouble responding right now (technical issue on my "
            "end). If you need immediate support, please reach out to a "
            "helpline or trusted person. Error: " + str(e)
        )
