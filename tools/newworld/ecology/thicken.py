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


SHARES = P.REPO / "newworld/sources/ecology/thicken_shares.json"
RECORDED: dict | None = None      # `patch shares` sets this to {} and the run fills it: pass -> {cell: share}


def own_share(c: tuple, owed: float) -> int:
    """What a cell with no recorded share is given: its own shortfall, the part under one animal rounded by the
    cell's own draw, so no other cell's count ever moves it."""
    u = int(hashlib.sha256(f"thicken/share/{c[0]},{c[1]}".encode()).hexdigest()[:8], 16) / 2 ** 32
    return int(owed + u)


def share_of(c: tuple, short_by: float, known: dict | None, within: set | None) -> int:
    """The most animals cell `c` may be given: its recorded share, else its own shortfall, else (in a pass over the
    cells `within`, for a cell outside them) none. Nothing of any other cell is in it."""
    if known and c in known:
        return known[c]
    return own_share(c, short_by) if within is None or c in within else 0


def shares(path: Path = SHARES) -> dict:
    """The recorded shares: pass -> {cell: animals its group may hold, 0 where it is given none}. A pass is "row" (the
    thicken row itself) or a replace row's key (patch.row_key), after which the row is applied again."""
    if not path.exists():
        return {}
    return {name: {(x0 + i, int(cy)): int(v) for cy, runs in rows.items() for x0, text in runs
                   for i, v in enumerate(text.split(","))} for name, rows in json.loads(path.read_text())["passes"].items()}


def write_shares(got: dict, path: Path = SHARES) -> None:
    doc = {"about": "The countryside's calm animals (thicken.py): the share each cell was given when the province was "
                    "laid, by pass. A cell keeps its own share whatever changes elsewhere, so a change of one place's "
                    "animals moves no other's. Written by `python3 -m tools.newworld.ecology.patch shares`, run only "
                    "when the owner asks for the countryside to be laid again.", "passes": {}}
    for name, cells in got.items():
        rows: dict = defaultdict(list)
        for x, y in sorted(cells, key=lambda c: (c[1], c[0])):
            runs = rows[str(y)]
            if runs and runs[-1][0] + len(runs[-1][1]) == x:
                runs[-1][1].append(str(cells[(x, y)]))
            else:
                runs.append([x, [str(cells[(x, y)])]])
        doc["passes"][name] = {y: [[x0, ",".join(v)] for x0, v in runs] for y, runs in rows.items()}
    path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")


GRACE_UNDER = 10      # a target under ten animals is allowed one short of nine tenths: on so few, one animal is noise
BODY = 100.0      # a creature this far under the ground at its x, y is inside it (the patch check's)
_GROUND = []


def ground():
    """The world's ground height at (x, y), read once (patch.world_ground)."""
    if not _GROUND:
        from tools.newworld.ecology.patch import world_ground
        _GROUND.append(world_ground())
    return _GROUND[0]


def seen(v, r: dict, ok):
    """Where a group may stand: within `ok`, on its kind's open ground first (seen.py: a small kind out of grass taller
    than itself)."""
    from tools.newworld.ecology import seen as S
    return S.prefer(v, r, ok, S.stands())


def walked_roads(out: Path) -> set:
    """The road cells the country rule judges (country.pick: every road cell within its ROAD_KM of a built place's
    arrival) and the cells within two of them, whose calm life within its 80 m stands at the rule's swarm ceiling: the
    patch ops leave their numbers as the approach laid them."""
    from tools.newworld.ecology import country as C
    if not C.arrivals():
        return set()
    return {(x + dx, y + dy) for x, y in C.pick(out)["road"] for dx in range(-2, 3) for dy in range(-2, 3)}


def near_foes(foes: dict, c: tuple):
    """The hostiles of the cell and the eight round it (the prey gap reaches across a cell's edge)."""
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            yield from foes.get((c[0] + dx, c[1] + dy), [])


