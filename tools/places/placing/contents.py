"""What Skyrim's rooms of each kind hold, thing by thing (decision 0034): beside the amounts of `density`, which kinds of thing they are,
in how many of the rooms, how many to a hundred square metres of floor, and what stands or lies beside each.

    python -m tools.places.placing.contents                 measure every kind anew into newworld/sources/life/skyrim_contents.json
    python -m tools.places.placing.contents <kind>          one kind's, as an author reads it

Read from the records alone, no shape is opened: a thing is told by its editor id and its record type. Counts only are written (decision 0003)."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "newworld/sources/life/skyrim_contents.json"
BESIDE = 105.0       # units, a metre and a half: what stands so near a thing goes with it
OFTEN = 0.5          # of the rooms: a kind of thing this many of them have is one a room of that kind is known by
# in order: the first that fits is what it is. Editor ids run words together, so capitals tell where a word starts
KINDS = (
    ("weapon rack", r"WeaponRack|WeaponPlaque|DisplayCase|Mannequin"), ("bedroll", r"Bedroll|Haystack|HayBed"),
    ("bed", r"Bed(?!roll|side|room|lam)"), ("throne", r"Throne"), ("chair or stool", r"Chair|Stool"),
    ("work place", r"Workbench|WorkBench|Forge|Anvil|Smelter|Tanning|GrindStone|Grindstone|Sharpening|Alchemy|Enchant|Loom|SpinningWheel|ChoppingBlock|WoodCutting|Sawmill"),
    ("bench", r"Bench|Pew"), ("cooking place", r"CookingPot|CookPot|Spit|Oven|Kettle|Cauldron"),
    ("hearth", r"Fireplace|FirePit|Firepit|Hearth|Brazier|Campfire|Embers"),
    ("wardrobe or cupboard", r"Wardrobe|Cupboard|Dresser|Drawers|EndTable|NightTable|Nightstand"),
    ("shelf", r"Shel(f|ves)|Bookcase|WineRack|WallRack|PotRack"), ("counter", r"Counter"), ("desk", r"Desk|Lectern|Podium"),
    ("altar or shrine", r"Shrine|Altar|Offering"), ("coffin or urn", r"Coffin|Sarcophag|Urn(?![a-z])"), ("table", r"Table(?!Ware)"),
    ("chest", r"Chest(?!nut)|Strongbox|LockBox|Safe(?![a-z])|Knapsack|Satchel"), ("barrel", r"Barrel|Keg|Cask(?![a-z])"), ("crate", r"Crate"),
    ("sack", r"Sack"), ("basket", r"Basket"), ("bucket or tub", r"Bucket|Tub(?![a-z])|Trough|Basin"), ("firewood", r"Firewood|Wood[Pp]ile|Kindling|LogPile"),
    ("rug or hide on the floor", r"Rug(?![a-z])|Carpet"), ("hanging", r"Banner|Tapestry|WallHanging|Curtain|Drape|Mounted|Trophy|Painting"),
    ("light", r"Candle|Lantern|Lamp|Torch|Sconce|Chandelier|Candelabra"),
    ("dried goods hung up", r"Hanging(?!Rack|Sign)|Garlic|ElvesEar|FrostMirriam"),
    ("cage or shackles", r"Shackle|Cage(?![a-z])|Pillory|Gibbet|Torture"), ("bones", r"Skull|Bone|Skeleton|Ribcage|Corpse"),
    ("cart, rope or boat gear", r"Cart(?![a-z])|Wagon|WagonWheel|Oar(?![a-z])|Anchor|Rope|FishingNet|FishRack"),
    ("rubble or stones", r"Rubble|Rock|Boulder|Debris|BrokenWood"), ("plant or mushroom", r"Mushroom|Flora|Plant(?![a-z])|Planter|Flower|Fern"),
    ("tool", r"Broom|Pickaxe|Shovel|Saw(?![a-z])|Hammer|Tongs|Bellows|Ladder|Scales|Inkwell|Quill|Mortar"),
    ("dish, cup or cooking ware", r"Plate|Bowl|Cup(?![a-z])|Tankard|Goblet|Jug|Pitcher|Platter|Fork|Knife|Spoon|Ladle|Pot(?![a-z])|Pan(?![a-z])|Pottery|Flagon|Glazed|Silver(?!Ingot|Ore)|Casserole|Vase"),
    ("bottle", r"Bottle|Wine|Mead|Ale(?![a-z])|Brandy|Skooma"), ("food", r"Food|Bread|Cheese|Meat|Fish|Apple|Cabbage|Potato|Leek|Tomato|Venison"),
    ("ingot, ore or hide", r"Ingot|^Ore|Leather|Pelt|Hide(?![a-z])"), ("paper", r"Paper|Scroll|Note(?![a-z])|RuinedBook|Letter|Map(?![a-z])"),
    ("coin or gem", r"^Gold0|Coin|^Gem|Septim|Purse"),
)
TYPES = {"BOOK": "book", "INGR": "ingredient", "ALCH": "food", "WEAP": "weapon", "AMMO": "weapon", "ARMO": "armour or clothes", "SCRL": "paper", "SLGM": "coin or gem", "KEYM": "key"}
SAID = [(k, re.compile(w)) for k, w in KINDS]
POTION = re.compile(r"Potion|Restore|Fortify|Poison|Resist|Cure|Damage")
DRINK = re.compile(r"Wine|Mead|Ale(?![a-z])|Brandy|Skooma")
PASSED = ("marker", "sound", "tree", "groundcover", "door")


def what(edid: str, typ: str) -> str | None:
    """The kind of thing a record is, by its type where the type says it, else by its editor id; None for what is no furnishing."""
    if typ == "ALCH":
        return "potion" if POTION.search(edid) else "bottle" if DRINK.search(edid) else "food"
    return TYPES.get(typ) or next((k for k, w in SAID if w.search(edid)), None)


def held(refs: list, cat: dict) -> tuple[dict, dict]:
    """({kind of thing: how many}, {kind: {what is within reach of one: of how many of them}}) of one room's refs (base, pos, ...)."""
    import numpy as np          # here alone: what an author asks is answered without it
    at: dict = {}
    for base, pos, *_ in refs:
        b = cat.get(base) or {}
        name, typ = str(b.get("edid") or ""), str(b.get("type") or "")
        if name and b.get("kind") not in PASSED and typ not in ("IDLM", "SOUN", "TACT") and not re.search("marker|trigger|^fx|dust|fog|mist", name, re.I) and (k := what(name, typ)):
            at.setdefault(k, []).append(pos[:3])
    A = {k: np.asarray(v, float) for k, v in at.items()}
    near = {k: {q: int((np.linalg.norm(P[:, None] - Q[None], axis=2) < BESIDE).any(1).sum()) for q, Q in A.items() if q != k} for k, P in A.items()}
    return {k: len(v) for k, v in at.items()}, near


