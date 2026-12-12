#!/usr/bin/env python3
"""List what proves each scenario of a spec, and find the tags that name no scenario.

Usage, from the project root (the folder that holds openspec/):
    spec_coverage.py (--change <name> | --all) [path ...]

--change <name> reads the scenarios under "## ADDED Requirements" and
"## MODIFIED Requirements" of openspec/changes/<name>/specs/**/spec.md. It skips
"## REMOVED Requirements" and "## RENAMED Requirements". --all reads every scenario
of openspec/specs/**/spec.md. The capability of a scenario is the folder path under
specs/, joined by "/".

A tag is a line "spec: <capability> / <Scenario name>", after an optional comment
marker or list marker. The capability is parts of letters, digits, "_" and "-",
joined by "/". So the placeholder with angle brackets is not a tag. A tag in a .md
file is a manual check. A tag in any other file is a test.

With paths, the script searches only those files and folders. With no path, it
searches the project root except openspec/, plans/, .agents/, .claude/ and .git/.
It skips a file that does not decode as UTF-8.

Output: each scenario of the selected set with its capability, its tests as
"file:line" and its manual checks as "manual file:line". A scenario with neither
gets the mark "NO PROOF". Then each stray tag with its "file:line". A stray tag
names a scenario that neither openspec/specs/ nor the deltas of an open change hold.

Exit 0: each scenario has a proof and no tag is stray.
Exit 1: a scenario has no proof, or a tag is stray.
Exit 2: openspec/ or the change folder is missing.

Stdlib only.
"""

import argparse
import os
import re
import sys
from pathlib import Path

DEFAULT_SKIP = {"openspec", "plans", ".agents", ".claude", ".git"}
ALWAYS_SKIP = {"__pycache__"}
CAPABILITY = r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*"
# Optional comment markers, list markers and backticks, then the tag.
TAG = re.compile(
    r"^\s*(?:(?:#|//|--|;|\*|/\*|<!--|\"\"\"|'''|[-+]|\d+[.)]|`)\s*){0,6}"
    rf"spec:\s+({CAPABILITY})\s+/\s+(\S.*?)\s*$"
)
SCENARIO = re.compile(r"^####\s+Scenario:\s*(.+?)\s*$")
SECTION = re.compile(r"^##\s+(\S.*?)\s*$")
DELTA_SECTIONS = {"ADDED Requirements", "MODIFIED Requirements"}


def read_scenarios(spec_file, base, delta):
    """Return the (capability, name) pairs of one spec.md, in file order."""
    capability = spec_file.parent.relative_to(base).as_posix()
    found = []
    section = None
    for line in spec_file.read_text(encoding="utf-8").splitlines():
        match = SECTION.match(line)
        if match:
            section = match.group(1)
            continue
        match = SCENARIO.match(line)
        if match and (not delta or section in DELTA_SECTIONS):
            found.append((capability, match.group(1)))
    return found


def read_folder(folder, delta):
    """Return the scenarios of every spec.md under a specs/ folder."""
    found = []
    if folder.is_dir():
        for spec_file in sorted(folder.rglob("spec.md")):
            found.extend(read_scenarios(spec_file, folder, delta))
    return found


def clean_name(name):
    """Strip a closing comment marker or backtick from a tag name."""
    for end in ("-->", '"""', "'''", "*/", "`"):
        if name.endswith(end):
            name = name[: -len(end)].rstrip()
    return name


def search_files(root, paths):
    """Yield the files to search."""
    if paths:
        starts = [Path(p) for p in paths]
    else:
        starts = [root]
    for start in starts:
        if start.is_file():
            yield start
            continue
        for current, dirs, files in os.walk(start):
            here = Path(current)
            skip = set(ALWAYS_SKIP)
            if not paths:
                skip |= DEFAULT_SKIP if here.resolve() == root.resolve() else {".git"}
            dirs[:] = sorted(d for d in dirs if d not in skip)
            for name in sorted(files):
                yield here / name


def display(path, root):
    """Return the path relative to the project root, with "/"."""
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def find_tags(root, paths):
    """Return a list of (capability, name, file, line, is_manual)."""
    tags = []
    for path in search_files(root, paths):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        manual = path.suffix.lower() == ".md"
        for number, line in enumerate(text.splitlines(), start=1):
            match = TAG.match(line)
            if match:
                tags.append(
                    (
                        match.group(1),
                        clean_name(match.group(2)),
                        display(path, root),
                        number,
                        manual,
                    )
                )
    return tags


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="List what proves each scenario of a spec."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--change", metavar="NAME", help="read the delta of this change")
    mode.add_argument("--all", action="store_true", help="read every spec")
    parser.add_argument("path", nargs="*", help="files or folders to search")
    args = parser.parse_args()

    root = Path.cwd()
    openspec = root / "openspec"
    if not openspec.is_dir():
        print("error: openspec/ not found. Run from the project root.", file=sys.stderr)
        return 2
    if args.change:
        change_dir = openspec / "changes" / args.change
        if not change_dir.is_dir():
            print(
                f"error: change folder not found: openspec/changes/{args.change}",
                file=sys.stderr,
            )
            return 2
        selected = read_folder(change_dir / "specs", delta=True)
    else:
        selected = read_folder(openspec / "specs", delta=False)

    known = set(read_folder(openspec / "specs", delta=False))
    changes = openspec / "changes"
    if changes.is_dir():
        for folder in sorted(changes.iterdir()):
            if folder.is_dir() and folder.name != "archive":
                known.update(read_folder(folder / "specs", delta=True))

    tags = find_tags(root, args.path)
    proofs = {}
    for capability, name, file, line, manual in tags:
        proofs.setdefault((capability, name), []).append((file, line, manual))

    unproved = 0
    for key in selected:
        capability, name = key
        print(f"{capability} / {name}")
        entries = proofs.get(key, [])
        for file, line, manual in entries:
            print(f"    {'manual ' if manual else ''}{file}:{line}")
        if not entries:
            print("    NO PROOF")
            unproved += 1

    stray = [t for t in tags if (t[0], t[1]) not in known]
    if stray:
        print("\nStray tags (no scenario in the specs or in an open change):")
        for capability, name, file, line, _ in stray:
            print(f"    {file}:{line}: {capability} / {name}")

    print(
        f"\n{len(selected)} scenarios, {unproved} with no proof, {len(stray)} stray tags"
    )
    return 1 if unproved or stray else 0


if __name__ == "__main__":
    sys.exit(main())
