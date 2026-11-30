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

PLAYER = "000014:Skyrim.esm"
ACTOR_FNS = {"GetInWorldspace", "GetInCurrentLocation", "GetIsID", "HasKeyword", "GetInCell"}
DEFAULT_TYPES = ("MUSCombat", "MUSCombatBoss", "MUSSpecialDeath", "MUSSpecialSuccess", "MUSDiscoveryGeneric")


def music_key(path: str) -> str:
    """A track's file (`Data\\Music\\argonia\\x.wav`) as a data path (`music\\argonia\\x.wav`)."""
    p = path.replace("/", "\\").lower().lstrip("\\")
    return p[5:] if p.startswith("data\\") else p


def plays_in(track: dict, world: str, has) -> bool:
    """Whether a track can play in the world: its file is laid, every actor condition runs on the player, and its
    GetInWorldspace conditions (on the world) admit this world. OR-joined conditions are read as Skyrim's only use
    (GetCurrentTime spans), which never shut a world out."""
    if track.get("type") == "missing":
        return False
    if track.get("type") != "SingleTrack" or not track.get("file"):
        return False   # palettes and silent spacers do not count as a track that plays
    if not has(music_key(track["file"])):
        return False
    for c in track.get("conds") or []:
        if c["fn"] in ACTOR_FNS and not (c["runon"] == "Reference" and c.get("reference") == PLAYER):
            return False
        if c["fn"] == "GetInWorldspace" and c["op"] == "EqualTo" and not c["or"]:
            if (c["value"] == 1) != (c.get("world") == world):
                return False
    return True


def cell_music(H: dict, c: dict) -> str | None:
    """The music type a cell plays: of its regions (cells.tsv `regions`, else `region`) the one whose sound data carries a
    music type at the highest priority (a city's or town's region over its region's, as Skyrim's town regions)."""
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
        ok = r is not None and mine and all(cell_music(H, c) == t for c in mine) \
            and any(plays_in(tr, world, has) and music_key(tr.get("file") or "").endswith(f"{slot}.wav") for tr in tracks)
        laid += len(mine)
        if not ok:
            bad.append(edid)
    return [("every city and town plays its own piece in the cells its footprint touches (its region over the region's)",
             f"{len(places) - len(bad)}/{len(places)}", bool(places) and not bad, f"wrong: {bad[:4]}" if bad else f"{laid} cells")]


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
    return rows


def location_rows(H: dict, cells: dict) -> list[tuple]:
    locs = {l["edid"]: l for l in H.get("locations") or []}
    names = {r["edid"]: r.get("map_name") for r in H.get("regions") or []}
    wrong = []
    for k, c in cells.items():
        loc = locs.get(c.get("location") or "")
        if not c.get("region"):
            continue
        if loc is None or not loc.get("name") or loc["name"] != names.get(c["region"]):
            wrong.append(k)
    top = {l["parent"] for l in locs.values() if l["edid"] != "ANW_Loc_World"}
    rows = [("every cell's location (XLCN) is named for its region", f"{len(cells) - len(wrong)}/{len(cells)}",
             bool(cells) and not wrong, f"e.g. {sorted(wrong)[:4]}" if wrong else ""),
            ("each region's location has the world's location as parent", sorted(top, key=str), top == {"ANW_Loc_World"}, "")]
    return rows


def expected_places(repo=None) -> dict:
    """region edid -> slot for every city and town whose piece is made (records.json cities, towns; pieces.json)."""
    import json
    from pathlib import Path
    repo = Path(repo or Path(__file__).resolve().parents[3])
    rec = json.loads((repo / "newworld/sources/music/records.json").read_text())
    made = {p["id"] for p in json.loads((repo / "newworld/sources/music/pieces.json").read_text())["pieces"] if not p.get("pending")}
    out = {}
    for line in (repo / "newworld/story/data/db/place.jsonl").read_text().splitlines():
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
