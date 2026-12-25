"""How people live in a place (docs/research/skyrim/town-life.md rules 28 to 34 and 41): the checks a draft must pass, the
tool that gives each person a day of their own and a spot of their own, and the hand work it proposes.

    python -m tools.places.life check <place>...     faults by rule, on the committed place files
    python -m tools.places.life apply <place>...     own days (rule 31, 32) and spread targets, written to people.jsonl
    python -m tools.places.life handwork <place>...  what a place agent must judge by eye (markers, seats, beds)

The tool measures, applies only what needs no hand's judgement (hours and which of the place's existing spots a
person uses), and proposes the rest. It never moves, adds or removes a placed thing.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

from tools.places.draft import people as dpeople

PLACES = Path(__file__).resolve().parents[2] / "newworld" / "places"

# Rule 28: the most people Skyrim's places of a kind hold (people-in-places.md section 2); a city counts residents.
KIND_MAX = {"outpost": 11, "camp": 11, "tribal-camp": 12, "outlaw-camp": 12, "fort": 36, "farm": 5, "homestead": 5,
            "landing": 5, "mill": 5, "mine": 8, "hamlet": 9, "village": 9, "town": 20, "hold-capital": 44, "city": 100}
OVER = 1.25
SYNC_SHARE = 0.4            # rule 31: no more than 40% of a place's people share one rest (start, length)
FLOOR_IDLE, FLOOR_SEAT = 1.5, 3.0   # rule 33, per resident; a fault below half
TRADE_ROLES = {"merchant", "smith", "apothecary", "fence", "spell-trader", "trainer"}
BEDROLL = re.compile(r"bedroll", re.I)
TENT = re.compile(r"^(?!.*(walkway|platform|bridge|dock|stair|ramp)).*(tent|leanto|lean-to|hut|shack|yurt|house)", re.I)
SACRED_REACH = 700.0      # 10 m: a bedroll this near a Hist, shrine or altar, with no shelter nearer, lies beside it
FIRE = re.compile(r"campfire|firepit|fire(?!wood)|spit|brazier|cookingpot", re.I)
SACRED = re.compile(r"hist|shrine|altar|wayshrine", re.I)
LOOSE = ("MiscItem", "MISC", "Ingestible", "ALCH", "Ingredient", "INGR", "Weapon", "WEAP", "Book", "BOOK")
SEAT = re.compile(r"chair|bench|stool|throne|seat|sit|lean", re.I)
WORK = re.compile(r"workbench|crafting", re.I)      # a smith's or alchemist's bench is work furniture, never a seat
PATROL = re.compile(r"patrol", re.I)
# Rule 33: an idle marker plays an animation aimed at a thing; with no such thing drawn within reach it is played at
# nothing (a person warming their hands with their arms out over bare ground). (marker edid, the thing, reach)
NEEDS = [(re.compile(r"warmhands", re.I), FIRE, 260.0, "a fire, spit or brazier"),
         (re.compile(r"browse", re.I), re.compile(r"stall|counter|table|shelf|market|cart|display|crate|barrel", re.I), 200.0,
          "a stall, counter, table, display case or a shop's crate or barrel of goods"),
         (re.compile(r"woodchop|choppingmarker", re.I), re.compile(r"chopping|woodpile|block", re.I), 150.0, "a chopping block"),
         (re.compile(r"lean(?!.*counter)|wall", re.I), re.compile(r"wall|house|hut|building|tent|fence|post", re.I), 150.0, "a wall")]


def place_kind(place_id: str) -> tuple[str | None, int | None]:
    from tools.argonia_world import db
    w = db.open("newworld")
    for r in w.rows("place"):
        r = r if isinstance(r, dict) else dict(vars(r))
        if r.get("id") == place_id:
            return r.get("place_kind_id"), r.get("population")
    return None, None


def load(place_id: str, places: Path = PLACES, bases: dict | None = None) -> dict:
    """The place's files as the checks read them: people, every ref with its space, and the bases of their pieces."""
    pdir = places / place_id
    place = json.loads((pdir / "place.json").read_text())
    folk = [json.loads(ln) for ln in (pdir / "people.jsonl").read_text().splitlines() if ln.strip()]
    refs = []
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        rows = [json.loads(ln) for ln in f.read_text().splitlines() if ln.strip()]
        rows = _composed(place, f.parent, rows)
        for r in rows:
            r.setdefault("space", f.parent.name)
            refs.append(r)
    from tools.places.draft import io
    if bases is None:
        bases = {}
        try:
            bases = io.place_bases(io.load(f"src.{place['source_id']}"), io.load(f"ground.{place_id}"), place)
        except (OSError, KeyError, ValueError, AttributeError):   # no bundle on this machine: the catalogue alone
            pass
    bases = {**io.catalogue_bases({r["base"] for r in refs if r.get("base")} - set(bases)), **bases}
    return {"id": place_id, "dir": pdir, "place": place, "folk": folk, "refs": refs, "bases": bases}


