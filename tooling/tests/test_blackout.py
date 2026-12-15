"""The blackout trial (owner, chat, 2026-12-15): with the switch file present the lane check runs only the kept steps
(the no-assets guard, data parses, the plugin built and read back) and logs every other; without it nothing changes."""
import json
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tooling"))
sys.path.insert(0, str(ROOT))
import blackout as B  # noqa: E402
import land_gate as G  # noqa: E402


def git(root, *a):
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "PATH": "/usr/bin:/bin", "HOME": str(root)}
    return subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True, text=True, env=env).stdout


def lane(tmp_path):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools/a.py").write_text("x = 1\n")
    git(tmp_path, "init", "-q", "-b", "main"); git(tmp_path, "add", "-A"); git(tmp_path, "commit", "-qm", "b")
    git(tmp_path, "branch", "base"); git(tmp_path, "checkout", "-qb", "lane")
    (tmp_path / "tools/a.py").write_text("x = 2\n"); git(tmp_path, "commit", "-qam", "lane")


def test_switch_on_off_and_status(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT", raising=False)
    assert not B.active()
    B.main(["on", "--by", "test"])
    assert B.active() and json.loads((tmp_path / "blackout").read_text())["by"] == "test"
    monkeypatch.setenv("ARGONIA_BLACKOUT_AUDIT", "1")
    assert not B.active()                  # the audit's own runs check as before
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT")
    B.main(["off"])
    assert not B.active()


def test_with_the_switch_the_lane_check_runs_only_the_kept_steps_and_logs_the_rest(tmp_path, monkeypatch, capsys):
    state = tmp_path / "state"
    monkeypatch.setenv("ARGONIA_STATE", str(state))
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT", raising=False)
    repo = tmp_path / "r"; repo.mkdir(); lane(repo)
    monkeypatch.setattr(G, "REPO", repo)
    ran = []
    monkeypatch.setattr(G, "step", lambda name, cmd, cure, **k: ran.append(name) or True)
    monkeypatch.setattr(G, "preflight", lambda base: (_ for _ in ()).throw(AssertionError("preflight ran")))
    monkeypatch.setattr(B, "build", lambda repo=None: (True, "built"))
    B.main(["on"])
    assert G.main(["--base", "base"]) == 0
    out = capsys.readouterr().out
    assert ran == ["no-assets guard"]
    assert "BLACKOUT: skipped" in out and "LAND GATE GREEN" in out
    rows = [json.loads(ln) for ln in (state / "blackout-skipped.jsonl").read_text().splitlines()]
    assert {r["tool"] for r in rows} == {"land_gate"} and any("tests" in r["step"] for r in rows)
    st = json.loads(G.stamp_path().read_text())
    assert st["tree"] == git(repo, "rev-parse", "HEAD^{tree}").strip() and st["blackout"]
    assert G.main(["--holds", "base"]) == 0           # land.sh's step after the rebase reruns nothing


def test_a_red_build_is_red(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT", raising=False)
    repo = tmp_path / "r"; repo.mkdir(); lane(repo)
    monkeypatch.setattr(G, "REPO", repo)
    monkeypatch.setattr(G, "step", lambda *a, **k: True)
    monkeypatch.setattr(B, "build", lambda repo=None: (False, "plugin/Argonia did not build"))
    B.main(["on"])
    assert G.main(["--base", "base"]) == 1


def test_without_the_switch_the_gate_is_unchanged(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    assert not G.blackout_on()
    called = []
    monkeypatch.setattr(G, "preflight", lambda base: called.append(1) or ["x"])
    assert G.main(["tools/a.py"]) == 1 and called


def test_the_read_back_tiles_the_file():
    hdr = b"TES4" + struct.pack("<I", 0) + b"\0" * 16
    grp = b"GRUP" + struct.pack("<I", 24) + b"\0" * 16
    assert B.parse_esp(hdr + grp) is None
    assert B.parse_esp(hdr + grp[:20])
    assert B.parse_esp(b"XXXX" + b"\0" * 20)


def test_the_commit_message_rules_are_skipped_and_logged(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT", raising=False)
    import card_marks
    B.main(["on"])
    m = tmp_path / "msg"; m.write_text("anything at all\n")
    assert card_marks.main_hook([str(m)]) == 0
    assert "commit-line rules" in (tmp_path / "blackout-skipped.jsonl").read_text()


def test_the_rebuild_keeps_disk_memory_and_one_run(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT", raising=False)
    from tools.newworld import rebuild as R
    rows = [("disk: 50 GB free under out/", True, ""), ("memory: x", True, ""),
            ("no other rebuild, place build, studio finalise or stage tool is running", True, ""),
            ("every stale stage's code is the code of its last green run on the small world", False, "owed")]
    assert R.blackout_preflight(rows) == rows        # off: unchanged
    B.main(["on"])
    assert [r[0][:4] for r in R.blackout_preflight(rows)] == ["disk", "memo", "no o"]
    assert "small world" in (tmp_path / "blackout-skipped.jsonl").read_text()


def test_the_world_copy_is_one_copy_and_restores(tmp_path, monkeypatch):
    from tools.newworld import rebuild as R
    monkeypatch.setenv("ARGONIA_WORLD_COPY", str(tmp_path / "copy"))

    class T:
        out = tmp_path / "out"
        state = tmp_path / "out/newworld/rebuild"
    (T.out / "newworld/plugin").mkdir(parents=True); T.state.mkdir(parents=True)
    w = T.out / "newworld/plugin/ArgoniaNewWorld.esm"; w.write_bytes(b"one")
    (T.state / "s.json").write_text("{}")
    assert R.copy_world(T) is None
    w.write_bytes(b"two")
    assert R.copy_world(T) is None                 # the previous copy replaced
    w.write_bytes(b"broken")
    assert R.restore_copy(T) == 0 and w.read_bytes() == b"two"
