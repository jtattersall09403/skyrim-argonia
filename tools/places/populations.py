"""How many people a place of the new world holds, measured against Skyrim's places of the same kind.

    python -m tools.places populations                 # place records whose estimate is over their kind's usual range
    python -m tools.places populations --check         # every drafted place against the hard rules
    python -m tools.places populations <place_id> ...  # a drafted place: its measure, and who stays and who goes

The numbers are Skyrim's, measured from its own records (docs/research/skyrim/people-in-places.md section 2,
re-run by `python -m tools.places.skyrim_populations`). Each of our place kinds maps to one Skyrim type (RULES):
its usual range is the middle half of Skyrim's places of that type, its ceiling the most people any of them holds.
A place record's number is an early estimate that binds nobody (owner, 2026-12-23) and is never judged here; a
drafted place's people, with the quest people placed
there at the start, sit at or under it too, at no more than PER_INTERIOR people per interior, and with no more of
them outdoors by day than the type allows. The place check (tools/places/check.py, population) and the consistency
checker (draft) both call `place_faults` here.

Who stays when a place is cut, in order: anyone a quest, a story line, a dialogue line of another person or another
place's record names; the service givers a player needs (a trader, an innkeeper, a smith, a travel operator, one
guard for the law); then one per household. Who goes first: people of no household, second guards, a second of the
same trade, then household members by the fewest mentions. Nobody is ever added.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "newworld" / "story" / "data" / "db"
PLACES = ROOT / "newworld" / "places"
PROGRAMMES = PLACES.parent / "sources" / "programmes"
QUESTS = ROOT / "newworld" / "story" / "quests"
TALK = ROOT / "newworld" / "story" / "talk"

PER_INTERIOR = 4.0      # Skyrim keeps 2 to 4 people per enterable interior (city 3.4, village 3.8, farm 3.0)
# Guards for each other person, the fewest any Skyrim city of the size keeps at a new game's start, the garrison of the
# side that does not hold it left out (docs/research/skyrim/people-in-places.md, Guards): Solitude's 30 for 72, Winterhold's
# 3 for 12. No city keeps more than Markarth's 38.
GUARD_SHARE = {"metropolis": (30, 72), "large-city": (30, 72), "small-city": (3, 12)}
MOST_GUARDS = 38
DAY = range(8, 20)      # the hours a person is counted where they are: Skyrim's people were measured by day


@dataclass(frozen=True)
class Rule:
    id: str
    skyrim: str          # the Skyrim type it is measured against
    lo: int              # the usual range: Skyrim's middle half
    hi: int
    ceiling: int         # the most people any Skyrim place of the type holds
    out_max: int | None  # outdoors by day, at most this many (a place with no interior, a camp)
    out_share: float | None  # outdoors by day, at most this share (a place with interiors)
    per_interior: bool   # held to PER_INTERIOR people per interior
    why: str


RULES = {r.id: r for r in (
    Rule("metropolis", "City (Whiterun, Solitude, Riften, Markarth, Windhelm)", 90, 108, 112, None, 0.45, True,
         "a seat of power the size of Solitude or Windhelm"),
    Rule("large-city", "City, its low end (Raven Rock 37 to Windhelm 85)", 37, 85, 112, None, 0.45, True,
         "a city drawn below the metropolis tier: Skyrim's smaller cities"),
    Rule("small-city", "Hold capital (Dawnstar, Falkreath, Morthal, Winterhold)", 22, 31, 37, None, 0.45, True,
         "a regional city is what Skyrim's hold capitals are: a seat of 7 to 16 buildings"),
    Rule("town", "Small town (Riverwood, Ivarstead, Rorikstead, Dragon Bridge)", 10, 13, 17, None, 0.45, True,
         "a market town of 4 to 8 interiors"),
    Rule("village", "Village (Kynesgrove, Stonehills, Darkwater Crossing)", 7, 8, 10, None, 0.5, True,
         "a village of a few households round one trade"),
    Rule("hamlet", "Village, its low end", 5, 7, 8, None, 0.5, True,
         "a named handful of houses, smaller than a village"),
    Rule("outpost", "Small working place (farm, mill, inn, hunter's or fisher's camp)", 3, 4, 5, 3, 0.5, True,
         "a waystation, weir, landing or trading post is the size of a Skyrim farm or mill: 3 or 4 with a house, "
         "2 or 3 living outdoors"),
    Rule("farm", "Farm", 2, 4, 5, 3, 0.5, True, "a farm, homestead or estate: one household and a hand or two"),
    Rule("mill", "Mill or sawmill", 1, 3, 4, 3, 0.5, True, "a logging camp or quarry works like a mill"),
    Rule("mine", "Mine", 3, 6, 8, 3, 0.5, True, "a worked mine: most of its people underground"),
    Rule("garrison", "Fort or military camp", 10, 17, 19, None, None, False,
         "soldiers only; a camp holds 10 or 11 outdoors, a fort 12 to 19"),
    Rule("hostile-camp", "Bandit camp", 5, 7, 15, 3, None, False,
         "people who attack on sight: 5 to 7 occupants, 3 or fewer outdoors, the rest in the camp's building"),
    Rule("tribal-camp", "Orc stronghold", 8, 10, 12, None, 0.5, True,
         "a walled camp of one people that is calm to a stranger: an Orc stronghold, its people indoors"),
)}



def guards_wanted(rule_id: str | None, others: int) -> int:
    """The fewest guards a city of this rule keeps for its other people; 0 for a place smaller than a city."""
    n, of = GUARD_SHARE.get(rule_id or "", (0, 1))
    return min(MOST_GUARDS, -(-n * others // of))


KIND_RULE = {"estate": "farm", "farm": "farm", "homestead": "farm", "logging-camp": "mill", "quarry": "mill",
             "mine": "mine", "fort": "garrison", "keep": "garrison", "prison": "garrison", "hamlet": "hamlet",
             "outpost": "outpost", "ferry": "outpost", "lighthouse": "outpost", "station": "outpost",
             "peak": "outpost", "landmark": "outpost", "belvedere": "outpost", "cave": "hostile-camp",
             "outlaw-camp": "hostile-camp", "tribal-camp": "tribal-camp"}
TIER_RULE = {"metropolis": "metropolis", "megalopolis": "metropolis", "large-city": "large-city",
             "small-city": "small-city", "town": "town", "village": "village"}
HOSTILE_TO_CAMP = ("tribal-camp", "outlaw-camp", "belvedere", "cave", "outpost", "hamlet")


def rule_for(kind: str | None, tier: str | None, disposition: str | None) -> Rule | None:
    """The rule of a place: a city, town or village by its drawn tier; a camp, outpost or lookout held by people who
    attack on sight is a hostile camp; every other kind by KIND_RULE. None for a kind no person lives in."""
    if kind in ("city", "town", "village") and tier in TIER_RULE:
        return RULES[TIER_RULE[tier]]
    if disposition == "hostile" and kind in HOSTILE_TO_CAMP:
        return RULES["hostile-camp"]
    rid = KIND_RULE.get(kind or "")
    return RULES[rid] if rid else None


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def records(db: Path = DB) -> dict[str, dict]:
    """{place id: record with its tier, disposition and rule}: every place record of the built database."""
    sym = {s["id"]: s for s in _jsonl(db / "symbol.jsonl")}
    disp = {d["place_id"]: d.get("disposition_id") for d in _jsonl(db / "place_danger.jsonl")}
    out = {}
    for p in _jsonl(db / "place.jsonl"):
        tier = sym.get(p.get("symbol_id"), {}).get("settlement_tier_id")
        out[p["id"]] = dict(p, tier=tier, disposition=disp.get(p["id"]),
                            rule=rule_for(p.get("place_kind_id"), tier, disp.get(p["id"])))
    return out


# ---- a drafted place ----------------------------------------------------------------------------------------------
_QUEST_FILES: dict[Path, tuple[tuple[int, int], dict]] = {}


def _quest_file(f: Path) -> dict:
    """One quest record, parsed once per process while its size and time stand (the C loader where it is built):
    every draft check read all the quest records afresh, 10 s of a 13 s check."""
    import yaml
    st = f.stat()
    key = (st.st_mtime_ns, st.st_size)
    hit = _QUEST_FILES.get(f)
    if hit and hit[0] == key:
        return hit[1]
    d = yaml.load(f.read_text(), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}
    _QUEST_FILES[f] = (key, d)
    return d


def _quest_people(place_id: str, quests: Path = QUESTS) -> list[dict]:
    """The quest people placed at the place when the game starts (enabled), people not creatures, each once."""
    seen: dict[str, dict] = {}
    for f in sorted(quests.rglob("*.yaml")):
        d = _quest_file(f)
        names = {c.get("id"): c.get("name") for c in d.get("cast") or []}
        for p in d.get("placements") or []:
            a = p.get("anchor") or {}
            base = str((p.get("base") or {}).get("id") or "")
            if p.get("kind") != "person" or a.get("place") != place_id or "ecology" in base:
                continue
            if p.get("enabled") is False:
                continue
            seen.setdefault(p["ref"], {"ref": p["ref"], "name": p.get("name") or names.get(p["ref"]) or p["ref"],
                                       "hostile": bool(p.get("hostile")), "quest": d.get("id")})
    return list(seen.values())


def _outdoor_share(row: dict) -> float:
    """The share of the day's hours (DAY) a person's routine puts them in the exterior."""
    hours = [0] * 24
    for s in row.get("routine") or []:
        out = (s.get("at") or {}).get("space") == "exterior"
        for h in range(int(s.get("start", 0)), int(s.get("start", 0)) + int(s.get("hours", 0))):
            hours[h % 24] = 1 if out else 0
    if not row.get("routine"):
        return 1.0 if row.get("home") == "exterior" else 0.0
    return sum(hours[h] for h in DAY) / len(DAY)


@dataclass
class Measure:
    place_id: str
    rule: Rule | None
    people: int          # the place's own people rows
    quest: int           # quest people placed there at the start who are not rows (hostile ones only at a hostile place)
    interiors: int       # the place's interior spaces
    outdoors: float      # people outdoors by day (the sum of each person's share of the day outside)
    open_beds: int = 0   # of its own people, those whose bed is out of doors (a boat, an open flower): they crowd no room

    @property
    def count(self) -> int:
        return self.people + self.quest

    @property
    def per_interior(self) -> float | None:
        return (self.count - self.open_beds) / self.interiors if self.interiors else None


def measure(place_id: str, rec: dict | None = None, places: Path = PLACES, quests: Path = QUESTS,
            db: Path = DB) -> Measure:
    rec = rec if rec is not None else records(db).get(place_id, {})
    pdir = places / place_id
    rows = _jsonl(pdir / "people.jsonl")
    names = {r.get("name") for r in rows}
    hostile_place = rec.get("disposition") == "hostile"
    q = [p for p in _quest_people(place_id, quests) if p["name"] not in names and (hostile_place or not p["hostile"])]
    spaces = [s.name for s in (pdir / "spaces").iterdir() if s.is_dir() and s.name != "exterior"] \
        if (pdir / "spaces").is_dir() else []
    outdoors = sum(_outdoor_share(r) for r in rows) + sum(1.0 for _ in q)  # quest people stand where placed: outside
    opened = sum(1 for r in rows if isinstance(r.get("bed"), dict) and r["bed"].get("space") == "exterior")
    return Measure(place_id, rec.get("rule"), len(rows), len(q), len(spaces), round(outdoors, 1), opened)


# The drafted places whose people are over their kind's usual range and owed a cut by their place agents, by the
# list in docs/research/skyrim/populations/<place>.md: {place: (people now, target, since)}. A place leaves this list
# in the commit that cuts it; while on it, its findings are owed, never failing.
OWED: dict[str, tuple[int, int, str]] = {}


def owed(m: Measure) -> str | None:
    """The owed line of a place on OWED, else None."""
    if m.place_id not in OWED:
        return None
    now, target, since = OWED[m.place_id]
    return (f"{m.place_id}: owed since {since}: {m.count} people (listed at {now}), to be cut to {target} by "
            f"docs/research/skyrim/populations/{m.place_id}.md")


def place_faults(m: Measure) -> list[str]:
    """A drafted place's people against its rule: over its usual range, people per interior, outdoors by day. A place
    on OWED has none (its line is `owed`)."""
    r = m.rule
    if r is None or m.count == 0 or m.place_id in OWED:
        return []
    if (PROGRAMMES / f"{m.place_id}.json").exists():     # a city built to a programme: each person cast from its own beds and works
        return [f"{m.place_id}: {m.per_interior:.1f} people per interior ({m.count} in {m.interiors}), over {PER_INTERIOR:g}"] \
            if r.per_interior and m.interiors and m.per_interior > PER_INTERIOR else []
    bad = []
    if r.hi < m.count <= r.ceiling:
        bad.append(f"{m.place_id}: {m.count} people ({m.people} of its own, {m.quest} placed by quests), over the "
                   f"{r.id} usual range of {r.lo} to {r.hi}")
    if m.count > r.ceiling:
        bad.append(f"{m.place_id}: {m.count} people ({m.people} of its own, {m.quest} placed by quests), over the "
                   f"{r.id} ceiling of {r.ceiling} (usual {r.lo} to {r.hi})")
    if r.per_interior and m.interiors and m.per_interior > PER_INTERIOR:
        bad.append(f"{m.place_id}: {m.per_interior:.1f} people per interior ({m.count} in {m.interiors}), over "
                   f"{PER_INTERIOR:g}")
    cap = r.out_max
    if cap is None and r.out_share is not None and m.interiors:
        cap = round(max(r.out_share * m.count, 2), 1)
    if cap is not None and m.outdoors > cap + 1e-6:
        bad.append(f"{m.place_id}: {m.outdoors:g} people outdoors by day, over {cap:g} for its kind ({r.id}) "
                   f"(of {m.count} people, {m.interiors} interiors)")
    return bad


# ---- who stays ---------------------------------------------------------------------------------------------------
NEEDED = ("trader", "inn", "smith", "rootworm", "ferry", "boat", "travel", "carriage")


def _mentions(name: str, place_id: str) -> list[str]:
    """Files outside the person's own rows that name them: quests, story lines, another place's files, the place
    records, another person's dialogue."""
    paths = [QUESTS, ROOT / "story" / "design" / "quests", ROOT / "story" / "design" / "story-lines",
             ROOT / "newworld" / "sources" / "research" / "places", TALK / place_id]
    from tools.places.variant import game_places
    paths += [PLACES / p for p in game_places(PLACES) if p != place_id]
    paths = [str(p) for p in paths if p.exists()]
    out = subprocess.run(["grep", "-rlw", "--include=*.yaml", "--include=*.md", "--include=*.json", "--include=*.jsonl",
                          "--include=*.tsv", "-e", name, *paths], capture_output=True, text=True).stdout.split()
    skip = ("timelog", "ledger", "agent-edits", "/edits/", "STATE.md", "walk-faults")
    return sorted({o for o in out if not any(s in o for s in skip)})