def _composed(place: dict, sdir: Path, rows: list[dict]) -> list[dict]:
    """A room copied from a source cell (`copy_of` in its space.json) as the build composes it: the source cell's own
    refs with our rows over them (draft_bundle.copy_space), so a copied room's carried beds, seats and markers count.
    The rows alone when the source's bundle is not on this machine."""
    info = json.loads((sdir / "space.json").read_text()) if (sdir / "space.json").exists() else {}
    if not info.get("copy_of") or not place.get("source_id"):
        return rows
    from tools.places import draft_bundle
    try:
        return draft_bundle.copy_space(info, rows, draft_bundle.read_bundles() / f"src.{place['source_id']}")
    except (OSError, KeyError, ValueError):
        return rows


def _live(refs):
    return [r for r in refs if r.get("base") and not r.get("removed") and not r.get("disabled")]


def edid(P: dict, r: dict) -> str:
    return str((P["bases"].get(r.get("base")) or {}).get("edid") or "")


def btype(P: dict, r: dict) -> str:
    return str((P["bases"].get(r.get("base")) or {}).get("type") or "")


def is_idle(P, r) -> bool:
    return btype(P, r) in ("IdleMarker", "IDLM") and not PATROL.search(edid(P, r))


def is_seat(P, r) -> bool:
    e = edid(P, r)
    return btype(P, r) in ("Furniture", "FURN") and bool(SEAT.search(e)) and "bed" not in e.lower() and not WORK.search(e)


def is_bedroll(P, r) -> bool:
    return BEDROLL.search(edid(P, r)) is not None


def _xy(r):
    return (float(r["pos"][0]), float(r["pos"][1]))


# ---------------------------------------------------------------- checks, one per rule
def count_faults(P: dict, kind: str | None) -> tuple[list[str], list[str]]:
    """Rule 28. (faults, warnings)."""
    mx = KIND_MAX.get(kind or "")
    if mx is None:
        return [], []
    folk = P["folk"]
    n = len([p for p in folk if p.get("role") != "guard"]) if kind == "city" else len(folk)
    why = (((P["place"].get("draft") or {}).get("plan") or {}).get("people") or {}).get("why")
    if n > mx * OVER and not why:
        return [f"R28 people: {n} for a place of kind {kind} (Skyrim's most {mx}; a story reason goes in draft.plan.people.why)"], []
    if n > mx:
        return [], [f"R28 people: {n} for a place of kind {kind}, above Skyrim's most of {mx}"]
    return [], []


