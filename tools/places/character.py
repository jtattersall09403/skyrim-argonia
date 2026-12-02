"""A drafted place's character and the life it promises, checked from its record (docs/design/town-character.md).

The place's character lives in its record, as notes like any other (newworld/sources/research/places, aspects in
newworld/sources/key.json): `idea` (the one idea), `conflict` (the quarrel and the named people on each side) and
`arrival` (the moment at a way in), and on its people `news` (what each tells as local news, theirs alone). Ties are
the people source's `relations`. This verb checks what records can hold; the rest is judged by eye.

- **character**: a drafted place (one with a people source) has its idea, conflict and arrival notes; in a city or
  town the arrival and the conflict each name at least one of the place's own people (Skyrim's cities and larger
  towns greet the player with a moment between named people: the arrival scenes, measured in
  docs/research/skyrim/living-towns.md).
- **news**: in a place of eight people or more, at least two of its people tell news (how many more is the place's
  judgement: Skyrim's gossip is in scenes and is not counted per person).
- **services by size**: a city carries an inn, a general trader, a smith, an apothecary, a temple or Hist blessing
  and a trainer; a town of twenty people or more an inn and a general trader (every Skyrim city and every Skyrim
  town of twenty or more does, measured: `newworld/sources/life/skyrim_towns.json`).
- **ties**: in a city or town, the ties number at least 0.2 a person, and those not of kin (friend, rival, owes,
  works for) at least 0.08 a person and at least one (Skyrim's cities and towns: 0.21 to 1.4 relationships a person,
  0.10 to 0.42 of them not kin or allies; the floors pass every one of them).

    python -m tools.places character <place_id> [<place_id> ...]   # 0 when every check passes
    python -m tools.places character --all                         # every place with a people source
    python -m tools.places character --skyrim                      # the floors run over Skyrim's own settlements
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
DB = ROOT / "newworld" / "story" / "data" / "db"
SOURCES = ROOT / "newworld" / "sources" / "people"
SKYRIM = ROOT / "newworld" / "sources" / "life" / "skyrim_towns.json"

ASPECTS = ("idea", "conflict", "arrival")
KIN = {"parent-of", "partner-of", "sibling-of", "kin-of"}
SERVICES = {
    "city": {"inn": {"trader-innkeeper"}, "general trader": {"trader-general"}, "smith": {"trader-blacksmith"},
             "apothecary": {"trader-apothecary"}, "temple or Hist blessing": {"shrine-blessing", "communion"},
             "trainer": {"trainer"}},
    "town": {"inn": {"trader-innkeeper"}, "general trader": {"trader-general"}},
}
TOWN_SERVICE_FLOOR = 20
TIES_PER_PERSON = 0.2
NON_KIN_PER_PERSON = 0.08


def size_of(kind: str | None) -> str:
    """The size class Skyrim's numbers are kept by: city, town or small (villages, outposts and camps)."""
    if kind in ("city", "metropolis", "capital"):
        return "city"
    if kind == "town":
        return "town"
    return "small"


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []


def named(text: str, names: list[str]) -> list[str]:
    return [n for n in names if n and re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", text)]


def check_notes(notes: dict[str, str], size: str, names: list[str], tellers: int) -> list[str]:
    faults = [f"character: the record has no '{a}' note" for a in ASPECTS if not notes.get(a, "").strip()]
    if size in ("city", "town"):
        for a in ("arrival", "conflict"):
            if notes.get(a) and not named(notes[a], names):
                faults.append(f"character: the {a} names none of the place's people")
    n = len(names)
    need = 2 if n >= 8 else 0
    if tellers < need:
        faults.append(f"news: {tellers} of {n} people tell news, under {need}")
    return faults


def check_services(size: str, n_people: int, give_kinds: set[str]) -> list[str]:
    need = SERVICES.get(size)
    if not need or (size == "town" and n_people < TOWN_SERVICE_FLOOR):
        return []
    return [f"services: a {size} of {n_people} people carries no {what}" for what, kinds in need.items()
            if not kinds & give_kinds]


def check_ties(size: str, n_people: int, relations: list[tuple[str, str, str]]) -> list[str]:
    if size not in ("city", "town") or n_people == 0:
        return []
    ties = len(relations)
    non_kin = sum(1 for _, k, _ in relations if k not in KIN)
    faults = []
    if ties < TIES_PER_PERSON * n_people:
        faults.append(f"ties: {ties} for {n_people} people, under {TIES_PER_PERSON} a person")
    if non_kin < max(1, NON_KIN_PER_PERSON * n_people):
        faults.append(f"ties: {non_kin} not of kin for {n_people} people, under {NON_KIN_PER_PERSON} a person")
    return faults


def place_row(pid: str) -> dict:
    return next((r for r in _jsonl(DB / "place.jsonl") if r.get("id") == pid), {})


def place_notes(pid: str) -> dict[str, str]:
    return {n["aspect_id"]: n["text"] for n in _jsonl(DB / "place_note.jsonl") if n.get("place_id") == pid}


def people_of(pid: str) -> list[dict]:
    src = SOURCES / f"{pid}.json"
    return json.loads(src.read_text())["people"] if src.exists() else []


def faults_of(pid: str) -> list[str]:
    """Every fault of a drafted place's character (the consistency checker's draft family reads this too)."""
    rec = place_row(pid.split("@")[0])
    size = size_of(rec.get("place_kind_id"))
    people = people_of(pid)
    names = [p.get("name") for p in people if p.get("name")]
    tellers = sum(1 for p in people if any(n.get("aspect") == "news" for n in p.get("notes", [])))
    relations = [(p["id"], r["kind"], r["to"]) for p in people for r in p.get("relations", [])]
    gives = {g["give_kind_id"] for g in _jsonl(DB / "place_give.jsonl") if g.get("place_id") == pid}
    return (check_notes(place_notes(pid), size, names, tellers) + check_services(size, len(people), gives)
            + check_ties(size, len(people), relations))


SKYRIM_KIN_RANKS = {"Lover", "Ally"}
JOB_TO_SERVICE = {"InnkeeperFaction": "inn", "MerchantFaction": "general trader", "BlacksmithFaction": "smith",
                  "ApothecaryFaction": "apothecary", "PriestFaction": "temple or Hist blessing",
                  "TrainerFaction": "trainer"}


def skyrim_faults(doc: dict) -> dict[str, list[str]]:
    """The services and ties floors run over Skyrim's own cities and towns (the calibration): name -> faults."""
    out = {}
    for name, s in doc["settlements"].items():
        if "Sanctuary" in name:   # the Dark Brotherhood's sanctuaries carry the town keyword but are not towns
            continue
        size = "city" if "LocTypeCity" in s["kind"] else "town" if "LocTypeTown" in s["kind"] else "small"
        n = s["people"]
        have = {JOB_TO_SERVICE[j.removeprefix("Job")] for j in s["jobs"] if j.removeprefix("Job") in JOB_TO_SERVICE}
        if s["children"].get("LocTypeTemple"):
            have.add("temple or Hist blessing")
        if s["children"].get("LocTypeInn"):
            have.add("inn")
        need = SERVICES.get(size, {})
        f = [] if (not need or (size == "town" and n < TOWN_SERVICE_FLOOR)) else \
            [f"services: no {w}" for w in need if w not in have]
        rela = [(None, "kin-of" if r.split("/")[0] in SKYRIM_KIN_RANKS else "friend-of", None)
                for r, k in s["rela"].items() for _ in range(k)]
        f += check_ties(size, n, rela)
        out[name] = f
    return out


def drafted() -> list[str]:
    return sorted(p.stem for p in SOURCES.glob("*.json") if p.stem != "lookups" and (PLACES / p.stem).is_dir())


def main(argv: list[str]) -> int:
    if argv[:1] == ["--skyrim"]:
        bad = {k: v for k, v in skyrim_faults(json.loads(SKYRIM.read_text())).items() if v}
        for k, v in bad.items():
            print(f"{k}: " + "; ".join(v))
        print(f"skyrim: {len(bad)} settlements fail the floors")
        return 1 if bad else 0
    ids = drafted() if argv[:1] == ["--all"] else argv
    if not ids:
        print(__doc__)
        return 2
    rc = 0
    for pid in ids:
        faults = faults_of(pid)
        print(f"{pid}: " + ("ok" if not faults else f"{len(faults)} faults"))
        for f in faults:
            print(f"  {f}")
        rc |= bool(faults)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
