"""The looks resolver (tools/places/looks.py, docs/design/appearances.md) on the six drafted places' people: every
person resolves, deterministically, by origin not residence, and no household shares a face."""
import collections

import pytest

from tools.places import looks

PLACES = ["helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68"]
CFG = looks.load()


@pytest.mark.parametrize("pid", PLACES)
def test_every_person_resolves_and_no_household_shares_a_face(pid):
    persons = looks.persons_of(pid)
    got = looks.resolve_place(CFG, persons)
    assert set(got) == {p["id"] for p in persons}
    assert got == looks.resolve_place(CFG, list(reversed(persons)))      # deterministic, order-free
    by_house = collections.defaultdict(list)
    for p in persons:
        by_house[(p.get("household") or {}).get("id")].append(got[p["id"]]["template"])
    for hid, ts in by_house.items():
        assert len(ts) == len(set(ts)) or len(ts) > CFG["pool"]["default"], hid
    for p in persons:
        lk = got[p["id"]]
        assert lk["race"] == (p.get("race") or "ArgonianRace") and lk["sex"] == p["sex"]
        lo, hi = looks.profile(CFG, lk["race"], p.get("culture_id"))["weight"]
        assert lo <= lk["weight"] <= hi


def test_origin_not_residence_and_peoples_override():
    a = {"id": "x.1", "race": "ArgonianRace", "sex": "female", "culture_id": "jade", "household": {"id": "h"}}
    b = {**a, "id": "x.2", "people": "naga", "household": {"id": "g"}}
    got = looks.resolve_place(CFG, [a, b])
    assert got["x.1"]["template"].startswith("ArgonianRace/jade/female/")      # a Sedge-Warden wherever she lives
    assert got["x.2"]["template"].startswith("ArgonianRace/naga/female/") and got["x.2"]["weight"] >= 80
    assert looks.template_look(CFG, "ArgonianRace", "jade", "female", 3) == looks.template_look(CFG, "ArgonianRace", "jade", "female", 3)
    assert looks.profile(CFG, "DarkElfRace", "stone-grey")["skin"] == "dunmer"   # a culture's Argonian looks never reach a Dunmer
    assert looks.profile(CFG, "ArgonianRace", None, "sarpa").get("unplaceable")


# --- facegen_check ---
_FACE = {"head_parts": ["a"], "morphs": [0.1], "face_parts": [1], "tints": [2], "head_texture": "t", "texture_lighting": "l"}


def _npc(fk="Argonia.esp:001234", **kw):
    n = {"fk": fk, "defining_plugin": "Argonia.esp", "edid": "X", "traits_template": False, "race_facegen_head": True,
         "chargen_preset": False, "face": dict(_FACE), "baked_face": dict(_FACE), "record_stamp": 10}
    n.update(kw)
    return n


_M = "meshes/actors/character/facegendata/facegeom/Argonia.esp/00001234.nif"
_T = "textures/actors/character/facegendata/facetint/Argonia.esp/00001234.dds"


def _files(**kw):
    f = {_M: {"stamp": 20, "source": "b1"}, _T: {"stamp": 20, "source": "b1"}}
    for k, v in kw.items():
        if v is None:
            f.pop(dict(m=_M, t=_T)[k])
        else:
            f[dict(m=_M, t=_T)[k]] = v
    return f


def _classes(npcs, files):
    return sorted(c for c, _, _ in looks.facegen_check(npcs, files))


def test_facegen_good_passes():
    assert looks.facegen_check([_npc()], _files()) == []


@pytest.mark.parametrize("npc,files,want", [
    (_npc(), {}, ["bake_absent"]),
    (_npc(), _files(m=None), ["mesh_absent"]),
    (_npc(), _files(t=None), ["tint_absent"]),
    (_npc(), _files(t={"stamp": 20, "source": "b2"}), ["split_bake"]),
    (_npc(), _files(m={"stamp": 5, "source": "b1"}), ["stale_bake"]),
    (_npc(baked_face={**_FACE, "tints": [9]}), _files(), ["stale_bake"]),
    (_npc(traits_template=True), _files(), ["inert"]),
    (_npc(race_facegen_head=False), _files(), ["inert"]),
    (_npc(chargen_preset=True), _files(), ["inert"]),
    (_npc(traits_template=True), {}, []),
])
def test_facegen_each_class(npc, files, want):
    assert _classes([npc], files) == want


def test_facegen_orphan_and_defining_plugin_folder():
    f = _files()
    f["meshes/actors/character/facegendata/facegeom/Argonia.esp/00009999.nif"] = {"stamp": 20, "source": "b1"}
    assert [(c, p[-12:]) for c, p, _ in looks.facegen_check([_npc()], f)] == [("orphan", "00009999.nif")]
    # winner folder is not the defining plugin: the pair is absent and the winner-folder file an orphan
    w = {k.replace("Argonia.esp", "Update.esp"): v for k, v in _files().items()}
    assert _classes([_npc()], w) == ["bake_absent", "orphan", "orphan"]


DRAFTED = ["helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68"]


@pytest.mark.parametrize("pid", DRAFTED)
def test_every_person_has_an_own_look_inside_the_race(pid):
    cfg, parts = looks.load(), looks.load_parts()
    rows = {r["id"]: r for r in looks.persons_of(pid)}
    lk = looks.place_looks(cfg, parts, list(rows.values()))
    assert looks.look_findings(parts, rows, lk) == []
    assert lk == looks.place_looks(cfg, parts, list(rows.values()))   # deterministic


def test_an_authored_look_wins_and_a_shared_look_is_found():
    cfg, parts = looks.load(), looks.load_parts()
    row = {"id": "x.a", "race": "ArgonianRace", "sex": "female", "culture_id": "jade",
           "look": {"heads": "horned", "markings": "none", "palette": "ink", "weight": 90}}
    a = looks.person_look(cfg, parts, row)
    assert a["choices"] == {"heads": "horned", "markings": "none", "palette": "ink"} and a["weight"] == 90.0
    assert len(a["tints"]) == 1 and a["skin_rgb"] == [15, 4, 64]   # the race's own preset nearest ink
    rows = {"x.a": row, "x.b": dict(row, id="x.b")}
    assert [c for c, _, _ in looks.look_findings(parts, rows, {"x.a": a, "x.b": a})] == ["near_face", "same_look"]
    # the same crest, skin and markings with only the face's shape changed still reads alike at walking distance
    shaped = dict(a, morphs=[m * 0.5 for m in a["morphs"]], weight=a["weight"] - 20)
    assert [c for c, _, _ in looks.look_findings(parts, rows, {"x.a": a, "x.b": shaped})] == ["near_face"]
    smith, scribe = dict(row, id="x.s", look={}, trade="smith"), dict(row, id="x.s", look={}, trade="scribe")
    assert looks.person_look(cfg, parts, smith)["weight"] > looks.person_look(cfg, parts, scribe)["weight"]
    free = {"x.a": dict(row, look={}), "x.b": dict(row, id="x.b", look={})}
    drawn = looks.place_looks(cfg, parts, list(free.values()))
    assert looks.face_distance(drawn["x.a"], drawn["x.b"]) >= looks.NEAR_FACE
    bad = dict(a, morphs=[5.0] + a["morphs"][1:])
    assert [c for c, _, _ in looks.look_findings(parts, {"x.a": row}, {"x.a": bad})] == ["outside_race"]
