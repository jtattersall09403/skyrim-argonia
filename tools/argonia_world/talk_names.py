"""The two standing town topics made from a place's data: a person's name, once heard, and the place's services.

    python3 -m tools.argonia_world.talk_names heard --place P            the people of P whose names some line says
    python3 -m tools.argonia_world.talk_names briefs --place P --out DIR  one brief per heard person, and the services
                                                                         brief, for dialogue-write
    python3 -m tools.argonia_world.talk_names hearings --place P         P's talk store as its hearings' outcomes make it

A person's topic (`talk.name:<person id>`, its prompt their name) opens once a line has said their name to the player
(Talk.cs and QuestForm set ARG_Heard_<person>; owner, 2026-12-08). Its answer is the place's shared answer in
`_place.tsv`, said by the place's ordinary people who have none of their own, and their own answer where a tie gives
one (kin, a partner, a friend, a rival, the head of their house); the person named answers with their own line. The
brief gives the facts the answer is written from: who the person is, their trade and household, and where they are
through the day by their routine, by the names the doors show; a hearing's outcome for them, where one was decided
(scenes' `outcome` rows). The services brief gives each service of the place (people.jsonl `services`): who gives it,
the building, the hours of the giver's work, and the fares of the place's travel.

A hearing's outcome (scenes' `outcome` rows) is written into the store by `hearings`, never by hand: once the hearing
has decided (its quest's stage 20 done), each answer about a party opens with how the town tells it (`told`), the
party's own with their own telling (`own`), and the hall's guards tell what was decided on a topic named for the thing.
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


ONES = ["midnight", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "noon"]


def clock(h: int) -> str:
    """An hour as a speaker says it: "nine", "noon", "midnight" (the 24-hour clock's numeral said on the 12-hour face)."""
    h %= 24
    return ONES[h] if h in (0, 12) else ONES[h % 12]


def span(start: int, hours: int) -> str:
    """A stop's hours, as the records give them and as it is said: "09:00 to 12:00 (nine until noon)"."""
    end = (start + hours) % 24
    return f"{start:02d}:00 to {end:02d}:00 ({clock(start)} until {clock(end)})"


def where_by_hour(place: str, row: dict) -> list[str]:
    """The person's day by their routine: each stop's hours and the room or the outdoor spot by its name."""
    out = []
    for r in sorted(row.get("routine") or [], key=lambda r: r.get("start", 0)):
        at = r.get("at") or {}
        sp = at.get("space") or "exterior"
        where = "outdoors" + (f" ({r['why']})" if r.get("why") else "") if sp == "exterior" else space_name(place, sp)
        out.append(f"{span(r.get('start', 0), r.get('hours', 0))} {r.get('kind')}: {where}")
    return out


def hearing_parts(place: str, pid: str) -> list[dict]:
    """Each hearing the person is a party to (scenes' `outcome.parties`): the scene's `record` (plaintiff, defendant,
    complaint, asks, ruling) with the names resolved, and the outcome's decided / told / own."""
    f = SCENES / f"{place}.yaml"
    if not f.exists():
        return []
    nm = names(place)
    out = []
    for sc in (yaml.safe_load(f.read_text()) or {}).get("scenes") or []:
        oc = sc.get("outcome") or {}
        rec = sc.get("record") or {}
        for p in oc.get("parties") or []:
            if p.get("person") == pid:
                out.append({"scene": sc.get("id"), "topic": oc.get("topic"),
                            "role": "plaintiff" if rec.get("plaintiff") == pid else "defendant" if rec.get("defendant") == pid else "party",
                            "plaintiff": nm.get(rec.get("plaintiff"), rec.get("plaintiff")),
                            "defendant": nm.get(rec.get("defendant"), rec.get("defendant")),
                            "complaint": rec.get("complaint"), "asks": rec.get("asks"), "ruling": rec.get("ruling"),
                            "decided": oc.get("decided"), "told": p.get("told"), "own": p.get("own")})
    return out


def outcomes(place: str, pid: str) -> list[str]:
    return [f"hearing {h['scene']}: you are the {h['role']}; complaint {h['complaint']!r}; asked {h['asks']!r}; ruling "
            f"{h['ruling']!r} (told only after the hearing); decided {h['decided']!r}; told {h['told']!r}; "
            f"their own {h['own']!r} (gate: the hearing's quest at stage 20)" for h in hearing_parts(place, pid)]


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


def work_hours(row: dict) -> str:
    work = [x for x in row.get("routine") or [] if x.get("kind") == "work"]
    return "; ".join(span(x["start"], x["hours"]) for x in work) or "-"


def travel(place: str) -> list[dict]:
    db = ROOT / "newworld" / "story" / "data" / "db" / "travel_route.jsonl"
    rows = [json.loads(ln) for ln in (db.read_text().splitlines() if db.exists() else []) if ln.strip()]
    return [t for t in rows if t.get("from_place_id") == place]


def services(place: str) -> list[dict]:
    """Each service of the place (people.jsonl `services`): its kind, the giver, what it is, the building by the name
    its door shows, the giver's work hours, and for a stop (`<mode>-stop`) the fares of the place's travel by that mode."""
    rows = [json.loads(ln) for ln in (PLACES / place / "people.jsonl").read_text().splitlines() if ln.strip()]
    nm = names(place)
    out = []
    for r in rows:
        for s in r.get("services") or []:
            sp = (r.get("work") or {}).get("space") or "exterior"
            kind = str(s.get("kind"))
            mode = kind[:-5] if kind.endswith("-stop") else None
            out.append({"kind": kind, "person": r["id"], "name": nm.get(r["id"], r.get("name")), "detail": s.get("detail") or "",
                        "where": space_name(place, sp) if sp != "exterior" else "outdoors", "hours": work_hours(r),
                        "fares": [f"to {t.get('to_place_id')}: {t.get('fare')} gold" for t in travel(place)
                                  if mode and t.get("travel_mode_id") == mode]})
    return out


def services_brief(place: str) -> str:
    out = [f"# {place}: the topic `talk.services` (\"Services\")", "",
           "Write the place's shared answer (`_place.tsv`) and an own answer for each person who gives a service (their",
           "own service first, then where the others are). Each service: what it is, who gives it, the building by the",
           "name its door shows, and when it is open (the giver's work hours below); travel with its fare. Said by fixed",
           "landmarks, from anywhere in the place. These leave the shared Directions answer, which keeps the ways out.", ""]
    for s in services(place):
        out.append(f"- {s['kind']}: {s['name']} ({s['person']}): {s['detail']}; at {s['where']}; open {s['hours']}")
    for t in travel(place):
        out.append(f"- travel by {t.get('travel_mode_id')} to {t.get('to_place_id')}: fare {t.get('fare')} gold")
    return "\n".join(out) + "\n"


def hearing_gate(place: str, sid: str) -> str:
    """The gate of what a hearing decided: its quest's stage 20 done (scenes.py builds ARG_SC_<place>_<scene>)."""
    from tools.questform.scenes import slug
    return f"stage:{f'ARG_SC_{slug(place)}_{slug(sid)}'[:60]}:20"


def hearing_topic(place: str, sid: str) -> str:
    return f"talk.{place}-{sid}"


def hearing_store(place: str, store: Path | None = None, people_rows: Path | None = None,
                  scenes: Path | None = None) -> tuple[dict[str, list[str]], dict[str, str]]:
    """The place's talk files as its hearings' outcomes make them, and the topics they add (key: prompt).

    Once a hearing has decided (its quest's stage 20 done), each answer of a party's name topic is told two ways: as
    before, gated on the hearing not decided, and after it with the outcome first: how the town tells it (`told`), or,
    in either party's own file, that party's own telling (`own`). The hall's guards (role guard, at work in the hearing's room)
    tell what was decided on a topic named for the thing (`topic`), from then on, and each party tells their own on it."""
    store = store or TALK / place
    files = {f.stem: [ln for ln in f.read_text().splitlines() if ln.strip()] for f in sorted(store.glob("*.tsv"))}
    sf = (scenes or SCENES) / f"{place}.yaml"
    docs = (yaml.safe_load(sf.read_text()) or {}).get("scenes") or [] if sf.exists() else []
    pr = people_rows or PLACES / place / "people.jsonl"
    rows = [json.loads(ln) for ln in pr.read_text().splitlines() if ln.strip()] if pr.exists() else []
    topics: dict[str, str] = {}
    for sc in docs:
        oc = sc.get("outcome")
        if not isinstance(oc, dict) or not oc.get("parties"):
            continue
        gate, sid = hearing_gate(place, sc["id"]), sc["id"]
        own = {q["person"]: q["own"] for q in oc["parties"]}
        for party in oc["parties"]:
            pid, topic = party["person"], NAME_TOPIC + party["person"]
            if pid not in files:
                files[pid] = []
            for who, lines in files.items():
                cut = [ln.split("\t") for ln in lines]
                mine = [i for i, c in enumerate(cut) if c[0] == topic]
                other = [cut[i][2] for i in mine if len(cut[i]) > 2 and cut[i][2].lstrip("!") not in ("", gate)]
                if other:
                    raise ValueError(f"{place}/{who}.tsv {topic}: gated on {other[0]} as well as on {gate}: a topic is "
                                     "told two ways at most (one hearing per party)")
                base = [cut[i][1] for i in mine if len(cut[i]) < 3 or cut[i][2] in ("", "!" + gate)]
                lead = own.get(who, party["told"])   # a party tells it their own way, of either party
                if not base and who not in own:
                    continue
                new = [f"{topic}\t{t}\t!{gate}" for t in base] + [f"{topic}\t{t}\t{gate}" for t in [lead, *base]]
                at = mine[0] if mine else len(lines)
                keep = [ln for i, ln in enumerate(lines) if i not in mine]
                files[who] = keep[:at] + new + keep[at:]
        t = hearing_topic(place, sid)
        topics[t] = str(oc["topic"])[:1].upper() + str(oc["topic"])[1:]
        for g in (r for r in rows if r.get("role") == "guard" and (r.get("work") or {}).get("space") == sc.get("space")):
            lines = [ln for ln in files.get(g["id"], []) if ln.split("\t")[0] != t]
            files[g["id"]] = lines + [f"{t}\t{oc['decided']}\t{gate}"]
        for q in oc["parties"]:   # each party tells it on the same topic, their own way
            lines = [ln for ln in files.get(q["person"], []) if ln.split("\t")[0] != t]
            files[q["person"]] = lines + [f"{t}\t{q['own']}\t{gate}"]
    return {k: v for k, v in files.items() if v}, topics


def hearing_faults(place: str, root: Path | None = None) -> list[str]:
    """Where the place's talk store differs from what its hearings' outcomes make of it (`talk_names hearings`)."""
    base = root or ROOT
    store = base / "newworld/story/talk" / place
    if not store.is_dir():
        return []
    want, topics = hearing_store(place, store, base / "newworld/places" / place / "people.jsonl", base / "newworld/story/scenes")
    have = {f.stem: [ln for ln in f.read_text().splitlines() if ln.strip()] for f in store.glob("*.tsv")}
    known = json.loads((base / "newworld/story/talk/topics.json").read_text())
    out = [f"{who}.tsv: not as the hearings' outcomes make it (python3 -m tools.argonia_world.talk_names hearings --place {place})"
           for who in sorted(set(want) | set(have)) if want.get(who, []) != have.get(who, [])]
    out += [f"topic {t!r} not in topics.json as {p!r} (talk_names hearings)" for t, p in topics.items() if known.get(t) != p]
    # a party's line that speaks of the hearing as still to come is gated on the hearing not yet decided, and the topic
    # has its answer for after it (a gate and its opposite)
    sf = base / "newworld/story/scenes" / f"{place}.yaml"
    names = {p["id"]: p["name"] for p in json.loads((base / "newworld/sources/people" / f"{place}.json").read_text())["people"]} \
        if (base / "newworld/sources/people" / f"{place}.json").exists() else {}
    for sc in ((yaml.safe_load(sf.read_text()) or {}).get("scenes") or [] if sf.exists() else []):
        oc = sc.get("outcome") or {}
        gate = hearing_gate(place, sc["id"])
        ps = [q["person"] for q in oc.get("parties") or []]
        for pid in ps:
            others = [names.get(o, "") for o in ps if o != pid]
            for ln in have.get(pid, []):
                c = ln.split("\t")
                if c[0].startswith(NAME_TOPIC) or c[0].startswith("talk.greet-") or len(c) > 2 and c[2] in (gate, "!" + gate):
                    continue
                if any(o and o in c[1] for o in others) and re.search(r"\b(elders?|Xanmeer|hearing|argue)\b", c[1]):
                    out.append(f"{pid}.tsv {c[0]}: speaks of {sc['id']} as still to come, said after it too: gate it "
                               f"!{gate} and give the topic its answer for after ({gate})")
    return out


def write_hearings(place: str) -> int:
    files, topics = hearing_store(place)
    for who, lines in files.items():
        f = TALK / place / f"{who}.tsv"
        text = "\n".join(lines) + "\n"
        if not f.exists() or f.read_text() != text:
            f.write_text(text)
            print(f"hearings: {place}/{who}.tsv")
    tf = TALK / "topics.json"
    known = json.loads(tf.read_text())
    if any(known.get(t) != p for t, p in topics.items()):
        known.update(topics)
        tf.write_text(json.dumps(known, ensure_ascii=False) + "\n")
        print(f"hearings: topics.json ({', '.join(topics)})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["heard", "briefs", "hearings"])
    ap.add_argument("--place", required=True)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "hearings":
        return write_hearings(a.place)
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
