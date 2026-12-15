"""The looks of the hostile people groups: each a record that attacks (the winning record's aggression above
Unaggressive, the load order's last override with its template followed) and none a test actor of Skyrim's.

    python3 -m tools.newworld.ecology.looks repair   # replace each unaggressive or test look in bindings.json, narrowly
    python3 -m tools.newworld.ecology.looks audit    # every group's looks with their measured aggression

`repair` changes only the looks that fail, one for one in place (same list position, the same race and sex where the
held plugins give one; a group of people whose every look is unaggressive takes FALLBACK's). The world's base
already holds people drawn from the old looks; the patch row {"op": "relook"} (patch.py) re-draws each such placed
person from its group's looks as bindings.json now gives them, its place, gear and form id kept (`relook`).
"""
from __future__ import annotations

import argparse
import json
import struct
import sys

from tools.newworld.ecology import foes, people

# Groups whose own plugin gave only unaggressive looks (King of the Murkmire's Lilmoth and Keel Sakka bandits, its
# zealots' enchanter): the aggressive records of the same people held in our plugins, in the order they replace them.
FALLBACK = {
    "KeelSakka|Lilmoth": ["Black Marsh.esm:01TribalArg", "Black Marsh.esm:01TribalArgf", "Black Marsh.esm:01TribalArgchief",
                  "Black Marsh.esm:WEAdventurerBrawlerArgonianM", "Black Marsh.esm:WEAdventurerWarriorDualArgonianM",
                  "Dawnguard.esm:EncBandit06MagicArgonianM"],
    "TOSAnXileelEnchanter": ["King of the Murkmire.esp:TOSAnXileelWoodcutter02"],
}


def bad(rec: str) -> str | None:
    """Why a look is no hostile person's, or None."""
    edid = rec.split(":", 1)[1]
    if people.TEST_ACTOR.search(edid):
        return "a test actor of Skyrim's"
    ag = foes.ai_of(rec)[0]
    return f"Unaggressive (aggression {ag})" if ag < 1 else None


def _fallback(rec: str, taken: list) -> str | None:
    for k, lst in FALLBACK.items():
        if any(w in rec for w in k.split("|")):
            return next((x for x in lst if x not in taken and not bad(x)), None)
    return None


def _level(rec: str) -> int:
    r = foes._by_edid(foes.LOAD).get(rec.split(":", 1)[1])
    a = r.sub("ACBS") if r else None
    lv = struct.unpack_from("<H", a, 8)[0] if a and len(a) >= 10 else 1
    return max(1, lv // 1000 if lv >= 100 else lv)


def repair(bind: dict, npcs: list, edids: dict, plug_of: dict) -> list[tuple[str, str, str]]:
    """Each failing look of bindings' npc_groups replaced in place; returns (group, old, new)."""
    by_edid = {x["edid"]: x for x in npcs}
    done = []
    for key, g in bind["npc_groups"].items():
        looks = g.get("looks")
        if not looks:
            continue
        for i, old in enumerate(list(looks)):
            if not bad(old):
                continue
            new = _fallback(old, looks)
            if new is None:
                o = by_edid.get(old.split(":", 1)[1])
                race = next((r for r, e in people.RACE.items() if o and edids.get(o["race"]) == e), None)
                pool = sorted((x for x in npcs if race and people.eligible(x, race, edids)
                               and f"{plug_of[x['key']]}:{x['edid']}" not in looks
                               and not bad(f"{plug_of[x['key']]}:{x['edid']}")),
                              key=lambda x: ("Magic" in x["edid"], x["female"] != bool(o and o["female"]), people.digest(key, x["edid"]), x["edid"]))
                new = f"{plug_of[pool[0]['key']]}:{pool[0]['edid']}" if pool else None
            if new is None:
                raise SystemExit(f"{key}: no aggressive look to replace {old}")
            for lst in (g["records"], looks):
                lst[lst.index(old)] = new
            g["levels"][i] = _level(new)
            if "look_voices" in g:
                v = g["look_voices"].pop(old, "")
                nr = by_edid.get(new.split(":", 1)[1])
                g["look_voices"][new] = edids.get(nr["vtck"], "") if nr and nr["vtck"] else v
            done.append((key, old, new))
    return done


def relook(shards: dict, actors: dict, bind: dict, src_of, edid_suffix, log=print) -> int:
    """Each placed hostile person drawn from a failing look takes a look of its region's groups (the group whose races
    are its kind's when one is, a look of the old one's race first), its tier, band, gear, cell and form id kept."""
    from collections import Counter
    n = Counter()
    cache = {}

    def failing(src):
        if src not in cache:
            cache[src] = bool(bad(src))
        return cache[src]

    for rel, lines in shards.items():
        out = []
        for ln in lines:
            o = json.loads(ln) if ln and '"npc:' in ln else None
            if not o or not str(o.get("kind", "")).startswith("npc:") or not o.get("hostile") or not failing(src_of(o["actor"])):
                out.append(ln)
                continue
            src = src_of(o["actor"])
            groups = [g for k, g in bind["npc_groups"].items() if k.split("|")[0] == o["region"] and g.get("looks")]
            same = [g for g in groups if "npc:" + g["race"].replace("/", "-") == o["kind"]] or groups
            pool = list(dict.fromkeys(x for g in same for x in g["looks"]))
            race_of = {x: foes._by_edid(foes.LOAD).get(x.split(":", 1)[1]) for x in pool + [src]}
            r0 = race_of[src].ref("RNAM") if race_of.get(src) else None
            mine = [x for x in pool if race_of[x] and race_of[x].ref("RNAM") == r0] or pool
            new = mine[people.digest(o["id"], src) % len(mine)]
            old = actors[o["actor"]]
            name = new + o["actor"][len(src):]
            if name in actors and actors[name]["level"] != old["level"]:
                name += ("_" if "/" in name else "/") + old["size"]
            if name not in actors:
                actors[name] = dict(old, name=name, src=new, edid_suffix=edid_suffix(name, old["band"]))
            o["actor"] = name
            n["relooked"] += 1
            out.append(json.dumps(o, sort_keys=True))
        shards[rel] = out
    log(f"ecology patch: relook: {n['relooked']} placed people drawn from looks that never attack or are test actors")
    return n["relooked"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.newworld.ecology.looks")
    ap.add_argument("step", choices=("repair", "audit"))
    a = ap.parse_args(argv)
    bind = json.loads(people.BINDINGS.read_text())
    if a.step == "audit":
        for key, g in bind["npc_groups"].items():
            print(key, "|", "; ".join(f"{r.split(':', 1)[1]}={foes.ai_of(r)[0]}" for r in g.get("looks", [])))
        return 0
    npcs, edids, _, plug_of = people.scan()
    for key, old, new in repair(bind, npcs, edids, plug_of):
        print(f"{key}: {old} ({foes.ai_of(old)[0]}) -> {new} ({foes.ai_of(new)[0]})")
    people.BINDINGS.write_text(json.dumps(bind, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
