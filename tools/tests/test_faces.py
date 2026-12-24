"""tools/places/faces.py: each built person's face, the tint path rewrite, the made files and the findings."""
import json
import struct
from pathlib import Path

from tools.places import faces as F


def nif(tint: str) -> bytes:
    """A minimal 20.2.0.7 NIF: two blocks, the second a texture set holding `tint` as a sized string."""
    h = b"Gamebryo File Format, Version 20.2.0.7\n" + struct.pack("<IBII", 0x14020007, 1, 12, 2) + struct.pack("<I", 100)
    h += b"\x01\x00" * 3
    h += struct.pack("<H", 2) + struct.pack("<I", 6) + b"NiNode" + struct.pack("<I", 20) + b"BSShaderTextureSet\x00\x00"
    h += struct.pack("<HH", 0, 1)
    b0 = b"\x00" * 8
    t = tint.encode()
    b1 = struct.pack("<I", 2) + struct.pack("<I", 3) + b"abc" + struct.pack("<I", len(t)) + t
    h += struct.pack("<II", len(b0), len(b1)) + struct.pack("<II", 0, 0) + struct.pack("<I", 0)
    return h + b0 + b1


def test_retint_names_our_tint_and_keeps_blocks_whole():
    src = nif("data\\Textures\\Actors\\Character\\FaceGenData\\FaceTint\\Skyrim.esm\\00013BBF.dds")
    out = F.retint(src, "ArgoniaNWPlaces.esp:012FE7")
    assert F.tint_paths(out) == ["data\\Textures\\Actors\\Character\\FaceGenData\\FaceTint\\ArgoniaNWPlaces.esp\\00012FE7.dds"]
    sizes_at, first, sizes = F._header(out)
    assert first + sum(sizes) == len(out)


def test_pair_is_named_by_the_defining_plugin_and_id():
    assert F.pair("Black Marsh.esm:00FF4D") == (
        "meshes/actors/character/facegendata/facegeom/black marsh.esm/0000ff4d.nif",
        "textures/actors/character/facegendata/facetint/black marsh.esm/0000ff4d.dds")


def _plan(npcs, dump, rows=None, have=()):
    return F.plan([{"id": "p", "npcs": npcs}], dump, rows or {}, lambda path: path in have)


def test_copy_template_twin_missing_and_mismatch():
    npcs = [{"id": "p.a", "name": "A", "fk": "Ours.esp:000001", "from": "Src.esm:000010"},
            {"id": "p.b", "name": "B", "fk": "Ours.esp:000002", "from": "Src.esm:000011"},
            {"id": "p.c", "name": "C", "fk": "Ours.esp:000003", "from": "Src.esm:000010"},
            {"id": "p.d", "name": "D", "fk": "Ours.esp:000004", "from": "Src.esm:000012"},
            {"id": "p.e", "name": "E", "fk": "Ours.esp:000005", "from": "Src.esm:000013"}]
    dump = {"Ours.esp:000001": {"face_from": "Ours.esp:000001", "race_edid": "ArgonianRace", "female": False},
            "Ours.esp:000002": {"face_from": "Src.esm:000020", "race_edid": "ArgonianRace", "female": True},
            "Ours.esp:000003": {"face_from": "Ours.esp:000003", "race_edid": "ArgonianRace", "female": False},
            "Ours.esp:000004": {"face_from": "levelled:Src.esm:000099"},
            "Ours.esp:000005": {"face_from": "Ours.esp:000005", "race_edid": "NordRace", "female": False}}
    have = {*F.pair("Src.esm:000010"), *F.pair("Src.esm:000020")}
    rows = {"p.e": {"race": "ArgonianRace", "sex": "male"}, "p.b": {"race": "ArgonianRace", "sex": "female"}}
    people, findings = _plan(npcs, dump, rows, have)
    kinds = {e["id"]: e["kind"] for e in people}
    assert kinds == {"p.a": "copy", "p.b": "template", "p.c": "copy", "p.e": "copy"}
    assert people[0]["dst"] == F.pair("Ours.esp:000001")
    cls = sorted((f[0], f[2].split(" ")[0]) for f in findings)
    assert ("levelled", "D") in cls and ("no_face", "E") in cls and ("row_mismatch", "E") in cls
    assert [f for f in findings if f[0] == "twin"][0][2].startswith("A (p.a), C (p.c)")
    assert not any(f[2].startswith("B") for f in findings)


class Res:
    def __init__(self, files):
        self.files = files

    def read(self, key):
        return self.files.get(key)


