"""Tests of skills/planner/scripts/plan_check.py.

Each test runs the script as a subprocess on a plan in a scratch repository.
A session fixture builds one good plan with two changes, with the OpenSpec CLI.
Each test copies it and changes one thing.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "skills" / "planner" / "scripts" / "plan_check.py"

CHANGE_1 = "split-retry-timer"
CHANGE_2 = "use-retry-timer"
PLAN_NAME = "RETRY_PLAN.md"

# ---------------------------------------------------------------- change files

PROPOSAL = """## Why

The sync fails after one timeout. A retry after the timeout fixes most of these failures.

## What Changes

- Add the retry rule of the sync.

## Capabilities

### New Capabilities

- `net/retry`: the retry rule of the sync

## Impact

- `src/retry.c`
"""

DESIGN = """## Context

The sync has no retry.

## Decisions

### Decision 1: Move the timer to its own file

The timer gets its own file and its own interface.

Applies: the simplest design. Breaks: none.

Rejected: keep the timer in `sync.c`, because the callers need the interface.

Checked: `grep -n timer src/sync.c` lists the callers.

### Decision 2: Count the tries in the caller

The caller holds the count.

Applies: the simplest design. Breaks: none.

Rejected: count in the timer, because the timer has no state.

Assumption: five tries are enough for the field.
"""

DELTA_1_HEAD = """## ADDED Requirements

### Requirement: Retry after a timeout

The sync SHALL retry a call once after a timeout.

#### Scenario: Retry once after a timeout

- **WHEN** a call times out
- **THEN** the sync retries the call once

#### Scenario: No retry after a success

- **WHEN** a call succeeds
- **THEN** the sync does not retry the call
"""
DELTA_1 = DELTA_1_HEAD

DELTA_2 = """## ADDED Requirements

### Requirement: Give up after five tries

The sync SHALL give up after five tries.

#### Scenario: Retry, then give up after five tries

- **WHEN** each of five tries times out
- **THEN** the sync reports the failure
"""

TASKS_1 = """## 1. Timer

- [ ] 1.1 Write the tests of "Retry after a timeout"; verify each new test fails
- [ ] 1.2 Split the timer out of `sync.c`; verify with `python -m pytest`
"""

TASKS_2 = """## 1. Give up

- [ ] 1.1 Write the tests of "Give up after five tries"; verify each new test fails
- [ ] 1.2 Count the tries in the caller; verify with `python -m pytest`
"""

# ------------------------------------------------------------------ plan parts

SPECS_1 = 'Specs: `net/retry` ADDED "Retry after a timeout".'
SPECS_2 = 'Specs: `net/retry` ADDED "Give up after five tries".'

E11 = (
    '- 1.1 Files: `tests/test_retry.py`. Requirement: `net/retry` "Retry after a '
    'timeout". Scenarios: "Retry once after a timeout", "No retry after a success". '
    "Behavior change: no (tests only)."
)
E12 = (
    '- 1.2 Files: `src/retry.c`. Requirement: `net/retry` "Retry after a timeout". '
    "Behavior change: yes."
)
E21 = (
    '- 1.1 Files: `tests/test_give_up.py`. Requirement: `net/retry` "Give up after '
    'five tries". Scenarios: "Retry, then give up after five tries". '
    "Behavior change: no (tests only)."
)
E22 = (
    '- 1.2 Files: `src/sync.c`. Requirement: `net/retry` "Give up after five tries". '
    "Behavior change: yes."
)

STATUS = "**Status:** Approved for build: yes. Active: change 1 on branch `split-retry-timer`."
ROW_1 = "| 1 | `split-retry-timer` | none | 1 | not started |"
ROW_2 = "| 2 | `use-retry-timer` | 1 | 1 | not started |"
FLOW = (
    'Flow test: `test_retry_then_give_up` drives one timeout through the timer and '
    'its caller (`net/retry` "Retry, then give up after five tries", in change 2).'
)

PLAN = f"""# Retry the sync after a timeout

{STATUS}

| # | Change | Depends on | Group | Status |
|---|---|---|---|---|
{ROW_1}
{ROW_2}

