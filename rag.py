"""
rag.py — RAG pipeline using Groq (free & fast).

Loads the local knowledge base and uses LLaMA via Groq to answer
product questions grounded strictly in that knowledge.
"""

from groq import Groq
from config import GROQ_API_KEY, MODEL, KNOWLEDGE_BASE_PATH

_client = Groq(api_key=GROQ_API_KEY)

_SYSTEM_PROMPT = """You are a helpful sales assistant for AutoStream, a SaaS video editing platform for content creators.

You will be given the AutoStream knowledge base and a user's question.

Rules:
1. Answer ONLY using information from the knowledge base provided.
2. If the answer is not in the knowledge base, say: "I don't have that info, but you can reach us at support@autostream.io"
3. Be friendly, concise, and conversational — like a knowledgeable sales rep.
4. Highlight relevant plan differences when discussing pricing.
5. If the user hints at wanting to purchase, mention the 7-day free Pro trial.
6. Never make up features, pricing, or policies.
"""


def _load_knowledge() -> str:
    """Load the knowledge base text file."""
    try:
        with open(KNOWLEDGE_BASE_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Knowledge base not found at '{KNOWLEDGE_BASE_PATH}'. "
            "Make sure knowledge_base.txt is in the project root."
        )


def get_answer(query: str, conversation_history: list = None) -> str:
    """
    Answer a product query using the knowledge base + conversation history.

    Args:
        query               : The user's current question
        conversation_history: Previous messages for multi-turn context

    Returns:
        A grounded, friendly answer string.
    """
    knowledge = _load_knowledge()

    system = f"""{_SYSTEM_PROMPT}

--- AUTOSTREAM KNOWLEDGE BASE ---
{knowledge}
--- END KNOWLEDGE BASE ---
"""

    # Build messages: system prompt first, then history, then current query
    messages = [{"role": "system", "content": system}]

    if conversation_history:
        for msg in conversation_history[:-1]:  # All but the last (current) message
            if msg["role"] in ("user", "assistant"):
                messages.append(msg)

    messages.append({"role": "user", "content": query})

    try:
        response = _client.chat.completions.create(
            model=MODEL,
            max_tokens=512,
            temperature=0.7,
            messages=messages,
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        print(f"[RAG Error] {e}")
        return "⚠️ I'm having trouble connecting right now. Please try again in a moment."