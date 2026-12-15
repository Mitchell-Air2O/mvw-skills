## ADDED Requirements

### Requirement: A Checked line covers each value of a ported call and each step of a fixture

When a decision ports an old call, its `Checked:` line SHALL quote each value that the old
call passes, the identity and the path forms included. A `Checked:` line for a test
fixture SHALL cover each step that the test needs: the setup, the action, the read of each
assert and the teardown.

#### Scenario: Checked line quotes each value of a ported call

- **WHEN** the planner writes a decision that ports an old call
- **THEN** its `Checked:` line quotes each value that the old call passes, the identity
  and the path forms included

#### Scenario: Checked line for a fixture covers each step of the test

- **WHEN** the planner writes a decision about a test fixture
- **THEN** its `Checked:` line covers the setup, the action, the read of each assert and
  the teardown

### Requirement: The planner writes a scenario for a file that does not parse and for each write rule

For each command that reads a file the user can edit, the planner SHALL write a scenario
for a file that does not parse: the command prints an `error:` line and exits 1. A file
that only the tool writes is out of scope. Each write rule that a `design.md` states
(merge, skip, replace, delete none) SHALL get a scenario.

#### Scenario: Planner writes a scenario for a file that does not parse

- **WHEN** a change adds or changes a command that reads a file the user can edit
- **THEN** the delta holds a scenario in which the file does not parse, and the command
  prints an `error:` line and exits 1

#### Scenario: Planner writes a scenario for each write rule

- **WHEN** a `design.md` states a write rule
- **THEN** the delta holds a scenario for that rule

### Requirement: plan_check finds the OpenSpec CLI through OPENSPEC_CLI

`plan_check.py` SHALL find the OpenSpec CLI on `PATH`, and else through the environment
variable `OPENSPEC_CLI`. It SHALL fail an open change when `OPENSPEC_CLI` names no file,
and it SHALL then try nothing else. When it finds no CLI, the failure SHALL name
`OPENSPEC_CLI` and the command `openspec validate <name> --strict`.

#### Scenario: Plan check finds the CLI through OPENSPEC_CLI

- **WHEN** the OpenSpec CLI is not on `PATH`
- **AND** `OPENSPEC_CLI` names the CLI
- **THEN** `plan_check.py` validates each open change with that CLI and reports no
  failure for a good plan

#### Scenario: Plan check fails an OPENSPEC_CLI that names no file

- **WHEN** the OpenSpec CLI is not on `PATH`
- **AND** `OPENSPEC_CLI` names a path where no file exists
- **THEN** `plan_check.py` exits 1 and the output holds `OPENSPEC_CLI names no file:` with
  the path

#### Scenario: Plan check names the manual command when it finds no CLI

- **WHEN** the OpenSpec CLI is not on `PATH`
- **AND** `OPENSPEC_CLI` is not set
- **THEN** `plan_check.py` exits 1 and the output names `OPENSPEC_CLI` and
  `openspec validate <name> --strict` with the name of the change
