import json
import random

import requests
import streamlit as st

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:1.5b"

st.set_page_config(page_title="Interrogation Room", page_icon="🚨", layout="wide")

st.markdown("""
<style>
@keyframes redShadePulse {
    0% { border-color: #ff1e1e; box-shadow: 0 0 10px rgba(255,30,30,0.45), inset 0 0 8px rgba(255,30,30,0.15); }
    25% { border-color: #ff5252; box-shadow: 0 0 22px rgba(255,82,82,0.85), inset 0 0 14px rgba(255,82,82,0.25); }
    50% { border-color: #b30000; box-shadow: 0 0 12px rgba(179,0,0,0.65), inset 0 0 8px rgba(179,0,0,0.2); }
    75% { border-color: #ff3333; box-shadow: 0 0 26px rgba(255,51,51,0.95), inset 0 0 16px rgba(255,51,51,0.3); }
    100% { border-color: #ff1e1e; box-shadow: 0 0 10px rgba(255,30,30,0.45), inset 0 0 8px rgba(255,30,30,0.15); }
}

@keyframes avatarGlowPulse {
    0%, 100% { box-shadow: 0 0 12px var(--glow-a), 0 0 24px var(--glow-b); border-color: var(--glow-a); }
    50% { box-shadow: 0 0 22px var(--glow-b), 0 0 44px var(--glow-a); border-color: var(--glow-b); }
}

@keyframes topBarShade {
    0%, 100% { background: linear-gradient(90deg, transparent, #b30000, #ff2a2a, #b30000, transparent); box-shadow: 0 0 25px #ff1e1e, 0 0 55px #b30000; opacity: 0.65; }
    50% { background: linear-gradient(90deg, transparent, #ff3333, #ff7b7b, #ff3333, transparent); box-shadow: 0 0 40px #ff5252, 0 0 80px #ff2a2a; opacity: 1; }
}

.stApp {
    background: radial-gradient(circle at 50% 0%, #2a0a0a 0%, #0a0a0f 60%), linear-gradient(180deg, #12060a 0%, #050508 100%);
    background-attachment: fixed;
}
.stApp::before {
    content: ''; position: fixed; top: 0; left: 0; right: 0; height: 4px;
    animation: topBarShade 2.4s ease-in-out infinite; z-index: 999;
}
.stApp::after {
    content: ''; position: fixed; inset: 0;
    background-image: linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px);
    background-size: 40px 40px; pointer-events: none; z-index: 0;
}
header, [data-testid="stBottom"], [data-testid="stBottom"] > div { background: transparent !important; }
.stApp h1 {
    color: #fff; text-align: center;
    text-shadow: 0 0 10px #ff2a2a, 0 0 30px #b30000, 0 0 60px #ff6b6b;
    letter-spacing: 3px; font-weight: 800; margin-bottom: 4px;
}
.tape {
    text-align: center; font-weight: 900; letter-spacing: 4px; color: #111;
    background: repeating-linear-gradient(45deg, #ffd700, #ffd700 20px, #111 20px, #111 40px);
    padding: 6px 0; border-radius: 6px; box-shadow: 0 0 24px #ffd70088; margin-bottom: 12px; font-size: 0.85rem;
}

/* Prominent Case File card in main view */
.case-file-card {
    background: linear-gradient(135deg, rgba(45, 8, 12, 0.92), rgba(20, 4, 8, 0.95));
    border: 2px solid #ff2a2a;
    border-radius: 16px;
    padding: 18px 24px;
    margin: 8px 0 14px 0;
    box-shadow: 0 0 26px rgba(255, 42, 42, 0.45), inset 0 0 18px rgba(255, 42, 42, 0.15);
    animation: redShadePulse 3.2s ease-in-out infinite;
}
.case-file-label {
    color: #ff9b9b;
    font-size: 0.85rem;
    font-weight: 800;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.case-file-title {
    color: #ffffff;
    font-size: 1.65rem;
    font-weight: 900;
    letter-spacing: 1px;
    text-shadow: 0 0 12px #ff4d4d;
    margin-bottom: 6px;
}
.case-file-desc {
    color: #ffe2e2;
    font-size: 1.08rem;
    font-weight: 600;
    line-height: 1.45;
}

.suspect-card {
    background: rgba(255,255,255,0.04); border: 2px solid #ff2a2a; border-radius: 14px;
    padding: 10px 12px; text-align: center; backdrop-filter: blur(10px);
    animation: redShadePulse 3s ease-in-out infinite; margin-bottom: 6px;
}
.suspect-card.active-suspect {
    background: rgba(255, 40, 40, 0.18); border-width: 2.5px; animation: redShadePulse 1.8s ease-in-out infinite;
}
.suspect-avatar {
    width: 82px; height: 82px; margin: 0 auto 6px auto; border-radius: 50%; overflow: hidden;
    border: 2.5px solid var(--glow-a, #ff4d4d); --glow-a: #ff4d4d; --glow-b: #ff9b9b;
    animation: avatarGlowPulse 2.6s ease-in-out infinite; background: #14080c;
}
.suspect-avatar svg { width: 100%; height: 100%; display: block; }
.suspect-name { color: #fff; font-weight: 800; margin-top: 2px; font-size: 1rem; }
.suspect-role { color: #ffb3b3; font-size: 0.75rem; font-weight: 700; letter-spacing: 1px; }
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.06); border: 1px solid rgba(255,80,80,0.3);
    border-radius: 14px; backdrop-filter: blur(10px); margin-bottom: 8px; padding: 10px;
}
.stApp [data-testid="stChatMessage"] * { color: #f5f5ff; }
.stButton > button {
    background: linear-gradient(135deg, #7a0000, #ff2a2a); color: #fff;
    border: 1.5px solid #ff6b6b; border-radius: 10px; font-weight: 800; letter-spacing: 1px;
    box-shadow: 0 0 14px rgba(255,42,42,0.35);
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 0 24px rgba(255,82,82,0.95); border-color: #fff; }
[data-testid="stSidebar"] { background: rgba(15, 5, 8, 0.72); backdrop-filter: blur(14px); border-right: 1px solid rgba(255,60,60,0.25); }
[data-testid="stSidebar"] * { color: #ffe5e5; }
[data-testid="stChatInput"] { border-radius: 20px; box-shadow: 0 0 18px #ff2a2a66; background: rgba(255,255,255,0.08); }
.verdict-win {
    background: linear-gradient(135deg, #0b3d2e, #0f9b6c); border: 2px solid #2eff9e;
    box-shadow: 0 0 30px #2eff9e88; border-radius: 16px; padding: 20px; text-align: center;
    color: #fff; font-weight: 800; letter-spacing: 2px;
}
.verdict-lose {
    background: linear-gradient(135deg, #3d0b0b, #9b0f0f); border: 2px solid #ff2a2a;
    box-shadow: 0 0 30px #ff2a2a88; border-radius: 16px; padding: 20px; text-align: center;
    color: #fff; font-weight: 800; letter-spacing: 2px;
}
.counter-pill {
    display: inline-block; padding: 7px 18px; border-radius: 999px;
    background: rgba(255,42,42,0.22); border: 1.5px solid #ff2a2a; color: #ffd1d1;
    font-weight: 800; font-size: 1.05rem; box-shadow: 0 0 16px #ff2a2a77;
    animation: redShadePulse 3s ease-in-out infinite;
}
.hint-box {
    background: rgba(255, 215, 0, 0.10); border: 1.5px dashed #ffd700; border-radius: 12px;
    padding: 12px 16px; color: #fff0b3; font-size: 1.02rem; font-weight: 600;
    margin: 8px 0; box-shadow: 0 0 16px rgba(255, 215, 0, 0.25);
}

/* Make the primary New Case button extra prominent */
div[data-testid="stButton"] button[kind="primary"] {
    background: linear-gradient(135deg, #ff1e1e, #ff7b00, #ff2a6d);
    border: 2px solid #fff;
    font-size: 1.05rem;
    padding: 0.65rem 1.2rem;
    box-shadow: 0 0 26px rgba(255, 42, 42, 0.85), 0 0 48px rgba(255, 123, 0, 0.45);
}
</style>
<div class="tape">🚧 CRIME SCENE — DO NOT CROSS — INTERROGATION IN PROGRESS 🚧</div>
""", unsafe_allow_html=True)