def propose(place_id: str, target: int, places: Path = PLACES) -> list[dict]:
    """Every person of a drafted place, in the order they stay (first) or go (last), each with its reason; the first
    `target` minus the quest people stay."""
    rows = _jsonl(places / place_id / "people.jsonl")
    per = {p["id"]: p for p in _jsonl(DB / "person.jsonl")}
    hh_seen: set = set()
    trades: collections.Counter = collections.Counter()
    out = []
    guards = 0
    for r in rows:
        p = per.get(r["id"], {})
        own_talk = f"{r['id']}.tsv"
        refs = [x for x in _mentions(r["name"], place_id) if not x.endswith(own_talk)]
        svc = [s.get("kind", "") for s in r.get("services") or []]
        out.append({"name": r["name"], "id": r["id"], "role": r.get("role"), "trade": p.get("trade") or "",
                    "household": (r.get("household") or {}).get("id"), "relation": (r.get("household") or {}).get("relation"),
                    "home": r.get("home"), "services": svc, "refs": refs, "outdoors": round(_outdoor_share(r), 2)})
    for o in out:
        named = [x for x in o["refs"] if "/talk/" not in x]
        talked = [x for x in o["refs"] if "/talk/" in x]
        if named:
            o["rank"], o["why"] = 0, "named in " + ", ".join(sorted({Path(x).name for x in named})[:3])
        elif any(k.startswith(NEEDED) or k in ("rootworm-stop", "travel-stop") for k in o["services"]):
            o["rank"], o["why"] = 1, "a service a player needs: " + ", ".join(o["services"])
        elif o["role"] == "guard" and guards == 0:
            guards += 1
            o["rank"], o["why"] = 1, "the law: the first guard"
        elif o["role"] == "guard":
            o["rank"], o["why"] = 4, "a second guard"
        elif o["relation"] in ("head",) and o["household"] not in hh_seen:
            o["rank"], o["why"] = 2, "one per household (its head)"
        elif o["relation"] in ("lodger", "levy") or not o["household"]:
            o["rank"], o["why"] = 3, "of no household of its own"
        else:
            o["rank"], o["why"] = 5, f"a household's {o['relation']}"
        if o["rank"] in (0, 1, 2):
            hh_seen.add(o["household"])
        t = re.sub(r"[,;].*", "", o["trade"]).strip().lower()
        trades[t] += 1
        if o["rank"] >= 2 and trades[t] > 1:
            o["rank"], o["why"] = max(o["rank"], 4) + 0.5, f"a second {t}"
        o["mentions"] = len(talked)
    out.sort(key=lambda o: (o["rank"], -o["mentions"]))
    for i, o in enumerate(out):
        o["stays"] = i < target
    return out


