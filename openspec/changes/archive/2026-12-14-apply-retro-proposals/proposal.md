## Why

The retro of a builder review opened issues #1 to #4. They show one script defect and six
rule gaps. `plan_check.py` cannot find the OpenSpec CLI on some Windows PCs, so the builder
validates each change by hand. The skill texts let a design decision skip values and steps,
let a brief drop the project's commands, and let a proposal issue reach GitHub with too
little context to act on.

## What Changes

- `plan_check.py` finds the OpenSpec CLI through the variable `OPENSPEC_CLI` when
  `shutil.which` finds nothing. A variable that names no file is a failure. When the CLI
  is not found, the failure line names `OPENSPEC_CLI` and the manual command
  `openspec validate <name> --strict` (issue #1).
- The planner: a `Checked:` line of a decision that ports a call quotes each value that
  the old call passes (P3). A `Checked:` line for a test fixture runs each step that the
  test needs (P8). A command that reads a file the user can edit gets a scenario for a
  file that does not parse (P5). Each write rule gets a scenario (P6). Issues #2, #3, #4.
- The builder: each worker brief copies the project's values rows that name commands
  (P4, issue #2).
- The reviewer: a proposal issue holds the context that led to the proposal, in fixed
  sections. It names no project and holds no private path or code, because the
  repository is public. The owner sees the full body before the reviewer posts it. After
  it posts, the reviewer checks the label and the title.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `workflow/planner`: the CLI lookup of `plan_check.py`, and the rules for decisions and
  scenarios.
- `workflow/builder`: the worker brief.
- `workflow/reviewer`: the proposal issue.

## Impact

- `skills/planner/scripts/plan_check.py`, `skills/planner/SKILL.md`.
- `skills/builder/SKILL.md`.
- `skills/reviewer/SKILL.md`.
- `tests/workflow/planner/test_plan_check.py`, `tests/MANUAL_CHECKS.md`.
- Closes issues #1, #2, #3 and #4.