def clock_faults(P: dict) -> list[str]:
    """A day covers each of its 24 hours once: two stops at one hour leave the game to pick (its first package wins, so
    a sleeper never leaves the later stop), and an hour with none leaves the person standing where they were."""
    out = []
    for p in P["folk"]:
        day = p.get("routine") or []
        if not day:
            continue
        n = Counter((int(s["start"]) + h) % 24 for s in day for h in range(int(s["hours"])))
        twice, none = [h for h in range(24) if n[h] > 1], [h for h in range(24) if not n[h]]
        if twice or none:
            out.append(f"R31 clock: {p['name']} has " + " and ".join(
                ([f"two stops at {', '.join(f'{h}:00' for h in twice)}"] if twice else [])
                + ([f"no stop at {', '.join(f'{h}:00' for h in none)}"] if none else [])))
    return out


def sync_faults(P: dict) -> list[str]:
    """Rule 31: no more than 40% of the place's sleepers (a shared bed counted once) share one rest (start, length)."""
    seen = {}
    for p in P["folk"]:
        s = next((s for s in p.get("routine") or [] if s.get("kind") == "sleep"), None)
        if s:
            seen[dpeople.day_key(p)] = (s["start"], s["hours"])
    if len(seen) < 3:
        return []
    (pair, k), = Counter(seen.values()).most_common(1)
    if k > max(2, SYNC_SHARE * len(seen)):
        return [f"R31 days: {k} of {len(seen)} sleepers rest from {pair[0]}:00 for {pair[1]} h (at most "
                f"{SYNC_SHARE:.0%})"]
    return []


BODY = 40.0      # two people whose spots are nearer than a body's width stand inside each other
STAY = ("work", "wander", "eat", "sandbox", "visit")   # stops a person keeps to; a patrol or a walk moves along its way
ROAM = 512       # a stop this wide is a wander over ground, never one point
BENCH = re.compile(r"bench(?!.*work)", re.I)   # a bench seats two or more; every other piece seats one body


