"""Which way one faces on stepping through a door: away from the door just used.

A door's arrival is its `to_pos` with the facing `to_rot` (z, the heading: 0 north, forward (sin z, cos z)), in the
space of the door it leads to (`to_ref`). One who steps out of a house lands in front of its outside door and must face
away from it, down the lane; one who steps in lands inside the room's door and faces into the room, the door behind.
Both are the one rule: the facing is within LIMIT of the heading from the door led to toward the arrival point (as
`adds.away` sets an added door's). An arrival standing on its door (within NEAR) has no way out to measure.

    python -m tools.places.draft.arrivals [<place> ...]     each place's arrivals that face back at the door
"""
from __future__ import annotations

import glob
import json
import math
import sys
from pathlib import Path

LIMIT = 60.0     # degrees off the way out from the door
NEAR = 16.0      # an arrival this close to its door has no way out to measure


def off(door_pos, to_pos, heading: float) -> float | None:
    """Degrees between a facing and the heading from the door to its arrival point; None when the point is on it."""
    dx, dy = float(to_pos[0]) - float(door_pos[0]), float(to_pos[1]) - float(door_pos[1])
    d = math.hypot(dx, dy)
    if d < NEAR:
        return None
    c = (dx * math.sin(heading) + dy * math.cos(heading)) / d
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def rows_of(pdir: Path) -> dict[str, dict]:
    """Every placed row of a place's spaces, by id, with its space."""
    out = {}
    for f in sorted(glob.glob(str(pdir / "spaces" / "*" / "refs.jsonl"))):
        sp = Path(f).parent.name
        for ln in open(f, encoding="utf-8"):
            if ln.strip():
                r = json.loads(ln)
                if "pos" in r and not r.get("removed"):
                    out[r["id"]] = {**r, "space": sp}
    return out


_LEAF: dict = {}


def leaf_at(door: dict) -> list:
    """Where a door's leaf is drawn: the middle of its model's triangles as it stands (a leaf can be drawn far from its
    origin, as King of the Murkmire's Xanmeer door, 270 in front of it); its origin where the model is not read."""
    key = (door.get("id"), door.get("base"), tuple(door.get("pos") or ()), tuple(door.get("rot") or ()))
    if key not in _LEAF:
        got = None
        try:
            from tools.places.draft import doors, io
            base = io.catalogue_bases({door.get("base")}).get(door.get("base")) or {}
            pts = doors._pose_pts(door, base) if base.get("model") else None
            if pts is not None and len(pts[0]):
                got = [float(v) for v in pts[0].mean(0)]
        except Exception:  # noqa: BLE001 - a model that cannot be read is judged at its origin
            got = None
        _LEAF[key] = got or list(door["pos"])
    return _LEAF[key]


def faults(rows: dict[str, dict]) -> list[str]:
    """One line per door whose arrival faces back at the door it leads to."""
    bad = []
    for r in rows.values():
        d = r.get("door") or {}
        to = rows.get(d.get("to_ref") or "")
        if not to or not d.get("to_pos") or to["space"] != d.get("to_space", to["space"]):
            continue
        a = off(leaf_at(to), d["to_pos"], float((d.get("to_rot") or [0, 0, 0])[2]))
        if a is not None and a > LIMIT:
            where = "out of" if d.get("to_space") == "exterior" else "into"
            bad.append(f"door {r['id']}: one stepping {where} {d.get('to_space')} at {d['to_ref']} faces {a:.0f} degrees "
                       f"off the way out from that door (at most {LIMIT:.0f}): turn its to_rot away from the door")
    return sorted(bad)


def main(argv: list[str]) -> int:
    from tools.places import variant
    from tools.places.draft import io
    if argv[:1] == ["sync"]:
        for pid in argv[1:]:
            print(f"{pid}: {sync(io.PLACES / pid)} arrivals written from their room doors' ways out")
        return 0
    places = argv or variant.game_places(io.PLACES)
    for pid in places:
        bad = faults(rows_of(io.PLACES / pid))
        outside = sum(1 for b in bad if "out of exterior" in b)
        print(f"{pid}: {len(bad)} arrivals face back at their door ({outside} outside, {len(bad) - outside} inside)")
    return 0




