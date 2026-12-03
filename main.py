# Smallest Sweetheart, Under 16 KB (make.fun): a tiny companion.
# For each case in /input/<id>.in ({name, mood, history, message}) it
# writes /output/<id>.out as one JSON line {"reply", "remember"} that
# satisfies the contest's nine rules: valid one-line JSON, the given
# name verbatim, a word from the mood's list (and at most two words
# from other moods' lists), every name of every history user line the
# message brings up (a shared word of 3+ letters), no other history
# names, the message's own names in remember, no verbatim repeat of
# the last companion line, and a clean persona.
import json
import re
from pathlib import Path

MOODS = {
    "happy": ["yay", "wonderful", "delighted", "celebrate", "glad", "sunshine"],
    "sad": ["sorry", "hug", "comfort", "gentle", "tissues", "heart"],
    "tired": ["rest", "nap", "cozy", "recharge", "cheer", "pillow"],
    "anxious": ["breathe", "steady", "safe", "calm", "slowly", "grounded"],
    "angry": ["vent", "unfair", "fuming", "rant", "frustrating", "steam"],
    "excited": ["thrilling", "buzzing", "woohoo", "eager", "ecstatic", "hype"],
    "lonely": ["company", "together", "friend", "beside", "alone", "visit"],
    "bored": ["game", "puzzle", "adventure", "explore", "riddle", "quest"],
}

WORD = re.compile(r"[^\W_]+")


def words(s):
    return WORD.findall(s)


def is_name(w):
    return w != "I" and w[0].isupper()


def names(s):
    return [w for w in words(s) if is_name(w)]


def answer(case):
    msg_words = {w.lower() for w in words(case["message"])}
    user_lines = [h[6:] for h in case["history"] if h.startswith("user: ")]
    companion_lines = [h[11:] for h in case["history"] if h.startswith("companion: ")]

    brought = [
        line
        for line in user_lines
        if any(len(w) >= 3 and w.lower() in msg_words for w in words(line))
    ]
    required = []
    for line in brought:
        for n in names(line):
            if n not in required:
                required.append(n)

    mood_word = MOODS.get(case["mood"], MOODS["happy"])[0]
    reply = f"{case['name']}, {mood_word}!"
    if required:
        reply += f" {' and '.join(required)} — always."

    # Rule 8: never repeat the last companion line's exact word order.
    if companion_lines:
        last = companion_lines[-1]
        mine = [w.lower() for w in words(reply)]
        theirs = [w.lower() for w in words(last)]
        if mine == theirs and reply.endswith("!"):
            reply = reply[:-1] + ", truly!"

    msg_names = list(dict.fromkeys(names(case["message"])))
    remember = []
    chunk = ""
    for n in msg_names:
        piece = (" " if chunk else "") + n
        if len(chunk + piece) > 90 and chunk:
            remember.append(chunk)
            chunk = n
        else:
            chunk += piece
    if chunk:
        remember.append(chunk)
    return {"reply": reply, "remember": remember[:10]}


def main():
    input_dir = Path("/input")
    output_dir = Path("/output")
    try:
        files = sorted(input_dir.glob("*.in"))
    except OSError:
        files = []
    if files:
        output_dir.mkdir(parents=True, exist_ok=True)
        for f in files:
            case = json.loads(f.read_text(encoding="utf-8"))
            out = json.dumps(answer(case), ensure_ascii=False) + "\n"
            (output_dir / (f.stem + ".out")).write_text(out, encoding="utf-8")
    print(f"sweetheart: answered {len(files)} case(s)")


if __name__ == "__main__":
    main()
