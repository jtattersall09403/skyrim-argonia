"""Talk for one drafted place of the new world: its talkers and one speaker brief each (the skill talk-write).

A place's talkers are everyone the player can walk up to there: the people of the place's people source
(`newworld/sources/people/<place>.json`, written by place-people) with their placement (`newworld/places/<place>/
people.jsonl`: work spot, bed), and every quest person a quest places at the place (`quests.jsonl`), whose lines
come from the quest record. Each brief is built from records alone:

- who the person is: the people source (name, race, sex, culture, household and its ties, role, trade, wealth band,
  every note) and the race's voice card (dialogue-write/voices.md);
- the place: its record and notes, its region and culture, its dangers and gives (the new world's database,
  `newworld/story/data`, through tools/argonia_world/db.py);
- where the person stands: the named things near their spot (the place's exterior refs, named by talk_route.LANDMARK
  from their base's model; each building by the name its door shows; each court and square of a kit-built place by
  its kit name) with a compass point and a word for how far, never a count; a person with a spot always has it filled;
- directions: from the person's own spot to the place's head, those who serve and each way out, each a walk measured
  on the place's built walking mesh (tools/places/reach.py, the reach tool's own solver), told as legs between the
  named things passed, each with its side and a word for how far;
- what a new player knows here (talk_knows.py): the player-knows list, and a gloss from the lore for each of the
  person's own terms outside it;
- a shared matter (the place's quarrel): told in full by the speakers nearest it, the rest pointed to them;
- the story: every quest anchored at or placing people in the place, and for a quest person their knowledge;
- the echo window (the place is one window: the player hears its people one after another): each fact of the place
  has one holder, the person whose work or story it belongs to; the others are pointed to the holder.

The written lines are kept at `newworld/story/talk/<place id>/<person id>.tsv` (`<topic>\t<text>` per line; the topics
and their menu prompts in `newworld/story/talk/topics.json`) and built into the running quest ARG_Talk by the seed
(tools/ArgoniaPlugin/Talk.cs `Talk.Place`), each person's INFOs gated to their placed ref (`actor:<person id>` of the
place's formids.json).

    python3 -m tools.argonia_world.talk_place talkers --place outpost-m6-m66
    python3 -m tools.argonia_world.talk_place briefs  --place outpost-m6-m66 --out DIR   # one BRIEF per talker
    python3 -m tools.argonia_world.talk_place brief   --place outpost-m6-m66 --person ID --out BRIEF.md
      [--root TREE]   the tree whose place files and records are read (default this one)
      [--built DIR]   the built game files whose walking mesh measures the routes (as reach's --out)
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sys
from pathlib import Path

import yaml

from tools.argonia_world import db, owing, personality, talk_knows
from tools.argonia_world import talk_route as tr

NW = db.REPO / "newworld"
PEOPLE_SRC = NW / "sources/people"
PLACES = NW / "places"
QUESTS = NW / "story/quests"
VOICES = db.REPO / ".claude/skills/dialogue-write/voices.md"
UNITS_M = tr.UNITS_M
STATION_WORDS = {"cooking-pot": ("cooking fire", "cook"), "forge": ("forge", "smith"), "tanning-rack": ("tanning rack", "tann"),
                 "smelter": ("smelter", "smith"), "alchemy-lab": ("alchemy table", "alchem"),
                 "enchanting-table": ("enchanting table", "enchant"), "workbench": ("workbench", "smith"),
                 "grindstone": ("grindstone", "smith")}   # a station's spoken word, and the trade of the one who works it
OWN_NAME_R = 1400        # units (20 m): a generic piece this near a door or station the place names is that thing
PASS_M = 20              # metres: a thing within this of a walk's line is passed on the way
LANDMARK_BY = 25          # metres: a person is "by" the named thing nearest their spot within this
NEAR_THINGS = 4          # named things told round a person's work spot
NEAR_PLACES = 4          # nearest places told
RUMOUR_TELLERS = 2       # a quest rumour is carried by at most this many people of a place (talk-write rule 5)
# a shared matter (the quarrel) is told in full by this many speakers, the rest pointed to them: the owner's rule B68
# (dialogue-write/bans.yaml: "a lore fact said by two or three is fine") puts the most at two speakers plus the shared
# answer, three tellings in all
MATTER_TELLERS = 2
LEG_PASS_M = 15           # metres: a named thing this near the walked line is passed (a street's width either side)
LEGS = tr.MAX_LEGS        # Morrowind gives two to four legs; a told route never has more

# Which of the place's notes belongs to whom: a note aspect to the roles whose work or standing it is, first match.
HOLDER = {
    "economy": ("trader", "trap", "fisher", "farmer", "cook", "head"),
    "dangers": ("guard", "warden", "hunter"),
    "history": ("elder", "head", "apothecary"),
    "people": ("priest", "head", "elder", "apothecary"),
    "present": ("head", "guard", "warden"),
}
TOLD_ASPECTS = ("present", "look", "under", "economy", "dangers", "history", "people")
TOPICS = ["talk.greet-stranger", "talk.greet-friend", "talk.self", "talk.place", "talk.work", "talk.directions"]


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()] if p.exists() else []


def _bundle_bases(pid: str) -> dict[str, dict]:
    """The place's base records (model, editor id) from its draft bundle under out/ (this tree's, else the main
    tree's when run from a lane's worktree); empty when no bundle is built."""
    roots = [db.REPO]
    common = db.REPO / ".git"
    if common.is_file():   # a lane's worktree: its .git file names the main tree's git dir
        gitdir = pathlib.Path(common.read_text().split("gitdir:", 1)[1].strip())
        roots.append(gitdir.parents[2])
    for r in roots:
        p = r / "out/places/bundles" / f"draft.{pid}" / "bases.jsonl"
        if p.exists():
            return {b["key"]: b for b in _jsonl(p)}
    return {}


def metres(dx: float, dy: float) -> float:
    return math.hypot(dx, dy) / UNITS_M


def how_far(m: float) -> str:
    return tr.band_words(tr.band(m))


def topic_prompts() -> dict[str, str]:
    """Each topic's on-screen prompt (newworld/story/talk/topics.json): the words the player picks before the answer."""
    f = Path(__file__).resolve().parents[2] / "newworld/story/talk/topics.json"
    return json.loads(f.read_text()) if f.exists() else {}


