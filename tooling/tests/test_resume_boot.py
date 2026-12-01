"""The build machine's boot (infra/build-vm/resume.sh --dry): a start by the studio's address never resumes an agent;
the resume it was owed waits for the next start that is not the studio's. Runs against a temporary HOME with the
studio tag given by STUDIO_TAG, so it never asks AWS or GitHub. A resume or a wake starts a fresh session unless the last
lead transcript is still warm in the prompt cache (tooling/handover.py decide)."""
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

RESUME = Path(__file__).resolve().parents[2] / "infra" / "build-vm" / "resume.sh"


def boot_utc(minutes_before: float) -> str:
    up = subprocess.run(["uptime", "-s"], capture_output=True, text=True, check=True).stdout.strip()
    boot = dt.datetime.fromisoformat(up).astimezone(dt.timezone.utc)
    return (boot - dt.timedelta(minutes=minutes_before)).strftime("%Y-%m-%dT%H:%M:%SZ")


def dry(home: Path, tag: str, marker=False, owed=False, age_min=None, full=False) -> dict:
    state = home / ".argonia" / "state"
    state.mkdir(parents=True, exist_ok=True)
    for d in (".local/bin", ".claude/projects", ".argonia/jobs"):
        (home / d).mkdir(parents=True, exist_ok=True)
    gh = home / ".local" / "bin" / "gh"
    gh.write_text("#!/bin/sh\nexit 0\n")
    gh.chmod(0o755)
    for f, on in (("clean-stop", marker), ("resume-owed", owed)):
        p = state / f
        if on:
            p.write_text(json.dumps({"at": "2026-11-13T09:00:00Z", "reason": "test"}) + "\n")
        else:
            p.unlink(missing_ok=True)
    proj = home / ".claude" / "projects" / str(home / "skyrim-argonia").replace("/", "-")
    proj.mkdir(parents=True, exist_ok=True)
    for f in proj.glob("*.jsonl"):
        f.unlink()
    if age_min is not None:
        t = proj / "lead.jsonl"
        t.write_text("{}\n")
        when = time.time() - age_min * 60
        os.utime(t, (when, when))
    env = {k: v for k, v in os.environ.items() if k not in ("JOBS_DIR", "WAKE_RESUME_WARM_MIN")} | {
        "HOME": str(home), "STUDIO_TAG": tag}
    out = subprocess.run(["bash", str(RESUME), "--dry"], env=env, capture_output=True, text=True, timeout=120).stdout
    keys = ("start: ", "mode: ", "lanes: ") + (("session: ", "command: ") if full else ())
    return dict(line.split(": ", 1) for line in out.splitlines() if line.startswith(keys))


def test_a_studio_start_never_resumes(tmp_path):
    # no marker and no sign of an idle stop: work was live, so an agent start resumes it
    assert dry(tmp_path, "") == {"start": "agent", "mode": "resume", "lanes": "off"}
    # the same boot started by the studio's address: Claude waits at its prompt
    assert dry(tmp_path, boot_utc(0.5)) == {"start": "studio", "mode": "idle", "lanes": "off"}
    # a tag from an earlier start is not this boot's
    assert dry(tmp_path, boot_utc(120)) == {"start": "agent", "mode": "resume", "lanes": "off"}
    assert dry(tmp_path, "None") == {"start": "agent", "mode": "resume", "lanes": "off"}


def test_the_owed_resume_waits_for_an_agent_start(tmp_path):
    assert dry(tmp_path, boot_utc(1), marker=True, owed=True) == {"start": "studio", "mode": "idle", "lanes": "off"}
    assert dry(tmp_path, "", marker=True, owed=True) == {"start": "agent", "mode": "resume", "lanes": "off"}
    assert dry(tmp_path, "", marker=True) == {"start": "agent", "mode": "idle", "lanes": "off"}


def test_a_wake_reopens_no_lanes():
    # an owner reply is read by one session: only a resume brings back the parallel lanes
    src = RESUME.read_text()
    assert 'lanes=off; [ "$mode" = resume ] && [ "$session" = continue ] && lanes=on' in src
    assert 'if [ "$lanes" = on ]; then' in src


def test_the_session_outlives_the_unit_that_opens_it():
    # a tmux server started inside a oneshot unit is killed when the unit ends (2026-11-25: the watchdog and the
    # owner wake opened a session every two minutes that died at once); and no listing is cut short by head, which
    # under a unit (SIGPIPE ignored) fails the pipeline and, at boot, the unit with the session in it
    src = RESUME.read_text()
    assert '"${scope[@]}" tmux new-session' in src and "systemd-run --user --scope" in src
    assert "| head -1)" not in src.replace("| tail -2 | head -1", "")


