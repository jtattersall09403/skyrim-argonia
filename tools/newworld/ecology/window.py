"""What the creature stage read, cell by cell, so a run lays again only the cells where that changed.

A run records beside its output (`out/newworld/ecology-cells.json`) each cell's digests: `ground` (the heights, slope, micro
relief and habitat over the hills, relief_read.NAMES), `plants` (each plant's place, class, base and that base's record)
and `landings` (the travel landings and named cells wildlife keeps clear of); with them the digest of the code that lays
(`laying_code`), the rows it laid, and the whole reads those cells were taken from. The next run compares: patch.window_of
turns the differences into the cells it lays again. A read with no cells (a roster, a rate, a rule's code) lays every cell.

    python3 -m tools.newworld.ecology.window record [--ground <a world folder>] [--stamp <the stage's record>]

writes the record for a run made before this file was; it refuses unless each read it is given is, by digest, the one the
stage's own record says that run read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.newworld.world import relief_read as RR

REPO = Path(__file__).resolve().parents[3]
NAME = "ecology-cells.json"
KINDS = ("ground", "plants", "landings")
GROUND = "out:newworld/relief/read/done.json"
FLORA = "out:newworld/plugin/refs/flora/"
LANDINGS = "out:newworld/plugin/map/teleports.json"
ROWS = "src:newworld/sources/ecology_patches.jsonl"
# loose dressing of a place: what a wild animal's laying never turns on (a pot moved in a street moves no animal)
LOOSE = frozenset({"plant", "groundcover", "clutter", "light", "sound"})


def laying_code() -> str:
    """The digest of what lays: patch.patch and every definition it reaches, never the checks, the counters or this file."""
    from tools.newworld import codekey
    return codekey.defs_code("tools.newworld.ecology.patch", ("patch", "world_ground", "behave"))


def _h(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:12]


def ground_cells(out: Path) -> dict[str, str]:
    """Each cell's digest of the height arrays, its edge samples shared with its neighbours."""
    g = json.loads((out / "plugin/land/manifest.json").read_text())["grid"]
    arr = [np.load(RR.path(out, n), mmap_mode="r") for n in RR.NAMES]
    got = {}
    for r in range((g["height"] - 1) // 32):
        rows = [np.asarray(a[r * 32:r * 32 + 33]) for a in arr]
        for c in range((g["width"] - 1) // 32):
            h = hashlib.sha256()
            for a in rows:
                h.update(a[:, c * 32:c * 32 + 33].tobytes())
            got[f"{g['cx0'] + c},{g['cy_top'] - r}"] = h.hexdigest()[:12]
    return got


def plant_cells(out: Path) -> dict[str, str]:
    d = out / "plugin/refs/flora"
    doc = json.loads((d / "bases.json").read_text()) if (d / "bases.json").exists() else {}
    bases = doc.get("bases", doc) if isinstance(doc, dict) else {b.get("key", b.get("base")): b for b in doc}
    if isinstance(bases, list):
        bases = {b.get("key", b.get("base")): b for b in bases}
    of: dict = {}
    per = defaultdict(list)
    for f in sorted(d.glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                k = o.get("key") or o.get("base")
                if k not in of:
                    of[k] = _h(json.dumps(bases.get(k, bases.get(o.get("base"))), sort_keys=True).encode())
                per[f"{o['cell'][0]},{o['cell'][1]}"].append(json.dumps([o["x"], o["y"], o.get("cls"), o.get("base"), k, of[k]]))
    return {c: _h("\n".join(sorted(v)).encode()) for c, v in per.items()}


def landing_cells(out: Path) -> dict[str, str]:
    from tools.newworld.ecology import place as P
    per = defaultdict(list)
    for name, (x, y) in P.landings(out / "plugin").items():
        per[f"{math.floor(x / 4096)},{math.floor(y / 4096)}"].append(f"{name} {x} {y}")
    tp = out / "plugin/map/teleports.json"
    if tp.exists():
        doc = json.loads(tp.read_text())
        mine = {t["coc"] for t in doc.get("teleports", []) if t["kind"] == "creature"}
        for c in doc.get("cells", []):
            if c["coc"] not in mine:
                per[f"{c['cell'][0]},{c['cell'][1]}"].append("held " + c["coc"])
    return {c: _h("\n".join(sorted(v)).encode()) for c, v in per.items()}


def take(out: Path, rows: list[dict], ground: Path | None = None) -> dict:
    """The record of a run over the world folder `out` (the heights from `ground`, where another holds them)."""
    return {"code": laying_code(), "rows": rows, "ground": ground_cells(Path(ground or out)), "plants": plant_cells(out),
            "landings": landing_cells(out)}


def moved(was: dict, now: dict, changed: list[str], log=print) -> set | None:
    """The cells whose own reads differ between two records; None where a changed read is not one of cells."""
    if was.get("code") != now.get("code"):
        log("ecology patch: the code that lays changed: every cell")
        return None
    for c in changed:
        if c.startswith((GROUND, FLORA, LANDINGS, ROWS, "src:newworld/places/*/", "out:places/shards/*/",
                         "src:tools/", "code:")) or c in ("checks", "head"):
            continue
        log(f"ecology patch: {c} changed, which every cell reads: every cell")
        return None
    cells = set()
    a, b = [json.loads(json.dumps(r["rows"])) for r in (was, now)]
    for r in [r for r in a if r not in b] + [r for r in b if r not in a]:
        if r["op"] == "replace":           # its cells are the hills' own list: a cell on or off it has other ground
            other = [q for q in (b if r in a else a) if q["op"] == "replace" and q["why"] == r["why"]]
            if other:
                cells |= {tuple(c) for c in r["cells"]} ^ {tuple(c) for c in other[0]["cells"]}
                continue
        if r["op"] != "remove" or not r.get("cells"):
            log(f"ecology patch: a {r['op']} row changed: every cell")
            return None
        cells |= {tuple(c) for c in r["cells"]}
    for k in KINDS:
        x, y = was[k], now[k]
        d = {c for c in x.keys() | y.keys() if x.get(c) != y.get(c)}
        if d:
            log(f"ecology patch: {k} changed in {len(d)} cells")
        cells |= {tuple(int(v) for v in c.split(",")) for c in d}
    return cells


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("record",))
    ap.add_argument("--out", type=Path, default=REPO / "out/newworld")
    ap.add_argument("--ground", type=Path, help="the world folder that holds the heights the run read, where they changed since")
    ap.add_argument("--stamp", type=Path)
    a = ap.parse_args(argv)
    from tools.newworld import codekey, rebuild as RB
    from tools.newworld.ecology import patch as EP
    st = json.loads((a.stamp or a.out / "rebuild/ecology-patch.json").read_text())
    tree = RB.Tree(out=a.out.parent)
    ground = a.ground or a.out
    done = json.loads((ground / "relief/read/done.json").read_text())
    faults = []
    want = st["inputs"][RB.RELIEF_CONTENT]
    if json.loads(want).get("content") != done.get("content"):
        faults.append("the heights are not those the run read")
    for spec in (*RB.FLORA_SPOTS, RB.TELEPORTS_CLEAR, f"src:{RB.ECOLOGY_PATCHES}"):
        if tree.digest(spec) != st["inputs"].get(spec):
            faults.append(f"{spec} is not what the run read")
    # the code that lays, as the commit the run was made from has it
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        ar = subprocess.run(["git", "-C", str(REPO), "archive", st["head"], "tools"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "x", "-C", tmp], input=ar, check=True)
        if codekey.defs_code("tools.newworld.ecology.patch", ("patch", "world_ground", "behave"), Path(tmp)) != laying_code():
            faults.append(f"the code that lays changed since {st['head'][:10]}")
    if faults:
        print("ecology window record: refused: " + "; ".join(faults))
        return 1
    cells = json.loads((ground / "relief/manifest.json").read_text()).get("cells", [])
    over = {r["why"] for r in map(json.loads, filter(str.strip, EP.PATCHES.read_text().splitlines())) if r.get("cells") == "relief"}
    rows = [dict(r, cells=[list(c) for c in cells]) if r["op"] == "replace" and r["why"] in over else r for r in EP.rows()]
    (a.out / NAME).write_text(json.dumps(take(a.out, rows, ground)))
    print(f"ecology window record: written from the reads of the run of {st['at']} ({st['head'][:10]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