TURN_TOL = 5.0      # degrees: a carried arrival turned this far from its maker's is turned by us
SPOT_TOL = 8.0      # units: an arrival this near its maker's spot (under the building's move) stands on it


def makers_arrivals(bundles=None) -> dict:
    """{source door id: [(to_pos, to_rot z)]}: every source load door's arrival, by the door it leads to. Kept across
    runs as the doors' index is (rowcache), so a check reads the source bundles again only when one of them changed."""
    from tools.places.draft import io, rowcache
    if "m" not in _MAKERS:
        _MAKERS["m"] = rowcache.cached("doors-makers-arrivals", lambda: makers_arrivals_build(bundles),
                                       args=[str(bundles or io.BUNDLES)], pickled=True)
    return _MAKERS["m"]


def makers_arrivals_build(bundles=None) -> dict:
    """Each source space's door rows read once, from its own refs file: never its whole bundle for each of its spaces
    (a check of Gideon's doors spent most of its time there, 2026-12-25)."""
    from tools.places.draft import doors, io
    root, ix = bundles or io.BUNDLES, doors._src_index(bundles)
    by: dict = {}
    for bid, space in dict.fromkeys(ix.values()):
        for x in io.read_jsonl(root / bid / "spaces" / space / "refs.jsonl"):
            dd = x.get("door") or {}
            if dd.get("to_ref") and dd.get("to_pos") and ix.get(x.get("id")) == (bid, space):
                by.setdefault(x["id"], []).append((dd["to_ref"], (dd["to_pos"], float((dd.get("to_rot") or [0, 0, 0])[2]))))
    m: dict = {}
    for did in ix:
        for to, spot in by.get(did, ()):
            m.setdefault(to, []).append(spot)
    return m


_MAKERS: dict = {}


def makers_arrival_of(to: dict, bundles=None):
    """The maker's arrival at door `to` (a row with its `src`) under the building's move: the source arrival at the
    door's source, moved and turned as the door was from its source row; None where the maker set none."""
    from tools.places.draft import doors
    src = to.get("src")
    got = makers_arrivals(bundles).get(src) if src else None
    hit = doors._src_index(bundles).get(src) if src else None
    if not got or not hit or not to.get("pos"):
        return None
    ts = next((x for x in doors._source_space(*hit, bundles)[0] if x.get("id") == src), None)
    if ts is None:
        return None
    dz = float(to["rot"][2]) - float(ts["rot"][2])
    c, s = math.cos(dz), math.sin(dz)
    out = []
    for tp, trot in got:
        vx, vy = tp[0] - ts["pos"][0], tp[1] - ts["pos"][1]
        out.append(([to["pos"][0] + c * vx + s * vy, to["pos"][1] - s * vx + c * vy, to["pos"][2] + tp[2] - ts["pos"][2]],
                    (trot + dz) % (2 * math.pi)))
    return out


def turn_faults(rows: dict[str, dict], bundles=None) -> list[str]:
    """Every carried arrival not its maker's: at the maker's spot but turned from the maker's turn, or moved off the
    maker's spot; a row that keeps its own arrival says why in `arrival_kept` (the maker's own fails a check)."""
    bad = []
    for r in rows.values():
        d = r.get("door") or {}
        to = rows.get(d.get("to_ref") or "")
        if not to or not d.get("to_pos") or r.get("arrival_kept"):
            continue
        mk = makers_arrival_of(to, bundles)
        if not mk:
            continue
        spot, turn = min(mk, key=lambda m: math.hypot(m[0][0] - d["to_pos"][0], m[0][1] - d["to_pos"][1]))
        far = math.hypot(spot[0] - d["to_pos"][0], spot[1] - d["to_pos"][1])
        off_ = abs(((float((d.get("to_rot") or [0, 0, 0])[2]) - turn + math.pi) % (2 * math.pi)) - math.pi)
        if far > SPOT_TOL:
            bad.append(f"door {r['id']}: its arrival stands {far:.0f} from its maker's arrival into {d.get('to_space')}: "
                       f"set it to the maker's spot and turn, or say in `arrival_kept` which check the maker's fails")
        elif math.degrees(off_) > TURN_TOL:
            bad.append(f"door {r['id']}: turned {math.degrees(off_):.0f} degrees from its maker's arrival into "
                       f"{d.get('to_space')}: take the maker's turn")
    return sorted(bad)


