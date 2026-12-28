"""What a place lives on and what it gives the player say the same thing (owner, 2026-12-28: the services, sellers,
goods and loot of a place "need to match up with the new "what it lives on" sections").

A record's `economy` note is what its people sell, teach, make or find; its `gives` are the services, sellers, trainers,
harvests and loot a player meets there. For each place this reads both and fails:

- a thing the line offers (a potion, a bow, a tome, a pearl: `THINGS`) that no give speaks of;
- a line that teaches with no trainer, tome or taught thing among the gives, a line that sells with no seller;
- a seller or trainer in a place whose line shares no word of substance with any of its gives.

What only a reader can judge (an old seller who no longer fits) is place-research's step on gives. A built place says
what is built, and a place the owner signed off changes only by his word: their disagreements are printed as owed.

    python3 -m tools.newworld.economy_gives                      # every place record; exit 1 on a fault
    python3 -m tools.newworld.economy_gives --base origin/main   # only the records changed since BASE
"""
from __future__ import annotations

import argparse
import re
import sys

from tools.newworld import place_record

# a thing a line may offer: how a line says it, how a give may say it (the line's own word counts too)
THINGS = [
    (r"potions?|elixirs?", r"tonic|draught|remed|salve|brew|restores"),
    (r"poisons?|venoms?", r"poison|venom|paraly"),
    (r"arrows?|bolts?", r"arrow|bolt|fletch"),
    (r"bows?|crossbows?", r"\bbow|crossbow"),
    (r"armou?r|cuirass(?:es)?|shields?|helmets?|helms?", r"armou?r|cuirass|shield|helm|mail|hide|shell|scale"),
    (r"weapons?|swords?|blades?|axes?|maces?|clubs?|daggers?|knives|spears?|harpoons?|tridents?",
     r"weapon|sword|blade|axe|mace|club|dagger|kni(?:fe|ves)|spear|harpoon|trident|\barms\b|steel"),
    (r"hides?|leather|pelts?|furs?", r"hide|leather|pelt|\bfurs?\b|skin"),
    (r"ingots?|ore", r"ingot|\bore\b|metal|iron|copper|silver|gold|corundum|ebony"),
    (r"gems?|jewels?|pearls?|moonstones?|rubies|garnets?|amethysts?",
     r"gem|jewel|pearl|moonstone|rub(?:y|ies)|garnet|amethyst|stone"),
    (r"rings?|amulets?|necklaces?|circlets?", r"ring|amulet|necklace|circlet|jewel|talisman|charm"),
    (r"spells?|tomes?|scrolls?",
     r"spell|tome|scroll|illusion|destruction|alteration|restoration|conjuration|teach"),
    (r"books?|maps?|charts?|letters?", r"book|map|chart|letter|note|tome"),
    (r"robes?|cloaks?|coats|boots|gloves|hoods?|clothes", r"robe|cloak|coat|boot|glove|hood|cloth"),
    (r"lockpicks?", r"lockpick"),
    (r"tattoos?|warpaint", r"tattoo|paint|\bink|mark"),
]
# words of a line that are no offer here: a buyer or a use elsewhere, the tool a thing is got with, what a thing is for
AWAY = re.compile(r"[^.,;]*\b(?:in|at|to) (?:[A-Z][\w'-]+)[^.,;]*|\bwith an? \w+|\bfor (?:\w+ )?(?:arrows|blades|bows|armou?r)\b[^.]*")
TEACH = re.compile(r"\b(?:teach(?:es)?|taught|trains?|lessons?)\b", re.I)
TAUGHT = re.compile(r"teach|taught|train|lesson|learn", re.I)
SELL = re.compile(r"\b(?:sells?|(?:is|are) for sale|shop|stall)\b", re.I)
SELLER = re.compile(r"\b(?:sold|sells?|sale|bought|buys?)\b", re.I)
SERVES = re.compile(r"trader-|fence$|trainer$")
SELLS = re.compile(r"trader-|fence$")
DULL = set("with from that their them they which have will only this these those into over under sells sell sold buys "
           "here there where when what anyone people place days time still other most more some than".split())


def words(t: str) -> set[str]:
    return {w[:6] for w in re.findall(r"[a-z]{4,}", (t or "").lower()) if w not in DULL}


def faults(rec: dict) -> list[str]:
    """Where the economy line of a record and its gives disagree, as far as code can tell."""
    line = next((n["text"] for n in rec.get("notes") or [] if n["aspect"] == "economy"), "")
    gives = rec.get("gives") or []
    if not line:
        return []
    said, kinds, out = " ".join(g.get("detail") or "" for g in gives), [g["kind"] for g in gives], []
    here = AWAY.sub(" ", line)
    for offer, give in THINGS:
        m = re.search(rf"\b(?:{offer})\b", here)
        if m and not re.search(give, said, re.I) and m.group(0).lower() not in said.lower():
            out.append(f"the line speaks of {m.group(0)!r} and no give does")
    if TEACH.search(here) and not TAUGHT.search(said) and not {"trainer", "spell-tome", "skill-book", "communion"} & set(kinds):
        out.append("the line teaches and no give does")
    if SELL.search(here) and not any(map(SELLS.match, kinds)) and not SELLER.search(said):
        out.append("the line sells and no give is a seller")
    if any(map(SERVES.match, kinds)) and not words(line) & words(said):
        out.append("no give shares a thing with the line")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base")
    a = ap.parse_args(argv)
    recs, old = place_record.records(), place_record.records(a.base) if a.base else {}
    seals, bad, owed, read = place_record.approved(), 0, 0, 0
    signed = set(place_record.kept()) | {i for i, r in recs.items() if seals.get(i) == place_record.seal(r)}
    for i, rec in sorted(recs.items()):
        if a.base and old.get(i) == rec:
            continue
        read += 1
        built = (place_record.ROOT / "newworld/places" / i).is_dir()
        for f in faults(rec):
            why = "owed, built" if built else "owed, signed off" if i in signed else ""
            owed, bad = owed + bool(why), bad + (not why)
            print(f"{i} ({rec.get('name')}): {f}" + (f" [{why}]" if why else ""))
    print(f"economy and gives: {read} places read, {bad} fault(s), {owed} owed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
