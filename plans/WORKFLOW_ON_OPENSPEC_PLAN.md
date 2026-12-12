# Put the workflow framework on top of OpenSpec

**Status:** Approved for build: yes (owner, 2026-12-11, second approval, with the
`## Plans` and `## Verification` text of Decision 20). Branch `workflow-on-openspec`.
Stages 1 to 23 done (see `## Stages`). Review 1 done; fix stage 15 done (see
`## Review results`).

**Next step:** The close-out question to the owner. On yes: move the plan to
`plans/archive/`, merge `workflow-on-openspec` into `main` with `--no-ff`, push, and
create release v0.2.0. The builder follows the builder skill at
`plugins/workflow/skills/builder/SKILL.md` in the main checkout, because mvw-skills
does not load `/builder`, and that file stays there until the merge. The plan lives in
the worktree of branch `workflow-on-openspec`.

## Why

The mvw `workflow` framework (planner, builder, reviewer, worker) writes free-form plans
to `plans/`. OpenSpec 2.3.0 is now installed. It keeps requirements as specs, and each
change as a folder that amends those specs. The owner wants five results:

- Every change becomes an OpenSpec change. Its requirements merge into `openspec/specs/`
  when it is archived. The owner can look up past work there and audit the code against
  the specs.
- A plan ties the changes of one piece of work together: their order, the changes that
  must merge together, and the data that the builder and the workers need. The change
  folders stay in the default OpenSpec form. The owner can leave the work and resume it
  from the plan alone.
- Every project uses the same version of the skills. Today the Claude plugin is
  installed per project at different versions: `Airwell-Controller` has 0.1.36, and
  `airwell - app` has 0.1.29. Codex, Gemini and Cursor get the skills only through
  junctions on this PC.
- Any project can pull the framework with git, like any other framework, with no clone
  of mvw-skills on the PC. The project commits the skills, so it is standalone for team
  members. The skills and the memory are agent-neutral.
- Every scenario of a spec has a test, written before the code, or a manual check. The
  specs are written so that each scenario can be tested, so the tests prove the code
  against the specs.

Cost of no change: the plans hold the requirements only as prose. No check finds code
that drifts from a past decision, or a scenario that no test proves. The plugin
versions drift. Codex, Gemini and Cursor users on another PC get no framework.

## Decisions

### Decision 1: Project values for this plan

mvw-skills has no `AGENTS.md` today. Task 4 adds one with these values. The owner
accepted them (round 2, question 1), and the planner added the tests and the release
(2026-12-11):

- Branch: `workflow-on-openspec`.
- Build: `python3 -m py_compile` on every script; `python -m pytest` (Decision 34);
  `openspec validate --specs --strict` in mvw-skills.
- Merge procedure: `git merge --no-ff workflow-on-openspec` into `main`, then
  `git push`, then `gh release create v0.2.0` with notes from the commits of the
  branch, by the owner's release rules. No pull request. The plugin's last version is
  0.1.36, so the first release of the new layout is 0.2.0. (Planner decision.)
- No review checklist, no declined-designs file and no memory folder exist. The builder
  reports each F# to the owner. A framework P# goes by Decision 12.
- This plan uses the old form: one branch, with its tasks in the plan. The change format
  does not exist until this plan lands. The builder still follows the new rule for the
  plan file (Decision 3): it commits this plan in the first commit of the branch, and
  moves it to `plans/archive/` before the merge.
- The builder checks this plan with the old `plan_check.py`, the one on `main`
  (`git show main:plugins/workflow/scripts/plan_check.py`), because task 7 rewrites
  the script for the new form. (Planner decision.)

Checked: `git log --oneline --merges | head -5` prints nothing (no merge commits on
`main`); `git branch -a` lists only `main` and `origin/main`.

### Decision 2: Distribution: a standard Agent Skills repository that each project installs with `gh skill`

The owner reversed the sync script of the first approval (2026-12-11). The skills reach
a project by a pull from the public repository, like any other framework, with no clone
of mvw-skills on the PC. An update is the same pull.

- mvw-skills is an Agent Skills repository: each skill is `skills/<name>/SKILL.md`, with
  its scripts, prompt files and references (Decision 17). The repository is public at
  `github.com/Mitchell-Air2O/mvw-skills`.
- A project installs the skills, and later updates them, with one command at its root:

  ```
  gh skill install Mitchell-Air2O/mvw-skills --all --force --agent claude-code --agent codex --agent gemini-cli --agent cursor
  ```

  - It takes the newest release tag of mvw-skills.
  - It writes each skill to `.agents/skills/<name>/`, which Codex, Gemini CLI and Cursor
    share, and to `.claude/skills/<name>/` for Claude Code (Decision 15).
  - `--force` overwrites the old copies, and adds a skill that a new release adds. A
    release that removes a skill names the folders to delete in its notes.
  - The project commits the result. A team member gets the skills from the project's
    git.
- Each merged plan of mvw-skills ends with a release tag, by the merge procedure of the
  project values (Decision 1).
- No sync script. `scripts/link_skills.py` is deleted. The builder removes the three
  junctions `~/.agents/skills/{builder,planner,reviewer}` with `cmd /c rmdir`, which
  deletes the link and not its target.

Checked: `gh --version` prints 2.95.0. `gh skill install Mitchell-Air2O/mvw-skills`,
with no skill name and no terminal, lists builder, planner and reviewer from GitHub
("Using ref main"). In a scratch `git init` repository, `gh skill install <mvw-skills>
--from-local --all --agent claude-code`, then `--agent codex`, wrote
`.claude/skills/<name>/SKILL.md` and `.agents/skills/<name>/SKILL.md`. A second scratch
test copied a skill's `scripts/` and `references/` folders. `gh skill install --help`
says that "several agents (including GitHub Copilot, Cursor, Codex, Gemini CLI ...)
share the `.agents/skills` directory", and resolves a version by "1. Latest tagged
release in the repository" and then "2. Default branch HEAD". `gh repo view` reports
the repository as `PUBLIC`.