REACH = 245.0       # units: the furthest a kit door's way out is ever set from its leaf (kit_intake.stand: 220 out, 100 aside)


def way_off_its_door(door: dict, way) -> str | None:
    """Why a kit's outside door cannot take `way` as its arrival: the way stands further than REACH from the drawn leaf
    (the door moved with its kit and the way did not), or behind the leaf, across from the side the kit's own arrival
    says it opens to. None when the way is the door's own. A carried door's way is its maker's, at any distance."""
    if not door.get("kit"):
        return None
    leaf, now = leaf_at(door), door["door"]["arrival"]
    v, k = (way[0] - leaf[0], way[1] - leaf[1]), (now[0] - leaf[0], now[1] - leaf[1])
    if math.hypot(*v) > REACH:
        return f"stands {math.hypot(*v):.0f} from the leaf"
    if math.hypot(*k) <= REACH and v[0] * k[0] + v[1] * k[1] < 0:
        return "stands behind the leaf"
    return None


def derived_faults(rows: dict[str, dict]) -> list[str]:
    """Every outside door whose `arrival` (where its walk starts) is not its room door's way out: the one value the
    build lands one at is the room door's `to_pos`; the outside door's `arrival` is written from it by
    `python -m tools.places.draft.arrivals sync <place>`, never by hand."""
    bad = []
    for r in rows.values():
        d = r.get("door") or {}
        to = rows.get(d.get("to_ref") or "")
        way = ((to or {}).get("door") or {}).get("to_pos")
        if r.get("space") == "exterior" and d.get("arrival") and way \
                and math.hypot(way[0] - d["arrival"][0], way[1] - d["arrival"][1]) > SPOT_TOL:
            why = way_off_its_door(r, way)
            bad.append(f"door {r['id']}: its arrival is not its room door's way out ({to['id']}): " + (
                f"that way {why}, so it is the way that is wrong: `python -m tools.places.kit_intake clear-ways <place>` sets it before the door"
                if why else f"`python -m tools.places.draft.arrivals sync {r.get('place', '<place>')}`"))
    return sorted(bad)


def sync(pdir: Path) -> int:
    """Write each outside door's `arrival` from its room door's way out: the one value, copied, never typed. A way that
    is not its door's own (`way_off_its_door`) is said and left: `derived_faults` stays red until it is set again."""
    rows = rows_of(pdir)
    n = 0
    for f in sorted(glob.glob(str(pdir / "spaces" / "exterior" / "refs.jsonl"))):
        lines = open(f, encoding="utf-8").read().split("\n")
        for k, ln in enumerate(lines):
            if not ln.startswith("{"):
                continue
            r = json.loads(ln)
            d = r.get("door") or {}
            way = ((rows.get(d.get("to_ref") or "") or {}).get("door") or {}).get("to_pos")
            if d.get("arrival") and way and d["arrival"] != way:
                if why := way_off_its_door(r, way):
                    print(f"{r['id']}: not copied, its room door's way out {why}: set it by `kit_intake clear-ways`")
                    continue
                d["arrival"] = [round(float(v), 2) for v in way]
                lines[k] = json.dumps(r, separators=(",", ":"), ensure_ascii=False)
                n += 1
        open(f, "w", encoding="utf-8").write("\n".join(lines))
    return n


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
