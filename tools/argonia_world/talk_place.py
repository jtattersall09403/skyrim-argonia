"""Talk for one drafted place of the new world: its talkers and one speaker brief each (the skill talk-write).

A place's talkers are everyone the player can walk up to there: the people of the place's people source
(`newworld/sources/people/<place>.json`, written by place-people) with their placement (`newworld/places/<place>/
people.jsonl`: work spot, bed), and every quest person a quest places at the place (`quests.jsonl`), whose lines
come from the quest record. Each brief is built from records alone:

- who the person is: the people source (name, race, sex, culture, household and its ties, role, trade, wealth band,
  every note) and the race's voice card (dialogue-write/voices.md);
- the place: its record and notes, its region and culture, its dangers and gives (the new world's database,
  `newworld/story/data`, through tools/argonia_world/db.py);
- where the person stands: the named things near their work spot (the place's exterior refs, named by
  talk_route.LANDMARK from their base's model) with a compass point and a word for how far, never a count;
- directions: to the place's other people and named things, to the places nearest, and by the travel network;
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

from tools.argonia_world import db, personality, talk_names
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

# Which of the place's notes belongs to whom: a note aspect to the roles whose work or standing it is, first match.
HOLDER = {
    "economy": ("trader", "trap", "fisher", "farmer", "cook", "head"),
    "dangers": ("guard", "warden", "hunter"),
    "faith": ("priest", "apothecary", "elder"),
    "history": ("elder", "head", "apothecary"),
    "people": ("head", "elder"),
    "present": ("head", "guard", "warden"),
}
TOLD_ASPECTS = ("overview", "look", "economy", "dangers", "faith", "history", "people", "present", "hooks")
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

    def __init__(self, pid: str, w=None) -> None:
        self.pid = pid
        src = PEOPLE_SRC / f"{pid}.json"
        if not src.exists():
            raise SystemExit(f"{pid}: no people source {src.relative_to(db.REPO)} (run place-people first)")
        self.src = json.loads(src.read_text())
        self.w = w if w is not None else db.open(NW)
        self.rec = self.w.query("SELECT * FROM place WHERE id = ?", pid)
        if not self.rec:
            raise SystemExit(f"{pid}: no place record")
        self.rec = dict(self.rec[0])
        lk = json.loads((PEOPLE_SRC / "lookups.json").read_text())
        self.race_name = {r["id"]: r["name"] for r in lk.get("race", [])}
        self.placement = {r["id"]: r for r in _jsonl(PLACES / pid / "people.jsonl")}
        self.refs = _jsonl(PLACES / pid / "spaces/exterior/refs.jsonl")
        self.quest_spots = _jsonl(PLACES / pid / "quests.jsonl")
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
        f = PLACES / self.pid / "approaches.json"
        named = {ref: lm["name"] for lm in (json.loads(f.read_text()).get("landmarks", []) if f.exists() else [])
                 for ref in lm.get("refs", [])}
        for r in self.refs:
            mm = r.get("map_marker")
            if mm and mm.get("Name"):
                continue                      # the place itself, never a waypoint (talk_route OWN)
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
        for sp in sorted((PLACES / self.pid / "spaces").glob("*/space.json")):
            d = json.loads(sp.read_text())
            door = refs.get(d.get("door_from") or "")
            if door and d.get("name"):
                own.append({"ref": door["id"], "kind": "door", "phrase": the(d["name"]), "weight": 9,
                            "x": door["pos"][0], "y": door["pos"][1]})
        pj = PLACES / self.pid / "place.json"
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
        # a generic piece beside one the place names is that same thing: the place's name stands for it
        out = [o for o in out if (o["ref"] in named or not any(math.hypot(o["x"] - n["x"], o["y"] - n["y"]) < OWN_NAME_R
                                                                for n in own))
               and not (o["ref"] not in named and any(n["kind"] == o["kind"] and n["ref"] in named
                                                      and math.hypot(o["x"] - n["x"], o["y"] - n["y"]) < tr.SAME
                                                      for n in out))] + own
        # a generic piece of a kind the place names elsewhere is "the other" one ("the other hut")
        for o in out:
            word = o["phrase"].split()[-1].lower()
            if o["kind"] not in ("door", "station") and o["ref"] not in named and any(
                    n["phrase"].split()[-1].lower() == word for n in own):
                o["phrase"] = f"the other {word}"
        return out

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
                return at["pos"][0], at["pos"][1]
            ref = next((r for r in self.refs if r["id"] == at.get("ref")), None)
            if ref:
                return ref["pos"][0], ref["pos"][1]
        room = self.indoors(pid)
        f = PLACES / self.pid / "spaces" / str(room) / "space.json"
        door = json.loads(f.read_text()).get("door_from") if room and f.exists() else None
        ref = next((r for r in self.refs if r["id"] == door), None)
        return (ref["pos"][0], ref["pos"][1]) if ref else None

    def outdoors(self, pid: str) -> bool:
        pl = self.placement.get(pid) or {}
        return any((a or {}).get("space", "exterior") == "exterior"
                   for a in [pl.get("work"), pl.get("bed"), *(r.get("at") for r in pl.get("routine") or []
                                                            if 6 <= r.get("start", 0) < 20)] if a)

    def space_name(self, space: str) -> str:
        f = PLACES / self.pid / "spaces" / space / "space.json"
        return (json.loads(f.read_text()).get("name") if f.exists() else None) or space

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
        f = PLACES / self.pid / "approaches.json"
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

    def routes(self, person: dict) -> list[str]:
        """What a stranger would ask this person the way to, each a route from the place's way in: the place's head
        (its wealthiest person) and those who serve (trade, beds, food), by the fixed things passed in order and what
        they are by or the room they keep to; then each way out by the road or water it follows and the place it leads to (a far place no way leads
        to is left out)."""
        ways = self.ways()
        if not ways:
            return []
        start = ways[0]
        sx, sy = start["threshold"]
        L = [f"- the way in: {start['name']}, which comes in {self.by_what((sx, sy))[2:] or 'at the edge of the place'}"]
        wealth = {p["id"]: p.get("wealth") or "" for p in self.people}
        head = max(self.people, key=lambda p: wealth[p["id"]])["id"] if self.people else None
        for o in self.people:
            if o is person or not (o["id"] == head or (self.placement.get(o["id"]) or {}).get("services")):
                continue
            oxy = self.spot(o["id"])
            if not oxy:
                continue
            past = self.passed((sx, sy), oxy)
            end = (f"in {the(self.space_name(self.indoors(o['id'])))}" if not self.outdoors(o["id"])
                   else self.by_what(oxy)[2:] or "there")
            L.append(f"- to {o['name']} ({o.get('trade')}): from {start['name']}, go "
                     f"{tr.compass(oxy[0] - sx, oxy[1] - sy, 8)}" + (f" past {', '.join(past)}" if past else "")
                     + f"; {o['name']} is {end}")
        for w in ways:
            to = self.way_to(w)
            at = self.by_what(tuple(w["threshold"]))[2:]
            L.append(f"- out by {w['name']} ({w['kind']})" + (f", to {to}" if to else "") + (f"; it leaves {at}" if at else ""))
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
        for p in sorted(QUESTS.rglob("*.yaml")):
            q = yaml.safe_load(p.read_text()) or {}
            places = {q.get("settlement"), *(q.get("anchorPlaces") or [])}
            placed = [s for s in self.quest_spots if s.get("quest") == q.get("id")]
            if self.pid in places or placed:
                out.append({"id": q.get("id"), "code": q.get("code"), "title": q.get("title"),
                            "premise": " ".join(str(q.get("premise") or "").split()),
                            "settlement": q.get("settlement"), "cast": [c for c in q.get("cast") or [] if isinstance(c, dict)],
                            "placed": [s["ref"] for s in placed],
                            "claims": {f["id"]: " ".join(str(f.get("claim") or "").split()) for f in q.get("facts") or []
                                       if isinstance(f, dict)},
                            "topics": [x for x in q.get("topics") or [] if isinstance(x, dict)],
                            "formkeys": {s.get("ref"): s.get("formKey") for s in q.get("placements") or []
                                         if isinstance(s, dict) and s.get("formKey")}})
        return out

    def cast_ids(self, person: dict, q: dict) -> set[str]:
        """The cast ids of a quest that are this person: the row's `cast` key, and every cast id a placement of the
        quest names by the formKey `<place>:actor:<person id>`."""
        ids = {person["cast"]} if person.get("cast") else set()
        return ids | {ref for ref, fk in q["formkeys"].items() if str(fk).endswith(f":actor:{person['id']}")}

    def quest_roles(self, person: dict) -> list[tuple[dict, dict]]:
        return [(q, c) for q in self.quests for c in q["cast"] if c.get("id") in self.cast_ids(person, q)]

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

    def news_for(self, person: dict) -> list[str]:
        """The local news this person tells: their `news` notes (docs/design/town-character.md), theirs alone here."""
        return [n["text"] for n in person.get("notes", []) if n.get("aspect") == "news"]

    def hours_of(self, pid: str) -> str:
        row = self.placement.get(pid) or {}
        h = talk_names.work_hours(row)
        return "" if h == "-" else h

    def relations(self, person: dict) -> list[str]:
        """Each tie of the person, from both ends: its kind, the other person with their work hours, the tie's own
        `detail` (a debt: its days, who judged it, who bought it) and the other person's note of the tie."""
        rows = [{"other": r["to"], "kind": r["kind"], "detail": r.get("detail"), "of": False} for r in person.get("relations") or []]
        rows += [{"other": o["id"], "kind": r["kind"], "detail": r.get("detail"), "of": True}
                 for o in self.people for r in o.get("relations") or [] if r.get("to") == person["id"]]
        out = []
        for r in rows:
            o = self.by_id.get(r["other"])
            line = f"{r['kind']}{' (of you)' if r['of'] else ''}: {o['name'] if o else r['other']}"
            if o and self.hours_of(o["id"]):
                line += f" (works {self.hours_of(o['id'])})"
            if r["detail"]:
                line += f"; {r['detail']}"
            note = next((n["text"] for n in (o or {}).get("notes", []) if n.get("aspect") in ("relationships", "debt")
                         and person["name"] in n["text"]), None)
            if note:
                line += f"; their note: {note}"
            out.append(line)
        hh = (person.get("household") or {}).get("id")
        mates = [f"{p['name']}" + (f" (works {self.hours_of(p['id'])})" if self.hours_of(p["id"]) else "")
                 for p in self.people if p is not person and (p.get("household") or {}).get("id") == hh]
        if mates:
            out.append("same household: " + ", ".join(mates))
        for p in self.people:
            if p is not person and (p.get("household") or {}).get("id") == hh:
                out += [f"your housemate {p['name']} owes: {r['detail']}" for r in p.get("relations") or []
                        if r.get("kind") == "owes" and r.get("detail")]
        return out

    def debt(self, person: dict) -> list[str]:
        """What the person owes or is owed: their own notes of an Owing or a debt, and each `owes` tie from both ends with its detail
        and the other person's note of it."""
        own = [f"- {n['text']}" for n in person.get("notes", []) if n.get("aspect") != "news"
               and re.search(r"\b(owes?|owed|debt)\b", n["text"])]
        return own + [f"- {r}" for r in self.relations(person) if r.startswith("owes")]

    def day(self, person: dict) -> list[str]:
        """The person's day: home, each stop's hours by the room's name, the evening, and each service they give."""
        row = self.placement.get(person["id"]) or {}
        out = []
        if row.get("home"):
            out.append(f"- home (where you sleep): {talk_names.space_name(self.pid, row['home'])}")
        out += [f"- {w}" for w in talk_names.where_by_hour(self.pid, row)]
        eve = [r for r in sorted(row.get("routine") or [], key=lambda r: r.get("start", 0))
               if r.get("start", 0) >= 17 and r.get("kind") != "sleep"]
        if eve:
            out.append("- your evening: " + "; ".join(talk_names.where_by_hour(self.pid, {"routine": eve})))
        for s in talk_names.services(self.pid):
            if s["person"] == person["id"]:
                out.append(f"- your service, {s['kind']}: {s['detail']}; at {s['where']}; open {s['hours']}"
                           + (f"; fares: {'; '.join(s['fares'])}" if s["fares"] else ""))
        return out

    def hearing(self, person: dict) -> list[str]:
        out = []
        for h in talk_names.hearing_parts(self.pid, person["id"]):
            out += [f"- {h['scene']} ({h['topic']}): you are the {h['role']}; {h['plaintiff']} against {h['defendant']}",
                    f"  - the complaint: {h['complaint']}", f"  - what is asked: {h['asks']}",
                    f"  - the ruling (known only once the hearing has decided, stage 20): {h['ruling']}",
                    f"  - your own telling after it: {h['own']}"]
        return out