Assumption: `gh skill` stays usable. It is a preview ("subject to change without
notice", `gh skill --help`). If it changes, the README's command changes with it.

Assumption: a tag that `gh release create` makes counts as the "latest tagged release".
The first release shows it.

### Decision 3: The plan, the change folders and their commits

1. The planner writes the plan `plans/<NAME>_PLAN.md` and every change folder
   `openspec/changes/<name>/` in the main checkout. They stay untracked while the owner
   reviews them.
2. The builder works in one worktree for the whole plan. At its start, it copies the
   plan into the worktree, compares the copy with the original byte for byte, and
   deletes the original. From then on, it edits the plan in the worktree and commits the
   plan with its other commits. No change happens without its plan in git.
3. Each change gets one branch with the change's name (Decision 4 gives the base). When
   the builder starts a change, it creates the branch and moves the change folder from
   the main checkout into the worktree the same way. Then it runs `plan_check.py` and
   `openspec validate <name> --strict`.
4. The first commit of each branch holds the change folder and the plan update. The
   first commit of the plan's first branch also adds the plan. The tests and the
   implementation follow in later commits.
5. The builder ticks each checkbox in `tasks.md` when its stage lands, and commits the
   ticks with the stage.
6. When a change passes its review, the builder runs the `openspec-archive-change`
   workflow on its branch and picks "Sync now". This merges the deltas into
   `openspec/specs/` and moves the folder to
   `openspec/changes/archive/YYYY-MM-DD-<name>/`. Then it runs
   `openspec validate --specs --strict` and commits. The next change of the plan then
   starts from specs that hold this change.
7. Open plans stay at the top level of `plans/`. Before the plan's last branch merges,
   the builder moves the plan to `plans/archive/` on that branch.

To resume, the builder looks for the plan by its file name in the main checkout and in
each worktree that `git worktree list` names. It works from the copy on the newest
branch of the plan that has not merged. If every branch has merged, the copy on `main`
is current.

`plan_update.py` is deleted. It existed because a worktree session cannot edit a plan in
the main checkout (`plugins/workflow/scripts/plan_update.py:8`). The plan now lives in
the worktree during the build.

Checked: `openspec archive --help` ends with the text at
`openspec/dist/cli/index.js:536`: "When working with an AI agent, use the archive skill.
The CLI's deterministic spec merge is in maintenance mode."

### Decision 4: A plan ties several changes together

- A plan holds one or more changes. Each change is one folder and one branch. It is a
  complete OpenSpec change on its own: its folder holds no link to the plan.
- The plan lists the changes in build order. For each change, it names the changes that
  it depends on and its merge group. A dependency names only an earlier change.
- A merge group is a set of changes that must merge together so that `main` stays
  valid. A change in a group can leave a build or a test broken until a later change of
  the same group lands. A change that can merge alone is a group of one.
- The plan states why the work splits into these changes, and why each group holds its
  changes. It names the flow test of each group of more than one change (Decision 30).
- Branches:
  - The first change of a group branches from `main`.
  - Each later change of the group branches from the tip of the change before it.
  - When the last change of a group passes its review, the builder runs the group check:
    the project's build, the full test suite and the group's flow test (Decision 30).
    Then it merges the group's branches in order, each by the project's merge
    procedure.
  - The next group starts from `main` after that merge.
- The planner writes the delta specs of each change against the specs as they will be
  after the earlier changes of the plan.
- A plan covers one repository. Plans that span repositories (`airwell-shared/plans`)
  stay outside this framework (F1).

Checked: OpenSpec 2.3.0 has no order between changes. `openspec new change
--initiative` fails with the text at `openspec/dist/commands/workflow/new-change.js:21`:
"Normal changes no longer attach to initiatives". The `initiative` key in
`.openspec.yaml` stays only as a legacy key
(`openspec/dist/core/change-metadata/schema.js:12`).

### Decision 5: The planner drives the OpenSpec CLI

- The planner does not call `openspec-propose`. That skill writes every artifact in one
  pass with no grill. The planner calls `openspec list --json`,
  `openspec new change <name>`, `openspec instructions <artifact> --change <name> --json`,
  `openspec status --change <name> --json` and `openspec validate <name> --strict`.
- The grill asks the questions that fix each requirement and its scenarios. The specs
  come from the owner's answers.
- The planner then writes the plan by Decision 6.
- If `openspec list --json` reports `"root": null`, the planner asks the owner before
  it runs `openspec init`.
- The planner's description names plans and OpenSpec changes, so it, and not
  `openspec-propose`, triggers on a request to plan with the planner.
- Plain OpenSpec (`/openspec-propose`, `/openspec-apply-change` and the others) still
  works on the same project. The planner does not edit the OpenSpec skills.

Checked: `~/.agents/skills/openspec-propose/SKILL.md:14` states the planning boundary
("This workflow creates planning artifacts only"). Steps 4 to 6 of that file write every
artifact with no step for questions.

### Decision 6: What goes in the plan, and what goes in a change folder

The change folders keep the default OpenSpec form. The plan holds all framework data.

| Content | Place |
|---|---|
| The status block: the `**Status:**` line, the table of the changes in order with their dependencies, merge groups and status, and the `**Next step:**` line | plan: the top of the file, right under the title, before every section |
| Why the work is done, and its cost of no change | plan: `## Why` |
| Why the work splits into these changes, why each group holds its changes, and the flow test of each group of more than one change, or the reason for none | plan: `## Changes` |
| Decisions and rejected alternatives that span more than one change | plan: `## Decisions` |
| A logic flow of the plan, only when it has more than two branches, a loop or states | plan: Mermaid flowchart |
| The requirements of each change, by operation and name | plan: `## Build`, the change's `Specs:` line |
| The scenarios of a change that only a manual check proves | plan: `## Build`, the change's `Manual checks:` line |
| Build data of each task: files, reads, requirement, behavior change; for a test task, also the scenarios that its tests cover (the planned map of the tests) | plan: `## Build`, one subsection per change |
| The history of each change: stages, deviations and errors, reviews, the coverage map, answers, fix tasks, archive, merge | plan: `## Build`, under the change, in the order of the example below |
| The sessions of the plan | plan: `## Sessions`, last |
| Why, what changes, capabilities and impact of one change | `proposal.md` |
| Requirements, and each "you will see" claim as a scenario | `specs/<capability>/spec.md` |
| Decisions of one change with `Checked:` and `Assumption:` lines, the design principles that each decision applies or breaks (Decision 22), and the alternatives that each decision rejected, with the reason | `design.md`: `## Decisions` |
| Logic flows of one change, only when relevant | `design.md`: Mermaid flowchart |
| The task list | `tasks.md`: the default form, `## N. <group>` headings and one checkbox line per task, `- [ ] N.M <task>`. Each line also says how to verify the task, by OpenSpec's own rule. The test task of each group comes first (Decision 28). Nothing else. |

The status block is always at the top, so that a person sees where the work stands
without a scroll. The plan is the full history of the work. The builder appends each
entry under its change and never deletes or rewrites one. A correction is a new dated
entry. Only the status block changes in place.

The plan holds results, not research. No gopher answer and no session memory goes into
it (Decision 16).

A plan looks like this:

```
# Retry the sync after a timeout

**Status:** Approved for build: yes. Active: change 2 on branch `use-retry-timer`.

| # | Change | Depends on | Group | Status |
|---|---|---|---|---|
| 1 | `split-retry-timer` | none | 1 | archived |
| 2 | `use-retry-timer` | 1 | 1 | stage 2 of 3 done |
| 3 | `log-retry-count` | none | 2 | not started |

**Next step:** Stage 3 of change 2.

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

Stages: (the builder appends the worker split, with model and effort; stage 1 is the
test stage)
Stage results: (the builder appends deviations and errors only)
Review 1: (the builder appends the findings)
Tests: (the builder appends the coverage map from `spec_coverage.py`)
Answers: (the builder appends the owner's answers, dated)
Fix tasks: (each one names its finding, `Source: V2`)
Review 2: (and so on, until no fix is left)
Archived: (date and commit)
Merged: (group and commit)

## Sessions

(the session IDs)
```

A build entry names its task by the task's ID in `tasks.md`. It does not repeat the
task's text or its verify step. A fix task also gets a checkbox line in `tasks.md`, so
that OpenSpec tracks it.

Checked: the package's `schemas/spec-driven/templates/tasks.md:3` is
`## 1. <!-- Task Group Name -->` and line 5 is `- [ ] 1.1 <!-- Task description -->`.
`schemas/spec-driven/schema.yaml:218` requires "Each tracked task MUST be a checkbox:
`- [ ] X.Y Task description`", and line 226 requires "Each task MUST state how to verify
completion", in that task's checkbox description.
`schemas/spec-driven/templates/design.md:17` asks for "Key design decisions with
rationale and alternatives considered".

### Decision 7: Every change carries a spec delta

- No change sets `skip_specs`. `plan_check.py` fails a change that sets it
  (Decision 18).
- A fix that brings code back to its specified behavior adds the missing scenario to
  the requirement as a `MODIFIED` delta, because the defect shows a case that the spec
  did not cover. The fix starts with the failing test of that scenario (Decision 28).
- Meta aspects (comment rules, doc style, file layout, design principles) are
  capabilities under `conventions/`, for example `conventions/code-comments`.
- Each build entry in the plan names the requirement that its task meets.

Checked: `grep -n "zero deltas"` on the package's `schemas/spec-driven/schema.yaml`
prints line 38: "change with zero deltas unless the change's `.openspec.yaml` sets"
(`skip_specs: true`). So the ban on `skip_specs` plus `openspec validate` forces a
delta on every change.

### Decision 8: Baseline spec sessions

The owner brings each project's existing code up to spec in baseline sessions:
`/planner baseline <area>`. A baseline plan holds one change per area.

1. Gophers map how the area behaves now.
2. The grill asks the owner to confirm each behavior as intended. A behavior that the
   owner does not intend is a V# and becomes a separate fix change.
3. A baseline change holds only `ADDED` requirements.
4. Its test stage writes a test for each confirmed scenario that has none, or a manual
   check (Decisions 28 and 29). These tests record what the code does now. The change
   edits test code only, never product code.
5. A new test that fails shows code that differs from the behavior that the owner
   confirmed. That is a V#, and it becomes a separate fix change.
6. The reviewer's spec audit (Decision 11) checks each requirement against the code.
7. The archive merges the requirements into `openspec/specs/`.

Decision 31 blocks the archive of a scenario with no test, so a baseline needs step 4.
New changes then grow the specs by Decision 7.

### Decision 9: The builder runs the whole plan, and workers make the changes

- One builder session runs the whole plan, change by change in plan order, in one
  worktree. The planner hands off one builder card per plan. The builder's session title
  is the plan name.
- Workers make the changes. Stage 1 of each change is its test stage: a test worker
  writes the tests first (Decision 28). The implementation stages follow. A change that
  fits the stage target (about 200k tokens) gets one implementation worker. A larger
  change splits into more stages, each with one worker. A stage never spans two
  changes, because each change has its own branch. The other stage rules and the model
  and effort table stay.
- The builder passes each worker its prompt file, and sets the model and the effort in
  the call (Decision 15).
- The builder writes the stages of each change into the plan under that change.
- It reads the progress with `openspec instructions apply --change <name> --json`.
- It ticks each task's checkbox when its stage lands. A worker never ticks a checkbox.
- It does not call `openspec-apply-change`, because that skill makes every task itself.
  The owner can still run `/openspec-apply-change` on the same change.
- Before each brief, the builder runs gophers (Decision 16) and puts their answers in
  the brief. The brief names the design principles that the stage touches
  (Decision 22) and the test commands from the project's test guide (Decision 32).
- Each worker runs the tests of its change at each stage. The builder runs the full
  suite and the flow test at the group check (Decision 30).
- After the owner's "go", the builder tells the owner only these:
  - an error that it cannot fix;
  - a deviation from a spec, from a decision in `design.md` or from the plan;
  - a finding that needs the owner's decision;
  - one line for each group that merges.
  It writes no stage summaries in the chat. It records each deviation and error in the
  plan, under its change.
- The builder keeps one session for the whole plan. When its context fills, the session
  compacts. It does not hand off to a new builder (Decision 27).

Checked: `~/.agents/skills/openspec-apply-change/SKILL.md:52` runs
`openspec instructions apply --change "<name>" --json`. Its step 6 makes each task and
ticks the box at the task's `sourcePath` and `line`.

### Decision 10: New finding categories

| ID | Category | Meaning |
|---|---|---|
| V# | Violation | The code breaks a requirement, a scenario, or a decision in `design.md`. |
| G# | Gap | An aspect has no requirement, or no scenario covers the case. The fix is a spec delta. |
| R# | Risk | The code meets the spec now, but depends on a condition that no scenario or check enforces. |
| F# | Follow-up | Outside the change. It becomes a candidate change in the open-work file. |
| P# | Proposal | A retro change to the instructions, the checks or the framework. |

- Each V#, G# and R# names the requirement (`<capability>` "Requirement name"), or
  states "no requirement".
- Each V#, G# and R# carries a severity from `openspec-verify-change`: CRITICAL blocks
  the archive; WARNING and SUGGESTION do not.
- C# is removed. A cosmetic finding is a V# against a `conventions/` capability at
  SUGGESTION, or a G#.
- "Decision N" stays the name of a decision.
- The ID rules stay: IDs are unique within a change, and numbering continues across
  the reviews of one change. A deferred V#, G# or R# becomes an F# that names its old
  ID.

### Decision 11: The reviewer runs the verify checks, and has a spec audit mode

- The builder runs the reviewer on each change after its last stage. The review runs
  the three checks of `openspec-verify-change` (completeness, correctness, coherence),
  then the project's review checklist. It maps each result into Decision 10: CRITICAL is
  a V#; WARNING is a V# or an R# by the definitions; SUGGESTION is a V# or a G# at
  SUGGESTION.
- The review runs `spec_coverage.py --change <name>` (Decision 23). A scenario with no
  test and no manual check is a V# at CRITICAL (Decision 31).
- The review checks the code against the design principles (Decision 22).
- The builder writes the review results into the plan, under the change, and appends
  the coverage map as the change's `Tests:` entry.
- `/reviewer spec:<capability>` or `/reviewer spec:all` reviews the code against each
  requirement and scenario of `openspec/specs/`, and runs `spec_coverage.py --all`. The
  report has V#, G# and R# only, and no retro.

Checked: `~/.agents/skills/openspec-verify-change/SKILL.md:70` ("Each dimension can
have CRITICAL, WARNING, or SUGGESTION issues"); its steps 5 to 7 are Completeness,
Correctness and Coherence.

### Decision 12: A framework proposal becomes a GitHub issue after the owner approves it

- At review, the reviewer shows each framework P# to the owner, with the project's
  P#s: the target file, the change text and the evidence.
- The owner approves or declines each one. The reviewer opens a GitHub issue only for
  an approved P#: `gh issue create --repo Mitchell-Air2O/mvw-skills --label proposal`,
  with the ID `<project>/<change>/P#`, the target file, the change text and the
  evidence. So no proposal reaches the issue list without the owner's approval (owner,
  2026-12-11).
- The plan records each framework P# with the owner's answer, and the issue link when
  there is one.
- The owner plans the open issues later in mvw-skills. The change that implements one
  closes it.
- A project P# keeps today's flow: the owner picks it at review; a deferred one goes to
  the project's retro queue.
- The P# step no longer updates an installed plugin.

### Decision 13: Changes use the default `spec-driven` schema

- Each project keeps `schema: spec-driven` in `openspec/config.yaml`. A change folder
  looks like a plain OpenSpec change.
- The framework's rules for the artifacts live in the planner skill and in
  `plan_check.py` (Decision 18): "Decision N" with a `Checked:` or `Assumption:` line,
  the rejected alternatives under the decision that rejected them, and no `skip_specs`.
- The project owns `config.yaml` `context:` and `rules:`, for its own rules.
- This replaces the `mvw` schema fork that the owner accepted in round 2. The owner now
  wants the change folders in the default form, and the framework data in the plan
  (2026-12-11).

Checked: `schemas/spec-driven/templates/design.md:17` already asks for the alternatives
that each decision considered, so the default design template holds the rejected
alternatives.

### Decision 14: OpenSpec goes to project scope

- Each project runs `openspec init --scope project --tools claude,codex,gemini,cursor`.
  The OpenSpec skills then live in the project (`.agents/skills/openspec-*`, with a link
  or a copy in `.claude/skills/`) and reach team members through git.
- After an OpenSpec CLI upgrade, the owner runs `openspec update` in each project and
  commits.
- The planner's `compatibility:` frontmatter names the tested CLI version (2.3.x). The
  start check compares it (Decision 26).
- The builder removes the global OpenSpec skills in this plan: the nine links
  `~/.claude/skills/openspec*` and the nine folders `~/.agents/skills/openspec*`. No
  project uses them as its default (owner, 2026-12-11). The folder
  `~/.claude/skills/synced` does not belong to OpenSpec and stays.

Checked: `openspec/dist/core/shared/skill-links.d.ts:9`: a `user` spot ("an edited
copy, another link, extra files") is "kept", so `openspec update` keeps the mvw skill
folders. `python -c "import glob,os;..."` counts 9 entries `openspec*` in
`~/.claude/skills` and 9 in `~/.agents/skills`, with the same names, and each entry in
`~/.claude/skills` is a link. No `openspec*` entry exists under `~/.codex`, `~/.gemini`
or `~/.cursor`.

### Decision 15: Agent-neutral files, and the parts that only Claude reads

The owner wants no agent-specific skills or memory (2026-12-11). An agent-specific file
only points into the agent-neutral files, and the updates carry it.

- Memory: a project keeps its instructions and values in `AGENTS.md` only.
  - Codex and Cursor read `AGENTS.md`.
  - Claude Code reads it when the project has no `CLAUDE.md`. So a project deletes a
    `CLAUDE.md` that only imports `AGENTS.md`.
  - Gemini CLI reads it when `.gemini/settings.json` names it in `context.fileName`.
  - These are steps of each project's adoption (Decision 21, F2).
- Skills: one source, `skills/<name>/`. Its only agent-specific text is one short
  "In Claude Code" section and one "In other tools" section.
  - Claude Code loads project skills only from `.claude/skills/`. So `gh skill` writes a
    second copy there, from the same release (Decision 2). The copy has the same bytes.
  - OpenSpec does the same for its own skills: a link, or "a plain copy equal to the
    shared one (the no-link fallback)" (`openspec/dist/core/shared/skill-links.d.ts:6`).
  - When Claude Code reads `.agents/skills/`, the install command drops
    `--agent claude-code` (F4).
- Subagents: no `.claude/agents/` files. The prompt files are
  `skills/builder/agents/worker.md`, `skills/builder/agents/test-worker.md`,
  `skills/reviewer/agents/reviewer.md` and `skills/gopher/agents/gopher.md`. The skill
  passes the prompt file's text to a subagent, and sets the model and the effort in the
  call. In Claude Code, that is a `general-purpose` agent with the `model` and `effort`
  parameters.
- Hooks: the builder skill's frontmatter declares its two hooks under `hooks:`, so each
  update carries them. Claude Code registers them when the skill loads, for the rest of
  the conversation:
  - PreToolUse on `Bash|PowerShell`:
    `python3 "$CLAUDE_PROJECT_DIR/.agents/skills/builder/scripts/stash_guard.py"`;
  - PostToolUse on `Agent`:
    `python3 "$CLAUDE_PROJECT_DIR/.agents/skills/builder/scripts/context_report.py"`.
  - A project's `.claude/settings.json` holds no framework entry.
- Each script moves into the skill folder that runs it:
  - `skills/builder/scripts/stash_guard.py`, `skills/builder/scripts/context_report.py`;
  - `skills/reviewer/scripts/session_digest.py`;
  - `skills/planner/scripts/plan_check.py` (Decision 18);
  - `skills/testing/scripts/spec_coverage.py` (Decision 23).
- `plan_update.py` is deleted (Decision 3).

Assumption: Claude Code reads `AGENTS.md` when no `CLAUDE.md` exists (from v2.1.277),
and a SKILL.md `hooks:` key registers its hooks until the conversation ends. Source:
`code.claude.com/docs/en/memory.md` and `hooks.md`, read by a web-fetch agent, not by a
tool on this PC. `claude --version` prints 2.1.345. One bug report says that skill hooks
did not fire on Windows. The first build shows it. If they do not fire, the builder
reports it, and the owner adds the two hooks to the project's `.claude/settings.json`.

Assumption: a hook that the builder skill registers also fires for the tool calls of
the builder's workers. The first build shows it. The worker prompt also forbids a stash
with no message.

Assumption: Codex, Gemini CLI and Cursor ignore the `hooks:` key. Claude Code ignores
unknown keys by its docs, and the other tools are not checked. The first project
adoption shows it.

### Decision 16: The gopher

- `skills/gopher/SKILL.md` is a read-only research procedure. Its prompt file is
  `skills/gopher/agents/gopher.md`. The caller runs it on Haiku at effort low, with
  Bash, Grep, Glob and Read.
- The caller sends one question and the form of the answer (a list of `file:line`, a
  yes or no with its evidence, a call graph). The gopher returns only pointers and
  facts. It quotes only the lines that prove a fact. No fixed line limit.
- The gopher searches with `rg` (`-n`, `-l`, `--type`, a bounded `-C`) and reads line
  ranges, never a whole large file.
- Callers: the builder before each brief; a worker; the planner, in place of Explore;
  the reviewer.
- A worker searches itself when it knows the file and the function, or when one `rg`
  and one ranged read answer the question. It calls a gopher when the answer needs more
  than about three searches or reads in places that it does not know.
- A gopher's answer stays in the context of the session that asked for it. The plan
  records no gopher answers (owner, 2026-12-11).
- The start check (Decision 26) reports a missing `rg`. The README names
  `winget install BurntSushi.ripgrep.MSVC`.

Checked: `python -c "import shutil;print(shutil.which('rg'))"` prints the winget
install `...\BurntSushi.ripgrep.MSVC_...\ripgrep-16.0.0-x86_64-pc-windows-msvc\rg.EXE`
on 2026-12-11. On 2026-12-10, PowerShell `Get-Command rg` found nothing, so the install
is new on this PC, and another PC can lack it.

Assumption: a Claude Code subagent can start a subagent, up to three layers below the
session. Source: the docs page `code.claude.com/docs/en/sub-agents.md`, read by a
claude-code-guide agent, not by a tool on this PC. The first worker that calls a gopher
proves it.

Assumption: one gopher call costs about 10k to 15k tokens on Haiku. The first build
measures it, and the retro corrects the number in the worker prompt.

### Decision 17: Repository layout, and the plugin goes away

- The skills move to `skills/<name>/` at the repository root: planner, builder,
  reviewer, gopher, design-principles and testing.
- `.claude-plugin/marketplace.json`, `plugins/workflow/.claude-plugin/plugin.json`,
  `plugins/workflow/hooks/hooks.json` and the `plugins/` folder are deleted.
- In mvw-skills itself, `gh skill install . --from-local` writes the installed copies
  to `.agents/skills/` and `.claude/skills/`. They are build output of `skills/`, so
  `.gitignore` excludes them. It keeps the OpenSpec skills, which `openspec init`
  writes there. (Planner decision.)
- No backward compatibility. No project has adopted the framework on OpenSpec, and each
  project adopts before its next work (owner, 2026-12-11; F2). Until a project adopts,
  its `.claude/settings.json` names a plugin that no marketplace lists.

Checked: in the scratch `git init` repository of Decision 2, a plain `gh skill install`
listed only the skill under `skills/`. With `--allow-hidden-dirs` it also listed a copy
under `.claude/skills/`, so the installed copies in mvw-skills do not reach a project.

### Decision 18: `plan_check.py` checks the plan and its changes

`skills/planner/scripts/plan_check.py <plan>` replaces today's `plan_check.py`. It looks
for each change folder in the current checkout, then in the main checkout. It prints
each failure and exits 1 on any:

- a plan whose status block (the `**Status:**` line, the changes table and the
  `**Next step:**` line) is not right under the title;
- a change in the changes table with no folder in `openspec/changes/<name>/` and no
  folder `openspec/changes/archive/*-<name>/`;
- a dependency on a change that is not earlier in the plan; a change with no group;
- a group of more than one change whose entry in `## Changes` names no flow test and
  gives no reason for none (Decision 30);
- a task ID in the `tasks.md` of an open change with no build entry in the plan; a build
  entry that names no task of its change; a build entry with no `Files:`, no
  `Requirement:` or no `Behavior change:`;
- a checkbox line in `tasks.md` that does not say how to verify its task (no word
  "verify");
- a task group in `tasks.md` whose test task (a build entry with `Scenarios:`) does not
  come before the group's other tasks (Decision 28);
- a scenario under an ADDED or MODIFIED requirement of an open change that no
  `Scenarios:` field and no `Manual checks:` line of that change names, or a name in
  those fields that no delta holds (Decision 31);
- two scenarios with the same name in one capability (Decision 23);
- a requirement in the deltas of an open change that the change's `Specs:` line does not
  name, or a name in that line that no delta holds;
- a `Checked:` block in the plan or in a `design.md` that names no command and no
  `file:line`. The command list adds `rg`, `openspec`, `cmp`, `ls`, `gh`, `pytest` and
  `python3` to today's `grep`, `git`, `pio` and `python` (today `\bpython\b` does not
  match `python3`);
- `skip_specs` in the `.openspec.yaml` of a change;
- a failure of `openspec validate <name> --strict` on an open change.

It also prints a note, not a failure, for two changes of the plan whose deltas name the
same requirement. The owner then checks that the later delta holds the earlier one's
text.

The planner runs it before it asks for approval. The builder runs it at its start step
and when it starts each change.

Checked: `plugins/workflow/scripts/plan_check.py:20`: `EVIDENCE_RE` accepts only
`grep|git|pio|python` or `.\w+:\d+`.

### Decision 19: The framework's own specs live in mvw-skills

- mvw-skills runs `openspec init --scope project` and keeps `schema: spec-driven`.
- This plan writes the baseline specs of the framework directly into
  `openspec/specs/`, because the change format does not exist until this plan lands:
  `workflow/planner`, `workflow/builder`, `workflow/reviewer`, `workflow/gopher`,
  `workflow/testing` and `distribution/skill-install`. `workflow/planner` holds the plan
  format of Decision 6. Later framework changes amend them as normal changes.
- The specs come before the tests and the skills in this plan (task 3), so that each
  test can name its scenario (Decision 34).
- The root `GitHub/openspec/` folder is deleted. The root `GitHub/AGENTS.md` loses its
  line about that folder.

Checked: `find ../openspec -type f` lists only `config.yaml`,
`changes/archive/.gitkeep` and `specs/.gitkeep`. `git -C .. rev-parse --show-toplevel`
prints "fatal: not a git repository", so git cannot undo the delete. The folder holds
no content of value.

### Decision 20: The owner's global instructions

The builder edits `~/.claude/CLAUDE.md` in place:

- `## Plans` gets this text. The owner approves it with this plan. It replaces the text
  that the owner approved in round 3, because plans now sit above the changes:

  > Plan work of more than about three steps with the planner skill. A plan is
  > `plans/<NAME>_PLAN.md`. It ties one or more OpenSpec changes together: their order,
  > their dependencies, the changes that must merge together, and the build data for
  > the builder and the workers. Each change is one folder `openspec/changes/<name>/`
  > and one branch, in the default OpenSpec form. Every change carries a spec delta.
  > Never set `skip_specs`. The planner writes the plan and the change folders in the
  > main checkout. The builder commits the plan with the first change, and each change
  > folder as the first commit of its branch. The tests and the implementation follow.
  > List the open decisions first, in one block, and stop. I answer them. Then write
  > the plan and the changes. Revise them when I correct them. Each change's
  > `design.md` states each decision with a `Checked:` or `Assumption:` line, and each
  > rejected alternative with the reason. Each task in `tasks.md` is one checkbox line
  > that says how to verify it. Each scenario has a test, written first by its own
  > worker, or a manual check. A scenario with neither blocks the archive until I
  > approve it. The plan names, for each task, its files, its requirement and its
  > behavior change. The builder groups the tasks into stages. The plan is the full
  > history of the work: append each entry, and never rewrite one. Keep the plan
  > current: mark each stage done when it lands, and write the next step. A new session
  > must be able to resume from the plan alone. A done plan moves to `plans/archive/`.

- `## Verification` gets one line after its first sentence: "Exception: in a builder
  session, run the tests that the plan names: the change's tests at each stage, and the
  full suite and the flow test at each group check."
- `## Audits` names V#, G#, R#, F# and P#, each with a verify severity, in place of
  D#, R#, C#, F# and P#.
- `## Logic flows`: the line "A plan file: a Mermaid flowchart" becomes "A plan file or
  a `design.md`: a Mermaid flowchart".

A running session keeps the text that it loaded. The change applies from the next
session.

### Decision 21: The README

The README describes mvw-skills as an Agent Skills framework on top of OpenSpec: the
skills, the plan, the gopher, the tests, the install command and the releases. It gives
these steps:

- Once per PC: install `gh` 2.95 or later, the OpenSpec CLI at the tested version
  (`npm install -g @fission-ai/openspec@2.3.0`), `rg`
  (`winget install BurntSushi.ripgrep.MSVC`) and Python 3.
- Once per project:
  - run `openspec init --scope project --tools claude,codex,gemini,cursor`;
  - run the install command of Decision 2;
  - in `AGENTS.md`, fill the values table: the test guide (Decision 32), the change
    folder `openspec/changes/`, and plans tracked in `plans/`;
  - delete a `CLAUDE.md` that only imports `AGENTS.md`; for Gemini CLI, name
    `AGENTS.md` in `context.fileName` of `.gemini/settings.json` (Decision 15);
  - for a project on the old plugin, run
    `claude plugin uninstall workflow@mvw-skills --scope project`, and delete the
    plugin's `enabledPlugins` and `extraKnownMarketplaces` entries from
    `.claude/settings.json`;
  - commit.
- To update: run the install command again, and commit.
- To work on mvw-skills: `python -m pip install -r requirements-dev.txt`,
  `python -m pytest`, and `gh skill install . --from-local --all --force` with the four
  agents.

### Decision 22: Design principles

The planner designs with the principles. The reviewer checks that the code follows
them, or that `design.md` gives the reason for each break (owner, 2026-12-11, after the
first approval).

- `skills/design-principles/SKILL.md` holds the general part of
  `Airwell-Controller/docs/DESIGN_PRINCIPLES.md`: the 12 principles, each with its
  problem, principle, "How to apply it" and "Where it does not apply", and the rule for
  a recorded break. It holds no firmware illustrations and no Airwell links. It is a
  skill of its own, not a file of the reviewer, because the planner, the builder, the
  worker and the reviewer all read it. Its description also loads it for design work
  outside a plan. (Planner decision on the place.)
- It ships with the other skills (Decision 2).
- Each project states its own version as `openspec/specs/conventions/design-principles/`
  in a baseline session (Decision 8). Its illustrations become scenarios.
- Readers:
  - The planner reads the principles before it designs a change. Each decision in
    `design.md` names the principles that it applies. A decision that breaks a
    principle names the principle and gives the reason.
  - The builder names in each brief the principles that the stage touches.
  - The worker reads those principles before it edits.
  - The reviewer checks the code against the principles. A break with no reason in
    `design.md` is a V# against the capability. A break with a reason is not a
    finding, unless the reason does not hold for the code as built.

Checked: `python -c "import filecmp;..."` with `shallow=False` on each file of
`possible helpful agent files/` against `../Airwell-Controller/docs/` prints
`True True` (DESIGN_PRINCIPLES.md, HOW_TO_TEST.md). `grep -n "^## "` on
`DESIGN_PRINCIPLES.md` lists "Design for test" and "Prove the decision without the
plant" among the principles.

### Decision 23: Each test names the scenario that it proves

The owner chose a link in the code (2026-12-11, question 5).

- Each automated test carries one tag line per scenario that it proves, in a comment
  right above the test: `spec: <capability> / <Scenario name>`. For example:
  `# spec: workflow/planner / Plan check fails on a missing build entry`. The link
  lives in the code, so it outlasts the plan, and `rg` finds it.
- The tests are grouped by spec: one test file, or one suite folder, per capability,
  and one test per scenario. The project's test guide names the path pattern
  (Decision 32).
- A scenario name is unique in its capability. `plan_check.py` fails a duplicate
  (Decision 18).
- `skills/testing/scripts/spec_coverage.py`:
  - `--change <name>` reads the scenarios under the ADDED and MODIFIED requirements of
    the change's delta specs. `--all` reads every scenario of `openspec/specs/`.
  - It searches the test paths that the project's test guide names for tags. With no
    path, it searches the repository except `openspec/`, `plans/`, `.agents/` and
    `.claude/`.
  - It prints each scenario with its tests and its manual checks (Decision 29).
  - It exits 1 on a scenario with neither, and on a tag that names no scenario (for
    example after a rename).
- The plan holds the map of the tests (owner, 2026-12-11). The planned map is the
  `Scenarios:` field of each test task's build entry. The actual map is the output of
  `spec_coverage.py`, which the builder appends under the change at review as its
  `Tests:` entry.

Checked: `schemas/spec-driven/schema.yaml:160`: "Specs should be testable - each
scenario is a potential test case." `openspec-verify-change/SKILL.md:138` checks "if
tests exist covering the scenario", and reports a WARNING when none does.

### Decision 24: The staging folder is deleted

After task 12 lands, the builder deletes `possible helpful agent files/`. The originals
stay in `Airwell-Controller/docs/`. The folder is untracked (`git status --short` lists
it as `??`).

The owner confirmed this on 2026-12-11: a session takes its context from the code
itself, not from a guide. If the code is too unwieldy to be its own context, its
comments are likely too long. So the reviewer reports a comment that hides the code
it explains (long, or a restatement of the code) as a V# against
`conventions/code-comments`. (Planner decision on the finding.)

### Decision 25: Each project adopts in its own plan

This plan changes mvw-skills, `~/.claude/CLAUDE.md`, the root `GitHub/AGENTS.md`, the
root `GitHub/openspec/` folder, the three junctions in `~/.agents/skills/` and the
global OpenSpec skills. It does not change Airwell-Controller or airwell - app. Each one
adopts in its own plan, made with the new planner, before its next work (F2).

Checked: `python -c "import os;print(sorted(os.listdir(...)))"` on both `plans/`
folders prints `['.claude', 'README.md', 'archive', 'bench', 'proposals', 'reference',
'research']` (Airwell-Controller) and `['README.md', 'archive']` (airwell - app). No
`*_PLAN.md` is at the top level, so no active plan needs the old format.

### Decision 26: The skills check their version and their tools at start

This replaces the plugin update step (planner section 1, builder start step 9). It is a
planner decision; the owner did not state it.

- The planner and the builder run `gh skill update --dry-run` at start. If a newer
  release exists, they tell the owner and go on. The owner runs the install command
  (Decision 2) and commits.
- They check the tools that the planner's `compatibility:` frontmatter names: the
  OpenSpec CLI version (`openspec --version`, 2.3.x), `rg`, `gh` and Python 3. A missing
  tool stops the session with the install step from the README. A different OpenSpec
  version does not stop it; they tell the owner.

Checked: in the scratch `git init` repository of Decision 2, `gh skill update
--dry-run` printed "All skills are up to date", and a notice for each skill with no
GitHub metadata. Those were the nine global OpenSpec skills, which task 15 removes.

### Decision 27: The builder compacts, and does not hand off

The owner decided this (2026-12-11): the builder is now an overseer, not an
implementer, so compaction keeps enough of its context.

- The builder keeps one session for the whole plan. When its context fills, the
  session compacts. Two rules of today go away: the hand-off at about 300k tokens
  (builder `SKILL.md:230`) and the hand-off before each fix round (builder
  `SKILL.md:260`).
- The builder writes each result into the plan when it happens: a deviation, an error,
  a finding, an owner answer, a stage that lands. So a compaction loses no result.
  After a compaction, the builder reads the plan's status block and the section of the
  active change again before the next stage.
- A new builder session is still possible: in a tool that cannot compact, or when the
  owner resumes after the old session ended. It finds the plan by Decision 3. If the
  plan's branch is checked out in another worktree with no uncommitted changes, it
  frees the branch there with `git -C <that worktree> switch --detach` and checks it
  out in its own worktree. If that worktree has uncommitted changes, it stops and asks
  the owner.

Checked: in a scratch repository, `git switch feat` in a second worktree prints "fatal:
'feat' is already used by worktree at ...". After `git switch --detach` in the first
worktree, the same command prints "Switched to branch 'feat'". Builder `SKILL.md:345`:
`archive_session` "also removes the session's worktree", so a new builder that shares
the old worktree loses it when the owner archives the old session.

Assumption: Claude Code compacts a session by itself when its context nears the
window limit. The first long build shows it.

### Decision 28: Tests first, by a test worker

The owner chose a separate test worker (2026-12-11, question 6).

- Stage 1 of each change is its test stage. A test worker writes the tests of every new
  or changed scenario of the change, and the flow test when the change holds one
  (Decision 30). It works from the delta specs, `design.md`, the testing skill and the
  project's test guide. It writes no product code.
- It runs the new tests, and shows that each one fails, or does not build because an
  interface that `design.md` names does not exist yet. A new test that passes before
  the code changes means that the behavior is not new, or that the test is wrong. The
  test worker reports it, and the builder records it as a deviation.
- The implementation workers then make the tests pass. They never edit a test file. A
  worker that finds a test wrong stops and reports a deviation. The builder decides,
  and asks the owner when the spec is wrong.
- In `tasks.md`, the test task of each group comes first, for example
  `- [ ] 1.1 Write the tests of "Retry after a timeout"; verify each new test fails`.
  Each group still lands its own tests, by OpenSpec's rule. The test stage makes the
  test tasks of all groups of the change.
- The test worker runs at Sonnet, effort medium, unless the stage table of the builder
  says otherwise. (Planner decision.)

Reason: a worker that writes both the code and its tests can write tests that mirror
the code, or weaken a test until it passes.

Checked: `schemas/spec-driven/schema.yaml:231`: "Each task group MUST land the tests
and documentation its own work calls for."

### Decision 29: Manual checks, and specs with no test references

- A scenario that only the machine, or a person, can prove gets a manual check: a step
  in the manual check document that the project's test guide names, with the same
  `spec:` tag line. `spec_coverage.py` reports it as `manual`.
- The plan lists the manual checks of a change on its `Manual checks:` line. They stay
  open hardware checks. The change archives without them, and the merge commit names
  them, by the owner's commit rule. When the owner runs one, the builder appends the
  result under the change, dated.
- A spec file holds no reference to a test or a manual check (owner question 7, planner
  answer). A spec states what the system does. The link goes from the test or the check
  to its scenario. So `spec_coverage.py` shows, for each scenario, what proves it, and
  the spec keeps the default OpenSpec form.

### Decision 30: When tests run, and a flow test for each merge group

- In a builder session, the tests are part of the verify step:
  - each worker runs the tests of its change, and the tests of each capability that its
    files touch, at each stage;
  - the builder runs the full suite and the group's flow test at the group check,
    before the merge (Decision 4).
- Outside a builder session, the owner's rule "compile only" stays. Decision 20 adds
  the exception to the owner's global instructions.
- A merge group of more than one change gets a flow test: one test that drives one path
  through all the changes of the group and shows that they work together (owner,
  2026-12-11).
  - The planner writes the flow's scenario into the delta of the group's last change,
    because only then do all its parts exist.
  - It names the flow test under the group in `## Changes`.
  - The test worker of that change writes it first, like any test.
  - If a group needs no flow test, `## Changes` gives the reason. `plan_check.py` fails
    a group with neither (Decision 18).

### Decision 31: A scenario with no test blocks the archive

- A scenario under an ADDED or MODIFIED requirement with no test and no manual check is
  a V# at CRITICAL. The builder does not archive the change while it is open.
- Only the owner can let such a scenario pass. The plan records the owner's dated
  answer, with the scenario and the reason. Nothing passes without it (owner,
  2026-12-11).
- A tag that names no scenario is a V# at WARNING.

### Decision 32: Each project has a test guide file

The owner asked for a test file (2026-12-11, question 10). This reverses the decline of
round 4.

- Each project keeps one test guide file. Its `AGENTS.md` values table names it in a
  "Test guide" row. Airwell's is `docs/HOW_TO_TEST.md`.
- The testing skill gives the sections that the guide holds:
  - `## Commands`: the build, the tests of one capability, the full suite and the flow
    tests;
  - the test levels in order, for example the PC, then the machine;
  - the test paths, and their pattern of one file or folder per capability;
  - the manual check document.
- The planner and the builder take the commands from the guide. If the guide lacks a
  section, the planner asks the owner.

### Decision 33: The testing skill

- `skills/testing/SKILL.md` holds the framework's test rules. The planner, the test
  worker, the worker and the reviewer read it. Its description also loads it for test
  work outside a plan.
- The rules:
  - one test per scenario, with its tag (Decision 23);
  - the WHEN clauses set up and act, and the THEN clauses are the asserts;
  - assert what a caller sees, never a private field (the principle "Design for test");
  - no sleep, no network, no order between tests and no state shared between tests;
  - a defect fix starts with the failing test of its new scenario (Decision 7);
  - tests first, and the limits of the test worker (Decision 28);
  - prove a change at the first level that can prove it. The levels come from the
    project's test guide. For Airwell today: the PC, then the machine. A board level
    comes when a board test setup exists (owner, 2026-12-11);
  - flow tests (Decision 30) and manual checks (Decision 29);
  - the template of the test guide (Decision 32).
- It holds `scripts/spec_coverage.py` (Decision 23).
- The general part of `HOW_TO_TEST.md` goes into it. The Airwell commands stay in
  Airwell.

### Decision 34: The framework's own tests

- mvw-skills tests its scripts with pytest in `tests/` (owner, 2026-12-11).
  `requirements-dev.txt` pins the pytest version that the builder installs.
- The tests follow Decision 23: one folder per capability, for example
  `tests/workflow/planner/`, and each test carries the tag of its scenario in the
  framework's specs (Decision 19).
- A scenario that only the behavior of a skill text proves, for example "the builder
  compacts and does not hand off", gets a manual check in `tests/MANUAL_CHECKS.md`. The
  first real use proves it.
- `tests/README.md` is the test guide of mvw-skills. The new `AGENTS.md` of mvw-skills
  names it, with the values of Decision 1.

Checked: `python -m pytest --version` prints "No module named pytest", so the builder
installs it.

## Rejected alternatives

- **Global junctions from one clone to every agent's skill folder.** One version on this
  PC with no copies. Rejected: team members on other PCs get nothing from git, and the
  owner wants standalone projects (round 2, answer 2).
- **The Claude plugin at user scope.** Rejected: it serves Claude only, and its cache
  version can differ from the junctions for other tools.
- **A sync script that copies the skills from a clone of mvw-skills into each project.**
  Approved first, then rejected by the owner (2026-12-11): the framework must install
  and update by a pull from git, like any other framework, with no clone on the PC.
- **Each agent's own plugin or extension from GitHub** (the Claude marketplace, a Codex
  plugin, a Gemini extension, a Cursor plugin). Rejected: each installs per user, not
  into the project, and the framework would keep four manifests.
