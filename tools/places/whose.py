"""Whose room it is: a room looks as if the people or faction it belongs to furnished it.

One source, `newworld/sources/art/whose-rooms.json`: a look for each faction and people that owns rooms, with its
signature things as held pieces. `docs/design/whose-room-it-is.md` is written from it. A room's row in its place's
programme says whose it is:

    "whose": "<owner id>", "side": "front" | "inner" (only for an owner with something to hide),
    "whose_owed": "<what is still to come, for a room furnished before its owner was read>"

    python -m tools.places.whose --write          write the looks into the design doc
    python -m tools.places.whose <place>          each owned room of a place, its owner and the things that show it
    python -m tools.places.whose --look <owner>   one owner's look

`tools/places/serves.py` runs `faults` with a place's other room rows, in the draft check and the lane check.
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "newworld/sources/art/whose-rooms.json"
DOC = ROOT / "docs/design/whose-room-it-is.md"
MARK = "<!-- written by `python -m tools.places.whose --write` from newworld/sources/art/whose-rooms.json: below here is never edited by hand -->"
SIDES = ("front", "inner")
FURNISHED = 10      # a room with this many things of a furnishing run in it is furnished and can be judged


@lru_cache
def owners() -> dict[str, dict]:
    return {o["id"]: o for o in json.loads(SOURCE.read_text())["owners"]}


def _plain(name: str) -> str:
    return name.removeprefix("The ").removeprefix("the ").strip().lower()


def by_name(name: str) -> str | None:
    """The owner a record's faction name stands for."""
    return next((o["id"] for o in owners().values() if _plain(name) in map(_plain, [o["name"], *o["names"]])), None)


def signature(owner: str, side: str | None = None) -> list[dict]:
    """The things that show the owner in a room of that side; all of them where the room has no side."""
    return [t for t in owners()[owner]["signature"] if side is None or t.get("side") in (None, side)]


def shown(refs: list[dict], owner: str, side: str | None = None) -> list[str]:
    """Which signature things stand in the room."""
    here = {r.get("base") for r in refs if not r.get("removed")}
    return [t["what"] for t in signature(owner, side) if here & set(t["pieces"].values())]


def faults(rows: list[dict], refs: dict[str, list[dict]], runner: dict) -> list[str]:
    """A hall of a faction whose row does not say so, an owner with no look, a furnished room that shows nothing of its
    owner, and a front that shows what the owner hides. A room not furnished yet is no fault."""
    out, by_room = [], {r["room"]: r for r in rows}
    for show in runner.get("shows") or []:
        want = by_name(show.get("faction") or "")
        for s in show.get("spaces") or [] if show.get("way") == "hall" else []:
            if s in by_room and not want:
                out.append(f"serves: {s}: {show['faction']} has a hall here and no look: write it in whose-rooms.json")
            elif s in by_room and by_room[s].get("whose") != want:
                out.append(f"serves: {s} is a hall of {show['faction']}: its row needs \"whose\": \"{want}\"")
    for r in rows:
        s, owner, side = r["room"], r.get("whose"), r.get("side")
        if not owner:
            continue
        if owner not in owners():
            out.append(f"serves: {s}: {owner!r} is no owner of whose-rooms.json")
            continue
        if side not in (None, *SIDES):
            out.append(f"serves: {s}: side {side!r} is neither front nor inner")
            continue
        here = refs.get(s) or []
        if side == "front":
            keys = {r2.get("base") for r2 in here if not r2.get("removed")}
            out += [f"serves: {s} is a front of {owners()[owner]['name']} and shows what it hides: {t['what']}"
                    for t in owners()[owner]["signature"] if t.get("side") == "inner" and keys & set(t["pieces"].values())]
        if sum(bool(x.get("layout")) for x in here) < FURNISHED:
            continue
        found = shown(here, owner, side)
        if not found and not r.get("whose_owed"):
            out.append(f"serves: {s} belongs to {owners()[owner]['name']} and nothing in it shows it: place one of "
                       + "; ".join(t["what"] for t in signature(owner, side)))
        if found and r.get("whose_owed"):
            out.append(f"serves: {s} shows its owner now ({found[0]}): take whose_owed out of its row")
    return out


def look(o: dict) -> str:
    """One owner's look, as a page section."""
    said = [f"### {o['name']}", "", f"`{o['id']}`", "", f"**Shows.** {o['shows']}", "", f"**Hides.** {o['hides']}", "",
            f"**Colours and materials.** {o['colours']}", "", f"**Light.** {o['light']} **Sound.** {o['sound']}", "",
            f"**Mark.** {o['mark']}", "", f"**The private or secret room.** {o['secret']}", "", f"**For the player.** {o['player']}", "",
            "| Signature thing | Where it is seen | Held pieces |", "|---|---|---|"]
    where = {None: "front and inner", "front": "front", "inner": "inner rooms only"}
    two = any(t.get("side") for t in o["signature"])
    said += [f"| {t['what']} | {where[t.get('side')] if two else 'any room'} | {', '.join(f'`{e}`' for e in t['pieces'])} |"
             for t in o["signature"]]
    return "\n".join([*said, "", "Sources: " + "; ".join(o["sources"]) + ".", ""])


def document(old: str) -> str:
    head = old.split(MARK)[0].rstrip()
    parts = [head, "", MARK, ""]
    for kind, title in (("faction", "## Factions, houses, orders and faiths"), ("people", "## Peoples, and the dead makers")):
        parts += [title, "", *[look(o) for o in owners().values() if o["kind"] == kind]]
    return "\n".join(parts).rstrip() + "\n"


def main(argv: list[str]) -> int:
    if "--write" in argv:
        DOC.write_text(document(DOC.read_text()))
        return 0
    if "--look" in argv:
        print(look(owners()[argv[argv.index("--look") + 1]]))
        return 0
    from tools.places import serves
    for place in argv:
        P = serves.load(place)
        for r in P["rows"] or []:
            if r.get("whose"):
                seen = shown(P["refs"].get(r["room"]) or [], r["whose"], r.get("side"))
                print(f"{r['room']}: {r['whose']}{' ' + r['side'] if r.get('side') else ''}: {'; '.join(seen) or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
