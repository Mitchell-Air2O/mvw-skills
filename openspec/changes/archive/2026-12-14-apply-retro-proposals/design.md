## Context

See proposal.md, "Why". `plan_check.py` finds the CLI in `check_open_change` with
`shutil.which("openspec")`. The three skill texts hold the rules that the retro found
weak. The repository `Mitchell-Air2O/mvw-skills` is public, so each proposal issue is
public.

## Goals / Non-Goals

**Goals:** the builder validates each change through `plan_check.py` on a PC where
`shutil.which` fails; six rules close the gaps of issues #2 to #4; a proposal issue
carries enough context for a reader who never saw the session.

**Non-Goals:** the root cause of the `shutil.which` failure on the other PC; a script that
writes or checks the issue body; a relabel of issues #1 to #4 (the owner closes them).

## Decisions

### Decision 1: Find the CLI with `shutil.which`, then with `OPENSPEC_CLI`

`check_open_change` tries `shutil.which("openspec")` first. If it finds nothing, it reads
the environment variable `OPENSPEC_CLI`.

- If `OPENSPEC_CLI` is set and names a file, the script runs that file.
- If `OPENSPEC_CLI` is set and names no file, the change fails with
  `OPENSPEC_CLI names no file: <path>`. The script tries nothing else.
- If neither finds the CLI, the change fails with a line that names `OPENSPEC_CLI` and
  the manual command `openspec validate <name> --strict`.

Checked: `rg -n "shutil.which" skills/planner/scripts/plan_check.py` gives
`391:    exe = shutil.which("openspec")`, the only lookup. On this PC
`python3 -c "import shutil;print(shutil.which('openspec'))"` prints
`C:\Users\MitchellVanWagoner\AppData\Roaming\npm\openspec.CMD`, so the defect does not
reproduce here.

Assumption: on the PC of issue #1, Python sees a `PATH` or a `PATHEXT` that differs from
the shell. The variable works whatever the cause is.

Principles: a fallback that cannot reach its goal returns an error (the bad-variable
case). The simplest design: one variable, no search of install folders.

Rejected alternatives:
- Try `%APPDATA%\npm\openspec.cmd` directly. It hard-codes one install path of one
  package manager.
- Only a better failure text. The builder still validates each change by hand.
- Fall back to `shutil.which` when the variable names no file. It hides a typo in the
  variable.

### Decision 2: The tests hide the CLI with a `PATH` that holds only git

A test of Decision 1 runs `plan_check.py` with `PATH` set to the folder of git alone, so
`shutil.which("openspec")` finds nothing. `plan_check.py` still needs git, because it calls
`git -C <folder>` for the worktree list. `run_check` gets an optional `env` argument. The
test of the valid variable sets `OPENSPEC_CLI` to the path that `openspec_bin()` returns.

Checked: `rg -n "subprocess.run|\"git\"" skills/planner/scripts/plan_check.py` gives
`90:    done = subprocess.run(`, `91:        ["git", "-C", str(folder), *args],` and
`395:        done = subprocess.run(`. On this PC
`python3 -c "import shutil;print(shutil.which('git'))"` prints
`C:\Program Files\Git\cmd\git.EXE`, and the CLI is in `...\AppData\Roaming\npm`, a
different folder. The fixture runs every step that the test needs: `build_good_repo`
calls git and openspec with the full `PATH` (setup); `run_check` starts `sys.executable`
by its full path (action); the asserts read only the output (read); `tmp_path` is
removed by pytest (teardown).

Assumption: on a PC where git and the CLI share one folder, the test cannot hide the
CLI. The test then skips with that reason.

Principles: follow the existing pattern of `run_check` and `openspec_bin()`.

Rejected alternatives:
- Monkeypatch `shutil.which` in-process. `run_check` runs the script as a subprocess, so
  a patch does not reach it.

### Decision 3: The planner rules go into the decision rules and the task rules

P3 and P8 go into section 8 of `skills/planner/SKILL.md` ("Rules for a decision"), next to
the rules for callers and readers. P5 and P6 go into section 7 ("List the tasks"), next to
the rule that each scenario needs a proof. P5 applies only to a command that reads a file
the user can edit; a file that only the tool writes is out of scope.

Checked: `rg -n "^## " skills/planner/SKILL.md` gives `## 7. List the tasks` at line 197
and `## 8. Rules for a decision` at line 265.

Principles: one place for each rule.

Rejected alternatives:
- A new section for retro rules. It splits the decision rules into two places.

### Decision 4: The brief copies the project's command rows

Step 3 of the stage loop in `skills/builder/SKILL.md` gets one brief item: the rows of the
project's values table that name commands (Build, Python, test runner), copied as they
stand. It sits next to "the build to run".

Checked: `rg -n "the build to run" skills/builder/SKILL.md` gives line 202, in the brief
list of step 3.

Rejected alternatives:
- Name the rows in the brief by reference only. The worker of issue #2 had the reference
  and still wrote a wrong command.

### Decision 5: The proposal issue holds six sections and no private data

In section 4 of `skills/reviewer/SKILL.md`, the framework P# rule changes:

1. The body has the sections **Situation**, **What happened**, **Why the current rule
   misses it** (with a quote of the current text of the target file), **Proposal** (the
   target file and the exact text), **Evidence** and **Cost of no change**.
2. The body and the title name no project, and hold no private path and no code from the
   project. Public tool names and public API calls stay. The title ID becomes
   `<kind of project>/P#: <one line>`.
3. The reviewer shows the owner the full title and body. The approval covers that text.
4. After `gh issue create`, the reviewer runs `gh issue view <n> --json labels,title`. If
   the label `proposal` is missing or the title differs, it fixes the issue with
   `gh issue edit`.

Checked: `gh repo view --json visibility,nameWithOwner` prints
`{"nameWithOwner":"Mitchell-Air2O/mvw-skills","visibility":"PUBLIC"}`.
`gh label list` prints `proposal	A framework proposal (P#) that the owner approved at a
review`. `gh issue list --json labels` shows no label on issues #1 to #4, against the
rule at `skills/reviewer/SKILL.md:199`.

Principles: a check only where you can name the failure: the label was missed on four
issues out of four.

Rejected alternatives:
- Keep the project name in the ID. It posts a private project name on a public
  repository.
- A script that builds the body. The context is prose that the reviewer must write.

## Risks / Trade-offs

- [The general wording of a public issue loses detail] → The plan of the project keeps
  the full P# text and links the issue.
- [A text rule has no automated test] → Each rule gets a manual check in
  `tests/MANUAL_CHECKS.md`.
