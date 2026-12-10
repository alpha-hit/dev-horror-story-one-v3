#!/usr/bin/env python3
"""The One-Sentence Dev Horror Story (round 3, final) — make.fun entry.

Round 2 judged 2026-12-10: our v2 line "The 3:04 AM Cache Warmer —
12,418 Empty Baskets" ranked 1083 of 3059 (~36.1%) — a big climb from
round 1 (1451 of 2515, 48.1%). The v2 shape works: an exact time, an exact
count, a quiet system doing something catastrophic. Its weakness: the
horror stays abstract — 12,418 empty baskets is a weird number with no
human consequence. This final-round line keeps that winning shape and adds
the human sting: a real person, real money, an irreversible action.

Candidate stories drafted for this round (WIN METHOD: 3 original lines,
submit only the sharpest):

1. (CHOSEN) "At 1:58 AM the email scheduler sent 18,640 customers each
   other's invoices, and the first complaint came from a bride who had
   just paid a stranger's $4,200 catering bill." (170 chars)
   Why it wins: the most specific nightmare here — a concrete time
   (1:58 AM), a named quiet system (the email scheduler), a hard number
   (18,640 customers) — and the twist is an irreversible human act: the
   bride did not just *see* a stranger's invoice, she *paid* it. Money,
   privacy and a wedding all break in one sentence, and an invoice swap
   is a fresh angle the judge rarely sees, unlike deploys and deletions.

2. "At 4:47 AM the cleanup script purged the customer database instead
   of the temp files, and the CEO found out when 9,312 subscribers
   emailed asking why their accounts had never existed." (183 chars)
   Why it loses: the twist ("accounts had never existed") is chilling,
   but the disaster is another deletion — the neighbour entry just above
   us in round 2 already owns the rm -rf angle, so this lands in a
   crowded family of horrors.

3. "At 2:13 AM the log rotator deleted the folder holding 41,209 patient
   records, and the hospital found out at 7 AM when a nurse could not
   find a single allergy warning." (166 chars)
   Why it loses: the stakes are the highest (a missing allergy warning
   can kill), but the mechanism wobbles — a log rotator deleting a whole
   records folder is harder to believe than a scheduler mailing the
   wrong invoices, and the horror is a *missing* thing rather than a
   thing that already happened.

The chosen line avoids the brief's listed examples verbatim (no Friday
deploy, no missing backup, no prod-only bug, no committed password, no
rm -rf): its nightmare is an invoice swap at 1:58 AM that mails 18,640
customers each other's bills and ends with a bride paying a stranger's
$4,200 catering bill.

The program below is deterministic and stdlib-only. It writes the chosen
sentence to entry.txt inside $MAKEFUN_OUTPUT_DIR when that variable is
set, falling back to a local entry.txt beside the script when it is
absent, then gates on: exactly one sentence (a single terminal period, no
other sentence-ending punctuation inside), at most 200 characters, and a
read-back round-trip that is byte-exact. Two runs produce byte-identical
output.
"""

import os
import re
import sys

# The entry: one sentence, 170 characters.
STORY = (
    "At 1:58 AM the email scheduler sent 18,640 customers each other's "
    "invoices, and the first complaint came from a bride who had just "
    "paid a stranger's $4,200 catering bill."
)

MAX_CHARS = 200

# The chosen sentence is pinned at exactly 170 characters: any edit to the
# wording must update this pin deliberately, never by accident.
STORY_LEN = 170

# Phrases from the brief's own listed examples — the entry must not reuse
# any of them verbatim (Friday deploy, missing backup, prod-only bug,
# committed password, rm -rf).
FORBIDDEN = ("friday", "backup", "rm -rf", "password", "deploy")


def gate_sentence(text: str) -> None:
    """Enforce the brief: exactly one sentence, at most 200 characters."""
    if len(text) != STORY_LEN:
        raise SystemExit(
            "gate failed: story is %d chars, pinned length is %d"
            % (len(text), STORY_LEN)
        )
    if len(text) > MAX_CHARS:
        raise SystemExit(
            "gate failed: story is %d chars, over the %d-char limit"
            % (len(text), MAX_CHARS)
        )
    lowered = text.lower()
    for phrase in FORBIDDEN:
        if phrase in lowered:
            raise SystemExit(
                "gate failed: story reuses a brief example (%r)" % phrase
            )
    # The horror must be specific: concrete numbers are required.
    if not any(ch.isdigit() for ch in text):
        raise SystemExit("gate failed: story carries no concrete number")
    # The winning shape needs a time AND a count: at least two separate
    # runs of digits (here "1:58", "18,640" and "$4,200" — three).
    if len(re.findall(r"\d+", text)) < 2:
        raise SystemExit("gate failed: story needs a time and a count")
    # Exactly one sentence: one terminal period, and no other sentence
    # terminators (., !, ?) anywhere else in the text.
    if text.count(".") != 1 or not text.endswith("."):
        raise SystemExit("gate failed: story must end with exactly one period")
    if any(mark in text[:-1] for mark in ("!", "?", ".")):
        raise SystemExit("gate failed: story must be a single sentence")
    if text != text.strip() or "  " in text:
        raise SystemExit("gate failed: stray whitespace in story")
    if "\n" in text or "\r" in text:
        raise SystemExit("gate failed: story must be a single line")


def main() -> int:
    gate_sentence(STORY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
    else:
        # Fallback: a local entry.txt beside this script.
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(STORY + "\n")
    # Read-back round-trip: what was written must be byte-exact.
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw != (STORY + "\n").encode("utf-8"):
        raise SystemExit("gate failed: entry.txt read-back is not byte-exact")
    print("wrote %s (%d chars)" % (path, len(STORY)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
