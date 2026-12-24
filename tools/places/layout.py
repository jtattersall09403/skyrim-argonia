"""`python -m tools.places layout`: a room's things placed the way the owner's city kit places its own parts.

The kit gets a part right the first time because it knows its space before it puts anything there. Each part has
measured coordinates in a local frame under its parent's (a bay on its wall, the stair at its datum), sockets where
others join it, and reserves with their access for what is not yet chosen; the makers wrote down what each part is
for and what it stands beside. Where stock is chosen for a slot, the candidates are listed, filtered by the measured
room, and the best margin is taken, within a bounded adjustment. The whole assembly is then checked at once, and a
correction is written back into the generator, never onto the built room. This verb does the same for furniture and
every other thing, in a room the kit built or any other room: the room's free space is measured first from its real
triangles, each thing is given a relation to a face, a reserve or another thing, its place is found in that free
space where the real triangles of the two meet, and the whole room is judged at once with the kit's own code. Each
thing comes back with one result (PLACED, UNSATISFIED, OPTIONAL_OMITTED, UNSUPPORTED, INVALID_INPUT,
INTERNAL_ERROR) and the reasons for it by code; only a placed thing is written.

    layout plan  <place> <room> [--out DIR]                 the room measured: DIR/plan.png, the kit's reserves
    layout check <place> <room> <layout.json> [--out DIR]   every thing placed and the room judged; DIR gets
                                                            solved.json, plan.png and ops.json (one studio stroke)

A layout is {"things": [...], "keep_free": [{"name", "at": [x, y, z]}], "name": its own name where a room has more
than one, "replaces": [ids of standing pieces it takes out of the room, a bedroll where its bed goes]}. A layout owns
the pieces it wrote, marked with its name, and no others; it is checked against this checkout's look session as it
stands, and its strokes are for that session. A plan writes nothing. A thing is a held piece (`base`), its role, why
it is there, and exactly one relation; it never carries a position:

    {"id": "cupboard", "base": "Skyrim.esm:024CA4", "walls": {"e": 0}, "near": "arrival", "users": ["front"]}
    {"id": "barrel",   "base": "...", "walls": {"n": 0, "w": 0}}                       a corner
    {"id": "table",    "base": "...", "walls": {"n": 0}, "near": "check:landing0", "run": "centre"}
    {"id": "chair",    "base": "...", "at": {"of": "table", "side": "s"}}              drawn in to the table
    {"id": "plate",    "base": "...", "on": "table", "before": "chair"}               laid before its sitter
    {"id": "bowl",     "base": "...", "on": "table", "where": [0.7, 0.6]}             across its top
    {"id": "bed",      "base": "...", "fills": "berth"}                               the kit's own reserve
    {"id": "bed",      "base": "...", "walls": {"w6": 0}, "near": "kit:bedroll", "takes": "bedroll"}   that reserve's
                                                        use taken to a wall: the reserve is no longer kept empty
    {"id": "stool",    "base": "...", "from": {"of": "kit:baking station", "d": [0.6, 0]}}
    {"id": "braid",    "base": "...", "hung": {"wall": "n", "height": 1.6}, "near": "kit:baking station"}
    {"id": "pot",      "base": "...", "on": "room", "near": "kit:hearth", "d": [0.3, 0], "height": 0.5}   a built top

`walls`: n, e, s or w and how far off it (0 is touching); one wall takes the free run for the thing's own shape
nearest the datum `near` (or the middle of that run, `run: centre`); two walls is the corner, reached from `near`.
The room is surveyed first: every standing wall face a thing can be backed to (an alcove's back and returns, a
chimney breast's cheeks, a partition's two sides, a stair's enclosure), read from the real triangles, named w1,
w2, ... per floor, listed by `layout plan` with its ends, length and the way it looks, and drawn on the plan. A
face's name serves in `walls` and `hung` (the thing stands within that face's own length, or is refused) and as a
datum (the middle of the face, at its foot; `d` runs from there). A maker's member is dropped by its editor id
(every one of that kind) or by its own id (`table.3`, as the check lists it); n, e, s, w stay as the outer wall on that side.
Outdoors a thing stands where the kit itself would stand one. At a kit-built place the kit's own survey is read
(layout_site.py): what its ground dressing keeps free (each street's cartway, each walk, each space's arrival, each
door's ground, its fonts, seats, drains, gullies, covers and hatches, with the clearance it keeps round each) is
kept free of every floor thing's real outline, and a floor thing beds only on a yard's or court's own paving, a
quay apron or open ground, found by rays down from its real outline: never on a lane piece (one street's whole
section: its cartway, kerbs and the raised pavement out to the house fronts), a stoop, a stair, a walk, a bridge, a
door's flags or a cover. The pitches the kit reserved for a stall, a cart or a table are listed by `layout plan`
as reserves (`fills`, or the datum kit:<role>; one the kit set on a pavement is said so and is not for use), its named spaces as zone:<name>, and all are drawn on the plan. At
any other place the pieces named as a way (lane, road, kerb, bridge, stoop, stair) are kept free the same way.
`on_ways: [ids]` in the layout file lets a named thing stand there where the plan truly has it (a stall on a closed
lane, cargo on a deck).
`wall` in place of a name is the standing wall nearest the datum, at whatever angle it runs. `hung` is a
thing on a wall at a height over the datum's floor. `on: room` is a top the room itself has (a counter, a kerb, a
sill) under the datum plus `d`, the highest below `height`. `where` runs across the supporter as it stands in the
room; `where_own` across the supporter's own top, as makers' members are given. An `at` thing that cannot stand
within `tolerance` (0.3 m) of its neighbour is refused. `layout plan` prints every datum with its place.
`near` and `from` take a datum: arrival, centre, check:<name>, kit:<role>, view:<name> or a thing's id. `facing`
(n, e, s, w or a thing's id) turns its front; a wall thing faces off its wall and an `at` thing faces its neighbour
unless said. `users`: where each person using it stands (front, or a side), kept free. The kit's reserves, arrival,
check points, routes and viewing spots are kept free without being asked.

Nothing is written to the place: `ops.json` goes in by `python -m tools.places look <place> in <room> op
<DIR>/ops.json` and is looked at before it is committed.
"""
from __future__ import annotations

