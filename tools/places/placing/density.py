"""How much stands in a room, read the same way of Skyrim's own rooms and of ours (decision 0034), so that a room of ours is never
barer than Bethesda's of its kind.

    ~/.argonia/bin/heavy python -m tools.places.placing.density skyrim [--only cellar,mine]   into newworld/sources/life/skyrim_rooms.json
    ~/.argonia/bin/heavy python -m tools.places.placing.density <place> [--rooms A,B] [--kinds Room=inn,Other=home]
        ours, each against its kind: the rooms under the middle, into ~/.argonia/state/furnish-density-<place>.md

Real triangles throughout. The floor is what has headroom over it, wall is the floor's edge with a wall beside it, a top is any face
of a piece of furniture a thing can lie on. Numbers only are written (decision 0003)."""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

from . import fast
from .geom import Rays, normals

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "newworld/sources/life/skyrim_rooms.json"
UNITS = 70.0
CELL = 0.1
HEAD = 1.7           # m clear over a floor somebody stands on
SMALL = 0.5          # m: a thing no side of which is longer is a small one
NEAR = 0.45          # m from a wall: what is there uses it
LOOSE = {"MISC", "INGR", "ALCH", "WEAP", "BOOK", "ARMO", "AMMO", "KEYM", "SLGM", "SCRL", "LVLI", "APPA"}
NOTHING = re.compile(r"marker|^fx|effects/|light$|glow|trigger|portal|roombound|sound|blood|cobweb|/fx|shaft|dust|fog|mist", re.I)
SHELL = re.compile(r"^(architecture|dungeons)/", re.I)
FURNISHES = re.compile(r"furniture|clutter|bed\d|chair|bench|table|shelf|cupboard|barrel|banner|rug|throne|counter|stall", re.I)
# Skyrim's rooms by what they are for, from their own editor ids: the kinds a place's record gives its rooms are read against these (KINDS)
SKYRIM = {
    "general store": r"BelethorsGeneral|RiverwoodTrader|GrayPineGoods|PawnedPrawn|BitsandPieces|ArnleifandSons|SadrisUsedWares",
    "apothecary": r"ArcadiasCauldron|MortarandPestle|GraveConcoctions|ElgrimsElixirs|AngelinesAromatics|HagsCure|WhitePhial$|ThaumaturgistsHut",
    "books and learning": r"CollegeArcanaeum|SolitudeBardsCollege$|MarkarthWizardsQuarters03|CalixtosHouse",
    "smith": r"RiverwoodAlvorsHouse|WhiterunWarmaidens|FalkreathLodsHouse|RiftenBlacksmith|SolitudeBlackSmith|WindhelmBlacksmith|DawnstarRustleifsHouse|SolitudeFletcher|WhiterunDrunkenHuntsman",
    "inn": r"BanneredMare|SleepingGiantInn|WindpeakInn|FourSheildsTavern|FourShieldsTavern|DeadMansDrink|VilemyrInn|BraidwoodInn|SilverBloodInn|MoorsideInn|BeeandBarb|FrostfruitInn|WinkingSkeever|CandlehearthHall|NewGnisisCornerclub|FrozenHearth$",
    "home": r"Faendals|Gerdurs|SvensHouse|Breezehome|Amrens|CarlottaValentias|Heimskrs|Olavathe|SeverioPelagias|Uthgerd|YsoldasHouse|Beitilds|Brinas|Frukis|Irgnirs|Leigelfs|Silus|Horgeirs|Klimmeks|Enmons|Ogmunds|"
            r"AlvasHouse$|Falions|Jorgenand|Thonnirs|BollisHouse|Mjoll|MariseAravels|RomlynDreths|Valindors|Filnjars|Odfels|Sylgjas|Addvars|Evette|Jalas|Aretino|BelynHlaalus|Brunwulf|Niranyes(?!.*Basement)|Korirs|Ranmirs|RiftenHoneyside",
    "rich house": r"HouseBattleBorn|HouseGrayMane|BlackBriarManor|ClanSnowShod|Endons|Neposs|Brylings|Erikurs|Proudspire|VittoriaVici|ClanCruelSea|ClanShatterShield$|ViolaGiordano|RoriksManor|VlindrelHall|Hjerim",
    "temple": r"TempleofKynareth|TempleofTalos|TempleofMara|TempleoftheDivines|TempleofDibella|HouseofArkay|ShrineofTalos",
    "guard room": r"DawnstarBarracks$|FalkreathBarracks$|WhiterunGuardHouse|MorthalGuardhouse$|MistveilBarracks|MarkarthGuardTower|CastleDourTower|PenitusOculatusOutpost",
    "hall": r"TheWhiteHall|JarlsLonghouse|HighmoonHall|WhiterunDragonsreach$|MistveilKeep$|PalaceoftheKings|WhiterunJorrvaskr$",
    "store or works": r"RiftenWarehouse|WindhelmWarehouse|RiftenFishery|EastEmpireCompany|ClanShatterShieldOffice|DragonBridgeLumberCamp|SolitudeSawmill|WhiterunStables|RiftenStables|BlackBriarMeadery",
    "bunkhouse": r"HaelgasBunkhouse|MinersBarracks|ArgonianAssemblage|Honorhall",
    # the kinds once passed as bare by their use: no kind of room is, till Skyrim's own are measured as bare (owner, 25 December)
    "ship's hold": r"^(Brinehammer01|DaintySload01|Katariah01|Icerunner01|SolitudeRedWave)$",
    "jail": r"^(WhiterunJail02|RiftenJail0[12]|WinterholdJail|MorthalGuardhouseJail|SolitudeJail01|DawnstarBarracksJail|FalkreathBarracksJail)$",
    "old prison": r"^AbandonedPrison01$",
    "fighting pit": r"^(CragslaneCavern01|BloodletThrone01)$",
    "cellar": r"^(RiftenEsbernsVault|WhiterunDragonsreachBasement|WindhelmNiranyesHouseBasement|MorKhazgurCellar|NightgateInnCellar|MorthalAlvasHouseCellar|DushnikhYalCellar|WinterholdTheFrozenHearthCellar|LargashburBasement|NarzulburBasement)$",
    "hut or shed": r"^(AbandonedShackInterior|HunterShack|LundsHut01|AnisesCabin01)$",
    "cave shrine": r"^(MehrunesDagonShrine|GlenmorilCoven01|HagsEnd01)$",
    "cave": r"^\w+(Cave|Cavern|Grotto|Hollow|Burrow|Den)01$",
    "mine": r"^(?!Cidhna)\w+Mine(01)?$",
    "fort": r"^(Fort\w+|\w+Keep|BrokenTowerRedoubt|DarklightTower)01$",
    "tomb": r"HalloftheDead(Catacombs)?$|^(YsgramorsTomb01|FrostmereCrypt01|HillgrundsTomb01|RiftenMausoleum)$",
    "flooded ruin": r"^IlinaltasDeep0[12]$",
}
UNDER = ("ship's hold", "jail", "old prison", "fighting pit", "cellar", "hut or shed", "cave shrine", "cave", "mine", "fort", "tomb", "flooded ruin")      # their own names say what the houses' must not


