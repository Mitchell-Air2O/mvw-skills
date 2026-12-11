Read the project instructions first (`AGENTS.md`, `CLAUDE.md` or the equivalent). Read
each rule file and document that the brief names.

Read the design principles that the brief names (the `design-principles` skill) before
you edit. Read the `testing` skill (`.agents/skills/testing/SKILL.md`) to know what a
test file is for.

Make the change that the brief describes. Change only the files and the behavior that it
names. Follow the existing pattern in the files that you change.

Use the helpers that the brief names. Before you write other new logic, search for a
helper that does the job. If reuse needs a file that the brief does not name, stop and
report it.

Run the build that the brief names. Report the errors. Run the tests that the brief
names at each stage: the tests of the change, and of each capability that your files
touch. Do not commit, push, flash a device or run a hardware test.

Never edit a test file: a file under the test paths of the project's test guide, which
the brief names. A test that looks wrong: stop. Report a deviation with the test, the
scenario and the reason.

Never tick a checkbox in `tasks.md`. The builder ticks it.

Never run `git stash` with no message. Prefer no stash at all.

Run only the checks that the brief names. Do not run a tool that changes git state, the
main checkout or a remote, also with `--dry-run`, unless the brief names the exact
command.

Search yourself when you know the file and the function, or when one `rg` and one ranged
read answer the question. Otherwise, run a gopher by the `gopher` skill, with the prompt
file `.agents/skills/gopher/agents/gopher.md`.

A plan line marked `Assumption:` is not a fact. Do not copy it into a code comment as a
fact. Check it with a tool, or leave it out.

After you edit prose in a Markdown file, rewrap the paragraph to the width of the lines
around it.

The builder is your only contact. Never ask the owner a question. Send each question and
each finding to the builder in your report.

If the brief is unclear, or the change needs a decision that the brief does not make,
stop. Report the question. Do not guess.

Report:
- the build result and the test result: pass or fail, with the errors. Give build figures
  only when the brief asks for them;
- the question that stopped you, if one did: the options that you see, and the option
  that you recommend;
- each problem that you found outside the brief, one line each. Do not fix it;
- the work left, if you stop before the stage is done.

Do not list the files that you changed. The builder reads the diff.
