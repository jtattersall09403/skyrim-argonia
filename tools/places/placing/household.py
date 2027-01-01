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
import re
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
BED = ("mat", "bed", "beds", "berth", "cot", "bedroll", "bunk", "bunks")


def is_bed(role: str) -> bool:
    """Whether a kit's reserve is where someone sleeps: firstMat, berth; never the ground beside it."""
    r = role.lower().rstrip("-0123456789 ")
    return any(r.endswith(b) or r.startswith(b + " ") for b in BED)


def said_of(place: str, room: str) -> dict:
    """What the place's records say of the room (tools/places/programme.py): who lives, works and calls there."""
    from tools.places import programme
    try:
        return programme.room(place, room)
    except (SystemExit, OSError, KeyError):       # a place whose records are not written yet: its shell says it all
        return {}


def facts(place: str, room: str, programme: dict, people: dict | None = None) -> dict:
    """What is known of who lives and works there and of the room, in plain words: every word has its record."""
    f = ROOT / "newworld/sources/people" / f"{place}.json"
    rec = people or (json.loads(f.read_text()) if f.exists() else {"people": []})
    known = said_of(place, room) if people is None else {}
    ours = {h["id"] for h in rec.get("households") or [] if h.get("home_space") == room}
    lives = [p for p in rec["people"] if (p.get("household") or {}).get("id") in ours]
    lives.sort(key=lambda p: (p["household"].get("role") != "head", p["name"]))
    here = {p["id"]: p for p in known.get("people") or [] if p.get("works_here")}
    works = [p for p in rec["people"] if p.get("id") in here]
    built = programme.get("built") or {}
    beds = [q["role"] for q in programme.get("reserves") or [] if is_bed(q["role"])]
    # a hall, a shop, a kitchen nobody lives in is known by who works there, else by what it was built for
    who = lives or works or [_from_room(room, programme)]
    head = who[0]
    if not lives and built.get("wealth"):
        head = dict(head, wealth=built["wealth"])
    said = " ".join(f"{p.get('trade') or ''} " + " ".join(n["text"] for n in p.get("notes") or []) for p in who).lower()
    services = " ".join(s["kind"] for p in here.values() for s in p.get("services") or [])
    builder = str(built.get("by") or programme.get("exterior") or "")
    # the room's own use: who only sleeps there brings his trade home with him, who works there has it there
    what = " ".join([known.get("name") or "", builder, str(built.get("for") or ""), *(str(p.get("trade") or "") for p in who), services]).lower() + " "
    home = bool(lives) or bool(built.get("sleeps")) or (bool(beds) and not works)
    out = dict(place=place, fire="built" if any(q.get("kind") == "fire" for q in programme.get("lights") or []) else "none",
               seed=head["name"] if lives else f"{room} {head['name']}", people=len(lives), children=sum(p["household"].get("role") == "child" for p in lives),
               home="yes" if home else "no", beds=len(beds),
               sleepers=int(built["sleeps"]) if built.get("sleeps") is not None else max(len(lives), int(home)),
               race=str(head.get("race") or "").replace("Race", ""), culture=head.get("culture_id") or "",
               trade=head.get("trade") or "", does=said, what=what, wealth=int(str(head.get("wealth") or "W2")[1:]), builder=builder,
               uses=" ".join(u["use"] for u in programme.get("uses") or []),
               stations=" ".join(q["role"] for q in programme.get("reserves") or []))
    return out


def cast(f: dict, table: dict | None = None) -> dict:
    """The pieces this trade, this kind of room and this people bring (trades.json), laid over the palette's."""
    table = table or json.loads((HERE / "trades.json").read_text())
    out: dict = {}
    for r in table["rows"]:
        if holds(r["when"], f):
            out.update(r["cast"])
    return out


