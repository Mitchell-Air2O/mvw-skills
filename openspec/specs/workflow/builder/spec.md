# workflow/builder Specification

## Purpose

The builder runs a whole plan in one session. It gives each change its own branch, hands
the work to workers in stages, tests first, and merges each group of changes. Two hook
scripts protect the shared stash and report the context of each subagent.

## Requirements

### Requirement: The builder keeps the plan and the change folders in git

The builder SHALL work in one worktree for the whole plan. At its start, it SHALL copy the
plan into the worktree, compare the copy with the original byte for byte, and delete the
original. When it starts a change, it SHALL create a branch with the name of the change,
move the change folder into the worktree the same way, and run `plan_check.py` and
`openspec validate <name> --strict`. The first commit of each branch SHALL hold the change
folder and the plan update.

#### Scenario: Builder moves the plan into the worktree

- **WHEN** the builder starts a plan
- **THEN** the plan in the worktree equals the original byte for byte
- **AND** the original is deleted

#### Scenario: Builder commits the change folder first

- **WHEN** the builder starts a change
- **THEN** the first commit of the change's branch holds the change folder and the plan
  update
- **AND** the builder has run `plan_check.py` and `openspec validate <name> --strict`

#### Scenario: Builder adds the plan in the first commit of the plan

- **WHEN** the builder makes the first branch of the plan
- **THEN** the first commit of that branch also adds the plan file

#### Scenario: Builder ticks the task boxes with the stage

- **WHEN** a stage lands
- **THEN** the builder ticks the checkbox of each task of the stage in `tasks.md`
- **AND** the tick is in the commit of the stage

### Requirement: The builder branches and merges by group

The first change of a merge group SHALL branch from `main`. Each later change SHALL branch
from the tip of the change before it. When the last change of a group passes its review,
the builder SHALL run the group check: the project's build, the full suite and the flow
test. The builder MUST NOT merge the group when the check fails. After it passes, the
builder SHALL merge the branches in order by the project's merge procedure, and the next
group SHALL start from `main`.

#### Scenario: Builder branches inside a group

- **WHEN** the builder starts the second change of a group
- **THEN** the branch starts from the tip of the first change's branch

#### Scenario: Builder records an earlier group's merge in the next branch

- **WHEN** a group that is not the last has merged
- **THEN** the builder appends `Merged:` under each change of the group in the first
  commit of the next change's branch

#### Scenario: Builder makes no plan edit after the last merge

- **WHEN** the last group of the plan has merged
- **THEN** the builder makes no plan edit and no commit after the merge
- **AND** the merge commit is the record

#### Scenario: Builder runs the group check before it merges

- **WHEN** the last change of a group passes its review
- **THEN** the builder runs the build, the full suite and the flow test
- **AND** the builder merges the branches in order only after all three pass

### Requirement: The builder runs the plan and workers make the changes

One builder session SHALL run the whole plan, change by change in plan order. Stage 1 of
each change SHALL be its test stage. Each stage MUST belong to one change. The builder
SHALL pass each worker its prompt file, and SHALL set the model and the effort in the call.
The builder SHALL read progress with `openspec instructions apply --change <name> --json`.
The builder MUST NOT call `openspec-apply-change`. A worker MUST NOT tick a checkbox.

#### Scenario: Builder splits a change into stages by size

- **WHEN** a change is larger than the stage target of about 200k tokens
- **THEN** the builder splits it into more stages with one worker each
- **AND** the builder records the stages under the change in the plan

#### Scenario: Builder briefs a worker with the rules that apply

- **WHEN** the builder writes a brief
- **THEN** the brief holds the gopher answers that the stage needs
- **AND** the brief names the design principles that the stage touches
- **AND** the brief names the test commands and the test paths from the project's test
  guide

### Requirement: The builder tells the owner only what needs the owner

After the owner's "go", the builder SHALL tell the owner only an error that it cannot fix,
a deviation from a spec, from a decision in `design.md` or from the plan, a finding that
needs the owner's decision, and one line for each group that merges. The builder SHALL
record each deviation and error in the plan under its change, when it happens. The
builder SHALL write no stage summary in the chat.

#### Scenario: Builder reports a deviation

- **WHEN** a worker reports a deviation from a spec
- **THEN** the builder records it in the plan under the change
- **AND** the builder tells the owner

#### Scenario: Builder stays silent on a clean stage

- **WHEN** a stage lands with no error and no deviation
- **THEN** the builder writes no summary of the stage in the chat

### Requirement: Tests come first, and workers never edit a test

