"""Tests of the layout of the mvw-skills repository. They read the real repository."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

SKILLS = {"planner", "builder", "reviewer", "gopher", "design-principles", "testing"}
SCRIPTS = [
    "skills/planner/scripts/plan_check.py",
    "skills/planner/scripts/agents_block.py",
    "skills/builder/scripts/stash_guard.py",
    "skills/builder/scripts/context_report.py",
    "skills/reviewer/scripts/session_digest.py",
    "skills/testing/scripts/spec_coverage.py",
]
PROMPT_FILES = [
    "skills/builder/agents/worker.md",
    "skills/builder/agents/test-worker.md",
    "skills/reviewer/agents/reviewer.md",
    "skills/gopher/agents/gopher.md",
]
ALLOWED_DECISION_LINE = "Read: `design.md` Decision 2."


def check_ignore(path):
    """Run git check-ignore in the repository. Return the printed text."""
    done = subprocess.run(
        ["git", "check-ignore", path], cwd=ROOT, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding="utf-8", timeout=60)
    return done.stdout.strip()


# spec: distribution/skill-install / Skills sit under skills
def test_skills_sit_under_skills():
    found = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    assert found == SKILLS


# spec: distribution/skill-install / Repository holds no plugin files
def test_repository_holds_no_plugin_files():
    assert not (ROOT / ".claude-plugin").exists()
    assert not (ROOT / "plugins").exists()
    assert not (ROOT / "scripts" / "sync_skills.py").exists()
    assert not (ROOT / "scripts" / "link_skills.py").exists()


# spec: distribution/skill-install / Scripts sit in the skill that runs them
def test_scripts_sit_in_the_skill_that_runs_them():
    for script in SCRIPTS:
        assert (ROOT / script).is_file(), script
    found = sorted(p.relative_to(ROOT).as_posix()
                   for p in (ROOT / "skills").glob("*/scripts/*.py"))
    assert found == sorted(SCRIPTS)
    assert not (ROOT / ".claude" / "agents").exists()


# spec: distribution/skill-install / Prompt files live in the skill folders
def test_prompt_files_live_in_the_skill_folders():
    found = sorted(p.relative_to(ROOT).as_posix()
                   for p in (ROOT / "skills").glob("*/agents/*.md"))
    assert found == sorted(PROMPT_FILES)


# spec: distribution/skill-install / Installed mvw skills are not tracked in mvw-skills
def test_installed_mvw_skills_are_not_tracked_in_mvw_skills():
    assert check_ignore(".claude/skills/planner/SKILL.md") == ".claude/skills/planner/SKILL.md"
    assert check_ignore(".claude/skills/openspec-propose/SKILL.md") == ""


# spec: distribution/skill-install / Skill texts cite no plan decision
def test_skill_texts_cite_no_plan_decision():
    files = sorted((ROOT / "skills").glob("*/SKILL.md")) \
        + sorted((ROOT / "skills").glob("*/agents/*.md"))
    assert files
    hits = []
    for path in files:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"Decision \d+", line):
                hits.append((path.relative_to(ROOT).as_posix(), number, line.strip()))
    stray = [h for h in hits
             if not (h[0] == "skills/planner/SKILL.md" and ALLOWED_DECISION_LINE in h[2])]
    assert stray == []


# spec: distribution/skill-install / Framework block holds the working rules
def test_framework_block_holds_the_working_rules():
    text = (ROOT / "skills" / "planner" / "agents-block.md").read_text(encoding="utf-8")
    headings = [line[4:].strip() for line in text.splitlines() if line.startswith("### ")]
    assert headings == [
        "Who I am", "Reading my messages", "Writing style",
        "Commits, pull requests and releases", "Logic flows", "Design",
        "Verification", "Hardware bench work", "Response length", "Scope",
        "Plans", "Audits",
    ]
