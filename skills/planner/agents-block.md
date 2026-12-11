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
