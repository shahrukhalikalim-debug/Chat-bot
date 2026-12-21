import json
import random

import requests
import streamlit as st

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:1.5b"

st.set_page_config(page_title="Interrogation Room", page_icon="🚨", layout="wide")

# ---------- NEON CRIME SCENE CSS (PULSATING MULTI-SHADE RED) ----------
st.markdown("""
<style>
/* Animated multi-shade red border & glow */
@keyframes redShadePulse {
    0% {
        border-color: #ff1e1e;
        box-shadow: 0 0 10px rgba(255, 30, 30, 0.45), inset 0 0 8px rgba(255, 30, 30, 0.15);
    }
    25% {
        border-color: #ff5252;
        box-shadow: 0 0 22px rgba(255, 82, 82, 0.85), inset 0 0 14px rgba(255, 82, 82, 0.25);
    }
    50% {
        border-color: #b30000;
        box-shadow: 0 0 12px rgba(179, 0, 0, 0.65), inset 0 0 8px rgba(179, 0, 0, 0.2);
    }
    75% {
        border-color: #ff3333;
        box-shadow: 0 0 26px rgba(255, 51, 51, 0.95), inset 0 0 16px rgba(255, 51, 51, 0.3);
    }
    100% {
        border-color: #ff1e1e;
        box-shadow: 0 0 10px rgba(255, 30, 30, 0.45), inset 0 0 8px rgba(255, 30, 30, 0.15);
    }
}

@keyframes topBarShade {
    0%, 100% {
        background: linear-gradient(90deg, transparent, #b30000, #ff2a2a, #b30000, transparent);
        box-shadow: 0 0 25px #ff1e1e, 0 0 55px #b30000;
        opacity: 0.65;
    }
    50% {
        background: linear-gradient(90deg, transparent, #ff3333, #ff7b7b, #ff3333, transparent);
        box-shadow: 0 0 40px #ff5252, 0 0 80px #ff2a2a;
        opacity: 1;
    }
}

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
    animation: topBarShade 2.4s ease-in-out infinite;
    z-index: 999;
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
    text-shadow: 0 0 10px #ff2a2a, 0 0 30px #b30000, 0 0 60px #ff6b6b;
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

/* Suspect plates with pulsating multi-shade red border */
.suspect-card {
    background: rgba(255,255,255,0.04);
    border: 2px solid #ff2a2a;
    border-radius: 14px;
    padding: 12px;
    text-align: center;
    backdrop-filter: blur(10px);
    animation: redShadePulse 3s ease-in-out infinite;
    margin-bottom: 6px;
}
.suspect-card.active-suspect {
    background: rgba(255, 40, 40, 0.14);
    border-width: 2.5px;
    animation: redShadePulse 1.8s ease-in-out infinite;
}
.suspect-emoji { font-size: 2rem; }
.suspect-name { color: #fff; font-weight: 700; margin-top: 2px; font-size: 1rem; }
.suspect-role { color: #ffb3b3; font-size: 0.75rem; letter-spacing: 1px; }

[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,80,80,0.3);
    border-radius: 14px;
    backdrop-filter: blur(10px);
    margin-bottom: 8px;
    padding: 10px;
}
.stApp [data-testid="stChatMessage"] * { color: #f5f5ff; }
.stButton > button {
    background: linear-gradient(135deg, #7a0000, #ff2a2a);
    color: #fff;
    border: 1px solid #ff6b6b;
    border-radius: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    box-shadow: 0 0 14px rgba(255,42,42,0.35);
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 22px rgba(255,82,82,0.85);
    border-color: #fff;
}
[data-testid="stSidebar"] {
    background: rgba(15, 5, 8, 0.72);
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
    animation: redShadePulse 3s ease-in-out infinite;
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

FIXED_QUESTIONS = 5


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
if "custom_limit_toggle" not in st.session_state:
    st.session_state.custom_limit_toggle = False
if "custom_question_limit" not in st.session_state:
    st.session_state.custom_question_limit = FIXED_QUESTIONS

case = st.session_state.case

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("### 🗂️ Case File")
    st.markdown(f"**{case['title']}**")
    st.caption(case["desc"])
    st.markdown("---")

    # Toggle for Fixed vs Custom question limit
    st.markdown("### ⚙️ Question Limit")
    use_custom = st.toggle("Use custom question limit", key="custom_limit_toggle")

    if use_custom:
        max_questions = st.slider(
            "Number of questions allowed:",
            min_value=3,
            max_value=20,
            value=st.session_state.custom_question_limit,
            step=1,
        )
        st.session_state.custom_question_limit = max_questions
    else:
        max_questions = FIXED_QUESTIONS
        st.caption(f"Fixed limit active: **{FIXED_QUESTIONS} questions**")

    remaining = max(0, max_questions - st.session_state.questions_used)
    st.markdown(
        f'<span class="counter-pill">❓ Questions left: '
        f'{remaining} / {max_questions}</span>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    if st.button("🔄 New Random Case", use_container_width=True):
        make_case()
        st.rerun()
    st.caption("Every click generates a brand-new crime, suspects, and culprit.")

# ---------- SUSPECT PLATES ----------
suspects = case["suspects"]
cols = st.columns(len(suspects))
for i, s in enumerate(suspects):
    with cols[i]:
        active_cls = "active-suspect" if s["name"] == st.session_state.active_suspect else ""
        st.markdown(f"""
        <div class="suspect-card {active_cls}">
            <div class="suspect-emoji">{s['emoji']}</div>
            <div class="suspect-name">{s['name']}</div>
            <div class="suspect-role">{s['role'].upper()}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button(f"Talk to {s['name'].split()[0]}", key=f"sel_{s['name']}", use_container_width=True):
            st.session_state.active_suspect = s["name"]
            st.rerun()

st.markdown("---")


# ---------- LLM CALL ----------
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


# ---------- INTERROGATION PANEL ----------
active = st.session_state.active_suspect
suspect = next(s for s in suspects if s["name"] == active)
st.markdown(f"#### 🎙️ Interrogating: {suspect['emoji']} {suspect['name']} — *{suspect['role']}* ({suspect['quirk']})")

chat_box = st.container()
with chat_box:
    for turn in st.session_state.transcripts[active]:
        st.chat_message(turn["role"]).write(turn["content"])
    if not st.session_state.transcripts[active]:
        st.caption("No questions yet. Ask something or accuse when ready.")

left, right = st.columns([4, 1])
with left:
    prompt = st.chat_input(f"Ask {suspect['name']} a question...")
with right:
    if st.button("⚖️ ACCUSE", use_container_width=True, disabled=st.session_state.verdict is not None):
        st.session_state.verdict = "choosing"
        st.rerun()

if prompt and st.session_state.verdict is None:
    if st.session_state.questions_used >= max_questions:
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
