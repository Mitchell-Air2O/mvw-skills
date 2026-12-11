# distribution/skill-install Specification

## Purpose

mvw-skills is a standard Agent Skills repository. A project installs the skills and
updates them with two `gh skill` commands (one for each agent folder), and commits the
result, so the skills are agent-neutral and need no clone of mvw-skills on the PC.

## Requirements

### Requirement: The repository is a standard Agent Skills repository

Each skill SHALL be `skills/<name>/SKILL.md` at the repository root, with its scripts,
prompt files and references in the same folder. The skills SHALL be planner, builder,
reviewer, gopher, design-principles and testing. The repository MUST NOT hold a Claude
plugin: no `.claude-plugin/` folder, no `plugins/` folder and no sync script.

#### Scenario: Skills sit under skills

- **WHEN** a person lists `skills/*/SKILL.md`
- **THEN** the list holds the six skills

#### Scenario: Repository holds no plugin files

- **WHEN** a person looks for `.claude-plugin/` and `plugins/`
- **THEN** neither one exists

### Requirement: Two commands install and update the skills

A project SHALL install and update the skills with two commands at its root, one for each
folder, because `gh skill install` takes one `--agent` value in each run:
`gh skill install Mitchell-Air2O/mvw-skills --all --force --agent claude-code` writes
`.claude/skills/`, and the same command with `--agent codex` writes `.agents/skills/`,
which Codex, Gemini CLI and Cursor share. Both SHALL take the newest release tag. The
copies SHALL have the same bytes. The project SHALL commit the result.

#### Scenario: Install writes both skill folders

- **WHEN** a project runs the two install commands
- **THEN** each skill is in `.agents/skills/<name>/` and in `.claude/skills/<name>/`
- **AND** the two copies of a file have the same bytes

#### Scenario: Update takes the newest release

- **WHEN** a project runs the two install commands after a new release
- **THEN** the installed skills match the newest release tag

### Requirement: Each merged plan of mvw-skills ends with a release

Each merged plan of mvw-skills SHALL end with a release tag `v<version>`, made with
`gh release create` with notes from the commits of the branch. The merge procedure SHALL
use `git merge --no-ff` into `main`, then `git push`, and SHALL open no pull request.

#### Scenario: Merged plan has a release tag

- **WHEN** the builder merges the last branch of a plan into `main`
- **THEN** the builder pushes `main` and creates a release tag with release notes

### Requirement: The skill files are agent-neutral

A project SHALL keep its instructions in `AGENTS.md` only. A skill SHALL hold
agent-specific text only in one short "In Claude Code" section and one "In other tools"
section. A project's `.claude/settings.json` MUST NOT hold a framework hook entry.

#### Scenario: Skill holds only two agent-specific sections

- **WHEN** a person searches a skill for agent-specific text
- **THEN** the text is in an "In Claude Code" section or an "In other tools" section

### Requirement: Each script and prompt file sits in the skill that uses it

The scripts SHALL sit in the skill folder that runs them: `stash_guard.py` and
`context_report.py` in `skills/builder/scripts/`, `session_digest.py` in
`skills/reviewer/scripts/`, `plan_check.py` in `skills/planner/scripts/` and
`spec_coverage.py` in `skills/testing/scripts/`. The subagent prompt files SHALL sit in
`agents/` folders of the skills, and no `.claude/agents/` file SHALL exist.

#### Scenario: Scripts sit in the skill that runs them

- **WHEN** a person lists `skills/*/scripts/`
- **THEN** each of the five scripts is in the folder named above

#### Scenario: Prompt files live in the skill folders

- **WHEN** a person lists the prompt files
- **THEN** they are `skills/builder/agents/worker.md`,
  `skills/builder/agents/test-worker.md`, `skills/reviewer/agents/reviewer.md` and
  `skills/gopher/agents/gopher.md`

### Requirement: OpenSpec skills install at project scope

Each project SHALL run `openspec init --scope project --tools claude,codex,gemini,cursor`,
so the OpenSpec skills live in the project and reach team members through git. After an
OpenSpec CLI upgrade, the owner SHALL run `openspec update` in each project and commit.
The mvw skill folders SHALL stay after `openspec update`.

#### Scenario: OpenSpec skills are in the project

- **WHEN** a project runs the init command
- **THEN** `.agents/skills/openspec-*` exists in the project

#### Scenario: Installed mvw skills are not tracked in mvw-skills

- **WHEN** a person runs `git check-ignore .claude/skills/planner/SKILL.md` in mvw-skills
- **THEN** git prints the path, because the installed copies are build output
- **AND** `git check-ignore .claude/skills/openspec-propose/SKILL.md` prints nothing

### Requirement: The skills check for a newer release at start

The planner and the builder SHALL run `gh skill update --dry-run` at start. If a newer
release exists, they SHALL tell the owner and go on. The owner SHALL run the two install
commands and commit.

#### Scenario: Newer release does not stop a session

- **WHEN** a newer release exists at the start of a planner or builder session
- **THEN** the session tells the owner and goes on
