"""Every kind of interior the new world holds, counted from the place records.

Reads the story database's places (story/data/db/place.jsonl, their services and the kits in
newworld/places/kits.jsonl), gives each place's own interior one kind (KINDS: the first rule its record
matches) and each settlement's buildings a kind per service, and counts per kind the places, their cultures,
how they are used now and their danger. Each kind belongs to one family of the skill `place-interiors`
(its references/<family>.md). `--write` writes docs/design/interior-kinds.md; `--kind K` lists its places.
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DB = REPO / "story" / "data" / "db"
KITS = REPO / "newworld" / "places" / "kits.jsonl"
OUT = REPO / "docs" / "design" / "interior-kinds.md"

FAMILIES = {
    "lived-in": "Lived in: someone's home, from a hovel to a great house",
    "trade-and-service": "Trade and service: a trade worked, goods sold, travellers served",
    "rule-law-and-faith": "Rule, law and faith: holding power, judging, guarding, worshipping, teaching",
    "ships-and-wrecks": "Ships and wrecks: decks and holds afloat or sunk",
    "ruins-and-delves": "Ruins and delves: built by a people now gone or gone from here, met by time and new users",
    "hostile-lairs": "Hostile lairs: made or taken by people who hide or prey",
    "natural-caverns": "Natural caverns: made by water, root, rock or beast, never by hands",
}

# (kind, family, census kinds to measure, test on the record). The first match takes a place's own interior.
# t = classification_type, f = classification_family, c = class, i = interior_family.
KINDS: list[tuple[str, str, list[str], object]] = [
    ("hist sanctum", "rule-law-and-faith", ["temple or shrine"], lambda r: r["i"] == "hist-sanctum"),
    ("shipwreck", "ships-and-wrecks", ["ship"], lambda r: r["i"] == "shipwreck" or r["t"] == "wreck"),
    ("smugglers' or bandits' den", "hostile-lairs", ["cave", "warehouse or store"],
     lambda r: r["i"] == "smuggler-den" or r["t"] in ("blackguard-hideout", "safehouse-drop", "deserter-camp")),
    ("pirates' nest", "hostile-lairs", ["cave", "ship"], lambda r: r["t"] in ("pirate-anchorage", "wrecker-beach")),
    ("raiders' or cult camp", "hostile-lairs", ["cave"],
     lambda r: r["f"] == "hostile-camp" and r["k"] != "none"),
    ("beast lair", "natural-caverns", ["cave"], lambda r: r["f"] == "beast-lair" and r["k"] != "none"),
    ("jail or holding pit", "rule-law-and-faith", ["jail"], lambda r: r["f"] == "carceral"),
    ("Xanmeer", "ruins-and-delves", ["tomb or barrow", "temple or shrine"],
     lambda r: r["i"] == "xanmeer-complex" or r["f"] == "xanmeer"),
    ("Ayleid or Nedic ruin", "ruins-and-delves", ["tomb or barrow"],
     lambda r: r["i"] == "ayleid-nedic-ruin" or r["f"] in ("ayleid", "daedric-works")),
    ("Kothringi or Lilmothiit ruin", "ruins-and-delves", ["tomb or barrow", "home"],
     lambda r: r["i"] == "kothringi-lilmothiit-site" or r["f"] == "lost-peoples"),
    ("tomb, ossuary or burial vault", "ruins-and-delves", ["tomb or barrow"], lambda r: r["f"] == "the-dead"),
    ("mine or workings", "ruins-and-delves", ["mine"],
     lambda r: r["t"] in ("kwama-mine", "crystal-diggings", "gem-workings", "derelict-concession",
                          "tunnel-rat-gallery", "clandestine-dig-camp") and r["k"] != "none"),
    ("occupied fort or strong-house", "rule-law-and-faith", ["fort interior", "barracks or guard post"],
     lambda r: r["t"] in ("occupied-fort", "inhabited-xanmeer-fort")),
    ("watchtower, lighthouse or post", "rule-law-and-faith", ["barracks or guard post", "tower or wizard's house"],
     lambda r: r["f"] == "watch"),
    ("Imperial fort ruin", "ruins-and-delves", ["fort interior"],
     lambda r: r["i"] == "imperial-fort" or r["f"] == "imperial-military"),
    ("plantation or estate ruin", "ruins-and-delves", ["ruler's hall or palace", "home"],
     lambda r: r["i"] == "abandoned-plantation"),
    ("sunken or ruined village", "ruins-and-delves", ["home", "other"],
     lambda r: r["f"] in ("depopulated", "imperial-ruin") and r["k"] != "none"),
    ("sinkhole ruin", "ruins-and-delves", ["tomb or barrow", "cave"], lambda r: r["i"] == "sinkhole-ruin"),
    ("temple, shrine or rest house", "rule-law-and-faith", ["temple or shrine"],
     lambda r: r["f"] in ("sithis", "rite", "foreign-faith", "hist") and r["k"] != "none"),
    ("guild, learning or faction house", "rule-law-and-faith", ["office or company house", "tower or wizard's house"],
     lambda r: r["f"] in ("learning", "magic")),
    ("court or council hall", "rule-law-and-faith", ["ruler's hall or palace"],
     lambda r: r["t"] in ("placation-court", "legal-harbour-city")),
    ("hall of a tradehouse or vice den", "trade-and-service", ["inn or tavern", "office or company house"],
     lambda r: r["f"] == "festivity" and r["k"] != "none"),
    ("relay or office", "trade-and-service", ["office or company house"], lambda r: r["f"] == "governance" and r["k"] != "none"),
    ("sick house or quarantine", "trade-and-service", ["apothecary or healer", "barracks or guard post"],
     lambda r: r["f"] == "healing"),
    ("shelter or hearth-house", "lived-in", ["inn or tavern", "home"], lambda r: r["f"] == "refuge" and r["k"] != "none"),
    ("warehouse or relay yard", "trade-and-service", ["warehouse or store"],
     lambda r: r["f"] == "storage-and-freight" and r["k"] != "none"),
    ("works building", "trade-and-service", ["works (meadery, mill, fishery, camp)", "smithy", "stable or farm building"],
     lambda r: r["c"] == "works" and r["k"] != "none"),
    ("rootworm station", "trade-and-service", ["other"], lambda r: r["f"] == "root-transit"),
    ("lone dwelling", "lived-in", ["home"], lambda r: r["f"] == "lone-dwelling" and r["k"] != "none"),
    ("great house or estate", "lived-in", ["ruler's hall or palace", "home"],
     lambda r: r["t"] in ("estate-village", "dunmer-frontier-holding", "imperial-farmstead", "claimable-steading",
                          "morrowind-veterans-holding", "plantation-quarters") and r["k"] != "none"),
    ("flooded cave or submerged way", "natural-caverns", ["cave"], lambda r: r["i"] == "flooded-cave"),
    ("burrow warren", "natural-caverns", ["cave"], lambda r: r["i"] == "burrow-warren"),
    ("root cavern", "natural-caverns", ["cave"], lambda r: r["i"] == "root-cavern"),
    ("village or town houses", "lived-in", ["home"], lambda r: r["c"] == "settlement" and r["k"] != "none"),
    ("camp shelter", "lived-in", ["home"], lambda r: r["c"] == "camp" and r["k"] != "none"),
    ("other building", "lived-in", ["home"], lambda r: r["k"] not in (None, "none")),
]

# A settlement's or a place's service is a building of its own kind.
SERVICES = {
    "trader": ("shop or stall", "trade-and-service", ["shop or trader"]),
    "market": ("shop or stall", "trade-and-service", ["shop or trader"]),
    "lodging": ("inn, tavern or lodging", "trade-and-service", ["inn or tavern"]),
    "tavern": ("inn, tavern or lodging", "trade-and-service", ["inn or tavern"]),
    "smith": ("smithy", "trade-and-service", ["smithy"]),
    "apothecary": ("apothecary or healer", "trade-and-service", ["apothecary or healer"]),
    "boatwright": ("boatwright's or ship yard", "trade-and-service", ["works (meadery, mill, fishery, camp)"]),
    "moneylender": ("relay or office", "trade-and-service", ["office or company house"]),
    "licence-office": ("relay or office", "trade-and-service", ["office or company house"]),
    "ferry": ("ship or boat afloat", "ships-and-wrecks", ["ship"]),
    "shrine": ("temple, shrine or rest house", "rule-law-and-faith", ["temple or shrine"]),
    "temple": ("temple, shrine or rest house", "rule-law-and-faith", ["temple or shrine"]),
    "council": ("seat of rule or council hall", "rule-law-and-faith", ["ruler's hall or palace"]),
    "court": ("court or council hall", "rule-law-and-faith", ["ruler's hall or palace", "jail"]),
    "guild-hall": ("guild, learning or faction house", "rule-law-and-faith", ["office or company house"]),
}

# Kinds the owner has named that no record holds yet; carried so the families cover them.
NAMED = {
    "bath house": ("trade-and-service", ["bath house"]),
    "mansion": ("lived-in", ["ruler's hall or palace", "home"]),
    "castle": ("rule-law-and-faith", ["ruler's hall or palace", "fort interior"]),
    "weird underground cavern": ("natural-caverns", ["cave"]),
}


def load() -> list[dict]:
    rows = [json.loads(line) for line in (DB / "place.jsonl").open()]
    return [r for r in rows if r.get("id")]


def own_kind(rec: dict) -> tuple[str, str, list[str]] | None:
    r = {"t": rec.get("classification_type"), "f": rec.get("classification_family"),
         "c": rec.get("classification_class"), "i": rec.get("interior_family"), "k": rec.get("interior_kind")}
    if r["k"] in (None, "none") and r["i"] is None:
        return None
    for kind, fam, census, test in KINDS:
        if test(r):  # type: ignore[operator]
            return kind, fam, census
    return None


def use_of(rec: dict) -> str:
    st = rec.get("status") or ""
    if rec.get("hostility_baseline") == "hostile":
        return "hostile"
    if st in ("ruined", "abandoned", "drowned"):
        return "abandoned"
    if rec.get("classification_class") in ("lair",) or rec.get("interior_family") in ("flooded-cave", "burrow-warren"):
        return "natural"
    if rec.get("classification_class") in ("works", "civic", "martial", "sacred"):
        return "worked"
    return "lived-in"


def tally() -> dict[str, dict]:
    places = load()
    services = collections.defaultdict(set)
    for line in (DB / "place_services.jsonl").open():
        s = json.loads(line)
        services[s["place_id"]].add(s["value"])
    kinds: dict[str, dict] = {}

    def add(kind: str, fam: str, census: list[str], rec: dict | None, use: str | None = None) -> None:
        k = kinds.setdefault(kind, {"family": fam, "census": census, "places": [], "cultures": collections.Counter(),
                                    "use": collections.Counter(), "danger": collections.Counter()})
        if rec is not None:
            k["places"].append(rec.get("name") or rec["id"])
            k["cultures"][rec.get("culture") or "?"] += 1
            k["use"][use or use_of(rec)] += 1
            k["danger"][rec.get("danger_tier") or "?"] += 1

    for rec in places:
        if rec.get("status") == "cut":
            continue
        own = own_kind(rec)
        if own:
            add(own[0], own[1], own[2], rec)
        for svc in sorted(services.get(rec["id"], ())):
            if svc in SERVICES:
                kind, fam, census = SERVICES[svc]
                if not own or own[0] != kind:
                    add(kind, fam, census, rec, "worked")
    for kind, (fam, census) in NAMED.items():
        add(kind, fam, census, None)
    return kinds


def census_counts() -> dict[str, int]:
    text = (REPO / "docs" / "design" / "room-census.md").read_text()
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 3 and cells[2].isdigit():
            out[cells[1]] = int(cells[2])
    return out


def kit_zones() -> list[str]:
    return [f"{k['name']}: {k['must_contain']}" for k in map(json.loads, KITS.open()) if k.get("must_contain")]


def table(kinds: dict[str, dict]) -> list[str]:
    cen = census_counts()
    lines = ["# Every kind of interior the new world holds", "",
             "Written by `python -m tools.places.interior_kinds --write` from the place records (story/data/db/place.jsonl",
             "and place_services.jsonl) and the kits (newworld/places/kits.jsonl); never edited by hand. Each place's own",
             "interior takes one kind by its record; each service a settlement offers is a building of its kind. The",
             "family is the reference of the skill `place-interiors` that says how that kind is furnished; the source",
             "rooms are the kinds of [the room census](room-census.md) to measure it from, with how many rooms we hold.",
             "Use now is read from the record: lived-in, worked, abandoned, hostile, natural. Cut places are left out.", ""]
    for fam, title in FAMILIES.items():
        rows = sorted((k for k in kinds.items() if k[1]["family"] == fam), key=lambda kv: -len(kv[1]["places"]))
        lines += [f"## {title} (`references/{fam}.md`)", "",
                  "| Kind | Places | Which (where few) | Cultures | Use now | Danger | Source rooms to measure |",
                  "|---|---|---|---|---|---|---|"]
        for kind, k in rows:
            n = len(k["places"])
            which = ", ".join(sorted(k["places"])) if 0 < n <= 6 else ("named by the owner; no record yet" if n == 0 else "")
            cul = ", ".join(f"{c} {v}" for c, v in k["cultures"].most_common())
            use = ", ".join(f"{c} {v}" for c, v in k["use"].most_common())
            dan = ", ".join(f"{c} {v}" for c, v in sorted(k["danger"].items()))
            src = "; ".join(f"{c} ({cen.get(c, 0)})" for c in k["census"])
            lines.append(f"| {kind} | {n} | {which} | {cul} | {use} | {dan} | {src} |")
        lines.append("")
    lines += ["## The shells the kits will build", "",
              "Every kit planned or building (#130, #131 items 11-15) and the zones it makes; each zone's rooms fall in "
              "the family of the kind it serves.", ""]
    lines += [f"- {z}" for z in kit_zones()]
    return lines + [""]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kind")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    kinds = tally()
    if a.kind:
        print("\n".join(sorted(kinds[a.kind]["places"])))
        return 0
    text = "\n".join(table(kinds))
    if a.write:
        OUT.write_text(text)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
