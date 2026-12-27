"""The update's step for the owner's playthrough: copy his newest save (never writing it) and say what the game files
about to go onto the play machine do to it.

    python3 -m tools.savecarry.update_check --seal DIR [--from DIR] [--to DIR]

1. Copy: his newest save, by the time in its own file name's tail (yyyymmddhhmmss), from the saves pool
   (s3://argonia-saves-050977237313/pool/, which infra/gpu-box/saves-sync.ps1 fills from his Saves folder) or from a
   folder (--from), with its .skse co-save, into ~/.argonia/carry/saves/. The machine's own saves (argoniabase,
   ArgoniaWalk) are never his. The pool and his folder are only read.
2. Check: every record of ours the save has changed (tools/savecarry/ess.py changed_forms) against the plugins of
   the game files in DIR (tools/savecarry/espids.py): each one his save holds that the new files no longer make is
   listed, plugin and id; and each script value of ours it holds that the new files changed is counted: a load brings
   those up to date (skse/ArgoniaCatchUp). Exit 0 whatever it finds: no tool refuses an update; the update says it loudly.
Writes ~/.argonia/carry/latest.json (the save, its header, the plugins checked and what is gone) for the walk.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

from tools.savecarry import catchup, ess, espids, papyrus

POOL = "s3://argonia-saves-050977237313/pool/"
REGION = "eu-west-2"
MACHINE = re.compile(r"^(argoniabase|ArgoniaWalk|ArgoniaCarry)", re.I)
STAMP = re.compile(r"_(\d{14})_\d+_\d+\.ess$")
OURS = ("Argonia.esp", "ArgoniaNewWorld.esm", "ArgoniaMapMarkers.esp", "ArgoniaNWPlaces.esp", "ArgoniaScenes.esp",
        "ArgoniaQuests.esp")


def newest(names: list[str]) -> str | None:
    """His newest save among file names: by the game time stamp the game writes into each name, the machine's own
    saves left out."""
    cands = [(m.group(1), n) for n in names if (m := STAMP.search(n)) and not MACHINE.match(n)]
    return max(cands)[1] if cands else None


def copy(src: str | None, to: Path) -> Path | None:
    to.mkdir(parents=True, exist_ok=True)
    if src:
        names = [p.name for p in Path(src).iterdir()]
    else:
        ls = subprocess.run(["aws", "s3", "ls", POOL, "--region", REGION], capture_output=True, text=True, check=True)
        names = [ln.split(maxsplit=3)[3] for ln in ls.stdout.splitlines() if len(ln.split(maxsplit=3)) == 4]
    name = newest(names)
    if not name:
        return None
    for n in (name, name[:-4] + ".skse"):
        if n not in names:
            continue
        if src:
            shutil.copyfile(Path(src) / n, to / n)
        else:
            subprocess.run(["aws", "s3", "cp", "--quiet", "--region", REGION, POOL + n, str(to / n)], check=True)
    return to / name


def world(seal: Path) -> list[Path]:
    """The world file of these game files, which goes to the machine by itself: the manifest says where it stands."""
    try:
        f = Path(json.loads((seal / "manifest.json").read_text())["outside"]["world"]["path"])
    except (OSError, ValueError, KeyError, TypeError):
        return []
    return [f] if f.is_file() else []


def check(save: Path, seal: Path) -> dict:
    held = ess.changed_forms(save)
    out = {"save": save.name, "header": {k: v for k, v in ess.read(save, plugins=False).items()}, "plugins": {}}
    for pl in OURS:
        f = next(iter(sorted(seal.rglob(pl))), None)
        h = held.get(pl, set())
        if f is None:
            out["plugins"][pl] = {"held": len(h), "checked": False}
            continue
        gone = espids.held_gone(h, espids.records(f))
        out["plugins"][pl] = {"held": len(h), "checked": True, "gone": [f"{i:06X}" for i in gone]}
    try:
        out["old_values"] = [f"{f[0]}|{f[1]:06X}|{al} {s} {p}"
                             for f, al, s, p, _h, _n in catchup.stale(papyrus.Save(save), catchup.plugins([seal, *world(seal)]))]
    except (ValueError, KeyError, IndexError, struct.error) as e:
        out["old_values_unread"] = f"{type(e).__name__}: {e}"
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seal", required=True)
    ap.add_argument("--from", dest="src")
    ap.add_argument("--to", default=str(Path.home() / ".argonia/carry"))
    a = ap.parse_args(argv)
    to = Path(a.to)
    try:
        save = copy(a.src, to / "saves")
    except (subprocess.CalledProcessError, OSError) as e:
        print(f"His playthrough: his newest save could not be copied ({e}); nothing checked.")
        return 0
    if not save:
        print("His playthrough: no save of his found; nothing checked.")
        return 0
    rep = check(save, Path(a.seal))
    (to / "latest.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    h = rep["header"]
    print(f"His playthrough: newest save {save.name} ({h['name']}, level {h['level']}, {h['location']}) copied to {save}.")
    gone = {p: r["gone"] for p, r in rep["plugins"].items() if r.get("gone")}
    held = sum(r["held"] for r in rep["plugins"].values())
    if gone:
        print(f"His playthrough: LOUD: of the {held} records of ours his save has changed, these are no longer made: "
              + "; ".join(f"{p} {len(ids)} ({', '.join(ids[:6])}{' ...' if len(ids) > 6 else ''})" for p, ids in gone.items())
              + " (all in latest.json; docs/design/save-carry.md, trial 2 measures what a load does with them).")
    else:
        print(f"His playthrough: every one of the {held} records of ours his save has changed is still made.")
    if "old_values_unread" in rep:
        print(f"His playthrough: LOUD: the script values his save holds could not be read ({rep['old_values_unread']}).")
    else:
        print(f"His playthrough: {len(rep['old_values'])} script values of ours in his save are older than the game files; "
              "ArgoniaCatchUp sets them after the load.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
