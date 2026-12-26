"""The lights a kit built into its rooms, placed as Skyrim lights a room of its kind.

    python -m tools.places.kit_lights <place> [--rooms A,B] [--write]     (the intake runs it for each room it takes in)
    python -m tools.places.kit_lights <place> --outside [--write]         (its lanterns and windows outdoors)
    python -m tools.places.kit_lights <place> --windows --window <glass> [--write]     (its windows alone: a light kit)

A kit room's room.json gives each light it was drawn by: daylight at a window, a lamp, a fire. Each becomes a light of
Skyrim's own Solitude and Whiterun houses, the pair of kinds measured there most often at a window, a candle and a hearth
(134 rooms of the five walled towns: 12 lights a room in the middle, 62 at most). Lights of one kind closer than 2.2 m are
one. Fires and lamps go in first, then windows, brightest first, and none where a spot of the room would be reached by more
than six, or by more than four before a window's: the furnishing brings its own candles. A light the room already has
within 0.8 m stands for the kit's. A window's light goes with the sun: 130 of the 138 `WRWindowFill` in Skyrim.esm take
their strength from its region of sunlight by the hour, and 472 other lights from the white one (full at noon, a dim blue
at night); a daylight without one shines at midnight.

Outside, every pane of lantern glass in a placed piece shines by itself, and Solitude's street light stands at the glass
itself (radius 512; 29 of its 30 street lights take their strength by the hour from Skyrim's street light region, as these
do) at as many lanterns as can have one with no two nearer than Solitude's nearest, 588 units: two lamps side by side burn
the wall between them white, and a street's joined model is lit by every lamp that touches it. The check fails on a
lantern whose glass is dark, or that has no light within that reach.

A house's window glows by night and is dark by day (a light kit's, which come glowing, too): its glass glows as strongly as the region its reference names says for
the hour, and Solitude's houses (SHouseForSale, SBluePalaceEntrance, SCastle) name the region of `INSIDE`. What the day shines
through from above (a great leaf seen from below) goes the other way, with `--sun`: it names the white sunlight's region."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

from tools.places.kit_intake import ROOT, UNITS, room_dir

# kind -> (Skyrim's light, its radius in units)
BASES = {"fire": ("Skyrim.esm:0CD065", 256), "lamp": ("Skyrim.esm:03611F", 256), "warm": ("Skyrim.esm:057A43", 224),
         "cool": ("Skyrim.esm:0B9522", 200)}
SUN = {"warm": "Skyrim.esm:075492", "cool": "Skyrim.esm:07548E"}      # FXLightRegionSunlightWhite, FXLightRegionSunlight
MOST, WINDOWS, APART, SAME = 6, 4, 2.2, .8


def read(rec: dict) -> list[tuple[str, np.ndarray, float]]:
    """(kind, where in metres, strength) of each light of a room.json, the first kit's form or the light kit's."""
    out = []
    for x in rec.get("lights") or []:
        at, colour = x.get("at") or x["position"], x.get("colour") or x["color"]
        day = x["kind"] == "daylight" if "kind" in x else bool(np.any(x.get("direction") or 0)) or colour[2] >= colour[0]
        if day:
            kind = "warm" if colour[0] > colour[2] else "cool"
        else:
            kind = "fire" if x.get("kind") == "fire" or colour[1] < .45 else "lamp"
        out.append((kind, np.array(at, float), float(x.get("strength") or x.get("watts") or 1)))
    return out


def chosen(lights: list, held: list | None = None) -> list[tuple[str, np.ndarray]]:
    """The lights that go in, given those already there [(where in metres, radius in metres)]."""
    held = list(held or [])
    if not lights:
        return []
    P = np.array([p for _, p, _ in lights])
    axes = [np.arange(a, b + .7, .7) for a, b in zip(P.min(0) - 2, P.max(0) + 2)]
    spots = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    reach = np.zeros(len(spots), int)
    for p, r in held:
        reach += np.linalg.norm(spots - p, axis=1) <= r
    out: list = []
    for kind, p, _ in sorted(lights, key=lambda x: (["fire", "lamp", "warm", "cool"].index(x[0]), -x[2], *x[1])):
        day = kind in ("warm", "cool")
        near = [q for k, q in out if (k in ("warm", "cool")) == day and np.linalg.norm(p - q) < APART]
        if near or any(np.linalg.norm(p - q) < SAME for q, _ in held):
            continue
        hit = np.linalg.norm(spots - p, axis=1) <= BASES[kind][1] / UNITS
        if (reach[hit] >= (WINDOWS if day else MOST)).any():
            continue
        reach += hit
        out.append((kind, p))
    return out


def rows(rec: dict, place: str, space: str, there: list[dict], radius=lambda base: None) -> list[dict]:
    from tools.places.draft.io import mint
    held = [(np.array(r["pos"]) / UNITS, (radius(r["base"]) or 256) / UNITS) for r in there
            if r.get("kind") == "light" and not r.get("removed") and not (r.get("kit") or {}).get("light")]
    return [{"id": mint(place, "kit-light", space, str(i)), "edid": None, "base": BASES[kind][0], "kind": "light",
             "pos": [round(float(v) * UNITS, 2) for v in p], "rot": [0, 0, 0], "scale": 1, "layer": "place", "flags": [],
             "seat": {"mode": "free"}, "kit": {"room": rec["shell"], "light": kind}, **({"emittance": SUN[kind]} if kind in SUN else {})}
            for i, (kind, p) in enumerate(chosen(read(rec), held))]


GLASS = "amber"            # the picture a kit's lantern glass wears; a kit with another says so with --glass
STREET = {"base": "Skyrim.esm:0B735D", "emittance": "Skyrim.esm:08282B"}   # SLightCandleStreet01, by the street lights' region

WINDOW = "quarry"          # the picture a kit's house windows wear (--window)
# namespace -> (its lanterns' glass or None, its windows' glass): what glows by night in each kit, by its texture's or its shape's name
NIGHT = {"gideon": (GLASS, WINDOW), "tsonac": (None, "glow"), "thorn": (None, "paneglass"), "thornmoth": (None, "openings")}
EVER = "ARGYsa"                   # Ysan's lamps wear Tsonac's glass and burn at every hour
INSIDE = "Skyrim.esm:05ED99"   # FXLightRegionInvertWindowSolitude: nothing by day, full by night


NEAREST = 588.0            # units between two of Solitude's 28 street lights, the least; the middle is 1,808


def spread(rows: list[dict]) -> list[dict]:
    """As many of these lamps as can stand with none nearer than NEAREST to another, the least crowded first."""
    if not rows:
        return []
    P = np.array([r["pos"] for r in rows], float)
    near = np.linalg.norm(P[:, None] - P[None], axis=2) < NEAREST
    left, out = np.ones(len(rows), bool), []
    while left.any():
        crowd = np.where(left, (near & left).sum(1), len(rows) + 1)
        i = int(np.argmin(crowd))
        out.append(rows[i])
        left &= ~near[i]
    return out


def panes(model: Path, glass: str) -> list[np.ndarray]:
    """The middle of each lantern's glass in a model, metres: panes within 0.7 m of each other are one lantern."""
    from scipy.cluster.hierarchy import fcluster, linkage

    from tools.kits.economy import blocks as K
    got = [np.concatenate([P[i] for _, P, _, i in [v]]) for t, v in K.shapes(model).items() if Path(t).stem.lower() == glass]
    if not got:
        return []
    C = np.unique(np.concatenate(got).mean(1).round(2), axis=0)
    k = fcluster(linkage(C, "single"), .7, "distance") if len(C) > 1 else np.ones(1, int)
    return [(C[k == i].min(0) + C[k == i].max(0)) / 2 for i in np.unique(k)]


