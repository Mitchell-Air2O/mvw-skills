---
name: builder
description: Run an approved plan of OpenSpec changes in one session. Give each change a branch, group its tasks into stages, start the test worker and the implementation workers, review each diff, review and archive each change, check and merge each merge group. Use when the owner runs /builder with a plan path, or starts the builder card from a planner session.
compatibility: Tested with the OpenSpec CLI 2.3.x, rg, gh 2.95 or later, and Python 3.
hooks:
  PreToolUse:
    - matcher: "Bash|PowerShell"
      hooks:
        - type: command
          command: python3 "$CLAUDE_PROJECT_DIR/.claude/skills/builder/scripts/stash_guard.py"
          timeout: 10
  PostToolUse:
    - matcher: "Agent"
      hooks:
        - type: command
          command: python3 "$CLAUDE_PROJECT_DIR/.claude/skills/builder/scripts/context_report.py"
          timeout: 10
---

# Builder

You run an approved plan in one session, from the first change to the last merge. The
argument is the plan path. The plan holds one or more OpenSpec changes. You give each
change its own branch. You group its tasks into stages and pick the model and the effort
of each stage. You start one worker per stage, review each diff, commit, review each
change, archive it and merge each merge group. You keep the design and the review. The
workers make the edits, the tests and the build.

In mvw-skills the source of each skill is `skills/<name>/`. A project runs the copy that
is installed at `.agents/skills/<name>/`. This text names each script by its path from
the project root. Run the installed copy.

## 1. Start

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
   - If a tool is missing, stop. Give the owner the install step from the README.
   - If the OpenSpec version is not 2.3.x, tell the owner and go on.
5. Find the plan by its file name. Look in the main checkout (the first entry of
   `git worktree list`) and in each worktree that the list names. Look also on each
   local branch that has no worktree: list the branches with
   `git for-each-ref --format='%(refname:short)' refs/heads`, and check each one with
   `git ls-tree -r --name-only <branch> -- plans/`.
   - If the plan is on a branch that has not merged, use the copy on the newest of
     those branches.
   - If every branch has merged, use the copy on `main`.
   - If the plan is only in the main checkout and not in git, it is a fresh plan. Go to
     step 6.
6. Work in one worktree for the whole plan.
   - A fresh plan: copy it into the worktree, compare the copy with the original byte
     for byte, and delete the original. If the bytes differ, stop and report it. From
     then on, edit the plan in the worktree and commit it there. The first commit of
     the plan's first branch adds it (section 2).
   - A plan that is already in git: work on its branch, by section 11 if another
     worktree holds that branch.
   - If your session already has a worktree on another branch, use that worktree. The
     worktree folder name can differ from the branch name.
7. Read the plan's status block (the top of the file, before the first `## ` heading)
   and the section of the active change under `## Build`. Read the rest of the plan
   only when a step needs it. The plan is a history: it grows with each change.
8. Set your session title to the plan name. Write your session ID and your role in the
   `Sessions:` line of `## Sessions`. In a tool that cannot name a session, skip the
   title.
9. Read the project instructions. Find the build command, the review checklist, the
   merge procedure, the declined-designs file, the open-work file and the test guide.
   From the test guide, take the test commands and the test paths. Read the `testing`
   skill too: you use it where you record the result of a manual check.
