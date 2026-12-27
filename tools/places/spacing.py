"""Where a place's hostile and hidden things stand against its people, how deep or high its things stand, and how
much of its life is indoors, from the place files (place-story, Who sees what; place-npcs, Indoors by kind of
place; the measure in docs/research/skyrim/town-life.md, sections 7 to 9).

    python -m tools.places spacing <place_id> [<place_id> ...] [--json] [--no-sight]

Three checks, each finding naming the thing, where it stands, what it is too near or in sight of, and by how much:

- hostile: a hostile (a quest placement with `hostile`, a hostile of the world's ecology near the place) or a hidden
  thing (a quest row `hidden`, or a quest thing standing within GROUP_M of a hostile: what it guards) nearer than
  the place kind's distance to a friendly stop (beds, work and routine stops, day spots of its people, its quest
  people who are not hostile, its outdoor doors, its map marker); and, for a thing that must be unseen alone, in
  sight of a stop within SIGHT_M. Must be unseen, by default: a hidden thing and a hostile person; a creature or a
  beast need the distance alone. A row of the plan's hostiles (`draft.plan.hostiles`: {id, unseen, reasoning}, `id`
  the quest row's id or the ecology row's id as this check prints it) overrides the default either way. The eye
  EYE units over the ground at both ends, the line sampled every SAMPLE units, blocked by the ground or by a solid
  piece's mesh (its underside to its top over the sample's 16-unit cell: shape.py, never a box). A placement off at
  the start (`enabled: false`, switched on by a stage) passes: what a stage brings in may stand among the people.
  A hostile-held place (its record's disposition `hostile` in place_danger: a camp whose own people attack) keeps
  its quest hostiles and what they guard among its people, so those are not judged; its hidden things and the
  world's ecology still are.
- depth: a quest thing, a quest person or a container, furniture, activator or marker of the place more than
  DEEP under its ground (outdoors the land, in a room its floor), or a chest nothing in play opens (its row `unseen`, a
  merchant chest) more than CHEST_DEEP; or a quest thing more than HIGH over the ground with no solid piece under it.
- indoors: services indoors, named people's day hours (8 to 20) indoors and enterable rooms with neither a service
  nor someone by day, against the kind of place's numbers. Findings, never failing.

Exit 1 when a hostile or depth finding stands that `place.json` `draft.accepted_checks` ({check: "spacing", ids,
why}) does not accept.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
DB = ROOT / "newworld" / "story" / "data" / "db"
M = 70.0                       # units to the metre
HOSTILE_M = {"city": 75.0, "town": 75.0}     # every other kind of place: DEFAULT_M
DEFAULT_M = 60.0
WATER_M = 30.0                 # a hostile swimming in open water
SIGHT_M = 400.0                # a thing that must be unseen is judged from every stop this near: anything it could be made out at
GROUP_M = 20.0                 # a quest thing this near a hostile is what the hostile guards
EYE = 110.0                    # eye height over the ground, units
THING_H = 40.0                 # a thing is seen at this height over where it stands
SAMPLE = 32.0
DEEP = 140.0                   # 2 m: Skyrim's placed things stand within it 99% of the time
CHEST_DEEP = 1050.0            # 15 m: Skyrim's deepest unseen merchant chest is 1,027 under its floor
HIGH = 140.0
DEPTH_KINDS = {"container", "furniture", "activator", "marker"}   # a load door is set into a bank as Skyrim's are
INDOORS = {  # kind: (services indoors at least, day indoors at least, rooms with someone or a service at least)
    "city": (0.70, 0.65, 1.0), "town": (0.70, 0.60, 1.0), "stronghold": (0.25, 0.60, 1.0),
    "tribal-camp": (0.25, 0.60, 1.0)}
OUTDOOR_TRADES = {"trader-blacksmith", "boat-stop", "coach-stop", "rootworm-stop", "trader-hunter",
                  "shrine-blessing", "communion"}   # the forge, the landing, the pool and the Hist stand outdoors
OUTDOOR_DETAIL = ("stall", "forge", "tanning")     # a service the record sets at a stall (Skyrim's outdoor market)
STATED = {"store", "shrine", "quest"}   # draft.plan.indoors.buildings `holds` that is a reason to enter an empty room


def lab(s: dict) -> str:
    """A stop in words: a person's ("Hulzeeth's work spot"), a door's, the map marker."""
    if s["what"] == "map marker":
        return "the place's map marker"
    if s["what"].startswith("("):
        return f"{s['name']} {s['what']}"
    return f"{s['name']}'s {s['what']}"


