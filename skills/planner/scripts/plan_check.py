#!/usr/bin/env python3
"""Check a plan and its OpenSpec changes against the planner format.

Usage:
    plan_check.py PLAN_PATH

The script prints one line for each failure. It names the item that fails: the
change, the task ID with the field, the scenario, the requirement, the group,
the status block, or the file:line of a Checked: block. The last line is the
count. The script exits with 1 when it prints a failure.

The checkout is the git work tree that holds the plan. The main checkout is the
first entry of "git worktree list". For each change in the changes table, the
script looks for an open folder openspec/changes/<name>/ and then for an
archived folder openspec/changes/archive/<date>-<name>/. It looks in the
checkout first and in the main checkout second. An archived change gets no
tasks.md, delta, Specs:, Scenarios:, Manual checks:, skip_specs or validate
check.

Checks on the plan: the status block, the changes table, the flow test of each
group, the build entries, the Specs: line, the Scenarios: fields and the
Manual checks: line.
Checks on an open change: tasks.md, the delta specs, skip_specs, and
"openspec validate <name> --strict" in the checkout that holds the change.
A scenario name of an open change fails when it repeats in the deltas of the
same change, in the deltas of another open change of the plan, or in
openspec/specs/ of the checkout that holds the change. A scenario of a
requirement that the change modifies or removes does not count in
openspec/specs/. Two changes that hold the same requirement share its
scenarios, so that case gives a "note:" line and no failure.
Checks on evidence: a Checked: block in the plan or in a design.md names a
command (grep, git, pio, python, python3, rg, openspec, cmp, ls, gh or pytest)
or a file and line.

The script prints a line that starts with "note:" for a requirement that two
changes both name. A note does not change the exit code.

The script checks the form only. A block with a command can still hold a stale
value, so the planner runs the command again when a value changes.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CHECKED_RE = re.compile(r"^\s*(?:[-*] )?\**Checked:")
EVIDENCE_RE = re.compile(
    r"\b(grep|git|pio|python3?|rg|openspec|cmp|ls|gh|pytest)\b|\.\w+:\d+"
)
COLUMNS = ["#", "Change", "Depends on", "Group", "Status"]
DEPENDS_RE = re.compile(r"none|\d+(\s*,\s*\d+)*")
OP_RE = r"ADDED|MODIFIED|REMOVED|RENAMED"
SECTION_RE = re.compile(rf"^##\s+({OP_RE})\s+Requirements")
REQUIREMENT_RE = re.compile(r"^###\s+Requirement:\s*(.+?)\s*$")
SCENARIO_RE = re.compile(r"^####\s+Scenario:\s*(.+?)\s*$")
RENAMED_TO_RE = re.compile(r"^\s*-\s*TO:\s*`?(?:###\s*Requirement:\s*)?(.+?)`?\s*$")
SPEC_ITEM_RE = re.compile(rf"`([^`]+)`|\b({OP_RE})\s+\"([^\"]+)\"")
TASK_RE = re.compile(r"^- \[[ xX]\]\s+(?:(\d+\.\d+)\s+)?(.*)")
ENTRY_RE = re.compile(r"^- (\d+\.\d+)\s")
FIELD_RE = re.compile(r"(Files|Requirement|Scenarios|Behavior change):")
BUILD_HEAD_RE = re.compile(r"^###\s+\d+\.\s+`([^`]+)`")
QUOTED_RE = re.compile(r'"([^"]+)"')


def checked_blocks(lines):
    """Yield (line number, text) for each Checked: block."""
    start = None
    block = []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            if start:
                yield start, "\n".join(block)
            start = None
            block = []
        elif start or CHECKED_RE.match(line):
            start = start or number
            block.append(line.rstrip())
    if start:
        yield start, "\n".join(block)


def read_lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def git_output(folder, *args):
    done = subprocess.run(
        ["git", "-C", str(folder), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdin=subprocess.DEVNULL,
    )
    if done.returncode:
        sys.exit(f"error: git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout


def find_checkouts(plan_path):
    """Return the checkout of the plan and the main checkout."""
    top = git_output(plan_path.parent, "rev-parse", "--show-toplevel").strip()
    listing = git_output(plan_path.parent, "worktree", "list", "--porcelain")
    main = next(
        line[len("worktree ") :].strip()
        for line in listing.splitlines()
        if line.startswith("worktree ")
    )
    return Path(top), Path(main)


def find_change(name, roots):
    """Return (kind, folder, root) of a change, or None. Kind is open or archived."""
    for root in roots:
        changes = root / "openspec" / "changes"
        if (changes / name).is_dir():
            return "open", changes / name, root
        archive = changes / "archive"
        if archive.is_dir():
            dated = re.compile(rf"\d{{4}}-\d{{2}}-\d{{2}}-{re.escape(name)}")
            for folder in sorted(archive.iterdir()):
                if folder.is_dir() and dated.fullmatch(folder.name):
                    return "archived", folder, root
    return None


def split_cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def parse_status_block(lines, fails):
    """Check the status block. Return the rows of the changes table."""
    title = next((i for i, line in enumerate(lines) if line.startswith("# ")), None)
    if title is None:
        fails.append("status block: the plan has no title line")
        return []
    end = next(
        (i for i in range(title + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    region = [(i, line) for i, line in enumerate(lines[:end]) if i > title]
    region = [(i, line) for i, line in region if line.strip()]
    if not region or not region[0][1].startswith("**Status:**"):
        fails.append(
            "status block: the first line under the title is not the **Status:** line"
        )
    table = [(i, line) for i, line in region if line.lstrip().startswith("|")]
    if not table:
        fails.append("status block: no changes table before the first ## heading")
        return []
    after = [line for i, line in region if i > table[-1][0]]
    if not after or not after[0].startswith("**Next step:**"):
        fails.append("status block: no **Next step:** line right under the table")
    if split_cells(table[0][1]) != COLUMNS:
        fails.append(f"status block: the table columns are not {', '.join(COLUMNS)}")
    return [split_cells(line) for i, line in table[2:]]


def check_table(rows, roots, fails):
    """Check each table row. Return a list of (name, kind, folder, root, group)."""
    position = {}
    for index, cells in enumerate(rows):
        if cells and cells[0]:
            position[cells[0]] = index
    changes = []
    for index, cells in enumerate(rows):
        cells += [""] * (5 - len(cells))
        number, change, depends, group, _ = cells[:5]
        match = re.fullmatch(r"`([^`]+)`", change)
        if not match:
            fails.append(f"row {number}: the change name is not in backticks")
            continue
        name = match.group(1)
        if not DEPENDS_RE.fullmatch(depends):
            fails.append(f"change `{name}`: Depends on is not none or change numbers")
        elif depends != "none":
            for dep in re.split(r"\s*,\s*", depends):
                if position.get(dep, len(rows)) >= index:
                    fails.append(f"change `{name}`: depends on {dep}, not earlier")
        if not re.fullmatch(r"\d+", group):
            fails.append(f"change `{name}`: no group number")
            group = None
        found = find_change(name, roots)
        if found is None:
            fails.append(f"change `{name}`: no open folder and no archived folder")
        changes.append((name, found, group))
    return changes


def sections(lines):
    """Return {heading: lines} for each ## section of the plan."""
    result = {}
    current = None
    for line in lines:
        if line.startswith("## "):
            current = line[3:].strip()
            result[current] = []
        elif current is not None:
            result[current].append(line)
    return result


