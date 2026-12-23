"""owner-wake.sh: only the owner's own words, or the end of a job chain that asked for a wake, wake the session;
a notice of anything else never does, nor a job end a session waits on in the foreground; the prompt names the cause."""
import os
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SH = REPO / "infra/build-vm/owner-wake.sh"


def dry(tmp, inbox="", pending=""):
    st, jobs = tmp / "state", tmp / "jobs"
    st.mkdir(exist_ok=True); jobs.mkdir(exist_ok=True)
    (st / "agent-wake-pending").write_text(pending)
    ib = tmp / "inbox.sh"
    ib.write_text(f"#!/bin/sh\ncat <<'X'\n{inbox}\nX\n")
    ib.chmod(0o755)
    env = {**os.environ, "OWNER_WAKE_REPO": str(REPO), "OWNER_WAKE_STATE": str(st), "JOBS_DIR": str(jobs),
           "OWNER_WAKE_INBOX": str(ib)}
    return subprocess.run(["bash", str(SH), "--dry"], capture_output=True, text=True, env=env).stdout


# today's two false wakes, word for word in shape: level_main notices in agent-wake-pending
LEVEL = ("2026-12-05T13:27:02Z level_main: the studio's tree /home/ubuntu/skyrim-argonia is behind origin/main "
         "(no place): unlanded files collide; land or delete them, then tooling/level_main.sh\n"
         "2026-12-05T13:35:40Z level_main: the studio's tree /home/ubuntu/skyrim-argonia is behind origin/main "
         "(no place): unlanded files collide; land or delete them, then tooling/level_main.sh\n")


def test_todays_level_main_notices_would_not_wake(tmp_path):
    assert dry(tmp_path, pending=LEVEL).startswith("nothing new")


def test_an_owner_comment_wakes_naming_its_url(tmp_path):
    out = dry(tmp_path, inbox="--- comment #118 Helstrom (2026-12-05T14:00:00Z) https://github.com/o/r/issues/118#c1\nbody")
    assert out.strip() == "would wake: https://github.com/o/r/issues/118#c1"


def test_a_chain_end_wakes_by_name_unless_a_session_waits_on_it(tmp_path):
    line = "2026-12-05T14:10:00Z job places-deploy: ended rc=0\n"
    assert dry(tmp_path, pending=LEVEL + line).strip() == "would wake: job places-deploy: ended rc=0"
    (tmp_path / "jobs" / "places-deploy.waited").touch()
    assert dry(tmp_path, pending=LEVEL + line).startswith("nothing new")


def test_a_job_wake_is_one_line_and_an_owner_comment_carries_the_start_up_block(tmp_path, monkeypatch):
    """18 wakes in the 24 hours to 2026-12-07 11:00, every one a job's, each typed the 1.1 KB start-up block."""
    monkeypatch.setenv("OWNER_WAKE_SHOW_PROMPT", "1")
    job = dry(tmp_path, pending="2026-12-07T10:00:00Z job ready-build: main at abc red: helstrom: people red 2; log L\n")
    prompt = job.split("prompt: ", 1)[1]
    assert "red: helstrom" in prompt and "handover" not in prompt and len(prompt) < 300
    owner = dry(tmp_path, inbox="--- comment #118 H (2026-12-07T11:00:00Z) https://github.com/o/r/issues/118#c2\nbody")
    assert "handover.md" in owner.split("prompt: ", 1)[1]


def test_a_red_shared_test_wakes_even_while_someone_waits_on_the_run(tmp_path):
    """2026-12-07 16:05: a red run's line reached the pending file, but a walker's wait on ready-build swallowed it."""
    line = "2026-12-07T16:28:33Z job ready-build-red: main at 5dc57f9 red: reach; log L\n"
    (tmp_path / "jobs").mkdir(exist_ok=True); (tmp_path / "jobs" / "ready-build.waited").touch()
    assert dry(tmp_path, pending=line).startswith("would wake: job ready-build-red")


def test_the_prompt_goes_to_the_pane_claude_runs_in_never_to_a_bare_shell(tmp_path):
    """The session's one window was number 1 and the wake looked for 0: 34 wakes of 2026-12-23 were never typed."""
    b = tmp_path / "bin"
    b.mkdir()
    for name, body in {"tmux": 'echo "$@" >> "$OUT"; [ "$1" = list-panes ] && printf "argonia:1.0 /dev/pts/7\\nargonia:3.0 /dev/pts/9\\n"; exit 0',
                       "ps": 'echo "pts/7 bash"; [ -n "$CLAUDE_IN" ] && echo "pts/9 claude --model x"; exit 0',
                       "pgrep": "exit 0", "logger": "exit 0"}.items():
        (b / name).write_text(f"#!/bin/bash\n{body}\n")
        (b / name).chmod(0o755)
    st, jobs = tmp_path / "state", tmp_path / "jobs"
    st.mkdir(); jobs.mkdir()
    (st / "agent-wake-pending").write_text("2026-12-05T14:10:00Z job places-deploy: ended rc=0\n")
    home = tmp_path / "home"
    (home / ".local").mkdir(parents=True)
    (home / ".local/bin").symlink_to(b)
    env = {**os.environ, "HOME": str(home), "OWNER_WAKE_REPO": str(REPO), "OWNER_WAKE_STATE": str(st), "JOBS_DIR": str(jobs),
           "OWNER_WAKE_INBOX": "true", "OUT": str(tmp_path / "sent")}
    r = subprocess.run(["bash", str(SH)], capture_output=True, text=True, env={**env, "CLAUDE_IN": ""})
    assert "nothing typed" in r.stdout and "send-keys" not in (tmp_path / "sent").read_text() and not (st / "owner-wake-sent").exists()
    r = subprocess.run(["bash", str(SH)], capture_output=True, text=True, env={**env, "CLAUDE_IN": "1"})
    assert r.returncode == 0 and "send-keys -t argonia:3.0" in (tmp_path / "sent").read_text() and (st / "owner-wake-sent").exists()
