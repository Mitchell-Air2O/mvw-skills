# workflow/planner Specification

## Purpose

The planner turns a request into a plan file and one OpenSpec change folder for each
change of the plan. It drives the OpenSpec CLI, asks the owner the questions that fix
each requirement, and checks the plan with `plan_check.py`.

## Requirements

### Requirement: The planner drives the OpenSpec CLI

The planner SHALL create each change with the OpenSpec CLI commands `openspec list --json`,
`openspec new change`, `openspec instructions`, `openspec status` and `openspec validate`.
The planner MUST NOT call `openspec-propose`. The planner SHALL ask the owner before it
runs `openspec init` in a project that has no OpenSpec root.

#### Scenario: Planner writes a change with the CLI

- **WHEN** the owner asks the planner to plan a piece of work
- **THEN** the planner creates each change folder with `openspec new change`
- **AND** the planner does not call the `openspec-propose` skill

#### Scenario: Planner asks before it initializes OpenSpec

- **WHEN** `openspec list --json` reports `"root": null`
- **THEN** the planner asks the owner before it runs `openspec init`

### Requirement: The planner grills the owner and keeps the default schema

The planner SHALL ask the owner the questions that fix each requirement and its
scenarios, and SHALL list the open decisions first in one block and stop. Each change
MUST use the `spec-driven` schema, so each change folder keeps the default OpenSpec form.
Each change MUST carry a spec delta, and the planner MUST NOT set `skip_specs`.

#### Scenario: Planner lists the open decisions and stops

- **WHEN** the planner has open decisions after its research
- **THEN** the planner lists them in one numbered block
- **AND** the planner stops until the owner answers

#### Scenario: Change folder keeps the default form

- **WHEN** the planner writes a change folder
- **THEN** `openspec/config.yaml` names `schema: spec-driven`
- **AND** the folder holds `proposal.md`, `design.md`, `tasks.md` and a delta spec
- **AND** the `.openspec.yaml` of the change does not set `skip_specs`

### Requirement: Each decision carries evidence and its rejected alternatives

Each decision in a `design.md` SHALL carry a `Checked:` line or an `Assumption:` line.
Each decision SHALL name the design principles that it applies or breaks, and SHALL list
the alternatives that it rejected, each with the reason. A decision that breaks a
principle MUST give the reason. When a decision prescribes a command, its `Checked:` line
SHALL quote the output of that exact command.

#### Scenario: Design decision names its evidence and principles

- **WHEN** the planner writes a decision in `design.md`
- **THEN** the decision has a `Checked:` or an `Assumption:` line
- **AND** the decision names the design principles that it applies or breaks

#### Scenario: Decision that prescribes a command quotes its run

- **WHEN** a decision prescribes a command
- **THEN** its `Checked:` line quotes the output of that exact command, with every flag

#### Scenario: Design decision records the rejected alternatives

- **WHEN** the planner rejects an alternative
- **THEN** the planner writes the alternative and the reason under the decision that
  rejected it

### Requirement: The plan has a status block and a fixed layout

The plan SHALL be the file `plans/<NAME>_PLAN.md`. After the `# ` title line, the first
non-blank line MUST start with `**Status:**`, then the changes table MUST follow, then a
line that starts with `**Next step:**`, all before the first `## ` heading. The table MUST
have the columns `#`, `Change`, `Depends on`, `Group` and `Status`. The change name MUST be
in backticks. `Depends on` MUST be `none` or change numbers separated by commas. `Group`
MUST be a number.

#### Scenario: Plan layout puts the status block under the title

- **WHEN** the planner writes a plan
- **THEN** the status line, the changes table and the next-step line come before the
  first `## ` heading

#### Scenario: Plan holds the fixed sections

- **WHEN** the planner writes a plan
- **THEN** the plan holds `## Why`, `## Changes`, `## Decisions`, `## Build` and
  `## Sessions`, in that order

#### Scenario: Planner keeps gopher answers out of the plan

- **WHEN** the planner uses a gopher during research
- **THEN** the plan holds no gopher answer and no session memory

### Requirement: The plan splits the work into changes and merge groups

