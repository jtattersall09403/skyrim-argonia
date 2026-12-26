"""The hills laid again only where something that shapes a hill changed (owner, 2026-12-26: "Don't need to rerun whole
hills stage if only a few places have been changed; don't need to rerun it even on those places if the changes aren't
hill-affecting").

`newworld/sources/relief/kept.json` names the hills as made (their heights' digest, kept in the bucket) and what they were
shaped round. Every build starts from those heights and lays again, over them, only the reach of what changed since:

- an unbuilt place: its world_x, world_y, footprint_radius_m, siting, on_water (SHAPES);
- a road: its class, its two ends and its line.

Nothing else of a place is an input: not its name, record, people, or that it is now built. A built place stands on the
hills as they are: no vertex of its own ground (its land.jsonl cells and its core) moves, whatever changes beside it.
Every vertex outside the reach is the kept one to the byte. A change of the regions' forms (landforms.json,
forms.jsonl) reaches the whole province and is refused here: it is the owner's order.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

from tools.newworld.world import relief_layer as RL

BUCKET = "s3://argonia-private-050977237313/nw/relief"
SHAPES = ("world_x", "world_y", "footprint_radius_m", "siting", "on_water")
EDGE_M = 15.0       # past the widest join: the smoothing's own reach
EASE_M = 40.0       # a change is eased to nothing over this towards ground a built place stands on
ROAD_TABLES = ("road", "road_vertex", "road_node", "road_class")


def kept(w) -> dict | None:
    """The kept hills when they lie on this world's land; None for a trial's own land (its layer is made whole)."""
    p = RL.SRC / "kept.json"
    k = json.loads(p.read_text()) if p.exists() else None
    return k if k and k["land_key"] == w.land_key else None


def forms_digest() -> str:
    return hashlib.sha256(b"".join((RL.SRC / n).read_bytes() for n in ("landforms.json", "forms.jsonl"))).hexdigest()[:16]


def place_units() -> dict[str, list]:
    return {p["id"]: [p.get(c) for c in SHAPES] for p in RL.jsonl(RL.DB / "place.jsonl")}


def road_units() -> dict[str, str]:
    line: dict[str, list] = {}
    for v in RL.jsonl(RL.DB / "road_vertex.jsonl"):
        line.setdefault(v["road_id"], []).append([v["seq"], v["world_x"], v["world_y"]])
    return {r["id"]: hashlib.sha256(json.dumps([r["road_class_id"], r["from_node_id"], r["to_node_id"],
                                                sorted(line.get(r["id"], []))]).encode()).hexdigest()[:12]
            for r in RL.jsonl(RL.DB / "road.jsonl")}


def record(content: str, land_key: str, commit: str) -> dict:
    """What kept.json says of a layer just made from this tree's sources."""
    return {"about": "The hills as made and what they were shaped round (tools/newworld/world/relief_local.py). Every build "
                     "starts from these heights and lays again only the reach of a place or road changed since.",
            "content": content, "land_key": land_key, "made_at_commit": commit, "forms": forms_digest(),
            "built": {k: sorted(map(list, v)) for k, v in sorted(RL.built_places().items())},
            "places": place_units(), "roads": road_units()}


def changed(k: dict) -> tuple[list[str], list[str]]:
    """(unbuilt places, roads) whose hill-shaping inputs are not the kept ones; a built place's never count."""
    if k["forms"] != forms_digest():
        raise RuntimeError("relief: landforms.json or forms.jsonl changed: the regions' forms reach the whole province, "
                           "which is the owner's order (build --again-because-the-owner-asked, then keep)")
    held = RL.built_places()
    now, was = place_units(), k["places"]
    ps = sorted(i for i in now.keys() | was.keys() if i not in held and now.get(i) != was.get(i))
    rn = road_units()
    return ps, sorted(i for i in rn.keys() | k["roads"].keys() if rn.get(i) != k["roads"].get(i))


