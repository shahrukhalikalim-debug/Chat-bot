import json
import random
import re

import requests
import streamlit as st

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:3b"

st.set_page_config(page_title="Interrogation Room", page_icon="🚨", layout="wide")

# ---------- NEON CRIME SCENE CSS ----------
st.markdown("""
<style>
/* Dark interrogation room */
.stApp {
    background:
        radial-gradient(circle at 50% 0%, #2a0a0a 0%, #0a0a0f 60%),
        linear-gradient(180deg, #12060a 0%, #050508 100%);
    background-attachment: fixed;
}

/* Pulsing red emergency glow at top */
.stApp::before {
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0;
    height: 4px;
    background: linear-gradient(90deg, transparent, #ff2a2a, #ff6b6b, #ff2a2a, transparent);
    box-shadow: 0 0 30px #ff2a2a, 0 0 60px #ff2a2a;
    animation: alertPulse 2s ease-in-out infinite;
    z-index: 999;
}
@keyframes alertPulse {
    0%, 100% { opacity: 0.5; }
    50%      { opacity: 1; }
}

/* Subtle scanline / evidence grid floor */
.stApp::after {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
    z-index: 0;
}

header, [data-testid="stBottom"], [data-testid="stBottom"] > div {
    background: transparent !important;
}

/* Title with neon glow */
.stApp h1 {
    color: #fff;
    text-align: center;
    text-shadow: 0 0 10px #ff2a2a, 0 0 30px #ff2a2a, 0 0 60px #ff6b6b;
    letter-spacing: 3px;
    font-weight: 800;
}

/* Crime tape banner */
.tape {
    text-align: center;
    font-weight: 900;
    letter-spacing: 4px;
    color: #111;
    background: repeating-linear-gradient(
        45deg,
        #ffd700, #ffd700 20px,
        #111 20px, #111 40px
    );
    padding: 6px 0;
    border-radius: 6px;
    box-shadow: 0 0 24px #ffd70088;
    margin-bottom: 14px;
    font-size: 0.85rem;
}

/* Suspect cards */
.suspect-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,80,80,0.35);
    border-radius: 16px;
    padding: 16px;
    text-align: center;
    backdrop-filter: blur(10px);
    box-shadow: 0 0 18px rgba(255,42,42,0.15);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    margin-bottom: 10px;
}
.suspect-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 0 26px rgba(255,42,42,0.45);
}
.suspect-emoji { font-size: 2.4rem; }
.suspect-name { color: #fff; font-weight: 700; margin-top: 4px; }
.suspect-role { color: #ffb3b3; font-size: 0.8rem; letter-spacing: 1px; }

/* Chat / transcript bubbles */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,80,80,0.25);
    border-radius: 16px;
    backdrop-filter: blur(10px);
    box-shadow: 0 0 16px rgba(255,42,42,0.12);
    margin-bottom: 10px;
    padding: 12px;
    position: relative;
    z-index: 2;
}
.stApp [data-testid="stChatMessage"] * { color: #f5f5ff; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #8b0000, #ff2a2a);
    color: #fff;
    border: 1px solid #ff6b6b;
    border-radius: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    box-shadow: 0 0 16px rgba(255,42,42,0.35);
    transition: all 0.15s ease;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 26px rgba(255,42,42,0.75);
    border-color: #fff;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(15, 5, 8, 0.7);
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(255,60,60,0.25);
}
[data-testid="stSidebar"] * { color: #ffe5e5; }

/* Chat input */
[data-testid="stChatInput"] {
    border-radius: 24px;
    box-shadow: 0 0 22px #ff2a2a66;
    background: rgba(255,255,255,0.06);
}

/* Verdict banner */
.verdict-win {
    background: linear-gradient(135deg, #0b3d2e, #0f9b6c);
    border: 2px solid #2eff9e;
    box-shadow: 0 0 30px #2eff9e88;
    border-radius: 16px;
    padding: 20px;
    text-align: center;
    color: #fff;
    font-weight: 800;
    letter-spacing: 2px;
}
.verdict-lose {
    background: linear-gradient(135deg, #3d0b0b, #9b0f0f);
    border: 2px solid #ff2a2a;
    box-shadow: 0 0 30px #ff2a2a88;
    border-radius: 16px;
    padding: 20px;
    text-align: center;
    color: #fff;
    font-weight: 800;
    letter-spacing: 2px;
}

/* Question counter pill */
.counter-pill {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 999px;
    background: rgba(255,42,42,0.15);
    border: 1px solid #ff2a2a;
    color: #ffb3b3;
    font-weight: 700;
    font-size: 0.85rem;
    box-shadow: 0 0 12px #ff2a2a55;
}

/* Evidence card */
.evidence-card {
    background: rgba(255,215,0,0.06);
    border: 1px dashed rgba(255,215,0,0.45);
    border-radius: 12px;
    padding: 10px 14px;
    color: #ffe9a8;
    font-size: 0.85rem;
    margin-bottom: 8px;
}

@media (prefers-reduced-motion: reduce) {
    .stApp::before { animation: none; }
}
</style>

<div class="tape">🚧 CRIME SCENE — DO NOT CROSS — INTERROGATION IN PROGRESS 🚧</div>
""", unsafe_allow_html=True)

