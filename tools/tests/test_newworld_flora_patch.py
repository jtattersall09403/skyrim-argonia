"""The world's plants as a fixed base with local patches (tools/newworld/place/patch.py)."""
import hashlib
import json

from tools.newworld.place import patch
from tools.newworld.place import place as P


def row(cx, cy, n, cls="tree", fid=None):
    i = f"flora/{cx},{cy}/{n}"
    return {"base": "Skyrim.esm:Tree", "x": n, "y": n, "z": 0, "rx": 0, "ry": 0, "rz": 0, "scale": 1, "cell": [cx, cy],
            "cls": cls, "db": 1, "key": "000001:Skyrim.esm", "pos": [n, n, 0], "rot": [0, 0, 0], "model": "m.nif", "id": i,
            "fid": fid or f"{0x100000 + abs(hash(i)) % 1000:06X}"}


def base(tmp_path):
    b = tmp_path / "placed"
    b.mkdir()
    (b / "cy+001.jsonl").write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in
                                              [row(0, 1, 1, fid="100001"), row(0, 1, 2, fid="100002"),
                                               row(0, 1, 3, "road_rock", fid="100003"), row(1, 1, 4, fid="100004")]) + "\n")
    (b / "cy+000.jsonl").write_text(json.dumps(row(0, 0, 5, fid="100005"), separators=(",", ":")) + "\n")
    (b / "bases.json").write_text(json.dumps({"bases": [{"key": "000001:Skyrim.esm"}]}))
    (b / "manifest.json").write_text(json.dumps({"key": "k", "density_by_habitat": {}}))
    return b


def test_no_patch_is_the_base_byte_for_byte(tmp_path):
    b, out, pf = base(tmp_path), tmp_path / "patched", tmp_path / "p.jsonl"
    pf.write_text("")
    patch.apply(b, out, pf, log=lambda *a: None)
    for f in b.iterdir():
        assert (out / f.name).read_bytes() == f.read_bytes()
    assert patch.check(b, out, pf, log=lambda *a: None) == 0


def own_world(monkeypatch):
    """The world the plan reads, made by the test: a ground holding cells 0..1 a side, and each cell keyed by its own
    rows. The real one is built from generated files (out/newworld/landcover) that a clean tree has not got."""
    class Habitat:
        shape = (64, 64)
    monkeypatch.setattr(P, "_W", type("W", (), {"grid": {"cy_top": 1, "cx0": 0}, "habitat": Habitat})())
    monkeypatch.setattr(P, "_init", lambda: None)
    monkeypatch.setattr(patch, "common_key", lambda: "k")
    monkeypatch.setattr(patch, "cell_key", lambda common, cx, cy, here, factor: hashlib.sha256(
        json.dumps([common, cx, cy, here], sort_keys=True).encode()).hexdigest()[:32])


def test_a_patch_replaces_only_its_cells_natural_things(tmp_path, monkeypatch):
    b, out, pf = base(tmp_path), tmp_path / "patched", tmp_path / "p.jsonl"
    own_world(monkeypatch)
    pf.write_text(json.dumps({"cells": [[0, 1]], "why": "a rule", "by": "test"}) + "\n")
    monkeypatch.setattr(patch, "enumerate_habitats", lambda man: iter(()))

    def again(cx, cy, pre, factor):
        assert [r["cls"] for r in pre] == ["road_rock"]          # the road dressing is kept and placed after
        keep = {k: v for k, v in row(0, 1, 2).items() if k in ("base", "pos", "rot", "scale", "cls", "db", "cell", "id")}
        new = dict(keep, id="flora/0,1/9", pos=[9, 9, 0])
        return [dict(keep, base="000001:Skyrim.esm"), dict(new, base="000001:Skyrim.esm")]
    monkeypatch.setattr(patch, "replace", again)
    monkeypatch.setattr(P, "_P", type("Pal", (), {"rec": {"000001:Skyrim.esm": {"plugin": "Skyrim.esm", "edid": "Tree", "model": "m.nif"}}})())
    logs = []
    pl = patch.plan(b, pf, log=logs.append)
    assert pl["cells"][(0, 1)] == {"base": 2, "patched": 2, "kept": 1, "added": 1, "removed": 1}
    assert any("cell 0,1" in x for x in logs)
    patch.apply(b, out, pf, log=lambda *a: None)
    assert (out / "cy+000.jsonl").read_bytes() == (b / "cy+000.jsonl").read_bytes()
    got = {json.loads(ln)["id"]: json.loads(ln)["fid"] for ln in (out / "cy+001.jsonl").read_text().splitlines()}
    assert got["flora/0,1/2"] == "100002"                     # the same thing keeps its form id
    assert "flora/0,1/1" not in got and got["flora/1,1/4"] == "100004" and got["flora/0,1/3"] == "100003"
    assert got["flora/0,1/9"] not in {"100001", "100002", "100003", "100004", "100005"}
    assert patch.check(b, out, pf, log=lambda *a: None) == 0


