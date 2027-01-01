"""Directions in quests: the agent's eyes on the world, and the bookkeeping a stage that sends the player owes
(docs/design/quest-form.md, "Directions").

Directions are written and checked by agents against the world, never judged by a tool (owner, 2026-12-06): the
author walks each sent journey on the world's data and writes from it; a fresh reviewer follows the written
directions and the journal alone, leg by leg, and says where a player would go wrong. This tool lays out the facts
for both, and keeps only the bookkeeping that needs no reading of prose.

    python3 -m tools.questform.directions facts FROM TO            the ways there and what a walker meets on each
    python3 -m tools.questform.directions sends [record.yaml...]   every sending stage: from, to, measured, status
    python3 -m tools.questform.directions check [record.yaml...]   bookkeeping only; exit 1 on any fault

A stage that sends the player to another place carries `sends`:

    sends:
      from: jal-veesa                   # where the player stands when told (a census place id)
      to: outpost-m6-m66                # where they go
      lines: [topic.mn03-where]         # the topics that tell the way (`<code>:<topic>` for another record's)
      why: ...                          # only when the way told is a travel route alone: the reason the line gives
      back: true                        # instead of `lines`: the way back the player came

The check holds only this: every stage that sends the player somewhere carries `sends` with census places and a
journal entry; each line it names is written; each ask-around or find-a-person topic is open only while a stage
sends the player there, and its line is written. Records older than the rule are listed in directions_owed.json.
"""
from __future__ import annotations

import argparse
import heapq
import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DB = REPO / "newworld/story/data/db"
VIEWS = REPO / "newworld/story/quests"
LINES = REPO / "story/data/quest_lines"
PLACES = REPO / "newworld/places"
OWED = REPO / "story/data/directions_owed.json"   # records written before the rule: their directions owed, listed
UPM = 70.0
HEADING_DEG = 30.0      # a told heading lies this close to the measured bearing
LEAVE_M = 150.0         # a road's heading as it leaves: over this many metres
POINTS = {"north": 0, "north-east": 45, "east": 90, "south-east": 135, "south": 180, "south-west": 225,
          "west": 270, "north-west": 315}
# The distance table: how people say a length, by band (the bands of talk-write's routes, in metres walked).
POINTS = {"north": 0, "north-east": 45, "east": 90, "south-east": 135, "south": 180, "south-west": 225,
          "west": 270, "north-west": 315}
SERVICE = ("boat", "coach", "rootworm")


