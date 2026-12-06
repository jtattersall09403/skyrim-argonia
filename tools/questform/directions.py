"""Directions in quests, checked on paper against the built world (docs/design/quest-form.md, "Directions").

A stage that sends the player to another place carries `sends`: where the player stands, where they go, the line
that tells the way, and one or more routes of legs (on foot by road, marsh or water; by boat, coach or rootworm).
The giver's line and the stage's journal entry say every claim of every route. This tool measures each claim against
the world's own tables (newworld/story/data/db: place positions, the road graph, the travel network, the signposts the
world's signposts stage plants) and reads the line and the journal for the words that make it.

    python3 -m tools.questform.directions check [record.yaml...]    every claim measured; exit 1 on any fault
    python3 -m tools.questform.directions sends [record.yaml...]    every sending stage: from, to, measured, status
    python3 -m tools.questform.directions facts FROM TO             the measured facts a writer tells a route from

A record's `sends`, on a stage:

    sends:
      from: jal-veesa                   # where the player stands when told (a census place id)
      to: outpost-m6-m66                # where they go
      line: topic.mn03-where            # the topic that tells it (`<code>:<topic>` for another record's)
      routes:                           # far (FAR_M or more) and the network serves it: a travel route and a foot route
      - - {by: foot, way: road, heading: south, distance: a fair walk, past: [farm-m6-m64]}
      - - {by: rootworm, to: helstrom}
        - {by: foot, way: marsh, to: outpost-x, heading: north, distance: a short walk}

A leg runs from the end of the one before (the first from `from`) to its `to` (the last leg's is the `sends.to`).
`way: road` needs a road joining its ends no more than a third longer than the straight line, `marsh` and `water` are
the straight line; `heading` is an eight-point word within HEADING_DEG of the measured bearing; `distance` is a
phrase of the distance table whose band holds the measured length; `past` names census places lying within PAST_M of
the leg. A boat, coach or rootworm leg is a route of the travel network. Every place name, heading, distance, past
landmark and service word appears in the journal entry and in the line. A road leg with no signpost naming its end
on the way is listed as a world patch owed (a sign), never a fault of the quest.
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
FAR_M = 1000.0          # a place this far (straight line) is far: the travel network's route is told too
ROAD_SLACK = 4 / 3      # a road leg is a road the whole way no more than a third longer than the straight line
HEADING_DEG = 30.0      # a told heading lies this close to the measured bearing
PAST_M = 250.0          # a landmark passed lies this close to the leg
LEAVE_M = 150.0         # a road's heading as it leaves: over this many metres
EDGE = 0.15             # a distance band's edges give this much either way
POINTS = {"north": 0, "north-east": 45, "east": 90, "south-east": 135, "south": 180, "south-west": 225,
          "west": 270, "north-west": 315}
# The distance table: how people say a length, by band (the bands of talk-write's routes, in metres walked).
BANDS = [(0, 60, ["just there", "close by", "a few steps", "in sight", "nearby"]),
         (60, 200, ["a short way", "a little way", "not far", "a short walk", "a stone's throw"]),
         (200, 600, ["a fair way", "a good walk", "some way", "a fair walk"]),
         (600, 2000, ["a long walk", "a long way", "a good long way"]),
         (2000, 1e9, ["far off", "a long journey"])]
SERVICE = {"boat": ("boat", "raft", "ship", "ferry"), "coach": ("coach", "cart", "carter"),
           "rootworm": ("rootworm",)}
WAY_WORDS = {"road": ("road", "track", "path"), "marsh": (), "water": ("water", "creek", "river", "swim", "channel")}


def jsonl(name: str) -> list[dict]:
    return [json.loads(x) for x in (DB / f"{name}.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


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


def band_ws(phrase: str) -> list[str] | None:
    return next((ws for _, _, ws in BANDS if phrase.lower() in ws), None)


def band_of(phrase: str) -> tuple[float, float] | None:
    return next(((lo, hi) for lo, hi, ws in BANDS if phrase.lower() in ws), None)


def in_band(m: float, phrase: str) -> bool:
    b = band_of(phrase)
    return bool(b) and b[0] * (1 - EDGE) <= m < b[1] * (1 + EDGE)


def say_band(m: float) -> str:
    return next(ws[0] for lo, hi, ws in BANDS if lo <= m < hi)


def off_leg(pid: str, a: str, b: str) -> float:
    """Metres from place pid to the straight leg a-b (the nearer end beyond either end)."""
    (px, py), (ax, ay), (bx, by) = where(pid), where(a), where(b)
    L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1.0
    t = max(0.0, min(1.0, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2))
    return math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)) / UPM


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


# ----------------------------------------------------------------------------------------------- one leg, measured

def leg_faults(leg: dict, a: str, b: str, owed: list[str], first: bool = True) -> tuple[list[str], list[str]]:
    """(faults, the words the line and journal must say) of one leg from a to b."""
    places, _, _, _, routes, _, _ = world()
    out, words = [], [called(b)]
    by = leg.get("by", "foot")
    if a not in places or b not in places:
        return [f"{a} -> {b}: not a census place (untestable)"], words
    m, brg = straight(a, b)
    if by in SERVICE:
        if (a, b, by) not in routes:
            served = sorted(f"{name(f)} -> {name(t)}" for f, t, md in routes if md == by and a in (f, t))
            out.append(f"{name(a)} -> {name(b)} by {by}: no such route of the travel network (from {name(a)} by "
                       f"{by}: {', '.join(served) or 'none'})")
        elif leg.get("fare") is not None and int(leg["fare"]) != routes[(a, b, by)]["fare"]:
            out.append(f"{name(a)} -> {name(b)} by {by}: fare {leg['fare']} told, {routes[(a, b, by)]['fare']} measured")
        words.append(SERVICE[by])
        return out, words
    if by != "foot":
        return [f"{name(a)} -> {name(b)}: '{by}' is not foot, boat, coach or rootworm"], words
    way = leg.get("way", "marsh")
    walked = m
    heads = heading_word(brg)
    if way == "road":
        r = road(a, b)
        if r is None:
            out.append(f"{name(a)} -> {name(b)} by road: no road joins them (straight {m:.0f} m, bearing {brg:.0f})")
        elif r[0] > m * ROAD_SLACK:
            out.append(f"{name(a)} -> {name(b)} by road: the road runs {r[0]:.0f} m against {m:.0f} m straight, more "
                       f"than a third longer")
        else:
            walked = r[0]
            heads = sorted(set(heads) | set(heading_word(leaving(r[1], r[2]))))   # "follow the road east": as it leaves
            if not signs_on(r[1], b, r[2]):
                owed.append(f"sign: no signpost names {name(b)} on the road from {name(a)} ({r[0]:.0f} m)")
        words.append(WAY_WORDS["road"])
    elif way == "water":
        words.append(WAY_WORDS["water"])
    elif way != "marsh":
        out.append(f"{name(a)} -> {name(b)}: way '{way}' is not road, marsh or water")
    h = leg.get("heading")
    if not h:
        out.append(f"{name(a)} -> {name(b)}: no heading (measured {brg:.0f} degrees: {' or '.join(heads)})")
    elif h not in heads:
        out.append(f"{name(a)} -> {name(b)}: heading '{h}' told, bearing {brg:.0f} measured ({' or '.join(heads)})")
    else:
        words.append(h)
    d = leg.get("distance")               # a distance word is the exception: Bethesda's givers place by landmark
    if d and not band_of(d):
        out.append(f"{name(a)} -> {name(b)}: distance '{d}' is not a phrase of the distance table")
    elif d and not in_band(walked, d):
        out.append(f"{name(a)} -> {name(b)}: '{d}' told, {walked:.0f} m measured ('{say_band(walked)}')")
    elif d:
        words.append(tuple(next(ws for lo, hi, ws in BANDS if ws is band_ws(d))))
    f, w = landmark_faults(leg, a, b, way, first)
    return out + f, words + w


WORDS = {   # what a line must say of a landmark of each kind (any one of them)
    "crossing": ("stream", "creek", "river", "water", "channel", "pool", "lake", "bay", "sea", "inlet", "ford",
                 "brook", "cut", "wade", "swim"),
    "bridge": ("bridge", "plank", "planks", "boards", "crossing"),
    "signpost": ("sign", "signpost", "post", "arm", "board"),
    "fork": ("fork", "forks", "split", "splits", "branch", "branches", "crossroads", "turn", "turning"),
    "rise": ("rise", "rises", "ridge", "climb", "slope", "hill", "higher", "up"),
    "drop": ("dip", "drop", "drops", "falls", "down", "lower", "slope", "hollow"),
}
SMALL = {"the", "from", "road", "path", "lane", "way", "with", "that", "into", "onto", "over", "camp's", "its", "own"}


def keyword(text: str) -> tuple[str, ...]:
    """The words of a landmark's name a teller would use: its longer words, the generic ones left out."""
    ws = [w.strip(",.'") for w in re.findall(r"[\w'-]+", text or "")]
    return tuple(w for w in ws if len(w) >= 4 and w.lower() not in SMALL) or tuple(ws[-1:])


