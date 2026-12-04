"""A bench lays the recorded argonia-skse pack's plugins beside the hand plugin, each proved by hash
(infra/gpu-box/hand_plugin.sh; the machine is a recording stand-in)."""
import hashlib
import os
import subprocess
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _pack(tmp: Path) -> tuple[Path, str, dict]:
    src = tmp / "src/SKSE/Plugins"
    src.mkdir(parents=True)
    files = {"ArgoniaDoorNames.dll": b"doors", "ArgoniaDodgeBuffer.dll": b"dodge", "ArgoniaDodgeBuffer.ini": b"[x]"}
    for n, b in files.items():
        (src / n).write_bytes(b)
    tar = tmp / "pack.tar"
    with tarfile.open(tar, "w") as t:
        t.add(tmp / "src/SKSE", arcname="SKSE")
    return tar, hashlib.sha256(tar.read_bytes()).hexdigest(), {n: hashlib.sha256(b).hexdigest().upper() for n, b in files.items()}


def _run(tmp, tar, sha):
    log = tmp / "calls"
    fake = tmp / "run.sh"
    fake.write_text(f'#!/bin/bash\nprintf "%s\\n" "$*" >> {log}\n[ "$1" = ps ] && [[ "$2" == Get-Content* ]] && echo old\nexit 0\n')
    fake.chmod(0o755)
    build = tmp / "build.sh"
    build.write_text("#!/bin/bash\nexit 0\n")
    build.chmod(0o755)
    env = {**os.environ, "HAND_RUN": str(fake), "HAND_BUILD": str(build), "ARGONIA_SKSE_PACK": str(tar),
           "ARGONIA_SKSE_PACK_SHA": sha}
    r = subprocess.run(["bash", str(REPO / "infra/gpu-box/hand_plugin.sh")], capture_output=True, text=True, env=env)
    return r, log.read_text() if log.exists() else ""


def test_the_packs_plugins_are_sent_beside_the_hand_plugin_and_proved_by_hash(tmp_path):
    tar, sha, hashes = _pack(tmp_path)
    r, calls = _run(tmp_path, tar, sha)
    assert r.returncode == 0, r.stderr
    put = next(c for c in calls.splitlines() if c.startswith("put "))
    assert all(n in put for n in hashes) and put.endswith("derived-hand/argonia-hand/SKSE/Plugins/")
    proof = calls.splitlines()[-1]
    assert all(f"Plugins\\{n}).Hash -ne '{h}'" in proof for n, h in hashes.items()) and f"pack:{sha}" in proof


def test_a_pack_that_is_not_the_recorded_one_is_refused(tmp_path):
    tar, sha, _ = _pack(tmp_path)
    r, calls = _run(tmp_path, tar, "0" * 64)
    assert r.returncode == 1 and "not the recorded argonia-skse pack" in r.stderr and "put " not in calls