import hashlib
import json
import re
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UNITS = 70.0
KIT_SIDE = Path(__file__).with_name("layout_kit.py")
RELATIONS = ("fills", "walls", "at", "on", "from", "hung")


def kit_python() -> tuple[Path, Path]:
    """A kit work folder holding the kit's code, and the kit's own python."""
    from tools.places import kit_intake
    py = kit_intake.KIT_REPO / ".venv/bin/python"
    work = next((d for d in sorted((kit_intake.KIT_REPO / "work").glob("*")) if (d / "src/clearance.py").exists()), None)
    if not py.exists() or work is None:
        raise SystemExit(f"layout: the kit is not staged on this machine ({kit_intake.KIT_REPO}: its .venv and "
                         "a work/<City>/src)")
    return work, py


def kit_work(place: str, room: str) -> tuple[Path | None, Path]:
    """The kit's work folder of a kit-built room (None for any other room) and the kit's python."""
    from tools.places import kit_intake
    rd = kit_intake.room_dir(place, room)
    work, py = kit_python()
    return (rd.parents[2] if rd is not None else None), py


OURS = re.compile(r"^LAY[0-9A-F]{10}PLACE$")
# the kit's pieces a person or a cart goes along: a lane is its carriageway, kerbs and pavements in one piece
WAYS = re.compile(r"(Lane|Road|Street|Kerb|Footway|Pavement|Promenade|Causeway|Viaduct|Bridge|Stoop|Stair|Steps|Ramp)", re.I)
# a yard patch is a court's or yard's own paving and an apron the quay's: beds for a thing of ours, with open earth. A
# lane patch is one street's whole section as kits/core/lanes.install lays it (the crown, the strip of small setts and
# the raised pavement beyond, out to the house fronts): the kit beds its own drains and pitches on it; the owner keeps
# it free (2026-12-20: "don't block the pavement/sidewalk")
BEDS = re.compile(r"^(Yard[WE]\d|Apron|PavementBed|ReedCourt|Bank|HutPacking)")
STREET = re.compile(r"^Lane[WE]\d")


def kit_site(place: str) -> dict | None:
    """A kit-built place's own survey: its kit work folder, where its metres start in the world and the prefix of
    its pieces' names. None for any other place."""
    from tools.places import kit_intake
    meta = json.loads((ROOT / "newworld" / "places" / place / "place.json").read_text())
    kit = meta.get("kit") or {}
    if not kit:
        return None
    ns = str(kit.get("namespace") or place)
    site = {"prefix": "ARG" + ns[:3].capitalize(), "dir": None, "project": None}
    work = kit_intake.KIT_REPO / "work" / ns.capitalize()
    reg = work / "ProjectDraft" / "registration.json"
    if reg.exists() and all((work / f).exists() for f in ("survey/ground-dressing.json", "survey/spaces.json",
                                                          "survey/district.json", "atlas/city.json")):
        row = next((v for v in json.loads(reg.read_text()).values() if v.get("id") == place), None)
        if row:        # a survey may hold several places in one measure: where its zero fell when this one was set down
            built = [*(row.get("built") or [0, 0]), 0.0][:3]
            site.update(dir=str(work), project=[float(v) - 70.0 * b for v, b in zip(row.get("built_world") or row["project"], built)])
    return site