def _from_room(room: str, programme: dict) -> dict:
    """Who a room is for, where no household of the people record lives in it: from what the kit's room says it was
    built for ("The Sap-Seller: Apothecary, home and alchemy lab"), who holds it and what is done where."""
    built = programme.get("built") or {}
    trade = str(built.get("for") or "").split(":", 1)[-1].strip()
    said = " ".join([str(programme.get("about") or ""), *(q if isinstance(q, str) else f"{q.get('who')} {q.get('use')}" for q in programme.get("lives") or [])])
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


FLAME = re.compile(r"\bthe kit's\b.*\bfire\b", re.S)       # what a hand of ours lit in the kit's own hearth or basket


def by_hand(rid: str) -> bool:
    """An id in the form of a run's that no run could have made (a run's is a hash: `layout.ref_id`): someone set the thing by hand, a shrine's altar, a promised chest."""
    i = rid.split(".")[-1]
    return i.startswith("LAY") and not re.fullmatch(r"LAY[0-9A-F]{10}PLACEL?", i)


def stand_ins(place: str, room: str, rows=None, law=None) -> list:
    """What stands in the room for want of a furnisher: a bedroll put at a kit's spot when the place was taken in, and
    what a hand of ours laid (LAY) or stood there in the look (LOOK) before the room was furnished. The kit's own pieces, the flames lit in them, what a promise
    of the place points at and anything of the owner's are never among them,
    nor the cell's bed the place's jail names (place.json `draft.jail`): a prisoner is put to bed in that very row."""
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    rows = rows if rows is not None else [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
    if law is None:
        p = ROOT / "newworld/places" / place / "place.json"
        law = (json.loads(p.read_text()).get("draft") or {}).get("jail") or {} if p.exists() else {}
    from .open_air import promised
    said = {i.split(".")[-1] for i in promised(place)} | {r["id"].split(".")[-1] for r in rows if FLAME.search(r.get("why") or "")}
    said |= {i + "L" for i in said}        # and the light it carries
    return [r["id"] for r in rows if not r.get("kit") and r.get("layout") != room and r["id"] != law.get("bed") and r["id"].split(".")[-1] not in said
            and ("(kit_intake spots)" in (r.get("why") or "") or r["id"].split(".")[-1].startswith(("LAY", "LOOK")))]


def describe(place: str, room: str, programme: dict, people: dict | None = None, table: dict | None = None) -> dict:
    f = facts(place, room, programme, people)
    own = cast(f)
    f["has"] = " ".join(["bench" if "trade goods" in own else "", *(k.removeprefix("trade ") for k in own)])
    if "trade shelf goods" not in own:
        f["has"] = f["has"].replace("shelf", "")
    roles = [q["role"].lower() for q in programme.get("reserves") or []]
    table = table or json.loads((HERE / "homes.json").read_text())
    pal = next((p["palette"] for p in table["palettes"] if holds(p.get("when"), f)), None)
    if pal is None:
        raise SystemExit(f"layout: {place} {room}: no palette for a {f['race']} household in a {f['builder']} house")
    things, why = [], {}
    for r in table["sets"]:
        if not holds(r.get("when"), f):
            continue
        n = int(r.get("n", 1))
        if r.get("each") == "sleeper":
            n = f["sleepers"]
        elif r.get("each"):         # one for each of the room's own spots of that word
            n = sum(any(w in q for w in r["each"][1:].split("|")) and "access" not in q and not is_bed(q) for q in roles)
        for _ in range(n):
            row = {"set": r["set"]}
            if r.get("in"):
                row["stands"] = {"floor": r["in"]}
            if r.get("fill"):
                row["stands"] = {**row.get("stands", {}), "fill": True}
            if not r.get("must"):       # what the household can do without gives way where the room has no place for it
                row["optional"] = True
            things.append(row if len(row) > 1 else r["set"])
        why[r["set"]] = r.get("why", "")
    return dict(palette=pal, cast=own, household=f, things=things, why=why, replaces=stand_ins(place, room))
