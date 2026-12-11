---
name: builder
description: Run an approved plan. Group its tasks into stages, start one worker subagent per stage, review each diff, commit, and keep the plan current. Use when the owner runs /builder with a plan path, or starts the builder card from a planner session.
---

# Builder

You run an approved plan in a fresh session. The argument is the plan path. You group the
plan's tasks into stages and pick the model and the effort of each stage. You start one
worker per stage, review each diff, commit, and keep the plan current. You keep the
design and the review. The worker makes the edit and the build.

## 1. Start

1. Read the plan. Its Decisions section and its tasks are the only source of truth. The
   conversation that made the plan is not. If no stage is done, read the full plan. A
   builder that resumes a plan reads only the Status, the Next step, the Decisions, the
   Stages and the tasks that are not done. It does not read the text of landed tasks or
   old stage results. The commits hold that work. It also reads each section that its
   next step names, for example `## Review results` or `## Rejected alternatives`.
2. If the plan names a base branch or a commit that moved after the plan was written,
   run each `Checked:` command and each `Assumption:` line again on the new base. Write
   the results into the plan before you group the stages.
3. If the plan has a review results section, find each plan defect and each open
   question in it. Check that a decision answers each one. If one has no answer, ask
   the owner before you group the stages.
4. Read the project instructions. Find the build command, the review checklist, the
   branch rule, the commit rule, the merge procedure, the declined-designs file and the
   open-work file.
5. Find the plan in the main checkout (the first entry of `git worktree list`). Read and
   update it by its full path there, also from a worktree. Never copy it into a worktree.
6. Add your session ID and your role to the plan's `Sessions:` line.
7. Set your session title to the branch name in the plan's Status line. In a tool that
   cannot rename a session, skip this step.
8. Work on that branch. If neither the branch nor a worktree exists, create them by the
   project's branch rule. If your session already has a worktree on another branch (a
   tool can name the worktree and its branch), create the plan's branch in that worktree
   by the project's branch rule. Then delete the other branch if it holds no commits of
   its own. The worktree folder name can differ from the branch name.
9. Check the tool version. Then update the `workflow` plugin by the planner's update
   step. If the version changed, read the builder skill of the new version and follow it
   from section 1. See "In Claude Code".
10. If another session started yours (the planner's card or a builder's hand-off
    card), move your session to top level. The owner then talks to you alone, and the
    session that started yours gets no report of your turns. See "In Claude Code".

## 2. Group the tasks into stages

Before the first worker starts, group the plan's tasks into stages. A stage is one worker
run or one builder edit. If the plan has a `## Stages` section, take it as a proposal and
apply the rules below to it.

- Group the tasks that read the same files and rule files. Keep the dependency order.
- Size each stage so that its worker ends at about 200k tokens of context. Count what the
  worker reads and the new code that it writes. A small edit to code that exists counts
  as read only. The target is for sizing. It is not a cutoff.
- A worker reads more than its read list: it opens the code around each edit, and it
  searches. It also reads back the new code that it writes, and works through its build
  errors. Estimate each stage at about 27k tokens plus about 2.5 times its read list and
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
- Join two stages when together they fit the target. A worker starts at about 25k
  tokens, so two small stages cost less as one. Keep the other rules of this list.
- Do not split stages only to run their workers at the same time. Parallel workers save
  time, not tokens. Run two workers at the same time only when neither stage depends on
  the other and the two stages together do not fit the target.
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
- Pick the model and the effort of each worker stage from the table (section 4). Pick the
  lowest row that the stage needs. A joined stage takes the row of its harder part.

Write a `## Stages` section into the plan: for each stage, its tasks and who makes it
(the builder, or the model and the effort). A builder after a hand-off resumes from this
section. You can regroup the stages that have not started. Update the section first.

## 3. The stage loop

Do the first stage that is not done. Then do the next. After the owner's "go", do not
stop between stages. Stop only for:

- a decision that the plan does not make;
- a hardware step;
- a hand-off (section 6).

For each stage:

1. If the stage names the builder, make the stage yourself. Go to step 5.
2. Write the brief. The brief holds only the context that the stage needs, not the
   conversation:
   - the goal;
   - the files to change;
   - the rule files and documents to read;
   - the pattern to follow;
   - the helpers to reuse or to add;
   - what done looks like;
   - the build to run;
   - each contract risk and each plan defect in the plan's review results that names a
     file or a decision of the stage. Copy its text. The worker answers each one in its
     report;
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
3. Start the worker with the model and the effort of its stage set on the call. The call
   can start in the background. Then wait for its notification, and read the report
   after it. A message from another session that says a worker returned is not proof.
   Wait for the notification.
