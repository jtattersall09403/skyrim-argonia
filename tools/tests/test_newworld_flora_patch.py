"""The world's plants as a fixed base with local patches (tools/newworld/place/patch.py)."""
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


def test_a_patch_replaces_only_its_cells_natural_things(tmp_path, monkeypatch):
    b, out, pf = base(tmp_path), tmp_path / "patched", tmp_path / "p.jsonl"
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
