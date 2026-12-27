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

    ident = read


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


# ---- a face is made once; an edit of its person makes it again, nothing else does ----------------------------------

SRC = F.pair("Src.esm:000010")
TINT = "data\\Textures\\Actors\\Character\\FaceGenData\\FaceTint\\Src.esm\\00000010.dds"
OURS = "ArgoniaNWPlaces.esp:%06X"


def files():
    return Res({F._key(SRC[0]): nif(TINT), F._key(SRC[1]): b"DDS tint"})


def person(n, look=None, rec="r", row=None, place="town"):
    """One of `people_of`'s people: with a look they are baked, without one they wear a copy of the source's face."""
    row = {"race": "ArgonianRace", "sex": "male"} if row is None else row
    return {"place": place, "id": f"{place}.P{n}", "name": f"P{n}", "fk": OURS % n, "from": "Src.esm:000010", "look": look,
            "shape": {"look": F.face_look(look)} if look else {"from": "Src.esm:000010"}, "row": row, "rec": rec, "traits": False}


def bake(root, people, tmp, data=b"baked"):
    """The Creation Kit's run: it gives a pair for everyone of the plugin, whoever is on the list."""
    for e in people:
        for p in F.pair(e["fk"]):
            (tmp / p).parent.mkdir(parents=True, exist_ok=True)
            (tmp / p).write_bytes(data + e["fk"].encode())
    return F.take_baked(tmp, people, root)


def held(root):
    f = F.folder(root)
    return {p.relative_to(f).as_posix(): p.read_bytes() for p in f.rglob("*") if p.suffix in (".nif", ".dds")}


def town(tmp_path):
    root = tmp_path / "d"
    people = [person(1, {"morphs": [1], "height": 1.0}), person(2, {"morphs": [2]}), person(3)]
    assert F.build(people, files(), root)["made"] == [OURS % 3]
    assert set(F.bake_list(root)) == {OURS % 1, OURS % 2}
    assert bake(root, people, tmp_path / "ck")["still_missing"] == []
    assert F.findings_of(people, root) == [] and len(held(root)) == 6
    return root, people


def again(root, people, tmp_path):
    """A whole later pass: the build, then the kit giving other bytes for everyone. Whose files changed."""
    was = held(root)
    F.build(people, Res({F._key(SRC[0]): nif(TINT) + b"newer mod", F._key(SRC[1]): b"newer tint"}), root)
    bake(root, people, tmp_path / "ck2", b"another kit run")
    now = held(root)
    return {k for k in was.keys() | now.keys() if was.get(k) != now.get(k)}


def test_no_change_but_an_edit_makes_a_face_again(tmp_path, monkeypatch):
    root, people = town(tmp_path)
    # the source mod's files changed, the kit gives other bytes, the code that writes a head mesh changed
    monkeypatch.setattr(F, "retint", lambda b, fk: b"other code")
    assert again(root, people, tmp_path) == set()
    # another person is made, and one goes
    more = [*people[:2], person(4, {"morphs": [4]}, place="camp")]
    assert again(root, more, tmp_path) == set(F.pair(OURS % 4))
    assert set(F.accepted(F.folder(root))) == {OURS % n for n in (1, 2, 3, 4)}      # only a whole place's list takes one out
    assert F.build(more, files(), root, places={"town"})["removed"] == [OURS % 3]
    # a person's height, trade or hours: nothing of their face
    tall = [{**people[0], "look": {"morphs": [1], "height": 1.04}}, more[1], more[2]]
    assert again(root, tall, tmp_path) == set()


def test_a_look_or_record_moved_by_code_keeps_the_face_and_is_a_finding_by_name(tmp_path):
    root, people = town(tmp_path)
    for other in ({**people[0], **{k: person(1, {"morphs": [9]})[k] for k in ("look", "shape")}}, {**people[0], "rec": "moved"}):
        now = [other, *people[1:]]
        assert again(root, now, tmp_path) == set()
        got = F.findings_of(now, root)
        assert [(g[0], g[2]) for g in got] == [("moved", "P1 (town.P1, ArgoniaNWPlaces.esp:000001)")]


