#!/usr/bin/env python3
"""Everything that can stop a fast update of the play machine, read before anything is built.

    python3 tooling/update_preflight.py --blocks [place ...]      the street blocks alone (asked again once the places are built)
    python3 tooling/update_preflight.py [--base <set folder>] [--machine running|stopped|...] [place ...]

One line per step, `ok` or `STOP`, and exit 1 on a STOP. Reads only. Run by `update_play_machine.sh --fast` in its dry
run and again at the start of the real one (2026-12-23: a fast update of Gideon stopped four times, each stop found
only by running into it).
  - plans: each place the one write needs (the base set's places, the named places' walking mesh group) with no
    standing plan; they are planned first, so this is said and stops nothing
  - form ids: each place's committed ids are the files', and those of the records the plugin copies from other mods
    (newworld/places/copyids.json); an id given and not committed is lost to the plugin
  - street blocks: each kit-built place's are of its pieces and the kit's models as they stand on this machine; a block that is
    not is left out by the build and its street drawn piece by piece (Castle Gideon's court at 21 frames a second, 2026-12-25)
  - mods: the archives a stage would unpack, and their size against the free disk
  - the play machine: running, or started now beside the build
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "infra" / "gpu-box"), str(REPO)]
GB = 1 << 30


def mods_line(owed: list[dict], free: int, reserve: int) -> tuple[bool, str]:
    """An archive and its unpacked copy are on the disk together; a small row may go below the reserve (stack.room).
    `need`: what the row's fetch and stage write beyond what is there (stack.update_need)."""
    need = sum(m["need"] for m in owed)
    names = " ".join(m["id"] for m in owed) or "none"
    ok = need <= 2 * GB or free - need >= reserve
    return ok, f"mods to unpack: {names}; about {need / GB:.1f} GB needed, {free / GB:.1f} GB free"


def ids_line(dirty: list[str]) -> tuple[bool, str]:
    return not dirty, ("form ids: as committed, the copied records' among them" if not dirty else
                       f"form ids given and not committed: {' '.join(dirty)}: level the main tree (tooling/level_main.sh)")


def blocks_line(places: list[str]) -> tuple[bool, str]:
    from tools.places import kit_blocks as K
    bad = []
    for p in places:
        d = REPO / "newworld/places" / p
        refs = d / "spaces/exterior/refs.jsonl"
        if not refs.exists():
            continue
        rows = [json.loads(ln) for ln in refs.read_text(encoding="utf-8").splitlines() if ln.strip()]
        made = json.loads((d / K.FILE).read_text())["blocks"] if (d / K.FILE).exists() else []
        faults = K.unseen(rows) + K.stale(d, rows) + [f"street block {b['name']} has no model on this machine ({b['model']})" for b in made if not K.on_disk(b["model"])]
        if faults:
            bad.append(f"{p}: {len(faults)} (the first: {faults[0]})")
    return not bad, "street blocks: " + ("; ".join(bad) + ": the kit's models and the place's rows are of different makings: land the rows made with "
                                         "these models, or make the blocks again" if bad else "as the pieces and the kits' models stand")


def machine_line(state: str) -> tuple[bool, str]:
    if state == "streaming":
        return False, "the play machine: the owner is watching it"
    return True, f"the play machine: {state or 'not read'}" + ("" if state == "idle" else "; started beside the build")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--blocks", action="store_true")
    ap.add_argument("--machine", default="")
    ap.add_argument("places", nargs="*")
    a = ap.parse_args(argv)
    if a.blocks:
        ok, text = blocks_line(a.places)
        print(f"{'ok  ' if ok else 'STOP'} {text}")
        return 0 if ok else 1
    import stack
    lines = [blocks_line(a.places)] if a.places else []
    if a.base and a.places:
        from tools.places.plugin_places import owed_plans
        owed = owed_plans(json.loads((Path(a.base) / "places/plugin/build.json").read_text()), a.places)
        lines.append((True, f"plans to make first: {' '.join(owed) or 'none'}"))
    dirty = [ln[3:] for ln in subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--untracked-files=all", "--",
                                              "newworld/places/*/formids*.json", "newworld/places/copyids.json"],
                                             capture_output=True, text=True).stdout.splitlines()]
    lines.append(ids_line(dirty))
    doc = stack.manifest()
    owed = stack.fetch_owed(doc)
    lines.append(mods_line([{"id": m["id"], "need": stack.update_need(m)} for m in doc["mods"] if m["id"] in owed], shutil.disk_usage(stack.HOME).free, stack.RESERVE))
    lines.append(machine_line(a.machine))
    for ok, text in lines:
        print(f"{'ok  ' if ok else 'STOP'} {text}")
    return 0 if all(ok for ok, _ in lines) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