- **A git submodule in each project.** Rejected: the skill folders would need links, and
  `git -C ../Airwell-Controller config core.symlinks` prints `false`, so a link checks
  out as a text file.
- **Thin Claude wrappers in `.claude/skills/` that point into `.agents/skills/`.**
  Rejected: `gh skill` cannot carry them. With `--allow-hidden-dirs` it lists the
  wrapper and the skill under one name, and an install of the wrapper by its path
  failed in the scratch test. A wrapper would need a sync script again.
- **Claude agent files `.claude/agents/mvw-*`.** Rejected by the owner (2026-12-11): no
  agent-specific files. The model and the effort go in each subagent call.
- **A `CLAUDE.md` in each project.** Rejected by the owner (2026-12-11): the memory is
  `AGENTS.md` only.
- **A `PROPOSALS.md` queue in mvw-skills.** Rejected: a project PC has no clone of
  mvw-skills. Framework proposals become GitHub issues, and only after the owner
  approves each one (owner, 2026-12-11).
- **The link from a scenario to its test only in the plan.** Rejected: the link ends
  when the plan is archived, and a renamed test breaks it with no warning. The plan
  holds the map in addition to the tags.
- **The same worker writes the tests and the code.** Rejected by the owner
  (2026-12-11): its tests can mirror its code.