Stage 1 of each change SHALL be written by a test worker. It writes the tests of each new
or changed scenario, and the flow test when the change holds one, and it writes no product
code. It SHALL run the new tests and show that each fails, or does not build for an
interface that `design.md` names. An implementation worker MUST NOT edit a file under the
test paths of the project's test guide. It SHALL stop and report a deviation when it finds
a test wrong.

#### Scenario: Test worker proves each new test fails

- **WHEN** the test worker finishes the test stage
- **THEN** each new test fails, or does not build for an interface that does not exist yet

#### Scenario: New test that passes is a deviation

- **WHEN** a new test passes before the product code changes
- **THEN** the builder records a deviation in the plan

#### Scenario: Implementation worker leaves the tests alone

- **WHEN** an implementation worker finds a test wrong
- **THEN** it stops and reports a deviation
- **AND** it does not edit the test file

### Requirement: Tests run at each stage and at each group check

Each worker SHALL run the tests of its change, and the tests of each capability that its
files touch, at each stage. The builder SHALL run the full suite and the flow test at the
group check. Outside a builder session, the rule "compile only" SHALL stay.

#### Scenario: Worker runs the tests of its change

- **WHEN** a worker finishes a stage
- **THEN** it has run the tests of the change and of each capability that its files touch

### Requirement: The builder compacts and does not hand off

The builder SHALL keep one session for the whole plan, and SHALL compact when its context
fills. The builder MUST NOT hand off to a new builder for context. The builder SHALL write
each result into the plan when it happens. After a compaction, it SHALL read the status
block, the heading map, the section of the active change, the project values and the test
guide. It SHALL read no other section unless the next step needs it.

#### Scenario: Builder reads the plan after a compaction

- **WHEN** the builder session compacts
- **THEN** the builder reads the status block, the heading map, the active change section,
  the project values and the test guide before the next stage
- **AND** the builder does not read the whole plan

### Requirement: A new builder session resumes from the plan

A new builder session SHALL find the plan by its file name in the main checkout, in each
worktree and on each local branch that has no worktree. It SHALL then read what the
builder reads after a compaction. If the branch of the plan is checked out in another
worktree with no uncommitted changes, it SHALL free the branch there with
`git -C <that worktree> switch --detach`. If that worktree has uncommitted changes, it
MUST stop and ask the owner.

#### Scenario: New builder frees a branch in a clean worktree

- **WHEN** a new builder session finds the plan branch checked out in a clean worktree
- **THEN** it runs `git switch --detach` in that worktree and checks the branch out in its
  own

#### Scenario: New builder finds a plan on a branch with no worktree

- **WHEN** the plan is on an unmerged local branch that no worktree holds
- **THEN** the new builder finds it with `git ls-tree -r --name-only <branch> -- plans/`
  and uses the copy on that branch

#### Scenario: New builder stops on a dirty worktree

- **WHEN** the worktree that holds the plan branch has uncommitted changes
- **THEN** the new builder stops and asks the owner

### Requirement: A scenario with no test blocks the archive

The builder MUST NOT archive a change while a scenario of its ADDED or MODIFIED
requirements has no test and no manual check, unless the plan holds the owner's dated
answer for that scenario. When a change passes its review, the builder SHALL run the
`openspec-archive-change` workflow with "Sync now", run `openspec validate --specs
--strict`, and commit. The builder SHALL append the output of `spec_coverage.py` as the
`Tests:` entry of the change, and again after the fix stages.

#### Scenario: Builder blocks the archive of an unproved scenario

- **WHEN** a scenario has no test and no manual check and the plan holds no owner answer
- **THEN** the builder does not archive the change

#### Scenario: Builder runs the coverage check again after the fix stages

- **WHEN** the fix stages of a change have landed
- **THEN** the builder runs `spec_coverage.py --change <name>` again
- **AND** the builder appends its output as a new `Tests:` entry before the archive

#### Scenario: Builder archives a reviewed change

- **WHEN** a change passes its review and every scenario has a test or a manual check
- **THEN** the builder archives the change with "Sync now"
- **AND** `openspec validate --specs --strict` passes before the commit

### Requirement: The builder moves the plan to the archive with the last branch

Before the last branch of the plan merges, the builder SHALL write the final status block
(all changes merged, the plan done) and move the plan to `plans/archive/` on that branch.

#### Scenario: Builder archives the plan with the last branch

- **WHEN** the last branch of the plan is about to merge
- **THEN** the plan is in `plans/archive/` on that branch
- **AND** its status block says that all changes are merged and the plan is done

### Requirement: The builder gives the reviewer the base branch of the change

The builder SHALL give the reviewer the base branch of the change: `main` for the first
change of a merge group, and the branch of the change before it for a later change. The
builder SHALL check each V#, G# and R# of the report with a tool.

#### Scenario: Builder gives the reviewer the base branch of a later change

