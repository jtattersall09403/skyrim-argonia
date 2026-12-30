"""The dungeons that are measured: which interior cells are one place, and of what kind.

Cells are taken by editor id. A place of the game's own location records is every interior cell of that location; those with
no dungeon keyword (settlement mines, some ships and tombs) are listed by hand after reading the whole list of interior cells."""
from __future__ import annotations

import re
import struct

TEST = re.compile(r"warehouse|^test|test$|quick test|utilitycell|holding|^AAA|preload|smoke|^E3|placeholder|DLC1zSoulCairn01|template|TESTRyan|TestBrie|TestTony|^testL", re.I)

# the walks of section 4: name, kind, cells in no order (the door graph orders them)
WALKS = [
    ("White River Watch", "cave", ["WhiteRiverWatch01"]),
    ("Broken Oar Grotto", "cave", ["BrokenOarGrotto01"]),
    ("Swindler's Den", "cave", ["SwindlersDen01"]),
    ("Embershard Mine", "mine", ["EmbershardMine01"]),
    ("Halted Stream Camp", "mine", ["HaltedStreamCamp01"]),
    ("Soljund's Sinkhole", "mine", ["SoljundsSinkhole01"]),
    ("Bleak Falls Barrow", "Nordic ruin", ["BleakFallsBarrow01", "BleakFallsBarrow02"]),
    ("Dustman's Cairn", "Nordic ruin", ["DustmansCairn01", "DustmansCairn02"]),
    ("Ustengrav", "Nordic ruin", ["Ustengrav01", "Ustengrav02"]),
    ("Alftand", "Dwemer ruin", ["Alftand01", "Alftand02", "AlftandZCell"]),
    ("Mzinchaleft", "Dwemer ruin", ["Mzinchaleft01", "Mzinchaleft02", "Mzinchaleft03"]),
    ("Kagrenzel", "Dwemer ruin", ["Kagrenzel01"]),
    ("Shimmermist Cave", "Falmer hive", ["ShimmermistCave01", "ShimmermistCave02"]),
    ("Chillwind Depths", "Falmer hive", ["ChillwindDepths01"]),
    ("Gloomreach", "Falmer hive", ["Gloomreach01", "Gloomreach02"]),
    ("Fellglow Keep", "fort", ["FellglowKeep01", "FellglowKeep02", "FellglowKeep03"]),
    ("Faldar's Tooth", "fort", ["FaldarsTooth01"]),
    ("Fort Greymoor", "fort", ["FortGreymoor01", "FortGreymoor02"]),
    ("Brinehammer", "wreck", ["Brinehammer01"]),
    ("Dainty Sload", "ship", ["DaintySload01"]),
    ("Icerunner", "wreck", ["Icerunner01"]),
    ("Movarth's Lair", "vampire lair", ["MovarthsLair01"]),
    ("Bloodlet Throne", "vampire lair", ["BloodletThrone01"]),
    ("Haemar's Shame", "vampire lair", ["HaemarsShame01", "HaemarsShame02"]),
    ("Nchardak", "Dragonborn", ["DLC2Nchardak00", "DLC2Nchardak01", "DLC2Nchardak02", "DLC2Nchardak03"]),
    ("White Ridge Barrow", "Dragonborn", ["DLC2WhiteRidgeBarrow01", "DLC2WhiteRidgeBarrow02"]),
    ("Frossel", "Dragonborn", ["DLC2Frossel01"]),
]
MINE_CELL = re.compile(r"mine(\d\d)?$|MineMine|sinkhole", re.I)
SHIPS = ["Brinehammer01", "Icerunner01", "DaintySload01", "Katariah01", "SolitudeRedWave"]
KINDS = [("wreck or ship", {"LocTypeShipwreck", "LocTypeShip"}), ("mine", {"LocTypeMine"}), ("Dwemer ruin", {"LocSetDwarvenRuin"}),
         ("Falmer hive", {"LocTypeFalmerHive"}), ("vampire lair", {"LocTypeVampireLair"}), ("Nordic ruin", {"LocSetNordicRuin", "LocTypeDraugrCrypt"}),
         ("fort", {"LocTypeMilitaryFort", "LocSetMilitaryFort"}), ("cave", {"LocSetCave", "LocSetCaveIce", "LocTypeAnimalDen", "LocTypeSprigganGrove", "LocTypeBanditCamp",
          "LocTypeHagravenNest", "LocTypeWarlockLair", "LocTypeGiantCamp", "LocTypeForswornCamp", "LocTypeWerewolfLair"}), ("other", {"LocTypeDungeon"})]


def remap(b: dict, f: int) -> int:
    """A raw form id inside a base record's stored subrecords, in the index's order (bases keep their bytes as read)."""
    t = b.get("table")
    return (t[min(f >> 24, len(t) - 1)] << 24) | (f & 0xFFFFFF) if t and f else f


def field(b: dict, sig: str) -> bytes | None:
    return next((d for s, d in b["subs"] if s == sig), None)


def keywords(b: dict, ix: dict) -> set[str]:
    """The editor ids of a base record's keywords."""
    d = field(b, "KWDA") or b""
    got = (ix["bases"].get(remap(b, f)) for f in struct.unpack(f"<{len(d) // 4}I", d))
    return {k["edid"] for k in got if k and k["edid"]}


def is_real(cell: dict) -> bool:
    return not TEST.search((cell["edid"] or "")) and not TEST.search(cell["name"] or "")


def dungeons(ix: dict) -> dict:
    """{location name: (kind, [cell ids])} of every location with a dungeon keyword or a dungeon's own kind, plus the mines and
    ships that carry none. A cell's own editor id says it is a mine where its location is a settlement's."""
    out: dict = {}
    for c, v in ix["cells"].items():
        if not is_real(v) or c not in ix["navs"] and len(ix["refs"].get(c, ())) < 20:
            continue
        loc = ix["bases"].get(v["lctn"]) if v["lctn"] else None
        kw = keywords(loc, ix) if loc else set()
        e = v["edid"] or ""
        kind = None
        if e in SHIPS:
            kind = "wreck or ship"
        elif MINE_CELL.search(e) and not re.search("House|Barracks", e):
            kind = "mine"
        elif loc and (kw & set().union(*(s for _, s in KINDS))) and not (kw & {"LocTypeDwelling", "LocTypeCastle", "LocTypeInn", "LocTypeHouse"}):
            kind = "fort" if (loc["name"] or "").startswith("Fort ") else next(k for k, s in KINDS if kw & s)
        elif re.search(r"cave|grotto|crevice|^DLC1zFalmerValley|cavern", e + (v["name"] or ""), re.I):
            kind = "cave"
        elif re.search(r"^(DLC1Dark|DLC1Hunter|DLC1Falmer|DLC1Glac|DLC1Vampire\w+Dungeon|JaphetsFolly|LostProspect|Goldenglow|HelgenKeep|RiftenRatway|DLC2Book0|DLC2POI)", e):
            kind = "other"
        if kind:
            name = (loc["name"] if loc and loc["name"] and kind != "mine" and e not in ("SolitudeRedWave", "ThalmorEmbassy05") else None) or v["name"] or e
            if name in ("Apocrypha",):
                name = e.rstrip("A")
            k, cells = out.setdefault(name, (kind, []))
            cells.append(c)
    return out
