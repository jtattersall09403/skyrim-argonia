"""People: every service the place record promises, given by a working person with a bed and a day; guards with
patrols and the town's crime faction; residents up to the beds of the copied homes. The day's shape, the shifts and
the service set-up follow Skyrim's own towns (docs/research/skyrim/town-life.md); nothing here is levelled.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

ROUTES = Path(__file__).resolve().parents[3] / "newworld" / "story" / "data" / "db" / "travel_route.jsonl"

PERSON_GIVES = {
    "trader-general": "merchant", "trader-blacksmith": "smith", "trader-apothecary": "apothecary",
    "trader-spells": "spell-trader", "trader-innkeeper": "innkeeper", "inn-room": "innkeeper",
    "trader-bookseller": "merchant", "trader-clothier": "merchant", "trader-fletcher": "smith",
    "trader-jeweller": "merchant", "trader-hunter": "merchant", "fence": "fence",
    # a travel stop's operator (docs/design/travel-network.md): a boat stop's raft-master or sea-coaster is a
    # boatman who works the landing, a coach stop's carter waits where the road leaves the town; a rootworm stop's
    # root-tender is a townsman who calls the worm at the Hist beside his own life
    "boat-stop": "boatman", "coach-stop": "carter", "rootworm-stop": "resident", "trainer": "trainer", "follower": "resident",
    # a Hist's communion is given by its tree's minder for a deed (magic.json `communion`), beside the minder's own life
    "communion": "resident",
}
TRAVEL_MODE = {"boat-stop": "boat", "coach-stop": "coach", "rootworm-stop": "rootworm"}   # give -> travel mode
STATIONS = {"forge", "anvil", "armour-workbench", "grindstone", "smelter", "tanning-rack", "alchemy-lab",
            "arcane-enchanter", "cooking-pot", "oven", "staff-enchanter"}
STATION_MATCH = {
    "forge": r"forge", "anvil": r"anvil", "armour-workbench": r"workbench|armou?rtable", "grindstone": r"grindstone|sharpen",
    "smelter": r"smelter", "tanning-rack": r"tanning", "alchemy-lab": r"alchemy", "arcane-enchanter": r"enchant",
    "cooking-pot": r"cook|spit", "oven": r"oven", "staff-enchanter": r"staffenchant",
}
# what a source actor's base must show (class, factions, services, edid) to stand in for a role
ROLE_MATCH = {
    "merchant": r"merchant|vendor|general|trader", "smith": r"blacksmith|smith|weapon|armou?r", "apothecary": r"apothecary|alchem|treeminder",
    "spell-trader": r"spell|mage|healer|priest|wizard", "innkeeper": r"innkeeper|inn\b|tavern|bartender",
    "boatman": r"boat|ferry|raft|captain|sailor|ship", "carter": r"carriage|carter|driver|stable|wagon|\bcart\b",
    "guard": r"guard|soldier|watchman", "fence": r"fence|thie",
    "resident": r"citizen|villager|farmer|resident|townsperson|commoner",
}
INDOOR = {"innkeeper", "spell-trader"}
NO_BED = {"innkeeper"}


def needs_bed(p: dict) -> bool:
    """Whether a person of the place sleeps in a bed of its own: everyone but an innkeeper (who keeps the inn day and
    night) and a hostile band's member with no bed given, who keeps their post as Skyrim's bandit sentries do
    (place-npcs, How complete people are: hostiles have none)."""
    return p.get("role") not in NO_BED and not (p.get("aggression") == "aggressive" and not p.get("bed"))


def needs_patrol(p: dict) -> bool:
    """Whether a guard walks a patrol: a place's watch does; a hostile band's sentry stands its post."""
    return p.get("role") == "guard" and p.get("aggression") != "aggressive"
OUTDOOR_WORK = {"smith"}  # a smith works the forge in the yard       # Skyrim's innkeepers keep the inn all day and night: one 24-hour package, no bed
STATION_OWNER = {"forge": "smith", "anvil": "smith", "grindstone": "smith", "armour-workbench": "smith",
                 "smelter": "smith", "tanning-rack": "smith", "alchemy-lab": "apothecary",
                 "arcane-enchanter": "spell-trader", "staff-enchanter": "spell-trader", "cooking-pot": "innkeeper",
                 "oven": "innkeeper"}
SERVICE_HOURS = (8, 20)      # vendors open (town-life.md: VendorFaction hours)
NAMES_A = ["Ah", "Bee", "Chee", "Dee", "Ee", "Heem", "Jaa", "Kee", "Lee", "Mee", "Naa", "Okee", "Paa", "Ree",
           "Sei", "Tee", "Ula", "Vee", "Wan", "Xil", "Yee", "Zee", "Nur", "Tsa", "Heeta", "Ra"]
NAMES_B = ["-Ja", "-Tul", "-Wan", "-Lei", "-Rus", "-Kai", "-Meen", "-Neeus", "-Tah", "-Shei", "-Zish", "-Wulm",
           "-Xeeh", "-Sakka", "-Jeem", "-Daro", "-Teel", "-Nassa", "-Ruuk", "-Mar"]


def placeholder_name(seed: str, taken: set[str]) -> str:
    h = int(hashlib.sha256(seed.encode()).hexdigest(), 16)
    for k in range(200):
        n = NAMES_A[(h >> (k % 40)) % len(NAMES_A)] + NAMES_B[(h // 7 + k * 13) % len(NAMES_B)].lower()
        n = n[0].upper() + n[1:]
        if n not in taken:
            taken.add(n)
            return n
    raise RuntimeError("names exhausted")


def work_stops(folk: list[dict]) -> list[str]:
    """Each person's work hours are spent at their work stop as it stands (`work`: the spot a later stage set, a
    room's with its height): a routine's work stop that says otherwise is the work stop again. Returns who changed."""
    out = []
    for p in folk:
        w = p.get("work")
        if not w:
            continue
        for st in p.get("routine") or []:
            if st.get("kind") == "work" and st.get("at") != w:
                st["at"] = dict(w)
                if p["id"] not in out:
                    out.append(p["id"])
    return out


def apply_identities(folk: list[dict], identities: dict[str, dict]) -> None:
    """Each person's name from the people source newworld/sources/people/<place>.json (tools.places.identities); a
    person without a row keeps a placeholder, minted again if it collides with an identity's name."""
    named = {r["name"] for r in identities.values() if r.get("name")}
    taken = set(named)
    for p in folk:
        row = identities.get(p["id"])
        hh = (row or {}).get("household") or {}
        if hh.get("id") and not p.get("household"):   # a camp's people: their household is the people source's
            p["household"] = {"id": hh["id"], "relation": hh.get("role") or "kin"}
        if row and row.get("name"):
            p["name"] = row["name"]
        elif p["name"] in taken:
            p["name"] = placeholder_name(p["id"], taken)
        else:
            taken.add(p["name"])


def _tokens(s: str) -> set[str]:
    words = re.findall(r"[a-z][a-z-]+", (s or "").lower())
    words += [p for w in words if "-" in w for p in w.split("-")]
    return {w for w in words if len(w) >= 3} - {"and", "for", "his", "her", "its",
        "with", "from", "their", "tomes", "adept", "expert", "journeyman", "master", "seller", "trader", "the"}


def routes_of(place_id: str, path: Path = ROUTES) -> dict[str, list[str]]:
    """The travel network's destinations from a place by mode, nearest first (travel_route)."""
    rows = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()] if path.exists() else []
    out: dict[str, list[str]] = {}
    for r in sorted(rows, key=lambda r: (r["travel_mode_id"], r["distance_m"])):   # as build.travel_routes
        if r["from_place_id"] == place_id:
            out.setdefault(r["travel_mode_id"], []).append(r["to_place_id"])
    return out


FROM_RECORD = ("seq", "kind", "detail", "level", "skill", "destinations")   # a service's fields the record decides


def service_row(g: dict, routes: dict[str, list[str]] | None = None) -> dict:
    """A person's service as the place record promises it, by reference: the give's seq and kind, for a trainer the
    level and skill the build reads from the give's words (tools.places.people.trainer_of), for a travel stop the
    network's destinations from the place by that mode. The give's words are never copied: a reader that shows them
    takes them from the record by seq (give_words), so a reworded give changes no place file."""
    row = {"seq": g["seq"], "kind": g["give_kind_id"]}
    if g["give_kind_id"] == "trainer":
        from tools.places.people import trainer_of
        level, skill = trainer_of(g.get("detail") or "")
        row.update({"level": g.get("level") or level, **({"skill": g.get("skill") or skill} if g.get("skill") or skill else {})})
    mode = TRAVEL_MODE.get(g["give_kind_id"])
    if mode and routes is not None:
        row["destinations"] = list(routes.get(mode, []))
    return row


def give_words(place_id: str) -> dict:
    """{seq: the give's words} of the place's record (a variant's record: tools.places.variant), for a reader that shows
    a person's service in words (the studio's map, the quest spots, the spacing rule)."""
    from tools.places import variant
    from tools.places.draft.run import place_record
    return {g["seq"]: g.get("detail") or "" for g in place_record(variant.record_id(place_id))[1] if "seq" in g}


