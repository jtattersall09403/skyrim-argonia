"""Owed across places: what a person's or a group's tie to another place asks of each place when it is drafted.

A tie is one row of `newworld/sources/ties/ties.jsonl` (loaded into place_tie and place_tie_person by
tools/newworld/tiesdb.py), naming both places; the promise list of either place gathers it, so a drafter of either
end meets it. The travel network's routes (travel_route) are ties of their own and are never repeated here.

  python -m tools.places ties <place_id>     the ties touching the place, at either end, with what each end owes
  python -m tools.places ties --sources <tie id>...   each tie with the words of every record it rests on
  python -m tools.places ties --check        the source's faults, and every person of a people source whose words
                                             name another place with no tie for that pair (a tie said at one end
                                             only) and no row of not_ties.jsonl ({person, place, why}) saying why
                                             it is none; fails on either
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TIES = ROOT / "newworld" / "sources" / "ties" / "ties.jsonl"
# a person whose words name another place without a tie to it ("sells to Stormhold buyers" of a market at home)
NOT_TIES = TIES.with_name("not_ties.jsonl")
PEOPLE = ROOT / "newworld" / "sources" / "people"
DB = ROOT / "newworld" / "story" / "data" / "db"
KINDS = ("works", "guards", "trades", "travels", "kin", "sent-from", "owes", "wanted", "carries", "knows", "hook",
         "quest")
NEED = ("id", "who", "home", "other", "kind", "tie", "home_owed", "other_owed", "said")
# a person's words a tie can be in; their `cites` and the place's own are not
PERSON_FIELDS = ("trade", "notes", "personality", "plan")


def jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()] if Path(p).exists() else []


def ties(path: Path | None = None) -> list[dict]:
    return jsonl(path or TIES)


def touching(place_id: str, path: Path | None = None) -> list[dict]:
    return [t for t in ties(path) if place_id in (t.get("home"), t.get("other"))]


def place_names(db: Path = DB) -> dict[str, str]:
    """Every place's name and alias -> its id."""
    out = {r["name"]: r["id"] for r in jsonl(db / "place.jsonl") if r.get("name")}
    out.update({r["alias"]: r["place_id"] for r in jsonl(db / "place_alias.jsonl") if r.get("alias")})
    return out


def _words(p: dict) -> str:
    def strip(x):
        if isinstance(x, dict):
            return {k: strip(v) for k, v in x.items() if k not in ("cites", "to")}
        if isinstance(x, list):
            return [strip(v) for v in x]
        return x
    return json.dumps(strip({k: p.get(k) for k in PERSON_FIELDS}), ensure_ascii=False)