- **A manual-check mark in the spec file.** Rejected: a spec states behavior only, and
  the default OpenSpec form stays (Decision 29).
- **A missing test as a WARNING, as OpenSpec rates it.** Rejected by the owner
  (2026-12-11): a missing test never passes without the owner's approval.
- **The test values as rows of `AGENTS.md` or in `config.yaml` `context:`.** Rejected
  by the owner (2026-12-11): each project has a test guide file.
- **Baseline specs with no tests.** Rejected: Decision 31 blocks the archive of a
  scenario with no test.
- **Python's `unittest` for the framework's tests.** Rejected by the owner
  (2026-12-11): pytest can be installed.
- **No plan; each change names its dependencies in `proposal.md`.** Rejected by the
  owner (2026-12-11): no one place holds the order, the merge groups and the build
  data, so the work cannot resume from one file.
- **Build data in each change's `tasks.md`.** Rejected by the owner (2026-12-11): the
  change folders stay in the default OpenSpec form.
- **No `tasks.md`, with a custom schema.** Rejected by the owner (2026-12-11): OpenSpec
  stays as close to its default as possible. OpenSpec would show no task progress, and
  the schema must follow each upgrade.
- **No `tasks.md`, with `spec-driven`.** Rejected: the apply phase requires `tasks`
  (`schemas/spec-driven/schema.yaml:269`), and the archive skill stops at each
  incomplete artifact to ask for a confirmation
  (`openspec-archive-change/SKILL.md:86`).
- **The verify step in the plan's build entry.** Rejected: OpenSpec's own rule puts it
  in the task's checkbox line (`schemas/spec-driven/schema.yaml:226`).
- **A hand-off to a new builder before each fix round.** Rejected by the owner
  (2026-12-11): the builder keeps one session for the plan.
- **A hand-off to a new builder at a context limit (about 300k tokens).** Rejected by the
  owner (2026-12-11): the builder is an overseer now, so it compacts and goes on.
- **Gopher answers recorded in the plan for later sessions.** Rejected by the owner
  (2026-12-11): the plan is not the memory of the sessions, and the context of the
  session that asked is enough.
- **A new builder that shares the old builder's worktree.** Rejected: archiving the old
  session deletes that worktree (Decision 27).
- **A project-local `mvw` schema.** Rejected (2026-12-11): the change folders stay in the
  default form, and a fork must follow each upgrade of `spec-driven` through
  experimental commands.
- **Plans outside git.** Rejected by the owner (2026-12-11): no change happens without
  its plan in git.
- **Each change merges alone and leaves `main` valid.** Rejected by the owner
  (2026-12-11): a change can leave a test broken until a later change of its group
  lands.
- **One builder session per change.** Rejected by the owner (2026-12-11): the builder
  runs the plan, and the workers make the changes.
- **A Mermaid graph in every plan.** Rejected by the owner (2026-12-11): only when the
  flow needs one.
- **All change folders in the first commit of the plan's first branch.** Rejected: each
  change's folder is the first commit of its own branch (owner, round 2, answer 5, and
  2026-12-11).
- **A plan branch that each change branch merges into.** Rejected (planner decision):
  one more branch, and `main` gets the whole plan at once instead of one group at a
  time.
- **The planner creates the branches and makes the first commits.** Rejected: the
  builder owns the branches and the worktree. The planner stays read-only for git.
- **The planner calls `openspec-propose`.** Rejected: that skill writes every artifact
  in one pass, with no grill.
- **The builder calls `openspec-apply-change`.** Rejected: that skill makes every task
  itself, so the workers and the stage sizing would be lost.
- **`skip_specs` for a change with no behavior change.** Rejected by the owner: every
  change carries a spec delta (round 2, answer 6).
- **"Touch it, spec it" as the only path to full coverage.** Rejected by the owner, who
  runs baseline sessions (round 2, answer 7).
- **A `config.yaml` block for the framework.** Rejected: the project owns that file.
- **The `openspec archive` CLI for the spec merge.** Rejected: OpenSpec puts its CLI
  merge in maintenance mode and tells agents to use the archive skill.
- **Framework P#s applied in the session that found them.** Rejected by the owner: they
  go to the owner for approval, then to an issue (round 2, answer 8, and 2026-12-11).
- **A fixed 40-line limit on a gopher answer.** Rejected by the owner as arbitrary. The
  caller names the form of the answer.
- **Keep the global OpenSpec skills and the cached plugin until each project adopts.**
  Rejected by the owner (2026-12-11): no backward compatibility is needed.
- **The design principles as a file of the reviewer only.** Rejected by the owner
  (2026-12-11): the planner designs with them, so the reviewer only checks them.

## Open follow-ups

- F1: Plans that span repositories (`airwell-shared/plans`) stay outside OpenSpec.
  OpenSpec stores can hold them later.
- F2: Airwell-Controller and airwell - app adopt by the README steps, each in its own
  plan, before their next work.
- F3: Build independent changes of one plan at the same time, each in its own worktree.
  Today the builder builds them in plan order in one worktree.
- F4: When Claude Code reads `.agents/skills/`, drop `--agent claude-code` from the
  install command and delete the `.claude/skills/` copies.
- F5: The owner's global instructions live in `~/.claude/CLAUDE.md`, which only Claude
  reads. Codex, Gemini and Cursor read other files. Agent-neutral global instructions
  need their own plan.
- F6: The skills address "the owner" and use STE. A public framework may want both as
  project values.
- F7: The stash guard and the context report run only in Claude Code. Codex, Gemini and
  Cursor have their own hook systems.

## Flow of a plan

```mermaid
flowchart TD
  A[Owner runs /planner] --> B[Planner: read AGENTS.md and the test guide; version and tool check]
  B --> C{openspec root?}
  C -- no --> C1[Ask owner, then openspec init]
  C1 --> D
  C -- yes --> D[Grill rounds with the design principles; gophers fetch facts]
  D --> E[Split the work into changes; order; merge groups; flow tests]
  E --> F[Write each change folder via the openspec CLI, then the plan]
  F --> G[plan_check.py]
  G --> H{Owner approves?}
  H -- corrections --> F
  H -- yes --> I[One builder card for the plan]
  I --> J[Builder: worktree; move the plan in]
  J --> K[Next change: branch from main or from the change before it;\nmove the folder in; plan_check; first commit]
  K --> K1[Test stage: the test worker writes the tests; each new test fails]
  K1 --> L[Implementation stages: gophers, brief, worker, tests pass, check the diff, tick boxes, commit]
  L --> M[Reviewer: verify checks, spec_coverage, principles; V/G/R/F/P into the plan]
  M --> N{Fixes, or a scenario with no test?}
  N -- yes --> L
  N -- no --> O[Archive: sync the specs; validate --specs; commit]
  O --> P{Last change of its group?}
  P -- no --> K
  P -- yes --> Q[Group check: build, full suite, flow test]
  Q --> Q0{Last group of the plan?}
  Q0 -- yes --> Q1[Move the plan to plans/archive/; commit]
  Q1 --> R
  Q0 -- no --> R[Merge the group's branches in order]
  R --> S{Change left?}
  S -- yes --> K
  S -- no --> T[Clean up: worktree, branches, sessions]
```

## Sessions

Sessions: f4db8d89-7887-4b8e-86db-68fdb1cb894d (planner; resumed from
ef9fde20-5ae0-44d4-b822-7f11f5919a7e); 1d2633c3-2738-4871-9e08-14901510bf1e
(builder).

## Tasks

This plan predates the change format, so its tasks use the old plan form. The test
rules still apply: task 5 is a test stage, and a test worker makes it (Decision 28).

### Task 1: Initialize OpenSpec in mvw-skills

- Goal: mvw-skills has `openspec/` at project scope with `schema: spec-driven`.
- Files: `openspec/config.yaml`, and the skill and command files that `openspec init`
  writes (`.agents/skills/openspec-*` and the tool folders).
- Read: Decisions 13, 14, 19.
- Steps: run `openspec init --scope project --tools claude,codex,gemini,cursor`. Keep
  `schema: spec-driven`.
- Depends on: none.
- Behavior change: yes (OpenSpec works in mvw-skills).
- Verify: `openspec list --json` prints a `root` that is not null;
  `rg -n "^schema: spec-driven" openspec/config.yaml` finds one line;
  `openspec schema which spec-driven` prints `Source: package`.

### Task 2: Move the layout and remove the plugin

- Goal: the layout of Decisions 15 and 17.
- Files: `git mv plugins/workflow/skills/* skills/`; move the scripts to the paths of
  Decision 15; move `plugins/workflow/agents/worker.md` to
  `skills/builder/agents/worker.md` and `plugins/workflow/agents/reviewer.md` to
  `skills/reviewer/agents/reviewer.md`; delete `plugins/workflow/scripts/plan_update.py`,
  `scripts/link_skills.py`, `plugins/` and `.claude-plugin/`; remove the junctions
  `~/.agents/skills/{builder,planner,reviewer}` with `cmd /c rmdir`.
