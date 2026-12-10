"""The countryside's calm animals at the province's own density: Skyrim's measured calm animals per cell of the nearest
like class, times a ratio set by the cell's own climate and ecology (docs/design/ecology.md, The countryside's
density). The ecology patch row {"op": "thicken"} lays it over the fixed base: each cell short of its target is given
calm groups of its region's and habitat's own plan, every creature already there kept, group sizes as the plan's,
clear of the roads' centre lines and of every place's own things and carried ground.

A cell's class is its land's habitat as the landcover was painted (the majority of its samples), never whether it
holds water: a reed marsh is marsh, not shore."""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.newworld import frame as _frame
from tools.newworld.ecology import place as P

CELL = 4096.0
SKYRIM = P.REPO / "newworld/sources/ecology/skyrim_measures.json"
# habitat -> (the nearest like class of Skyrim's measure, our ratio to its calm animals per cell), with the reasoning
# in docs/design/ecology.md: dense jungle and mangrove richest, marsh, swamp forest and riverbank next, lake and sea
# shore, then open grass, scrub and wash, upland and bare rock as Skyrim's, open water by its own swimming kinds
CLASS = {
    "rainforest_floor": ("forest", 2.0), "hist_grove": ("forest", 2.0), "mangrove_fringe": ("shore", 2.0),
    "cypress_swamp": ("forest", 1.75), "drowned_forest": ("forest", 1.75), "riverine_forest": ("forest", 1.75),
    "reed_marsh": ("shore", 1.75), "swamp_hummock": ("shore", 1.75),
    "beach_shore": ("shore", 1.5), "lake_bed": ("shore", 1.5),
    "coastal_grassland": ("open", 1.25), "dry_hammock": ("open", 1.25),
    "upland_scrub": ("mountain", 1.0), "rocky_outcrop": ("mountain", 1.0), "cliff_face": ("mountain", 1.0),
    "open_still_water": ("water", 1.25), "seabed_shallow": ("water", 1.25), "seabed_mid": ("water", 1.25),
    "seabed_deep": ("water", 1.25),
}


def rates() -> dict:
    """Skyrim's calm animals per cell by class, as its measure read Skyrim.esm (newworld/sources/ecology/skyrim_measures.json)."""
    w = json.loads(SKYRIM.read_text())["wild"]["benign_per_100_cells_by_class"]
    return {k: v / 100.0 for k, v in w.items()}


def cell_class(hab_names: list[str]) -> str | None:
    """The cell's habitat: the majority of its samples' painted habitats ('none' left out)."""
    c = Counter(h for h in hab_names if h in CLASS)
    return c.most_common(1)[0][0] if c else None


def target(habitat: str | None, skyrim: dict) -> float:
    """Calm animals the cell should hold: Skyrim's per cell of the nearest like class times the habitat's ratio."""
    if habitat is None:
        return 0.0
    k, ratio = CLASS[habitat]
    return skyrim.get(k, 0.0) * ratio