def test_an_edited_person_has_theirs_made_again_and_nobody_else(tmp_path):
    root, people = town(tmp_path)
    row = {**people[0]["row"], "look": {"heads": "crowned"}}
    edited = [person(1, {"morphs": [7]}, rec="r2", row=row), *people[1:]]
    assert again(root, edited, tmp_path) == set(F.pair(OURS % 1))
    assert F.findings_of(edited, root) == [] and again(root, edited, tmp_path) == set()
    # the made face stands until the new one is there: a stopped update shows the old face, never none
    edited[1] = person(2, {"morphs": [8]}, rec="r3", row=row)
    F.build(edited, files(), root)
    assert set(F.bake_list(root)) == {OURS % 2} and set(F.pair(OURS % 2)) <= set(held(root))
    assert F.whole(edited, root) == {"people": 3, "have": 3, "to_bake": 1, "missing": []}


def test_a_face_is_ordered_again_by_name_with_its_reason(tmp_path):
    import pytest
    root, people = town(tmp_path)
    with pytest.raises(SystemExit, match="1 of 2"):
        F.order(["town.P1", "town.P9"], "why", root)
    assert again(root, people, tmp_path) == set()
    F.order(["town.P1"], "the owner rejected it", root)
    assert again(root, people, tmp_path) == set(F.pair(OURS % 1)) and again(root, people, tmp_path) == set()


def test_a_face_altered_without_an_edit_fails_by_name_and_is_put_back(tmp_path, monkeypatch):
    root, people = town(tmp_path)
    f, was, bucket = F.folder(root), held(root), {}

    def aws(cmd, *a):
        a = [x for x in a if x != "--only-show-errors"]
        if cmd == "ls":
            return "".join(f"2026-12-26 10:00:00 1 {k}\n" for k in bucket)
        if a[0] == "--recursive" and a[1].startswith("s3:"):
            [(Path(a[2]) / k).write_bytes(b) for k, b in bucket.items()]
        elif a[0] == "--recursive":
            bucket.update({p.name: p.read_bytes() for p in Path(a[1]).iterdir()})
        elif a[0].startswith("s3:"):
            Path(a[1]).write_bytes(bucket[a[0].rsplit("/", 1)[1]])
        else:
            bucket[a[1].rsplit("/", 1)[1]] = Path(a[0]).read_bytes()
        return ""
    assert F.store(root, aws) == 4 and F.store(root, aws) == 0       # the six files are four contents: this kit gives a pair one content
    a, b = F.pair(OURS % 1)
    (f / a).write_bytes(b"by hand")
    (f / b).unlink()
    (f / "meshes/stray.nif").write_bytes(b"x")
    got = F.findings_of(people, root)
    assert [g[0] for g in got] == ["altered", "lost", "unrecorded"] and "P1 (town.P1" in got[0][2] and a in got[0][3]
    assert again(root, people, tmp_path) == set()                     # a fault is never cured by making the face again
    (f / "meshes/stray.nif").unlink()
    assert sorted(F.restore(root, aws)) == sorted([a, b]) and held(root) == was and F.findings_of(people, root) == []
    import pytest
    monkeypatch.setattr(F, "FEW", 0)                                  # many at once: fetched together, the same bytes
    (f / a).unlink()
    assert F.restore(root, aws) == [a] and held(root) == was
    (f / F.RECORD).unlink()
    with pytest.raises(SystemExit, match="restore"):                  # a folder of faces with no record is never made again
        F.build(people, files(), root)
    assert F.restore(root, aws) == [] and F.findings_of(people, root) == [] and held(root) == was


def test_a_build_that_would_remove_most_faces_refuses(tmp_path, monkeypatch):
    import pytest
    monkeypatch.delenv("FACES_ALLOW_PRUNE", raising=False)
    root, people = tmp_path / "d", [person(n) for n in range(1, 31)]
    F.build(people, files(), root)
    with pytest.raises(SystemExit, match="would remove 30 of 30"):
        F.build([], files(), root, places={"town"})
    assert len(held(root)) == 60


def test_whole_counts_a_person_with_no_face_and_not_to_bake_as_missing(tmp_path):
    root, people = town(tmp_path)
    more = [*people, person(5), {**person(6, {"morphs": [6]}), "rec": None}, person(7, {"morphs": [7]})]
    w = F.whole(more, root)
    assert w["people"] == 6 and w["missing"] == [OURS % 5, OURS % 6] and F.whole_rc(w) == 1
    assert F.whole_rc(F.whole(people, root)) == 0