- Read: Decisions 2, 15, 17.
- Depends on: none.
- Behavior change: yes (the plugin is gone).
- Verify: `git ls-files plugins .claude-plugin scripts/link_skills.py` prints nothing;
  `ls skills/*/SKILL.md` lists builder, planner and reviewer; `ls ~/.agents/skills`
  lists no builder, planner or reviewer; `python3 -m py_compile skills/*/scripts/*.py`
  passes.

### Task 3: Write the framework's specs

- Goal: Decision 19. Each requirement has at least one scenario, from the decisions of
  this plan. Each scenario name is unique in its capability.
- Files: `openspec/specs/workflow/planner/spec.md`, `workflow/builder/spec.md`,
  `workflow/reviewer/spec.md`, `workflow/gopher/spec.md`, `workflow/testing/spec.md`,
  `distribution/skill-install/spec.md`.
- Read: Decisions 2 to 34.
- Depends on: 1.
- Behavior change: none (specs of the behavior that tasks 5 to 12 make).
- Verify: `openspec list --specs` lists the six capabilities;
  `openspec validate --specs --strict` passes.

### Task 4: Set up the framework's tests and its `AGENTS.md`

- Goal: Decisions 1, 17, 32 and 34.
- Files: `requirements-dev.txt` (pytest, pinned at the version that installs);
  `tests/README.md` (the test guide, with the sections of Decision 32);
  `tests/MANUAL_CHECKS.md` (header only); `AGENTS.md` (the values of Decision 1 and the
  "Test guide" row); `.gitignore` (the installed copies of Decision 17, not the
  OpenSpec skills). Run `python -m pip install -r requirements-dev.txt`.
- Read: Decisions 1, 17, 32, 34.
- Depends on: 3.
- Behavior change: yes (agent instructions for mvw-skills).
- Verify: `python -m pytest --version` prints a version;
  `rg -n "Test guide" AGENTS.md` finds the row; `rg -n "^## Commands" tests/README.md`
  finds the section; `git check-ignore .claude/skills/planner/SKILL.md` prints the path,
  and `git check-ignore .claude/skills/openspec-propose/SKILL.md` prints nothing.

### Task 5: Write the tests first

- Goal: Decisions 23, 28 and 34. One tagged test per scenario of the scripts:
  `plan_check.py` (Decision 18), `spec_coverage.py` (Decision 23), `stash_guard.py`,
  `context_report.py` and `session_digest.py`. One tagged manual check in
  `tests/MANUAL_CHECKS.md` for each scenario that only a skill text proves.
- Files: `tests/workflow/planner/test_plan_check.py`,
  `tests/workflow/testing/test_spec_coverage.py`,
  `tests/workflow/builder/test_stash_guard.py`,
  `tests/workflow/builder/test_context_report.py`,
  `tests/workflow/reviewer/test_session_digest.py`, `tests/MANUAL_CHECKS.md`.
- Read: the specs of task 3; Decisions 18, 23, 28; the docstrings of the three
  existing scripts. The fixtures of `test_plan_check.py` make a scratch repository in
  pytest's `tmp_path`, with `openspec init` and `openspec new change`, and cover each
  failure of Decision 18.
- Depends on: 2, 3, 4.
- Behavior change: no (tests only).
- Verify: `python -m pytest tests/workflow/builder tests/workflow/reviewer` passes (they
  pin what the existing scripts do now);
  `python -m pytest tests/workflow/planner tests/workflow/testing` fails, and each
  failure is an assert or a missing script, not a fixture error;
  `rg -c "spec: " tests` counts at least one tag in each test file.

### Task 6: Write the testing skill and `spec_coverage.py`

- Goal: Decisions 23, 29, 31, 32 and 33.
- Files: `skills/testing/SKILL.md`, `skills/testing/scripts/spec_coverage.py`.
- Read: Decisions 23, 28 to 33; `possible helpful agent files/HOW_TO_TEST.md`.
- Depends on: 5.
- Behavior change: yes (new skill and script).
- Verify: `python -m pytest tests/workflow/testing` passes;
  `rg -n "^name: testing" skills/testing/SKILL.md` finds one line;
  `rg -n -i "pio |platformio|compressor|Airwell" skills/testing` prints nothing.

### Task 7: Rewrite `plan_check.py`

- Goal: the checks of Decision 18.
- Files: `skills/planner/scripts/plan_check.py` (moved there by task 2).
- Read: Decisions 4, 6, 7, 18, 23, 28, 30, 31; the current script.
- Depends on: 5.
- Behavior change: yes.
- Verify: `python -m pytest tests/workflow/planner` passes.

### Task 8: Write the gopher skill

- Goal: the gopher of Decision 16.
- Files: `skills/gopher/SKILL.md`, `skills/gopher/agents/gopher.md`.
- Read: Decision 16; the Agent Skills frontmatter of `skills/planner/SKILL.md`.
- Depends on: 2.
- Behavior change: yes (new skill).
- Verify: `rg -n "^name: gopher" skills/gopher/SKILL.md` finds one line;
  `rg -n "\brg\b" skills/gopher/SKILL.md` finds the search rules;
  `rg -n "40 lines" skills/gopher` prints nothing.

### Task 9: Write the design-principles skill

- Goal: Decision 22.
- Files: `skills/design-principles/SKILL.md`.
- Read: `possible helpful agent files/DESIGN_PRINCIPLES.md`.
- Depends on: 2.
- Behavior change: yes (a new skill that tasks 10 to 12 cite).
- Verify: `rg -n "^name: design-principles" skills/design-principles/SKILL.md` finds one
  line; `rg -c "^## " skills/design-principles/SKILL.md` counts at least 12 principle
  sections; `rg -n -i "hypervisor|supervisor|regulator|compressor|firmware|AGENTS.md" skills/design-principles/SKILL.md`
  prints nothing.

### Task 10: Rewrite the planner skill

- Goal: the planner of Decisions 3 to 8, 13, 16, 18, 22, 23, 26 and 28 to 33: it
  designs with the principles, writes the change folders in the default form and the
  plan by Decision 6 (with the planned map of the tests, the manual checks and the flow
  tests), and hands off one builder card per plan.
- Files: `skills/planner/SKILL.md`, with a `compatibility:` frontmatter line
  (Decision 26).
- Read: Decisions 3 to 9, 13, 16, 18, 22, 23, 26, 28 to 33; the current
  `skills/planner/SKILL.md`.
- Depends on: 1, 6, 7, 8, 9.
- Behavior change: yes.
- Verify: `rg -n -i "change_check|schema: mvw|CLAUDE_PLUGIN_ROOT|plugin update|sync_skills|MVW_VERSION|subagent_type: \"Explore\"" skills/planner`
  prints nothing; `rg -n "plans/|## Build|Specs:|Scenarios:|Manual checks:|merge group|flow test|test guide|openspec new change|openspec instructions|plan_check.py|baseline|gopher|design-principles|gh skill update --dry-run|^compatibility:" skills/planner/SKILL.md`
  finds each term.

### Task 11: Rewrite the builder skill and the worker prompts

- Goal: the builder of Decisions 3, 4, 9, 15, 16, 22, 26, 27, 28, 30 and 31: one
  session per plan, one branch per change, merge groups, the test stage first, the group
  check with the flow test, the plan in the worktree as a history that only grows,
  reports of errors and deviations only, compaction in place of a hand-off, the resume
  rule, and the two hooks in its frontmatter. The worker prompt gets the gopher rule,
  "never tick a checkbox", "never edit a test file" and "never stash with no message".
  The test worker prompt is new.
- Files: `skills/builder/SKILL.md`, `skills/builder/agents/worker.md`,
  `skills/builder/agents/test-worker.md`.
- Read: Decisions 3, 4, 6, 9, 10, 11, 15, 16, 22, 26 to 31; the current builder skill.
- Depends on: 6, 7, 8, 9, 10.
- Behavior change: yes.
- Verify: `rg -n -i "plan_update|CLAUDE_PLUGIN_ROOT|workflow:worker|plugin update|mvw-worker|mvw-gopher|D#|C#|enters git one time|Never copy it into a worktree" skills/builder`
  prints nothing; `rg -n "openspec instructions apply|openspec-archive-change|merge group|first commit|plans/archive/|deviation|git switch --detach|test stage|test-worker.md|flow test|spec_coverage|^hooks:|stash_guard.py|context_report.py|In other tools" skills/builder/SKILL.md`
  finds each term; `rg -n -i "hand off to a fresh builder by section|Hand off when your own context passes" skills/builder`
  prints nothing.

### Task 12: Rewrite the reviewer skill and its prompt, and add the `proposal` label

- Goal: Decisions 10, 11, 12, 22, 24 and 31.
- Files: `skills/reviewer/SKILL.md`, `skills/reviewer/agents/reviewer.md`. Run
  `gh label create proposal --repo Mitchell-Air2O/mvw-skills` with a one-line
  description.
- Read: Decisions 10, 11, 12, 15, 22, 24, 31;
  `~/.agents/skills/openspec-verify-change/SKILL.md`.
- Depends on: 6, 9, 11.
- Behavior change: yes.
- Verify: `rg -n -U -i "D#|C#|cosmetic|update the installed plugin|workflow:reviewer|CLAUDE_PLUGIN_ROOT|PROPOSALS.md|mvw-reviewer" skills/reviewer`
  prints nothing; `rg -n "V#|G#|R#|CRITICAL|spec:all|spec_coverage|gh issue create|--label proposal|code-comments" skills/reviewer/SKILL.md`
  finds each term; `gh label list --repo Mitchell-Air2O/mvw-skills` lists `proposal`.

### Task 13: Install the skills in mvw-skills

- Goal: mvw-skills sessions load the new skills (Decision 17).
- Files: none tracked. Run `gh skill install . --from-local --all --force --agent
  claude-code --agent codex --agent gemini-cli --agent cursor`.
- Depends on: 4, 10, 11, 12.
- Behavior change: yes (the skills load in mvw-skills sessions).
- Verify: `ls .claude/skills/builder/SKILL.md .agents/skills/builder/SKILL.md` succeeds;
  `rg -n "^hooks:" .claude/skills/builder/SKILL.md` finds the key;
  `git status --short .agents .claude` lists no mvw skill.

### Task 14: Rewrite the README

- Goal: Decision 21.
- Files: `README.md`.
- Depends on: 10, 11, 12, 13.
- Behavior change: none.
- Verify: `rg -n -i "claude plugin install|marketplace add|link_skills|sync_skills|plugins/workflow|CLAUDE_PLUGIN_ROOT|schema: mvw|PROPOSALS.md" README.md`
  prints nothing; `rg -n "gh skill install Mitchell-Air2O/mvw-skills|openspec init --scope project|winget install BurntSushi.ripgrep.MSVC|claude plugin uninstall|requirements-dev.txt|context.fileName" README.md`
  finds each term.

### Task 15: Update the files outside the repository

- Goal: Decisions 14 and 19 outside mvw-skills.
- Files: `../AGENTS.md`; delete `../openspec/`; remove the nine links
  `~/.claude/skills/openspec*` with `cmd /c rmdir` and the nine folders
  `~/.agents/skills/openspec*`. Keep `~/.claude/skills/synced`.
- Depends on: 1, 14.
- Behavior change: yes (agent instructions for every project; no global OpenSpec
  skills).
- Verify: `rg -n -i "skills are global|holds only the specs of the shared" ../AGENTS.md`
  prints nothing; `rg -n "gh skill install|--scope project" ../AGENTS.md` finds each
  term; `ls ../openspec` fails;
  `python -c "import glob,os;h=os.path.expanduser('~');print(glob.glob(h+'/.claude/skills/openspec*')+glob.glob(h+'/.agents/skills/openspec*'))"`
  prints `[]`; `ls ~/.claude/skills/synced` succeeds.

### Task 16: Update the owner's global instructions

- Goal: Decision 20.
- Files: `~/.claude/CLAUDE.md`.
- Depends on: 10, 11, 12.
- Behavior change: yes (from the next session).
- Verify: `rg -n -U -i "Keep\s+plans\s+out\s+of\s+git|D#\s+\(defect\)|C#\s+\(cosmetic\)" ~/.claude/CLAUDE.md`
  prints nothing; `rg -n "openspec/changes|merge together|plans/archive/|full history|blocks the archive|in a builder|V# \(violation\)|a \`design.md\`: a Mermaid" ~/.claude/CLAUDE.md`
  finds each term. Tell the owner that the change applies from the next session.

### Task 17: Delete the staging folder, sweep the old terms, and run every check

- Goal: Decision 24, no stale term in the repository, and full coverage of the
  framework's specs.
- Files: delete `possible helpful agent files/`.
- Depends on: 5 to 16.
- Behavior change: none.
- Verify: `ls "possible helpful agent files"` fails;
  `rg -n -i "CLAUDE_PLUGIN_ROOT|workflow@mvw-skills|change_check|plan_update|link_skills|sync_skills|MVW_VERSION|PROPOSALS.md|mvw-worker|mvw-gopher|mvw-reviewer|schema: mvw|D#|C#" --glob '!plans/**' --glob '!.agents/**' --glob '!.claude/**'`
  prints only the README's uninstall step, and the builder reads each hit;
  `python skills/testing/scripts/spec_coverage.py --all tests` exits 0;
  `python -m pytest` passes; `openspec validate --specs --strict` passes.

## Stages

The builder grouped the tasks on 2026-12-11. Model and effort follow the builder skill's
table. Workers run as `general-purpose` agents with the text of the worker prompt,
because this session has no `workflow:worker` agent type.