def landmark_faults(leg: dict, a: str, b: str, way: str, first: bool) -> tuple[list[str], list[str]]:
    """The leg's `past` held to the walk as measured (tools/questform/routes.py): each landmark is met on this leg,
    they are told in the order met, the first leg says where it leaves, and a leg with things to meet names one.
    An entry is a landmark id of the walk (`water:`, `sign:`, `fork:`, `place:`, `ground:`, `way:`) or a drafted
    place id. A travel-stop leg is not walked."""
    from tools.questform import routes as R
    if R.water() is None:
        return [f"{name(a)} -> {name(b)}: the world's water raster is not built here (untestable)"], []
    w = R.walk(a, b, way)
    marks = {m["id"]: m for m in w["landmarks"]}
    order = [m["id"] for m in w["landmarks"]]
    out, words, at = [], [], -1
    for x in leg.get("past") or []:
        key = x if ":" in x else f"place:{x}"
        if key not in marks:
            got = ", ".join(f"{m['id']} ({m['says']})" for m in w["landmarks"][:-1]) or "nothing"
            out.append(f"{name(a)} -> {name(b)}: '{x}' is not met on this way (met, in order: {got})")
            continue
        if order.index(key) < at:
            out.append(f"{name(a)} -> {name(b)}: '{x}' is told out of order")
        at = max(at, order.index(key))
        m = marks[key]
        if m["kind"] == "place":
            words.append(called(key.split(":", 1)[1]))
        elif m["kind"] == "leave":
            words.append(keyword(m["says"].replace("leave by ", "")))
        elif m["kind"] in WORDS:
            words.append(WORDS[m["kind"]])
    told_ = {(x if ":" in x else f"place:{x}") for x in leg.get("past") or []}
    leave = next((m for m in w["landmarks"] if m["kind"] == "leave"), None)
    if first and leave and leave["id"] not in told_:
        out.append(f"{name(a)} -> {name(b)}: the way does not say where it leaves ({leave['id']}: {leave['says']})")
    between = [m for m in w["landmarks"] if m["kind"] not in ("leave", "arrive")]
    if between and not told_ & {m["id"] for m in between} and w["length_m"] > 150:
        out.append(f"{name(a)} -> {name(b)}: {w['length_m']} m with nothing named on the way (met: "
                   + "; ".join(f"{m['id']}: {m['says']}" for m in between) + ")")
    return out, words


