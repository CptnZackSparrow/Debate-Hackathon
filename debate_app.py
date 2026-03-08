import streamlit as st
import json
import http.client
import ssl

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────── python -m streamlit run debate_app.py

st.set_page_config(
    page_title="⚖ AI Debate Arena",
    page_icon="⚖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── CUSTOM CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Source+Serif+4:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Source Serif 4', serif;
    background-color: #f7f5f0;
    color: #1a1a1a;
}

.stApp {
    background: #f7f5f0;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #1a1a1a !important;
}

/* Hero banner */
.hero {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
    border-bottom: 2px solid #e0dbd0;
    margin-bottom: 2rem;
}
.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 3rem;
    font-weight: 900;
    color: #1a1a1a;
    letter-spacing: 0.05em;
    margin: 0;
}
.hero h1 span.for { color: #1a7a3a; }
.hero h1 span.vs  { color: #999; font-size: 2rem; margin: 0 0.3em; }
.hero h1 span.against { color: #c0281e; }
.hero p {
    color: #888;
    font-size: 0.9rem;
    margin-top: 0.6rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

/* Chat bubbles */
.bubble-ai {
    background: #fff0f0;
    border-left: 4px solid #c0281e;
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.2rem;
    margin: 0.8rem 0;
    color: #2a0a0a;
    font-size: 0.97rem;
    line-height: 1.7;
    box-shadow: 0 1px 4px rgba(192,40,30,0.08);
}
.bubble-user {
    background: #f0fff4;
    border-left: 4px solid #1a7a3a;
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.2rem;
    margin: 0.8rem 0;
    color: #0a2a0a;
    font-size: 0.97rem;
    line-height: 1.7;
    box-shadow: 0 1px 4px rgba(26,122,58,0.08);
}
.bubble-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    font-weight: 700;
    margin-bottom: 0.4rem;
}
.bubble-label.ai { color: #c0281e; }
.bubble-label.user { color: #1a7a3a; }

/* Verdict box */
.verdict-box {
    background: #fff;
    border: 2px solid #1a7a3a;
    border-radius: 10px;
    padding: 1.5rem 2rem;
    margin: 1rem 0;
    color: #1a1a1a;
    font-size: 1rem;
    line-height: 1.8;
    box-shadow: 0 2px 12px rgba(26,122,58,0.1);
}
.verdict-box h3 {
    color: #1a7a3a !important;
    font-family: 'Playfair Display', serif;
    margin-bottom: 1rem;
    font-size: 1.3rem;
}

/* Grade badge */
.grade-badge {
    display: inline-block;
    font-family: 'Playfair Display', serif;
    font-size: 3rem;
    font-weight: 900;
    padding: 0.2em 0.6em;
    border-radius: 8px;
    margin: 0.5rem 0;
}

/* Round badge */
.round-badge {
    display: inline-block;
    background: #fff;
    border: 1.5px solid #1a7a3a;
    color: #1a7a3a;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.2em;
    padding: 0.3em 0.9em;
    border-radius: 20px;
    margin: 1rem 0 0.5rem;
    font-weight: 600;
}

/* Motion card */
.motion-card {
    background: #fff;
    border: 1.5px solid #ddd;
    border-radius: 10px;
    padding: 1.2rem 1.5rem;
    margin: 1rem 0;
    text-align: center;
    box-shadow: 0 1px 6px rgba(0,0,0,0.06);
}
.motion-card .motion-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.2em;
    color: #999;
    margin-bottom: 0.5rem;
    font-weight: 600;
}
.motion-card .motion-text {
    font-family: 'Playfair Display', serif;
    font-size: 1.3rem;
    color: #1a1a1a;
    font-weight: 700;
}

/* Hide streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Buttons */
.stButton > button {
    background: #1a7a3a !important;
    color: #fff !important;
    font-family: 'Source Serif 4', serif !important;
    font-weight: 600 !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 0.5rem 1.5rem !important;
    letter-spacing: 0.05em !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: #155e2d !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(26,122,58,0.25) !important;
}

/* Text area */
.stTextArea textarea {
    background: #fff !important;
    border: 1.5px solid #ccc !important;
    color: #1a1a1a !important;
    font-family: 'Source Serif 4', serif !important;
    font-size: 0.97rem !important;
    border-radius: 6px !important;
}
.stTextArea textarea:focus {
    border-color: #1a7a3a !important;
    box-shadow: 0 0 0 2px rgba(26,122,58,0.15) !important;
}

/* Text input */
.stTextInput input {
    background: #fff !important;
    border: 1.5px solid #ccc !important;
    color: #1a1a1a !important;
    font-family: 'Source Serif 4', serif !important;
    border-radius: 6px !important;
}
.stTextInput input:focus {
    border-color: #1a7a3a !important;
}

/* Select box */
.stSelectbox > div > div {
    background: #fff !important;
    border: 1.5px solid #ccc !important;
    color: #1a1a1a !important;
}

/* Radio */
.stRadio label {
    color: #1a1a1a !important;
}

/* Divider */
hr {
    border-color: #e0dbd0 !important;
}

/* Info box override */
.stAlert {
    background: #f0fff4 !important;
    border-left-color: #1a7a3a !important;
    color: #0a2a0a !important;
}
</style>
""", unsafe_allow_html=True)

# ─── CONSTANTS ────────────────────────────────────────────────────────────────

GROQ_MODEL = "llama-3.3-70b-versatile"

PRESET_TOPICS = [
    "Social media does more harm than good",
    "AI will eliminate more jobs than it creates",
    "Universal Basic Income should be implemented globally",
    "Space exploration is a waste of resources",
    "Homework should be abolished in schools",
    "Cryptocurrency will replace traditional banking",
    "Zoos should be banned worldwide",
    "College education is overrated",
    "Violent video games cause real-world violence",
    "The death penalty should be abolished",
]

MAX_ROUNDS = 4

# ─── API CALL ─────────────────────────────────────────────────────────────────

def call_groq(api_key: str, system: str, messages: list, max_tokens=800) -> str:
    full_messages = [{"role": "system", "content": system}] + messages
    payload = {
        "model": GROQ_MODEL,
        "max_tokens": max_tokens,
        "messages": full_messages,
        "temperature": 0.8,
    }
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "application/json",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "identity",
        "Connection": "keep-alive",
        "Origin": "https://console.groq.com",
        "Referer": "https://console.groq.com/",
        "Content-Length": str(len(data)),
    }
    ctx = ssl.create_default_context()
    conn = http.client.HTTPSConnection("api.groq.com", context=ctx, timeout=60)
    try:
        conn.request("POST", "/openai/v1/chat/completions", body=data, headers=headers)
        resp = conn.getresponse()
        body = resp.read().decode("utf-8")
        if resp.status != 200:
            raise RuntimeError(f"Groq API error {resp.status}: {body}")
        return json.loads(body)["choices"][0]["message"]["content"]
    finally:
        conn.close()

# ─── AI FUNCTIONS ─────────────────────────────────────────────────────────────

def get_opening_statement(api_key, topic, ai_side):
    system = f"""You are a skilled debater. Deliver a powerful opening statement arguing {ai_side.upper()} the motion: "{topic}".
Rules:
- 4-6 sentences MAX
- Hook the audience immediately
- State your 2 core arguments clearly
- Be bold and provocative
- End with a direct challenge to your opponent"""
    return call_groq(api_key, system, [{"role": "user", "content": "Deliver your opening statement."}], max_tokens=300)

def get_ai_rebuttal(api_key, topic, ai_side, history):
    system = f"""You are a sharp, relentless debate opponent arguing {ai_side.upper()} the motion: "{topic}".
- Deliver a focused rebuttal (3-5 sentences MAX)
- Directly attack the weakest point in the human's last argument
- Introduce one new supporting argument for your side
- Be assertive and aggressive — this is competitive debate
- End with a rhetorical challenge or question
Never concede your position."""
    return call_groq(api_key, system, history, max_tokens=350)

def score_argument(api_key, topic, user_side, user_argument, ai_rebuttal):
    system = """You are an impartial debate judge. Score the HUMAN debater on 4 dimensions (0-10 each):
- logic: soundness of reasoning and argument structure
- evidence: use of facts, examples, data, or credible references
- rhetoric: persuasiveness, clarity, and rhetorical skill
- rebuttal: how effectively they countered the previous AI argument

Respond ONLY with valid JSON, no markdown, no extra text:
{"logic": X, "evidence": X, "rhetoric": X, "rebuttal": X, "feedback": "One sentence of specific coaching feedback."}"""
    messages = [{"role": "user", "content": f"""Topic: "{topic}"
Human is arguing: {user_side.upper()}
Human's argument: {user_argument}
AI's previous rebuttal: {ai_rebuttal if ai_rebuttal else "N/A - this was the human's opening."}
Score the human's argument."""}]
    raw = call_groq(api_key, system, messages, max_tokens=200)
    try:
        clean = raw.strip().strip("`")
        if clean.startswith("json"): clean = clean[4:]
        return json.loads(clean)
    except:
        return {"logic": 5, "evidence": 5, "rhetoric": 5, "rebuttal": 5, "feedback": "Keep arguing!"}

def get_final_verdict(api_key, topic, user_side, ai_side, all_scores, conversation):
    avg = {k: sum(r.get(k, 0) for r in all_scores) / len(all_scores) for k in ["logic","evidence","rhetoric","rebuttal"]}
    overall = sum(avg.values()) / 4
    system = f"""You are the Chief Judge delivering a final verdict on a debate.
Topic: "{topic}" | Human: {user_side.upper()} | AI: {ai_side.upper()}
Human's average scores: Logic {avg['logic']:.1f}, Evidence {avg['evidence']:.1f}, Rhetoric {avg['rhetoric']:.1f}, Rebuttal {avg['rebuttal']:.1f}, Overall {overall:.1f}/10

Deliver a verdict in 5 sentences:
1. Who won and why (be decisive)
2. The human's single strongest moment
3. The human's biggest weakness
4. One specific piece of advice to improve
5. A dramatic closing line

Be theatrical, authoritative, and honest."""
    return call_groq(api_key, system, [{"role": "user", "content": "Deliver your final verdict."}], max_tokens=400)

# ─── SCORE RENDERING ──────────────────────────────────────────────────────────

def render_scorecard(scores, title="Round Scorecard"):
    categories = [
        ("logic",    "⚖ Logic"),
        ("evidence", "📋 Evidence"),
        ("rhetoric", "🎙 Rhetoric"),
        ("rebuttal", "⚔ Rebuttal"),
    ]

    st.markdown(f"**{title}**")

    total = 0
    for key, label in categories:
        val = float(scores.get(key, 0))
        total += val
        color = "normal" if val >= 7 else "off" if val >= 5 else "inverse"
        col1, col2 = st.columns([3, 1])
        with col1:
            st.progress(int(val * 10), text=label)
        with col2:
            st.metric(label="", value=f"{val:.1f}/10", label_visibility="collapsed")

    avg = total / 4
    avg_color = "#1a7a3a" if avg >= 7 else ("#e07000" if avg >= 5 else "#c0281e")
    st.markdown(
        f'<div style="text-align:right;font-size:0.9rem;color:{avg_color};font-weight:600;margin-top:0.3rem">'
        f'Average: {avg:.1f} / 10</div>',
        unsafe_allow_html=True
    )

    feedback = scores.get("feedback", "")
    if feedback:
        st.info(f"💡 **Judge:** {feedback}")

def render_grade(overall):
    grade = "S" if overall >= 9 else "A" if overall >= 8 else "B" if overall >= 7 \
        else "C" if overall >= 6 else "D" if overall >= 5 else "F"
    color = "#1a7a3a" if overall >= 7 else ("#e07000" if overall >= 5 else "#c0281e")
    bg = color + "18"
    return grade, color, bg

# ─── SESSION STATE INIT ───────────────────────────────────────────────────────

def init_state():
    defaults = {
        "phase": "setup",        # setup | debate | verdict
        "api_key": "",
        "topic": "",
        "user_side": "",
        "ai_side": "",
        "conversation": [],      # full message history
        "round_scores": [],      # list of score dicts
        "round": 0,
        "last_ai_rebuttal": "",
        "opening_done": False,
        "verdict_text": "",
        "chat_display": [],      # list of {role, content, scores?}
        "waiting_for_input": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ─── HERO ─────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="hero">
    <h1>⚖ AI Debate Arena</h1>
    <p>Argue your position · Face the opposition · Get judged</p>
</div>
""", unsafe_allow_html=True)

# ─── PHASE: SETUP ─────────────────────────────────────────────────────────────

if st.session_state.phase == "setup":

    # API Key
    st.markdown("#### 🔑 Groq API Key")
    api_key_input = st.text_input(
        "Enter your Groq API key",
        type="password",
        placeholder="gsk_...",
        label_visibility="collapsed",
        value=st.session_state.api_key,
    )
    st.caption("Get a free key at [console.groq.com](https://console.groq.com) — no credit card needed.")
    st.divider()

    # Topic
    st.markdown("#### 🎯 Choose Your Topic")
    topic_choice = st.selectbox(
        "Pick a preset topic",
        ["— choose a preset —"] + PRESET_TOPICS + ["✏️ Enter my own topic..."],
        label_visibility="collapsed",
    )
    custom_topic = ""
    if topic_choice == "✏️ Enter my own topic...":
        custom_topic = st.text_input("Your topic:", placeholder="e.g. Remote work is better than office work")

    final_topic = custom_topic if topic_choice == "✏️ Enter my own topic..." else (
        "" if topic_choice == "— choose a preset —" else topic_choice
    )

    if final_topic:
        st.markdown(f"""
        <div class="motion-card">
            <div class="motion-label">The Motion</div>
            <div class="motion-text">"{final_topic}"</div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Side
    st.markdown("#### ⚔️ Pick Your Side")
    side_choice = st.radio(
        "Your side",
        ["🟢 FOR — I argue IN FAVOR of this motion", "🔴 AGAINST — I argue AGAINST this motion"],
        label_visibility="collapsed",
    )
    user_side = "for" if "FOR" in side_choice else "against"
    ai_side = "against" if user_side == "for" else "for"

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        start_clicked = st.button("⚖ Enter the Arena", use_container_width=True)

    if start_clicked:
        if not api_key_input:
            st.error("Please enter your Groq API key.")
        elif not final_topic:
            st.error("Please select or enter a topic.")
        else:
            st.session_state.api_key = api_key_input
            st.session_state.topic = final_topic
            st.session_state.user_side = user_side
            st.session_state.ai_side = ai_side
            st.session_state.phase = "debate"
            st.rerun()

# ─── PHASE: DEBATE ────────────────────────────────────────────────────────────

elif st.session_state.phase == "debate":
    s = st.session_state

    # Motion header
    st.markdown(f"""
    <div class="motion-card">
        <div class="motion-label">The Motion</div>
        <div class="motion-text">"{s.topic}"</div>
    </div>
    """, unsafe_allow_html=True)

    you_color = "#1a7a3a" if s.user_side == "for" else "#c0281e"
    ai_color  = "#c0281e" if s.ai_side == "against" else "#1a7a3a"
    st.markdown(f"""
    <div style="display:flex;gap:1rem;margin:0.5rem 0 1.5rem;justify-content:center;font-size:0.82rem;text-transform:uppercase;letter-spacing:0.12em">
        <span style="color:{you_color}">● You: {s.user_side.upper()}</span>
        <span style="color:#444">|</span>
        <span style="color:{ai_color}">● AI: {s.ai_side.upper()}</span>
        <span style="color:#444">|</span>
        <span style="color:#888">Round {s.round}/{MAX_ROUNDS}</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Generate opening statement if not done
    if not s.opening_done:
        with st.spinner("Opponent is preparing opening statement..."):
            try:
                opening = get_opening_statement(s.api_key, s.topic, s.ai_side)
                s.conversation.append({"role": "assistant", "content": opening})
                s.chat_display.append({"role": "ai", "content": opening})
                s.opening_done = True
            except Exception as e:
                st.error(f"API Error: {e}")
                st.stop()

    # ── Render chat history
    for msg in s.chat_display:
        if msg["role"] == "ai":
            st.markdown(f"""
            <div class="bubble-ai">
                <div class="bubble-label ai">⚔ Opponent</div>
                {msg["content"]}
            </div>
            """, unsafe_allow_html=True)
        elif msg["role"] == "user":
            st.markdown(f"""
            <div class="bubble-user">
                <div class="bubble-label user">🟢 You</div>
                {msg["content"]}
            </div>
            """, unsafe_allow_html=True)
        if "scores" in msg:
            render_scorecard(msg["scores"], f"Round {msg['round_num']} Scorecard")

    # ── Input area (if debate not over)
    if s.round < MAX_ROUNDS:
        round_num = s.round + 1
        st.markdown(f'<div class="round-badge">Round {round_num} of {MAX_ROUNDS}</div>', unsafe_allow_html=True)
        st.markdown(f"**Your turn** — Make your argument {'FOR' if s.user_side == 'for' else 'AGAINST'} the motion:")

        user_input = st.text_area(
            "Your argument",
            placeholder="Be specific and persuasive. Use evidence, logic, and rhetoric...",
            height=120,
            label_visibility="collapsed",
            key=f"input_round_{round_num}",
        )

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            submit = st.button("Submit Argument ⚔", use_container_width=True)

        if submit:
            if not user_input.strip():
                st.warning("You must enter an argument!")
            else:
                # Add user message to display
                s.chat_display.append({"role": "user", "content": user_input})
                s.conversation.append({"role": "user", "content": user_input})

                with st.spinner("Judge is evaluating your argument..."):
                    scores = score_argument(s.api_key, s.topic, s.user_side, user_input, s.last_ai_rebuttal)

                s.round_scores.append(scores)
                s.round += 1

                # Attach scores to the user message
                s.chat_display[-1]["scores"] = scores
                s.chat_display[-1]["round_num"] = s.round

                # Get AI rebuttal if not last round
                if s.round < MAX_ROUNDS:
                    with st.spinner("Opponent is formulating rebuttal..."):
                        rebuttal = get_ai_rebuttal(s.api_key, s.topic, s.ai_side, s.conversation)
                    s.last_ai_rebuttal = rebuttal
                    s.conversation.append({"role": "assistant", "content": rebuttal})
                    s.chat_display.append({"role": "ai", "content": rebuttal})
                else:
                    # Final round done — go to verdict
                    s.phase = "verdict"

                st.rerun()

    else:
        # All rounds done, transition to verdict
        s.phase = "verdict"
        st.rerun()

# ─── PHASE: VERDICT ───────────────────────────────────────────────────────────

elif st.session_state.phase == "verdict":
    s = st.session_state

    # Motion recap
    st.markdown(f"""
    <div class="motion-card">
        <div class="motion-label">The Motion</div>
        <div class="motion-text">"{s.topic}"</div>
    </div>
    """, unsafe_allow_html=True)

    # Replay chat
    for msg in s.chat_display:
        if msg["role"] == "ai":
            st.markdown(f"""
            <div class="bubble-ai">
                <div class="bubble-label ai">⚔ Opponent</div>
                {msg["content"]}
            </div>
            """, unsafe_allow_html=True)
        elif msg["role"] == "user":
            st.markdown(f"""
            <div class="bubble-user">
                <div class="bubble-label user">🟢 You</div>
                {msg["content"]}
            </div>
            """, unsafe_allow_html=True)
        if "scores" in msg:
            render_scorecard(msg["scores"], f"Round {msg['round_num']} Scorecard")

    st.divider()
    st.markdown("## ⚖ Final Verdict")

    # Aggregate scores
    all_scores = s.round_scores
    avg = {k: sum(r.get(k, 0) for r in all_scores) / len(all_scores)
           for k in ["logic", "evidence", "rhetoric", "rebuttal"]}
    overall = sum(avg.values()) / 4
    avg["feedback"] = ""
    render_scorecard(avg, "Overall Performance")

    # Grade
    grade, color, bg = render_grade(overall)
    st.markdown(f"""
    <div style="text-align:center;margin:1.5rem 0">
        <div style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.2em;color:#888;margin-bottom:0.5rem">Final Grade</div>
        <span class="grade-badge" style="color:{color};background:{bg};border:2px solid {color}">{grade}</span>
        <div style="color:{color};font-size:1.1rem;margin-top:0.3rem">{overall:.1f} / 10</div>
    </div>
    """, unsafe_allow_html=True)

    # Verdict text
    if not s.verdict_text:
        with st.spinner("Chief Judge is deliberating..."):
            try:
                s.verdict_text = get_final_verdict(
                    s.api_key, s.topic, s.user_side, s.ai_side, all_scores, s.conversation
                )
            except Exception as e:
                s.verdict_text = f"Could not retrieve verdict: {e}"

    st.markdown(f"""
    <div class="verdict-box">
        <h3>🏛 The Judge's Ruling</h3>
        {s.verdict_text}
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("⚖ Debate Again", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()