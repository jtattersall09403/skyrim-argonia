"""Whether the far trees stand where their full models stand: the laid LOD's trees measured against the world's refs.

    python -m tools.newworld.world.farheight blocks <files.txt> [--plugin out/newworld/plugin] [--world ArgoniaBlackMarsh]
        the LOD4 block files (tree .btt and object .bto) worth fetching, one a line as the listing spells them: the
        BLOCKS blocks with the most refs whose far form would hover were the billboard's shift left unscaled
    python -m tools.newworld.world.farheight check <folder of those files> --logs <lod logs> [--plugin ...]
        each such tree's far bottom against its full model's; exit 1 when a tenth or more stand over TOL off, or none
        was found

A tree whose mesh reaches below its origin has its billboard drawn from that depth (its shift). Standard tree LOD
(.btt) stores a height per ref, and DynDOLOD writes ref z + the shift with no scale (measured 2026-12-23 on the LOD of
2026-12-19: 138,799 refs, the offset constant from scale 2.6 to 11.4), so a tree placed large hangs over the ground by
depth x (scale - 1): 01MANGROVE2, 126 units deep at scale 8, by 887 units (12.7 m). Ultra tree LOD (lod-settings.json
dyndolod.tick) draws the billboard as a model in the object LOD (.bto), where LODGen turns, scales and moves the whole
quad with its ref, shift and all (LODGen's source, LODApp.cs ParseNif); this check proves it on each run.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HOVER = 140.0  # units (2 m): a base whose unscaled shift would hang its median tree at least this far over the ground
TOL = 70.0     # units (1 m): a far bottom further than this from the full model's is out of place
CROP = 0.03    # of the billboard's height: TexGen trims the thinnest root tips (01MANGROVE4 2 %, buried 7 m deep where placed)
SHARE = 0.1    # of the trees measured
BLOCKS = 6
CELL = 4096.0


def depth(model: str) -> float | None:
    """The lowest point of the model's drawn shapes under its origin (negative), None when it cannot be read."""
    from tools.newworld.place import audit
    sf = audit.surface(model)
    return None if sf is None else float(sf[0][:, 2].min())


def deep_trees(plugin: Path, depth_of=depth) -> list[dict]:
    """Every placed ref of a planned billboard tree whose far form would hover by HOVER with an unscaled shift, with
    its base's depth ("low")."""
    rows = {r["source"]: r for r in json.loads((plugin / "map" / "lodplan.json").read_text())["bases"] if r["mech"] == "tree"}
    d = plugin / "patch" / "flora"
    d = d if any(d.glob("cy*.jsonl")) else plugin / "refs" / "flora"
    by = collections.defaultdict(list)
    for f in sorted(d.glob("cy*.jsonl")):
        for ln in open(f):
            r = json.loads(ln)
            if r["base"] in rows:
                by[r["base"]].append(r)
    for b, row in rows.items():   # the small world's mangroves (lodplan.py more_probes)
        by[b] += [{"base": b, "fid": f"{p['fid']:06X}", "x": p["pos"][0], "y": p["pos"][1], "z": p["pos"][2], "rot": [0, 0, 0], "scale": p["scale"]}
                  for p in (row.get("probe") or {}).get("refs", ())]
    out = []
    for b, refs in by.items():
        if not refs:
            continue
        s = float(np.median([r["scale"] for r in refs]))
        if s <= 1.0:
            continue
        low = depth_of(rows[b]["model"])
        if low is not None and -low * (s - 1) >= HOVER:
            out += [{**r, "low": low, "edid": rows[b]["edid"]} for r in refs]
    return out