The plan SHALL list its changes in build order, each with its dependencies and its merge
group. A dependency MUST name only an earlier change. For each group of more than one
change, `## Changes` SHALL hold a paragraph that starts with `Group N:` and holds
`Flow test:` with the name of the test, or `No flow test:` with the reason. The planner
SHALL write the flow scenario of a group into the delta of its last change.

#### Scenario: Planner states the flow test of a group

- **WHEN** a group holds more than one change
- **THEN** its paragraph in `## Changes` names a flow test or gives the reason for none

#### Scenario: Planner puts the flow scenario in the last change

- **WHEN** a group holds a flow test
- **THEN** the flow scenario is in the delta of the last change of the group

### Requirement: The planner writes each delta against the specs after the earlier changes

The planner SHALL write the delta specs of each change against the specs as they are after
the earlier changes of the plan.

#### Scenario: Planner writes deltas against the specs after earlier changes

- **WHEN** a later change amends a requirement that an earlier change of the plan adds
- **THEN** the later delta holds the full text of the requirement as the earlier change
  leaves it

### Requirement: The plan holds one build subsection for each change

`## Build` SHALL hold one subsection `### N. \`<change>\`` for each change, in table order,
with a `Specs:` line, a `Manual checks:` line and one build entry for each task. A build
entry is a list item that starts with `- <task ID> ` and holds `Files:`, `Requirement:` and
`Behavior change:`. A test task is a build entry that also holds `Scenarios:`. The task ID
MUST be the ID of the task in `tasks.md`. In each task group, the test task MUST come
first.

#### Scenario: Build entry has the required fields

- **WHEN** the planner writes a build entry
- **THEN** the entry starts with its task ID
- **AND** the entry holds `Files:`, `Requirement:` and `Behavior change:`

#### Scenario: Test task comes first in its group

- **WHEN** a task group in `tasks.md` has a test task
- **THEN** the test task comes before the other tasks of the group

### Requirement: The Specs line and the scenario fields follow a fixed form

The `Specs:` line SHALL name a capability in backticks, then items of the form
`<OP> "<Requirement>"` separated by `;` or `,`. OP MUST be `ADDED`, `MODIFIED`, `REMOVED`
or `RENAMED`. A capability applies to the items after it until the next capability in
backticks. The line SHALL name each requirement of the change's deltas.

#### Scenario: Specs line lists each requirement of the deltas

- **WHEN** the planner writes the `Specs:` line of a change
- **THEN** each requirement in the change's deltas appears in the line with its operation

### Requirement: Each scenario has a planned proof

The `Scenarios:` field and the `Manual checks:` line SHALL name scenarios in double quotes,
separated by commas. `Manual checks: none.` names none. Each scenario of an ADDED or
MODIFIED requirement MUST be named by exact text in one `Scenarios:` field or on the
`Manual checks:` line of its change.

#### Scenario: Every scenario has a planned proof

- **WHEN** the planner writes the build entries of a change
- **THEN** each scenario of an ADDED or MODIFIED requirement is in a `Scenarios:` field
  or on the `Manual checks:` line

### Requirement: The tasks file has checkbox lines that say how to verify

`tasks.md` SHALL hold task groups as `## N. <name>` headings. Each task SHALL be one
checkbox line, `- [ ] N.M <text>` or `- [x] N.M <text>`. The text of each line MUST hold
the word "verify" in any case. The planner SHALL take the build, test and flow-test
commands from the project's test guide, and SHALL ask the owner when the guide lacks a
section.

#### Scenario: Planner takes commands from the test guide

- **WHEN** the planner writes the verify step of a task
- **THEN** the step uses a command from the test guide named in `AGENTS.md`

#### Scenario: Planner asks when the test guide lacks a section

- **WHEN** the test guide lacks a section that the plan needs
- **THEN** the planner asks the owner

### Requirement: The planner checks its tools and its version at start

At start, the planner SHALL run `gh skill update --dry-run` and tell the owner when a
newer release exists. The planner SHALL check the tools that its `compatibility:`
frontmatter names: the OpenSpec CLI version, `rg`, `gh` and Python 3. The planner MUST
stop when a tool is missing, and MUST tell the owner the install step. The planner MUST
NOT stop for a different OpenSpec version, and MUST tell the owner.