st.title("🚨 AI Interrogation Room")

FIRST_NAMES = ["Viktor", "Maya", "Dmitri", "Elena", "Marcus", "Sofia", "Elias", "Nadia", "Haruto", "Clara", "Rafael", "Zara", "Lukas", "Amara", "Finn", "Priya", "Mateo", "Yuki", "Omar", "Tessa"]
LAST_NAMES = ["Kane", "Chen", "Volkov", "Frost", "Reed", "Alvarez", "Vance", "Kovacs", "Sato", "Moreau", "Castillo", "Okafor", "Lindqvist", "Desai", "Sullivan", "Nakamura", "Haddad", "Novak", "Sterling", "Reyes"]
ROLES = ["Nightclub Owner", "Art Dealer", "Security Chief", "Forensic Analyst", "Private Investigator", "Jazz Singer", "Museum Curator", "Corrupt Politician", "Tech Billionaire", "Underground Broker", "Celebrity Chef", "Airline Pilot", "Card Counter", "Toxicologist", "Insurance Adjuster", "Disgraced Professor", "Bodyguard", "Luxury Realtor", "Anonymous Blogger", "Clockmaker"]
QUIRKS = ["checks the door constantly", "taps fingers nervously", "speaks in short clipped sentences", "refuses to make eye contact", "smiles at the wrong moments", "keeps adjusting their watch", "sounds overly rehearsed", "keeps blaming others"]
ALIBIS = [
    "was on a phone call with their lawyer until midnight",
    "was smoking by the service entrance during the blackout",
    "was arguing with the concierge in the lobby",
    "was reviewing security logs in the back office",
    "was pouring drinks behind the bar when the lights flickered",
    "was fixing a jammed locker in the staff room",
]

