"""Tests of skills/testing/scripts/spec_coverage.py.

Each test writes a small project in tmp_path and runs the script from its root.
The fixture text builds each tag line from TAG, so that no line of this file is a
tag by accident: spec_coverage.py scans this repository too.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "skills" / "testing" / "scripts" / "spec_coverage.py"

TAG = "spec" + ": "
CAP = "net/retry"

RETRY = "Retry once after a timeout"
NO_RETRY = "No retry after a success"
GIVE_UP = "Give up after five tries"


# --------------------------------------------------------------------- helpers


def write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def requirement(name, scenarios):
    parts = [f"### Requirement: {name}\n\nThe sync SHALL do it.\n"]
    for scenario in scenarios:
        parts.append(
            f"#### Scenario: {scenario}\n\n- **WHEN** a thing happens\n"
            "- **THEN** a result follows\n"
        )
    return "\n".join(parts)


def spec_file(root, capability, reqs):
    """Write openspec/specs/<capability>/spec.md. reqs: list of (name, scenarios)."""
    body = "\n".join(requirement(n, s) for n, s in reqs)
    text = (
        f"# {capability} Specification\n\n## Purpose\n\nA test spec.\n\n"
        f"## Requirements\n\n{body}"
    )
    return write(root, f"openspec/specs/{capability}/spec.md", text)


def delta_file(root, change, capability, added=(), modified=(), removed=()):
    """Write a delta spec. Each list holds (name, scenarios) pairs."""
    parts = []
    for heading, items in (
        ("ADDED", added),
        ("MODIFIED", modified),
        ("REMOVED", removed),
    ):
        if items:
            body = "\n".join(requirement(n, s) for n, s in items)
            parts.append(f"## {heading} Requirements\n\n{body}")
    return write(
        root,
        f"openspec/changes/{change}/specs/{capability}/spec.md",
        "\n".join(parts),
    )


def tag(capability, scenario):
    return f"{TAG}{capability} / {scenario}"


def tagged_test(root, rel, *pairs):
    """Write a Python test file with one tag comment above each test.

    Return the line number of each tag, in order.
    """
    lines = []
    numbers = []
    for i, (capability, scenario) in enumerate(pairs):
        numbers.append(len(lines) + 1)
        lines.append(f"# {tag(capability, scenario)}")
        lines.append(f"def test_{i}():")
        lines.append("    pass")
        lines.append("")
    write(root, rel, "\n".join(lines))
    return numbers


def run(root, *args):
    """Run spec_coverage.py from the project root. Return (exit code, output)."""
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=root,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    return done.returncode, done.stdout + "\n" + done.stderr


def basic_project(tmp_path):
    """One capability with two scenarios, and no test yet."""
    spec_file(tmp_path, CAP, [("Retry after a timeout", [RETRY, NO_RETRY])])
    return tmp_path


# ----------------------------------------------------------------------- tests


# spec: workflow/testing / Coverage reads the scenarios of a change
def test_reads_the_scenarios_of_a_change(tmp_path):
    spec_file(tmp_path, CAP, [("Base only", ["Base only scenario"])])
    delta_file(
        tmp_path,
        "add-backoff",
        CAP,
        added=[("Back off between tries", ["Wait longer after each try", "Cap the wait"])],
        modified=[("Give up after five tries", [GIVE_UP])],
    )
    code, out = run(tmp_path, "--change", "add-backoff")
    for name in ("Wait longer after each try", "Cap the wait", GIVE_UP):
        assert name in out, out
    assert CAP in out
    assert "Base only scenario" not in out


# spec: workflow/testing / Coverage reads all the specs
def test_reads_all_the_specs(tmp_path):
    spec_file(tmp_path, CAP, [("Retry after a timeout", [RETRY, NO_RETRY])])
    spec_file(tmp_path, "ui/menu", [("Open the menu", ["Open with a click"])])
    delta_file(tmp_path, "add-backoff", CAP, added=[("Back off", ["Delta only scenario"])])
    code, out = run(tmp_path, "--all")
    for name in (RETRY, NO_RETRY, "Open with a click"):
        assert name in out, out
    assert CAP in out
    assert "ui/menu" in out


# spec: workflow/testing / Coverage ignores removed requirements
def test_ignores_removed_requirements(tmp_path):
    spec_file(tmp_path, CAP, [("Old rule", ["Removed scenario"])])
    # A real REMOVED block holds no scenario. This one holds one, so that a
    # script that reads the whole delta lists it by mistake.
    delta_file(
        tmp_path,
        "add-backoff",
        CAP,
        added=[("Back off between tries", ["Wait longer after each try"])],
        removed=[("Old rule", ["Removed scenario"])],
    )
    code, out = run(tmp_path, "--change", "add-backoff")
    assert "Wait longer after each try" in out, out
    assert "Removed scenario" not in out


# spec: workflow/testing / Coverage lists a test with its file and line
def test_lists_a_test_with_its_file_and_line(tmp_path):
    basic_project(tmp_path)
    (line, _) = tagged_test(
        tmp_path, "tests/test_retry.py", (CAP, RETRY), (CAP, NO_RETRY)
    )
    code, out = run(tmp_path, "--all")
    assert RETRY in out, out
    assert re.search(rf"test_retry\.py:{line}\b", out), out


# spec: workflow/testing / Coverage lists a manual check
def test_lists_a_manual_check(tmp_path):
    basic_project(tmp_path)
    tagged_test(tmp_path, "tests/test_retry.py", (CAP, NO_RETRY))
    write(
        tmp_path,
        "docs/MANUAL_CHECKS.md",
        f"# Manual checks\n\n{tag(CAP, RETRY)}\nCheck: do the thing and see the result.\n",
    )
    code, out = run(tmp_path, "--all")
    assert RETRY in out, out
    assert "manual" in out.lower()
    assert re.search(r"MANUAL_CHECKS\.md:3\b", out), out


# spec: workflow/testing / Coverage searches only the named paths
def test_searches_only_the_named_paths(tmp_path):
    basic_project(tmp_path)
    (line,) = tagged_test(tmp_path, "tests/a/test_in.py", (CAP, RETRY))
    tagged_test(tmp_path, "tests/b/test_out.py", (CAP, NO_RETRY))
    code, out = run(tmp_path, "--all", "tests/a")
    assert re.search(rf"test_in\.py:{line}\b", out), out
    assert "test_out.py" not in out
    # The scenario that only the outside tag proves has no proof now.
    assert code == 1, out
    assert NO_RETRY in out


# spec: workflow/testing / Coverage ignores a placeholder tag
def test_ignores_a_placeholder_tag(tmp_path):
    basic_project(tmp_path)
    tagged_test(tmp_path, "tests/test_retry.py", (CAP, RETRY), (CAP, NO_RETRY))
    example = f"{TAG}<capability> / <Scenario name>"
    write(tmp_path, "docs/README.md", f"Write a tag like this:\n\n{example}\n")
    write(tmp_path, "tests/test_example.py", f'"""\n{example}\n"""\n')
    code, out = run(tmp_path, "--all")
    assert code == 0, out
    assert "<capability>" not in out
    assert "<Scenario name>" not in out


# spec: workflow/testing / Coverage skips the excluded folders by default
def test_skips_the_excluded_folders_by_default(tmp_path):
    names = ["Scenario one", "Scenario two", "Scenario three", "Scenario four", "Scenario five"]
    spec_file(tmp_path, CAP, [("Many rules", names)])
    write(tmp_path, "plans/notes.md", f"{tag(CAP, names[0])}\n")
    write(tmp_path, ".agents/skills/t.py", f"# {tag(CAP, names[1])}\ndef test_x(): pass\n")
    write(tmp_path, ".claude/t.py", f"# {tag(CAP, names[2])}\ndef test_x(): pass\n")
    write(tmp_path, "openspec/notes.md", f"{tag(CAP, names[3])}\n")
    (line,) = tagged_test(tmp_path, "tests/test_ok.py", (CAP, names[4]))
    code, out = run(tmp_path, "--all")
    # The tag in tests/ counts. The four tags in the excluded folders do not,
    # so four scenarios have no proof.
    assert re.search(rf"test_ok\.py:{line}\b", out), out
    assert code == 1, out
    for name in names[:4]:
        assert name in out, out


# spec: workflow/testing / Coverage passes when every scenario has a proof
def test_passes_when_every_scenario_has_a_proof(tmp_path):
    basic_project(tmp_path)
    tagged_test(tmp_path, "tests/test_retry.py", (CAP, RETRY))
    write(tmp_path, "docs/MANUAL_CHECKS.md", f"{tag(CAP, NO_RETRY)}\nCheck: see it.\n")
    code, out = run(tmp_path, "--all")
    assert code == 0, out


# spec: workflow/testing / Coverage fails on a scenario with no proof
def test_fails_on_a_scenario_with_no_proof(tmp_path):
    basic_project(tmp_path)
    tagged_test(tmp_path, "tests/test_retry.py", (CAP, RETRY))
    code, out = run(tmp_path, "--all")
    assert code == 1, out
    assert NO_RETRY in out


# spec: workflow/testing / Coverage fails on a tag with no scenario
def test_fails_on_a_tag_with_no_scenario(tmp_path):
    basic_project(tmp_path)
    tagged_test(tmp_path, "tests/test_retry.py", (CAP, RETRY), (CAP, NO_RETRY))
    (line,) = tagged_test(tmp_path, "tests/test_stray.py", (CAP, "A renamed scenario"))
    code, out = run(tmp_path, "--all")
    assert code == 1, out
    assert "A renamed scenario" in out
    assert re.search(rf"test_stray\.py:{line}\b", out), out


# spec: workflow/testing / Coverage accepts a tag for a scenario of an open change
def test_accepts_a_tag_for_a_scenario_of_an_open_change(tmp_path):
    basic_project(tmp_path)
    delta_file(
        tmp_path,
        "add-backoff",
        CAP,
        added=[("Back off between tries", ["Wait longer after each try"])],
    )
    tagged_test(
        tmp_path,
        "tests/test_retry.py",
        (CAP, RETRY),
        (CAP, NO_RETRY),
        (CAP, "Wait longer after each try"),
    )
    code, out = run(tmp_path, "--all")
    assert code == 0, out
    code, out = run(tmp_path, "--change", "add-backoff")
    assert code == 0, out
