"""The play machine's stream guard (infra/gpu-box/stream_guard.sh): the verdict rule, the guard's refusal and its
exit codes, `run.sh streaming`, and lod.sh's refusal before it sends anything. Runs on the build VM with a fake aws
and a fake ssh on PATH: the machine is never touched."""
import os
import stat
import subprocess
from pathlib import Path

import pytest

BOX = Path(__file__).resolve().parents[2] / "infra" / "gpu-box"


def sh(script, env=None, args=()):
    e = dict(os.environ, **(env or {}))
    return subprocess.run(["bash", "-c", script, "x", *args], capture_output=True, text=True, env=e, cwd=BOX.parents[1])


def verdict(raw):
    return sh(f'. {BOX}/stream_guard.sh; stream_verdict "$1"', args=[raw]).stdout.strip()


@pytest.mark.parametrize("raw,want", [
    ("True", "streaming"), ("True\r\n", "streaming"), ("noise\r\nTrue\r\n\r\n", "streaming"),
    ("False", "idle"), ("False\r\n", "idle"), ("True\nFalse", "idle"),
    ("", "unknown"), ("Get-StreamActivity : not recognised", "unknown"), ("true-ish", "unknown")])
def test_verdict(raw, want):
    assert verdict(raw) == want


@pytest.fixture
def fake(tmp_path):
    """fake aws and ssh on PATH; FAKE_STATE is the instance state, FAKE_STREAM what the machine answers."""
    b = tmp_path / "bin"
    b.mkdir()
    (b / "aws").write_text(
        '#!/bin/sh\ncase "$*" in *State.Name*) echo "$FAKE_STATE" ;; *) echo 10.0.0.9 ;; esac\n')
    (b / "ssh").write_text('#!/bin/sh\necho "$*" >> "$FAKE_LOG"\n[ -n "$FAKE_STREAM" ] && echo "$FAKE_STREAM"\n')
    (b / "scp").write_text('#!/bin/sh\necho "scp $*" >> "$FAKE_LOG"\n')
    for f in b.iterdir():
        f.chmod(f.stat().st_mode | stat.S_IEXEC)
    home = tmp_path / "home"
    home.mkdir()
    return lambda state, stream: {"PATH": f"{b}:{os.environ['PATH']}", "HOME": str(home), "FAKE_STATE": state,
                                  "FAKE_STREAM": stream, "FAKE_LOG": str(tmp_path / "log")}, tmp_path / "log"


@pytest.mark.parametrize("state,stream,want", [
    ("running", "True", "streaming"), ("running", "False", "idle"), ("running", "", "unknown"),
    ("stopped", "True", "stopped"), ("stopping", "", "stopped"), ("None", "", "stopped")])
def test_run_streaming_verb(fake, state, stream, want):
    env, _ = fake
    p = sh(f"{BOX}/run.sh streaming", env=env(state, stream))
    assert p.returncode == 0 and p.stdout.strip() == want


@pytest.mark.parametrize("state,stream,rc", [("running", "True", 4), ("running", "", 5),
                                             ("running", "False", 0), ("stopped", "", 0)])
def test_guard_codes(fake, state, stream, rc):
    env, _ = fake
    p = sh(f". {BOX}/stream_guard.sh; stream_guard", env=env(state, stream))
    assert p.returncode == rc
    if rc == 4:
        assert "the owner is streaming: nothing sent; run again when the stream has ended" in p.stderr


@pytest.mark.parametrize("step", ["send", "preflight", "run", "survey", "selftest"])
def test_lod_refuses_before_any_write(fake, step):
    env, log = fake
    p = sh(f"{BOX}/lod.sh {step} xlodgen", env=env("running", "True"))
    assert p.returncode == 4, p.stderr
    assert "the owner is streaming" in p.stderr
    sent = log.read_text() if log.exists() else ""
    assert "scp" not in sent and "Get-FileHash" not in sent and "New-Item" not in sent


def test_only_a_connected_viewer_is_the_owners_stream():
    """An agent's own traffic (stills and films over SSH) never reads as the owner streaming."""
    from pathlib import Path
    ps1 = (Path(__file__).resolve().parents[2] / "infra/gpu-box/stream-activity.ps1").read_text()
    # no connected viewer: never streaming, whatever the traffic; a viewer streams only while it is sent a picture
    early = next(ln for ln in ps1.splitlines() if "$clients.Count -eq 0" in ln)
    assert "streaming = $false" in early
    assert ps1.index("$clients.Count -eq 0") < ps1.index("streaming = ($outKbps -gt")