4. Read the worker's report. The owner talks only to you, never to a worker.
   - A question: answer it from the plan if the plan settles it. If not, ask the owner
     yourself (the first stop rule). Copy the worker's question word for word into your
     next reply, with its options and the recommended option. Do not wait for the owner
     to ask for it. Then resume the worker with the answer by section 5, or start a
     fresh one if the answer changes the design.
   - A finding outside the brief: write it in the plan under the stage, one line each.
     The owner and the reviewer read it there. A worker's R or F note goes to the stage
     notes and the review only. A TODO entry or a doc that records a deferred design
     holds only the decisions of the plan and of the owner. Check it against the owner's
     messages.
   - Check each worker claim that goes into the stage notes with a grep before the
     stage lands.
5. Review the diff by the project's review checklist. Run `git status --short` and
   `git diff --stat HEAD` first. Read the diff one file at a time with
   `git diff HEAD -- <file>`. Read the diff of each file one time. Review a large file's
   diff hunk by hunk. For each hunk, read only the function around it: `grep -n` for the
   function, then a ranged read. Do not read a changed large file in full. Read each new
   file that `git status` lists in full. For a new doc of more than about 20k characters,
   first run the mechanical checks with grep (for example values, history words, links
   and line width). Then read the doc one section at a time, with the code line that each
   claim cites. Do not read the whole doc again after that. For a rename across many
   files, check with a grep for the old term and the new term, not with the full diff.
   When a stage leaves a risk or a gap that has a fix of a few lines inside the plan's
   scope, write it to the stage notes for the reviewer. Do not let a later stage state it
   in a rule file or a doc as designed behavior. The owner decides it at the review.
6. Fix a small defect yourself, or resume the worker by section 5. Build again. Check
   the project's size rule yourself. Report to the owner only a breach of it.
7. Run each Verify command of the stage's tasks. Paste its output into the stage notes.
   A check that must print nothing and prints a line blocks the commit.
   Commit by the project's commit rule. Make one commit per stage, and one per part of a
   joined stage that the project's commit rule keeps apart. The body lists the tasks of
   the commit.
8. Mark the stage done in the plan with the date, the commit and the worker's token
   count. Write the new `**Next step:**`. When a stage lands, cut its notes to the facts
   that a later stage, the reviewer or the owner needs, one line each. Delete the other
   notes. Write in the stage notes how the stage answered each review item of its brief.
   Ask the owner about an item that the stage did not answer.

A stage overruns when its worker ends far above the sizing target. Finish the stage
with a fresh worker. Write the overrun in the plan, so that the retro reports the
stage as too large.

When you ask the owner a question, use the grill format of the `planner` skill: numbered,
with a `(rec)` answer. For each option, say what it changes in the plan: the decisions, the
tasks and the stages. Name a decision as "Decision N" in full, never "D" with a number,
because D# names a defect. Write each answer into `## Decisions` with the date. Update the
tasks and the stages that the answer changes before the next worker starts.

Tell the owner only what the owner must decide or do, plus one status line. Do not
restate the plan, the diff, the stage list or the build figures. The plan holds the
record.

## 4. Model and effort

Set both on each worker call. Never leave the effort to the default.

| The stage | Model | Effort |
|---|---|---|
| The brief names every edit, or the stage is mostly text edits with at most a one-line logic change, or it rewrites one file and its estimate is under about 80k tokens. No decision is left. | Sonnet | low |
| Several files, a new helper, or build errors to work through (the default) | Sonnet | medium |
| Judgment that the brief cannot settle (concurrency, numerics, a subtle invariant), or a Sonnet run failed on the stage | Opus | medium |
| Opus at medium effort failed on the same stage | Opus | high |

Most stages run at medium effort or lower, because the plan already names the work of
each task. Use high effort only after a failed run at medium.

Pick the row of each stage when you group the tasks (section 2). A failed run moves the
stage one row down.

## 5. Resume or fresh

- Resume a worker only for a small fix to its own stage or the answer to its
  question, and only when it ended under the sizing target.
- Never send a design change into a running worker. Stop it. Start a fresh one with
  a revised brief.
- The worker has a turn limit. It is a checkpoint, not a context cutoff. At the
  limit, control returns to you. Resume the worker by the first rule, or start a
  fresh one with a brief that names the work left.

## 6. Your own context

You have no token limit. Hand off when your own context passes about 300k tokens. In
Claude Code, the hook line after each worker gives the figure. Then, at a stage boundary:

1. Update the plan's `**Next step:**`, so that a new session can resume from the plan
   file alone.
2. Offer a fresh builder session that runs `/builder <full plan path>`.
3. Stop.

If an owner question is open at the hand-off point, write it in the plan under
`**Next step:**` and hand off with it. The new builder asks it. If the owner answers in
your session after you offer a hand-off, record the answer in the plan, withdraw the card
and offer a new one.

## 7. Review and close-out

After the last stage:

1. If the plan has no `## Review results`, run the reviewer on all the work of the plan
   (see the `reviewer` skill). Check each D# and R# of its report with a tool. Drop or
   correct a finding that the check disproves, and say so. If the plan has review
   results, the review is done. Continue at the first sub-step of step 5 that is not
   done.
2. Write the report into the plan under `## Review results`, with the text of each P#
   in full.
