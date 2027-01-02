"""What a place record says a seller sells (owner, B-stock-authored-not-random; 2026-12-14 of Ysan's "stone, lime,
salt, rope and cloth"). A `gives` row of a trader kind names the goods its seller offers, and the goods are of a kind
the game sells and the player has a use for (worn, wielded, shot, eaten or drunk for effect, read, crafted or brewed
with, cast, filled): a row that names no such goods fails. A general trader's row names at least two useful goods
beyond food and plain wares, since food and plain wares alone are of minor use; the place's own produce (stone,
lime, salt, pots) may be said too, as what the place makes, never as the whole of the shelf.

    python3 -m tools.newworld.seller_lint            # every trader row of every place record; exit 1 on a fault
"""
from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORDS = ROOT / "newworld" / "sources" / "research" / "places"

# goods the player has a use for, each a word stem the game sells (useful.py's record types and vendor keywords)
GEAR = r"weapon|arms\b|armou?r|sword|blade|axe|spear|dagger|mace|club|bow|arrow|bolt|shield|helm|cuirass|gauntlet|chitin"
MAGIC = r"potion|poison|antidote|antivenom|remed|salve|balm|elixir|draught|tonic|ingredient|herb|sap\b|fungus|fungal|root\b|" \
        r"tome|scroll|spell|illusion|destruction|restoration|conjuration|alteration|soul ?gem|staff|staves|apparatus|mortar|alembic|egg ?shell"
CRAFT = r"ingot|\bore\b|hide|leather|pelt|scale|\bgem|ring\b|rings|necklace|amulet|circlet|jewel|crystal|corundum|" \
        r"silver|book|recipe|lockpick|torch|lantern|tool|pick|firewood|feather|animal part|bone|venom"
WEAR = r"robe|coat|cloak|clothes|clothing|boots|sandal|hood|oilskin|wrap|masks?\b"
FOOD = r"food|drink|stew|ale\b|mead|wine|grog|spirit|fish|rice|eel|bread|meat|fowl|shellfish|clam|frog|noodle|loaf|" \
       r"loaves|fruit|honey|egg|gourd|grain|cake|beer|soup|kelp|gar\b|salt\b"
USEFUL = re.compile("|".join((GEAR, MAGIC, CRAFT, WEAR)), re.I)
ANY_GOODS = re.compile("|".join((GEAR, MAGIC, CRAFT, WEAR, FOOD)), re.I)
NEEDS = {  # the kind -> the goods its row must name
    "trader-general": (USEFUL, 2),
    "trader-innkeeper": (ANY_GOODS, 1),
    "trader-hunter": (USEFUL, 1),
}


def fault(kind: str, detail: str) -> str | None:
    """Why a trader row's goods fall short, or None."""
    if not kind.startswith("trader-"):
        return None
    pat, n = NEEDS.get(kind, (USEFUL, 1))
    found = {m.group(0).lower() for m in pat.finditer(detail or "")}
    if len(found) >= n:
        return None
    if kind == "trader-general":
        return (f"a general trader names {len(found)} useful goods ({', '.join(sorted(found)) or 'none'}), not two: "
                "food and plain wares alone are of minor use")
    return f"a {kind} row names no goods of a kind the game sells and the player can use"


def rows(root: Path = RECORDS):
    """(file, place id, seq, kind, detail) of every trader row of every place record."""
    def walk(o, f):
        if isinstance(o, dict):
            if isinstance(o.get("gives"), list):
                for i, g in enumerate(o["gives"]):
                    if isinstance(g, dict) and str(g.get("kind", "")).startswith("trader-"):
                        yield f, o.get("id"), i, g["kind"], g.get("detail") or ""
            for v in o.values():
                yield from walk(v, f)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v, f)
    for f in sorted(glob.glob(str(root / "*.json"))):
        yield from walk(json.loads(Path(f).read_text()), Path(f).name)


def main(argv: list[str]) -> int:
    """`--base origin/main`: only the places whose gives changed since BASE, as the lane check asks."""
    base = argv[argv.index("--base") + 1] if "--base" in argv else None
    here, old = list(rows()), {}
    if base:
        from tools.newworld import place_record
        old = {i: r.get("gives") for i, r in place_record.records(base).items()}
        now = {i: r.get("gives") for i, r in place_record.records().items()}
        here = [r for r in here if old.get(r[1]) != now.get(r[1])]
    bad = [(r, fault(r[3], r[4])) for r in here]
    bad = [(r, why) for r, why in bad if why]
    for (f, pid, i, kind, detail), why in bad:
        print(f"{f} {pid} gives[{i}] {kind}: '{detail}': {why}")
    print(f"seller lint: {len(bad)} trader rows short")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