def test_streams_are_independent_per_cell_and_stratum():
    a = P.stream(1, 2, 3, 4, "rest").random(4).tolist()
    assert a == P.stream(1, 2, 3, 4, "rest").random(4).tolist()
    assert a != P.stream(1, 2, 3, 4, "verge").random(4).tolist()
    assert a != P.stream(1, 3, 3, 4, "rest").random(4).tolist()


def test_road_fences_are_turned_to_lie_along_their_road(tmp_path):
    import math
    b, out, pf = tmp_path / "placed", tmp_path / "patched", tmp_path / "p.jsonl"
    b.mkdir()
    rz_old = (math.pi / 2 - 0.3) % (2 * math.pi)        # the base's rule for a road heading 0.3 rad
    fences = [dict(row(0, 1, n, "road_fence", fid=f"20000{n}"), pos=[n * 280 * math.cos(0.3), n * 280 * math.sin(0.3), 0],
                   rot=[0, 0, rz_old], rz=rz_old) for n in range(4)]
    (b / "cy+001.jsonl").write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in fences + [row(1, 1, 7)]) + "\n")
    (b / "bases.json").write_text(json.dumps({"bases": []}))
    (b / "manifest.json").write_text(json.dumps({"key": "k"}))
    assert patch.fence_alignment(b)[1] == 0.0                 # the base: every piece across the road
    pf.write_text(json.dumps({"op": "road-fence-turn", "cells": [[0, 1]], "why": "w", "by": "t"}) + "\n")
    assert patch.cells(pf) == set()                          # a turn re-places nothing
    patch.apply(b, out, pf, log=lambda *a: None)
    assert patch.fence_alignment(out) == (4, 1.0)
    got = [json.loads(ln) for ln in (out / "cy+001.jsonl").read_text().splitlines()]
    assert all(abs(o["rz"] - P.fence_rz(0.3)) < 1e-4 and o["rot"][2] == o["rz"] for o in got if o["cls"] == "road_fence")
    assert patch.check(b, out, pf, log=lambda *a: None) == 0
    assert patch.check(b, b, pf, log=lambda *a: None) == 1   # the unturned base fails its check
    # the later stages key on the manifest's shard hash: changed rows must change it (ask:i128-24)
    assert json.loads((out / "manifest.json").read_text())["shard_sha256"] != json.loads((b / "manifest.json").read_text()).get("shard_sha256")
    h = hashlib.sha256((out / "cy+001.jsonl").read_bytes()).hexdigest()[:16]
    assert json.loads((out / "manifest.json").read_text())["shard_sha256"] == h


