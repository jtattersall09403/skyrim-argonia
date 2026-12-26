"""An outdoor space furnished by who built it, taken in as a room is (furnish.py): his rows by relation, posed on the real triangles,
their goods laid, every way through proved, the rows written.

    python -m tools.places.placing space <place> <space> --from <the city's draft>/outdoors/<space> --draft <ProjectDraft> [--out <folder>]

What differs from a room: `room.json` says where in the world its zero is; the furniture its builder made stands in the city's
own refs already (`in_refs`), so it is known by its place there and goods are laid on it; and the ways, doors and neighbours are the city's
(outdoors.py reads them from the draft's spaces.json).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

from .. import layout
from .furnish import HERE, MOVED, Drawn, _body, asked_for, goods, kit_put, needed, said_wrong, stall_rows, standing_as, things, varied

UNITS = 70.0
PACE = 1.0


class Shifted:
    """Rays asked in the folder's own metres of triangles held about another zero."""

    def __init__(self, rays, by):
        self.rays, self.by = rays, np.asarray(by, float)

    def far(self, o, d, most=30.0):
        return self.rays.far(np.asarray(o, float).reshape(-1, 3) + self.by, d, most)


def moved(rows: list, by) -> list:
    """The things' poses, and the cords they hang by, told about the space's zero instead of the folder's."""
    by = np.asarray(by, float)
    for r in rows:
        at = r.get("put_at") or {}
        if at.get("pose"):
            at["pose"] = [*(np.asarray(at["pose"][:3], float) + by).tolist(), at["pose"][3]]
        if at.get("or"):
            at["or"] = [[*(np.asarray(q[:3], float) + by).tolist(), q[3]] for q in at["or"]]
        if at.get("cord"):
            at["cord"] = [at["cord"][0], (np.asarray(at["cord"][1], float) + by).tolist()]
    return rows


def ours_of(place: str) -> list:
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines()]


def measured(place: str, rows: list, stands: dict, table: dict) -> dict:
    """The table's rows of what the city modelled and stood itself without giving its measures: read off our own model of it."""
    from . import table as shapes
    lost = {r["piece"]: stands[r["id"]] for r in rows if r["id"] in stands and r.get("piece") and r["piece"] not in table}
    base = {r["id"]: r["base"] for r in ours_of(place)} if lost else {}
    return {w: shapes.row(w, {"base": base[i], "kind": "store", "for": "the city's own"}, exact=True) for w, i in lost.items()}


def refs_of(place: str, space: str, draft: Path, ids: list, at: dict | None = None) -> dict:
    """{his row: our ref} of the furniture that stands in the city's refs, which say of each `what` it is; in a city taken in
    piece by piece, the piece of the kit's own that stands in our files on the very spot he gives (`at`: {his row: world place})."""
    from tools.places.draft.io import mint
    from tools.places.kit_intake import kit_refs
    by = {r.get("what") or r["id"]: r["id"] for r in kit_refs(draft)}
    lost = [i for i in ids if f"yard/{space}/{i}" not in by]
    if lost and at:
        ours = [r for r in ours_of(place) if "/changed/" in str((r.get("kit") or {}).get("id"))]
        got = {i: r["id"] for i in ids for r in ours if i in at and np.abs(np.subtract(r["pos"], at[i])).max() < 0.05 * UNITS}
        if set(got) == set(ids):
            return got
    if lost:
        raise SystemExit(f"space: {space}: {', '.join(lost)} are said to stand in the city's refs and do not: export the city again")
    return {i: mint(place, "kit", by[f"yard/{space}/{i}"]) for i in ids}


EASY = 0.3            # m: how far past its spot a thing may reach towards the free side
NARROW, LONG = 3.6, 2.5      # m across at most, and so many times as long: a pier, a bridge, a flight, a landing's walk


