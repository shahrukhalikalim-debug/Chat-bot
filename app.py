import json

import requests
import streamlit as st

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:0.5b"

st.set_page_config(page_title="My AI Chatbot", page_icon="💬")

st.markdown("""
<style>
.stApp { background: linear-gradient(-45deg, #12063a, #3b1d8f, #0b4f7a, #6a1b6e);
         background-size: 400% 400%; animation: flow 18s ease infinite; }
@keyframes flow { 0%, 100% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } }
.orbs { position: fixed; inset: 0; overflow: hidden; pointer-events: none; }
.orbs span { position: absolute; bottom: -160px; border-radius: 50%;
             background: radial-gradient(circle at 30% 30%, #ffffff66, #7df9ff14 70%);
             animation: rise linear infinite; }
@keyframes rise { to { transform: translate(60px, -120vh) rotate(360deg); } }
header, [data-testid="stBottom"], [data-testid="stBottom"] > div { background: transparent !important; }
.stApp h1, .stApp [data-testid="stChatMessage"] * { color: #fff; }
.stApp h1 { text-align: center; text-shadow: 0 0 24px #7df9ff; }
[data-testid="stChatMessage"] { background: #ffffff1c; border: 1px solid #ffffff30;
             border-radius: 18px; backdrop-filter: blur(10px); }
[data-testid="stChatInput"] { border-radius: 24px; box-shadow: 0 0 24px #7df9ff66; }
@media (prefers-reduced-motion: reduce) { .stApp, .orbs span { animation: none; } }
</style>
""", unsafe_allow_html=True)

orbs = "".join(
    f'<span style="left:{left}%;width:{size}px;height:{size}px;'
    f'animation-duration:{time}s;animation-delay:-{delay}s"></span>'
    for left, size, time, delay in [
        (5, 90, 22, 3), (18, 40, 16, 9), (32, 130, 30, 14), (47, 30, 13, 2),
        (60, 70, 20, 11), (73, 110, 26, 6), (85, 50, 17, 13), (94, 80, 24, 19)]
)
st.markdown(f'<div class="orbs">{orbs}</div>', unsafe_allow_html=True)
st.title("💬 My AI Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("New chat"):
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])


def reply():
    system = {"role": "system", "content": "You are a helpful assistant. Keep answers short."}
    body = {"model": MODEL, "messages": [system] + st.session_state.messages[-10:]}
    with requests.post(URL, json=body, stream=True, timeout=300) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if line:
                yield json.loads(line).get("message", {}).get("content", "")


if prompt := st.chat_input("Ask me anything"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(reply())
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except requests.RequestException:
            st.session_state.messages.pop()
            st.error("The model isn't ready yet. Wait a minute and send your message again.")