st.title("🚨 AI Interrogation Room")

# ---------- CASE DATA ----------
SUSPECT_POOL = [
    {"name": "Viktor Kane", "emoji": "🕴️", "role": "Nightclub Owner"},
    {"name": "Maya Chen", "emoji": "👩‍💼", "role": "Art Dealer"},
    {"name": "Dmitri Volkov", "emoji": "🧔", "role": "Security Chief"},
    {"name": "Elena Frost", "emoji": "👩‍🔬", "role": "Forensic Analyst"},
    {"name": "Marcus Reed", "emoji": "🕵️", "role": "Private Investigator"},
    {"name": "Sofia Alvarez", "emoji": "👩‍🎤", "role": "Jazz Singer"},
]

CRIMES = [
    ("The Vanishing Diamond", "a 12-carat diamond disappeared from a locked vault at the gala"),
    ("The Poisoned Espresso", "the museum director collapsed after drinking an espresso in his office"),
    ("The Midnight Heist", "a priceless painting was cut from its frame during a blackout"),
    ("The Cipher Murmur", "a whistleblower vanished after sending a cryptic final message"),
]

MAX_QUESTIONS = 5


def new_case():
    crime_title, crime_desc = random.choice(CRIMES)
    suspects = random.sample(SUSPECT_POOL, 3)
    culprit = random.choice(suspects)["name"]
    st.session_state.case = {
        "title": crime_title,
        "desc": crime_desc,
        "suspects": suspects,
        "culprit": culprit,
    }
    st.session_state.transcripts = {s["name"]: [] for s in suspects}
    st.session_state.questions_used = 0
    st.session_state.active_suspect = suspects[0]["name"]
    st.session_state.verdict = None
    st.session_state.evidence = []


if "case" not in st.session_state:
    new_case()

