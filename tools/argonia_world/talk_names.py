"""The two standing town topics made from a place's data: a person's name, once heard, and the place's services.

    python3 -m tools.argonia_world.talk_names heard --place P            the people of P whose names some line says
    python3 -m tools.argonia_world.talk_names briefs --place P --out DIR  one brief per heard person, and the services
                                                                         brief, for dialogue-write

A person's topic (`talk.name:<person id>`, its prompt their name) opens once a line has said their name to the player
(Talk.cs and QuestForm set ARG_Heard_<person>; owner, 2026-12-08). Its answer is the place's shared answer in
`_place.tsv`, said by the place's ordinary people who have none of their own, and their own answer where a tie gives
one (kin, a partner, a friend, a rival, the head of their house); the person named answers with their own line. The
brief gives the facts the answer is written from: who the person is, their trade and household, and where they are
through the day by their routine, by the names the doors show; a hearing's outcome for them, where one was decided
(scenes' `outcome` rows). The services brief gives each service of the place (people.jsonl `services`): who gives it,
the building, the hours of the giver's work, and the fares of the place's travel.
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TALK = ROOT / "newworld" / "story" / "talk"
PEOPLE = ROOT / "newworld" / "sources" / "people"
PLACES = ROOT / "newworld" / "places"
SCENES = ROOT / "newworld" / "story" / "scenes"
LINES = ROOT / "story" / "data" / "quest_lines"
NAME_TOPIC = "talk.name:"
TIES = {"parent-of": "parent", "partner-of": "partner", "sibling-of": "sibling", "kin-of": "kin", "child-of": "child"}


def names(place: str) -> dict[str, str]:
    """The place's people by id with the name the game shows (a person shown as "Guard" has none to hear)."""
    f = PEOPLE / f"{place}.json"
    if not f.exists():
        return {}
    return {p["id"]: p["name"] for p in json.loads(f.read_text())["people"]
            if p.get("name") and p["name"] != "Guard" and p.get("status", "alive") == "alive"}


def says(text: str, name: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text) is not None


def spoken() -> list[str]:
    """Every line a player can hear: the places' talk, the scenes' lines and the quests' written lines."""
    out = []
    for f in glob.glob(str(TALK / "*" / "*.tsv")):
        out += [ln.split("\t")[1] for ln in Path(f).read_text().splitlines() if ln.count("\t") >= 1]
    for f in glob.glob(str(SCENES / "*.yaml")):
        out.append(Path(f).read_text())
    for f in glob.glob(str(LINES / "*.json")):
        for t in json.loads(Path(f).read_text()).values():
            for i in t.get("infos") or []:
                out += i.get("lines") or []
    return out


def heard(place: str) -> list[str]:
    said = "\n".join(spoken())
    return sorted(pid for pid, n in names(place).items() if says(said, n))


def space_name(place: str, space: str) -> str:
    f = PLACES / place / "spaces" / space / "space.json"
    return (json.loads(f.read_text()).get("name") if f.exists() else None) or space


def where_by_hour(place: str, row: dict) -> list[str]:
    """The person's day by their routine: each stop's hours and the room or the outdoor spot by its name."""
    out = []
    for r in sorted(row.get("routine") or [], key=lambda r: r.get("start", 0)):
        at = r.get("at") or {}
        sp = at.get("space") or "exterior"
        where = "outdoors" + (f" ({r['why']})" if r.get("why") else "") if sp == "exterior" else space_name(place, sp)
        end = (r.get("start", 0) + r.get("hours", 0)) % 24
        out.append(f"{r.get('start', 0):02d}:00 to {end:02d}:00 {r.get('kind')}: {where}")
    return out


def outcomes(place: str, pid: str) -> list[str]:
    f = SCENES / f"{place}.yaml"
    if not f.exists():
        return []
    out = []
    for sc in (yaml.safe_load(f.read_text()) or {}).get("scenes") or []:
        oc = sc.get("outcome") or {}
        for p in oc.get("parties") or []:
            if p.get("person") == pid:
                out.append(f"hearing {sc.get('id')}: decided {oc.get('decided')!r}; told {p.get('told')!r}; "
                           f"their own {p.get('own')!r} (gate: the hearing's quest at stage 20)")
    return out


