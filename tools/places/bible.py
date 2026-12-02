"""A place's bible and the life it promises, checked by records (docs/design/town-character.md).

Every drafted place of the new world has a bible, `newworld/places/<id>/bible.md`: its one idea and the layers that
say it, written from the place record and the lore before the people, rooms, dressing, stock, story, talk, sound and
light are made. This verb checks what records can hold; the rest is judged by eye.

- **bible**: the file exists, holds every section of the template (`SECTIONS`) with words under it, and cites the
  record or the lore (`place_note:`, `place_give:`, `story/lore/`, a quest record) at least three times.
- **no restating**: the bible holds what the record lacks (the idea, the layers' answers, the arrival moment, the
  news, the memorable people) and cites the record for its facts; a run of seven words or more taken from the
  place's notes (`place_note`) is a restated fact, which lives once in the record (docs/design/consistency.md).
- **first five minutes**: in a city or town, the arrival section names at least one of the place's own people
  (Skyrim's cities and its larger towns each greet the player with a moment between named people: the arrival
  scenes, measured in docs/research/skyrim/living-towns.md).
- **talk of each other**: in a place of eight people or more, the talk section names at least two of its people.
- **services by size**: a city carries an inn, a general trader, a smith, an apothecary, a temple or Hist blessing
  and a trainer; a town of twenty people or more an inn and a general trader (every Skyrim city and every Skyrim
  town of twenty or more does, measured: `newworld/sources/life/skyrim_towns.json`).
- **ties**: in a city or town, the people source's ties (`relations`) number at least 0.2 a person, and those that
  are not kin (friend, rival, owes, works for) at least 0.08 a person and at least one (Skyrim's cities and towns: 0.21
  to 1.4 relationships a person, 0.10 to 0.42 of them not kin or allies; the floors pass every one of them).

    python -m tools.places bible <place_id> [<place_id> ...]     # 0 when every check passes
    python -m tools.places bible --all                           # every place with a people file
    python -m tools.places bible --skyrim                        # the floors run over Skyrim's own settlements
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

SECTIONS = (
    "The one idea",
    "Who rules, and how it shows",
    "The conflict",
    "The secret",
    "The first five minutes",
    "The people as a society",
    "A day and a night",
    "What people talk about",
    "Things to do",
    "The made place",
    "Sound, music and light",
    "Law and the edge",
    "What changes",
    "The source's own character",
    "To make it alive",
)
CITE = re.compile(r"place_note:|place_give:|story/lore/|newworld/story/quests/|person_note:")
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


def sections(text: str) -> dict[str, str]:
    out, cur = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = ""
        elif cur is not None:
            out[cur] += line + "\n"
    return out


RUN = 7


def _runs(text: str) -> set[tuple[str, ...]]:
    w = re.findall(r"[a-z0-9'-]+", text.lower())
    return {tuple(w[i:i + RUN]) for i in range(len(w) - RUN + 1)}


def restated(text: str, notes: list[str]) -> list[str]:
    """Each span of RUN words or more the bible shares with the record's notes, in the bible's order."""
    have = set().union(*(_runs(n) for n in notes)) if notes else set()
    w = re.findall(r"[a-z0-9'-]+", text.lower())
    hit = [False] * len(w)
    for i in range(len(w) - RUN + 1):
        if tuple(w[i:i + RUN]) in have:
            hit[i:i + RUN] = [True] * RUN
    spans, i = [], 0
    while i < len(w):
        if hit[i]:
            j = i
            while j < len(w) and hit[j]:
                j += 1
            spans.append(" ".join(w[i:j]))
            i = j
        else:
            i += 1
    return spans


def without_news(text: str) -> str:
    """The bible less its news items, which are the tellers' briefs and may retell a fact of the record."""
    return re.sub(r"(?ms)^## What people talk about\n.*?(?=^## )", "", text)