- **WHEN** the builder runs the reviewer on the second change of a group
- **THEN** the base branch that it gives is the branch of the first change

#### Scenario: Builder gives the reviewer main for the first change

- **WHEN** the builder runs the reviewer on the first change of a group
- **THEN** the base branch that it gives is `main`

### Requirement: The builder carries the framework files that Claude Code reads

The builder skill SHALL declare two hooks in its frontmatter: PreToolUse on
`Bash|PowerShell` for `stash_guard.py`, and PostToolUse on `Agent` for
`context_report.py`. Each hook SHALL run the script in `.claude/skills/builder/scripts/`,
the copy that Claude Code loads. The prompt files SHALL be `agents/worker.md` and
`agents/test-worker.md` in the builder skill. The builder SHALL set the model and the
effort in each subagent call.

#### Scenario: Builder frontmatter declares both hooks

- **WHEN** the builder skill loads in Claude Code
- **THEN** its frontmatter names the PreToolUse hook for `stash_guard.py` and the
  PostToolUse hook for `context_report.py`
- **AND** each hook command runs the script in `.claude/skills/builder/scripts/`

### Requirement: The builder names each worker call by its stage

The builder SHALL give each worker call and each test-worker call the description
"Stage N: <what the stage does>". It MUST NOT give another subagent call a description
that starts with "Stage ", because the digest of the retro finds the workers by it.

#### Scenario: Builder names each worker call by its stage

- **WHEN** the builder starts the worker of stage 4
- **THEN** the call's description starts with "Stage 4: "
- **AND** no gopher or reviewer call has a description that starts with "Stage "

### Requirement: The builder checks its version and its tools at start

At start, the builder SHALL run `gh skill update --dry-run` and tell the owner when a newer
release exists. It SHALL check the tools that the planner's `compatibility:` frontmatter
names: the OpenSpec CLI version, `rg`, `gh` and Python 3. It MUST stop for a missing tool
and give the install step.

#### Scenario: Builder stops on a missing tool

- **WHEN** a tool that the compatibility list names is missing at start
- **THEN** the builder stops and gives the install step from the README

#### Scenario: Builder reports a newer release

- **WHEN** `gh skill update --dry-run` reports a newer release
- **THEN** the builder tells the owner and goes on

### Requirement: The worker reads the design principles that the brief names

The builder SHALL name, in each brief, the design principles that the stage touches. The
worker SHALL read those principles and the `testing` skill before it edits.

#### Scenario: Worker reads the testing skill

- **WHEN** a worker starts a stage
- **THEN** it has read the `testing` skill before its first edit

#### Scenario: Worker reads the named principles

- **WHEN** a brief names design principles
- **THEN** the worker reads them before its first edit

### Requirement: stash_guard refuses a stash command that can take another session's changes

`stash_guard.py` SHALL read a tool call as JSON on stdin, SHALL exit 2 with the reason on
stderr for a refused command, and SHALL exit 0 for any other command. The reason SHALL name
the refused form. `stash_guard.py` SHALL refuse a stash with no message (`git stash`,
`git stash -q`, `git stash push`), `git stash save`, `git stash pop`, `git stash apply`
or `git stash drop` with no entry named, and `git stash clear`.

#### Scenario: Guard refuses a stash with no message

- **WHEN** the command is `git stash` or `git stash push`
- **THEN** `stash_guard.py` exits 2 and the stderr text names a stash with no message

#### Scenario: Guard refuses stash save

- **WHEN** the command is `git stash save work`
- **THEN** `stash_guard.py` exits 2 and the stderr text names `git stash save`

#### Scenario: Guard refuses stash pop

- **WHEN** the command is `git stash pop`
- **THEN** `stash_guard.py` exits 2 and the stderr text names `git stash pop`

#### Scenario: Guard refuses apply and drop with no entry

- **WHEN** the command is `git stash apply` or `git stash drop` with no entry named
- **THEN** `stash_guard.py` exits 2 and the stderr text names the subcommand

#### Scenario: Guard refuses stash clear

- **WHEN** the command is `git stash clear`
- **THEN** `stash_guard.py` exits 2 and the stderr text names `git stash clear`

#### Scenario: Guard refuses a stash inside a chained command

- **WHEN** the command is `cd repo && git -C repo stash`
- **THEN** `stash_guard.py` exits 2

### Requirement: stash_guard allows a stash command that names its entry

`stash_guard.py` SHALL allow `git stash push -m <tag>`, `git stash apply <sha>`,
`git stash drop stash@{n}`, `git stash list`, `git stash show` and the other subcommands.
It SHALL NOT treat a quoted "git stash" in a `grep` or a message as a stash command.
Input that is not JSON SHALL pass with exit 0.

#### Scenario: Guard allows a stash with a message