def lay(shards: dict, actors: dict, taken: set, out: Path, log=print, removed: list | None = None) -> dict:
    """Thicken every cell short of its target, region by region, in place. -> {region: added}. `removed`: the patch's
    remove rows as (record, cells or None); a record a row took out of a cell is never laid there again (the
    fellrunners taken from Helstrom's ways in)."""
    def recs_for(kind: str, c: tuple) -> list:
        return [x for x in bind["kinds"][kind]["records"]
                if not any(x == rec and (cells is None or c in cells) for rec, cells in removed or [])]
    from tools.newworld.ecology import approach as A
    sk = rates()
    rows, bind, _, _ = P.load_sources()
    foe = {r["id"]: r["foe_level"] for r in P.jsonl("danger_band")}
    tough = P.toughness.load()
    info_of = {(c["x"], c["y"]): c for c in P.jsonl("cell")}
    clear_pts, carried, by_place = P.place_clear(out)
    held = set().union(*by_place.values()) if by_place else set()
    world = A.World(out)
    given = {int(f, 16) for f in taken}
    calm = Counter()
    foes = defaultdict(list)
    for rel, lines in shards.items():
        if "/" in rel:
            continue
        for ln in lines:
            if ln:
                o = json.loads(ln)
                a = actors.get(o.get("actor"), {})
                c = tuple(o["cell"])
                if a.get("hostile", o.get("hostile")):
                    foes[c].append((o["x"], o["y"]))
                elif not o.get("people"):
                    calm[c] += 1
    g = world.g
    added = Counter()
    owe = defaultdict(float)     # a region's running shortfall: groups go where it has grown to one
    for cy in range(g["cy_top"], g["cy_bottom"] - 1, -1):
        for i in range(g["cells_x"]):
            c = (g["cx0"] + i, cy)
            info = info_of.get((c[0] // 2, c[1] // 2))
            if not info or info.get("margin") or not info.get("danger_band_id") or c in carried or c in held:
                continue
            v = world.view(*c)
            if v is None:
                continue
            hab = cell_class([str(h) for h in np.asarray(v.hab[:32, :32]).ravel()])
            want = target(hab, sk)
            reg, band = info["region_id"], info["danger_band_id"]
            owe[reg] += max(0.0, want - calm[c])
            if owe[reg] < 1.0 or calm[c] >= P.CAP[band]:
                continue
            v = A._copy(v)
            v.keep_clear(clear_pts.get(c, []), P.CLEAR_M)
            road_ok = v.road >= P.ROAD_CELL_M
            v.masks = {k: mm & road_ok for k, mm in v.masks.items()}
            jj, ii = np.mgrid[0:32, 0:32]
            wx, wy = v.world(jj + 0.5, ii + 0.5)
            ok = np.ones((32, 32), bool)
            for x, y in foes.get(c, []):
                ok &= np.hypot(wx - x, wy - y) > P.PREY_GAP_M * 70.0
            cands = [r for r in rows.get(reg, []) if r["hostility"] != "hostile" and r["kind"] in bind["kinds"]
                     and recs_for(r["kind"], c) and P.SIZE_WEIGHT[band][r["size_class"]] > 0 and (v.mask(r) & ok).any()]
            if not cands:
                continue
            seed = int(hashlib.sha256(f"thicken/{c[0]},{c[1]}".encode()).hexdigest()[:8], 16)
            rng = np.random.default_rng((0x7A1C, seed))
            wts = np.array([P.SIZE_WEIGHT[band][r["size_class"]] * (2 if r.get("signature") else 1) for r in cands], float)
            r = cands[int(rng.choice(len(cands), p=wts / wts.sum()))]
            lo, hi = r["group"]
            n = min(int(lo + round((hi - lo) * rng.beta(2, 2))), P.CAP[band] - calm[c], max(1, int(owe[reg])))
            got = P.spot(v, r, max(1, n), band, False, rng, *c, kind=r["kind"], size=r["size_class"],
                         rec=P.pick_record(recs_for(r["kind"], c), band, rng), allow=ok)
            for k, p in enumerate(got):
                ident = f"thicken/{_frame.source_key(*c)}/{p['kind']}/{k}"
                line = A._actor_line(p, band, reg, v.cls(), c, ident, actors, foe, tough, given)
                taken.add(json.loads(line)["fid"])
                shards.setdefault(f"cy{c[1]:+04d}.jsonl", []).append(line)
                calm[c] += 1
            owe[reg] -= len(got)
            added[reg] += len(got)
    log(f"ecology patch: thicken: {sum(added.values())} calm animals added over {len(added)} regions "
        f"(Skyrim's per class times the habitat's ratio)")
    return dict(added)


def shortfall(shards_dir: Path, actors: dict, out: Path, slack: float = 0.9) -> list[str]:
    """Each region and each habitat whose calm animals fall below slack times its target, over the cells the rule
    fills (the check)."""
    from tools.newworld.ecology import approach as A
    sk = rates()
    info_of = {(c["x"], c["y"]): c for c in P.jsonl("cell")}
    _, carried, by_place = P.place_clear(out)
    held = set().union(*by_place.values()) if by_place else set()
    world = A.World(out)
    calm = Counter()
    for f in sorted(Path(shards_dir).glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                a = actors.get(o.get("actor"), {})
                if not a.get("hostile", o.get("hostile")) and not o.get("people"):
                    calm[tuple(o["cell"])] += 1
    want, have = Counter(), Counter()
    g = world.g
    for cy in range(g["cy_top"], g["cy_bottom"] - 1, -1):
        for i in range(g["cells_x"]):
            c = (g["cx0"] + i, cy)
            info = info_of.get((c[0] // 2, c[1] // 2))
            if not info or info.get("margin") or not info.get("danger_band_id") or c in carried or c in held:
                continue
            v = world.view(*c)
            if v is None:
                continue
            hab = cell_class([str(h) for h in np.asarray(v.hab[:32, :32]).ravel()])
            for key in (info["region_id"], f"habitat {hab}"):
                want[key] += target(hab, sk)
                have[key] += calm[c]
    return [f"{r}: {have[r]} calm animals against a target of {want[r]:.0f} (Skyrim's per class times the habitat's ratio)"
            for r in sorted(want) if want[r] and have[r] < slack * want[r]]
