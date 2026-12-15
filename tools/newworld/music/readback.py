"""Read-back rows for what the player hears and is told where he is, judged from the world file's dump
(ArgoniaPlugin `nwverify dump`: header.json `regions`, `music_types`, `locations`, `world`; cells.tsv `region`,
`location`). Called by tools/newworld/verify.py (groups `music` and `location`).

Music (docs/design/music.md "In game"): a cell plays its region's music type (REGN RDMO), else the world's (WRLD
ZNAM); combat, death, level-up and discovery are Skyrim's default types (MUSCombat ...). A track plays only when its
file is laid and its conditions can hold. A music track has no subject: an actor condition on it holds only when run
on a reference (Skyrim runs its tracks' actor conditions on PlayerRef 000014); run on the subject it never holds.

Where the player is (Skyrim's way): a cell's location (XLCN) is what the map menu, the save list and the journal name
as "here"; a location's parent is the larger area (WhiterunLocation -> WhiterunHoldLocation "Whiterun Hold"). Each
region has a location of its name under the world's, set on every cell of the region."""
from __future__ import annotations

from pathlib import Path

# the places table; the small world points it at the block's own places (tools.newworld.small reroot)
DB = Path(__file__).resolve().parents[3] / "newworld/story/data/db"

PLAYER = "000014:Skyrim.esm"
ACTOR_FNS = {"GetInWorldspace", "GetInCurrentLocation", "GetIsID", "HasKeyword", "GetInCell"}
DEFAULT_TYPES = ("MUSCombat", "MUSCombatBoss", "MUSSpecialDeath", "MUSSpecialSuccess", "MUSDiscoveryGeneric")


def music_key(path: str) -> str:
    """A track's file (`Data\\Music\\argonia\\x.wav`) as a data path (`music\\argonia\\x.wav`)."""
    p = path.replace("/", "\\").lower().lstrip("\\")
    return p[5:] if p.startswith("data\\") else p


def plays_in(track: dict, world: str, has, interior: bool = False) -> bool:
    """Whether a track can play in the world, outdoors or (interior) in one of its rooms, in a game our world file runs:
    its file is laid, every actor condition runs on the player, and its conditions can hold. A condition list is ANDed
    groups of OR'd conditions (a condition flagged OR joins the next). GetInWorldspace never holds in an interior,
    IsInInterior holds there alone, GetQuestRunning of our start quest (the world file's own) holds; every other
    condition (GetCurrentTime spans) is read as able to hold."""
    if track.get("type") == "missing":
        return False
    if track.get("type") != "SingleTrack" or not track.get("file"):
        return False   # palettes and silent spacers do not count as a track that plays
    if not has(music_key(track["file"])):
        return False
    mod = world.split(":", 1)[-1]

    def holds(c) -> bool:
        if c["fn"] in ACTOR_FNS | {"IsInInterior"} and not (c["runon"] == "Reference" and c.get("reference") == PLAYER):
            return False
        if c["op"] != "EqualTo":
            return True
        truth = {"GetInWorldspace": not interior and c.get("world") == world, "IsInInterior": interior,
                 "GetQuestRunning": (c.get("quest") or "").endswith(":" + mod)}.get(c["fn"])
        return True if truth is None else truth == (c["value"] == 1)

    group: list[bool] = []
    for c in track.get("conds") or []:
        group.append(holds(c))
        if not c["or"]:
            if not any(group):
                return False
            group = []
    return not group or any(group)


def cell_music(H: dict, c: dict) -> str | None:
    """The music type a cell plays: its own (CELL XCMO, cells.tsv `music`) when it sets one, as Skyrim.esm's exterior
    cells that must hold a type (FalkreathExterior01); else of its regions (cells.tsv `regions`, else `region`) the one
    whose sound data carries a music type at the highest priority."""
    if c.get("music"):
        return c["music"]
    regs = {r["edid"]: r for r in H.get("regions") or []}
    names = [x for x in (c.get("regions") or c.get("region") or "").split(";") if x]
    withm = [regs[n] for n in names if n in regs and regs[n].get("music")]
    return max(withm, key=lambda r: r.get("sound_priority") or 0)["music"] if withm else None


