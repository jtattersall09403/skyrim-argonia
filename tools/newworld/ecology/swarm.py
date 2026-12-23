"""Torchbugs in swarms: every torchbug spot of the wilds grown to a swarm, as the ecology patch row
{"op": "swarm", "per": 4, "hist": 5, "ring": [3, 14], "cap": 12} lays it over the creatures' fixed base.

A spot is the ecology stage's group of torchbug spawners over still water or round a wild Hist (rows `why` still or
hist, within SPOT_M of the spot's first). Skyrim.esm, measured 2026-12-07: its torchbug spawners hold three bugs each
(507 spawners; a median 3 within 14 m of one, its top ten spots 8.9 within 14 m and 12.1 within 21 m, at most 12 and
15). The owner wants large-ish groups (2026-12-07), so each spot grows to `per` spawners (a Hist's to `hist`): up to 12
bugs within the 14 m leash of the night spawner, 15 at a Hist, Skyrim's largest. The spots stay where and as many as
they are (spots per km2 unchanged). Each added spawner (`why` swarm) stands on a ring `ring` metres from the spot's
first, at angles spread round it, over still water or dry ground that holds no road, no place pad and nothing a place
built within place.CLEAR_M, never on a place's carried ground; its height the world's ground (over water, the
surface) as the stage sets an insect. A cell takes at most `cap` torchbug spawners of still-water spots; a wild
Hist's swarm is its own whatever its cell holds (in Murkwood a cell holds up to five Hists: under the cap 126 of them
stayed at six bugs). A spot that cannot grow keeps what it has and the check names it.
"""
from __future__ import annotations

import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.newworld.ecology import place as P
from tools.newworld.world import relief_read as RR

U = 70.0
TRIES = 160        # spots tried round a spot's first before it keeps what it has
LEASH_M = 14.0     # critterSpawnInsects_ManyNocturnalOnly's leash: its bugs fly within this of it
BUGS = {"critterSpawnInsects_ManyNocturnalOnly": 3, "critterSpawnInsects_SingleNocturnalOnly": 1,
        "critterSpawnDragonfliesFireflies24x7": 3, "critterSpawnFirefly24x7": 3, "critterSpawnInsects_Many": 3,
        "critterSpawnInsects_Single": 1, "critterSpawnInsects_Few": 2}   # most critters each spawner keeps (its script)


def spots(rows: list[dict]) -> list[list[dict]]:
    """The torchbug spots among critter rows: rows `why` still or hist grouped round their first within SPOT_M."""
    out: list[list[dict]] = []
    by_cell: dict = defaultdict(list)
    for o in rows:
        if o.get("why") in ("still", "hist") and o["base"].split(":")[-1] in P.TORCHBUG_BASES:
            by_cell[tuple(o["cell"])].append(o)
    for cell in sorted(by_cell):
        for o in by_cell[cell]:
            near = next((s for s in out[-8:] if s[0]["why"] == o["why"] and tuple(s[0]["cell"]) == cell
                         and math.hypot(s[0]["x"] - o["x"], s[0]["y"] - o["y"]) <= (P.SPOT_M + 0.5) * U), None)
            if near is not None:
                near.append(o)
            else:
                out.append([o])
    return out


class Ground:
    """Where an added spawner may stand: the landcover's flags, water kind and slope; the world's ground height."""

    def __init__(self, plugin: Path, ground=None):
        man = json.loads((plugin / "land/manifest.json").read_text())
        self.g = man["grid"]
        legend = json.loads((P.LC / "legend.json").read_text())
        self.kinds = legend["kinds"]
        self.arr = {k: np.load(RR.lc(P.LC, k), mmap_mode="r") for k in ("flags", "kind", "slope")}
        self.height = ground
        self.clear_pts, self.carried, _ = P.place_clear(plugin, laid=True)

    def at(self, x: float, y: float) -> str | None:
        """'water' over inland still water, 'land' on dry open ground, None where nothing may stand."""
        g = self.g
        r, c = int((g["origin_y"] - y) / P.SAMPLE), int((x - g["origin_x"]) / P.SAMPLE)
        if not (0 <= r < self.arr["flags"].shape[0] and 0 <= c < self.arr["flags"].shape[1]):
            return None
        cell = (math.floor(x / 4096), math.floor(y / 4096))
        if cell in self.carried or any(math.hypot(x - a, y - b) < P.CLEAR_M * U for a, b in self.clear_pts.get(cell, [])):
            return None
        fl = int(self.arr["flags"][r, c])
        k = int(self.arr["kind"][r, c])
        kind = self.kinds[k] if k < len(self.kinds) else ""
        if fl & 1:
            return "water" if kind in P.STILL else None
        if fl & (2 | 4 | 8) or float(self.arr["slope"][r, c]) >= P.MAX_SLOPE:
            return None
        return "land"