# ----------------------------------------------------------------------------------------- a record's sending stages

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


def told(text: str, w) -> bool:
    return any(says(text, x) for x in w) if isinstance(w, tuple) else says(text, w)


def check_sends(s: dict, code: str, journal: str) -> tuple[list[str], list[str]]:
    sd = s["sends"]
    faults, owed = [], []
    places = world()[0]
    a0, end = sd.get("from"), sd.get("to")
    if a0 not in places or end not in places:
        return [f"sends: from {a0} / to {end}: not census places"], owed
    routes = sd.get("routes") or []
    if not routes:
        return ["sends: no route"], owed
    words: list = []
    m, _ = straight(a0, end)
    for i, legs in enumerate(routes):
        a = a0
        for j, leg in enumerate(legs):
            b = leg.get("to") or (end if j == len(legs) - 1 else None)
            if b is None:
                faults.append(f"route {i + 1} leg {j + 1}: no `to`")
                break
            f, w = leg_faults(leg, a, b, owed, j == 0)
            faults += [f"route {i + 1}: {x}" for x in f]
            words += w
            a = b
        if a != end:
            faults.append(f"route {i + 1} ends at {a}, not {end}")
    if m >= FAR_M:
        if not any(all(leg.get("by", "foot") == "foot" for leg in legs) for legs in routes) and not sd.get("why"):
            faults.append(f"far ({m:.0f} m): no route on foot, and no `why` for a travel route alone")
        kinds = {leg.get("by", "foot") for legs in routes for leg in legs}
        if not kinds & set(SERVICE) and (net := served_near(a0, end)):
            faults.append(f"far ({m:.0f} m): the travel network serves it ({net}) and no route says so")
    texts = {} if journal is None else {"journal": journal}
    refs = sd.get("lines") or []
    if not refs and not sd.get("back"):
        faults.append("sends: no `lines` name who tells the way (`back: true` only for a way the player came)")
    got = [(r, line_text(r, code)) for r in refs]
    faults += [f"line {r}: not written" for r, t in got if t is None]
    if refs:
        texts["lines"] = " ".join(t for _, t in got if t)
    for k, t in texts.items():
        miss = [x if isinstance(x, str) else "/".join(x) for x in dict.fromkeys(words) if x and not told(t, x)]
        if miss:
            faults.append(f"the {k} do{'es' if k == 'journal' else ''} not say: {', '.join(miss)}")
    return faults, owed


