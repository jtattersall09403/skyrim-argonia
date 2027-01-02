"""What every dungeon of ours already does, so that the next one is unlike them all from its first idea.

    python3 tools/newworld/dungeon_cards.py read PLACE     everything a designer of PLACE reads before having an idea: each thing already used, by kind of thing
    python3 tools/newworld/dungeon_cards.py start PLACE KIND  a blank card, written as soon as the idea is settled, so that a designer working at the same time sees it
    python3 tools/newworld/dungeon_cards.py check [PLACE]  each card is whole, and says how it differs from the dungeons nearest to it; exits 1 if not

A card is newworld/sources/dungeons/<place id>.json, one for each dungeon, and the fields are FIELDS below. The designer owns their dungeon's card and changes it in the
same commit as the design. `rooms` and `puzzles` are how many it has, and `size` says why if that's outside the guide's table for its band (section 1, "How long"). `page` names the files of its page, as
tools/newworld/design_pages/dungeon_pages.py says. How a card is used is in docs/design/dungeon-design.md, section 13, and when its state changes in section 15."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "design_pages"))
import dungeon_pages  # noqa: E402 - by its own folder: this tool runs on a plain python3

ROOT = Path(__file__).resolve().parents[2]
CARDS = ROOT / "newworld/sources/dungeons"
PLACES = ROOT / "newworld/story/data/db/place.jsonl"
GUIDE = ROOT / "docs/design/dungeon-design.md"
HUNT = ROOT / "newworld/proposals/issue-166/hunt.json"
KINDS = ["plain", "small puzzle", "Dark Souls", "major", "stealth"]
STATES = ["being designed", "designed", "reviewed", "built"]                       # reviewed: it has passed every review (the guide, section 15), so its page opens from the Atlas
NEAREST = 3                                                                      # how many of the nearest dungeons a card has to tell itself apart from
WORDS = 45                                                                       # one thing said once: a longer entry is a second telling of the design

# field: (the heading it's read under, whether it's a list, what it says)
FIELDS = {
    "friend": ("What you'd tell a friend", False, "the one thing that somebody says about it afterwards"),
    "does": ("What the player mostly does", False, "the thing they do from room to room"),
    "idea": ("The main idea, and what it's worked with", False, "the rule or the mechanic that the whole place rests on"),
    "tricks": ("Puzzles and tricks, with the answer to each", True, "every puzzle, every room's trick and every clever way through, with its answer"),
    "traps": ("Traps, and what gives each away", True, "each kind of trap once"),
    "ambushes": ("Ambushes, and where they come from", True, "who, from where, and when"),
    "enemies": ("Enemies, and what each is there for", True, "each kind once, with the job it does in its room"),
    "boss": ("Bosses and minibosses", True, "who it is, how the fight starts, what the room does in it and how you win"),
    "found": ("The found item or the power", False, "what the player gets here and uses here, or none"),
    "people": ("Who can be talked to, and what they want", True, "where you find them and what becomes of them"),
    "story": ("What happened here, and how you find out", False, "the secret of the place and the way the player learns it"),
    "opens": ("How it opens", False, "what you see and what happens first"),
    "turn": ("What changes part of the way through", False, "or none"),
    "best": ("The best moment", False, "where it is and what happens"),
    "ends": ("How it ends, and the way out", False, "the last thing you do, then how you get out"),
    "prize": ("The prize", False, "the main one"),
    "shape": ("The shape of it", False, "how the spaces sit together"),
    "light": ("The light and the colour", False, "what lights it"),
    "sound": ("The sound", False, "what you hear, and where it stops"),
    "moves": ("What moves", True, "water, lifts, doors, beasts as big as a room"),
}


def places():
    return {d["id"]: d for d in map(json.loads, PLACES.read_text().splitlines())}


def cards(folder=None):
    return {p.stem: json.loads(p.read_text()) for p in sorted((folder or CARDS).glob("*.json"))}


def sizes():
    """The guide's own table of sizes: {band: {"short": (least, most) rooms, "long": ..., "major": ..., "puzzles": ...}}, with None where a band has no short ones."""
    span = lambda cell, what: next(((int(a), int(b)) for a, b in re.findall(r"(\d+) to (\d+) " + what, cell)), None)
    rows = [[c.strip() for c in line.strip("| ").split(" | ")] for line in GUIDE.read_text().splitlines() if re.match(r"\| \*\*\w+ \(D\d\)\*\* \|", line)]
    return {re.search(r"D\d", row[0])[0]: {"short": span(row[3], "rooms"), "long": span(row[4], "rooms"), "major": span(row[5], "rooms"), "puzzles": span(row[5], "puzzles")} for row in rows}


def misfit(c, band):
    """What's the wrong size for a dungeon of this kind in this band, by the guide's table."""
    if band not in (table := sizes()):
        return []
    t, out = table[band], []
    small = c["kind"] == "small puzzle"
    want = [("rooms", [(7, 11)] if small else [t["major"]] if c["kind"] == "major" else [x for x in (t["short"], t["long"]) if x])]
    if small or c["kind"] == "major":
        want.append(("puzzles", [(6, 8)] if small else [t["puzzles"]]))
    for what, spans in want:
        n = c.get(what)
        if not isinstance(n, int):
            out.append(f"{what} isn't given, so its size can't be checked")
        elif not any(a <= n <= b for a, b in spans):
            out.append(f"{n} {what}, and the guide has {' or '.join(f'{a} to {b}' for a, b in spans)} for a {c['kind']} dungeon in {band}")
    return out


