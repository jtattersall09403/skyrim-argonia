"""A carried playthrough: the state file captured from a copy of the owner's save, checked, and turned into the
console lines that put it onto a new game (docs/design/save-carry.md).

    python3 -m tools.savecarry.carry check STATE.json          the file's shape; exit 1 naming each fault
    python3 -m tools.savecarry.carry replay STATE.json [--out F]  the console lines, in the order they must run

The lines run in five steps, each after the one before has taken: quests first (setstage runs a stage's results, so
what a quest gives or moves happens as in play; startstate's proven block), then the character (level, skills, perks,
spells), then what he holds (the inventory emptied of what the new game's quests gave, then his own, equipped last),
then the world (the dead, the time), and last the move to where he stood. A face, tempering,
enchantments, map markers found and containers emptied are not console work: the capture plugin
writes them and puts them back itself (the state's `native`
block, passed through untouched).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FORM = re.compile(r"^[0-9A-Fa-f]{6}:[^:]+\.(esp|esm|esl)$")   # "XXXXXX:Plugin.esp": the plugin's own local id
SCHEMA = 1
NEEDS = ("schema", "source_save", "player", "quests", "inventory", "world", "location")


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
    for f in [*p.get("perks", []), *p.get("spells", []), *p.get("shouts", []), p.get("race", "")]:
        if not FORM.match(f):
            out.append(f"player form not 'XXXXXX:Plugin': {f!r}")
    for q in st["quests"]:
        if not q.get("edid") or not isinstance(q.get("stage"), int):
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


def ref(form: str, plugins: dict[str, int]) -> str:
    """'XXXXXX:Plugin.esp' -> the load-order form id the console takes ('2A0184E1'): index from the new game's
    load order, never the old save's, so a reordered load order still lands on the record."""
    local, plugin = form.split(":", 1)
    if plugin not in plugins:
        raise KeyError(f"{plugin} is not in the new game's load order")
    return f"{plugins[plugin]:02X}{int(local, 16) & 0xFFFFFF:06X}"


def replay(st: dict, plugins: dict[str, int]) -> list[str]:
    R = lambda f: ref(f, plugins)  # noqa: E731
    p, w, loc = st["player"], st["world"], st["location"]
    out = ["; 1 quests"]
    for q in st["quests"]:   # in the order captured (the capture writes them in the order they were started)
        if q.get("stage", 0) > 0:
            out.append(f"setstage {q['edid']} {q['stage']}")
        for o in q.get("objectives_done", []):
            out.append(f"setobjectivecompleted {q['edid']} {o} 1")
        for o in q.get("objectives_shown", []):
            out.append(f"setobjectivedisplayed {q['edid']} {o} 1")
        if q.get("completed"):
            out.append(f"completequest {q['edid']}")
    out.append("; 2 character")
    out.append(f"player.setlevel {int(p['level'])}")
    for av, v in sorted(p["skills"].items()):
        out.append(f"player.setav {av} {v:g}")
    for av, v in sorted(p.get("attributes", {}).items()):
        out.append(f"player.setav {av} {v:g}")
    out += [f"player.addperk {R(f)}" for f in p["perks"]]
    out += [f"player.addspell {R(f)}" for f in [*p["spells"], *p.get("shouts", [])]]
    out += [f"player.teachword {R(f)}" for f in p.get("words", [])]
    out.append("; 3 inventory")
    out.append("player.removeallitems")
    for it in st["inventory"]:
        out.append(f"player.additem {R(it['form'])} {int(it['count'])}")
    out += [f"player.equipitem {R(it['form'])}" for it in st["inventory"] if it.get("equipped")]
    out.append("; 4 world")
    out += [f"prid {R(r)}\nkill" for r in w.get("dead", [])]
    if "days_passed" in w:
        out.append(f"set gamedayspassed to {w['days_passed']:g}")
    if "hour" in w:
        out.append(f"set gamehour to {w['hour']:g}")
    out.append("; 5 location")
    cell = loc.get("cell")
    out.append(f"player.moveto {R(loc['anchor'])}" if loc.get("anchor") else f"coc {loc['cell_edid']}" if cell else
               f"cow {loc['worldspace_edid']} {loc['cx']} {loc['cy']}")
    out.append(f"player.setpos x {loc['x']:g}\nplayer.setpos y {loc['y']:g}\nplayer.setpos z {loc['z']:g}")
    if "angle" in loc:
        out.append(f"player.setangle z {loc['angle']:g}")
    return "\n".join(out).splitlines()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("state")
    r = sub.add_parser("replay")
    r.add_argument("state")
    r.add_argument("--plugins", required=True, help="the new game's plugins.txt order as JSON {plugin: index}")
    r.add_argument("--out")
    a = ap.parse_args(argv)
    st = json.loads(Path(a.state).read_text(encoding="utf-8"))
    bad = faults(st)
    for f in bad:
        print(f)
    if bad or a.cmd == "check":
        print("state file: " + ("ok" if not bad else f"{len(bad)} faults"))
        return 1 if bad else 0
    lines = replay(st, json.loads(Path(a.plugins).read_text(encoding="utf-8")))
    text = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
