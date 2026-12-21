# 🚨 AI Interrogation Room

An AI-powered detective game where every click generates a brand-new crime scene, unique suspects, and a hidden culprit. You have **5 questions total** to interrogate the suspects, catch contradictions, and accuse the right person before they walk free.

Built with **Streamlit** and **Ollama** (`qwen2.5:1.5b`), designed to run fast even on CPU-only cloud containers.

---

## 🎮 What is the game about?

You are the lead detective on a fresh case:
- A crime happens at a random location (a locked vault, rooftop conservatory, luxury yacht, jazz club, etc.)
- 3 or 4 suspects are generated with unique names, roles, and nervous quirks
- Exactly **one of them is the culprit** — the rest are innocent
- You can switch between suspects and ask them questions
- The culprit lies and gets defensive; innocent suspects tell the truth from their perspective
- After **5 total questions**, you must accuse someone
- Accuse correctly → **CASE CLOSED** ✅
- Accuse wrong → the real culprit walks free ❌

### Why it's replayable
Every case is procedurally generated from pools of locations, stolen items, suspect names, roles, and quirks — **millions of possible combinations**, generated instantly with no AI wait time.

---

## 🚀 Live / Local Setup

### Option 1: Run with Docker (recommended)

Make sure Docker is installed, then build and run:

```bash
docker build -t interrogation-room .
docker run -p 8501:8501 interrogation-room
