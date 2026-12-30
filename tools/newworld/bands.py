"""The danger bands' numbers, read from their one specification, newworld/sources/danger/bands.json.

    python3 -m tools.newworld.bands          prints the tables of docs/design/danger.md, "The bands"
    python3 -m tools.newworld.bands write    writes them there, and the short one of docs/design/dungeon-design.md, between the markers
    python3 -m tools.newworld.bands check    every copy and every reader agrees with the specification

A number that differs by danger band is added to bands.json and read from here, never typed again in another file. The
player of a band (level, health, stamina) is what a trap, a blow, a boss or a climb there is judged against: only D1's
is near the 100 health and 100 stamina of a new character. Nothing here is read by the game, and nothing in the game
follows the player's level (docs/decisions/0035).
"""
from __future__ import annotations

import functools
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SPEC = REPO / "newworld/sources/danger/bands.json"
PAGE = REPO / "docs/design/danger.md"
GUIDE = REPO / "docs/design/dungeon-design.md"
START, END = "<!-- bands:start (python3 -m tools.newworld.bands write) -->", "<!-- bands:end -->"
IDS = ("D0", "D1", "D2", "D3", "D4", "D5")
CLIMB_PER_S, CLIMB_SPEED, CLIMB_TOP, METRE = 10, 100, 12, 70   # FreeClimb's: stamina a second, units a second, the pull over the top


@functools.cache
def spec() -> dict:
    return json.loads(SPEC.read_text(encoding="utf-8"))


@functools.cache
def _rows() -> dict[str, dict]:
    return {r["id"]: r for r in spec()["bands"]}


def band(b: str) -> dict:
    return _rows()[b]


def per(group: str, key: str) -> dict:
    """band -> the number of that name; a band that has none is left out."""
    return {b: r[group][key] for b, r in _rows().items() if r.get(group) and r[group].get(key) is not None}


def pools(level: int) -> dict[str, int]:
    """A typical character's health and stamina at a level, and the least that a differently made one has."""
    p = spec()["player"]
    gained = p["per_level"] * (level - 1)
    return {"health": round(p["start"] + p["health_share"] * gained), "stamina": round(p["start"] + p["stamina_share"] * gained),
            "least_health": round(p["start"] + p["least_share"]["health"] * gained),
            "least_stamina": round(p["start"] + p["least_share"]["stamina"] * gained)}


def player(b: str) -> dict:
    """The player a band is for: level, health, stamina, and the part of a blow that their armour turns."""
    return {**band(b)["player"], **pools(band(b)["player"]["level"])}


def climb_m(stamina: float) -> float:
    """How many metres one climb on that much stamina goes, the pull over the top included (arithmetic, not yet tried)."""
    return max(0.0, (stamina - CLIMB_TOP) / CLIMB_PER_S * CLIMB_SPEED / METRE)


def hits_to_kill(raw: float, b: str, health: float | None = None, armour: float | None = None) -> int:
    """How many blows of that size kill the band's player, in their armour (or a given health and armour)."""
    p = player(b)
    return math.ceil((health or p["health"]) / (raw * (1 - (p["armour_takes_off"] if armour is None else armour))) - 1e-9)


def blow(b: str, kind: str) -> tuple[int, int]:
    """(health lost, damage before armour) of a dungeon foe's `ordinary` or `heavy` good hit in the band."""
    p = player(b)
    lost = p["health"] / band(b)["dungeon"]["hits_to_kill"][kind]
    return round(lost), round(lost / (1 - p["armour_takes_off"]))


