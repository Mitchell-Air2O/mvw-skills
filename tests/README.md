# Test guide of mvw-skills

This guide tells the planner, the builder and the workers how to build and test
mvw-skills. The `AGENTS.md` of the repository names it in its "Test guide" row.

## Commands

- Build: run `python3 -m py_compile` on each script under `skills/*/scripts/`.
- Tests of one capability: `python -m pytest tests/<capability>`, for example
  `python -m pytest tests/workflow/planner`.
- Full suite: `python -m pytest`.
- Spec check: `openspec validate --specs --strict`.
- Coverage: `python skills/testing/scripts/spec_coverage.py --all tests`.
- Flow tests: none today. Each script works alone, so no path crosses two scripts.

## Test levels

Prove a change at the first level that can prove it.

1. pytest on the PC. It tests each script.
2. Manual checks, in real use of the skills. They prove the behavior of the skill texts.

## Test paths

- Tests: `tests/<capability>/test_<subject>.py`, where the subject is a script or the
  repository layout. For example: `tests/workflow/planner/test_plan_check.py`.
- One folder for each capability. One test for each scenario.
- Each test carries a tag line in a comment right above it:
  `# spec: <capability> / <Scenario name>`.

## Manual check document

`tests/MANUAL_CHECKS.md` holds the manual checks. Each check carries the same tag line as
a test.