| Stage | Tasks | Made by | Status |
|---|---|---|---|
| 1 | 1, 2 | builder | done 2026-12-11: `f7f21a6`, `33dd797`, `524b381` |
| 2 | 3, 4 | worker: Sonnet, medium | done 2026-12-11: `718552b`, `b7a4811`; worker 135k |
| 3 | 5: `test_plan_check.py`, `test_spec_coverage.py` | test worker: Sonnet, medium | done 2026-12-11: `b70e314`; worker 118k |
| 4 | 5: `test_stash_guard.py`, `test_context_report.py`, `test_session_digest.py`, `tests/MANUAL_CHECKS.md` | test worker: Sonnet, medium | done 2026-12-11: `eb68b6c`; worker 99k |
| 5 | 6 | worker: Sonnet, medium | done 2026-12-11: `ec4378c`; worker 83k |
| 6 | 7 | worker: Sonnet, medium | done 2026-12-11: `f298b84`; worker 90k |
| 7 | 8, 9 | worker: Sonnet, medium | done 2026-12-11: `752ca27`; worker 74k |
| 8 | 10 | worker: Sonnet, medium | done 2026-12-11: `a3c2495`; worker 92k |
| 9 | 11 | worker: Sonnet, medium | done 2026-12-11: `653bfa5`; worker 111k |
| 10 | 12 (the builder runs `gh label create`) | worker: Sonnet, medium | done 2026-12-11: `b8463b2`; worker 84k |
| 11 | 13 | builder | done 2026-12-11: `e0b2bde` |
| 12 | 14 | worker: Sonnet, low | done 2026-12-11: `fa89867`; worker 65k |
| 13 | 15, 16 | builder | done 2026-12-11: outside the repository, no commit |
| 14 | 17 | builder | done 2026-12-11: `14cad32` |
| 15 | 18 to 37 (fix tasks of review 1) | worker: Sonnet, medium; task 37 builder | done 2026-12-11: `2ed7589`; worker 127k |
| 16 | specs of 39 to 45 | builder | done 2026-12-11: `6121425` |
| 17 | tests of 39 to 45 | test worker: Sonnet, medium | done 2026-12-11: `417a0c4`; worker 111k |
| 18 | 38 to 44 (code and skill text) | worker: Sonnet, medium | done 2026-12-11: `4734ee7`; worker 102k |
| 19 | 45 (root agent files) | builder | done 2026-12-11: outside the repository |
| 20 | spec and tests of 46 | builder; test worker: Sonnet, medium | done 2026-12-11: `STAGE20` |
| 21 | 46 (context_report input) | builder | done 2026-12-11: `STAGE21` |
| 22 | spec and test of 47 | builder; test worker: Sonnet, medium | done 2026-12-11: `STAGE20`; worker 58k |
| 23 | 47 (rules into the block) | builder | done 2026-12-11: `STAGE21`; global file outside the repository |

Stages 3 and 4 run at the same time: task 5 splits in two, because one test worker for
all five test files and the manual checks is above the sizing target. Stage 7 depends
only on task 2, so it runs at the same time as stages 3 and 4. Stages 5 and 6 run at the
same time. Parallel stages change separate files.

### Stage 1 (tasks 1 and 2), 2026-12-11

- `openspec init --scope project --tools claude,codex,gemini,cursor --no-animation
  --no-copilot-cloud` wrote 9 OpenSpec skills to `.agents/skills/` and plain copies to
  `.claude/skills/`, plus `.agents/skills/.openspec-target`. It wrote no `.codex/`,
  `.gemini/` or `.cursor/` folder.
- Task 1 verify: `openspec list --json` prints `"root": {"path": "...brave-kalam-6892b2",
  "source": "nearest"}`; `rg -n "^schema: spec-driven" openspec/config.yaml` prints
  `1:schema: spec-driven`; `openspec schema which spec-driven` prints `Source: package`.
- Task 2 verify: `git ls-files plugins .claude-plugin scripts/link_skills.py` prints
  nothing; `ls skills/*/SKILL.md` lists builder, planner and reviewer; `ls
  ~/.agents/skills` lists no builder, planner or reviewer (the three junctions were
  removed with `cmd /c rmdir`; their targets in the main checkout stay); `python3 -m
  py_compile skills/*/scripts/*.py` passes.
- The moved skill files still name `${CLAUDE_PLUGIN_ROOT}` paths. Tasks 10 to 12 rewrite
  them.
- Deviation (builder decision): `context_report.py` imported `session_digest.py` from its
  own folder. Decision 15 puts the two in two skills, so after task 2 the import failed
  (`ModuleNotFoundError: No module named 'session_digest'`). Commit `524b381` copies the
  three readers that it used (`find_transcripts`, `read_subagent`, `read_meta`) into
  `context_report.py`, so each skill stays standalone. The reviewer checks it.
- Finding for the reviewer: `session_digest.py` finds the first worker by a
  `subagent_type` that ends in "worker". Decision 15 starts workers as
  `general-purpose`, so the digest finds no worker. No task covers it.

### Stage 2 (tasks 3 and 4), builder decisions, 2026-12-11

The plan does not fix the input formats of the two new scripts. The stage 2 brief fixed
them, so that the specs, the tests (stages 3 and 4) and the scripts (stages 5 and 6)
agree. The specs `workflow/planner` and `workflow/testing` state them as requirements:

- `plan_check.py <plan path>`: the checkout is the git work tree that holds the plan; it
  looks for a change there, then in the main checkout. It prints one line per failure and
  exits 1 on any; a `note:` line does not change the exit code.
- The plan formats: the status block before the first `## ` heading; the changes table
  columns; `Group N:` paragraphs with `Flow test:` or `No flow test:`; build subsections
  `### N. \`<change>\`` with `Specs:`, `Manual checks:` and entries `- <task ID> ` with
  `Files:`, `Requirement:`, `Behavior change:` and, for a test task, `Scenarios:`;
  scenario names in double quotes.
- `spec_coverage.py (--change <name> | --all) [path ...]`, run from the project root. A
  tag line holds `spec: <capability> / <Scenario name>`. A tag in a `.md` file is a manual
  check; a tag in another file is a test. A tag is unknown when neither
  `openspec/specs/` nor the delta of an open change holds its scenario.

### Stage 2 (tasks 3 and 4), results, 2026-12-11

- 158 scenarios: `workflow/planner` 47, `workflow/builder` 45, `workflow/reviewer` 25,
  `workflow/testing` 23, `distribution/skill-install` 11, `workflow/gopher` 7. pytest
  proves the scenarios of the five scripts; manual checks prove the others.
- The builder added to `workflow/testing` the rule that a tag's capability is parts of
  letters, digits, `_` and `-` joined by `/`, and the scenario "Coverage ignores a
  placeholder tag". Reason: `tests/README.md` and `tests/MANUAL_CHECKS.md` show the tag
  form `spec: <capability> / <Scenario name>`, and `spec_coverage.py --all tests` must not
  count it.
- Verify: `openspec list --specs` lists the six capabilities; `openspec validate --specs
  --strict` prints `Totals: 6 passed, 0 failed`; `python -m pytest --version` prints
  `pytest 9.2.0`; `rg -n "Test guide" AGENTS.md` prints line 11; `rg -n "^## Commands"
  tests/README.md` prints line 6; `git check-ignore .claude/skills/planner/SKILL.md`
  prints the path; `git check-ignore .claude/skills/openspec-propose/SKILL.md` prints
  nothing.
- Findings outside the brief, for the reviewer:
  - `session_digest.py` `is_plan_edit` counts `plan_update.py` calls, a script that
    task 2 deleted. No task covers it.
  - `context_report.py` in hook mode raises on stdin that is not JSON (a traceback,
    exit 1). `stash_guard.py` passes such input. No scenario covers it.
  - The `stash_guard.py` docstring says that `hooks/hooks.json` registers it. Task 11
    (the hooks move to the builder frontmatter) fixes the docstring.

### Stage 7 (tasks 8 and 9), results, 2026-12-11

