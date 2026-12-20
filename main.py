#!/usr/bin/env python3
"""Write the funniest one-line text a dog would send its owner.

The joke that lands hardest is not the loudest one. A dog texting like a
tired professional reporting an incident -- flat, specific, faintly proud,
and completely unaware anything is wrong -- beats generic cute-dog lines.
So this program keeps a small pool of candidate texts, scores each one for
deadpan structure, concrete detail, beat count and length, and writes the
winner to entry.txt in the output directory.
"""

import os
import re

MAX_CHARS = 160
MIN_CHARS = 1

# Fresh candidates, each written as a single lowercase text message.
CANDIDATES = [
    # Revision: both surgery jokes in one report -- the clinical
    # "prognosis: quiet" beat AND the blunt "no questions" closer,
    # which the first run showed were split across two candidates.
    "update: found the squeak inside the duck. removed it. surgery "
    "went great. he's just a duck now. prognosis: quiet. send "
    "another patient. no questions.",
    # A dog reporting toy surgery like a surgeon leaving a voicemail.
    "update: i found the squeak inside the duck and removed it. "
    "surgery went great. he's just a duck now. send another patient. "
    "no questions.",
    # Same premise, tighter beats and a clinical prognosis joke.
    "update: found the squeak inside the duck. removed it. surgery "
    "went great. he's just a duck now. prognosis: quiet. send "
    "another patient.",
    # Heroic mailman defence, confessed couch damage.
    "mom. the mailman came again. i barked for 40 minutes. he left. "
    "you're welcome. also i ate the couch cushion. unrelated.",
    # Legal defence for trash-can crimes.
    "quick question. if the trash can was already on the floor, is "
    "it still stealing? asking for me. i regret nothing.",
    # Separation anxiety measured in dog years.
    "you left 6 minutes ago. it's been 4 years. i have eaten your "
    "left shoe as a memorial. please hurry home.",
    # Window squirrel, handled emotionally.
    "i saw a squirrel through the window and handled it emotionally. "
    "no physical contact. still counts as a win. treats?",
    # A last will and testament about a tennis ball.
    "the vacuum is in the closet plotting again. i am guarding the "
    "hallway. if i don't make it, the tennis ball under the fridge "
    "is yours.",
]

# Words that signal a specific, visual, dog-world detail rather than a
# generic sentiment. Specificity is what makes a short joke memorable.
CONCRETE_WORDS = {
    "squeak", "duck", "surgery", "patient", "mailman", "couch",
    "cushion", "trash", "shoe", "squirrel", "window", "vacuum",
    "closet", "hallway", "tennis", "fridge", "prognosis",
}

# Flat professional phrases: the comedy comes from a dog borrowing the
# register of a report, a lawyer, or a doctor.
DEADPAN_PHRASES = [
    "update:", "went great", "no questions", "prognosis:",
    "unrelated", "asking for me", "regret nothing", "still counts",
    "you're welcome", "quick question",
]


def score(text):
    """Score one candidate text; higher is funnier and safer."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        return -1000.0
    if "\n" in text or text != text.strip():
        return -1000.0

    points = 0.0

    # Length: enough room for a setup and a turn, short enough to read
    # like a text. The sweet spot sits around 120-145 characters.
    points -= abs(len(text) - 132) * 0.08

    # Beats: each short sentence is a comic step. Four to six beats let
    # the premise escalate without rambling.
    beats = [b for b in re.split(r"[.!?]+", text) if b.strip()]
    points += min(len(beats), 6) * 1.6
    if len(beats) > 6:
        points -= (len(beats) - 6) * 1.2

    # Short final beat: a blunt closer lands like a punchline.
    if beats and len(beats[-1].strip()) <= 22:
        points += 2.0

    # Revision: not all short closers are equal. A closer that shuts
    # down follow-up ("no questions", "unrelated") is the last laugh;
    # a closer that merely continues the scene ("send another
    # patient") wastes the final position. Reward the shutdown.
    if beats and beats[-1].strip().lower() in {
        "no questions", "unrelated", "i regret nothing", "treats",
    }:
        points += 2.5

    # Revision: reward a complete borrowed-profession chain. One
    # clinical word is a gag; surgery + prognosis + patient is a
    # whole character the reader instantly pictures.
    lowered_words = set(re.findall(r"[a-z']+", text.lower()))
    if {"surgery", "prognosis", "patient"} <= lowered_words:
        points += 2.0

    # Concrete dog-world detail.
    words = set(re.findall(r"[a-z']+", text.lower()))
    points += len(words & CONCRETE_WORDS) * 1.1

    # Deadpan professional register.
    lowered = text.lower()
    points += sum(1.4 for phrase in DEADPAN_PHRASES if phrase in lowered)

    # All-lowercase reads like an actual text; shouting does not.
    if text == lowered:
        points += 1.5
    if "!" in text:
        points -= 1.0

    # A turn word ("now", "also", "still") signals the joke pivots.
    if any(w in words for w in ("now", "also", "still", "again")):
        points += 1.0

    return round(points, 2)


def main():
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    winner = ranked[0]
    assert MIN_CHARS <= len(winner) <= MAX_CHARS
    assert "\n" not in winner

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(winner + "\n")

    for text in ranked:
        print(f"{score(text):6.2f}  {len(text):3d}  {text}")
    print(f"\nwinner ({len(winner)} chars) -> {out_path}")


if __name__ == "__main__":
    main()