def art(kind: str) -> str:
    return ("an " if kind[:1] in "aeiou" else "a ") + kind


# ---------- reading ----------
def jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()] if Path(p).exists() else []


def place_kind(place_id: str, db: Path = DB) -> str:
    from tools.places import variant
    rec = variant.record_id(place_id)
    for r in jsonl(db / "place.jsonl"):
        if r.get("id") == rec:
            return r.get("place_kind_id") or "outpost"
    return "outpost"


def disposition(place_id: str, db: Path = DB) -> str | None:
    """The place record's disposition (place_danger.disposition_id: friendly, wary, hostile, ...)."""
    from tools.places import variant
    rec = variant.record_id(place_id)
    for r in jsonl(db / "place_danger.jsonl"):
        if r.get("place_id") == rec:
            return r.get("disposition_id")
    return None


def judged(things: list[dict], hostile_held: bool) -> list[dict]:
    """What the hostile rule reads of a place's quest things: its hostiles, its hidden things and what a hostile
    guards (a quest thing within GROUP_M of one). In a hostile-held place the hostiles are its own people and what
    they guard is theirs: only its hidden things are judged."""
    hostiles = [t for t in things if t["what"] == "hostile"]
    hidden = [t for t in things if t["what"] == "hidden"]
    if hostile_held:
        return hidden
    guarded = [dict(t, what="hidden (guarded by a hostile)") for t in things if t["what"] == "thing" and any(
        math.dist(t["pos"][:2], h["pos"][:2]) < GROUP_M * M for h in hostiles)]
    return hostiles + hidden + guarded


def creature(p: dict) -> bool:
    """A quest placement that is a creature or a beast, not a person: not a person at all, or a person whose ref, name
    or template names a creature (the quest form's own creature words)."""
    if p.get("kind") != "person":
        return True
    from tools.questform.proven import CREATURE_WORDS
    words = " ".join(str(v) for v in (p.get("ref"), p.get("name"), (p.get("base") or {}).get("id"))).lower()
    return any(w in words for w in CREATURE_WORDS)


def placements(records: list[dict]) -> dict[tuple[str, str], dict]:
    """(quest id, ref) -> the record's placement row."""
    out = {}
    for q in records:
        for p in q.get("placements") or []:
            if isinstance(p, dict) and p.get("ref"):
                out[(q.get("id"), p["ref"])] = p
    return out


def stops(files: dict, refs: dict) -> list[dict]:
    """Every friendly stop outdoors: {name, pos (x, y), what}."""
    out = []

    def at(a, who, what):
        if not isinstance(a, dict) or (a.get("space") or "exterior") != "exterior":
            return
        p = a.get("pos") or (refs.get(a.get("ref")) or {}).get("pos")
        if p:
            out.append({"name": who, "pos": [float(p[0]), float(p[1])], "what": what})
    for who in files.get("people") or []:
        nm = who.get("name") or who.get("id")
        at(who.get("bed"), nm, "bed")
        at(who.get("work"), nm, "work spot")
        for r in who.get("routine") or []:
            at(r.get("at"), nm, f"{r.get('kind')} stop")
    for r in refs.values():
        if r.get("kind") == "door" or r.get("map_marker"):
            to = (r.get("door") or {}).get("to_space")
            out.append({"name": f"the door to {to}" if to else ("a door" if r.get("kind") == "door" else "the place"),
                        "pos": [float(r["pos"][0]), float(r["pos"][1])],
                        "what": f"({r['id'].split('.')[-1]})" if r.get("kind") == "door" else "map marker"})
    seen, uniq = set(), []
    for s in out:
        k = (s["name"], round(s["pos"][0] / 64), round(s["pos"][1] / 64))
        if k not in seen:
            seen.add(k)
            uniq.append(s)
    return uniq


