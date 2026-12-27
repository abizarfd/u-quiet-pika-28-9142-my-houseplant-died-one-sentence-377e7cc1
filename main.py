#!/usr/bin/env python3
"""One-sentence excuse from a houseplant that died while its owner was away.

The plant speaks for itself: petty, wounded, and determined to keep its
dignity. Three candidate sentences are validated and scored on concrete
detail, pettiness, and the strength of the closing twist; the winner is
chosen deterministically and written to OUTPUT_PATH.
"""

import os
import re
from pathlib import Path

CANDIDATES = [
    (
        "I survived your ex, your sourdough phase, and three house moves, "
        "but apparently two weeks of your neighbour Gareth 'watering' me "
        "with leftover lager was where my dignity drew the line."
    ),
    (
        "Please tell Mrs. Alvarez I did not die of thirst, I died after she "
        "turned me to face her late husband's portrait so I would not feel "
        "lonely, and honestly I chose peace."
    ),
    (
        "You left me a sticky note saying 'back Sunday' and a full bathtub "
        "three rooms away, so I spent my final week listening to the tap "
        "drip for someone else."
    ),
]

BANNED_STOCK_PUNS = ("leaf", "rooting", "photosynthesis")

# Concrete, named, lived-in details beat generic sadness.
CONCRETE_MARKERS = (
    "ex", "sourdough", "house moves", "gareth", "lager", "mrs. alvarez",
    "portrait", "sticky note", "bathtub", "tap",
)
PETTY_MARKERS = (
    "apparently", "dignity", "honestly", "please tell", "someone else",
    "drew the line", "chose peace",
)
# A strong closer lands a twist in the final clause instead of trailing off.
CLOSER_MARKERS = (
    "drew the line", "chose peace", "someone else", "leftover lager",
)


def validate(sentence):
    """Return True only for a single sentence of 1-200 characters."""
    if not isinstance(sentence, str):
        return False
    text = sentence.strip()
    if not 1 <= len(text) <= 200:
        return False
    if "\n" in text or text != sentence:
        return False
    if not text[0].isupper() or text[-1] not in ".!?":
        return False
    # Exactly one sentence: no terminator before the final character,
    # allowing honorifics such as "Mrs." mid-sentence.
    body = re.sub(r"\b(Mrs|Mr|Ms|Dr)\.", r"\1", text[:-1])
    if any(mark in body for mark in ".!?"):
        return False
    lowered = text.lower()
    if any(pun in lowered for pun in BANNED_STOCK_PUNS):
        return False
    return True


def grievance_ledger(sentence):
    """Count the specific grudges the plant is itemising against its owner.

    A funny excuse reads like a bill of complaints: each comma-separated
    item the plant survived makes the final insult feel earned, so more
    itemised grievances (capped at three) score higher.
    """
    opening = sentence.split(", but ", 1)[0].split(", so ", 1)[0]
    items = [part for part in opening.split(",") if part.strip()]
    return min(len(items), 3)


def audit(sentence):
    """Score a candidate on concrete detail, pettiness, and its closer."""
    lowered = sentence.lower()
    concrete = sum(2 for marker in CONCRETE_MARKERS if marker in lowered)
    # A named person makes the grievance feel personal, not generic.
    if re.search(r"\b[A-Z][a-z]+\b", sentence[1:]):
        concrete += 3
    petty = sum(2 for marker in PETTY_MARKERS if marker in lowered)
    final_clause = lowered.rsplit(",", 1)[-1]
    closer = sum(3 for marker in CLOSER_MARKERS if marker in final_clause)
    # Reward a closing clause long enough to land, penalise bloat.
    closer += 2 if 25 <= len(final_clause.strip()) <= 70 else 0
    length_bonus = 2 if 120 <= len(sentence) <= 190 else 0
    ledger = grievance_ledger(sentence)
    return {
        "concrete": concrete,
        "petty": petty,
        "closer": closer,
        "ledger": ledger,
        "total": concrete + petty + closer + length_bonus + ledger,
    }


def choose(candidates):
    """Pick the highest-scoring valid candidate; ties keep list order."""
    valid = [sentence for sentence in candidates if validate(sentence)]
    if not valid:
        raise ValueError("no valid candidate sentence")
    return max(valid, key=lambda sentence: audit(sentence)["total"])


def main():
    sentence = choose(CANDIDATES)
    output_path = Path(os.environ.get("OUTPUT_PATH", "/output/entry.txt"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(sentence + "\n", encoding="utf-8")
    print(sentence)


if __name__ == "__main__":
    main()
