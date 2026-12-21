import random

import streamlit as st

MOVES = ["Rock", "Paper", "Scissors"]
ICONS = {"Rock": "✊", "Paper": "✋", "Scissors": "✌️"}
BEATS = {"Rock": "Scissors", "Paper": "Rock", "Scissors": "Paper"}  # key beats value
COUNTER = {loser: winner for winner, loser in BEATS.items()}

st.set_page_config(page_title="Mind Reader AI", page_icon="🧠")


def predict(history):
    """Guess the player's next move from what they did after the same recent moves."""
    for size in (3, 2, 1):
        if len(history) <= size:
            continue
        recent = history[-size:]
        followers = [history[i + size] for i in range(len(history) - size)
                     if history[i:i + size] == recent]
        if followers:
            counts = {m: followers.count(m) for m in MOVES}
            best = max(counts.values())
            guess = random.choice([m for m in MOVES if counts[m] == best])
            return guess, best / len(followers)
    return None, 0.0


def play(move):
    s = st.session_state
    guess, confidence = predict(s.history)  # decided before seeing this move
    ai = COUNTER[guess] if guess else random.choice(MOVES)
    if move == ai:
        result = "Draw"
    elif BEATS[move] == ai:
        result = "You win"
    else:
        result = "AI wins"
    s.score[result] += 1
    s.history.append(move)
    s.last = (move, ai, result, guess, confidence)


def reset():
    st.session_state.history = []
    st.session_state.score = {"You win": 0, "AI wins": 0, "Draw": 0}
    st.session_state.last = None


if "history" not in st.session_state:
    reset()

st.title("🧠 Mind Reader AI")
st.write("Play rock, paper, scissors. The AI learns your habits and tries to predict you.")

for column, move in zip(st.columns(3), MOVES):
    column.button(f"{ICONS[move]} {move}", on_click=play, args=(move,), use_container_width=True)

if st.session_state.last:
    move, ai, result, guess, confidence = st.session_state.last
    message = f"You: {ICONS[move]}  AI: {ICONS[ai]}  **{result}**"
    {"You win": st.success, "AI wins": st.error, "Draw": st.info}[result](message)
    if guess:
        st.caption(f"The AI expected {guess.lower()} ({confidence:.0%} sure).")
    else:
        st.caption("The AI is still learning, so it picked at random.")

for column, (label, value) in zip(st.columns(3), st.session_state.score.items()):
    column.metric(label, value)

st.button("Start over", on_click=reset)