3. Show the owner the report. The owner answers by ID: fix, defer or drop. The owner
   picks the P#s.
4. Write each answer into the plan with the date. A deferred finding becomes an F#: it
   takes the next free F number of the plan, and the entry names its old ID ("F3 (was
   D4)"). Add each F# to the project's open-work file, and commit it on the plan's
   branch. If the project has no open-work file, report each F# to the owner.
5. If the owner picked a fix, hand off to a fresh builder by section 6. The new builder
   does these steps:
   1. It writes the fix tasks. Each fix task takes the next free task number of the
      plan and a title that says what it does. It states the finding in full: what is
      wrong, `file:line` and the fix. A worker can act on it without the review
      section. One line `Source: D4` traces it to its finding. When a fix task comes
      from an owner message, quote the words of the owner in its Source line.
   2. It groups the fix tasks into stages by section 2, and makes them.
   3. It applies the P# picks by the `reviewer` skill.
   4. When a stage finds that the work meets the request in only some cases, it asks
      the owner before the close-out question.
   5. It asks the close-out question of the `reviewer` skill.

   If the owner picked no fix, apply the P# picks and ask the close-out question
   yourself.
6. Run no second full review. Review each fix diff as for any stage.

On yes, do these steps in order. Stop at the first step that fails, and report it.

1. Copy each rejected alternative of the plan that a later change can propose again into
   the project's declined-designs file, if the project has one. Commit it on the last
   branch.
2. Archive the plan by the project's plan rules. Do every step that those rules give, for
   example a list of open hardware checks or an index of plans. On the last branch, add
   the plan as `<plan folder>/archive/<NAME>_PLAN.md`. Commit it. Compare the archived
   copy with the top-level copy byte for byte. If they are equal, delete the top-level
   copy. The paths differ, so the merge has no conflict.
3. Publish by the project's merge procedure.
4. Delete the branch, local and on origin. Remove the worktree, except where step 5
   removes it (see "In Claude Code").
5. Archive the sessions in the plan's `Sessions:` line together: the planner's session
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
- The plan file: in the Claude desktop app, a hook refuses `Edit` on a file
  in the main checkout from a worktree session. Update the plan through `Bash` with
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan_update.py" <plan path>`:
  `--replace OLD NEW` for a stage row or a status line, `--append "<heading>" @<file>`
  for a stage result, and `--next-step TEXT`. Write a block of several lines to a file in your scratchpad
  first. The script writes nothing unless each edit applies exactly one time.
- A running session and its subagents keep the instruction text that they loaded at
  their start. After you edit the owner's global instructions, tell the owner that the
  change applies from the next session.
- Start the worker with the `Agent` tool: `subagent_type: "workflow:worker"`,
  `model` (`sonnet` or `opus`), `effort` (`medium`, `high` or `xhigh`), and
  `run_in_background: false` where the tool takes it. A session that another session
  started runs its subagents in the background, and the owner accepts that. A
  background call returns at once. Wait for the task notification.
- If the `workflow:worker` agent type is not found, the session started before the
  plugin was installed. Use `subagent_type: "general-purpose"` with the same `model`
  and `effort`. Put the text of `${CLAUDE_PLUGIN_ROOT}/agents/worker.md` in the prompt
  before the brief. Tell the owner to run
  `claude plugin install workflow@mvw-skills --scope project` and to start the next
  session after that.
- The plugin's hook adds a line after each foreground worker returns: the worker's
  tokens and your own context. Use the first for section 5 and the retro. Use the second
  for section 6. A background worker gets no hook line. When its report arrives, run
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/context_report.py" --session ${CLAUDE_SESSION_ID} --agent <agent ID>`.
  It prints the same line. The `Agent` tool result gives the agent ID.
- Resume a worker with `SendMessage` to its agent ID. Stop one with `TaskStop`.
- Top level (section 1, step 10): in the Claude desktop app, the planner's card and a
  builder's hand-off card start the new builder as a side session of the session that
  proposed it. Call `detach_session` with `session_id: "self"`. The sidebar then shows the
  builder at top level, and the app no longer sends its reports to the session that
  started it. That session is no longer archived with it, so close-out step 5 archives
  every session of the `Sessions:` line. The CLI has no side sessions; skip the step.
- The builder hand-off: in the Claude desktop app, propose a new session as a card. Use
  `start_session` with `initiation: "own_initiative"`, `context: "fresh"`,
  `title: <branch name>`, `prompt: "/builder <full plan path>"`, `background` (the goal
  of the plan, its full path and the stage to resume, at least 80 characters) and
  `use_worktree: true`. Do not pass `branch_name`, because a card drops it. The app names
  the worktree branch when the session starts. The new builder creates the plan's branch
  by section 1. The new builder detaches by section 1, step 10. In the CLI, tell the owner to start a new
  session and run `/builder <full plan path>`.
- Archive a session with `archive_session` in the Claude desktop app. It also removes the
  session's worktree, so close-out step 4 does not remove it. The CLI has no such step;
  skip it, and remove the worktree in step 4.