def place_rows(H: dict, cells: dict, has, places: dict) -> list[tuple]:
    """Each city and town with its piece made (places: region edid -> slot) has its region laid over at least one cell,
    and those cells play its music type, whose track is the place's slot and plays."""
    types = H.get("music_types") or {}
    world = (H.get("world") or {}).get("form_key") or ""
    regs = {r["edid"]: r for r in H.get("regions") or []}
    bad, laid = [], 0
    for edid, slot in places.items():
        r = regs.get(edid)
        mine = [c for c in cells.values() if edid in (c.get("regions") or "").split(";")]
        t = (r or {}).get("music")
        tracks = (types.get(t) or {}).get("tracks") or []
        # each cell sets the place's type itself (XCMO): the engine plays the world's type over a region's music outdoors
        ok = r is not None and mine and all(c.get("music") == t for c in mine) \
            and any(plays_in(tr, world, has) and music_key(tr.get("file") or "").endswith(f"{slot}.wav") for tr in tracks)
        laid += len(mine)
        if not ok:
            bad.append(edid)
    rows = [("every city and town plays its own piece in its music cells (each cell sets the place's type itself)",
             f"{len(places) - len(bad)}/{len(places)}", not bad,
             f"wrong: {bad[:4]}" if bad else f"{laid} cells" if places else "no city or town with its piece in this world")]
    return rows + [priority_row(H, places), start_row(H)]


def priority_row(H: dict, places: dict) -> tuple:
    """A city's or town's music type takes over from the land's as the player walks in: its priority number is lower
    than every exploring type's (Skyrim.esm MUSTownTest 48 against the MUSExplore types' 49; a lower number wins).
    At the same number the land's track plays out first, its 30 s spacer after it, before the place's piece starts."""
    types = H.get("music_types") or {}
    regs = {r["edid"]: r for r in H.get("regions") or []}
    explore = [t.get("priority") for e, t in types.items() if e.startswith("ANW_MUSExplore_")]
    land = min((p for p in explore if p is not None), default=None)
    slow = [e for e in places if e in regs
            and ((types.get(regs[e].get("music")) or {}).get("priority") is None or land is None
                 or types[regs[e]["music"]]["priority"] >= land)]
    return ("every city and town music type cuts in over the land's (a lower priority number than every exploring type)",
            f"{len(places) - len(slow)}/{len(places)}", not places or (land is not None and not slow),
            f"same or behind the land's {land}: {slow[:4]}" if slow else f"land {land}")


def start_row(H: dict) -> tuple:
    """A new game opens on our theme: ANW_MUSStart (Skyrim's MUSSpecialIntro as its template, priority 1) holds the theme
    slot's track, and the dungeon type ANW_MUSDungeon holds only our own pieces (the rooms copied from dungeons play it)."""
    types = H.get("music_types") or {}
    start, dun = types.get("ANW_MUSStart") or {}, types.get("ANW_MUSDungeon") or {}
    ours = lambda t: [x for x in t.get("tracks") or [] if x.get("type") == "SingleTrack"]
    ok = start.get("priority") == 1 and any(music_key(x.get("file") or "").endswith("argonia\\theme.wav") for x in ours(start)) \
        and bool(ours(dun)) and all("\\argonia\\" in music_key(x.get("file") or "") for x in ours(dun))
    return ("a new game opens on the theme (ANW_MUSStart) and dungeon rooms play our own dungeon type (ANW_MUSDungeon)",
            f"start {bool(start)}, dungeon {bool(dun)}", ok, "" if ok else "missing, or holding another track")


def music_rows(H: dict, cells: dict, has) -> list[tuple]:
    """(requirement, value, ok, detail) rows."""
    types = H.get("music_types") or {}
    w = H.get("world") or {}
    world = w.get("form_key") or ""
    # a cell is judged in its own worldspace (cells.tsv `worldspace`): a track held to one world by GetInWorldspace
    # does not play on an isle
    fk = {x["edid"]: x.get("form_key") or "" for x in H.get("worlds") or []}
    playable = {}
    silent, by, per = [], {}, {}
    for k, c in cells.items():
        ws = c.get("worldspace") or w.get("edid") or ""
        here = fk.get(ws, world)
        per[ws] = per.get(ws, 0) + 1
        t = cell_music(H, c) or w.get("music")
        by[t] = by.get(t, 0) + 1
        if (t, here) not in playable:
            playable[(t, here)] = sum(plays_in(tr, here, has) for tr in ((types.get(t) or {}).get("tracks") or []))
        if not t or not playable[(t, here)]:
            silent.append(k)
    rows = [("every exterior cell resolves to a music type with a track that plays in its own worldspace (file laid, conditions can hold)",
             f"{len(cells) - len(silent)}/{len(cells)}" + (f" ({', '.join(f'{e} {n}' for e, n in sorted(per.items()))})" if len(per) > 1 else ""), bool(cells) and not silent,
             f"silent e.g. {sorted(silent)[:4]}" if silent else ", ".join(f"{t} {n}" for t, n in sorted(by.items(), key=str)))]
    for t in DEFAULT_TYPES:
        tracks = (types.get(t) or {}).get("tracks") or []
        ours = [tr["edid"] for tr in tracks if plays_in(tr, world, has)]
        theirs = [tr["edid"] for tr in tracks if tr.get("edid") and not tr["edid"].startswith("ANW_") and plays_in(tr, world, has)]
        rows.append((f"{t} plays our pieces in the new world, none of Skyrim's", f"{len(ours) - len(theirs)} ours, {len(theirs)} Skyrim's",
                     bool(ours) and not theirs, f"Skyrim's playing: {theirs[:3]}" if theirs else ""))
    rows += interior_rows(H, world, has)
    return rows + [area_row(H, cells), soundscape_row(H, cells)]