def check_groups(changes, section_lines, fails):
    """Fail a group of more than one change with no flow test and no reason."""
    members = {}
    for name, _, group in changes:
        if group is not None:
            members.setdefault(group, []).append(name)
    paragraphs = {}
    paragraph = []
    for line in section_lines + [""]:
        if line.strip():
            paragraph.append(line)
            continue
        match = re.match(r"Group (\d+):", paragraph[0]) if paragraph else None
        if match:
            paragraphs[match.group(1)] = " ".join(paragraph)
        paragraph = []
    for group, names in members.items():
        if len(names) < 2:
            continue
        text = paragraphs.get(group)
        if text is None:
            fails.append(f"group {group}: no paragraph that starts with Group {group}:")
        elif "Flow test:" not in text and "No flow test:" not in text:
            fails.append(f"group {group}: no Flow test: and no No flow test:")


def parse_build(section_lines):
    """Return {change: {"specs": text, "manual": text, "entries": [(id, fields)]}}."""
    build = {}
    current = None
    entry = None

    def close_entry():
        nonlocal entry
        if entry is not None:
            text = " ".join(entry[1])
            parts = FIELD_RE.split(text)
            fields = {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}
            current["entries"].append((entry[0], fields))
        entry = None

    for line in section_lines:
        head = BUILD_HEAD_RE.match(line)
        if head:
            close_entry()
            current = {"specs": None, "manual": None, "entries": []}
            build[head.group(1)] = current
            continue
        if current is None:
            continue
        item = ENTRY_RE.match(line)
        if item:
            close_entry()
            entry = (item.group(1), [line[len(item.group(0)) :].strip()])
        elif line.startswith(("Specs:", "Manual checks:")):
            close_entry()
            key = "specs" if line.startswith("Specs:") else "manual"
            current[key] = line.split(":", 1)[1].strip()
            entry = None
            current["open_key"] = key
        elif line[:1].isspace() and entry is not None:
            entry[1].append(line.strip())
        elif line.strip() and current.get("open_key"):
            # A long Specs: or Manual checks: line wraps onto the next lines.
            current[current["open_key"]] += " " + line.strip()
        elif not line.strip():
            close_entry()
            current["open_key"] = None
    close_entry()
    return build


