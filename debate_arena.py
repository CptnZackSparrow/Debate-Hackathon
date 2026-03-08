#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║           ⚖  AI DEBATE ARENA  ⚖                     ║
║   Argue your position. The AI argues against you.    ║
║   Get scored on Logic, Evidence, Rhetoric & Rebuttal ║
╚══════════════════════════════════════════════════════╝

Usage:
    python debate_arena.py
    python debate_arena.py --topic "AI will take all jobs" --side for
    python debate_arena.py --rounds 5

Requirements:
    - Python 3.8+
    - GROQ_API_KEY environment variable set
      (or enter it when prompted)
"""

import os
import sys
import json
import time
import textwrap
import argparse
import urllib.request
import urllib.error
from typing import Optional

# ─── ANSI COLOR CODES ────────────────────────────────────────────────────────

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    ORANGE  = "\033[38;5;208m"
    AMBER   = "\033[38;5;220m"
    BG_DARK = "\033[48;5;234m"

def supports_color():
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

USE_COLOR = supports_color()

def col(color, text):
    return f"{color}{text}{C.RESET}" if USE_COLOR else text

def bold(text): return col(C.BOLD, text)
def red(text):  return col(C.RED, text)
def green(text): return col(C.GREEN, text)
def yellow(text): return col(C.YELLOW, text)
def cyan(text): return col(C.CYAN, text)
def amber(text): return col(C.AMBER, text)
def magenta(text): return col(C.MAGENTA, text)
def dim(text):  return col(C.DIM, text)
def orange(text): return col(C.ORANGE, text)

# ─── UI HELPERS ───────────────────────────────────────────────────────────────

WIDTH = 72

def divider(char="─", color=C.DIM):
    print(col(color, char * WIDTH))

def header(text, color=C.AMBER):
    print()
    divider("═", color)
    padding = (WIDTH - len(text) - 2) // 2
    print(col(color, "║" + " " * padding + text + " " * (WIDTH - padding - len(text) - 2) + "║"))
    divider("═", color)
    print()

def section(title, color=C.CYAN):
    print()
    print(col(color, f"  ▶ {title.upper()}"))
    divider("·", C.DIM)

def wrap_print(text, prefix="", width=WIDTH-4, color=None):
    """Print text wrapped to width with optional prefix and color."""
    lines = textwrap.wrap(text, width - len(prefix))
    for i, line in enumerate(lines):
        out = (prefix if i == 0 else " " * len(prefix)) + line
        if color:
            print(col(color, out))
        else:
            print(out)

def spinner_print(message, duration=1.2):
    frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    end = time.time() + duration
    i = 0
    while time.time() < end:
        print(f"\r  {col(C.CYAN, frames[i % len(frames)])}  {dim(message)}", end="", flush=True)
        time.sleep(0.1)
        i += 1
    print("\r" + " " * (WIDTH) + "\r", end="", flush=True)

def score_bar(value, max_val=10, width=20, color=C.GREEN):
    filled = int((value / max_val) * width)
    bar = "█" * filled + "░" * (width - filled)
    return col(color, bar) + f" {value:.1f}/{max_val}"

def print_scores(scores: dict, title="ROUND SCORES"):
    section(title, C.AMBER)
    total = 0
    for key, label, icon in [
        ("logic",    "Logic    ", "⚖"),
        ("evidence", "Evidence ", "📋"),
        ("rhetoric", "Rhetoric ", "🎙"),
        ("rebuttal", "Rebuttal ", "⚔"),
    ]:
        val = scores.get(key, 0)
        total += val
        color = C.GREEN if val >= 7 else (C.YELLOW if val >= 5 else C.RED)
        bar = score_bar(val, color=color)
        print(f"  {icon}  {bold(label)}  {bar}")
    avg = total / 4
    print()
    avg_color = C.GREEN if avg >= 7 else (C.YELLOW if avg >= 5 else C.RED)
    print(f"  {'AVERAGE':>12}  {score_bar(avg, color=avg_color)}")

# ─── GROQ API ─────────────────────────────────────────────────────────────────

GROQ_MODEL = "llama-3.3-70b-versatile"  # fast, capable model on Groq

def call_claude(api_key: str, system: str, messages: list, max_tokens=800) -> str:
    """Call Groq (llama-3.3-70b) via http.client with full browser-like headers
    to avoid Cloudflare 1010 blocks.
    """
    import http.client
    import ssl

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
        result = json.loads(body)
        return result["choices"][0]["message"]["content"]
    finally:
        conn.close()

def get_ai_rebuttal(api_key: str, topic: str, ai_side: str, history: list) -> str:
    system = f"""You are a sharp, confident debate opponent arguing {ai_side.upper()} the motion: "{topic}".

