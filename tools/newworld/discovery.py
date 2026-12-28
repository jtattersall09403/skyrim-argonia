"""Every minor place is a discovery of its own (docs/design/places-of-wonder.md). A minor place is every place that is
not a city, a town or the proving ground. Its record (docs/design/place-record.md) says what it is in a few plain words
(`what`) and marks one of its gives as the reason to go there (`"sharp": true`). This module derives when a player meets
it (`place_role`) from where it stands and how hard it is, and fails a place that repeats another, that rests on office
work or that promises what the game cannot do.

    python3 -m tools.newworld.discovery check                    # every minor place; exit 1 on a fault
    python3 -m tools.newworld.discovery check --base origin/main # only the places whose record changed since BASE
    python3 -m tools.newworld.discovery measure [--base REV]     # how alike the minor places are, today or at REV
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

from tools.newworld import place_record

ROOT = Path(__file__).resolve().parents[2]
RECORDS = "newworld/sources/research/places"
DB = "newworld/story/data/db"
MAJOR = {"city", "town"}
NOT_PLACES = {"proving-ground"}

ALIKE = 0.5         # two summaries share half the content words of the shorter one, their names left out
LOOT_ALIKE = 0.5    # the same of two loot gives' details
SAME_TYPE = 6       # places at most whose names end in one type word (Post, Camp, Farm), the map's own names apart
FILLER = {"cooking-pot", "harvest-common", "fishing", "free-bed", "combat-creature", "combat-foes", "combat-boss"}
GOODS = {"boss-chest", "treasure", "gold-hoard", "unique-item", "spell-tome", "skill-book", "ore-vein", "harvest-rare",
         "harvest-common", "fishing", "communion", "free-bed", "inn-room"}   # told by their detail; a
                                                                                       # service is told by its kind
SKILL = re.compile(r"Alchemy|Alteration|Archery|Block|Conjuration|Destruction|Enchanting|Heavy Armou?r|Illusion|Light Armou?r|"
                   r"Lockpicking|Marksman|One-handed|Pickpocket|Restoration|Smithing|Sneak|Speech|Two-handed", re.I)
SCENERY = re.compile(r"^\W*(?:an? |the )?(?:\w+ )?(?:view|vista|sight|scenery|atmosphere|lookout)\b", re.I)
BARE = re.compile(r"^\W*(?:an? |the )?(?:boss[- ]chest|chest|treasure|loot|cache)\W*$", re.I)
TYPE = re.compile(r"^(?:(Wreck of the) .+|(Fort) .+|.+ (Post|Station|Camp|Farm|Estate|Den|Mound|Spire|Roost|Watch|Waystation|"
                  r"Quarry|Mine|Pits?|Weir|Tower|Cave|Landing|Mounds|Burrow|House))$")
FORMULA = re.compile(r"^(?:The )?(?:[A-Z][\w'’-]*(?: of the| the)? ?){1,5}(?:is|was) (?:an? |the |one of )")
# The owner, 2026-12-24: "ENOUGH of the bureaucracy and tolls and tallies and records."
OFFICE = re.compile(r"\b(tolls?|toll-\w+|tall(?:y|ies)|ledgers?|clerks?|weigh(?:s|ing|ed)|tax(?:es)?|dues|paperwork|census|"
                    r"excise|customs men|receipts?|permits?|inspect\w*|registers?|inventor(?:y|ies)|reeves?|records?)\b|"
                    r"\bwatch(?:es|ing)? (?:over )?the road\b", re.I)
# What a design may not promise: nothing drifts, turns, sinks or floods in play (province-silhouettes, section 4).
MOVES = re.compile(r"\b(?:drifting|(?:rafts?|boats?|village|islands?|houses?|it|they) drifts?|(?:turns|spins|revolves|swings|rocks) (?:in|with|on|round)|with the (?:tide|season)s?|"
                   r"tide (?:rises|falls|comes)|(?:is|are) (?:hauled|winched|towed))\b", re.I)
STOP = set("a an the of in on at to and or is are it its that which with by from for as has have their they who where was were "
           "be there this into has had not but then than one two three four his her he she them".split())

# The first acts of the main quest and what it asks of the player there (docs/research/early-game-places.md). A place
# near one of them is met early; a place far from all of them is met later.
EARLY = ("outpost-m13-m65", "outpost-m11-m63", "jal-veesa", "outpost-m6-m66", "tribal-camp-m2-m68", "helstrom", "gideon",
         "imperial-ruin-m25-m85")
NEAR_M = 750
UNITS_PER_M = 70
HARD = {"D3", "D4", "D5"}
ROLES = {(False, True): "early help", (False, False): "waypost", (True, True): "early warning", (True, False): "later goal"}


def words(text: str, names: re.Pattern | None = None) -> set[str]:
    if names is not None:
        text = names.sub(" ", text)
    return {w for w in re.findall(r"[a-z][a-z'-]+", text.lower()) if w not in STOP}


def alike(a: set[str], b: set[str]) -> float:
    return len(a & b) / max(1, min(len(a), len(b)))


def role(place_id: str, band: str, where: dict[str, tuple[float, float]], names: dict[str, str]) -> tuple[str, str]:
    """(role, why) from the ground's danger and how near the place stands to where the main quest begins."""
    d, near = min((math.dist(where[place_id], where[e]) / UNITS_PER_M, e) for e in EARLY if e in where)
    hard = band in HARD
    why = (f"{band} ground, on the main quest's first road" if near == place_id else
           f"{band} ground, {round(d, -1):.0f} m from {names[near]}, where the main quest goes early")
    return ROLES[(hard, d <= NEAR_M)], why