# ---------- sight ----------
class Sight:
    """Line of sight over a ground (height(x, y)) and solid pieces (look/geom piece dicts) by their meshes."""

    def __init__(self, ground, pieces: list[dict]):
        from tools.places.look import geom
        self.ground = ground
        from tools.places import shape
        # a tree stands in the way by its wood alone (trunk, log, stump: its opaque shapes), never by its leaves
        self.pieces = [dict(p, model=p["model"] + shape.WOOD) if p.get("kind") == "tree" and p.get("model") else p
                       for p in pieces if geom.solid(p) and p.get("kind") not in ("plant", "groundcover", "light", "clutter")]
        self._posed = {}
        self._box = {}
        for p in self.pieces:
            lo, hi = geom.aabb(p)
            self._box[p["id"]] = (np.asarray(lo, float), np.asarray(hi, float))

    def posed(self, p):
        if p["id"] not in self._posed:
            from tools.places import shape
            self._posed[p["id"]] = shape.Posed(p)
        return self._posed[p["id"]]

    def gz(self, x, y, default):
        g = self.ground.height(x, y)
        return default if g is None else g

    def holds(self, p, a) -> bool:
        """Whether point a lies inside piece p's column (between its mesh's under and top at a's x, y)."""
        blo, bhi = self._box[p["id"]]
        if not (blo[0] <= a[0] <= bhi[0] and blo[1] <= a[1] <= bhi[1] and blo[2] <= a[2] <= bhi[2]):
            return False
        S = self.posed(p)
        u, top = S.at(a[0], a[1], "under"), S.at(a[0], a[1], "top")
        return u is not None and top is not None and u + 4 < a[2] < top - 4

    def blocker(self, a, b) -> str | None:
        """What stands between eye point a and point b (3D), or None when b is seen."""
        d = math.dist(a[:2], b[:2])
        n = max(2, int(d / SAMPLE))
        lo = np.minimum(a, b) - 1
        hi = np.maximum(a, b) + 1
        near = [p for p in self.pieces if np.all(self._box[p["id"]][1][:2] >= lo[:2]) and np.all(self._box[p["id"]][0][:2] <= hi[:2])]
        # a piece the eye itself stands inside is the room's shell (a ship's hull, a hall's walls): no solid column,
        # so it is struck by its real triangles, the segment's first crossing of a wall, deck or beam of it
        shells = [p for p in near if self.holds(p, a)]
        near = [p for p in near if p not in shells]

        def struck(p) -> bool:
            from tools.places.look import rays
            o, dv = np.asarray(a, float), np.asarray(b, float) - np.asarray(a, float)
            ln = float(np.linalg.norm(dv))
            h = rays.hit_tris(rays.world_tris(p), o, dv / ln) if ln > 0 else None
            return bool(h and h[0] < ln - 4)

        for p in shells:
            if struck(p):
                return p["id"]
        clear = set()       # pieces round the eye whose column stands there but whose triangles do not (a cave's roof
        #                     beside the hole the eye stands under)
        for i in range(1, n):
            t = i / n
            x, y, z = (a[k] + (b[k] - a[k]) * t for k in range(3))
            g = self.ground.height(x, y)
            if g is not None and g > z + 8:
                return "the ground"
            for p in near:
                blo, bhi = self._box[p["id"]]
                if not (blo[0] <= x <= bhi[0] and blo[1] <= y <= bhi[1] and blo[2] <= z <= bhi[2]):
                    continue
                S = self.posed(p)
                u, top = S.at(x, y, "under"), S.at(x, y, "top")
                if p["id"] not in clear and u is not None and top is not None and u - 4 <= z <= top + 4:
                    if np.all(blo <= np.asarray(a, float)) and np.all(np.asarray(a, float) <= bhi) and not struck(p):
                        clear.add(p["id"])
                        continue
                    return p["id"]
        return None