def parse_tasks(path):
    """Return a list of (group heading, [(task ID or None, line number, text)])."""
    groups = []
    for number, line in enumerate(read_lines(path), 1):
        heading = re.match(r"^##\s+(\d+\.\s*.*)", line)
        if heading:
            groups.append((heading.group(1).strip(), []))
            continue
        task = TASK_RE.match(line)
        if task and groups:
            groups[-1][1].append((task.group(1), number, task.group(2)))
    return groups


def parse_deltas(folder):
    """Return a list of (capability, op, requirement, [scenarios])."""
    result = []
    specs = folder / "specs"
    for path in sorted(specs.rglob("spec.md")) if specs.is_dir() else []:
        capability = path.parent.relative_to(specs).as_posix()
        op = None
        for line in read_lines(path):
            section = SECTION_RE.match(line)
            if section:
                op = section.group(1)
                continue
            requirement = REQUIREMENT_RE.match(line)
            renamed = RENAMED_TO_RE.match(line) if op == "RENAMED" else None
            if requirement and op:
                result.append((capability, op, requirement.group(1), []))
            elif renamed:
                result.append((capability, op, renamed.group(1), []))
            scenario = SCENARIO_RE.match(line)
            if scenario and result:
                result[-1][3].append(scenario.group(1))
    return result


def read_main_specs(root):
    """Return a list of (capability, requirement, scenario) of root/openspec/specs."""
    result = []
    specs = root / "openspec" / "specs"
    for path in sorted(specs.rglob("spec.md")) if specs.is_dir() else []:
        capability = path.parent.relative_to(specs).as_posix()
        requirement = None
        for line in read_lines(path):
            match = REQUIREMENT_RE.match(line)
            if match:
                requirement = match.group(1)
            scenario = SCENARIO_RE.match(line)
            if scenario and requirement:
                result.append((capability, requirement, scenario.group(1)))
    return result