STEP = 0.5           # m: the most a person steps up or down from one spot to the next
STOREY, BESIDE = 6.0, 1.5      # m: a floor this near over, under or beside a reached one is of the same house


def joined(p: np.ndarray, ways: list, lo, ny: int) -> np.ndarray:
    """Which of the spots (ix, iy, z) can be walked to from any of the ways in (points in the room): spot to spot, no gap over two cells and
    no step over STEP. All of them where no way in is known or none lies by a floor: then nothing is told by it."""
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    if not len(p) or not ways:
        return np.ones(len(p), bool)
    ix, iy, z = p[:, 0].astype(int), p[:, 1].astype(int), p[:, 2]
    key = ix * (ny + 4) + iy
    order = np.lexsort((z, key))
    k, h = key[order], z[order]
    a, b = [], []
    for d in (0, 1, 2, ny + 4, 2 * (ny + 4), ny + 5, ny + 3):
        first, last = np.searchsorted(k, k + d, "left"), np.searchsorted(k, k + d, "right")
        for n in range(int((last - first).max())):
            j = first + n
            ok = np.flatnonzero((j < last) & (d > 0))
            ok = ok[np.abs(h[j[ok]] - h[ok]) < STEP]
            a.append(ok)
            b.append(j[ok])
    a, b = np.concatenate(a), np.concatenate(b)
    _n, part = connected_components(sparse.coo_matrix((np.ones(len(a), bool), (a, b)), shape=(len(k), len(k))), directed=False)
    at = np.column_stack(((ix[order] + 0.5) * CELL + lo[0], (iy[order] + 0.5) * CELL + lo[1], h))
    seen = set()
    for w in ways:
        near = np.flatnonzero((np.abs(at[:, :2] - np.asarray(w, float)[:2]).max(1) < 2.0) & (np.abs(at[:, 2] - w[2]) < 2.2))
        seen |= {q for q in np.unique(part[near]) if (part[near] == q).sum() > 20}
    size = np.bincount(part)
    whole = [q for q in np.flatnonzero(size > 100)]
    box = {q: (at[part == q].min(0), at[part == q].max(0)) for q in {*whole, *seen}}
    todo = list(seen)
    while todo:      # the next storey of the same house, though what leads to it is a ladder or a stair of single boards
        a0, a1 = box[todo.pop()]
        for q in whole:
            b0, b1 = box[q]
            if q not in seen and max(b0[2] - a1[2], a0[2] - b1[2]) < STOREY and (np.maximum(b0 - a1, a0 - b1)[:2] < BESIDE).all():
                seen.add(q)
                todo.append(q)
    out = np.zeros(len(p), bool)
    out[order] = np.isin(part, list(seen))
    return out if out.any() else np.ones(len(p), bool)


