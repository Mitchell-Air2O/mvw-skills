"""Tests of context_report.py. Each test runs the script as a subprocess."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "skills" / "builder" / "scripts" / "context_report.py"


def run(args, stdin_text=""):
    return subprocess.run([sys.executable, str(SCRIPT), *args], input=stdin_text,
                          capture_output=True, text=True, encoding="utf-8")


def usage(total_k):
    """A usage block whose context is total_k thousand tokens, in three kinds."""
    return {"input_tokens": 1000,
            "cache_read_input_tokens": (total_k - 11) * 1000,
            "cache_creation_input_tokens": 10000}


def assistant(message_id, total_k, sidechain=False, content=None, model=None):
    message = {"id": message_id, "usage": usage(total_k),
               "content": content or [{"type": "text", "text": "x"}]}
    if model:
        message["model"] = model
    entry = {"type": "assistant", "message": message}
    if sidechain:
        entry["isSidechain"] = True
    return entry


def write_jsonl(path, entries):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")


def hook_event(transcript=None, response_usage=True, model="claude-test",
               tool_calls=7):
    response = {"agentId": "a1", "agentType": "builder-worker"}
    if response_usage:
        response["usage"] = usage(50)
    if model:
        response["resolvedModel"] = model
    if tool_calls is not None:
        response["totalToolUseCount"] = tool_calls
    event = {"tool_input": {"subagent_type": "builder-worker"},
             "tool_response": response}
    if transcript is not None:
        event["transcript_path"] = str(transcript)
    return json.dumps(event)


def hook_line(result):
    return json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]


def make_projects(tmp_path, agent_entries, session_entries=None, meta=True):
    """Build a fake projects folder. Return its path."""
    projects = tmp_path / "projects"
    folder = projects / "proj"
    write_jsonl(folder / "s1.jsonl", session_entries or [assistant("s-1", 80)])
    if agent_entries is not None:
        write_jsonl(folder / "s1" / "subagents" / "agent-a1.jsonl", agent_entries)
        if meta:
            (folder / "s1" / "subagents" / "agent-a1.meta.json").write_text(
                json.dumps({"agentType": "builder-worker"}), encoding="utf-8")
    return projects


def cli(projects, session="s1", agent="a1"):
    return run(["--session", session, "--agent", agent,
                "--projects-dir", str(projects)])


# spec: workflow/builder / Hook prints the context line
def test_hook_prints_the_context_line():
    result = run([], hook_event())
    assert result.returncode == 0
    line = hook_line(result)
    assert "a1" in line
    assert "50k context" in line


# spec: workflow/builder / Hook adds nothing for a background call
def test_hook_adds_nothing_for_a_background_call():
    result = run([], hook_event(response_usage=False))
    assert result.returncode == 0
    assert result.stdout == ""


# spec: workflow/builder / Hook leaves out a missing part
def test_hook_leaves_out_a_missing_part():
    result = run([], hook_event(model=None, tool_calls=None))
    assert result.returncode == 0
    line = hook_line(result)
    assert "a1 ended at 50k context" in line
    assert "model" not in line
    assert "tool calls" not in line


# spec: workflow/builder / Hook reports the session's own context
def test_hook_reports_the_sessions_own_context(tmp_path):
    transcript = tmp_path / "t.jsonl"
    write_jsonl(transcript, [assistant("m1", 30), assistant("m2", 80),
                             assistant("m3", 150, sidechain=True)])
    result = run([], hook_event(transcript))
    assert result.returncode == 0
    assert hook_line(result).endswith("Your own context: 80k.")


def assert_one_line_error(result):
    """The hook fails with one `error:` line on stderr and prints no traceback."""
    assert result.returncode == 1
    assert result.stdout == ""
    assert "Traceback" not in result.stderr
    lines = result.stderr.splitlines()
    assert len(lines) == 1 and lines[0].strip()
    assert lines[0].startswith("error:")


# spec: workflow/builder / Hook fails on input that is not JSON
def test_hook_fails_on_input_that_is_not_json():
    assert_one_line_error(run([], "not json"))


# spec: workflow/builder / Hook fails on JSON that is not an object
def test_hook_fails_on_json_that_is_not_an_object():
    assert_one_line_error(run([], "[1, 2]"))


# spec: workflow/builder / Command line prints the line from the transcripts
def test_command_line_prints_the_line_from_the_transcripts(tmp_path):
    projects = make_projects(tmp_path, [assistant("m1", 20), assistant("m2", 45)])
    result = cli(projects)
    assert result.returncode == 0
    assert "a1 ended at 45k context" in result.stdout
    assert "Your own context: 80k." in result.stdout


# spec: workflow/builder / Command line counts a request once
def test_command_line_counts_a_request_once(tmp_path):
    first = assistant("m1", 10, content=[{"type": "text", "text": "x"}])
    again = assistant("m1", 99, content=[{"type": "tool_use", "id": "t1",
                                          "name": "Read", "input": {}}])
    projects = make_projects(tmp_path, [first, again])
    result = cli(projects)
    assert result.returncode == 0
    assert "ended at 10k context" in result.stdout
    assert "1 tool calls" in result.stdout


# spec: workflow/builder / Command line fails on a missing projects folder
def test_command_line_fails_on_a_missing_projects_folder(tmp_path):
    missing = tmp_path / "no_such_folder"
    result = cli(missing)
    assert result.returncode == 1
    assert str(missing) in result.stderr


# spec: workflow/builder / Command line fails on a missing session
def test_command_line_fails_on_a_missing_session(tmp_path):
    projects = make_projects(tmp_path, [assistant("m1", 20)])
    result = cli(projects, session="no-such-session")
    assert result.returncode == 1
    assert "no-such-session" in result.stderr


# spec: workflow/builder / Command line fails on a missing agent
def test_command_line_fails_on_a_missing_agent(tmp_path):
    projects = make_projects(tmp_path, [assistant("m1", 20)])
    result = cli(projects, agent="no-such-agent")
    assert result.returncode == 1
    assert "no-such-agent" in result.stderr


# spec: workflow/builder / Command line fails on an agent with no usage
def test_command_line_fails_on_an_agent_with_no_usage(tmp_path):
    no_usage = {"type": "assistant",
                "message": {"id": "m1", "content": [{"type": "text", "text": "x"}]}}
    projects = make_projects(tmp_path, [no_usage])
    result = cli(projects)
    assert result.returncode == 1
    assert "agent-a1.jsonl" in result.stderr
