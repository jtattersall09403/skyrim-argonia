"""A place's programme: what its people, story, services and law need of its buildings, rooms and streets.

One source a place, `newworld/sources/programmes/<place>.json`. The kit's builders read it as two files on their
repo's main (`export`), and a room's or an outdoor space's data says which need it serves by the need's id
(`serves`). The shape and who writes it: docs/design/place-programme.md.

    python -m tools.places programme show <place>               the page, as the builders read it
    python -m tools.places programme export <place> --to DIR    PROGRAMME.md and programme.json into DIR
    python -m tools.places programme room <place> <space>       everything the records say of one room, or of outdoors
    python -m tools.places programme check <place> [--kit DIR]  every give, story need, quest spot, person and promise
                                                                has its space; --kit reads a city not yet taken in
                                                                from the kit's own folder (cities/<city>), more than
                                                                one where its outside and its rooms are on two branches
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tools.places import whose

ROOT = Path(__file__).resolve().parents[2]
PROGRAMMES = ROOT / "newworld/sources/programmes"
DB = ROOT / "newworld/story/data/db"
STATES = {"met": "met by what you have built", "part": "partly met", "missing": "missing", "wrong": "wrong as it is"}
BY = {"exterior": "the exterior session", "interior": "the interior session", "both": "both sessions",
      "records": "our records", "": ""}
KINDS = [("rule", "Who rules"), ("law", "The law"), ("quest", "What the story needs"),
         ("service", "Services a visitor uses"), ("travel", "Ways in, out and through"), ("trade", "Trade and work"),
         ("faith", "Faith"), ("people", "Homes and beds"), ("routine", "The day"), ("colour", "Character")]


def load(place: str, folder: Path = PROGRAMMES) -> dict:
    return json.loads((folder / f"{place}.json").read_text())


def public(doc: dict) -> dict:
    """The programme without its references into this repo, which its readers cannot open."""
    drop = lambda rows: [{k: v for k, v in r.items() if k not in ("source", "gives", "story")} for r in rows]
    return {**doc, "needs": drop(doc["needs"]), "people": drop(doc["people"])}


def page(doc: dict) -> str:
    """The programme as a page a builder reads."""
    out = [f"# {doc['title']}: what its buildings, rooms and streets are for", "",
           "This page says who lives here, how the place is run and what its people and stories need of its buildings, "
           "rooms and streets. `programme.json` beside it holds the same facts for tools. Put the need's id in the "
           "`serves` list of each building, room and outdoor space that meets it.", "",
           "**Firm** means a story, a service, the law or the lore depends on it. **Soft** means an estimate: what you "
           "build decides it and our papers follow. Where a size is given it is a guide, and room for the use is what "
           "matters. The approved pictures and plan stay in charge of how everything looks.", "",
           "The state of each need was read from your branches at "
           + ", ".join(f"{k} `{v}`" for k, v in doc["read_at"].items()) + ".", "", "## Do these first", ""]
    gaps = [n for n in doc["needs"] if n["state"] in ("missing", "wrong")]
    out += [f"- **{n['what']}** (`{n['id']}`, {BY[n['by']]}). {n['todo']}" for n in gaps]
    bare = [p for p in doc["people"] if p["state"] == "missing"]
    out += ["- **Beds for the people below who have none set aside**: "
            + ", ".join(f"`{p['id']}`" for p in bare) + ". The table of people says where each could sleep."] if bare else []
    for head, key in (("Who lives here", "who"), ("Who rules, and the law", "rule")):
        out += ["", f"## {head}", ""] + [f"- {t}" for t in doc[key]]
    out += ["", "## What each part of the place must have", ""]
    for kind, head in KINDS:
        rows = [n for n in doc["needs"] if n["kind"] == kind]
        if not rows:
            continue
        out += [f"### {head}", ""]
        for n in rows:
            out += [f"**{n['what']}** · `{n['id']}` · {n['firm']} · {STATES[n['state']]}", "",
                    "Where: " + ", ".join(n["where"]) + ".", ""]
            out += [f"- {m}" for m in n["must"]]
            if n["todo"]:
                out += ["", f"To do{', ' + BY[n['by']] if n['by'] else ''}: {n['todo']}"]
            out += [""]
    if doc.get("rooms"):
        out += ["## What each room gives the player", "",
                "Every door earns its opening. The room is furnished for the use in this table, with the thing it gives in "
                "its place: a shop's counter and goods, a locked chest, the book on its shelf, the spare bed. A room with an "
                "owner is furnished to look as if that owner furnished it, by the looks below the table.", "",
                "| Room | What it is | Whose | What it gives the player |", "|---|---|---|---|"]
        out += [f"| `{r['room']}` | {r['use']} | {_whose(r)} | {'; '.join(g['what'] for g in r['gives']) or 'nothing'} |"
                for r in doc["rooms"]]
        out += ["", *[whose.look(whose.owners()[o]) for o in sorted({r["whose"] for r in doc["rooms"] if r.get("whose")})]]
    out += ["## The people who need a bed and a place to work", "",
            "| Who | What they do | People | Sleeps in | Works at | Their day | Firm | State |",
            "|---|---|---|---|---|---|---|---|"]
    out += [f"| {p['name']} (`{p['id']}`) | {p['role']} | {p['race']} | {', '.join(p['sleeps'])} | {', '.join(p['works'])} "
            f"| {p['day']} | {p['firm']} | {STATES[p['state']]}{'. ' + p['todo'] if p['todo'] else ''} |"
            for p in doc["people"]]
    out += ["", "Where two sleeping places are given, choose one and write it in the data. Everyone else who lives here "
            "belongs to an unnamed household. Each bed is one person's.", "", "## A usual day", ""]
    out += [f"- **{a}**: {b}." for a, b in doc["day"]]
    out += ["", "So the place needs, besides beds: somewhere to eat at midday, somewhere to drink at night, somewhere to "
            "pray, somewhere to trade, somewhere to wash and somewhere to sit.", "", "## What must not be here", ""]
    out += [f"- {t}" for t in doc["forbidden"]]
    out += ["", "## Estimates you may overwrite", ""] + [f"- {t}" for t in doc["soft"]]
    return "\n".join(out) + "\n"


def _whose(r: dict) -> str:
    return whose.owners()[r["whose"]]["name"] + (f" ({r['side']})" if r.get("side") else "") if r.get("whose") else ""


def export(place: str, to: Path, folder: Path = PROGRAMMES) -> None:
    doc = load(place, folder)
    to.mkdir(parents=True, exist_ok=True)
    (to / "programme.json").write_text(json.dumps(public(doc), indent=1, ensure_ascii=False) + "\n")
    (to / "PROGRAMME.md").write_text(page(doc))



def _rows(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def _doc(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def _db(table: str, place: str) -> list[dict]:
    return [r for r in _rows(DB / f"{table}.jsonl") if r.get("place_id") == place]


def _at(person: dict, space: str) -> list[dict]:
    """The hours of a person's day spent in a space."""
    return [{"from": s["start"], "to": (s["start"] + s["hours"]) % 24, "does": s["kind"]}
            for s in person.get("routine") or [] if (s.get("at") or {}).get("space") == space]


