"""
intent.py — LLM-powered intent classification using Groq (free & fast).

Classifies each user message into:
  - greeting     : Casual hello / small talk
  - inquiry      : Question about product, pricing, features, policies
  - high_intent  : User wants to sign up / try the product
"""

from groq import Groq
from config import GROQ_API_KEY, MODEL

_client = Groq(api_key=GROQ_API_KEY)

_SYSTEM_PROMPT = """You are an intent classifier for AutoStream, a SaaS video editing platform.

Classify the user's message into EXACTLY ONE of these three labels:
- greeting    : The user is saying hello or making small talk
- inquiry     : The user is asking about pricing, features, plans, or policies
- high_intent : The user wants to sign up, start a trial, or purchase

Rules:
1. Respond with ONLY the label — nothing else, no punctuation, no explanation.
2. Priority order if multiple fit: high_intent > inquiry > greeting

Examples:
User: "Hi there!"                              → greeting
User: "What's the price of the Pro plan?"      → inquiry
User: "I want to sign up for Pro"              → high_intent
User: "Does basic plan support 4K?"            → inquiry
User: "Let's do it, I'm ready to get started"  → high_intent
"""


def detect_intent(user_input: str) -> str:
    """
    Classify user_input into 'greeting', 'inquiry', or 'high_intent'.
    Falls back to 'inquiry' on any error so the agent stays useful.
    """
    try:
        response = _client.chat.completions.create(
            model=MODEL,
            max_tokens=10,
            temperature=0,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_input},
            ],
        )
        raw = response.choices[0].message.content.strip().lower()

        # Remove any punctuation just in case
        raw = raw.strip(".,!?\"' ")

        # Accept exact known labels only
        if raw in ("greeting", "inquiry", "high_intent"):
            return raw

        # Fuzzy fallback
        if "high" in raw or "sign" in raw or "start" in raw or "buy" in raw or "purchase" in raw:
            return "high_intent"
        if "greet" in raw or "hello" in raw:
            return "greeting"

        return "inquiry"  # Safe default

    except Exception as e:
        print(f"[Intent Error] {e}")
        return "inquiry"  # Never crash the agent