REQUIRED = ("Who you are", "Where you stand", "Your day")


def section(text: str, head: str) -> list[str]:
    """The filled lines of a brief's section (the lines of `## <head>...` up to the next heading) that say something:
    not blank, not a stand-in for nothing ("no placement", "none")."""
    m = re.search(rf"^## {re.escape(head)}.*?\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return [ln for ln in (m.group(1).splitlines() if m else []) if ln.strip() and not re.match(r"- (no placement|none|\(none|no routine)", ln.strip())]


def section_faults(text: str, pl: Place, person: dict) -> list[str]:
    """What a brief lacks that its speaker's lines need: every speaker's who, place and day; a quest person's quest
    facts; a debtor's or creditor's debt; a hearing party's hearing. Each fault says the section, the person and what
    their records hold that the brief left out."""
    need = list(REQUIRED)
    if pl.quest_roles(person):
        need.append("Your quest facts")
    if pl.debt(person):
        need.append("Your debt")
    if talk_names.hearing_parts(pl.pid, person["id"]):
        need.append("Your hearing")
    return [f"{pl.pid}/{person['name']}: section '{h}' is empty or missing (the brief has {len(section(text, h))} filled lines)"
            for h in need if not section(text, h)]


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
            L.append(f"- the quarrel here: {conflict}")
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
    L += ["## Your day (true at every hour; say hours and rooms by these, never others)"]
    L += pl.day(person) or ["- no routine recorded"]
    L.append("")
    debt = pl.debt(person)
    if debt:
        L += ["## Your debt (days, who judged it, who bought it: say it as written)", *debt, ""]
    hearing = pl.hearing(person)
    if hearing:
        L += ["## Your hearing (what was complained and asked is heard in the hall before the ruling; the ruling only after)",
              *hearing, ""]
    L += ["## Where you stand"]
    if xy:
        L += [f"- near your work spot: {t}" for t in pl.around(xy)]
    elif pl.indoors(person["id"]):
        L.append(f"- you keep to {the(pl.space_name(pl.indoors(person['id'])))}, which has no outside door in the place's files: "
                 "say where you are, never how a stranger reaches it")
    else:
        L.append("- no placement for this person in people.jsonl")
    L += ["", "## Routes you can tell (talk.directions: what a stranger would ask you for, each told as a route by the "
          "fixed things in order, a plain compass word only where it helps; never a list of everyone's bearing, never "
          "\"from here\")"]
    L += pl.routes(person) or ["- (no way into the place is recorded: say so, never invent one)"]
    L.append("")
    L += ["## The story here"]
    roles = pl.quest_roles(person)
    facts: list[str] = []
    for q, c in roles:
        L.append(f"- you are in {q['code']} {q['title']}: your quest lines come from its record (quest-write); your own "
                 f"talk says nothing they contradict at any stage. Wants: {c.get('wants', '')}.")
        facts += [f"- {q['code']} you know: {q['claims'].get(k, k)} [{v}]" for k, v in (c.get("knowledge") or {}).items()]
        mine_t = {c.get("id")} | pl.cast_ids(person, q)
        facts += [f"- {q['code']} topic {x.get('label') or x.get('id')} (stages {x.get('stages')}): "
                  f"{' '.join(str(x.get('intent') or '').split())}" for x in q["topics"] if x.get("person") in mine_t]
        facts += [f"- {q['code']} others tell the player of you (topic {x.get('label') or x.get('id')}, stages {x.get('stages')}): "
                  f"{' '.join(str(x.get('intent') or '').split())}" for x in q["topics"]
                  if isinstance(x.get("tells"), dict) and x["tells"].get("person") in mine_t]
    if facts:
        L += ["", "## Your quest facts (what you know of the quest, and what each of your topics is for; the claims, not ids)", *facts, ""]
        L.append("## Rumours of the place's quests")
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
    L += ["## Topics you answer (both greetings and talk.self always; talk.place, talk.work and talk.directions only "
          "where you have something of your own to say: the place's shared answer, _place.tsv, speaks for everyone "
          "else)", *[f"- {t}" for t in TOPICS]]
    if news:
        L.append("- talk.news (the news above)")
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
    return "\n".join(L) + "\n"


def _slug(pid: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", pid.split(".")[-1])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["talkers", "briefs", "brief"])
    ap.add_argument("--place", required=True)
    ap.add_argument("--person")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    from tools.argonia_world.talk_check import always_hostile
    if always_hostile(a.place):
        print(f"{a.place}: its people are always hostile by the records (place_danger disposition hostile): no talkers, no briefs")
        return 0
    pl = Place(a.place)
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
        bad = section_faults(text, pl, p)
        print("\n".join(bad), file=sys.stderr)
        return 1 if bad else 0
    out = Path(a.out or f"out/talk/{a.place}")
    out.mkdir(parents=True, exist_ok=True)
    bad = []
    for p in pl.people:
        text = brief(pl, p)
        (out / f"{_slug(p['id'])}.md").write_text(text)
        bad += [f"{out / (_slug(p['id']) + '.md')}: {x}" for x in section_faults(text, pl, p)]
    print(f"{len(pl.people)} briefs in {out}")
    print("\n".join(bad), file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
