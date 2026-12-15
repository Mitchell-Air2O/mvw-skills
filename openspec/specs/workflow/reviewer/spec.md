# workflow/reviewer Specification

## Purpose

The reviewer checks a change after its last stage, and checks the code against the specs
on request. It sorts each finding into a fixed category, offers each framework proposal to
the owner, and reads session transcripts for the retro with `session_digest.py`.

## Requirements

### Requirement: Findings use the framework categories

The reviewer SHALL sort each finding into V# (violation), G# (gap), R# (risk), F#
(follow-up) or P# (proposal), and MUST NOT use C#. Each V#, G# and R# SHALL name its
requirement as `<capability>` "Requirement name", or state "no requirement", and SHALL
carry a severity: CRITICAL blocks the archive; WARNING and SUGGESTION do not. IDs SHALL be
unique within a change and continue across its reviews. A deferred V#, G# or R# SHALL
become an F# that names its old ID.

#### Scenario: Finding names its requirement and severity

- **WHEN** the reviewer reports a V#, a G# or an R#
- **THEN** the finding names a requirement or states "no requirement"
- **AND** the finding carries a severity

#### Scenario: Cosmetic finding is a V# or a G#

- **WHEN** the reviewer finds a cosmetic problem
- **THEN** it reports a V# against a `conventions/` capability at SUGGESTION, or a G#
- **AND** it does not use C#

#### Scenario: Finding IDs continue across reviews

- **WHEN** the reviewer runs a second review of one change
- **THEN** its new IDs continue after the highest ID of the first review

### Requirement: The review runs the verify checks and the coverage check

The review of a change SHALL run the three checks of `openspec-verify-change`
(completeness, correctness, coherence), then the project's review checklist. The reviewer
SHALL map CRITICAL to a V#, WARNING to a V# or an R#, and SUGGESTION to a V# or a G# at
SUGGESTION. The reviewer SHALL run `spec_coverage.py --change <name>`. A scenario with no
test and no manual check SHALL be a V# at CRITICAL. A tag that names no scenario SHALL be a
V# at WARNING.

#### Scenario: Review reports an unproved scenario

- **WHEN** `spec_coverage.py --change <name>` reports a scenario with no test and no manual
  check
- **THEN** the review reports a V# at CRITICAL that names the scenario

#### Scenario: Review reports a tag with no scenario

- **WHEN** `spec_coverage.py --change <name>` reports a tag that names no scenario
- **THEN** the review reports a V# at WARNING

### Requirement: The reviewer checks the code against the design principles and the comment rule

The reviewer SHALL check the code against the design principles. A break with no reason in
`design.md` SHALL be a V# against the capability. A break with a reason SHALL NOT be a
finding, unless the reason does not hold for the code as built. A comment that hides the
code that it explains, by length or by restating the code, SHALL be a V# against
`conventions/code-comments`.

#### Scenario: Review reports a break with no reason

- **WHEN** the code breaks a design principle and `design.md` gives no reason
- **THEN** the review reports a V# against the capability

#### Scenario: Review reports a comment that hides the code

- **WHEN** a comment is long, or restates the code that it explains
- **THEN** the review reports a V# against `conventions/code-comments`

### Requirement: The reviewer has a spec audit mode

`/reviewer spec:<capability>` and `/reviewer spec:all` SHALL review the code against each
requirement and scenario of `openspec/specs/`, and SHALL run `spec_coverage.py --all`. The
report SHALL hold V#, G# and R# only, and no retro. A spec audit inside a plan SHALL write
its report under `## Review results` of that plan. With no plan, it SHALL report in the
chat.

#### Scenario: Spec audit reports no retro

- **WHEN** the owner runs `/reviewer spec:all`
- **THEN** the report holds V#, G# and R# only
- **AND** the reviewer has run `spec_coverage.py --all`

#### Scenario: Spec audit inside a plan writes into the plan

- **WHEN** a spec audit runs inside a plan, for example the baseline step of the planner
- **THEN** its report goes into that plan under `## Review results`

#### Scenario: Spec audit with no plan reports in the chat

- **WHEN** a spec audit runs with no plan
- **THEN** the report is in the chat
- **AND** each V# and G# becomes an F# in the project's open-work file, or goes to the
  owner if the project has none

### Requirement: The reviewer checks each new test against the testing rules

The reviewer SHALL read the `testing` skill. It SHALL check each new or changed test
against its rules: one test for each scenario, the tag line, the THEN clauses as asserts,
and asserts only on what a caller sees.

#### Scenario: Review checks a new test against the testing rules

- **WHEN** a change adds or changes a test
- **THEN** the reviewer reads the `testing` skill and checks the test against its rules
- **AND** a test that breaks a rule is a finding

### Requirement: The reviewer takes the base branch from the builder

