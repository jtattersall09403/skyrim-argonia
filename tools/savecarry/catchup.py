"""The data file of ArgoniaCatchUp (skse/ArgoniaCatchUp): every value our plugins put on a script of ours, and the
people to put back in their own place, so a saved game that is loaded runs with the plugins as they are now.

    python3 -m tools.savecarry.catchup --files DIR|PLUGIN... --out FILE [--save SAVE.ess]

--files names our plugins or folders that hold them (the game files about to go onto the play machine and the world
file, which goes there by itself; or out/). With --save, says what a load of
that save will have set. The moves are newworld/sources/save_moves.json: a person a fault of ours left in the wrong
place, the cell he is wrongly in, and the quest stage before which he belongs in his own (no row for a person whose
own day moves him). A form is written "Plugin|HEXID|alias".
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path

from tools.savecarry import espids, papyrus, vmad

REPO = Path(__file__).resolve().parents[2]
MOVES = REPO / "newworld/sources/save_moves.json"
OURS = ("Argonia.esp", "ArgoniaNewWorld.esm", "ArgoniaMapMarkers.esp", "ArgoniaNWPlaces.esp", "ArgoniaScenes.esp",
        "ArgoniaQuests.esp")
SCRIPT = re.compile(r"(^|_)(ARG|ANW)_", re.I)


def plugins(files: list[Path]) -> list[Path]:
    """Our plugins among files and folders, each once: the first named that holds it."""
    have = [f for root in files for f in ([root] if root.is_file() else
            sorted((p for p in root.rglob("Argonia*.es[pm]") if "small" not in str(p.parent)), key=lambda f: (len(f.parts), str(f))))]
    return [f for p in OURS if (f := next((x for x in have if x.name == p), None))]


def rows(files: list[Path]):
    """(form, alias, script, property, value) of every value on a script of ours."""
    for f in files:
        for key, rec in vmad.plugin(f).items():
            for alias, scripts in rec["scripts"].items():
                for name, props in scripts.items():
                    if SCRIPT.search(name):
                        for p, v in props.items():
                            yield key, alias, name, p, v


def _form(v) -> str:
    return f"{v[0][0]}|{v[0][1]:06X}|{v[1]}" if v else "-"


def _text(s: str) -> str:
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")


def _one(v) -> tuple[str, str]:
    if isinstance(v, bool):
        return "b", str(int(v))
    if isinstance(v, int):
        return "i", str(v)
    if isinstance(v, float):
        return "f", repr(v)
    if isinstance(v, str):
        return "s", _text(v)
    return "o", _form(v)


def line(form, alias: int, script: str, prop: str, value) -> str | None:
    """One row of the file; None for an empty array, whose kind the plugin's own bytes tell but a reader has no use
    for (an empty array and none are one to a script of ours)."""
    head = ["v", _form((form, alias)), script, prop]
    if isinstance(value, list):
        if not value:
            return None
        kinds = [_one(x) for x in value]
        return "\t".join([*head, kinds[0][0].upper(), *(x for _k, x in kinds)])
    return "\t".join([*head, *_one(value)])


def moves(doc: list[dict]) -> list[str]:
    form = lambda s: f"{s.rsplit('|', 1)[0]}|{int(s.rsplit('|', 1)[1], 16):06X}|-1"
    return ["\t".join(["m", form(m["ref"]), form(m["from_cell"]), form(m["quest"]), str(m["before_stage"])]) for m in doc]


def unmade(mv: list[dict], files: list[Path]) -> list[str]:
    """The moves whose person, cell or quest is no such record of the plugins: such a move does nothing in the game."""
    have = {f.name.lower(): espids.records(f) for f in files}
    out = []
    for m in mv:
        for k, typ in (("ref", "ACHR"), ("from_cell", "CELL"), ("quest", "QUST")):
            pl, i = m[k].rsplit("|", 1)
            got = have.get(pl.lower(), {}).get(int(i, 16))
            if not got or got[0] != typ:
                out.append(f"{k} {m[k]} is {'a ' + got[0] if got else 'no record'} of the plugins, not a {typ}")
    return out


def text(files: list[Path], mv: list[dict]) -> str:
    out = ["# ArgoniaCatchUp 1: written by tools/savecarry/catchup.py"]
    out += [ln for r in rows(files) if (ln := line(*r))]
    return "\n".join(out + moves(mv)) + "\n"


def _norm(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, float):
        return struct.pack("<f", v)
    if isinstance(v, str):
        return v.lower() or None
    if isinstance(v, list):
        return [_norm(x) for x in v]
    return tuple(_norm(x) if isinstance(x, tuple) else x for x in v) if isinstance(v, tuple) else v


def stale(save: papyrus.Save, files: list[Path]) -> list[tuple]:
    """(form, alias, script, property, held, now) of each value the save holds that is not what the plugins hold."""
    now: dict[tuple, dict] = {}
    for form, alias, script, prop, v in rows(files):
        now.setdefault(((form[0].lower(), form[1]), alias, script.lower()), {})[f"::{prop.lower()}_var"] = (form, prop, v)
    out = []
    for r in papyrus.read(save):
        pl, i = save.name(r["form"])
        want = now.get(((pl.lower(), i), r["alias"], r["script"].lower()))
        if not want:
            continue
        held = {k.lower(): v for k, v in r["vars"].items()}
        for k, (form, prop, v) in want.items():
            if k in held and _norm(held[k]) != _norm(v) and not (held[k] in (None, []) and v in (None, [])):
                out.append((form, r["alias"], r["script"], prop, held[k], v))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--files", required=True, nargs="+", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--save", type=Path)
    a = ap.parse_args(argv)
    fs, mv = plugins(a.files), json.loads(MOVES.read_text(encoding="utf-8"))["moves"]
    if len(fs) < len(OURS):
        print(f"catchup: not found: {', '.join(p for p in OURS if p not in {f.name for f in fs})}", file=sys.stderr)
        return 1
    for m in list(mv):   # the values go all the same: a bad move is left out, and said
        if bad := unmade([m], fs):
            print("catchup: LOUD: a move of save_moves.json is left out: " + "; ".join(bad), file=sys.stderr)
            mv.remove(m)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        t = text(fs, mv)
        a.out.write_bytes(t.encode("utf-8"))
        print(f"catchup: {t.count(chr(10) + 'v')} values and {len(mv)} moves of {len(fs)} plugins written to {a.out}")
    if a.save:
        for form, alias, script, prop, held, v in (got := stale(papyrus.Save(a.save), fs)):
            print(f"old   {form[0]}|{form[1]:06X}|{alias} {script} {prop}: {str(held)[:60]} -> {str(v)[:60]}")
        print(f"catchup: {len(got)} values of the save are older than the plugins")
    return 0


if __name__ == "__main__":
    sys.exit(main())