def lanes_of(record: dict) -> list:
    """The free side of each narrow way of the space, [x0, y0, x1, y1] about its own middle: what is stood on a pier, a bridge or a
    stair stands along one side of it, the side most of its builder's spots are on, and the other is walked end to end."""
    out, ends = [], [np.asarray(d["arrival"][:2], float) for d in record.get("doors") or [] if d.get("arrival")]
    for z in record.get("zones") or []:
        lo, hi = np.asarray(z["lo"][:2], float), np.asarray(z["hi"][:2], float)
        k = int(np.argmin(hi - lo))
        if (hi - lo)[k] > NARROW or (hi - lo)[1 - k] < LONG * (hi - lo)[k]:
            continue
        if not any((e > lo - 0.5).all() and (e < hi + 0.5).all() for e in ends):       # a shelf or a row of beds, which nobody walks along
            continue
        mid = (lo[k] + hi[k]) / 2
        spots = [q for q in record.get("reserves") or [] if (np.asarray(q["position"][:2]) > lo - 0.1).all() and (np.asarray(q["position"][:2]) < hi + 0.1).all()]
        side = float(np.sign(sum(np.sign(q["position"][k] - mid) for q in spots)))
        if not side:
            continue
        def deep(q):
            a, (w, d) = q["position"][3], q["extent"][:2]
            return (abs(w * np.cos(a)) + abs(d * np.sin(a)) if k == 0 else abs(w * np.sin(a)) + abs(d * np.cos(a))) / 2
        edge = max(side * (mid - q["position"][k]) + deep(q) for q in spots if side * (q["position"][k] - mid) > 0) + EASY
        a, b = sorted((mid - side * min(edge, 0.0), hi[k] if side < 0 else lo[k]))
        box = [*lo, *hi]
        box[k], box[2 + k] = a, b
        out.append([round(float(v), 3) for v in box])
    return out


def in_world(record: dict, at: list) -> list:
    return [round(float(v) * UNITS + record["world"][n % (2 if len(at) == 4 else 3)], 2) for n, v in enumerate(at)]


def on_the_way(place: str, lanes: list) -> list:
    """What was stood before on the free side of a narrow way, by hand or by an earlier dressing: [(id, why)]."""
    return [(r["id"], r.get("why") or r["base"]) for r in ours_of(place) for x0, y0, x1, y1 in lanes
            if not r.get("kit") and r["kind"] in ("static", "container", "clutter", "furniture", "misc") and x0 < r["pos"][0] < x1 and y0 < r["pos"][1] < y1]


CLEARS = 0.7          # m about a thing: a clump is a metre and more across
LOW = 1.5             # m: a grass or a flower lower than this gives way to what is set down on it


def promised(place: str) -> set:
    """The rows a promise of the place points at: a harvested thing on a deck is a flower to the catalogue and treasure to the record."""
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "promises.jsonl"
    return {i for x in (f.read_text().splitlines() if f.exists() else ()) if x.strip() for i in json.loads(x).get("refs") or []}


def grown_over(place: str, things: list, origin, sizes: dict) -> list:
    """The low plants our own dressing put where a thing is to stand: a person clears the ground he sets his table on."""
    from tools.places.draft_bundle import catalogue
    cat, out, said = catalogue(), [], promised(place)
    plants = [r for r in ours_of(place) if r["id"] not in said and not r.get("kit") and (b := cat.get(r["base"]) or {}).get("kind") in ("plant", "tree", "groundcover")
              and b.get("bounds") and b["bounds"][1][2] * float(r.get("scale") or 1) < LOW * UNITS]
    at = np.array([r["pos"] for r in plants], float).reshape(-1, 3)
    for t in things:
        if not (t.get("put_at") or {}).get("pose"):
            continue
        x, y, z, a = t["put_at"]["pose"]
        if t["put_at"].get("air") or t["put_at"].get("on") or t["base"] not in sizes:
            continue
        w, d = sizes[t["base"]]
        q = (at - origin) / UNITS - [x, y, z]
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
        u, v = q[:, 0] * c + q[:, 1] * s, -q[:, 0] * s + q[:, 1] * c
        out += [plants[i]["id"] for i in np.flatnonzero((np.abs(u) < w / 2 + CLEARS) & (np.abs(v) < d / 2 + CLEARS) & (np.abs(q[:, 2]) < 1.0))]
    return sorted(set(out))