The reviewer SHALL review the range from the base branch that the builder gives to the
branch of the change. It MUST NOT assume `main`.

#### Scenario: Reviewer uses the base branch that the builder gives

- **WHEN** the builder names the branch of an earlier change as the base
- **THEN** the reviewer reads the diff against that branch, not against `main`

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

### Requirement: session_digest prints a digest for each session

`session_digest.py [--projects-dir DIR] [--target TOKENS] SESSION_ID...` SHALL use the
largest transcript copy of each session. For each session, it SHALL print the session ID,
the counts of owner messages, requests, compactions and API errors, the context at the
first, largest and last request, the tool calls by tool and the largest tool results. For
a session with no transcript, it SHALL print "No transcript found." and go on. It SHALL
exit 1 when the projects folder does not exist.

#### Scenario: Digest prints the counts and the context

- **WHEN** the projects folder holds a transcript with owner messages, requests and a
  compaction
- **THEN** `session_digest.py` exits 0 and prints the session ID, the counts and the
  context at the first, largest and last request

#### Scenario: Digest uses the largest copy of a session

- **WHEN** a session has a transcript in two worktree folders
- **THEN** the digest uses the larger copy and names the number of copies

#### Scenario: Digest reports a session with no transcript

- **WHEN** a session ID has no transcript
- **THEN** `session_digest.py` exits 0 and prints "No transcript found." for it

#### Scenario: Digest fails on a missing projects folder

- **WHEN** the projects folder does not exist
- **THEN** `session_digest.py` exits 1 and the error text names the folder

#### Scenario: Digest prints the largest tool results

- **WHEN** a session holds tool results of different sizes
- **THEN** the digest lists the largest results with their tool name, largest first

### Requirement: session_digest counts context in a fixed way

`session_digest.py` SHALL define context as `input_tokens` plus `cache_read_input_tokens`
plus `cache_creation_input_tokens` of one request, the same as `context_report.py`. It SHALL
count a request one time by its message ID. It SHALL count a request of a sidechain in
none of the main-chain figures.

#### Scenario: Digest sums the three token kinds

- **WHEN** a request has usage with the three token kinds
- **THEN** the digest reports their sum as the context of that request

### Requirement: session_digest lists the owner messages and the entries before the first request

The digest SHALL list each owner message with its time and the number of plan-file edits
since the message before it. A message that the owner queued while the agent worked SHALL
count as an owner message. It SHALL NOT count a system reminder, a meta message, a
compaction summary or a tool result as an owner message. The digest SHALL list the
transcript entries before the first request by kind and size.

#### Scenario: Digest lists the owner messages with plan edits

- **WHEN** an Edit of a `_PLAN.md` file comes between two owner messages
- **THEN** the digest shows one plan edit on the second message

#### Scenario: Digest counts a queued owner message

- **WHEN** the transcript holds a queued command with a human origin
- **THEN** the digest lists it as an owner message marked "(queued)"

#### Scenario: Digest skips non-owner messages

- **WHEN** the transcript holds a meta message and a tool result in user entries
- **THEN** neither one is an owner message in the digest

#### Scenario: Digest sizes the entries before the first request

- **WHEN** the transcript holds entries before the first assistant request
- **THEN** the digest lists them by kind and size, largest first

### Requirement: session_digest measures workers and subagents

The digest SHALL give the context at the first worker and the growth per request after
it. A worker is a subagent whose `Agent` call has a description that starts with
"Stage ". A compaction after the first worker SHALL end the growth measure. The
digest SHALL print one row for each subagent: type, description, model, requests, tool
calls, first and last context, and the messages sent to it. A worker whose last context
is above the target (default 200000) SHALL be marked "over".

#### Scenario: Digest measures the growth after the first worker

- **WHEN** the session starts a worker at request 3 of 10
- **THEN** the digest gives the context at the first worker and the growth per request

#### Scenario: Digest ends the growth at a compaction

- **WHEN** a compaction follows the first worker
- **THEN** the growth line says that it runs up to the first compaction

#### Scenario: Digest marks a worker over the target

- **WHEN** a worker's last context is above the target
- **THEN** its row ends the last-context cell with "over"

#### Scenario: Digest does not mark a non-worker over the target

- **WHEN** a subagent whose description does not start with "Stage " ends above the target
- **THEN** its row carries no "over" mark

#### Scenario: Digest finds a general-purpose worker by its stage description

- **WHEN** a `general-purpose` subagent has the description "Stage 3: write the parser"
- **THEN** the digest takes its call as a worker for the first-worker line
- **AND** its row ends with "over" when its last context is above the target

#### Scenario: Digest counts the messages sent to a subagent

- **WHEN** the session sends two SendMessage calls to one subagent
- **THEN** its row shows 2 in the messages column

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