def key(w, k: dict) -> str:
    """The kept heights, and what is laid again over them with the built ground it stays off."""
    ps, rs = changed(k)
    if not ps and not rs:
        return f"kept-{k['content']}"
    now, rn = place_units(), road_units()
    held = {i: [now.get(i, [])[:3], sorted(map(list, c))] for i, c in sorted(RL.built_places().items())}
    return f"kept-{k['content']}+" + hashlib.sha256(json.dumps([{i: now.get(i) for i in ps}, {i: rn.get(i) for i in rs}, held])
                                                    .encode()).hexdigest()[:16]


def _fetch(content: str, to: Path) -> None:
    subprocess.run(["aws", "s3", "cp", "--recursive", "--only-show-errors", f"{BUCKET}/{content}/", str(to)], check=True)


def base(k: dict, dest: Path) -> Path:
    """The kept hills on this disk, fetched once, judged by their heights' own digest each time."""
    d = dest / "kept" / k["content"]
    if not (d / "delta.npy").exists():
        d.mkdir(parents=True, exist_ok=True)
        _fetch(k["content"], d)
    if RL.content(d / "delta.npy") != k["content"]:
        raise RuntimeError(f"relief: {d} is not the kept hills {k['content']}: nothing written; remove it and run again")
    return d


def _disc(mask, w, x, y, r_m) -> None:
    r, c = w.rc(x, y)
    n = r_m / RL.M
    r0, r1, c0, c1 = w.window(int(r - n) - 1, int(r + n) + 2, int(c - n) - 1, int(c + n) + 2)
    if r0 < r1 and c0 < c1:
        Y, X = np.ogrid[r0:r1, c0:c1]
        mask[r0:r1, c0:c1] |= (Y - r) ** 2 + (X - c) ** 2 <= n * n


def _held(w) -> np.ndarray:
    """The ground built places stand on: their own cells whole and their core."""
    m = np.zeros((w.H, w.W), bool)
    now = place_units()
    for i, cells in RL.built_places().items():
        for cx, cy in cells:
            r, c = (w.cy_top - cy) * RL.CELL, (cx - w.cx0) * RL.CELL
            m[max(r, 0):max(r + RL.CELL + 1, 0), max(c, 0):max(c + RL.CELL + 1, 0)] = True
        if i in now:
            _disc(m, w, now[i][0], now[i][1], max(now[i][2] or 40.0, 30.0))
    return m


def reach(w, k: dict, ps, rs, samples: dict, old: dict) -> np.ndarray:
    """Every vertex a changed place or road can move, where it stands and where it stood."""
    m = np.zeros((w.H, w.W), bool)
    now = place_units()
    for i in ps:
        for u in (now.get(i), k["places"].get(i)):
            if u:
                _disc(m, w, u[0], u[1], max(1.3 * (u[2] or 40.0), 30.0) + RL.BAND_MAX_M + EDGE_M)
    line = np.zeros_like(m)
    for i in rs:
        for a in (samples.get(i), old.get(i)):
            if a is not None:
                line[a[0].astype(int), a[1].astype(int)] = True
    if line.any():
        rr, cc = np.nonzero(line)
        n = int((RL.BAND_MAX_M + EDGE_M + 10.0) / RL.M) + 2
        r0, r1, c0, c1 = w.window(rr.min() - n, rr.max() + n + 1, cc.min() - n, cc.max() + n + 1)
        m[r0:r1, c0:c1] |= ndi.distance_transform_edt(~line[r0:r1, c0:c1]) * RL.M <= RL.BAND_MAX_M + EDGE_M + 5.0
    return m