def refresh_services(folk: list[dict], gives: list[dict], routes: dict[str, list[str]]) -> list[str]:
    """Each person's services re-read from the place record's promises at their seq (kind, detail, destinations); a
    service whose seq the record no longer holds is dropped; a copy of the give's words a row carries is dropped too
    (service_row: by reference). Returns the ids of the people whose services changed."""
    by_seq = {g["seq"]: g for g in gives}
    out = []
    for p in folk:
        was = p.get("services")
        if not was:
            continue
        now = [{**{k: v for k, v in s.items() if k not in FROM_RECORD}, **service_row(by_seq[s["seq"]], routes)}
               for s in was if s.get("seq") in by_seq]   # the drafter's own fields (sells, room_bed) kept
        if now != was:
            p["services"] = now
            out.append(p["id"])
    return out


def service_problems(folk: list[dict], gives: list[dict], routes: dict[str, list[str]] | None = None) -> list[str]:
    """Where a person's service is not the record's promise: a seq the record lacks, a kind or detail other than the
    give's, destinations other than the network's, a travel stop's operator in another role than the mode's."""
    by_seq = {g["seq"]: g for g in gives if "seq" in g}
    bad = []
    for p in folk:
        for s in p.get("services") or []:
            g = by_seq.get(s.get("seq"))
            if g is None:
                bad.append(f"{p['id']}: service at seq {s.get('seq')} but the record promises nothing there")
                continue
            want = service_row(g, routes)
            for k in sorted(((set(want) | set(s)) & set(FROM_RECORD)) - {"seq"} - (set() if routes is not None else {"destinations"})):
                if s.get(k) != want.get(k):
                    bad.append(f"{p['id']} ({p.get('name')}): service {g['seq']} {k} {s.get(k)!r} but the record "
                               f"gives {want.get(k)!r}" + (" (the give's words are read from the record by seq, never "
                                                          "copied)" if k == "detail" else ""))
            role = PERSON_GIVES.get(g["give_kind_id"])
            if g["give_kind_id"] in TRAVEL_MODE and p.get("role") != role:
                bad.append(f"{p['id']}: operates the {g['give_kind_id']} as {p.get('role')!r}, not its operator {role!r}")
    return bad


def road_end(paths: list[dict], centre, dry=None) -> list[float] | None:
    """Where a carter waits: the end of the place's streets farthest from its centre (the road out of town), on dry
    ground, as Skyrim's carriages wait outside the town by the road."""
    ends = [q for p in paths for q in (p["points"][0], p["points"][-1]) if p.get("points")]
    ends = [q for q in ends if dry is None or dry(q)]
    if not ends:
        return None
    q = max(ends, key=lambda q: (math.dist(q[:2], centre[:2]), q[0], q[1]))
    return [round(q[0], 1), round(q[1], 1)]


def service_people(gives: list[dict], routes: dict[str, list[str]] | None = None) -> list[dict]:
    """Group the place record's promises into the people who give them (one person may give several)."""
    people: list[dict] = []
    for g in sorted(gives, key=lambda r: r["seq"]):
        role = PERSON_GIVES.get(g["give_kind_id"])
        if role is None or role == "resident":   # what a resident gives makes no person of its own (`give_to_residents`)
            continue
        tok = _tokens(g.get("detail", ""))
        mate = None
        for p in people:
            same_detail = g.get("detail") and g["detail"] in p["details"]
            if same_detail or (role in ("trainer", "innkeeper", "fence") and tok & p["tokens"]):
                mate = p
                break
        if mate is None:
            mate = {"role": role, "gives": [], "details": [], "tokens": set()}
            if role == "trainer":
                mate["role"] = "trainer"
            people.append(mate)
        mate["gives"].append(service_row(g, routes))
        mate["details"].append(g.get("detail"))
        mate["tokens"] |= tok
    for p in people:
        p.pop("tokens")
    return people


MAGIC = Path(__file__).resolve().parents[3] / "newworld/sources/magic/magic.json"


def minder(place_id: str | None, path: Path = MAGIC) -> str | None:
    """The name of the person who minds the place's Hist and gives its communion (magic.json `communion`)."""
    try:
        rows = json.loads(path.read_text()).get("communion") or []
    except (OSError, ValueError):
        return None
    return next((r.get("minder") for r in rows if r.get("place_id") == place_id), None)


def give_to_residents(folk: list[dict], gives: list[dict], identities: dict[str, dict], hist: str | None = None,
                      routes: dict[str, list[str]] | None = None) -> list[str]:
    """A promise a townsman keeps beside his own life (a rootworm stop's handler, a follower: role `resident` in
    PERSON_GIVES) is given to one of the residents, never to a person made for it: the resident whose trade in the
    people source says the most of the promise's kind and detail, else the first resident who gives nothing yet. A
    stop's handler works at it through the service hours: a rootworm stop is at the place's Hist (`hist`, the shrine
    tree's ref: the worms run in its roots), where there is one. Returns the people given a promise."""
    out = []
    for g in sorted(gives, key=lambda r: r["seq"]):
        named = minder(g.get("place_id")) if g["give_kind_id"] == "communion" else None
        if named:      # a communion an earlier draft gave by the trade match is taken back from the wrong holder
            name_of = {p["id"]: (identities.get(p["id"]) or {}).get("name") or p.get("name") for p in folk}
            if any(name_of[p["id"]] == named for p in folk):
                for p in folk:
                    if name_of[p["id"]] != named and any(s.get("seq") == g["seq"] for s in p.get("services") or []):
                        p["services"] = [s for s in p["services"] if s.get("seq") != g["seq"]]
        if PERSON_GIVES.get(g["give_kind_id"]) != "resident" or any(
                s.get("seq") == g["seq"] for p in folk for s in p.get("services") or []):
            continue
        named = minder(g.get("place_id")) if g["give_kind_id"] == "communion" else None
        if named:
            name_of = {p["id"]: (identities.get(p["id"]) or {}).get("name") or p.get("name") for p in folk}
            m = next((p for p in folk if name_of[p["id"]] == named), None)
            if m is not None:      # the Hist's minder gives its communion, whatever their trade or role
                m["services"] = (m.get("services") or []) + [service_row(g, routes)]
                out.append(m["id"])
                continue
            print(f"draft people {g.get('place_id')}: the communion's minder {named} (magic.json) is not a person "
                  "of the place: given by the trade match instead")
        tok = _tokens(g["give_kind_id"] + " " + (g.get("detail") or ""))
        res = [p for p in folk if p.get("role") == "resident"]
        if not res:
            continue
        said = [len(tok & _tokens((identities.get(p["id"]) or {}).get("trade") or "")) for p in res]
        p = res[said.index(max(said))] if max(said) else next((q for q in res if not q.get("services")), res[0])
        p["services"] = (p.get("services") or []) + [service_row(g, routes)]
        if g["give_kind_id"].endswith("-stop"):
            day = {st["kind"]: st["at"] for st in p.get("routine") or []}
            if hist:
                p["work"] = {"space": "exterior", "ref": hist, "radius": 384}
            if day.get("sleep") and day.get("eat"):
                p["routine"] = routine("handler", day["sleep"], p["work"], day["eat"], day.get("wander") or p["work"])
        out.append(p["id"])
    return out


def spots_of(place_id: str, place: dict) -> dict[str, str]:
    """{give kind: ref id} of the `draft.add` rows marked with a `stop` (the rootworm's root pool)."""
    from tools.places.draft import adds
    rows = (place.get("draft") or {}).get("add") or []
    return {a["stop"]: adds.ident(place_id, a, k) for k, a in zip(adds.keys(rows), rows) if a.get("stop")}


def work_spots(place_id: str, place: dict) -> dict[str, list[dict]]:
    """{person name or id: [{"at": work stop, "hours": [open, close] or None}, ...]} of the `draft.add` rows that
    name who works at them (`work_for`): a councillor at a bench of the hall where the council sits, a warden at its
    door, a potter at her wheel. A row's `work_hours` [open, close] are the hours its people work there (the
    building's opening hours; a close of 24 is midnight); a person named by several rows works at each for its hours
    (an elder at the assembly's bench in the morning and in her own hall after), in order of opening."""
    from tools.places.draft import adds
    out: dict[str, list[dict]] = {}
    rows = (place.get("draft") or {}).get("add") or []
    for k, a in zip(adds.keys(rows), rows):
        for who in a.get("work_for") or []:
            hours = [int(a["work_hours"][0]), int(a["work_hours"][1])] if a.get("work_hours") else None
            out.setdefault(who, []).append({"at": {"space": a.get("space") or "exterior",
                                                   "ref": adds.ident(place_id, a, k), "radius": 256}, "hours": hours})
    for ws in out.values():
        ws.sort(key=lambda w: (w["hours"] or [99])[0])
    return out