def over_range(recs: dict) -> list[dict]:
    """Every place record over its kind's usual range, with its target (the top of the usual range)."""
    rows = []
    for pid, rec in sorted(recs.items(), key=lambda kv: (kv[1].get("rule").id if kv[1].get("rule") else "", kv[0])):
        r, pop = rec.get("rule"), rec.get("population") or 0
        if r and pop > r.hi:
            rows.append({"id": pid, "name": rec["name"], "kind": rec.get("place_kind_id"), "rule": r.id,
                         "population": pop, "target": r.hi, "ceiling": r.ceiling})
    return rows


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places populations")
    ap.add_argument("places", nargs="*")
    ap.add_argument("--check", action="store_true", help="every drafted place against the hard rules")
    ap.add_argument("--target", type=int, help="with one place: how many stay")
    a = ap.parse_args(argv)
    recs = records()
    if a.check:
        bad = []
        from tools.places.variant import game_places
        for d in [p for p in game_places(PLACES) if (PLACES / p / "people.jsonl").exists()]:
            m = measure(d, recs.get(d, {}))
            bad += place_faults(m)
            if (o := owed(m)):
                print("owed:", o)
        print("\n".join(bad) or "every place within its kind's people rules")
        return 1 if bad else 0
    if not a.places:
        for r in over_range(recs):
            print(f"{r['id']:<28} {r['name']:<24} {r['kind']:<13} {r['rule']:<13} {r['population']:>4} -> {r['target']}")
        return 0
    for pid in a.places:
        m = measure(pid, recs.get(pid, {}))
        print(f"== {pid}: {m.count} ({m.people} own, {m.quest} quest), {m.interiors} interiors, "
              f"{m.outdoors:g} outdoors by day; rule {m.rule.id if m.rule else None}")
        for f in place_faults(m):
            print("  FAULT", f)
        tgt = a.target if a.target is not None else (m.rule.hi - m.quest if m.rule else m.people)
        for o in propose(pid, tgt):
            print(f"  {'stays' if o['stays'] else 'GOES '} {o['name']:<20} {o['role']:<12} {o['trade'][:38]:<38} "
                  f"home={o['home']} out={o['outdoors']} | {o['why']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