# ---------- the checks ----------
def must_be_unseen(t: dict, rows: list[dict] | None = None) -> tuple[bool, str]:
    """Whether a judged thing is sight-tested, and the rule that says so: the plan's hostiles row for it (`unseen`,
    with its reasoning) where there is one, else the default by kind (a hidden thing and a hostile person: yes; a
    creature or a beast: no)."""
    for r in rows or []:
        if isinstance(r, dict) and r.get("id") == t["id"] and isinstance(r.get("unseen"), bool):
            why = str(r.get("reasoning") or r.get("why") or "no reason given").strip()
            return r["unseen"], f"the plan's hostiles row: unseen {str(r['unseen']).lower()} ({why[:120]})"
    if t["what"].startswith("hidden"):
        return True, "default: a thing the story needs unfound"
    if t.get("creature"):
        return False, "default: a creature or beast, part of the marsh: the distance alone"
    return True, "default: a hostile person"


def hostile_findings(things: list[dict], st: list[dict], kind: str, sight: Sight | None,
                     rows: list[dict] | None = None, rules: list[dict] | None = None) -> list[dict]:
    """things: {id, name, what (hostile|hidden), pos (x, y, z), water?, creature?}. Each nearer than the rule, or seen
    where it must be unseen (must_be_unseen); `rules`, when given, gets a row per thing saying which rules applied."""
    need = HOSTILE_M.get(kind, DEFAULT_M)
    out = []
    for t in things:
        lim = WATER_M if t.get("water") else need
        near = sorted(((math.dist(t["pos"][:2], s["pos"]) / M, s) for s in st), key=lambda v: v[0])
        if not near:
            continue
        d, s = near[0]
        unseen, why = must_be_unseen(t, rows)
        (rules if rules is not None else []).append({"check": "rule", "id": t["id"], "unseen": unseen,
                    "say": f"{t['name']} ({t['what']}): {lim:.0f} m distance, nearest stop {d:.0f} m; sight "
                           + ("tested" if unseen else "not tested") + f": {why}"})
        if d < lim:
            out.append({"check": "hostile", "id": t["id"], "what": t["what"],
                        "say": f"{t['name']} ({t['what']}) stands {d:.0f} m from {lab(s)}; the rule is "
                               f"{lim:.0f} m for {art(kind)}: {lim - d:.0f} m short", "near": s, "m": round(d, 1)})
        if sight is None or not unseen or t.get("staged"):
            continue
        tz = t["pos"][2] + (EYE if t.get("person") else THING_H)
        for d2, s2 in near:
            if d2 > SIGHT_M:
                break
            sz = sight.gz(s2["pos"][0], s2["pos"][1], t["pos"][2]) + EYE
            if sight.blocker([s2["pos"][0], s2["pos"][1], sz], [t["pos"][0], t["pos"][1], tz]) is None:
                out.append({"check": "hostile", "id": t["id"], "what": t["what"], "sight": True, "m": round(d2, 1),
                            "say": f"{t['name']} ({t['what']}) is in plain sight of {lab(s2)} "
                                   f"{d2:.0f} m off (nothing between them)", "near": s2})
                break
    return out