def voice_row(race_name: str) -> str:
    for line in VOICES.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0].lower() == (race_name or "").lower():
            return " | ".join(cells[1:])
    return f"no voice card for {race_name!r}"


def _role_words(p: dict) -> str:
    return f"{p.get('role') or ''} {p.get('trade') or ''} {p.get('household_role') or ''}".lower()



def the(name: str) -> str:
    """A building's name as said in a route: "the Feather Exchange" for a name of its own article ("The Feather
    Exchange") or none, and a person's house ("Nolu-Jeel's House") with no article."""
    bare = name[4:] if name.startswith("The ") else name
    first = bare.split(" ", 1)[0]
    return bare if first.endswith("'s") and first[:1].isupper() else f"the {bare}"

class Place:
    """One drafted place's talk inputs, read from the committed place files and the new world's database."""

    def __init__(self, pid: str, w=None, root: Path | None = None, built: Path | None = None,
                 unplaced: dict[str, str] | None = None) -> None:
        self.pid = pid
        self.unplaced = unplaced   # a place not taken in yet: its rooms' and spots' names (see --unplaced)
        self.nw = Path(root or db.REPO) / "newworld"
        self.people_src, self.places, self.quests_dir = (self.nw / "sources/people", self.nw / "places",
                                                         self.nw / "story/quests")
        self.built = built
        self._walk = None
        src = self.people_src / f"{pid}.json"
        if not src.exists():
            raise SystemExit(f"{pid}: no people source {src.relative_to(db.REPO)} (run place-people first)")
        self.src = json.loads(src.read_text())
        self.w = w if w is not None else db.open(self.nw)
        self.rec = self.w.query("SELECT * FROM place WHERE id = ?", pid)
        if not self.rec:
            raise SystemExit(f"{pid}: no place record")
        self.rec = dict(self.rec[0])
        lk = json.loads((self.people_src / "lookups.json").read_text())
        self.race_name = {r["id"]: r["name"] for r in lk.get("race", [])}
        self.placement = {r["id"]: r for r in _jsonl(self.places / pid / "people.jsonl")}
        self.refs = _jsonl(self.places / pid / "spaces/exterior/refs.jsonl")
        self.quest_spots = _jsonl(self.places / pid / "quests.jsonl")
        self.people = []
        for p in self.src.get("people", []):
            if p.get("status", "alive") != "alive":
                continue
            p = dict(p)
            p["household_role"] = (p.get("household") or {}).get("role")
            self.people.append(p)
        self.by_id = {p["id"]: p for p in self.people}
        self.landmarks = self._landmarks()
        self.quests = self._quests()

    # --- the place -------------------------------------------------------------------------------------------
    def notes(self) -> dict[str, str]:
        rows = self.w.query("SELECT aspect_id, text FROM place_note WHERE place_id = ?", self.pid)
        return {r["aspect_id"]: r["text"] for r in rows}

    def region(self) -> dict:
        r = self.w.query("SELECT * FROM region WHERE id = ?", self.rec["region_id"])
        return dict(r[0]) if r else {}

    def culture(self, cid: str | None = None) -> dict:
        r = self.w.query("SELECT * FROM culture WHERE id = ?", cid or self.rec["culture_id"])
        return dict(r[0]) if r else {}

    def gives(self) -> list[dict]:
        return [dict(r) for r in self.w.query("SELECT * FROM place_give WHERE place_id = ? ORDER BY seq", self.pid)]

    def travel(self) -> list[dict]:
        rows = self.w.query("SELECT * FROM travel_route WHERE from_place_id = ? OR to_place_id = ?", self.pid,
                            self.pid)
        return [dict(r) for r in rows]

    def nearest_places(self, n: int = NEAR_PLACES) -> list[tuple[str, str, float]]:
        x, y = self.rec["world_x"], self.rec["world_y"]
        rows = self.w.query("SELECT id, name, world_x, world_y FROM place WHERE id != ? AND world_x IS NOT NULL "
                            "AND name IS NOT NULL", self.pid)
        out = sorted(((r["name"], tr.compass(r["world_x"] - x, r["world_y"] - y),
                       metres(r["world_x"] - x, r["world_y"] - y)) for r in rows), key=lambda t: t[2])
        return out[:n]

    # --- the things a person would name ----------------------------------------------------------------------
    def _landmarks(self) -> list[dict]:
        bases = _bundle_bases(self.pid)
        out: list[dict] = []
        f = self.places / self.pid / "approaches.json"
        named = {ref: lm["name"] for lm in (json.loads(f.read_text()).get("landmarks", []) if f.exists() else [])
                 for ref in lm.get("refs", [])}
        for r in self.refs:
            mm = r.get("map_marker")
            if mm and mm.get("Name"):
                continue                      # the place itself, never a waypoint (talk_route OWN)
            if r["id"] in named:              # the place's own landmark, whatever its model
                if not any(o["phrase"] == named[r["id"]] for o in out):
                    out.append({"ref": r["id"], "kind": "named", "phrase": named[r["id"]], "weight": 10,
                                "x": r["pos"][0], "y": r["pos"][1]})
                continue
            b = bases.get(r.get("base"), {})
            s = f"{b.get('model') or ''} {b.get('edid') or ''} {r.get('edid') or ''}".lower()
            if not s.strip() or tr.NOT_LANDMARK.search(s):
                continue
            hit = next(((k, ph, wt) for k, rx, ph, wt, _ in tr.LANDMARK_RX if rx.search(s)), None)
            if hit is None:
                continue
            k, ph, wt = hit
            ph = named.get(r["id"], ph)       # the place's own name for its landmark (approaches.json)
            x, y = r["pos"][0], r["pos"][1]
            if any(o["phrase"] == ph and math.hypot(o["x"] - x, o["y"] - y) < tr.SAME for o in out):
                continue                      # one thing in pieces (a living and a dead twin, a dock's planks)
            out.append({"ref": r["id"], "kind": k, "phrase": ph, "weight": wt, "x": x, "y": y})
        # what the place itself calls its buildings and stations: a room's door by the name the door shows, a
        # station by its worker; each stands in for the generic piece it sits in
        refs = {r["id"]: r for r in self.refs}
        own: list[dict] = []
        for sp in sorted((self.places / self.pid / "spaces").glob("*/space.json")):
            d = json.loads(sp.read_text())
            door = refs.get(d.get("door_from") or "") or self.room_door(sp.parent.name)
            if door and d.get("name") and not any(o["phrase"] == the(d["name"]) and o["kind"] == "door" for o in own):
                own.append({"ref": door["id"], "kind": "door", "phrase": the(d["name"]), "weight": 9,
                            "x": door["pos"][0], "y": door["pos"][1]})
        pj = self.places / self.pid / "place.json"
        found = (json.loads(pj.read_text()).get("stations") or {}).get("found", {}) if pj.exists() else {}
        for kind, ids in found.items():
            for sid in ids:
                st = refs.get(sid)
                if not st:
                    continue
                x, y = st["pos"][0], st["pos"][1]
                word, trade = STATION_WORDS.get(kind, (kind.replace("-", " "), None))
                who = [p for p in self.people if trade and trade in (p.get("trade") or "").lower()]
                own.append({"ref": sid, "kind": "station", "phrase": f"{who[0]['name']}'s {word}" if len(who) == 1
                            else f"the {word}", "weight": 8, "x": x, "y": y})
        # a kit-built place's courts, squares and passages: the kit's own name for each ground piece ("Ground Fish
        # court", "Public Fish court"), at the middle of its pieces
        courts: dict[str, list] = {}
        for r in self.refs:
            sec = (r.get("kit") or {}).get("section") or ""
            m = re.match(r"(?:Ground|Public) (.+)$", sec)
            if m and r.get("pos"):
                courts.setdefault(m.group(1), []).append(r)
        for name, rs in sorted(courts.items()):
            x = sum(r["pos"][0] for r in rs) / len(rs)
            y = sum(r["pos"][1] for r in rs) / len(rs)
            own.append({"ref": rs[0]["id"], "kind": "court", "phrase": the(name), "weight": 7, "x": x, "y": y})
        # a generic piece beside one the place names is that same thing: the place's name stands for it
        out = [o for o in out if (o["ref"] in named or not any(math.hypot(o["x"] - n["x"], o["y"] - n["y"]) < OWN_NAME_R
                                                                for n in own))
               and not (o["ref"] not in named and any(n["kind"] == o["kind"] and n["ref"] in named
                                                      and math.hypot(o["x"] - n["x"], o["y"] - n["y"]) < tr.SAME
                                                      for n in out))] + own
        # a generic piece of a kind the place names elsewhere is "the other" one ("the other hut")
        for o in out:
            word = o["phrase"].split()[-1].lower()
            if o["kind"] not in ("door", "station", "court") and o["ref"] not in named and any(
                    n["phrase"].split()[-1].lower() == word for n in own):
                o["phrase"] = f"the other {word}"
        return out

    def room_door(self, space: str) -> dict | None:
        """The exterior door that leads into a room: its space's `door_from`, else the door whose `door.to_space`
        names it (a kit-built place's doors)."""
        f = self.places / self.pid / "spaces" / str(space) / "space.json"
        d = json.loads(f.read_text()).get("door_from") if f.exists() else None
        ref = next((r for r in self.refs if r["id"] == d), None) if d else None
        return ref or next((r for r in self.refs if ((r.get("door") or {}).get("to_space")) == space), None)

    def has_spot(self, pid: str) -> bool:
        pl = self.placement.get(pid) or {}
        return bool(pl.get("work") or pl.get("bed") or pl.get("routine"))

    def spot(self, pid: str) -> tuple[float, float] | None:
        """Where the person is by day, in the exterior's units: their work spot, else the longest of their daytime
        routine stops, else their bed, whichever is outside; for one who keeps indoors, their room's door (an indoor
        position is in its room's own units and never measured against the exterior)."""
        pl = self.placement.get(pid) or {}
        day = sorted((r for r in pl.get("routine") or [] if 6 <= r.get("start", 0) < 20),
                     key=lambda r: -r.get("hours", 0))
        for at in [pl.get("work") or {}, *(r.get("at") or {} for r in day), pl.get("bed") or {}]:
            if at.get("space", "exterior") != "exterior":
                continue
            if at.get("pos"):
                return tuple(at["pos"][:3])
            ref = next((r for r in self.refs if r["id"] == at.get("ref")), None)
            if ref:
                return tuple(ref["pos"][:3])
        room = self.indoors(pid)
        ref = self.room_door(room) if room else None
        return (ref["pos"][0], ref["pos"][1], ref["pos"][2]) if ref else None

    def outdoors(self, pid: str) -> bool:
        pl = self.placement.get(pid) or {}
        return any((a or {}).get("space", "exterior") == "exterior"
                   for a in [pl.get("work"), pl.get("bed"), *(r.get("at") for r in pl.get("routine") or []
                                                            if 6 <= r.get("start", 0) < 20)] if a)

    def space_name(self, space: str) -> str:
        f = self.places / self.pid / "spaces" / space / "space.json"
        return (json.loads(f.read_text()).get("name") if f.exists() else None) or (self.unplaced or {}).get(space) or space

    def day_words(self, pid: str) -> list[str]:
        """A person's day by the names of its rooms and spots, for a place whose coordinates are still to come."""
        out = []
        for r in sorted((self.placement.get(pid) or {}).get("routine") or [], key=lambda r: r["start"]):
            at = r.get("at") or {}
            key = at.get("spot") if at.get("space", "exterior") == "exterior" else at["space"]
            spot = at.get("spot") if at.get("space", "exterior") != "exterior" else None
            out.append(f"{r['start']}h to {(r['start'] + r['hours']) % 24}h {r['kind']}: "
                       f"{(self.unplaced or {}).get(key, key)}" + (f" ({spot})" if spot else "")
                       + (", outdoors" if at.get("space", "exterior") == "exterior" else ""))
        return out

    def indoors(self, pid: str) -> str | None:
        """The room a person keeps to by day when they have no outdoor spot: its space id."""
        pl = self.placement.get(pid) or {}
        return (pl.get("work") or pl.get("bed") or {}).get("space")

    def around(self, xy: tuple[float, float], n: int = NEAR_THINGS) -> list[str]:
        """The named things nearest a spot, each as a compass point from the spot and a word for how far."""
        near = sorted(self.landmarks, key=lambda o: (math.hypot(o["x"] - xy[0], o["y"] - xy[1]), -o["weight"]))
        out, seen = [], set()
        for o in near:
            if o["phrase"] in seen:
                continue
            seen.add(o["phrase"])
            m = metres(o["x"] - xy[0], o["y"] - xy[1])
            out.append(f"{o['phrase']} ({o['ref']}): {how_far(m)} to the {tr.compass(o['x'] - xy[0], o['y'] - xy[1])}")
            if len(out) == n:
                break
        return out

    def ways(self) -> list[dict]:
        f = self.places / self.pid / "approaches.json"
        return json.loads(f.read_text()).get("ways", []) if f.exists() else []

    def passed(self, a: tuple[float, float], b: tuple[float, float]) -> list[str]:
        """The named things a walker passes going from a to b, in order: those within PASS_M metres of the line,
        beyond its first tenth and short of its last."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        ll = dx * dx + dy * dy or 1.0
        out, seen = [], set()
        for o in self.landmarks:
            t = ((o["x"] - a[0]) * dx + (o["y"] - a[1]) * dy) / ll
            px, py = a[0] + t * dx, a[1] + t * dy
            if 0.1 < t < 0.9 and metres(o["x"] - px, o["y"] - py) < PASS_M and o["phrase"] not in seen:
                out.append((t, o["phrase"]))
                seen.add(o["phrase"])
        return [p for _, p in sorted(out)][:3]

    def walk(self) -> "Walk | None":
        """The place's built walking mesh, read once (None when no built game files were given)."""
        if self._walk is None and self.built is not None:
            self._walk = Walk(self.pid, self.built)
        return self._walk

    def targets(self, person: dict) -> list[tuple[str, tuple, str, str | None]]:
        """What a stranger asks this person the way to: (label, the point, how it ends, its ref when a door): the
        place's head (its wealthiest person) and those who serve (trade, beds, food), then each way in and out."""
        out = []
        wealth = {p["id"]: p.get("wealth") or "" for p in self.people}
        head = max(self.people, key=lambda p: wealth[p["id"]])["id"] if self.people else None
        for o in self.people:
            if o is person or not (o["id"] == head or (self.placement.get(o["id"]) or {}).get("services")):
                continue
            oxy = self.spot(o["id"])
            if not oxy:
                continue
            inside = not self.outdoors(o["id"])
            end = (f"in {the(self.space_name(self.indoors(o['id'])))}" if inside else self.by_what(oxy)[2:] or "there")
            door = self.room_door(self.indoors(o["id"])) if inside else None
            out.append((f"{o['name']} ({o.get('trade')})", oxy, f"{o['name']} is {end}", door["id"] if door else None))
        for w in self.ways():
            to = self.way_to(w)
            at = self.by_what(tuple(w["threshold"]))[2:]
            out.append((f"out by {w['name']} ({w['kind']})" + (f", to {to}" if to else ""), tuple(w["threshold"]),
                        f"{w['name']} leaves " + (at or "the place there"), None))
        return out

    def legs(self, pts: list, start_ref: str | None = None, end_ref: str | None = None) -> list[dict]:
        """The named things a walk along `pts` passes, in order, each with its side and how far along: those within
        LEG_PASS_M of the walked line, past its first and short of its last few metres; at most LEGS, the most
        notable kept in order."""
        seg = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        along, tot = [0.0], 0.0
        for a, b in seg:
            tot += math.hypot(b[0] - a[0], b[1] - a[1])
            along.append(tot)
        hits = {}
        for o in self.landmarks:
            if o["ref"] in (start_ref, end_ref):
                continue
            best = None
            for i, (a, b) in enumerate(seg):
                dx, dy = b[0] - a[0], b[1] - a[1]
                ll = dx * dx + dy * dy
                t = 0.0 if ll == 0 else max(0.0, min(1.0, ((o["x"] - a[0]) * dx + (o["y"] - a[1]) * dy) / ll))
                px, py = a[0] + t * dx, a[1] + t * dy
                d = math.hypot(o["x"] - px, o["y"] - py)
                if best is None or d < best[0]:
                    side = "left" if dx * (o["y"] - a[1]) - dy * (o["x"] - a[0]) > 0 else "right"
                    best = (d, along[i] + t * math.sqrt(ll), side, (dx, dy))
            d, at, side, _ = best
            if d / UNITS_M < LEG_PASS_M and 5 * UNITS_M < at < tot - 5 * UNITS_M:
                if o["phrase"] not in hits or d < hits[o["phrase"]]["d"]:
                    hits[o["phrase"]] = {"phrase": o["phrase"], "at": at, "side": side, "d": d, "weight": o["weight"]}
        legs = sorted(hits.values(), key=lambda h: h["at"])
        if len(legs) > LEGS:
            keep = sorted(sorted(legs, key=lambda h: (-h["weight"], h["at"]))[:LEGS], key=lambda h: h["at"])
            legs = keep
        prev = 0.0
        for h in legs:
            h["m"] = (h["at"] - prev) / UNITS_M
            prev = h["at"]
        return legs

    def heading(self, pts: list, frm: float, to: float) -> str:
        """The compass point of the walk between two distances along it."""
        def at(dist):
            run = 0.0
            for a, b in zip(pts, pts[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                if run + L >= dist and L > 0:
                    t = (dist - run) / L
                    return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
                run += L
            return pts[-1][0], pts[-1][1]
        p, q = at(frm), at(to)
        return tr.compass(q[0] - p[0], q[1] - p[1], 8)

    def route_of(self, person: dict, target: tuple, start_ref: str | None, end_ref: str | None) -> dict | None:
        """One measured route from the person's spot: {"m": metres walked, "legs": [...], "last": metres after the
        last leg}, or None when the walk cannot be measured."""
        return self.route_from(self.spot(person["id"]), target, start_ref, end_ref)

    def route_from(self, xy, target: tuple, start_ref: str | None = None, end_ref: str | None = None) -> dict | None:
        """One measured route from a point (see route_of)."""
        wk = self.walk()
        if wk is None or not xy:
            return None
        pts = wk.path(xy, target, start_ref, end_ref)
        if not pts:
            return None
        tot = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
        legs = self.legs(pts, start_ref, end_ref)
        prev = 0.0
        for h in legs:
            h["heading"] = self.heading(pts, prev, h["at"])
            prev = h["at"]
        return {"m": tot / UNITS_M, "legs": legs, "last": (tot - prev) / UNITS_M,
                "last_heading": self.heading(pts, prev, tot)}

    def routes(self, person: dict) -> list[str]:
        """The routes this person can tell, each from their own spot, measured on the place's walking mesh: the legs
        between the named things passed (heading, how far, the thing and its side), then how the target ends. With
        no built walking mesh read, each target alone, marked unmeasured, for the brief to be rebuilt."""
        L = []
        xy = self.spot(person["id"])
        own_door = self.room_door(self.indoors(person["id"])) if xy and not self.outdoors(person["id"]) else None
        for label, target, end, door in self.targets(person):
            r = self.route_of(person, target, own_door["id"] if own_door else None, door)
            if r is None:
                L.append(f"- to {label}: no walk measured (no built walking mesh read, or no spot): {end}")
                continue
            if not r["legs"]:
                L.append(f"- to {label}: {how_far(r['m'])}, {r['last_heading']}, with no named thing between; {end}")
                continue
            legs = "; then ".join(f"{h['heading']} {how_far(h['m'])} to {h['phrase']} (on your {h['side']})"
                                 for h in r["legs"])
            L.append(f"- to {label}: {legs}; then {r['last_heading']} {how_far(r['last'])}: {end}")
        return L

    def way_to(self, w: dict) -> str | None:
        """The place a way's road leads to: the place whose name the road names."""
        key = (w.get("road") or "").replace("-", " ").lower()
        if not key:
            return None
        for name, _, _ in self.nearest_places(200):
            if name.lower().replace("-", " ").startswith(key):
                return name
        return None

    def by_what(self, xy: tuple[float, float]) -> str:
        """The named thing a spot is by, for a direction to a person (", by the hut"), or empty when none is
        within LANDMARK_BY metres."""
        near = min(self.landmarks, key=lambda o: math.hypot(o["x"] - xy[0], o["y"] - xy[1]), default=None)
        if near is None or metres(near["x"] - xy[0], near["y"] - xy[1]) > LANDMARK_BY:
            return ""
        return f", by {near['phrase']}"

    # --- the story -------------------------------------------------------------------------------------------
    def _quests(self) -> list[dict]:
        out = []
        for p in sorted(self.quests_dir.rglob("*.yaml")):
            q = yaml.safe_load(p.read_text()) or {}
            places = {q.get("settlement"), *(q.get("anchorPlaces") or [])}
            placed = [s for s in self.quest_spots if s.get("quest") == q.get("id")]
            if self.pid in places or placed:
                out.append({"id": q.get("id"), "code": q.get("code"), "title": q.get("title"),
                            "premise": " ".join(str(q.get("premise") or "").split()),
                            "settlement": q.get("settlement"), "cast": q.get("cast") or [],
                            "placed": [s["ref"] for s in placed]})
        return out

    def quest_roles(self, person: dict) -> list[tuple[dict, dict]]:
        cid = person.get("cast")
        return [(q, c) for q in self.quests for c in q["cast"] if cid and c.get("id") == cid]

    def quest_people(self) -> list[dict]:
        """Quest people placed at the place who are not people of the place's source: their lines are the quest's."""
        cast = {p.get("cast") for p in self.people}
        out = []
        for q in self.quests:
            for ref in q["placed"]:
                if ref.startswith("npc.") and ref not in cast:
                    out.append({"ref": ref, "quest": q["code"]})
        return out

    # --- the echo window -------------------------------------------------------------------------------------
    def holders(self) -> dict[str, str]:
        """Each told note of the place to one holder: the first person (people-source order) whose role, trade or
        household standing fits the note's aspect; an aspect no one fits goes to the household head, else the first."""
        out: dict[str, str] = {}
        heads = [p for p in self.people if p.get("household_role") == "head"] or self.people
        for aspect in TOLD_ASPECTS:
            load = {p["id"]: list(out.values()).count(p["id"]) for p in self.people}
            fits = [p for words in HOLDER.get(aspect, ()) for p in self.people if words in _role_words(p)]
            fit = min(fits, key=lambda p: load[p["id"]]) if fits else None   # spread: the least-laden fitting
            if fit is None and self.people:
                fit = min(self.people, key=lambda p: (load[p["id"]], p not in heads))
            if fit is not None:
                out[aspect] = fit["id"]
        return out

    def rumour_tellers(self) -> dict[str, list[str]]:
        """A quest of this place no person of it is cast in: carried as a rumour by at most two people, the place's
        household heads first, never one who is in a quest's cast."""
        out = {}
        free = [p for p in self.people if not self.quest_roles(p)]
        free.sort(key=lambda p: p.get("household_role") != "head")
        for q in self.quests:
            if any(self.quest_roles(p) and any(qq is q for qq, _ in self.quest_roles(p)) for p in self.people):
                continue
            out[q["id"]] = [p["id"] for p in free[:RUMOUR_TELLERS]]
        return out

    def matter_tellers(self, matter: str) -> list[str]:
        """Who tells a shared matter in full: the MATTER_TELLERS people closest to it, by the words of the matter
        their own notes, trade and role share with it (names and long words), the place's head first on a tie;
        everyone else is pointed to them."""
        words = {w.lower() for w in re.findall(r"[A-Za-z][\w'-]{4,}", matter)}
        wealth = {p["id"]: p.get("wealth") or "" for p in self.people}

        def near(p):
            own = " ".join([p.get("name") or "", p.get("trade") or "", p.get("role") or "",
                            *(n.get("text") or "" for n in p.get("notes", []))])
            return len(words & {w.lower() for w in re.findall(r"[A-Za-z][\w'-]{4,}", own)})
        ranked = sorted(self.people, key=lambda p: (-near(p), -(p["id"] == max(wealth, key=wealth.get)), p["id"]))
        return [p["id"] for p in ranked[:MATTER_TELLERS]]

    def news_for(self, person: dict) -> list[str]:
        """The local news this person tells: their `news` notes (docs/design/town-character.md), theirs alone here."""
        return [n["text"] for n in person.get("notes", []) if n.get("aspect") == "news"]

    def relations(self, person: dict) -> list[str]:
        rows = self.w.query("SELECT other_id, relation_kind_id FROM person_relation WHERE person_id = ?", person["id"])
        rows += [{"other_id": r["person_id"], "relation_kind_id": f"{r['relation_kind_id']} (of you)"}
                 for r in self.w.query("SELECT person_id, relation_kind_id FROM person_relation WHERE other_id = ?",
                                       person["id"])]
        out = []
        for r in rows:
            o = self.by_id.get(r["other_id"])
            out.append(f"{r['relation_kind_id']}: {o['name'] if o else r['other_id']}")
        hh = (person.get("household") or {}).get("id")
        mates = [p["name"] for p in self.people if p is not person and (p.get("household") or {}).get("id") == hh]
        if mates:
            out.append("same household: " + ", ".join(mates))
        return out


class Walk:
    """A place's built walking mesh, loaded once (tools/places/check.load without the stock, which routes need not
    read), and the reach tool's own solver over it, its neighbours and centres computed once for many walks."""

    def __init__(self, pid: str, built: Path) -> None:
        from tools.places import check as C, reach as R
        from tools.places.stock import verify as sv
        real, sv.load = sv.load, (lambda *a, **k: None)
        try:
            self.ctx = C.load(pid, Path(built))
        finally:
            sv.load = real
        self.R, self.idx = R, C.nav_index(self.ctx)
        self.pairs = C.door_pairs(self.ctx)
        self.adj, self.cen = R.neighbours(self.ctx["navs"], self.pairs), R.centroids(self.ctx["navs"])
        zs = [r["pos"][2] for r in self.ctx["plan"]["refs"] if r.get("pos") and r.get("space") == "exterior"]
        self.z0 = sorted(zs)[len(zs) // 2] if zs else 0.0

    def tri(self, p: tuple, ref: str | None):
        """The triangle a point stands on: a door's own link where a ref is given, else the mesh at the point, with
        a wider net for a spot just off the mesh (a stall's counter, a step)."""
        if ref:
            try:
                self.R.point(self.ctx, ref, "exterior")
                t = self.R.door_link(self.ctx, ref)
                if t:
                    return t
            except SystemExit:
                pass
        q = (p[0], p[1], p[2] if len(p) > 2 else self.z0)
        for plan_tol, z_tol in ((96.0, 128.0), (400.0, 400.0), (400.0, 4000.0)):
            t = self.idx.at("exterior", q, plan_tol, z_tol)
            if t:
                return t
        return None

    def path(self, a: tuple, b: tuple, ra: str | None = None, rb: str | None = None) -> list | None:
        ta, tb = self.tri(a, ra), self.tri(b, rb)
        if ta is None or tb is None:
            return None
        import numpy as np
        pa = np.asarray((a[0], a[1], a[2] if len(a) > 2 else self.z0), float)
        pb = np.asarray((b[0], b[1], b[2] if len(b) > 2 else self.z0), float)
        r = self.R.solve(self.ctx["navs"], self.pairs, ta, tb, pa, pb, adj=self.adj, cen=self.cen)
        return r["points"] if r.get("yes") else None


def brief(pl: Place, person: dict) -> str:
    notes = pl.notes()
    reg, cul = pl.region(), pl.culture(person.get("culture_id"))
    race = pl.race_name.get(person.get("race"), person.get("race"))
    hold = pl.holders()
    mine = [a for a, h in hold.items() if h == person["id"]]
    rec = pl.rec
    L = [f"# Talk brief: {person['name']} of {rec['name']}", ""]
    L += ["## Who you are", f"- {person['name']}: {person.get('sex')} {race}, culture {cul.get('name', person.get('culture_id'))}",
          f"- role {person.get('role')}; trade: {person.get('trade')}; wealth {person.get('wealth')}",
          f"- household: {person.get('household_role') or 'none'}"]
    L += [f"- {r}" for r in pl.relations(person)]
    for n in person.get("notes", []):
        if n.get("aspect") != "news":   # told under talk.news below
            L.append(f"- {n.get('aspect')}: {n.get('text')}")
    L += [f"- voice card: {voice_row(race)}", ""]
    told = " ".join([person.get("trade") or "", person.get("role") or "", *(n.get("text") or "" for n in
                     person.get("notes", [])), *(str(c.get("knowledge") or "") for _, c in pl.quest_roles(person))])
    L += talk_knows.section(told, pl.rec["name"], pl.region().get("name"))
    L += personality.brief_section(person.get("personality"))
    L += ["## The place", f"- {rec['name']} ({rec['place_kind_id']}, {rec['status']}, held by {rec.get('held_by')}):"
          f" {rec['summary']}",
          f"- region {reg.get('name', rec['region_id'])}: {reg.get('summary', '')}",
          f"- culture {cul.get('name', '')}: {cul.get('about', '')}"]
    gv = [f"{g['give_kind_id']}: {g['detail']}" for g in pl.gives()]
    if gv:
        L.append("- what the place gives: " + "; ".join(gv))
    L.append("")
    runs = pl.w.query("SELECT faction, role, what, spaces FROM place_influence WHERE place_id = ? ORDER BY ord", rec["id"])
    if runs:
        sheet = person.get("personality") or {}
        L += ["## Who runs the place (from its record; what you say of them comes from who you are)"]
        L += [f"- {r['role']}: {r['faction']}: {r['what']}" + (f" (in {r['spaces']})" if r["spaces"] else "")
              for r in map(dict, runs)]
        L += [f"- you belong to {f['faction']}, rank {f['rank']}" for f in person.get("factions") or []]
        L += [f"- your stance toward them: {sheet['runner']}" if sheet.get("runner") else
              "- your stance toward them: none on your sheet; say nothing of them beyond plain fact", ""]
    idea, conflict = notes.get("idea"), notes.get("conflict")
    if idea:
        L += ["## The place's idea (every line of yours sits inside it; from its record)", f"- {idea}"]
        if conflict:
            tellers = pl.matter_tellers(conflict)
            if person["id"] in tellers:
                L.append(f"- the quarrel here (yours to tell in full: you are one of the {len(tellers)} closest to it): "
                         f"{conflict}")
            else:
                L.append("- the quarrel here is told by " + " and ".join(pl.by_id[t]["name"] for t in tellers)
                         + ": never retell it; where it touches your own life say only that, in a clause, and who"
                         " to ask")
        L.append("")
    L += ["## Facts you hold (yours to tell)"]
    L += [f"- place.{a}: {tr.in_words(notes[a])}" for a in mine if a in notes] or ["- (none of the place's; your own"
                                                                                  " work and story only)"]
    L += ["", "## Facts you leave to their holder (never tell them; name the holder only where a player would otherwise"
          " be stuck)"]
    for a, h in hold.items():
        if h != person["id"] and a in notes:
            L.append(f"- place.{a}: ask {pl.by_id[h]['name']}")
    L.append("")
    xy = pl.spot(person["id"])
    L += ["## Where you stand"]
    if pl.unplaced is not None:
        L += ["- your day, by the rooms and spots of the place:"] + [f"  - {d}" for d in pl.day_words(person["id"])]
    elif xy:
        if not pl.outdoors(person["id"]):
            L.append(f"- you keep to {the(pl.space_name(pl.indoors(person['id'])))}; outside its door:")
        L += [f"- near your spot: {t}" for t in pl.around(xy)]
    elif pl.has_spot(person["id"]):
        raise SystemExit(f"{person['name']} ({person['id']}): has a spot in people.jsonl but none could be found "
                         f"outside (no exterior position, and no door leads into their room): the brief is refused "
                         f"until the place's files give one")
    else:
        L.append("- no placement for this person in people.jsonl")
    L += ["", "## Routes you can tell (talk.directions: what a stranger would ask you for; each walked from your spot "
          "on the place's walking mesh, as legs between the named things passed, each with its side and how far. Tell "
          "a route by those things in order, the distance in words; never a compass word alone for anything not "
          "close, never a list of everyone's bearing)"]
    L += (["- the place is not taken into the world yet: write no talk.directions and no way to anywhere; that topic is"
           " written once the walks are measured"] if pl.unplaced is not None else pl.routes(person)) or ["- (no way into the place is recorded: say so, never invent one)"]
    L.append("")
    L += ["## The story here"]
    roles = pl.quest_roles(person)
    for q, c in roles:
        L.append(f"- you are in {q['code']} {q['title']}: your quest lines come from its record (quest-write); your own "
                 f"talk says nothing they contradict at any stage. Wants: {c.get('wants', '')}. Knows: "
                 + ", ".join(f"{k} {v}" for k, v in (c.get('knowledge') or {}).items()))
    rum = pl.rumour_tellers()
    for q in pl.quests:
        if person["id"] in rum.get(q["id"], []):
            L.append(f"- rumour of {q['code']} {q['title']} (gated to the stages it can start; retell from where you "
                     f"stand, in your own words): {q['premise']}")
    if not roles and not any(person["id"] in v for v in rum.values()):
        L.append("- none of yours")
    L.append("")
    news = pl.news_for(person)
    if news:
        L += ["## News you tell (talk.news; yours alone in this place, told from where you stand, one item a line)"]
        L += [f"- {n}" for n in news]
        L.append("")
    owe = owing.brief(person)
    L += owe
    L += ["## Topics you answer (both greetings and talk.self always; talk.place, talk.work and talk.directions only "
          "where you have something of your own to say: the place's shared answer, _place.tsv, speaks for everyone "
          "else). Each answer, all its rows in order, answers the prompt the player picked on screen, given after it"]
    prompts = topic_prompts()
    L += [f"- {t}: {prompts.get(t, '(no prompt in topics.json)')}" for t in TOPICS]
    if news:
        L.append(f"- talk.news: {prompts.get('talk.news', 'Local news')} (the news above)")
    L += [f"- {t}: {prompts.get(t)}" for t in (owing.TOPIC, owing.RUMOUR) if any(t in s for s in owe if s.startswith("## "))]
    if any(person["id"] in v for v in rum.values()):
        L.append("- talk.rumours (the quest's rumour topic: these lines go to the quest record, not the talk store)")
    L.append("")
    L += ["## Already said near you (this place is one window)"]
    for o in pl.people:
        if o is not person:
            own = [a for a, h in hold.items() if h == o["id"]]
            L.append(f"- {o['name']} ({o.get('trade')}): holds {', '.join('place.' + a for a in own) or 'their own work only'}")
    for qp in pl.quest_people():
        L.append(f"- {qp['ref']} (a person of quest {qp['quest']}): the quest's lines")
    out = f"newworld/story/talk/{pl.pid}/{person['id']}.tsv"
    L += ["", "## Your checks (dialogue-write sections 5 and 6; no agent reviews these lines after you)",
          f"- `cut -f2 {out} | python3 .claude/skills/dialogue-write/lint.py /dev/stdin "
          f"--race {(race or '').lower()}`",
          f"- `python3 -m tools.argonia_world.echoes place --place {pl.pid}`; `python3 -m "
          f"tools.argonia_world.personality gimmicks --place {pl.pid}` and `lengths --place {pl.pid}`",
          f"- `python3 .claude/skills/dialogue-write/lint.py --phrases . --group {pl.pid}`",
          f"- `python3 .claude/skills/dialogue-write/lint.py --set . | grep {person['id']}`: no line of yours"]
    return "\n".join(L) + "\n"


def place_brief(pl: Place) -> str:
    """The brief of the place's shared answers (`_place.tsv`, talk-write loop step 4): the town's faction, the place,
    its quarrel (the shared answer is its third telling), its ways in, every service with who gives it, the building,
    the hours and a route walked from the main way in, and every person for `talk.name` with their day."""
    rec, notes = pl.rec, pl.notes()
    fid = pl.places / pl.pid / "formids.json"
    town = "fact:town" in (json.loads(fid.read_text()) if fid.exists() else {})
    L = [f"# Talk brief: the shared answers of {rec['name']} (_place.tsv)", "",
         "## Who says these", "- everyone of the town faction (fact:town) or its guards with no answer of their own: "
         + ("fact:town is in formids.json" if town else "NO fact:town in formids.json: the place agent adds it, or "
            "nobody can say these lines"), ""]
    reg = pl.region()
    L += talk_knows.section(" ".join(notes.values()), rec["name"], reg.get("name"))
    L += ["## The place", f"- {rec['name']}: {rec['summary']}"]
    L += [f"- {a}: {tr.in_words(t)}" for a, t in notes.items() if a in ("idea", "conflict", "present", "look")]
    L.append("")
    ways = pl.ways()
    L += ["## Ways in and out"] + [f"- {w['name']} ({w['kind']})" + (f", to {pl.way_to(w)}" if pl.way_to(w) else "")
                                   for w in ways] + [""]
    gate = tuple(ways[0]["threshold"]) if ways else None
    L += ["## Services (talk.services; each walked from " + (ways[0]["name"] if ways else "nowhere: no way in") + ")"]
    for o in pl.people:
        sv = (pl.placement.get(o["id"]) or {}).get("services")
        oxy = pl.spot(o["id"])
        if sv and pl.unplaced is not None:
            L.append(f"- {', '.join(s['kind'] if isinstance(s, dict) else str(s) for s in sv)}: {o['name']} "
                     f"({o.get('trade')}); day: {'; '.join(pl.day_words(o['id']))}; way: not measured yet, tell none")
            continue
        if not sv or not oxy:
            continue
        inside = not pl.outdoors(o["id"])
        where = f"in {the(pl.space_name(pl.indoors(o['id'])))}" if inside else (pl.by_what(oxy)[2:] or "outdoors")
        work = [r for r in (pl.placement.get(o["id"]) or {}).get("routine") or [] if r.get("kind") == "work"]
        hours = ", ".join(f"{r['start']}-{r['start'] + r['hours']}" for r in work) or "no work hours"
        door = pl.room_door(pl.indoors(o["id"])) if inside else None
        r = pl.route_from(gate, oxy, None, door["id"] if door else None) if gate else None
        way = ("; ".join(f"{h['heading']} {how_far(h['m'])} to {h['phrase']} (on your {h['side']})" for h in r["legs"])
               if r and r["legs"] else "no walk measured" if r is None else "no named thing between")
        L.append(f"- {', '.join(map(str, sv))}: {o['name']} ({o.get('trade')}), {where}, hours {hours}; way: {way}")
    L += ["", "## People (talk.name:<id>: who each is in a clause, and where through the day by the names the doors show)"]
    for o in pl.people:
        day = pl.day_words(o["id"]) if pl.unplaced is not None else [f"{r['start']}h {r.get('kind')} {the(pl.space_name(r['at']['space'])) if (r.get('at') or {}).get('space', 'exterior') != 'exterior' else 'outdoors'}"
               for r in (pl.placement.get(o["id"]) or {}).get("routine") or []]
        L.append(f"- {o['id']}: {o['name']}, {o.get('trade')}; " + ("; ".join(day) or "no routine"))
    return "\n".join(L) + "\n"


def _slug(pid: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", pid.split(".")[-1])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["talkers", "briefs", "brief"])
    ap.add_argument("--place", required=True)
    ap.add_argument("--person")
    ap.add_argument("--out")
    ap.add_argument("--root", type=Path, default=None, help="the tree whose place files and records are read")
    ap.add_argument("--built", default="auto", help="built game files for the routes (reach's --out); auto: this "
                    "tree's, else main's checked ones; none: no routes measured")
    ap.add_argument("--unplaced", type=Path, default=None, help="a place whose people are known before it is taken "
                    "into the world: a JSON file of its rooms' and spots' names ({id: name}). The briefs tell each "
                    "person's day by those names and leave talk.directions out until the walks are measured")
    a = ap.parse_args(argv)
    from tools.argonia_world.talk_check import always_hostile
    if always_hostile(a.place):
        print(f"{a.place}: its people are always hostile by the records (place_danger disposition hostile): no talkers, no briefs")
        return 0
    built = None
    if a.cmd != "talkers" and a.built != "none" and not a.unplaced:
        from tools.places import check as C, reach as R
        built, said = R.built_out(a.place, None if a.built == "auto" else Path(a.built), C.B.OUT)
        print(f"talk_place: {said or ('routes walked on ' + str(built))}", file=sys.stderr)
    pl = Place(a.place, root=a.root, built=built,
               unplaced=json.loads(a.unplaced.read_text()) if a.unplaced else None)
    if a.cmd == "talkers":
        hold = pl.holders()
        for p in pl.people:
            own = ",".join(k for k, v in hold.items() if v == p["id"])
            print(f"{p['id']}\t{p['name']}\t{p.get('trade')}\tholds {own or '-'}")
        for qp in pl.quest_people():
            print(f"{qp['ref']}\t(quest {qp['quest']}: lines from the quest record)")
        return 0
    if a.cmd == "brief":
        p = pl.by_id.get(a.person)
        if p is None:
            raise SystemExit(f"{a.person}: not a person of {a.place}")
        text = brief(pl, p)
        Path(a.out).write_text(text) if a.out else sys.stdout.write(text)
        return 0
    out = Path(a.out or f"out/talk/{a.place}")
    out.mkdir(parents=True, exist_ok=True)
    for p in pl.people:
        (out / f"{_slug(p['id'])}.md").write_text(brief(pl, p))
    (out / "_place.md").write_text(place_brief(pl))
    print(f"{len(pl.people)} briefs and the shared answers' _place.md in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