def room(place: str, space: str) -> dict:
    """Everything the records say of one space of a drafted place: what its description is written from."""
    base, sources = ROOT / "newworld/places" / place, ROOT / "newworld/sources"
    from tools.places import serves
    if not (base / "spaces" / space).is_dir():
        raise SystemExit(f"programme: {place} has no space {space!r}")
    said = {p["id"]: p for p in _doc(sources / "people" / f"{place}.json").get("people", [])}
    stock = _doc(sources / "stock/places" / f"{place}.json")
    gives = {g["seq"]: g for g in _db("place_give", place)}
    people = []
    for p in _rows(base / "people.jsonl"):
        hours, who = _at(p, space), said.get(p["id"], {})
        if not hours and p.get("home") != space and (p.get("work") or {}).get("space") != space:
            continue
        works = (p.get("work") or {}).get("space") == space
        people.append({
            "id": p["id"], "name": p["name"], "lives_here": p.get("home") == space, "works_here": works,
            "household": p.get("household"), "hours": hours,
            **{k: who.get(k) for k in ("race", "sex", "culture_id", "trade", "wealth", "factions")},
            "notes": {n["aspect"]: n["text"] for n in who.get("notes") or []},
            "services": [{**s, "what": gives.get(s["seq"], {}).get("detail")} for s in p.get("services") or []] if works else [],
            "sells": next((t["items"] for t in stock.get("traders") or [] if t["person"] == p["id"]), []) if works else [],
            "owns": next((t["items"] for t in stock.get("possessions") or [] if t["person"] == p["id"]), [])
            if p.get("home") == space else []})
    ids = {p["id"] for p in people} | {p["name"] for p in people}
    refs = {r["id"] for r in _rows(base / "spaces" / space / "refs.jsonl")}
    plan = (_doc(base / "place.json").get("draft") or {})
    programme = load(place) if (PROGRAMMES / f"{place}.json").exists() else {"needs": []}
    row = next((r for r in serves.rows(place) or [] if r["room"] == space), None)
    return {
        "place": place, "space": space, "name": _doc(base / "spaces" / space / "space.json").get("name"),
        "place_wealth": next((w for w in _db("place_wealth", place)), {}).get("why"),
        "law": next((w for w in _db("place_law", place)), {}).get("law_id"),
        "jail": plan.get("jail") if (plan.get("jail") or {}).get("space") == space else None,
        "stolen_goods_chest": plan.get("owing_chest") if (plan.get("owing_chest") or {}).get("space") == space else None,
        "people": people,
        "quest": [{k: q.get(k) for k in ("quest", "ref", "pos", "why")} for q in _rows(base / "quests.jsonl") if q["space"] == space],
        "runner": [s for s in _doc(base / "runner.json").get("shows") or [] if space in (s.get("spaces") or [])],
        "containers": [c for c in stock.get("containers") or [] if c["space"] == space],
        "loose": [c for c in stock.get("loose") or [] if c["space"] == space],
        "promises": [{k: r.get(k) for k in ("id", "what", "verdict", "why")} for r in _rows(base / "promises.jsonl")
                     if r.get("person") in ids or refs & set(r.get("refs") or [])
                     or space in f"{r.get('what')} {r.get('why')}".split()],
        "for_the_player": row, "whose": whose.owners().get((row or {}).get("whose")),
        "needs": [n for n in programme["needs"] if space in n["where"]]}