def windows(place: str, glass: str = WINDOW, write: bool = False, hour: str = INSIDE) -> int:
    """Each placed piece with house windows made to glow by night (or, by `hour`, whatever the day shines through).
    Returns the pieces whose glow does not follow the hour."""
    from tools.kits.economy import blocks as K
    from tools.kits.economy import nifs, textures
    from tools.places.hands import write_rows
    from tools.places.kit_intake import load
    f = ROOT / "newworld" / "places" / place / "spaces" / "exterior" / "refs.jsonl"
    rows, table = [json.loads(line) for line in f.read_text().splitlines() if line.strip()], load()
    ours = {r["id"]: K.model_file(r, table) for r in K.rows_of(place)}
    models = sorted({m for m in ours.values() if glass.encode() in m.read_bytes().lower()})
    has = dict(zip(models, nifs.nights(models, glass)))      # 0 no such glass, 1 dark or lit at every hour, 2 by the hour
    dark = [m for m, h in has.items() if h == 1]
    owed = [r for r in rows if has.get(ours.get(r["id"])) and r.get("emittance") != hour]
    if write:
        for d in {next(p for p in m.parents if p.name == "meshes").parent / "textures" for m in dark}:
            for t in d.rglob(f"{glass}.dds"):
                if not t.with_name(f"{glass}_g.dds").exists():      # a light kit brings its own
                    textures.night(t, t.with_name(f"{glass}_g.dds"))
        nifs.write_glow(dark, glass, window=True)
        for r in owed:
            r["emittance"] = hour
        write_rows(f, rows)
        dark, owed = [m for m, h in zip(dark, nifs.nights(dark, glass)) if h != 2], []
    print(f"{place}: {sum(bool(has.get(m)) for m in ours.values())} pieces with windows, in {sum(map(bool, has.values()))} models; "
          f"{len(dark)} models whose windows stay dark at night, {len(owed)} pieces that take no hour")
    return len(dark) + len(owed)


