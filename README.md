# 🔧 MechServe Auto Care — Voice Booking Agent

An after-hours AI voice assistant that answers calls, collects customer details,
and books service appointments automatically using LiveKit + FastAPI.

---

## 📁 Project Structure

```
mechserve/
├── backend/
│   ├── agent/
│   │   └── agent.py          ← Voice agent (LiveKit)
│   ├── api/
│   │   ├── appointments.py   ← REST API + SQLite DB
│   │   └── token_server.py   ← LiveKit token generator
│   ├── main.py               ← FastAPI app entry point
│   └── requirements.txt
├── frontend/
│   ├── customer.html         ← Customer call page
│   └── dashboard.html        ← Staff dashboard
├── run_agent.py              ← Agent runner
├── .env.example              ← Environment variables template
└── README.md
```

---

## ⚡ Quick Setup

### 1. Clone & create virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 2. Install dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Get API keys (all have free tiers)

| Service | Purpose | Link |
|---------|---------|------|
| LiveKit Cloud | Real-time audio | https://cloud.livekit.io |
| Deepgram | Speech-to-text | https://console.deepgram.com |
| Cartesia | Text-to-speech | https://play.cartesia.ai |
| Gemini (optional) | LLM | https://aistudio.google.com/apikey |

---

## 🚀 Running the App

### Terminal 1 — Start the FastAPI backend
```bash
uvicorn backend.main:app --reload --port 8000
```

### Terminal 2 — Start the voice agent
```bash
python run_agent.py dev
```

### Open in browser
- **Customer page:** http://localhost:8000/
- **Staff dashboard:** http://localhost:8000/dashboard

---

## 🧠 LLM Options (set in .env)

### Option A: OpenAI (default)
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-proj-...
```

### Option B: Gemini (free tier)
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key
```
```bash
pip install livekit-plugins-google
```

### Option C: Ollama (fully local, free)
```bash
ollama pull llama3.2
```
```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434/v1
```

---

## 🔊 Voice Pipeline

```
Customer mic → Silero VAD → Deepgram STT → LLM → Cartesia TTS → Speaker
```

| Component | Tool | Cost |
|-----------|------|------|
| Voice detection | Silero (local) | Free |
| Speech → Text | Deepgram nova-2 | Free tier |
| Language model | Gemini / Ollama | Free |
| Text → Speech | Cartesia | Free tier |

---

## 📋 API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | /api/appointments | List all appointments |
| POST | /api/appointments | Create appointment |
| DELETE | /api/appointments/{id} | Cancel appointment |
| GET | /api/slots?date=YYYY-MM-DD | Available time slots |
| POST | /api/token | Get LiveKit access token |

---

## 🕐 Business Hours Logic

- **Open (9 AM – 5 PM, Mon–Sat):** MechBot greets as a helper
- **After hours:** MechBot takes over and books appointments automatically
- Timezone configured via `BUSINESS_TIMEZONE` in `.env` (default: `Asia/Kolkata`)

---

## 🗄️ Database

SQLite file auto-created at `appointments.db` — no setup needed.
Available time slots: 9 AM, 10 AM, 11 AM, 12 PM, 1 PM, 2 PM, 3 PM, 4 PM.

---

## 🐛 Troubleshooting

| Error | Fix |
|-------|-----|
| `insufficient_quota` (OpenAI) | Switch to Gemini or Ollama |
| `cannot import name 'anthropic'` | Change import to `google` or `openai` |
| Agent not responding | Check LiveKit URL/keys in `.env` |
| No audio in browser | Allow microphone permissions |
| `livekit-plugins-ollama` not found | Use `openai` plugin with `base_url` override |
