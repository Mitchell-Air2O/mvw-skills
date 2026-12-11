"""Tests of the layout of the tests and the specs of the mvw-skills repository."""
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TESTS = ROOT / "tests"
SPECS = ROOT / "openspec" / "specs"
TAG = re.compile(r"^\s*#\s*spec:\s+(\S+)\s+/\s+\S")
SCENARIO = re.compile(r"^####\s+Scenario:\s*(.+?)\s*$")


# spec: workflow/testing / Pytest tests sit in the capability folder
def test_pytest_tests_sit_in_the_capability_folder():
    files = sorted(TESTS.rglob("test_*.py"))
    assert files
    wrong = []
    for path in files:
        folder = path.parent.relative_to(TESTS).as_posix()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = TAG.match(line)
            if match and match.group(1) != folder:
                wrong.append(f"{path.relative_to(ROOT).as_posix()}:{number}")
    assert wrong == []


# spec: workflow/testing / Specs hold no repeated scenario name
def test_specs_hold_no_repeated_scenario_name():
    names = Counter()
    for spec in sorted(SPECS.rglob("spec.md")):
        for line in spec.read_text(encoding="utf-8").splitlines():
            match = SCENARIO.match(line)
            if match:
                names[match.group(1)] += 1
    assert names
    assert [name for name, count in names.items() if count > 1] == []