def check_scenario_names(name, deltas, others, root, fails):
    """Fail each scenario name of a change that repeats in the repository.

    others is a list of (change name, deltas) of the other open changes.
    """
    seen = set()
    for capability, _, _, scenarios in deltas:
        for scenario in scenarios:
            if scenario in seen:
                fails.append(
                    f'change `{name}`: scenario "{scenario}" repeats in the deltas '
                    f"of this change (`{capability}`)"
                )
            seen.add(scenario)
    # Two changes that hold the same requirement share its scenarios. The
    # "note:" line of main() covers that case.
    held = {(capability, requirement) for capability, _, requirement, _ in deltas}
    for other, other_deltas in others:
        for capability, _, requirement, scenarios in other_deltas:
            if (capability, requirement) in held:
                continue
            for scenario in scenarios:
                if scenario in seen:
                    fails.append(
                        f'change `{name}`: scenario "{scenario}" repeats in the '
                        f"deltas of change `{other}` (`{capability}`)"
                    )
    changed = {
        (capability, requirement)
        for capability, op, requirement, _ in deltas
        if op in ("MODIFIED", "REMOVED")
    }
    for capability, requirement, scenario in read_main_specs(root):
        if scenario in seen and (capability, requirement) not in changed:
            fails.append(
                f'change `{name}`: scenario "{scenario}" repeats in '
                f"openspec/specs/{capability}/spec.md"
            )


def parse_specs_line(text):
    """Return the set of (capability, op, requirement) of a Specs: line."""
    items = set()
    capability = None
    for match in SPEC_ITEM_RE.finditer(text):
        if match.group(1):
            capability = match.group(1)
        else:
            items.add((capability, match.group(2), match.group(3)))
    return items


def check_open_change(name, folder, root, build, others, fails):
    """Run the checks of an open change. Return its deltas."""
    if (folder / ".openspec.yaml").is_file():
        yaml_text = (folder / ".openspec.yaml").read_text(encoding="utf-8")
        if re.search(r"^\s*skip_specs\s*:\s*(?!false\b)\S", yaml_text, re.M):
            fails.append(f"change `{name}`: .openspec.yaml sets skip_specs")
    # Some PCs give Python a PATH where shutil.which cannot find the CLI.
    # OPENSPEC_CLI then names the CLI. A bad value fails, so a typo shows.
    exe = shutil.which("openspec")
    env_cli = os.environ.get("OPENSPEC_CLI")
    if exe is None and env_cli and not Path(env_cli).is_file():
        fails.append(f"change `{name}`: OPENSPEC_CLI names no file: {env_cli}")
    elif exe is None and env_cli:
        exe = env_cli
    elif exe is None:
        fails.append(
            f"change `{name}`: the openspec CLI is not on PATH and OPENSPEC_CLI is"
            f" not set; set OPENSPEC_CLI or run `openspec validate {name} --strict`"
        )
    else:
        done = subprocess.run(
            [exe, "validate", name, "--strict"],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL,
        )
        if done.returncode:
            reason = next(
                (l.strip() for l in (done.stdout + done.stderr).splitlines() if l.strip()),
                "",
            )
            fails.append(f"change `{name}`: openspec validate --strict fails: {reason}")

    deltas = parse_deltas(folder)
    # A scenario name is unique in the repository, because a tag names it.
    check_scenario_names(name, deltas, others, root, fails)
    held = {scenario for _, _, _, scenarios in deltas for scenario in scenarios}

    # The Specs: line names each requirement of the deltas, and no other.
    if build is None:
        fails.append(f"change `{name}`: no ### N. `{name}` subsection in ## Build")
        entries, specs_text, manual_text = [], None, None
    else:
        entries, specs_text, manual_text = (
            build["entries"],
            build["specs"],
            build["manual"],
        )
        if specs_text is None:
            fails.append(f"change `{name}`: no Specs: line")
        else:
            named = parse_specs_line(specs_text)
            actual = {(c, o, r) for c, o, r, _ in deltas}
            for capability, op, requirement in sorted(actual - named):
                fails.append(
                    f'change `{name}`: requirement "{requirement}" ({op}, '
                    f"`{capability}`) is not in the Specs: line"
                )
            for capability, op, requirement in sorted(named - actual, key=str):
                fails.append(
                    f'change `{name}`: Specs: line names {op} "{requirement}" '
                    f"(`{capability}`), and no delta holds it"
                )

    # Each scenario of an ADDED or MODIFIED requirement has a planned proof.
    named = set(QUOTED_RE.findall(manual_text or ""))
    for _, fields in entries:
        named.update(QUOTED_RE.findall(fields.get("Scenarios", "")))
    for _, op, _, scenarios in deltas:
        if op in ("ADDED", "MODIFIED"):
            for scenario in scenarios:
                if scenario not in named:
                    fails.append(
                        f'change `{name}`: scenario "{scenario}" is in no Scenarios: '
                        "field and not on the Manual checks: line"
                    )
    for scenario in sorted(named - held):
        fails.append(
            f'change `{name}`: the plan names scenario "{scenario}", and no delta '
            "holds it"
        )

    # Task IDs, verify words, build entries and the order of the test task.
    tasks_path = folder / "tasks.md"
    if not tasks_path.is_file():
        fails.append(f"change `{name}`: no tasks.md")
        return deltas
    fields_of = {task_id: fields for task_id, fields in entries}
    task_ids = set()
    for heading, tasks in parse_tasks(tasks_path):
        seen_other = False
        for task_id, number, text in tasks:
            if task_id is None:
                fails.append(f"change `{name}`: tasks.md:{number}: no task ID")
                continue
            task_ids.add(task_id)
            if "verify" not in text.lower():
                fails.append(
                    f"change `{name}`: task {task_id} (tasks.md:{number}) does not "
                    "say how to verify"
                )
            if task_id not in fields_of:
                fails.append(f"change `{name}`: task {task_id} has no build entry")
                seen_other = True
            elif "Scenarios" in fields_of[task_id]:
                if seen_other:
                    fails.append(
                        f'change `{name}`: task group "{heading}": test task '
                        f"{task_id} comes after another task"
                    )
            else:
                seen_other = True
    for task_id, fields in entries:
        if task_id not in task_ids:
            fails.append(f"change `{name}`: build entry {task_id} names no task")
        for field in ("Files", "Requirement", "Behavior change"):
            if field not in fields:
                fails.append(
                    f'change `{name}`: build entry {task_id} has no "{field}:" field'
                )
    return deltas