def test_road_verge_adds_plants_only_in_its_cells_from_the_cells_own_bases(tmp_path, monkeypatch):
    b, out, pf = base(tmp_path), tmp_path / "patched", tmp_path / "p.jsonl"
    rows = [json.loads(ln) for ln in (b / "cy+001.jsonl").read_text().splitlines()]
    rows[1] = dict(rows[1], cls="fern", db="fernbase")
    (b / "cy+001.jsonl").write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n")
    pf.write_text(json.dumps({"op": "road-verge", "cells": [[0, 1]], "why": "w", "by": "t"}) + "\n")
    seen = {}

    def dress(W, Pp, R, cells, local, keep):
        seen["local"] = {c: {k: set(v) for k, v in d.items()} for c, d in local.items()}
        return [{"base": "000001:Skyrim.esm", "pos": [500.0, 500.0, 0.0], "rot": [0, 0, 0], "scale": 1, "cls": "road_shrub",
                 "db": "fernbase", "cell": [0, 1], "_r": 1.0},
                {"base": "000001:Skyrim.esm", "pos": [2.0, 2.0, 0.0], "rot": [0, 0, 0], "scale": 1, "cls": "road_shrub",
                 "db": "fernbase", "cell": [0, 1], "_r": 1.0}]       # within 1 m of a thing the cell holds: dropped
    monkeypatch.setattr(P, "_init", lambda: None)
    monkeypatch.setattr(P, "verge_dressing", dress)
    pal = type("Pal", (), {"rec": {"000001:Skyrim.esm": {"plugin": "Skyrim.esm", "edid": "Tree", "model": "m.nif"}},
                           "key_of": {}, "class_of": {}})()
    monkeypatch.setattr(P, "_P", pal)
    monkeypatch.setattr(P, "_W", None)
    monkeypatch.setattr(P, "_R", None)
    patch.apply(b, out, pf, log=lambda *a: None)
    assert "fernbase" in seen["local"][(0, 1)]["fern"]
    got = [json.loads(ln) for ln in (out / "cy+001.jsonl").read_text().splitlines()]
    assert [o["cls"] for o in got if o["cls"] in patch.VERGE_CLS] == ["road_shrub"]
    assert (out / "cy+000.jsonl").read_bytes() == (b / "cy+000.jsonl").read_bytes()
    assert patch.check(b, out, pf, log=lambda *a: None) == 0


def test_verge_plants_are_seated_by_their_mesh_as_their_natural_class(monkeypatch):
    """#128 item 24: verge plants seated by the dressing's sink alone hovered on their trunk's foot ring (58 in the
    world); they are seated by step 7 as the base's natural class, as the read-back judges them."""
    from tools.newworld.place import audit
    asked = {}

    def seat(prof, kind, pos, rot, scale, ground, ok=None):
        asked["kind"] = kind
        return pos[2] - 12.0, (0.0, 0.0, rot[2])
    monkeypatch.setattr(audit, "seat", seat)
    monkeypatch.setattr(audit, "world_ground", lambda W: None)
    monkeypatch.setattr(P, "_PROF", lambda model: {"trunk": None})
    monkeypatch.setattr(audit, "measure_of", lambda kind, prof: "trunk")
    pal = type("Pal", (), {"rec": {"k": {"model": "m.nif"}}, "class_of": {"bush": "understorey"}})()
    monkeypatch.setattr(P, "_P", pal)
    r = {"base": "k", "db": "bush", "pos": [1.0, 2.0, 100.0], "rot": [0.0, 0.0, 1.0], "scale": 1.0, "cls": "road_shrub"}
    got = patch.seat_verge([r])
    assert asked["kind"] == "understorey" and got[0]["pos"][2] == 88.0 and "seated" not in got[0]


def test_the_patch_check_fails_a_hovering_verge_plant(tmp_path, monkeypatch):
    from tools.newworld.place import audit
    (tmp_path / "cy+000.jsonl").write_text(json.dumps({"cls": "road_shrub", "db": "bush", "id": "v", "model": "m.nif",
                                                       "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1}) + "\n")
    monkeypatch.setattr(P, "_init", lambda: None)
    monkeypatch.setattr(P, "_W", None)
    monkeypatch.setattr(P, "_P", type("Pal", (), {"class_of": {"bush": "understorey"}})())
    monkeypatch.setattr(audit, "Profiles", lambda: (lambda m: {}))
    monkeypatch.setattr(audit, "judge", lambda *a: {"measure": "trunk", "trunk": 0.9, "low": 0.0})
    assert patch.verge_seat_faults(tmp_path) == ["cy+000.jsonl: verge plant v trunk_hovers"]