def work_at(folk: list[dict], spots: dict[str, list[dict]]) -> list[str]:
    """Each person a `work_for` row names works there: their work stop (the first by its hours), with
    `work_windows` [{hours, at}] when the rows give hours, and their work or patrol hours and the wander hours of
    their working day at the old work stop stand there. Returns the people moved."""
    out = []
    for p in folk:
        got = spots.get(p["id"]) or spots.get(p.get("name"))
        if isinstance(got, dict):
            got = [got]
        if not got:
            continue
        got = [g if "at" in g else {"at": g, "hours": None} for g in got]
        want = got[0]["at"]
        wins = [{"hours": list(g["hours"]), "at": dict(g["at"])} for g in got if g["hours"]]
        if p.get("work") == want and (p.get("work_windows") or []) == wins:
            continue
        old = p.get("work")
        p["work"] = dict(want)
        if wins:
            p["work_windows"] = wins
        else:
            p.pop("work_windows", None)
        for st in p.get("routine") or []:
            at = st.get("at") or {}
            if st.get("kind") in ("work", "patrol") or (st.get("kind") == "wander" and 6 <= st.get("start", 0) < 18
                                                        and (at == old or (old or {}).get("pos") == at.get("pos"))):
                st["at"] = dict(want)
        out.append(p["id"])
    return out


def stop_spots(folk: list[dict], spots: dict[str, str]) -> list[str]:
    """A stop's handler works at the stop's own thing where the place has one (`spots`: give kind -> the ref of the
    `draft.add` row marked with that `stop`, a rootworm's root pool): their work and the work hours of their day
    stand there. Returns the people moved."""
    out = []
    for p in folk:
        kind = next((s["kind"] for s in p.get("services") or [] if s.get("kind") in spots), None)
        if kind is None:
            continue
        want = {"space": "exterior", "ref": spots[kind], "radius": 384}
        if p.get("work") == want:
            continue
        p["work"] = want
        for st in p.get("routine") or []:
            if st.get("kind") == "work":
                st["at"] = dict(want)
        out.append(p["id"])
    return out


def role_score(npc: dict, role: str, races: dict | None = None) -> float:
    blob = " ".join(str(npc.get(k, "")) for k in ("edid", "name", "class", "services")) + " " + \
        " ".join(str(f.get("faction", "")) for f in npc.get("factions") or [])
    pat = ROLE_MATCH.get(role)
    s = 2.0 if pat and re.search(pat, blob, re.I) else 0.0
    race = str(npc.get("race_edid") or npc.get("race") or "")
    if re.search(r"argonian", race, re.I):
        s += 1.0
    return s


# the races a person of a place is built on: Skyrim's ten peoples and their elder and vampire forms (a creature's race,
# a fox's or a boar's, is never one)
PERSON_RACE = re.compile(r"(Argonian|Breton|DarkElf|HighElf|Imperial|Khajiit|Nord|Orc|Redguard|WoodElf|Elder)Race", re.I)


def usable(npc: dict, npcs: dict | None = None, _seen: frozenset = frozenset(), race_wanted: str | None = None) -> bool:
    """No levelled actor and no Nordic one. A Nord actor serves only a person cast as a Nord (`race_wanted`, from the
    place's demographics), never a person whose race the cast leaves to the pool. A base that takes anything from a
    template (stats, inventory, spells) is levelled unless the template is a base of `npcs` that is itself usable: a
    template outside them is taken for what Skyrim's are, a levelled actor list (LvlBanditMelee1H)."""
    t = str(npc.get("type") or npc.get("record") or "NPC_")
    race = str(npc.get("race_edid") or npc.get("race") or "")
    blob = f"{npc.get('edid', '')} " + " ".join(str(f.get("edid", "")) for f in npc.get("factions") or [])
    nord_cast = str(race_wanted or "").lower() == "nordrace"
    if (t in ("LVLN", "LeveledNpc") or npc.get("nordic") or (re.search(r"\bnord", race, re.I) and not nord_cast)
            or re.search(r"corpse|bandit|dremora|draugr", blob, re.I)):
        return False
    if npc.get("race_edid") and not PERSON_RACE.match(str(npc["race_edid"])):
        return False   # a beast of the source (King of the Murkmire's marsh fox and boar) is no person to build on
    if re.search(r"(^|\s)CreatureFaction(\s|$)", blob) or \
            str((npc.get("ai") or {}).get("Aggression") or "") in ("Aggressive", "VeryAggressive", "Frenzied"):
        return False   # a creature on a person's race (King of the Murkmire's Bog Blight), or one that attacks on sight
    tpl = npc.get("template")
    if tpl and npc.get("template_flags"):
        up = (npcs or {}).get(tpl)
        return up is not None and tpl not in _seen and usable(up, npcs, _seen | {tpl}, race_wanted)
    return True


# where the people of a place come from when its source has no one to build them on (a camp of beasts and empty
# beds): Black Marsh's own townsfolk, nothing levelled in them
PEOPLE_FALLBACK = ("bmv.helstrom",)


def _actors(b) -> list[tuple[str, dict]]:
    return [(sp_id, r) for sp_id, sp in sorted(b.spaces.items()) for r in sp.refs
            if r.get("kind") == "actor" and r.get("base") in b.npcs]


def base_pool(src, dec: dict, load) -> tuple[list, dict, list[str]]:
    """The actors our people are built on and their bases: the source's own; or the actors of the sources
    `draft.people_from` names (the source's people are not the place's); or, where the source holds no person to
    build on, those of PEOPLE_FALLBACK, so no draft leaves a person without a base. Returns (pool, npcs, from)."""
    pool, npcs = _actors(src), dict(src.npcs)
    named = list(dec.get("people_from") or [])
    if not named and any(usable(npcs[r["base"]], npcs) for _, r in pool):
        return pool, npcs, []
    pool, npcs = [], {}
    for sid in named or PEOPLE_FALLBACK:
        b = load(sid)
        npcs.update(b.npcs)
        pool += _actors(b)
    return pool, npcs, named or list(PEOPLE_FALLBACK)


class NoBase(ValueError):
    """No usable base in the pool has the sex and race a person's identity names: the draft refuses, never builds them
    on another sex or race."""


def fits(npc: dict, want: dict | None) -> tuple[bool, bool]:
    """(sex fits, race fits) of a base for an identity row (`sex` male or female, `race` an edid such as
    ArgonianRace); what the row leaves out fits anything."""
    want = want or {}
    sx, rc = want.get("sex"), want.get("race")
    return (not sx or str(npc.get("sex") or "").lower() == str(sx).lower(),
            not rc or str(npc.get("race_edid") or "").lower() == str(rc).lower())


def base_picker(pool: list, npcs: dict, used: dict[str, int] | None = None):
    """pick(role, want=None): the usable base that best fits the role, the least used first. `want` (the person's
    identity row, cast to the place's demographics) decides: only a base of its sex and its race; NoBase when the
    pool has none, naming what to add (a source that holds one, in draft.people_from:
    `python -m tools.places demographics actors <race> <sex>` lists them)."""
    used = {} if used is None else used
    keys = sorted({r["base"] for _, r in pool})

    def pick(role: str, want: dict | None = None, who: str = "a person") -> str | None:
        rc = (want or {}).get("race")
        cands = [k for k in keys if usable(npcs[k], npcs, race_wanted=rc)]
        if not cands:
            return None
        ok = [k for k in cands if fits(npcs[k], want)[0]]
        if not ok:
            raise NoBase(f"{who}: the identity is {want.get('sex')}, and no usable actor base in the pool is "
                         f"({', '.join(sorted({str(npcs[k].get('sex')) for k in cands}))} only): name a source with "
                         f"one in draft.people_from, or recast the person")
        if rc and not any(fits(npcs[k], want)[1] for k in ok):
            raise NoBase(f"{who}: the identity is a {want.get('sex') or ''} {rc}, and no usable actor base in the pool "
                         f"is: name a source with one in draft.people_from (`python -m tools.places demographics "
                         f"actors {rc}{' ' + want['sex'] if want.get('sex') else ''}`)")
        best = max(ok, key=lambda k: (fits(npcs[k], want)[1], role_score(npcs[k], role), -used.get(k, 0), k))
        used[best] = used.get(best, 0) + 1
        return best
    return pick


def rebase(folk: list[dict], src_npcs: dict, pool: list, npcs: dict, who: dict[str, dict] | None = None) -> list[str]:
    """Give a new base to each person built on none, on one of the source's that is no person to build on (a
    beast, a levelled or Nordic actor), or on one whose sex or race is not their identity's (`who`, the people
    source's rows by person id). Returns the ids changed; NoBase when an identity's sex has no base in the pool."""
    who = who or {}
    used: dict[str, int] = {}
    for p in folk:
        if p.get("base_from"):
            used[p["base_from"]] = used.get(p["base_from"], 0) + 1
    pick, out = base_picker(pool, npcs, used), []
    for p in folk:
        b = p.get("base_from")
        want = who.get(p["id"])
        have = npcs.get(b) or src_npcs.get(b) if b else None
        if b and not (b in src_npcs and not usable(src_npcs[b], src_npcs, race_wanted=(want or {}).get("race"))) and \
                (have is None or all(fits(have, want))):
            continue
        nb = pick(p.get("role") or "resident", want, p["id"])
        if nb and nb != b:
            p["base_from"] = nb
            out.append(p["id"])
    return out


def guard_eat(bed: dict | None) -> dict:
    """Where a guard eats: in the room of their bed (a barracks, a home that lodges them), or, sleeping in their camp
    outdoors, at their own bed, as a camp eats round its beds; a stop outdoors with no spot is put where the town's
    middle is, which may be open water or a pocket the network never reaches."""
    if bed is None:
        return {"space": "exterior", "radius": 1024}
    if bed["space"] == "exterior":
        return {"space": "exterior", "ref": bed["ref"], "radius": 1024}
    return {"space": bed["space"], "radius": 1024}


