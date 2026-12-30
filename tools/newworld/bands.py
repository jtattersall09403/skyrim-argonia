"""The danger bands' numbers, read from their one specification, newworld/sources/danger/bands.json.

    python3 -m tools.newworld.bands          prints the tables of docs/design/danger.md, "The bands"
    python3 -m tools.newworld.bands write    writes them there, and the short one of docs/design/dungeon-design.md, between the markers
    python3 -m tools.newworld.bands check    every copy and every reader agrees with the specification

A number that differs by danger band is added to bands.json and read from here, never typed again in another file. The
player of a band (level, health, stamina, by build) is what a trap, a blow, a boss or a climb there is judged against: only D1's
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


def builds() -> dict[str, dict]:
    return spec()["player"]["builds"]


def player(b: str, build: str | None = None) -> dict:
    """The player a band is for, of one build (the yardstick's when none is named): level, health, stamina, and the
    part of a blow that their armour turns."""
    p, r = spec()["player"], band(b)["player"]
    w = builds()[build or p["yardstick"]]
    gained = p["per_level"] * (r["level"] - 1)
    return {**r, "health": round(p["start"] + w["health"] * gained), "stamina": round(p["start"] + w["stamina"] * gained),
            "armour_takes_off": r["armour_takes_off"] * w["armour"]}


def climb_m(stamina: float) -> float:
    """How many metres one climb on that much stamina goes, the pull over the top included (arithmetic, not yet tried)."""
    return max(0.0, (stamina - CLIMB_TOP) / CLIMB_PER_S * CLIMB_SPEED / METRE)


def must_climb_m(b: str) -> int:
    """The highest climb, ledge to ledge, that everybody may have to make in a band: what its health-first player does
    on their own stamina, so that a mage needs help with it."""
    return int(climb_m(player(b, "health-first")["stamina"]))


def help_needed(b: str) -> int:
    """How much more stamina that climb asks of the band's mage, from a potion or a spell."""
    metres = must_climb_m(b) - climb_m(player(b, "mage")["stamina"])
    return max(0, math.ceil(metres * METRE / CLIMB_SPEED * CLIMB_PER_S))


def hits_to_kill(raw: float, b: str, health: float | None = None, armour: float | None = None) -> int:
    """How many blows of that size kill the band's player, in their armour (or a given health and armour)."""
    p = player(b)
    return math.ceil((health or p["health"]) / (raw * (1 - (p["armour_takes_off"] if armour is None else armour))) - 1e-9)


def blow(b: str, kind: str) -> tuple[int, int]:
    """(health lost, damage before armour) of a dungeon foe's `ordinary` or `heavy` good hit in the band."""
    p = player(b)
    lost = p["health"] / band(b)["dungeon"]["hits_to_kill"][kind]
    return round(lost), round(lost / (1 - p["armour_takes_off"]))


def _hits(b: str, kind: str) -> str:
    """How many of that hit kill each build in the band, in the builds' order."""
    out, mid = [], player(b)
    raw = mid["health"] / band(b)["dungeon"]["hits_to_kill"][kind] / (1 - mid["armour_takes_off"])
    for w in builds():
        p = player(b, w)
        out.append(str(hits_to_kill(raw, b, p["health"], p["armour_takes_off"])))
    return " / ".join(out)


def players_table() -> list[str]:
    """Each band's player by build: health, stamina and how far one climb goes."""
    out = ["| Danger band | Level | " + " | ".join(w["label"] for w in builds().values()) + " |", "|---" * (2 + len(builds())) + "|"]
    for b in IDS[1:]:
        cells = [f"{p['health']} health, {p['stamina']} stamina, climbs {climb_m(p['stamina']):.0f} m" for p in (player(b, w) for w in builds())]
        out.append(f"| {band(b)['label']} ({b}) | About {band(b)['player']['level']} | " + " | ".join(cells) + " |")
    return out


def tables() -> str:
    out = ["| Band | What it's like | Foes' level | The player's level |", "|---|---|---|---|"]
    for b in IDS:
        r = band(b)
        lo, hi = r["player"]["levels"] or (None, None)
        span = "any" if b == "D0" else f"about {r['player']['level']} ({lo} to {hi})" if hi else f"about {r['player']['level']} ({lo} and up)"
        out.append(f"| {b} {r['label']} | {r['about']} | {r['foe_level'] or 'none'} | {span} |")
    out += ["", "The player each is for, by how they build their character.", "", *players_table()]
    out += ["", "How hard a dungeon's own dangers hit. Each is set by the middle build for health (stamina first), in armour. "
            "`Damage` is before armour. The last figures are how many such hits kill a health-first player / a stamina-first player / a mage in robes.", "",
            "| Band | An ordinary enemy's good hit | It kills in | A heavy hit: a big creature, a boss | It kills in | A trap that hits squarely |", "|---|---|---|---|---|---|"]
    for b in IDS[1:]:
        r, cells = band(b), []
        for k in ("ordinary", "heavy"):
            lost, raw = blow(b, k)
            cells += [f"damage {raw}, takes {lost}", _hits(b, k)]
        out.append(f"| {b} {r['label']} | " + " | ".join(cells) + f" | takes {round(player(b)['health'] * r['dungeon']['trap_share'])} |")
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
    """The short tables the dungeon guide shows."""
    out = players_table()
    out += ["", "The highest climb, from one ledge to the next, that everybody may have to make:", "",
            "| Danger band | Metres | What a mage has to add, by potion or spell |", "|---|---|---|"]
    out += [f"| {band(b)['label']} ({b}) | {must_climb_m(b)} | {help_needed(b)} stamina |" for b in IDS[1:]]
    out += ["", "How many hits kill each of them (health first / stamina first / mage):", "",
            "| Danger band | An ordinary enemy's good hit | A boss's heavy blow | A trap takes |", "|---|---|---|---|"]
    for b in IDS[1:]:
        r = band(b)
        out.append(f"| {r['label']} ({b}) | {_hits(b, 'ordinary')} | {_hits(b, 'heavy')} | about {round(player(b)['health'] * r['dungeon']['trap_share'])} health |")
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