def interior_rows(H: dict, world: str, has) -> list[tuple]:
    """In every room of ours (an interior cell, where GetInWorldspace never holds) the default types play our pieces and
    none of Skyrim's, and the room types of ours (dungeon, hall, tavern, start) have a track that plays."""
    types = H.get("music_types") or {}
    rows = []
    for t in DEFAULT_TYPES:
        tracks = (types.get(t) or {}).get("tracks") or []
        ours = [tr["edid"] for tr in tracks if (tr.get("edid") or "").startswith("ANW_") and plays_in(tr, world, has, True)]
        theirs = [tr["edid"] for tr in tracks if tr.get("edid") and not tr["edid"].startswith("ANW_") and plays_in(tr, world, has, True)]
        rows.append((f"{t} plays our pieces in our interiors, none of Skyrim's", f"{len(ours)} ours, {len(theirs)} Skyrim's",
                     bool(ours) and not theirs, f"Skyrim's playing: {theirs[:3]}" if theirs else ""))
    rooms = [e for e in types if e in ("ANW_MUSDungeon", "ANW_MUSStart") or e.startswith(("ANW_MUSHall_", "ANW_MUSTavern_"))]
    silent = [e for e in rooms if not any(plays_in(tr, world, has, True) for tr in types[e].get("tracks") or [])]
    rows.append(("every room type of ours (dungeon, hall, tavern, start) plays a track in an interior", f"{len(rooms) - len(silent)}/{len(rooms)}",
                 bool(rooms) and not silent, f"silent: {silent[:4]}" if silent else ""))
    return rows


def area_row(H: dict, cells: dict) -> tuple:
    """Every region with music that a cell lists has an area (RPLI/RPLD), as every Skyrim.esm region with music does
    (WeatherPineForest, WeatherSnow, WeatherTundra ...: 4 to 127 points); the cells' lists alone left the world's type
    playing over the regions' in game (Helstrom, 2026-12-03)."""
    listed = {g for c in cells.values() for g in (c.get("regions") or "").split(";") if g}
    bare = sorted(r["edid"] for r in H.get("regions") or [] if r.get("music") and r["edid"] in listed and not r.get("areas"))
    return ("every region with music that a cell lists has an area drawn on its cells (Skyrim's regions all have one)",
            f"{len(bare)} without", not bare, f"no area: {bare[:4]}" if bare else "")


def soundscape_row(H: dict, cells: dict) -> tuple:
    """Every cell inside a worldspace's border (its list names the border region) lists a region with sound data, so the
    player hears the land's soundscape everywhere he can walk; a cell with none is silent and has no weather of its own."""
    snd = {r["edid"] for r in H.get("regions") or [] if r.get("sound_priority") is not None}
    inside = {k: [x for x in (c.get("regions") or c.get("region") or "").split(";") if x] for k, c in cells.items()}
    inside = {k: v for k, v in inside.items() if any(x.endswith("BorderRegion") for x in v)}
    bare = sorted(k for k, v in inside.items() if not any(x in snd for x in v))
    return ("every cell inside a border lists a region with a soundscape", f"{len(inside) - len(bare)}/{len(inside)}",
            bool(inside) and not bare, f"silent e.g. {bare[:4]}" if bare else "")


PLACE_LOC = "ANW_Loc_Place_"