def bed_name(p: dict, site: dict | None) -> str | None:
    """What a floor thing would be standing on if it stood on this piece, where that is kept free: None for a bed."""
    stem = str(p["model"]).replace("\\", "/").split("/")[-1].rsplit(".", 1)[0]
    if site is not None:
        if not stem.startswith(site["prefix"]):
            return None
        role = stem[len(site["prefix"]):]
        if BEDS.search(role):
            return None
        return f"street with its pavement ({role})" if STREET.search(role) else role
    return stem if WAYS.search(str(p.get("edid") or "") + " " + stem) else None


def ground_tris(ground, box, step: float = 64.0):
    """The land inside the box as triangles in units, a vertex every `step`."""
    import numpy as np
    x0, y0, x1, y1 = box
    xs, ys = np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step)
    H = np.array([[ground.height(float(x), float(y)) or np.nan for x in xs] for y in ys], float)
    out = []
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            q = [(xs[i], ys[j], H[j, i]), (xs[i + 1], ys[j], H[j, i + 1]), (xs[i + 1], ys[j + 1], H[j + 1, i + 1]),
                 (xs[i], ys[j + 1], H[j + 1, i])]
            if not np.isnan([v[2] for v in q]).any():
                out += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return np.asarray(out, float).reshape(-1, 3, 3)


def session_ops(place: str) -> list[dict]:
    """The strokes of this checkout's look session: a layout is checked against the scene its strokes will be applied
    to, which is the place files with the session's strokes on them."""
    from tools.places.look.daemon import flat, load_session
    return flat(load_session(place)["strokes"])


def owned(refs: list[dict], owner: str, named: bool, ids: set[str], box=None) -> list[dict]:
    """The earlier pieces that are this layout's own to replace. A piece a layout wrote is marked with the layout's
    name and is that layout's alone, wherever it stands; a piece this run writes again is its own. An unmarked piece
    (written before pieces were marked) is the room's unnamed layout's, outdoors where it stands in the layout's
    box. No other layout's piece and no hand-placed piece is ever touched."""
    out = []
    for r in refs:
        rid = r["id"].split(".")[-1]
        if not OURS.search(rid) or r.get("removed"):
            continue
        if r.get("layout") is not None:
            mine = r["layout"] == owner
        elif rid in ids:
            mine = True
        else:
            mine = not named and (box is None or (box[0] <= r["pos"][0] <= box[2] and box[1] <= r["pos"][1] <= box[3]))
        if mine or rid in ids:
            out.append(r)
    return out


def height_at(ground, origin, p) -> float:
    """The height of a layout file's point: its own where it gives one, else the land's there, else the origin's."""
    if len(p) > 2:
        return p[2]
    z = ground(p[0], p[1]) if ground else None
    return origin[2] if z is None else z


