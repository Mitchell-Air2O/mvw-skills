# workflow/testing Specification

## Purpose

The testing capability sets the framework's test rules: each scenario has a tagged test or
a manual check, tests come first, and `spec_coverage.py` shows what proves each scenario.
It also covers the test guide that each project keeps and the framework's own pytest tests.

## Requirements

### Requirement: Each test names the scenario that it proves

Each automated test SHALL carry one tag line for each scenario that it proves, in a comment
right above the test: `spec: <capability> / <Scenario name>`. The tests SHALL be grouped by
capability, with one test for each scenario. A scenario name SHALL be unique in the
repository, across all capabilities.

#### Scenario: Test carries a tag line

- **WHEN** a test worker writes a test for a scenario
- **THEN** a comment right above the test holds `spec: <capability> / <Scenario name>`

#### Scenario: One test proves one scenario

- **WHEN** a scenario has an automated proof
- **THEN** one test proves it, in the folder of its capability

#### Scenario: Specs hold no repeated scenario name

- **WHEN** a test lists the scenario names of every spec in `openspec/specs/`
- **THEN** each name occurs one time

### Requirement: The testing skill holds the test rules

The testing skill SHALL state these rules: one test for each scenario with its tag; the
WHEN clauses set up and act, and the THEN clauses assert; assert what a caller sees and
never a private field; no sleep, no network, no order between tests and no state shared
between tests; a defect fix starts with the failing test of its new scenario; prove a
change at the first level that can prove it. The skill SHALL hold the template of the test
guide.

#### Scenario: Defect fix starts with a failing test

- **WHEN** a fix brings code back to its specified behavior
- **THEN** the fix starts with the failing test of the scenario that it adds

#### Scenario: Test asserts only what a caller sees

- **WHEN** a test worker writes the THEN clauses of a scenario as asserts
- **THEN** the asserts read the output, the exit code or a public result, and no private
  field

### Requirement: Each project keeps a test guide

Each project SHALL keep one test guide file, and its `AGENTS.md` values table SHALL name it
in a "Test guide" row. The guide SHALL hold the sections `## Commands` (the build, the
tests of one capability, the full suite and the flow tests), the test levels in order, the
test paths with their pattern, and the manual check document. The planner and the builder
SHALL take the commands from the guide.

#### Scenario: Guide holds the required sections

- **WHEN** a project writes its test guide from the template
- **THEN** the guide holds `## Commands`, the test levels, the test paths and the manual
  check document

#### Scenario: Commands come from the guide

- **WHEN** the planner or the builder needs a test command
- **THEN** it takes the command from the guide that the "Test guide" row names

### Requirement: A scenario that only a person can prove gets a manual check

A scenario that only the machine or a person can prove SHALL get a manual check: a step in
the manual check document, with the same `spec:` tag line. A spec file MUST NOT hold a
reference to a test or a manual check. The plan SHALL list the manual checks of a change on
its `Manual checks:` line. A change SHALL archive without its manual checks, and the merge
commit SHALL name them. The builder SHALL append the result of each manual check that the
owner runs under the change, dated.

#### Scenario: Manual check carries a tag

- **WHEN** a scenario gets a manual check
- **THEN** the check is a step in the manual check document with a `spec:` tag line

#### Scenario: Change archives with open manual checks

- **WHEN** a change has a manual check that the owner has not run
- **THEN** the change archives
- **AND** the merge commit names the open manual check

### Requirement: A flow test proves each group of more than one change

A merge group of more than one change SHALL get one flow test that drives one path through
all changes of the group. The test worker of the last change of the group SHALL write it
first, like any test. The framework SHALL accept a group with no flow test only when
`## Changes` gives the reason.

#### Scenario: Test worker writes the flow test first

- **WHEN** the last change of a group holds a flow scenario
- **THEN** the test worker of that change writes the flow test in its test stage

### Requirement: spec_coverage lists the scenarios of a change or of the specs

`spec_coverage.py (--change <name> | --all) [path ...]` SHALL run from the project root, the
folder that holds `openspec/`. `--change <name>` SHALL read the scenarios under the
`## ADDED Requirements` and `## MODIFIED Requirements` of
`openspec/changes/<name>/specs/**/spec.md`. The capability SHALL be the folder path under
`specs/`. `--all` SHALL read every scenario of `openspec/specs/**/spec.md`. The script SHALL
print each scenario with its tests and its manual checks.