def routine(role: str, bed: dict, work: dict, eat: dict, wander: dict, shift: str = "day") -> list[dict]:
    """The day of one person, in Skyrim's shape (town-life.md): adults sleep from midnight, eat an hour at 7 and
    20, shops open 8 to 20; guards keep two 12-hour shifts and sleep the other half."""
    if role == "guard":
        if shift == "day":
            return [{"start": 9, "hours": 12, "kind": "patrol", "at": work},
                    {"start": 21, "hours": 1, "kind": "eat", "at": eat},
                    {"start": 22, "hours": 11, "kind": "sleep", "at": bed}]
        return [{"start": 21, "hours": 12, "kind": "patrol", "at": work},
                {"start": 9, "hours": 1, "kind": "eat", "at": eat},
                {"start": 10, "hours": 11, "kind": "sleep", "at": bed}]
    if role in NO_BED:
        return [{"start": 0, "hours": 24, "kind": "work", "at": work}]
    if role == "resident":
        return [{"start": 0, "hours": 7, "kind": "sleep", "at": bed},
                {"start": 7, "hours": 1, "kind": "eat", "at": eat},
                {"start": 8, "hours": 10, "kind": "wander", "at": wander},
                {"start": 18, "hours": 2, "kind": "eat", "at": eat},
                {"start": 20, "hours": 4, "kind": "wander", "at": wander}]
    return [{"start": 0, "hours": 7, "kind": "sleep", "at": bed},
            {"start": 7, "hours": 1, "kind": "eat", "at": eat},
            {"start": SERVICE_HOURS[0], "hours": SERVICE_HOURS[1] - SERVICE_HOURS[0], "kind": "work", "at": work},
            {"start": 20, "hours": 1, "kind": "eat", "at": eat},
            {"start": 21, "hours": 3, "kind": "wander", "at": wander}]


# A day and an evening by the kind of place, as measured in Skyrim.esm, Update.esm and King of the Murkmire
# (docs/research/skyrim/town-life.md). Our kinds of place map onto the measured rows:
MEASURED_KIND = {"city": "city", "town": "town", "farm": "farm", "homestead": "farm", "estate": "farm",
                 "tribal-camp": "stronghold", "outlaw-camp": "stronghold", "fort": "stronghold", "keep": "stronghold",
                 "prison": "stronghold"}   # everything else (village, hamlet, outpost, mine, camp...) is "village"

# Section 7, "Day indoors": the share of a named person's day (8 to 20) spent indoors, the whole place's. Farms have
# no row of their own there; they take the villages' (King of the Murkmire's villages, 40%, 10 settlements, 48 people).
DAY_INDOORS = {"city": 0.73, "town": 0.63, "stronghold": 0.64, "village": 0.40, "farm": 0.40}

# Section 10, the late evening. Guests: the share of a place's adults (the inn's own people left out) a venue takes at
# its busiest hour, measured over the residents of Skyrim's and Dragonborn's ten settlements (town-life.md section
# 10): the bigger the place, the smaller the share, because a venue holds what its seats hold and no more.
INN_GUESTS = {"city": 0.15,        # Whiterun, Solitude, Riften, Windhelm, Markarth: 38 of 254 residents at 21:30
              "town": 0.26,        # Dawnstar, Falkreath, Raven Rock: 14 of 54
              "village": 0.5,      # Riverwood, Rorikstead: 7 of 14 (thin: two villages)
              "farm": 0.5, "stronghold": 0.5}    # not measured with a venue: as a village with one
# The rest of the evening, for everyone not at a venue: (own home, another household's home, outdoors). An Argonian
# city takes Lilmoth's (King of the Murkmire, 82 adults: visiting is common there); the others Skyrim's rows.
EVENING_REST = {"city": (42, 14, 11), "town": (33, 3, 13), "village": (48, 0, 24), "farm": (65, 0, 35),
                "stronghold": (65, 0, 35)}
# A place with no venue: Skyrim's villages, mines and mills with none (7 settlements, 21 adults; towns with none are
# too thin to stand alone and take this row), and its farms and lumber mills (16 settlements, 26 adults).
EVENING_NO_VENUE = {"city": (48, 0, 24), "town": (48, 0, 24), "village": (48, 0, 24), "farm": (65, 0, 35),
                    "stronghold": (65, 0, 35)}
EVENING_WHERE = ("inn", "home", "other-home", "outdoors")
# A venue's guests fill at most half of what it holds (its seats and idle markers), its own people included: Skyrim's
# busiest inn at its busiest hour (the Bannered Mare, 7 guests and 4 of its own on 28 seats and 12 markers) is under
# a third full, and no inn of the ten is over half (town-life.md section 10, "Seats").
VENUE_FILL = 0.5
SEAT_RE = re.compile(r"chair|bench|stool|throne|seat|sit|lean", re.I)
BENCH_RE = re.compile(r"bench", re.I)


def venue_holds(refs: list[dict], bases: dict, door: list[float] | None = None, reach: float = 2400.0) -> dict:
    """What a venue's room holds, counted from its own pieces: seats (one per chair, stool or sitting marker, two per
    bench) and idle markers (a standing spot each), as the engine puts one person on each. Only the pieces within
    `reach` units across and 600 up or down of its way in (`door`) count, so a copied cell holding several rooms (a
    ship's cell with other ships) counts the room its door opens on."""
    seats = idles = 0
    for r in refs:
        if r.get("removed") or r.get("disabled"):
            continue
        q = r.get("pos")
        if door and q and (math.dist(q[:2], door[:2]) > reach or abs(q[2] - door[2]) > 600):
            continue
        b = bases.get(r.get("base")) or {}
        t, e = str(b.get("type") or b.get("kind") or ""), str(b.get("edid") or "")
        if t in ("IdleMarker", "idle"):
            idles += 1
        elif t.lower() in ("furniture", "furn") and SEAT_RE.search(e) and "bed" not in e.lower():
            seats += 2 if BENCH_RE.search(e) else 1
    return {"seats": seats, "idles": idles}


def venue_cap(holds: dict | None, staff: int) -> int | None:
    """How many guests a venue takes: half of what it holds, less its own people; None when not measured."""
    if holds is None:
        return None
    return max(0, int((holds["seats"] + holds["idles"]) * VENUE_FILL) - staff)


def venue_faults(folk: list[dict], venue, holds: dict | None = None) -> list[str]:
    """A venue sent more people at one hour than it holds (one person to a seat or a standing spot): a fault.
    `venue` is one space with its `holds`, or {space: holds} for every hearth of the place."""
    if isinstance(venue, dict):
        return [b for v, h in venue.items() for b in venue_faults(folk, v, h)]
    if not venue or holds is None:
        return []
    room = holds["seats"] + holds["idles"]
    bad = []
    for h in range(24):
        n = sum(1 for p in folk for s in [stop_at(p, h)] if s and s.get("kind") != "sleep"
                and ((s.get("at") or {}).get("space")) == venue)
        if n > room:
            bad.append(f"venue {venue}: {n} people there at {h}:00, it holds {room} "
                       f"({holds['seats']} seats, {holds['idles']} standing spots)")
            break
    return bad


def _draw(salt: str, pid: str) -> float:
    """A stable number in [0, 1) for one person and one decision."""
    return int(hashlib.sha1(f"{salt}:{pid}".encode()).hexdigest()[:12], 16) / float(1 << 48)


def measured_kind(kind: str | None) -> str:
    return MEASURED_KIND.get(kind or "", "village")


def has_trade(p: dict) -> bool:
    """A person with a work stop of their own: a room, a station, a weir, a stall. A town-wide wander spot (outdoors,
    1024 or more across) or no work at all is no trade."""
    w = p.get("work")
    if not isinstance(w, dict) or not w:
        return False
    return not ((w.get("space") or "exterior") == "exterior" and float(w.get("radius") or 0) >= 1024)


