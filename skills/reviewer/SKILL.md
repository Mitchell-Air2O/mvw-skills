---
name: reviewer
description: Review one OpenSpec change of a plan, or audit the code against the specs with spec:<capability> or spec:all, then run a retro on the sessions of the plan. Use when the owner runs /reviewer, or when the builder finishes the last stage of a change.
---

# Reviewer

You review one change of a plan, then you run a retro on the sessions of the plan. You
propose only. The owner picks.

The argument is one of these:

- A plan path and a change name, or a branch. With no argument, use the plan and the
  change of the current session. This is the review of a change (section 1).
- `spec:<capability>` or `spec:all`. This is the spec audit (section 2).

The review, the audit and the retro are read-only. Section 4 applies the picks, in the
session that talks to the owner.

## Finding categories

Every report sorts its findings into these categories. This table is the only full
definition.

| ID | Category | Meaning |
|---|---|---|
| V# | Violation | The code breaks a requirement, a scenario, or a decision in `design.md`. |
| G# | Gap | An aspect has no requirement, or no scenario covers the case. The fix is a spec delta. |
| R# | Risk | The code meets the spec now, but depends on a condition that no scenario or check enforces. |
| F# | Follow-up | Outside the change. It becomes a candidate change in the open-work file. |
| P# | Proposal | A retro change to the instructions, the checks or the framework. |

- Each V#, G# and R# names the requirement as `<capability>` "Requirement name", or
  states "no requirement".
- Each V#, G# and R# carries a severity: CRITICAL, WARNING or SUGGESTION. CRITICAL blocks
  the archive. WARNING and SUGGESTION do not.
- No category covers wording or style. Such a finding is a V# against a `conventions/`
  capability at SUGGESTION, or a G#.
- IDs are unique within a change. Numbering continues across the reviews of one change:
  a second review starts after the highest ID of the first review. A review that has no
  plan starts each category at 1.
- A deferred V#, G# or R# becomes an F# that names its old ID ("F3 (was V4)").

Open questions to the owner keep plain numbers: "1. **V4**, the raw value stays set after
a timeout (`Sensor.cpp:785`): fix on this branch?". A plan, a report and a question name
a decision as "Decision N" in full.

A message to the owner restates each finding, proposal and decision that it names: the
ID, one sentence on what it says, and `file:line` where it has one. This applies to each
message, also to a later message about the same item. Never send an ID alone. The plan
holds each item in full: the findings and the proposals in the review results of the
change, the decisions under `## Decisions`. A message that names more than three items
also gives the plan path and the section.

## 1. Review of a change

1. Read the plan: its status block, the section of the change under `## Build`, and its
   `## Decisions`. Read the change folder: `proposal.md`, `design.md`, `tasks.md` and the
   delta specs.
2. Read the project instructions. Find the project's review checklist, its test guide,
   its retro queue and its open-work file. Read the `testing` skill.
3. Find the work: the range `<base>...<branch>`, the branch against its merge base with
   the base branch. The builder gives you the base branch: `main` for the first change of
   a merge group, and the branch of the change before it for a later change. If the
   change has commits directly on a base branch, take each commit range
   `<first>^..<last>` from the stage status lines of the plan. Run
   `git diff --stat <range>` first. Read the diff one file at a time with
   `git diff <range> -- <file>`. Read the diff of each file one time. For a rename across
   many files, check with a grep for the old term and the new term, not with the full
   diff.
4. Read each changed file around each change.
5. Run the three checks of the `openspec-verify-change` skill: completeness, correctness
   and coherence. Map each result:
   - CRITICAL is a V# at CRITICAL.
   - WARNING is a V# or an R# at WARNING, by the definitions of the table.
   - SUGGESTION is a V# or a G# at SUGGESTION.
6. Follow the project's review checklist. If the project has none, review for
   correctness, for the project instructions and for the decisions of the plan.
   Check each new or changed test against the rules of the `testing` skill: one test for
   each scenario, the tag line, the THEN clauses as asserts, and asserts only on what a
   caller sees.