def near(place, all_cards, where, kind=None):
    """The other dungeons, the likeliest to be confused with this one first: the same kind, then the same region, then the nearest on the ground."""
    me = where[place]
    kind = kind or all_cards.get(place, {}).get("kind")

    def far(other):
        o = where[other]
        return ((float(o["world_x"]) - float(me["world_x"])) ** 2 + (float(o["world_y"]) - float(me["world_y"])) ** 2) ** .5
    return sorted((c for c in all_cards if c != place), key=lambda c: (-(all_cards[c]["kind"] == kind) - (where[c]["region_id"] == me["region_id"]), far(c)))


def faults(place, all_cards, where):
    c, out = all_cards[place], []
    if place not in where:
        return [f"{place}: no place has this id"]
    if c.get("kind") not in KINDS:
        out.append(f"{place}: kind is one of {', '.join(KINDS)}")
    if c.get("state") not in STATES:
        out.append(f"{place}: state is one of {', '.join(STATES)}")
    for k in c:
        if k not in FIELDS and k not in ("kind", "state", "length", "rooms", "puzzles", "size", "design", "page", "differs"):
            out.append(f"{place}: {k} isn't a field")
    if c.get("state") == "being designed":
        need = ["friend", "does", "idea"]                                         # all that's known on the first day
    else:
        need = list(FIELDS) + ["length", "design"]
        if c.get("kind") in KINDS and not c.get("size"):
            out += [f"{place}: {x}. Change it, or say why in `size`" for x in misfit(c, where[place]["danger_band_id"])]
    for k in need:
        if not c.get(k):
            out.append(f"{place}: {k} is empty" + (f" ({FIELDS[k][2]})" if k in FIELDS else ""))
    for k, (_, many, _) in FIELDS.items():
        v = c.get(k)
        if v and isinstance(v, list) != many:
            out.append(f"{place}: {k} is {'a list' if many else 'one line'}")
            continue
        for line in (v or []) if many else [v] if v else []:
            if len(line.split()) > WORDS:
                out.append(f"{place}: {k} has {len(line.split())} words in one entry, and {WORDS} is the most: {line[:60]}")
    if c.get("design") and not (ROOT / c["design"]).exists():
        out.append(f"{place}: no design at {c['design']}")
    out += dungeon_pages.faults(place, c)
    for other in near(place, all_cards, where)[:NEAREST]:
        if not (c.get("differs") or {}).get(other) and not (all_cards[other].get("differs") or {}).get(place):
            out.append(f"{place}: differs doesn't say how it's unlike {where[other]['name']} ({other}), one of the {NEAREST} nearest to it")
    return out


def read(place, all_cards, where, kind=None):
    """Everything used so far, one kind of thing at a time, so that a likeness is seen wherever in a dungeon it sits."""
    others, name = near(place, all_cards, where, kind), lambda c: where[c]["name"]
    out = [f"# What's already been done: read this before you have an idea for {where[place]['name']}", "",
           f"{len(others)} dungeons, those of the same kind or region and the nearest first. None of what follows is free to use again as it stands.", "",
           "| Dungeon | Kind | Band | Region | Length | State | Its design |", "|---|---|---|---|---|---|---|"]
    for c in others:
        d, p = all_cards[c], where[c]
        out.append(f"| {name(c)} (`{c}`) | {d['kind']} | {p['danger_band_id']} | {p['region_id']} | {d.get('length') or 'not settled'} | {d['state']} | {d.get('design') or 'none yet'} |")
    for k, (head, many, _) in FIELDS.items():
        rows = [f"- **{name(c)}:** {line}" for c in others for line in ((all_cards[c].get(k) or []) if many else [all_cards[c][k]] if all_cards[c].get(k) else [])]
        if rows:
            out += ["", f"## {head}", "", *rows]
    if HUNT.exists():
        rows = [f"- **{q['place']}:** {n}. {t}" for q in json.loads(HUNT.read_text())["quests"] if place not in q["places"] and not set(q["places"]) & set(all_cards) for n, t in q.get("puzzles", [])]
        if rows:
            out += ["", "## Ideas put forward for the main quest's dungeons", "", "None of these is designed yet and some may go. Leave them alone unless you've asked the lead.", "", *rows]
    return "\n".join(out) + "\n"


def main(args):
    where, all_cards = places(), cards()
    what, place = (args + [None, None])[:2]
    if place and place not in where:
        hits = [i for i, d in where.items() if re.sub(r"\W", "", d["name"].lower()) == re.sub(r"\W", "", place.lower())]
        if len(hits) != 1:
            sys.exit(f"no place has the id or the name {place}")
        place = hits[0]
    if what == "read" and place:
        print(read(place, all_cards, where, args[2] if len(args) > 2 else None), end="")
    elif what == "start" and place and len(args) > 2 and args[2] in KINDS:
        f = CARDS / f"{place}.json"
        if f.exists():
            sys.exit(f"{f.relative_to(ROOT)} is there already")
        f.write_text(json.dumps({"kind": args[2], "state": "being designed", "length": "", "rooms": 0, "puzzles": 0, "size": "", "design": "", **{k: [] if v[1] else "" for k, v in FIELDS.items()}, "differs": {}}, indent=1, ensure_ascii=False) + "\n")
        print(f.relative_to(ROOT))
    elif what == "check":
        bad = [x for c in ([place] if place else all_cards) for x in (faults(c, all_cards, where) if c in all_cards else [f"{c}: no card"])]
        print("\n".join(bad) or f"{1 if place else len(all_cards)} cards, no fault")
        sys.exit(bool(bad))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