Your job:
- Deliver a strong, focused rebuttal (3-5 sentences MAX) to the human's last argument
- Directly attack the weakest point they made
- Introduce one new supporting argument for your side
- Be assertive, even aggressive — this is competitive debate
- No fluff, no pleasantries, no hedging
- End with a rhetorical challenge or question to keep them on the defensive

Stay in character as a relentless debater. Never concede your position."""
    return call_claude(api_key, system, history, max_tokens=350)

def get_opening_statement(api_key: str, topic: str, ai_side: str) -> str:
    system = f"""You are a skilled debater. Deliver a powerful opening statement arguing {ai_side.upper()} the motion: "{topic}".

Rules:
- 4-6 sentences MAX
- Hook the audience immediately
- State your 2 core arguments clearly
- Be bold and provocative
- End with a challenge to your opponent (the human)"""
    messages = [{"role": "user", "content": "Deliver your opening statement."}]
    return call_claude(api_key, system, messages, max_tokens=300)

def score_argument(api_key: str, topic: str, user_side: str, user_argument: str, ai_rebuttal: str) -> dict:
    system = """You are an impartial debate judge scoring a single argument exchange.
Score the HUMAN debater only (not the AI) on these 4 dimensions (0-10 each):
- logic: soundness of reasoning and argument structure
- evidence: use of facts, examples, data, or credible references
- rhetoric: persuasiveness, clarity, and rhetorical skill  
- rebuttal: how effectively they countered the previous AI argument

Respond ONLY with valid JSON, no markdown, no explanation:
{"logic": X, "evidence": X, "rhetoric": X, "rebuttal": X, "feedback": "One sentence of specific coaching feedback."}"""
    
    messages = [{
        "role": "user",
        "content": f"""Topic: "{topic}"
Human is arguing: {user_side.upper()}

Human's argument: {user_argument}

AI's previous rebuttal (that human was responding to): {ai_rebuttal if ai_rebuttal else "N/A - this was the human's opening."}

Score the human's argument."""
    }]
    
    raw = call_claude(api_key, system, messages, max_tokens=200)
    try:
        # Strip any accidental markdown
        clean = raw.strip().strip("`")
        if clean.startswith("json"):
            clean = clean[4:]
        return json.loads(clean)
    except json.JSONDecodeError:
        # Fallback scores if parsing fails
        return {"logic": 5, "evidence": 5, "rhetoric": 5, "rebuttal": 5, "feedback": "Keep arguing!"}

def get_final_verdict(api_key: str, topic: str, user_side: str, ai_side: str,
                       all_scores: list, conversation: list) -> str:
    avg_scores = {k: sum(r.get(k, 0) for r in all_scores) / len(all_scores)
                  for k in ["logic", "evidence", "rhetoric", "rebuttal"]}
    overall = sum(avg_scores.values()) / 4

    system = f"""You are the Chief Judge delivering the final verdict of a debate.

Topic: "{topic}"
Human argued: {user_side.upper()}
AI argued: {ai_side.upper()}

Human's average scores:
- Logic: {avg_scores['logic']:.1f}/10
- Evidence: {avg_scores['evidence']:.1f}/10
- Rhetoric: {avg_scores['rhetoric']:.1f}/10
- Rebuttal: {avg_scores['rebuttal']:.1f}/10
- Overall: {overall:.1f}/10

Deliver a verdict in this format (4-6 sentences total):
1. Who won the debate and why (be decisive)
2. The human's single strongest moment
3. The human's biggest weakness
4. One specific piece of advice to improve their debating
5. A dramatic closing line befitting a courtroom

Be theatrical, authoritative, and honest. Don't sugarcoat."""

    messages = [{"role": "user", "content": "Deliver your final verdict."}]
    return call_claude(api_key, system, messages, max_tokens=400)