def lay(w, k: dict, heights: np.ndarray, old_roads: dict, log=print) -> tuple[np.ndarray, dict, dict]:
    """(the kept heights with the changes laid over them, the roads' solved samples, what was laid)."""
    ps, rs = changed(k)
    out = np.array(heights)
    if not ps and not rs:
        return out, old_roads, {"places": [], "roads": [], "vertices": 0}
    roads, samples = RL.road_samples(w)
    cls = {r["id"]: r for r in RL.jsonl(RL.DB / "road_class.jsonl")}
    M_ = reach(w, k, ps, rs, samples, {i: (a[:, 0], a[:, 1]) for i, a in old_roads.items()})
    blocks = [b for b in RL.block_list(w) if M_[b[0]:b[1], b[2]:b[3]].any()]
    # the places as the hills were shaped round them, the changed ones as they are now
    now = place_units()
    unit = {**k["places"], **{i: now[i] for i in ps if i in now}}
    for i in ps:
        if i not in now:
            unit.pop(i)
    ctx = RL.Ctx(w)
    h = RL.HALO * RL.CELL + 1

    def near(u):
        r, c = w.rc(u[0], u[1])
        n = (1.3 * (u[2] or 40.0) + 40.0) / RL.M + h
        return any(b[0] - n <= r <= b[1] + n and b[2] - n <= c <= b[3] + n for b in blocks)
    rows = [dict(zip(SHAPES, u), id=i) for i, u in unit.items() if near(u)]
    ctx.pl = RL.places(w, {i: {tuple(c) for c in v} for i, v in k["built"].items() if i not in ps}, ctx.F_at, rows)
    # the roads: a kept one keeps its solved heights outside the reach; a changed one is solved whole, meeting them
    laid = {i: s for i, s in samples.items()}
    sol, bridged, again = {}, {}, {}
    for i, (rr, cc, s) in laid.items():
        a = old_roads.get(i)
        same = i not in rs and a is not None and len(a) == len(rr)
        sol[i] = a[:, 3].copy() if same else np.zeros(len(rr))
        bridged[i] = a[:, 4] > 0 if same else np.zeros(len(rr), bool)
        inn = M_[rr.astype(int), cc.astype(int)] if same else np.ones(len(rr), bool)
        if inn.any() and (i in rs or _place_reaches(w, k, now, ps, rr, cc)):
            again[i] = (inn if i not in rs else np.ones(len(rr), bool), same)
    if again:
        z = {n: {i: np.full(len(laid[i][0]), v, np.float32) for i in again} for n, v in
             (("G", 0.0), ("B", 0.0), ("D", 0.0), ("P", np.nan))}
        some = {i: laid[i] for i in again}
        under = np.zeros((w.H, w.W), bool)
        for rr, cc, _ in some.values():
            under[rr.astype(int), cc.astype(int)] = True
        for b in RL.block_list(w):
            if under[b[0]:b[1], b[2]:b[3]].any():
                RL.under_roads(w, ctx, b, some, z["G"], z["B"], z["D"], z["P"])
        steady = [a for i, a in old_roads.items() if i not in again and i in samples and len(a)]
        steady = np.vstack(steady) if steady else np.zeros((0, 5))
        for i, (inn, same) in again.items():
            rr, cc, _ = laid[i]
            want, pin, allow, onb, _x = RL.road_wants(w, i, rr, cc, z["G"][i], z["B"][i], z["D"][i], z["P"][i], roads, cls)
            if same:
                want[~inn], pin[~inn], onb[~inn] = sol[i][~inn], True, bridged[i][~inn]
            for end in (0, -1):      # it meets a road that stands at that road's own height
                if not pin[end] and len(steady):
                    d = np.hypot(steady[:, 0] - rr[end], steady[:, 1] - cc[end]) * RL.M
                    if d.min() <= 12.0:
                        want[end], pin[end] = steady[int(d.argmin()), 3], True
            sol[i], bridged[i] = RL.solve1(want, pin, allow), onb
    held = _held(w)
    n = 0
    for b in blocks:
        r0, r1, c0, c1 = b
        got = RL.graded(w, ctx, b, laid, sol, bridged, roads, cls)
        got = np.zeros((r1 - r0, c1 - c0), np.int16) if got is None else got
        was = np.asarray(heights[r0:r1, c0:c1])
        g = int(EASE_M / RL.M) + 2
        a0, a1, b0, b1 = w.window(r0 - g, r1 + g, c0 - g, c1 + g)
        away = ndi.distance_transform_edt(~held[a0:a1, b0:b1])[r0 - a0:r1 - a0, c0 - b0:c1 - b0] * RL.M \
            if held[a0:a1, b0:b1].any() else np.full(was.shape, EASE_M)
        new = was + np.rint((got.astype(float) - was) * RL.sstep(away / EASE_M)).astype(np.int16)
        new = np.where(M_[r0:r1, c0:c1], new, was).astype(np.int16)
        n += int((new != was).sum())
        out[r0:r1, c0:c1] = new
    log(f"relief: laid again round {len(ps)} places and {len(rs)} roads, {len(blocks)} of {len(list(RL.block_list(w)))} blocks: "
        f"{int((out != heights).sum())} vertices moved")
    return out, {i: np.c_[laid[i][0], laid[i][1], laid[i][2], sol[i], bridged[i]] for i in laid}, \
        {"places": ps, "roads": rs, "vertices": int((out != heights).sum())}


