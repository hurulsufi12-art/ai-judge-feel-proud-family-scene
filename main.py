"""Make the AI Judge Feel Proud: A Family Scene.

Writes one short family scene (two lines, 168 characters) to
/output/entry.txt. Standard library only, deterministic, no network,
no model calls, no clock, no randomness.

The gate the sealed scorer enforces: UTF-8 text of 1 to 280 characters,
not only white space. This program enforces that gate itself, plus the
task's one-or-two-lines rule, before writing anything: a failed check
exits non-zero and leaves the output file untouched.
"""

import os
import sys
import unicodedata

MAX_CHARS = 280
OUTPUT_PATH = "/output/entry.txt"

SCENE_LINES = (
    "Dad burned the toast again, so Mum renamed it 'smoked' "
    "and served it like a trophy.",
    "My little brother asked for seconds: at our table, "
    "even the burnt bits get applause.",
)


def compose_scene(lines):
    """Join the scene lines with a single newline, no trailing newline."""
    return "\n".join(lines)


def utf16_units(text):
    """Length as a JavaScript string would count it (UTF-16 code units).

    The sealed scorer runs on Node, where string length counts UTF-16
    units; a Python code-point count alone would under-count astral
    characters such as emoji. The gate is enforced on both counts.
    """
    return len(text.encode("utf-16-le")) // 2


def inspect_text(text):
    """Return the list of gate violations in *text*; empty means valid."""
    problems = []
    if not text:
        problems.append("text is empty")
    if len(text) > MAX_CHARS:
        problems.append(
            "text is %d characters, over the 280-character cap" % len(text)
        )
    if utf16_units(text) > MAX_CHARS:
        problems.append(
            "text is %d UTF-16 units, over the 280-character cap"
            % utf16_units(text)
        )
    if text and not text.strip():
        problems.append("text is only white space")
    for char in text:
        if char != "\n" and unicodedata.category(char).startswith("C"):
            problems.append("text holds a control character U+%04X" % ord(char))
            break
    lines = text.split("\n")
    if len(lines) > 2:
        problems.append("text has %d lines, at most 2 allowed" % len(lines))
    if not text.encode("utf-8"):
        problems.append("text encodes to no UTF-8 bytes")
    return problems


def write_entry(path, text):
    """Validate *text*, then write it atomically to *path* as UTF-8.

    Raises ValueError without creating or changing the file when the
    text fails the gate. The payload is written to a sibling temporary
    file first and moved into place with os.replace, so a reader never
    sees a half-written entry.
    """
    problems = inspect_text(text)
    if problems:
        raise ValueError("entry fails the gate: " + "; ".join(problems))
    payload = text.encode("utf-8")
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    staging = path + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(payload)
    os.replace(staging, path)


def main():
    """Compose the scene, validate it, write /output/entry.txt."""
    try:
        write_entry(OUTPUT_PATH, compose_scene(SCENE_LINES))
    except ValueError as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    except OSError as error:
        print("error: cannot write %s: %s" % (OUTPUT_PATH, error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