def floors(shell: Rays, lo, hi, ways=()) -> list:
    """[(height, the cells (ix, iy))] of each level somebody stands on: level shell with headroom over it and a roof. `ways`: the points
    where people come in or are; a floor none of them leads to is no part of the room."""
    xs, ys = np.arange(lo[0] + CELL / 2, hi[0], CELL), np.arange(lo[1] + CELL / 2, hi[1], CELL)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    ij = np.stack(np.meshgrid(np.arange(len(xs)), np.arange(len(ys)), indexing="ij"), -1).reshape(-1, 2)
    o = np.column_stack((X.ravel(), Y.ravel(), np.full(X.size, hi[2] + 0.5)))
    found: list = []
    alive = np.arange(len(o))
    for _ in range(14):
        t, prim, n = shell.cast(o[alive], np.array([0, 0, -1.0]), 60.0)
        hit = np.isfinite(t)
        alive, t, prim = alive[hit], t[hit], np.ravel(prim)[hit]
        if not len(alive):
            break
        z = o[alive, 2] - t
        nz = shell.normal[prim]
        level = nz > 0.8
        at = np.column_stack((o[alive, :2], z + 0.05))
        over = shell.cast(at, np.array([0, 0, 1.0]), 30.0)[0]
        ok = level & (over > HEAD) & np.isfinite(over)
        found.append(np.column_stack((ij[alive[ok]], z[ok])))
        o[alive, 2] = z - 0.02
    if not found:
        return []
    from scipy import ndimage
    p = np.concatenate(found)
    p = p[joined(p, list(ways), lo, len(ys))]
    out = []
    order = np.argsort(p[:, 2])
    p = p[order]
    grp = np.concatenate(([0], np.cumsum(np.diff(p[:, 2]) > 0.06))) if len(p) else []
    for g in range(int(grp[-1]) + 1 if len(p) else 0):
        q = p[grp == g]
        m = np.zeros((len(xs), len(ys)), bool)
        m[q[:, 0].astype(int), q[:, 1].astype(int)] = True
        lab, n = ndimage.label(m)
        size = ndimage.sum(m, lab, range(1, n + 1))
        for k in np.flatnonzero(np.asarray(size) * CELL * CELL >= 3.0):
            out.append((float(np.median(q[:, 2])), lab == k + 1))
    return out


def shape(model: str):
    from tools.places.look import outline
    return outline.model_tris(model)


