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


KEPT = ("no-assets guard", "nothing of another lane's undone")      # asked at every landing before anything else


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
    assert ran == list(KEPT)
    assert B.KEPT == "assets guard, makers, build" and "BLACKOUT: skipped" in out and "LAND GATE GREEN" in out
    rows = [json.loads(ln) for ln in (state / "blackout-skipped.jsonl").read_text().splitlines()]
    assert {r["tool"] for r in rows} == {"land_gate"} and any("tests" in r["step"] for r in rows)
    st = json.loads(G.stamp_path().read_text())
    assert st["tree"] == git(repo, "rev-parse", "HEAD^{tree}").strip() and st["blackout"]
    assert G.main(["--holds", "base"]) == 0           # land.sh's step after the rebase reruns nothing


def test_a_first_landing_or_a_new_cell_runs_the_whole_draft_check_even_under_the_trial(tmp_path, monkeypatch):
    """2026-12-24: Nenria's first landing passed the trial's lane check with 52 faults, one of them a cell two places both
    changed, which stopped every place's write from main for six hours."""
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT", raising=False)
    r = tmp_path / "r"; r.mkdir(); lane(r)
    monkeypatch.setattr(G, "REPO", r)
    monkeypatch.setattr(G, "makers", lambda paths, own: True)
    ran, green = [], [False]
    monkeypatch.setattr(G, "step", lambda name, cmd, cure, **k: name in KEPT or (ran.append(cmd[-3:]), green[0])[1])
    monkeypatch.setattr(B, "build", lambda repo=None: (True, "built"))
    B.main(["on"])
    refs = r / "newworld/places/mound/spaces/exterior/refs.jsonl"
    refs.parent.mkdir(parents=True); (r / "newworld/places/mound/place.json").write_text("{}")

    def lay(*xs, land=()):
        refs.write_text("".join(json.dumps({"id": f"m.{i}", "pos": [x, 10.0, 0.0]}) + "\n" for i, x in enumerate(xs)))
        (r / "newworld/places/mound/land.jsonl").write_text("".join(json.dumps({"cell": c, "verts": []}) + "\n" for c in land))
        git(r, "add", "-A"); git(r, "commit", "-qm", "place")
    lay(100.0)
    assert G.main(["--base", "base"]) == 1 and ran == [["draft", "check", "mound"]]      # its first landing, red
    green[0] = True
    assert G.main(["--base", "base"]) == 0 and len(ran) == 2
    (r / "tools/a.py").write_text("x = 3\n"); git(r, "commit", "-qam", "tool")
    assert G.main(["--base", "base"]) == 0 and len(ran) == 2                              # the same files: not again
    git(r, "branch", "-f", "base", "HEAD")
    lay(200.0, 4000.0)
    assert G.main(["--base", "base"]) == 0 and len(ran) == 2                              # moved inside its own cell
    lay(200.0, land=[[0, 0], [0, -1]])
    assert G.main(["--base", "base"]) == 0 and len(ran) == 3                              # ground of a new cell
    lay(200.0, 5000.0)
    assert G.owes_whole_check(["newworld/places/mound/spaces/exterior/refs.jsonl"], "base")["mound"].endswith("1,0")


def test_what_stops_a_places_build_is_asked_even_under_the_trial(tmp_path, monkeypatch):
    """2026-12-24: a stock row on a table, an owner no table has each passed the trial's
    lane check and stopped the play machine's update an hour in."""
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT", raising=False)
    r = tmp_path / "r"; r.mkdir(); lane(r)
    monkeypatch.setattr(G, "REPO", r)
    monkeypatch.setattr(G, "makers", lambda paths, own: True)
    monkeypatch.setattr(G, "whole_checks", lambda paths, base: True)
    monkeypatch.setattr(B, "build", lambda repo=None: (True, "built"))
    ran, red = [], []
    monkeypatch.setattr(G, "step", lambda name, cmd, cure, **k: name in KEPT or (ran.append(cmd), not red)[1])
    B.main(["on"])

    def lay(path, text="{}\n"):
        ran.clear()
        (r / path).parent.mkdir(parents=True, exist_ok=True); (r / path).write_text(text)
        git(r, "branch", "-f", "base", "HEAD"); git(r, "add", "-A"); git(r, "commit", "-qm", path)
        return G.main(["--base", "base"])
    assert lay("newworld/places/mound/place.json") == 0 and ran == []
    assert lay("newworld/sources/stock/places/mound.json") == 0 and ran[0][-3:] == ["--stops", "base", "mound"]
    for f in ("people.jsonl", "spaces/Hut/refs.jsonl"):
        assert lay(f"newworld/places/mound/{f}") == 0 and [c[-1] for c in ran] == ["mound"], f
    assert lay("newworld/places/mound/promises.jsonl") == 0 and ran == []
    assert lay("tools/navmesh/nif.py", "x = 1\n") == 0 and ran[0][-2:] == ["tools.navmesh", "against"]
    assert lay("tools/navmesh/README.md", "x\n") == 0 and ran == []
    red.append(1)
    assert lay("tools/navmesh/nif.py", "x = 2\n") == 1
    assert lay("newworld/sources/stock/places/mound.json", '{"loose": []}\n') == 1