def ground_of(record: dict, rows=()) -> list:
    """The parts of the space as its builder wrote them, [x0, y0, x1, y1] in the world, and a pace about each thing he stood: his ground goes
    under a roof and up to a house wall where the city's outline of the space stops short."""
    at = record["world"]
    return [[at[0] + (r["pose"][0] + a) * UNITS if k % 2 == 0 else at[1] + (r["pose"][1] + a) * UNITS for k, a in enumerate((-PACE, -PACE, PACE, PACE))]
            for r in rows if r.get("pose")] + [[q[0] * UNITS + at[0], q[1] * UNITS + at[1], r[0] * UNITS + at[0], r[1] * UNITS + at[1]]
            for q, r in ((z["lo"], z["hi"]) for z in record.get("zones") or [])]


def size_of(piece: dict) -> list:
    """Its length, depth and height, of its real outlines."""
    p = np.concatenate([np.asarray(o, float) for q in piece["layers"] for o in q["outlines"]])
    return [*np.ptp(p, axis=0).round(3).tolist(), round(max(q["z"][1] for q in piece["layers"]), 3)]


def as_a_buyer(furnish: dict, record: dict) -> list:
    """[(eye, what it looks at)]: before each selling counter, a little to either side, as one who comes to buy sees it."""
    spots, out = {q["id"]: q for q in record.get("reserves") or [] if q.get("id")}, []
    for at in dict.fromkeys(r["put"].get("on") for r in furnish["things"] if r.get("goods") == "for sale" and r.get("put")):
        if at in spots:
            (x, y, z, a), (_w, d, tall) = spots[at]["position"], spots[at]["extent"]
            f, t = np.array([-np.sin(a), np.cos(a), 0.0]), np.array([np.cos(a), np.sin(a), 0.0])
            out += [(np.array([x, y, z + 1.7]) + f * (d / 2 + 1.7) + t * s, np.array([x, y, z + tall]) - t * s * 0.2) for s in (-1.3, 1.3)]
    return out


def people_of(record: dict) -> list[dict]:
    """Who is in the space, as its builder wrote it: each at a thing of the room (`at`) or at a spot of the kit's `spots.json` (`spot`)."""
    if bare := [q.get("who", "?") for q in record.get("people") or [] if not (q.get("at") or q.get("spot"))]:
        raise SystemExit(f"no place is said for {', '.join(bare)}: give `at` or `spot` in room.json")
    return [dict(q) for q in record.get("people") or []]


COMPASS = dict(n=0.0, e=-np.pi / 2, s=np.pi, w=np.pi / 2)      # the turn of a spot that looks that way