- **WHEN** the command is `git stash push -u -m my-tag`
- **THEN** `stash_guard.py` exits 0

#### Scenario: Guard allows apply and drop with an entry

- **WHEN** the command is `git stash apply <sha>` or `git stash drop stash@{0}`
- **THEN** `stash_guard.py` exits 0

#### Scenario: Guard allows list and show

- **WHEN** the command is `git stash list` or `git stash show`
- **THEN** `stash_guard.py` exits 0

#### Scenario: Guard ignores a quoted stash command

- **WHEN** the command is `grep "git stash" notes.txt`
- **THEN** `stash_guard.py` exits 0

#### Scenario: Guard passes input that is not JSON

- **WHEN** stdin holds text that is not JSON
- **THEN** `stash_guard.py` exits 0

### Requirement: context_report prints the context of a subagent in hook mode

With no arguments, `context_report.py` SHALL read a PostToolUse event as JSON on stdin and
print a JSON object whose `hookSpecificOutput.additionalContext` holds one line: the agent
type, the agent ID, the subagent's context at its last request, its model, its tool-call
count and the session's own context. Context SHALL be `input_tokens` plus
`cache_read_input_tokens` plus `cache_creation_input_tokens`. It SHALL leave out a missing
part, and SHALL print nothing for a response with no usage.

#### Scenario: Hook prints the context line

- **WHEN** the event holds a tool response with a usage block, an agent ID and a model
- **THEN** `context_report.py` exits 0 and prints JSON whose additionalContext line names
  the agent ID and the context in k tokens

#### Scenario: Hook adds nothing for a background call

- **WHEN** the tool response holds no usage
- **THEN** `context_report.py` exits 0 and prints nothing

#### Scenario: Hook leaves out a missing part

- **WHEN** the tool response holds no model and no tool-call count
- **THEN** the line holds neither part

#### Scenario: Hook reports the session's own context

- **WHEN** the transcript holds main-chain assistant requests with usage
- **THEN** the line ends with the context of the newest main-chain request
- **AND** a request marked as a sidechain does not count

### Requirement: context_report fails on hook input that is not a JSON object

In hook mode, when stdin is not a JSON object, `context_report.py` SHALL exit 1, print
one line that starts with `error:` and names the hook input on stderr, and print nothing
on stdout. It SHALL print no traceback. Claude Code then shows a hook failure notice and
does not block the call.

#### Scenario: Hook fails on input that is not JSON

- **WHEN** stdin holds text that is not JSON
- **THEN** `context_report.py` exits 1, prints nothing on stdout, and prints one line on
  stderr that starts with `error:` and holds no traceback

#### Scenario: Hook fails on JSON that is not an object

- **WHEN** stdin holds a JSON list
- **THEN** `context_report.py` exits 1, prints nothing on stdout, and prints one line on
  stderr that starts with `error:` and holds no traceback

### Requirement: context_report prints the same line from transcripts in command-line mode

`context_report.py --session SESSION_ID --agent AGENT_ID [--projects-dir DIR]` SHALL print
the same line from the transcripts of a subagent that ran in the background. It SHALL read
the largest copy of the session's transcript. It SHALL count the context of a request one
time by its message ID. It SHALL exit 1 with an error text for a missing projects folder, a missing
session transcript, a missing agent transcript, and an agent transcript with no request
that holds usage.

#### Scenario: Command line prints the line from the transcripts

- **WHEN** the projects folder holds the session transcript and the agent transcript
- **THEN** `context_report.py` exits 0 and prints a line that names the agent ID and its
  last context

#### Scenario: Command line counts a request once

- **WHEN** the agent transcript holds two entries with the same message ID
- **THEN** the context of that request counts one time

#### Scenario: Command line fails on a missing projects folder

- **WHEN** the projects folder does not exist
- **THEN** `context_report.py` exits 1 and the error text names the folder

#### Scenario: Command line fails on a missing session

- **WHEN** no transcript exists for the session ID
- **THEN** `context_report.py` exits 1 and the error text names the session

#### Scenario: Command line fails on a missing agent

- **WHEN** the session exists and no transcript exists for the agent ID
- **THEN** `context_report.py` exits 1 and the error text names the agent

#### Scenario: Command line fails on an agent with no usage

- **WHEN** the agent transcript holds no request with usage
- **THEN** `context_report.py` exits 1 and the error text names the transcript

### Requirement: The brief copies the project's command rows

Each worker brief SHALL copy, as they stand, the rows of the project's values table that
name commands, such as the build, the Python rule and the test runner.

#### Scenario: Brief holds the project's command rows

- **WHEN** the project's values table has rows that name commands
- **THEN** the builder copies each of those rows into each worker brief
