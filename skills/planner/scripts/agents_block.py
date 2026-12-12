#!/usr/bin/env python3
"""Put the mvw-skills block in the AGENTS.md of a project.

Usage:
    agents_block.py [PROJECT_FOLDER] [--block FILE]

PROJECT_FOLDER defaults to the current folder. FILE defaults to
agents-block.md in the folder above this script.

The script puts the text of FILE between the lines
"<!-- mvw-skills:start -->" and "<!-- mvw-skills:end -->" of AGENTS.md.
It appends the block when AGENTS.md has no markers, and it creates AGENTS.md
when there is none. It replaces only the text between the markers when that
text differs from FILE. It does not write the file when the text is the same.
It keeps the line endings of the file (CRLF or LF) and does not change any
text outside the markers.

The script prints one line for the result:
    AGENTS.md: created with the mvw-skills block
    AGENTS.md: added the mvw-skills block
    AGENTS.md: updated the mvw-skills block
    AGENTS.md: the mvw-skills block is up to date

Before the result line, the script prints one "WARNING:" line for each
CLAUDE.md in the project folder or above it that has no line "@AGENTS.md".
Claude Code does not read AGENTS.md then. A warning does not change the exit
code.

Exit codes: 0 on success; 1 when AGENTS.md has one marker without the other,
or a marker more than one time (the script writes nothing); 2 when the block
file is missing or the project folder is not readable.
"""

import argparse
import sys
from pathlib import Path

START = "<!-- mvw-skills:start -->"
END = "<!-- mvw-skills:end -->"
IMPORT_LINE = "@AGENTS.md"


def find_markers(lines):
    """Return (start index, end index) of the markers, or None for no marker.

    Raise ValueError when the markers are broken.
    """
    texts = [line.decode("utf-8", "replace").strip() for line in lines]
    starts = [i for i, text in enumerate(texts) if text == START]
    ends = [i for i, text in enumerate(texts) if text == END]
    if not starts and not ends:
        return None
    if len(starts) != 1 or len(ends) != 1 or ends[0] < starts[0]:
        raise ValueError(
            f"{len(starts)} start marker(s) and {len(ends)} end marker(s) "
            "(expected one of each, start first)"
        )
    return starts[0], ends[0]


def warn_about_claude_md(folder):
    """Print a warning for each CLAUDE.md of the folder and above that hides AGENTS.md."""
    for current in [folder, *folder.parents]:
        path = current / "CLAUDE.md"
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not any(line.strip() == IMPORT_LINE for line in text.splitlines()):
            print(
                f"WARNING: {path} does not import AGENTS.md, so Claude Code does not "
                f"read AGENTS.md. Add the line {IMPORT_LINE} to it, or delete it."
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument(
        "--block",
        default=str(Path(__file__).resolve().parent.parent / "agents-block.md"),
    )
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(args.project).resolve()
    if not folder.is_dir():
        print(f"error: {folder} is not a folder", file=sys.stderr)
        sys.exit(2)
    try:
        block = Path(args.block).read_bytes()
    except OSError as error:
        print(f"error: cannot read the block file: {error}", file=sys.stderr)
        sys.exit(2)

    agents = folder / "AGENTS.md"
    try:
        data = agents.read_bytes() if agents.is_file() else None
    except OSError as error:
        print(f"error: cannot read {agents}: {error}", file=sys.stderr)
        sys.exit(2)
    eol = b"\r\n" if data and b"\r\n" in data else b"\n"
    block_lines = block.replace(b"\r\n", b"\n").split(b"\n")
    if block_lines and block_lines[-1] == b"":
        block_lines.pop()
    body = b"".join(line + eol for line in block_lines)
    region = START.encode() + eol + body + END.encode() + eol

    warn_about_claude_md(folder)

    if data is None:
        new, result = region, "created with the mvw-skills block"
    else:
        lines = data.splitlines(keepends=True)
        try:
            markers = find_markers(lines)
        except ValueError as error:
            print(f"AGENTS.md: broken mvw-skills markers: {error}")
            sys.exit(1)
        if markers is None:
            lead = b"" if not data or data.endswith(b"\n") else eol
            gap = eol if data else b""
            new, result = data + lead + gap + region, "added the mvw-skills block"
        else:
            first, last = markers
            current = b"".join(lines[first + 1 : last])
            if current == body:
                new, result = data, "the mvw-skills block is up to date"
            else:
                new = b"".join(lines[: first + 1]) + body + b"".join(lines[last:])
                result = "updated the mvw-skills block"
    if new != data:
        try:
            agents.write_bytes(new)
        except OSError as error:
            print(f"error: cannot write {agents}: {error}", file=sys.stderr)
            sys.exit(2)
    print(f"AGENTS.md: {result}")


if __name__ == "__main__":
    main()