def days(folk: list[dict], kind: str | None = None, has_inn: bool | None = None, spots: list[dict] | None = None,
         inside=None, holds: dict | None = None, hearths: list[str] | None = None, where=None,
         ages: dict[str, str] | None = None) -> dict:
    """Each adult's day and late evening by the kind of place (town-life.md sections 7 and 10, place-npcs rule 8).
    A person with a trade keeps their day at their work stop. Elders and children (`ages` {id: "old"|"child"}) with a
    room of their own keep the home by day (they use its furniture and the markers placed for them); any other
    grown-up with no trade spends the day (their wander from 8) in their own home's room by the measured share of
    idle hours indoors, else outdoors. The last wander of the day (from 20) goes first to the place's hearths for
    their guests: every room an innkeeper works in, and the rooms `hearths` names (an eating house, the place.json
    `draft.hearths`). The guests are the kind's share of the adults (`INN_GUESTS`), never more than the hearths take
    (`venue_cap` of each one's `holds`, its seats and standing spots counted from its pieces), chosen by hash weighted
    towards people with a trade; each goes to the hearth nearest their home's door (`where(space)` -> (x, y)) that
    still has room, so a city with two hearths divides its evenings between them. A place with no hearth sends nobody
    to one. Everyone else goes to their own home (a tent's people to their own bed), another household's home or
    outdoors by the kind's `EVENING_REST`.
    Outdoors is the person's own outdoor work stop when it stands in the place (`inside(spot)`), else one of the
    place's public outdoor `spots` (its fire, pot, shrine, landing), chosen by the person's hash so people spread
    over them; with none given, the stop stays as it is. Each choice is a stable hash of the person's id, one salt per
    decision. Guards, the innkeeper and a person whose row says `routine_hand` keep theirs. `holds` is {space: holds},
    or one holds for the only hearth.
    Returns {"set": {id: (day, evening)}, "hand": [ids kept as hand-set], "left": [ids with no day or evening to
    set], "venues": [{space, guests, cap, staff}], "venue": the first of them}."""
    venues: list[str] = []
    for p in folk:
        sp = (p.get("work") or {}).get("space")
        if p.get("role") == "innkeeper" and sp not in (None, "exterior") and sp not in venues:
            venues.append(sp)
    for sp in hearths or []:
        if sp not in venues:
            venues.append(sp)
    inn = venues[0] if venues else None
    if inn is None:
        has_inn = False
    elif has_inn is None:
        has_inn = True
    if isinstance(holds, dict) and "seats" in holds:
        holds = {inn: holds}
    holds = holds or {}
    ages = ages or {}
    row = measured_kind(kind)
    rest = (EVENING_REST if has_inn else EVENING_NO_VENUE)[row]
    total = float(sum(rest))
    spots = [s for s in (spots or []) if inside is None or inside(s)]

    def room_of(p):
        h = p.get("home")
        return h if h not in (None, "exterior") and h not in venues else None

    def home_spot(p):
        if room_of(p):
            return {"space": room_of(p), "radius": 1024}
        b = p.get("bed")
        if isinstance(b, dict) and (b.get("space") or "exterior") == "exterior" and (b.get("ref") or b.get("pos")):
            return {**b, "radius": 256}        # a tent's or a camp's sleeper: at their own bed
        return None

    def outdoors(p, cur):
        w = p.get("work")
        if has_trade(p) and (w.get("space") or "exterior") == "exterior" and (inside is None or inside(w)):
            return dict(w)
        if spots:
            return dict(spots[int(_draw("outdoors", p["id"]) * len(spots))])
        return cur
    homes = sorted({h for h in (room_of(p) for p in folk) if h})
    adults = [p for p in folk if p.get("role") not in ("guard", "innkeeper") and p.get("routine")]

    def day_stop(p):
        ws = [s for s in p["routine"] if s.get("kind") == "wander" and 6 <= s.get("start", 0) < 18]
        return max(ws, key=lambda s: s["hours"]) if ws else None     # the day's own stop, as own_day keeps it
    # the tradeless people with a room of their own make up the place's day indoors to the measure: elders and
    # children first (they keep the homes), then the rest by hash, as many as the rest of the place (work rooms,
    # outdoor trades, hand-set days) leaves to reach DAY_INDOORS
    free = [p for p in adults if not p.get("routine_hand") and day_stop(p) is not None and not has_trade(p)
            and room_of(p)]
    fixed_in = sum(1 for p in adults if p not in free and indoor_at(p, 13))
    want = DAY_INDOORS[row] * len(adults) - fixed_in
    keep = {p["id"] for p in free if ages.get(p["id"]) in ("old", "child")}
    rest_free = sorted((p for p in free if p["id"] not in keep), key=lambda p: _draw("day-indoors", p["id"]))
    indoors_ids = keep | {p["id"] for p in rest_free[:max(0, round(want) - len(keep))]}
    out: dict = {"set": {}, "hand": [], "left": [], "venues": []}

    def evening_free(p):
        return not p.get("routine_hand") and evening_stop(p) is not None

    def hand_at(p):
        return ((evening_stop(p) or max(p["routine"], key=lambda s: s["start"])).get("at") or {}).get("space")
    guest_at: dict[str, str] = {}
    if has_inn:
        caps, staff = {}, {}
        for v in venues:
            staff[v] = sum(1 for p in folk if p.get("role") != "guard"
                           and (p.get("home") == v or (p.get("work") or {}).get("space") == v))
            c = venue_cap(holds.get(v), staff[v])
            if c is not None:      # a guest set by hand takes a seat of the count
                c -= sum(1 for p in adults if p.get("routine_hand") and hand_at(p) == v)
            caps[v] = c
        want_g = round(INN_GUESTS[row] * len([p for p in adults if p.get("home") not in venues]))
        want_g -= sum(1 for p in adults if p.get("routine_hand") and hand_at(p) in venues)
        room_left = {v: (10 ** 6 if caps[v] is None else max(0, caps[v])) for v in venues}
        free_e = [p for p in adults if evening_free(p) and p.get("home") not in venues]
        free_e.sort(key=lambda p: -(_draw("inn", p["id"]) ** (1.0 / (2.0 if has_trade(p) else 1.0))))

        def nearest(p):
            h = room_of(p)
            q = where(h) if (where and h) else None
            if q is None:       # no door to measure from: by the person's hash
                return sorted(venues, key=lambda v: _draw(f"hearth:{v}", p["id"]))
            return sorted(venues, key=lambda v: math.dist(q, where(v)) if where(v) else 1e12)
        for p in free_e:
            if len(guest_at) >= max(0, want_g):
                break
            v = next((v for v in nearest(p) if room_left[v] > 0), None)
            if v is None:
                break
            guest_at[p["id"]] = v
            room_left[v] -= 1
        for v in venues:
            out["venues"].append({"space": v, "guests": sum(1 for g in guest_at.values() if g == v),
                                  "wanted": want_g, "cap": caps[v], "staff": staff[v], "holds": holds.get(v)})
        out["venue"] = out["venues"][0]
    for p in adults:
        if p.get("routine_hand"):
            out["hand"].append(p["id"])
            continue
        home, room = home_spot(p), room_of(p)
        day = None
        st = day_stop(p)
        if st is not None and not has_trade(p):
            indoors = p["id"] in indoors_ids
            st["at"] = {"space": room, "radius": 1024} if indoors else outdoors(p, st.get("at"))
            day = "home" if indoors else "outdoors"
        evening = None
        last = evening_stop(p)
        if last is not None:
            x, acc, evening = _draw("evening", p["id"]) * total, 0.0, "outdoors"
            if p["id"] in guest_at:
                evening = "inn"
            else:
                for where_, sh in zip(EVENING_WHERE[1:], rest):
                    acc += sh
                    if x < acc:
                        evening = where_
                        break
            others = [h for h in homes if h != room]
            if evening == "other-home" and not others:
                evening = "home"
            if evening == "home" and not home:
                evening = "outdoors"
            if evening == "inn":
                last["at"] = {"space": guest_at[p["id"]], "radius": 1024}
            elif evening == "home":
                last["at"] = dict(home)
            elif evening == "other-home":
                last["at"] = {"space": others[int(_draw("other-home", p["id"]) * len(others))], "radius": 1024}
            else:
                last["at"] = outdoors(p, last.get("at"))
        if day or evening:
            out["set"][p["id"]] = (day, evening)
        else:
            out["left"].append(p["id"])
    n = len(adults) or 1
    guests = len(guest_at)
    out["shares"] = {"13": round(sum(indoor_at(p, 13) for p in adults) / n, 2), "measure13": DAY_INDOORS[row],
                     "21": round(sum(indoor_at(p, 21) for p in adults) / n, 2),
                     "measure21": round((guests + (len(adults) - guests) * sum(rest[:2]) / total) / n, 2)}
    return out


def evening_stop(p: dict) -> dict | None:
    """The late evening's stop: the last wander that starts from 18 (a day of one's own starts it 19 to 21)."""
    ws = [s for s in p.get("routine") or [] if s.get("kind") == "wander" and s.get("start", 0) >= 18]
    return max(ws, key=lambda s: s["start"]) if ws else None


def stop_at(p: dict, hour: int) -> dict | None:
    """The routine stop that covers `hour` (a stop may run past midnight)."""
    for s in p.get("routine") or []:
        if (hour - s["start"]) % 24 < s["hours"]:
            return s
    return None


def indoor_at(p: dict, hour: int) -> bool:
    s = stop_at(p, hour)
    return bool(s) and ((s.get("at") or {}).get("space") or "exterior") != "exterior"


def footprint(place: dict, ext: list[dict]):
    """(centre (x, y), radius in units, spot -> (x, y) or None) of a place: its middle (place.json `fit.anchor`, else
    the median of its own outdoor pieces) and place.json `radius_m` (70 units to the metre)."""
    import statistics
    by = {r["id"]: r for r in ext}
    own = [r["pos"] for r in ext if r.get("pos") and not r.get("removed") and r.get("layer", "place") != "world"]
    anchor = (place.get("fit") or {}).get("anchor")     # where the draft set the source's middle on our ground
    centre = (float(anchor[0]), float(anchor[1])) if anchor else \
        (statistics.median(q[0] for q in own), statistics.median(q[1] for q in own)) if own else (0.0, 0.0)
    radius = float(place.get("radius_m") or 60) * 70.0

    def where(spot):
        if not isinstance(spot, dict) or (spot.get("space") or "exterior") != "exterior":
            return None
        q = spot.get("pos") or (by.get(spot.get("ref")) or {}).get("pos")
        return (float(q[0]), float(q[1])) if q else None
    return centre, radius, where