def _kit(folders: list[Path]) -> tuple[dict, dict]:
    """A kit city's spaces and what each says it serves, and the beds of its buildings."""
    serves, beds = {}, {}
    def add(key, row):
        serves.setdefault(key, set()).update(row.get("serves") or [])
    for f in folders:
        doc = _doc(f / "buildings.json")
        doc = doc if isinstance(doc, list) else doc.get("buildings", doc)
        for b in doc if isinstance(doc, list) else [{"id": k, **v} for k, v in doc.items() if isinstance(v, dict)]:
            add(b.get("id") or b.get("name"), b)
        for b in _doc(f / "draft/spaces.json").get("spaces", []):
            add(b["id"], b)
        for r in sorted([*f.glob("rooms/*.json"), *f.glob("draft/rooms/*/room.json")]):
            doc = _doc(r)
            if "built" not in doc:
                continue
            key = doc.get("building") or (r.parent.name if r.name == "room.json" else r.stem.split(".")[0])
            add(key, doc)
            for part in doc.get("rooms") or []:
                add(key, part)
            beds[key] = beds.get(key, 0) + int(doc["built"].get("sleeps") or 0)
    return serves, beds


def _seated(people: list[dict], beds: dict) -> dict:
    """The people of a programme with no bed left for them: each bed is one person's (augmenting paths)."""
    seats = [(k, i) for k, n in beds.items() for i in range(n)]
    who = [(p["id"], n, set(p["sleeps"])) for p in people for n in range(p.get("count", 1))]
    taken: dict = {}
    def give(i, seen):
        for s in seats:
            if s[0] in who[i][2] and s not in seen:
                seen.add(s)
                if s not in taken or give(taken[s], seen):
                    taken[s] = i
                    return True
        return False
    short: dict = {}
    for i, w in enumerate(who):
        if not give(i, set()):
            short[w[0]] = short.get(w[0], 0) + 1
    return short


