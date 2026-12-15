"""A carried playthrough: the state file ArgoniaCarry captured from a copy of the owner's save, checked, and turned
into the apply file ArgoniaCarry runs on a new game (docs/design/save-carry.md).

    python3 -m tools.savecarry.carry check STATE.json                       the file's shape; exit 1 naming each fault
    python3 -m tools.savecarry.carry replay STATE.json [--out apply.txt]

The apply file (skse/ArgoniaCarry/core/carry.h reads it)
runs in six steps, each after a wait for the one before to take: quests (setstage runs a stage's own results, as in
play: the block `tools.questform.startstate --apply` proves), the character (race, level, skills, attributes, perks,
spells), what he holds (emptied of what the new game's quests gave, then his own, then tempering and enchantments by
the plugin, equipped last), the face (by the plugin), the world (the dead, the map markers found, the time), and the
move to where he stood. Then every value is read back (`@expect`) and the game is saved under a new name.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FORM = re.compile(r"^[0-9A-Fa-f]{6}:[^:]+\.(esp|esm|esl)$")   # "XXXXXX:Plugin.esp": the plugin's own local id
SCHEMA = 1
NEEDS = ("schema", "player", "quests", "inventory", "world", "location")
SAVE_AS = "ArgoniaCarry-replayed"


def faults(st: dict) -> list[str]:
    out = [f"missing {k}" for k in NEEDS if k not in st]
    if out:
        return out
    if st["schema"] != SCHEMA:
        out.append(f"schema {st['schema']}, this tool reads {SCHEMA}")
    p = st["player"]
    for k in ("name", "race", "level", "skills", "perks", "spells"):
        if k not in p:
            out.append(f"player.{k} missing")
    for f in [*p.get("perks", []), *p.get("spells", []), p.get("race", "")]:
        if not FORM.match(f):
            out.append(f"player form not 'XXXXXX:Plugin': {f!r}")
    for q in st["quests"]:
        if not q.get("edid") or not isinstance(q.get("stage"), (int, float)):
            out.append(f"quest row without edid and stage: {q}")
    for it in st["inventory"]:
        if not FORM.match(it.get("form", "")) or int(it.get("count", 0)) < 1:
            out.append(f"inventory row: {it}")
    loc = st["location"]
    if not FORM.match(loc.get("cell") or loc.get("worldspace") or ""):
        out.append(f"location without a cell or worldspace form: {loc}")
    for k in ("x", "y", "z"):
        if not isinstance(loc.get(k), (int, float)):
            out.append(f"location.{k} not a number")
    return out


def ref(form: str) -> str:
    """'XXXXXX:Plugin.esp' -> '{XXXXXX:Plugin.esp}': the plugin puts in the form id the running game gives that record
    (core/carry.h substitute), so the new game's load order is never guessed."""
    if not FORM.match(form):
        raise ValueError(f"not a form 'XXXXXX:Plugin': {form!r}")
    return "{" + form + "}"


def _n(v: float) -> str:
    return f"{v:g}"