def rows(records: dict[str, dict], places: list) -> list[dict]:
    """The rows of `place_role`: `places` are the rows of `place` (id, name, place_kind_id, danger_band_id, world_x, world_y)."""
    where = {p.id: (p.world_x, p.world_y) for p in places}
    names = {p.id: p.name for p in places}
    out = []
    for p in places:
        rec = records.get(p.id) or {}
        if p.place_kind_id in MAJOR or p.id in NOT_PLACES or not rec:
            continue
        r, why = role(p.id, p.danger_band_id, where, names)
        out.append({"place_id": p.id, "role": r, "role_why": why})
    return out


# ---- reading a revision -------------------------------------------------------------------------------------------

def _text(path: str, base: str | None) -> str:
    if base is None:
        return (ROOT / path).read_text()
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{base}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def _lines(path: str, base: str | None) -> list[dict]:
    return [json.loads(ln) for ln in _text(path, base).splitlines() if ln]


def load(base: str | None = None) -> tuple[dict[str, dict], dict[str, dict], list[str]]:
    """(minor places' records, their rows of `place`, every name in the province) at a revision."""
    recs = place_record.records(base)
    place = {p["id"]: p for p in _lines(f"{DB}/place.jsonl", base)}
    minor = {i: r for i, r in recs.items() if i in place and i not in NOT_PLACES and kind(r, place[i]) not in MAJOR}
    names = [r.get("name") or place[i]["name"] for i, r in recs.items() if i in place]
    names += [r["name"] for r in _lines(f"{DB}/region.jsonl", base)] + [r["name"] for r in _lines(f"{DB}/culture.jsonl", base)]
    return minor, place, names


def kind(rec: dict, row: dict) -> str:
    return rec.get("place_kind_id") or row["place_kind_id"]


def name_pattern(names: list[str]) -> re.Pattern:
    all_ = {n for n in names if n} | {n.split()[0] for n in names if n and not n.startswith("The ")}
    return re.compile("|".join(re.escape(n) for n in sorted(all_, key=len, reverse=True)))


def neighbours(ids: list[str], place: dict[str, dict], n: int = 2) -> dict[str, list[str]]:
    """Each place's n nearest minor places: the ones a player meets before and after it."""
    at = {i: (place[i]["world_x"], place[i]["world_y"]) for i in ids}
    return {a: [b for _, b in sorted((math.dist(at[a], at[b]), b) for b in ids if b != a)[:n]] for a in ids}