def squared(record: dict, furnish: dict, solids: list) -> tuple[dict, dict, list]:
    """A space its builder drew about axes of its own (`turn`), written about the world's: every spot, way in, eye, solid and standing
    thing turned with it. Its zones become the squares round them, since a zone is no wall. What he set in the middle of a zone
    gets a spot of its own there, looking the way he said; `against` and `corner` find the real wall only square to the axes, so
    they are asked of him by spot."""
    t = -float(record.get("turn") or 0.0)
    if abs(t) < 1e-6:
        return record, furnish, solids
    c, s = np.cos(t), np.sin(t)
    turn = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])

    def at(p):
        return [*(turn @ np.asarray(p[:3], float)).round(4).tolist(), *([round(float(p[3]) + t, 5)] if len(p) > 3 else [])]
    rec, things, own = json.loads(json.dumps(record)), json.loads(json.dumps(furnish["things"])), []
    if rec.get("uses") or rec.get("walls"):
        raise SystemExit(f"space: {rec.get('shell')} is drawn turned and has uses or walls: write it about the world's own axes")
    zones = {f"zone:{z['zone']}": z for z in record.get("zones") or []}
    for r in things:
        put = r.get("put") or {}
        if {"against", "corner"} & set(put):
            raise SystemExit(f"space: {rec.get('shell')} is drawn turned and {r['id']} is put against a wall by the compass: give it a spot")
        if put.get("middle") in zones:
            lo, hi = (np.asarray(zones[put["middle"]][k], float) for k in ("lo", "hi"))
            wide = float((hi - lo)[:2].max())
            own.append(dict(role="floor", id=f"{r['id']}.spot", position=[*((lo + hi) / 2)[:2].tolist(), float(lo[2]), COMPASS[put.get("faces", "s")]], extent=[wide, wide, 1.0]))
            r["put"] = dict(fills=f"{r['id']}.spot")
        elif "middle" in put and put.get("faces", "s") in COMPASS:
            raise SystemExit(f"space: {rec.get('shell')} is drawn turned and {r['id']} looks by the compass: give it a spot")
        if r.get("pose"):
            r["pose"] = at(r["pose"])
    rec["reserves"] = [dict(q, position=at(q["position"])) for q in [*(record.get("reserves") or []), *own]]
    if rec.get("arrival"):
        rec["arrival"] = at(rec["arrival"])
    for d in rec.get("doors") or []:
        d.update({k: at(d[k]) for k in ("position", "arrival") if d.get(k)})
    for q in [*(rec.get("fires") or []), *(rec.get("lights") or []), *(q for q in rec.get("people") or [] if isinstance(q.get("at"), list))]:
        q["at"] = at(q["at"])
    rec["views"] = {k: [at(v[0]), at(v[1]), *v[2:]] for k, v in (rec.get("views") or {}).items()}
    for z in rec.get("zones") or []:
        four = np.array([at([x, y, 0.0])[:2] for x in (z["lo"][0], z["hi"][0]) for y in (z["lo"][1], z["hi"][1])])
        z["lo"], z["hi"] = [*four.min(0).tolist(), z["lo"][2]], [*four.max(0).tolist(), z["hi"][2]]
    rec["turn"] = 0.0
    return rec, dict(furnish, things=things), [[*at(r[:3]), *r[3:6], *(turn @ np.reshape(r[6:15], (3, 3))).ravel().tolist()] for r in solids]


def on_the_ground(record: dict, rays, by, most: float = 1.0) -> dict:
    """{spot: how far it was lifted or let down}: a spot of open ground stands where the ground is. A builder writes a sloping bank's spots
    at the one height of its space, and what fills one would be tried inside the bank. One he built, or over nothing near, stays as he wrote it."""
    out = {}
    for r in record.get("reserves") or []:
        if r.get("built") or not r.get("position"):
            continue
        p = np.asarray(r["position"][:3], float) + by
        t = float(rays.cast((p + [0, 0, most])[None], (0.0, 0.0, -1.0), 2 * most)[0][0])
        if np.isfinite(t) and abs(most - t) > 0.03:
            out[r["id"]] = round(most - t, 3)
            r["position"] = [*r["position"][:2], round(float(r["position"][2]) + most - t, 4), *r["position"][3:]]
    return out


def not_put_back(ops: list) -> list:
    """The chests, seats, beds and lights that stand in the place's files and that these strokes take out and do not put back: a stock row, a
    person's bed and a light hang on them, so dressing a space again never loses one."""
    back = {o["ref"]["id"] for o in ops if o["op"] == "ref.add"}
    return [r for o in ops if o["op"] == "ref.remove" and (r := o.get("before") or {}).get("kind") in ("container", "furniture", "light") and r.get("id") not in back]