def glows(model: Path, glass: str) -> bool:
    """Whether the glass wears a picture to glow by: its file named twice in the model, as picture and as glow map,
    or a glow map of its own beside it (`<glass>_g`, a light kit's)."""
    b = model.read_bytes().lower()
    return b.count(f"\\{glass}.dds".encode()) >= 2 or f"\\{glass}_g.dds".encode() in b


def unlit(models: list[Path], namespace: str) -> tuple[list[Path], list[Path]]:
    """Of these models of a kit: those whose lantern glass is dark, and those whose window glass does not follow the hour."""
    from tools.kits.economy import nifs
    lamp, pane = NIGHT.get(namespace, (None, None))
    models = [m for m in models if not m.name.startswith(EVER)]
    text = {m: m.read_bytes().lower() for m in models} if lamp or pane else {}
    held = [m for m, b in text.items() if pane and pane.encode() in b]
    return ([m for m, b in text.items() if lamp and f"\\{lamp}.dds".encode() in b and not glows(m, lamp)],
            [m for m, h in zip(held, nifs.nights(held, pane)) if h == 1])


def relit(derived: Path, namespace: str) -> int:
    """Every model of a kit that stands in some place, in a folder of made models, given its glow: the last step of
    whatever writes them (kit_intake `data`, `changed`, `swap`), since a model comes from its kit dark. How many were dark.
    A lamp glows wherever it stands, a hall's hanging bowls too; a window by night only outdoors, since a room's own
    windows have the room's light."""
    from tools.kits.economy import nifs, textures
    from tools.places.kit_intake import load
    root, table = derived / f"argonia-{namespace}", load()
    from tools.places import variant
    out: dict[str, bool] = {}                  # each base that stands somewhere: whether it stands outdoors
    for f in (f for d in variant.place_folders() for f in d.glob("spaces/*/refs.jsonl")):
        for m in re.finditer(r'"base": ?"([^"]+)"', f.read_text()):
            out[m[1]] = out.get(m[1], False) or f.parent.name == "exterior"
    near = {m: out[b] for b in sorted(out.keys() & table.keys())
            if table[b]["namespace"] == namespace and (m := root / "meshes" / table[b]["model"]).is_file()}
    lamps, _ = unlit(list(near), namespace)
    _, panes_ = unlit([m for m, outdoors in near.items() if outdoors], namespace)
    lamp, pane = NIGHT.get(namespace, (None, None))
    if panes_:
        for t in (root / "textures").rglob(f"{pane}.dds"):
            if not t.with_name(f"{pane}_g.dds").exists():
                textures.night(t, t.with_name(f"{pane}_g.dds"))
        nifs.write_glow(panes_, pane, window=True)
    if lamps:
        nifs.write_glow(lamps, lamp)
    return len(lamps) + len(panes_)


def dark(rows: list[dict], rooms: list[dict] = ()) -> list[str]:
    """The fault of the draft check: a kit's placed models whose lanterns (outdoors and in its rooms) or windows
    (outdoors) stay dark at night."""
    from tools.kits.economy import blocks as K
    from tools.places.kit_intake import load
    table, by = load(), {}
    outdoors = {r.get("base") for r in rows}
    windowed = set()
    for r in [*rows, *rooms]:
        t = table.get(r.get("base"))
        if t and t.get("namespace") in NIGHT and not r.get("removed") and (m := K.model_file(r, table)).is_file():
            by.setdefault(t["namespace"], set()).add(m)
            if r["base"] in outdoors:
                windowed.add(m)
    out = []
    for ns, models in sorted(by.items()):
        lamps, panes_ = unlit(sorted(models), ns)
        panes_ = [m for m in panes_ if m in windowed]
        if lamps or panes_:
            out.append(f"{len(lamps)} lantern models and {len(panes_)} window models of the kit {ns} are dark at night, {(lamps + panes_)[0].stem} the first "
                       f"(python -m tools.places.kit_lights <place> --relight {ns}, then the street blocks again, skill place-kit-finish, The streets joined)")
    return out