def tables() -> str:
    out = ["| Band | What it's like | Foes' level | The player it's for | Health | Stamina | Can climb in one go |", "|---|---|---|---|---|---|---|"]
    for b in IDS:
        r, p = band(b), player(b)
        if b == "D0":
            out.append(f"| D0 {r['label']} | {r['about']} | none | anybody | | | |")
            continue
        lo, hi = p["levels"]
        span = f"level {p['level']} ({lo} to {hi})" if hi else f"level {p['level']} ({lo} and up)"
        out.append(f"| {b} {r['label']} | {r['about']} | {r['foe_level']} | {span} | {p['health']} (a mage perhaps {p['least_health']}) "
                   f"| {p['stamina']} (a mage perhaps {p['least_stamina']}) | {climb_m(p['stamina']):.0f} m ({climb_m(p['least_stamina']):.0f} m) |")
    out += ["", "What a dungeon's own dangers take from that player. Damage is given before armour, for blows; a trap's is what the player loses.", "",
            "| Band | An ordinary enemy's good hit | A heavy hit: a big creature, a boss | A trap that hits squarely |", "|---|---|---|---|"]
    for b in IDS[1:]:
        r, p, cells = band(b), player(b), []
        for k in ("ordinary", "heavy"):
            lost, raw = blow(b, k)
            cells.append(f"{r['dungeon']['hits_to_kill'][k]} kill (takes {lost}, damage {raw})")
        cells.append(f"takes {round(p['health'] * r['dungeon']['trap_share'])}, {round(100 * r['dungeon']['trap_share'])}% of their health")
        out.append(f"| {b} {r['label']} | " + " | ".join(cells) + " |")
    out += ["", "What stands in the country between places, and what a place there pays.", "",
            "| Band | Creatures' blows, against Skyrim's own | Creatures' health | Hostile creatures, against Skyrim's | Most in one cell | Longest foe "
            "| Bands of people: chance in a cell, size, gear | Loot tier |", "|---|---|---|---|---|---|---|---|"]
    for b in IDS:
        r = band(b)
        c, n = r["creatures"], r["people"]
        folk = f"{n['chance'] * 100:g}%, {n['group'][0]} to {n['group'][1]}, {n['gear']}" if n["group"] else "none"
        dmg = "7.5 for every kind" if b in ("D0", "D1") else f"x {c['damage']:g}"
        out.append(f"| {b} {r['label']} | {dmg} | x {c['health']:g} | x {c['hostile_density']:g} | {c['cell_cap']} "
                   f"| {str(c['longest_m']) + ' m' if c['longest_m'] else 'any'} | {folk} | {r['loot_tier']} |")
    return "\n".join(out)


def guide_table() -> str:
    """The short table the dungeon guide shows."""
    out = ["| Danger band | The player to design for | Health | Stamina | An ordinary enemy kills them in | A boss's heavy blow kills in | A trap takes |",
           "|---|---|---|---|---|---|---|"]
    for b in IDS[1:]:
        r, p = band(b), player(b)
        k = r["dungeon"]["hits_to_kill"]
        out.append(f"| {r['label']} ({b}) | About level {p['level']} | {p['health']} | {p['stamina']} | {k['ordinary']} good hits | {k['heavy']} "
                   f"| {round(100 * r['dungeon']['trap_share'])}% of their health, about {round(p['health'] * r['dungeon']['trap_share'])} |")
    return "\n".join(out)


def pages() -> list[tuple[Path, str]]:
    return [(PAGE, tables()), (GUIDE, guide_table())]


def faults() -> list[str]:
    """Where a copy of a band's numbers, or the page, disagrees with the specification."""
    out = []
    for line in (REPO / "newworld/story/data/db/danger_band.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        for k in ("label", "about", "foe_level"):
            if r[k] != band(r["id"])[k]:
                out.append(f"danger_band.jsonl {r['id']} {k}: {r[k]!r}, bands.json {band(r['id'])[k]!r}")
    scale = json.loads((REPO / "newworld/sources/stock/scale.json").read_text(encoding="utf-8"))["danger_tier"]
    out += [f"scale.json danger_tier {b}: {scale.get(b)}, bands.json {band(b)['loot_tier']}" for b in IDS if scale.get(b) != band(b)["loot_tier"]]
    for path, want in pages():
        page = path.read_text(encoding="utf-8")
        if START not in page or page.split(START)[1].split(END)[0].strip() != want.strip():
            out.append(f"{path.relative_to(REPO)}: its band table is not bands.json's (python3 -m tools.newworld.bands write)")
    return out


def main(argv: list[str]) -> int:
    if argv[:1] == ["write"]:
        for path, want in pages():
            page = path.read_text(encoding="utf-8")
            path.write_text(page.split(START)[0] + START + "\n\n" + want + "\n\n" + END + page.split(END)[1], encoding="utf-8")
        return 0
    if argv[:1] == ["check"]:
        bad = faults()
        print("\n".join(bad) or "bands: every copy agrees with newworld/sources/danger/bands.json")
        return 1 if bad else 0
    print(tables())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