def pieces(refs: list, cat: dict, is_shell) -> tuple[np.ndarray, list]:
    """(the shell's triangles, [what stands in it]) in metres. `refs`: (base, pos, rot, scale, row)."""
    from tools.places import interiors, xform
    shell, stands = [], []
    for base, pos, rot, scale, row in refs:
        b = cat.get(base) or {}
        name, model, kind, typ = str(b.get("edid") or ""), str(b.get("model") or ""), b.get("kind"), b.get("type")
        if kind in ("marker", "sound", "light", "tree", "groundcover") or typ in ("LIGH", "IDLM", "SOUN", "TACT") or NOTHING.search(name) or NOTHING.search(model):
            continue
        if not model:
            if typ == "LVLI":
                p = np.asarray(pos, float) / UNITS
                stands.append(dict(name=name, type=typ, kind=kind, tris=None, lo=p - 0.08, hi=p + 0.08))
            continue
        t = shape(model)
        if t is None or not len(t):
            continue
        M = np.asarray(xform.matrix(list(pos), list(rot), scale), float)
        w = (interiors._world_tris(t, M) if len(t) < 20_000 else interiors._solid_tris({"model": model, "m": M})) / UNITS       # the judge has just put the shell there
        if is_shell(b, row):
            shell.append(w)
        elif kind != "door":
            q = w.reshape(-1, 3)
            stands.append(dict(name=name, type=typ, kind=kind, model=model, tris=w, lo=q.min(0), hi=q.max(0)))
    return np.concatenate(shell) if shell else np.zeros((0, 3, 3)), stands


def measure(tris: np.ndarray, stands: list, ways=(), marks=()) -> dict | None:
    """How full a room is. `marks`: where its lights and doors are, which tell which floors are its own while it is not furnished."""
    from scipy import ndimage
    known = stands + [dict(lo=q, hi=q) for p in marks for k in (0.5, 2.5, 4.5, 6.5) for q in [np.asarray(p, float) - [0, 0, k]]]
    if not len(tris) or not known:
        return None
    rays = Rays.of(tris)
    rays.normal = normals(tris)[:, 2]
    here = np.array([(s["lo"] + s["hi"]) / 2 for s in known])
    lo, hi = np.percentile(here, 1, axis=0) - [6, 6, 5], np.percentile(here, 99, axis=0) + [6, 6, 6]
    q = tris.reshape(-1, 3)
    lo, hi = np.maximum(lo, q.min(0)), np.minimum(hi, q.max(0))
    levels = [(z, m) for z, m in floors(rays, lo, hi, ways) if any(z - 0.3 < s["lo"][2] < z + 2.5 and _in(m, lo, (s["lo"] + s["hi"]) / 2) for s in known)]
    if not levels:
        return None
    big = [s for s in stands if float((s["hi"] - s["lo"]).max()) >= SMALL and s["type"] not in LOOSE and s["tris"] is not None]
    little = [s for s in stands if not any(s is b for b in big)]
    area = sum(int(m.sum()) for _, m in levels) * CELL * CELL
    got = Counter()
    wall = used = 0.0
    bare = 0
    thin = []
    for s in stands:
        thin.append(fast.points(s["tris"], 0.06) if s["tris"] is not None else (s["lo"] + s["hi"])[None] / 2)
    for z, m in levels:
        pts = np.concatenate([np.zeros((0, 3)), *(p[(p[:, 2] > z + 0.05) & (p[:, 2] < z + 2.4)] for p in thin)])
        ij = np.floor((pts[:, :2] - lo[:2]) / CELL).astype(int)
        ok = ((ij >= 0) & (ij < m.shape)).all(1)
        has = np.zeros(m.shape, bool)
        has[ij[ok, 0], ij[ok, 1]] = True
        low = np.zeros(m.shape, bool)
        k = ok & (pts[:, 2] < z + 1.6)
        low[ij[k, 0], ij[k, 1]] = True
        bare += int((m & ~ndimage.binary_closing(low, iterations=1)).sum())
        near = ndimage.distance_transform_edt(~has) * CELL < NEAR if has.any() else has
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            edge = m & ~_moved(m, d)
            c = np.argwhere(edge)
            if not len(c):
                continue
            at = np.column_stack(((c + 0.5) * CELL + lo[:2], np.full(len(c), z + 1.2)))
            t = rays.cast(at, np.array([*map(float, d), 0.0]), 0.5)[0]
            c = c[np.isfinite(t) & (t < 0.5)]
            wall += len(c) * CELL
            used += int(near[c[:, 0], c[:, 1]].sum()) * CELL
    owner = np.concatenate([np.full(len(b["tris"]), n) for n, b in enumerate(big)]) if big else np.zeros(0, int)
    on: dict = {}
    where = Counter()
    if big:
        top = Rays(np.concatenate([b["tris"] for b in big]))
        for s in little:
            mid = (s["lo"] + s["hi"]) / 2
            t, prim, _n = top.cast(np.array([[mid[0], mid[1], s["lo"][2] + 0.06]]), np.array([0, 0, -1.0]), 0.25)
            if np.isfinite(t[0]):
                on.setdefault(int(owner[int(np.ravel(prim)[0])]), []).append(s)
                where["on furniture"] += 1
            elif any(-0.15 < s["lo"][2] - z < 0.2 for z, _ in levels):
                where["on the floor"] += 1
            else:
                where["on the wall, a ledge or hung"] += 1
    surfaces = []
    for n, b in enumerate(big):
        a = _top_area(b["tris"])
        if a > 0.08:
            surfaces.append((a, len(on.get(n, ())), b["name"]))
    for b in big:
        up = min((b["lo"][2] - z for z, _ in levels if b["lo"][2] > z - 0.3), default=0.0)
        got["containers" if b["type"] == "CONT" else "hung" if up > 0.5 else "furniture"] += 1
    n10 = 10 / max(area, 1)
    tops = sum(a for a, _, _ in surfaces)
    return dict(floor_m2=round(area, 1), wall_m=round(wall, 1), things=len(stands), furniture=got["furniture"], containers=got["containers"], hung=got["hung"], small=len(little),
                loose=sum(s["type"] in LOOSE for s in little), kinds=len({s["name"].rstrip("0123456789") for s in stands}),
                furniture_10m2=round((got["furniture"] + got["containers"]) * n10, 2), small_10m2=round(len(little) * n10, 2), things_10m2=round(len(stands) * n10, 2),
                hung_10m_wall=round(got["hung"] / max(wall, 1) * 10, 2), wall_used=round(used / max(wall, 0.1), 2), floor_bare=round(bare * CELL * CELL / area, 2),
                tops=len(surfaces), tops_bare=round(sum(1 for _, k, _ in surfaces if not k) / max(1, len(surfaces)), 2), on_a_top_m2=round(sum(k for _, k, _ in surfaces) / max(tops, 0.1), 1),
                lying=dict(where))