def standing(place: str, room: str, own: set[str], kit: bool, ops=None, box=None, site=None, owner=None,
             named: bool = False, replaces=()):
    """What already stands in the room, as triangles in metres: every piece of our scene but the layout's own from an
    earlier run, soft things (a rug is walked on) and, in a kit room, the pieces the kit's intake wrote (the kit's
    baked triangles are read for those). Also where the room's doors land a person, in metres, and every piece whose
    shape could not be read."""
    import numpy as np

    from tools.places import interiors
    from tools.places.look import outline
    from tools.places.look.scene import Scene
    sc = Scene(place, ops or None, space=room)
    out, named = [], []   # named: for each run of triangles, what it is where a thing may not bed on it
    built = []            # for each run, whether it is the room's architecture (its wall faces are surveyed from that)
    refs = sc.refs if isinstance(sc.refs, dict) else {r["id"]: r for r in sc.refs}
    # this layout's earlier pieces: a layout owns its own output and a new run replaces it; every other piece stands
    old = owned(list(refs.values()), owner or room, named, own, box)
    # and the pieces the layout says it replaces (a bedroll where its bed goes), by their ids
    want = set(replaces)
    more = [r for r in refs.values() if (r["id"] in want or r["id"].split(".")[-1] in want) and not r.get("removed")
            and r not in old]
    if len(more) < len(want - {r["id"] for r in old} - {r["id"].split(".")[-1] for r in old}):
        have = {r["id"] for r in more} | {r["id"].split(".")[-1] for r in more}
        raise SystemExit(f"layout: replaces {sorted(want - have)}: no such piece stands in {room}")
    old = old + more
    gone = {r["id"] for r in old}
    unread, said = [], []
    origin = np.zeros(3)
    if box is not None:   # outdoors: what stands in and about the box, and the land under it, about the box's middle
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        z0 = sc.ground.height(cx, cy)
        origin = np.array([cx, cy, 0.0 if z0 is None else z0])
        wide = (box[0] - 600, box[1] - 600, box[2] + 600, box[3] + 600)
        out.append((ground_tris(sc.ground, wide) - origin) / UNITS)
        named.append(None)
        said.append("the land")
    for p in sc.pieces + (list(sc.world) if box is not None else []):   # outdoors the world's trees and rocks too
        if box is not None:
            M0 = np.asarray(p["m"], float) if p.get("m") is not None else None
            if M0 is None or not (wide[0] <= M0[0, 3] <= wide[2] and wide[1] <= M0[1, 3] <= wide[3]):
                continue
        if p["id"] in gone or p["id"] in own or p["id"].split(".")[-1] in own or not p.get("model") \
                or interiors.soft(p) or bodiless(p):
            continue
        if kit and (p.get("kit") or (refs.get(p["id"]) or {}).get("kit")):   # the kit's own, read from its bake
            continue
        t = outline.model_tris(p["model"])
        if t is None or not len(t):
            unread.append(f"{p['id']} ({p['model']})")
            continue
        M = np.asarray(p["m"], float)
        out.append((((np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) - origin) / UNITS)
                   .reshape(-1, 3, 3))
        named.append(bed_name(p, site) if box is not None else None)
        built.append(architecture(p, out[-1]))
        said.append(f"{p['id']} ({p.get('edid') or p.get('base')})")
    arrivals = [[(v - o) / UNITS for v, o in zip(pos[:3], origin)] for pos, _ in interiors._arrivals(sc)
                if box is None or (box[0] <= pos[0] <= box[2] and box[1] <= pos[1] <= box[3])]
    ground = (lambda x, y: sc.ground.height(x, y)) if box is not None else None
    n_shell = None
    if box is None and out:   # indoors the architecture is handed over first, then what stands in it
        order = sorted(range(len(out)), key=lambda i: not built[i])
        out, named, said = [out[i] for i in order], [named[i] for i in order], [said[i] for i in order]
        n_shell = sum(len(out[k]) for k, i in enumerate(order) if built[i])
    names = sorted({n for n in named if n})
    label = np.concatenate([np.full(len(t), names.index(n) + 1 if n else 0, np.int32) for t, n in zip(out, named)]) \
        if out else np.zeros(0, np.int32)
    obj = np.concatenate([np.full(len(t), k, np.int32) for k, t in enumerate(out)]) if out else np.zeros(0, np.int32)
    return ((np.concatenate(out) if out else np.zeros((0, 3, 3))), arrivals, old, origin, ground,
            (label, names, n_shell, obj, said), unread)


def bodiless(p: dict) -> bool:
    """Mist, a beam of smoke, a glow: sheets of light a person and a chair stand in. A fire's own effect is not one:
    its logs and coals lie on the floor and nothing is set in them."""
    from tools.places.look import geom
    return geom.effect(p) and not geom.FIRE_HOLDS_NOT.search(f"{p.get('edid') or ''} {p.get('model') or ''}")


def architecture(p: dict, tris) -> bool:
    """Whether a piece is the room itself (a wall, a floor, a stair, a pillar) and not a thing standing in it: the
    one rule the furniture kit reads makers' rooms by (its SHELL names and sizes), on the piece's real reach."""
    from tools.places import furniture_kit
    P = tris.reshape(-1, 3)
    e = P.max(0) - P.min(0)
    if max(e[0], e[1]) > 4.5 or e[2] > 3.4:
        return True
    return p.get("kind") in ("static", "building", "other") and bool(furniture_kit.SHELL.search(p.get("edid") or ""))


def measure(base: str) -> dict:
    """A base's real triangles in its own frame, and their reach: lo and hi in game units."""
    import numpy as np

    from tools.places.draft_bundle import catalogue
    from tools.places.look import outline
    row = catalogue().get(base)
    if row is None:
        raise SystemExit(f"layout: {base} is no base the catalogue holds; give its form key (Plugin.esp:XXXXXX)")
    t = outline.model_tris(row.get("model"))
    if t is None or not len(t):
        raise SystemExit(f"layout: {base} ({row.get('edid')}) has no model this machine can read; choose another")
    P = np.asarray(t, float).reshape(-1, 3)
    return {"edid": row.get("edid"), "kind": row.get("kind"), "model": row.get("model"), "tris": np.asarray(t, float),
            "lo": P.min(0), "hi": P.max(0)}


