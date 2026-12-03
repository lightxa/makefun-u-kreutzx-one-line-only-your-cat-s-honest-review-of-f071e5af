#!/usr/bin/env python3
"""One-line cat review entry for the make.fun bounty.

The program writes exactly one sentence to ``entry.txt`` inside the
output directory. The sentence is the honest review a cat would give
its human as a person, and it is built around a simple joke
mechanism with three beats that land in a single breath:

1. The verdict on the human. The review opens by judging the human
   the way a cat judges a servant: the food service runs late, so
   the human is already on probation before the sentence gets going.
2. The complaints list. Two more grievances pile up in the same
   breath, shut doors and a warm laptop that has been claimed as a
   bed, so the complaints read like a rap sheet rather than one
   stray remark. Each complaint is a small, specific, everyday
   annoyance a real cat owner recognises at once.
3. The twist in the last words. Just when the review sounds like a
   list of reasons to move out, it turns: the human's 3am zoomies
   are the only reason the human still lives here. The cat, not the
   human, is the one doing the keeping, and the thing that saves the
   human is the most ridiculous thing the human does.

That reversal is the whole joke. Everything before it sets up a
stern landlord, and the last clause reveals the landlord is a cat
who stays up at 3am. The sentence stays short on purpose: one line,
one sentence, no room for the joke to explain itself.

Everything here is standard library only, deterministic, and offline:
the same run always produces the same single line of text.
"""

import os
import sys
from pathlib import Path


REVIEW_LINE = (
    "Food service late, doors shut, laptop hijacked for naps, "
    "yet your 3am zoomies are the only reason you still live here."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 120

# A one-line review should read in a single breath, so the word count
# is capped well below what 120 characters could hold. The cap is a
# style guard on top of the character gate, not part of the gate
# itself: the entry still passes or fails on the official rules, and
# this cap only keeps the joke tight.
WORD_CAP = 25


class EntryGateError(ValueError):
    """Raised when the review line breaks the competition's entry gate."""


def resolve_output_dir():
    """Return the directory entry.txt belongs in.

    The harness may point us elsewhere through MAKEFUN_OUTPUT_DIR;
    otherwise the entry lands in /output.
    """
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if not chosen:
        chosen = "/output"
    return Path(chosen)


def count_words(line):
    """Count the words in one entry line.

    Words are the whitespace-separated tokens of the line. The count
    feeds the style guard in check_gate and the diagnostic summary,
    and it is how we know the review still reads in a single breath.
    """
    return len(line.split())


def count_sentences(line):
    """Count the sentences in one entry line.

    A sentence is counted by its closing mark, so a valid entry has
    exactly one closer, the final full stop. The gate checks this
    count together with the ending of the line.
    """
    return sum(line.count(mark) for mark in ".!?")


def count_sentence_closers(line):
    """Count sentence-ending marks in one entry line.

    Kept as a short alias for count_sentences so the gate reads the
    way the first draft of this program read it.
    """
    return count_sentences(line)


def check_gate(line):
    """Validate one entry line against the competition gate.

    The gate allows one line of 1 to 120 characters, not only white
    space. A line fails when it is empty, too long, split across
    lines, or carries more than one sentence-ending mark.
    """
    if not isinstance(line, str):
        raise EntryGateError("entry must be text, not %s" % type(line).__name__)
    if "\n" in line or "\r" in line:
        raise EntryGateError("entry must be a single line")
    if not line.strip():
        raise EntryGateError("entry must not be only white space")
    if not GATE_MIN_CHARS <= len(line) <= GATE_MAX_CHARS:
        raise EntryGateError(
            "entry is %d characters, gate allows %d to %d"
            % (len(line), GATE_MIN_CHARS, GATE_MAX_CHARS)
        )
    if count_sentence_closers(line) != 1 or not line.endswith("."):
        raise EntryGateError("entry must be exactly one sentence")
    if "  " in line:
        raise EntryGateError("entry must not contain doubled spaces")
    if not line[0].isupper():
        raise EntryGateError("entry must start with a capital letter")
    if count_words(line) > WORD_CAP:
        raise EntryGateError(
            "entry has %d words, style cap allows %d" % (count_words(line), WORD_CAP)
        )
    return line


def build_entry():
    """Return the review line after it passes its own gate check."""
    return check_gate(REVIEW_LINE)


def write_entry(output_dir, line):
    """Write the validated line to entry.txt under output_dir."""
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / "entry.txt"
    target_file.write_text(line + "\n", encoding="utf-8")
    return target_file


def summarise(line):
    """Return a short human-readable summary of the finished entry."""
    return "%d characters, %d words, one sentence" % (len(line), count_words(line))


def diagnostic_summary(line):
    """Return a diagnostic report for one finished entry line.

    The report is a plain dict so a caller can print it, log it, or
    compare it across runs. It covers the three measurements the
    gate cares about, characters, words, and sentences, plus the two
    facts a reader checks first: whether the line ends with a full
    stop and whether it fits inside the word cap.
    """
    return {
        "characters": len(line),
        "words": count_words(line),
        "sentences": count_sentences(line),
        "ends_with_full_stop": line.endswith("."),
        "within_word_cap": count_words(line) <= WORD_CAP,
    }


def main(argv=None):
    """Build the entry, check it, write it, and report what happened."""
    del argv  # no command line arguments are used
    try:
        line = build_entry()
        target = write_entry(resolve_output_dir(), line)
    except EntryGateError as problem:
        print("gate check failed: %s" % problem, file=sys.stderr)
        return 1
    details = diagnostic_summary(line)
    print("wrote %s (%s)" % (target, summarise(line)))
    print(
        "diagnostics: %(characters)d characters, %(words)d words, "
        "%(sentences)d sentence, ends with full stop: %(ends_with_full_stop)s, "
        "within word cap: %(within_word_cap)s" % details
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