def test_an_updates_bake_goes_back_to_the_shared_folder_and_an_older_set_never_does(tmp_path):
    root, people = town(tmp_path)
    shared = tmp_path / "shared"
    people.append(person(4, {"morphs": [4]}))
    import shutil
    shutil.copytree(root, shared)
    F.build(people, files(), root)
    bake(root, people, tmp_path / "ck3")
    assert F.share_baked(F.folder(root), F.folder(shared)) == [OURS % 4] and held(shared) == held(root)
    F.order(["town.P1"], "again", shared)
    F.build(people, files(), shared)
    bake(shared, people, tmp_path / "ck4", b"newer")
    was = held(shared)
    assert F.share_baked(F.folder(root), F.folder(shared)) == [] and held(shared) == was


def _record(sig, fid, subs, flags=0):
    body = b"".join(s + struct.pack("<H", len(v)) + v for s, v in subs)
    return struct.pack("<4sIIIII", sig, len(body), flags, fid, 0, 0) + body


def _esp(path, people, masters=("Skyrim.esm",)):
    head = _record(b"TES4", 0, [(b"MAST", m.encode() + b"\0") for m in masters])
    recs = b"".join(_record(b"NPC_", fid, subs) for fid, subs in people)
    path.write_bytes(head + b"GRUP" + struct.pack("<I4sIII", 24 + len(recs), b"NPC_", 0, 0, 0) + recs)


def test_the_built_record_is_read_for_what_shapes_the_face_alone(tmp_path):
    esp = tmp_path / F.PLUGIN
    link = lambda m, i: struct.pack("<I", m << 24 | i)     # noqa: E731
    acbs = lambda flags=0, level=5, tf=0: struct.pack("<IhhhhhhhH", flags, 0, 0, level, 0, 0, 0, 0, tf) + b"\0" * 4   # noqa: E731

    def rec(masters=("Skyrim.esm",), own=1, **kw):
        subs = {b"ACBS": acbs(), b"VMAD": b"s", b"RNAM": link(0, 0x13740), b"PNAM": link(own, 0x800), b"NAM7": struct.pack("<f", 50), b"NAM6": b"tall",
                b"PKID": b"home", **{k.encode(): v for k, v in kw.items()}}
        _esp(esp, [(own << 24 | 1, list(subs.items()))], masters)
        got = F.built_people(esp)
        assert list(got) == [OURS % 1]
        return got[OURS % 1]
    was = rec()
    for same in ({"VMAD": b"other"}, {"PKID": b"away"}, {"NAM6": b"shrt"}, {"ACBS": acbs(level=30)}):
        assert rec(**same) == was, same
    assert rec(masters=("Skyrim.esm", "Update.esm"), own=2) == was       # a new master renumbers every link of ours
    for moved in ({"NAM7": struct.pack("<f", 60)}, {"PNAM": link(1, 0x801)}, {"RNAM": link(0, 0x13741)}, {"ACBS": acbs(1)}, {"QNAM": b"skin"}):
        assert rec(**moved)["rec"] != was["rec"], moved
    assert rec(ACBS=acbs(tf=1), TPLT=link(0, 0x77))["traits"] and not was["traits"]


def test_the_plan_gives_a_person_with_a_made_face_their_look_again(tmp_path):
    """The drawing code, the profiles or a new neighbour never draws a made face anew (looks.place_looks); a new
    person's look is drawn clear of the made ones."""
    from tools.places import looks
    cfg, parts = looks.load(), looks.load_parts()
    rows = [{"id": f"town.{i:02d}", "race": "ArgonianRace", "sex": "male", "culture_id": "forest-green", "trade": "smith"} for i in range(6)]
    first = looks.place_looks(cfg, parts, rows)
    odd = {**first["town.03"], "weight": 1.5}          # as an older version of the code drew it
    root = tmp_path / "d"
    f = F.folder(root)
    f.mkdir(parents=True)
    shapes = lambda r: {k: r[k] for k in F.ROW_SHAPES if k in r}     # noqa: E731
    F._keep(f, {OURS % 3: {"place": "town", "id": "town.03", "look": odd, "row": shapes(rows[3])}})
    retrade = [{**r, "trade": "scribe", "wealth": "W5"} for r in rows]
    more = [{**rows[0], "id": "town.0"}, *retrade]
    got = looks.place_looks(cfg, parts, more, made=F.made_looks("town", more, root))
    assert got["town.03"] == odd and len(got) == 7
    assert min(looks.face_distance(got["town.03"], v) for k, v in got.items() if k != "town.03") >= looks.NEAR_FACE
    edited = [r if r["id"] != "town.03" else {**r, "look": {"weight": 90}} for r in more]
    assert F.made_looks("town", edited, root) == {} and F.made_looks("camp", more, root) == {}