def to_thing(t: dict) -> dict:
    """A thing as the kit side reads it: its relation and words passed through, a position never."""
    if "pos" in t or ("at" in t and not isinstance(t["at"], dict)):
        raise SystemExit(f"layout: {t.get('id')} gives a position; a thing is placed by a relation "
                         f"({', '.join(RELATIONS)}), and the tool computes where the real faces meet")
    if not any(t.get(k) for k in RELATIONS):
        raise SystemExit(f"layout: {t.get('id')} has no relation ({', '.join(RELATIONS)})")
    if not t.get("base") and not t.get("extent"):
        raise SystemExit(f"layout: {t.get('id')} needs a base (or an extent [w, d, h] while no piece is chosen)")
    keep = ("id", "role", "fills", "takes", "turn", "walls", "near", "run", "at", "on", "where", "before", "inset", "along",
            "from", "facing", "front", "yaw", "users", "extent", "z", "where_own", "turn_own", "up", "loose", "backing", "optional", "hung", "d", "height", "tolerance")
    return {k: t[k] for k in keep if t.get(k) is not None}


def expand(things: list[dict]) -> tuple[list[dict], list[str]]:
    """Each thing that is `like` a maker's arrangement (furniture_kit) becomes that arrangement: the thing is its
    anchor, placed by the thing's own relation, and every member the maker set at it and on it follows by the
    maker's own relation to the anchor (which side, how far along and out, where across its top, on which board,
    turned how). `swap` gives a held piece for a maker's piece by its editor id; a member we do not hold, or a
    Nordic one with no swap, is left out and said. The group is placed and moved as one."""
    from tools.places import furniture_kit
    from tools.places.draft_bundle import catalogue
    cat = catalogue()
    out, left = [], []
    for t in things:
        out.append({k: v for k, v in t.items() if k not in ("like", "swap", "drop", "most")})
        if not t.get("like"):
            continue
        a = furniture_kit.arrangement(t["like"])
        swap, drop = t.get("swap") or {}, set(t.get("drop") or [])
        if not t.get("base"):
            out[-1]["base"] = swap.get(a["anchor"]["edid"]) or a["anchor"]["base"]
        walls_at = list((a["anchor"].get("backed") or {}))
        if not t.get("front") and len(walls_at) == 1:   # turned to the wall as its maker turned it
            out[-1]["front"] = {"-y": "+y", "+y": "-y", "-x": "+x", "+x": "-x"}[walls_at[0]]

        def held(m, t=t, swap=swap, drop=drop):
            if m["edid"] in drop:
                return None
            base = swap.get(m["edid"]) or m["base"]
            row = cat.get(base)
            if row is None or (row.get("nordic") and m["edid"] not in swap):
                left.append(f"{t['id']}: {m['edid']} left out ({'not held' if row is None else 'Nordic, no swap given'})")
                return None
            return base
        why = t.get("why") or t.get("role") or t["id"]
        n = 0

        def ons(rows, on_id, most):
            nonlocal n
            for m in rows[:most]:
                base = held(m)
                if base:
                    n += 1
                    out.append({"id": f"{t['id']}.{n}", "role": m["edid"], "base": base, "on": on_id,
                                "where_own": [m["u"], m["v"]], "up": m["up"], "turn_own": m["turn"], "optional": True,
                                "why": f"{why}: laid as its maker laid it"})
        for m in a["at"]:
            base = held(m)
            if not base:
                continue
            n += 1
            mid = f"{t['id']}.{n}"
            out.append({"id": mid, "role": m["edid"], "base": base,
                        "at": {"of": t["id"], "side": m["side"], "along": m["along"], "off": m["off"]},
                        "turn_own": m["turn"], "users": ["side"] if m.get("seat") else None, "loose": not m.get("seat"), "optional": not m.get("seat"), "front": m.get("faces"),
                        "why": f"{why}: stood as its maker stood it"})
            ons(m.get("on") or [], mid, int(t.get("most") or 40))
        ons(a["on"], t["id"], int(t.get("most") or 40))
    gone = {d for t in things for d in (t.get("drop") or [])}   # a member dropped by its own id (table.3)
    while True:   # with whatever stands on it or at it
        more = {t["id"] for t in out if t["id"] not in gone
                and (t.get("on") in gone or (t.get("at") or {}).get("of") in gone)}
        if not more:
            break
        gone |= more
    out = [t for t in out if t["id"] not in gone]
    pieces = furniture_kit.fronts()
    for t in out:   # a piece's front as makers use it, where it is measured and the layout does not say
        if not t.get("front") and pieces.get(t.get("base")):
            t["front"] = pieces[t["base"]]
    return out, left


