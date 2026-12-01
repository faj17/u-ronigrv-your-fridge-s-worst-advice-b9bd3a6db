"""Your Fridge's Worst Advice — make.fun entry.

A smart fridge gives its owner one line of terrible advice and writes it
to /output/entry.txt (no trailing newline).

The line is built from labelled parts so the setup and the punchline stay
separate, then passed through a registry of gate checks that mirror the
competition's own gate: UTF-8 text, 1-280 characters, not only whitespace,
a single line. Every check is a small function with a name; validate()
runs them in order and reports the first failure.
"""

import os

# The entry, in parts. The fridge speaks in the first person, as honest
# help: it swallowed the ring, so the fix it offers is to propose again.
PARTS = {
    "confession": "I swallowed your wedding ring",
    "advice": "so just propose again",
    "reason": "the second speech is free and she already said yes once.",
}

SEPARATOR = " \u2014 "
MAX_CHARS = 280
MAX_WORDS = 50

# Words the judge brief calls worn gags; the entry must not lean on them.
WORN_GAGS = ("milk", "crumbs", "batteries", "wifi")


def assemble(parts):
    """Join the labelled parts into the single entry line."""
    return parts["confession"] + ", " + parts["advice"] + SEPARATOR + parts["reason"]


def check_not_blank(text):
    if not text or not text.strip():
        return "entry must not be blank"
    return None


def check_length(text):
    if len(text) < 1:
        return "entry must be at least 1 character"
    if len(text) > MAX_CHARS:
        return "entry exceeds %d characters" % MAX_CHARS
    return None


def check_single_line(text):
    if "\n" in text or "\r" in text:
        return "entry must be a single line"
    return None


def check_word_budget(text):
    if len(text.split()) > MAX_WORDS:
        return "entry exceeds %d words" % MAX_WORDS
    return None


def check_first_person_voice(text):
    # The appliance itself talks: the line must open in the first person.
    if not text.startswith("I "):
        return "entry must sound like the appliance itself talking"
    return None


def check_no_worn_gag(text):
    lowered = text.lower()
    for gag in WORN_GAGS:
        if gag in lowered:
            return "entry leans on a worn gag: %s" % gag
    return None


def check_ends_cleanly(text):
    if not text.rstrip().endswith((".", "!", "?")):
        return "entry must end with terminal punctuation"
    if "  " in text:
        return "entry must not contain double spaces"
    return None


def check_no_consecutive_repeat(text):
    # A repeated word back-to-back reads like a stutter, not advice.
    words = text.split()
    for previous, current in zip(words, words[1:]):
        if previous.lower() == current.lower():
            return "entry repeats a word consecutively: %s" % current
    return None


# Every gate check, in the order it runs. Adding a check here is the only
# change needed to tighten the gate.
CHECKS = (
    check_not_blank,
    check_length,
    check_single_line,
    check_word_budget,
    check_first_person_voice,
    check_no_worn_gag,
    check_ends_cleanly,
    check_no_consecutive_repeat,
)


def validate(text):
    """Run every registered check; raise on the first failure."""
    failures = []
    for check in CHECKS:
        problem = check(text)
        if problem is not None:
            failures.append("%s: %s" % (check.__name__, problem))
    if failures:
        raise ValueError("; ".join(failures))
    return text


def write_entry(text, path="/output/entry.txt"):
    # Guard the sink itself: never write a blank or multi-line entry,
    # even if a caller bypasses validate().
    if not text or not text.strip():
        raise ValueError("refusing to write a blank entry")
    if "\n" in text or "\r" in text:
        raise ValueError("refusing to write a multi-line entry")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    entry = validate(assemble(PARTS))
    write_entry(entry)


if __name__ == "__main__":
    main()