def lay(shards: dict, actors: dict, taken: set, out: Path, log=print, removed: list | None = None,
        turn: str = "row", within: set | None = None) -> dict:
    """Thicken every cell short of its target, in place, each by its own recorded share (SHARES). -> {region: added}.
    `turn`: which pass this is; `within`: the cells a replace row placed again, the only ones an again pass gives a
    share it has no record of. `removed`: the patch's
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
    judge = P.RowJudge(out)
    walked = P.walked_cells(by_place) | walked_roads(out)
    given = {int(f, 16) for f in taken}
    calm, every = Counter(), Counter()     # calm animals a cell; every actor a cell (the band's cap counts them all)
    foes = defaultdict(list)
    for rel, lines in shards.items():
        if "/" in rel:
            continue
        for ln in lines:
            if ln:
                o = json.loads(ln)
                a = actors.get(o.get("actor"), {})
                c = tuple(o["cell"])
                every[c] += 1
                if a.get("hostile", o.get("hostile")):
                    foes[c].append((o["x"], o["y"]))
                elif not o.get("people"):
                    calm[c] += 1
    kinds_in = defaultdict(set)    # region -> the calm kinds it already holds
    for rel, lines in shards.items():
        if "/" not in rel:
            for ln in lines:
                if ln and '"hostile": false' in ln:
                    o = json.loads(ln)
                    kinds_in[o.get("region")].add(o.get("kind"))
    g = world.g
    added = Counter()
    jj, ii = np.mgrid[0:32, 0:32]

    def ready(c: tuple):
        """The cell's view kept clear of places, roads' centre lines and its hostiles, and the ground left. -> (v, ok)."""
        v = world.view(*c)
        if v is None:
            return None, None
        v = A._copy(v)
        v.keep_clear(clear_pts.get(c, []), P.CLEAR_M)
        road_ok = v.road >= P.ROAD_CELL_M
        v.masks = {k: mm & road_ok for k, mm in v.masks.items()}
        wx, wy = v.world(jj + 0.5, ii + 0.5)
        ok = np.ones((32, 32), bool)
        for x, y in near_foes(foes, c):
            ok &= np.hypot(wx - x, wy - y) > P.PREY_GAP_M * 70.0
        return v, ok

    def lay_group(v, ok, r, c: tuple, reg: str, band: str, rng, most: int) -> int:
        lo, hi = r["group"]
        n = min(int(lo + round((hi - lo) * rng.beta(2, 2))), P.CAP[band] - every[c], max(1, most))
        got = P.spot(v, r, max(1, n), band, False, rng, *c, kind=r["kind"], size=r["size_class"],
                     rec=P.pick_record(recs_for(r["kind"], c), band, rng), allow=seen(v, r, ok))
        got = [p for p in got if p["z"] >= ground()(p["x"], p["y"]) - BODY]   # a point off its sample's level
        laid = 0
        for k, p in enumerate(got):
            ident = f"thicken/{_frame.source_key(*c)}/{p['kind']}/{k}"
            line = A._actor_line(p, band, reg, v.cls(), c, ident, actors, foe, tough, given)
            if judge(json.loads(line), actors):      # the ecology check's own test of a placed row
                continue
            taken.add(json.loads(line)["fid"])
            shards.setdefault(f"cy{c[1]:+04d}.jsonl", []).append(line)
            calm[c] += 1
            every[c] += 1
            laid += 1
        got = got[:laid]
        if laid:
            kinds_in[reg].add(r["kind"])
        added[reg] += len(got)
        return len(got)

    cells = []                     # every cell the rule fills, north to south
    for cy in range(g["cy_top"], g["cy_bottom"] - 1, -1):
        for i in range(g["cells_x"]):
            c = (g["cx0"] + i, cy)
            info = info_of.get((c[0] // 2, c[1] // 2))
            if info and not info.get("margin") and info.get("danger_band_id") and c not in carried and c not in held \
                    and c not in walked and (P.ONLY is None or c in P.ONLY):     # the walked country round built
                # places is the approach's, at its density; a window run acts in its window alone
                cells.append((c, info))
    # first, every calm kind its region's plan gives and the base drew none of: one group where its ground is
    by_reg = defaultdict(list)
    for c, info in cells:
        by_reg[info["region_id"]].append((c, info))
    for reg, rcs in sorted(by_reg.items()):
        for r in rows.get(reg, []):
            if r["hostility"] == "hostile" or r["kind"] not in bind["kinds"] or r["kind"] in kinds_in[reg]:
                continue
            order = sorted(rcs, key=lambda ci: hashlib.sha256(f"{r['kind']}/{ci[0]}".encode()).hexdigest())
            for c, info in order:
                band = info["danger_band_id"]
                if P.SIZE_WEIGHT[band][r["size_class"]] <= 0 or every[c] >= P.CAP[band] or not recs_for(r["kind"], c):
                    continue
                v, ok = ready(c)
                if v is None or not (v.mask(r) & seen(v, r, ok)).any():
                    continue
                rng = np.random.default_rng((0x7A1D, int(hashlib.sha256(f"{r['kind']}/{c}".encode()).hexdigest()[:8], 16)))
                if lay_group(v, ok, r, c, reg, band, rng, r["group"][1]):
                    log(f"ecology patch: thicken: {r['kind']} given to {reg}, which its plan names and the base drew none of")
                    break
    known = shares().get(turn) if RECORDED is None else None
    rec = None if RECORDED is None else RECORDED.setdefault(turn, {})
    owe = defaultdict(float)     # recording: a region's running shortfall, groups going where it has grown to one
    for c, info in cells:
        reg, band = info["region_id"], info["danger_band_id"]
        v0 = world.view(*c)
        if v0 is None:
            continue
        hab = cell_class([str(h) for h in np.asarray(v0.hab[:32, :32]).ravel()])
        short_by = max(0.0, target(hab, sk) - calm[c])
        if rec is not None:
            rec[c] = 0
            owe[reg] += short_by
            most = int(owe[reg])
        else:
            most = share_of(c, short_by, known, within)
        if most < 1 or every[c] >= P.CAP[band]:
            continue
        v, ok = ready(c)
        cands = [r for r in rows.get(reg, []) if r["hostility"] != "hostile" and r["kind"] in bind["kinds"]
                 and recs_for(r["kind"], c) and P.SIZE_WEIGHT[band][r["size_class"]] > 0 and (v.mask(r) & seen(v, r, ok)).any()]
        if not cands:
            continue
        seed = int(hashlib.sha256(f"thicken/{c[0]},{c[1]}".encode()).hexdigest()[:8], 16)
        rng = np.random.default_rng((0x7A1C, seed))
        wts = np.array([P.SIZE_WEIGHT[band][r["size_class"]] * (2 if r.get("signature") else 1) for r in cands], float)
        r = cands[int(rng.choice(len(cands), p=wts / wts.sum()))]
        laid = lay_group(v, ok, r, c, reg, band, rng, most)
        if rec is not None:
            owe[reg] -= laid
            rec[c] = most if laid else 0
    log(f"ecology patch: thicken: {sum(added.values())} calm animals added over {len(added)} regions "
        f"(Skyrim's per class times the habitat's ratio)")
    return dict(added)


def short(have: float, want: float, slack: float = 0.9) -> bool:
    """Under nine tenths of the target; a target under GRACE_UNDER animals is allowed one animal more."""
    return bool(want) and have < slack * want - (1 if want < GRACE_UNDER else 0)


def shortfall(shards_dir: Path, actors: dict, out: Path, slack: float = 0.9) -> list[str]:
    """Each region and each habitat whose calm animals fall below slack times its target, over the cells the rule
    fills, and each calm kind a region's plan gives with no creature there (the check)."""
    from tools.newworld.ecology import approach as A
    sk = rates()
    info_of = {(c["x"], c["y"]): c for c in P.jsonl("cell")}
    _, carried, by_place = P.place_clear(out)
    held = set().union(*by_place.values()) if by_place else set()
    walked = P.walked_cells(by_place) | walked_roads(out)
    world = A.World(out)
    kinds_in = defaultdict(set)
    calm = Counter()
    for f in sorted(Path(shards_dir).glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                a = actors.get(o.get("actor"), {})
                if not a.get("hostile", o.get("hostile")) and not o.get("people"):
                    calm[tuple(o["cell"])] += 1
                    kinds_in[o.get("region")].add(o.get("kind"))
    want, have = Counter(), Counter()
    g = world.g
    for cy in range(g["cy_top"], g["cy_bottom"] - 1, -1):
        for i in range(g["cells_x"]):
            c = (g["cx0"] + i, cy)
            info = info_of.get((c[0] // 2, c[1] // 2))
            if not info or info.get("margin") or not info.get("danger_band_id") or c in carried or c in held \
                    or c in walked:
                continue
            v = world.view(*c)
            if v is None:
                continue
            hab = cell_class([str(h) for h in np.asarray(v.hab[:32, :32]).ravel()])
            for key in (info["region_id"], f"habitat {hab}"):
                want[key] += target(hab, sk)
                have[key] += calm[c]
    rows, bind, _, _ = P.load_sources()
    missing = [f"{reg}: its plan's calm {r['kind']} has no creature there" for reg in sorted(rows) for r in rows[reg]
               if r["hostility"] != "hostile" and r["kind"] in bind["kinds"] and r["kind"] not in kinds_in[reg]
               and reg in {i["region_id"] for i in info_of.values()}]
    return missing + [f"{r}: {have[r]} calm animals against a target of {want[r]:.0f} (Skyrim's per class times the "
                      f"habitat's ratio)" for r in sorted(want) if short(have[r], want[r], slack)]
