"""Installed mods are kept whole and checked against their record (2026-12-09: a cut had thinned 3,117 files from 68
mods, 1,013 of them files the game reached); a stage of the build VM's stack and the shared test never overlap."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tooling"))
import stack_record as S  # noqa: E402


def _stack(tmp_path, files, on_disk):
    st = tmp_path / "stack"
    (st / "MO2" / "root").mkdir(parents=True)
    rec = {"rows": {}, "plugins": [], "files": {k: [m, "x"] for k, m in files.items()}}
    (st / S.RECORD).write_text(json.dumps(rec))
    for rel in on_disk:
        f = st / "MO2" / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("x")
    return st


def test_the_check_counts_every_missing_file_whatever_its_use(tmp_path, monkeypatch):
    files = {"meshes\\a\\Used.nif": "m", "textures\\a\\unused.dds": "m", "..\\skse64_loader.exe": "skse"}
    st = _stack(tmp_path, files, ["mods/m/Meshes/A/used.nif", "mods/skse/scripts/x.pex", "root/skse64_loader.exe"])
    monkeypatch.setattr(S, "STACK", st)
    n, lines = S.check()
    assert n == 1 and lines == ["m: 1 missing (e.g. textures\\a\\unused.dds)"]   # case ignored; root files found
    assert S.main(["check"]) == 1


def test_what_the_game_reaches_is_measured_from_the_files():
    named = {"armor\\x\\boots_1.nif", "textures\\x\\wall.dds", "meshes\\y\\rock.nif"}
    assert S.reached("meshes\\armor\\x\\boots_0.nif", named, set()) == "weight twin of a named model"
    assert S.reached("textures\\x\\wall_n.dds", named, set()) == "a map of a named texture"
    assert S.reached("meshes\\y\\rock.nif", named, set()) == "named"
    assert S.reached("meshes\\t\\tree_lod_flat.nif", set(), set()).startswith("a far (LOD) copy")
    assert S.reached("scripts\\q.pex", set(), set()).startswith("reached by convention")
    assert S.reached("textures\\v\\override.dds", set(), {"textures\\v\\override.dds"}) == "overrides an archived file"
    assert S.reached("meshes\\z\\spare.nif", named, set()) is None
    assert "meshes\\y\\rock.nif" in S.strings(b"MODL\x13\x00Meshes/Y/Rock.nif\x00")


def test_the_update_says_a_miss_loudly_and_the_deploy_check_is_red_on_it():
    up = (ROOT / "tooling" / "update_play_machine.sh").read_text()
    i = up.index("tooling/stack_record.py\" check")
    block = up[i:up.index("\nfi\n", i)]
    assert "say \"WARNING" in block and "finish" not in block and "exit" not in block   # never a refusal
    import deploy_check as D
    assert any(name == "staged mods" and "stack_record.py" in " ".join(cmd) for name, cmd, *_ in D.STAGES)
    assert "staged mods" in D.MACHINE   # the machine's state: run every time, never kept green by the tree


def test_the_mods_are_never_thinned():
    tidy = (ROOT / "tooling" / "tidy.py").read_text()
    assert "pack_cut" not in tidy
    assert re.search(r'raise SystemExit\("pack_cut lists only', (ROOT / "tooling" / "pack_cut.py").read_text())


def test_a_stage_of_the_stack_holds_the_world_for_writing():
    s = (ROOT / "infra" / "gpu-box" / "stack.py").read_text()
    body = s[s.index("def cmd_stage(a):"):s.index("def _stage(a):")]
    assert 'heavy_lock("mod stage", world="write" if lays(a) else "none"' in body and "return _stage(a)" in body
    assert '"--again"' in s


def test_a_stage_with_no_row_to_lay_asks_for_no_part_of_the_world(tmp_path, monkeypatch):
    import argparse
    import sys
    sys.path.insert(0, str(ROOT / "infra" / "gpu-box"))
    import stack as S
    row = {"id": "a", "group": "g"}
    monkeypatch.setattr(S, "archive_path", lambda m: tmp_path / "no-archive")
    monkeypatch.setattr(S, "MO2", tmp_path)
    monkeypatch.setattr(S, "manifest", lambda: {})
    monkeypatch.setattr(S, "chosen", lambda doc, dev: [row])
    monkeypatch.setattr(S, "stage_key", lambda m: "k")
    (tmp_path / "mods" / "a").mkdir(parents=True)
    a = argparse.Namespace(dev=False, again=None)
    monkeypatch.setattr(S, "staged_ok", lambda *x: True)
    assert not S.lays(a) and S.lays(argparse.Namespace(dev=False, again=["a"]))
    monkeypatch.setattr(S, "staged_ok", lambda *x: False)
    assert S.lays(a)
    monkeypatch.setattr(S, "staged_ok", lambda *x: True)
    (tmp_path / "mods" / "gone").mkdir()
    assert S.lays(a)


def test_a_row_only_the_game_reads_is_laid_beside_the_readers(tmp_path, monkeypatch):
    """2026-12-25: a soundtrack and one shader include waited 590 s on a lane's furnishing run, the play machine up."""
    import argparse
    import json as J
    import sys
    import tarfile
    import zipfile
    sys.path.insert(0, str(ROOT / "infra" / "gpu-box"))
    import stack as S
    rows = [{"id": "songs", "source": {"built": "songs"}}, {"id": "shader", "source": {}, "pick": ["Shaders/Sky/Sky.hlsli"]}]
    monkeypatch.setattr(S, "MO2", tmp_path / "mo2")
    monkeypatch.setattr(S, "STACK", tmp_path)
    monkeypatch.setattr(S, "manifest", lambda: {})
    monkeypatch.setattr(S, "chosen", lambda doc, dev: rows)
    monkeypatch.setattr(S, "archive_path", lambda m: tmp_path / m["id"])
    monkeypatch.setattr(S, "staged_ok", lambda *x: False)
    a = argparse.Namespace(dev=False, again=None, into=None)
    assert S.lays(a)                                       # the archives not here: it cannot be told
    (tmp_path / "x.wav").write_text("x")
    with tarfile.open(tmp_path / "songs", "w") as t:
        t.add(tmp_path / "x.wav", "music/argonia/x.wav")
    with zipfile.ZipFile(tmp_path / "shader", "w") as z:
        z.writestr("Shaders/Sky/Sky.hlsli", "x")
        z.writestr("Shaders/Features/Sky.ini", "not picked")
    assert not S.lays(a)
    rows[1]["pick"] = ["Shaders/*"]
    assert S.lays(a)                                       # the ini is one of the files a tool here reads
    rows[1]["pick"] = ["Shaders/Sky/Sky.hlsli"]
    old = tmp_path / "mo2/mods/songs/meshes/a.nif"
    old.parent.mkdir(parents=True)
    old.write_text("x")
    assert S.lays(a)                                       # a model of its earlier copy goes
    assert J.dumps(sorted(m["id"] for m in rows if S.holds_what_is_read(m, tmp_path / "mo2/mods"))) == '["songs"]'
    sh = (ROOT / "tooling/update_play_machine.sh").read_text()
    assert '["read"]' in sh and sh.index("stack.py fetch --owed") < sh.index('lays_read "$rt" || rm -f "$state/update-lays"')


def test_the_update_says_it_has_mods_to_lay_until_they_are_laid():
    s = (ROOT / "tooling" / "update_play_machine.sh").read_text()
    for start in ('upd-fast.XXXXXX', 'upd-mods.XXXXXX'):
        i = s.index(start)
        assert s.rfind('> "$state/update-lays"', 0, i) > 0 and 'rm -f "$state/update-lays"' in s[i:]
    assert 'rm -f "$state/play-machine-updating" "$state/update-lays"' in s      # and at every end
