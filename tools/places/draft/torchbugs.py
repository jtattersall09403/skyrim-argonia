"""Torchbugs at a place's Hists: every living Hist and every Hist sap pool has a night torchbug spawner within REACH.

Skyrim puts its torchbug spawners by still water and trees (docs/design/ecology.md, Torchbugs);
a Hist and its pool of sap are both. The world's ecology stage gives each Hist of the wilds a group
(tools/newworld/ecology/place.py `torchbugs`); a place's Hist stands on held ground the stage keeps clear, so its
torchbugs are the place's own row: Skyrim's spawner SPAWNER (torchbugs and luna moths, 20 to 23 h, three at most),
added by hand in the studio scene, HIST_RING_M from the trunk, over the pool or at its rim, never on a path or a door's
threshold.

Every finding fails the draft check unless the place's `torchbugs_owed.json` lets it stand with a reason (a row
{"finding": ..., "why": ...}); a bare owed row still fails. A place cures one by adding the spawners, and the next
`python -m tools.places.draft.torchbugs owe <place_id>` drops the cured row and keeps each reason given.

    python -m tools.places.draft.torchbugs list <place_id>     the findings, owed or new
    python -m tools.places.draft.torchbugs owe <place_id>      write today's findings as owed
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from tools.places.draft import sap

SPAWNER = "Skyrim.esm:0D96C3"     # critterSpawnInsects_ManyNocturnalOnly
SPAWNERS = frozenset({"critterSpawnInsects_ManyNocturnalOnly", "critterSpawnInsects_SingleNocturnalOnly",
                      "critterSpawnFirefly24x7", "critterSpawnDragonfliesFireflies24x7", "critterSpawnInsects_Many",
                      "critterSpawnInsects_Single", "critterSpawnInsects_Few"})   # Skyrim's spawners that start torchbugs
REACH = 12.0 * 70                 # units: a spawner this near a trunk or a pool's centre is its torchbugs
HIST_RING_M = (4.0, 12.0)
OWED = "torchbugs_owed.json"
GROUP = 2                         # spawners within REACH: a group, never a lone bug


def is_spawner(r: dict, bases: dict) -> bool:
    return r.get("base") == SPAWNER or str((bases.get(r.get("base")) or {}).get("edid") or "") in SPAWNERS


def findings(ext: list[dict], bases: dict) -> list[str]:
    """One line per living Hist and per sap pool with fewer than GROUP torchbug spawners within REACH."""
    bugs = [r["pos"][:2] for r in ext if is_spawner(r, bases) and r.get("pos")]
    out = []
    for t in sap.pooled(ext, bases):
        if sum(math.dist(b, t["pos"][:2]) <= REACH for b in bugs) < GROUP:
            out.append(f"{t['id']}: a Hist with no torchbugs within {REACH / 70:.0f} m")
    for p in ext:
        if p.get("base") in sap.POOLS and sum(math.dist(b, sap.centre(p)) <= REACH for b in bugs) < GROUP:
            out.append(f"{p['id']}: a sap pool with no torchbugs within {REACH / 70:.0f} m")
    return out


def owed(pdir: Path) -> dict[str, str]:
    """The owed findings with the reason each is let stand ("" where a row gives none)."""
    f = pdir / OWED
    rows = json.loads(f.read_text())["owed"] if f.exists() else []
    return {r: "" for r in rows if isinstance(r, str)} | {r["finding"]: r.get("why") or "" for r in rows if isinstance(r, dict)}


def faults(ext: list[dict], bases: dict, pdir: Path) -> list[str]:
    """Every finding but one the place lets stand with a reason: an owed row with none is still a fault."""
    o = owed(pdir)
    return [f if f not in o else f"{f} (owed in {OWED} with no reason: add the torchbugs, or give its row a why)"
            for f in findings(ext, bases) if not o.get(f)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=("list", "owe"))
    ap.add_argument("place_id")
    a = ap.parse_args(argv)
    from tools.places.draft.stages import Standing
    st = Standing(a.place_id)
    pdir = st.pdir if hasattr(st, "pdir") else Path(__file__).resolve().parents[3] / "newworld/places" / a.place_id
    found = findings(st.ext, st.bases)
    if a.what == "owe":
        keep = owed(pdir)   # a reason given stays with its finding
        rows = [{"finding": f, "why": keep[f]} if keep.get(f) else f for f in sorted(found)]
        (pdir / OWED).write_text(json.dumps({"rule": "every living Hist and sap pool has torchbugs (tools/places/draft/torchbugs.py)",
                                             "owed": rows}, indent=1) + "\n")
    o = owed(pdir)
    for f in found:
        print(("owed  " if f in o else "NEW   ") + f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