def spot_faults(P: dict) -> list[str]:
    """Rule 41: two people keeping to a stop away from home in one room, or at one spot outdoors, at the same hour each have a spot of
    their own: never the same marker or furniture (a piece seats one body; a bench seats two), never both only the room, never spots within
    a body's width; the game sets people on a stop's one point and two on one point stand inside each other."""
    refs = {r.get("id"): r for r in P.get("refs") or []}
    bad, seen = [], set()
    for h in range(24):
        here = {}
        for p in P["folk"]:
            st = dpeople.stop_at(p, h)
            at = (st or {}).get("at") or {}
            sp = at.get("space")
            home = p.get("home")
            home = home.get("space") if isinstance(home, dict) else home
            if not st or not sp or st.get("kind") not in STAY or (at.get("radius") or 0) >= ROAM:
                continue
            ref = at.get("ref")
            pos = at.get("pos") or ((refs.get(ref) or {}).get("pos") if ref else None)
            here.setdefault(sp, []).append((p, ref, pos, sp == home))
        for sp, ps in here.items():
            for i in range(len(ps)):
                for j in range(i + 1, len(ps)):
                    (a, ra, pa, ha), (b, rb, pb, hb) = ps[i], ps[j]
                    why = None
                    if ra and ra == rb:
                        why = None if BENCH.search(edid(P, refs.get(ra) or {})) else f"share {ra}"
                    elif sp != "exterior" and not (ha and hb) and not ra and not pa and not rb and not pb:
                        why = "have only the room, no spot of their own"
                    elif pa and pb and ((pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2) ** 0.5 < BODY:
                        why = f"stand within {BODY:.0f} of each other"
                    key = (a.get("id"), b.get("id"), sp)
                    if why and key not in seen:
                        seen.add(key)
                        bad.append(f"R41 spot: {a.get('name')} and {b.get('name')} in {sp} at {h}:00 {why}: they "
                                   f"stand inside each other; give each a spot of their own")
    return bad


SPOTS_OWED = "spots_owed.jsonl"   # {key: "<name>|<name>|<space>", by, why}: a rule-41 finding owed to the place's agent


def spot_key(line: str) -> str:
    m = re.match(r"R41 spot: (.+?) and (.+?) in (\S+) at ", line)
    return "|".join(sorted(m.group(1, 2)) + [m.group(3)]) if m else line


def owed_spots(P: dict, found: list[str]) -> tuple[list[str], list[str]]:
    """Rule 41's findings split by the place's spots_owed.jsonl: an owed one is a warning, the rest fail, and an owed
    row that names no finding now fails as stale."""
    f = Path(P.get("dir") or "") / SPOTS_OWED
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if P.get("dir") and f.exists() else []
    owed = {r["key"] for r in rows}
    keys = {spot_key(x) for x in found}
    from tools.places import owedlist
    return ([x for x in found if spot_key(x) not in owed] + owedlist.stale(P["id"], SPOTS_OWED, sorted(owed - keys)),
            [f"owed: {x}" for x in found if spot_key(x) in owed])


def shop_faults(P: dict) -> list[str]:
    """Rule 34: every keeper with a shop room is in it for every hour of the trade's posted hours."""
    bad = []
    o, c = dpeople.SERVICE_HOURS
    for p in P["folk"]:
        if p.get("role") not in TRADE_ROLES or not p.get("services"):
            continue
        room = dpeople.shop_room(p)
        if not room:
            continue
        win = [(a, b) for a, b, at in dpeople.work_windows(p) if at.get("space") == room] or [(o, c)]
        out = [h for a, b in win for h in range(a, b)
               if ((dpeople.stop_at(p, h % 24) or {}).get("at") or {}).get("space") != room]
        if out:
            bad.append(f"R34 shop: {p.get('name')} ({p['role']}) is out of {room} at {out[0]}:00"
                       f"{' to ' + str(out[-1] + 1) + ':00' if len(out) > 1 else ''}; the shop is locked then")
    return bad


def target_faults(P: dict, cap: int = dpeople.TARGET_CAP) -> list[str]:
    """Rule 32: no more than `cap` people share one outdoor wander target."""
    use: dict = {}
    for p in P["folk"]:
        for s in p.get("routine") or []:
            k = dpeople.target_key(s.get("at")) if s.get("kind") == "wander" else None
            if k:
                use.setdefault(k, set()).add(p["id"])
    return [f"R32 targets: {len(v)} people wander at one spot {k[1] if k[0] == 'ref' else k[1:]}"
            for k, v in use.items() if len(v) > cap]


ROLL_ROOMS = re.compile(r"ship|boat|barge|dock|safe ?house|barracks|longhouse|tent|cave", re.I)
CAMP_KINDS = {"outpost", "camp", "tribal-camp", "outlaw-camp", "fort", "mine", "shipwreck"}


def bed_faults(P: dict, kind: str | None = None) -> list[str]:
    """Rule 29: no bedroll in a house: an interior of a town or city (a camp's huts and tents sleep on bedrolls) that is
    not a ship, barracks, longhouse or safe house, and whose sleepers are not all guards."""
    by_space = Counter(r["space"] for r in _live(P["refs"]) if r["space"] != "exterior" and is_bedroll(P, r))
    guards: dict = {}
    for p in P["folk"]:
        sp = (p.get("bed") or {}).get("space") if isinstance(p.get("bed"), dict) else None
        if sp:
            guards.setdefault(sp, set()).add(p.get("role") == "guard")
    if kind in CAMP_KINDS:
        return []
    return [f"R29 beds: {n} bedroll(s) in the house {sp}: a house sleeps in beds" for sp, n in sorted(by_space.items())
            if guards.get(sp) != {True} and not ROLL_ROOMS.search(sp)]


def bedroll_faults(P: dict, reach: float = 1500.0) -> list[str]:
    """Rule 30: a bedroll outdoors whose nearest of tent or hut, fire, and sacred thing is the sacred thing."""
    live = [r for r in _live(P["refs"]) if r["space"] == "exterior" and r.get("pos")]
    live = [r for r in live if btype(P, r) not in ("Light", "LIGH")]     # a light alone is no fire
    live = [r for r in live if is_bedroll(P, r) or btype(P, r) not in LOOSE]     # a sap fish on the gutting stone is no Hist
    near = [(r, "sacred" if SACRED.search(edid(P, r)) else "fire" if FIRE.search(edid(P, r))
             else "shelter" if TENT.search(edid(P, r)) else None) for r in live]
    near = [(r, k) for r, k in near if k]
    bad = []
    for b in live:
        if not is_bedroll(P, b) or "Owing" in str(b.get("why") or ""):     # the Owing's mat is its sentence's, where that is served
            continue
        d = sorted(((math.dist(_xy(b), _xy(r)), k, r) for r, k in near if r is not b), key=lambda t: t[0])
        d = [t for t in d if t[0] <= reach]
        if d and d[0][1] == "sacred" and d[0][0] <= SACRED_REACH:
            bad.append(f"R30 bedroll {b['id']} at {[round(v) for v in b['pos'][:2]]}: nearest is "
                       f"{edid(P, d[0][2])} ({d[0][0] / 70:.0f} m); it goes against a hut or tent")
    return bad


def marker_faults(P: dict) -> list[str]:
    """Rule 33: an idle marker that plays at a thing has that thing drawn within reach in its own space."""
    live = _live(P["refs"])
    bad = []
    for m in live:
        if not is_idle(P, m) or not m.get("pos"):
            continue
        for pat, thing, reach, words in NEEDS:
            if not pat.search(edid(P, m)):
                continue
            ok = any(r is not m and r["space"] == m["space"] and r.get("pos") and thing.search(edid(P, r))
                     and not is_idle(P, r) and btype(P, r) not in ("Light", "LIGH") and math.dist(_xy(m), _xy(r)) <= reach for r in live)
            if not ok:
                bad.append(f"R33 marker {m['id']} ({edid(P, m)}) at {[round(v) for v in m['pos'][:2]]} has nothing it plays at "
                           f"({words}) within {reach / 70:.1f} m: a person there acts at nothing")
            break
    return bad


def floor_faults(P: dict) -> list[str]:
    """Rule 33: idle markers and seats per resident (guards apart) at least half the floor."""
    n = len([p for p in P["folk"] if p.get("role") != "guard"])
    if not n:
        return []
    live = _live(P["refs"])
    idles = sum(1 for r in live if is_idle(P, r))
    seats = sum(2 if "bench" in edid(P, r).lower() else 1 for r in live if is_seat(P, r))
    bad = []
    if idles < FLOOR_IDLE * n / 2:
        bad.append(f"R33 idle markers: {idles} for {n} people (floor {FLOOR_IDLE * n:.0f}, fault below "
                   f"{FLOOR_IDLE * n / 2:.0f})")
    if seats < FLOOR_SEAT * n / 2:
        bad.append(f"R33 seats: {seats} for {n} people (floor {FLOOR_SEAT * n:.0f}, fault below "
                   f"{FLOOR_SEAT * n / 2:.0f})")
    return bad


SOUND_FLOOR = {"camp": 2, "tribal-camp": 2, "outlaw-camp": 2, "outpost": 2}   # point sounds; any other kind 3
SOUND_KINDS = {"hamlet", "village", "town", "hold-capital", "city", "landing", "mill", "farm", "homestead", "fort"} | set(SOUND_FLOOR)


def is_sound(P, r) -> bool:
    return btype(P, r) in ("SoundMarker", "SOUN")


def sound_warnings(P: dict, kind: str | None) -> list[str]:
    """Point sounds (Skyrim's own sound markers, placed refs): a camp two, a settlement three at the least (Skyrim's
    towns 3 to 54, its cities 13 to 72); fewer is a warning for the place's dressing."""
    if kind not in SOUND_KINDS:
        return []
    n, want = sum(1 for r in _live(P["refs"]) if is_sound(P, r)), SOUND_FLOOR.get(kind, 3)
    return [f"point sounds: {n} placed (at least {want} for a {kind})"] if n < want else []


def bedtime_warnings(P: dict) -> list[str]:
    """Rule 31: no more than a quarter of the place's sleepers lie down in one hour (people.rest_plan); a place whose
    days were set before the rule is warned until its people stage runs again."""
    starts = Counter(s["start"] for p in P["folk"] for s in p.get("routine") or [] if s.get("kind") == "sleep")
    n = sum(starts.values())
    if n < 10:
        return []
    h, k = starts.most_common(1)[0]
    limit = max(2, math.ceil(dpeople.REST_CAP * n))
    return [f"R31 bedtimes: {k} of {n} sleepers lie down at {h}:00 (at most {limit}); run the people stage"] \
        if k > limit else []


WALK = 240.0      # units a game minute a person walks (an NPC's walk, about 80 units a second, at timescale 20)
DETOUR = 1.3     # the way on foot over the straight line between two stops (measured on Helstrom's streets by reach)
LATE = 30.0      # game minutes a person may still be on the way to a duty when it is due
DUTY = re.compile(r"scene|hearing", re.I)        # beside every work stop: a scene they speak in, a hearing
SITTING = re.compile(r"assembly's sitting|hearing", re.I)   # a duty a player depends on, proved late by the walk: fails
NEAR = 600.0     # a stop this near the duty (a wait outside its door) is time already there


def stop_xy(P: dict, at: dict) -> tuple[float, float] | None:
    """Where a stop stands on the place's ground: its point or ref outdoors; for a room, its way in from the street
    (the room's door to its parent, up to the exterior)."""
    space = at.get("space", "exterior")
    by = P.setdefault("_by_id", {r["id"]: r for r in P["refs"] if r.get("pos")})
    seen = set()
    while space != "exterior":
        if space in seen:
            return None
        seen.add(space)
        sj = P["dir"] / "spaces" / space / "space.json"
        if not sj.exists():
            return None
        info = json.loads(sj.read_text())
        door = by.get(info.get("door_from") or "")
        if door is None:
            return None
        space = door.get("space", "exterior")
        if space == "exterior":
            return tuple(door["pos"][:2])
    if at.get("pos"):
        return tuple(at["pos"][:2])
    r = by.get(at.get("ref") or "")
    return tuple(r["pos"][:2]) if r else None


def day_walk_faults(P: dict) -> tuple[list[str], list[str]]:
    """A day whose next duty (a work stop, a sitting, a hearing, a scene the person speaks in) cannot be reached on
    foot by the time it is due: the walk from the stop before it, by its way in from the street, at WALK a game minute
    over DETOUR times the straight line, arrives more than LATE minutes after the duty starts. A late duty a player
    depends on fails (a service-giver's work, the assembly's sitting, a hearing: the walk of 2026-12-10 found three
    sellers 144 to 451 m from their stalls at 08:04); any other late stop (a labourer's work spot, a town scene) is a
    note."""
    out, notes = [], []
    for p in P["folk"]:
        stops = sorted(p.get("routine") or [], key=lambda s: s["start"])
        for i, s in enumerate(stops):
            duty = s.get("kind") == "work" or DUTY.search(s.get("why") or "")
            b = stop_xy(P, s.get("at") or {})
            if not duty or b is None:
                continue
            given, j = 0.0, i - 1                      # the hours just before it spent by it (a wait at its door)
            while j > i - len(stops) and (q := stop_xy(P, stops[j].get("at") or {})) is not None \
                    and math.dist(q, b) <= NEAR:
                given += stops[j]["hours"] * 60
                j -= 1
            prev = stops[j]
            a = stop_xy(P, prev.get("at") or {})
            if a is None:
                continue
            d = math.dist(a, b) * DETOUR
            need = d / WALK - given
            if need > LATE:
                post = p.get("work") or {}                 # their trading place: the post a buyer comes to
                serves = bool(p.get("services")) and s.get("kind") == "work" and (s.get("at") or {}).get("space", "exterior") \
                    == post.get("space", "exterior") and (post.get("space", "exterior") != "exterior" or stop_xy(P, post) is None
                                                          or math.dist(stop_xy(P, post), b) <= NEAR)
                (out if serves or (s.get("kind") == "work" and SITTING.search(s.get("why") or "")) else notes).append(
                    f"day {p.get('name') or p['id']}: {prev['start']}:00 {prev.get('kind')} to {s['start']}:00 "
                           f"{s.get('kind')} ({(s.get('why') or (s.get('at') or {}).get('space') or '')[:50]}) is "
                           f"{d:.0f} units on foot, {need:.0f} game minutes, arriving {need:.0f} minutes after it is due "
                           f"(at most {LATE:.0f}): set the stop before it beside it, or start the walk an hour early")
    return out, notes


def faults(P: dict, kind: str | None = None) -> tuple[list[str], list[str]]:
    """Every rule's faults for one place, and the warnings."""
    f, w = count_faults(P, kind)
    f += clock_faults(P) + sync_faults(P) + shop_faults(P) + target_faults(P) + bed_faults(P, kind) \
        + bedroll_faults(P) + marker_faults(P) + floor_faults(P)
    df, dn = day_walk_faults(P)
    sf, sw = owed_spots(P, spot_faults(P))
    return f + df + sf, w + dn + sw + sound_warnings(P, kind) + bedtime_warnings(P)


# ---------------------------------------------------------------- the tool
def spots(P: dict) -> list[dict]:
    """The place's own outdoor spots a person can spend the day at: its idle markers (each with its thing drawn),
    seats, work stations and fires, inside its footprint, then its public spots."""
    bad_markers = {f.split()[2] for f in marker_faults(P)}
    ext = [r for r in _live(P["refs"]) if r["space"] == "exterior" and r.get("pos")]
    centre, radius, _ = dpeople.footprint(P["place"], ext)
    out = []
    for r in ext:
        if math.dist(_xy(r), centre) > radius or r["id"] in bad_markers:
            continue
        e = edid(P, r)
        if is_idle(P, r) or is_seat(P, r) or (btype(P, r) in ("Furniture", "FURN") and re.search(
                r"crafting|cooking|tanning|chopping|workbench|anvil|forge|grind|alchemy", e, re.I)):
            out.append({"space": "exterior", "ref": r["id"], "radius": 256})
    pub, _ = dpeople.public_spots(P["place"], ext)
    return out + [s for s in pub if s not in out]


def apply(P: dict) -> dict:
    """Own days and spread targets, on people.jsonl: hours and the choice among existing spots only."""
    retimed = dpeople.stagger(P["folk"])
    moved = dpeople.spread(P["folk"], spots(P))
    path = P["dir"] / "people.jsonl"
    path.write_text("".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) + "\n" for p in P["folk"]))
    return {"retimed": len(retimed), "moved": len(moved)}


