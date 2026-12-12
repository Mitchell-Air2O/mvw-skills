# workflow/gopher Specification

## Purpose

The gopher is a read-only research subagent. It answers one question with pointers and
facts, so the session that asked for it keeps its own context small.

## Requirements

### Requirement: The gopher is read-only and runs on a small model

The gopher SHALL be a read-only research procedure with its prompt file at
`skills/gopher/agents/gopher.md`. The caller SHALL run it on Haiku at effort low, with the
tools Bash, Grep, Glob and Read. The gopher MUST NOT edit a file.

#### Scenario: Gopher changes no file

- **WHEN** a caller sends the gopher a question
- **THEN** the gopher edits no file

#### Scenario: Caller runs the gopher on a small model

- **WHEN** a caller starts a gopher
- **THEN** the call sets the model to Haiku and the effort to low

### Requirement: The gopher answers one question with pointers and facts

The caller SHALL send one question and the form of the answer: a list of `file:line`, a
yes or no with its evidence, or a call graph. The gopher SHALL return only pointers and
facts. The gopher SHALL quote only the lines that prove a fact. The gopher SHALL search
with `rg` and read line ranges, and MUST NOT read a whole large file.

#### Scenario: Gopher answers in the requested form

- **WHEN** the caller asks for a list of `file:line`
- **THEN** the answer is a list of `file:line` pointers with no other prose

#### Scenario: Gopher quotes only the proof

- **WHEN** the gopher reports a fact
- **THEN** it quotes only the lines that prove the fact

### Requirement: Callers use the gopher by a fixed rule

The builder SHALL run gophers before each brief. A worker SHALL search itself when it
knows the file and the function, or when one `rg` and one ranged read answer the question.
A worker SHALL call a gopher when the answer needs more than about three searches or reads
in places that it does not know. The planner SHALL use the gopher in place of Explore. The
answer of a gopher SHALL stay in the context of the session that asked for it, and the
plan MUST NOT record it.

#### Scenario: Worker searches itself for a known place

- **WHEN** a worker knows the file and the function that it needs
- **THEN** it searches with `rg` and a ranged read, and calls no gopher

#### Scenario: Worker calls a gopher for an unknown place

- **WHEN** a worker needs more than about three searches in places that it does not know
- **THEN** it calls a gopher

#### Scenario: Plan holds no gopher answer

- **WHEN** a gopher answers the builder
- **THEN** the builder writes no part of the answer into the plan
