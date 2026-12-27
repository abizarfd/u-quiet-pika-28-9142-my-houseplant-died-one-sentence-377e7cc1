import os
import re
from pathlib import Path


CANDIDATES = [
    "While you were on holiday for nine days, your neighbour watered your fake cactus twice and forgot me, so I died quietly to spare you both the awkward text.",
    "Nine days on holiday, one glass of water from your brother, and I held on until your flight landed just so you would have to watch.",
    "While you holidayed for twelve days, Marta watered the doormat, photographed my good side, and I died facing the wall in protest.",
]

STOCK_PUNS = (
    "leaf me alone",
    "rooting for you",
    "photosynthesis",
    "turn over a new leaf",
    "i wet my plants",
    "fern-get",
    "thyme",
)

NUMBER_WORDS = {
    "one", "two", "twice", "three", "four", "five", "six", "seven",
    "eight", "nine", "ten", "eleven", "twelve", "fourteen",
}

CONCRETE_THINGS = {
    "cactus", "doormat", "glass", "flight", "wall", "text", "neighbour",
    "brother", "marta", "photographed",
}

PETTY_WORDS = {
    "forgot", "quietly", "spare", "awkward", "protest", "watch",
    "fake", "twice", "facing",
}


def validate(sentence):
    if not isinstance(sentence, str):
        return False
    if not 1 <= len(sentence) <= 200:
        return False
    if "\n" in sentence or "\r" in sentence:
        return False
    if sentence != sentence.strip():
        return False
    if "  " in sentence:
        return False
    if sentence.count(".") + sentence.count("!") + sentence.count("?") != 1:
        return False
    if not sentence.endswith((".", "!", "?")):
        return False
    lowered = sentence.lower()
    if "http" in lowered or "www." in lowered or "@" in sentence:
        return False
    plant_signal = any(
        word in lowered
        for word in ("i died", "watered", "cactus", "leaf", "root", "plant")
    )
    away_signal = any(
        word in lowered
        for word in ("holiday", "holidayed", "away", "forgot", "neglect")
    )
    return plant_signal and away_signal


def audit(sentence):
    lowered = sentence.lower()
    words = re.findall(r"[a-z']+", lowered)
    score = 0
    score += 14 * sum(1 for word in words if word in NUMBER_WORDS)
    score += 9 * sum(1 for word in set(words) if word in CONCRETE_THINGS)
    score += 11 * sum(1 for word in set(words) if word in PETTY_WORDS)
    if any(name in sentence for name in ("Marta", "neighbour", "brother")):
        score += 12
    closing = words[-4:] if len(words) >= 4 else words
    if any(word in PETTY_WORDS for word in closing):
        score += 18
    if 110 <= len(sentence) <= 175:
        score += 20
    elif 80 <= len(sentence) <= 190:
        score += 6
    for pun in STOCK_PUNS:
        if pun in lowered:
            score -= 45
    if lowered.count(",") > 3:
        score -= 8
    if "fake" in words and "forgot" in words:
        score += 22
    if "awkward text" in lowered:
        score += 16
    return score


def choose():
    valid = [sentence for sentence in CANDIDATES if validate(sentence)]
    if not valid:
        raise ValueError("no candidate passed validation")
    return max(valid, key=lambda sentence: (audit(sentence), -len(sentence)))


def main():
    sentence = choose()
    output = Path(os.environ.get("OUTPUT_PATH", "/output/entry.txt"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(sentence, encoding="utf-8")


if __name__ == "__main__":
    main()
