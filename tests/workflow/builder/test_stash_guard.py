"""Tests of stash_guard.py. Each test runs the script as a subprocess."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "skills" / "builder" / "scripts" / "stash_guard.py"


def run_raw(stdin_text):
    return subprocess.run([sys.executable, str(SCRIPT)], input=stdin_text,
                          capture_output=True, text=True, encoding="utf-8")


def run_command(command):
    return run_raw(json.dumps({"tool_input": {"command": command}}))


# spec: workflow/builder / Guard refuses a stash with no message
def test_guard_refuses_a_stash_with_no_message():
    for command in ("git stash", "git stash push"):
        result = run_command(command)
        assert result.returncode == 2, command
        assert "a stash with no message" in result.stderr, command


# spec: workflow/builder / Guard refuses stash save
def test_guard_refuses_stash_save():
    result = run_command("git stash save work")
    assert result.returncode == 2
    assert "git stash save" in result.stderr


# spec: workflow/builder / Guard refuses stash pop
def test_guard_refuses_stash_pop():
    result = run_command("git stash pop")
    assert result.returncode == 2
    assert "git stash pop" in result.stderr


# spec: workflow/builder / Guard refuses apply and drop with no entry
def test_guard_refuses_apply_and_drop_with_no_entry():
    for sub in ("apply", "drop"):
        result = run_command("git stash " + sub)
        assert result.returncode == 2, sub
        assert "git stash " + sub in result.stderr, sub


# spec: workflow/builder / Guard refuses stash clear
def test_guard_refuses_stash_clear():
    result = run_command("git stash clear")
    assert result.returncode == 2
    assert "git stash clear" in result.stderr


# spec: workflow/builder / Guard refuses a stash inside a chained command
def test_guard_refuses_a_stash_inside_a_chained_command():
    result = run_command("cd repo && git -C repo stash")
    assert result.returncode == 2


# spec: workflow/builder / Guard allows a stash with a message
def test_guard_allows_a_stash_with_a_message():
    assert run_command("git stash push -u -m my-tag").returncode == 0


# spec: workflow/builder / Guard allows apply and drop with an entry
def test_guard_allows_apply_and_drop_with_an_entry():
    assert run_command("git stash apply 0123abcd").returncode == 0
    assert run_command("git stash drop stash@{0}").returncode == 0


# spec: workflow/builder / Guard allows list and show
def test_guard_allows_list_and_show():
    assert run_command("git stash list").returncode == 0
    assert run_command("git stash show").returncode == 0


# spec: workflow/builder / Guard ignores a quoted stash command
def test_guard_ignores_a_quoted_stash_command():
    assert run_command('grep "git stash" notes.txt').returncode == 0


# spec: workflow/builder / Guard passes input that is not JSON
def test_guard_passes_input_that_is_not_json():
    assert run_raw("this is not json").returncode == 0
