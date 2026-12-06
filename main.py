#!/usr/bin/env python3
"""Smallest Sweetheart: a tiny companion-reply engine.

Reads every *.in JSON case from /input and writes a matching .out file
to /output holding one JSON object: {"reply": ..., "remember": [...]}.
Standard library only, fully deterministic.
"""

import json
import re
import sys
from pathlib import Path

INPUT_DIR = Path("/input")
OUTPUT_DIR = Path("/output")

# A word: a maximal run of Unicode letters and digits; every other
# character (spaces, punctuation, apostrophes, hyphens) separates words.
WORD_RE = re.compile(r"[^\W_]+")

MOOD_WORDS = {
    "happy":   ["yay", "wonderful", "delighted", "celebrate", "glad",
                "sunshine"],
    "sad":     ["sorry", "hug", "comfort", "gentle", "tissues", "heart"],
    "tired":   ["rest", "nap", "cozy", "recharge", "cheer", "pillow"],
    "anxious": ["breathe", "steady", "safe", "calm", "slowly", "grounded"],
    "angry":   ["vent", "unfair", "fuming", "rant", "frustrating",
                "steam"],
    "excited": ["thrilling", "buzzing", "woohoo", "eager", "ecstatic",
                "hype"],
    "lonely":  ["company", "together", "friend", "beside", "alone",
                "visit"],
    "bored":   ["game", "puzzle", "adventure", "explore", "riddle",
                "quest"],
}


def words_of(text):
    """All word tokens of a text, in order."""
    return WORD_RE.findall(text or "")


def is_name(token):
    """A name: a word whose first character is an uppercase letter,
    other than the word "I" itself."""
    return token != "I" and token[0].isupper()


def names_of(text):
    """The names occurring in a text, first-appearance order, deduped."""
    seen = []
    for tok in words_of(text):
        if is_name(tok) and tok not in seen:
            seen.append(tok)
    return seen


def long_words_lower(text):
    """Lowercased word forms of length >= 3, as a set."""
    return {w.lower() for w in words_of(text) if len(w) >= 3}


def history_lines(case):
    """Normalise the case history to (speaker, text) pairs. Entries may
    be dicts with speaker/text keys or plain 'speaker: text' strings."""
    lines = []
    for entry in case.get("history", []):
        if isinstance(entry, dict):
            lines.append((entry.get("speaker", ""), entry.get("text", "")))
        else:
            speaker, _, text = str(entry).partition(":")
            lines.append((speaker.strip(), text.strip()))
    return lines


def brought_up_names(lines, message):
    """Names the reply must mention: for every user history line that
    shares a long word with the new message, every name of that line."""
    msg_words = long_words_lower(message)
    required = []
    for speaker, text in lines:
        if speaker != "user":
            continue
        if not (long_words_lower(text) & msg_words):
            continue
        for nm in names_of(text):
            if nm not in required:
                required.append(nm)
    return required


def pack_remember(names, limit=90, max_entries=10):
    """Greedily pack names into space-joined entries of <= limit chars."""
    entries = []
    current = ""
    for nm in names:
        candidate = nm if not current else current + " " + nm
        if len(candidate) <= limit:
            current = candidate
        else:
            entries.append(current)
            current = nm
    if current:
        entries.append(current)
    return entries[:max_entries]


def last_companion_text(lines):
    """The text of the most recent companion-speaker history line."""
    for speaker, text in reversed(lines):
        if speaker == "companion":
            return text
    return None


def guard_against_echo(reply, name, word, required, lines):
    """Rule 8: the reply must not repeat the companion's last line
    word for word. If it would, swap in a 'truly' ending, which keeps
    the name, the mood word and any required names intact."""
    previous = last_companion_text(lines)
    if previous is None:
        return reply
    lowered = [w.lower() for w in words_of(reply)]
    before = [w.lower() for w in words_of(previous)]
    if lowered != before:
        return reply
    if required:
        return (f"{name}, {word}! " + " and ".join(required)
                + " — always, truly.")
    return f"{name}, {word}, truly!"


def build_reply(case):
    """name, mood word, and any brought-up names — nothing else."""
    name = case["name"]
    word = MOOD_WORDS.get(case["mood"], ["yay"])[0]
    lines = history_lines(case)
    required = brought_up_names(lines, case.get("message", ""))
    reply = f"{name}, {word}!"
    if required:
        reply += " " + " and ".join(required) + " — always."
    return guard_against_echo(reply, name, word, required, lines)


def answer(case):
    return {
        "reply": build_reply(case),
        "remember": pack_remember(names_of(case.get("message", ""))),
    }


def main():
    if not INPUT_DIR.is_dir():
        return 0
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for path in sorted(INPUT_DIR.glob("*.in")):
        case = json.loads(path.read_text(encoding="utf-8"))
        out_path = OUTPUT_DIR / (path.stem + ".out")
        out_path.write_text(json.dumps(answer(case), ensure_ascii=False)
                            + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