def outside(place: str, glass: str = GLASS, write: bool = False) -> int:
    """Each lantern of the place outdoors given its light and its shine. Returns the lanterns left dark."""
    from tools.kits.economy import blocks as K
    from tools.kits.economy import nifs
    from tools.places.draft.io import mint
    from tools.places.hands import write_rows
    from tools.places.kit_intake import load
    f = ROOT / "newworld" / "places" / place / "spaces" / "exterior" / "refs.jsonl"
    rows, table = [json.loads(line) for line in f.read_text().splitlines() if line.strip()], load()
    lamps, seen, new = {r["id"]: r for r in K.rows_of(place)}, {}, []
    for r in lamps.values():
        m = K.model_file(r, table)
        if m not in seen:
            seen[m] = panes(m, glass)
        for i, p in enumerate(seen[m]):
            at = K.turn(*r["rot"]) @ (p * r["scale"]) * UNITS + r["pos"]
            new.append({"id": mint(place, "kit-lantern", r["id"], str(i)), "edid": None, "base": STREET["base"], "kind": "light",
                        "pos": [round(float(v), 2) for v in at], "rot": [0, 0, 0], "scale": 1, "layer": "place", "flags": [],
                        "emittance": STREET["emittance"], "seat": {"mode": "on", "on": r["id"], "dz": round(float(at[2] - r["pos"][2]), 1)},
                        "kit": {"light": "lantern"}})
    every, new = new, spread(new)
    old = [r for r in rows if r.get("kind") == "light" and ((r.get("seat") or {}).get("on") in lamps or (r.get("kit") or {}).get("light"))]
    dark = [m for m, p in seen.items() if p and not glows(m, glass)]
    lit = np.array([r["pos"] for r in old if r["base"] == STREET["base"]], float).reshape(-1, 3)
    bare = [r for r in every if not len(lit) or np.linalg.norm(lit - r["pos"], axis=1).min() > NEAREST]
    close = len(lit) - len(spread([r for r in old if r["base"] == STREET["base"]]))
    if write:
        nifs.write_glow(dark, glass)
        gone = {r["id"] for r in old}
        write_rows(f, [r for r in rows if r["id"] not in gone] + new)
        dark, bare, close = [m for m in dark if not glows(m, glass)], [], 0
    print(f"{place}: {len(every)} lanterns, {len(new)} with a light, in {sum(bool(p) for p in seen.values())} models; {len(old)} lights stood at them; "
          f"{len(dark)} models whose glass is dark, {len(bare)} lanterns far from any light, {close} lights too near another")
    return len(dark) + len(bare) + close


def main(argv: list[str] | None = None) -> int:
    from tools.places.hands import write_rows
    a = argparse.ArgumentParser(prog="python -m tools.places.kit_lights", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("place")
    a.add_argument("--rooms")
    a.add_argument("--write", action="store_true")
    a.add_argument("--outside", action="store_true")
    a.add_argument("--relight", metavar="KIT", help="every made model of this kit given its glow by night")
    a.add_argument("--glass", default=GLASS)
    a.add_argument("--window", default=WINDOW)
    a.add_argument("--windows", action="store_true", help="its windows alone: a light kit's lamps are lit by its fires")
    a.add_argument("--sun", action="store_true", help="with --windows: the picture is what the day shines through (a leaf's under side), full at noon and dark at night")
    q = a.parse_args(argv)
    if q.relight:
        from tools.places.assets.resolve import to_write
        from tools.places.kit_intake import DERIVED
        to_write(DERIVED)
        print(f"{relit(DERIVED, q.relight)} models of {q.relight} were dark by night and glow now")
        return 0
    if q.windows:
        return bool(windows(q.place, q.window, q.write, SUN["warm"] if q.sun else INSIDE))
    if q.outside:
        return bool(outside(q.place, q.glass, q.write) + windows(q.place, q.window, q.write))
    f = ROOT / "out" / "places" / "catalogue" / "lights.jsonl"
    size = {r["key"]: r["light"].get("radius") for r in map(json.loads, f.read_text().splitlines())} if f.exists() else {}
    dark, total = [], 0
    for d in sorted((ROOT / "newworld" / "places" / q.place / "spaces").iterdir()):
        room = room_dir(q.place, d.name) if d.name != "exterior" and (not q.rooms or d.name in q.rooms.split(",")) else None
        if room is None:
            continue
        there = [json.loads(line) for line in (d / "refs.jsonl").read_text().splitlines() if line.strip()]
        rec = json.loads((Path(room) / "room.json").read_text())
        new = rows(rec, q.place, d.name, there, size.get)
        rest = [r for r in there if not (r.get("kit") or {}).get("light")]
        lit = len(new) + sum(r.get("kind") == "light" for r in rest)
        total += len(new)
        print(f"{d.name:28} kit {len(rec.get('lights') or []):3}  placed {len(new):3}  in the room {lit:3}")
        if not lit:
            dark.append(d.name)
        if q.write:
            write_rows(d / "refs.jsonl", rest + new)
    print(f"{total} lights" + ("" if q.write else " (nothing written)") + (f"; no light at all: {', '.join(dark)}" if dark else ""))
    return bool(dark)


if __name__ == "__main__":
    raise SystemExit(main())