def depth_findings(items: list[dict], ground, support=None) -> list[dict]:
    """items: {id, name, pos, chest?, check_high?}. ground.height(x, y); support(x, y, z) -> id or None."""
    out = []
    for it in items:
        g = ground.height(it["pos"][0], it["pos"][1])
        if g is None:
            continue
        below = g - it["pos"][2]
        lim = CHEST_DEEP if it.get("chest") else DEEP
        if below > lim:
            out.append({"check": "depth", "id": it["id"], "m": round(below / M, 1),
                        "say": f"{it['name']} stands {below / M:.1f} m under the {it.get('floor', 'ground')} "
                               f"(the most allowed is {lim / M:.0f} m)"})
        elif it.get("check_high") and -below > HIGH and (support is None or support(*it["pos"]) is None):
            out.append({"check": "depth", "id": it["id"], "m": round(-below / M, 1),
                        "say": f"{it['name']} stands {-below / M:.1f} m above the ground with nothing solid under it"})
    return out


def _give_words(files: dict) -> dict:
    """{seq: words} of the place's gives (a service row refers to its give by seq: draft/people.service_row)."""
    pid = (files.get("place") or {}).get("place_id")
    if not pid:
        return {}
    from tools.places.draft.people import give_words
    return give_words(pid)


def indoor_findings(files: dict, kind: str) -> list[dict]:
    people = files.get("people") or []
    words = _give_words(files) if any(p.get("services") for p in people) else {}
    rooms = [s for s in files.get("spaces") or {} if s != "exterior"]
    svc_in = svc_out = 0
    day = {"in": 0, "out": 0}
    # a room the plan gives a stated reason to enter with nobody in it (a store, a shrine, a quest's room)
    plan = (((files.get("place") or {}).get("draft") or {}).get("plan") or {}).get("indoors") or {}
    rows = plan.get("buildings")
    rows = rows if isinstance(rows, list) else []   # a plan of the older form says its buildings in prose: no room stated
    busy = {b["space"] for b in rows if isinstance(b, dict) and b.get("holds") in STATED and b.get("why")}
    for who in people:
        work_space = ((who.get("work") or {}).get("space")) or "exterior"
        for s in who.get("services") or []:
            if s.get("kind") in ("inn-room",):
                continue
            if work_space != "exterior":
                svc_in += 1
                busy.add(work_space)
            elif s.get("kind") not in OUTDOOR_TRADES and not any(w in (words.get(s.get("seq")) or "").lower()
                                                                 for w in OUTDOOR_DETAIL):
                svc_out += 1
        if (who.get("role") or "") in ("guard", "hostile"):
            for r in who.get("routine") or []:   # a guard awake in a room by day (the watch at its post) is someone there
                sp = ((r.get("at") or {}).get("space")) or "exterior"
                hours = range(int(r.get("start", 0)), int(r.get("start", 0)) + int(r.get("hours", 0)))
                if sp != "exterior" and r.get("kind") != "sleep" and any(8 <= h % 24 < 20 for h in hours):
                    busy.add(sp)
            continue
        for r in who.get("routine") or []:
            sp = ((r.get("at") or {}).get("space")) or "exterior"
            for h in range(int(r.get("start", 0)), int(r.get("start", 0)) + int(r.get("hours", 0))):
                if 8 <= h % 24 < 20:
                    day["in" if sp != "exterior" else "out"] += 1
                    if sp != "exterior" and r.get("kind") != "sleep":
                        busy.add(sp)
    tot = svc_in + svc_out
    dtot = day["in"] + day["out"]
    sv = svc_in / tot if tot else None
    dv = day["in"] / dtot if dtot else None
    empty = sorted(r for r in rooms if r not in busy)
    rule = INDOORS.get(kind)
    out = [{"check": "indoors", "kind": kind, "services_in": svc_in, "services_out": svc_out, "day_in": dv,
            "rooms": len(rooms), "rooms_empty_by_day": empty,
            "say": f"{art(kind)}: services indoors {svc_in} of {tot}" + (f" ({sv:.0%})" if sv is not None else "")
                   + (f"; day hours indoors {dv:.0%}" if dv is not None else "")
                   + f"; {len(empty)} of {len(rooms)} rooms with no service and nobody by day"
                   + (f" ({', '.join(empty)})" if empty else "")}]
    if rule:
        if sv is not None and sv < rule[0]:
            out.append({"check": "indoors", "say": f"services indoors {sv:.0%}, below {rule[0]:.0%} for {art(kind)}"})
        if dv is not None and dv < rule[1]:
            out.append({"check": "indoors", "say": f"day hours indoors {dv:.0%}, below {rule[1]:.0%} for {art(kind)}"})
        if empty:
            out.append({"check": "indoors", "say": f"enterable rooms with nobody and no service by day: {', '.join(empty)}"})
    return out


