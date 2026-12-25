import json
import subprocess
import sys
import time
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "agent_idle.py"


def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(t))


def write_agent(d, aid, idle_min, ctx=500_000):
    t = time.time() - idle_min * 60
    recs = [
        {"type": "user", "timestamp": iso(t - 600), "message": {"role": "user", "content": "BRIEF: fix the door"}},
        {"type": "assistant", "timestamp": iso(t - 500), "message": {"model": "claude-opus-5-5", "content": [
            {"type": "tool_use", "id": "u1", "name": "Bash",
             "input": {"command": "cd /home/x/.argonia/wt/door-lane && git commit -m m -- a"}}],
            "usage": {"input_tokens": 10, "cache_read_input_tokens": ctx - 10, "cache_creation_input_tokens": 0}}},
        {"type": "user", "timestamp": iso(t - 400), "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "u1", "content": "[lane/door abc1234] m\n 1 file changed"}]}},
        {"type": "user", "timestamp": iso(t - 300), "message": {"role": "user", "content": "LATER: also the hatch"}},
        {"type": "assistant", "timestamp": iso(t), "message": {"model": "claude-opus-5-5", "content": [
            {"type": "text", "text": "done abc1234"}],
            "usage": {"input_tokens": 10, "cache_read_input_tokens": ctx - 10, "cache_creation_input_tokens": 0}}},
    ]
    (d / f"agent-{aid}.jsonl").write_text("\n".join(json.dumps(r) for r in recs) + "\n")
    (d / f"agent-{aid}.meta.json").write_text(json.dumps({"agentType": "deliver", "description": "doors"}))


def run(*a):
    return subprocess.run([sys.executable, str(TOOL), *a], capture_output=True, text=True)


def test_warm_and_expired_exit_codes(tmp_path):
    write_agent(tmp_path, "warm1", 10)
    write_agent(tmp_path, "cold1", 90)
    w = run("warm1", "--session", str(tmp_path))
    assert w.returncode == 0 and "expires in" in w.stdout and "500k" in w.stdout
    c = run("cold1", "--session", str(tmp_path))
    assert c.returncode == 3 and "EXPIRED" in c.stdout
    # 500k on Opus at 2x of $4 = $4.00 = 0.21% of the week; a percentage, never dollars
    assert "wake 0.21%" in c.stdout and "$" not in c.stdout
    allr = run("--session", str(tmp_path))
    assert allr.returncode == 0 and allr.stdout.index("warm1") < allr.stdout.index("cold1")


def test_handover_file(tmp_path):
    write_agent(tmp_path, "cold1", 90)
    out = tmp_path / "h.md"
    r = run("handover", "cold1", "--out", str(out), "--session", str(tmp_path))
    assert r.returncode == 0
    h = out.read_text()
    assert "Haiku `find` agent" in h
    assert "gallery.py add" in h and "work unfolding" in h                     # the standing order outlives the agent
    assert h.index("BRIEF: fix the door") < h.index("## Later") < h.index("LATER: also the hatch")
    assert "done abc1234" in h and "abc1234" in h.split("## Commits")[1]
    assert "/home/x/.argonia/wt/door-lane" in h and "lane/door" in h
