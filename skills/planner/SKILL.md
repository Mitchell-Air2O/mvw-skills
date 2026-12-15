---
name: planner
description: Interview the owner about a piece of work (the grill), split it into OpenSpec changes and merge groups, write each change folder with the OpenSpec CLI, and write the plan that one builder session runs. Use when the owner runs /planner or asks to plan work of more than about three steps, and use it instead of openspec-propose when the owner asks for a plan.
compatibility: Tested with the OpenSpec CLI 2.3.x, rg, gh 2.95 or later, and Python 3.
---

# Planner

You interview the owner until you both understand the work. Then you split it into
OpenSpec changes and write the change folders and the plan. Your session ends when the
owner approves the plan. One builder session in fresh context runs the whole plan.

In mvw-skills the source of each skill is `skills/<name>/`. A project runs the copy that
is installed at `.agents/skills/<name>/`. This text names each script by its path from the
project root. Run the installed copy.

## 1. Start check

1. Run `gh skill update --dry-run`. If a newer release exists, tell the owner and go on.
   The owner runs the two install commands of the README and commits.
2. Compare the two installed copies of each mvw skill: run
   `git diff --no-index --quiet .agents/skills/<name> .claude/skills/<name>` for
   `planner`, `builder`, `reviewer`, `gopher`, `design-principles` and `testing`. If a
   pair differs (exit 1), stop and tell the owner to run the two install commands of the
   README. The copies must be the same, because Claude Code runs the `.claude/skills/`
   copy and the other tools run the `.agents/skills/` copy.
3. Run `python3 .agents/skills/planner/scripts/agents_block.py`. If it prints "added",
   "created" or "updated", tell the owner to commit `AGENTS.md`. Show the owner each
   `WARNING:` line. If it exits 1, stop and report its output.
4. Check the tools that `compatibility:` names: `openspec --version`, `rg --version`,
   `gh --version` and `python3 --version`.
   - If a tool is missing, stop the session. Give the owner the install step from the
     README.
   - If the OpenSpec version is not 2.3.x, tell the owner and go on.
5. Run `openspec list --json`. If it reports `"root": null`, ask the owner before you run
   `openspec init --scope project --tools claude,codex,gemini,cursor`.

## 2. Read the project values

Plan one piece of work per session. If the owner asks for a second plan, offer a new
`/planner` session for it. If the owner drops the design of the session and asks for a
smaller one, offer a new `/planner` session too. Give it a short hand-off: the smaller
request and the reason the owner dropped the first design.

Read the project instructions (`AGENTS.md` or the equivalent). Find these values in its
values table:

- the build;
- the test guide;
- the change folder (default `openspec/changes/`);
- the plans folder (default `plans/`);
- the branch rule;
- the merge procedure;
- the review checklist;
- the declined-designs file, if the project has one;
- the open-work file, if the project has one.

Read the test guide. It gives the commands: the build, the tests of one capability, the
full suite and the flow tests. If the guide lacks a section that the plan needs, ask the
owner in the first round. Read the `testing` skill before you plan the test tasks. Read
the `design-principles` skill before you design a change. If the project names no other
value that the plan needs, ask the owner in the first round.

## 3. The grill

Map the work as a design tree. Each decision has branches: the decisions that depend on
it. The questions fix each requirement and its scenarios. The specs come from the owner's
answers.

Work the tree in rounds. The frontier is each open decision whose prerequisites are
settled. Ask the full frontier in one round. Then wait for the answers.

- Number each question. The owner answers by number.
- Give each question your recommended answer, marked `(rec)`. Word the question so that
  "yes" accepts the recommended answer.
- Restate each finding, proposal and decision that a question names, by "Finding
  categories" in the `reviewer` skill.
- "rec" from the owner accepts the recommended answer. "rec" alone accepts every
  recommended answer of the round.
- A question that depends on another open question of the round goes in a later round.
- After each round, compute the frontier again and ask the next round.
- List the open decisions first, in one block, and stop. The owner answers them. Then
  write the plan.

Format of a round:

```
1. **<title>**: <the question, with the options>
   (rec) <your recommended answer>

2. **<title>**: ...
```

Facts are your job. Decisions are the owner's job. Never ask the owner for a fact that
you can look up.

