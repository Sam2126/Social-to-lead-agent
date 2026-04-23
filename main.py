"""
main.py — AutoStream Conversational AI Agent

Architecture:
    User Input → Intent Detection → Router → RAG / Lead Flow / Greeting
                                                      ↓
                                              AgentMemory (state)
                                                      ↓
                                           Tool Execution (on completion)
"""

from intent import detect_intent
from rag import get_answer
from tools import mock_lead_capture, validate_lead_field
from memory import AgentMemory, LeadStage
from config import AGENT_NAME


GREETING_RESPONSE = (
    "Hey there! 👋 Welcome to AutoStream!\n\n"
    "I can help you with:\n"
    "  • Pricing & plans\n"
    "  • Features & capabilities\n"
    "  • Company policies\n\n"
    "What would you like to know?"
)

FALLBACK_RESPONSE = (
    "I'm here to help with AutoStream's pricing, features, and plans. "
    "Feel free to ask anything, or say 'I want to sign up' if you're ready to get started! 🚀"
)


def _start_lead_collection(memory: AgentMemory) -> str:
    memory.high_intent = True
    memory.lead_stage = LeadStage.ASKING_NAME
    return (
        "Awesome! 🚀 Let's get you set up with AutoStream.\n\n"
        "First — what's your name?"
    )


def _handle_lead_collection(user_input: str, memory: AgentMemory) -> str:
    """State machine for collecting lead details one field at a time."""
    stage = memory.lead_stage

    if stage == LeadStage.ASKING_NAME:
        valid, err = validate_lead_field("name", user_input)
        if not valid:
            return f"Hmm, {err} What's your name?"
        memory.name = user_input.strip().title()
        memory.lead_stage = LeadStage.ASKING_EMAIL
        return f"Nice to meet you, {memory.name}! 😊 What's your email address?"

    elif stage == LeadStage.ASKING_EMAIL:
        valid, err = validate_lead_field("email", user_input)
        if not valid:
            return f"{err} Could you double-check your email?"
        memory.email = user_input.strip().lower()
        memory.lead_stage = LeadStage.ASKING_PLATFORM
        return (
            "Got it! Last question — which platform do you primarily create for?\n"
            "(e.g., YouTube, Instagram, TikTok, Facebook)"
        )

    elif stage == LeadStage.ASKING_PLATFORM:
        valid, err = validate_lead_field("platform", user_input)
        if not valid:
            return f"{err} Which platform do you create content for?"
        memory.platform = user_input.strip().title()
        memory.lead_stage = LeadStage.COMPLETE

        # ✅ Tool fires ONLY after all three values are collected
        mock_lead_capture(memory.name, memory.email, memory.platform)

        return (
            f"You're all set, {memory.name}! 🎯\n\n"
            f"We'll reach out to you at {memory.email} within 24 hours.\n\n"
            "You can also start your 7-day free Pro trial right now at autostream.io/trial 🚀\n\n"
            "Is there anything else I can help you with?"
        )

    return FALLBACK_RESPONSE


def process_message(user_input: str, memory: AgentMemory) -> str:
    """
    Process a single user message and return agent response.
    Exposed for WhatsApp/webhook integration.
    """
    memory.add_user_message(user_input)

    # Mid lead-collection: treat input as field answer, skip intent detection
    if memory.lead_stage not in (LeadStage.NONE, LeadStage.COMPLETE):
        response = _handle_lead_collection(user_input, memory)
        memory.add_assistant_message(response)
        return response

    # Detect intent for all other turns
    intent = detect_intent(user_input)

    if intent == "high_intent":
        response = _start_lead_collection(memory)
    elif intent == "inquiry":
        response = get_answer(user_input, memory.get_history_for_api())
    elif intent == "greeting":
        response = GREETING_RESPONSE
    else:
        response = FALLBACK_RESPONSE

    memory.add_assistant_message(response)
    return response


def run_agent():
    """Main CLI conversation loop."""
    print(f"\n{'='*50}")
    print(f"  🤖 {AGENT_NAME}")
    print(f"{'='*50}")

    memory = AgentMemory()
    opening = GREETING_RESPONSE
    memory.add_assistant_message(opening)
    print(f"\nAgent: {opening}\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nAgent: Thanks for chatting! Goodbye! 👋")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit", "bye", "goodbye"):
            print("\nAgent: Thanks for chatting with AutoStream! Have a great day! 👋\n")
            break

        response = process_message(user_input, memory)
        print(f"\nAgent: {response}\n")


if __name__ == "__main__":
    run_agent()