#### Scenario: Coverage reads the scenarios of a change

- **WHEN** `spec_coverage.py --change <name>` runs on a change with ADDED and MODIFIED
  requirements
- **THEN** the output lists each scenario of those requirements with its capability

#### Scenario: Coverage reads all the specs

- **WHEN** `spec_coverage.py --all` runs
- **THEN** the output lists each scenario of `openspec/specs/**/spec.md`

#### Scenario: Coverage ignores removed requirements

- **WHEN** a change holds a REMOVED requirement
- **THEN** `spec_coverage.py --change <name>` lists no scenario for it

### Requirement: spec_coverage finds the tags and tells a test from a manual check

A tag is a line that holds `spec: <capability> / <Scenario name>`. The capability is parts
of letters, digits, `_` and `-`, joined by `/`. A tag in a `.md` file SHALL be a manual
check, and in other files a test. With paths, the script SHALL search only those paths;
with none, the project except `openspec/`, `plans/`, `.agents/` and `.claude/`. The output
SHALL show a test as `file:line` and a manual check as `manual` with `file:line`.

#### Scenario: Coverage lists a test with its file and line

- **WHEN** a Python file holds a tag for a scenario
- **THEN** the output lists the scenario with that test as `file:line`

#### Scenario: Coverage lists a manual check

- **WHEN** a Markdown file holds a tag for a scenario
- **THEN** the output lists the scenario with a `manual` entry and `file:line`

#### Scenario: Coverage searches only the named paths

- **WHEN** `spec_coverage.py` runs with a path
- **THEN** a tag outside that path does not count

#### Scenario: Coverage ignores a placeholder tag

- **WHEN** a file holds the line `spec: <capability> / <Scenario name>` as an example
- **THEN** `spec_coverage.py` does not count the line as a tag and does not report it

#### Scenario: Coverage skips the excluded folders by default

- **WHEN** `spec_coverage.py` runs with no path and a tag sits under `plans/`
- **THEN** the tag does not count

### Requirement: spec_coverage fails on an unproved scenario or a stray tag

`spec_coverage.py` SHALL exit 1 on a scenario with no test and no manual check, and on a
tag that names a scenario that neither `openspec/specs/` nor the deltas of an open change
hold. Otherwise it SHALL exit 0. The output SHALL name the scenario or the tag for each
failure.

#### Scenario: Coverage passes when every scenario has a proof

- **WHEN** each scenario read has a test or a manual check and no tag is stray
- **THEN** `spec_coverage.py` exits 0

#### Scenario: Coverage fails on a scenario with no proof

- **WHEN** a scenario has no test and no manual check
- **THEN** `spec_coverage.py` exits 1 and the output names the scenario

#### Scenario: Coverage fails on a tag with no scenario

- **WHEN** a tag names a scenario that no spec and no open delta holds
- **THEN** `spec_coverage.py` exits 1 and the output names the tag and its `file:line`

#### Scenario: Coverage accepts a tag for a scenario of an open change

- **WHEN** a tag names a scenario that only the delta of an open change holds
- **THEN** `spec_coverage.py` does not report the tag as stray

### Requirement: The framework tests its own scripts with pytest

mvw-skills SHALL test its scripts with pytest in `tests/`, and `requirements-dev.txt` SHALL
pin the pytest version. The tests SHALL be in one folder for each capability, as
`tests/<capability>/test_<subject>.py`, where the subject is a script or the repository
layout, and each test SHALL carry the tag of its scenario. A
scenario that only the behavior of a skill text proves SHALL get a manual check in
`tests/MANUAL_CHECKS.md`. `tests/README.md` SHALL be the test guide of mvw-skills.

#### Scenario: Pytest tests sit in the capability folder

- **WHEN** a test proves a scenario of `workflow/planner`
- **THEN** the test file is under `tests/workflow/planner/`

#### Scenario: Skill-text scenario gets a manual check

- **WHEN** only a skill text proves a scenario
- **THEN** `tests/MANUAL_CHECKS.md` holds a step with the tag of that scenario