def type_word(name: str) -> str | None:
    m = TYPE.match(name)
    return next(g for g in m.groups() if g) if m else None


def on_the_map(rec: dict, row: dict) -> bool:
    """The name stands on Project Tamriel's map, so it stays (A-names-keep-canon)."""
    label = row.get("map_label") or ""
    return bool(label) and not label.startswith("[") and label.lower() == (rec.get("name") or row["name"]).lower()


def sharp_of(rec: dict) -> dict | None:
    return next((g for g in rec.get("gives") or [] if g.get("sharp")), None)


def same_give(a: dict, b: dict) -> bool:
    """Two sharp gives send a player to both places for one thing: one service, or goods told in the same words."""
    if a["kind"] != b["kind"]:
        return False
    if a["kind"] == "trainer":
        return skill(a["detail"]) == skill(b["detail"])
    if a["kind"] in GOODS:
        return alike(words(a["detail"]), words(b["detail"])) >= LOOT_ALIKE
    return True


def skill(detail: str) -> str:
    """The skill a trainer's detail names, its rank left out: 'Journeyman Sneak trainer, ...' and 'Sneak, Apprentice, ...'."""
    m = SKILL.search(detail)
    return m.group(0).lower().replace("marksman", "archery") if m else detail.lower()


def faults(minor: dict[str, dict], place: dict[str, dict], names: list[str],
           only: set[str] | None = None, old: dict[str, dict] | None = None) -> list[str]:
    """`old` are the base's records: a word of office work or of moving that a place's record has there is not judged again."""
    out = []
    pat = name_pattern(names)
    said = {i: words(r["summary"], pat) for i, r in minor.items()}
    near = neighbours(sorted(minor), place)
    whats, types = defaultdict(list), defaultdict(list)
    for i, r in minor.items():
        whats[r.get("what", "").lower()].append(i)
        if (t := type_word(r["name"])) and not on_the_map(r, place[i]):
            types[t].append(i)
    label = {i: r["name"] for i, r in minor.items()}
    for i, r in sorted(minor.items()):
        if only is not None and i not in only:
            continue
        had = json.dumps((old or {}).get(i, {}), ensure_ascii=False).lower()
        new = lambda rx, t: next((m for m in rx.finditer(t) if m.group(0).lower() not in had), None)
        who, what = f"{i} ({label[i]})", r.get("what")
        if not what:
            out.append(f"{who}: no `what`: say in two to seven plain words what the place is, unlike any other")
        else:
            if len(what.split()) > 7:
                out.append(f"{who}: its what {what!r} is longer than seven words")
            if what.lower().replace(" ", "-") == kind(r, place[i]):
                out.append(f"{who}: its what is only the place's kind")
            if len(whats[what.lower()]) > 1:
                out.append(f"{who}: its what is also said of {', '.join(label[j] for j in whats[what.lower()] if j != i)}")
        if any(x["kind"] == "follower" for x in r.get("gives") or []):
            out.append(f"{who}: it promises a follower: no companions anywhere (owner); give a trainer, goods or a service")
        g = sharp_of(r)
        if g is None:
            out.append(f"{who}: no give is marked sharp: which one would a player cross the map for?")
        else:
            if SCENERY.match(g["detail"]):
                out.append(f"{who}: its sharp give is scenery ({g['detail'][:60]!r}): give a thing got, a service used or knowledge acted on")
            if BARE.match(g["detail"]):
                out.append(f"{who}: its sharp give {g['detail']!r} does not say what is got")
            for j in near[i]:
                h = sharp_of(minor[j])
                if h and same_give(g, h):
                    out.append(f"{who}: its sharp give is the same as {label[j]}'s next to it ({g['kind']}: {h['detail'][:60]!r})")
        text = {"what": what or "", "summary": r["summary"]} | {f"note {n['aspect']}": n["text"] for n in r.get("notes") or []}
        text |= {f"give {n}": x["detail"] for n, x in enumerate(r.get("gives") or [])}
        for k, t in text.items():
            if m := new(OFFICE, t):
                out.append(f"{who}: {k} speaks of {m.group(0)!r}: no office work, tolls or tallies in a place's idea (owner)")
            if m := new(MOVES, t):
                out.append(f"{who}: {k} says {m.group(0)!r}: nothing of a place moves in play")
        look = words(place_record.note(r, "look"), pat)
        for j, o in minor.items():
            if j != i and look and (v := alike(look, words(place_record.note(o, "look"), pat))) >= ALIKE:
                out.append(f"{who}: its look is {v:.2f} like {label[j]}'s: give it a mass of its own")
        score, j = max(((alike(said[i], said[k]), k) for k in minor if k != i), default=(0, ""))
        if score >= ALIKE:
            shared = ", ".join(sorted(said[i] & said[j]))
            out.append(f"{who}: its summary is {score:.2f} like {label[j]}'s ({shared}): tell what happened or is done here that is done nowhere else")
        if FORMULA.match(r["summary"]):
            out.append(f"{who}: its summary opens on the formula 'X is a ...': open on the thing itself")
        t = type_word(label[i])
        if t and i in types[t] and len(types[t]) > SAME_TYPE:
            out.append(f"{who}: {len(types[t])} places are named '{t}' (at most {SAME_TYPE}): name it for what is found there")
    return out