AVATAR_PALETTES = [
    ("#ff4d4d", "#ff9b9b", "#2b0b12", "#ffd1d1"),
    ("#ff7b00", "#ffc266", "#2b150b", "#ffe0c2"),
    ("#d90429", "#ff758f", "#1a0a10", "#ffb3c1"),
    ("#ff2a6d", "#ff99c2", "#200814", "#ffc2d4"),
    ("#9d4edd", "#c77dff", "#160824", "#e0c2ff"),
    ("#00b4d8", "#90e0ef", "#071c24", "#caf0f8"),
    ("#00f5d4", "#80ffdb", "#06201c", "#d8fff8"),
    ("#ffd700", "#fff07c", "#241d05", "#fff6cc"),
    ("#38b000", "#80ed99", "#0b1f07", "#d8f3dc"),
    ("#ff5400", "#ff9f1c", "#240e05", "#ffe5d9"),
]

HAIR_STYLES = [
    '<path d="M16 28 C22 14, 58 14, 64 28 L70 30 C70 33, 10 33, 10 30 Z" fill="{accent}"/>',
    '<path d="M20 28 C24 12, 56 12, 60 28 C52 21, 28 21, 20 28 Z" fill="{accent}"/>',
    '<path d="M18 34 C18 10, 62 10, 62 34 L66 60 L14 60 Z" fill="{accent}" opacity="0.5"/>',
    '<path d="M20 38 C20 14, 60 14, 60 38" fill="none" stroke="{accent}" stroke-width="4"/>',
    '<path d="M18 46 C18 12, 62 12, 62 46 L58 56 L22 56 Z" fill="{accent}"/>',
    '<path d="M18 30 Q40 6 62 30 L60 36 Q40 18 20 36 Z" fill="{accent}"/>',
    '<rect x="20" y="14" width="40" height="14" rx="7" fill="{accent}"/>',
    '<path d="M16 36 Q40 8 64 36 L64 40 L16 40 Z" fill="{accent}"/>',
    '<path d="M24 24 Q40 10 56 24 L60 34 L20 34 Z" fill="{accent}"/>',
    '<path d="M22 28 C28 14, 52 14, 58 28 L58 34 L22 34 Z" fill="{accent}"/>',
    '<path d="M18 28 L62 28 L66 36 L14 36 Z" fill="{accent}"/>',
    '<path d="M20 36 C20 12, 60 12, 60 36" fill="none" stroke="{accent}" stroke-width="5"/>',
    '<path d="M18 40 C18 18, 62 18, 62 40 L62 58 L18 58 Z" fill="{accent}" opacity="0.4"/>',
    '<path d="M22 20 Q40 14 58 20 L62 30 L18 30 Z" fill="{accent}"/>',
    '<circle cx="40" cy="16" r="8" fill="{accent}"/><rect x="22" y="20" width="36" height="8" rx="4" fill="{accent}"/>',
]