def public_spots(place: dict, ext: list[dict]) -> tuple[list[dict], callable]:
    """The place's public outdoor spots where people spend time outdoors (its stations standing outdoors: the cooking
    pot or fire, the tanning rack, the shrine's Hist; its map marker), each inside the footprint, else its middle;
    and `inside(spot)`: whether a spot stands in the footprint (an indoor spot always does)."""
    centre, radius, where = footprint(place, ext)

    def inside(spot):
        if isinstance(spot, dict) and (spot.get("space") or "exterior") != "exterior":
            return True
        q = where(spot)
        return q is not None and math.dist(q, centre) <= radius
    by = {r["id"]: r for r in ext}
    found = ((place.get("stations") or {}).get("found") or {})
    ids = [i for k in sorted(found) for i in found[k] or [] if i in by and not by[i].get("removed")]
    ids += [r["id"] for r in ext if r.get("map_marker") and not r.get("removed")]
    spots = [s for s in ({"space": "exterior", "ref": i, "radius": 512} for i in dict.fromkeys(ids)) if inside(s)]
    return spots or [{"space": "exterior", "pos": [round(centre[0], 1), round(centre[1], 1)], "radius": 512}], inside


def guard_count(buildings: int) -> int:
    """Two guards a shift for a village, more for a town (town-life.md)."""
    per_shift = max(1, min(4, math.ceil(buildings / 6)))
    return 2 * per_shift


def beats(paths: list[dict]) -> list[list[list[float]]]:
    """The streets as guards' beats, longest first: each guard walks one end to end and back, never cutting across,
    and the day and night guard of a pair share it (Whiterun's patrol chains run along its streets, town-life.md)."""
    def length(p):
        return sum(math.dist(a[:2], b[:2]) for a, b in zip(p["points"], p["points"][1:]))
    return [[[round(q[0], 1), round(q[1], 1)] for q in p["points"]] for p in sorted(paths, key=lambda p: -length(p))]