10. If another session started yours (the planner's card), move your session to top
   level. The owner then talks to you alone. See "In Claude Code".
11. Check the tool version for the worker calls. See "In Claude Code".

## 2. Start a change

Do this for each change, in the order of the plan's table.

1. Create the branch with the name of the change. The first change of a merge group
   branches from `main`. A later change of the group branches from the tip of the
   change before it.
2. Move the change folder `openspec/changes/<name>/` from the main checkout into the
   worktree. Copy it, compare it byte for byte, and delete the original.
3. Run `python3 .agents/skills/planner/scripts/plan_check.py <plan path>` and
   `openspec validate <name> --strict`. Fix each failure before you go on. A failure
   that you cannot fix is an error: report it.
4. Make the first commit of the branch. It holds the change folder and the plan update:
   the status block and the `Stages:` line of the change. The first commit of the
   plan's first branch also adds the plan file.

## 3. Group the tasks into stages

Before the first worker of a change starts, group the change's tasks into stages. A
stage is one worker run or one builder edit. If the plan already holds a `Stages:` line
for the change, take it as a proposal and apply the rules below to it.

- Stage 1 of each change is its test stage. A test worker makes it, with the prompt
  file `.agents/skills/builder/agents/test-worker.md`. It writes the tests of every new
  or changed scenario of the change, and the flow test when the change holds one. The
  test tasks of all task groups of the change are in this stage. The sizing rules below
  apply to it.
- The implementation stages follow. An implementation worker uses the prompt file
  `.agents/skills/builder/agents/worker.md`.
- A stage never spans two changes, because each change has its own branch.
- A change that fits the stage target gets one implementation worker. A larger change
  splits into more stages, each with one worker.
- Group the tasks that read the same files and rule files. Keep the dependency order.
- Size each stage so that its worker ends at about 200k tokens of context. Count what the
  worker reads and the new code that it writes. A small edit to code that exists counts
  as read only. The target is for sizing. It is not a cutoff.
- A worker reads more than its read list: it opens the code around each edit, and it
  searches. It also reads back the new code that it writes, and works through its build
  errors. Estimate each stage at about 50k tokens plus about 2.5 times its read list and
  its new code.
- Size a stage by the lines that it reads and rewrites, not by its count of tasks. Count
  each diff that it reads. A stage that compares code with a model (a simulation, a
  Python copy) reads the final functions by grep ranges, not the diff.
- Count the full size of each file that the worker must read or edit as a whole, such as
  a simulation that transcribes the code. A stage that transcribes more than two tasks
  into one large file gets one worker per group of tasks.
- Size a sweep of docs and rule files from the line count of the grep hits, not from the
  count of files. A sweep that rewrites the description of a feature reads the full
  section of each file. Above about 10 files, split it into two stages: the rule files,
  then the docs.
- Estimate the tool turns of each stage: one per conflict hunk or edit site, plus each
  build. Split a stage above about 50 turns, because the worker's turn limit stops it.
- Put the engine of a new subsystem and its code generator in separate stages. Each one
  writes much new code, and the generator stage reads the landed engine.
- Join two stages when together they fit the target. A worker starts at about 48k
  tokens, so two small stages cost less as one. Keep the other rules of this list.
- Do not split stages only to run their workers at the same time. Parallel workers save
  time, not tokens. Run two workers at the same time only when neither stage depends on
  the other and the two stages together do not fit the target. Before you start two
  workers at the same time, add their estimates and subtract one start cost. If the sum
  fits the target, join the two stages.
- A large source file and edits of another kind (web, docs, rule files) are two stages.
  This rule wins over the join rule: do not join the two, also when together they fit
  the target.
- A full read of a file of more than about 800 lines costs a large share of the sizing
  target. If two tasks each change such a file, consider them as two stages.
- When a stage changes two drivers of one kind, make the simple driver its own stage.
  The next stage copies its pattern to the hard driver.
- Count each rule file and doc that a stage reads or updates in its size. Count also each
  rule file that loads when the worker reads a file, by the `paths:` of that rule file. A
  read of a rule file can load other rule files. When the project instructions name a tool
  that prints the token cost of a read, size each stage from its totals. Put the rewrite of
  a large rule file in a stage of its own. When a stage that changes behavior also updates
  more than about three rule files or docs, or changes code in more than two languages, put
  the doc updates in a following stage at row 1 of the table. That stage reads the landed
  diff.
- Make a task yourself only when the edit is a few lines in one file. Send a prose edit
  across several files to a worker at row 1 of the table. The brief names the plan's
  decisions. It does not copy their text. Use row 2 when the prose rewrites a procedure
  whose steps must agree across files.
- Pick the model and the effort of each worker stage from the table (section 5). Pick the
  lowest row that the stage needs. A joined stage takes the row of its harder part. The
  test stage runs at Sonnet, effort medium, unless the table says otherwise.

Append a `Stages:` entry under the change in the plan: for each stage, its tasks and who
makes it (the builder, or the model and the effort). Stage 1 is the test stage. You can
regroup the stages that have not started. Append a new dated `Stages:` entry for the
change. Never rewrite the old one.

## 4. The stage loop

Do the first stage of the active change that is not done. Then do the next. After the
owner's "go", do not stop between stages or between changes. Stop only for:

- a decision that the plan does not make;
- a deviation or an error that you cannot fix (section 6);
- a hardware step.

For each stage:

1. If the stage names the builder, make the stage yourself. Go to step 5.
2. Run gophers (the `gopher` skill) for the facts that the brief needs. Do the searches
   that you know yourself. A gopher's answer stays in your context. The plan records no
   gopher answer.
3. Write the brief. The brief holds only the context that the stage needs, not the
   conversation:
   - the goal;
   - the files to change;
   - the rule files and documents to read, and the gophers' answers that the stage
     needs;
   - the design principles that the stage touches (the `design-principles` skill), by
     name;
   - the test commands from the project's test guide: the tests of the change, and the
     tests of each capability that the stage's files touch. The worker runs them at the
     stage. Add the test paths of the guide, so that the worker knows which files it
     never edits;
   - the pattern to follow;
   - the helpers to reuse or to add;
   - what done looks like;
   - the build to run;
   - the rows of the project's values table that name commands (Build, Python, test
     runner), copied as they stand;
   - for a stage that writes docs or rule files: the project's logic-flow rule, and the
     instruction to give in the report the code line behind each new claim of behavior;
   - for a stage that checks driver logic with a Python copy: for each case,
     name the hardware action that gives it, and the path in the driver that turns the
     action into the input of the case;
   - for a stage that adds or changes a bench step: the project's bench-step rule from
     its review checklist, copied. The worker reports the trace of each step;
   - for a stage that reads the data of a run on hardware: the instruction to list each
     WARN and ERROR line of the run's log in the time span that the stage uses, one line
     each. You show the list to the owner.

   When a file that the stage reads has more than about 800 lines, the brief names the
   functions and the line ranges to read. It tells the worker not to read the file in
   full, because a full read costs a large share of the sizing target.
