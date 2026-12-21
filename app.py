import json

import requests
import streamlit as st

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:3b"

st.set_page_config(page_title="Galaxy AI Chatbot", page_icon="🌌", layout="wide")

# ---------- GALAXY / STARFIELD CSS ----------
st.markdown("""
<style>
/* Deep space background */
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
    top: 35%;
    animation-delay: 4s;
    animation-duration: 2.5s;
}

@keyframes shoot {
    0%   { transform: translate(0, 0) rotate(45deg); opacity: 1; }
    100% { transform: translate(120vw, -40vh) rotate(45deg); opacity: 0; }
}

/* Transparent header and bottom bar */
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

/* Chat bubbles */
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

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: rgba(100,181,246,0.18);
    border-color: rgba(100,181,246,0.45);
}

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background: rgba(180,120,255,0.16);
    border-color: rgba(180,120,255,0.45);
}

.stApp [data-testid="stChatMessage"] * { color: #f5f5ff; }

/* Chat input */
[data-testid="stChatInput"] {
    border-radius: 24px;
    box-shadow: 0 0 24px #7df9ff66;
    background: rgba(255,255,255,0.08);
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(10, 10, 30, 0.55);
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(255,255,255,0.12);
}
[data-testid="stSidebar"] * { color: #e8e8ff; }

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

@media (prefers-reduced-motion: reduce) {
    .stApp::before, .shooting-star { animation: none; }
}
</style>

<div class="shooting-star"></div>
<div class="shooting-star"></div>
""", unsafe_allow_html=True)

st.title("🌌 Galaxy AI Chatbot")

# ---------- STATE ----------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("### ⚙️ Controls")
    if st.button("🆕 New chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.markdown("---")
    st.caption(f"Model: **{MODEL}**")
    st.caption(f"Messages: {len(st.session_state.messages)}")

# ---------- RENDER HISTORY ----------
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])


# ---------- STREAM ----------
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
        "model": MODEL,
        "messages": [system] + st.session_state.messages[-10:],
        "stream": True,
    }
    with requests.post(URL, json=body, stream=True, timeout=300) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if line:
                yield json.loads(line).get("message", {}).get("content", "")


# ---------- INPUT ----------
if prompt := st.chat_input("Ask me anything about the universe..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(reply())
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except requests.RequestException:
            st.session_state.messages.pop()
            st.error(
                f"Model '{MODEL}' isn't ready yet. Run `ollama pull {MODEL}` "
                "inside the container, wait a minute, and try again."
            )
