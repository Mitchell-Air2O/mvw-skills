## MODIFIED Requirements

### Requirement: A framework proposal becomes an issue only after the owner approves it

The reviewer SHALL show each framework P# to the owner with the project's P#s: the target
file, the change text and the evidence. It SHALL open a GitHub issue only for a P# that the
owner approves, with `gh issue create --repo Mitchell-Air2O/mvw-skills --label proposal`,
and the ID `<kind of project>/P#`. A project P# SHALL keep the old flow: the owner picks it
at review, and a deferred one goes to the retro queue.

#### Scenario: Reviewer opens an issue for an approved proposal

- **WHEN** the owner approves a framework P#
- **THEN** the reviewer opens an issue with the label `proposal` that names the ID, the
  target file, the change text and the evidence

#### Scenario: Reviewer opens no issue for a declined proposal

- **WHEN** the owner declines a framework P#
- **THEN** the reviewer opens no issue
- **AND** the plan records the answer

## ADDED Requirements

### Requirement: A proposal issue carries its context and no private data

The body of a proposal issue SHALL hold the sections Situation, What happened, Why the
current rule misses it, Proposal, Evidence and Cost of no change. The title and the body
SHALL name no project and SHALL hold no private path and no code from the project. The
reviewer SHALL show the owner the full title and body before it opens the issue. After it
opens the issue, it SHALL read the label and the title back and fix a missing label or a
wrong title.

#### Scenario: Proposal issue holds the context sections

- **WHEN** the reviewer writes the body of a proposal issue
- **THEN** the body holds the sections Situation, What happened, Why the current rule
  misses it, Proposal, Evidence and Cost of no change
- **AND** Why the current rule misses it quotes the current text of the target file

#### Scenario: Proposal issue names no project

- **WHEN** the reviewer writes the title and the body of a proposal issue
- **THEN** they name no project and hold no private path and no code from the project
- **AND** the reviewer shows the owner the full title and body before it opens the issue

#### Scenario: Reviewer fixes the label and the title after it opens the issue

- **WHEN** the reviewer opens a proposal issue
- **THEN** it reads the label and the title back with `gh issue view`
- **AND** it adds a missing label `proposal` or corrects a wrong title with `gh issue edit`
