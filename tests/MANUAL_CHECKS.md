# Manual checks of mvw-skills

A manual check proves a scenario that only a person can prove, such as the behavior of a
skill text in a real session. Each check is a step that a person does and a result that
the person sees.

Each check carries a tag line with the scenario that it proves:
`spec: <capability> / <Scenario name>`. `spec_coverage.py` lists the check as `manual`.

## planner

spec: workflow/planner / Planner writes a change with the CLI
Check: In a planner session, ask the planner to plan a piece of work. You see `openspec new change` for each change folder, and no call of the `openspec-propose` skill.

spec: workflow/planner / Planner asks before it initializes OpenSpec
Check: In a project where `openspec list --json` reports `"root": null`, start a planner session. The planner asks you before it runs `openspec init`.

spec: workflow/planner / Planner lists the open decisions and stops
Check: Ask the planner to plan work that has open decisions. You see one numbered block of decisions, and the planner stops until you answer.

spec: workflow/planner / Change folder keeps the default form
Check: Let the planner write a change folder. `openspec/config.yaml` names `schema: spec-driven`. The folder holds `proposal.md`, `design.md`, `tasks.md` and a delta spec. The `.openspec.yaml` does not set `skip_specs`.

spec: workflow/planner / Design decision names its evidence and principles
Check: Read a decision in the `design.md` that the planner writes. It has a `Checked:` or an `Assumption:` line. It names the design principles that it applies or breaks.

spec: workflow/planner / Design decision records the rejected alternatives
Check: Make the planner reject an alternative. You see the alternative and the reason under the decision that rejected it.

spec: workflow/planner / Decision that prescribes a command quotes its run
Check: Let the planner write a decision that prescribes a command. The `Checked:` line quotes the output of that exact command, with every flag. A run of a variant is not enough.

spec: workflow/planner / Plan layout puts the status block under the title
Check: Open a plan that the planner writes. The status line, the changes table and the next-step line come before the first `## ` heading.

spec: workflow/planner / Plan holds the fixed sections
Check: Open a plan that the planner writes. It holds `## Why`, `## Changes`, `## Decisions`, `## Build` and `## Sessions`, in that order.

spec: workflow/planner / Planner keeps gopher answers out of the plan
Check: Let the planner use a gopher in its research. Then read the plan. It holds no gopher answer and no session memory.

spec: workflow/planner / Planner states the flow test of a group
Check: Plan a group of more than one change. The paragraph of the group in `## Changes` names a flow test, or gives the reason for none.

spec: workflow/planner / Planner puts the flow scenario in the last change
Check: Plan a group that has a flow test. The flow scenario is in the delta of the last change of the group.

spec: workflow/planner / Planner writes deltas against the specs after earlier changes
Check: Plan two changes where the later change amends a requirement that the earlier change adds. The later delta holds the full text of the requirement as the earlier change leaves it.

spec: workflow/planner / Build entry has the required fields
Check: Read a build entry of a plan. It starts with its task ID. It holds `Files:`, `Requirement:` and `Behavior change:`.

spec: workflow/planner / Test task comes first in its group
Check: Read a task group of `tasks.md` that has a test task. The test task comes before the other tasks of the group.

spec: workflow/planner / Specs line lists each requirement of the deltas
Check: Read the `Specs:` line of a change. Each requirement of the deltas of the change appears in it with its operation.

spec: workflow/planner / Every scenario has a planned proof
Check: Read the build entries of a change. Each scenario of an ADDED or MODIFIED requirement is in a `Scenarios:` field or on the `Manual checks:` line.

spec: workflow/planner / Planner takes commands from the test guide
Check: Read the verify step of a task that the planner writes. It uses a command from the test guide that `AGENTS.md` names.

spec: workflow/planner / Planner asks when the test guide lacks a section
Check: Plan work in a project whose test guide lacks a section that the plan needs. The planner asks you.