class LowestFloor:
    """A room's lowest walked floor everywhere in it: a thing on a lower storey is never under an upper one."""

    def __init__(self, floor):
        self.z = getattr(floor, "zmin", None)

    def height(self, x, y):
        return self.z


# ---------- one place ----------
def ecology_near(centre, reach: float, out_dir: Path | None = None) -> list[dict]:
    """The world's hostile ecology actors within reach of centre (out/newworld/plugin/ecology/cy*.jsonl)."""
    d = out_dir or next((r / "out" / "newworld" / "plugin" / "ecology" for r in (ROOT, *ROOT.parents)
                         if (r / "out" / "newworld" / "plugin" / "ecology").is_dir()), None)
    if d is None:
        return []
    got = []
    cy0 = math.floor(centre[1] / 4096)
    for cy in range(cy0 - 3, cy0 + 4):
        for row in jsonl(d / f"cy{cy:+04d}.jsonl"):
            if row.get("hostile") and math.dist((row["x"], row["y"]), centre[:2]) < reach:
                got.append(row)
    return got


def check_place(place_id: str, sight: bool = True, places: Path = PLACES, ecology: bool = True, staged: bool = False) -> dict:
    """staged: also judge, by distance alone, a hostile a quest stage switches on (it fights whoever is near when it comes)."""
    from tools.places import quest_spots
    from tools.places.look import geom
    from tools.places.look.scene import Scene
    sc = Scene(place_id, places=places)
    files = sc.files
    kind = place_kind(place_id)
    refs = sc.refs
    st = stops(files, refs)
    pl = placements(quest_spots.records())
    things, items = [], []
    friendly_quest = []
    rows = files.get("quests") or []
    for q in rows:
        p = pl.get((q.get("quest"), q.get("ref"))) or {}
        if (q.get("space") or "exterior") != "exterior" or not q.get("pos"):
            continue
        name = p.get("name") or q["ref"]
        pos = [float(v) for v in q["pos"][:3]]
        items.append({"id": q["id"], "name": name, "pos": pos, "check_high": p.get("kind") in ("thing", "container"),
                      "chest": False})
        if p.get("enabled") is False and not (staged and p.get("hostile")):
            continue                                        # a stage brings it: it may stand among the people
        if p.get("hostile"):
            things.append({"id": q["id"], "name": name, "what": "hostile", "pos": pos, "person": p.get("kind") == "person",
                           "creature": creature(p), "staged": p.get("enabled") is False})
        elif q.get("hidden"):
            things.append({"id": q["id"], "name": name, "what": "hidden", "pos": pos})
        elif p.get("kind") == "person":
            friendly_quest.append({"name": name, "pos": pos[:2], "what": "spot"})
        elif p.get("kind") in ("thing", "container"):
            things.append({"id": q["id"], "name": name, "what": "thing", "pos": pos})
    held = disposition(place_id) == "hostile"
    judged_ = judged(things, held)
    st = st + friendly_quest
    centre = np.mean([s["pos"] for s in st], axis=0).tolist() if st else [0.0, 0.0]
    if ecology:
        for row in ecology_near(centre, (SIGHT_M + float(files["place"].get("radius_m") or 60)) * M):
            z = row.get("z", sc.ground.height(row["x"], row["y"]) or 0.0)
            judged_.append({"id": row["id"], "name": f"the world's {row['kind']}", "what": "hostile (world ecology)",
                            "pos": [row["x"], row["y"], z], "person": True, "creature": True,
                            "water": str(row.get("hab", "")).startswith("water")})
    S = Sight(sc.ground, sc.pieces + sc.world) if sight else None
    draft = files["place"].get("draft") or {}
    rules: list[dict] = []
    found = hostile_findings(judged_, st, kind, S, (draft.get("plan") or {}).get("hostiles"), rules)
    found += rules
    if held:
        n = sum(1 for t in things if t["what"] == "hostile")
        found.append({"check": "held", "say": f"a hostile-held place (its record's disposition is hostile): its {n} "
                                              f"quest hostiles and what they guard stand among its people, not judged"})
    for r in refs.values():
        if r.get("kind") in DEPTH_KINDS and r.get("pos"):
            items.append({"id": r["id"], "name": f"{r.get('kind')} {r['id'].split('.')[-1]}", "pos": r["pos"],
                          "chest": bool(r.get("unseen"))})
    support = (lambda x, y, z: geom.support_under(sc.pieces + sc.world, x, y, z, 24.0))
    found += depth_findings(items, sc.ground, support)
    for sid, sp in (files.get("spaces") or {}).items():
        if sid == "exterior":
            continue
        try:
            room = Scene(place_id, places=places, space=sid)
        except Exception:      # a room whose bundle is not built: its floor is unknown
            continue
        rit = [{"id": q["id"], "name": (pl.get((q.get("quest"), q.get("ref"))) or {}).get("name") or q["ref"],
                "pos": [float(v) for v in q["pos"][:3]], "floor": f"floor of {sid}"}
               for q in rows if q.get("space") == sid and q.get("pos")]
        rit += [{"id": r["id"], "name": f"{r.get('kind')} {r['id'].split('.')[-1]} in {sid}", "pos": r["pos"], "floor": f"floor of {sid}",
                 "chest": bool(r.get("unseen"))}
                for r in room.refs.values() if r.get("kind") in DEPTH_KINDS and r.get("pos") and r["id"].startswith(place_id)]
        found += depth_findings(rit, LowestFloor(room.ground))
    found += indoor_findings(files, kind)
    acc = {i for a in (draft.get("accepted_checks") or []) if a.get("check") == "spacing" for i in a.get("ids") or []}
    found += stale_accepts(acc, found)
    failing = [f for f in found if f["check"] in ("hostile", "depth") and f.get("id") not in acc]
    return {"place": place_id, "kind": kind, "hostile_held": held, "stops": len(st), "findings": found, "failing": len(failing)}