def measure(base: str | None = None) -> dict[str, int]:
    minor, place, names = load(base)
    pat = name_pattern(names)
    said = {i: words(r["summary"], pat) for i, r in minor.items()}
    near = neighbours(sorted(minor), place)
    types = Counter(type_word(r["name"]) for i, r in minor.items() if not on_the_map(r, place[i]))
    kinds = {i: {g["kind"] for g in r.get("gives") or []} - FILLER - {"boss-chest", "treasure"} for i, r in minor.items()}
    bare = {i for i, r in minor.items() for g in r.get("gives") or [] if BARE.match(g["detail"])}
    sharp = {i: sharp_of(r) for i, r in minor.items()}
    return {
        "minor places": len(minor),
        "summary half or more like another place's": sum(max(alike(said[i], said[j]) for j in minor if j != i) >= ALIKE for i in minor),
        "summary opens 'X is a ...'": sum(bool(FORMULA.match(r["summary"])) for r in minor.values()),
        "name ends in a type word more than six of our names share": sum(
            types[type_word(r["name"])] > SAME_TYPE for i, r in minor.items() if type_word(r["name"]) and not on_the_map(r, place[i])),
        "a give that is only 'boss chest' or the like": len(bare),
        "no give beyond filler, fights and an unnamed chest": sum(
            not k and not (sharp[i] and not BARE.match(sharp[i]["detail"])) for i, k in kinds.items()),
        "a marked give unlike both its neighbours'": sum(
            bool(sharp[i]) and not any(sharp[j] and same_give(sharp[i], sharp[j]) for j in near[i]) for i in minor),
        "says what it is in words of its own": sum(bool(r.get("what")) for r in minor.values()),
    }


def changed(base: str, minor: dict[str, dict]) -> set[str]:
    old = place_record.records(base)
    keys = ("name", "what", "summary", "gives", "notes")
    return {i for i, r in minor.items() if "lore" in old.get(i, {"lore": 0}) and any(r.get(k) != old.get(i, {}).get(k) for k in keys)
            or any(r.get(k) != old.get(i, {}).get(k) for k in ("name", "summary", "gives"))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("act", choices=("check", "measure"))
    ap.add_argument("--base")
    a = ap.parse_args(argv)
    if a.act == "measure":
        for k, v in measure(a.base).items():
            print(f"{v:4d}  {k}")
        return 0
    minor, place, names = load()
    only = (changed(a.base, minor) if a.base else set(minor)) - place_record.kept()
    seals, recs = place_record.approved(), place_record.records()
    only -= {i for i in only if seals.get(i) == place_record.seal(recs[i])}      # a text the owner approved stands as he read it
    bad = faults(minor, place, names, only, place_record.records(a.base) if a.base else None)
    print("\n".join(bad))
    print(f"discoveries: {len(only)} place(s) read, {len(bad)} fault(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
