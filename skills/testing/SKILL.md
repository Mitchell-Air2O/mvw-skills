---
name: testing
description: The framework's test rules, which the planner, the test worker, the worker and the reviewer read. It holds the tag rule that links a test to its scenario, the rules for tests first, flow tests and manual checks, the template of a project's test guide, and scripts/spec_coverage.py. Use it when you write, change or review a test, or check what proves a scenario. It also loads for test work outside a plan.
---

# Testing

This skill holds the framework's test rules. Read it before you write a test, plan a test
task, or review a test. Each scenario of a spec is a case that a test or a manual check
proves.

A project's own test guide holds the commands, the test levels and the test paths. This
skill holds the rules that do not change from project to project.

## Who reads this skill, and why

- The planner reads it to plan the test tasks, the flow test of a merge group and the
  `Manual checks:` line. It takes the commands from the project's test guide.
- The test worker reads it to write the tests first.
- The worker reads it to know what a test file is for. It never edits one.
- The reviewer reads it to check the tests against the rules.

## One test for each scenario

- Each automated test proves one scenario. It carries one tag line for each scenario that
  it proves, in a comment right above the test:

  ```text
  spec: <capability> / <Scenario name>
  ```

  The capability is the folder path of the spec under `openspec/specs/`, for example
  `workflow/planner`. The name is the exact scenario name. Write the line behind the
  comment marker of the language.
- Group the tests by capability: one test file, or one folder, for each capability. The
  test guide names the path pattern.
- A scenario name is unique in its capability.
- A rename of a scenario breaks its tag. `spec_coverage.py` reports the old tag as stray.
  Rename the tag with the scenario.
- A spec file holds no reference to a test or a manual check. The link goes from the test
  to its scenario.

## Write the test from the scenario

- The WHEN clauses set up and act. The THEN clauses are the asserts.
- Assert what a caller sees: the output, the exit code or a public result. Never assert a
  private field. The principle "Design for test" of the `design-principles` skill says
  why.
- Use no sleep and no network.
- Keep the tests independent. No test depends on the order of the tests. No test shares
  state with another test.
- A defect fix starts with the failing test of the scenario that it adds.

## Tests first

Stage 1 of each change is its test stage.

- A test worker writes the tests of every new or changed scenario of the change. It also
  writes the flow test when the change holds one. It works from the delta specs,
  `design.md`, this skill and the project's test guide.
- The test worker writes no product code.
- The test worker runs the new tests. Each new test fails, or does not build because an
  interface that `design.md` names does not exist yet.
- A new test that passes before the code changes is a deviation. Either the behavior is
  not new, or the test is wrong. The test worker reports it, and the builder records it.
- The implementation workers then make the tests pass. They never edit a test file. A
  worker that finds a test wrong stops and reports a deviation. The builder decides, and
  asks the owner when the spec is wrong.

## The level of a proof

Prove a change at the first level that can prove it. The test guide lists the levels in
order, from the cheapest to the most costly. A level that needs a person or a machine
comes after the levels that run on the PC.

## Flow tests

A merge group of more than one change gets one flow test. It drives one path through all
changes of the group and shows that they work together.

- The planner writes the flow scenario into the delta of the last change of the group,
  because only then do all parts exist. It names the flow test under the group in
  `## Changes`.
- The test worker of that change writes the flow test first, like any test.
- A group with no flow test needs the reason in `## Changes`.

## Manual checks

A scenario that only a person or a machine can prove gets a manual check. It is a step in
the manual check document that the test guide names. It carries the same tag line as a
test.

- The plan lists the manual checks of a change on its `Manual checks:` line.
- A change archives without its manual checks. The merge commit names them.
- When the owner runs a check, the builder appends the result under the change, dated.

## A scenario with no proof

A scenario under an ADDED or MODIFIED requirement with no test and no manual check blocks
the archive. Only the owner can let it pass. The plan records the owner's dated answer,
with the scenario and the reason. The reviewer reports a tag that names no scenario as a
V# at WARNING.

## spec_coverage.py

`scripts/spec_coverage.py` shows what proves each scenario. Run it from the project root,
the folder that holds `openspec/`. It uses the Python standard library only. In a project,
the script is in `.agents/skills/testing/scripts/`. In mvw-skills, it is in
`skills/testing/scripts/`.

```text
python3 .agents/skills/testing/scripts/spec_coverage.py (--change <name> | --all) [path ...]
```

- `--change <name>` reads the scenarios under the ADDED and MODIFIED requirements of
  `openspec/changes/<name>/specs/**/spec.md`. It skips REMOVED and RENAMED requirements.
- `--all` reads every scenario of `openspec/specs/**/spec.md`.
- With paths, it searches only those files and folders. With no path, it searches the
  project root except `openspec/`, `plans/`, `.agents/`, `.claude/` and `.git/`. Give the
  test paths from the test guide to keep the search fast and exact.
- A tag in a `.md` file is a manual check. A tag in any other file is a test. A line with
  the placeholders `<capability>` and `<Scenario name>` is not a tag.
- It prints each scenario with its capability, then its tests as `file:line` and its
  manual checks as `manual file:line`. A scenario with neither gets the mark `NO PROOF`.
  Then it prints each stray tag with its `file:line`.
- It exits 1 when a scenario has no proof, or when a tag names a scenario that neither
  `openspec/specs/` nor the deltas of an open change hold. Otherwise it exits 0.
- It exits 2 when `openspec/` or the change folder is missing.

Do not write a real-looking tag in a `.md` file as an example. The script reads it as a
manual check. Use the placeholders.

## The test guide of a project

Each project keeps one test guide file. The "Test guide" row of the values table in its
`AGENTS.md` names it. The planner and the builder take the commands from the guide. If a
section is missing, the planner asks the owner.

Use this template:

````markdown
# Test guide of <project>

## Commands

- Build: <command>
- Tests of one capability: <command with the capability as a placeholder>
- Full suite: <command>
- Flow tests: <command, or "none" with the reason>

## Test levels

Prove a change at the first level that can prove it.

1. <Level 1, for example the tests on the PC>
2. <Level 2, for example the machine>

## Test paths

- Tests: <path pattern, with one file or folder for each capability>
- Each test carries a tag line in a comment right above it, as the testing skill says.

## Manual check document

<Path of the document. Each check carries the same tag line as a test.>
````
