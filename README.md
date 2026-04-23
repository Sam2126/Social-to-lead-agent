# AutoStream — Social-to-Lead Agentic Workflow

A conversational AI agent that qualifies leads from social media conversations by detecting user intent, answering product questions via RAG, and capturing high-intent leads through a structured multi-turn flow.

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your API key

Open `config.py` and replace the placeholder with your **free** Groq API key:

```python
GROQ_API_KEY = "gsk_..."
```

Get a free key (no credit card) at [console.groq.com](https://console.groq.com/) → API Keys → Create API Key.

### 3. Run the agent

```bash
python main.py
```

---

## Example Conversation

```
Agent: Hey there! 👋 Welcome to AutoStream! ...

You: Hi! What are your pricing plans?
Agent: Great question! AutoStream offers two plans:
  • Basic Plan ($29/month): 10 videos/month, 720p ...
  • Pro Plan ($79/month): Unlimited videos, 4K, AI captions ...

You: I want to sign up for the Pro plan for my YouTube channel
Agent: That's awesome! 🚀 Let's get you set up. First — what's your name?

You: Alex Johnson
Agent: Nice to meet you, Alex! What's your email address?

You: alex@gmail.com
Agent: Got it! Which platform do you primarily create for?

You: YouTube

========= ✅ LEAD CAPTURED SUCCESSFULLY =========
  Name      : Alex Johnson
  Email     : alex@gmail.com
  Platform  : Youtube
  Timestamp : 2026-04-23 14:30:00
=================================================
```

---

## Architecture (~250 words)

The agent is built as a lightweight state-machine orchestrator in pure Python, using **Groq's free API** with **LLaMA3-8b** as the LLM backbone. I chose Groq over other providers because it offers genuinely free inference with extremely low latency (~200ms), making it ideal for real-time conversational agents.

**Intent Detection** (`intent.py`): Every user message is classified into one of three buckets — `greeting`, `inquiry`, or `high_intent` — using a constrained LLM call with `max_tokens=10`. This keeps intent detection fast and cheap. A sanitization layer normalizes the LLM output to handle any edge cases.

**RAG Pipeline** (`rag.py`): Product questions are answered by injecting the full `knowledge_base.txt` into the LLM's system prompt alongside the user's query. The knowledge base is a structured markdown file covering pricing, features, and policies. For production scale, this would be replaced with chunked embeddings stored in FAISS or Chroma, retrieved via cosine similarity — but for this knowledge base size, full-context RAG is both faster and more accurate.

**State Management** (`memory.py`): An `AgentMemory` dataclass holds the full conversation history (for multi-turn context) and a `LeadStage` enum that drives the lead-collection flow. The enum prevents premature tool triggering — `mock_lead_capture()` is called **only** when `LeadStage.COMPLETE` is reached after all three fields are validated.

**Tool Execution** (`tools.py`): Field-level validation (email regex, non-empty checks) runs before any value is stored. The mock CRM function is ready to be swapped for a real HubSpot/Salesforce API call.

---

## File Structure

```
social-to-lead-agent/
├── main.py            # Agent orchestrator + conversation loop
├── intent.py          # LLM-based intent classification
├── rag.py             # RAG pipeline for product Q&A
├── memory.py          # Conversation state + lead-stage tracking
├── tools.py           # Lead capture tool + field validation
├── config.py          # API keys + model config
├── knowledge_base.txt # AutoStream product knowledge
└── requirements.txt   # Python dependencies (just: groq)
```

---

## WhatsApp Integration via Webhooks

To deploy this agent on WhatsApp:

### 1. Set up Twilio WhatsApp Sandbox
Register at [twilio.com](https://twilio.com) and activate the WhatsApp Sandbox.

### 2. Build a webhook endpoint

```python
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from memory import AgentMemory
from main import process_message

app = Flask(__name__)
sessions = {}  # Use Redis in production

@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    sender = request.form.get("From")
    message = request.form.get("Body", "").strip()

    if sender not in sessions:
        sessions[sender] = AgentMemory()

    reply = process_message(message, sessions[sender])

    resp = MessagingResponse()
    resp.message(reply)
    return str(resp)
```

### 3. Test locally with ngrok

```bash
pip install flask twilio
ngrok http 5000
# Set ngrok URL as Twilio webhook: https://xxxx.ngrok.io/whatsapp
python app.py
```

### 4. Production deployment
- Deploy to **Railway** or **Render** (both free tiers available)
- Store sessions in **Redis** for persistence
- Store leads in **PostgreSQL** or push to **HubSpot CRM**

---

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.9+ |
| LLM Provider | Groq (free) |
| Model | LLaMA3-8b-8192 |
| Intent Detection | LLM with constrained prompt |
| RAG | Full-context retrieval |
| State Management | Python dataclass + LeadStage enum |
| WhatsApp | Twilio + Flask webhook |