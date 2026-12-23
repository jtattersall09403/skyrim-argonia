"""A room's description written from the records: who lives there, of what people, at what trade and how poor, in a
house built by whom. No distance and no place is in it: it says which palette and which sets, and the solver finds
where they stand (stands.py).

    describe(place, room) -> {"palette": ..., "household": {...}, "things": [set, ...], "why": {set: reason}}

The household's facts are read from the place's people record (newworld/sources/people/<place>.json) and from what the
kit's room says of itself (its `built` words, its builder, its reserves). homes.json turns facts into sets: each row a
set and what must be true for it, in the order things are given their places.

    {"set": "fishing gear", "when": {"trade": "~fish"}, "each": "sleeper", "in": "sleeping", "why": "..."}

`when`: {fact: value or [values]}; "~word" is found anywhere in the fact's words; ">2" and "<2" compare numbers;
"!x" is not x. `each: sleeper` gives one for each person who sleeps there; `n` gives so many.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
BED = ("mat", "bed", "berth", "cot")


def is_bed(role: str) -> bool:
    """Whether a kit's reserve is where someone sleeps: firstMat, berth; never the ground beside it."""
    r = role.lower()
    return any(r.endswith(b) or r.startswith(b + " ") for b in BED)


def facts(place: str, room: str, programme: dict, people: dict | None = None) -> dict:
    """What is known of who lives there and of the house, in plain words: every word has its record."""
    f = ROOT / "newworld/sources/people" / f"{place}.json"
    rec = people or (json.loads(f.read_text()) if f.exists() else {"people": []})
    ours = {h["id"] for h in rec.get("households") or [] if h.get("home_space") == room}
    who = [p for p in rec["people"] if (p.get("household") or {}).get("id") in ours]
    who.sort(key=lambda p: (p["household"].get("role") != "head", p["name"]))
    built = programme.get("built") or {}
    if not who:         # a hall, a shop, a kitchen nobody lives in, or a place whose people are not written yet
        who = [_from_room(room, programme)]
    head = who[0]
    said = " ".join(f"{p.get('trade') or ''} " + " ".join(n["text"] for n in p.get("notes") or []) for p in who).lower()
    beds = [q["role"] for q in programme.get("reserves") or [] if is_bed(q["role"])]
    return dict(place=place, fire="built" if any(q.get("kind") == "fire" for q in programme.get("lights") or []) else "none",
                seed=head["name"], people=len(who), children=sum(p["household"].get("role") == "child" for p in who),
                sleepers=int(built["sleeps"]) if built.get("sleeps") is not None else len(who), beds=len(beds),
                race=str(head.get("race") or "").replace("Race", ""), culture=head.get("culture_id") or "",
                trade=head.get("trade") or "", does=said, wealth=int(str(head.get("wealth") or "W2")[1:]),
                builder=str(built.get("by") or programme.get("exterior") or ""),
                uses=" ".join(u["use"] for u in programme.get("uses") or []),
                stations=" ".join(q["role"] for q in programme.get("reserves") or []))


def _from_room(room: str, programme: dict) -> dict:
    """Who a room is for, where no household of the people record lives in it: from what the kit's room says it was
    built for ("The Sap-Seller: Apothecary, home and alchemy lab"), who holds it and what is done where."""
    built = programme.get("built") or {}
    trade = str(built.get("for") or "").split(":", 1)[-1].strip()
    said = " ".join([str(programme.get("about") or ""), *(f"{q.get('who')} {q.get('use')}" for q in programme.get("lives") or [])])
    race = {"saxhleel": "Argonian", "dunmer": "DarkElf", "khajiit": "Khajiit"}.get(str(built.get("by") or "").lower(), "")
    return dict(name=str(built.get("holder") or room), race=race, trade=trade, wealth=built.get("wealth") or "W2",
                household={"role": "head"}, notes=[{"text": said}])


def holds(when: dict, f: dict) -> bool:
    for k, want in (when or {}).items():
        got = f.get(k)
        ok = False
        for w in want if isinstance(want, list) else [want]:
            if isinstance(w, str) and w[:1] == "~":
                ok |= w[1:].lower() in str(got).lower()
            elif isinstance(w, str) and w[:1] == "!":
                ok |= w[1:].lower() not in str(got).lower()
            elif isinstance(w, str) and w[:1] in "<>" and w[1:].isdigit():
                ok |= float(got) < float(w[1:]) if w[0] == "<" else float(got) > float(w[1:])
            else:
                ok |= got == w
        if not ok:
            return False
    return True


def stand_ins(place: str, room: str, rows=None) -> list:
    """What stands in the room for want of a furnisher: a bedroll put at a kit's spot when the place was taken in, and
    an earlier layout by hand. The kit's own pieces, the fire and anything of the owner's are never among them."""
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    rows = rows if rows is not None else [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
    return [r["id"] for r in rows if not r.get("kit") and r.get("layout") != room
            and ("(kit_intake spots)" in (r.get("why") or "") or r["id"].startswith("LAY"))]


def describe(place: str, room: str, programme: dict, people: dict | None = None, table: dict | None = None) -> dict:
    f = facts(place, room, programme, people)
    table = table or json.loads((HERE / "homes.json").read_text())
    pal = next((p["palette"] for p in table["palettes"] if holds(p.get("when"), f)), None)
    if pal is None:
        raise SystemExit(f"layout: {place} {room}: no palette for a {f['race']} household in a {f['builder']} house")
    things, why = [], {}
    for r in table["sets"]:
        if not holds(r.get("when"), f):
            continue
        for _ in range(f["sleepers"] if r.get("each") == "sleeper" else int(r.get("n", 1))):
            row = {"set": r["set"]}
            if r.get("in"):
                row["stands"] = {"floor": r["in"]}
            if not r.get("must"):       # what the household can do without gives way where the room has no place for it
                row["optional"] = True
            things.append(row if len(row) > 1 else r["set"])
        why[r["set"]] = r.get("why", "")
    return dict(palette=pal, household=f, things=things, why=why, replaces=stand_ins(place, room))