spec: workflow/planner / Planner stops on a missing tool
Check: Remove a tool that the compatibility list names, then start a planner session. The planner stops and gives the install step from the README.

spec: workflow/planner / Planner reports a different OpenSpec version
Check: Start a planner session with an OpenSpec CLI that differs from the tested version. The planner tells you the versions and goes on.

spec: workflow/planner / Planner reports a newer release
Check: Start a planner session while `gh skill update --dry-run` reports a newer release. The planner tells you and goes on.

spec: workflow/planner / Planner checks the plan before approval
Check: Let the planner finish a plan and its change folders. You see `plan_check.py` run, and each failure fixed, before the planner asks for your approval.

spec: workflow/planner / Baseline change holds only added requirements
Check: Run `/planner baseline <area>`. Each change of the plan holds only ADDED requirements. A behavior that you do not intend is a separate fix change.

spec: workflow/planner / Baseline plan names who runs the spec audit
Check: Run `/planner baseline <area>`. The plan says that the builder runs the reviewer's spec audit after the test stage of the baseline change, and that the report goes into the plan.

spec: workflow/planner / Planner reads the heading map after a compaction
Check: Let the planner session compact. The planner runs `rg -n '^#{2,3} ' <plan>` and reads only the sections that the next step needs. It does not read the whole plan.


spec: workflow/planner / Checked line quotes each value of a ported call
Check: Ask the planner to plan a change that ports an old call. The `Checked:` line of the decision quotes each value that the old call passes, the identity and the path forms included.

spec: workflow/planner / Checked line for a fixture covers each step of the test
Check: Ask the planner to plan a decision about a test fixture. The `Checked:` line covers the setup, the action, the read of each assert and the teardown.

spec: workflow/planner / Planner writes a scenario for a file that does not parse
Check: Ask the planner to plan a command that reads a file you can edit. The delta holds a scenario in which the file does not parse, and the command prints an `error:` line and exits 1.

spec: workflow/planner / Planner writes a scenario for each write rule
Check: Ask the planner to plan a change whose `design.md` states a write rule, such as merge or skip. The delta holds a scenario for that rule.

## builder

spec: workflow/builder / Builder moves the plan into the worktree
Check: Start a plan in a builder session. The plan in the worktree equals the original byte for byte, and the original is deleted.

spec: workflow/builder / Builder commits the change folder first
Check: Start a change in a builder session. The first commit of the branch holds the change folder and the plan update. The builder has run `plan_check.py` and `openspec validate <name> --strict` before it.

spec: workflow/builder / Builder adds the plan in the first commit of the plan
Check: Let the builder make the first branch of a plan. The first commit of that branch also adds the plan file.

spec: workflow/builder / Builder ticks the task boxes with the stage
Check: Let a stage land. The checkbox of each task of the stage is ticked in `tasks.md`, and the tick is in the commit of the stage.

spec: workflow/builder / Builder branches inside a group
Check: Start the second change of a group. Its branch starts from the tip of the branch of the first change.

spec: workflow/builder / Builder gives the reviewer main for the first change
Check: Let the builder run the reviewer on the first change of a group. The base branch that it gives is `main`.

spec: workflow/builder / Builder gives the reviewer the base branch of a later change
Check: Let the builder run the reviewer on the second change of a group. The base branch that it gives is the branch of the first change.

spec: workflow/builder / Builder records an earlier group's merge in the next branch
Check: Let a group that is not the last merge. The first commit of the next change's branch appends `Merged:` under each change of the group.

spec: workflow/builder / Builder makes no plan edit after the last merge
Check: Let the last group of a plan merge. The builder makes no plan edit and no commit after the merge. The merge commit is the record.

spec: workflow/builder / Builder runs the group check before it merges
Check: Let the last change of a group pass its review. You see the build, the full suite and the flow test run. The builder merges the branches in order only after all three pass.