def take(place: str, space: str, folder: Path, draft: Path, out: Path, look=None, eyes: bool = True) -> dict:
    from tools.places.ware import key_of

    from . import compose, household, outdoors, picture, run
    t0 = time.time()
    put = kit_put(folder)
    furnish = json.loads((folder / "furnish.json").read_text())
    record = json.loads((folder / "room.json").read_text())
    record, furnish, boxes = squared(record, furnish, json.loads((folder / "solids.json").read_text()))
    own = folder.parent / "pieces.json"          # what the city modelled for its spaces, where it did
    table = {**put.table()["pieces"], **(json.loads(own.read_text())["pieces"] if own.exists() else {})}
    stands = refs_of(place, space, draft, furnish.get("in_refs") or [],
                     {r["id"]: np.asarray(record["world"], float) + np.asarray(r["pose"][:3]) * UNITS for r in furnish["things"] if r.get("pose")})
    table.update(measured(place, furnish["things"], stands, table))
    more = stall_rows(furnish, record, table)
    furnish["things"] += more
    back = said_wrong(furnish["things"], table)
    rows = [r for r in furnish["things"] if r["id"] not in back]
    rows, pieces, stale, key = standing_as(rows, table, back)
    pieces = {**{r["piece"]: table[r["piece"]] for r in rows if r.get("piece")}, **pieces}
    asked = dict(space=space, name=space, zones=[space], draft=str(draft), standing=stands, ground=ground_of(record, rows), lanes=[in_world(record, b) for b in lanes_of(record)],
                 ways=[in_world(record, d["arrival"][:3]) for d in record.get("doors") or [] if d.get("arrival")], sizes={i: size_of(pieces[r["piece"]]) for r in rows if (i := r["id"]) in stands}, palette=next(p["palette"] for p in json.loads((HERE / "homes.json").read_text())["palettes"]
                                                                                                          if household.holds(p.get("when"), dict(place=place, builder=str((record.get("built") or {}).get("by")).lower(), wealth=2, race="Argonian"))),
                 things=[dict(id=i, fills=i, role=next(r.get("role") for r in rows if r["id"] == i)) for i in stands])
    sc = outdoors.gather(place, asked, look=look)
    poses = {r["id"]: r["pose"] for r in rows if r["id"] in stands}
    sp = outdoors.read(sc)
    by = (np.asarray(record["world"], float) - sc.origin) / UNITS
    solids = [(r[:3], r[3:6], np.reshape(r[6:], (3, 3))) for r in boxes]
    on_the_ground(record, sp.fab_rays, by)
    laid, why = put.lay(record, rows, Drawn(Shifted(sp.fab_rays, by), put.Boxes(solids)), pieces, standing=poses)
    back.update({i: w for i, w in why.items() if i not in stands})
    key = {**{r["piece"]: None for r in rows if r["id"] in stands}, **key}      # what the city modelled stands there already, under its own ref
    new = [r for r in things(record, dict(furnish, things=rows), laid, key) if r["id"] not in stands]
    back.update(laid.unhung)
    for r in new:
        r.pop("takes", None)
    roles = {**json.loads((HERE / "goods.json").read_text())["roles"], **compose.palette(asked["palette"])}
    named, lost = asked_for(rows)
    roles.update(named)
    lay, built, odd = goods(dict(furnish, things=rows), laid, roles)
    varied(new, space)
    for t in built:
        t.pop("takes", None)
    for t in [*new, *built]:
        t["base"] = key_of(t["base"][5:]) if t["base"].startswith("ware:") else t["base"]
    asked["things"] = [*asked["things"], *moved([*new, *built], by)]
    for t in asked["things"]:
        if t["id"] in lay:
            t["lay"] = lay[t["id"]]
    asked["cast"] = roles
    big = {t["base"]: (b.hi - b.lo)[:2].tolist() for t in [*new, *built] if (b := _body(t["base"])) is not None}
    asked["replaces"] = grown_over(place, [*new, *built], sc.origin, big)
    out.mkdir(parents=True, exist_ok=True)
    (out / "space.json").write_text(json.dumps(asked, indent=1))
    drawn = {}

    def after(area, refs, boxes, full):
        if not eyes:
            return
        pic, o = picture.Picture(area, refs), np.asarray(area.scene.origin, float)
        drawn["shots"] = picture.shots(area, refs, boxes, pic=pic, ways=[p for _w, p in area.ways_in])
        for v in (record.get("views") or {}).values():      # his own eyes, and what of it each shows
            eye, to = (np.asarray(q, float) + by for q in v[:2])
            drawn["shots"].append(dict(eye=(eye * UNITS + o).round(1).tolist(), to=(to * UNITS + o).round(1).tolist(), shown=picture.in_view(pic, eye, to, boxes)))
        for eye, to in as_a_buyer(furnish, record):
            drawn["shots"].append(dict(eye=((eye + by) * UNITS + o).round(1).tolist(), to=((to + by) * UNITS + o).round(1).tolist(), shown=picture.in_view(pic, eye + by, to + by, boxes), sells=True))
    full = run.place_layout(place, "exterior", asked, out, after=after)
    was, was_put = {r["id"]: r for r in rows}, {t["id"]: t["put_at"]["pose"] for t in new}
    slid = {}
    for r in full["things"]:
        i = r["id"]
        if i in was and i not in stands and r["result"] != "PLACED":
            back[i] = ("left out: " if r["result"] == "OPTIONAL_OMITTED" else "") + "; ".join(q["text"] for q in r["reasons"])[:300]
        elif i in was_put and r.get("position"):
            d = float(np.linalg.norm(np.array(r["position"][:2]) - was_put[i][:2]))
            if d > MOVED:
                slid[i] = round(d, 3)
    need = {r["id"] for r in furnish["things"] if needed(r)}
    owed = [r["id"] for r in furnish["things"] if r.get("must") and r["id"] in back and r["id"] not in need]
    must = [i for i in back if i in need]
    # with nothing new on the ground there is no walk to prove: what stands is the city's
    still = all(r["result"] == "OPTIONAL_OMITTED" or r["id"] in stands and r["result"] in ("PLACED", "UNVERIFIED") for r in full["things"])
    back = {i: w for i, w in back.items() if i not in {r["id"] for r in more}}       # ours to find a place for, nothing for him to mend
    got = dict(place=place, space=space, verdict="to mend" if must else "clear" if still else full["verdict"], back=back, owed=owed, moved=slid, stale=stale, goods_said=odd + lost + full["stood_up"] + [f"{i}: it stands on the free side of a narrow way: {w}"[:200] for i, w in on_the_way(place, asked["lanes"])],
               counts=full["counts"], walking=full["walking"].get("own") or [], seconds=round(time.time() - t0, 1), solve=full["seconds"], peak_gb=full["peak_gb"],
               containers=holds(asked["name"], rows, {r["id"] for r in full["things"] if r["result"] == "PLACED"}),
               people=people_of(record), shots=drawn.get("shots") or [],
               loose=sorted(r["id"] for r in full["things"] if r["result"] == "PLACED" and r["id"] not in was and not r["id"].endswith((".cord", ".frame"))))
    if gone := not_put_back(json.loads((out / "ops.json").read_text())) if (out / "ops.json").exists() else []:
        got["verdict"], got["goods_said"] = "to mend", [*got["goods_said"], *(f"{r['id']} ({r.get('why')}) stands there now and this run finds it no place: "
                                                                               "give it a spot of its own, or leave out what took its room" for r in gone)]
    if must or gone:
        (out / "ops.json").unlink(missing_ok=True)
    (out / "taken.json").write_text(json.dumps(got, indent=1))
    return got


def holds(name: str, rows: list, stood: set) -> dict:
    """What each container that stands is said to hold, by the ref it stands as: its stock row is written from this (stock/fill.py)."""
    return {r["id"]: dict(ref=layout.ref_id(f"exterior#{name}", r["id"]), **{k: r.get(k) for k in ("piece", "owner", "contents", "lock", "why")})
            for r in rows if r.get("role") == "container" and r["id"] in stood}


def main(argv: list[str]) -> int:
    place, space = argv[:2]
    folder, draft = Path(argv[argv.index("--from") + 1]), Path(argv[argv.index("--draft") + 1])
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else Path.home() / ".argonia/scratch/furnish" / place / "outdoors" / space
    got = take(place, space, folder, draft, out)
    for i, w in [*got["back"].items(), *((i, f"stands {d * 100:.0f} cm from where its relation put it") for i, d in got["moved"].items())]:
        print(f"{i}: {w}")
    for w in [*got["walking"], *got["goods_said"]]:
        print(w)
    print(f"{place} {space}: {got['verdict']}, {got['counts']}, {len(got['loose'])} loose, {got['seconds']} s, {got['peak_gb']} GB; {out}")
    return 0 if got["verdict"] == "clear" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