def tipped(m: dict, tip=None):
    """The piece's points as it is laid (`tip` [rx, ry, rz] degrees turns its model before it is placed: a peel leant
    on a wall, a loaf on its side), the turn, and the point of that shape the placing stands it by."""
    import numpy as np
    P, R = m["tris"].reshape(-1, 3), np.eye(3)
    if tip:
        from tools.places.placing.body import rot
        R = rot([float(v) for v in tip])
        P = P @ R.T
    lo, hi = P.min(0), P.max(0)
    return P, R, np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])


def shape_of(m: dict, tip=None):
    """The piece's own triangles in metres about its footprint's middle and underside: what the kit side places."""
    P, _, c = tipped(m, tip)
    return ((P - c) / UNITS).reshape(-1, 3, 3)


def ref_of(t: dict, s: dict, m: dict, origin=(0.0, 0.0, 0.0)) -> dict:
    """A placed thing as a ref of ours: the piece's own origin and turn in game units (our turn runs clockwise, the
    kit's counter-clockwise), so its real triangles stand exactly where the kit side placed them."""
    x, y, z, a = s["position"]
    if t.get("tip"):
        import numpy as np

        from tools.places import xform
        _, R0, c = tipped(m, t["tip"])
        ca, sa = math.cos(a), math.sin(a)
        Rz = np.array([[ca, -sa, 0.0], [sa, ca, 0.0], [0.0, 0.0, 1.0]])
        pos = np.array([x, y, z]) * UNITS - Rz @ c + np.asarray(origin, float)
        R = Rz @ R0
        rot = xform.decompose([[*map(float, R[i]), 0.0] for i in range(3)] + [[0, 0, 0, 1.0]])[1]
        kind = t.get("kind") or m.get("kind") or "static"
        return {"base": t["base"], "kind": "static" if kind == "building" else kind, "pos": [round(float(v), 2) for v in pos],
                "rot": [round(v % (2 * math.pi), 5) for v in rot], "scale": 1.0}
    c = (m["lo"] + m["hi"]) / 2.0 / UNITS
    ox = x - (math.cos(a) * c[0] - math.sin(a) * c[1])
    oy = y - (math.sin(a) * c[0] + math.cos(a) * c[1])
    oz = z - float(m["lo"][2]) / UNITS
    kind = t.get("kind") or m.get("kind") or "static"
    # a thing the layout places is furnishing: a wall sconce the catalogue files as a building is no door's surround
    return {"base": t["base"], "kind": "static" if kind == "building" else kind,
            "pos": [round(ox * UNITS + float(origin[0]), 2), round(oy * UNITS + float(origin[1]), 2),
                    round(oz * UNITS + float(origin[2]), 2)],
            "rot": [0.0, 0.0, round((-a) % (2 * math.pi), 5)], "scale": 1.0}