# ─── TOPIC SELECTION ─────────────────────────────────────────────────────────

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

def choose_topic() -> str:
    section("CHOOSE YOUR BATTLEGROUND", C.AMBER)
    print()
    for i, t in enumerate(PRESET_TOPICS, 1):
        print(f"  {amber(str(i).rjust(2))}.  {t}")
    print(f"  {amber(' 0')}.  {bold('Enter your own topic')}")
    print()
    
    while True:
        choice = input(f"  {cyan('▶')} Select [0-{len(PRESET_TOPICS)}]: ").strip()
        if choice == "0":
            custom = input(f"  {cyan('▶')} Enter your topic: ").strip()
            if custom:
                return custom
        elif choice.isdigit() and 1 <= int(choice) <= len(PRESET_TOPICS):
            return PRESET_TOPICS[int(choice) - 1]
        print(red("  Invalid choice, try again."))

def choose_side(topic: str) -> tuple[str, str]:
    section("PICK YOUR SIDE", C.AMBER)
    print()
    print(f"  Topic: {bold(topic)}")
    print()
    print(f"  {amber('1')}.  {green('FOR')}  — You argue IN FAVOR of this motion")
    print(f"  {amber('2')}.  {red('AGAINST')} — You argue AGAINST this motion")
    print()
    
    while True:
        choice = input(f"  {cyan('▶')} Your side [1/2]: ").strip()
        if choice == "1":
            return "for", "against"
        elif choice == "2":
            return "against", "for"
        print(red("  Invalid choice, try again."))

# ─── MAIN DEBATE LOOP ─────────────────────────────────────────────────────────

def run_debate(api_key: str, topic: str, user_side: str, ai_side: str, max_rounds: int):
    conversation_history = []  # full message history for context
    all_round_scores = []
    last_ai_rebuttal = ""

    # ── Opening Banner
    header(f"⚖  DEBATE ARENA  ⚖", C.AMBER)
    print(f"  {bold('MOTION:')}  {yellow(topic)}")
    print(f"  {bold('YOU ARE:')} {green('FOR') if user_side == 'for' else red('AGAINST')}  "
          f"{'(arguing IN FAVOR)' if user_side == 'for' else '(arguing AGAINST)'}")
    print(f"  {bold('AI IS:')}   {red('AGAINST') if ai_side == 'against' else green('FOR')}  "
          f"{'(arguing AGAINST)' if ai_side == 'against' else '(arguing IN FAVOR)'}")
    print(f"  {bold('ROUNDS:')}  {max_rounds}")
    print()
    divider("═", C.AMBER)

    # ── AI Opening Statement
    section("AI OPENING STATEMENT", C.RED)
    spinner_print("Opponent is preparing opening statement...", 1.5)
    
    opening = get_opening_statement(api_key, topic, ai_side)
    print()
    print(f"  {red(bold('OPPONENT:'))}")
    print()
    wrap_print(opening, prefix="  ", color=C.WHITE)
    print()
    
    conversation_history.append({"role": "assistant", "content": opening})

    # ── Debate Rounds
    for round_num in range(1, max_rounds + 1):
        divider("─", C.DIM)
        print(f"\n  {amber(bold(f'ROUND {round_num} of {max_rounds}'))}")
        print()

        # User argument
        print(f"  {green(bold('YOUR TURN'))} — Make your argument:")
        print(f"  {dim('(Type your argument and press Enter. Be specific and persuasive.)')}")
        print()
        
        user_input = ""
        while not user_input.strip():
            try:
                user_input = input(f"  {cyan('YOU:')}  ").strip()
                if not user_input:
                    print(red("  You must say something! Enter your argument."))
            except (KeyboardInterrupt, EOFError):
                print("\n\n" + yellow("  Debate ended early."))
                return

        conversation_history.append({"role": "user", "content": user_input})

        # Score the user's argument
        spinner_print("Judge is evaluating your argument...", 1.8)
        score_data = score_argument(api_key, topic, user_side, user_input, last_ai_rebuttal)
        all_round_scores.append(score_data)

        # Show round score
        print_scores(score_data, f"ROUND {round_num} SCORECARD")
        feedback = score_data.get("feedback", "")
        if feedback:
            print(f"\n  {amber('💡 JUDGE:')} {dim(feedback)}")

        # AI rebuttal (skip after last round)
        if round_num < max_rounds:
            print()
            spinner_print("Opponent is formulating rebuttal...", 2.0)
            last_ai_rebuttal = get_ai_rebuttal(api_key, topic, ai_side, conversation_history)
            conversation_history.append({"role": "assistant", "content": last_ai_rebuttal})
            
            print()
            print(f"  {red(bold('OPPONENT REBUTTAL:'))}")
            print()
            wrap_print(last_ai_rebuttal, prefix="  ", color=C.WHITE)
            print()
        else:
            print()
            print(f"  {amber(bold('⚔  FINAL ROUND COMPLETE'))}")

    # ── Final Verdict
    header("⚖  FINAL VERDICT  ⚖", C.AMBER)
    
    # Aggregate scores
    avg = {k: sum(r.get(k, 0) for r in all_round_scores) / len(all_round_scores)
           for k in ["logic", "evidence", "rhetoric", "rebuttal"]}
    overall = sum(avg.values()) / 4
    
    print_scores(avg, "OVERALL PERFORMANCE")
    
    # Grade
    grade = "S" if overall >= 9 else "A" if overall >= 8 else "B" if overall >= 7 \
        else "C" if overall >= 6 else "D" if overall >= 5 else "F"
    grade_color = C.GREEN if overall >= 7 else (C.YELLOW if overall >= 5 else C.RED)
    
    print()
    print(f"  {bold('FINAL GRADE:')}  {col(grade_color, bold(f'  {grade}  '))}  "
          f"({col(grade_color, f'{overall:.1f}/10')})")

    # Verdict
    section("JUDGE'S VERDICT", C.AMBER)
    spinner_print("Chief Judge is deliberating...", 2.5)
    verdict_text = get_final_verdict(api_key, topic, user_side, ai_side, all_round_scores, conversation_history)
    print()
    wrap_print(verdict_text, prefix="  ", color=C.WHITE)
    print()
    divider("═", C.AMBER)
    print()
    print(f"  {dim('Thanks for debating. Run again to try a new topic.')}")
    print()

