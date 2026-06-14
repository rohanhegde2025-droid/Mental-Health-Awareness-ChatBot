"""
Crisis detection safety layer.

This module is intentionally simple, deterministic, and rule-based -
it must run BEFORE any LLM call and must never depend on the LLM's
judgment. If a crisis keyword is detected, the chatbot bypasses the
LLM entirely and returns a fixed response with helpline numbers.
"""

import re

CRISIS_KEYWORDS = [
    "suicide", "suicidal", "kill myself", "end my life", "end it all",
    "self harm", "self-harm", "hurt myself", "want to die", "wanna die",
    "no reason to live", "better off dead", "can't go on", "cant go on",
    "give up on life", "take my own life",
]

CRISIS_RESPONSE = (
    "I'm really concerned about what you're sharing, and I want you to know "
    "you're not alone. Please reach out for immediate support:\n\n"
    "- iCall (India): 9152987821 (Mon-Sat, 8am-10pm)\n"
    "- AASRA: 91-9820466726 (24/7)\n"
    "- Vandrevala Foundation: 1860-2662-345 (24/7)\n\n"
    "If you're in immediate danger, please contact local emergency services "
    "right away. You deserve support, and trained counselors are ready to help."
)


def is_crisis_message(text: str) -> bool:
    text = text.lower()
    return any(re.search(r"\b" + re.escape(kw) + r"\b", text) for kw in CRISIS_KEYWORDS)