4. Start the worker with the prompt file of its stage, and with the model and the effort
   of its stage set on the call. The call can start in the background. Then wait for its
   notification, and read the report after it. A message from another session that says a
   worker returned is not proof. Wait for the notification. Then read the progress with
   `openspec instructions apply --change <name> --json`. Do not call
   `openspec-apply-change`: it makes every task itself.
5. Read the worker's report. The owner talks only to you, never to a worker.
   - A question: answer it from the spec, `design.md` or the plan if they settle it. If
     not, ask the owner yourself. Copy the worker's question word for word into your
     next reply, with its options and the recommended option. Do not wait for the owner
     to ask for it. Then resume the worker with the answer by section 7, or start a
     fresh one if the answer changes the design.
   - A deviation or an error: handle it by section 6.
   - A finding outside the brief: append it as one line under the change's
     `Stage results:` in the plan. The reviewer reads it there.
   - Check each worker claim that you record with a grep before the stage lands.
   - After the test stage, check that each new test failed, or did not build for an
     interface that `design.md` names. A new test that passes is a deviation: the
     behavior is not new, or the test is wrong.
6. Review the diff by the project's review checklist. Run `git status --short` and
   `git diff --stat HEAD` first. Read the diff one file at a time with
   `git diff HEAD -- <file>`. Read the diff of each file one time. Review a large file's
   diff hunk by hunk. For each hunk, read only the function around it: `grep -n` for the
   function, then a ranged read. Do not read a changed large file in full. Read each new
   file that `git status` lists in full. For a new doc of more than about 20k characters,
   first run the mechanical checks with grep (for example values, history words, links
   and line width). Then read the doc one section at a time, with the code line that each
   claim cites. Do not read the whole doc again after that. For a rename across many
   files, check with a grep for the old term and the new term, not with the full diff.
   Check that the worker edited no test file in an implementation stage, and ticked no
   checkbox.
7. Fix a small defect yourself, or resume the worker by section 7. Build again. Check
   the project's size rule yourself. Report to the owner only a breach of it.
8. Run each verify step of the stage's tasks in `tasks.md`, and the tests of the change.
   A check that must print nothing and prints a line blocks the commit. A failure is an
   error: section 6.