**Next step:** Stage 1 of change 1.

## Why

The sync fails after one timeout. A retry fixes it.

Checked: `grep -n timeout src/sync.c` shows one try.

## Changes

Group 1: change 1 splits the timer, and the callers build again only after change 2.
{FLOW}

## Decisions

None that span more than one change.

## Build

### 1. `{CHANGE_1}`

{SPECS_1}
Manual checks: none.

{E11}
{E12}

Stages: (the builder appends the worker split)

### 2. `{CHANGE_2}`

{SPECS_2}
Manual checks: none.

{E21}
{E22}

Stages: (the builder appends the worker split)

## Sessions

(the session IDs)
"""


# --------------------------------------------------------------------- helpers


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"fixture text not found in {path}: {old!r}"
    write(path, text.replace(old, new, 1))


def append(path, text):
    write(path, path.read_text(encoding="utf-8") + text)


def sh(args, cwd):
    """Run a fixture command. A failure here is a fixture error."""
    subprocess.run(
        args,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )


def git(cwd, *args):
    sh(["git", "-c", "user.email=t@example.com", "-c", "user.name=T", *args], cwd)


def openspec_bin():
    exe = shutil.which("openspec")
    if exe is None:
        pytest.fail("fixture error: the openspec CLI is not on PATH")
    return exe


def write_change_files(repo, name, delta, tasks):
    folder = repo / "openspec" / "changes" / name
    write(folder / "proposal.md", PROPOSAL)
    write(folder / "design.md", DESIGN)
    write(folder / "tasks.md", tasks)
    write(folder / "specs" / "net" / "retry" / "spec.md", delta)


def build_good_repo(repo):
    repo.mkdir(parents=True)
    git(repo, "init", "-q")
    sh([openspec_bin(), "init", "--tools", "none", "--no-animation"], repo)
    for name, delta, tasks in (
        (CHANGE_1, DELTA_1, TASKS_1),
        (CHANGE_2, DELTA_2, TASKS_2),
    ):
        sh([openspec_bin(), "new", "change", name], repo)
        write_change_files(repo, name, delta, tasks)
        sh([openspec_bin(), "validate", name, "--strict"], repo)
    write(repo / "plans" / PLAN_NAME, PLAN)


@pytest.fixture(scope="session")
def good_template(tmp_path_factory):
    repo = tmp_path_factory.mktemp("good_template") / "repo"
    build_good_repo(repo)
    return repo


@pytest.fixture
def repo(good_template, tmp_path):
    """A copy of the good repository in this test's tmp_path."""
    target = tmp_path / "repo"
    shutil.copytree(good_template, target)
    return target


def plan_of(repo_path):
    return repo_path / "plans" / PLAN_NAME


def change_file(repo_path, change, *parts):
    return repo_path / "openspec" / "changes" / change / Path(*parts)


def delta_of(repo_path, change):
    return change_file(repo_path, change, "specs", "net", "retry", "spec.md")


def run_check(plan, cwd, env=None):
    """Run plan_check.py. Return (exit code, stdout, stderr)."""
    done = subprocess.run(
        [sys.executable, str(SCRIPT), str(plan)],
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )
    return done.returncode, done.stdout, done.stderr


def check(repo_path, tmp_path):
    """Run on the plan of a repository, from a folder outside the repository."""
    code, out, err = run_check(plan_of(repo_path), tmp_path)
    return code, out + "\n" + err


def env_without_openspec(openspec_cli=None):
    """An environment where shutil.which finds git but not the openspec CLI.

    PATH holds only the folders of git and node. OPENSPEC_CLI is removed, then set to
    openspec_cli when that is given. Skip the test if the CLI shares a folder with them.
    """
    git_exe = shutil.which("git")
    if git_exe is None:
        pytest.fail("fixture error: git is not on PATH")
    env = dict(os.environ)
    folders = [str(Path(git_exe).parent)]
    # The CLI is a node script, so node stays on PATH.
    node_exe = shutil.which("node")
    if node_exe is not None:
        folders.append(str(Path(node_exe).parent))
    env["PATH"] = os.pathsep.join(folders)
    env.pop("OPENSPEC_CLI", None)
    if shutil.which("openspec", path=env["PATH"]) is not None:
        pytest.skip("the openspec CLI shares a folder with git or node, so it cannot be hidden")
    if openspec_cli is not None:
        env["OPENSPEC_CLI"] = str(openspec_cli)
    return env


