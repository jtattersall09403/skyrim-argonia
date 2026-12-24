"""Whose a stock row's thing is: the one rule of ownership, which the build asks as it makes a place (plan.py) and the
stock rules ask of the source rows (rules.py), so what passes the lane is what the build takes. An owner is a person of the
place, a household of the world's tables, a faction the place's people make (its town, its guard) or a form key.

The world's tables say which household a person is in: a room's people.jsonl may still carry the id of a house of its own
that no table has, and the build refuses it."""
from __future__ import annotations

import json
from pathlib import Path


def find(pid: str, person: str | None, household: str | None, faction: str | None, persons, households, has_faction) -> tuple[str | None, str | None, str | None]:
    """(kind, id, problem): kind "person", "household", "faction" (its name in the place) or "form". `has_faction(name)`:
    whether the place's people make that faction."""
    if person:
        return ("person", person, None) if person in persons else (None, None, f"owner {person} is no person of {pid}")
    if household or (faction and faction in households):
        hid = household or faction
        return ("household", hid, None) if hid in households else (None, None, f"owner household {hid} is no household of {pid}")
    if faction:
        if ":" in faction and not faction.startswith(f"{pid}."):
            return "form", faction, None
        name = faction.split(".", 1)[1] if faction.startswith(f"{pid}.") else faction
        return ("faction", name, None) if has_faction(name) else (None, None, f"owner faction {faction} is not a faction of {pid}'s people")
    return None, None, None


def factions(pid: str, folk) -> set[str]:
    """The factions of its own the people of a place make (people.py): each their ranks say, and a hostile camp's town."""
    got = {f["faction"].split(".", 1)[1] for p in folk for f in p.get("faction_ranks") or [] if f["faction"].startswith(f"{pid}.")}
    got = {n for n in got if n != "crime" and not n.startswith("vendor")}
    return got | ({"town"} if any(p.get("aggression") == "aggressive" or p.get("fights") is False for p in folk) else set())


def housed(folk: list[dict], db: Path) -> list[dict]:
    """The people, each in the household the world's tables have them in; none where the tables have none."""
    f = db / "person.jsonl"
    if not f.exists():
        return folk
    of = {r["id"]: r.get("household_id") for r in map(json.loads, filter(str.strip, f.read_text().splitlines()))}
    return [{**{k: v for k, v in p.items() if k != "household"}, **({"household": {**(p.get("household") or {}), "id": of[p["id"]]}} if of[p["id"]] else {})}
            if p["id"] in of else p for p in folk]
