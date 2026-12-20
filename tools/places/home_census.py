"""python -m tools.places.home_census [--cells]

What Skyrim's own homes hold, by what each thing is for: the measurement behind docs/design/room-programme.md.
Reads every house interior of the extracted Skyrim source bundles (out/places/bundles/src.skyrim.*: the cells whose
name says house, home, farm, shack or cottage, cellars left out) and counts its things by use from each base's
editor id, markers left out. Prints, per use, the tenth, the middle and the three-quarter home; `--cells` lists
every home with its counts.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BUNDLES = REPO / "out" / "places" / "bundles"
HOME = re.compile(r"house|home|farm|honeyside|shack|cottage", re.I)
NOT_HOME = re.compile(r"exterior|basement|cellar", re.I)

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


def homes(bundles: Path = BUNDLES) -> list[tuple[str, collections.Counter]]:
    """[(cell, Counter(use -> things))] for every Skyrim house interior extracted."""
    out = []
    for src in sorted(bundles.glob("src.skyrim.*")):
        bases = {}
        for line in (src / "bases.jsonl").read_text().splitlines():
            row = json.loads(line)
            bases[row["key"]] = row
        for space in sorted((src / "spaces").iterdir()):
            refs = space / "refs.jsonl"
            if not HOME.search(space.name) or NOT_HOME.search(space.name) or not refs.exists():
                continue
            count: collections.Counter = collections.Counter()
            for line in refs.read_text().splitlines():
                base = bases.get(json.loads(line).get("base"), {})
                if base.get("kind") != "marker":
                    count[use_of(base.get("edid") or "")] += 1
            out.append((space.name, count))
    return out


def quantile(values: list[int], q: float) -> int:
    values = sorted(values)
    return values[min(len(values) - 1, int(len(values) * q))]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cells", action="store_true")
    a = ap.parse_args()
    rows = homes()
    if not rows:
        print("no Skyrim house interior extracted under out/places/bundles")
        return 1
    totals = [sum(c.values()) for _, c in rows]
    print(f"{len(rows)} homes; things in a home: tenth {quantile(totals, .1)}, middle {quantile(totals, .5)}, "
          f"three-quarter {quantile(totals, .75)}")
    for use in [u for u, _ in USES] + [OTHER]:
        v = [c[use] for _, c in rows]
        print(f"{use:22} tenth {quantile(v, .1):3}  middle {quantile(v, .5):3}  three-quarter {quantile(v, .75):3}")
    if a.cells:
        for name, c in sorted(rows, key=lambda r: sum(r[1].values())):
            print(name, sum(c.values()), dict(c))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
