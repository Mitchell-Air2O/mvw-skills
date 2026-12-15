## 1. plan_check finds the CLI through OPENSPEC_CLI

- [x] 1.1 Add an optional `env` argument to `run_check` and write the three tests of the CLI lookup (design.md Decision 2); verify: `python -m pytest tests/workflow/planner -k "openspec_cli or manual_command"` shows each new test fails
- [ ] 1.2 Find the CLI with `shutil.which`, then with `OPENSPEC_CLI`, and write the two failure lines (design.md Decision 1); verify: `python3 -m py_compile skills/planner/scripts/plan_check.py` and `python -m pytest tests/workflow/planner` pass

## 2. Skill rules from the retro

- [ ] 2.1 Add the manual checks of the eight text scenarios to `tests/MANUAL_CHECKS.md`, one tag line each; verify: `python skills/testing/scripts/spec_coverage.py --all tests` lists each of them as `manual`
- [ ] 2.2 Add P3 and P8 to section 8 and P5 and P6 to section 7 of `skills/planner/SKILL.md` (design.md Decision 3); verify: `rg -n "identity and the path forms|teardown|does not parse|write rule" skills/planner/SKILL.md` shows the four rules
- [ ] 2.3 Add the command rows item to the brief list of `skills/builder/SKILL.md` (design.md Decision 4); verify: `rg -n "values table that name commands" skills/builder/SKILL.md` shows the item in the step 3 list
- [ ] 2.4 Rewrite the framework P# rule of section 4 of `skills/reviewer/SKILL.md` (design.md Decision 5); verify: `rg -n "Situation|Cost of no change|gh issue view|names no project" skills/reviewer/SKILL.md` shows each part, and `rg -n -U "<project>/<change>/P#" skills` finds nothing
- [ ] 2.5 Run the full check; verify: `python -m pytest`, `openspec validate --specs --strict` and `openspec validate apply-retro-proposals --strict` pass