def test_build_makes_keeps_and_removes(tmp_path):
    src = F.pair("Src.esm:000010")
    res = Res({F._key(src[0]): nif("data\\Textures\\Actors\\Character\\FaceGenData\\FaceTint\\Src.esm\\00000010.dds"),
               F._key(src[1]): b"DDS tint"})
    e = {"place": "p", "id": "p.a", "name": "A", "fk": "Ours.esp:000001", "kind": "copy", "face": "Src.esm:000010",
         "src": src, "dst": F.pair("Ours.esp:000001")}
    stray = F.folder(tmp_path) / "meshes/old.nif"
    stray.parent.mkdir(parents=True)
    stray.write_bytes(b"x")
    assert F.build([e], res, tmp_path) == {"made": 1, "kept": 0, "removed": 1, "to_bake": 0, "folder": str(F.folder(tmp_path))}
    assert F.build([e], res, tmp_path)["kept"] == 1
    assert F.built_findings([e], res, tmp_path) == []
    assert (F.folder(tmp_path) / e["dst"][1]).read_bytes() == b"DDS tint"
    (F.folder(tmp_path) / e["dst"][0]).unlink()
    assert [f[0] for f in F.built_findings([e], res, tmp_path)] == ["not_built"]


def test_a_record_of_ours_with_no_source_face_is_baked_then_taken(tmp_path):
    fk = "ArgoniaNWPlaces.esp:000010"
    npcs = [{"id": "p.a", "name": "A", "fk": fk, "from": "Black Marsh.esm:00FF4D"}]
    dump = {fk: {"face_from": fk, "face_sig": "SIG1"}}
    people, findings = _plan(npcs, dump)
    assert findings == [] and people[0]["kind"] == "bake" and people[0]["dst"] == F.pair(fk)
    assert F.bake_list(people, tmp_path) == {fk: "SIG1"}
    assert [f[0] for f in F.built_findings(people, Res({}), tmp_path)] == ["not_baked"]
    ck = tmp_path / "ck"
    for p in F.pair(fk):
        (ck / p).parent.mkdir(parents=True, exist_ok=True)
        (ck / p).write_bytes(b"baked")
    assert F.take_baked(ck, people, tmp_path) == {"taken": 1, "still_missing": []}
    assert F.bake_list(people, tmp_path) == {} and F.built_findings(people, Res({}), tmp_path) == []
    assert F.build(people, Res({}), tmp_path)["removed"] == 0
    people[0]["sig"] = "SIG2"   # the record's face changed: baked again
    assert F.bake_list(people, tmp_path) == {fk: "SIG2"}


def test_records_jobs_facegen_dry_run_lists_keys(tmp_path):
    """records_jobs.sh facegen --dry-run prints each person to bake by form key, from the bake list, and sends nothing."""
    import os
    import subprocess
    repo = Path(__file__).resolve().parents[2]

    def dry(bake):
        (tmp_path / "argonia-faces").mkdir(exist_ok=True)
        (tmp_path / "argonia-faces/bake.json").write_text(json.dumps(bake))
        r = subprocess.run([str(repo / "infra/gpu-box/records_jobs.sh"), "facegen", "--dry-run"], capture_output=True, text=True,
                           cwd=repo, env={**os.environ, "FACES_BUILT": "1", "ARGONIA_DERIVED": str(tmp_path)})
        assert r.returncode == 0, r.stderr
        return r.stdout.splitlines()
    keys = ["ArgoniaNWPlaces.esp:000012", "ArgoniaNWPlaces.esp:00000A"]
    assert dry({k: "SIG" for k in keys}) == ["facegen: 2 to bake", *sorted(keys)]
    assert dry({}) == ["facegen: 0 to bake"]


def test_the_people_findings_are_the_places_own_check(monkeypatch):
    """same_dress and the rest are judged by the place's check (at its landing), from its plan and the built dump."""
    from tools.places import check as C, faces as F
    assert C.CHECKS["faces"] is C.check_faces
    seen = {}

    def pf(pid, npcs, dump, resolver=None, full_head=None):
        seen.update(pid=pid, n=len(npcs), dump=sorted(dump))
        return [], [("same_dress", pid, "A (a), B (b)", "2 people wear one set of clothes")]
    monkeypatch.setattr(F, "place_findings", pf)
    ctx = {"place_id": "town", "plan": {"people": {"npcs": [{"fk": "1"}, {"fk": "2"}]}}, "dump": {"npcs": [{"fk": "1"}, {"fk": "2"}]}}
    assert C.check_faces(ctx) == ["same_dress: A (a), B (b): 2 people wear one set of clothes"]
    assert seen == {"pid": "town", "n": 2, "dump": ["1", "2"]}