#### Scenario: Planner stops on a missing tool

- **WHEN** a tool that the compatibility list names is missing at start
- **THEN** the planner stops and gives the install step from the README

#### Scenario: Planner reports a different OpenSpec version

- **WHEN** the OpenSpec CLI version differs from the tested version
- **THEN** the planner tells the owner and goes on

#### Scenario: Planner reports a newer release

- **WHEN** `gh skill update --dry-run` reports a newer release
- **THEN** the planner tells the owner and goes on

### Requirement: The planner runs plan_check before approval and hands off the whole plan

The planner SHALL run `plan_check.py` on the plan before it asks the owner for approval.
The planner SHALL hand off one builder card for the whole plan. In a baseline session,
the planner SHALL map the area with gophers and SHALL ask the owner to confirm each
behavior as intended. A baseline change MUST hold only ADDED requirements. The builder
SHALL run the reviewer's spec audit after the test stage of the baseline change, and the
report SHALL go into the plan.

#### Scenario: Planner checks the plan before approval

- **WHEN** the planner finishes the plan and the change folders
- **THEN** the planner runs `plan_check.py` and fixes each failure before it asks for
  approval

#### Scenario: Baseline change holds only added requirements

- **WHEN** the owner runs `/planner baseline <area>`
- **THEN** each change of the plan holds only ADDED requirements
- **AND** a behavior that the owner does not intend becomes a separate fix change

#### Scenario: Baseline plan names who runs the spec audit

- **WHEN** the owner runs `/planner baseline <area>`
- **THEN** the plan says that the builder runs the reviewer's spec audit after the test
  stage of the baseline change
- **AND** the report goes into the plan

### Requirement: The planner reads only what the next step needs after a compaction

After a compaction, the planner SHALL list the headings of the plan with
`rg -n '^#{2,3} ' <plan>` and SHALL read only the sections that the next step needs. It
MUST NOT read the whole plan.

#### Scenario: Planner reads the heading map after a compaction

- **WHEN** the planner session compacts
- **THEN** the planner lists the headings of the plan and reads only the sections that the
  next step needs

### Requirement: plan_check accepts a plan that meets the format

`plan_check.py <plan path>` SHALL exit 0 and print no failure for a plan that meets every
check. It SHALL look for each change folder in the git work tree that holds the plan file,
then in the main checkout, the first entry of `git worktree list`. An open change is a
folder `openspec/changes/<name>/`. An archived change is
`openspec/changes/archive/<date>-<name>/`. The checks on `tasks.md`, deltas, `Specs:`,
`Scenarios:`, `Manual checks:` and `validate` SHALL apply to open changes only.

#### Scenario: Plan check passes a good plan

- **WHEN** `plan_check.py` runs on a plan that meets every check
- **THEN** the exit code is 0

#### Scenario: Plan check counts an archived change as present

- **WHEN** a change in the table has only an archived folder
- **THEN** `plan_check.py` reports no missing-folder failure for it
- **AND** it runs no `tasks.md`, delta or `validate` check on it

#### Scenario: Plan check finds a change folder in the main checkout

- **WHEN** a change folder exists in the main checkout and not in the plan's checkout
- **THEN** `plan_check.py` finds the folder and reports no missing-folder failure

#### Scenario: Plan check validates in the checkout that holds the change

- **WHEN** a change folder is in the main checkout only
- **THEN** `plan_check.py` runs `openspec validate <name> --strict` in the main checkout

### Requirement: plan_check fails a plan with a bad status block or table

`plan_check.py` SHALL print each failure on its own line, naming the item, and SHALL exit
1 on any failure. It SHALL fail a plan whose status block is not right under the title,
and a change in the table with no open folder and no archived folder. It SHALL fail a
dependency on a change that is not earlier in the plan, and a change with no group.

#### Scenario: Plan check fails a misplaced status block

- **WHEN** the status line, the table or the next-step line is not right under the title
- **THEN** `plan_check.py` exits 1 and the output names the status block

#### Scenario: Plan check fails a change with no folder

- **WHEN** a change in the table has no open folder and no archived folder
- **THEN** `plan_check.py` exits 1 and the output names the change