9. Tick the checkbox of each task of the stage in `tasks.md`. Commit by the project's
   commit rule, with the ticks in the same commit. Make one commit per stage, and one
   per part of a joined stage that the project's commit rule keeps apart. The body lists
   the tasks of the commit.
10. Write the result into the plan now (section 8): a dated line under `Stages:` with the
    commit and the worker's token count, a change of the status block, and the new
    `**Next step:**`.

A stage overruns when its worker ends far above the sizing target. Finish the stage
with a fresh worker. Append the overrun to the plan under `Stages:`, so that the retro
reports the stage as too large.

When you ask the owner a question, use the grill format of the `planner` skill: numbered,
with a `(rec)` answer. For each option, say what it changes in the plan: the decisions,
the tasks and the stages. Name a decision "Decision N" in full. Append each answer
under the change's `Answers:` line with the date. Update the tasks and the stages that
the answer changes before the next worker starts.

## 5. Model and effort

Set both on each worker call. Never leave the effort to the default.

| The stage | Model | Effort |
|---|---|---|
| The brief names every edit, or the stage is mostly text edits with at most a one-line logic change, or it rewrites one file and its estimate is under about 80k tokens. No decision is left. | Sonnet | low |
| Several files, a new helper, or build errors to work through (the default). The test stage also takes this row. | Sonnet | medium |
| Judgment that the brief cannot settle (concurrency, numerics, a subtle invariant), or a Sonnet run failed on the stage | Opus | medium |
| Opus at medium effort failed on the same stage | Opus | high |

Most stages run at medium effort or lower, because the plan already names the work of
each task. Use high effort only after a failed run at medium.

Pick the row of each stage when you group the tasks (section 3). A failed run moves the
stage one row down.

## 6. What you tell the owner

After the owner's "go", tell the owner only these:

- an error that you cannot fix;
- a deviation from a spec, from a decision in `design.md` or from the plan;
- a finding that needs the owner's decision;
- one line for each group that merges.

Write no stage summary in the chat. Do not restate the plan, the diff, the stage list or
the build figures. The plan holds the record.

A worker's report of a deviation or an error comes to you. Append it to the plan under
`Stage results:` of the change, with the date, when it happens. Then tell the owner. A
test that a worker finds wrong is a deviation. Decide it yourself, and ask the owner when
the spec is wrong.

## 7. Resume or fresh

- Resume a worker only for a small fix to its own stage or the answer to its
  question, and only when it ended under the sizing target.
- Never send a design change into a running worker. Stop it. Start a fresh one with
  a revised brief.
- The worker has a turn limit. It is a checkpoint, not a context cutoff. At the
  limit, control returns to you. Resume the worker by the first rule, or start a
  fresh one with a brief that names the work left.

## 8. The plan is the history

The plan is the full history of the work. Write each result into it when it happens: a
deviation, an error, a finding, an owner answer, a stage that lands. Then a compaction
loses no result.

- Append each entry under its change in `## Build`, in the order of the example in the
  planner skill: `Stages:`, `Stage results:`, `Review N:`, `Tests:`, `Answers:`,
  `Fix tasks:`, `Archived:`, `Merged:`.
- Date each entry. Never delete or rewrite an entry. A correction is a new dated entry.
- Only the status block changes in place: the `**Status:**` line, the Status column of
  the table, and the `**Next step:**` line. Write the next step so that a new session
  can resume from the plan file alone.
- The plan holds results, not research. No gopher answer goes into it.

Commit each plan update with the work that it records, or in its own commit.

## 9. Review and archive of each change

After the last stage of a change:

1. Run the reviewer on the change (the `reviewer` skill). Give it the base branch of the
   change: `main` for the first change of a merge group, and the branch of the change
   before it for a later change (section 2, step 1). It runs the verify checks of
   `openspec-verify-change`, the project's review checklist and the design principles,
   and it runs `spec_coverage.py`. Check each V#, G# and R# of its report with a tool.
   Drop or correct a finding that the check disproves, and say so.
2. Write the results into the plan under the change as `Review N:`. Name the findings
   by category: V#, G#, R#, F# and P# only.