def _in(m, lo, p) -> bool:
    i, j = np.floor((p[:2] - lo[:2]) / CELL).astype(int)
    return bool(m[max(0, i - 5):i + 6, max(0, j - 5):j + 6].any()) if i > -5 and j > -5 else False


def _moved(m, d):
    out = np.zeros_like(m)
    a = [slice(None), slice(None)]
    b = [slice(None), slice(None)]
    for k, v in enumerate(d):
        if v == 1:
            a[k], b[k] = slice(0, -1), slice(1, None)
        elif v == -1:
            a[k], b[k] = slice(1, None), slice(0, -1)
    out[tuple(a)] = m[tuple(b)]
    return out


def _top_area(tris: np.ndarray) -> float:
    """Square metres of a piece that a thing can lie on: level faces 0.25 to 2.1 m over its foot, each cell of them once."""
    z0 = tris[:, :, 2].min()
    n = normals(tris)
    mid = tris.mean(1)
    up = tris[(n[:, 2] > 0.95) & (mid[:, 2] > z0 + 0.25) & (mid[:, 2] < z0 + 2.1)]
    if not len(up):
        return 0.0
    p = fast.points(up, 0.04)
    k = fast.cells(np.floor(p / [0.05, 0.05, 0.12]).astype(int))
    from scipy import ndimage
    total = 0
    for z in np.unique(k[:, 2]):
        q = k[k[:, 2] == z][:, :2]
        g = np.zeros(np.ptp(q, axis=0) + 1, bool)
        g[tuple((q - q.min(0)).T)] = True
        total += int(ndimage.binary_opening(g, np.ones((3, 3))).sum())        # a rail or a frame's edge holds nothing
    return total * 0.0025


