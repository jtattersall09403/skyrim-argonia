"""The ruling party and its secret order, place by place (place-design, "The state here").

Every place its people do not hold against visitors (disposition friendly or wary) has two entries in its research
record's `the_state` (newworld/sources/research/FORMAT.md), built into place_state and place_state_person:
`xeech-leel` (the place's relation to the ruling party, what its people think of it, the local politics, who if
anyone is here for it and in what job, how others treat them, hooks) and `toh-reel-ka` (whether the secret order has
anyone here, each one's cover, what a player meets by their standing in the main quest, hooks). "None here,
because ..." is an entry.

    python -m tools.places state <place>      one place's two entries and the people they name
    python -m tools.places state --all        every place's entries, then the province's tally
    python -m tools.places state --tally      the tally alone: the party's jobs and the order's covers, by place,
                                              and the places still without entries
    python -m tools.places state --check <place>   the check (also the draft check's): a drafted place that is not
                                              hostile has both entries, and each person named stands in the
                                              place's people source with the trade and household the entry gives

Read `--all` before writing a place's entries, so jobs, covers and hooks are not repeated and the province adds up.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "newworld" / "story" / "data" / "db"
PEOPLE = ROOT / "newworld" / "sources" / "people"
BODIES = ("xeech-leel", "toh-reel-ka")
LIVED = ("friendly", "wary")


def jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def tables(db: Path = DB) -> tuple[dict, dict, dict, dict]:
    places = {r["id"]: r for r in jsonl(db / "place.jsonl")}
    disp = {r["place_id"]: r["disposition_id"] for r in jsonl(db / "place_danger.jsonl")}
    st: dict = {}
    for r in jsonl(db / "place_state.jsonl"):
        st.setdefault(r["place_id"], {})[r["body"]] = r
    who: dict = {}
    for r in jsonl(db / "place_state_person.jsonl"):
        who.setdefault((r["place_id"], r["body"]), []).append(r)
    return places, disp, st, who


def faults(place_id: str, db: Path = DB, people_dir: Path = PEOPLE) -> list[str]:
    from tools.places import variant
    rid = variant.record_id(place_id)
    places, disp, st, who = tables(db)
    if rid not in places or disp.get(rid) not in LIVED:
        return []
    bad = [f"{place_id}: its record has no `the_state` entry for {b}: write it by the skill place-design (The state "
           f"here; 'none here, because ...' is an entry)" for b in BODIES if b not in st.get(rid, {})]
    src = people_dir / f"{place_id}.json"
    folk = {p["name"]: p for p in (json.loads(src.read_text())["people"] if src.exists() else [])}
    for b in BODIES:
        for w in who.get((rid, b), []):
            p = folk.get(w["name"])
            if p is None:
                bad.append(f"{place_id}: {b}: {w['name']} ({w['job']}) is not among the place's people: cast them by "
                           f"the skill place-people")
                continue
            if (p.get("trade") or "").strip() != w["trade"]:
                bad.append(f"{place_id}: {b}: {w['name']}'s trade is {p.get('trade')!r}, the entry says {w['trade']!r}")
            hh = (p.get("household") or {}).get("id")
            if w.get("household") and hh != w["household"]:
                bad.append(f"{place_id}: {b}: {w['name']}'s household is {hh!r}, the entry says {w['household']!r}")
    return bad


def show(rid: str, places: dict, st: dict, who: dict) -> list[str]:
    out = [f"{places[rid]['name']} ({rid}, {places[rid]['place_kind_id']})"]
    for b in BODIES:
        e = st.get(rid, {}).get(b)
        if e is None:
            out.append(f"  {b}: (no entry)")
            continue
        out.append(f"  {b}: {e['text']}")
        if e.get("hooks"):
            out.append(f"    hooks: {e['hooks']}")
        out += [f"    {w['name']}: {w['job']} (trade: {w['trade']})" for w in who.get((rid, b), [])]
    return out


def tally(places: dict, disp: dict, st: dict, who: dict) -> list[str]:
    jobs = Counter(w["job"] for (_, b), ws in who.items() if b == "xeech-leel" for w in ws)
    covers = Counter(w["trade"] for (_, b), ws in who.items() if b == "toh-reel-ka" for w in ws)
    lived = [p for p in places if disp.get(p) in LIVED]
    done = [p for p in lived if len(st.get(p, {})) == len(BODIES)]
    out = [f"places not hostile: {len(lived)}; with both entries: {len(done)}"]
    out += ["the party's jobs: " + ("; ".join(f"{j} x{n}" for j, n in jobs.most_common()) or "none yet")]
    out += ["the order's covers: " + ("; ".join(f"{c} x{n}" for c, n in covers.most_common()) or "none yet")]
    by = Counter(p for (p, b) in who if b == "xeech-leel")
    out += ["the party's people by place: " + (", ".join(f"{p} {len(who[(p, 'xeech-leel')])}" for p in by) or "none")]
    return out


def main(argv: list[str]) -> int:
    places, disp, st, who = tables()
    if argv[:1] == ["--check"] and len(argv) > 1:
        bad = faults(argv[1])
        print("\n".join(bad) or f"{argv[1]}: ok")
        return 1 if bad else 0
    if argv[:1] in (["--all"], ["--tally"]):
        if argv[0] == "--all":
            for rid in sorted(st):
                print("\n".join(show(rid, places, st, who)))
        print("\n".join(tally(places, disp, st, who)))
        return 0
    if argv and argv[0] in places:
        print("\n".join(show(argv[0], places, st, who)))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
