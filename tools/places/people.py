"""People of a place, planned for tools/ArgoniaPlaces/Build (People.cs): the way Skyrim.esm's towns do it.

Each person of people.jsonl becomes an actor base of ours (a copy of `base_from` with a placeholder name, fixed
level, no levelled lists: decision 0035) placed once as a persistent actor, with:
  - packages from the routine, each a copy of a vanilla templated package of that kind (the template carries the
    procedure; we set the schedule and the place): sleep (WhiterunBraithSleep21x12, the Sleep template), work and
    wander (SolitudeTempleMinister0x8, Sandbox), eat (GuardRiftenEatDayShift20x4, Eat), patrol
    (GuardRiftenBarracksPatrol, Patrol: the first marker of a chain of linked XMarkerHeadings); a routine stop
    names a ref of the place or a position (a persistent XMarkerHeading of ours is placed there); then one
    unscheduled sandbox at home, the fallback;
  - the bed: a FURN bed ref of the place, owned by the person (XOWN on the bed), as vanilla residents' beds;
  - the town's crime faction (our CrimeFaction<place>: vanilla's hold flags and crime values; the actor's CRIF and a
    rank in it) and, for guards, IsGuardFaction, and where the place has a sentence (a jail, or native law's Owing)
    our guard dialogue faction of the place's law (GUARD_TALK: our arrest quest, CrimeTalk.cs, speaks the arrest lines,
    pay, resist and the Owing or the cell, to an actor that IsGuard and is in it, as Dragonborn's Raven Rock guards are
    spoken to; never Skyrim's GuardDialogueFaction, whose lines name the Jarl and the hold; a faction with no sentence
    has guards in neither, as Skyrim's Orc and Skaal ones); place.json's crime faction row (written by `draft jail`, tools/places/draft/jail.py)
    gives it: a jail names its exterior prison marker (JAIL, and WAIT), its two evidence chests (STOL, PLCN) and the
    jail outfit (JOUT); the Owing names its return spot's prison marker (JAIL, and WAIT) and its stolen goods chest
    (STOL), with the Owing's line and the resist line that takes no surrender in the arrest dialogue (People.cs);
    the refs owned `<place>.crime` are owned by it;
  - services, one per give of the place record (newworld/story/data/db/place_give.jsonl) the person serves:
      trader-*        a vendor faction of ours (VENV hours from the person's work stop, VEND the vanilla vendor
                      list of that trade, VENC a merchant chest of ours in the place's chest cell, whose base is the
                      vanilla spouse/merchant chest of that trade with every levelled list flattened to fixed items;
                      a stocked place's chest holds its trader row's list and gold instead: tools/places/stock/plan.py)
                      plus our barter faction (BARTER_TALK) and the trade's vanilla Job faction (none for general
                      goods: JobMerchantFaction is never ours); a give that service_gates.json lists (opened
                      by a quest number) is not given BARTER_TALK: the quest seed adds its one line;
      trainer         a class of ours (the base's class with Teaches and the maximum training level) plus
                      our trainer faction (TRAIN_TALK, not for a give service_gates.json lists) and
                      JobTrainer<Skill>Faction;
      inn-room        the innkeeper's JobInnkeeperFaction and the rented bed: a bed ref of the place in
                      `room_bed`, owned by the innkeeper's vendor faction until rented (vanilla: the room's bed is
                      owned by the inn, and DialogueGeneric's rent-room line gives it to the player for a day);
      boat-stop, coach-stop, rootworm-stop  the stop's operator: a travel faction of ours per mode, which the travel
                      lines are conditioned on; the quest, topics and lines are build.py's `plan_travel` from the
                      network's routes (place-studio.md, Build: travel); shrine-blessing is build.py's
                      `plan_shrines` (place-studio.md, Build: shrines).
    A service's kind is the place record's give at its seq (place_give.jsonl): the record is the truth, the row's
    `kind` a copy for the reader.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from tools.places import service_gates

TEMPLATE = {  # routine kind -> the vanilla package copied (Skyrim.esm)
    "sleep": "Skyrim.esm:10F979",   # WhiterunBraithSleep21x12 (Sleep)
    "work": "Skyrim.esm:10FB3D",    # SolitudeTempleMinister0x8 (Sandbox)
    "wander": "Skyrim.esm:10FB3D",
    "sandbox": "Skyrim.esm:10FB3D",
    "eat": "Skyrim.esm:10C524",     # GuardRiftenEatDayShift20x4 (Eat)
    "patrol": "Skyrim.esm:10DE27",  # GuardRiftenBarracksPatrol (Patrol)
}
XMARKER_HEADING = "Skyrim.esm:000034"
# The generic linked-ref keywords (Skyrim.esm LinkCustom01..10) a drawn way's leg is keyed by: the actor's linked ref
# under that keyword starts the leg's marker chain, and the leg's package targets its linked ref with that keyword.
LINK_CUSTOM = ["Skyrim.esm:05D5E6", "Skyrim.esm:05D5E7", "Skyrim.esm:05D5E8", "Skyrim.esm:05D5FE", "Skyrim.esm:05D5FF",
               "Skyrim.esm:0B9502", "Skyrim.esm:0B9503", "Skyrim.esm:0B9504", "Skyrim.esm:0B9505", "Skyrim.esm:0B9506"]
WAY_UNITS_PER_MINUTE = 240.0   # a walker covers about 80 units a real second; a game minute is 3 real seconds
CHEST_CELL_LIGHT = "Skyrim.esm:0300E2"
IS_GUARD = "Skyrim.esm:086EEE"
STOCK_GUARD_DIALOGUE = "Skyrim.esm:02BE3B"  # GuardDialogueFaction: Skyrim's DialogueCrimeGuards speaks to it (the Jarl, the hold): never ours
# our guards' arrest dialogue (ArgoniaPlaces/Build/CrimeTalk.cs, as Dragonborn's DLC2DialogueCrimeGuards): one guard
# dialogue faction per law, our quest's speakers; our "go to jail" and resist topics; the words, arrest_talk.json
GUARD_TALK = {"native": "ArgoniaNWPlaces.esp:000E00", "foreign": "ArgoniaNWPlaces.esp:000E01"}
OUR_GO_TO_JAIL, OUR_RESIST = "ArgoniaNWPlaces.esp:000E0A", "ArgoniaNWPlaces.esp:000E0B"
ARREST_TALK = Path(__file__).with_name("arrest_talk.json")
JAIL_OUTFIT = "Skyrim.esm:028B60"  # BeggarOutfit: every vanilla hold crime faction's JOUT
TRAIN_TALK = "ArgoniaNWPlaces.esp:000F05"  # our trainers' own training line's faction (ServiceTalk.cs); never JobTrainerFaction
TRAINER_SKILL = {  # skill -> JobTrainer<Skill>Faction (Skyrim.esm)
    "Enchanting": "0E3A5B", "Restoration": "0E3A5A", "Illusion": "0E3A59", "Conjuration": "0E3A58", "Speech": "0E3A57",
    "Alchemy": "0E3A56", "Sneak": "0E3A55", "Lockpicking": "0E3A54", "Pickpocket": "0E3A53", "LightArmor": "0E3A52",
    "HeavyArmor": "0E3A51", "Smithing": "0E3A50", "Block": "0E3A4F", "Archery": "0E3A4E", "TwoHanded": "0E3A4D",
    "OneHanded": "0E3A4C", "Alteration": "0E3A4B", "Destruction": "0E3A4A"}
# a trainer class's highest level: Skyrim.esm's 46 trainer classes teach to 50 (Journeyman), 75 (Expert) or 90 (Master)
# and to nothing else (classtest); 50 is where the game's own Adept rank of a skill begins, so a record's Adept is it
TRAINER_LEVEL = {"Journeyman": 50, "Adept": 50, "Expert": 75, "Master": 90}
TRADE = {  # give -> (Job faction, vendor list FLST, merchant chest CONT copied), all Skyrim.esm
    "trader-general": ("051596", "06CB48", "0C644F"),
    "trader-blacksmith": ("05091D", "066333", "0C644B"),
    "trader-apothecary": ("05091C", "09379F", "0C644C"),
    "trader-spells": ("050921", "0937A1", "0C644E"),
    "trader-innkeeper": ("05091B", "0914F0", "0C644D"),
    "trader-fletcher": ("051592", "0937A8", "0B2035"),
    "trader-jeweller": ("0806A9", "0937A7", "0C644F"),
    "trader-clothier": ("0806A8", "0937A0", "0A6C04"),
    "trader-hunter": ("051599", "10D9D4", "0C644F"),
    "trader-bookseller": ("051599", "10C42E", "10C430"),
    "fence": ("0806AA", "06CB48", "0C644F"),
}
# A vendor list that names what the vendor does NOT trade (VENV's not-sell-buy flag): VendorItemsMisc (VendorNoSale,
# Key), the list of every general-goods vendor and fence of Skyrim.esm (Belethor, the Riverwood Trader, Bits and
# Pieces, the caravans, the guild's fences), all of which carry the flag; without it such a vendor trades only keys
# and shows an empty trade window. The other trades' lists name what they do trade.
SELLS_ALL_BUT_LIST = {"06CB48"}
# What each other vendor list names (its FLST's keywords, VendorItem<word>, read from Skyrim.esm). "A vendor will not sell
# items in this container unless they also match the vendor's buy/sell list" (the Creation Kit's own wiki, Faction): a
# ware outside the list lies in the chest and is never offered (stock/useful.hidden). A trader who deals in more than
# their trade's list (a fishmonger with scales for the alchemist) says whose list they use: the service's `deals`.
VENDOR_WORDS = {
    "066333": {"AnimalHide", "Arrow", "Weapon", "OreIngot", "Tool", "Armor"},
    "09379F": {"Recipe", "FoodRaw", "Potion", "Poison", "Ingredient", "Food", "AnimalPart"},
    "0937A1": {"Jewelry", "Clothing", "Scroll", "DaedricArtifact", "Staff", "SpellTome", "SoulGem", "Book"},
    "0914F0": {"FoodRaw", "Food"},
    "0937A8": {"Armor", "Weapon", "Tool", "Arrow"},
    "0937A7": {"Tool", "Gem", "Jewelry", "OreIngot"},
    "0937A0": {"Jewelry", "Clothing"},
    "10D9D4": {"AnimalPart", "AnimalHide", "FoodRaw"},
    "10C42E": {"SpellTome", "Book"},
}


def _bed_name(r: dict) -> str:
    """What a ref's base is called, lower case: a kit's own bed has its name in the kit table, not in the catalogue."""
    from tools.places.own_bases import KIT_STATICS
    return (r.get("base_edid") or (KIT_STATICS.get(r.get("base")) or {}).get("edid") or "").lower()


def vendor_list(service: dict) -> str:
    """The vendor list a trader's service uses: its trade's, or the trade it says it deals as."""
    return TRADE[service.get("deals") or service["kind"]][1]


def offered(flst: str, keywords) -> bool:
    """Whether a vendor of this list offers a ware of these keywords."""
    if flst in SELLS_ALL_BUT_LIST:
        return not {"VendorNoSale", "VendorItemKey"} & set(keywords or [])
    return bool({f"VendorItem{w}" for w in VENDOR_WORDS[flst]} & set(keywords or []))


JOB_INNKEEPER = "Skyrim.esm:05091B"
BARTER_TALK = "ArgoniaNWPlaces.esp:000F00"  # our traders' own barter line's faction (ServiceTalk.cs)
SERVICE_TALK = Path(__file__).resolve().parent / "service_talk.json"   # our sale line's words (ServiceTalk.cs)
MERCHANT_JOB = "051596"   # JobMerchantFaction, the general trader's job in TRADE: never given to our people
JOB_RENT_ROOM = "Skyrim.esm:09CC97"  # JobRentRoomFaction: rank -1 on a renting innkeeper
RENT_VOICES = "Skyrim.esm:03B4A5"  # the form list of voice types vanilla's rent offer is spoken in
RENT_WI = "Skyrim.esm:035D64"  # RentRoomScript's WI property, as on every vanilla innkeeper
PERSON_SERVES = set(TRADE) | {"trainer", "inn-room"}  # gives a person provides (the rest are refs or not built)
TRAVEL_STOP = {"boat-stop": "boat", "coach-stop": "coach", "rootworm-stop": "rootworm"}  # give -> travel mode
TRAVEL_TAG = {"boat": "Boatman", "coach": "Carter", "rootworm": "RootTender"}  # the operator faction's editor id word
DEFAULT_RADIUS = 512
SLEEP_RADIUS = 256



def trainer_of(detail: str) -> tuple[str | None, str | None]:
    """A trainer give's level and skill from its words ("Journeyman One-handed (the levy's leader)", "Speech, Expert, a
    factor", "the captain, an Adept trainer in Block"): the first word of a level the game's trainers have, wherever it
    stands, else None, which the draft check and the build refuse; the skill as people write it, "One-handed" or
    "Light Armour" as well as "OneHanded"."""
    words = detail.split()
    norm = {k.lower(): k for k in TRAINER_SKILL} | {"marksman": "Archery"}   # the skill's name in Skyrim's own classes
    flat = [w.strip("(),.;:").replace("-", "").lower().replace("armour", "armor") for w in words]
    level = next((w.capitalize() for w in flat if w.capitalize() in TRAINER_LEVEL), None)
    return level, next((norm[w] for w in flat + [a + b for a, b in zip(flat, flat[1:])] if w in norm), None)

def sk(local: str) -> str:
    return f"Skyrim.esm:{local}"


def walked_things(things: list[dict], bases: dict) -> list[dict]:
    """Only a walked piece (a deck, walkway, pier, platform or floor plate, its deck measured from its mesh's
    triangles: geom.walk) is stood on; a fire pit, brazier, crate or rock never, whatever its box."""
    from tools.places.draft import geom
    return [t for t in things if t.get("walk") is not None or geom.walk(bases.get(t.get("base")) or {}) is not None]


def stop_height(x: float, y: float, things: list[dict], bases: dict, ground_z, walked: bool = False) -> float:
    """Where one stands at (x, y): the deck of a walked piece built there (a pier, a walkway), by the jail's own test
    (tools/places/draft/jail.py `stand`, the pieces' whole footprints), else the land (`ground_z(x, y)`). `walked`:
    `things` are already walked_things (a plan's many stops sort the place's pieces once, never once a stop: 24 s of
    Helstrom's plan, 2026-12-19)."""
    from tools.places.draft import jail as dj
    if not walked:
        things = walked_things(things, bases)
    if not things:
        return ground_z(x, y)
    g = type("G", (), {"height": staticmethod(ground_z), "water": staticmethod(lambda x_, y_: None)})
    return float(dj.stand(x, y, things, bases, g)[0])


class Bad(Exception):
    """A fault of one person's row: listed as a problem, the rest still planned."""


def plan(P: dict, S: dict, ids, facts: dict, notes: list[str]) -> dict:
    from tools.places.build import DB, cell_of, jsonl
    pid = P["place"]["place_id"]
    people = P["people"]
    if not people:
        return {}
    give_kind = {g["seq"]: g["give_kind_id"] for g in jsonl(DB / "place_give.jsonl") if g["place_id"] == pid}
    by_id = S["by_id"]
    # each person's own look (tools/places/looks.py), written into their record by People.cs and baked by faces.py
    from tools.places import looks
    look_cfg, look_parts = looks.load(), looks.load_parts()
    src_rows = looks.PEOPLE / f"{pid}.json"
    look_rows = {r["id"]: r for r in json.loads(src_rows.read_text())["people"]} if src_rows.exists() else {}
    # the name the game shows: everyone's own, a guard's the place's guard name (identities.shown_name)
    from tools.places import identities
    shown = {i: identities.shown_name(pid, r) for i, r in identities.read(pid).items() if r.get("name")}
    # every face of the place drawn together, so no two read alike at walking distance (looks.place_looks); a person
    # whose face is made is given the look it was made from
    from tools.places import faces
    drawn = [look_rows[p["id"]] for p in people if p["id"] in look_rows]
    place_look = looks.place_looks(look_cfg, look_parts, drawn, made=faces.made_looks(pid, drawn))
    # every voice of the place dealt together, by age and standing, so neighbours and households differ (voices.deal)
    from tools.places import voices
    place_voice = voices.deal(pid, [look_rows[p["id"]] for p in people if p["id"] in look_rows])
    out = {"service_talk": json.loads(SERVICE_TALK.read_text()),
           "crime_faction": {"fk": ids("fact:crime"), "edid": f"ANP_{pid}_CrimeFaction", "name": f"{pid} crime"},
           "factions": [], "classes": [], "containers": [], "npcs": [], "packages": [], "actors": [], "markers": [],
           "owned_beds": [], "chest_cell": None}

    by_src = {(r["space"], r.get("src")): r for r in S["refs"] if r.get("src")}

    def find_ref(at: dict):
        """A ref of the place named by our id, or by its source key within a copied space."""
        return by_id.get(at.get("ref")) or by_src.get((at.get("space", "exterior"), at.get("ref")))

    jail = jail_plan(P, by_id, pid)
    if jail and jail.get("owing"):
        jail["owing"]["info"] = ids("info:owing")   # the Owing's line, an INFO of ours in vanilla's "go to jail" topic
    if jail:
        law = "native" if jail.get("owing") else "foreign"
        jail["talk"] = {"law": law, "words": json.loads(ARREST_TALK.read_text())[law]}
        out["crime_faction"]["jail"] = jail
    crime_row = next((f for f in (P["place"].get("factions") or []) if f.get("kind") == "crime"), None) or {}
    for k in ("law", "law_why"):
        if crime_row.get(k):
            out["crime_faction"][k] = crime_row[k]
    persons = {p["id"] for p in P.get("people") or []}
    for r in S["refs"]:  # a ref the place owns by the crime faction (the jail's evidence chests), or one of its people
        if r.get("owner") == f"{pid}.crime":
            r["owner"] = out["crime_faction"]["fk"]
        elif isinstance(r.get("owner"), str) and r["owner"] in persons:   # a person's own chest (a hearing's award)
            r["owner"] = ids(f"npc:{r['owner']}")

    steps: dict = {}  # cell -> its built heights in steps: the world's, with the place's land patches over them

    def ground_z(x, y):
        """The built land's height under a point, between the cell's vertices as check reads it back."""
        from tools.places.build import CELL, QUAD, cell_steps
        cx, cy = cell_of(x, y)
        if (cx, cy) not in steps:
            c = facts["by_cell"].get((cx, cy))
            st = None
            if c and c.get("deltas"):
                st = cell_steps(c).astype(float)
                for (gx, gy), v in (facts.get("patched") or {}).items():
                    if 0 <= gx - cx * 32 <= 32 and 0 <= gy - cy * 32 <= 32:
                        st[gy - cy * 32, gx - cx * 32] = v
            steps[(cx, cy)] = st
        st = steps[(cx, cy)]
        if st is None:
            raise Bad(f"people.jsonl: a stop at {x:.0f}, {y:.0f} is off the land the place reaches: give it a height ([x, y, z])")
        fx, fy = (x - cx * CELL) / QUAD, (y - cy * CELL) / QUAD
        i, j = min(int(fx), 31), min(int(fy), 31)
        u, v = fx - i, fy - j
        return float(st[j, i] * (1 - u) * (1 - v) + st[j, i + 1] * u * (1 - v) + st[j + 1, i] * (1 - u) * v + st[j + 1, i + 1] * u * v) * 8.0

    def norm_at(at: dict) -> dict:
        at = dict(at)
        if at.get("ref") and find_ref(at) is not None:
            r = find_ref(at)
            at["ref"] = r["id"]
            return at
        if at.get("ref"):  # a source ref the copy did not keep: the space's first furniture stands in, noted
            notes.append(f"people.jsonl: stop ref {at['ref']} in {at.get('space')} is not in the place; its space's first furniture is used")
            at.pop("ref")
        if at.get("pos") is None:  # a stop that names only a space: where one arrives in it, else its first furniture
            sp = at.get("space", "exterior")
            rs = [r for r in S["refs"] if r["space"] == sp]
            fk_in = {r["fk"] for r in rs}
            # a door into it, never a prison marker (its teleport is an arrest's, not a way in)
            land = sorted((r for r in S["refs"] if (r.get("teleport") or {}).get("to") in fk_in and r.get("kind") != "marker"),
                          key=lambda r: r["id"])
            if land:
                at["pos"] = [float(v) for v in land[0]["teleport"]["pos"]]
                return at
            r = next((r for r in rs if r.get("kind") == "furniture"), rs[0] if rs else None)
            if r is None:
                raise Bad(f"people.jsonl: stop in {sp}, which has no refs")
            at["ref"] = r["id"]
            return at
        if len(at["pos"]) == 2:
            if at.get("space", "exterior") != "exterior":
                raise Bad(f"people.jsonl: a stop in {at['space']} at {at['pos']} has no height: a room has no ground to "
                          f"seat it on; give [x, y, z] or name a ref")
            at["pos"] = [at["pos"][0], at["pos"][1], stand_z(*at["pos"])]
        return at

    walked: dict = {}
    heights: dict = {}   # each spot's height measured once a plan (the same stop is asked by several packages)

    def stand_z(x, y):
        if (x, y) not in heights:
            heights[(x, y)] = _stand_z(x, y)
        return heights[(x, y)]

    def _stand_z(x, y):
        """A 2-D stop's height: the deck of the walked piece under it (a pier, a walkway: jail.stand, the pieces'
        whole footprints), else the built land."""
        if "things" not in walked:
            try:
                from tools.places.draft.stages import Standing
                st = Standing(pid)
                walked["things"] = walked_things([r for r in st.ext if not r.get("removed")], st.bases)
                walked["bases"] = st.bases
            except Exception:  # noqa: BLE001  no draft bundle to read the pieces from: the land alone
                walked["things"], walked["bases"] = [], {}
        return stop_height(x, y, walked["things"], walked["bases"], ground_z, walked=True)

    def place_at(at: dict, why: str) -> str:
        """A routine stop's target: the named ref of the place, else a persistent XMarkerHeading of ours there, turned to
        the stop's `facing`."""
        at = norm_at(at)
        if at.get("ref"):
            r = by_id.get(at["ref"])
            if r is None:
                raise Bad(f"people.jsonl: {why}: ref {at['ref']} is not in the place")
            r["persistent"] = True
            return r["fk"]
        key = f"marker:{why}"
        fk = ids(key)
        if fk in by_fk:   # the same stop asked again (a vendor faction's place is its keeper's work stop)
            return fk
        sp = at.get("space", "exterior")
        # `facing`: the way the person faces standing there, in degrees of the game's heading (0 north, 90 east), as
        # the marker's turn: a keeper faces the way a buyer comes in
        turn = math.radians(float(at.get("facing") or 0.0)) % (2 * math.pi)
        out["markers"].append({"fk": fk, "base": XMARKER_HEADING, "space": sp, "pos": at["pos"], "rot": [0.0, 0.0, round(turn, 5)],
                               "cell": list(cell_of(*at["pos"][:2])) if sp == "exterior" else None})
        by_fk[fk] = out["markers"][-1]
        return fk

    def first_stop(p: dict):
        """Where a person is first: their first routine stop with a place, else their patrol's first point."""
        at = next((st["at"] for st in p.get("routine") or [] if st.get("at")), None)
        if at is None:
            pts = p.get("patrol") or []
            pts = (pts.get("points") or []) if isinstance(pts, dict) else pts
            at = (pts[0] if isinstance(pts[0], dict) else {"pos": pts[0]}) if pts else None
        return at

    made = {}
    by_fk = {r["fk"]: r for r in S["refs"]}  # with the markers made here: what a patrol's chain links
    taken_beds = set()
    sleepers: dict = {}  # bed id -> how many sleep in it (a couple's double bed: two)
    for q in people:
        b = q.get("bed") if isinstance(q, dict) else None
        r = find_ref(b) if isinstance(b, dict) else by_id.get(b) if isinstance(b, str) else None
        if r is not None:
            taken_beds.add(r["id"])
            sleepers[r["id"]] = sleepers.get(r["id"], 0) + 1
    shared: dict = {}  # bed id -> the faction that owns it, when more than one sleeps in it

    def one(p):
        who = p["id"]
        npc_fk = ids(f"npc:{who}")
        if isinstance(p.get("bed"), dict):
            b = find_ref(p["bed"])
            p["bed"] = b["id"] if b else p["bed"]["ref"]
        packs = []
        patrol_start = None
        way_links = []   # {ref, keyword}: each drawn way's first marker, under its leg's keyword
        for i, st in enumerate(p.get("routine", [])):
            kind = st["kind"]
            if kind not in TEMPLATE:
                raise Bad(f"people.jsonl: {who}: routine kind {kind!r} (known: {sorted(TEMPLATE)})")
            fk = ids(f"pack:{who}:{i}")
            row = {"fk": fk, "edid": f"ANP_{pid}_{_edid(who)}_{kind}{i}", "from": TEMPLATE[kind], "kind": kind,
                   "hour": int(st["start"]), "minutes": int(round(float(st["hours"]) * 60)), "days": st.get("days")}
            if kind == "work" and p.get("services") and ((st.get("at") or {}).get("space") or "exterior") != "exterior":
                row["unlock_at_start"] = True   # a service-giver's room opens at the hour, loaded or not
            if kind == "patrol" and patrol_start is not None:
                row["target_linked"] = True  # a second patrol stop of the day walks the same chain
            elif kind == "patrol":
                pts = p.get("patrol") or []
                loop = True
                if isinstance(pts, dict):
                    loop = pts.get("loop", True)
                    pts = pts.get("points") or []
                if len(pts) < 2:
                    raise Bad(f"people.jsonl: {who}: a patrol needs two or more patrol points")
                chain = [place_at(pt if isinstance(pt, dict) else {"pos": pt}, f"{who}:patrol{j}") for j, pt in enumerate(pts)]
                for a, b in zip(chain, chain[1:] + (chain[:1] if loop else [])):
                    m = by_fk[a]
                    if any(not ln.get("keyword") for ln in m.get("linked") or []):
                        # the game walks a patrol by each marker's one linked ref without a keyword: a second is never taken
                        raise Bad(f"people.jsonl: {who}: patrol point {chain.index(a)} names a ref that already leads on "
                                  f"(a route crossing itself, or another route's point): give that point a pos of its own")
                    m.setdefault("linked", []).append({"ref": b, "keyword": ""})
                # vanilla: the Patrol template's input 0 is PackageTargetLinkedReference with no keyword, and the
                # actor's own linked ref (no keyword) names the first marker of the chain
                row["target_linked"] = True
                patrol_start = chain[0]
            else:
                at = st["at"]
                if kind == "sleep" and p.get("bed"):
                    at = {"ref": p["bed"]}
                row["location"] = {"ref": place_at(at, f"{who}:{i}"),
                                   "radius": int(at.get("radius", SLEEP_RADIUS if kind == "sleep" else DEFAULT_RADIUS))}
            way = st.get("route") or []
            if way and kind != "patrol" and (st.get("at") or {}).get("space", "exterior") == "exterior":
                # a way drawn into this stop is walked as drawn, the way Bethesda sends someone along a given route: a
                # patrol over a chain of markers laid on the drawn points, scheduled from the stop's hour for as long
                # as the walk takes and listed before the stop, whose own package then takes over at its end
                if len(way_links) >= len(LINK_CUSTOM):
                    raise Bad(f"people.jsonl: {who}: more than {len(LINK_CUSTOM)} drawn ways")
                kw = LINK_CUSTOM[len(way_links)]
                chain = [place_at({"space": "exterior", "pos": [float(v) for v in q[:3]] if len(q) >= 3 else [float(q[0]), float(q[1])]},
                                  f"{who}:{i}:way{j}") for j, q in enumerate(way)]
                for a, b in zip(chain, chain[1:]):
                    by_fk[a].setdefault("linked", []).append({"ref": b, "keyword": ""})
                pts = [by_fk[c]["pos"] for c in chain]
                length = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(pts, pts[1:]))
                minutes = int(min(120, max(10, round(length / WAY_UNITS_PER_MINUTE) + 10)))
                wfk = ids(f"pack:{who}:{i}:way")
                out["packages"].append({"fk": wfk, "edid": f"ANP_{pid}_{_edid(who)}_way{i}", "from": TEMPLATE["patrol"], "kind": "way",
                                        "hour": int(st["start"]), "minutes": minutes, "days": st.get("days"),
                                        "target_linked": True, "link_keyword": kw})
                packs.append(wfk)
                way_links.append({"ref": chain[0], "keyword": kw})
            out["packages"].append(row)
            packs.append(fk)
        home = p.get("home_at") or first_stop(p)
        if home:
            fk = ids(f"pack:{who}:home")
            out["packages"].append({"fk": fk, "edid": f"ANP_{pid}_{_edid(who)}_home", "from": TEMPLATE["sandbox"], "kind": "sandbox",
                                    "hour": -1, "minutes": 0, "location": {"ref": place_at(home, f"{who}:home"), "radius": DEFAULT_RADIUS}})
            packs.append(fk)
        if p.get("bed"):
            bed = by_id.get(p["bed"])
            if bed is None:
                raise Bad(f"people.jsonl: {who}: bed {p['bed']} is not in the place")
            owner = npc_fk
            if sleepers.get(bed["id"], 0) > 1:
                # a bed two sleep in (a couple's) is owned by their household's faction (the one stock owns a
                # household's things by), as a reference's ownership is one person or one faction: each sleeper is in
                # it, so the bed is each one's own
                if bed["id"] not in shared:
                    hid = (p.get("household") or {}).get("id") or bed["id"]
                    fk = ids(f"fact:household:{hid}")
                    shared[bed["id"]] = {"fk": fk, "edid": f"ANP_{pid}_Household_{_edid(hid)}", "name": f"{hid} household"}
                    if not any(f["fk"] == fk for f in out["factions"]):
                        out["factions"].append({**shared[bed["id"]]})
                owner = shared[bed["id"]]["fk"]
            bed["owner"] = owner
            bed["persistent"] = True
            if not any(o["bed"] == bed["fk"] for o in out["owned_beds"]):
                out["owned_beds"].append({"bed": bed["fk"], "owner": owner})
        for spare in p.get("owns_beds", []):
            # a bed the person owns and nobody sleeps in (a spare mat kept until a quest gives it away): theirs, so it
            # reads as owned to anyone else
            bed = find_ref(spare) if isinstance(spare, dict) else by_id.get(spare)
            if bed is None:
                raise Bad(f"people.jsonl: {who}: owned bed {spare} is not in the place")
            if bed["id"] in sleepers:
                raise Bad(f"people.jsonl: {who}: owned bed {bed['id']} is slept in; owns_beds names a bed nobody sleeps in")
            bed["owner"] = npc_fk
            bed["persistent"] = True
            if not any(o["bed"] == bed["fk"] for o in out["owned_beds"]):
                out["owned_beds"].append({"bed": bed["fk"], "owner": npc_fk})
        factions =[{"faction": out["crime_faction"]["fk"], "rank": 0}]
        if p.get("bed") and by_id.get(p["bed"]) is not None and by_id[p["bed"]]["id"] in shared:
            factions.append({"faction": shared[by_id[p["bed"]]["id"]]["fk"], "rank": 0})
        for fr in p.get("faction_ranks", []):
            f = fr["faction"]
            if f == f"{pid}.crime" or f.startswith(f"{pid}.vendor"):
                continue  # the crime faction is every person's; vendor factions come from the services
            if f.startswith(f"{pid}."):  # a faction of the place (town, guard, ...): one of ours per name
                name = f.split(".", 1)[1]
                if name not in made:
                    made[name] = {"fk": ids("fact:town" if name == "town" else f"fact:{name}"),
                                  "edid": f"ANP_{pid}_{_edid(name).title()}Faction", "name": f"{pid} {name}"}
                    out["factions"].append({**made[name]})
                f = made[name]["fk"]
            elif ":" not in f:
                raise Bad(f"people.jsonl: {who}: faction {f!r} is neither a form key nor a faction of {pid}")
            factions.append({"faction": f, "rank": int(fr.get("rank", 0))})
        hostile = p.get("aggression") == "aggressive"
        # a hostile place's people who do not fight (fights false) belong to its camp as its fighters do: the town
        # faction, Ally to itself, and no crime faction (they report nothing)
        camp = hostile or p.get("fights") is False
        if camp:
            # a hostile place's fighters are built as Skyrim's bandits: no crime faction (a crime faction's members keep the
            # peace with a player who owes it nothing) and no guard's factions, but in the place's town faction, which every
            # other person of the place and every quest person the quest form places there share (questform: a person
            # placed in a hostile-held place takes its town faction), made Ally to itself as BanditFaction is: so they fall
            # on strangers (VeryAggressive attacks the neutral) and never on their own camp
            factions = [f for f in factions if f["faction"] != out["crime_faction"]["fk"]]
            if "town" not in made:
                made["town"] = {"fk": ids("fact:town"), "edid": f"ANP_{pid}_TownFaction", "name": f"{pid} town"}
                out["factions"].append({**made["town"]})
            town = next(f for f in out["factions"] if f["fk"] == made["town"]["fk"])
            town["relations"] = [{"faction": town["fk"], "reaction": "Ally"}]
            factions.append({"faction": town["fk"], "rank": 0})
        if p.get("role") == "guard" and not hostile:
            # our arrest lines (pay, resist, the Owing or the cell) only where there is a sentence to serve: the law's
            # guard dialogue faction; a place with none has guards in no dialogue faction, as Skyrim's Orc strongholds
            factions += [{"faction": IS_GUARD, "rank": 0}] + ([{"faction": GUARD_TALK[jail["talk"]["law"]], "rank": 0}] if jail else [])
        cls = None
        gives = []
        scripts, voice_list, travel = [], None, {}
        for sv in p.get("services", []):
            g = give_kind.get(sv.get("seq"), sv.get("give_kind_id") or sv["kind"])
            gate = service_gates.opened_by(pid, sv.get("seq"))   # a quest number opens it: no talk faction here, the quest seed adds the line
            if g in TRADE:
                job, _, chest = TRADE[g]
                flst = vendor_list(sv)
                chest_base = ids(f"cont:{who}:{g}")
                out["containers"].append({"fk": chest_base, "edid": f"ANP_{pid}_{_edid(who)}_Chest", "from": sk(chest),
                                          "who": who, "give": g})
                if out["chest_cell"] is None:
                    out["chest_cell"] = {"fk": ids("space:chests"), "edid": f"ANP_{pid}_MerchantChests", "light": CHEST_CELL_LIGHT}
                chest_ref = ids(f"ref:chest:{who}:{g}")
                out["markers"].append({"fk": chest_ref, "base": chest_base, "space": "__chests__", "pos": [0.0, 0.0, 0.0],
                                       "rot": [0.0, 0.0, 0.0], "cell": None})
                where = vendor_where(p, who, place_at, g)
                # its hours are the work stops at the place it trades, as a Skyrim keeper's package in the shop
                works = [st for st in p.get("routine", []) if st.get("kind") == "work" and st.get("at")]
                spot = max(works, key=lambda st: float(st.get("hours") or 0))["at"].get("pos") if works else None   # a stall, by its point
                at_where = [st for st in works if (st["at"].get("space", "exterior") == where.get("cell")
                                 or ("ref" in where and spot and st["at"].get("pos") == spot)
                                 or ("ref" in where and place_at(st["at"], f"{who}:{p['routine'].index(st)}") == where["ref"]))]
                start, end = vendor_hours(at_where or p.get("routine", []))
                fk = ids(f"fact:vendor:{who}:{g}")
                # every trader buys stolen goods (owner, #128 item 29): Skyrim's fences differ from its other traders
                # only in the vendor values' Only Buys Stolen Items byte (VENV offset 8; set on its nine
                # ServicesThievesGuild* factions, clear on the rest, measured from Skyrim.esm)
                out["factions"].append({"fk": fk, "edid": f"ANP_{pid}_{_edid(who)}_{g}", "name": f"{p.get('name') or who} ({g})",
                                        "vendor": {"list": sk(flst), "chest": chest_ref, "start": start, "end": end,
                                                   "stolen_only": True, "not_sell_buy": flst in SELLS_ALL_BUT_LIST,
                                                   "where": where}})
                # the barter line is our own (ServiceTalk.cs): one line, never Random, for our barter faction inside
                # the vendor faction's hours (GetOffersServicesNow); never JobMerchantFaction, so no vanilla barter
                # line (Random, shown in only some conversations) passes for our people; the trade's job faction
                # stays for the trade's other vanilla lines
                factions += [{"faction": fk, "rank": 0}] + ([{"faction": sk(job), "rank": 0}] if job != MERCHANT_JOB else [])
                if not gate and not any(f["faction"] == BARTER_TALK for f in factions):
                    factions.append({"faction": BARTER_TALK, "rank": 0})
                gives.append(g)
            elif g == "trainer":
                skill, level = sv.get("skill"), sv.get("level")
                if not skill:  # "Expert Restoration (a tree-minder)"
                    level, skill = trainer_of(sv.get("detail") or "")
                if level not in TRAINER_LEVEL and not str(level).isdigit():
                    raise Bad(f"people.jsonl: {who}: trainer level {level!r} (Skyrim's trainers: {sorted(TRAINER_LEVEL)})")
                if skill not in TRAINER_SKILL:
                    raise Bad(f"people.jsonl: {who}: trainer skill {skill!r} (known: {sorted(TRAINER_SKILL)})")
                cls = {"fk": ids(f"clas:{who}"), "edid": f"ANP_{pid}_{_edid(who)}_Class", "teaches": skill,
                       "max_level": TRAINER_LEVEL.get(level) or int(level)}
                out["classes"].append(cls)
                # our own training line (ServiceTalk.cs): our trainer faction and the skill's faction, never
                # JobTrainerFaction, so none of Skyrim's Random training lines passes for our people
                factions += ([] if gate else [{"faction": TRAIN_TALK, "rank": 0}]) + [{"faction": sk(TRAINER_SKILL[skill]), "rank": 0}]
                gives.append(g)
            elif g == "inn-room":
                rb = by_id.get(sv.get("room_bed", "")) if sv.get("room_bed") else None
                rent = (P["place"].get("stations") or {}).get("rent_bed")
                if rb is None and rent:  # place.json stations.rent_bed: the inn's bed kept for renting
                    rb = find_ref(rent) if isinstance(rent, dict) else by_id.get(rent)
                    if rb is None:
                        raise Bad(f"place.json: stations.rent_bed {rent} is not in the place")
                if rb is None:  # vanilla: a bed of the inn no resident sleeps in (the innkeeper's own house, else where they work)
                    hb = by_id.get(p.get("bed") or "")
                    inn = hb["space"] if hb else (p.get("work") or {}).get("space") or p.get("home")
                    rb = next((r for r in S["refs"] if r["space"] == inn and r is not hb and r["id"] not in taken_beds
                               and r.get("kind") == "furniture" and "bed" in _bed_name(r)), None)
                if rb is None:
                    beds = sorted(r.get("src") or r["id"] for r in S["refs"] if r["space"] == inn and r.get("kind") == "furniture"
                                  and "bed" in _bed_name(r))
                    raise Bad(f"people.jsonl: {who}: inn-room has no bed to rent: set room_bed, or leave a bed of {inn} that no "
                              f"resident sleeps in (its beds {beds} are all residents')")
                rb["persistent"] = True
                rb["owner_inn_of"] = who  # owned by the innkeeper's vendor faction (set below)
                # the vanilla innkeeper (Dagur, Faida): JobRentRoomFaction at rank -1, the Innkeeper job faction,
                # RentRoomScript(Bed = the room's bed ref, WI = WIRentRoom...) and a voice of form list 03B4A5
                # (RentVoices: Male/Female Commoner and Argonian). The offer INFO 079B1A reads JobRentRoomFaction only;
                # the innkeeper's barter is our own line (BARTER_TALK), never vanilla's through JobMerchantFaction.
                for fa, rank in ((JOB_RENT_ROOM, -1), (JOB_INNKEEPER, 0)):
                    if not any(f["faction"] == fa for f in factions):
                        factions.append({"faction": fa, "rank": rank})
                scripts.append({"name": "RentRoomScript", "props": [{"name": "Bed", "type": "object", "value": rb["fk"]},
                                                                    {"name": "WI", "type": "object", "value": RENT_WI}]})
                # People.cs picks: the base's own voice when it is in the list, else the list's voice of its sex
                # (Argonian for an Argonian race, else Commoner)
                voice_list = RENT_VOICES
                gives.append(g)
            elif g in TRAVEL_STOP:
                mode = TRAVEL_STOP[g]
                fk = ids(f"fact:{mode}:{who}")
                out["factions"].append({"fk": fk, "edid": f"ANP_{pid}_{TRAVEL_TAG[mode]}_{_edid(who)}",
                                        "name": f"{p.get('name') or who} ({TRAVEL_TAG[mode].lower()})"})
                factions.append({"faction": fk, "rank": 0})
                travel[mode] = fk
                gives.append(g)
            else:
                notes.append(f"{who}: service {g} is not a person's to give here (built by refs, or not built yet)")
        # the rented bed: owned by the inn (the innkeeper's vendor faction)
        for r in S["refs"]:
            if r.pop("owner_inn_of", None) == who:
                vf = next((f for f in out["factions"] if f["fk"] in {x["faction"] for x in factions} and f.get("vendor")), None)
                r["owner"] = vf["fk"] if vf else out["crime_faction"]["fk"]
                out["owned_beds"].append({"bed": r["fk"], "owner": r["owner"], "rented": True})
        spot = p.get("placed_at") or first_stop(p)
        if spot is None:
            raise Bad(f"people.jsonl: {who}: no routine stop to place them at")
        pos, space = _spot(norm_at(spot), by_id)
        seen_f: set = set()  # one rank per faction: a service's faction the row also lists is the same membership
        factions = [f for f in factions if not (f["faction"] in seen_f or seen_f.add(f["faction"]))]
        out["npcs"].append({"fk": npc_fk, "edid": f"ANP_{pid}_{_edid(who)}", "name": shown.get(who) or p.get("name") or who, "from": p["base_from"],
                            "level": int(p.get("level", 10)), "factions": factions, "packages": packs,
                            "class": cls["fk"] if cls else None, "gives": gives, "role": p.get("role"), "id": who,
                            **({"scripts": scripts} if scripts else {}), **({"voice_list": voice_list} if voice_list else
                               {"voice_type": place_voice[who]} if who in place_voice else {}),
                            **({"travel": travel} if travel else {}),
                            **({"aggression": p["aggression"]} if p.get("aggression") else {}),
                            **({"crime": False} if camp else {}),
                            **({"fights": False} if p.get("fights") is False else {}),
                            **({"aggro_radius": [int(v) for v in p["aggro_radius"]]} if hostile and p.get("aggro_radius") else {}),
                            **({"look": place_look[who]} if who in place_look else {})})
        out["actors"].append({"fk": ids(f"actor:{who}"), "base": npc_fk, "space": space, "pos": pos, "rot": [0.0, 0.0, 0.0],
                              "cell": list(cell_of(*pos[:2])) if space == "exterior" else None, "person": who,
                              **({"linked": ([{"ref": patrol_start, "keyword": ""}] if patrol_start else []) + way_links}
                                 if patrol_start or way_links else {})})
    from tools.places.build import problem
    for p in people:
        try:
            one(p)
        except Bad as e:
            problem(str(e))
        except (KeyError, TypeError, ValueError, IndexError, AttributeError) as e:  # a row of a shape not read: never a crash
            problem(f"people.jsonl: {p.get('id') if isinstance(p, dict) else p}: a row the builder cannot read "
                    f"({type(e).__name__}: {e}); the person row's shape is in place-studio.md, Place files")
    if jail and jail.get("owing"):
        # native law's resist: the guards take no surrender (an INFO of ours first in vanilla's resist topic, said only
        # by this faction's guards, running TIF_ARG_NoSurrender with the place's guard faction)
        guards = made.get("guard")
        if guards is None:
            problem(f"people.jsonl: {pid}: native law's guards share no guard faction of the place ({pid}.guard), which "
                    f"the resist line makes the player's enemy")
        else:
            jail["resist"] = {"topic": RESIST_TOPIC, "info": ids("info:resist"), "reply": RESIST_REPLY,
                              "script": RESIST_SCRIPT, "guards": guards["fk"]}
    return out


OWING_PROMPT = "I'll work off the Owing."                       # the player's line, in place of "go to jail"
OWING_REPLY = "Then your hands belong to the town until the debt is paid."  # the guard's answer (no voice: a subtitle)
OWING_LINE = "Skyrim.esm:020F99"   # vanilla's "go to jail" line whose fragment keeps the player's belongings (Winterhold)
GO_TO_JAIL = "Skyrim.esm:0267DD"   # DGCrimeGoToJail, the arrest dialogue's "go to jail" topic
RESIST_TOPIC = "Skyrim.esm:0267DC"  # DGCrimeResistArrest, the arrest dialogue's resist topic
RESIST_SCRIPT = "TIF_ARG_NoSurrender"  # papyrus/: SetPlayerResistingArrest() and the guard faction made the player's enemy
RESIST_REPLY = "You refused the Owing. There is no second offer."  # the guard's answer (no voice: a subtitle)


VENDOR_REACH = 256   # a stall trader trades this far from their stall, as Alvor at his forge's work marker


def vendor_where(p: dict, who: str, place_at, trade: str | None = None) -> dict:
    """Where a trader trades (the vendor faction's PLVD), as every vendor faction of Skyrim.esm names one: a keeper
    with a room trades in that room (the shop's cell, as Belethor's and the Riverwood Trader's); a stall trader within
    reach of their stall (their main work stop's target, as Alvor's forge marker); one who sells at two places of
    their day (their service's `sells: "near_self"`: a morning stand and an afternoon shop) and anyone else near
    themselves, over every work stop's hours; one who works longer elsewhere than they sell names the room they sell in
    (`sells: "<space>"`: a councillor who deals at home in the afternoon)."""
    work = [(i, st) for i, st in enumerate(p.get("routine") or []) if st.get("kind") == "work" and st.get("at")]
    sells = next((s["sells"] for s in p.get("services") or [] if s.get("sells") and trade in (None, s.get("kind"))), None)
    if not work or sells == "near_self":
        return {"near_self": 512}
    if sells:
        return {"cell": sells}
    i, st = max(work, key=lambda w: (float(w[1].get("hours") or 0), -w[0]))
    sp = st["at"].get("space", "exterior")
    if sp != "exterior":
        return {"cell": sp}
    return {"ref": place_at(st["at"], f"{who}:{i}"), "radius": max(VENDOR_REACH, int(st["at"].get("radius") or 0))}


def vendor_hours(routine: list[dict]) -> tuple[int, int]:
    """A trader's VENV hours: from the first work stop's start to the last work stop's end, so every hour the routine
    puts them at work they trade (a split day, 8 to 9 and 10 to 15, trades 8 to 15); 8 to 20 with no work stop."""
    work = [s for s in routine if s["kind"] == "work"]
    if not work:
        return 8, 20
    work.sort(key=lambda s: (int(s["start"]) - 4) % 24)  # the day starts at four, so a stop past midnight comes last
    first, last = work[0], work[-1]
    a = int(first["start"])
    span = (int(last["start"]) - a) % 24 + int(round(float(last["hours"])))
    # Skyrim.esm's 145 vendor factions never wrap midnight: a whole day is 0 to 24, a day running on past it ends at 24
    return (0, 24) if span >= 24 else (a, min(24, a + span))


def jail_plan(P: dict, by_id: dict, pid: str) -> dict | None:
    """The crime faction's sentence from place.json's crime row (`draft jail` writes it). A jail: JAIL and WAIT the
    exterior prison marker, STOL and PLCN the evidence chests, JOUT vanilla's jail outfit. The Owing: JAIL and WAIT
    the return spot's prison marker, STOL its stolen goods chest, and its line in the arrest dialogue (`owing`).
    None for a place with neither. A row it names that is not in the place is a problem, and the faction then has
    no sentence."""
    from tools.places.build import problem
    row = next((f for f in (P["place"].get("factions") or []) if f.get("kind") == "crime"), None) or {}
    jail, ow = row.get("jail"), row.get("owing")
    if not jail and not ow:
        return None
    names = ({k: jail.get(k) for k in ("exterior", "marker", "stolen", "inventory")} if jail else
             {"exterior": ow.get("return"), "marker": ow.get("work"), "stolen": ow.get("stolen"), "bed": ow.get("bed")})
    got = {k: by_id.get(v or "") for k, v in names.items()}
    gone = sorted(k for k, v in got.items() if v is None)
    if gone:
        problem(f"place.json: {pid}.crime {'jail' if jail else 'owing'} names {', '.join(f'{k} {names[k]}' for k in gone)}, "
                f"not in the place: run `draft jail {pid}`")
        return None
    for r in got.values():
        r["persistent"] = True  # markers and the chests a faction names are persistent, as vanilla's
    if jail:
        return {"exterior": got["exterior"]["fk"], "wait": got["exterior"]["fk"], "stolen": got["stolen"]["fk"],
                "inventory": got["inventory"]["fk"], "marker": got["marker"]["fk"], "space": jail.get("space"), "outfit": JAIL_OUTFIT}
    return {"exterior": got["exterior"]["fk"], "wait": got["exterior"]["fk"], "stolen": got["stolen"]["fk"],
            "marker": got["marker"]["fk"], "bed": got["bed"]["fk"], "space": "exterior",
            "owing": {"topic": GO_TO_JAIL, "line": OWING_LINE, "prompt": OWING_PROMPT, "reply": OWING_REPLY,
                      "info": None}}


def _spot(at: dict, by_id: dict) -> tuple[list[float], str]:
    if at.get("ref"):
        r = by_id[at["ref"]]
        return [float(v) for v in r["pos"]], r["space"]
    return [float(v) for v in at["pos"]], at.get("space", "exterior")


def _edid(s: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in s.split(".")[-1])