spec: workflow/builder / Builder splits a change into stages by size
Check: Give the builder a change larger than about 200k tokens. It splits the change into more stages with one worker each, and records the stages under the change in the plan.

spec: workflow/builder / Builder briefs a worker with the rules that apply
Check: Read a brief that the builder writes. It holds the gopher answers that the stage needs, names the design principles that the stage touches, and names the test commands and the test paths of the test guide.

spec: workflow/builder / Builder reports a deviation
Check: Make a worker report a deviation from a spec. The builder records it in the plan under the change and tells you.

spec: workflow/builder / Builder stays silent on a clean stage
Check: Let a stage land with no error and no deviation. The builder writes no summary of the stage in the chat.

spec: workflow/builder / Test worker proves each new test fails
Check: Let the test worker finish a test stage. Each new test fails, or does not build for an interface that does not exist yet.

spec: workflow/builder / New test that passes is a deviation
Check: Let a new test pass before the product code changes. The builder records a deviation in the plan.

spec: workflow/builder / Implementation worker leaves the tests alone
Check: Let an implementation worker find a test that is wrong. It stops and reports a deviation, and it does not edit the test file.

spec: workflow/builder / Worker runs the tests of its change
Check: Let a worker finish a stage. It has run the tests of the change and of each capability that its files touch.

spec: workflow/builder / Builder reads the plan after a compaction
Check: Let the builder session compact. Before the next stage, the builder reads the status block, the heading map, the active change section, the project values and the test guide. It does not read the whole plan.

spec: workflow/builder / New builder frees a branch in a clean worktree
Check: Start a new builder session while a clean worktree holds the plan branch. The builder runs `git switch --detach` in that worktree and checks the branch out in its own.

spec: workflow/builder / New builder finds a plan on a branch with no worktree
Check: Leave the plan on an unmerged local branch that no worktree holds, then start a new builder session. The builder finds the plan with `git ls-tree -r --name-only <branch> -- plans/` and uses the copy on that branch.

spec: workflow/builder / New builder stops on a dirty worktree
Check: Start a new builder session while the worktree of the plan branch has uncommitted changes. The builder stops and asks you.

spec: workflow/builder / Builder blocks the archive of an unproved scenario
Check: Leave a scenario with no test and no manual check, and no owner answer in the plan. The builder does not archive the change.

spec: workflow/builder / Builder runs the coverage check again after the fix stages
Check: Let the fix stages of a change land. The builder runs `spec_coverage.py --change <name>` again and appends its output as a new `Tests:` entry before the archive.

spec: workflow/builder / Builder archives a reviewed change
Check: Let a change pass its review with a test or a manual check for every scenario. The builder archives it with "Sync now". `openspec validate --specs --strict` passes before the commit.

spec: workflow/builder / Builder archives the plan with the last branch
Check: Before the last branch of a plan merges, look at that branch. The plan is in `plans/archive/`, and its status block says that all changes are merged and the plan is done.

spec: workflow/builder / Builder frontmatter declares both hooks
Check: Load the builder skill in Claude Code. Its frontmatter names the PreToolUse hook for `stash_guard.py` and the PostToolUse hook for `context_report.py`. Each hook command runs its script in `.claude/skills/builder/scripts/`.

spec: workflow/builder / Builder stops on a missing tool
Check: Remove a tool that the compatibility list names, then start a builder session. The builder stops and gives the install step from the README.

spec: workflow/builder / Builder reports a newer release
Check: Start a builder session while `gh skill update --dry-run` reports a newer release. The builder tells you and goes on.

spec: workflow/builder / Builder names each worker call by its stage
Check: Let the builder start a worker for a stage. The `description` of its `Agent` call starts with "Stage " and the stage number, for example "Stage 2: write the parser".

spec: workflow/builder / Worker reads the named principles
Check: Give a worker a brief that names design principles. You see the worker read them, and the `testing` skill, before its first edit.