def skyrim(only: list | None = None) -> dict:
    from tools.places.draft_bundle import catalogue

    from . import markets
    cat = catalogue()
    cells = markets.insides(markets.ESM.read_bytes())
    out: dict = {}
    for kind, words in SKYRIM.items():
        if only and kind not in only:
            continue
        for cell in sorted(c for c in cells if re.search(words, c) and (kind in UNDER or not re.search(r"Cellar|Basement|Jail|Catacomb", c))):
            tris, stands = pieces([(*r, None) for r in cells[cell]], cat, shell)
            if got := measure(tris, stands):
                out.setdefault(kind, {})[cell] = got
                print(kind, cell, json.dumps(got), flush=True)
    return out


KEYS = ("furniture_10m2", "small_10m2", "things_10m2", "hung_10m_wall", "wall_used", "floor_bare", "tops_bare", "on_a_top_m2")


def spread(rooms: dict) -> dict:
    """For each kind the low, middle and high of its rooms (the tenth, fiftieth and ninetieth part)."""
    return {k: dict(rooms=len(v), **{q: [round(float(np.percentile([r[q] for r in v.values()], p)), 2) for p in (10, 50, 90)] for q in KEYS}) for k, v in rooms.items()}


def split(rows: list, cat: dict) -> tuple[np.ndarray, list]:
    """(the room's own fabric, what stands in it) of a room of ours."""
    rows = [r for r in rows if "pos" in r and not r.get("removed") and r.get("kind") != "light"]
    return pieces([(r["base"], r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1.0), r) for r in rows], cat,
                  lambda b, r: bool(r.get("kit")) and r["kind"] == "static" and not r.get("layout") and not kits_own_furniture(str(b.get("model"))))


STANDS = {"rack", "bench", "table", "shelf", "shelves", "counter", "bin", "crib", "vat", "tub", "tubs", "chest", "cupboard", "bed", "bunk", "stool", "barrel", "trough"}


def kits_own_furniture(model: str) -> bool:
    """A work bench, a rack or a tub the kit's builder made for the room stands in it as furniture does, though it came with the walls:
    told by the words of its model (`ARGCbDrainRack`)."""
    stem = model.replace("\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0]
    return bool(re.search("furn", model, re.I)) or bool(STANDS & {w.lower() for w in re.findall("[A-Z][a-z]+", stem)})


def carried(rows: list, cat: dict) -> tuple[np.ndarray, list]:
    """The same of a room carried from a source, whose makers file their models as they like (carried_shell)."""
    rows = [r for r in rows if "pos" in r and not r.get("removed") and r.get("kind") != "light"]
    return pieces([(r["base"], r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1.0), r) for r in rows], cat, carried_shell)


INSIDE = re.compile(r"(^|/)(architecture|dungeons)/|(int|inside|interior)[a-z]?\\d*(floor)?\\.nif$|mudhuts/", re.I)
THINGS = re.compile(r"(^|/)(clutter|clutter and containers|furniture|deadanimals|containers|plants|ingredients|miscstuff|questitems|market stand|banners|bones|food)/", re.I)
ROOMY = (5.0, 5.0, 3.0)      # m: a still piece this wide, deep and high is what a room is inside of, wherever its maker filed it
WIDE_FLOOR = 7.0             # m each way: a flat still piece this wide that is no root or water is a floor, a cloth that covers the whole room among them


def carried_shell(b: dict, _r=None) -> bool:
    """Whether a piece of a carried room is its fabric. Mod makers file their models anywhere: a hall of roots or a whole mud mound under a
    folder of their own, a wall basket or a stove under architecture. A small thing is told by its folder, a great one by its size. What we stood
    there (an Ayleid jar filed among the walls of its ruin) is never fabric; fallen stone alone stays so, as Skyrim's own is read."""
    m = str(b.get("model") or "")
    if (_r or {}).get("layout"):
        return bool(re.search(r"rubble|brick", m, re.I))
    if b.get("type") in ("CONT", "FURN", "ACTI", "MSTT") or b.get("type") in LOOSE:
        return False
    if m:
        t = shape(m)
        if t is not None and len(t):
            size = np.ptp(np.asarray(t, float).reshape(-1, 3), axis=0) / UNITS
            if (size >= ROOMY).all() or min(size[:2]) >= WIDE_FLOOR and not re.search("water|root", m, re.I):
                return True
    if THINGS.search(m) and not re.search(r"wood(beam|wall|plank)|partion|plankwall", m, re.I):
        return False
    return b.get("kind") == "building" or bool(INSIDE.search(m)) and not FURNISHES.search(m.rsplit("/", 1)[-1])