def location_rows(H: dict, cells: dict, places: list | None = None) -> list[tuple]:
    """Where the player is, Skyrim's way: every cell's location (XLCN) names its region, or is a built place's location
    whose parent names the region; each region's location has the world's as parent. With the place locations planned
    (map/locations.json): every built place has its location, named as its record names it, its parent its region's
    location, its kind's keywords, on every cell it covers (docs/design/blocks.md, "A place's location")."""
    locs = {l["edid"]: l for l in H.get("locations") or []}
    names = {r["edid"]: r.get("map_name") for r in H.get("regions") or []}
    home = {PLACE_LOC + p["place"].replace("-", "_"): "ANW_Loc_" + p["region"].replace("-", "_") for p in places or []}
    wrong = []
    for k, c in cells.items():
        loc = locs.get(c.get("location") or "")
        if not c.get("region"):
            continue
        if loc is not None and loc["edid"].startswith(PLACE_LOC):
            # a place's location sits under its own record region's, whatever region the cell is in (an outpost over a border)
            par = locs.get(loc.get("parent") or "")
            if loc["edid"] in home and par is not None and par["edid"] == home[loc["edid"]] and par.get("name"):
                continue
            loc = par
        if loc is None or not loc.get("name") or loc["name"] != names.get(c["region"]):
            wrong.append(k)
    top = {l["parent"] for l in locs.values() if l["edid"] != "ANW_Loc_World" and not l["edid"].startswith(PLACE_LOC)}
    rows = [("every cell's location (XLCN) is named for its region, itself or as a place's parent",
             f"{len(cells) - len(wrong)}/{len(cells)}", bool(cells) and not wrong, f"e.g. {sorted(wrong)[:4]}" if wrong else ""),
            ("each region's location has the world's location as parent", sorted(top, key=str), top == {"ANW_Loc_World"}, "")]
    if places is None:
        return rows
    bad, off = [], []
    for p in places:
        edid = PLACE_LOC + p["place"].replace("-", "_")
        loc = locs.get(edid)
        if loc is None or loc.get("name") != p["name"] or loc.get("parent") != "ANW_Loc_" + p["region"].replace("-", "_") \
                or sorted(loc.get("keywords") or []) != sorted(p["keywords"]):
            bad.append(p["place"])
        miss = [tuple(c) for c in p["cells"] if tuple(c) in cells and cells[tuple(c)].get("location") != edid]
        if miss or not p["cells"]:
            off.append(f"{p['place']} {miss[:3]}")
    rows += [("every built place has its location: its record's name, its region's location as parent, its kind's keywords",
              f"{len(places) - len(bad)}/{len(places)}", not bad, f"wrong: {bad[:4]}" if bad else ""),
             ("every built place's location is on each exterior cell it covers", f"{len(places) - len(off)}/{len(places)}",
              not off, f"off: {off[:3]}" if off else "")]
    return rows


def expected_places(repo=None) -> dict:
    """region edid -> slot for every city and town whose piece is made (records.json cities, towns; pieces.json)."""
    import json
    db = Path(repo) / "newworld/story/data/db" if repo else DB
    repo = Path(repo or Path(__file__).resolve().parents[3])
    rec = json.loads((repo / "newworld/sources/music/records.json").read_text())
    made = {p["id"] for p in json.loads((repo / "newworld/sources/music/pieces.json").read_text())["pieces"] if not p.get("pending")}
    out = {}
    for line in (db / "place.jsonl").read_text().splitlines():
        p = json.loads(line)
        slot = rec.get("cities", {}).get(p["id"]) if p["place_kind_id"] == "city" else \
            rec.get("towns", {}).get(p["region_id"]) if p["place_kind_id"] == "town" else None
        if slot in made:
            out["ANW_RegionMus_" + p["id"].replace("-", "_")] = slot
    return out


def alarm_rows(H: dict) -> list[tuple]:
    """The alarm calls (docs/design/soundscape.md): a start-enabled quest gives the player the cloak ability by its
    player alias; the cloak is a Cloak effect; every voice has its On Hit and its script effect and the cooldown; the
    ecology's predators carry the keyword."""
    a = H.get("alarm") or {}
    q = a.get("quest") or {}
    calls = [c for c in a.get("call_effects") or [] if c]
    voices = {c.split("_")[2] for c in calls if c.startswith("ANW_AlarmCall_")}
    return [
        ("the alarm quest is start-game enabled and gives the player the cloak ability by its alias",
         q.get("alias_spells"), bool(q.get("start_enabled")) and q.get("alias_spells") == ["ANW_AlarmCloakAbility"]
         and q.get("forced") == [PLAYER], ""),
        ("the cloak applies the alarm call: per voice an On Hit effect and a script effect, then the cooldown",
         f"{len(voices)} voices, {a.get('hit_sounds')} on-hit sounds", a.get("cloak") == "Cloak" and len(voices) >= 5
         and a.get("hit_sounds") == len(voices) and "ANW_AlarmCooldownEffect" in calls, ""),
        ("the ecology's predators carry ANW_AlarmPredator", a.get("predators"), (a.get("predators") or 0) > 0, ""),
        ("the flying predators carry ANW_AlarmPredatorAir (the aerial voice answers them)", a.get("air_predators"),
         (a.get("air_predators") or 0) > 0, ""),
        ("the alarm hushes: the hush effect is in the call, and the frog and insect copies are gated on ANW_AlarmHush",
         a.get("hushed"), "ANW_AlarmHushEffect" in calls and (a.get("hushed") or 0) > 0, ""),
    ]