#### Scenario: Plan check fails a dependency on a later change

- **WHEN** a change depends on a change that is not earlier in the plan
- **THEN** `plan_check.py` exits 1 and the output names the change

#### Scenario: Plan check fails a change with no group

- **WHEN** a change in the table has no group number
- **THEN** `plan_check.py` exits 1 and the output names the change

#### Scenario: Plan check fails a group with no flow test and no reason

- **WHEN** a group of more than one change has neither `Flow test:` nor `No flow test:`
  in `## Changes`
- **THEN** `plan_check.py` exits 1 and the output names the group

### Requirement: plan_check fails a malformed changes table

`plan_check.py` SHALL fail a changes table whose columns are not `#`, `Change`,
`Depends on`, `Group` and `Status`, in that order. It SHALL fail a row whose change name
is not in backticks, and a `Depends on` cell that is not `none` or a list of change
numbers.

#### Scenario: Plan check fails a table with the wrong columns

- **WHEN** the changes table lacks the `Group` column
- **THEN** `plan_check.py` exits 1 and the output names the expected columns

#### Scenario: Plan check fails a change name with no backticks

- **WHEN** a row of the changes table gives its change name without backticks
- **THEN** `plan_check.py` exits 1 and the output names the row

#### Scenario: Plan check fails a malformed Depends on cell

- **WHEN** the `Depends on` cell of a change holds a word that is not `none` and not a
  change number
- **THEN** `plan_check.py` exits 1 and the output names the change

### Requirement: plan_check fails a bad build entry or a bad task line

`plan_check.py` SHALL fail a task ID in the `tasks.md` of an open change that has no build
entry in the plan, and a build entry that names no task of its change. It SHALL fail a
build entry with no `Files:`, no `Requirement:` or no `Behavior change:`. It SHALL fail a
checkbox line in `tasks.md` that does not say how to verify its task. It SHALL fail a task
group whose test task does not come before the other tasks of the group.

#### Scenario: Plan check fails a task with no build entry

- **WHEN** a task ID in `tasks.md` has no build entry in the plan
- **THEN** `plan_check.py` exits 1 and the output names the task ID

#### Scenario: Plan check fails a build entry with no task

- **WHEN** a build entry names a task ID that `tasks.md` does not hold
- **THEN** `plan_check.py` exits 1 and the output names the task ID

#### Scenario: Plan check fails a build entry with a missing field

- **WHEN** a build entry lacks `Files:`, `Requirement:` or `Behavior change:`
- **THEN** `plan_check.py` exits 1 and the output names the task ID and the field

#### Scenario: Plan check fails a task line with no verify step

- **WHEN** a checkbox line in `tasks.md` does not hold the word "verify"
- **THEN** `plan_check.py` exits 1 and the output names the task ID

#### Scenario: Plan check fails a test task that comes late

- **WHEN** the test task of a task group comes after another task of the group
- **THEN** `plan_check.py` exits 1 and the output names the group

### Requirement: plan_check fails a missing build subsection, tasks file or task ID

`plan_check.py` SHALL fail a change of the table that has no `### N. \`<name>\``
subsection in `## Build`, an open change that has no `tasks.md`, and a checkbox line in
`tasks.md` that has no task ID.

#### Scenario: Plan check fails a change with no build subsection

- **WHEN** an open change has no subsection in `## Build`
- **THEN** `plan_check.py` exits 1 and the output names the change

#### Scenario: Plan check fails an open change with no tasks file

- **WHEN** an open change folder has no `tasks.md`
- **THEN** `plan_check.py` exits 1 and the output names the change

#### Scenario: Plan check fails a task line with no task ID

- **WHEN** a checkbox line in `tasks.md` has no task ID such as `1.2`
- **THEN** `plan_check.py` exits 1 and the output names the line number

### Requirement: plan_check fails a scenario or a spec line that does not match the deltas

`plan_check.py` SHALL fail a scenario under an ADDED or MODIFIED requirement of an open
change that no `Scenarios:` field and no `Manual checks:` line of that change names. It
SHALL fail a name in those fields that no delta holds. It SHALL fail a requirement in the
deltas that the `Specs:` line does not name, and a name in that line that no delta holds.