def block(r: dict) -> tuple[int, int]:
    return tuple(int(v // CELL) // 4 * 4 for v in (r["x"], r["y"]))


def pick(listing: list[str], trees: list[dict], world: str) -> list[str]:
    n = collections.Counter(block(r) for r in trees)
    want = {b for b, _ in n.most_common(BLOCKS)}
    out = []
    for p in listing:
        m = re.search(rf"\\{re.escape(world)}\.4\.(-?\d+)\.(-?\d+)\.(btt|bto)$", p.strip(), re.I)
        if m and (int(m[1]), int(m[2])) in want:
            out.append(p.strip().replace("\\", "/"))
    return out


def btt(raw: bytes) -> dict[int, float]:
    """{form id without its load order: the stored height} of a tree LOD file."""
    out, o = {}, 4
    for _ in range(struct.unpack_from("<i", raw)[0]):
        _, n = struct.unpack_from("<ii", raw, o)
        o += 8
        for _ in range(n):
            z, fid = struct.unpack_from("<8xf8xI", raw, o)
            out[fid & 0xFFFFFF] = z
            o += 32
    return out


def bto(raw: bytes) -> np.ndarray:
    """Every vertex of an object LOD file but its grass, in the world's space."""
    from tools.places.assets import nifglb
    out = [np.zeros((0, 3))]
    for s in nifglb.dump(raw)["shapes"]:
        if s["name"].lower().startswith("grass") or not s["verts"]:
            continue
        m = np.asarray(s["m"], float).reshape(3, 4)
        out.append(np.asarray(s["P"], float) @ m[:, :3].T + m[:, 3])
    return np.concatenate(out)


def corners(V: np.ndarray, r: dict, width: float) -> tuple[np.ndarray, np.ndarray]:
    """(which vertices are corners of the ref's billboard, every vertex in the ref's own frame): the billboard is a model
    that turns, leans, scales and moves with its ref, so in the ref's frame its corners lie half its width from the middle,
    in opposite pairs at one height."""
    from tools.navmesh import pose
    Q = (V - (r["x"], r["y"], r["z"])) @ pose.rotation(*(r.get("rot") or (0.0, 0.0, 0.0))) / r["scale"]
    half, tol = width / 2, max(4.0 / r["scale"], 0.006 * width)
    near = np.flatnonzero(np.abs(np.hypot(Q[:, 0], Q[:, 1]) - half) <= tol)
    hit = [i for i in near if (np.abs(Q[near] - (-Q[i, 0], -Q[i, 1], Q[i, 2])).max(1) <= 2 * tol).any()]
    return np.array(hit, int), Q


def quad_bottom(V: np.ndarray, r: dict, width: float) -> float | None:
    """The height of the billboard's lowest corner in the ref's own frame, None when it is not among the vertices."""
    hit, Q = corners(V, r, width)
    return float(Q[hit, 2].min()) if len(hit) else None


def widths(logs: Path, side: int = 2) -> dict[str, float]:
    """base -> its billboard's width, or its height (side 3), from the run's list (lodplan.py drawn)."""
    out = {}
    for f in sorted(logs.glob("DynDOLOD_SSE_BillboardsUsed_*.txt")):
        for m in re.finditer(r"^(\S+) \[\w+:\w+\] Billboard found .+?\.dds \w+ ([\d.]+)x([\d.]+)", f.read_text(errors="replace"), re.M):
            out[m[1].lower()] = float(m[side])
    return out


def measure(folder: Path, trees: list[dict], width: dict[str, float], tall: dict[str, float] | None = None) -> list[tuple[str, float]]:
    """(edid, far bottom minus full model's bottom) for each deep tree found in the folder's blocks; 0 within CROP of
    the billboard's height (`tall`)."""
    by = collections.defaultdict(list)
    for r in trees:
        by[block(r)].append(r)
    out = []
    for f in sorted([*folder.glob("*.btt"), *folder.glob("*.bto")]):
        m = re.search(r"\.4\.(-?\d+)\.(-?\d+)\.bt[to]$", f.name, re.I)
        refs = by.get((int(m[1]), int(m[2])), []) if m else []
        if not refs:
            continue
        if f.suffix.lower() == ".btt":
            z = btt(f.read_bytes())
            got = [(r, None if (h := z.get(int(r["fid"], 16))) is None else (h - r["z"]) / r["scale"]) for r in refs]
        else:
            V = bto(f.read_bytes())
            got = [(r, quad_bottom(V, r, width[r["edid"].lower()])) for r in refs if r["edid"].lower() in width]
        out += [(r["edid"], 0.0 if abs(z - r["low"]) <= CROP * (tall or {}).get(r["edid"].lower(), 0.0) else (z - r["low"]) * r["scale"])
                for r, z in got if z is not None]
    return out


def check(folder: Path, trees: list[dict], width: dict[str, float], tall: dict[str, float] | None = None) -> int:
    got = measure(folder, trees, width, tall)
    if not trees:
        print("far trees: none is deep-rooted and placed large; nothing to measure")
        return 0
    if not got:
        print("  FAIL far trees: no deep-rooted tree was found in the fetched blocks (their files, or their far form)")
        return 1
    off = [abs(d) > TOL for _, d in got]
    bad = sum(off) / len(got) >= SHARE
    print(f"far trees: {len(got)} deep-rooted trees measured, {sum(off)} stand over {TOL:.0f} units off their full models")
    if bad:
        by = collections.defaultdict(list)
        for e, d in got:
            by[e].append(d)
        for e, v in sorted(by.items(), key=lambda kv: -abs(np.median(kv[1]))):
            print(f"  FAIL {e}: its far form stands {np.median(v):+.0f} units from its full model (median of {len(v)})")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("blocks", "check"))
    ap.add_argument("path", type=Path)
    ap.add_argument("--plugin", type=Path, default=REPO / "out/newworld/plugin")
    ap.add_argument("--world", default="ArgoniaBlackMarsh")
    ap.add_argument("--logs", type=Path)
    a = ap.parse_args(argv)
    trees = deep_trees(a.plugin)
    if a.cmd == "blocks":
        print("\n".join(pick(a.path.read_text().splitlines(), trees, a.world)))
        return 0
    return check(a.path, trees, widths(a.logs), widths(a.logs, 3))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