def test_an_update_reads_the_people_of_the_plugin_it_bakes_not_the_trees_own(tmp_path, monkeypatch):
    # the 2026-12-11 red: the bake list came from the checked game files' plugin, take and check read the running tree's
    # own build
    out, seal_esp = tmp_path / "out", tmp_path / "seal" / F.PLUGIN
    monkeypatch.delenv("FACES_ESP", raising=False)
    assert F.plugin_of(out) == out / "plugin" / F.PLUGIN
    monkeypatch.setenv("FACES_ESP", str(seal_esp))
    assert F.plugin_of(out) == seal_esp
    assert "export FACES_ESP=$esp" in (F.ROOT / "infra/gpu-box/places_deploy.sh").read_text()


def test_no_key_decides_that_a_face_is_made_again():
    sh = (F.ROOT / "infra/gpu-box/places_deploy.sh").read_text()
    assert "faces_in" not in sh and "key_fresh faces" not in sh and "stamps.json" not in sh and not hasattr(F, "VERSION")
    bake = sh[sh.index("\nbake() {"):]
    assert bake.index("keep_faces &&") < bake.index("send_faces &&")        # a stopped bake's faces are kept first


def test_a_finished_bake_leaves_data_before_any_later_step_and_converts_in_batches():
    """A bake lost its 488 faces on 2026-12-27: one texconv call was too long for Windows, and the game's next start laid
    Data afresh over what the kit had written there."""
    s = (Path(__file__).resolve().parents[2] / "infra/gpu-box/records_jobs.ps1").read_text()
    kept, stamp, conv = s.index('Move-Item $geom "$kept'), s.index("| Set-Content $baked"), s.index("& $tc -nologo")
    assert kept < stamp < conv
    assert "$i += 50" in s[:conv]


def test_an_edited_persons_old_face_lying_where_the_kit_writes_is_not_taken_as_made(tmp_path):
    """27 December 2026: a failed bake read back the laid faces, and an edited person's old one was recorded as new."""
    root, people = town(tmp_path)
    f = F.folder(root)
    old = {p: (f / p).read_bytes() for p in F.pair(people[0]["fk"])}
    F.order([people[0]["id"]], "edited", root)
    F.build(people, files(), root)
    src = tmp_path / "laid"
    for p, b in old.items():
        (src / p).parent.mkdir(parents=True, exist_ok=True)
        (src / p).write_bytes(b)
    assert F.take_baked(src, people, root) == {"taken": 0, "still_missing": [people[0]["fk"]]}
    assert F.accepted(f)[people[0]["fk"]].get("edit")


def test_people_of_a_plugin_being_sent_have_the_looks_that_are_built(tmp_path, monkeypatch):
    """The looks come from what is built of the place, never from this tree's own older plan."""
    from tools.places import built as T
    monkeypatch.setattr(T, "record", lambda pid, places: {"parts": {}})
    monkeypatch.setattr(T, "rows_of", lambda rec: {})
    monkeypatch.setattr(T, "whole", lambda rows: {"people": {"npcs": ["built"]}})
    (tmp_path / "shards/a").mkdir(parents=True)
    (tmp_path / "shards/a/plan.json").write_text('{"people": {"npcs": ["old"]}}')
    assert F._plan(tmp_path, "a", True)["people"]["npcs"] == ["built"]
    assert F._plan(tmp_path, "a", False)["people"]["npcs"] == ["old"]