FACE_FEATURES = [
    '',
    '<circle cx="34" cy="43" r="5" fill="none" stroke="{accent}" stroke-width="2"/><circle cx="46" cy="43" r="5" fill="none" stroke="{accent}" stroke-width="2"/><line x1="39" y1="43" x2="41" y2="43" stroke="{accent}" stroke-width="2"/>',
    '<rect x="31" y="40" width="8" height="5" rx="1.5" fill="{accent}"/><rect x="41" y="40" width="8" height="5" rx="1.5" fill="{accent}"/><line x1="39" y1="42" x2="41" y2="42" stroke="{accent}" stroke-width="1.5"/>',
    '<path d="M33 46 Q36 49 39 46" fill="none" stroke="{accent}" stroke-width="1.8"/><path d="M41 46 Q44 49 47 46" fill="none" stroke="{accent}" stroke-width="1.8"/>',
    '<path d="M32 40 L38 40 M42 40 L48 40" stroke="{accent}" stroke-width="2.5" stroke-linecap="round"/>',
    '<circle cx="33" cy="43" r="2.5" fill="{accent}"/><circle cx="47" cy="43" r="2.5" fill="{accent}"/>',
    '<path d="M34 52 Q40 48 46 52" fill="none" stroke="{accent}" stroke-width="1.8"/>',
    '<path d="M30 38 Q34 35 38 38 M42 38 Q46 35 50 38" fill="none" stroke="{accent}" stroke-width="1.8"/>',
    '<path d="M31 39 L36 37 L41 39" fill="none" stroke="{accent}" stroke-width="1.8"/><path d="M39 39 L44 37 L49 39" fill="none" stroke="{accent}" stroke-width="1.8"/>',
    '<rect x="35" y="39" width="10" height="6" rx="2" fill="none" stroke="{accent}" stroke-width="1.5"/>',
]

CLOTHING_STYLES = [
    '<path d="M24 68 C26 56, 54 56, 56 68 Z" fill="{accent}" opacity="0.8"/>',
    '<path d="M20 70 C24 54, 56 54, 60 70 Z" fill="{accent}" opacity="0.7"/>',
    '<path d="M22 68 L40 58 L58 68 Z" fill="{accent}" opacity="0.85"/>',
    '<path d="M18 70 C22 58, 58 58, 62 70 Z" fill="{accent}" opacity="0.5"/>',
    '<rect x="26" y="58" width="28" height="14" rx="6" fill="{accent}" opacity="0.75"/>',
    '<path d="M24 68 Q40 54 56 68" fill="none" stroke="{accent}" stroke-width="5"/>',
    '<path d="M22 66 L40 72 L58 66 L60 74 L20 74 Z" fill="{accent}" opacity="0.65"/>',
    '<path d="M26 68 C28 58, 52 58, 54 68 L58 74 L22 74 Z" fill="{accent}" opacity="0.7"/>',
]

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