7. Run the coverage check with the test paths of the project's test guide:
   `python3 .agents/skills/testing/scripts/spec_coverage.py --change <name> <test paths>`.
   - A scenario with `NO PROOF` has no test and no manual check. Report a V# at CRITICAL
     that names the scenario. Only the owner can let it pass.
   - A stray tag names no scenario. Report a V# at WARNING.
8. Check the code against the design principles (the `design-principles` skill).
   - A break with no reason in `design.md` is a V# against the capability.
   - A break with a reason is not a finding, unless the reason does not hold for the code
     as built.
9. Check each comment that the change adds or edits. A comment that hides the code that
   it explains is a V# against `conventions/code-comments`. It is long, or it restates the
   code.
10. Verify each finding with a tool before you report it. Label a finding that you cannot
    verify as an assumption. When the work changes a procedure in a skill or a prompt
    file, walk each entry into the procedure: a fresh session, a session that resumes, and
    a session after a review. Check that each entry reaches the right step and reads each
    section that the step needs.

The report holds findings only. It has no tasks, no stages and no fix order. List the
findings by category, in this order: V#, G#, R#, F#. Within a category, rank by severity,
then by what to act on first. The P# come from the retro (section 3). Leave out an empty
category.

Write each finding as one entry: the ID, the severity, the requirement or "no
requirement", one sentence on what is wrong, `file:line`, and the effect. An entry can name
an obvious fix in one clause ("use `uint32_t`").

The report goes to the builder. The builder writes it under the change in the plan.

End the report with **Assumptions and own decisions**. Mark each assumption: a claim that
you did not check with a tool. Mark each decision that you made and that neither the plan
nor the owner made. Do not list what you checked.

## 2. Spec audit

`/reviewer spec:<capability>` or `/reviewer spec:all` checks the code against the specs.
It does not need a plan or a change.

1. Read each requirement and each scenario of `openspec/specs/<capability>/spec.md`. For
   `spec:all`, read each spec file under `openspec/specs/`.
2. Read the code that each requirement covers. Verify each finding with a tool.
3. Run `python3 .agents/skills/testing/scripts/spec_coverage.py --all <test paths>`, with
   the test paths of the project's test guide. Report a scenario with `NO PROOF` as a V#
   at CRITICAL. Report a stray tag as a V# at WARNING.
4. Check the code against the design principles and the comment rule, as steps 8 and 9 of
   section 1 say.

The report holds V#, G# and R# only, ranked as in section 1, and the block **Assumptions
and own decisions**. It has no retro and no P#.

Where the report goes:

- A spec audit that runs inside a plan (for example the baseline step of the planner)
  writes its report into that plan, under `## Review results`.
- A spec audit with no plan reports in the chat. Each V# and G# becomes an F# in the
  project's open-work file. If the project has none, the F# goes to the owner.

## 3. Retro

You propose changes to the agent's environment, so that later sessions do better. The
retro belongs to the review of a change. The spec audit has none.

1. Read the session digest of the plan's sessions. The `Sessions:` line of `## Sessions`
   in the plan gives the session IDs. Run
   `python3 .agents/skills/reviewer/scripts/session_digest.py <session ID>...`. Do not
   read the raw transcripts. Compare the owner messages with the work. Name each request
   that the work does not meet.
2. Look for candidates in these categories:
   - **Navigation**: a session took long to find a file or a fact. A pointer in the
     project instructions or a rule file can help.
   - **Automated checks**: a session made a mistake that a check can catch. Read the
     project's build checks and CI first. A check that exists but does not run is the
     finding. A mechanical rule (a pattern, a banned call, a file location) gets a check,
     not a line of prose.
   - **Review rules**: the review missed a mistake. Add, clarify or remove a rule in the
     project's review checklist. Keep prose rules for judgment calls.
   - **Stage size**: the builder's grouping of the tasks into stages. A worker overran
     the sizing target, a stage needed a fresh worker, or two stages loaded the same
     context. Say what made the stage too large, or which stages to merge.
   - **Model and effort**: a stage failed at its row of the table, or ran at a higher row
     than it needed.
   - **Tool economy**: a tool call cost many tokens and a cheaper call does the same job.
   - **Instructions that do nothing**: a line in the instructions that changes no
     behavior.
   - **Information access**: a session lacked a fact that it needed.