#### Scenario: Plan check fails a scenario that no field names

- **WHEN** a scenario of an ADDED or MODIFIED requirement is in no `Scenarios:` field and
  not on the `Manual checks:` line
- **THEN** `plan_check.py` exits 1 and the output names the scenario

#### Scenario: Plan check fails a field name that no delta holds

- **WHEN** a `Scenarios:` field or the `Manual checks:` line names a scenario that no
  delta holds
- **THEN** `plan_check.py` exits 1 and the output names the scenario

#### Scenario: Plan check fails a requirement missing from the Specs line

- **WHEN** a delta holds a requirement that the `Specs:` line does not name
- **THEN** `plan_check.py` exits 1 and the output names the requirement

#### Scenario: Plan check fails a Specs name that no delta holds

- **WHEN** the `Specs:` line names a requirement that no delta holds
- **THEN** `plan_check.py` exits 1 and the output names the requirement

### Requirement: plan_check fails a scenario name that repeats in the repository

A scenario name SHALL be unique in the repository, across all capabilities, because a tag
names a scenario by its name. `plan_check.py` SHALL fail a scenario name of an open
change that repeats in the deltas of that change, in the deltas of another open change of
the plan, or in `openspec/specs/` of the checkout that holds the change. A scenario of a
requirement that the change modifies or removes does not count as a repeat.

#### Scenario: Plan check fails a duplicate scenario name

- **WHEN** two scenarios in the deltas of one change have the same name
- **THEN** `plan_check.py` exits 1 and the output names the scenario

#### Scenario: Plan check fails a scenario name that a main spec holds

- **WHEN** an ADDED requirement of an open change holds a scenario whose name a scenario
  of another capability in `openspec/specs/` holds
- **THEN** `plan_check.py` exits 1 and the output names the scenario

#### Scenario: Plan check fails a scenario name that two open changes hold

- **WHEN** two open changes of the plan each add a scenario with the same name
- **THEN** `plan_check.py` exits 1 and the output names the scenario

#### Scenario: Plan check accepts the scenario names of a modified requirement

- **WHEN** a MODIFIED requirement keeps a scenario name that `openspec/specs/` holds
  under that requirement
- **THEN** `plan_check.py` reports no repeat for that scenario

### Requirement: plan_check checks evidence, skip_specs and validation

`plan_check.py` SHALL fail a `Checked:` block, in the plan or in a `design.md`, that names
no command and no `file:line`. The accepted commands SHALL be `grep`, `git`, `pio`,
`python`, `python3`, `rg`, `openspec`, `cmp`, `ls`, `gh` and `pytest`. It SHALL fail a
change whose `.openspec.yaml` sets `skip_specs`. It SHALL fail an open change for which
`openspec validate <name> --strict` fails.

#### Scenario: Plan check fails a Checked block with no evidence

- **WHEN** a `Checked:` block names no command and no `file:line`
- **THEN** `plan_check.py` exits 1 and the output names the block

#### Scenario: Plan check accepts the commands of the extended list

- **WHEN** a `Checked:` block names only `rg`, `openspec`, `cmp`, `ls`, `gh`, `pytest` or
  `python3` as its command
- **THEN** `plan_check.py` reports no failure for the block

#### Scenario: Plan check fails skip_specs

- **WHEN** the `.openspec.yaml` of a change sets `skip_specs`
- **THEN** `plan_check.py` exits 1 and the output names the change

#### Scenario: Plan check fails a change that does not validate

- **WHEN** `openspec validate <name> --strict` fails on an open change
- **THEN** `plan_check.py` exits 1 and the output names the change

### Requirement: plan_check notes a requirement that two changes both amend

`plan_check.py` SHALL print a line that starts with `note:` for two changes of the plan
whose deltas name the same requirement. A note SHALL NOT change the exit code.

#### Scenario: Plan check notes a shared requirement

- **WHEN** the deltas of two changes of the plan name the same requirement and no other
  check fails
- **THEN** `plan_check.py` prints a line that starts with `note:` and names the requirement
- **AND** the exit code is 0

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
