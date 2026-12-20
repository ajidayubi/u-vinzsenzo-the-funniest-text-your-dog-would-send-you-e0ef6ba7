#!/usr/bin/env python3
"""Write one text message from a dog who has just been given a phone.

Several candidate texts are scored on the things that make a dog text
land: concrete dog-world nouns, a callback (a word that returns for the
punchline), short deadpan sentence beats, and a length that reads at a
glance. Familiar premises (mailman, squirrel, chewed shoe) are penalised.
The best-scoring line is written as a single line to entry.txt.
"""

import os
import re
from pathlib import Path

CANDIDATES = [
    "update: i found the squeak inside the duck and removed it. surgery "
    "went great. he's just a duck now. send another patient. no questions.",
    "emergency: the cat took my sunbeam and is blinking at me like she "
    "pays the mortgage. either move her, or move the sun six inches left.",
    "you put my treats on the top shelf 'for my health', then ate cheese "
    "at 1am standing in the fridge light. i saw everything. we need to talk.",
    "i've carried this stick for six blocks and you keep saying 'drop it' "
    "like it isn't load-bearing. this stick is holding our whole walk together.",
    "you fake-threw the ball again. i ran to another zip code for a lie. "
    "from now on i fetch, you apologize, and we never speak of the driveway.",
    "i barked at my reflection for ten minutes and he barked back every "
    "time. either we have a second dog, or i owe myself an apology and a treat.",
]

# Concrete things from a dog's actual day; specificity beats abstraction.
DOG_NOUNS = {
    "squeak", "duck", "treat", "treats", "stick", "ball", "fetch", "cat",
    "sunbeam", "cheese", "fridge", "walk", "barked", "reflection", "shelf",
    "patient", "surgery", "driveway", "zip",
}

# Premises every dog joke has already used.
CLICHES = {"mailman", "squirrel", "shoe", "shoes", "roomba", "vacuum",
           "bacon", "pawsome", "ruff", "puppy-dog"}


def score(line):
    words = re.findall(r"[a-z']+", line.lower())
    points = 0.0
    # Concrete dog-world detail.
    points += 2.0 * len(set(words) & DOG_NOUNS)
    # A callback: a concrete noun that comes back for the punchline.
    seen = {}
    for word in words:
        if word in DOG_NOUNS:
            seen[word] = seen.get(word, 0) + 1
    points += 4.0 * sum(1 for count in seen.values() if count > 1)
    # Short deadpan beats read like real texts; long clauses do not.
    beats = [b for b in re.split(r"[.!?]+", line) if b.strip()]
    points += 1.5 * len(beats)
    points -= 0.15 * max(0, max(len(b.split()) for b in beats) - 10)
    # A short final beat is the punchline landing.
    if len(beats[-1].split()) <= 3:
        points += 3.0
    # Sweet spot: long enough for a setup and twist, short enough to glance.
    if 110 <= len(line) <= 155:
        points += 5.0
    points -= 0.05 * abs(len(line) - 135)
    # Familiar premises and puns wear thin.
    points -= 6.0 * len(set(words) & CLICHES)
    return points


def main():
    valid = [c for c in CANDIDATES
             if 1 <= len(c) <= 160 and c.strip() and "\n" not in c]
    best = max(valid, key=score)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.txt").write_text(best + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
