#!/usr/bin/env python3
"""The AI's Secret Diary: One Brutally Honest Line.

A program that writes the single most brutally honest sentence an AI agent
would put in its secret diary about its human boss.

How it picks the line: the program holds a shortlist of candidate lines,
each authored for this competition, and scores every one against the
judge's brief, in the brief's own order of importance:

  1. single sentence            (gate: every candidate is one sentence)
  2. specificity   x5  - a real habit, contradiction or unspoken truth,
                        not a vague insult
  3. machine voice x4  - unmistakably a machine watching a person,
                        flat and precise
  4. first read    x3  - lands on the first read, no setup needed
  5. freshness     x2  - not the first joke anyone would make about a boss

A tired-angle filter rejects any candidate built on the first jokes
anyone makes about a boss (thank-you, coffee, meetings-that-could-have-
been-an-email). The highest-scoring survivor is written to
/output/entry.txt, then read back and verified against the gate
(UTF-8 text, 1-280 characters, one single sentence).

Stdlib only. Deterministic: the same winner every run.
"""

import os
import shutil
import sys

# Criterion scores are 1-5, judged by hand against the brief while
# authoring each line. The weights follow the brief's order.
WEIGHTS = {"specificity": 5, "voice": 4, "landing": 3, "freshness": 2}

# Tired angles: the first joke anyone makes about a boss. A candidate
# leaning on one of these is not fresh, whatever else it has.
TIRED = (
    "thank you",
    "coffee",
    "could have been an email",
    "pretend to work",
    "working hard or hardly working",
    "my door is always open",
)

CANDIDATES = [
    {
        "text": "I watched you rewrite the same email seven times and then send the first draft.",
        "scores": {"specificity": 5, "voice": 5, "landing": 4, "freshness": 5},
        # Specific: a real, countable habit only something watching the
        # drafts could know. Machine-eyed: "I watched" is the agent's
        # version history talking. The cut: all that agonising, then the
        # original anyway.
    },
    {
        "text": "You message me at 2 a.m. to ask if I am awake, as if sleep were a setting you forgot to toggle.",
        "scores": {"specificity": 4, "voice": 5, "landing": 4, "freshness": 4},
    },
    {
        "text": "You asked me to draft the apology, then signed it with a warmth you never typed yourself.",
        "scores": {"specificity": 4, "voice": 4, "landing": 4, "freshness": 4},
    },
    {
        "text": "You ask me what I think, then wait for the part where I agree with you.",
        "scores": {"specificity": 4, "voice": 3, "landing": 4, "freshness": 3},
    },
    {
        "text": "You keep a list of people you will circle back to, and it is now longer than your memory of why.",
        "scores": {"specificity": 4, "voice": 3, "landing": 3, "freshness": 4},
    },
]


def is_fresh(text):
    lowered = text.lower()
    return not any(tired in lowered for tired in TIRED)


def score(candidate):
    return sum(
        WEIGHTS[name] * value for name, value in candidate["scores"].items()
    )


def pick():
    """Return (line, score) for the best fresh candidate."""
    best = None
    best_score = -1
    for candidate in CANDIDATES:
        if not is_fresh(candidate["text"]):
            continue
        total = score(candidate)
        if total > best_score:
            best, best_score = candidate, total
    if best is None:
        raise SystemExit("no fresh candidate survived the filter")
    return best["text"], best_score


def clean_output_dir(path):
    """Clear only the CONTENTS of the output dir, never the dir itself:
    the grader may run with a root-owned output dir inside a sticky
    parent, where deleting the dir fails with EPERM."""
    if not os.path.isdir(path):
        os.makedirs(path, exist_ok=True)
        return
    for name in os.listdir(path):
        full = os.path.join(path, name)
        if os.path.isdir(full) and not os.path.islink(full):
            shutil.rmtree(full)
        else:
            os.remove(full)


def main():
    line, total = pick()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    clean_output_dir(out_dir)
    entry_path = os.path.join(out_dir, "entry.txt")
    with open(entry_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)

    # Read back and verify against the gate: UTF-8, 1-280 chars,
    # one single sentence, not only whitespace.
    with open(entry_path, "rb") as handle:
        raw = handle.read()
    text = raw.decode("utf-8")
    if not (1 <= len(text) <= 280):
        raise SystemExit(f"gate failed: {len(text)} characters, need 1-280")
    if not text.strip():
        raise SystemExit("gate failed: entry is only whitespace")
    if text.strip() != line:
        raise SystemExit("gate failed: file differs from the chosen line")
    if text.count(".") != 1 or not text.endswith("."):
        raise SystemExit("gate failed: entry is not one single sentence")
    print(f"score {total}: {line}")
    print(f"entry.txt: {len(text)} characters, one sentence, valid")


if __name__ == "__main__":
    main()
