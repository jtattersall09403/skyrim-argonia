import json
from pathlib import Path

import pytest

from tools.kits import kit as K
from tools.kits import page

BRIEF = {"kit": "t", "culture_id": "c", "culture": "C", "regions": ["r"], "lore": ["x"], "grade_target_rgb": [80, 80, 80],
         "grid": {"module_m": 3.64}, "doors": {}, "models": {"concept": "m/c", "mesh": "m/m"}, "owned_mix": {"floor": "aa/bb"},
         "style": {"stone": "grey stone", "motifs": ["fret"], "never": ["knot"], "concept_framing": "ONE {what}. {stone}."}}
KIT = {"module_m": 3.64, "pieces": {"wall": {"box": [3.64, 0.6, 3.64], "what": "a wall"}, "col": {"height": 3.64, "what": "a column"}},
       "planned": ["window"], "reach": {"wall": ["house"], "window": ["house", "row"]},
       "trial": {"placements": [{"piece": "wall", "x": 0, "y": 0, "z": 0, "rot": 0}, {"piece": "own:floor", "x": 0, "y": 0, "z": 0, "rot": 0}],
                 "cameras": {"1": [[1, 1, 1], [0, 0, 0]]}}}


def folder(tmp_path: Path, brief=BRIEF, kit=KIT) -> Path:
    (tmp_path / "brief.json").write_text(json.dumps(brief))
    (tmp_path / "kit.json").write_text(json.dumps(kit))
    return tmp_path


def test_load_accepts_a_whole_kit(tmp_path):
    k, b, kt = K.load(folder(tmp_path))
    assert b["kit"] == "t" and "wall" in kt["pieces"]


@pytest.mark.parametrize("bad, msg", [
    (lambda b, k: b.pop("style"), "style"),
    (lambda b, k: b["style"].update(concept_framing="no slot"), "{what}"),
    (lambda b, k: k["pieces"]["wall"].pop("box"), "box"),
    (lambda b, k: k["reach"].update(gate=["x"]), "gate"),
    (lambda b, k: k["trial"]["placements"].append({"piece": "own:door", "x": 0, "y": 0, "z": 0, "rot": 0}), "own:door"),
])
def test_load_refuses_what_a_step_would_trip_on(tmp_path, bad, msg):
    b, k = json.loads(json.dumps(BRIEF)), json.loads(json.dumps(KIT))
    bad(b, k)
    with pytest.raises(K.KitError, match=msg.replace("{", r"\{").replace("}", r"\}")):
        K.load(folder(tmp_path, b, k))


def test_plan_asks_concepts_first_then_meshes_and_is_keyed(tmp_path):
    k, b, kt = K.load(folder(tmp_path))
    p1 = K.plan(k, b, kt)
    assert [(r["piece"], r["step"]) for r in p1] == [("wall", "concept"), ("col", "concept")]
    assert p1[0]["input"]["prompt"] == "ONE a wall. grey stone." and p1 == K.plan(k, b, kt)
    K.take(k, "wall", "concept", "rid", "https://x/c.png", 0.08, fetch=lambda u, d: Path(d).write_bytes(b"png"))
    p2 = K.plan(k, b, kt)
    assert ("wall", "mesh") in [(r["piece"], r["step"]) for r in p2] and ("wall", "concept") not in [(r["piece"], r["step"]) for r in p2]
    K.take(k, "wall", "mesh", "rid2", "https://x/m.glb", 0.40, fetch=lambda u, d: Path(d).write_bytes(b"glb"))
    assert [r["piece"] for r in K.plan(k, b, kt)] == ["col"]
    assert K.spent(k) == 0.48


def test_page_is_self_contained_with_every_tab(tmp_path):
    k, b, kt = K.load(folder(tmp_path))
    (k / "concepts").mkdir(); (k / "refs").mkdir()
    from PIL import Image
    Image.new("RGB", (40, 30)).save(k / "concepts" / "a.png"); Image.new("RGB", (40, 30)).save(k / "refs" / "r.jpg")
    (k / "concepts" / "concepts.json").write_text(json.dumps([{"file": "a.png", "prompt_summary": "a square"}]))
    (k / "refs" / "refs.json").write_text(json.dumps([{"file": "r.jpg", "group": "g", "title": "T", "artist": "A", "source_page_url": "https://s"}]))
    T = {"page_title": "P", "kit_tab": "House", "kit_title": "H", "trial_heading": "Trial", "gap_heading": "Gap", "gap": [["a", "b", "c"]],
         "kit_heading": "Kit", "style_heading": "Style", "pieces_heading": "Pieces", "piece_names": {}, "faults": {"wall": "thick"},
         "cost_heading": "Cost", "rec_heading": "Rec", "concept_title": "Concepts", "ref_groups": {"g": "Group"}}
    (k / "page_text.json").write_text(json.dumps(T))
    old = tmp_path / "old"; old.mkdir(); Image.new("RGB", (10, 10)).save(old / "x.jpg")
    (old / "index.html").write_text('<html><body><h1>Ruin</h1><img src="x.jpg"></body></html>')
    out = page.build(k, b, kt, [("Ruin", str(old / "index.html"))])
    doc = out.read_text()
    assert all(t in doc for t in (">Ruin<", ">House<", ">Concept art<", "https://s"))
    assert "img/t0_x.jpg" in doc and (out.parent / "img" / "t0_x.jpg").exists()
    srcs = __import__("re").findall(r'src="([^"]+)"', doc)
    assert srcs and all(not s.startswith(("http", "/")) for s in srcs)


def test_end_trim_scale_stretches_ragged_ends_past_the_grid():
    xs = [-1.9] * 3 + [i / 100 - 1.7 for i in range(341)] + [1.9] * 3
    s = K.end_trim_scale(xs, 3.64)
    assert s > 1.0 and min(-xs[3], xs[-4]) * s >= 1.82 - 1e-9
    assert K.end_trim_scale([-1.82, 0.0, 1.82] * 50, 3.64) == 1.0


def test_end_trim_scale_is_capped_for_tapering_ends():
    xs = [i / 100 - 0.5 for i in range(101)]
    assert K.end_trim_scale(xs, 3.64) == 1.15