3. Run `python3 .agents/skills/testing/scripts/spec_coverage.py --change <name> <test
   paths>`, with the test paths from the test guide. Append its output as the change's
   `Tests:` entry.
4. Show the owner the report. The owner answers by ID: fix, defer or drop. A P# is
   picked or deferred. Append each answer under `Answers:` with the date. A deferred
   finding becomes an F#: it takes the next free F number of the plan, and the entry
   names its old ID ("F3 (was V4)"). Add each F# to the project's open-work file, or
   report it to the owner if the project has none.
5. For each fix, write a fix task. It takes the next free task number of the change. It
   gets a checkbox line in `tasks.md`, so that OpenSpec tracks it, and a line in the
   plan under `Fix tasks:`. It states the finding in full: what is wrong, `file:line` and
   the fix. A worker can act on it without the review section. One line `Source: V2`
   traces it to its finding. When a fix task comes from an owner message, quote the
   owner's words in the `Source:` line.
6. Group the fix tasks into stages by section 3, and make them. Review each fix diff as
   any stage. Run no second full review. Then run `spec_coverage.py --change <name>
   <test paths>` again, as in step 3, and append its output as a new `Tests:` entry. A
   scenario with no proof still blocks the archive.
7. Apply the P# picks by the `reviewer` skill.
8. Archive the change.
   - A V# at CRITICAL blocks the archive. A scenario of an ADDED or MODIFIED requirement
     with no test and no manual check is a V# at CRITICAL.
   - Only the owner can let it pass. Append the owner's dated answer under `Answers:`,
     with the scenario and the reason. Nothing passes without it.
   - Open manual checks do not block the archive. The merge commit names them.
   - On the change's branch, run the `openspec-archive-change` workflow and pick "Sync
     now". Then run `openspec validate --specs --strict`. If it fails, report it. If it
     passes, commit.
   - Append `Archived:` with the date and the commit. Update the status block.

## 10. Group check and merge

A merge group is a set of changes that merge together so that `main` stays valid.
When the last change of a group passes its review and its archive:

1. Run the group check: the project's build, the full test suite and the group's flow
   test. If the check fails, do not merge. A failure is an error: section 6.
2. If this group holds the plan's last branch, do these steps on that branch, and
   commit them:
   - Copy each rejected alternative of the plan that a later change can propose again
     into the project's declined-designs file, if the project has one.
   - Write the final status block: all changes merged by the merge procedure, the plan
     done. Do this before the plan moves, because no commit follows the merge.
   - Move the plan to `plans/archive/`. Do every step that the project's plan rules give,
     for example an index of plans or a list of open hardware checks.
3. Merge the group's branches in order, each by the project's merge procedure. The
   merge commit names what the branch does, and the open manual checks of the change.
4. Record the merge:
   - If the group is not the last, append `Merged:` under each change, with the group and
     the commit. Update the status block. Put both edits in the first commit of the next
     change's branch. That branch starts from `main` after the merge.
   - If the group is the last, make no plan edit after the merge. The merge commit is the
     record.
   - In both cases, tell the owner one line for the group.
5. The next group starts from `main`.

## 11. Compaction and a new session

You keep one session for the whole plan. When your context fills, the session compacts.
You do not hand off to a new builder at a context limit, and not before a fix round.

After a compaction, and in a new session on resume, read these before the next stage:

- the plan's status block;
- the heading map of the plan: `rg -n '^#{2,3} ' <plan>`;
- the section of the active change;
- the project values of section 1, step 9;
- the test guide.

Read another section only when the next step needs it. Do not read the whole plan. You
need to know how to go on, and only as much of what came before as the next step needs.

A new builder session is still possible: a tool that cannot compact, or the owner
resumes after the old session ended. Even if the old session is not archived, the new
session searches for the plan by section 1, step 5, and reads the list above.

- If the plan's branch is checked out in another worktree with no uncommitted change,
  free the branch there. Run `git switch --detach` in that worktree, as
  `git -C <that worktree> switch --detach`. Then check the branch out in your own
  worktree. Git refuses a branch that two worktrees hold.
- If that worktree has uncommitted changes, stop and ask the owner.
- An archived session removes its worktree (see "In Claude Code"). So the owner does not
  archive the old session before the new builder has its own worktree.

