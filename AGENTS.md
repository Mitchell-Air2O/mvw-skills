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