GROUND_REACH = 48.0   # a fire one warms one's hands at: its mesh comes down to within this of the ground


def at_ground(P: dict, r: dict) -> bool:
    """A fire within reach of the ground: its posed mesh's lowest point at most GROUND_REACH over the ground under it
    (a flame in a lantern on a post is not). A fire with no mesh is none; without the place's ground, every fire is."""
    from tools.places import shape, xform
    model = (P["bases"].get(r["base"]) or {}).get("model")
    if not model:
        return False
    if "ground" not in P:
        try:
            from tools.places.draft import io
            P["ground"] = io.load(f"ground.{P['id']}").ground.height
        except (OSError, KeyError, ValueError):
            P["ground"] = None
    g = P["ground"](*r["pos"][:2]) if P["ground"] else None
    if g is None:
        return True
    low = shape.posed({"model": model, "m": xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale") or 1)}).low()
    return low - g <= GROUND_REACH


def handwork(P: dict, kind: str | None) -> list[str]:
    """What a place agent judges by eye: the faults the tool cannot mend, each with where to look, and the marker
    and seat spots it proposes (by every fire, stall and jetty), never placed by the tool."""
    out = []
    f, w = faults(P, kind)
    for x in f + w:
        if x.startswith(("R31", "R32 targets", "R34 shop")):
            continue
        out.append(x)
    live = [r for r in _live(P["refs"]) if r["space"] == "exterior" and r.get("pos")
            and btype(P, r) not in ("Light", "LIGH")]          # a light is no fire to warm hands at
    idles = [r for r in live if is_idle(P, r)]
    docks: list = []                                            # one look-far spot per jetty, not per plank
    for r in live:
        if re.search(r"dock|jetty|pier", edid(P, r), re.I) and any(math.dist(_xy(r), _xy(d)) < 2000 for d in docks):
            continue
        if re.search(r"dock|jetty|pier", edid(P, r), re.I):
            docks.append(r)
        e = edid(P, r)
        if FIRE.search(e) and not is_idle(P, r) and at_ground(P, r) and not any(
                re.search("warmhands", edid(P, m), re.I) and math.dist(_xy(m), _xy(r)) <= 260 for m in idles):
            out.append(f"propose: a WarmHandsIdleMarker and a seat by {e} {r['id']} at {[round(v) for v in r['pos'][:2]]}")
        if re.search(r"stall|counter|market", e, re.I) and not any(
                re.search("browse", edid(P, m), re.I) and math.dist(_xy(m), _xy(r)) <= 200 for m in idles):
            out.append(f"propose: a BrowseIdleMarker at the {e} {r['id']} at {[round(v) for v in r['pos'][:2]]}")
        if r in docks and not any(
                re.search("lookfar", edid(P, m), re.I) and math.dist(_xy(m), _xy(r)) <= 600 for m in idles):
            out.append(f"propose: a LookFarMarker at the end of {e} {r['id']} at {[round(v) for v in r['pos'][:2]]}")
    return list(dict.fromkeys(out))


def split_accepted(found: list[str], place_dir) -> tuple[list[str], list[str]]:
    """(failures, accepted) of this rule set's findings: place.json `draft.accepted_checks` rows of check `life`, each
    naming every id or room its finding names and saying in a sentence what was seen (a room's promised guest mat),
    as the build check's accepted rows; a row that names no finding now is a failure (the list must not rot)."""
    from tools.places import check as build_check
    rows = [a for a in build_check.accepted_checks({"place_dir": place_dir}) if a.get("check") == "life"]
    fails, acc = list(found), []
    for r in rows:
        ids, why = [str(i) for i in (r.get("ids") or [])], str(r.get("why") or "").strip()
        if not ids or len(why.split()) < build_check.WHY_WORDS:
            fails.append(f"accepted entry life {ids} is invalid: the ids or rooms its finding names and a reason of at "
                         f"least a sentence ({build_check.WHY_WORDS} words) are required")
            continue
        hit = [f for f in fails if all(build_check._names(f, i) for i in ids)]
        if not hit:
            fails.append(f"stale accepted entry life {ids}: no finding names them now; delete it")
            continue
        for f in hit:
            fails.remove(f)
            acc.append(f"accepted: {why} ({f})")
    return fails, acc


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "apply", "handwork"):
        print(__doc__)
        return 2
    rc = 0
    for pid in argv[1:]:
        P = load(pid)
        kind, _ = place_kind(pid)
        if argv[0] == "apply":
            print(pid, apply(P))
            P = load(pid, bases=P["bases"])
        if argv[0] == "handwork":
            print(f"## {pid}")
            print("\n".join(f"- {x}" for x in handwork(P, kind)) or "- nothing")
            continue
        f, w = faults(P, kind)
        f, acc = split_accepted(f, Path(P.get("pdir") or PLACES / pid))
        print(f"{pid} ({kind}): {len(f)} faults, {len(w)} warnings, {len(acc)} accepted")
        for x in f + w + acc:
            print("  " + x)
        rc |= bool(f)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