spec: workflow/builder / Worker reads the testing skill
Check: Start a worker on a stage. You see the worker read the `testing` skill before its first edit.

spec: workflow/builder / Brief holds the project's command rows
Check: Use a project whose values table has rows that name commands. Read a worker brief that the builder writes. It copies each of those rows as they stand.


## reviewer

spec: workflow/reviewer / Finding names its requirement and severity
Check: Let the reviewer report a V#, a G# or an R#. The finding names a requirement or states "no requirement", and it carries a severity.

spec: workflow/reviewer / Cosmetic finding is a V# or a G#
Check: Let the reviewer find a cosmetic problem. It reports a V# against a `conventions/` capability at SUGGESTION, or a G#. It does not use C#.

spec: workflow/reviewer / Finding IDs continue across reviews
Check: Run a second review of one change. The new IDs continue after the highest ID of the first review.

spec: workflow/reviewer / Review reports an unproved scenario
Check: Make `spec_coverage.py --change <name>` report a scenario with no test and no manual check. The review reports a V# at CRITICAL that names the scenario.

spec: workflow/reviewer / Review reports a tag with no scenario
Check: Make `spec_coverage.py --change <name>` report a tag that names no scenario. The review reports a V# at WARNING.

spec: workflow/reviewer / Review reports a break with no reason
Check: Review code that breaks a design principle, where `design.md` gives no reason. The review reports a V# against the capability.

spec: workflow/reviewer / Review reports a comment that hides the code
Check: Review code with a comment that is long or restates the code. The review reports a V# against `conventions/code-comments`.

spec: workflow/reviewer / Spec audit reports no retro
Check: Run `/reviewer spec:all`. The report holds V#, G# and R# only, and the reviewer has run `spec_coverage.py --all`.

spec: workflow/reviewer / Spec audit inside a plan writes into the plan
Check: Let a spec audit run inside a plan, for example the baseline step of the planner. The report goes into that plan under `## Review results`.

spec: workflow/reviewer / Spec audit with no plan reports in the chat
Check: Run `/reviewer spec:all` with no plan. The report is in the chat. Each V# and G# becomes an F# in the open-work file, or goes to you if the project has none.

spec: workflow/reviewer / Review checks a new test against the testing rules
Check: Review a change that adds a test. The reviewer reads the `testing` skill and checks the test against its rules. A test that breaks a rule is a finding.

spec: workflow/reviewer / Reviewer uses the base branch that the builder gives
Check: Run the reviewer on the second change of a group, with the branch of the first change as the base. The reviewer reads the diff against that branch, not against `main`.

spec: workflow/reviewer / Reviewer opens an issue for an approved proposal
Check: Approve a framework P#. The reviewer opens an issue with the label `proposal`. The issue names the ID, the target file, the change text and the evidence.

spec: workflow/reviewer / Reviewer opens no issue for a declined proposal
Check: Decline a framework P#. The reviewer opens no issue, and the plan records your answer.

spec: workflow/reviewer / Proposal issue holds the context sections
Check: Let the reviewer write the body of a proposal issue. It holds Situation, What happened, Why the current rule misses it, Proposal, Evidence and Cost of no change. The third section quotes the current text of the target file.

spec: workflow/reviewer / Proposal issue names no project
Check: Read the title and the body that the reviewer shows you for a proposal issue. They name no project and hold no private path and no code from the project. You see the full title and body before the reviewer opens the issue.

spec: workflow/reviewer / Reviewer fixes the label and the title after it opens the issue
Check: Let the reviewer open a proposal issue. You see `gh issue view <n> --json labels,title` run. If the label `proposal` is missing or the title differs, you see `gh issue edit` fix it.


## gopher

spec: workflow/gopher / Gopher changes no file
Check: Send the gopher a question, then run `git status`. The gopher has edited no file.

spec: workflow/gopher / Caller runs the gopher on a small model
Check: Start a gopher from a caller. The call sets the model to Haiku and the effort to low.