def replay(st: dict, wait: float = 3.0) -> list[str]:
    R = ref
    p, w, loc, nat = st["player"], st["world"], st["location"], st.get("native", {})
    out = ["; 1 quests"]
    for q in st["quests"]:   # in the order captured (the data handler's order)
        if q.get("stage", 0) > 0:
            out.append(f"setstage {q['edid']} {int(q['stage'])}")
        out += [f"setobjectivecompleted {q['edid']} {o} 1" for o in q.get("objectives_done", [])]
        out += [f"setobjectivedisplayed {q['edid']} {o} 1" for o in q.get("objectives_shown", [])]
        if q.get("completed"):
            out.append(f"completequest {q['edid']}")
    out += [f"@wait {_n(wait)}", "; 2 character"]
    if p.get("race_edid"):
        out.append(f"player.setrace {p['race_edid']}")
    out.append(f"player.setlevel {int(p['level'])}")
    out += [f"player.setav {av} {_n(v)}" for av, v in sorted({**p["skills"], **p.get("attributes", {})}.items())]
    out += [f"player.addperk {R(f)}" for f in p["perks"]]
    out += [f"player.addspell {R(f)}" for f in p["spells"]]
    out += [f"@wait {_n(wait)}", "; 3 inventory", "player.removeallitems"]
    counts: dict[str, int] = {}
    for it in st["inventory"]:
        counts[it["form"]] = counts.get(it["form"], 0) + int(it["count"])
    out += [f"player.additem {R(f)} {n}" for f, n in counts.items()]
    out.append(f"@wait {_n(wait)}")
    for it in st["inventory"]:
        if "temper" in it:
            out.append(f"@temper {it['form']} {_n(it['temper'])}")
        if "enchant" in it:
            out.append(f"@enchant {it['form']} {it['enchant']} {_n(it.get('charge', 0))}")
        elif "enchant_effects" in it:
            eff = " ".join(f"{e['effect']}|{_n(e['magnitude'])}|{int(e['area'])}|{int(e['duration'])}" for e in it["enchant_effects"])
            out.append(f"@newenchant {it['form']} {it.get('enchant_kind', 'weapon')} {_n(it.get('charge', 0))} {eff}")
    out += [f"player.equipitem {R(it['form'])}" for it in st["inventory"] if it.get("equipped")]
    face = nat.get("face")
    if face:
        out += [f"@wait {_n(wait)}", "; 4 face"]
        out += [f"@headpart {h}" for h in face.get("headparts", [])]
        out += [f"@morph {i} {_n(v)}" for i, v in enumerate(face.get("morphs", []))]
        out += [f"@part {i} {int(v)}" for i, v in enumerate(face.get("parts", []))]
        out += [f"@tint {i} {int(t['type'])} {int(t['r'])} {int(t['g'])} {int(t['b'])} {_n(t['alpha'])}"
                for i, t in enumerate(face.get("tints", []))]
        if face.get("haircolor"):
            out.append(f"@haircolor {face['haircolor']}")
        if "weight" in face:
            out.append(f"@weight {_n(face['weight'])}")
        out.append("@face3d")
    out += [f"@wait {_n(wait)}", "; 5 world"]
    out += [f"{R(r)}.kill" for r in w.get("dead", [])]
    out += [f"@marker {m}" for m in nat.get("markers", [])]
    if "days_passed" in w:
        out.append(f"set gamedayspassed to {_n(w['days_passed'])}")
    if "hour" in w:
        out.append(f"set gamehour to {_n(w['hour'])}")
    out += [f"@wait {_n(wait)}", "; 6 location"]
    out.append(f"coc {loc['cell_edid']}" if loc.get("cell") else f"cow {loc['worldspace_edid']} {loc['cx']} {loc['cy']}")
    out += [f"@wait {_n(wait * 3)}"]   # the cell loads before the player is set in it
    out += [f"player.setpos {k} {_n(loc[k])}" for k in ("x", "y", "z")]
    if "angle" in loc:
        out.append(f"player.setangle z {_n(loc['angle'])}")
    out += [f"@wait {_n(wait)}", "; read back"]
    out += [f"@expect stage {q['edid']} {int(q['stage'])}" for q in st["quests"] if q.get("stage", 0) > 0]
    out.append(f"@expect level {int(p['level'])}")
    out += [f"@expect av {av} {_n(v)}" for av, v in sorted(p["skills"].items())]
    out += [f"@expect perk {f} yes" for f in p["perks"]]
    out += [f"@expect spell {f} yes" for f in p["spells"]]
    out += [f"@expect items {f} {n}" for f, n in counts.items()]
    out.append(f"@expect pos {_n(loc['x'])} {_n(loc['y'])} {_n(loc['z'])}")
    out.append(f"save {SAVE_AS}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("state")
    r = sub.add_parser("replay")
    r.add_argument("state")
    r.add_argument("--out")
    a = ap.parse_args(argv)
    st = json.loads(Path(a.state).read_text(encoding="utf-8"))
    bad = faults(st)
    for f in bad:
        print(f)
    if bad or a.cmd == "check":
        print("state file: " + ("ok" if not bad else f"{len(bad)} faults"))
        return 1 if bad else 0
    text = "\n".join(replay(st)) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