def maker_lane(tmp_path, monkeypatch):
    """A lane that changed a people source, in a repo whose maker copies the source into its table."""
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    monkeypatch.delenv("ARGONIA_BLACKOUT_AUDIT", raising=False)
    for k in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{k}_NAME", "t"); monkeypatch.setenv(f"GIT_{k}_EMAIL", "t@t")
    r = tmp_path / "r"
    files = {"tools/__init__.py": "", "tools/newworld/__init__.py": "",
             "tools/newworld/refresh.py": "from pathlib import Path\n"
             "def refresh_tables(root, dry, changed):\n"
             "    s, t = root / 'newworld/sources/people/a.json', root / 'newworld/story/data/db/person.jsonl'\n"
             "    (root / 'ran').open('a').write(' '.join(changed) + '\\n')\n"
             "    old = t.read_text(); t.write_text(s.read_text())\n"
             "    return True, ([] if old == s.read_text() else ['newworld/story/data/db/person.jsonl'])\n",
             "newworld/sources/people/a.json": "1\n", "newworld/story/data/db/person.jsonl": "1\n",
             "docs/other.md": "x\n", ".gitignore": "ran\n__pycache__\n"}
    for f, text in files.items():
        (r / f).parent.mkdir(parents=True, exist_ok=True); (r / f).write_text(text)
    git(r, "init", "-q", "-b", "main"); git(r, "add", "-A"); git(r, "commit", "-qm", "b")
    git(r, "checkout", "-qb", "lane")
    monkeypatch.setattr(G, "REPO", r)
    monkeypatch.setattr(G, "step", lambda *a, **k: True)
    monkeypatch.setattr(G, "tables_sources_changed", lambda ps: any(p.startswith("newworld/sources/people/") for p in ps))
    monkeypatch.setattr(B, "build", lambda repo=None: (True, "built"))
    B.main(["on"])
    return r


def test_a_changed_source_lands_with_its_tables_under_the_trial(tmp_path, monkeypatch):
    """2026-12-24: a people source landed without its tables, and new guards stood in their base's clothes."""
    r = maker_lane(tmp_path, monkeypatch)
    src = r / "newworld/sources/people/a.json"
    src.write_text("2\n"); git(r, "commit", "-qam", "lane")
    assert G.main(["--base", "main"]) == 0
    assert git(r, "show", "HEAD:newworld/story/data/db/person.jsonl") == "2\n"        # made and committed by the check
    assert git(r, "status", "--porcelain") == ""
    assert (r / "ran").read_text() == "newworld/sources/people/a.json\n"             # for the changed source alone
    st = json.loads(G.stamp_path().read_text())
    assert st["tree"] == git(r, "rev-parse", "HEAD^{tree}").strip()                  # land.sh lands this very tree
    # after the rebase: nothing when main changed no source of the lane's; the maker when it did, or never ran
    git(r, "branch", "moved", "main"); wt = tmp_path / "m"; git(r, "worktree", "add", "-q", str(wt), "moved")
    (wt / "docs/other.md").write_text("y\n"); git(wt, "commit", "-qam", "elsewhere"); (r / "ran").unlink()
    assert G.main(["--holds", "moved"]) == 0 and not (r / "ran").exists()
    G.stamp_path().write_text(json.dumps({**st, "main": git(r, "rev-parse", "main").strip()}))
    (wt / "newworld/sources/people/a.json").write_text("3\n"); git(wt, "commit", "-qam", "same source")
    assert G.main(["--holds", "moved"]) == 0 and (r / "ran").exists()
    (r / "ran").unlink()
    G.stamp_path().write_text(json.dumps({"tree": "", "main": git(r, "rev-parse", "moved").strip(), "inputs": [], "blackout": True}))
    assert G.main(["--holds", "main"]) == 0 and (r / "ran").exists()                 # an older branch's stamp


def test_a_deleted_source_remakes_what_was_made_from_it(tmp_path, monkeypatch):
    r = maker_lane(tmp_path, monkeypatch)
    (r / "newworld/sources/people/b.json").write_text("5\n"); git(r, "add", "-A"); git(r, "commit", "-qm", "b")
    git(r, "branch", "-f", "main"); git(r, "rm", "-q", "newworld/sources/people/b.json"); git(r, "commit", "-qm", "gone")
    assert G.main(["--base", "main"]) == 0 and (r / "ran").read_text() == "newworld/sources/people/b.json\n"


