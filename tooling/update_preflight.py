#!/usr/bin/env python3
"""Everything that can stop a fast update of the play machine, read before anything is built.

    python3 tooling/update_preflight.py [--base <set folder>] [--machine running|stopped|...] [place ...]

One line per step, `ok` or `STOP`, and exit 1 on a STOP. Reads only. Run by `update_play_machine.sh --fast` in its dry
run and again at the start of the real one (2026-12-23: a fast update of Gideon stopped four times, each stop found
only by running into it).
  - what is built: each named place's stored parts and kit models are as its record says, and its files say nothing that is
    not built (tools/places/built.py); the update makes no place
  - form ids: each place's committed ids are the files', and those of the records the plugin copies from other mods
    (newworld/places/copyids.json); an id given and not committed is lost to the plugin
  - mods: the archives a stage would unpack, and their size against the free disk
  - the play machine: running, or started now beside the build
"""
from __future__ import annotations

import argparse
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


def built_line(places: list[str]) -> tuple[bool, str]:
    from tools.places import built
    bad = built.check(places)
    return not bad, "what is built of the places: " + (f"{len(bad)} not as recorded, the first: {bad[0]}" if bad else "as recorded, and nothing their files say is left unbuilt")


def machine_line(state: str) -> tuple[bool, str]:
    if state == "streaming":
        return False, "the play machine: the owner is watching it"
    return True, f"the play machine: {state or 'not read'}" + ("" if state == "idle" else "; started beside the build")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--machine", default="")
    ap.add_argument("places", nargs="*")
    a = ap.parse_args(argv)
    import stack
    lines = [built_line(a.places)] if a.places else []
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