def world_tris(ref: dict, m: dict):
    """The ref's real triangles in the room's metres."""
    import numpy as np

    from tools.places import xform
    M = np.asarray(xform.matrix(ref["pos"], ref["rot"], ref["scale"]), float)
    return ((m["tris"].reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / UNITS).reshape(-1, 3, 3)


def run_kit(work: Path, py: Path, job: dict) -> dict:
    prof = ["-m", "cProfile", "-o", str(job["profile"])] if job.get("profile") else []   # where a slow check goes
    got = subprocess.run([str(py), *prof, str(KIT_SIDE)], cwd=work, input=json.dumps(job), text=True, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE if not job.get("timing") else None)
    if got.returncode:
        last = ((got.stderr or "").strip().splitlines() or [""])[-1]
        raise SystemExit(last if last.startswith("layout:") else f"layout: the kit's side failed:\n{(got.stderr or '')[-2500:]}")
    return json.loads(Path(job["out"]).read_text())


def ref_id(room: str, tid: str) -> str:
    return f"LAY{hashlib.sha1(f'{room}/{tid}'.encode()).hexdigest()[:10].upper()}PLACE"




def check(place: str, room: str, layout: dict, out: Path, box=None, plan: bool = False) -> dict:
    """The layout placed and judged against the scene as this checkout's look session has it, and the strokes that
    make the scene so (ops.json). A plan (no layout yet) writes no strokes."""
    import numpy as np
    kwork, py = kit_work(place, room)
    work = kwork or kit_python()[0]
    out.mkdir(parents=True, exist_ok=True)
    things, left_out = expand(layout.get("things") or [])
    if len({t["id"] for t in things}) != len(things):
        raise SystemExit("layout: two things share an id")
    meas = {t["id"]: measure(t["base"]) for t in things if t.get("base")}
    box = box or layout.get("box")
    if room == "exterior" and not box:
        raise SystemExit("layout: outdoors needs the space's box: --box x0,y0,x1,y1 in game units (or \"box\" in the "
                         "layout file)")
    owner = room if box is None else f"exterior@{int(box[0])},{int(box[1])}"
    tag = owner   # a named layout's pieces are its own by name, and its things' ids cannot meet another layout's
    if layout.get("name"):
        owner = str(layout["name"])
        tag = f"{room}#{owner}"
    site = kit_site(place) if box is not None else None
    there, arrivals, old, origin, ground, (label, names, n_shell, obj, said), unread = standing(
        place, room, {ref_id(tag, t["id"]) for t in things}, kwork is not None, session_ops(place), box, site,
        owner, bool(layout.get("name")), layout.get("replaces") or ())
    if site and site["dir"]:
        work = Path(site["dir"])

    def rel(p):   # a point of the layout file, in game units, as the job's metres
        z = height_at(ground, origin, p)
        return [(p[0] - origin[0]) / UNITS, (p[1] - origin[1]) / UNITS, (z - origin[2]) / UNITS]
    points = {k: rel(v) for k, v in (layout.get("points") or {}).items()}
    with tempfile.TemporaryDirectory(prefix="layout-") as td:
        tmp = Path(td)
        np.savez(tmp / "shapes.npz", **{tid: shape_of(m).astype("f") for tid, m in meas.items()})
        job = {"things": [to_thing(t) for t in things], "shapes": str(tmp / "shapes.npz"),
               "keep_free": layout.get("keep_free") or [], "work": str(tmp), "out": str(tmp / "out.json"),
               "plan": str(out / "plan.png"), "timing": bool(layout.get("timing")),
               "on_ways": layout.get("on_ways") or [], "profile": layout.get("profile"), "pieces": said}
        if kwork is not None:
            np.savez(tmp / "there.npz", tris=there.astype("f"), obj=obj)
            job.update(shell=room, extra=str(tmp / "there.npz"))
        else:   # a room the kit did not build: all of it is our scene's triangles
            if box is not None and not arrivals and not job["keep_free"] and "from" not in points:
                points = {**points, "from": [0.0, 0.0, 0.0]}   # an outdoor space measured before its way in is said
            if not arrivals and not job["keep_free"] and "from" not in points:
                raise SystemExit(f"layout: {room} has no door landing in it; give keep_free its way in")
            np.savez(tmp / "room.npz", tris=there.astype("f"), label=label, obj=obj,
                     **({"n_shell": n_shell} if n_shell is not None else {}))
            if box is not None:
                job.update(kept_names=names, box_m=[(box[0] - origin[0]) / UNITS, (box[1] - origin[1]) / UNITS,
                                                    (box[2] - origin[0]) / UNITS, (box[3] - origin[1]) / UNITS])
                if site and site["dir"]:   # layout metres to the kit's own
                    job["site"] = {"dir": site["dir"],
                                   "shift": [(float(o) - p) / UNITS for o, p in zip(origin, site["project"])]}
            job.update(name=room, tris=str(tmp / "room.npz"), outdoors=box is not None,
                       arrival=points.get("from") or (arrivals[0] if arrivals else job["keep_free"][0]["at"]),
                       checks={**{f"door {n + 1}": a for n, a in enumerate(arrivals)}, **points})
        res = run_kit(work, py, job)
    by = {t["id"]: t for t in things}
    reports, pairs, blocked_users, walk = res["things"], res["pairs"], res["blocked_users"], res["walking"]
    refs = {r["id"]: ref_of(by[r["id"]], r, meas[r["id"]], origin) for r in reports
            if r["id"] in meas and r["result"] == "PLACED"}   # only a thing that passed everything is written
    bad = [r for r in reports if r["result"] not in ("PLACED", "OPTIONAL_OMITTED")]
    verdict = "clear" if not bad and not pairs and not blocked_users and not walk.get("issues") \
        and walk.get("status") != "not run" and not unread else "to mend"
    from tools.places.look.verbs import _filed
    # only what changed is written: a thing standing where the last run stood it keeps its row untouched
    was = {r["id"].split(".")[-1]: r for r in old}
    same = set()
    for t in things:
        w, n = was.get(ref_id(tag, t["id"])), refs.get(t["id"])
        if w and n and w.get("base") == n["base"] and max(abs(a - b) for a, b in zip(w["pos"], n["pos"])) <= 0.5 \
                and abs((w["rot"][2] - n["rot"][2] + math.pi) % (2 * math.pi) - math.pi) <= 0.002:
            same.add(t["id"])
    kept_ids = {ref_id(tag, i) for i in same}
    ops = [{"op": "ref.remove", "space": room, "id": r["id"], "call": "fault", "before": _filed(r)} for r in old
           if r["id"].split(".")[-1] not in kept_ids]
    for t in things:
        if t["id"] not in refs or t["id"] in same:
            continue
        # _free: its place is found already, from the real triangles; the stroke is written as found
        ops.append({"op": "ref.add", "space": room, "call": "fault", "_free": True, "ref": {
            "id": ref_id(tag, t["id"]), **refs[t["id"]], "layer": "place", "flags": [], "layout": owner,
            "seat": {"mode": "free", "dz": 0.0}, "why": t.get("why") or t.get("role") or t["id"],
            "tier": "AGENT_INVENTED"}})
    if plan:   # a plan reads; it writes no stroke
        ops = []
        (out / "ops.json").unlink(missing_ok=True)
    else:
        (out / "ops.json").write_text(json.dumps(ops, indent=1))
    full = {"place": place, "room": room, "layout": owner, "verdict": verdict, "things": reports, "overlaps": pairs,
            "users_blocked": blocked_users, "walking": walk, "plan": str(out / "plan.png"), "unread": unread,
            "shell_said": res.get("shell_said") or "",
            "ops": None if plan else str(out / "ops.json"), "placed": sum(o["op"] == "ref.add" for o in ops),
            "left_out": left_out,
            "unchanged": len(same), "datums": res.get("datums")}
    (out / "solved.json").write_text(json.dumps(full, indent=1))
    return full


def show(full: dict) -> None:
    if full.get("shell_said"):
        print("NOTE  " + full["shell_said"])
    for u in full.get("unread") or []:
        print(f"NOT READ  {u}: its shape could not be read, so nothing is known to be clear of it")
    for r in full["things"]:
        flag = {"PLACED": "clear", "OPTIONAL_OMITTED": "left out"}.get(
            r["result"], f"NOT PLACED ({', '.join(dict.fromkeys(q['code'] for q in r['reasons']))})")
        p, e = r["position"], r["extent"]
        print(f"{r['id']:<16} {flag:<32} at {p[0]:.2f},{p[1]:.2f} z {p[2]:.2f} turn {math.degrees(p[3]) % 360:.0f}  "
              f"{e[0]:.2f}x{e[1]:.2f}x{e[2]:.2f} m  {'; '.join(dict.fromkeys(r['notes'] + [q['text'] for q in r['reasons']]))}")
    for p in full["overlaps"]:
        print(f"MEET  {p['a']}  and  {p['b']}  ({p['edges']})")
    for u in full["users_blocked"]:
        print(f"NO ROOM TO STAND  {u['id']}" + (f" (in {u['by']})" if u.get("by") else ""))
    for line in full.get("left_out") or []:
        print("LEFT OUT  " + line)
    w = full["walking"]
    print(f"walking (the kit's own check, every floor thing's real shape solid): {w.get('status')}"
          + (f", {w['stations']} stations" if w.get("stations") else "")
          + (f"; cut off: {', '.join(w['issues'])}" if w.get("issues") else "")
          + (f"; {w.get('why')}" if w.get("why") else ""))
    for k, v in (w.get("cut_by") or {}).items():
        print(f"CUT BY  {k}: without it, free: {', '.join(v)}")
    print(f"verdict: {full['verdict']}; plan {full['plan']}; {full['placed']} pieces to write in {full['ops']}, "
          f"{full.get('unchanged', 0)} standing as they were and left alone")


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[0] not in ("plan", "check"):
        print(__doc__)
        return 2
    place, room = argv[1], argv[2]
    rest = argv[3:]
    out = Path(rest[rest.index("--out") + 1]) if "--out" in rest else None
    box = [float(v) for v in rest[rest.index("--box") + 1].split(",")] if "--box" in rest else None
    if argv[0] == "plan":
        d = out or Path(tempfile.gettempdir()) / f"{place}-{room}-plan"
        check(place, room, {"things": []}, d, box, plan=True)
        for k, v in (json.loads((d / "solved.json").read_text()).get("datums") or {}).items():
            print(f"{k}: {json.dumps(v)}")   # every datum a relation may take, in the plan's metres
        print(d / "plan.png")
        return 0
    if not rest or rest[0].startswith("--"):
        print("layout check <place> <room> <layout.json> [--out DIR]")
        return 2
    src = Path(rest[0])
    full = check(place, room, json.loads(src.read_text()), out or src.with_suffix(""), box)
    show(full)
    return 0 if full["verdict"] == "clear" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
