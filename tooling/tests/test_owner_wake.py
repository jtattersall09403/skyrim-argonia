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