def tells_faults(q: dict) -> tuple[list[str], list[str]]:
    """Each ask-around topic (a topic with `tells`: blocks.md "Ask around"): its way from where its speaker lives,
    measured and said in its line, and open only while a stage sends the player to that place."""
    code = q.get("code", q["id"])
    home = {}
    for pl in q.get("placements") or []:
        fk = (pl.get("formKey") or "").partition(":")[0]
        home[pl.get("ref")] = fk if fk in world()[0] else (pl.get("anchor") or {}).get("place")
    st = {s["id"]: s for s in q.get("stages") or []}
    sending = {n: (s.get("sends") or {}).get("to") for n, s in st.items()}   # a told stage echoes its sending stage
    sending.update({n: sending.get(s["told"]) for n, s in st.items() if s.get("told") in st})
    faults, owed = [], []
    for t in q.get("topics") or []:
        tl = t.get("tells")
        if not tl:
            continue
        where = f"{code} {t['id']} ({t.get('person')})"
        frm, dest = home.get(t.get("person")), tl.get("to")
        bad = [n for n in t.get("stages") or [] if sending.get(n) != dest]
        if bad:
            faults.append(f"{where}: open at stage(s) {bad}, where no stage sends the player to {dest}")
        if frm not in world()[0] or dest not in world()[0]:
            faults.append(f"{where}: from {frm} / to {dest}: not census places")
            continue
        sd = {"from": frm, "to": dest, "routes": tl.get("routes") or [], "lines": [f"{t['id']}@{t['person']}"]}
        if frm == dest:
            sd["routes"] = []
        f, o = check_sends({"sends": sd}, code, None) if sd["routes"] else ([], [])
        faults += [f"{where}: {x}" for x in f if not x.startswith("the journal")]
        owed += o
    return faults, owed


def route_words(sd: dict) -> str:
    """A `sends` as a writer's brief: each route, each leg in order, in the words the check reads."""
    out = []
    for legs in sd.get("routes") or []:
        a, said = sd["from"], []
        for j, leg in enumerate(legs):
            b = leg.get("to") or sd["to"]
            if leg.get("by", "foot") in SERVICE:
                said.append(f"by {leg['by']} from {name(a)} to {name(b)}"
                            + (f" ({leg['fare']} gold)" if leg.get("fare") is not None else ""))
            else:
                bits = [f"on foot by the {leg.get('way', 'marsh')}", leg.get("heading"), leg.get("distance")]
                bits += [f"past {name(x)}" for x in leg.get("past") or []]
                said.append(", ".join(x for x in bits if x) + f", to {name(b)}")
            a = b
        out.append("; then ".join(said))
    return " | or: ".join(out)


