"""Tests of skills/planner/scripts/agents_block.py. Each test runs it as a subprocess."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "skills" / "planner" / "scripts" / "agents_block.py"

START = "<!-- mvw-skills:start -->"
END = "<!-- mvw-skills:end -->"
BLOCK = "Rule one of the framework.\nRule two of the framework.\n"


def run(project, tmp_path, block=BLOCK):
    """Run the script on a project folder with a block file. Return the process."""
    block_file = tmp_path / "block.md"
    block_file.write_bytes(block.encode("utf-8"))
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(project), "--block", str(block_file)],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
        timeout=60)


def project_with(tmp_path, agents_bytes=None):
    project = tmp_path / "project"
    project.mkdir()
    if agents_bytes is not None:
        (project / "AGENTS.md").write_bytes(agents_bytes)
    return project


def lines_of(done):
    return (done.stdout + done.stderr).splitlines()


# spec: distribution/skill-install / Block script appends the block to an AGENTS.md without one
def test_block_script_appends_the_block_to_an_agents_md_without_one(tmp_path):
    old = b"# Project\n\nProject text.\n"
    project = project_with(tmp_path, old)
    done = run(project, tmp_path)
    new = (project / "AGENTS.md").read_bytes()
    assert done.returncode == 0, done.stdout + done.stderr
    assert "AGENTS.md: added the mvw-skills block" in lines_of(done)
    assert new.startswith(old)
    assert new == old + f"\n{START}\n{BLOCK}{END}\n".encode("utf-8")


# spec: distribution/skill-install / Block script creates AGENTS.md
def test_block_script_creates_agents_md(tmp_path):
    project = project_with(tmp_path)
    done = run(project, tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "AGENTS.md: created with the mvw-skills block" in lines_of(done)
    assert (project / "AGENTS.md").read_bytes() == f"{START}\n{BLOCK}{END}\n".encode("utf-8")


# spec: distribution/skill-install / Block script replaces an old block
def test_block_script_replaces_an_old_block(tmp_path):
    before = b"# Project\n\nText before.\n\n"
    after = b"\nText after.\n"
    old = before + f"{START}\nOld rule.\n{END}\n".encode("utf-8") + after
    project = project_with(tmp_path, old)
    done = run(project, tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "AGENTS.md: updated the mvw-skills block" in lines_of(done)
    expected = before + f"{START}\n{BLOCK}{END}\n".encode("utf-8") + after
    assert (project / "AGENTS.md").read_bytes() == expected


# spec: distribution/skill-install / Block script leaves a current block alone
def test_block_script_leaves_a_current_block_alone(tmp_path):
    current = f"# Project\n\n{START}\n{BLOCK}{END}\n".encode("utf-8")
    project = project_with(tmp_path, current)
    agents = project / "AGENTS.md"
    stamp = os.stat(agents).st_mtime_ns
    done = run(project, tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "AGENTS.md: the mvw-skills block is up to date" in lines_of(done)
    assert agents.read_bytes() == current
    assert os.stat(agents).st_mtime_ns == stamp


# spec: distribution/skill-install / Block script keeps the line endings
def test_block_script_keeps_the_line_endings(tmp_path):
    project = project_with(tmp_path, b"# Project\r\n\r\nProject text.\r\n")
    done = run(project, tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    new = (project / "AGENTS.md").read_bytes()
    assert START.encode("utf-8") in new
    assert new.count(b"\n") == new.count(b"\r\n")


# spec: distribution/skill-install / Block script refuses broken markers
def test_block_script_refuses_broken_markers(tmp_path):
    broken = f"# Project\n\n{START}\nOld rule.\n".encode("utf-8")
    project = project_with(tmp_path, broken)
    done = run(project, tmp_path)
    assert done.returncode == 1
    assert any(line.startswith("AGENTS.md: broken mvw-skills markers")
               for line in lines_of(done)), done.stdout + done.stderr
    assert (project / "AGENTS.md").read_bytes() == broken


# spec: distribution/skill-install / Block script warns about a CLAUDE.md that hides AGENTS.md
def test_block_script_warns_about_a_claude_md_that_hides_agents_md(tmp_path):
    project = project_with(tmp_path, b"# Project\n")
    (project / "CLAUDE.md").write_bytes(b"# Claude notes\n")
    done = run(project, tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    assert any(line.startswith("WARNING:") and "CLAUDE.md" in line
               for line in lines_of(done)), done.stdout + done.stderr
    assert START in (project / "AGENTS.md").read_text(encoding="utf-8")