def shell(b: dict, _r=None) -> bool:
    m = str(b.get("model") or "")
    return (b.get("kind") == "building" or bool(SHELL.search(m))) and not FURNISHES.search(m.rsplit("/", 1)[-1])


def ways_in(rows: list) -> list:
    """Where a carried room's people come in and are: its doors that lead somewhere, those who stand in it, in metres."""
    return [np.asarray(r["pos"], float) / UNITS for r in rows if "pos" in r and not r.get("removed") and (r.get("door") or r.get("kind") == "actor")]


def of_rows(rows: list, cat: dict) -> dict | None:
    marks = [] if any(r.get("layout") and r.get("kind") != "light" and not r.get("removed") for r in rows) else [np.asarray(r["pos"], float) / UNITS for r in rows if r.get("pos") and not r.get("removed") and r.get("kind") in ("light", "door")]
    return measure(*split(rows, cat), marks=marks)


def of_run(place: str, room: str, out: Path) -> dict | None:
    """The room as a run would leave it: its rows in the place files with the run's strokes on them."""
    from tools.places.draft_bundle import catalogue
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    if not f.exists() or not (out / "ops.json").exists():
        return None
    rows = {r["id"]: r for r in map(json.loads, filter(str.strip, f.read_text().splitlines()))}
    for o in json.loads((out / "ops.json").read_text()):
        if o["op"] == "ref.remove":
            rows.pop(o["id"], None)
        elif o["op"] == "ref.add":
            rows[o["ref"]["id"]] = o["ref"]
        elif o.get("id") in rows:
            rows[o["id"]] = {**rows[o["id"]], **(o.get("after") or o.get("set") or {})}
    return of_rows(list(rows.values()), catalogue())


def ours(place: str, only=None) -> dict:
    from tools.places.draft_bundle import catalogue
    cat, out = catalogue(), {}
    for d in sorted((ROOT / "newworld/places" / place / "spaces").iterdir()):
        if d.name == "exterior" or only and d.name not in only or not (d / "refs.jsonl").exists():
            continue
        rows = [json.loads(x) for x in (d / "refs.jsonl").read_text().splitlines() if x.strip()]
        if not any(r.get("kit") for r in rows):
            from tools.places.look.scene import Scene
            refs = list(Scene(place, None, space=d.name).refs.values())
            got = measure(*carried(refs, cat), ways_in(refs))
        else:
            got = of_rows(rows, cat)
        out[d.name] = got or {"empty": True}          # nothing stands in it: it counts as a room under every mark, never as no room
    return out


GUESS = (("ship's hold", r"wreck|hold$|hull|katariah|barge"), ("flooded ruin", r"drowned|flooded|sunken"), ("cave shrine", r"hands|grotto shrine"), ("jail", r"custody|jail"),
         ("old prison", r"gaol|prison"), ("cellar", r"cellar|sump|undercroft"), ("cave", r"cave|cavern|lair|tunnel"), ("mine", r"mine$|delve"), ("tomb", r"ruin|crypt|tomb"), ("inn", r"inn|tavern|eating|cookrow"), ("smith", r"smith|forge|wheelwright"), ("general store", r"shop|store$|market|seller|trader"), ("apothecary", r"herbal|apothec|physic"), ("temple", r"temple|shrine|chapel|sanct"),
         ("guard room", r"guard|barrack|watch|levy"), ("hall", r"ruction|arena|ring$|hall|council|court|keep|xanmeer"), ("store or works", r"store|warehouse|yard|works|mill|quay|bank"), ("bunkhouse", r"bunk|lodging"), ("books and learning", r"archive|librar|book|school"))


NEAR_MIDDLE = 0.9       # the owner's 90 per cent: a room this near the middle of its kind is done


def like(place: str, room: str, said: dict, last: dict | None = None) -> str:
    """The kind of Skyrim's rooms one of ours is read against: said, or as its list or its run took it, or as it was last read, or by its name. Every room has one."""
    if room in said:
        return said[room]
    f = ROOT / "newworld/sources/furnish" / place / f"{room}.json"
    if f.exists():
        return json.loads(f.read_text())["kind"]
    f, settled = Path.home() / ".argonia/scratch/furnish" / place / room / "taken.json", (last or {}).get("like")
    # a kind once settled is not guessed over, nor put back to what a run before that reading took
    if f.exists() and not (settled and f.stat().st_mtime <= last.get("read", 0)) and (got := json.loads(f.read_text()).get("like")):
        return got
    if settled:
        return settled
    return next((k for k, w in GUESS if re.search(w, room, re.I)), "home")