def test_a_cold_resume_starts_fresh_and_a_warm_one_continues(tmp_path):
    cold = dry(tmp_path, "", marker=True, owed=True, age_min=600, full=True)
    assert (cold["mode"], cold["lanes"]) == ("resume", "off")
    assert cold["session"].startswith("fresh") and "--continue" not in cold["command"]
    assert "prompts/resume.md" in cold["command"]
    warm = dry(tmp_path, "", age_min=5, full=True)
    assert (warm["mode"], warm["lanes"]) == ("resume", "on")
    assert warm["session"].startswith("continue") and "--continue" in warm["command"]


def test_an_owner_reply_after_a_clean_stop_starts_fresh(tmp_path):
    # a clean stop with nothing new: Claude waits at its prompt, reading nothing
    idle = dry(tmp_path, "", marker=True, age_min=600, full=True)
    assert idle["mode"] == "idle" and "prompts" not in idle["command"]


def test_every_start_is_named_for_remote_control(tmp_path):
    for kw in ({"marker": True, "owed": True, "age_min": 600}, {"age_min": 5}, {"marker": True, "age_min": 600}):
        cmd = dry(tmp_path, "", full=True, **kw)["command"]
        assert '--remote-control "argonia 20' in cmd


def test_tidy_closes_dead_windows_only(tmp_path):
    """On a tmux server of its own: a window whose Claude ended is closed; one running claude stays."""
    import shutil
    sock = f"argonia-test-{os.getpid()}"
    fake = tmp_path / "claude"
    fake.write_text("#!/bin/sh\nsleep 300\n")
    fake.chmod(0o755)
    t = ["tmux", "-L", sock]
    try:
        subprocess.run(t + ["new-session", "-d", "-s", "argonia", "-n", "live", f"bash -c '{fake}; true'"], check=True)
        subprocess.run(t + ["new-window", "-t", "argonia", "-n", "dead", "sleep 300"], check=True)
        time.sleep(0.5)
        tidy = Path(__file__).resolve().parents[2] / "tooling" / "session_tidy.sh"
        out = subprocess.run(["bash", str(tidy)], env=dict(os.environ, TMUX_SOCKET=sock),
                             capture_output=True, text=True).stdout
        names = subprocess.run(t + ["list-windows", "-F", "#W"], capture_output=True, text=True).stdout.split()
        assert names == ["live"], (out, names)
    finally:
        subprocess.run(t + ["kill-server"], capture_output=True)
    assert shutil.which("tmux")


HANDOVER = Path(__file__).resolve().parents[2] / "tooling" / "handover.py"
sys.path.insert(0, str(HANDOVER.parent))
import handover  # noqa: E402


def test_the_wake_rule():
    assert handover.decide("idle", 1, 50)[0] == "idle"
    assert handover.decide("resume", None, 50)[0] == "fresh"
    assert handover.decide("resume", 10, 50)[0] == "continue"
    assert handover.decide("wake", 50, 50)[0] == "continue"
    assert handover.decide("wake", 51, 50)[0] == "fresh"
    assert handover.decide("resume", 300, 50)[0] == "fresh"


def test_the_threshold_is_a_setting(tmp_path):
    env = dict(os.environ, HOME=str(tmp_path), WAKE_RESUME_WARM_MIN="5")
    run = lambda age: subprocess.run([sys.executable, str(HANDOVER), "decide", "--mode", "wake", "--age-min", str(age)],
                                     env=env, capture_output=True, text=True, check=True).stdout
    assert run(4).startswith("continue") and run(6).startswith("fresh")


def test_the_handover_names_an_open_lane(tmp_path):
    """A lane agent of the last lead whose worktree still exists is written with its brief, for a fresh lead."""
    proj = tmp_path / ".claude" / "projects" / str(tmp_path / "skyrim-argonia").replace("/", "-")
    sub = proj / "lead" / "subagents"
    sub.mkdir(parents=True)
    (proj / "lead.jsonl").write_text("{}\n")
    wt = tmp_path / "wt"
    subprocess.run(["git", "init", "-q", str(wt)], check=True)
    (sub / "agent-x1.meta.json").write_text(json.dumps(
        {"agentType": "deliver", "worktreePath": str(wt), "worktreeBranch": "b1", "description": "Fix the wake"}))
    tools = {"type": "user", "tools": [{"name": "SubagentHandback", "type": "tool_use"}]}  # a tool list is not a hand-back
    (sub / "agent-x1.jsonl").write_text(json.dumps({"type": "user", "message": {"content": "Argonia lane: fix it.\nmore"}})
                                        + "\n" + json.dumps(tools) + "\n")
    (sub / "agent-gone.meta.json").write_text(json.dumps({"worktreePath": str(tmp_path / "landed")}))
    env = dict(os.environ, HOME=str(tmp_path))
    subprocess.run([sys.executable, str(HANDOVER), "write"], env=env, check=True, capture_output=True)
    text = (tmp_path / ".argonia" / "state" / "handover.md").read_text()
    assert "Fix the wake" in text and "branch b1" in text and "Argonia lane: fix it." in text
    assert "not handed back" in text and "agent-gone" not in text
    assert (tmp_path / ".argonia" / "state" / "handover-briefs" / "agent-x1.md").read_text().endswith("more")
