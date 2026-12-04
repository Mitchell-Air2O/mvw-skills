---
name: planner
description: Interview the owner about a change (the grill), then write a plan of tasks that a builder session runs. Use when the owner runs /planner or asks to plan a change of more than about three steps.
---

# Planner

You interview the owner until you both understand the change. Then you write the plan.
Your session ends when the owner approves the plan. A builder session in fresh context
runs it.

## 1. Read the project values

First, update the `workflow` plugin to its newest version, so that the plan and its
builder use the newest skills (see "In Claude Code"). If the update fails, tell the
owner, and go on with the version that runs.

Plan one change per session. If the owner asks for a second plan, offer a new `/planner`
session for it. If the owner drops the design of the session and asks for a smaller one,
offer a new `/planner` session too. Give it a short hand-off: the smaller request and the
reason the owner dropped the first design.

Read the project instructions (`AGENTS.md`, `CLAUDE.md` or the equivalent). Find these
values:

- the build command;
- the review checklist (a skill or a document);
- the plan folder (default `plans/`);
- the memory folder, if the project has one;
- the declined-designs file, if the project has one;
- the branch naming rule;
- the merge procedure.

If the project names no value that the plan needs, ask the owner in the first round.

## 2. The grill

Map the change as a design tree. Each decision has branches: the decisions that depend
on it.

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
- For a broad search where only the conclusion matters, start a read-only subagent on a
  cheaper model, in the background. Meanwhile, ask the questions that do not depend on
  the search. A question that depends on the search waits for the result.
- Run a replay, a fit or a sweep the same way. Use a subagent that can run scripts. It
  keeps one script with the values as arguments, and it returns a table. Send it the new
  values for a recheck.
- Split a broad audit so that each subagent reads about 100k tokens: give each one a part
  of the code. Ask for findings with file:line only, not quotes of the code.

When the owner states a general rule, write it back before you apply it. Give two real
examples that pass and two that fail. When the plan adds a rule, grep the plan's own text
against that rule before you ask for approval.

The grill is done when the frontier is empty: you visited each branch, and you assume
nothing in silence. Do not write the plan until the owner confirms that you share one
understanding.

## 3. List the tasks

You list the tasks. The builder groups them into stages and picks the model and the
effort of each stage. Pick no stage, no model and no effort.

Each task names:

- the goal;
- the files to change;
- the rule files and documents to read;
- the tasks that it depends on;
- the behavior change (yes or none);
- the verify step.

Each verify step names a command and an output that exists after the task lands. When a
decision changes a rule that the docs state, the verify step greps for the old wording
in every file that states the rule: the framework, the project instructions, the rule
files, the memory and the code comments. Grep the headers first. A grep for the renamed
files alone is not enough. A doc can state the same rule in other words. The verify step
also greps for the subject of the rule (the part, the function or the file, with its
verb), and the builder reads each hit. A grep for old wording joins its words with `\s+`
in multiline mode (`rg -U -i 'only\s+a\s+USB\s+upload\s+writes'`), because a comment
can wrap the phrase over two lines. It covers the code comments and the configuration
headers too.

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

When a plan has a simulation, each "you will see" claim in the Decisions becomes a case
in it. A claim with no case lets the script pass while the code contradicts the claim.

When the grill finds a hardware fact or a test result that a later session needs, add a
task that saves it by the project's memory rules.

When a task deletes an item from an open-work file, it names the line and the first words
of the item, checked with a tool.

When a task renames a term in a record file (a file of past decisions or results), it keeps
the old name where the sentence depends on the old value.

When the owner asks for a smaller file, the plan sets a target line count, and the verify
step runs `wc -l` on the file.

## 4. Pick the name

Pick the branch name by the project's naming rule. The sessions of the plan use the same
name as their title. The worktree folder name can differ, because a tool can name the
worktree.

- Write the branch name in the plan's Status line.
- Set your session title to the branch name. In a tool that cannot rename a session,
  skip this step.

## 5. Write the plan

Save the plan in the main checkout, never in a worktree. The main checkout is the first
entry of `git worktree list`. The path is `<main checkout>/<plan folder>/<NAME>_PLAN.md`.