case = st.session_state.case

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("### 🗂️ Case File")
    st.markdown(f"**{case['title']}**")
    st.caption(case["desc"])
    st.markdown("---")
    st.markdown(
        f'<span class="counter-pill">❓ Questions left: '
        f'{MAX_QUESTIONS - st.session_state.questions_used} / {MAX_QUESTIONS}</span>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    if st.button("🔄 New Case", use_container_width=True):
        new_case()
        st.rerun()
    st.caption("Ask 5 questions total, then accuse a suspect.")

# ---------- SUSPECT CARDS ----------
cols = st.columns(3)
for i, s in enumerate(case["suspects"]):
    with cols[i]:
        st.markdown(f"""
        <div class="suspect-card">
            <div class="suspect-emoji">{s['emoji']}</div>
            <div class="suspect-name">{s['name']}</div>
            <div class="suspect-role">{s['role'].upper()}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button(f"Interrogate {s['name'].split()[0]}", key=f"sel_{s['name']}", use_container_width=True):
            st.session_state.active_suspect = s["name"]
            st.rerun()

st.markdown("---")

# ---------- LLM CALL ----------
def ask_suspect(suspect_name, history, question):
    suspect = next(s for s in case["suspects"] if s["name"] == suspect_name)
    is_culprit = suspect_name == case["culprit"]

    if is_culprit:
        truth = (
            f"You ARE the culprit. You committed the crime: {case['desc']}. "
            "You are lying to avoid being caught. Deny everything, but if pressed "
            "hard on a specific detail, give a nervous half-truth that accidentally "
            "contradicts something you said earlier. Never confess directly."
        )
    else:
        truth = (
            f"You are INNOCENT. You did not commit the crime: {case['desc']}. "
            "Tell the truth as you know it. You may be nervous but you have nothing "
            "to hide. You can speculate about who might have done it."
        )

    system = {
        "role": "system",
        "content": (
            f"You are {suspect['name']}, the {suspect['role']}, being interrogated "
            f"about '{case['title']}'. {truth} "
            "Stay in character. Reply in 1–3 short sentences, tense and defensive. "
            "Do not narrate actions, just speak."
        ),
    }
    messages = [system] + history[-6:] + [{"role": "user", "content": question}]
    body = {"model": MODEL, "messages": messages, "stream": False}
    resp = requests.post(URL, json=body, timeout=120)
    resp.raise_for_status()
    return resp.json().get("message", {}).get("content", "...").strip()


# ---------- TRANSCRIPT PANEL ----------
active = st.session_state.active_suspect
suspect = next(s for s in case["suspects"] if s["name"] == active)
st.markdown(f"### 🎙️ Interrogating: {suspect['emoji']} {suspect['name']} — *{suspect['role']}*")

chat_box = st.container(height=320)
with chat_box:
    for turn in st.session_state.transcripts[active]:
        st.chat_message(turn["role"]).write(turn["content"])
    if not st.session_state.transcripts[active]:
        st.caption("No questions yet. Choose a question below or type your own.")

# ---------- QUESTION INPUT ----------
left, right = st.columns([3, 1])
with left:
    prompt = st.chat_input(f"Ask {suspect['name']} a question...")
with right:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("⚖️ ACCUSE", use_container_width=True, disabled=st.session_state.verdict is not None):
        st.session_state.verdict = "choosing"
        st.rerun()

if prompt and st.session_state.verdict is None:
    if st.session_state.questions_used >= MAX_QUESTIONS:
        st.warning("No questions left — you must accuse someone.")
    else:
        st.session_state.questions_used += 1
        history = st.session_state.transcripts[active]
        history.append({"role": "user", "content": prompt})
        try:
            with st.spinner("Suspect is sweating..."):
                answer = ask_suspect(active, history, prompt)
        except requests.RequestException:
            st.error(f"Model '{MODEL}' isn't ready yet. Run `ollama pull {MODEL}` in the container.")
        else:
            history.append({"role": "assistant", "content": answer})
            st.rerun()

# ---------- ACCUSATION FLOW ----------
if st.session_state.verdict == "choosing":
    st.markdown("### ⚖️ Who is the culprit?")
    c1, c2, c3 = st.columns(3)
    for i, s in enumerate(case["suspects"]):
        with [c1, c2, c3][i]:
            if st.button(f"Accuse {s['name'].split()[0]}", key=f"acc_{s['name']}", use_container_width=True):
                st.session_state.verdict = ("correct" if s["name"] == case["culprit"] else "wrong", s["name"])
                st.rerun()
    if st.button("↩️ Back to interrogation"):
        st.session_state.verdict = None
        st.rerun()

if isinstance(st.session_state.verdict, tuple):
    outcome, accused = st.session_state.verdict
    if outcome == "correct":
        st.markdown(
            f'<div class="verdict-win">✅ CASE CLOSED — {accused} was the culprit. '
            f'You nailed the {case["title"]}.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="verdict-lose">❌ WRONG ACCUSATION — {accused} was innocent. '
            f'The real culprit was {case["culprit"]} and walked free.</div>',
            unsafe_allow_html=True,
        )
    if st.button("🔄 Play a new case", use_container_width=True):
        new_case()
        st.rerun()
