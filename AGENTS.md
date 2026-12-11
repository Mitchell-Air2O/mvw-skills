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
<!-- mvw-skills:end -->
