# 🚨🔍 AI Interrogation Room 🕵️‍♂️⚖️

An interactive AI detective game where **every click generates a brand-new crime scene**, unique suspects, and a hidden culprit. You have a limited number of questions to interrogate the suspects, catch their contradictions, and accuse the right person before they walk free! 🏃‍♂️💨

Built with **Streamlit 🎈** and **Ollama 🦙 (`qwen2.5:1.5b`)**, optimized to run fast even on CPU-only cloud containers. ⚡

---

## 🎮 What is the game about?

Step into the shoes of a lead detective on a fresh case:

- 🏙️ **Random Crime Scene** — A crime happens at a random location (a locked vault, rooftop conservatory, luxury yacht, jazz club, clocktower, etc.)
- 🧑‍🤝‍🧑 **Unique Suspects** — 3 or 4 suspects are generated with unique names, roles, emojis, and nervous quirks
- 🎭 **Hidden Culprit** — Exactly **one of them is the culprit**; the rest are innocent
- 🎙️ **Interrogate Anyone** — Switch between suspects and ask them anything
- 🤥 **Lies & Defensiveness** — The culprit lies and gets nervous when pressed on details; innocent suspects answer truthfully from their perspective
- ❓ **Question Limit** — Toggle between the **fixed 5-question mode** or enable the **custom slider (3–20 questions)**
- ⚖️ **Make Your Accusation** — When you're ready (or out of questions), accuse a suspect:
  - ✅ Accuse correctly → **CASE CLOSED!** You win.
  - ❌ Accuse wrong → **The real culprit walks free!** Game over.

---

## ✨ Features

- ♾️ **Limitless Procedural Cases** — Millions of combinations of locations, stolen items, suspect names, roles, and quirks generated instantly (zero AI wait time for new cases)
- 🎚️ **Adjustable Question Limit** — Toggle between fixed 5 questions or a custom 3–20 question slider in the sidebar
- 💡 **Pulsating Multi-Shade Red Neon UI** — Animated glowing suspect plates that shift through shades of crimson, scarlet, and blood red
- 🧊 **Glassmorphism Chat Bubbles** — Compact, top-aligned interrogation panel so the chat box is never stranded at the bottom
- ⚡ **Fast CPU Inference** — Streaming output, capped token generation (`num_predict: 65`), and recent-history-only context tuned for `qwen2.5:1.5b`

---

## 🚀 Setup & Run

### 🐳 Option 1: Run with Docker (Recommended)

Make sure Docker is installed 🐋, then build and run:

```bash
docker build -t interrogation-room .
docker run -p 8501:8501 interrogation-room