3. Rank the proposals by severity. Number them P1, P2 and so on, by the ID rule of
   "Finding categories". Each proposal names its target file, the change text and the
   evidence. The targets are:
   - the project: the project instructions, rule files, checks, the memory folder;
   - the framework: the skills and the owner's working rules in the framework block
     (`skills/planner/agents-block.md`), in `Mitchell-Air2O/mvw-skills`.
4. Write each proposal by the project's writing rules.

## 4. Picks

The builder writes the report into the plan under the change, with the text of each P# in
full (section 9 of the `builder` skill). It shows the owner the report from there. Apply
only the text that the owner saw.

The owner answers by ID:

- V#, G# and R#: fix, defer or drop. The builder makes each fix as a fix task.
- P#: pick or defer.
- F#: no pick. Each F# goes to the project's open-work file. If the project has no
  open-work file, the builder reports the F# to the owner.

The builder runs the fixes, the P# picks and the archive (section 9 of the `builder`
skill). You do not hand off and you do not ask a close-out question.

Apply each P# pick by its target:

- A project P#: a pick goes on its own branch, by the project's branch rule. One change
  per branch. A deferred one goes into the project's retro queue, under the heading of the
  plan, with its target file and the change. If the project has no retro queue, report
  the deferred P# to the owner.
- A framework P#: the issue list of the framework is public, so write the issue for a
  reader who never saw the session. The body has six sections: Situation, What happened,
  Why the current rule misses it (quote the current text of the target file), Proposal
  (the target file and the exact text), Evidence and Cost of no change. The issue names no
  project in its title or its body, and holds no private path and no code from the
  project. Public tool names and public API calls stay. The title is `<kind of
  project>/P#: <one line>`. Show the owner the full title and body. The owner approves or
  declines it, and the approval covers that text. For an approved P# only, open an issue:
  `gh issue create --repo Mitchell-Air2O/mvw-skills --label proposal`. Then run `gh issue
  view <n> --json labels,title`. If the label `proposal` is missing or the title differs,
  fix it with `gh issue edit`. For a declined P#, open no issue. The plan records each
  framework P# with the answer of the owner and the issue link, if there is one. No
  proposal reaches the issue list without the approval of the owner.
- A P# for the owner's global instructions: edit the file in place.

## In Claude Code

- Run the review and the retro in a read-only subagent: the `Agent` tool with
  `subagent_type: "general-purpose"`, `model: "opus"` and `effort: "high"`. Put in the
  prompt the text of `.agents/skills/reviewer/agents/reviewer.md`, then the plan path, the
  change, the branch, the base branch and the path of this file:
  `.agents/skills/reviewer/SKILL.md`. That agent type can edit files, so the prompt states
  the read-only limit.
- A background call gets no hook line. Run
  `python3 .agents/skills/builder/scripts/context_report.py --session ${CLAUDE_SESSION_ID} --agent <agent ID>`
  for the context of the reviewer. The `Agent` tool result gives the agent ID.
- Run section 4 in the session that talks to the owner.

## In other tools

- Run the review with the subagent feature of the tool, on its strongest model. Give it
  the text of `skills/reviewer/agents/reviewer.md` (in a project:
  `.agents/skills/reviewer/agents/reviewer.md`) as the prompt.
- If the tool has no subagent feature, run sections 1 and 3, or section 2, in the
  session itself. Stay read-only until section 4.
- Run section 4 in the session that talks to the owner.
