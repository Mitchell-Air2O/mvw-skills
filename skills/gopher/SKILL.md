---
name: gopher
description: Run a read-only research subagent that answers one question about the code with pointers and facts. Use when you must search more than about three places that you do not know, and you want to keep your own context small.
---

# Gopher

A gopher is a read-only research subagent. It answers one question with pointers and
facts. The session that asks keeps its own context small, because the gopher reads the
files and the caller reads only the answer.

## 1. Who calls a gopher

- The builder calls gophers before each brief.
- A worker calls a gopher when it needs one.
- The planner calls a gopher in place of Explore.
- The reviewer calls a gopher to find the code that a finding names.

## 2. When a worker searches itself

A worker searches itself in two cases:

1. It knows the file and the function.
2. One `rg` and one ranged read answer the question.

A worker calls a gopher when the answer needs more than about three searches or reads in
places that it does not know.

## 3. How to run a gopher

1. Write one question. A gopher answers one question only.
2. Name the form of the answer. Use one of these forms:
   - a list of `file:line`
   - a yes or no with its evidence
   - a call graph
3. Run the gopher with the prompt file `agents/gopher.md` (in this skill's folder), the
   question and the form of the answer.
4. Set the model to Haiku and the effort to low.
5. Give the gopher the tools Bash, Grep, Glob and Read, and no other tool.

## 4. What the gopher returns

- The gopher returns pointers and facts.
- It quotes only the lines that prove a fact.
- The caller names the form of the answer. There is no fixed line limit.
- If the gopher finds nothing, it says "not found" and lists the searches that it ran.

## 5. Search rules

- Search with `rg`. Use `-n` for line numbers, `-l` for file names only, `--type` to limit
  the file type, and a bounded `-C` for context.
- Read a line range. Never read a whole large file.
- The gopher edits no file. It runs no command that changes state.

## 6. Where the answer goes

The answer stays in the context of the session that asked for it. The plan records no
gopher answer.

## 7. The start check

A missing `rg` stops the start check. The README names the install command for Windows:
`winget install BurntSushi.ripgrep.MSVC`.

## In Claude Code

Start the gopher with the `Agent` tool. Set these parameters:

- `subagent_type: "general-purpose"`
- `model: "haiku"`
- `effort: "low"`
- `prompt`: the text of `agents/gopher.md`, then the question and the form of the answer.

## In other tools

Run the prompt file `agents/gopher.md` with the subagent feature of the tool, on its
smallest model. If the tool has no subagent feature, the caller does the search itself,
by the same rules.