def brief(place: str, pid: str) -> str:
    src = {p["id"]: p for p in json.loads((PEOPLE / f"{place}.json").read_text())["people"]}
    rows = {json.loads(ln)["id"]: json.loads(ln) for ln in (PLACES / place / "people.jsonl").read_text().splitlines() if ln.strip()}
    p, r = src[pid], rows.get(pid, {})
    hh = p.get("household") or {}
    ties = [(src.get(t["to"], {}).get("name"), t["kind"], t["to"]) for t in p.get("relations") or [] if t.get("to") in src]
    housemates = [q["name"] for q in src.values() if (q.get("household") or {}).get("id") == hh.get("id") and q["id"] != pid]
    shared = [ln for f in glob.glob(str(TALK / place / "*.tsv")) for ln in Path(f).read_text().splitlines()
              if ln.count("\t") >= 1 and says(ln.split("\t")[1], p["name"])]
    lines = [f"# {p['name']} ({pid}): the topic `{NAME_TOPIC}{pid}` at {place}", "",
             "Write the place's shared answer (`_place.tsv`, rows of this topic) and an own answer for each teller below",
             "(their file). The answer says who this person is in a clause and where to find them, true at every hour by",
             "the day below, by the names the doors show; said by fixed landmarks, never as the walk in; never from the",
             "speaker's own spot (it is said anywhere in the place). The person named answers with their own line.", "",
             f"- who: {p.get('race')} {p.get('sex')}, {p.get('age_band')}; trade: {p.get('trade')}; role: {r.get('role') or p.get('role')}",
             f"- household: {hh.get('id')} ({hh.get('relation') or hh.get('role')}); lives with {', '.join(housemates) or 'nobody'}",
             f"- home: {space_name(place, r.get('home') or '') if r.get('home') else '-'}",
             f"- services: {'; '.join(s.get('detail') or s.get('kind') for s in r.get('services') or []) or 'none'}",
             "- the day:", *[f"  - {w}" for w in where_by_hour(place, r)],
             "- tellers with an own answer (by their tie):", *[f"  - {n} ({tid}): {TIES.get(k, k)}" for n, k, tid in ties],
             "- what the place already says of them:", *[f"  - {ln}" for ln in shared[:8]]]
    oc = outcomes(place, pid)
    if oc:
        lines += ["- a hearing's outcome for them (a second response, gated on the hearing):", *[f"  - {o}" for o in oc]]
    return "\n".join(lines) + "\n"


def services_brief(place: str) -> str:
    rows = [json.loads(ln) for ln in (PLACES / place / "people.jsonl").read_text().splitlines() if ln.strip()]
    nm = names(place)
    out = [f"# {place}: the topic `talk.services` (\"Services\")", "",
           "Write the place's shared answer (`_place.tsv`) and an own answer for each person who gives a service (their",
           "own service first, then where the others are). Each service: what it is, who gives it, the building by the",
           "name its door shows, and when it is open (the giver's work hours below); travel with its fare. Said by fixed",
           "landmarks, from anywhere in the place. These leave the shared Directions answer, which keeps the ways out.", ""]
    for r in rows:
        for s in r.get("services") or []:
            work = [x for x in r.get("routine") or [] if x.get("kind") == "work"]
            hours = "; ".join(f"{x['start']:02d}:00 to {(x['start'] + x['hours']) % 24:02d}:00" for x in work) or "-"
            sp = (r.get("work") or {}).get("space") or "exterior"
            where = space_name(place, sp) if sp != "exterior" else "outdoors"
            out.append(f"- {s.get('kind')}: {nm.get(r['id'], r.get('name'))} ({r['id']}): {s.get('detail') or ''}; at {where}; "
                       f"open {hours}")
    db = ROOT / "newworld" / "story" / "data" / "db" / "travel_route.jsonl"
    for ln in (db.read_text().splitlines() if db.exists() else []):
        t = json.loads(ln)
        if t.get("from_place_id") == place:
            out.append(f"- travel by {t.get('travel_mode_id')} to {t.get('to_place_id')}: fare {t.get('fare')} gold")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["heard", "briefs"])
    ap.add_argument("--place", required=True)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    h = heard(a.place)
    if a.cmd == "heard":
        for pid in h:
            print(f"{pid}\t{names(a.place)[pid]}")
        print(f"{a.place}: {len(h)} of {len(names(a.place))} people's names are said")
        return 0
    out = Path(a.out or f"out/talk-names/{a.place}")
    out.mkdir(parents=True, exist_ok=True)
    for pid in h:
        (out / f"{pid}.md").write_text(brief(a.place, pid))
    (out / "_services.md").write_text(services_brief(a.place))
    print(f"{len(h)} name briefs and the services brief in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