def place_notes(pid: str) -> list[str]:
    return [n["text"] for n in _jsonl(DB / "place_note.jsonl") if n.get("place_id") == pid]


def record_restated(pid: str) -> list[str]:
    """The spans of a place's bible that restate its record's notes (the consistency checker's draft family)."""
    f = PLACES / pid / "bible.md"
    return restated(without_news(f.read_text()), place_notes(pid)) if f.exists() else []


def check_bible(text: str, size: str, names: list[str], notes: list[str] | None = None) -> list[str]:
    faults, secs = [], sections(text)
    for r in restated(without_news(text), notes or []):
        faults.append(f"bible: restates the record ('{r}'): cite place_note instead")
    for s in SECTIONS:
        if not secs.get(s, "").strip():
            faults.append(f"bible: section '{s}' is missing or empty")
    if len(CITE.findall(text)) < 3:
        faults.append("bible: cites the record or the lore fewer than three times")
    named = lambda body: [n for n in names if n and re.search(rf"\b{re.escape(n)}\b", body)]  # noqa: E731
    if size in ("city", "town") and secs.get("The first five minutes", "").strip() \
            and not named(secs["The first five minutes"]):
        faults.append("bible: the first five minutes of a city or town name none of its people")
    if len(names) >= 8 and secs.get("What people talk about", "").strip() \
            and len(named(secs["What people talk about"])) < 2:
        faults.append("bible: the talk of a place of eight people or more names fewer than two of them")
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
    for r in _jsonl(DB / "place.jsonl"):
        if r.get("id") == pid:
            return r
    return {}


def check_place(pid: str) -> list[str]:
    rec = place_row(pid.split("@")[0])
    size = size_of(rec.get("place_kind_id"))
    src = SOURCES / f"{pid}.json"
    people = json.loads(src.read_text())["people"] if src.exists() else []
    names = [p.get("name") for p in people if p.get("name")]
    relations = [(p["id"], r["kind"], r["to"]) for p in people for r in p.get("relations", [])]
    gives = {g["give_kind_id"] for g in _jsonl(DB / "place_give.jsonl") if g.get("place_id") == pid}
    faults = []
    bible = PLACES / pid / "bible.md"
    if not bible.exists():
        faults.append(f"bible: {bible.relative_to(ROOT)} is missing")
    else:
        faults += check_bible(bible.read_text(), size, names, place_notes(pid))
    faults += check_services(size, len(people), gives)
    faults += check_ties(size, len(people), relations)
    return faults


SKYRIM_KIN_RANKS = {"Lover", "Ally"}
JOB_TO_SERVICE = {"InnkeeperFaction": "inn", "MerchantFaction": "general trader", "BlacksmithFaction": "smith",
                  "ApothecaryFaction": "apothecary", "PriestFaction": "temple or Hist blessing",
                  "TrainerFaction": "trainer"}


def skyrim_faults(doc: dict) -> dict[str, list[str]]:
    """The same floors run over Skyrim's own cities and towns (the calibration): name -> faults."""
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


def main(argv: list[str]) -> int:
    if argv[:1] == ["--skyrim"]:
        bad = {k: v for k, v in skyrim_faults(json.loads(SKYRIM.read_text())).items() if v}
        for k, v in bad.items():
            print(f"{k}: " + "; ".join(v))
        print(f"skyrim: {len(bad)} settlements fail the floors")
        return 1 if bad else 0
    ids = sorted(p.name for p in PLACES.iterdir() if (p / "people.jsonl").exists() and "@" not in p.name
                 and (SOURCES / f"{p.name}.json").exists()) if argv[:1] == ["--all"] else argv
    if not ids:
        print(__doc__)
        return 2
    rc = 0
    for pid in ids:
        faults = check_place(pid)
        print(f"{pid}: " + ("ok" if not faults else f"{len(faults)} faults"))
        for f in faults:
            print(f"  {f}")
        rc |= bool(faults)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