def spread(rooms: dict) -> dict:
    """{kind of thing: rooms (the part that have it), of_100m2 (the middle of those that do), beside (what is by two in five of them)}, the commonest first."""
    out, n = {}, len(rooms)
    for k in {q for r in rooms.values() for q in r["held"]}:
        got = [r for r in rooms.values() if r["held"].get(k)]
        per = sorted(r["held"][k] / max(r["floor_m2"], 1) * 100 for r in got)
        every, by = sum(r["held"][k] for r in got), Counter()
        for r in got:
            by.update(r["near"].get(k) or {})
        out[k] = dict(rooms=round(len(got) / n, 2), of_100m2=round(per[len(per) // 2], 1), beside=[q for q, c in by.most_common(5) if c >= 0.4 * every])
    return dict(sorted(out.items(), key=lambda q: (-q[1]["rooms"], -q[1]["of_100m2"], q[0])))


def measure() -> dict:
    from tools.places.draft_bundle import catalogue

    from . import density, markets
    cat, cells, out = catalogue(), markets.insides(markets.ESM.read_bytes()), {}
    for kind, rooms in json.loads(density.OUT.read_text())["rooms"].items():
        got = {}
        for cell, m in rooms.items():
            h, near = held(cells[cell], cat)
            got[cell] = dict(floor_m2=m["floor_m2"], held=h, near=near)
        out[kind] = dict(rooms=len(got), holds=spread(got))
    return out


@lru_cache
def read() -> dict:
    return json.loads(OUT.read_text())["kinds"]


def known_by(kind: str) -> list:
    """The kinds of thing half or more of Skyrim's rooms of this kind have."""
    return [k for k, v in read()[kind]["holds"].items() if v["rooms"] >= OFTEN]


def told(kind: str, floor: float | None = None) -> str:
    """One kind's contents as an author reads them; with a floor in square metres, as counts for that room."""
    r = read()[kind]
    out = [f"{kind}: {r['rooms']} rooms of Skyrim's"]
    for k, v in r["holds"].items():
        if v["rooms"] >= 0.25:
            many = f"{v['of_100m2']:g} to 100 m2" if floor is None else f"about {max(1, round(v['of_100m2'] * floor / 100))}"
            out.append(f"  {k}: in {v['rooms']:.0%} of them, {many}" + (f"; beside {', '.join(v['beside'])}" if v["beside"] else ""))
    return "\n".join(out)


def main(argv: list) -> int:
    if argv:
        print(told(" ".join(argv)))
        return 0
    OUT.write_text(json.dumps(dict(source="Skyrim.esm, the rooms of skyrim_rooms.json", unit="see tools/places/placing/contents.py", kinds=measure()), indent=1) + "\n")
    print(OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