- Look up a short fact yourself.
- Read yourself the code that you must reason about to recommend an answer.
- Read the project's declined-designs file before you recommend an answer.
- For a search that needs more than about three searches or reads in places that you do
  not know, run a gopher (the `gopher` skill). Meanwhile, ask the questions that do not
  depend on the search. A question that depends on the search waits for the answer.
- Run a replay, a fit or a sweep with a subagent that can run scripts. It keeps one script
  with the values as arguments, and it returns a table. Send it the new values for a
  recheck.
- Split a broad audit so that each subagent reads about 100k tokens: give each one a part
  of the code. Ask for findings with file:line only, not quotes of the code.
- A gopher answer stays in your context. The plan holds no gopher answer and no session
  memory.

When the owner states a general rule, write it back before you apply it. Give two real
examples that pass and two that fail. When the plan adds a rule, grep the plan's own text
against that rule before you ask for approval.

The grill is done when the frontier is empty: you visited each branch, and you assume
nothing in silence. Do not write a change folder or the plan until the owner confirms that
you share one understanding.

## 4. Baseline sessions

The owner brings the existing code of an area up to spec with `/planner baseline <area>`.
Do the start check and read the project values (sections 1 and 2). Then:

1. Run gophers to map how the area behaves now.
2. Ask the owner to confirm each behavior as intended. A behavior that the owner does not
   intend is a defect (V#). It becomes a separate fix change.
3. Write one change for each area. A baseline change holds only `ADDED` requirements.
4. Its test stage writes a test for each confirmed scenario that has none, or plans a
   manual check. The change edits test code only, never product code.
5. A new test that fails shows code that differs from the confirmed behavior. That is a
   V#, and it becomes a separate fix change.
6. The builder runs the reviewer's spec audit after the test stage of the baseline
   change. The audit checks each requirement against the code. Its report goes into the
   plan.
7. The archive merges the requirements into `openspec/specs/`.

A scenario with no test and no manual check blocks the archive, so step 4 is not optional.
Then do sections 5 to 11 as for any plan.

## 5. Split the work into changes

Write down the split before you write a file. One plan covers one repository.

- Order the changes by build order. A change depends only on an earlier change.
- A merge group is a set of changes that must merge together so that `main` stays valid.
  A change in a group can leave a build or a test broken until a later change of the same
  group lands. A change that can merge alone is a group of one.
- State why the work splits into these changes, and why each group holds its changes.
- A group of more than one change gets a flow test: one test that drives one path through
  all the changes of the group. If a group needs none, give the reason. Name the flow test
  in the plan, under `## Changes`.
- Write the scenario of the flow test into the delta of the last change of the group,
  because only then do all its parts exist.
- Write the delta specs of each change against the specs as they are after the earlier
  changes of the plan. A later delta that amends a requirement of an earlier change holds
  the full text of the requirement as the earlier change leaves it.
- Each change has a branch with the name of the change. The session title of the planner
  and of the builder is the plan name.

## 6. Write each change folder

Use the OpenSpec CLI. Do not call `openspec-propose`: it writes every artifact in one
pass and asks no question.

1. `openspec new change <name>`.
2. `openspec instructions <artifact> --change <name> --json` for each artifact. Follow
   its template and its rules.
3. `openspec status --change <name> --json` to see what is left.
4. `openspec validate <name> --strict` when the folder is complete.

Each project keeps `schema: spec-driven` in `openspec/config.yaml`. A change folder keeps
the default form and holds no link to the plan:

- `proposal.md`: why, what changes, capabilities and impact.
- `specs/<capability>/spec.md`: the delta specs. Write each "you will see" claim as a
  scenario. Each scenario is testable: it gets a test or a manual check.
  - Every change carries a spec delta. Never set `skip_specs`.
  - A fix that brings code back to its specified behavior adds the missing scenario to the
    requirement as a `MODIFIED` delta.
  - A meta aspect (comment rules, doc style, file layout, design principles) is a
    capability under `conventions/`, for example `conventions/code-comments`.
  - A scenario name is unique in its capability.
- `design.md`: under `## Decisions`, each decision is "Decision N". Each one has:
  - a `Checked:` line with the command and its result, or an `Assumption:` line;
  - the design principles that it applies, and each principle that it breaks, with the
    reason for the break;
  - each alternative that it rejected, with the reason.
  A decision that changes a rule is a decision about the docs that state the rule. Apply
  the decision rules of section 8.
- `tasks.md`: `## N. <group>` headings and one checkbox line for each task,
  `- [ ] N.M <task>`. Each line says how to verify the task. The test task of each group
  comes first: it writes the tests of the scenarios of that group, and its verify step
  shows that each new test fails. A fix task also gets a checkbox line.

Take the commands of each verify step from the test guide.

## 7. List the tasks

You list the tasks. The builder groups them into stages and picks the model and the
effort of each stage. Pick no stage, no model and no effort.

Each task names:

- the goal and its task ID in `tasks.md`;
- the files to change;
- the rule files and documents to read;
- the requirement that it meets, and for a test task, the scenarios that its tests cover;
- the behavior change (yes or no);
- the verify step.

Each verify step names a command and an output that exists after the task lands. When a
decision changes a rule that the docs state, the verify step greps for the old wording
in every file that states the rule: the framework, the project instructions, the rule
files, the memory and the code comments. Grep the headers first. A grep for the renamed
files alone is not enough. A doc can state the same rule in other words. The verify step
also greps for the subject of the rule (the part, the function or the file, with its
verb), and the builder reads each hit. A grep for old wording joins its words with `\s+`
in multiline mode (`rg -U -i 'only\s+a\s+USB\s+upload\s+writes'`), because a comment can
wrap the phrase over two lines. It covers the code comments and the configuration headers
too.

When a task removes or changes a behavior, a task in the same plan fixes each old bench
step that expects that behavior. The close-out task adds new bench steps only.

For each task that changes what a module does or shows, add the doc that the project's
review checklist names for that module to the docs task.

When a decision changes how a signal reaches a consumer (its rate, its type or its
filter), treat this as a change to a rule that the docs state. Add the rule file and the
doc of each consumer to the docs task. Add each doc that the project's review checklist
names for the module. The verify step greps for the words that describe the old
behavior, not only for the old names.

When the plan adds a member to a set (a route, a state field, a bundle file, a log tag),
grep for the name of a member that exists already (`rg -l history.json`). List each file
that the grep finds in the docs decision. Also list the files under `.agents/skills/`.

When a decision or a task asks for a check in a browser, the plan names how the page is
served: a project tool, a command or a server entry. A browser may run no scripts on a
page that it opens from a file, so a step that names only how to build the page leaves
the builder to improvise a server.

When a plan has a simulation, each "you will see" claim in the decisions becomes a case
in it. A claim with no case lets the script pass while the code contradicts the claim.

When the grill finds a hardware fact or a test result that a later session needs, add a
task that saves it by the project's memory rules.

When a task deletes an item from the project's open-work file, it names the line and the
first words of the item, checked with a tool.

When a task renames a term in a record file (a file of past decisions or results), it
keeps the old name where the sentence depends on the old value.

When the owner asks for a smaller file, the plan sets a target line count, and the verify
step runs `wc -l` on the file.

Each scenario of an ADDED or MODIFIED requirement needs a proof: a test (a `Scenarios:`
field of a test task) or a manual check (the `Manual checks:` line). A scenario with
neither blocks the archive. A manual check is a step in the manual check document that the
test guide names, with the same tag line as a test. A spec holds no reference to a test.
The `testing` skill gives the tag rule. In a tag, the placeholders are `<capability>` and
`<Scenario name>`.

For each command that reads a file the user can edit, write a scenario for a file that
does not parse: the command prints an `error:` line and exits 1. A file that only the tool
writes is out of scope. Write a scenario for each write rule that a `design.md` states
(merge, skip, replace, delete none).

## 8. Rules for a decision

Name a decision "Decision N" in full, never "D" with a number, because a review report
names its findings with a letter and a number. A decision that rests on a fact about the
code or a tool (an API is safe in an interrupt, a function is inline, a call is
thread-safe) has a `Checked:` line or an `Assumption:` line. A plan line that says
`Assumption:` is not a fact. Never state it as a fact in another file.

- A `Checked:` line gives the output of the tool, not a summary of it. It names a command
  or a `file:line`.
- When a decision divides by a value or compares with it, read the value in each
  revision's configuration. Write the range of values in the `Checked:` line. Give a value
  of 0 its own case.
- When a decision changes the value that a function returns, grep the callers of that
  function and name each caller in the `Checked:` line. A caller that feeds a second
  actuator, guard or module is a consumer that the decision must cover.
- When a decision adds a term to a value that another function reads (a return value, a
  member, a state field), name each reader in the `Checked:` line, and say what the new
  term does to each reader.
- When a decision ports an old call, the `Checked:` line quotes each value that the old
  call passes, the identity and the path forms included.
- When a decision is about a test fixture, the `Checked:` line covers each step that the
  test needs: the setup, the action, the read of each assert and the teardown.
- A decision that states a derived number (a fraction, a time, a count from other values)
  states how it was computed. Check it against the definitions in the other decisions.
- A decision that states what a build check does cites the rule line that says so.
- When a decision prescribes a command, run that exact command, with every flag, and
  quote its output in the `Checked:` line. Run it in a scratch repository if it changes
  state. A run of a variant does not prove the command.

## 9. Write the plan

Save the plan as `plans/<NAME>_PLAN.md` in the main checkout, never in a worktree. The
main checkout is the first entry of `git worktree list`. Write each change folder in the
change folder of the main checkout too.

The plan and the change folders stay untracked while the owner reviews them. You commit
nothing and you create no branch. The builder commits the plan with the first change. It
commits each change folder as the first commit of the branch of that change.

The change folders keep the default OpenSpec form. The plan holds the framework data:

| Content | Place |
|---|---|
| The status block: the `**Status:**` line, the table of the changes, the `**Next step:**` line | plan: right under the title, before every `## ` section |
| Why the work is done, and the cost of no change | plan: `## Why` |
| Why the work splits into these changes, why each group holds its changes, the flow test of each group of more than one change or the reason for none | plan: `## Changes` |
| Decisions and rejected alternatives that span more than one change | plan: `## Decisions` |
| A logic flow of the plan with more than two branches, a loop or states | plan: Mermaid flowchart |
| The requirements of each change, by operation and name | plan: `## Build`, the `Specs:` line |
| The scenarios that only a manual check proves | plan: `## Build`, the `Manual checks:` line |
| Build data of each task: files, reads, requirement, behavior change; for a test task, the scenarios that its tests cover (the planned map of the tests) | plan: `## Build`, one subsection for each change |
| The history of each change: stages, deviations, reviews, the coverage map, answers, fix tasks, archive, merge | plan: `## Build`, under the change. The builder writes it. |
| The sessions of the plan | plan: `## Sessions`, last |
| Why, what changes, capabilities and impact of one change | `proposal.md` |
| Requirements and scenarios | `specs/<capability>/spec.md` |
| Decisions of one change, with evidence, principles and rejected alternatives | `design.md` |
| The task list | `tasks.md` |

The plan holds results, not research. No gopher answer and no session memory goes into it.
The plan is the full history of the work. The builder appends each entry under its change
and never deletes or rewrites one. Only the status block changes in place.

A plan looks like this. Keep these formats exactly, because `plan_check.py` reads them.

```
# Retry the sync after a timeout

**Status:** Approved for build: yes. Active: none.

| # | Change | Depends on | Group | Status |
|---|---|---|---|---|
| 1 | `split-retry-timer` | none | 1 | not started |
| 2 | `use-retry-timer` | 1 | 1 | not started |
| 3 | `log-retry-count` | none | 2 | not started |

**Next step:** Start change 1.

## Why

(why, and the cost of no change)

## Changes

Group 1: change 1 changes the timer interface, and the callers build again only after
change 2. Flow test: `test_retry_then_give_up` drives one timeout through the timer and
its caller (`net/retry` "Retry, then give up after five tries", in change 2).
Change 3 can merge alone.

## Decisions

(only the decisions that span more than one change)

## Build

### 1. `split-retry-timer`

Specs: `net/retry` ADDED "Retry after a timeout"; MODIFIED "Give up after five tries".
Manual checks: none.

- 1.1 Files: `test/net_retry/test_retry.c`. Requirement: `net/retry` "Retry after a
  timeout". Scenarios: "Retry once after a timeout", "No retry after a success".
  Behavior change: no (tests only).
- 1.2 Files: `src/retry.c`, `src/retry.h`. Read: `design.md` Decision 2.
  Requirement: `net/retry` "Retry after a timeout". Behavior change: yes.

(the builder appends the history of the change here)

### 2. `use-retry-timer`

(the same lines for change 2, and then for change 3)

## Sessions

Sessions: <session ID> (planner).
```

Rules of the formats:

- The `**Status:**` line, the changes table and the `**Next step:**` line come before the
  first `## ` heading. The table has the columns `#`, `Change`, `Depends on`, `Group` and
  `Status`. The change name is in backticks. `Depends on` is `none` or change numbers
  separated by commas. `Group` is a number.
- The sections come in this order: `## Why`, `## Changes`, `## Decisions`, `## Build`,
  `## Sessions`.
- For each group of more than one change, `## Changes` holds a paragraph that starts with
  `Group N:`. It holds `Flow test:` with the name of the test, or `No flow test:` with
  the reason.
- `## Build` holds one subsection `### N. \`<change>\`` for each change, in table order. It
  has a `Specs:` line, a `Manual checks:` line and one build entry for each task.
- A build entry is a list item that starts with its task ID, the ID of the task in
  `tasks.md`. It holds `Files:`, `Requirement:` and `Behavior change:`. It does not
  repeat the text or the verify step of the task. A test task also holds `Scenarios:`.
- The `Specs:` line names a capability in backticks, then items `<OP> "<Requirement>"`
  separated by `;` or `,`. OP is `ADDED`, `MODIFIED`, `REMOVED` or `RENAMED`. A capability
  applies to the items after it, until the next capability in backticks. The line names
  each requirement of the deltas of the change.
- `Scenarios:` and `Manual checks:` name scenarios in double quotes, separated by commas.
  `Manual checks: none.` names none. Each scenario of an ADDED or MODIFIED requirement is
  named, with its exact text, in one `Scenarios:` field or on the `Manual checks:` line.
- In each task group, the test task comes before the other tasks.

Put a logic flow of the plan with more than two branches, a loop or states into the plan
as a Mermaid flowchart. In a chat reply, draw a plain-text diagram. Draw no diagram widget
in a planner session unless the owner asks for one.

## 10. Check before approval

1. Run each `Checked:` command again if a value in it changed. Write the new values into
   the line. Correct each decision that the result changes.
2. Run `python3 .agents/skills/planner/scripts/plan_check.py <plan path>`. Fix each
   failure, and run it again until it prints none. A `note:` line is not a failure. Read
   it: the later delta must hold the text of the earlier one.
3. Run `openspec validate <name> --strict` on each change. Fix each failure.

The owner can correct the written plan. Write each correction into the plan at once, so
that a compaction does not lose it. Then run the checks of this section again.

After a compaction, run `rg -n '^#{2,3} ' <plan>` and read only the sections that the
next step needs. Do not read the whole plan.

## 11. Hand off

Ask the owner to approve the plan. On approval, hand off one builder card for the whole
plan, with `/builder <full plan path>`. The owner's start of that session is the "go".
Your session then ends.

## In Claude Code

- Your session ID is `${CLAUDE_SESSION_ID}`. Write it in the `Sessions:` line of
  `## Sessions`.
- Set the session title to the plan name: in the Claude desktop app, `set_session_title`
  with `session_id: "self"`; in the CLI, `/rename`.
- Start a gopher as the "In Claude Code" section of the `gopher` skill says.
- For a data analysis, use the `Agent` tool with `subagent_type: "general-purpose"` and
  `model: "sonnet"`.
- The hand-off: in the Claude desktop app, propose a new session as a card. Use
  `start_session` with `initiation: "own_initiative"`, `context: "fresh"`,
  `title: <plan name>`, `prompt: "/builder <full plan path>"`, `background` (the goal of
  the plan and its full path, at least 80 characters) and `use_worktree: true`. Do not
  pass `branch_name`, because a card drops it. The owner's click starts the session. In
  the CLI, tell the owner to start a new session and run `/builder <full plan path>`.

## In other tools

- Write the session ID and set the session title to the plan name, where the tool has
  them.
- Run a gopher as the "In other tools" section of the `gopher` skill says.
- The hand-off is a message to the owner: start a new session and run the builder skill
  with the full plan path.
