"""A place's own foes: the dead, beasts and guardians its record promises, each one row of its `foes.jsonl`, placed as
references of bases of ours (tools/ArgoniaPlaces/Build/Foes.cs). They are nobody's people: no bed, day, voice or talk,
so they are never rows of people.jsonl (a hostile camp's folk, who sleep and eat there, are).

A row: `id`; `name` (what the game shows); `base_from` (the held creature or ghost copied: its body, sound and way of
fighting; from a master, the world file or a mod we hold); `level` (one fixed number, decision 0035); `carries`
([[item, count], ...]: its weapon and its pay, all it has, never a levelled list); `space`, `pos`, `facing` (degrees);
`why`; and where wanted `height` (its size, 1 the source race's own), `spells` (those of the source's it keeps, else
all), `bare` (true: not the source's clothes), `outfit` (an outfit record worn in place of the source's: two of a place
never wear one set), `face` (true: a man's or mer's face, so its baked face is copied), `calm` (true: a frog or another
harmless beast of the place, which keeps its source's nature and falls on nobody)."""
from __future__ import annotations

import math

NEEDED = ("id", "name", "base_from", "level", "carries", "space", "pos", "why")


def plan(pid: str, rows: list[dict], rooms: set[str], ids, problem) -> dict:
    if not rows:
        return {}
    out = {"faction": {"fk": ids("fact:foes"), "edid": f"ANP_{pid}_Foes".replace("-", "_"), "name": f"{pid} foes"},
           "npcs": [], "actors": []}
    seen = set()
    for r in rows:
        who = r.get("id")
        miss = [k for k in NEEDED if not r.get(k) and r.get(k) != []]
        if miss or who in seen:
            problem(f"foes.jsonl: {who}: " + (f"no {', '.join(miss)}" if miss else "two rows of one id"))
            continue
        seen.add(who)
        if not isinstance(r["level"], int) or not 1 <= r["level"] <= 100:
            problem(f"foes.jsonl: {who}: level {r['level']!r} is not one fixed number")
            continue
        if r["space"] != "exterior" and r["space"] not in rooms:
            problem(f"foes.jsonl: {who}: no room {r['space']} in the place")
            continue
        npc = ids(f"foe:{who}")
        out["npcs"].append({"fk": npc, "edid": f"ANP_{pid}_Foe_{who}".replace("-", "_"), "id": who, "name": r["name"],
                            "from": r["base_from"], "level": r["level"], "carries": r["carries"],
                            **{k: r[k] for k in ("height", "spells", "bare", "outfit", "face", "calm") if r.get(k) is not None}})
        out["actors"].append({"fk": ids(f"foeactor:{who}"), "base": npc, "space": r["space"],
                              "pos": [float(v) for v in r["pos"]],
                              "rot": [0.0, 0.0, math.radians(float(r.get("facing", 0)))]})
    return out


def faced(plan_: dict) -> list[dict]:
    """The foes with a face of their own, for the faces step: the source's baked face is copied to our base's id."""
    return [n for n in (plan_.get("foes") or {}).get("npcs", []) if n.get("face")]


def problems(foes: dict, dump: dict) -> list[str]:
    bases = {n["fk"]: n for n in dump.get("npcs") or []}
    actors = {a["fk"]: a for a in dump.get("actors") or []}
    bad = []
    for n in foes.get("npcs") or []:
        got = bases.get(n["fk"])
        if got is None:
            bad.append(f"{n['id']}: no base in the plugin")
            continue
        if got.get("level") != n["level"] or got.get("pc_level_mult"):
            bad.append(f"{n['id']}: level {got.get('level')}, its row's {n['level']}")
        if got.get("template"):
            bad.append(f"{n['id']}: still drawn from the template {got['template']}")
        if n.get("calm"):
            if got.get("aggression") != "Unaggressive":
                bad.append(f"{n['id']}: {got.get('aggression')}: a calm beast that would fall on a stranger")
            continue
        if got.get("faction_keys") != [foes["faction"]["fk"]]:
            bad.append(f"{n['id']}: factions {got.get('factions')}, not the place's foes alone")
        if got.get("aggression") != "VeryAggressive":
            bad.append(f"{n['id']}: {got.get('aggression')}: it would not fall on a stranger")
    for a in foes.get("actors") or []:
        got = actors.get(a["fk"])
        if got is None:
            bad.append(f"{a['fk']}: not placed")
        elif math.dist(got["pos"], a["pos"]) > 1:
            bad.append(f"{a['fk']}: placed at {got['pos']}, its row {a['pos']}")
    return bad