def make_vector_avatar(seed: int) -> tuple[str, str, str]:
    palette_idx = seed % len(AVATAR_PALETTES)
    glow_a, glow_b, bg, skin = AVATAR_PALETTES[palette_idx]
    hair_idx = (seed // len(AVATAR_PALETTES)) % len(HAIR_STYLES)
    feat_idx = (seed // (len(AVATAR_PALETTES) * len(HAIR_STYLES))) % len(FACE_FEATURES)
    cloth_idx = (seed // (len(AVATAR_PALETTES) * len(HAIR_STYLES) * len(FACE_FEATURES))) % len(CLOTHING_STYLES)
    bg_pattern = seed % 2

    hair_svg = HAIR_STYLES[hair_idx].format(accent=glow_a)
    feat_svg = FACE_FEATURES[feat_idx].format(accent=glow_a)
    cloth_svg = CLOTHING_STYLES[cloth_idx].format(accent=glow_a)

    if bg_pattern == 0:
        backdrop = f'<rect width="80" height="80" fill="{bg}"/><circle cx="40" cy="40" r="36" fill="none" stroke="{glow_a}" stroke-width="1" opacity="0.35"/>'
    else:
        backdrop = f'<rect width="80" height="80" fill="{bg}"/><polygon points="40,4 76,68 4,68" fill="{glow_a}" opacity="0.12"/>'

    svg = f"""
    <svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
        {backdrop}
        {cloth_svg}
        <ellipse cx="40" cy="42" rx="15" ry="18" fill="{skin}"/>
        {hair_svg}
        <circle cx="35" cy="43" r="2" fill="#14060a"/>
        <circle cx="45" cy="43" r="2" fill="#14060a"/>
        <path d="M36 52 Q40 55 44 52" fill="none" stroke="#14060a" stroke-width="1.8" stroke-linecap="round"/>
        {feat_svg}
    </svg>
    """
    return svg, glow_a, glow_b


def make_case():
    loc = random.choice(LOCATIONS)
    item, action = random.choice(ITEMS)
    crime_title = f"The {loc.replace('the ', '').title()} Incident"
    crime_desc = f"At {loc}, {item} {action}."

    num_suspects = random.choice([3, 3, 4])
    used_names = set()
    used_avatar_seeds = set()
    suspects = []

    while len(suspects) < num_suspects:
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        if name in used_names:
            continue
        used_names.add(name)

        seed = random.randint(0, 23999)
        while seed in used_avatar_seeds:
            seed = random.randint(0, 23999)
        used_avatar_seeds.add(seed)

        svg, glow_a, glow_b = make_vector_avatar(seed)

        suspects.append({
            "name": name,
            "role": random.choice(ROLES),
            "quirk": random.choice(QUIRKS),
            "alibi": random.choice(ALIBIS),
            "avatar_svg": svg,
            "glow_a": glow_a,
            "glow_b": glow_b,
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
    st.session_state.accused_name = None
    st.session_state.accused_defense = None
    st.session_state.hint = None


if "case" not in st.session_state:
    make_case()
if "custom_limit_toggle" not in st.session_state:
    st.session_state.custom_limit_toggle = False
if "custom_question_limit" not in st.session_state:
    st.session_state.custom_question_limit = FIXED_QUESTIONS

case = st.session_state.case
suspects = case["suspects"]

# ---------- PROMINENT CASE FILE UNDER TITLE ----------
st.markdown(f"""
<div class="case-file-card">
    <div class="case-file-label">🗂️ Active Case File</div>
    <div class="case-file-title">{case['title']}</div>
    <div class="case-file-desc">{case['desc']}</div>
</div>
""", unsafe_allow_html=True)

# ---------- TOP CONTROL BAR: NEW CASE + QUESTION LIMIT ----------
ctrl_left, ctrl_mid, ctrl_right = st.columns([1.1, 1.6, 1.3])
with ctrl_left:
    if st.button("🔄 NEW RANDOM CASE", type="primary", use_container_width=True):
        make_case()
        st.rerun()

with ctrl_mid:
    use_custom = st.toggle("Use custom question limit", key="custom_limit_toggle")
    if use_custom:
        max_questions = st.slider(
            "Questions allowed:",
            min_value=3, max_value=20,
            value=st.session_state.custom_question_limit,
            step=1,
        )
        st.session_state.custom_question_limit = max_questions
    else:
        max_questions = FIXED_QUESTIONS

with ctrl_right:
    remaining = max(0, max_questions - st.session_state.questions_used)
    st.markdown(
        f'<div style="padding-top:6px;"><span class="counter-pill">'
        f'❓ Questions left: {remaining} / {max_questions}</span></div>',
        unsafe_allow_html=True,
    )
    st.caption("Fixed 5-question mode" if not use_custom else f"Custom limit: {max_questions}")

st.markdown("---")


def build_suspect_system_prompt(suspect_name):
    me = next(s for s in suspects if s["name"] == suspect_name)
    is_culprit = suspect_name == case["culprit"]

    others_lines = []
    for o in suspects:
        if o["name"] == suspect_name:
            continue
        others_lines.append(
            f"- {o['name']} ({o['role']}): nervous habit: {o['quirk']}; claims they {o['alibi']}."
        )
    others_text = "\n".join(others_lines)

    if is_culprit:
        truth = (
            f"You ARE the culprit. You committed the crime at {case['location']}: {case['desc']}. "
            f"Your fake alibi is that you {me['alibi']}, which is a lie. "
            "Deny everything, act defensive, subtly deflect blame toward one of the other suspects, "
            "but never confess directly."
        )
    else:
        innocent_target = next(s["name"] for s in suspects if s["name"] != suspect_name)
        truth = (
            f"You are INNOCENT. You did not commit the crime at {case['location']}: {case['desc']}. "
            f"Your real alibi is that you {me['alibi']}. "
            "Prove your innocence with concrete details, defend yourself firmly if accused, and "
            f"you may point out suspicious behavior about the others (especially {innocent_target})."
        )

    return (
        f"You are {me['name']}, a {me['role']} who {me['quirk']}. "
        f"You are being interrogated about '{case['title']}' ({case['desc']}).\n"
        f"Other suspects in the room:\n{others_text}\n\n"
        f"{truth}\n"
        "Rules: Reply in 1-2 short, tense, realistic sentences. Speak only dialogue. Never say you are an AI."
    )


def ask_suspect(suspect_name, history, question):
    system = {"role": "system", "content": build_suspect_system_prompt(suspect_name)}
    messages = [system] + history[-3:] + [{"role": "user", "content": question}]
    body = {
        "model": MODEL,
        "messages": messages,
        "stream": True,
        "options": {"num_predict": 70, "temperature": 0.75},
    }
    with requests.post(URL, json=body, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        for line in resp.iter_lines():
            if line:
                yield json.loads(line).get("message", {}).get("content", "")


def generate_accused_defense(suspect_name):
    system = {"role": "system", "content": build_suspect_system_prompt(suspect_name)}
    prompt = (
        "You have just been ACCUSED directly of the crime! React strongly in 2 short sentences: "
        "prove your innocence using your alibi, and point to another suspect by name with a concrete reason why they look guilty."
    )
    messages = [system, {"role": "user", "content": prompt}]
    body = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "options": {"num_predict": 80, "temperature": 0.75},
    }
    try:
        resp = requests.post(URL, json=body, timeout=90)
        resp.raise_for_status()
        return resp.json().get("message", {}).get("content", "...").strip()
    except Exception:
        return "You've got the wrong person! Check the alibis again before ruining an innocent life."


def generate_hint():
    vague_hints = [
        "💡 Detective Note: Don't trust the first alibi you hear — compare the timeline of every suspect.",
        "💡 Detective Note: Someone is repeating their story a little too smoothly. Press for small physical details.",
        "💡 Detective Note: Ask about the exact time window and who could physically reach the scene.",
        "💡 Detective Note: Innocent people give concrete facts; a liar tends to deflect toward someone else.",
        "💡 Detective Note: Check who benefits from the confusion around the location and the missing item.",
        "💡 Detective Note: If a suspect points fingers quickly, ask what proof they actually have.",
        "💡 Detective Note: Watch for contradictions between what two suspects claim happened during the blackout.",
        "💡 Detective Note: Ask about access, keys, or proximity rather than asking directly 'did you do it'.",
    ]
    return random.choice(vague_hints)


# ---------- SUSPECT PLATES ----------
cols = st.columns(len(suspects))
for i, s in enumerate(suspects):
    with cols[i]:
        active_cls = "active-suspect" if s["name"] == st.session_state.active_suspect else ""
        st.markdown(f"""
        <div class="suspect-card {active_cls}">
            <div class="suspect-avatar" style="--glow-a:{s['glow_a']}; --glow-b:{s['glow_b']}; border-color:{s['glow_a']};">
                {s['avatar_svg']}
            </div>
            <div class="suspect-name">{s['name']}</div>
            <div class="suspect-role">{s['role'].upper()}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button(f"Talk to {s['name'].split()[0]}", key=f"sel_{s['name']}", use_container_width=True):
            st.session_state.active_suspect = s["name"]
            st.rerun()

st.markdown("---")

active = st.session_state.active_suspect
suspect = next(s for s in suspects if s["name"] == active)
st.markdown(f"#### 🎙️ Interrogating: {suspect['name']} — *{suspect['role']}* ({suspect['quirk']})")

chat_box = st.container()
with chat_box:
    for turn in st.session_state.transcripts[active]:
        st.chat_message(turn["role"]).write(turn["content"])
    if not st.session_state.transcripts[active]:
        st.caption("No questions yet. Ask something, request a hint, or accuse when ready.")

left, mid, right = st.columns([3.6, 1, 1])
with left:
    prompt = st.chat_input(f"Ask {suspect['name']} a question...")
with mid:
    if st.button("💡 Hint", use_container_width=True, disabled=st.session_state.verdict is not None):
        st.session_state.hint = generate_hint()
        st.rerun()
with right:
    if st.button("⚖️ ACCUSE", use_container_width=True, disabled=st.session_state.verdict is not None):
        st.session_state.verdict = "choosing"
        st.rerun()

if st.session_state.hint:
    st.markdown(f'<div class="hint-box">{st.session_state.hint}</div>', unsafe_allow_html=True)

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

if st.session_state.verdict == "choosing":
    st.markdown("#### ⚖️ Who is the culprit?")
    acc_cols = st.columns(len(suspects))
    for i, s in enumerate(suspects):
        with acc_cols[i]:
            if st.button(f"Accuse {s['name'].split()[0]}", key=f"acc_{s['name']}", use_container_width=True):
                st.session_state.accused_name = s["name"]
                with st.spinner(f"{s['name']} is defending themselves..."):
                    st.session_state.accused_defense = generate_accused_defense(s["name"])
                st.session_state.verdict = ("correct" if s["name"] == case["culprit"] else "wrong", s["name"])
                st.rerun()
    if st.button("↩️ Back to interrogation"):
        st.session_state.verdict = None
        st.rerun()

if isinstance(st.session_state.verdict, tuple):
    outcome, accused = st.session_state.verdict
    if st.session_state.accused_defense:
        st.chat_message("assistant").write(
            f"**{accused} (under accusation):** \"{st.session_state.accused_defense}\""
        )
    if outcome == "correct":
        st.markdown(
            f'<div class="verdict-win">✅ CASE CLOSED — {accused} was the culprit. '
            f'You cracked {case["title"]}.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="verdict-lose">❌ WRONG ACCUSATION — {accused} proved their innocence. '
            f'The real culprit was {case["culprit"]} and walked free.</div>',
            unsafe_allow_html=True,
        )
    if st.button("🔄 Generate New Case", use_container_width=True):
        make_case()
        st.rerun()
