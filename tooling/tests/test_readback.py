"""The deploy read-back (infra/gpu-box/readback.sh): the build's hash against the machine's answer, per file, and
lod.sh deploy's refusal under a stream. Runs on the build VM; the machine is a fake run.sh or ssh on PATH."""
import hashlib
import os
import stat
import subprocess
from pathlib import Path

import pytest

BOX = Path(__file__).resolve().parents[2] / "infra" / "gpu-box"
H = "ab" * 32


def sh(script, env=None, args=()):
    e = dict(os.environ, **(env or {}))
    return subprocess.run(["bash", "-c", script, "x", *args], capture_output=True, text=True, env=e, cwd=BOX.parents[1])


@pytest.mark.parametrize("answer,ok", [
    (H, True), (H.upper(), True), (H.upper() + "\r\n", True), ("noise\r\n" + H + "\r\n\r\n", True),
    ("", False), ("0" * 64, False), (H[:-1], False), (H + "\n" + "0" * 64, False)])
def test_verdict(answer, ok):
    p = sh(f'. {BOX}/readback.sh; readback_verdict a.esm "$1" "$2"', args=[H, answer])
    assert (p.returncode == 0) == ok
    assert ("ok" in p.stdout) == ok and ("FAULT" in p.stderr) == (not ok)


def test_build_hash_case_and_empty():
    assert sh(f'. {BOX}/readback.sh; readback_verdict a.esm "$1" "$2"', args=[H.upper(), H]).returncode == 0
    assert sh(f'. {BOX}/readback.sh; readback_verdict a.esm "" ""').returncode == 1  # no build hash never passes


@pytest.fixture
def machine(tmp_path):
    """a fake run.sh: answers Get-FileHash for each file name from FAKE_HASHES (name=hash lines); logs commands."""
    b = tmp_path / "run.sh"
    b.write_text('#!/bin/sh\necho "$*" >> "$FAKE_LOG"\n'
                 'n=$(printf %s "$2" | sed "s/.*Data.\\([^\\\\\x27]*\\)\x27.*/\\1/")\n'
                 'grep "^$n=" "$FAKE_HASHES" | cut -d= -f2\n')
    b.chmod(b.stat().st_mode | stat.S_IEXEC)
    return b


def test_readback_all_per_file(tmp_path, machine):
    good, bad = tmp_path / "good.esm", tmp_path / "bad.esp"
    good.write_bytes(b"one")
    bad.write_bytes(b"two")
    hashes = tmp_path / "h"
    hashes.write_text(f"good.esm={hashlib.sha256(b'one').hexdigest().upper()}\nbad.esp={'0' * 64}\n")
    env = {"FAKE_LOG": str(tmp_path / "log"), "FAKE_HASHES": str(hashes)}
    p = sh(f'run={machine}; . {BOX}/readback.sh; readback_all {good} {bad}', env=env)
    assert p.returncode == 1
    assert "good.esm ok" in p.stdout and "bad.esp in the game's Data folder is " + "0" * 64 in p.stderr
    assert "Program Files (x86)" in (tmp_path / "log").read_text()
    p = sh(f'run={machine}; . {BOX}/readback.sh; readback_all {good}', env=env)
    assert p.returncode == 0


def test_deploy_refused_under_stream(tmp_path):
    b = tmp_path / "bin"
    b.mkdir()
    (b / "aws").write_text('#!/bin/sh\ncase "$*" in *State.Name*) echo running ;; *) echo 10.0.0.9 ;; esac\n')
    (b / "ssh").write_text('#!/bin/sh\necho True\n')
    for f in b.iterdir():
        f.chmod(f.stat().st_mode | stat.S_IEXEC)
    home = tmp_path / "home"
    home.mkdir()
    p = sh(f"{BOX}/lod.sh deploy", env={"PATH": f"{b}:{os.environ['PATH']}", "HOME": str(home)})
    assert p.returncode == 4 and "the owner is streaming" in p.stderr