def test_a_change_of_no_source_runs_no_maker_and_a_main_tree_commit_is_told(tmp_path, monkeypatch, capsys):
    r = maker_lane(tmp_path, monkeypatch)
    (r / "docs/other.md").write_text("y\n"); git(r, "commit", "-qam", "lane")
    assert G.main(["--base", "main"]) == 0 and not (r / "ran").exists()
    src = "newworld/sources/people/a.json"
    (r / src).write_text("2\n")
    assert G.main([src]) == 1                                # lane_commit: the tables go in the same commit
    assert "commit them by path with the sources: newworld/story/data/db/person.jsonl" in capsys.readouterr().out
    assert G.main([src]) == 0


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
    monkeypatch.setattr(R, "main_world", lambda tree: True)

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


def _set(d: Path, commit: str, esp: bytes):
    import hashlib
    d.mkdir(parents=True)
    (d / "Argonia.esp").write_bytes(esp)
    (d / "scripts").mkdir()
    (d / "scripts/A.pex").write_bytes(b"pex")
    files = {n: hashlib.sha256((d / n).read_bytes()).hexdigest() for n in ("Argonia.esp", "scripts/A.pex")}
    (d / "manifest.json").write_text(json.dumps({"key": "k", "commit": commit, "files": files, "outside": {}}))


def test_the_kept_read_back_of_a_built_set(tmp_path):
    """A set built under the switch reads back only when it is of the commit asked, whole, and every plugin parses."""
    esp = b"TES4" + struct.pack("<I", 0) + b"\0" * 16 + b"GRUP" + struct.pack("<I", 24) + b"\0" * 16
    _set(tmp_path / "s", "a" * 40, esp)
    bad, lines = B.readback(tmp_path / "s", "a" * 40)
    assert bad == [] and len(lines) == 2 and all("main aaaaaaaaa" in ln for ln in lines)
    assert B.readback(tmp_path / "s", "b" * 40)[0]                    # another commit's set
    assert B.readback(tmp_path / "s", "b" * 40, same=True)[0] == []   # the same files kept under their key
    (tmp_path / "s/scripts/A.pex").write_bytes(b"moved")
    assert any("moved or missing" in b for b in B.readback(tmp_path / "s", "a" * 40)[0])
    _set(tmp_path / "t", "a" * 40, b"TES4junk")
    assert any("does not read back" in b for b in B.readback(tmp_path / "t", "a" * 40)[0])


def test_the_full_update_builds_every_game_file_and_skips_only_checks():
    """Main, 2026-12-16: the full update under the switch took every file but the places and quests plugins from the
    last checked set (fast_places.sh all --quests). Now it builds every file of the set from main's newest commit by the
    shared test's own steps and keys (ready_build.sh READY_BUILD_ONLY -> places_deploy.sh PLACES_BUILD_ONLY), every
    check skipped and logged, and reads the set back; it never starts the play machine to compile scripts."""
    up = (ROOT / "tooling/update_play_machine.sh").read_text()
    blk = up[up.index('if [ -n "$bo" ] && { [ $dry = 0 ] || [ $bonly = 1 ]; }'):up.index("elif [ $dry = 0 ] && [ -n \"$tip\" ]")]
    assert "fast_places" not in blk and "READY_BUILD_ONLY=1" in blk and "blackout.py\" readback" in blk
    rb = (ROOT / "tooling/ready_build.sh").read_text()
    assert "PLACES_BUILD_ONLY=1 bash infra/gpu-box/places_deploy.sh --preflight" in rb
    i = rb.index('if [ -n "${READY_BUILD_ONLY:-}" ]'); part = rb[i:rb.index("while :; do", i)]
    assert "copyable.json" not in part.replace("copyable.json and ready.json are never", "") and "mark " not in part
    pd = (ROOT / "infra/gpu-box/places_deploy.sh").read_text()
    for built in ("plugin.sh build", "markers-esp", "plugin.sh scenes", "plugin.sh quests", "faces build", "faces whole",
                  "hist_states build", "banners build", "signs build", "still build", "menus build", "seal_make"):
        assert built in pd
    for checked in ("map markers check", "quests against the built places", "quests held to the proven set", "deploy faults", "borders",
                    "script properties", "clearance owed", "faces check", "banners check", "signs check", "menus check", "doors cache"):
        assert f'skip "{checked}' in pd, checked
    pap = pd[pd.index("for s in papyrus/*.psc"):pd.index('records_jobs.sh" papyrus ||')]
    assert '[ -z "$bonly" ] ||' in pap and "continue" in pap   # never the play machine from a build-only pass
    for args in (["bash", "-n", str(ROOT / "tooling/update_play_machine.sh")], ["bash", "-n", str(ROOT / "tooling/ready_build.sh")],
                 ["bash", "-n", str(ROOT / "infra/gpu-box/places_deploy.sh")]):
        assert subprocess.run(args).returncode == 0