def build_main_and_worktree(tmp_path, template):
    """A main checkout with untracked change folders, and a worktree with the plan.

    The commit holds the plan and the OpenSpec root, not the change folders.
    Return (main path, worktree path).
    """
    main = tmp_path / "main"
    changes = template / "openspec" / "changes"

    def ignore(folder, names):
        folder = Path(folder)
        if folder == template:
            return {".git"}
        if folder == changes:
            return {CHANGE_1, CHANGE_2}
        return set()

    shutil.copytree(template, main, ignore=ignore)
    git(main, "init", "-q")
    git(main, "add", "-A")
    git(main, "commit", "-q", "-m", "plan")
    worktree = tmp_path / "wt"
    git(main, "worktree", "add", "-q", str(worktree), "-b", "plan-branch")
    for name in (CHANGE_1, CHANGE_2):
        shutil.copytree(changes / name, main / "openspec" / "changes" / name)
    assert not (worktree / "openspec" / "changes" / CHANGE_1).exists()
    return main, worktree


# ----------------------------------------------------------------------- tests


# spec: workflow/planner / Plan check passes a good plan
def test_passes_a_good_plan(repo, tmp_path):
    code, out = check(repo, tmp_path)
    assert code == 0, out


# spec: workflow/planner / Plan check finds the CLI through OPENSPEC_CLI
def test_finds_the_cli_through_openspec_cli(repo, tmp_path):
    env = env_without_openspec(openspec_bin())
    code, out, err = run_check(plan_of(repo), tmp_path, env=env)
    out = out + "\n" + err
    assert code == 0, out
    assert "0 failure(s)" in out, out


# spec: workflow/planner / Plan check fails an OPENSPEC_CLI that names no file
def test_fails_an_openspec_cli_that_names_no_file(repo, tmp_path):
    missing = tmp_path / "no-such-dir" / "openspec-missing"
    env = env_without_openspec(missing)
    code, out, err = run_check(plan_of(repo), tmp_path, env=env)
    out = out + "\n" + err
    assert code == 1, out
    assert "OPENSPEC_CLI names no file:" in out, out
    assert str(missing) in out, out


# spec: workflow/planner / Plan check names the manual command when it finds no CLI
def test_names_the_manual_command_when_it_finds_no_cli(repo, tmp_path):
    env = env_without_openspec()
    code, out, err = run_check(plan_of(repo), tmp_path, env=env)
    out = out + "\n" + err
    assert code == 1, out
    assert "OPENSPEC_CLI" in out, out
    assert f"openspec validate {CHANGE_1} --strict" in out, out


# spec: workflow/planner / Plan check counts an archived change as present
def test_counts_an_archived_change_as_present(repo, tmp_path):
    archive = repo / "openspec" / "changes" / "archive"
    archived = archive / f"2026-12-01-{CHANGE_1}"
    shutil.move(str(repo / "openspec" / "changes" / CHANGE_1), str(archived))
    # An archived folder gets no tasks.md, delta or validate check.
    # Break all three, so that a check on the archived folder fails.
    write(archived / "tasks.md", "## 1. Timer\n\n- [x] 1.1 Write the tests\n")
    write(
        archived / "specs" / "net" / "retry" / "spec.md",
        DELTA_1_HEAD.replace("SHALL", "will"),
    )
    edit(plan_of(repo), ROW_1, "| 1 | `split-retry-timer` | none | 1 | archived |")
    code, out = check(repo, tmp_path)
    assert code == 0, out


# spec: workflow/planner / Plan check finds a change folder in the main checkout
def test_finds_a_change_folder_in_the_main_checkout(good_template, tmp_path):
    main, worktree = build_main_and_worktree(tmp_path, good_template)
    code, out = check(worktree, tmp_path)
    assert code == 0, out