def check_programme(doc: dict, kit: list[Path] = ()) -> list[str]:
    """A programme against the record, the stories and, with the kit's folder, against what is built."""
    from tools.places import needs as stories
    out, ids = [], [n["id"] for n in doc["needs"]]
    out += [f"need {i} is written twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    given = {g for n in doc["needs"] for g in n.get("gives") or []}
    # a give a room's own row delivers has its place already (tools/places/serves.py)
    given |= {f"{r.get('site') or doc['place']}/{g['seq']}" for r in doc.get("rooms") or [] for g in r["gives"] if "seq" in g}
    told = {k for n in doc["needs"] for k in n.get("story") or []}
    for site in doc["sites"]:
        have = {f"{site}/{g['seq']}": g for g in _db("place_give", site)}
        out += [f"give {k} ({g['give_kind_id']}) has no need" for k, g in have.items() if k not in given]
        out += [f"give {k} is not in the record" for k in sorted(given) if k.startswith(site + "/") and k not in have]
        rows = {r["key"]: r for r in stories.story_rows(site)}
        out += [f"story row {k} has no need: {r['thing'][:90]}" for k, r in rows.items() if k not in told]
        told -= set(rows)
    out += [f"story row {k} is no longer in a story" for k in sorted(told)]
    if not kit:
        return out
    serves, beds = _kit(list(kit))
    out += [f"{k} serves {i}, which is no need of the programme" for k, v in sorted(serves.items()) for i in sorted(v - set(ids))]
    met = {i for v in serves.values() for i in v}
    out += [f"need {n['id']}: no building, room or space says it serves it" for n in doc["needs"] if n["id"] not in met]
    out += [f"{p}: {n} without a bed" for p, n in _seated(doc["people"], {**beds}).items()]
    return out


def check_place(place: str) -> list[str]:
    """A drafted place: every give, story need, quest spot, person and promise has its room or space."""
    from tools.places import needs as stories
    base = ROOT / "newworld/places" / place
    spaces = {p.name for p in (base / "spaces").iterdir() if p.is_dir()} | {"exterior"}
    people, promises, out = _rows(base / "people.jsonl"), _rows(base / "promises.jsonl"), []
    served = {s["seq"]: (p["name"], (p.get("work") or {}).get("space")) for p in people for s in p.get("services") or []}
    promised = " ".join(json.dumps(r) for r in promises)
    for g in _db("place_give", place):
        if g["seq"] not in served and f"place give {g['seq']}" not in promised and g["give_kind_id"] not in promised:
            out.append(f"give {g['seq']} ({g['give_kind_id']}) has no person and no promise row")
    out += [f"give {q}: {n} works in {s}, which is no space" for q, (n, s) in served.items() if s not in spaces]
    for p in people:
        for what, s in [("home", p.get("home")), *((x["kind"], (x.get("at") or {}).get("space")) for x in p.get("routine") or [])]:
            if s and s not in spaces:
                out.append(f"{p['name']}: {what} in {s}, which is no space")
    out += [f"quest spot {q['id']} in {q['space']}, which is no space" for q in _rows(base / "quests.jsonl") if q["space"] not in spaces]
    out += [f"story row {r['key']} is not judged: {r['thing'][:90]}" for r in stories.open_rows(place)]
    out += [f"promise {r['id']} is open: {r['what'][:90]}" for r in promises if r.get("verdict") == "open"]
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places programme", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=["show", "export", "room", "check"])
    ap.add_argument("place")
    ap.add_argument("space", nargs="?")
    ap.add_argument("--to", type=Path)
    ap.add_argument("--kit", type=Path, action="append", default=[])
    a = ap.parse_args(argv)
    if a.verb == "show":
        sys.stdout.write(page(load(a.place)))
    elif a.verb == "export":
        if not a.to:
            ap.error("export needs --to")
        export(a.place, a.to)
    elif a.verb == "room":
        if not a.space:
            ap.error("room needs a space")
        print(json.dumps(room(a.place, a.space), indent=1, ensure_ascii=False))
    else:
        faults = check_programme(load(a.place), a.kit) if (PROGRAMMES / f"{a.place}.json").exists() else []
        if (ROOT / "newworld/places" / a.place / "people.jsonl").exists():
            faults += check_place(a.place)
        print("\n".join([*faults, f"{a.place}: {len(faults)} without a space or a row"]))
        return 1 if faults else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