def jsonl(name: str) -> list[dict]:
    return [json.loads(x) for x in (DB / f"{name}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


@lru_cache(None)


@lru_cache(None)
def world():
    places = {p["id"]: p for p in jsonl("place")}
    from tools.newworld import signposts as S
    nodes, roads, adj, poly = S.network(DB)
    at = {}
    for k, n in nodes.items():
        if n.get("kind") == "place":
            at.setdefault(n["place_id"], []).append(k)
    routes = {(r["from_place_id"], r["to_place_id"], r["travel_mode_id"]): r for r in jsonl("travel_route")}
    posts = S.plan(DB)
    return places, nodes, adj, at, routes, posts, (roads, poly)


def where(pid: str) -> tuple[float, float]:
    p = world()[0][pid]
    return p["world_x"], p["world_y"]


def straight(a: str, b: str) -> tuple[float, float]:
    """(metres, bearing in degrees clockwise from north) from a to b."""
    (ax, ay), (bx, by) = where(a), where(b)
    return math.hypot(bx - ax, by - ay) / UPM, math.degrees(math.atan2(bx - ax, by - ay)) % 360


def road(a: str, b: str) -> tuple[float, list[str], list[str]] | None:
    """The shortest way by road from a to b: (metres, the nodes passed, the roads taken), or None when no road
    joins them."""
    _, _, adj, at, _, _, _ = world()
    if a not in at or b not in at:
        return None
    best = {s: 0.0 for s in at[a]}
    q = [(0.0, s, (s,), ()) for s in at[a]]
    while q:
        d, n, path, rids = heapq.heappop(q)
        if n in at[b]:
            return d, list(path), list(rids)
        if d > best.get(n, 1e18):
            continue
        for rid, m, L in adj[n]:
            if d + L < best.get(m, 1e18):
                best[m] = d + L
                heapq.heappush(q, (d + L, m, path + (m,), rids + (rid,)))
    return None


def heading_word(bearing: float) -> list[str]:
    return [w for w, deg in POINTS.items() if abs((bearing - deg + 180) % 360 - 180) <= HEADING_DEG + 1e-9]


def name(pid: str) -> str:
    return world()[0][pid]["name"]


GENERIC = ("Camp", "Weir", "Landing", "Farm", "Post")


def called(pid: str) -> tuple[str, ...]:
    """What people call a place: its name, its name without a closing kind word ("Karsh-Naal" for Karsh-Naal Camp),
    and its aliases."""
    n = name(pid)
    out = [n] + [a for a in aliases().get(pid, [])]
    head, _, last = n.rpartition(" ")
    if head and last in GENERIC:
        out.append(head)
    return tuple(dict.fromkeys(out))


@lru_cache(None)


@lru_cache(None)
def aliases() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for r in jsonl("place_alias"):
        out.setdefault(r.get("place_id"), []).append(r.get("alias") or r.get("name"))
    return {k: [a for a in v if a] for k, v in out.items()}


def says(text: str, word: str) -> bool:
    """The text holds the word or phrase as words (a compass word not inside a longer one: "south" is not "south-east")."""
    return re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", text, re.I) is not None


def leaving(path: list[str], rids: list[str], look_m: float = LEAVE_M) -> float:
    """The bearing of a road way over its first look_m metres (how a person says "follow the road east")."""
    roads, poly = world()[6]
    pts = []
    for n, rid in zip(path, rids):
        line = poly[rid] if roads[rid]["from_node_id"] == n else list(reversed(poly[rid]))
        pts += line
    x0, y0 = pts[0]
    x, y = pts[-1]
    for x, y in pts[1:]:
        if math.hypot(x - x0, y - y0) / UPM >= look_m:
            break
    return math.degrees(math.atan2(x - x0, y - y0)) % 360


def drafted(pid: str) -> bool:
    return (PLACES / pid / "place.json").exists()


def signs_on(path: list[str], end: str, rids: list[str] = ()) -> list[str]:
    """The posts on the way naming `end`: at a junction passed, or a patch post on a road taken."""
    on, by = set(path), set(rids)
    return [p["node"] for p in world()[5] if (p["node"] in on or p.get("road") in by)
            and any(a["place"] == end for a in p["arms"])]


def line_text(ref: str, code: str) -> str | None:
    c, _, topic = ref.rpartition(":")
    p = LINES / f"{(c or code).lower()}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    t = d.get(topic) or d.get(topic.partition("@")[0])
    if not t:
        return None
    return " ".join(" ".join(i.get("lines") or []) for i in t.get("infos") or [])


def open_for(q: dict, ref: str) -> set[int]:
    """The stages whose journal names the person sought, by the name the record gives them."""
    nm = next((c.get("name") for c in q.get("cast") or [] if c["id"] == ref), None) or ref
    return {s["id"] for s in q.get("stages") or [] if nm in (s.get("journalText") or "")}


# How people say a distance, by shape: no one shape is said in more of a set's direction texts than the commonest
# distance shape of Morrowind's own directions ("near", 21 of its 301 direction rows: 7%), and never more than twice
# where the set is small. Bethesda's givers place a thing by landmark and leg; a distance word is the exception.
SHAPE_CAP = 0.07
SHAPES = {
    "a <size> walk": r"\ba (good|fair|short|long|little|bit of a|good long) walk\b",
    "a <size> way": r"\ba (fair|long|short|little|good long|good) way\b",
    "not far": r"\bnot (so |too |very )?far\b",
    "near/nearby/close": r"(?<!go )(?<!come )(?<!goes )\b(near|nearby|close by|close to)\b",
    "just <dir> of": r"\bjust (north|south|east|west)",
    "far <dir>": r"\bfar (north|south|east|west|off)\b",
    "a few steps": r"\ba few (steps|paces|strides)\b",
    "a stone's throw": r"\bstone's throw\b",
    "a <time>'s walk": r"\b(hour|day|morning)'s (walk|ride)\b",
}


def served_near(a: str, b: str) -> str:
    """A travel route between the stops nearest a and b ('' when none)."""
    _, _, _, _, routes, _, _ = world()
    ap = {r["place_id"]: r["stop_place_id"] for r in jsonl("travel_approach")}
    sa, sb = ap.get(a, a), ap.get(b, b)
    hit = [md for f, t, md in routes if f == sa and t == sb]
    return f"{name(sa)} -> {name(sb)} by {hit[0]}" if hit else ""


def records(paths: list[str]) -> list[Path]:
    return [Path(p) for p in paths] if paths else sorted(VIEWS.glob("*/*.yaml"))


def load(p: Path) -> dict:
    from tools.argonia_world import quest_record
    return quest_record.load_yaml(p)


def predecessors(recs: dict[str, dict]) -> dict[tuple[str, int], str]:
    """Each stage's place before it: the place of the stage that leads to it (in its quest, or the stage of another
    quest that starts it)."""
    before = {}
    for qid, q in recs.items():
        st = {s["id"]: s for s in q.get("stages") or []}
        for s in st.values():
            for x in s.get("successors") or []:
                if x.get("to") in st:       # reached from several stages: from the one at its own place, where there is one
                    if s.get("place") == st[x["to"]].get("place"):
                        before[(qid, x["to"])] = s.get("place")
                    before.setdefault((qid, x["to"]), s.get("place"))
        sw = q.get("startWhen") or {}
        first = q.get("start") if q.get("start") is not None else min(st, default=None)
        for c in [sw] + list(sw.get("any") or []):
            qs = c.get("questStage") if isinstance(c, dict) else None
            if qs and qs[0] in recs and first is not None:
                prev = {s["id"]: s for s in recs[qs[0]].get("stages") or []}.get(qs[2])
                if prev:
                    before.setdefault((qid, first), prev.get("place"))
    return before


def sending(recs: dict[str, dict]):
    """Every stage that sends the player to another place: (quest id, stage, from, to)."""
    before = predecessors(recs)
    for qid, q in recs.items():
        for s in q.get("stages") or []:
            prev = before.get((qid, s["id"]))
            if s.get("sends") or (prev and s.get("place") and prev != s.get("place")
                                  and (s.get("ending") in (None, "none") and not str(s["id"]).startswith("9"))):
                yield qid, q, s, (s.get("sends") or {}).get("from", prev), (s.get("sends") or {}).get("to", s.get("place"))


# ------------------------------------------------------------------------------------------------- the bookkeeping

def check_sends(s: dict, code: str) -> list[str]:
    sd = s["sends"]
    places, out = world()[0], []
    if sd.get("from") not in places or sd.get("to") not in places:
        out.append(f"sends: from {sd.get('from')} / to {sd.get('to')}: not census places")
    if not (s.get("journalText") or "").strip():
        out.append("no journal entry")
    refs = sd.get("lines") or []
    if not refs and not sd.get("back"):
        out.append("sends: no `lines` name who tells the way (`back: true` only for a way the player came)")
    out += [f"line {r}: not written" for r in refs if line_text(r, code) is None]
    return out


def tells_faults(q: dict) -> list[str]:
    """Each ask-around topic (`tells: {to}`) and find-a-person topic (`tells: {person}`): open only while a stage sends
    the player there, and written."""
    code = q.get("code", q["id"])
    st = {s["id"]: s for s in q.get("stages") or []}
    sending_ = {n: (s.get("sends") or {}).get("to") for n, s in st.items()}   # a told stage echoes its sending stage
    sending_.update({n: sending_.get(s["told"]) for n, s in st.items() if s.get("told") in st})
    out = []
    for t in q.get("topics") or []:
        tl = t.get("tells")
        if not tl:
            continue
        where_ = f"{code} {t['id']} ({t.get('person')})"
        if "person" in tl:
            if not any(sending_.get(n) == tl.get("place") or n in open_for(q, tl["person"])
                       for n in t.get("stages") or []):
                out.append(f"{where_}: open at {t.get('stages')}, where no stage sends the player to {tl['person']}")
        else:
            bad = [n for n in t.get("stages") or [] if sending_.get(n) != tl.get("to")]
            if bad:
                out.append(f"{where_}: open at stage(s) {bad}, where no stage sends the player to {tl.get('to')}")
        if line_text(f"{t['id']}@{t['person']}", code) is None:
            out.append(f"{where_}: line not written")
    return out


def run_check(paths: list[str], quiet: bool = False) -> int:
    allrecs = {r["id"]: r for r in (load(p) for p in sorted(VIEWS.glob("*/*.yaml")))}
    want = {load(p)["id"] for p in records(paths)}
    late = set(json.loads(OWED.read_text(encoding="utf-8"))["quests"]) if OWED.exists() else set()
    bad = 0
    for qid, q, s, a, b in sending(allrecs):
        if qid not in want or qid in late:
            continue
        where_ = f"{q.get('code', qid)} stage {s['id']} ({a} -> {b})"
        if not s.get("sends"):
            if q.get("status") == "riddle" or s.get("riddle"):
                continue
            print(f"{where_}: sends the player on and carries no `sends` (directions)")
            bad += 1
            continue
        for x in check_sends(s, q.get("code", qid)):
            print(f"{where_}: {x}")
            bad += 1
    from tools.questform import journal_ways     # the journal records the way the lines tell
    for qid in sorted(want):
        for x in tells_faults(allrecs[qid]) + ([] if qid in late else journal_ways.faults(allrecs[qid])):
            print(x)
            bad += 1
    if not quiet:
        print(f"directions: {bad} fault(s) over {len(want)} record(s)")
    return 1 if bad else 0


def facts(a: str, b: str) -> dict:
    """What a writer and a reviewer walk the journey on: the ways there (tools/questform/routes.py), in sentences
    and leg by leg."""
    from tools.questform import routes as R
    got = R.plan(a, b)
    m, brg = straight(a, b)
    return {"from": name(a), "to": name(b), "straight_m": round(m), "bearing": round(brg),
            "ways": R.sentences(got), "plan": got}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("records", nargs="*")
    s = sub.add_parser("sends")
    s.add_argument("records", nargs="*")
    f = sub.add_parser("facts")
    f.add_argument("frm")
    f.add_argument("to")
    f.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return run_check(a.records)
    if a.cmd == "facts":
        got = facts(a.frm, a.to)
        print(json.dumps(got, indent=1) if a.json else "\n".join(got["ways"]))
        return 0
    allrecs = {r["id"]: r for r in (load(p) for p in sorted(VIEWS.glob("*/*.yaml")))}
    want = {load(p)["id"] for p in records(a.records)}
    for qid, q, st, x, y in sending(allrecs):
        if qid in want and x and y and x in world()[0] and y in world()[0]:
            m, brg = straight(x, y)
            r = road(x, y)
            print(f"{q.get('code')} {st['id']}: {name(x)} -> {name(y)} {m:.0f} m bearing {brg:.0f} "
                  f"road {'%.0f m' % r[0] if r else 'none'} sends={'yes' if st.get('sends') else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
