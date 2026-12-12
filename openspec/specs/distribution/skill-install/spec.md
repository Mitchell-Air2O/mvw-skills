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
`skills/reviewer/scripts/`, `plan_check.py` and `agents_block.py` in
`skills/planner/scripts/`, and `spec_coverage.py` in `skills/testing/scripts/`. The subagent prompt files SHALL sit in
`agents/` folders of the skills, and no `.claude/agents/` file SHALL exist.

#### Scenario: Scripts sit in the skill that runs them

- **WHEN** a person lists `skills/*/scripts/`
- **THEN** each of the six scripts is in the folder named above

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

### Requirement: The start check stops on installed copies that differ

At start, the planner and the builder SHALL compare `.agents/skills/<name>/` with
`.claude/skills/<name>/` for each mvw skill, with
`git diff --no-index --quiet .agents/skills/<name> .claude/skills/<name>`. If a pair
differs, they MUST stop and tell the owner to run the two install commands.

#### Scenario: Start check stops on copies that differ

- **WHEN** one file of `.claude/skills/builder/` differs from its copy in
  `.agents/skills/builder/`
- **THEN** the planner and the builder stop at start and name the two install commands

### Requirement: The skill texts state each rule in place

The skill texts and the prompt files SHALL state each rule in place. They MUST NOT cite a
decision of a plan by number ("Decision N"), because each project plan numbers its own
decisions. The one exception is the example plan in the planner skill.

#### Scenario: Skill texts cite no plan decision

- **WHEN** a test searches `skills/*/SKILL.md` and `skills/*/agents/*.md` for "Decision"
  and a number
- **THEN** it finds only the example plan line of the planner skill

### Requirement: The start check adds the framework block to AGENTS.md

At start, the planner and the builder SHALL run
`python3 .agents/skills/planner/scripts/agents_block.py`. When it changes `AGENTS.md`,
they SHALL tell the owner to commit it. The block holds the framework's agent
instructions from `skills/planner/agents-block.md`, so a project gets them with the
skills, and the project's own text stays.

#### Scenario: Start check adds the framework block

- **WHEN** the planner starts in a project whose `AGENTS.md` has no mvw-skills block
- **THEN** it runs `agents_block.py`, and `AGENTS.md` holds the block
- **AND** the planner tells the owner to commit `AGENTS.md`

### Requirement: The framework block holds the owner's working rules

`skills/planner/agents-block.md` SHALL hold the owner's working rules, so that each
project gets them in `AGENTS.md` and no user-level instruction file is needed. Its `###`
sections SHALL be: Who I am, Reading my messages, Writing style, Commits, pull requests
and releases, Logic flows, Design, Verification, Hardware bench work, Response length,
Scope, Plans and Audits.

#### Scenario: Framework block holds the working rules

- **WHEN** a person lists the `###` headings of `skills/planner/agents-block.md`
- **THEN** they are the twelve sections named above, in that order

### Requirement: agents_block.py adds or updates the block and nothing else

`agents_block.py [<project folder>] [--block <file>]` SHALL put the block between the
lines `<!-- mvw-skills:start -->` and `<!-- mvw-skills:end -->` of `AGENTS.md`. It SHALL
append the block when there is none, create `AGENTS.md` when there is none, replace only
the text between the markers when it differs, and write nothing when it is the same. It
SHALL keep the line endings of the file and MUST NOT change text outside the markers.

#### Scenario: Block script appends the block to an AGENTS.md without one

- **WHEN** `AGENTS.md` holds project text and no markers
- **THEN** the file ends with the block between the markers, after one blank line
- **AND** the project text before it has the same bytes
- **AND** the script prints "AGENTS.md: added the mvw-skills block" and exits 0

#### Scenario: Block script creates AGENTS.md

- **WHEN** the project folder has no `AGENTS.md`
- **THEN** the script creates it with the block between the markers
- **AND** it prints "AGENTS.md: created with the mvw-skills block" and exits 0

#### Scenario: Block script replaces an old block

- **WHEN** the text between the markers differs from the block
- **THEN** only the text between the markers changes
- **AND** the script prints "AGENTS.md: updated the mvw-skills block" and exits 0

#### Scenario: Block script leaves a current block alone

- **WHEN** the text between the markers is the block
- **THEN** the script does not write the file
- **AND** it prints "AGENTS.md: the mvw-skills block is up to date" and exits 0

#### Scenario: Block script keeps the line endings

- **WHEN** `AGENTS.md` uses CRLF line endings
- **THEN** each line of the written file ends with CRLF

### Requirement: agents_block.py refuses broken markers and warns about a hiding CLAUDE.md

`agents_block.py` MUST exit 1 and write nothing when `AGENTS.md` holds one marker without
the other, or a marker more than one time. It SHALL print a warning for each `CLAUDE.md`
in the project folder or above it that holds no line `@AGENTS.md`, because Claude Code
then does not read `AGENTS.md`. The warning does not change the exit code.

#### Scenario: Block script refuses broken markers

- **WHEN** `AGENTS.md` holds the start marker and no end marker
- **THEN** the script exits 1, prints a line that starts with
  "AGENTS.md: broken mvw-skills markers", and does not write the file

#### Scenario: Block script warns about a CLAUDE.md that hides AGENTS.md

- **WHEN** the project folder holds a `CLAUDE.md` with no line `@AGENTS.md`
- **THEN** the script prints a line that starts with "WARNING:" and names that file
- **AND** it still writes the block and exits 0

### Requirement: The skills check for a newer release at start

The planner and the builder SHALL run `gh skill update --dry-run` at start. If a newer
release exists, they SHALL tell the owner and go on. The owner SHALL run the two install
commands and commit.

#### Scenario: Newer release does not stop a session

- **WHEN** a newer release exists at the start of a planner or builder session
- **THEN** the session tells the owner and goes on
