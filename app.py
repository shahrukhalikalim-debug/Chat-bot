import json
import random

import requests
import streamlit as st

URL = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "qwen2.5:3b"
AVAILABLE_MODELS = ["qwen2.5:3b", "qwen2.5:7b", "qwen2.5:1.5b", "qwen2.5:0.5b"]

st.set_page_config(page_title="Galaxy AI Chatbot", page_icon="🌌", layout="wide")

# ---------- GALAXY / STARFIELD CSS ----------
st.markdown("""
<style>
/* Deep space gradient background */
.stApp {
    background:
        radial-gradient(ellipse at bottom, #1B2735 0%, #090A0F 100%),
        radial-gradient(circle at 20% 50%, #041E42 0%, transparent 55%),
        radial-gradient(circle at 80% 20%, #1565C0 0%, transparent 55%),
        radial-gradient(circle at 50% 90%, #6a1b6e 0%, transparent 60%);
    background-attachment: fixed;
}

/* Twinkling star layer */
.stApp::before {
    content: '';
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background-image:
        radial-gradient(2px 2px at 20px 30px, #fff, transparent),
        radial-gradient(2px 2px at 40px 70px, rgba(255,255,255,0.8), transparent),
        radial-gradient(1px 1px at 90px 40px, #fff, transparent),
        radial-gradient(1px 1px at 130px 80px, rgba(255,255,255,0.7), transparent),
        radial-gradient(2px 2px at 160px 120px, #fff, transparent);
    background-repeat: repeat;
    background-size: 250px 150px;
    animation: starDrift 60s linear infinite, twinkle 6s ease-in-out infinite;
    pointer-events: none;
    z-index: 0;
}

/* Second, slower star layer for depth */
.stApp::after {
    content: '';
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background-image:
        radial-gradient(1px 1px at 50px 50px, rgba(180,220,255,0.9), transparent),
        radial-gradient(1px 1px at 110px 20px, rgba(255,255,255,0.6), transparent),
        radial-gradient(2px 2px at 200px 100px, rgba(255,220,180,0.7), transparent);
    background-repeat: repeat;
    background-size: 300px 200px;
    animation: starDrift 90s linear infinite reverse;
    pointer-events: none;
    z-index: 0;
}

@keyframes starDrift {
    from { background-position: 0 0; }
    to   { background-position: 0 -300px; }
}

@keyframes twinkle {
    0%, 100% { opacity: 1; }
    50%      { opacity: 0.75; }
}

/* Shooting star */
.shooting-star {
    position: fixed;
    top: 10%;
    left: -100px;
    width: 3px;
    height: 70px;
    background: linear-gradient(45deg, #fff, transparent);
    border-radius: 50%;
    filter: drop-shadow(0 0 6px #fff);
    animation: shoot 3s ease-in forwards;
    pointer-events: none;
    z-index: 1;
}
.shooting-star:nth-child(2) {
    top: 30%;
    animation-delay: 4s;
    animation-duration: 2.5s;
}
.shooting-star:nth-child(3) {
    top: 55%;
    animation-delay: 8s;
    animation-duration: 3.5s;
}

@keyframes shoot {
    0%   { transform: translate(0, 0) rotate(45deg); opacity: 1; }
    100% { transform: translate(120vw, -40vh) rotate(45deg); opacity: 0; }
}

/* Make header/chat area transparent so galaxy shows through */
header, [data-testid="stBottom"], [data-testid="stBottom"] > div {
    background: transparent !important;
}

/* Title */
.stApp h1 {
    color: #fff;
    text-align: center;
    text-shadow: 0 0 24px #7df9ff, 0 0 48px #4a00e0;
    letter-spacing: 2px;
}

/* Chat message bubbles */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 18px;
    backdrop-filter: blur(12px);
    box-shadow: 0 4px 24px rgba(0,0,0,0.35);
    margin-bottom: 12px;
    padding: 14px;
    position: relative;
    z-index: 2;
}

/* User bubble accent */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: rgba(100,181,246,0.18);
    border-color: rgba(100,181,246,0.45);
}

/* Assistant bubble accent */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background: rgba(180,120,255,0.16);
    border-color: rgba(180,120,255,0.45);
}

/* All message text white */
.stApp [data-testid="stChatMessage"] * { color: #f5f5ff; }

/* Chat input glow */
[data-testid="stChatInput"] {
    border-radius: 24px;
    box-shadow: 0 0 24px #7df9ff66;
    background: rgba(255,255,255,0.08);
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: rgba(10, 10, 30, 0.55);
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(255,255,255,0.12);
}
[data-testid="stSidebar"] * { color: #e8e8ff; }

/* Sidebar buttons */
[data-testid="stSidebar"] button {
    background: linear-gradient(135deg, #4a00e0, #8e2de2);
    color: #fff;
    border: none;
    border-radius: 14px;
    padding: 10px;
    font-weight: 600;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stSidebar"] button:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 18px #7df9ffaa;
}

/* Selectbox */
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: rgba(255,255,255,0.10);
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.25);
}

/* Respect reduced motion */
@media (prefers-reduced-motion: reduce) {
    .stApp::before, .stApp::after, .shooting-star { animation: none; }
}
</style>

<!-- Shooting star elements -->
<div class="shooting-star"></div>
<div class="shooting-star"></div>
<div class="shooting-star"></div>
""", unsafe_allow_html=True)

st.title("🌌 Galaxy AI Chatbot")

# ---------- SESSION STATE ----------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "model" not in st.session_state:
    st.session_state.model = DEFAULT_MODEL

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("### ⚙️ Controls")

    st.session_state.model = st.selectbox(
        "Model",
        AVAILABLE_MODELS,
        index=AVAILABLE_MODELS.index(st.session_state.model),
        help="Larger models give stronger answers but need more RAM/VRAM and time.",
    )

    if st.button("🆕 New chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.caption(f"Active model: **{st.session_state.model}**")
    st.caption(f"Messages: {len(st.session_state.messages)}")

# ---------- RENDER HISTORY ----------
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])


# ---------- MODEL STREAMING ----------
def reply():
    system = {
        "role": "system",
        "content": (
            "You are a helpful, knowledgeable assistant. "
            "Give clear, accurate answers. Keep them reasonably short unless "
            "the user asks for detail."
        ),
    }
    body = {
        "model": st.session_state.model,
        "messages": [system] + st.session_state.messages[-10:],
        "stream": True,
    }
    with requests.post(URL, json=body, stream=True, timeout=300) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if line:
                yield json.loads(line).get("message", {}).get("content", "")


# ---------- CHAT INPUT ----------
if prompt := st.chat_input("Ask me anything about the universe..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(reply())
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except requests.RequestException as e:
            st.session_state.messages.pop()
            st.error(
                f"Model '{st.session_state.model}' isn't ready yet. "
                "If you just switched models, run `ollama pull "
                f"{st.session_state.model}` inside the container, wait a minute, "
                "then send your message again."
            )
        except Exception as e:
            st.session_state.messages.pop()
            st.error(f"Something went wrong: {e}")
