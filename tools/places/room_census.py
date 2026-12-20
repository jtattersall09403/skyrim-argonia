"""python -m tools.places.room_census [--kind K] [--cells] [--write]

What the interiors people have made hold, by the kind of room and by what each thing is for: the measurement behind
docs/design/room-programme.md. Reads every interior of every extracted source bundle (out/places/bundles/src.*:
Skyrim's, Dragonborn's and the mods'), sorts each by kind from its cell name (KINDS below; a cell no pattern takes
is "other"), and counts its things by use from each base's editor id, markers left out. Prints, per kind, how many
rooms were read and, per use, the tenth, the middle and the three-quarter room. `--kind K` prints one kind;
`--cells` lists its rooms; `--write` writes the whole table to docs/design/room-census.md.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BUNDLES = REPO / "out" / "places" / "bundles"
CENSUS = REPO / "docs" / "design" / "room-census.md"

# The first kind whose pattern matches a cell's name takes the room.
KINDS: list[tuple[str, str]] = [
    ("inn or tavern", r"inn|tavern|taproom|cornerclub|netch|alehouse|bunkhouse"),
    ("shop or trader", r"trader|shop|store(?!room)|goods|emporium|pawn|merchant|market|general"),
    ("smithy", r"smith|forge|armou?ry|blacksmith"),
    ("apothecary or healer", r"apothecary|alchem|mortar|healer|herbal|cauldron"),
    ("temple or shrine", r"temple|shrine|chapel|sanctuary|sanctum|priory|abbey|cathedral|hallofthedead"),
    ("ruler's hall or palace", r"palace|longhouse|whitehall|manor|keep(?!er)|castle|court|council|throne|jarl|hallof"),
    ("jail", r"jail|prison|gaol|dungeon(?=cell)|cells"),
    ("barracks or guard post", r"barracks|guard|outpost|garrison|watch"),
    ("fort interior", r"fort"),
    ("warehouse or store", r"warehouse|storeroom|storage|cellar|basement|vault"),
    ("office or company house", r"office|company|assemblage|bank|guild|consulate|embassy|customs"),
    ("works (meadery, mill, fishery, camp)", r"meadery|brewery|mill|fishery|lumber|tannery|winery|distillery|works"),
    ("stable or farm building", r"stable|barn"),
    ("mine", r"mine"),
    ("tomb or barrow", r"tomb|barrow|crypt|catacomb|burial"),
    ("cave", r"cave|grotto|cavern|den|lair|hollow"),
    ("ship", r"ship|wave|katariah|barge|boat|galleon|wreck"),
    ("tower or wizard's house", r"tower|mage|wizard|telvanni|college|library|archive"),
    ("bath house", r"bath"),
    ("home", r"house|home|farm|honeyside|shack|cottage|hut|lodge|hovel|residence|cabin|tenement"),
]
OTHER_KIND = "other"

# The first use whose pattern matches a base's editor id takes the thing.
USES: list[tuple[str, str]] = [
    ("sleep", r"bed|hammock"),
    ("seat", r"chair|bench|stool|throne"),
    ("table", r"table|counter|desk"),
    ("cupboard", r"shelf|shelves|cupboard|wardrobe|dresser|endtable|cabinet|bookcase|sideboard"),
    ("store", r"chest|barrel|crate|sack|strongbox|basket|urn|safe"),
    ("hearth", r"fire|hearth|cook|spit|oven|kettle|castiron|pot\d|stove"),
    ("light", r"candle|lantern|torch|sconce|chandelier|light|brazier"),
    ("tableware", r"plate|bowl|cup|goblet|tankard|jug|pitcher|flagon|knife|fork|spoon|bottle"),
    ("food", r"food|bread|cheese|apple|potato|cabbage|leek|meat|fish|salmon|garlic|elves|frostmirriam|wine|mead|ale"
             r"|tomato|carrot|pie|sweetroll|stew|soup"),
    ("floor and wall", r"rug|carpet|tapestry|banner|pelt|hide|mount|painting"),
    ("work", r"tool|broom|bucket|shovel|pickaxe|axe|saw|hammer|tongs|loom|churn|anvil|workbench|alchemy|enchant"
             r"|grind|tanning|pail|rake|hoe|shears|needle|linen|cloth"),
    ("books", r"book|note|letter|scroll|quill|ink|journal"),
    ("plants and keepsakes", r"plant|flower|vase|pot|wreath|garland|antler|horn|skull"),
]
OTHER = "shell and other"


def use_of(edid: str) -> str:
    for use, pat in USES:
        if re.search(pat, edid, re.I):
            return use
    return OTHER


def kind_of(cell: str) -> str:
    for kind, pat in KINDS:
        if re.search(pat, cell, re.I):
            return kind
    return OTHER_KIND


def rooms(bundles: Path = BUNDLES) -> list[tuple[str, str, str, collections.Counter]]:
    """[(kind, source, cell, Counter(use -> things))] for every interior of every extracted source bundle."""
    out = []
    for src in sorted(bundles.glob("src.*")):
        if not (src / "bases.jsonl").exists() or not (src / "spaces").is_dir():
            continue
        bases = {}
        for line in (src / "bases.jsonl").read_text().splitlines():
            row = json.loads(line)
            bases[row["key"]] = row
        for space in sorted((src / "spaces").iterdir()):
            refs = space / "refs.jsonl"
            if space.name == "exterior" or not refs.exists():
                continue
            count: collections.Counter = collections.Counter()
            for line in refs.read_text().splitlines():
                base = bases.get(json.loads(line).get("base"), {})
                if base.get("kind") != "marker":
                    count[use_of(base.get("edid") or "")] += 1
            if count:
                out.append((kind_of(space.name), src.name, space.name, count))
    return out


def quantile(values: list[int], q: float) -> int:
    values = sorted(values)
    return values[min(len(values) - 1, int(len(values) * q))]


def table(rows: list[tuple[str, str, str, collections.Counter]]) -> list[str]:
    """Markdown: one table, a row per kind, a column per use, each cell `tenth / middle / three-quarter`."""
    uses = [u for u, _ in USES]
    lines = ["| Kind of room | Rooms read | All things | " + " | ".join(uses) + " |",
             "|---|---|---|" + "---|" * len(uses)]
    by: dict[str, list[collections.Counter]] = collections.defaultdict(list)
    for kind, _, _, c in rows:
        by[kind].append(c)
    for kind in [k for k, _ in KINDS] + [OTHER_KIND]:
        cs = by.get(kind)
        if not cs:
            continue
        tot = [sum(c.values()) for c in cs]
        cells = [f"{quantile([c[u] for c in cs], .1)} / {quantile([c[u] for c in cs], .5)} / "
                 f"{quantile([c[u] for c in cs], .75)}" for u in uses]
        lines.append(f"| {kind} | {len(cs)} | {quantile(tot, .1)} / {quantile(tot, .5)} / {quantile(tot, .75)} | "
                     + " | ".join(cells) + " |")
    return lines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kind")
    ap.add_argument("--cells", action="store_true")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    rows = rooms()
    if not rows:
        print("no interior extracted under out/places/bundles")
        return 1
    if a.kind:
        rows = [r for r in rows if r[0] == a.kind]
    lines = table(rows)
    print("\n".join(lines))
    if a.cells:
        for kind, src, cell, c in sorted(rows, key=lambda r: (r[0], sum(r[3].values()))):
            print(kind, "|", src, cell, sum(c.values()), dict(c))
    if a.write:
        head = ["# What the interiors people have made hold", "",
                "Written by `python -m tools.places.room_census --write`; never edited by hand. Every interior of every",
                "extracted source (Skyrim, Dragonborn and the mods we hold), sorted by kind from its cell name; things",
                "counted by use, markers left out. Each cell reads: the tenth room / the middle room / the room three in",
                "four hold fewer than. [What goes in a room](room-programme.md) says how the table is used.", ""]
        CENSUS.write_text("\n".join(head + lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