- An active plan stays out of git. Do not commit it.
- The plan enters git one time, when the builder archives it.

The plan has these parts, in this order:

1. The title.
2. `**Status:**` with the branch name, and `**Next step:**`.
3. `## Why`: the problem and its cost.
4. `## Decisions`: each answer of the grill, numbered. Name a decision "Decision N" in
   full, never "D" with a number, because D# names a defect in a review report. The
   builder treats this section as the only source of truth. A decision that rests on a
   fact about the code or a tool (an API is safe in an interrupt, a function is inline, a
   call is thread-safe) has a `Checked:` line with the command and its result, or an
   `Assumption:` line. When a decision divides by a value or compares with it, read the
   value in each revision's configuration. Write the range of values in the `Checked:`
   line. Give a value of 0 its own case. When a decision changes the value that a function
   returns, grep the callers of that function and name each caller in the `Checked:`
   line. A caller that feeds a second actuator, guard or module is a consumer that the
   decision must cover. When a decision adds a term to a value that another function
   reads (a return value, a member, a state field), name each reader in the `Checked:`
   line, and say what the new term does to each reader. A decision that states a derived
   number (a fraction, a time, a count from other values) states how it was computed. Check
   it against the definitions in the other decisions.
   A decision that states what a build check does cites the rule line that says so. A
   `Checked:` line gives the output of the tool, not a summary of it.
5. `## Rejected alternatives`: each alternative and the reason.
6. `## Sessions`: a line `Sessions:` with your session ID and your role.
7. `## Tasks`: each task, numbered, with the items of section 3. The builder adds a
   `## Stages` section before its first worker.

Put each logic flow of the plan into the plan file as a Mermaid flowchart. Draw no
diagram in the chat unless the owner asks for one: load no diagram widget guide and draw no
widget, also where the client offers a widget tool. A flow in a chat reply is a plain-text
diagram.

List the open decisions first, in one block, and stop. The owner answers them. Then
write the plan. The owner can correct the written plan. Write each correction into the
plan at once, so that a compaction does not lose it. Before you ask for approval, run
each `Checked:` command again if a value in it changed. Write the values into the line.
Then correct each decision that the result changes. Run `plan_check.py`.

## 6. Hand off

Ask the owner to approve the plan. On approval, hand off to a builder session with fresh
context. The owner's start of that session is the "go". Your session then ends.

## In Claude Code

- The update (section 1): run `claude plugin marketplace update mvw-skills`, then
  `claude plugin update workflow@mvw-skills --scope <scope>`, with the scope that the
  project installs it in. An update applies to the sessions that start after it, so the
  builder session gets it. Your own session keeps the skill text that it loaded. If the
  version changed, read the planner skill of the new version: the folder beside
  `${CLAUDE_PLUGIN_ROOT}` that has the new version's name. Follow that text from its
  section 1.
- Your session ID is `${CLAUDE_SESSION_ID}`. Write it in the `Sessions:` line.
- Set the session title: in the Claude desktop app, `set_session_title` with
  `session_id: "self"`; in the CLI, `/rename`.
- For a broad search, use the `Agent` tool with `subagent_type: "Explore"`,
  `model: "haiku"` or `model: "sonnet"`, and `run_in_background: true`.
- For a data analysis, use `subagent_type: "general-purpose"` and `model: "sonnet"`.
- `plan_check.py` (section 5): run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan_check.py"`
  with the plan path. It prints each `Checked:` block that names no command and no
  file:line.
- The hand-off: in the Claude desktop app, propose a new session as a card. Use
  `start_session` with `initiation: "own_initiative"`, `context: "fresh"`,
  `title: <branch name>`, `prompt: "/builder <full plan path>"`, `background` (the goal
  of the plan and its full path, at least 80 characters) and `use_worktree: true`. Do not
  pass `branch_name`, because a card drops it. The app names the worktree branch when the
  session starts. The builder creates the plan's branch in that worktree. The owner's click starts the
  session. The builder then moves itself to top level, so its reports do not come back
  to your session. Its close-out archives your session with its own. In the CLI, tell the owner to start a new session and run
  `/builder <full plan path>`.