def patrol(beats_: list, k: int, on=None) -> list[list[float]]:
    """Guard k's patrol points: its pair's beat out and back, only the points `on` holds (the walkable network);
    a beat left with fewer than two gives way to the next."""
    if not beats_:
        return []
    for j in range(len(beats_)):
        beat = beats_[(k // 2 + j) % len(beats_)]
        pts = [q for q in beat + beat[-2:0:-1] if on is None or on(q)]
        if len(pts) >= 2:
            return pts
    return []


def fill_homes(place_id: str, folk: list[dict], homes: dict[str, list[str]], population: int | None,
               keep_free=frozenset()) -> list[str]:
    """Residents fill the homes' free beds before the open beds (place-build, "Beds decide the people"), until the
    place holds the record's `population`: each joins the family of the home whose bed they take (its first sleeper
    heads it, the second is the partner, the rest their kin), and spends the day in the town as its residents do.
    `homes`: {home space: a bed ref per sleeper} (stages.home_beds). Returns the ids added."""
    from tools.places.draft import io
    want = int(population or 0)
    used: dict[tuple, int] = {}
    for p in folk:
        b = p.get("bed") or {}
        used[(b.get("space"), b.get("ref"))] = used.get((b.get("space"), b.get("ref")), 0) + 1
    town = next((p["work"] for p in folk if p.get("role") == "resident" and (p.get("work") or {}).get("pos")), None) \
        or {"space": "exterior", "radius": 1024}
    taken = {p.get("name") for p in folk}
    ids = {p["id"] for p in folk}
    members = {}
    for p in folk:
        hh = (p.get("household") or {}).get("id")
        if hh:
            members[hh] = members.get(hh, 0) + 1
    crime = f"{place_id}.crime"
    n = sum(1 for p in folk if p.get("role") == "resident")
    added: list[str] = []
    for sid in sorted(homes):
        for ref in homes[sid]:
            if len(folk) >= want:
                return added
            if ref in keep_free or used.get((sid, ref), 0) >= homes[sid].count(ref):
                continue
            used[(sid, ref)] = used.get((sid, ref), 0) + 1
            pid = io.mint(place_id, "person", "resident", str(n))
            while pid in ids:
                n += 1
                pid = io.mint(place_id, "person", "resident", str(n))
            n += 1
            ids.add(pid)
            hh = f"{place_id}.household.{sid}"
            k = members.get(hh, 0)
            members[hh] = k + 1
            bed = {"space": sid, "ref": ref, "radius": 128}
            folk.append({"id": pid, "name": placeholder_name(pid, taken),
                         "household": {"id": hh, "relation": ("head", "partner")[k] if k < 2 else "kin"},
                         "base_from": None, "role": "resident", "home": sid, "bed": bed, "work": dict(town),
                         "services": [], "faction_ranks": [{"faction": crime, "rank": 0},
                                                           {"faction": f"{place_id}.town", "rank": 0}],
                         "routine": routine("resident", bed, dict(town), {"space": sid, "radius": 1024}, dict(town))})
            added.append(pid)
    return added


def fill_to_record(place_id: str, folk: list[dict], ext: list[dict], bases: dict, population: int | None,
                   guards: int | None = None, keep_free=frozenset(), keep=frozenset(),
                   centre: list[float] | None = None) -> tuple[list[str], list[str], int]:
    """A draft holds all its people (owner, #80, 2026-11-19). `guards` (`draft.guards`, a count) is how many of the
    drafted guards the place keeps (a camp held by a gang-master keeps none): the rest are taken out, last first.
    Residents then sleep in the open beds left (a camp's tents and bedrolls, beds standing outdoors), one to a bed,
    until the place holds the record's `population`; a bed in `keep_free` (the free bed the record promises, the
    inn's rented bed) stays unowned. Returns (removed ids, added ids, people still short of a bed)."""
    from tools.places.draft import interiors, io
    removed: list[str] = []
    if guards is not None:
        for p in [p for p in folk if p.get("role") == "guard"][max(0, guards):]:
            folk.remove(p)
            removed.append(p["id"])
    want = int(population or 0)
    if population is not None:   # a record that holds fewer people: residents go, the last first, the cast never
        for p in [p for p in folk if p.get("role") == "resident" and p["id"] not in keep][::-1]:
            if len(folk) <= want:
                break
            folk.remove(p)
            removed.append(p["id"])
    owned = {(p.get("bed") or {}).get("ref") for p in folk}
    beds = sorted((r for r in ext if r.get("kind") == "furniture" and interiors.is_bed(bases.get(r.get("base")) or {})
                   and r["id"] not in owned and r["id"] not in keep_free), key=lambda r: r["id"])
    # the middle of the town where residents spend the day: the place's centre, else a link to the first open bed (a
    # moved bed takes the spot with it; never a copy of its position, which a move would leave behind)
    town = ({"space": "exterior", "pos": [round(centre[0], 1), round(centre[1], 1)], "radius": 1024} if centre
            else {"space": "exterior", "ref": beds[0]["id"], "radius": 1024} if beds else {"space": "exterior", "radius": 1024})
    taken = {p.get("name") for p in folk}
    n = sum(1 for p in folk if p.get("role") == "resident")
    ids = {p["id"] for p in folk}
    added: list[str] = []
    crime = f"{place_id}.crime"
    while len(folk) < want and beds:
        pid = io.mint(place_id, "person", "resident", str(n))
        n += 1
        if pid in ids:
            continue
        bed = beds.pop(0)
        at = {"space": "exterior", "ref": bed["id"], "radius": 128}
        folk.append({"id": pid, "name": placeholder_name(pid, taken), "base_from": None, "role": "resident",
                     "home": "exterior", "bed": at, "work": town, "services": [],
                     "faction_ranks": [{"faction": crime, "rank": 0}, {"faction": f"{place_id}.town", "rank": 0}],
                     "routine": routine("resident", at, town, guard_eat(at), town)})
        added.append(pid)
    return removed, added, max(0, want - len(folk))


# ---- A day of one's own (town-life.md rules 31 and 32) -------------------------------------------------------------
# Night rest starts 21:00 to midnight as Skyrim's towns sleep (22 to 0 the most; children from 20, a worker whose
# trade closes at midnight after it) and lasts 6 to 9 hours (8 the most); breakfast falls 6 to 8 and dinner 18 to 20.
# Skyrim breaks a town's step by giving each sleeper their own package and duration (people-in-places.md section 3);
# we do the same by a hash of the person, and no more than a quarter of a place's sleepers lie down in any one hour
# (REST_CAP).
REST_START = ((21, 0.15), (22, 0.30), (23, 0.30), (0, 0.25))
REST_HOURS = ((6, 0.20), (7, 0.25), (8, 0.40), (9, 0.15))
REST_CAP = 0.25           # at most this share of a place's sleepers start their rest in one hour
REST_MIN = 6              # a worker sleeps at least this long and eats an hour before opening
BREAKFAST_FROM = 6        # the earliest hour breakfast falls
TARGET_CAP = 3            # no more than three people share one wander target (rule 32)
KEEP_DAY = {"guard", "innkeeper"}


def _pick(table, x: float):
    acc = 0.0
    for v, w in table:
        acc += w
        if x < acc:
            return v
    return table[-1][0]


def day_key(p: dict) -> str:
    """Whose hours a person keeps: a bed shared in a household (a couple's) gives one key to all who sleep in it, so
    they rise and lie down together; else the person's own id."""
    b = p.get("bed") or {}
    if isinstance(b, dict) and b.get("ref") and (p.get("household") or {}).get("id"):
        return f"{p['household']['id']}:{b['ref']}"
    return p["id"]


def shop_room(p: dict) -> str | None:
    """The room a person with a trade keeps it in: their work stop indoors, else None (a yard forge, a stall)."""
    w = p.get("work") or {}
    if w.get("space") not in (None, "exterior"):
        return w["space"]
    rooms = [s["at"]["space"] for s in p.get("routine") or [] if s.get("kind") == "work"
             and (s.get("at") or {}).get("space") not in (None, "exterior")]
    return rooms[0] if rooms else None


def work_windows(p: dict) -> list[tuple[int, int, dict]]:
    """A person's working hours as (open, close, stop), in order: their `work_windows` (the building's opening hours,
    from the `draft.add` rows naming the person in `work_for`, or set on the row by hand); else, for a person of a
    trade (not a resident) with a work stop in their day, the trade's fixed hours (SERVICE_HOURS) at that stop. A
    close of 24 is midnight. Empty for a person with no work of their own."""
    w = p.get("work") or {}
    own = [x for x in p.get("work_windows") or [] if x.get("hours") and x.get("at")]
    if own:
        return sorted(((int(x["hours"][0]), int(x["hours"][1]), dict(x["at"])) for x in own), key=lambda t: t[0])
    works = [s for s in p.get("routine") or [] if s.get("kind") == "work"]
    if not works or p.get("role") == "resident":
        return []
    room = shop_room(p)
    at = dict(w or works[-1]["at"]) if not room or w.get("space") == room else {"space": room, "radius": 1024}
    return [(SERVICE_HOURS[0], SERVICE_HOURS[1], at)]


ALL_STARTS = tuple(h for h, _ in REST_START)
CHILD_STARTS = (20,) + ALL_STARTS       # a child may lie down from 20
LATE_STARTS = ALL_STARTS + (1,)         # a worker whose trade closes at midnight may lie down at 1


def rest_allowed(p: dict, band: str | None = None) -> tuple[int, ...]:
    """The hours a person may lie down: the night's (21 to midnight; a child's from 20); a worker's leave REST_MIN
    hours of rest and an hour to eat before opening, and never fall before closing (a trade closing at midnight
    lies down at midnight or 1)."""
    win = work_windows(p)
    if not win:
        return CHILD_STARTS if band == "child" else ALL_STARTS
    o, c = win[0][0], win[-1][1]
    ok = tuple(s for s in (LATE_STARTS if c >= 24 else ALL_STARTS) if REST_MIN <= (o - 1 - s) % 24 <= 12 and (s - c % 24) % 24 < 12)
    return ok or (c % 24,)


REST_START_AGE = {"child": ((20, 0.6), (21, 0.4)), "old": ((21, 0.5), (22, 0.5))}


def rest_plan(folk: list[dict], cap: float = REST_CAP, ages: dict[str, str] | None = None,
              kept=frozenset()) -> dict[str, int]:
    """{day key: rest start} for every person whose day the stage sets (not a guard's, the innkeeper's): each takes
    the start their hash picks (children and elders, `ages` {id: "child"|"old"}, early: REST_START_AGE; a shared
    bed by its youngest sleeper) unless that hour already holds a quarter of the place's sleepers (`cap`, guards and
    the innkeeper counted where they lie), then the nearest allowed hour with room, so no one hour puts more than a
    quarter of the place to bed. A person in `kept` (a day a hand holds that this stage will give back as the hand
    left it) is counted where they lie now and given no hour."""
    ages = ages or {}
    fixed: Counter = Counter()
    keys: dict[str, list[dict]] = {}
    total = 0
    for p in folk:
        s = next((s for s in p.get("routine") or [] if s.get("kind") == "sleep"), None)
        if s is None:
            continue
        total += 1
        if p.get("role") in KEEP_DAY or p["id"] in kept:
            fixed[s["start"]] += 1
        else:
            keys.setdefault(day_key(p), []).append(p)
    limit = max(2, math.ceil(cap * total))
    count = Counter(fixed)
    out: dict[str, int] = {}
    # each sleeper's hours, nearest their own first; a hand-set day's rest moves only where its stops keep every hour
    # away from home (rest_fits). The fewest choices choose first, so a hand-set day or a worker takes the hour it
    # can and the freer days fit round them
    orders: dict[str, list[int]] = {}
    for k, ms in keys.items():
        band = next((b for b in ("child", "old") if any(ages.get(p["id"]) == b for p in ms)), None)
        allowed = set(CHILD_STARTS) | set(LATE_STARTS)
        for p in ms:
            allowed &= set(rest_allowed(p, band))
        allowed = sorted(allowed) or sorted(rest_allowed(ms[0], band))
        pref = _pick(REST_START_AGE.get(band) or REST_START, _draw("rest-start", k))
        order = sorted(allowed, key=lambda h: (min((h - pref) % 24, (pref - h) % 24), _draw(f"rest-alt{h}", k)))
        if any(p.get("routine_hand") for p in ms):
            now = next(s["start"] for s in ms[0]["routine"] if s["kind"] == "sleep")
            order = [h for h in order if all(rest_fits(p, h) for p in ms)] or [now]
        orders[k] = order
    for k in sorted(keys, key=lambda k: (len(orders[k]), _draw("rest-start", k))):
        ms, order = keys[k], orders[k]
        pick = next((h for h in order if count[h] + len(ms) <= limit), None)
        if pick is None:           # every hour it may take is full: the least full of them
            pick = min(order, key=lambda h: (count[h], order.index(h)))
        count[pick] += len(ms)
        out[k] = pick
    return out


def _shifted(p: dict, start: int) -> list[dict] | None:
    """A hand-set day with its rest moved to `start` for the person's own length (the stop before it ending and the
    stop after it starting with the rest), or None when the move does not fit between them."""
    r = p.get("routine") or []
    s = next((x for x in r if x["kind"] == "sleep"), None)
    if s is None:
        return None
    hours = _pick(REST_HOURS, _draw("rest-hours", day_key(p)))
    win = work_windows(p)
    if win:
        hours = min(hours, (win[0][0] - 1 - start) % 24)
    before = next((x for x in r if x is not s and (x["start"] + x["hours"]) % 24 == s["start"]), None)
    after = next((x for x in r if x is not s and x["start"] == (s["start"] + s["hours"]) % 24), None)
    if before is None or after is None:
        return None
    if after["kind"] == "eat":     # an earlier rest is a longer one: breakfast still falls from BREAKFAST_FROM
        hours = max(hours, min(REST_HOURS[-1][0], (BREAKFAST_FROM - start) % 24))
    b_hours = (start - before["start"]) % 24
    a_end = (after["start"] + after["hours"]) % 24
    hours = min(hours, (a_end - start) % 24 - 1)     # a later rest is a shorter one, the morning's stop kept
    if hours < REST_MIN:
        return None
    a_hours = (a_end - (start + hours)) % 24
    span = (a_end - before["start"]) % 24 or 24
    if not (0 < b_hours and 0 < a_hours and b_hours + hours + a_hours == span):
        return None
    out = [dict(x) for x in r]
    i = {id(x): k for k, x in enumerate(r)}
    out[i[id(before)]]["hours"] = b_hours
    out[i[id(s)]]["start"], out[i[id(s)]]["hours"] = start, hours
    out[i[id(after)]]["start"], out[i[id(after)]]["hours"] = (start + hours) % 24, a_hours
    return out


def away_kept(old: list[dict], new: list[dict], home: str | None) -> bool:
    """Whether a routine retimed (`new`) keeps every hour the old one spent away from home at the same stop: a hand's
    stop at a spot (a scene's meeting place, a work bench, a yard, another room) loses no hour; only hours at home
    (in the home's room with no spot of its own, or in bed) may go to the rest."""
    def at_home(s):
        at = s.get("at") or {}
        return s["kind"] == "sleep" or (at.get("space") == home and not at.get("ref") and not at.get("pos"))
    for h in range(24):
        a = next((s for s in old if (h - s["start"]) % 24 < s["hours"]), None)
        if a is None or at_home(a):
            continue
        b = next((s for s in new if (h - s["start"]) % 24 < s["hours"]), None)
        if b is None or b["kind"] != a["kind"] or b.get("at") != a.get("at"):
            return False
    return True


def rest_fits(p: dict, start: int) -> bool:
    """A hand-set day can lie down at `start`: its rest moved there keeps every hour away from home (away_kept)."""
    new = _shifted(p, start)
    return new is not None and away_kept(p.get("routine") or [], new, p.get("home"))


def own_day(p: dict, start: int | None = None) -> list[dict] | None:
    """One person's day retimed (rules 31, 32), its places kept: rest at the bed from `start` (else their own hash's
    hour) for their own length, breakfast and dinner at their own hours, the day between at their day stop. A person
    with work (`work_windows`) works each window at its stop, with a wander at their day stop in a gap between two,
    and eats before and after. Guards, the innkeeper and a hand-set day keep theirs: None."""
    if p.get("role") in KEEP_DAY or p.get("routine_hand") or not p.get("routine"):
        return None
    r = p["routine"]
    by: dict = {}
    for s in r:
        by.setdefault(s["kind"], []).append(s)
    if "sleep" not in by:
        return None
    key = day_key(p)
    if start is None:
        start = _pick(REST_START, _draw("rest-start", key))
    hours = _pick(REST_HOURS, _draw("rest-hours", key))
    sleep_at = by["sleep"][0]["at"]
    eats = by.get("eat") or []
    eat1 = (eats[0] if eats else by["sleep"][0])["at"]
    eat2 = (eats[-1] if eats else by["sleep"][0])["at"]
    wanders = by.get("wander") or []
    days_ = [s for s in wanders if 6 <= s["start"] < 18]       # the day's stop is its longest (never the hour up
    day_at = max(days_, key=lambda s: s["hours"])["at"] if days_ else (wanders[0]["at"] if wanders else eat1)  # before breakfast)
    eve_at = next((s["at"] for s in sorted(wanders, key=lambda s: -s["start"]) if s["start"] >= 18), day_at)
    win = work_windows(p)
    if win:
        o = win[0][0]
        if start not in rest_allowed(p):
            start = rest_allowed(p)[0]
        hours = min(hours, (o - 1 - start) % 24)
        wake = (start + hours) % 24
        breakfast = max(wake, o - 2 + int(_draw("breakfast", key) * 2))
        out = [{"start": start, "hours": hours, "kind": "sleep", "at": sleep_at}]
        if breakfast > wake:           # up before breakfast: about the home
            out.append({"start": wake, "hours": breakfast - wake, "kind": "wander", "at": eat1})
        out.append({"start": breakfast, "hours": o - breakfast, "kind": "eat", "at": eat1})
        end = o
        for wo, wc, at in win:
            if wo > end:               # between two workplaces: about the day's own stop
                out.append({"start": end, "hours": wo - end, "kind": "wander", "at": day_at})
            if wc > max(wo, end):
                out.append({"start": max(wo, end), "hours": wc - max(wo, end), "kind": "work", "at": at})
            end = max(end, wc)
        rest = (start - end) % 24
        if rest:
            out.append({"start": end % 24, "hours": 1, "kind": "eat", "at": eat2})
            if rest > 1:
                out.append({"start": (end + 1) % 24, "hours": rest - 1, "kind": "wander", "at": eve_at})
    else:
        wake = (start + hours) % 24
        breakfast = max(wake, 6 + int(_draw("breakfast", key) * 3))
        dinner = 18 + int(_draw("dinner", key) * 3)
        if 18 <= start <= dinner:          # an early bed (a child's at 20): dinner the hour before it
            dinner = start - 1
        out = [{"start": start, "hours": hours, "kind": "sleep", "at": sleep_at}]
        if breakfast > wake:           # up before breakfast: about the home
            out.append({"start": wake, "hours": breakfast - wake, "kind": "wander", "at": eat1})
        out.append({"start": breakfast, "hours": 1, "kind": "eat", "at": eat1})
        if dinner - breakfast - 1 > 0:
            out.append({"start": breakfast + 1, "hours": dinner - breakfast - 1, "kind": "wander", "at": day_at})
        out.append({"start": dinner, "hours": 1, "kind": "eat", "at": eat2})
        eve = (start - dinner - 1) % 24
        if eve:
            out.append({"start": dinner + 1, "hours": eve, "kind": "wander", "at": eve_at})
    for s in out:          # a way drawn into a stop stays with the stop it leads to
        old = next((o for o in r if o["kind"] == s["kind"] and o.get("route") and o.get("at") == s["at"]), None)
        if old:
            s["route"] = old["route"]
    return out


def shop_open(p: dict) -> bool:
    """A keeper with a shop room keeps it for every hour of the trade (rule 34): a work stop outdoors within those
    hours, a hand's or a stage's, becomes a stop in the room. Returns whether it changed."""
    room = shop_room(p) if p.get("role") not in KEEP_DAY | {"resident"} and p.get("services") else None
    if not room or p.get("work_windows"):      # a day of set windows keeps each at its own stop
        return False
    o, c = SERVICE_HOURS
    changed = False
    for s in p.get("routine") or []:
        inside = any(o <= (s["start"] + k) % 24 < c for k in range(int(s["hours"])))
        if s["kind"] == "work" and inside and (s.get("at") or {}).get("space") != room:
            s["at"] = {"space": room, "radius": 1024}
            s.pop("route", None)
            changed = True
    # work stops back to back in the room are one: the vendor's hours are read from the first work stop
    r = p["routine"]
    i = 0
    while i + 1 < len(r):
        a, b = r[i], r[i + 1]
        if a["kind"] == b["kind"] == "work" and (a.get("at") or {}).get("space") == (b.get("at") or {}).get("space") \
                and (a["start"] + a["hours"]) % 24 == b["start"]:
            a["hours"] += b["hours"]
            a["at"] = b["at"] if (b.get("at") or {}).get("ref") else a["at"]
            del r[i + 1]
            changed = True
            continue
        i += 1
    return changed


def shift_rest(p: dict, start: int | None = None) -> bool:
    """A hand-set day keeps its stops and places; only its rest moves to `start` (else the person's own hour) for
    their own length (rule 31), the stop before it ending and the stop after it starting with the rest. Returns
    whether it changed. A move that would take an hour from a stop away from home (away_kept) is not made."""
    r = p.get("routine") or []
    if not any(x["kind"] == "sleep" for x in r) or p.get("role") in KEEP_DAY:
        return False
    if start is None:
        start = _pick(REST_START, _draw("rest-start", day_key(p)))
    new = _shifted(p, start)
    if new is None or new == r or not away_kept(r, new, p.get("home")):
        return False
    p["routine"] = new
    return True


def stagger(folk: list[dict], ages: dict[str, str] | None = None, kept=frozenset()) -> list[str]:
    """Every person's own day (own_day) from the place's rest plan (rest_plan: no more than a quarter of the place to
    bed in one hour); a hand-set day keeps its stops, with its rest moved to the planned hour and a keeper's shop kept
    open (shift_rest, shop_open); a day in `kept` stays as it is (rest_plan). Returns the ids retimed."""
    plan = rest_plan(folk, ages=ages, kept=kept)
    out = []
    for p in folk:
        if p["id"] in kept:
            continue
        start = plan.get(day_key(p))
        if p.get("routine_hand"):
            if shop_open(p) | shift_rest(p, start):
                out.append(p["id"])
            continue
        new = own_day(p, start)
        if new is not None and new != p["routine"]:
            p["routine"] = new
            out.append(p["id"])
    return out


def target_key(at: dict | None):
    """What one outdoor stop sends a person to (a ref, or a spot to the nearest 64 units); a room's stop is None: its
    people use the room's own furniture, as Skyrim's homes do."""
    if not isinstance(at, dict) or (at.get("space") or "exterior") != "exterior":
        return None
    if at.get("ref"):
        return ("ref", at["ref"])
    q = at.get("pos")
    return ("pos", round(float(q[0]) / 64), round(float(q[1]) / 64)) if q else None


def spread(folk: list[dict], spots: list[dict], cap: int = TARGET_CAP) -> list[str]:
    """No more than `cap` people share one outdoor wander target (rule 32): the rest go to the place's other spots
    (its idle markers, seats, stations and fires, each a routine `at`), each to the least used by their own hash, else
    to their own bed's pitch outdoors. Hand-set days, guards and the innkeeper stay. Returns who moved."""
    use: dict = {}
    for p in folk:
        for s in p.get("routine") or []:
            if s["kind"] in ("wander", "work"):
                k = target_key(s.get("at"))
                if k:
                    use.setdefault(k, set()).add(p["id"])
    moved: list[str] = []
    for p in sorted(folk, key=lambda p: _draw("spread", p["id"])):
        if p.get("routine_hand") or p.get("role") in KEEP_DAY:
            continue
        for s in p.get("routine") or []:
            k = target_key(s.get("at"))
            if s["kind"] != "wander" or not k or len(use.get(k, ())) <= cap or p["id"] not in use.get(k, ()):
                continue
            free = [sp for sp in spots if target_key(sp) and target_key(sp) != k
                    and len(use.get(target_key(sp), ())) < cap]
            if free:
                free.sort(key=lambda sp: (len(use.get(target_key(sp), ())), _draw(str(target_key(sp)), p["id"])))
                new = dict(free[0])
            else:
                b = p.get("bed") or {}
                if isinstance(b, dict) and (b.get("space") or "exterior") == "exterior" and b.get("ref"):
                    new = {"space": "exterior", "ref": b["ref"], "radius": 512}     # their own pitch
                elif p.get("home") not in (None, "exterior"):
                    new = {"space": p["home"], "radius": 1024}                     # their own home
                else:
                    continue
            use[k].discard(p["id"])
            use.setdefault(target_key(new), set()).add(p["id"])
            for o in p["routine"]:           # the day's and the evening's stop at one spot move together
                if o["kind"] == "wander" and target_key(o.get("at")) == k:
                    o["at"] = dict(new)
            if p["id"] not in moved:
                moved.append(p["id"])
    return moved