spec: workflow/gopher / Gopher answers in the requested form
Check: Ask the gopher for a list of `file:line`. The answer is a list of `file:line` pointers with no other prose.

spec: workflow/gopher / Gopher quotes only the proof
Check: Ask the gopher for a fact. It quotes only the lines that prove the fact.

spec: workflow/gopher / Worker searches itself for a known place
Check: Give a worker a task where it knows the file and the function. It searches with `rg` and a ranged read, and calls no gopher.

spec: workflow/gopher / Worker calls a gopher for an unknown place
Check: Give a worker a task that needs more than about three searches in unknown places. The worker calls a gopher.

spec: workflow/gopher / Plan holds no gopher answer
Check: Let a gopher answer the builder. The builder writes no part of the answer into the plan.


## testing

spec: workflow/testing / Test carries a tag line
Check: Let a test worker write a test for a scenario. A comment right above the test holds `spec: <capability> / <Scenario name>`.

spec: workflow/testing / One test proves one scenario
Check: Look at a scenario that has an automated proof. One test proves it, in the folder of its capability.

spec: workflow/testing / Defect fix starts with a failing test
Check: Let a fix bring code back to its specified behavior. The fix starts with the failing test of the scenario that it adds.

spec: workflow/testing / Test asserts only what a caller sees
Check: Read the asserts that a test worker writes from the THEN clauses. They read the output, the exit code or a public result, and no private field.

spec: workflow/testing / Guide holds the required sections
Check: Write a project test guide from the template. It holds `## Commands`, the test levels, the test paths and the manual check document.

spec: workflow/testing / Commands come from the guide
Check: Let the planner or the builder need a test command. It takes the command from the guide that the "Test guide" row names.

spec: workflow/testing / Manual check carries a tag
Check: Look at a scenario that has a manual check. The check is a step in the manual check document with a `spec:` tag line.

spec: workflow/testing / Change archives with open manual checks
Check: Archive a change that has a manual check that you have not run. The change archives, and the merge commit names the open manual check.

spec: workflow/testing / Test worker writes the flow test first
Check: Let the last change of a group hold a flow scenario. The test worker of that change writes the flow test in its test stage.

spec: workflow/testing / Skill-text scenario gets a manual check
Check: Look at a scenario that only a skill text proves. `tests/MANUAL_CHECKS.md` holds a step with the tag of that scenario.


## skill-install

spec: distribution/skill-install / Install writes both skill folders
Check: Run the two install commands in a project. Each skill is in `.agents/skills/<name>/` and in `.claude/skills/<name>/`, and the two copies of a file have the same bytes.

spec: distribution/skill-install / Update takes the newest release
Check: After a new release, run the two install commands in a project. The installed skills match the newest release tag.

spec: distribution/skill-install / Merged plan has a release tag
Check: Let the builder merge the last branch of a plan into `main`. The builder pushes `main` and creates a release tag with release notes.

spec: distribution/skill-install / Skill holds only two agent-specific sections
Check: Search a skill for agent-specific text. The text is only in an "In Claude Code" section or an "In other tools" section.

spec: distribution/skill-install / OpenSpec skills are in the project
Check: Run the init command in a project. `.agents/skills/openspec-*` exists in the project.

spec: distribution/skill-install / Start check stops on copies that differ
Check: In a project, change one file of `.claude/skills/builder/` so that it differs from its copy in `.agents/skills/builder/`. Start a planner session, then a builder session. Each one stops at start and names the two install commands.

spec: distribution/skill-install / Start check adds the framework block
Check: In a project whose `AGENTS.md` has no mvw-skills block, start a planner session. `AGENTS.md` now holds the block between the two markers, and the planner tells you to commit `AGENTS.md`.

spec: distribution/skill-install / Newer release does not stop a session
Check: Start a planner or builder session while a newer release exists. The session tells you and goes on.