# ─── ENTRY POINT ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="AI Debate Arena — Argue against Claude and get scored",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    parser.add_argument("--topic", type=str, help="Debate topic (skips topic selection)")
    parser.add_argument("--side", choices=["for", "against"], help="Your side (skips side selection)")
    parser.add_argument("--rounds", type=int, default=4, help="Number of debate rounds (default: 4)")
    parser.add_argument("--api-key", type=str, help="Groq API key (or set GROQ_API_KEY env var)")
    args = parser.parse_args()

    # ── Splash screen
    print()
    print(amber(bold("""
  ╔══════════════════════════════════════════════════════════════════╗
  ║                                                                  ║
  ║        ⚖   A I   D E B A T E   A R E N A   ⚖                   ║
  ║                                                                  ║
  ║     Make your argument. Face the opposition. Get judged.         ║
  ║                                                                  ║
  ╚══════════════════════════════════════════════════════════════════╝
""")))

    # ── API Key
    api_key = args.api_key or os.environ.get("GROQ_API_KEY", "")
    if not api_key:
        print(f"  {yellow('No GROQ_API_KEY found in environment.')}")
        api_key = input(f"  {cyan('▶')} Enter your Groq API key: ").strip()
        if not api_key:
            print(red("  No API key provided. Exiting."))
            sys.exit(1)

    # ── Topic
    topic = args.topic
    if not topic:
        topic = choose_topic()

    # ── Side
    if args.side:
        user_side = args.side
        ai_side = "against" if user_side == "for" else "for"
    else:
        user_side, ai_side = choose_side(topic)

    # ── Rounds
    max_rounds = max(2, min(8, args.rounds))

    # ── Run!
    try:
        run_debate(api_key, topic, user_side, ai_side, max_rounds)
    except RuntimeError as e:
        print(red(f"\n  API Error: {e}"))
        sys.exit(1)
    except KeyboardInterrupt:
        print(f"\n\n  {yellow('Debate interrupted. Goodbye.')}\n")
        sys.exit(0)

if __name__ == "__main__":
    main()