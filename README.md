# Social-to-lead-agent
🤖 Conversational AI agent that detects user intent, answers product queries via RAG, and captures high-intent leads. Built with Python, Groq (LLaMA 3.1), and a custom state machine. | ServiceHive ML Intern Assignment

# 🎬 AutoStream — Social-to-Lead Agentic Workflow

> A conversational AI agent that qualifies leads from product conversations — built for the ServiceHive × Inflx ML Intern Assignment.

---

## 🚀 Demo

```
🤖 AutoStream Assistant
==================================================

Agent: Hey there! 👋 Welcome to AutoStream!
       I can help you with Pricing, Features & Policies.

You:   What are your pricing plans?
Agent: We have two plans — Basic ($29/mo) and Pro ($79/mo)...

You:   I want to sign up for the Pro plan!
Agent: Awesome! 🚀 Let's get you set up. First — what's your name?

You:   Samar
Agent: Nice to meet you, Samar! What's your email address?

You:   samar@gmail.com
Agent: Got it! Which platform do you primarily create for?

You:   YouTube

===============================================
      ✅  LEAD CAPTURED SUCCESSFULLY
===============================================
  Name      : Samar
  Email     : samar@gmail.com
  Platform  : Youtube
  Timestamp : 2026-04-23 14:30:00
===============================================
  📬 Welcome email queued
  📊 Added to CRM pipeline
===============================================
```

---

## 🧠 Architecture

```
User Input
    │
    ▼
Intent Detection (Groq LLaMA)
    │
    ├── greeting    ──► Friendly welcome response
    │
    ├── inquiry     ──► RAG Pipeline
    │                       │
    │                  knowledge_base.txt
    │                       │
    │                  LLaMA via Groq API
    │                       │
    │                  Grounded Answer
    │
    └── high_intent ──► Lead Collection Flow
                            │
                       Ask Name → Ask Email → Ask Platform
                            │
                       Validate each field
                            │
                       mock_lead_capture() ✅
```

### How it works

**Intent Detection** (`intent.py`) — Every user message is classified into one of three categories using a constrained LLM call (`max_tokens=10`). This keeps classification fast, cheap, and accurate.

**RAG Pipeline** (`rag.py`) — Product questions are answered by injecting `knowledge_base.txt` into the LLM's context. The agent only answers from the knowledge base — it never hallucinates pricing or policies.

**State Management** (`memory.py`) — An `AgentMemory` dataclass tracks the full conversation history and a `LeadStage` enum drives the lead-collection flow. This prevents premature tool triggering.

**Tool Execution** (`tools.py`) — `mock_lead_capture()` fires **only** after all three fields (name, email, platform) are validated and collected. Each field has its own validation (email regex, non-empty checks).

---

## 📁 Project Structure

```
social-to-lead-agent/
│
├── main.py             # Agent orchestrator + CLI loop
├── intent.py           # LLM-based intent classification
├── rag.py              # RAG pipeline for product Q&A
├── memory.py           # Conversation state + LeadStage enum
├── tools.py            # Lead capture tool + field validation
├── config.py           # API key + model config
├── knowledge_base.txt  # AutoStream product knowledge
└── requirements.txt    # Dependencies (just: groq)
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.9+ |
| LLM Provider | [Groq](https://console.groq.com/) (Free) |
| Model | LLaMA 3.1 8B Instant |
| Intent Detection | Constrained LLM prompt |
| Knowledge Retrieval | Full-context RAG |
| State Management | Python dataclass + Enum |
| Lead Tool | Mock CRM function |

---

## 🛠️ How to Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/social-to-lead-agent.git
cd social-to-lead-agent
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Get a free Groq API key

- Go to [console.groq.com](https://console.groq.com/)
- Sign up (no credit card needed)
- Click **API Keys** → **Create API Key**
- Copy the key (starts with `gsk_...`)

### 4. Add your API key

Open `config.py` and replace the placeholder:

```python
GROQ_API_KEY = "gsk_your_key_here"
```

### 5. Run the agent

```bash
python main.py
```

---

## 📦 Requirements

```
groq>=0.9.0
```

That's it — no LangChain, no heavy dependencies. Just the Groq SDK.

---

## 💬 WhatsApp Integration via Webhooks

To deploy this agent on WhatsApp:

### Step 1 — Set up Twilio WhatsApp Sandbox
Register at [twilio.com](https://twilio.com) → Activate WhatsApp Sandbox → Get a Twilio number.

### Step 2 — Create a Flask webhook

```python
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from memory import AgentMemory
from main import process_message

app = Flask(__name__)
sessions = {}  # Use Redis in production

@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    sender = request.form.get("From")        # e.g. "whatsapp:+91XXXXXXXXXX"
    message = request.form.get("Body", "").strip()

    if sender not in sessions:
        sessions[sender] = AgentMemory()

    reply = process_message(message, sessions[sender])

    resp = MessagingResponse()
    resp.message(reply)
    return str(resp)

if __name__ == "__main__":
    app.run(port=5000)
```

### Step 3 — Expose locally with ngrok

```bash
pip install flask twilio
ngrok http 5000
# Paste the ngrok URL into Twilio's webhook settings:
# https://xxxx.ngrok.io/whatsapp
```

### Step 4 — Production deployment

| What | How |
|---|---|
| Host the app | Railway / Render (free tier) |
| Store sessions | Redis (not in-memory) |
| Store leads | PostgreSQL or HubSpot CRM API |
| Scale | Add rate limiting via `flask-limiter` |

---

## 📋 Assignment Checklist

| Requirement | Status |
|---|---|
| Intent Detection (greeting / inquiry / high_intent) | ✅ |
| RAG-powered product Q&A | ✅ |
| High-intent lead detection | ✅ |
| Collect name, email, platform | ✅ |
| Field validation before storing | ✅ |
| Tool fires only after all fields collected | ✅ |
| Memory across 5-6 conversation turns | ✅ |
| WhatsApp integration plan | ✅ |
| Clean code structure | ✅ |
| README with architecture explanation | ✅ |

---

## 👨‍💻 Author

Built for the **ServiceHive × Inflx — ML Intern Assignment**