def unrecorded(path: Path | None = None, people: Path = PEOPLE, db: Path = DB, not_ties: Path | None = None,
               only: str | None = None) -> list[str]:
    """A person of a people source (every place's, or `only` one's) whose words name another place, with no tie of that person recording it and no
    row of not_ties saying why there is none."""
    names = place_names(db)
    if not names:
        return []
    pat = re.compile(r"\b(" + "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + r")\b")
    rows = ties(path)
    by_person = {(pid, t["other"]) for t in rows for pid in t.get("people") or []}
    by_person |= {(pid, t["home"]) for t in rows for pid in t.get("people") or []}
    by_person |= {(r.get("person"), r.get("place")) for r in jsonl(not_ties or (Path(path) if path else TIES).with_name(NOT_TIES.name)) if str(r.get("why") or "").strip()}
    out = []
    for f in sorted(people.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        home = doc.get("place_id") if isinstance(doc, dict) else None
        if not home or (only and home != only):
            continue
        for p in doc.get("people") or []:
            for other in sorted({names[m] for m in pat.findall(_words(p))} - {home}):
                if (p["id"], other) not in by_person:
                    out.append(f"unrecorded: {p.get('name')} ({p['id']}) of {home} speaks of {other}: record the tie "
                               f"in newworld/sources/ties/{TIES.name} (both places' promise lists gather it), or say why it is "
                               f"none in {NOT_TIES.name}")
    return out


def faults(path: Path | None = None, db: Path = DB, people: Path = PEOPLE) -> list[str]:
    places = {r["id"] for r in jsonl(db / "place.jsonl")}
    persons = {r["id"]: r.get("place_id") for r in jsonl(db / "person.jsonl")}
    bad, seen = [], set()
    for t in ties(path):
        tid = t.get("id") or "?"
        if tid in seen:
            bad.append(f"tie {tid}: id twice")
        seen.add(tid)
        for k in NEED:
            if not str(t.get(k) or "").strip():
                bad.append(f"tie {tid}: no {k}")
        if t.get("kind") and t["kind"] not in KINDS:
            bad.append(f"tie {tid}: kind {t['kind']!r} is not one of {KINDS}")
        for end in ("home", "other"):
            if places and t.get(end) and t[end] not in places:
                bad.append(f"tie {tid}: {end} {t[end]!r} is not a place")
        if t.get("home") and t.get("home") == t.get("other"):
            bad.append(f"tie {tid}: home and other are the same place")
        for pid in t.get("people") or []:
            if persons and pid not in persons:
                bad.append(f"tie {tid}: person {pid} is not in a people source")
            elif persons and persons[pid] not in (t.get("home"), t.get("other")):
                bad.append(f"tie {tid}: person {pid} lives at {persons[pid]}, neither end")
        if places:
            for s in t.get("said") or []:
                if source_text(s, db, people) is None:
                    bad.append(f"tie {tid}: said {s} points to no record")
    return bad


QUESTS = ROOT / "newworld" / "story" / "quests" / "main"


def source_text(said: str, db: Path = DB, people: Path = PEOPLE) -> str | None:
    """The record words a tie's `said` key points to: a place note's text, a place give's detail, a person's trade and
    notes (one note when the key gives its aspect), or a quest record's path and the part named; None when the key
    points to nothing."""
    kind, _, rest = said.partition(":")
    if kind == "place_note":
        place, _, aspect = rest.partition("/")
        return next((n["text"] for n in jsonl(db / "place_note.jsonl")
                     if n.get("place_id") == place and n.get("aspect_id") == aspect), None)
    if kind == "place_give":
        place, _, seq = rest.partition("/")
        return next((f"{g['give_kind_id']}: {g['detail']}" for g in jsonl(db / "place_give.jsonl")
                     if g.get("place_id") == place and str(g.get("seq")) == seq), None)
    if kind == "person":
        pid, _, aspect = rest.partition("/")
        f = people / f"{pid.split('.')[0]}.json"
        doc = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        p = next((x for x in doc.get("people") or [] if x.get("id") == pid), None)
        if p is None:
            return None
        notes = [n for n in p.get("notes") or [] if not aspect or n.get("aspect") == aspect]
        if aspect in ("trade", "") or not notes:
            notes = [{"aspect": "trade", "text": p.get("trade") or ""}] + notes
        return f"{p.get('name')}: " + " ".join(f"[{n['aspect']}] {n['text']}" for n in notes)
    if kind == "quest":
        f, _, part = rest.partition("/")
        return f"newworld/story/quests/main/{f} ({part})" if (QUESTS / f).exists() else None
    return None


def sources(tie_ids: list[str], path: Path | None = None) -> int:
    """Each tie with the words of every record it rests on, for a reader to check it against."""
    rows = {t["id"]: t for t in ties(path)}
    for tid in tie_ids:
        t = rows.get(tid)
        if t is None:
            print(f"{tid}: no such tie")
            continue
        print(f"## {t['id']} [{t['kind']}] who: {t['who']}; home {t['home']}, other {t['other']}")
        for k in ("tie", "home_owed", "other_owed", "open"):
            if t.get(k):
                print(f"  {k}: {t[k]}")
        for s in t["said"]:
            print(f"  > {s}: {source_text(s) or 'NOTHING: the key points to no record'}")
    return 0


def show(place_id: str, path: Path | None = None) -> int:
    rows = touching(place_id, path)
    for t in rows:
        here = "home" if t["home"] == place_id else "other"
        far = t["other"] if here == "home" else t["home"]
        print(f"{t['id']} [{t['kind']}] {t['who']} ({'home here' if here == 'home' else 'home at ' + far}; "
              f"other end {far if here == 'home' else place_id})")
        print(f"  tie: {t['tie']}")
        print(f"  owed here: {t[here + '_owed']}")
        print(f"  owed at {far}: {t[('other' if here == 'home' else 'home') + '_owed']}")
        if t.get("open"):
            print(f"  open: {t['open']}")
    print(f"{len(rows)} ties touch {place_id}", file=sys.stderr)
    from tools.places import routes   # the network's routes are ties of their own: what each end owes
    got = routes.place_routes(place_id)
    for r in got["owed"]:
        print(f"route owed here: {r['why']}")
    for r in got["waiting"]:
        print(f"route {r['mode']} to {r['other']}: {r['why']}")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places ties")
    ap.add_argument("place_id", nargs="?")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--sources", nargs="+", metavar="TIE_ID", help="each tie with the words of the records it rests on")
    a = ap.parse_args(argv)
    if a.sources:
        return sources(a.sources)
    if a.check:
        bad = faults() + unrecorded()
        for b in bad:
            print(b)
        print(f"ties: {len(ties())} ties; {'PASS' if not bad else f'{len(bad)} faults'}", file=sys.stderr)
        return 1 if bad else 0
    if not a.place_id:
        ap.print_help()
        return 2
    return show(a.place_id)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