# spec: workflow/planner / Plan check validates in the checkout that holds the change
def test_validates_in_the_checkout_that_holds_the_change(good_template, tmp_path):
    main, worktree = build_main_and_worktree(tmp_path, good_template)
    # The changes are valid in the main checkout. A validate in the worktree
    # fails, because the change folder is not there.
    code, out = check(worktree, tmp_path)
    assert code == 0, out
    # Break one delta in the main checkout. The validate must see it there.
    edit(delta_of(main, CHANGE_1), "SHALL", "will")
    code, out = check(worktree, tmp_path)
    assert code == 1, out
    assert CHANGE_1 in out


# spec: workflow/planner / Plan check fails a misplaced status block
def test_fails_a_misplaced_status_block(repo, tmp_path):
    edit(
        plan_of(repo),
        "# Retry the sync after a timeout\n",
        "# Retry the sync after a timeout\n\nA line before the status line.\n",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "status" in out.lower()


# spec: workflow/planner / Plan check fails a change with no folder
def test_fails_a_change_with_no_folder(repo, tmp_path):
    edit(
        plan_of(repo),
        ROW_2,
        ROW_2 + "\n| 3 | `ghost-change` | none | 2 | not started |",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "ghost-change" in out


# spec: workflow/planner / Plan check fails a dependency on a later change
def test_fails_a_dependency_on_a_later_change(repo, tmp_path):
    edit(plan_of(repo), ROW_1, "| 1 | `split-retry-timer` | 2 | 1 | not started |")
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert CHANGE_1 in out


# spec: workflow/planner / Plan check fails a change with no group
def test_fails_a_change_with_no_group(repo, tmp_path):
    edit(plan_of(repo), ROW_2, "| 2 | `use-retry-timer` | 1 |  | not started |")
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert CHANGE_2 in out


# spec: workflow/planner / Plan check fails a group with no flow test and no reason
def test_fails_a_group_with_no_flow_test_and_no_reason(repo, tmp_path):
    edit(plan_of(repo), FLOW, "Change 2 builds only after change 1.")
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "group 1" in out.lower()


# spec: workflow/planner / Plan check fails a task with no build entry
def test_fails_a_task_with_no_build_entry(repo, tmp_path):
    append(
        change_file(repo, CHANGE_1, "tasks.md"),
        "\n## 7. Docs\n\n- [ ] 7.7 Write the docs; verify the text reads well\n",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "7.7" in out


# spec: workflow/planner / Plan check fails a build entry with no task
def test_fails_a_build_entry_with_no_task(repo, tmp_path):
    extra = (
        '- 9.9 Files: `src/log.c`. Requirement: `net/retry` "Retry after a timeout". '
        "Behavior change: yes."
    )
    edit(plan_of(repo), E12, E12 + "\n" + extra)
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "9.9" in out


# spec: workflow/planner / Plan check fails a build entry with a missing field
@pytest.mark.parametrize(
    "field, removed",
    [
        ("Files", "Files: `src/retry.c`. "),
        ("Requirement", 'Requirement: `net/retry` "Retry after a timeout". '),
        ("Behavior change", "Behavior change: yes."),
    ],
)
def test_fails_a_build_entry_with_a_missing_field(repo, tmp_path, field, removed):
    assert removed in E12
    edit(plan_of(repo), E12, E12.replace(removed, ""))
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "1.2" in out
    assert field.lower() in out.lower()


# spec: workflow/planner / Plan check fails a task line with no verify step
def test_fails_a_task_line_with_no_verify_step(repo, tmp_path):
    edit(
        change_file(repo, CHANGE_1, "tasks.md"),
        "- [ ] 1.2 Split the timer out of `sync.c`; verify with `python -m pytest`",
        "- [ ] 1.2 Split the timer out of `sync.c`",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "1.2" in out


# spec: workflow/planner / Plan check fails a test task that comes late
def test_fails_a_test_task_that_comes_late(repo, tmp_path):
    # The test task (the build entry with Scenarios:) is now task 1.2.
    edit(
        change_file(repo, CHANGE_1, "tasks.md"),
        TASKS_1,
        "## 1. Timer\n\n"
        "- [ ] 1.1 Split the timer out of `sync.c`; verify with `python -m pytest`\n"
        '- [ ] 1.2 Write the tests of "Retry after a timeout"; verify each new test '
        "fails\n",
    )
    late_test = E11.replace("- 1.1 ", "- 1.2 ")
    early_code = E12.replace("- 1.2 ", "- 1.1 ")
    edit(plan_of(repo), E11 + "\n" + E12, early_code + "\n" + late_test)
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "Timer" in out or "group 1" in out.lower()


# spec: workflow/planner / Plan check fails a scenario that no field names
def test_fails_a_scenario_that_no_field_names(repo, tmp_path):
    append(
        delta_of(repo, CHANGE_1),
        "\n#### Scenario: Retry twice after a timeout\n\n"
        "- **WHEN** a call times out twice\n"
        "- **THEN** the sync retries the call twice\n",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "Retry twice after a timeout" in out


# spec: workflow/planner / Plan check fails a field name that no delta holds
@pytest.mark.parametrize("where", ["Scenarios field", "Manual checks line"])
def test_fails_a_field_name_that_no_delta_holds(repo, tmp_path, where):
    if where == "Scenarios field":
        edit(
            plan_of(repo),
            '"No retry after a success". Behavior change: no (tests only).',
            '"No retry after a success", "Ghost scenario". '
            "Behavior change: no (tests only).",
        )
    else:
        edit(
            plan_of(repo),
            SPECS_1 + "\nManual checks: none.",
            SPECS_1 + '\nManual checks: "Ghost scenario".',
        )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "Ghost scenario" in out


# spec: workflow/planner / Plan check fails a duplicate scenario name
def test_fails_a_duplicate_scenario_name(repo, tmp_path):
    # The copy has the same name as a scenario that the Scenarios: field names,
    # so no other check fails on it.
    append(
        delta_of(repo, CHANGE_1),
        "\n#### Scenario: Retry once after a timeout\n\n"
        "- **WHEN** a call times out again\n"
        "- **THEN** the sync retries the call once\n",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "Retry once after a timeout" in out
    assert "net/retry" in out


# spec: workflow/planner / Plan check fails a requirement missing from the Specs line
def test_fails_a_requirement_missing_from_the_specs_line(repo, tmp_path):
    append(
        delta_of(repo, CHANGE_1),
        "\n### Requirement: Log each retry\n\n"
        "The sync SHALL log each retry.\n\n"
        "#### Scenario: Log a retry\n\n"
        "- **WHEN** the sync retries a call\n"
        "- **THEN** the sync writes one log line\n",
    )
    # Name the new scenario in a Scenarios: field, so that only the Specs: line fails.
    edit(
        plan_of(repo),
        '"No retry after a success". Behavior change: no (tests only).',
        '"No retry after a success", "Log a retry". Behavior change: no (tests only).',
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "Log each retry" in out


# spec: workflow/planner / Plan check fails a Specs name that no delta holds
def test_fails_a_specs_name_that_no_delta_holds(repo, tmp_path):
    edit(
        plan_of(repo),
        SPECS_1,
        'Specs: `net/retry` ADDED "Retry after a timeout"; ADDED "Phantom requirement".',
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "Phantom requirement" in out


# spec: workflow/planner / Plan check fails a Checked block with no evidence
@pytest.mark.parametrize("where", ["plan", "design"])
def test_fails_a_checked_block_with_no_evidence(repo, tmp_path, where):
    block = "\n\nChecked: the owner said so in chat.\n"
    if where == "plan":
        good = "Checked: `grep -n timeout src/sync.c` shows one try."
        edit(plan_of(repo), good, good + block)
        # The block names itself by its text or by its line number.
        lines = plan_of(repo).read_text(encoding="utf-8").splitlines()
        number = next(i for i, l in enumerate(lines, 1) if "owner said so" in l)
        names = ["owner said so", f":{number}"]
    else:
        append(change_file(repo, CHANGE_1, "design.md"), block)
        names = ["owner said so", "design.md"]
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert any(name in out for name in names), out


# spec: workflow/planner / Plan check accepts the commands of the extended list
def test_accepts_the_commands_of_the_extended_list(repo, tmp_path):
    commands = [
        "rg -n timeout",
        "openspec list --json",
        "cmp old.txt new.txt",
        "ls src",
        "gh pr list",
        "pytest tests",
        "python3 -c pass",
    ]
    blocks = "".join(f"\n\nChecked: `{c}` shows the fact." for c in commands)
    edit(
        plan_of(repo),
        "Checked: `grep -n timeout src/sync.c` shows one try.",
        "Checked: `grep -n timeout src/sync.c` shows one try." + blocks,
    )
    code, out = check(repo, tmp_path)
    assert code == 0, out


# spec: workflow/planner / Plan check fails skip_specs
def test_fails_skip_specs(repo, tmp_path):
    # `openspec validate --strict` also fails on skip_specs next to a delta.
    # So the validate check fails as well. The output must still name the change.
    append(change_file(repo, CHANGE_2, ".openspec.yaml"), "skip_specs: true\n")
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert CHANGE_2 in out
    assert f"change `{CHANGE_2}`: .openspec.yaml sets skip_specs" in out


# spec: workflow/planner / Plan check fails a change that does not validate
def test_fails_a_change_that_does_not_validate(repo, tmp_path):
    # A requirement with no SHALL or MUST fails `openspec validate --strict`.
    # No other check reads the requirement text.
    edit(
        delta_of(repo, CHANGE_1),
        "The sync SHALL retry a call once after a timeout.",
        "The sync retries a call once after a timeout.",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert CHANGE_1 in out


# spec: workflow/planner / Plan check notes a shared requirement
def test_notes_a_shared_requirement(repo, tmp_path):
    # Change 2 modifies the requirement that change 1 adds. It holds the full text.
    append(
        delta_of(repo, CHANGE_2),
        "\n## MODIFIED Requirements\n\n"
        "### Requirement: Retry after a timeout\n\n"
        "The sync SHALL retry a call once after a timeout, and SHALL count the tries.\n\n"
        "#### Scenario: Retry once after a timeout\n\n"
        "- **WHEN** a call times out\n"
        "- **THEN** the sync retries the call once\n\n"
        "#### Scenario: No retry after a success\n\n"
        "- **WHEN** a call succeeds\n"
        "- **THEN** the sync does not retry the call\n",
    )
    edit(
        plan_of(repo),
        SPECS_2,
        'Specs: `net/retry` ADDED "Give up after five tries"; '
        'MODIFIED "Retry after a timeout".',
    )
    edit(
        plan_of(repo),
        '"Retry, then give up after five tries". Behavior change: no (tests only).',
        '"Retry, then give up after five tries", "Retry once after a timeout", '
        '"No retry after a success". Behavior change: no (tests only).',
    )
    code, out, err = run_check(plan_of(repo), tmp_path)
    assert code == 0, out + err
    notes = [
        line
        for line in (out + "\n" + err).splitlines()
        if line.startswith("note:")
    ]
    assert notes, out + err
    assert any("Retry after a timeout" in line for line in notes), notes


# spec: workflow/planner / Plan check fails a table with the wrong columns
def test_fails_a_table_with_the_wrong_columns(repo, tmp_path):
    edit(
        plan_of(repo),
        "| # | Change | Depends on | Group | Status |",
        "| # | Change | Depends on | Status |",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "#, Change, Depends on, Group, Status" in out


# spec: workflow/planner / Plan check fails a change name with no backticks
def test_fails_a_change_name_with_no_backticks(repo, tmp_path):
    edit(plan_of(repo), ROW_2, "| 2 | use-retry-timer | 1 | 1 | not started |")
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "row 2" in out


# spec: workflow/planner / Plan check fails a malformed Depends on cell
def test_fails_a_malformed_depends_on_cell(repo, tmp_path):
    edit(plan_of(repo), ROW_2, "| 2 | `use-retry-timer` | one | 1 | not started |")
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert CHANGE_2 in out


# spec: workflow/planner / Plan check fails a change with no build subsection
def test_fails_a_change_with_no_build_subsection(repo, tmp_path):
    text = plan_of(repo).read_text(encoding="utf-8")
    start = text.index(f"### 2. `{CHANGE_2}`")
    end = text.index("## Sessions")
    write(plan_of(repo), text[:start] + text[end:])
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert CHANGE_2 in out


# spec: workflow/planner / Plan check fails an open change with no tasks file
def test_fails_an_open_change_with_no_tasks_file(repo, tmp_path):
    change_file(repo, CHANGE_1, "tasks.md").unlink()
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert CHANGE_1 in out


# spec: workflow/planner / Plan check fails a task line with no task ID
def test_fails_a_task_line_with_no_task_id(repo, tmp_path):
    tasks = change_file(repo, CHANGE_1, "tasks.md")
    number = len(tasks.read_text(encoding="utf-8").splitlines()) + 1
    append(tasks, "- [ ] Write the docs; verify the text reads well\n")
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert f"tasks.md:{number}" in out


MAIN_SPEC = """## Purpose

The log of the sync.

## Requirements

### Requirement: Keep the log

The sync SHALL log each retry.

#### Scenario: Log the retry

- **WHEN** the sync retries a call
- **THEN** the sync writes one log line
"""


def add_main_spec(repo_path, capability, text):
    write(repo_path / "openspec" / "specs" / Path(capability) / "spec.md", text)


# spec: workflow/planner / Plan check fails a scenario name that a main spec holds
def test_fails_a_scenario_name_that_a_main_spec_holds(repo, tmp_path):
    add_main_spec(
        repo,
        "net/log",
        MAIN_SPEC.replace("Log the retry", "Retry once after a timeout"),
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "Retry once after a timeout" in out


# spec: workflow/planner / Plan check fails a scenario name that two open changes hold
def test_fails_a_scenario_name_that_two_open_changes_hold(repo, tmp_path):
    # Change 2 adds a second scenario with the name of a scenario of change 1.
    # The plan names it in the Scenarios: field, so no other check fails on it.
    edit(
        delta_of(repo, CHANGE_2),
        "#### Scenario: Retry, then give up after five tries\n",
        "#### Scenario: Retry once after a timeout\n\n"
        "- **WHEN** a call times out\n"
        "- **THEN** the sync retries the call once\n\n"
        "#### Scenario: Retry, then give up after five tries\n",
    )
    edit(
        plan_of(repo),
        '"Retry, then give up after five tries". Behavior change: no (tests only).',
        '"Retry, then give up after five tries", "Retry once after a timeout". '
        "Behavior change: no (tests only).",
    )
    code, out = check(repo, tmp_path)
    assert code == 1, out
    assert "Retry once after a timeout" in out


# spec: workflow/planner / Plan check accepts the scenario names of a modified requirement
def test_accepts_the_scenario_names_of_a_modified_requirement(repo, tmp_path):
    add_main_spec(repo, "net/log", MAIN_SPEC)
    append(
        delta_of(repo, CHANGE_2),
        "\n## MODIFIED Requirements\n\n"
        "### Requirement: Keep the log\n\n"
        "The sync SHALL log each retry and each failure.\n\n"
        "#### Scenario: Log the retry\n\n"
        "- **WHEN** the sync retries a call\n"
        "- **THEN** the sync writes one log line\n",
    )
    # The MODIFIED requirement sits in the delta of capability net/log.
    modified = delta_of(repo, CHANGE_2)
    text = modified.read_text(encoding="utf-8")
    head, tail = text.split("\n## MODIFIED Requirements\n", 1)
    write(modified, head)
    write(
        change_file(repo, CHANGE_2, "specs", "net", "log", "spec.md"),
        "## MODIFIED Requirements\n" + tail,
    )
    edit(
        plan_of(repo),
        SPECS_2,
        'Specs: `net/retry` ADDED "Give up after five tries"; '
        '`net/log` MODIFIED "Keep the log".',
    )
    edit(
        plan_of(repo),
        '"Retry, then give up after five tries". Behavior change: no (tests only).',
        '"Retry, then give up after five tries", "Log the retry". '
        "Behavior change: no (tests only).",
    )
    code, out = check(repo, tmp_path)
    assert code == 0, out