def table(place: str, rooms: dict, said: dict, last: dict | None = None) -> tuple[str, list]:
    """(the table of a place's rooms, those not near the middle of their kind in floor covered or walls used)."""
    aim, rows, short = json.loads(OUT.read_text())["kinds"], [], []
    done = []
    for n, r in sorted(rooms.items()):
        k = like(place, n, said, (last or {}).get(n))
        r = {"floor_bare": 1.0, "wall_used": 0.0, "furniture_10m2": 0, "small_10m2": 0} if r.get("empty") else r
        cov, want, used, wall = 1 - r["floor_bare"], 1 - aim[k]["floor_bare"][1], r["wall_used"], aim[k]["wall_used"][1]
        under = [w for w, a, b in (("floor", cov, want), ("walls", used, wall)) if a < NEAR_MIDDLE * b]
        rooms[n].update(like=k, under=under)          # the place's own count reads these (tooling's place progress)
        if under:
            short.append(n)
        done.append((min(1, cov / want) + min(1, used / wall)) / 2)
        rows.append((not under, min(cov / want, used / wall), f"| {n} | {k} | {cov:.0%} | {want:.0%} | {used:.0%} | {wall:.0%} | {r['furniture_10m2']} | {r['small_10m2']} | {', '.join(under) or 'near or over'} |"))
    head = [f"# How full {place}'s rooms are against Skyrim's of their kind", "", f"Furnished: {np.mean(done or [1]):.0%} of the middle of Skyrim's, {len(rows) - len(short)} of {len(rows)} rooms done (a room is done at {NEAR_MIDDLE:.0%} of the middle of its kind in floor covered and walls used) (the figures: furnish-density-skyrim.md). By `tools/places/placing/density.py`.", "",
            "| Room | Kind | Floor covered | Skyrim's | Walls used | Skyrim's | Furniture to 10 m2 | Small things to 10 m2 | Under |", "|---|---|---|---|---|---|---|---|---|"]
    return "\n".join([*head, *(q for *_, q in sorted(rows))]) + "\n", short


def main(argv: list) -> int:
    if argv[0] == "skyrim":
        only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
        rooms = {**(json.loads(OUT.read_text())["rooms"] if only else {}), **skyrim(only)}
        said = spread(rooms)
        OUT.write_text(json.dumps(dict(source="Skyrim.esm, its models as our load order draws them", unit="see tools/places/placing/density.py", kinds=said, rooms=rooms), indent=1) + "\n")
        for k, v in said.items():
            print(k, json.dumps(v))
        return 0
    only = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else None
    said = dict(q.split("=") for q in argv[argv.index("--kinds") + 1].split(",")) if "--kinds" in argv else {}
    text, short, f = keep(argv[0], ours(argv[0], only), said, bool(only))
    print(f"{text.splitlines()[2]}\nnot done: {', '.join(short)}\n{f.with_suffix('.md')}")
    return 1 if short else 0


def refs_key(place: str, room: str) -> str:
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    return hashlib.sha1(f.read_bytes()).hexdigest()[:16] if f.exists() else "-"


def keep(place: str, got: dict, said: dict, beside: bool = True) -> tuple[str, list, Path]:
    """The place's table with these rooms' figures in it, `beside` the others' as they were last read."""
    f = Path.home() / ".argonia/state" / f"furnish-density-{place}.json"
    last = json.loads(f.read_text()) if f.exists() else {}
    last = {n: {"read": round(f.stat().st_mtime), **r} for n, r in last.items()}          # a room not read now keeps its own hour, never the file's
    mark = {n: {"key": refs_key(place, n), "read": round(time.time())} for n in got}       # what was read and when: a room is read again only when it changed
    rooms = {**(last if beside else {}), **{n: {**r, **mark[n]} for n, r in got.items()}}
    text, short = table(place, rooms, said, last)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(rooms))
    f.with_suffix(".md").write_text(text)
    return text, short, f


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
