# Apply the retro proposals of issues #1 to #4

**Status:** Done. All changes merged by the merge procedure.

| # | Change | Depends on | Group | Status |
|---|---|---|---|---|
| 1 | `apply-retro-proposals` | none | 1 | merged |

**Next step:** None. The plan is done.

## Why

A builder review of another project opened issues #1 to #4. `plan_check.py` cannot find
the OpenSpec CLI on some Windows PCs, so the builder validates each change by hand. Six
rule gaps in the planner, the builder and the reviewer let a decision skip values and
steps, let a brief drop the project's commands, and let a proposal issue reach a public
repository with too little context to act on. With no change, each future plan repeats the
same findings and the same manual fixes.

## Changes

One change, by the owner's choice: the script fix and the text rules are small, and each
part can merge alone. A group of one needs no flow test.

## Decisions

None that span more than one change. See `design.md` of the change.

## Build

### 1. `apply-retro-proposals`

Specs: `workflow/planner` ADDED "A Checked line covers each value of a ported call and each step of a fixture"; ADDED "The planner writes a scenario for a file that does not parse and for each write rule"; ADDED "plan_check finds the OpenSpec CLI through OPENSPEC_CLI"; `workflow/builder` ADDED "The brief copies the project's command rows"; `workflow/reviewer` MODIFIED "A framework proposal becomes an issue only after the owner approves it"; ADDED "A proposal issue carries its context and no private data".
Manual checks: "Checked line quotes each value of a ported call", "Checked line for a fixture covers each step of the test", "Planner writes a scenario for a file that does not parse", "Planner writes a scenario for each write rule", "Brief holds the project's command rows", "Reviewer opens an issue for an approved proposal", "Reviewer opens no issue for a declined proposal", "Proposal issue holds the context sections", "Proposal issue names no project", "Reviewer fixes the label and the title after it opens the issue".

- 1.1 Files: `tests/workflow/planner/test_plan_check.py`. Read: `design.md` Decision 2,
  `tests/README.md`, the `testing` skill. Requirement: `workflow/planner` "plan_check
  finds the OpenSpec CLI through OPENSPEC_CLI". Scenarios: "Plan check finds the CLI
  through OPENSPEC_CLI", "Plan check fails an OPENSPEC_CLI that names no file", "Plan
  check names the manual command when it finds no CLI". Behavior change: no (tests only).
- 1.2 Files: `skills/planner/scripts/plan_check.py`. Read: `design.md` Decision 1.
  Requirement: `workflow/planner` "plan_check finds the OpenSpec CLI through
  OPENSPEC_CLI". Behavior change: yes.
- 2.1 Files: `tests/MANUAL_CHECKS.md`. Read: the `testing` skill, section "Manual checks".
  Requirement: each requirement of the Specs line except "plan_check finds the OpenSpec
  CLI through OPENSPEC_CLI". Behavior change: no.
- 2.2 Files: `skills/planner/SKILL.md`. Read: `design.md` Decision 3. Requirement:
  `workflow/planner` "A Checked line covers each value of a ported call and each step of
  a fixture", "The planner writes a scenario for a file that does not parse and for each
  write rule". Behavior change: yes.
- 2.3 Files: `skills/builder/SKILL.md`. Read: `design.md` Decision 4. Requirement:
  `workflow/builder` "The brief copies the project's command rows". Behavior change: yes.
- 2.4 Files: `skills/reviewer/SKILL.md`. Read: `design.md` Decision 5. Requirement:
  `workflow/reviewer` "A framework proposal becomes an issue only after the owner
  approves it", "A proposal issue carries its context and no private data". Behavior
  change: yes.
- 2.5 Files: none. Requirement: all of the Specs line. Behavior change: no.

Stages (2026-12-14):
- Stage 1: 1.1, test worker, Sonnet medium.
- Stage 2: 1.2, the builder (a few lines in one file).
- Stage 3: 2.1 to 2.4, worker, Sonnet low (prose edits across four files).
- Stage 4: 2.5, the builder.

The commit body of the change names `Fixes #1`, `Fixes #2`, `Fixes #3` and `Fixes #4`.

## Sessions

Sessions: planner session of 2026-12-14 (the session ID is not available to the planner); builder 22f22446-db4c-44b4-a170-fa7d035681a9.
- 2026-12-14 Stage 1 landed (test worker, 68k tokens). The three tests failed by an assert.

Stage results:
- 2026-12-14 Deviation, decided by the builder: the hidden PATH of the stage 1 tests also
  hid node, so the CLI shim could not start. The builder adds the folder of node to that
  PATH. The spec does not change.
- 2026-12-14 Stage 2 landed (the builder). `python -m pytest tests/workflow/planner`: 40 passed.
- 2026-12-14 Stage 3 landed (Sonnet low, 79k tokens). The builder reworded one sentence of the issue rule and rewrapped it. `spec_coverage.py --change`: 13 scenarios, 0 with no proof.
- 2026-12-14 Stage 4 landed (the builder): pytest 107 passed; py_compile clean; `openspec validate --specs --strict` 6 passed; the change is valid.

Review 1 (2026-12-14, the builder against design.md Decisions 1 to 5 and the deltas): no V#, G# or R#.
- F1: the old reviewer manual checks "Reviewer opens an issue for an approved proposal" and "Reviewer opens no issue for a declined proposal" do not name the approval of the full title and body. A new check covers it.

Tests: 13 scenarios, 0 with no proof, 0 stray tags

Archived: 2026-12-14, see the next commit.
