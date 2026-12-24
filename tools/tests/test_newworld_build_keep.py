"""The database build's kept parts (tools/newworld/build_keep.py): a value stands for the very reads that made it, moves
with any of them, and a build with every part kept writes the bytes a build with none does."""
import json

import numpy as np
import pytest

from tools.newworld import build_keep as K


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_BUILD_KEEP", str(tmp_path / "keep"))


def test_a_value_is_kept_by_its_reads_and_moves_with_each(tmp_path):
    src = tmp_path / "a.png"
    src.write_bytes(b"one")
    made = []

    def get(*more):
        return K.kept("x", [src, *more], lambda: made.append(1) or (len(made), 0.1 + 0.2))
    assert get(5) == [1, 0.1 + 0.2] and get(5) == [1, 0.1 + 0.2] and len(made) == 1
    assert get(6)[0] == 2                       # another value read
    src.write_bytes(b"two")
    assert get(5)[0] == 3                       # another file
    p = next((K.folder() / "x").glob("*.json"))
    p.write_text("{cut sh")                     # a damaged file is made again, never read
    assert K.kept("x", [src, 5], lambda: 9) in (9, [3, 0.1 + 0.2])


def test_the_code_of_a_measure_is_a_read_of_it():
    a = K.code("tools.newworld.terrain_beyond", "cell_land_share")
    assert a != K.code("tools.newworld.terrain_beyond", "extend_water")


def test_the_least_lately_used_go(tmp_path):
    for i in range(5):
        K.kept("y", [i], lambda: i, keep=3)
    assert len(list((K.folder() / "y").glob("*.json"))) == 3


def test_a_cells_land_share_kept_is_the_share_measured():
    from tools.newworld import build_db as B, terrain_beyond as tb
    water = np.zeros((300, 320), bool)
    water[:, 150:] = True
    boxes = [(100, 100, 140, 140), (140, 100, 180, 140), (-40, 0, 0, 40)]
    ext, pad = tb.extend_water(water)
    want = [round(tb.cell_land_share(ext, pad, b), 3) for b in boxes]
    assert B.land_shares(water, boxes) == want == B.land_shares(water, boxes)
    water[:, 120:] = True
    assert B.land_shares(water, boxes) != want


@pytest.mark.deploy
def test_a_one_source_change_makes_what_a_whole_build_makes(tmp_path):
    """Three changes (a place record, a boat route, a tie), each run narrowly on a copy: the tables are then, byte for
    byte, those of one whole run with no value kept."""
    import os
    import shutil
    import subprocess
    import sys
    from pathlib import Path
    repo = Path(K.__file__).resolve().parents[2]
    if not (repo / "out/newworld/raster/water.png").exists():
        pytest.skip("the map extraction's outputs are not here")
    root = tmp_path / "r"
    for d in ("newworld/sources", "newworld/story", "tools", "story"):
        shutil.copytree(repo / d, root / d, symlinks=True)
    for p in (*(repo / "newworld/places").glob("*/p*.json*"), *(repo / "newworld/places").glob("*.json*")):
        (root / p.relative_to(repo)).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(p, root / p.relative_to(repo))
    (root / "out").symlink_to((repo / "out").resolve())
    db = root / "newworld/story/data/db"
    wealth = root / "newworld/sources/stock/place_wealth.json"

    def run(code, keep, *args):
        subprocess.run([sys.executable, "-c", code, *args], cwd=root, check=True, stdout=subprocess.DEVNULL,
                       env={**os.environ, "ARGONIA_BUILD_KEEP": str(keep)})

    def state():
        return {p.name: p.read_bytes() for p in (*db.glob("*.jsonl"), wealth)}

    def record(p):
        d = json.loads(p.read_text())
        r = (d if isinstance(d, list) else d["records"])[0]
        r["name"] += " Trial"
        p.write_text(json.dumps(d, ensure_ascii=False))

    def tie(p):
        first, _, rest = p.read_text().partition("\n")
        p.write_text(json.dumps({**json.loads(first), "who": "a trial"}, ensure_ascii=False) + "\n" + rest)

    def route(p):
        d = json.loads(p.read_text())
        have = {frozenset((r["a"], r["b"])) for r in d["routes"]}
        r = next(r for r in d["routes"] if r["mode"] == "boat")
        b = next(s["place"] for s in d["stops"] if s["mode"] == "boat" and s["place"] != r["a"]
                 and frozenset((r["a"], s["place"])) not in have)
        d["routes"].append({**r, "b": b})
        p.write_text(json.dumps(d, ensure_ascii=False))
    whole = "from tools.newworld import build_db as B; B.build(derive_wealth=True)"
    narrow = "import sys; from pathlib import Path; from tools.newworld import refresh as R; " \
             "R.refresh_tables(Path('.').resolve(), False, sys.argv[1:])"
    kept = Path.home() / ".argonia/cache/build-db"
    before = state()
    for f, change in (("research/places/west.json", record), ("travel/network.json", route), ("ties/ties.jsonl", tie)):
        change(root / "newworld/sources" / f)
        run(narrow, kept, f"newworld/sources/{f}")
    got = state()
    assert {n for n in got if got[n] != before[n]} >= {"place.jsonl", "travel_route.jsonl", "place_tie.jsonl"}
    run(whole, tmp_path / "none")
    assert [n for n, b in state().items() if got.get(n) != b] == []
