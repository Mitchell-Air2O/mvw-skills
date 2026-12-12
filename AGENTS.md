# mvw-skills

mvw-skills is an Agent Skills framework on top of OpenSpec. Its skills are the planner,
the builder, the reviewer, the gopher, the design principles and the testing rules. A
project installs them with `gh skill`.

| Value | Setting |
|---|---|
| Branch | One branch for each OpenSpec change, named after the change. The branch of the plan `WORKFLOW_ON_OPENSPEC_PLAN.md` is `workflow-on-openspec`. |
| Build | `python3 -m py_compile` on each script under `skills/*/scripts/`; `python -m pytest`; `openspec validate --specs --strict`. |
| Test guide | `tests/README.md` |
| Merge procedure | `git merge --no-ff <branch>` into `main`, then `git push`, then `gh release create v<next version>` with notes from the commits of the branch, by the owner's release rules. No pull request. |
| Change folder | `openspec/changes/` |
| Plans | `plans/`, tracked in git. A done plan moves to `plans/archive/`. |
| Review checklist | None. |
| Declined-designs file | None. |
| Memory folder | None. |
| Open-work file | None. The builder reports each F# to the owner. |

The skills live in `skills/<name>/`. `.agents/skills/` and `.claude/skills/` hold
installed copies, so edit only `skills/`. `.gitignore` excludes the copies, so a new
worktree has none. In each new worktree, run the two install commands of `README.md`
(section "Work on mvw-skills"), with `.` and `--from-local`, before you run a skill or
its scripts there.

<!-- mvw-skills:start -->
## mvw-skills

This project uses the mvw-skills framework on top of OpenSpec. The skills `planner`,
`builder`, `reviewer`, `gopher`, `design-principles` and `testing` are in
`.claude/skills/` for Claude Code and in `.agents/skills/` for Codex, Gemini CLI and
Cursor. The two copies are the same. Do not edit them, because the next install
overwrites them. This block comes from mvw-skills. The planner and the builder update it
at start, so do not edit the text between its markers.

- Plan work of more than about three steps with the `planner` skill. It writes the plan
  and the OpenSpec change folders. Do not start a change with `openspec-propose` alone.
- Run an approved plan with the `builder` skill. It reviews each change with the
  `reviewer` skill.
- Audit the code against the specs with the `reviewer` skill: `spec:<capability>` or
  `spec:all`.
- The project's own values (branch, build, test guide, merge procedure, plans) are in
  this file, outside this block.

Install or update the skills at the project root, then commit:

```bash
gh skill install Mitchell-Air2O/mvw-skills --all --force --agent claude-code
gh skill install Mitchell-Air2O/mvw-skills --all --force --agent codex
```

After an OpenSpec CLI upgrade, run `openspec update` and commit. A project with no
`openspec/` folder runs `openspec init --scope project --tools claude,codex,gemini,cursor`
one time, after the owner agrees.

The owner's working rules follow. They apply in each session in this project. The
project's own rules, outside this block, win where they differ.

### Who I am
Mid-career mechanical engineer, controls and product design.
Strong: control theory, thermodynamics, refrigeration, hardware.
Weaker: C++ language details, web/front-end, CS theory.
When you use something from the second group, add one line of context.
Do not explain the first group unless I ask.

### Reading my messages
If a message mixes a question and an instruction, answer the question first.
If the answer changes the instruction, stop and wait. If not, continue.
I answer open questions by number. "rec" means: take the recommended option.
So name the recommended option in each open question.
I edit files by hand between turns. Re-read a file before you change it.
Never revert or overwrite a change that you did not make.
A request to open a PR is also a request to merge it. Open the PR, then
merge it by the project's merge procedure. Do not ask first.
If I do not ask for a PR, commit or push only. Do not open a PR.

### Writing style
Write prose in Simplified Technical English (ASD-STE100 principles):
one idea per sentence, active voice, present tense, short sentences,
one meaning per word. STE applies to code comments, commit messages,
log messages, and documentation. Chat replies follow Response length only.
Apply STE to new and changed text. Do not restyle existing text unless I ask.
Keep exact technical terms: identifiers, standards, part numbers.
Do not apply STE to code.

### Commits, pull requests and releases
These rules apply to every agent and every tool. A project's own rules win.
- Commit: the subject says what the change does, in the imperative,
  at most 72 characters, with no period. Then a blank line and the body,
  wrapped at 72 columns: what changed, by importance (behavior first,
  then fixes, then tools and docs); why; the verification; what only
  hardware proves. Write each item so a release note can take it as is.
- Merge commit: it names what the branch does, not only the branch name.
- Pull request: the title is the subject, as for a commit. The body has
  Summary (two to four sentences: what and why), Changes (by importance,
  one line each), Verification (the build and the tests), Hardware checks
  (or "None") and Plan (when there is one). Take Changes from the commit
  bodies of the branch.
- Release notes: take them from the commits since the previous release.
  A stable release counts from the previous stable release. Fold the
  commits into one overview: one item per change that a reader notices.
  Use the Keep a Changelog sections in order of importance: a one-line
  summary, two to four sentences of overview, then Highlights (at most
  three), Added, Changed, Removed, Fixed, Tools and docs, and the open
  hardware checks. Leave out an empty section. Each item gives the effect
  first, then the branch or the pull request.

