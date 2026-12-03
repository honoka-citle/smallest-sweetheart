#!/usr/bin/env python3
"""Smallest Sweetheart - a tiny companion with a warm reply.

Every *.in file in /input holds one JSON case: a user's name, their
mood, the conversation history so far, and their new message.  For
each case this writes one line of JSON to /output/<id>.out holding a
short reply - it greets the user by name, answers in the colour of
their mood, and warmly recalls the people they brought up earlier -
plus a small memory list naming everyone the new message mentions.

Standard library only, and the same input always gives the same
output.
"""

import json
import os
import re
import sys

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"

# Kind words for each mood.  The reply always reaches for the first
# word of the list that matches the user's mood.
MOOD_WORDS = {
    "happy":   ["yay", "wonderful", "delighted", "celebrate", "glad", "sunshine"],
    "sad":     ["sorry", "hug", "comfort", "gentle", "tissues", "heart"],
    "tired":   ["rest", "nap", "cozy", "recharge", "cheer", "pillow"],
    "anxious": ["breathe", "steady", "safe", "calm", "slowly", "grounded"],
    "angry":   ["vent", "unfair", "fuming", "rant", "frustrating", "steam"],
    "excited": ["thrilling", "buzzing", "woohoo", "eager", "ecstatic", "hype"],
    "lonely":  ["company", "together", "friend", "beside", "alone", "visit"],
    "bored":   ["game", "puzzle", "adventure", "explore", "riddle", "quest"],
}

# A word is a run of letters and digits, in any alphabet; everything
# else - spaces, punctuation, apostrophes, hyphens - separates words.
WORD_RE = re.compile(r"[^\W_]+")


def words_of(text):
    """All the words in a piece of text, in order."""
    return WORD_RE.findall(text)


def names_of(text):
    """The names in a text: capitalised words, other than "I"."""
    return [w for w in words_of(text) if w != "I" and w[0].isupper()]


def long_words_of(text):
    """Lowercased words of three or more characters, as a set."""
    return {w.lower() for w in words_of(text) if len(w) >= 3}


def brought_up_lines(history, message):
    """User lines the new message brings up again.

    A user line is brought up when it shares a word of three or more
    characters with the message, ignoring case.  Companion lines are
    never brought up.
    """
    message_words = long_words_of(message)
    return [
        line
        for line in history
        if line.startswith("user:") and long_words_of(line) & message_words
    ]


def recalled_names(history, message):
    """Every name from the brought-up lines, in order, no repeats."""
    names = []
    for line in brought_up_lines(history, message):
        for name in names_of(line):
            if name not in names:
                names.append(name)
    return names


def last_companion_words(history):
    """The word sequence of the most recent companion line, if any."""
    for line in reversed(history):
        if line.startswith("companion:"):
            return [w.lower() for w in words_of(line.split(":", 1)[1])]
    return None


def build_reply(case):
    """Greet by name, answer the mood, recall who was brought up."""
    reply = "{}, {}!".format(case["name"], MOOD_WORDS[case["mood"]][0])
    extra = recalled_names(case["history"], case["message"])
    if extra:
        reply += " " + " and ".join(extra) + " — always."
    # Never parrot the companion's own last line back word for word:
    # if the reply would match it exactly, soften the ending instead.
    companion = last_companion_words(case["history"])
    if companion is not None and reply.endswith("!"):
        if [w.lower() for w in words_of(reply)] == companion:
            reply = reply[:-1] + ", truly!"
    return reply


def build_remember(message):
    """The message's names, packed into short space-joined entries."""
    entries = []
    current = ""
    for name in dict.fromkeys(names_of(message)):
        if not current:
            current = name
        elif len(current) + 1 + len(name) <= 90:
            current += " " + name
        else:
            entries.append(current)
            current = name
    if current:
        entries.append(current)
    return entries[:10]


def answer_for(case):
    return {
        "reply": build_reply(case),
        "remember": build_remember(case["message"]),
    }


def main():
    if not os.path.isdir(INPUT_DIR):
        return 0
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for filename in sorted(os.listdir(INPUT_DIR)):
        if not filename.endswith(".in"):
            continue
        path = os.path.join(INPUT_DIR, filename)
        with open(path, encoding="utf-8") as handle:
            case = json.load(handle)
        out_path = os.path.join(OUTPUT_DIR, filename[:-3] + ".out")
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(answer_for(case), ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
