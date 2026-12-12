# mvw-skills

mvw-skills is an Agent Skills framework on top of OpenSpec 2.3.x. Each skill is a
folder `skills/<name>/` with a `SKILL.md`, its scripts and its prompt files. A project
installs the skills with `gh skill`. Claude Code, Codex, Gemini CLI and Cursor can read
them.

## Skills

| Skill | Does |
|---|---|
| `planner` | Interviews the owner (the grill), splits the work into OpenSpec changes and merge groups, writes each change folder with the OpenSpec CLI, and writes the plan. |
| `builder` | Runs an approved plan in one session: a branch for each change, a test worker first, then the implementation workers, a review of each diff, and a check and merge of each merge group. |
| `reviewer` | Reviews one OpenSpec change of a plan, or audits the code against the specs. Then it runs a retro on the sessions of the plan. |
| `gopher` | A read-only research subagent. It answers one question about the code with pointers and facts. |
| `design-principles` | The 12 design principles that the planner, the builder, the worker and the reviewer read. |
| `testing` | The test rules, the tag rule that links a test to its scenario, the template of a test guide, and `spec_coverage.py`. |

## How the work flows

1. The planner writes the plan `plans/<NAME>_PLAN.md`. The plan ties one or more OpenSpec
   changes together.
2. The builder runs the plan. It gives each change one branch.
   - The test worker writes the tests first.
   - The implementation workers make the change after.
3. The reviewer reviews each change.
4. Every scenario of a spec has a tagged test or a manual check. The tag rule is in the
   `testing` skill.
5. The builder checks and merges each merge group.

## Install

### Once per PC

- `gh` 2.95 or later.
- The OpenSpec CLI at the tested version:
  `npm install -g @fission-ai/openspec@2.3.0`.
- `rg`: `winget install BurntSushi.ripgrep.MSVC`.
- Python 3.

### Once per project

1. Run this command at the project root:

   ```bash
   openspec init --scope project --tools claude,codex,gemini,cursor
   ```

2. Run the two install commands. `gh skill install` takes one `--agent` value in each
   run. Both commands take the newest release tag.

   ```bash
   gh skill install Mitchell-Air2O/mvw-skills --all --force --agent claude-code
   gh skill install Mitchell-Air2O/mvw-skills --all --force --agent codex
   ```

   - The first command writes `.claude/skills/`, which Claude Code reads.
   - The second command writes `.agents/skills/`. Codex, Gemini CLI and Cursor share it.
3. Start a planner session. Its start check adds the framework block to `AGENTS.md`,
   between two markers, and keeps the project's own text. The block holds the framework
   instructions and the owner's working rules, so no user-level `CLAUDE.md` is needed.
   Commit `AGENTS.md`.
4. In `AGENTS.md`, fill the values table. Set the test guide, the change folder
   `openspec/changes/`, and the plans, tracked in `plans/`. Write them outside the
   block.
5. Claude Code reads `AGENTS.md` only when no `CLAUDE.md` is in the project folder or
   above it. So delete a `CLAUDE.md` that only imports `AGENTS.md`, or make each
   `CLAUDE.md` hold the line `@AGENTS.md`. The start check warns about a `CLAUDE.md`
   that does not. For Gemini CLI, name `AGENTS.md` in `context.fileName` of
   `.gemini/settings.json`.
6. For a project on the old plugin:
   - run `claude plugin uninstall workflow@mvw-skills --scope project`;
   - delete the plugin's `enabledPlugins` and `extraKnownMarketplaces` entries from
     `.claude/settings.json`.
7. Commit. A team member gets the skills from the project's git.

### Update

Run the two install commands again, and commit. `--force` overwrites the old copies and
adds a skill that a new release adds. A release that removes a skill names the folders
to delete in its notes.

## Releases

Each merged plan of mvw-skills ends with a release tag, made with `gh release create`.
The first release of this layout is `v0.2.0`.

## Proposals

A framework proposal (P#) that the owner approves at a review becomes a GitHub issue
with the label `proposal`.

## Work on mvw-skills

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
openspec validate --specs --strict
```

The test guide is `tests/README.md`.

For the sessions in mvw-skills to load the skills, run the two install commands with
`.` in place of the repository name, and add `--from-local`:

```bash
gh skill install . --from-local --all --force --agent claude-code
gh skill install . --from-local --all --force --agent codex
```

`.agents/skills/` and `.claude/skills/` hold installed copies. `.gitignore` excludes
them, so a new worktree has none. In each new worktree, run the two install commands
above, with `.` and `--from-local`, before you run a skill or its scripts there. Edit
only `skills/`.

## Credits

The grill in `planner` adapts the `grilling` skill, and the retro in `reviewer` adapts
the `retro` skill, from [mattpocock/skills](https://github.com/mattpocock/skills)
(MIT, copyright Matt Pocock). See `LICENSE`.

## License

MIT. See `LICENSE`.