def stale_accepts(acc: set, found: list[dict]) -> list[dict]:
    """An accepted id no finding names any more: most often a creature's sight finding, which is no longer made (sight
    is tested only for what must be unseen). Said plainly, never failing: drop the id from draft.accepted_checks."""
    named = {f.get("id") for f in found if f["check"] in ("hostile", "depth")}
    rules = {f["id"]: f for f in found if f["check"] == "rule"}
    out = []
    for i in sorted(acc - named):
        r = rules.get(i)
        why = ("its sight is not tested now (" + r["say"].split(": ", 2)[-1] + ") and it meets the distance"
               if r is not None and not r["unseen"] else "nothing this check finds names it now")
        out.append({"check": "stale accept", "id": i,
                    "say": f"draft.accepted_checks accepts {i} for spacing, but {why}: drop it from the row"})
    return out


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("spacing")
def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="spacing")
    ap.add_argument("places", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-sight", action="store_true")
    a = ap.parse_args(argv)
    bad = 0
    for pid in a.places:
        r = check_place(pid, sight=not a.no_sight)
        bad += r["failing"]
        if a.json:
            print(json.dumps(r, default=str))
            continue
        print(f"spacing {pid} ({r['kind']}, {r['stops']} friendly stops): {r['failing']} failing")
        for f in r["findings"]:
            print(f"  [{f['check']}] {f['say']}" + (f"  ({f['id']})" if f.get("id") else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
