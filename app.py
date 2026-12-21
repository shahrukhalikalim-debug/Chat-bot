import json
import random

import requests
import streamlit as st

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:1.5b"  # Fast on CPU. Change to "qwen2.5:0.5b" for max speed.

st.set_page_config(page_title="Interrogation Room", page_icon="🚨", layout="wide")

# ---------- NEON CRIME SCENE CSS ----------
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 50% 0%, #2a0a0a 0%, #0a0a0f 60%),
        linear-gradient(180deg, #12060a 0%, #050508 100%);
    background-attachment: fixed;
}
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
.stApp h1 {
    color: #fff;
    text-align: center;
    text-shadow: 0 0 10px #ff2a2a, 0 0 30px #ff2a2a, 0 0 60px #ff6b6b;
    letter-spacing: 3px;
    font-weight: 800;
    margin-bottom: 4px;
}
.tape {
    text-align: center;
    font-weight: 900;
    letter-spacing: 4px;
    color: #111;
    background: repeating-linear-gradient(45deg, #ffd700, #ffd700 20px, #111 20px, #111 40px);
    padding: 5px 0;
    border-radius: 6px;
    box-shadow: 0 0 24px #ffd70088;
    margin-bottom: 10px;
    font-size: 0.8rem;
}
.suspect-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,80,80,0.35);
    border-radius: 14px;
    padding: 12px;
    text-align: center;
    backdrop-filter: blur(10px);
    box-shadow: 0 0 16px rgba(255,42,42,0.15);
    margin-bottom: 6px;
}
.suspect-emoji { font-size: 2rem; }
.suspect-name { color: #fff; font-weight: 700; margin-top: 2px; font-size: 1rem; }
.suspect-role { color: #ffb3b3; font-size: 0.75rem; letter-spacing: 1px; }
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,80,80,0.25);
    border-radius: 14px;
    backdrop-filter: blur(10px);
    margin-bottom: 8px;
    padding: 10px;
}
.stApp [data-testid="stChatMessage"] * { color: #f5f5ff; }
.stButton > button {
    background: linear-gradient(135deg, #8b0000, #ff2a2a);
    color: #fff;
    border: 1px solid #ff6b6b;
    border-radius: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    box-shadow: 0 0 14px rgba(255,42,42,0.35);
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 22px rgba(255,42,42,0.75);
    border-color: #fff;
}
[data-testid="stSidebar"] {
    background: rgba(15, 5, 8, 0.7);
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(255,60,60,0.25);
}
[data-testid="stSidebar"] * { color: #ffe5e5; }
[data-testid="stChatInput"] {
    border-radius: 20px;
    box-shadow: 0 0 18px #ff2a2a66;
    background: rgba(255,255,255,0.08);
}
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
</style>
<div class="tape">🚧 CRIME SCENE — DO NOT CROSS — INTERROGATION IN PROGRESS 🚧</div>
""", unsafe_allow_html=True)

st.title("🚨 AI Interrogation Room")

# ---------- LIMITLESS PROCEDURAL CASE POOLS ----------
FIRST_NAMES = ["Viktor", "Maya", "Dmitri", "Elena", "Marcus", "Sofia", "Elias", "Nadia", "Haruto", "Clara", "Rafael", "Zara", "Lukas", "Amara", "Finn", "Priya", "Mateo", "Yuki", "Omar", "Tessa"]
LAST_NAMES = ["Kane", "Chen", "Volkov", "Frost", "Reed", "Alvarez", "Vance", "Kovacs", "Sato", "Moreau", "Castillo", "Okafor", "Lindqvist", "Desai", "Sullivan", "Nakamura", "Haddad", "Novak", "Sterling", "Reyes"]
ROLES = ["Nightclub Owner", "Art Dealer", "Security Chief", "Forensic Analyst", "Private Investigator", "Jazz Singer", "Museum Curator", "Corrupt Politician", "Tech Billionaire", "Underground Broker", "Celebrity Chef", "Airline Pilot", "Card Counter", "Toxicologist", "Insurance Adjuster", "Disgraced Professor", "Bodyguard", "Luxury Realtor", "Anonymous Blogger", "Clockmaker"]
EMOJIS = ["🕴️", "👩‍💼", "🧔", "👩‍🔬", "🕵️", "👩‍🎤", "🧑‍🎨", "🤵", "👩‍✈️", "🧑‍🍳", "👩‍⚖️", "🧑‍💻", "👨‍🔧", "👩‍🏫", "🧑‍🚀", "👨‍🎨", "👩‍💻", "🧑‍🔬", "👩‍💼", "🧑‍🎤"]
QUIRKS = ["checks the door constantly", "taps fingers nervously", "speaks in short clipped sentences", "refuses to make eye contact", "smiles at the wrong moments", "keeps adjusting their watch", "sounds overly rehearsed", "keeps blaming the victim"]

LOCATIONS = ["the Grand Gala Vault", "the Rooftop Conservatory", "the Midnight Jazz Club", "the Harbor Warehouse", "the Museum East Wing", "a Locked Penthouse", "the Underground Casino", "the Botanical Greenhouse", "a Luxury Yacht", "the Old Clocktower", "the Airport Lounge", "the Hotel Presidential Suite", "the Private Laboratory", "the Opera Balcony", "the Alpine Cabin"]
ITEMS = [
    ("a 12-carat diamond", "vanished from a locked display case"),
    ("a lethal vial of cyanide", "was swapped into the victim's drink"),
    ("a priceless Vermeer painting", "was sliced out of its frame during a blackout"),
    ("a classified encryption key", "was copied from an isolated server"),
    ("a forged diplomatic passport", "was planted in the victim's coat"),
    ("a master vault key", "was stolen from the security chief's desk"),
    ("a poisoned espresso cup", "was left beside the collapsed director"),
    ("a rare Fabergé egg", "was lifted during the charity auction"),
    ("a murder weapon with wiped prints", "was hidden behind the velvet curtain"),
    ("a shredded confession note", "was found half-burned in the fireplace"),
    ("a stolen racehorse trophy", "was broken open to hide microfilm"),
    ("an antique golden dagger", "was left on the balcony rail"),
    ("a briefcase of bearer bonds", "disappeared between the elevator and lobby"),
    ("a secret recording device", "was found taped under the boardroom table"),
    ("a stolen prototype chip", "was smuggled out in a champagne bucket"),
    ("a forged autopsy report", "was rushed into the case file"),
    ("a rare bottle of vintage wine", "was laced with a sedative"),
    ("a stolen security keycard", "was cloned at 2:14 AM"),
    ("a ransom note written in cipher", "was pinned to the victim's door"),
    ("a missing witness's diary", "was found torn in the archive room"),
]

MAX_QUESTIONS = 5


def make_case():
    loc = random.choice(LOCATIONS)
    item, action = random.choice(ITEMS)
    crime_title = f"The {loc.replace('the ', '').title()} Incident"
    crime_desc = f"At {loc}, {item} {action}."

    num_suspects = random.choice([3, 3, 4])
    used_names = set()
    suspects = []
    while len(suspects) < num_suspects:
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        if name in used_names:
            continue
        used_names.add(name)
        suspects.append({
            "name": name,
            "emoji": random.choice(EMOJIS),
            "role": random.choice(ROLES),
            "quirk": random.choice(QUIRKS),
        })

    culprit = random.choice(suspects)["name"]
    st.session_state.case = {
        "title": crime_title,
        "desc": crime_desc,
        "location": loc,
        "suspects": suspects,
        "culprit": culprit,
    }
    st.session_state.transcripts = {s["name"]: [] for s in suspects}
    st.session_state.questions_used = 0
    st.session_state.active_suspect = suspects[0]["name"]
    st.session_state.verdict = None


if "case" not in st.session_state:
    make_case()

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
    if st.button("🔄 New Random Case", use_container_width=True):
        make_case()
        st.rerun()
    st.caption("Every click generates a brand-new crime, suspects, and culprit.")

# ---------- SUSPECT CARDS (COMPACT) ----------
suspects = case["suspects"]
cols = st.columns(len(suspects))
for i, s in enumerate(suspects):
    with cols[i]:
        active_border = "border-color:#ff2a2a; box-shadow:0 0 22px #ff2a2a88;" if s["name"] == st.session_state.active_suspect else ""
        st.markdown(f"""
        <div class="suspect-card" style="{active_border}">
            <div class="suspect-emoji">{s['emoji']}</div>
            <div class="suspect-name">{s['name']}</div>
            <div class="suspect-role">{s['role'].upper()}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button(f"Talk to {s['name'].split()[0]}", key=f"sel_{s['name']}", use_container_width=True):
            st.session_state.active_suspect = s["name"]
            st.rerun()

st.markdown("---")

# ---------- LLM CALL (FAST STREAMING) ----------
def ask_suspect(suspect_name, history, question):
    suspect = next(s for s in suspects if s["name"] == suspect_name)
    is_culprit = suspect_name == case["culprit"]

    if is_culprit:
        truth = (
            f"You ARE the culprit. You committed the crime at {case['location']}: {case['desc']}. "
            "Deny everything, but get nervous and contradictory if pressed on specific details. Never confess directly."
        )
    else:
        truth = (
            f"You are INNOCENT. You did not commit the crime at {case['location']}: {case['desc']}. "
            "Answer truthfully from your perspective and speculate about others."
        )

    system = {
        "role": "system",
        "content": (
            f"You are {suspect['name']}, a {suspect['role']} who {suspect['quirk']}. "
            f"Interrogated about '{case['title']}'. {truth} "
            "Reply in 1-2 short sentences, tense and defensive. Speak only dialogue."
        ),
    }
    messages = [system] + history[-3:] + [{"role": "user", "content": question}]
    body = {
        "model": MODEL,
        "messages": messages,
        "stream": True,
        "options": {"num_predict": 65, "temperature": 0.7},
    }
    with requests.post(URL, json=body, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        for line in resp.iter_lines():
            if line:
                yield json.loads(line).get("message", {}).get("content", "")


# ---------- INTERROGATION PANEL (HIGHER UP, COMPACT) ----------
active = st.session_state.active_suspect
suspect = next(s for s in suspects if s["name"] == active)
st.markdown(f"#### 🎙️ Interrogating: {suspect['emoji']} {suspect['name']} — *{suspect['role']}* ({suspect['quirk']})")

chat_box = st.container()
with chat_box:
    for turn in st.session_state.transcripts[active]:
        st.chat_message(turn["role"]).write(turn["content"])
    if not st.session_state.transcripts[active]:
        st.caption("No questions yet. Ask something or accuse when ready.")

# Put input and accuse side-by-side right above the fold
left, right = st.columns([4, 1])
with left:
    prompt = st.chat_input(f"Ask {suspect['name']} a question...")
with right:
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
            with st.chat_message("assistant"):
                answer = st.write_stream(ask_suspect(active, history, prompt))
            history.append({"role": "assistant", "content": answer})
            st.rerun()
        except requests.RequestException:
            st.error(f"Model '{MODEL}' isn't ready yet. Run `ollama pull {MODEL}` in the container.")

# ---------- ACCUSATION FLOW ----------
if st.session_state.verdict == "choosing":
    st.markdown("#### ⚖️ Who is the culprit?")
    acc_cols = st.columns(len(suspects))
    for i, s in enumerate(suspects):
        with acc_cols[i]:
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
            f'You cracked {case["title"]}.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="verdict-lose">❌ WRONG ACCUSATION — {accused} was innocent. '
            f'The real culprit was {case["culprit"]} and walked free.</div>',
            unsafe_allow_html=True,
        )
    if st.button("🔄 Generate New Case", use_container_width=True):
        make_case()
        st.rerun()