def said_elsewhere(q: dict, before: dict | None = None) -> list[str]:
    """Every sentence of the record's written lines and journal entries that names one other place with a phrase of
    the distance table: the phrase, and any compass word with it, against the way from where its speaker stands (a
    journal entry: where the player stands when it is written, the stage's place before it) or from the place it
    names with "of"."""
    code = q.get("code", q["id"]).lower()
    p = LINES / f"{code}.json"
    places = world()[0]
    said: list[tuple[str, str, str]] = []      # (where it is said, who stands where, the text)
    for s in q.get("stages") or []:
        here = (before or {}).get((q["id"], s["id"])) or s.get("place")
        if s.get("journalText") and here in places:
            said.append((f"journal {s['id']}", here, s["journalText"]))
    home = {}
    for pl in q.get("placements") or []:
        anc = pl.get("anchor") or {}
        if pl.get("ref") and anc.get("place") in places:
            home[pl["ref"]] = anc["place"]
    for c in q.get("cast") or []:
        h = (c.get("persona") or {}).get("home")
        if h in places:
            home.setdefault(c["id"], h)
    names = sorted(((v["name"], k) for k, v in places.items() if v.get("name")), key=lambda x: -len(x[0]))
    phrases = [w for _, _, ws in BANDS for w in ws]
    out = []
    for topic, t in (json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}).items():
        if home.get(t.get("speaker")):
            said += [(topic, home[t["speaker"]], " ".join(i.get("lines") or [])) for i in t.get("infos") or []]
    for topic, here, text in said:
        if True:
            for sent in re.split(r"(?<=[.!?])\s+", text):
                said = [w for w in phrases if says(sent, w) and not re.search(
                    rf"{re.escape(w)}\s+(?:on\s+)?(?:past|beyond|further)", sent, re.I)]
                if not said:
                    continue
                named = [k for n, k in names if says(sent, n) and k != here]
                if len(named) != 1:
                    continue
                to = named[0]
                rel = re.search(r"\bof (?:the )?([A-Z][\w' -]+)", sent)
                frm = next((k for n, k in names if rel and rel.group(1).startswith(n)), here)
                if frm == to:
                    continue
                m, brg = straight(frm, to)
                r = road(frm, to)
                lens = [m] + ([r[0]] if r else [])
                heads = set(heading_word(brg)) | (set(heading_word(leaving(r[1], r[2]))) if r else set())
                for w in said:
                    if not any(in_band(x, w) for x in lens):
                        out.append(f"{topic}: '{w}' of {name(frm)} -> {name(to)}, {min(lens):.0f} m measured "
                                   f"('{say_band(min(lens))}')")
                for w in POINTS:
                    if says(sent, w) and w not in heads:
                        out.append(f"{topic}: '{w}' of {name(frm)} -> {name(to)}, bearing {brg:.0f} measured "
                                   f"({' or '.join(sorted(heads))})")
    return out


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
                if x.get("to") in st:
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


def run_check(paths: list[str], quiet: bool = False) -> int:
    allrecs = {r["id"]: r for r in (load(p) for p in sorted(VIEWS.glob("*/*.yaml")))}
    want = {load(p)["id"] for p in records(paths)}
    bad = 0
    owed_all = []
    before = predecessors(allrecs)
    late = set(json.loads(OWED.read_text(encoding="utf-8"))["quests"]) if OWED.exists() else set()
    for qid, q, s, a, b in sending(allrecs):
        if qid not in want:
            continue
        where_ = f"{q.get('code', qid)} stage {s['id']} ({a} -> {b})"
        if not s.get("sends"):
            if q.get("status") == "riddle" or s.get("riddle"):
                continue
            if qid in late:
                print(f"{where_}: directions owed (written before the rule; {OWED.name})")
                continue
            bad += 1
            print(f"{where_}: sends the player on and carries no `sends` (directions)")
            continue
        f, owed = check_sends(s, q.get("code", qid), s.get("journalText") or "")
        owed_all += owed
        for x in f:
            print(f"{where_}: {x}")
        bad += len(f)
    for qid in sorted(want):
        f, o = tells_faults(allrecs[qid])
        for x in f:
            print(x)
        bad += len(f)
        owed_all += o
    for qid in sorted(want - late):
        for x in said_elsewhere(allrecs[qid], before):
            print(f"{allrecs[qid].get('code', qid)} said elsewhere: {x}")
            bad += 1
    for o in dict.fromkeys(owed_all):
        print(f"world patch owed: {o}")
    if not quiet:
        print(f"directions: {bad} fault(s), {len(set(owed_all))} sign(s) owed over {len(want)} record(s)")
    return 1 if bad else 0


def facts(a: str, b: str) -> dict:
    m, brg = straight(a, b)
    r = road(a, b)
    out = {"from": name(a), "to": name(b), "straight_m": round(m), "bearing": round(brg),
           "heading": heading_word(brg), "say": say_band(m)}
    if r:
        out["road_m"] = round(r[0])
        out["road_say"] = say_band(r[0])
        out["road_ok"] = r[0] <= m * ROAD_SLACK
        out["signs"] = signs_on(r[1], b, r[2])
    places = world()[0]
    out["past"] = sorted((p, places[p]["name"], round(off_leg(p, a, b))) for p in places
                         if p not in (a, b) and off_leg(p, a, b) <= PAST_M
                         and 0 < _along(p, a, b) < 1)
    out["network"] = served_near(a, b)
    return out


def _along(p: str, a: str, b: str) -> float:
    (px, py), (ax, ay), (bx, by) = where(p), where(a), where(b)
    return ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / (((bx - ax) ** 2 + (by - ay) ** 2) or 1.0)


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
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return run_check(a.records)
    if a.cmd == "facts":
        print(json.dumps(facts(a.frm, a.to), indent=1))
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