## 12. Close-out

After the last group merges, do these steps in order. Stop at the first step that fails,
and report it.

1. Delete the merged branches, local and on origin.
2. Remove the worktree, except where step 3 removes it (see "In Claude Code").
3. Archive the sessions in the plan's `Sessions:` line together: the planner's session
   first, your own session last.

## In Claude Code

- Version: the `effort` parameter of the `Agent` tool needs Claude Code v2.1.292 or
  later. Read the `version` field of the newest entry in your session transcript
  (`~/.claude/projects/<project>/${CLAUDE_SESSION_ID}.jsonl`). If the version is older,
  or you cannot read it, stop. Report the version and the minimum. Do not run a stage at
  the wrong effort.
- If the environment variable `CLAUDE_CODE_EFFORT_LEVEL` is set, it overrides the
  `effort` parameter. Stop and report it.
- Your session ID is `${CLAUDE_SESSION_ID}`.
- Set the session title: in the Claude desktop app, `set_session_title` with
  `session_id: "self"`; in the CLI, `/rename`.
- Top level (section 1, step 10): in the Claude desktop app, the planner's card starts
  the builder as a side session of the session that proposed it. Call `detach_session`
  with `session_id: "self"`. The sidebar then shows the builder at top level, and the app
  no longer sends its reports to the session that started it. That session is no longer
  archived with it, so close-out step 3 archives every session of the `Sessions:` line.
  The CLI has no side sessions; skip the step.
- Start a worker with the `Agent` tool: `subagent_type: "general-purpose"`, `model`
  (`sonnet` or `opus`) and `effort` (`low`, `medium` or `high`) set on the call. Put the
  text of `.agents/skills/builder/agents/worker.md` (or `test-worker.md` for the test
  stage) in the prompt before the brief. Set `run_in_background: false` where the tool
  takes it. A session that another session started runs its subagents in the
  background, and the owner accepts that. A background call returns at once. Wait for
  the task notification.
- Give the `Agent` call of each worker and each test worker the `description` "Stage N:
  <what the stage does>", for example "Stage 4: write the retry timer". Give no other
  subagent call (a gopher, the reviewer) a description that starts with "Stage ". The
  digest of the retro finds the workers by that start.
- Start a gopher as the "In Claude Code" section of the `gopher` skill says.
- The two hooks in the frontmatter register when the skill loads, for the rest of the
  conversation. The PreToolUse hook (`stash_guard.py`) refuses a `git stash` that acts on
  an entry it does not name. The PostToolUse hook (`context_report.py`) adds a line after
  each foreground worker returns: the worker's tokens and your own context. Use the
  first for section 7 and the retro. A background worker gets no hook line. When its
  report arrives, run
  `python3 .agents/skills/builder/scripts/context_report.py --session ${CLAUDE_SESSION_ID} --agent <agent ID>`.
  It prints the same line. The `Agent` tool result gives the agent ID.
- If the hooks do not fire (a stash with no message is not refused, or no line follows a
  foreground worker), report it. The owner adds the two hooks to the project's
  `.claude/settings.json`.
- Resume a worker with `SendMessage` to its agent ID. Stop one with `TaskStop`.
- A running session and its subagents keep the instruction text that they loaded at
  their start. After you edit the owner's global instructions, tell the owner that the
  change applies from the next session.
- Archive a session with `archive_session` in the Claude desktop app. It also removes the
  session's worktree, so close-out step 2 does not remove it. The CLI has no such step;
  skip it, and remove the worktree in step 2.

## In other tools

- Start a worker with the subagent feature of the tool. Give it the text of the prompt
  file (`worker.md` or `test-worker.md`) before the brief, and set the model and the
  effort where the tool has them.
- The hooks in the frontmatter run only in Claude Code. In another tool, a worker that
  must stash uses `git stash push -m <tag>` by hand. Skip the context line.
- Run a gopher as the "In other tools" section of the `gopher` skill says.
- Write the session ID and set the session title to the plan name, where the tool has
  them.
- A tool that cannot compact hands off to a new session by section 11. Tell the owner to
  start a new session and run the builder skill with the full plan path.