def test_guards_share_a_uniform_but_no_one_else_shares_a_dress():
    from tools.places import faces as F
    uniform, robe = ["Skyrim.esm:0A1"], ["Skyrim.esm:0B2"]
    guards = [{"fk": f"g{i}", "id": f"g{i}", "role": "guard"} for i in range(14)]
    weavers = [{"fk": f"w{i}", "id": f"w{i}", "role": "resident"} for i in range(2)]
    dump = {**{g["fk"]: {"outfit_items": uniform} for g in guards}, **{w["fk"]: {"outfit_items": robe} for w in weavers}}
    got = F.dress_findings({"id": "helstrom", "npcs": guards + weavers}, dump, lambda k: False)
    assert [(c, who) for c, _, who, _ in got] == [("same_dress", "None (w0), None (w1)")]
    mixed = F.dress_findings({"id": "x", "npcs": guards[:1] + weavers[:1]},
                             {"g0": {"outfit_items": robe}, "w0": {"outfit_items": robe}}, lambda k: False)
    assert [c for c, *_ in mixed] == ["same_dress"]


def test_a_build_that_would_remove_most_faces_refuses(tmp_path, monkeypatch):
    monkeypatch.delenv("FACES_ALLOW_PRUNE", raising=False)
    f = F.folder(tmp_path)
    for i in range(30):
        (f / "meshes").mkdir(parents=True, exist_ok=True)
        (f / f"meshes/{i}.nif").write_bytes(b"x")
    import pytest
    with pytest.raises(SystemExit, match="would remove 30 of 30"):
        F.build([], None, tmp_path)
    assert len(list((f / "meshes").glob("*.nif"))) == 30


def test_whole_counts_a_person_without_files_as_missing_unless_to_bake(tmp_path):
    f = F.folder(tmp_path)
    (f / "meshes").mkdir(parents=True)
    (f / "meshes/a.nif").write_bytes(b"x")
    (f / "meshes/a.dds").write_bytes(b"x")
    people = [{"fk": "P:1", "kind": "copy", "dst": ["meshes/a.nif", "meshes/a.dds"]},
              {"fk": "P:2", "kind": "copy", "dst": ["meshes/b.nif", "meshes/b.dds"]}]
    w = F.whole(people, tmp_path)
    assert w["people"] == 2 and w["have"] == 1 and w["missing"] == ["P:2"]


def test_face_bake_copy_leaves_creatures_out():
    """Faces.cs: a creature override (race without FaceGen Head) never reaches the bake; a person does; an unknown race fails."""
    import subprocess
    from tools.places import build as B
    B._build_tool()
    r = subprocess.run(["dotnet", str(B.TOOL), "facestest"], env=B.DOTNET_ENV, capture_output=True, text=True, timeout=900)
    assert r.returncode == 0 and "facestest: ok" in r.stdout, r.stdout + r.stderr


def test_every_way_to_a_set_tries_the_bakes_copy_first():
    """The bake runs last, on the play machine: its copy of the plugin is made dry before a set is sent, fast or full
    (2026-12-23: a fast update sent everything, then baked no face)."""
    root = Path(__file__).resolve().parents[2]
    for f in ("tooling/fast_places.sh", "infra/gpu-box/places_deploy.sh"):
        assert 'build.tool("faces", sys.argv[1], "-", str(build.WORLD_ESM))' in (root / f).read_text(), f


def test_an_update_reads_the_people_of_the_plugin_it_bakes_not_the_trees_own(tmp_path, monkeypatch):
    # the 2026-12-11 red: the bake list came from the checked game files' plugin, take and check read the running
    # tree's own build (another plugin, other face signatures); a face baked and taken then failed the check after it
    out = tmp_path / "out"
    seal_esp = tmp_path / "seal" / F.PLUGIN
    monkeypatch.delenv("FACES_ESP", raising=False)
    assert F.plugin_of(out) == out / "plugin" / F.PLUGIN
    monkeypatch.setenv("FACES_ESP", str(seal_esp))
    assert F.plugin_of(out) == seal_esp
    sigs = {out / "plugin" / F.PLUGIN: "TREE", seal_esp: "SEAL"}
    fk = "ArgoniaNWPlaces.esp:000010"
    npcs = [{"id": "p.a", "name": "A", "fk": fk, "from": "Black Marsh.esm:00FF4D"}]
    people = lambda: _plan(npcs, {fk: {"face_from": fk, "face_sig": sigs[F.plugin_of(out)]}})[0]   # noqa: E731
    f = tmp_path / "d"
    assert F.bake_list(people(), f) == {fk: "SEAL"}
    ck = tmp_path / "ck"
    for p in F.pair(fk):
        (ck / p).parent.mkdir(parents=True, exist_ok=True)
        (ck / p).write_bytes(b"baked")
    assert F.take_baked(ck, people(), f)["taken"] == 1
    assert F.built_findings(people(), Res({}), f) == []
    for line in ("export FACES_ESP=$esp",):
        assert line in (F.ROOT / "infra/gpu-box/places_deploy.sh").read_text()