def check_evidence(path, lines, fails):
    for number, text in checked_blocks(lines):
        if not EVIDENCE_RE.search(text):
            first = text.splitlines()[0].strip()
            fails.append(f"{path}:{number}: no command and no file:line: {first}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plan_path")
    args = parser.parse_args()
    plan_path = Path(args.plan_path).resolve()
    try:
        lines = read_lines(plan_path)
    except OSError as error:
        sys.exit(f"error: {error}")
    sys.stdout.reconfigure(encoding="utf-8")
    checkout, main_checkout = find_checkouts(plan_path)
    roots = [checkout] if checkout == main_checkout else [checkout, main_checkout]

    fails = []
    rows = parse_status_block(lines, fails)
    changes = check_table(rows, roots, fails)
    plan_sections = sections(lines)
    check_groups(changes, plan_sections.get("Changes", []), fails)
    build = parse_build(plan_sections.get("Build", []))
    check_evidence(args.plan_path, lines, fails)

    open_changes = [
        (name, found) for name, found, _ in changes if found and found[0] == "open"
    ]
    parsed = {name: parse_deltas(found[1]) for name, found in open_changes}
    requirements = {}
    for name, found in open_changes:
        _, folder, root = found
        others = [(n, parsed[n]) for n in parsed if n != name]
        deltas = check_open_change(name, folder, root, build.get(name), others, fails)
        for capability, _, requirement, _ in deltas:
            requirements.setdefault((capability, requirement), set()).add(name)
        design = folder / "design.md"
        if design.is_file():
            check_evidence(design, read_lines(design), fails)

    for failure in fails:
        print(failure)
    for (capability, requirement), names in sorted(requirements.items()):
        if len(names) > 1:
            joined = ", ".join(f"`{n}`" for n in sorted(names))
            print(
                f'note: requirement "{requirement}" (`{capability}`) is in the '
                f"deltas of {joined}. Check that the later delta holds the earlier text."
            )
    print(f"{len(fails)} failure(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