def _place_reaches(w, k, now, ps, rr, cc) -> bool:
    for i in ps:
        for u in (now.get(i), k["places"].get(i)):
            if u:
                r, c = w.rc(u[0], u[1])
                if (np.hypot(rr - r, cc - c) * RL.M <= max(1.3 * (u[2] or 40.0), 30.0) + RL.BAND_MAX_M).any():
                    return True
    return False


def build(w, k: dict, dest: Path, log=print) -> dict:
    changed(k)          # a change that is the owner's to order is refused before anything is fetched
    b = base(k, dest)
    heights = np.load(b / "delta.npy", mmap_mode="r")
    with np.load(b / "roads.npz") as z:
        old = {i: z[i] for i in z.files}
    new, roads, laid = lay(w, k, heights, old, log)
    tmp = dest / "delta.tmp.npy"
    np.save(tmp, new)
    np.savez_compressed(dest / "roads.npz", **roads)
    os.replace(tmp, dest / "delta.npy")
    man = json.loads((b / "manifest.json").read_text())
    man.update(key=RL.key_of(w), content=RL.content(dest / "delta.npy"), laid_again=laid,
               cells=[list(c) for c in RL._cells_changed(w, np.load(dest / "delta.npy", mmap_mode="r"))])
    (dest / "manifest.json").write_text(json.dumps(man, indent=1))
    log(f"relief: the kept hills, {laid['vertices']} vertices laid again, {len(man['cells'])} cells lifted")
    return man


def check(w, k: dict, dest: Path) -> int:
    """No vertex off the changed inputs' reach moved, none a built place stands on, and the engine's step holds."""
    heights = np.load(base(k, dest) / "delta.npy", mmap_mode="r")
    d = np.load(dest / "delta.npy", mmap_mode="r")
    moved = np.asarray(d) != np.asarray(heights)
    faults = []
    if moved.any():
        ps, rs = changed(k)
        with np.load(dest / "kept" / k["content"] / "roads.npz") as z:
            old = {i: (z[i][:, 0], z[i][:, 1]) for i in z.files}
        off = int((moved & ~reach(w, k, ps, rs, RL.road_samples(w)[1], old)).sum())
        under = int((moved & _held(w)).sum())
        near = ndi.binary_dilation(moved)
        z_ = np.asarray(w.lim, np.int32) + np.asarray(d)
        step = int(((np.abs(np.diff(z_, axis=0)) > 127) & near[1:]).sum() + ((np.abs(np.diff(z_, axis=1)) > 127) & near[:, 1:]).sum())
        faults = [f"{n} {what}" for n, what in ((off, "vertices moved outside the reach of what changed"),
                                                (under, "vertices moved under built places"),
                                                (step, "steps over the engine's")) if n]
    print("relief check:", "PASS" if not faults else "FAIL " + "; ".join(faults), f"({int(moved.sum())} vertices off the kept hills)")
    return 1 if faults else 0


def keep(out: Path, commit: str) -> dict:
    """The layer on disk made the kept hills: its record written (commit it), its files kept in the bucket."""
    dest = out / "relief"
    w = RL.World(out)
    k = record(RL.content(dest / "delta.npy"), w.land_key, commit)
    for n in ("delta.npy", "manifest.json", "roads.npz"):
        subprocess.run(["aws", "s3", "cp", "--only-show-errors", str(dest / n), f"{BUCKET}/{k['content']}/{n}"], check=True)
    (RL.SRC / "kept.json").write_text(json.dumps(k, indent=None, separators=(",", ":")) + "\n")
    return k
