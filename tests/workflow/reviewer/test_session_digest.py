"""Tests of session_digest.py. Each test runs the script as a subprocess."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "skills" / "reviewer" / "scripts" / "session_digest.py"


def run(projects, *args, sessions=("s1",)):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--projects-dir", str(projects), *args, *sessions],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8")


def usage(total_k):
    """A usage block whose context is total_k thousand tokens, in three kinds."""
    return {"input_tokens": 1000,
            "cache_read_input_tokens": (total_k - 11) * 1000,
            "cache_creation_input_tokens": 10000}


def assistant(message_id, total_k, blocks=None, model="claude-test", ts="2026-01-01T00:00:00Z"):
    return {"type": "assistant", "timestamp": ts,
            "message": {"id": message_id, "model": model, "usage": usage(total_k),
                        "content": blocks or [{"type": "text", "text": "x"}]}}


def tool_use(tool_id, name, tool_input):
    return {"type": "tool_use", "id": tool_id, "name": name, "input": tool_input}


def owner(text, ts="2026-01-01T00:00:00Z"):
    return {"type": "user", "timestamp": ts,
            "message": {"role": "user", "content": text}}


def tool_result(tool_id, size):
    return {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": tool_id, "content": "x" * size}]}}


def compaction():
    return {"type": "system", "subtype": "compact_boundary"}


def write_jsonl(path, entries):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")


def make_session(tmp_path, entries, folder="proj"):
    """Write the transcript of session s1. Return the projects folder."""
    projects = tmp_path / "projects"
    write_jsonl(projects / folder / "s1.jsonl", entries)
    return projects


def add_subagent(projects, agent_id, entries, agent_type, folder="proj", description=None):
    base = projects / folder / "s1" / "subagents"
    write_jsonl(base / f"agent-{agent_id}.jsonl", entries)
    (base / f"agent-{agent_id}.meta.json").write_text(
        json.dumps({"agentType": agent_type,
                    "description": description or "d-" + agent_id}),
        encoding="utf-8")


def agent_row(output, agent_id):
    """Return the cells of the subagent table row of one agent."""
    for line in output.splitlines():
        if line.startswith(f"| {agent_id} |"):
            return [cell.strip() for cell in line.strip().strip("|").split("|")]
    raise AssertionError(f"no row for agent {agent_id}")


def digest(tmp_path, entries):
    result = run(make_session(tmp_path, entries))
    assert result.returncode == 0, result.stderr
    return result.stdout


# spec: workflow/reviewer / Digest prints the counts and the context
def test_digest_prints_the_counts_and_the_context(tmp_path):
    out = digest(tmp_path, [owner("first"), assistant("m1", 10), owner("second"),
                            assistant("m2", 30), compaction(), assistant("m3", 20)])
    assert "## Session s1" in out
    assert "Owner messages: 2. Requests: 3. Compactions: 1. API errors: 0." in out
    assert "Context: first 10k, largest 30k, last 20k" in out


# spec: workflow/reviewer / Digest uses the largest copy of a session
def test_digest_uses_the_largest_copy_of_a_session(tmp_path):
    projects = make_session(tmp_path, [owner("a"), assistant("m1", 10)], folder="small")
    write_jsonl(projects / "big" / "s1.jsonl",
                [owner("a"), assistant("m1", 10), assistant("m2", 20), assistant("m3", 30)])
    result = run(projects)
    assert result.returncode == 0
    assert "2 copies" in result.stdout
    assert "big" in result.stdout.split("Transcript:")[1].splitlines()[0]
    assert "Requests: 3." in result.stdout


# spec: workflow/reviewer / Digest reports a session with no transcript
def test_digest_reports_a_session_with_no_transcript(tmp_path):
    projects = tmp_path / "projects"
    (projects / "proj").mkdir(parents=True)
    result = run(projects, sessions=("no-such-session",))
    assert result.returncode == 0
    assert "No transcript found." in result.stdout


# spec: workflow/reviewer / Digest fails on a missing projects folder
def test_digest_fails_on_a_missing_projects_folder(tmp_path):
    missing = tmp_path / "no_such_folder"
    result = run(missing)
    assert result.returncode == 1
    assert str(missing) in result.stderr


# spec: workflow/reviewer / Digest prints the largest tool results
def test_digest_prints_the_largest_tool_results(tmp_path):
    out = digest(tmp_path, [
        owner("go"),
        assistant("m1", 10, [tool_use("t1", "Bash", {"command": "ls"}),
                             tool_use("t2", "Read", {"file_path": "/a/big.txt"})]),
        tool_result("t1", 100),
        tool_result("t2", 5000)])
    assert "Largest tool results" in out
    big = out.index("5000 Read")
    small = out.index("100 Bash")
    assert big < small


# spec: workflow/reviewer / Digest sums the three token kinds
def test_digest_sums_the_three_token_kinds(tmp_path):
    entry = assistant("m1", 24)
    entry["message"]["usage"] = {"input_tokens": 1000,
                                 "cache_read_input_tokens": 20000,
                                 "cache_creation_input_tokens": 3000}
    out = digest(tmp_path, [owner("go"), entry])
    assert "Context: first 24k, largest 24k, last 24k" in out


# spec: workflow/reviewer / Digest lists the owner messages with plan edits
def test_digest_lists_the_owner_messages_with_plan_edits(tmp_path):
    out = digest(tmp_path, [
        owner("first message", ts="2026-01-01T00:00:01Z"),
        assistant("m1", 10, [tool_use("t1", "Edit", {"file_path": "/p/plans/X_PLAN.md"})]),
        owner("second message", ts="2026-01-01T00:00:02Z")])
    assert "2026-01-01T00:00:01Z, 0 plan edits since the last message: first message" in out
    assert "2026-01-01T00:00:02Z, 1 plan edits since the last message: second message" in out


# spec: workflow/reviewer / Digest counts a queued owner message
def test_digest_counts_a_queued_owner_message(tmp_path):
    queued = {"type": "attachment", "timestamp": "2026-01-01T00:00:03Z",
              "attachment": {"type": "queued_command", "prompt": "stop now",
                             "origin": {"kind": "human"}}}
    out = digest(tmp_path, [owner("go"), assistant("m1", 10), queued])
    assert "Owner messages: 2." in out
    assert "(queued) stop now" in out


# spec: workflow/reviewer / Digest skips non-owner messages
def test_digest_skips_non_owner_messages(tmp_path):
    meta = {"type": "user", "isMeta": True,
            "message": {"role": "user", "content": "meta text"}}
    out = digest(tmp_path, [owner("real message"), meta,
                            assistant("m1", 10, [tool_use("t1", "Bash", {"command": "ls"})]),
                            tool_result("t1", 50)])
    assert "Owner messages: 1." in out
    assert "real message" in out
    assert "meta text" not in out


# spec: workflow/reviewer / Digest sizes the entries before the first request
def test_digest_sizes_the_entries_before_the_first_request(tmp_path):
    hook = {"type": "attachment", "attachment": {"type": "hook_success"}}
    out = digest(tmp_path, [hook, owner("x" * 3000), assistant("m1", 10)])
    line = next(l for l in out.splitlines() if "Before the first request" in l)
    sizes = dict(re.findall(r"([\w/]+) (\d+)", line.split(":", 1)[1]))
    assert int(sizes["user"]) > int(sizes["attachment/hook_success"]) > 0
    assert line.index("user ") < line.index("attachment/hook_success")


def worker_session(contexts_k, worker_at, extra=()):
    """Entries of a session with one request for each value in contexts_k.
    Request number worker_at (1-based) starts a worker. extra maps a request
    number to entries that follow it."""
    entries = [owner("go")]
    for number, total in enumerate(contexts_k, start=1):
        blocks = None
        if number == worker_at:
            blocks = [tool_use("w", "Agent", {"subagent_type": "general-purpose",
                                              "description": "Stage 1: write the parser"})]
        entries.append(assistant(f"m{number}", total, blocks))
        entries.extend(dict(extra).get(number, []))
    return entries


# spec: workflow/reviewer / Digest measures the growth after the first worker
def test_digest_measures_the_growth_after_the_first_worker(tmp_path):
    out = digest(tmp_path, worker_session([n * 10 for n in range(1, 11)], 3))
    assert "Context at the first worker: 30k (request 3 of 10)" in out
    assert "Growth per request after the first worker: 10.0k (7 requests)" in out


# spec: workflow/reviewer / Digest ends the growth at a compaction
def test_digest_ends_the_growth_at_a_compaction(tmp_path):
    out = digest(tmp_path, worker_session([n * 10 for n in range(1, 11)], 3,
                                          extra={6: [compaction()]}.items()))
    assert "up to the first compaction" in out
    assert "(3 requests, up to the first compaction)" in out


# spec: workflow/reviewer / Digest marks a worker over the target
def test_digest_marks_a_worker_over_the_target(tmp_path):
    projects = make_session(tmp_path, [owner("go"), assistant("m1", 10)])
    add_subagent(projects, "w1", [assistant("a1", 250)], "general-purpose",
                 description="Stage 1: write the parser")
    result = run(projects)
    assert result.returncode == 0
    row = agent_row(result.stdout, "w1")
    assert row[8] == "250k over"


# spec: workflow/reviewer / Digest does not mark a non-worker over the target
def test_digest_does_not_mark_a_non_worker_over_the_target(tmp_path):
    projects = make_session(tmp_path, [owner("go"), assistant("m1", 10)])
    add_subagent(projects, "e1", [assistant("a1", 250)], "general-purpose",
                 description="Find the config files")
    result = run(projects)
    assert result.returncode == 0
    row = agent_row(result.stdout, "e1")
    assert row[8] == "250k"
    assert "over" not in " ".join(row)


# spec: workflow/reviewer / Digest finds a general-purpose worker by its stage description
def test_digest_finds_a_general_purpose_worker_by_its_stage_description(tmp_path):
    call = tool_use("w", "Agent", {"subagent_type": "general-purpose",
                                   "description": "Stage 3: write the parser"})
    entries = [owner("go")]
    for number in range(1, 6):
        entries.append(assistant(f"m{number}", number * 10,
                                 [call] if number == 2 else None))
    projects = make_session(tmp_path, entries)
    add_subagent(projects, "w1", [assistant("a1", 250)], "general-purpose",
                 description="Stage 3: write the parser")
    result = run(projects)
    assert result.returncode == 0
    assert "Context at the first worker: 20k (request 2 of 5)" in result.stdout
    assert agent_row(result.stdout, "w1")[8] == "250k over"


# spec: workflow/reviewer / Digest counts the messages sent to a subagent
def test_digest_counts_the_messages_sent_to_a_subagent(tmp_path):
    send = [tool_use("s1", "SendMessage", {"to": "w1", "message": "one"}),
            tool_use("s2", "SendMessage", {"to": "w1", "message": "two"})]
    projects = make_session(tmp_path, [owner("go"), assistant("m1", 10, send)])
    add_subagent(projects, "w1", [assistant("a1", 50)], "general-purpose",
                 description="Stage 1: write the parser")
    result = run(projects)
    assert result.returncode == 0
    assert agent_row(result.stdout, "w1")[-1] == "2"