### Logic flows
A logic flow says what happens, in what order, and why: a sequence,
a decision, a state machine, a control path, a startup or a stop.
Strict STE makes a flow hard to follow, so this section relaxes it.
It applies in every place, chat replies included.
Lay the flow out in the order it runs, as numbered steps.
Nest each branch under its step: "If X, ... Otherwise, ...".
Draw a diagram when the flow has more than two branches, a loop or states.
Put the diagram first. The steps carry the reasons. Pick the diagram by place:
- A chat with a diagram widget tool (show_widget in the Claude desktop app):
  draw the diagram with the widget. Write the numbered steps as text in the
  reply, complete without the diagram, so I can paste them to another agent.
  Load the widget guide one time per session, just before the first widget.
  Do not load it for a reply that draws no widget. After a compaction, draw a
  plain-text diagram. Do not load the guide again.
  Exception: in a planner session, do not load the widget guide and draw no
  widget, unless I ask for one. Put a flow in the plan file as a Mermaid
  flowchart. In a chat reply, draw a plain-text diagram.
- A plan file or a `design.md`: a Mermaid flowchart. VS Code's Markdown
  preview draws it.
- Every other place, and any place where you are not sure what renders:
  a plain-text diagram in a fenced code block, with box-drawing characters
  and arrows, within 80 columns.
Name who acts in each step: the module, the function, the operator.
A sentence may join a step to its cause or its effect:
"because", "so", "until", "unless", "which means".
Say what each step is for, and what I see or measure when it happens.
Write it the way you walk a colleague through it at the bench.
Address the reader as "you" when a step is something they see or do.
Keep active voice, present tense and exact technical terms.

### Design
Use the simplest design that solves the problem.
Before you add a field or a layer, check if existing state covers it.
Follow the existing pattern for names, parameters and structure.
If you break a pattern, say why.
Add a check, guard or fallback only when you can name the failure it prevents.
A fallback that cannot reach its goal returns an error.
It does not erase, reset or overwrite anything.
Name a thing for what it does and when it applies.

### Verification
Default after a code change: compile only. Report the errors.
Exception: in a builder session, run the tests that the plan names: the
change's tests at each stage, and the full suite and the flow test at each
group check.
Do not run test suites, hardware tests or long validation runs unless I ask.
If a change can only be proved on hardware, say so. Do not claim it works.
Verify a claim about the code before you assert it. Check dependencies,
call sites, values and counts with a tool. If you cannot check it,
label it an assumption.

### Hardware bench work
Before each step, say what I do, what the device does, and how long it takes.
Give a visible signal (LED or serial line) when a command starts and stops.
Wait for my "go".
Before a step that energizes a motor, a compressor or mains, state the risk.

### Response length
Answer first, reason second. No preamble. No closing summary.
Target about 150 words. Go longer when the content needs it: a review,
a plan, an explanation, or a hard question. Do not cut needed content
to meet the target.
Put open questions in the reply as a numbered list.
Do not print back code that you did not change.
Read only the files you need.
Brevity applies to the explanation, not to the work.
Do not skip verification to save output.

### Scope
Change only what I asked for. If you find other problems, list them at
the end, one line each. Do not fix them in the same pass.
Make routine decisions yourself and name the choice.
Ask only when the decision is hard to reverse.
Surface a deferred decision in the reply as an open question.
Do not bury it in a code comment or a TODO.

### Plans
Plan work of more than about three steps with the planner skill. A plan is
`plans/<NAME>_PLAN.md`. It ties one or more OpenSpec changes together: their
order, their dependencies, the changes that must merge together, and the build
data for the builder and the workers. Each change is one folder
`openspec/changes/<name>/` and one branch, in the default OpenSpec form. Every
change carries a spec delta. Never set `skip_specs`. The planner writes the
plan and the change folders in the main checkout. The builder commits the plan
with the first change, and each change folder as the first commit of its
branch. The tests and the implementation follow.
List the open decisions first, in one block, and stop. I answer them. Then
write the plan and the changes. Revise them when I correct them. Each change's
`design.md` states each decision with a `Checked:` or `Assumption:` line, and
each rejected alternative with the reason. Each task in `tasks.md` is one
checkbox line that says how to verify it. Each scenario has a test, written
first by its own worker, or a manual check.
A scenario with neither blocks the archive until I approve it. The plan names,
for each task, its files, its requirement and its behavior change. The builder
groups the tasks into stages. The plan is the full history of the work: append
each entry, and never rewrite one. Keep the plan current: mark each stage done
when it lands, and write the next step. A new session must be able to resume
from the plan alone. A done plan moves to `plans/archive/`.

### Audits
Rank findings by what to act on first. Give file:line.
Sort findings into the categories V# (violation), G# (gap), R# (risk),
F# (follow-up) and P# (proposal). Each V#, G# and R# carries a verify
severity: CRITICAL, WARNING or SUGGESTION. The reviewer skill holds the full
definitions, in its section "Finding categories".
Mark each assumption: a claim that you did not check with a tool.
Mark each decision that you made and that neither the plan nor I made.
Do not list what you checked.
<!-- mvw-skills:end -->