- Verify: `rg -n "^name: gopher" skills/gopher/SKILL.md` prints line 2; `rg -n "\brg\b"
  skills/gopher/SKILL.md` finds the search rules (section 5); `rg -n "40 lines"
  skills/gopher` prints nothing; `rg -n "^name: design-principles"` prints line 2;
  `rg -c "^## " skills/design-principles/SKILL.md` prints 13 (12 principles and "Who reads
  this skill, and why"); the grep for firmware terms prints nothing.

### Stage 4 (task 5, second half), results, 2026-12-11

- Verify: `python -m pytest tests/workflow/builder tests/workflow/reviewer` prints `36
  passed, 1 warning`; `rg -c "# spec: "` counts 11 (`test_stash_guard.py`), 10
  (`test_context_report.py`) and 15 (`test_session_digest.py`); `rg -c "^spec: "
  tests/MANUAL_CHECKS.md` prints 86, one per scenario that no script requirement holds.
- The test worker found that "Command line counts a request once" claimed more than the
  script does: `context_report.py` counts the context of a request one time, but counts
  the `tool_use` blocks of every entry. The builder narrowed the scenario and its
  requirement to the context count, which the test proves. Behavior is unchanged.

### Stage 3 (task 5, first half), results, 2026-12-11

- Verify: `python -m pytest tests/workflow/planner tests/workflow/testing` prints `36
  failed, 4 passed`, with no fixture error; each failure is an assert (the 12
  `spec_coverage.py` tests fail on the missing script). `rg -c "spec: "` counts 24
  (`test_plan_check.py`) and 12 (`test_spec_coverage.py`), one tag per scenario, checked
  against the spec by a script.
- Deviation (Decision 28): four new tests pass before stage 6, because the old
  `plan_check.py` checks only `Checked:` blocks and exits 0 on all else: "Plan check passes
  a good plan", "Plan check counts an archived change as present", "Plan check finds a
  change folder in the main checkout", and the plan variant of "Plan check fails a Checked
  block with no evidence". The tests are right; the behavior they prove is new or kept.
- Notes for stage 6: the duplicate-scenario check must run within one change, not across
  changes, because a `MODIFIED` delta repeats the scenarios of an earlier change ("Plan
  check notes a shared requirement"). `openspec validate --strict` also fails on
  `skip_specs`, so that test asserts only the change name. The tests run `plan_check.py`
  from a folder outside the repository.

### Stage 6 (task 7), results, 2026-12-11

- Verify: `python -m pytest tests/workflow/planner` prints `28 passed` (34.5 s).
- The builder fixed one gap: a `Specs:` or `Manual checks:` line now continues onto the
  next non-blank lines, so a wrapped line keeps its tail.
- For the reviewer: the script also checks the table columns, the `Depends on` and `Group`
  cell form, the backticks of a change name, a missing `tasks.md`, a missing `## Build`
  subsection, and a checkbox line with no task ID. These follow the format requirements
  of `workflow/planner`, but no scenario and no test covers them. A `RENAMED` delta is
  matched by its new name only. The last line is now `N failure(s)`.

### Stage 5 (task 6), results, 2026-12-11

- Verify: `python -m pytest tests/workflow/testing` prints `12 passed`; `rg -n "^name:
  testing"` prints line 2; the grep for Airwell terms prints nothing; `python
  skills/testing/scripts/spec_coverage.py --all tests` prints `158 scenarios, 0 with no
  proof, 0 stray tags` and exits 0.
- The worker's first tag regex backtracked without end on long marker lines; the final
  regex bounds the marker repeat to 6. The builder stopped the hung process.
- The builder fixed two lines of `skills/testing/SKILL.md`: the usage now gives the path
  `.agents/skills/testing/scripts/` of a project, and a stray tag is "a V# at WARNING" of
  the reviewer, not "a warning" (the script exits 1 on it).
- For the reviewer: the default search skips `.git/` and `__pycache__/` at every depth,
  but `openspec/`, `plans/`, `.agents/` and `.claude/` only at the project root. A `.md`
  tag loses a trailing comment marker such as `-->`.

### Stage 8 (task 10), results, 2026-12-11

- Verify: the grep for old terms prints nothing; the grep for the 16 required terms finds
  each one; `rg -i "enters git one time|stays out of git" skills/planner` prints nothing;
  `spec_coverage.py --all tests` still exits 0.
- The builder added a `### 2.` line to the example plan, so that the example has a build
  subsection for more than change 1.
- The skill names each script by its installed path from the project root
  (`.agents/skills/planner/scripts/plan_check.py`). In mvw-skills that path exists only
  after task 13.

### Stage 9 (task 11), results, 2026-12-11

- Verify: the grep for old terms prints nothing; the grep for the 15 required terms finds
  each one; the hand-off grep prints nothing; `python -m pytest tests/workflow/builder`
  prints `21 passed`; `spec_coverage.py --all tests` exits 0.
- The builder moved the copy of the rejected alternatives into the declined-designs file
  from the close-out (after the last merge) to the group check, on the plan's last branch
  before it merges, next to the move of the plan to `plans/archive/`. Reason: after the
  merge the commit lands on `main` with no push step. The builder also corrected the
  effort values of the worker call to `low`, `medium` or `high`, as the model table has.
- `worker.md` lost its Claude agent frontmatter (Decision 15: the builder sets the model
  and the effort on each call). `stash_guard.py` now says that the builder skill's
  `hooks:` key declares it.
- Worker decision, for the reviewer: the plan's history only grows, so the old rule that
  cuts the stage notes after a stage lands is gone.

### Stage 10 (task 12), results, 2026-12-11

- `gh label create proposal --repo Mitchell-Air2O/mvw-skills --description "A framework
  proposal (P#) that the owner approved at a review" --color 5319e7`; `gh label list`
  prints the `proposal` row.
- Verify: the grep for old terms prints nothing; the grep for the 9 required terms finds
  each one; `spec_coverage.py --all tests` exits 0.
- Worker decision, for the reviewer: `agents/reviewer.md` forbids `gh issue create`, so
  that the issue step stays in the session that talks to the owner (section 4).
- Worker findings, for the reviewer: a spec audit has no plan, so its report has no home
  in the builder's section 9; the builder's section 9 rechecks only V# and R# with a tool,
  while the reviewer checks every finding.

### Stage 11 (task 13), results, 2026-12-11

- Deviation from Decision 2 (builder decision, reported to the owner): `gh skill install`
  takes one `--agent` value in each run (`--agent string` in `gh skill install --help`).
  The command of Decision 2 with four `--agent` flags wrote only `.agents/skills/` (the
  last flag, `cursor`) and no `.claude/skills/`. A second run with `--agent claude-code`
  alone wrote `.claude/skills/<name>/`, byte-equal to `.agents/skills/<name>/` (`diff -r`
  prints nothing). So a project installs and updates with two commands:
  `gh skill install Mitchell-Air2O/mvw-skills --all --force --agent claude-code` and the
  same command with `--agent codex` (Codex, Gemini CLI and Cursor share
  `.agents/skills/`). The builder changed the requirement of `distribution/skill-install`
  to "Two commands install and update the skills", its two scenarios and manual checks,
  and the start-check line of the planner and builder skills. Task 14 writes the two
  commands into the README.
- `gh skill install --from-local` rewrites the frontmatter of the installed copy: it adds
  `metadata: local-path:` and sorts the keys. The `hooks:` key stays.
- Verify: `ls .claude/skills/builder/SKILL.md .agents/skills/builder/SKILL.md` succeeds;
  `rg -n "^hooks:" .claude/skills/builder/SKILL.md` prints line 4; `git status --short
  .agents .claude` lists no mvw skill.

### Stage 12 (task 14), results, 2026-12-11

- The worker rewrote `README.md` (115 lines) with the two install commands of the stage 11
  result, in place of the one command with four `--agent` flags of Decisions 2 and 21.
  The `## Work on mvw-skills` section names the same two commands with `.` and
  `--from-local`.
- Worker decision, accepted by the builder: the README keeps the Credits section, because
  the grill and the retro still adapt the Matt Pocock skills.
- Verify: the forbidden-term `rg` prints nothing; each of the six required terms is found
  (the install command twice); `rg -n -- "--agent claude-code --agent" README.md` prints
  nothing. The builder checked the claims "12 design principles" (12 principle sections in
  `skills/design-principles/SKILL.md`) and "the newest release tag" (Decision 2).
- Worker finding, for the reviewer: Decisions 2, 15 and 21 still show the one-command form
  with four `--agent` flags. The stage 11 result records the deviation; the decisions stay
  as approved, because the plan is append-only.

### Stage 13 (tasks 15 and 16), results, 2026-12-11

Both tasks act outside the repository, so stage 13 has no commit. The builder took a
copy of each edited file before the edit (session scratchpad: `CLAUDE.md.before` and
`GitHub-AGENTS.md.before`).

- Task 16: the builder edited `~/.claude/CLAUDE.md` by Decision 20. `## Plans` holds the
  approved text; `## Verification` holds the builder exception after its first
  sentence; `## Logic flows` names "A plan file or a `design.md`".
- Builder decisions in task 16, for the reviewer:
  - `## Audits` reads "V# (violation), G# (gap), R# (risk), F# (follow-up) and P#
    (proposal). Each V#, G# and R# carries a verify severity: CRITICAL, WARNING or
    SUGGESTION." The reviewer skill gives a severity to V#, G# and R# only, so F# and P#
    get none.
  - The same sentence says "The reviewer skill" in place of "The workflow reviewer
    skill", because the `workflow` plugin no longer exists.
- Task 15: the builder edited the root `GitHub/AGENTS.md`. The lines "The OpenSpec
  skills are global" and the line about the root `openspec/` folder are gone. New lines:
  each project runs `openspec init --scope project --tools claude,codex,gemini,cursor`
  and `openspec update` after a CLI upgrade (Decision 14); each project installs
  mvw-skills with the two `gh skill install` commands (stage 11 result); the framework's
  own specs are in mvw-skills (Decision 19). Step 2 names
  `openspec init --scope project`.
- Task 15: the builder deleted `GitHub/openspec/` (only `config.yaml` with the default
  template and two empty `.gitkeep` files), removed the nine links
  `~/.claude/skills/openspec*` with `cmd /c rmdir`, and deleted the nine folders
  `~/.agents/skills/openspec*`. `~/.claude/skills/synced` stays.
- Verify, task 16: the forbidden-term `rg` prints nothing; each of the eight terms is
  found once. The change applies from the next session.
- Verify, task 15: the forbidden-term `rg` prints nothing; `gh skill install` and
  `--scope project` are found (2 lines each); `ls ../openspec` fails; the glob prints
  `[]`; `ls ~/.claude/skills/synced` succeeds.

### Stage 14 (task 17), results, 2026-12-11

- The builder deleted `possible helpful agent files/` in the main checkout. It held two
  untracked files, `DESIGN_PRINCIPLES.md` and `HOW_TO_TEST.md`, byte-equal (`cmp`) to
  the originals in `Airwell-Controller/docs/`.
- The sweep found two stale terms beyond the README's uninstall step. Builder decision:
  the builder removed both, because the goal of task 17 is no stale term.
  - `skills/reviewer/scripts/session_digest.py` `is_plan_edit` also counted a Bash call
    of `plan_update.py`, a script that no longer exists. The function now counts only an
    Edit or a Write of a `_PLAN.md` file. No test named `plan_update.py`.
  - `skills/planner/SKILL.md` section 8 gave the reason "D# names a defect in a review
    report". It now says "a review report names its findings with a letter and a
    number".
- The other sweep hits are correct: `tests/MANUAL_CHECKS.md:163` and
  `openspec/specs/workflow/reviewer/spec.md:14,30` forbid C#.
- Verify: `ls "possible helpful agent files"` fails; the sweep prints the README step and
  the three C# rules; `python3 -m py_compile` passes for each tracked script;
  `python skills/testing/scripts/spec_coverage.py --all tests` prints "158 scenarios, 0
  with no proof, 0 stray tags" and exits 0; `python -m pytest` prints "76 passed, 1
  warning" (the warning comes from the globally installed `anyio` pytest plugin);
  `openspec validate --specs --strict` prints "6 passed, 0 failed".

## Review results

Review 1, 2026-12-11: the old reviewer skill (`plugins/workflow/skills/reviewer/SKILL.md`
on `main`), read-only agent on Opus at effort high, range `main...workflow-on-openspec`
at `14cad32`, and the stage 13 edits outside the repository. The builder checked each D#
and R# with a tool: each one holds. R6 holds by reading the test; the builder did not
rerun it with the check removed. The checks of the reviewer: pytest 76 passed,
`spec_coverage.py --all tests` 158 scenarios with 0 unproved and 0 stray tags,
`openspec validate --specs --strict` 6 passed, `py_compile` clean.

### Defects

- D1: The skill texts cite decisions of this plan by number ("Decision 3", 4, 6, 27,
  29, 31). In a project plan those numbers point at unrelated decisions.
  `skills/builder/SKILL.md:51,76,300,344,348,357,369,378`, `skills/reviewer/SKILL.md:80`.
- D2: After the merge of the last group, the builder appends `Merged:` and updates the
  status block, but the plan is already in `plans/archive/` on `main` and no step
  commits that edit. `skills/builder/SKILL.md:361-372,395-403`. The archived plan never
  records the final merge.
- D3: The resume step sends the builder to "section 10" (Group check and merge) to free
  a branch; the switch rule is in section 11. `skills/builder/SKILL.md:53-54`.
- D4: `session_digest.py` finds workers only by a `subagent_type` or `agentType` that
  ends in "worker", but every worker now starts as `general-purpose`.
  `skills/reviewer/scripts/session_digest.py:196,356`;
  `openspec/specs/workflow/reviewer/spec.md:186-187`. The retro gets no stage-size data.
- D5: `plan_check.py` checks duplicate scenario names only inside the deltas of one
  change, not against `openspec/specs/<capability>/spec.md` (Decision 23: "unique in its
  capability"). `skills/planner/scripts/plan_check.py:349-357`. One tag can then prove
  two scenarios (`spec_coverage.py:176`).
- D6: No procedure tells the worker, the reviewer or the builder to read the `testing`
  skill (Decision 33), so no session checks that a test asserts its scenario.
  `skills/reviewer/SKILL.md:55-93`, `skills/builder/agents/worker.md:1-5`,
  `skills/testing/SKILL.md:20-21`.
- D7: Six repository-layout scenarios that pytest can prove are manual checks, against
  Decision 34. `tests/MANUAL_CHECKS.md:243,252,255,270,273,279`.

### Contract risks

- R1: The hook commands point into `.agents/skills/builder/scripts/`, not the
  `.claude/skills/` copy that Claude Code loads; a missing script exits 2, which blocks
  every Bash call. `skills/builder/SKILL.md:10,16`.
- R2: In mvw-skills, a new builder worktree has no installed copies (`.gitignore:3-4`),
  and no step says to install them there. `README.md:96-105`, `AGENTS.md`,
  `skills/builder/SKILL.md:79`.
- R3: After a compaction, the builder re-reads only the status block and the active
  change, not the test guide and the project values that each brief needs.
  `skills/builder/SKILL.md:380-381` against `:63-65,179-181`.
- R4: The resume search looks only in the main checkout and the listed worktrees; a
  plan on an unmerged branch with no worktree is not found. `skills/builder/SKILL.md:41-47`.
- R5: `plan_check.py` takes any `- N.M ` item under a change subsection as a build
  entry, and a fix task gets a `tasks.md` checkbox with no full build entry; a fix test
  task also fails "test task first". `plan_check.py:56,250-253,426-431`;
  `skills/builder/SKILL.md:151-154,333-338`.
- R6: The test of "Plan check fails skip_specs" passes without the `skip_specs` check,
  because `openspec validate --strict` also fails and names the change.
  `tests/workflow/planner/test_plan_check.py:630`.
- R7: Several `plan_check.py` checks have no scenario and no test (table columns, the
  `Depends on` form, change-name backticks, no `tasks.md`, no build subsection, a task
  line with no ID). `plan_check.py:151-152,166-172,361-362,406-407,414-415`.
- R8: The builder passes no base branch to the reviewer; a later change of a group is
  then reviewed against `main` and repeats the earlier change's diff.
  `skills/builder/SKILL.md:319`; `skills/reviewer/SKILL.md:62-63`.
- R9: A spec-audit report has no destination, and the baseline step "the reviewer's
  spec audit" has no builder step. `skills/reviewer/SKILL.md:110-125,163-177`;
  `skills/planner/SKILL.md:123`.
- R10: The builder rechecks only V# and R# with a tool; a G# passes unchecked.
  `skills/builder/SKILL.md:321-322`.
- R11: `spec_coverage.py` does not run again after the fix stages and before the
  archive. `skills/builder/SKILL.md:325-352`.
- R12: The root `GitHub/AGENTS.md:23-29` sends "start work on a change" to the
  `openspec` skill, while the new global `## Plans` sends planning to the planner skill.
- R13: `worker.md:18` hard-codes test files as `tests/**`; test paths come from each
  project's test guide.
- R14: The gopher's read-only limit rests only on its prompt, because a
  `general-purpose` agent has edit tools. `skills/gopher/SKILL.md:39,67-72`.
- R15: `context_report.py` raises a traceback on stdin that is not JSON.
  `skills/builder/scripts/context_report.py:131`.

### Cosmetic

- C1: The skill-install spec still says "one `gh skill` command".
  `openspec/specs/distribution/skill-install/spec.md:6,113`.
- C2: "Section 5 sizes it" points at "Model and effort"; sizing is in section 3.
  `skills/builder/SKILL.md:95`.
- C3: `GitHub/AGENTS.md:27` gives `openspec init --scope project` without `--tools`.
- C4: `skills/testing/SKILL.md:112` uses `python`; the builder and the reviewer use
  `python3`.
- C5: `skills/planner/SKILL.md:259` is 123 columns (the builder's rewrap in stage 14);
  `tests/MANUAL_CHECKS.md` has 82 lines over 90 columns.
- C6: `skills/builder/agents/test-worker.md:43` forbids `git stash`, then forbids a stash
  with no message.

### Follow-ups

- F8 (reviewer F1): The new global `## Plans` text in `~/.claude/CLAUDE.md` has no
  fallback for a project with no planner skill or no OpenSpec (plan F1, F2). The text
  matches Decision 20 as approved.

### Proposals

- P1 (framework, `skills/planner/SKILL.md` section 8): add this bullet: "When a decision
  prescribes a command, run that exact command, with every flag, and quote its output in
  the `Checked:` line. Run it in a scratch repository if it changes state. A run of a
  variant does not prove the command." Evidence: Decision 2's `Checked:` line ran two
  single-agent installs; the four-flag command wrote only `.agents/skills/` (stage 11).
- P2 (framework, `skills/builder/SKILL.md:107-108,123`): change "about 27k tokens plus
  about 2.5 times" to "about 50k tokens plus about 2.5 times", and "A worker starts at
  about 25k tokens" to "A worker starts at about 48k tokens". Evidence: all 12 subagents
  of the builder session start at 47k to 51k.
- P3 (framework, `skills/builder/SKILL.md:125-127`): add "Before you start two workers
  at the same time, add their estimates and subtract one start cost. If the sum fits the
  target, join the two stages." Evidence: stages 5 and 6 ran in parallel at 83k and 90k;
  as one stage they come to about 125k.
- P4 (framework, `tests/` and a new scenario in `distribution/skill-install`): add a
  pytest that fails on `Decision \d+` in `skills/*/SKILL.md` and `skills/*/agents/*.md`,
  except the planner's example line ``Read: `design.md` Decision 2.``. Evidence: D1.
- P5 (framework, `skills/planner/SKILL.md` section 10): add "After a compaction, run
  `rg -n '^#{2,3} ' <plan>` and read only the sections that the next step needs. Do not
  read the whole plan." Evidence: the planner's two largest tool results were full plan
  reads of 57,770 and 42,637 characters; the builder read the plan in full three times.

### Assumptions and own decisions of the reviewer

- Assumption: Claude Code treats exit 2 from a PreToolUse hook as a refusal, and
  `$CLAUDE_PROJECT_DIR` is the worktree in a worktree session (R1, R2).
- Own decision: D7 is a defect against Decision 34, not a proposal. C1 is cosmetic,
  because the requirement text and every skill agree with the two-command form.
- Own decision: the stage 5 findings (search skips only at the root; a trailing `-->`
  is stripped) match the spec, and the stage 12 finding (Decisions 2, 15 and 21 show one
  command) is recorded by the stage 11 entry, so neither is reported.

Answers, 2026-12-11 (owner, by number of the builder's list):

- Fix: D1, D2, D3, D6, R2, R3, R4 ("lets double check the proper context is being read.
  So even if S11 tells not to archive the old session, we'll still search the plan on
  resume."), R6, R8, R10, R11, R13, C1 ("it should reflect the current state"), C2, C3,
  C4, C5, C6. R9: "It can go in the corresponding plan doc I think."
- Drop: R14.
- Defer: R15. It becomes F9 (was R15).
- Approve, and implement on this branch, because mvw-skills is the framework repository
  (owner: "Since we're in the framework repo, lets just implement or defer the
  proposals now."): P1, P2, P3, P4, P5. P5 applies to the planner and the builder
  ("Both only need to know how to proceed, not everything that came before").
- Open, after the builder's answers: D4, D5, D7, R1 with C1's one-command question, R5,
  R7, R12 ("The agents and claude files should be included in the mvw framework repo,
  and they can get pulled with the skills into whatever project. They shouldn't replace
  any existing agent files in a project, but be appended?").
- F8 goes to the owner; mvw-skills has no open-work file.

### Fix tasks of review 1

Fix stage 15 (worker: Sonnet, medium) makes tasks 18 to 37. Task 38 (D1) waits for the
test stage, because the P4 test must fail first.

- Task 18 (Source: D2): `skills/builder/SKILL.md` section 10 writes the final status
  block on the last branch before the merge, and drops the post-merge plan edit for the
  last group; the merge commit is the record. For an earlier group, the `Merged:` entry
  goes into the first commit of the next change's branch.
- Task 19 (Source: D3): `skills/builder/SKILL.md:53-54` points at section 11, not 10.
- Task 20 (Source: D6): the worker (`agents/worker.md`), the reviewer (`SKILL.md` and
  `agents/reviewer.md`) and the builder read the `testing` skill where Decision 33 says;
  the reviewer checks each new test against its test rules.
- Task 21 (Source: R2): mvw-skills `AGENTS.md` and `README.md` say that a new worktree
  has no installed copies, and that the two install commands with `--from-local` run in
  it before its scripts run.
- Task 22 (Source: R3, R4, P5): `skills/builder/SKILL.md` sections 1 and 11: the plan
  search also finds a plan on a branch with no worktree; after a compaction or on a
  resume, the builder reads the status block, the heading map (`rg -n '^#{2,3} '`), the
  active change, the project values and the test guide, and other sections only when a
  step needs them. `skills/planner/SKILL.md` gets the same compaction rule.
- Task 23 (Source: R8): `skills/builder/SKILL.md` section 9 gives the reviewer the base
  branch: `main` for the first change of a group, the branch of the change before it for
  a later change.
- Task 24 (Source: R9): `skills/reviewer/SKILL.md`: a spec audit inside a plan writes
  its report into that plan under `## Review results`; a spec audit with no plan reports
  in the chat, and each V# and G# becomes an F# in the open-work file.
  `skills/planner/SKILL.md:123` baseline step names who runs the audit.
- Task 25 (Source: R10): `skills/builder/SKILL.md` section 9 checks each V#, G# and R#.
- Task 26 (Source: R11): `skills/builder/SKILL.md` section 9 runs `spec_coverage.py
  --change` again after the fix stages, before the archive.
- Task 27 (Source: R13): `skills/builder/agents/worker.md:18` names the test paths of the
  project's test guide, not `tests/**`.
- Task 28 (Source: C1): `openspec/specs/distribution/skill-install/spec.md:6,113` name
  the two install commands.
- Task 29 (Source: C2): `skills/builder/SKILL.md:95` points at section 3.
- Task 30 (Source: C4): `skills/testing/SKILL.md:112` uses `python3`.
- Task 31 (Source: C5): rewrap `skills/planner/SKILL.md:257-262`.
- Task 32 (Source: C6): `skills/builder/agents/test-worker.md:43` forbids only a stash
  with no message, as `worker.md` does.
- Task 33 (Source: P1): `skills/planner/SKILL.md` section 8 gets the P1 bullet.
- Task 34 (Source: P2): `skills/builder/SKILL.md:107,123` use the start cost of 50k and
  48k.
- Task 35 (Source: P3): `skills/builder/SKILL.md:125-127` gets the P3 join rule.
- Task 36: the specs and `tests/MANUAL_CHECKS.md` follow tasks 18 to 35.
- Task 37 (builder, outside the repository; Source: C3): `GitHub/AGENTS.md:27` gives the
  full `openspec init` command.
- Task 38 (Source: D1, after the P4 test): the skill texts state each rule in place of
  "Decision N".

### Fix stage results

- 2026-12-11, task 37 (builder, outside the repository): `GitHub/AGENTS.md` step 2 now
  gives `openspec init --scope project --tools claude,codex,gemini,cursor`.
- 2026-12-11, facts for the owner's questions (builder): Claude Code loads project skills
  only from `.claude/skills/` and follows a symlink there (code.claude.com/docs/en/skills);
  `${CLAUDE_SKILL_DIR}` is not documented in hook commands, `$CLAUDE_PROJECT_DIR` is
  (code.claude.com/docs/en/hooks); a PreToolUse exit 2 blocks the call, another non-zero
  exit is a non-blocking notice. `gh skill install` with no `--agent` takes
  `github-copilot` when it runs non-interactively, which writes `.agents/skills/`
  (`gh skill install --help`). Each subagent's `.meta.json` holds the `description` of
  its `Agent` call, for example "Stage 10: rewrite the reviewer skill".
- 2026-12-11, stage 15 (tasks 18 to 36, worker: Sonnet, medium, 127k): done. Worker
  decision, accepted: task 29 says "The sizing rules below apply to it", because the
  sentence is inside section 3. The worker added 14 scenarios (158 to 172) and one manual
  check for each; task 25 (G# check) has no scenario of its own, because the requirement
  "The builder gives the reviewer the base branch of the change" states it. The builder
  rewrapped one paragraph in `worker.md` and two requirement paragraphs in
  `openspec/specs/workflow/builder/spec.md`.
- Verify: `openspec validate --specs --strict` 6 passed; `spec_coverage.py --all tests`
  "172 scenarios, 0 with no proof, 0 stray tags", exit 0; `python -m pytest` 76 passed;
  no new line over 93 columns; no test file changed except `tests/MANUAL_CHECKS.md`.

### Answers to the open items, and fix tasks 39 to 45

Answers, 2026-12-11 (owner): D4 a, D5 a ("yes scenario names should be unique across the
repo"), D7 a, R1 a (two install commands, hooks on `.claude/skills/`, a copy check at
start; F4 stays), R5 a (drop), R7 a, R12 b (the framework block in this plan, before
`v0.2.0`).

Facts, 2026-12-11 (builder): two remote installs of one skill, with `--agent claude-code`
and `--agent codex`, give equal copies (`git diff --no-index` exits 0 in a scratch
repository). Claude Code reads `AGENTS.md` only when no `CLAUDE.md` is in the working
folder or above it (code.claude.com/docs/en/memory). So the root `GitHub/CLAUDE.md` hides
each project's `AGENTS.md` from Claude Code today. Only one scenario name repeated across
capabilities: "Plan holds no gopher answer" (planner and gopher); the planner's one is
now "Planner keeps gopher answers out of the plan".

- Task 39 (Source: D4): the builder gives each worker and test-worker call the
  description "Stage N: <what>"; `session_digest.py` takes a subagent as a worker when
  its call description starts with "Stage ".
- Task 40 (Source: D5, owner: "scenario names should be unique across the repo"):
  `plan_check.py` fails a scenario name of an open change that repeats in that change,
  in another open change, or in `openspec/specs/`, except under a requirement that the
  change modifies or removes. The testing spec makes names unique in the repository.
- Task 41 (Source: D7): pytest tests replace the six layout manual checks.
- Task 42 (Source: R1): the hooks run the scripts in `.claude/skills/builder/scripts/`;
  the planner and the builder compare the two installed copies of each mvw skill at
  start and stop on a difference.
- Task 43 (Source: R7): a scenario and a test for each of the six unproved checks of
  `plan_check.py`. Their tests pass at once, because the code exists.
- Task 44 (Source: R12, owner: "The agents and claude files should be included in the
  mvw framework repo ... They shouldn't replace any existing agent files in a project,
  but be appended"): `skills/planner/agents-block.md` holds the framework's agent
  instructions; `skills/planner/scripts/agents_block.py` appends it to a project's
  `AGENTS.md` between markers, or updates the text between them, and warns about a
  `CLAUDE.md` that hides `AGENTS.md`; the planner and the builder run it at start;
  mvw-skills's own `AGENTS.md` gets the block; then the builder deletes
  `GitHub/AGENTS.md` and `GitHub/CLAUDE.md`.
- Task 45 (Source: R6, P4): the test of "Plan check fails skip_specs" asserts the
  `skip_specs` failure line; a test fails on "Decision N" in the skill texts.

Stages:
- 16 (builder): the specs of tasks 39 to 45 (22 new scenarios, one renamed).
- 17 (test worker: Sonnet, medium): the tests of tasks 39 to 45, and the manual checks.
  Expected to pass at once: the tests of tasks 41 and 43, the R6 assert, "Specs hold no
  repeated scenario name", and "Plan check accepts the scenario names of a modified
  requirement".
- 18 (worker: Sonnet, medium): the code and skill text of tasks 39, 40, 42 and 44, and
  task 38 (D1).
- 19 (builder, outside the repository): delete `GitHub/AGENTS.md` and `GitHub/CLAUDE.md`.
- 2026-12-11, stage 16 (builder): done. `openspec validate --specs --strict` 6 passed;
  `spec_coverage.py --all tests` "194 scenarios, 22 with no proof, 0 stray tags", as
  planned until stage 17.
- 2026-12-11, stage 17 (test worker: Sonnet, medium, 111k): done. `python -m pytest`:
  15 failed, 86 passed. Each failure is a new-behavior test: the four worker tests of
  `session_digest.py`, the two repeat tests of `plan_check.py`, the seven tests of
  `agents_block.py`, "Skill texts cite no plan decision" (9 hits, some wrapped across
  lines) and "Scripts sit in the skill that runs them". The tests of tasks 41 and 43,
  the R6 assert, "Specs hold no repeated scenario name" and "Plan check accepts the
  scenario names of a modified requirement" pass, as planned. Five layout manual checks
  and "Pytest tests sit in the capability folder" left `tests/MANUAL_CHECKS.md`; three
  manual checks came in. `spec_coverage.py --all tests` exits 0: "194 scenarios, 0 with
  no proof, 0 stray tags".
- Worker decision, accepted: the skill-install layout tests are in
  `tests/distribution/skill-install/test_skill_layout.py`, because pytest refuses two
  test files with one basename (`tests/workflow/testing/test_layout.py` exists).
- Builder decision: `agents_block.py` is a sixth script, so the builder added it to the
  requirement "Each script and prompt file sits in the skill that uses it" (planner) and
  to the list of `test_scripts_sit_in_the_skill_that_runs_them`. That test now fails
  until stage 18.
- 2026-12-11, stage 19 (builder, outside the repository): deleted `GitHub/AGENTS.md`
  (the OpenSpec and install notes of tasks 15 and 37) and `GitHub/CLAUDE.md` (one line,
  `@AGENTS.md`). Copies are in the session scratchpad (`GitHub-AGENTS.md.final`,
  `GitHub-CLAUDE.md.final`). `GitHub/.claude/settings.local.json` stays. Verify: `ls` of
  both files fails. A new session in a project under `GitHub/` now reads the project's
  own `AGENTS.md`, and a project gets the framework block at its first planner start.
- Correction to the stage 17 entry: the requirement "Each script and prompt file sits in
  the skill that uses it" is in the `distribution/skill-install` spec, not the planner
  spec.
- 2026-12-11, stage 18 (worker: Sonnet, medium, 102k): done. `session_digest.py` finds a
  worker by the "Stage " start of its call description. `plan_check.py` fails a scenario
  name that repeats in the change, in another open change or in `openspec/specs/`.
  New `skills/planner/scripts/agents_block.py` and `skills/planner/agents-block.md`.
  The planner and builder start checks compare the installed copies and run the block
  script. The builder hooks run the `.claude/skills/` copy, and the builder names each
  worker call "Stage N: ...". The skill texts cite no decision by number (8 citations in
  the builder skill, 1 in the reviewer skill). The README has the block step and the
  `CLAUDE.md` rule. mvw-skills's own `AGENTS.md` holds the block (31 added lines, none
  removed).
- Worker decision, accepted: a scenario of another open change does not count as a
  repeat when that change holds the same capability and requirement. Two changes that
  amend one requirement share its scenarios, and the existing "note:" line covers that
  case. Without the rule, `test_notes_a_shared_requirement` fails.
- Worker addition, kept: README step 4 says "Write them outside the block." for the
  project values.
- Builder: rewrapped two paragraphs of `skills/builder/SKILL.md` that the citation
  removal left short.
- Checks after stage 18: `python3 -m py_compile` on each script passes; `python -m
  pytest`: 101 passed; `spec_coverage.py --all tests`: "194 scenarios, 0 with no proof,
  0 stray tags", exit 0; `openspec validate --specs --strict`: 6 passed; a second run of
  `agents_block.py .` prints "AGENTS.md: the mvw-skills block is up to date".

### Owner answers on F8 and F9, and fix task 46

- 2026-12-11, owner on F8: "this framwork will only run on projects that have it, so
  they'll have a planner and openspec by definition. I'm not sure the problem here."
  The builder answered: `~/.claude/CLAUDE.md` loads in every project, so in a project
  without the framework its `## Plans` rule names a skill that is not there. The risk
  is low. Open: drop F8 (recommended), or scope the section to projects with the
  mvw-skills block.
- 2026-12-11, owner on F9: "This needs an assert or fix". F9 becomes fix task 46.
- Task 46: `context_report.py` fails clearly on hook input that is not a JSON object.
  Source: F9 (was R15), owner: "This needs an assert or fix". Today
  `skills/builder/scripts/context_report.py:131` (`json.load(sys.stdin)`) raises a
  traceback on stdin that is not JSON, and `event.get` raises AttributeError on a JSON
  list. Fix: in `run_hook`, catch `json.JSONDecodeError` and an event that is not a
  dict, and exit 1 with one `error:` line on stderr and nothing on stdout. Claude Code
  shows a non-blocking hook failure notice for exit 1. Requirement: "context_report
  fails on hook input that is not a JSON object" (`workflow/builder`). Behavior change:
  the traceback becomes one error line; the exit code stays 1. Verify: the two new
  tests in `tests/workflow/builder/test_context_report.py` fail first and then pass.
- Stages: 20 (builder: the spec, then test worker: Sonnet, medium: the two tests); 21
  (builder: the fix, about six lines).
- 2026-12-11, owner on F8: "Like I said, let's remove the global claude. Every project
  will pull this repo and integrate the skills. Otherwise they'll have their own ai
  files." F8 is closed by task 47. On F9: "rec" (the fix of task 46).
- Task 47: move the owner's working rules from `~/.claude/CLAUDE.md` into the framework
  block, and remove the global file. Source: F8 (reviewer F1), owner: "let's remove the
  global claude". `skills/planner/agents-block.md` gets the twelve sections of the
  global file, word for word, as `###` sections under `## mvw-skills`, after one intro
  sentence: the project's own rules outside the block win where they differ. The
  reviewer skill names the block, not `~/.claude/CLAUDE.md`, as the target of an owner
  rule proposal. The README says that the block holds the rules. This replaces the
  part of Decision 20 that puts the `## Plans` and `## Verification` text in
  `~/.claude/CLAUDE.md`. Requirement: "The framework block holds the owner's working
  rules" (`distribution/skill-install`). Behavior change: a project gets the owner's
  rules from its `AGENTS.md` block; a project without the block gets none of them.
- Builder decisions: the sections keep the owner's words and "I", because the owner
  writes the block; the headings drop one level to `###`; the framework bullets above
  them stay as they are.
- 2026-12-11, stage 20 (builder, then test worker: Sonnet, medium): the builder wrote
  the requirement "context_report fails on hook input that is not a JSON object" with
  two scenarios. The test worker wrote the two tests and its process ended before its
  report. The builder read the tests and kept them: both failed by an assert (stderr
  held a traceback).
- 2026-12-11, stage 21 (builder): task 46. `run_hook` exits 1 with "error: the hook
  input is not JSON: ..." or "error: the hook input is not a JSON object". The module
  docstring says so. Both tests pass.
- 2026-12-11, stage 22 (builder, then test worker: Sonnet, medium, 58k): the builder
  wrote the requirement of task 47. The test worker wrote
  `test_framework_block_holds_the_working_rules`; it failed by an assert (no `###`
  heading).
- 2026-12-11, stage 23 (builder): task 47. The block holds the twelve sections; a
  script check shows that the block ends with the global file's text with `## ` made
  `### `. `agents_block.py .` updated mvw-skills's `AGENTS.md` (162 added lines, none
  removed); a second run prints "up to date". Removed `~/.claude/CLAUDE.md` after a byte
  compare with its copy `scratchpad/CLAUDE.md.final` of this session.
- Checks after stage 23: `python3 -m py_compile` on each script passes; `python -m
  pytest`: 104 passed; `spec_coverage.py --all tests`: "197 scenarios, 0 with no proof,
  0 stray tags", exit 0; `openspec validate --specs --strict`: 6 passed.
- Open for the owner: until a project runs a planner or builder start of v0.2.0, its
  `AGENTS.md` has no block, so its sessions get none of the owner's rules.