def grow(shards: dict, r: dict, taken: set, plugin: Path, ground=None, log=print) -> Counter:
    """Add spawners to every spot in the critter shards (relative path -> lines), in place."""
    per, hist, cap = int(r.get("per", 4)), int(r.get("hist", 5)), int(r.get("cap", 12))
    near, far = (float(v) for v in r.get("ring", (P.SPOT_M, LEASH_M)))
    gr = Ground(plugin, ground)
    given = {int(f, 16) for f in taken}
    n = Counter()
    rels = sorted(k for k in shards if k.startswith("critters/"))
    every = [json.loads(ln) for rel in rels for ln in shards[rel] if ln]
    in_cell = Counter(tuple(o["cell"]) for o in every if o.get("why") in ("still", "hist", "swarm"))
    added: dict = defaultdict(list)
    for rel in rels:
        rows = [json.loads(ln) for ln in shards[rel] if ln]
        for s in spots(rows):
            first = s[0]
            want = (hist if first["why"] == "hist" else per) - len(s)
            d = hashlib.sha256(first["id"].encode()).digest()
            k = 0
            for i in range(TRIES):
                if want <= 0:
                    break
                ang = (i + d[0] / 256.0) * 2 * math.pi * 0.381966   # the golden angle: spread round the first, never bunched
                rad = (near + (far - near) * ((i * 0.618034 + d[1] / 255.0) % 1.0)) * U   # every distance in the ring in turn
                x, y = first["x"] + rad * math.cos(ang), first["y"] + rad * math.sin(ang)
                cell = (math.floor(x / 4096), math.floor(y / 4096))
                if first["why"] != "hist" and in_cell[cell] >= cap:   # a wild Hist's swarm is its own, whatever its cell holds
                    continue
                on = gr.at(x, y)
                if on is None:
                    continue
                z = 60.0 if on == "water" else max(float(gr.height(x, y)) if gr.height else first["z"] - 16, 0.0) + 16
                ident = f"{first['id']}/swarm/{k}"
                fid = P.fid_of(ident, given)
                taken.add(f"{fid:06X}")
                added[f"critters/cy{cell[1]:+04d}.jsonl"].append(json.dumps(dict(first, id=ident, fid=f"{fid:06X}", why="swarm", spot=first["id"], spot_why=first["why"], cell=list(cell),
                                             hab="water-fresh" if on == "water" else "marsh",
                                             x=round(x, 1), y=round(y, 1), z=round(z, 1), rz=round(ang % (2 * math.pi), 3)),
                                        sort_keys=True))
                k += 1
                want -= 1
                in_cell[cell] += 1
            n["spots"] += 1
            n["added"] += k
            n["short"] += want > 0
    for rel, lines in added.items():
        shards[rel] = shards.get(rel, []) + lines
    log(f"ecology patch: swarm: {n['added']} torchbug spawners added round {n['spots']} spots "
        f"({n['short']} spots could not grow to their number: no ground or the cell's cap)")
    return n


def faults(eco: Path, r: dict, plugin: Path | None = None) -> list[str]:
    """Every spot holds `per` x 3 bugs within LEASH_M of its first (a Hist's `hist` x 3), and no cell more than `cap`
    torchbug spawners of still-water spots."""
    per, hist, cap = int(r.get("per", 4)), int(r.get("hist", 5)), int(r.get("cap", 12))
    rows = [json.loads(ln) for f in sorted((eco / "critters").glob("cy*.jsonl")) for ln in f.read_text().splitlines() if ln]
    torch = [o for o in rows if o["base"].split(":")[-1] in P.TORCHBUG_BASES]
    pts = np.array([(o["x"], o["y"]) for o in torch]) if torch else np.zeros((0, 2))
    bugs = np.array([BUGS.get(o["base"].split(":")[-1], 3) for o in torch])
    out, short = [], Counter()
    gr = None
    cells = Counter(tuple(o["cell"]) for o in torch if o.get("why") == "still" or (o.get("why") == "swarm" and o.get("spot_why") != "hist"))
    for s in spots(rows):
        f = s[0]
        got = int(bugs[np.hypot(pts[:, 0] - f["x"], pts[:, 1] - f["y"]) <= LEASH_M * U].sum()) if len(pts) else 0
        want = (hist if f["why"] == "hist" else per) * 3
        if got < want:
            # a spot with no ground left in its leash (water of another kind, a road, what a place built) or, over still
            # water, only cells at their cap, keeps what it has: never a fault, counted
            gr = gr or Ground(Path(plugin or eco.parent))
            free = [(x, y) for rad in np.arange(P.SPOT_M, LEASH_M + 0.01, 1.0) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)
                    for x, y in [(f["x"] + rad * U * math.cos(a), f["y"] + rad * U * math.sin(a))] if gr.at(x, y)]
            if not free or (f["why"] != "hist" and all(cells[(math.floor(x / 4096), math.floor(y / 4096))] >= cap for x, y in free)):
                short["kept: " + ("no ground" if not free else "the cap")] += 1
                continue
            short[f["why"]] += 1
            if len(out) < 10:
                out.append(f"{f['id']}: a {f['why']} spot of {got} torchbugs within {LEASH_M:.0f} m, under {want}")
    per_cell = Counter(tuple(o["cell"]) for o in torch if o.get("why") == "still" or (o.get("why") == "swarm" and o.get("spot_why") != "hist"))
    over = [c for c, k in per_cell.items() if k > cap]
    if over:
        out.append(f"{len(over)} cells over {cap} torchbug spawners of spots, e.g. {over[0]}")
    if any(not k.startswith("kept") for k in short):
        out.append(f"spots short of a swarm: {dict(short)}")
    elif short:
        print(f"swarm check: spots kept as they are: {dict(short)}")
    return out
