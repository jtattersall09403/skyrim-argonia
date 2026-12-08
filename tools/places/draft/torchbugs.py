"""Torchbugs at a place: every living Hist and every Hist sap pool has a swarm of night torchbug spawners within REACH,
and every other torchbug spot is a swarm too, never a couple of bugs.

Skyrim puts its torchbug spawners by still water and trees (docs/design/ecology.md, Torchbugs);
a Hist and its pool of sap are both. The world's ecology stage gives each Hist of the wilds a group
(tools/newworld/ecology/place.py `torchbugs`); a place's Hist stands on held ground the stage keeps clear, so its
torchbugs are the place's own row: Skyrim's spawner SPAWNER (torchbugs and luna moths, 20 to 23 h, three at most),
added by hand in the studio scene, HIST_RING_M from the trunk, over the pool or at its rim, never on a path or a door's
threshold. Skyrim.esm's largest firefly gatherings hold about ten insects within 14 m and fifteen within 21 m (three
a spawner; its median spot one spawner of three): a Hist or its pool has HIST_SWARM spawners (fifteen insects), any other
torchbug spot SWARM (twelve), spread through the spawner's 14 m leash.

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
HIST_SWARM = 5                    # spawners within REACH of a Hist or its sap pool: fifteen insects
SWARM = 4                         # spawners within REACH of any torchbug spawner: twelve insects, never a couple


def is_spawner(r: dict, bases: dict) -> bool:
    return r.get("base") == SPAWNER or str((bases.get(r.get("base")) or {}).get("edid") or "") in SPAWNERS


def findings(ext: list[dict], bases: dict) -> list[str]:
    """One line per living Hist and per sap pool with fewer than HIST_SWARM torchbug spawners within REACH, and per
    torchbug spawner with fewer than SWARM within REACH of it (itself counted)."""
    spawners = [r for r in ext if is_spawner(r, bases) and r.get("pos")]
    bugs = [r["pos"][:2] for r in spawners]
    out = []
    for t in sap.pooled(ext, bases):
        if (n := sum(math.dist(b, t["pos"][:2]) <= REACH for b in bugs)) < HIST_SWARM:
            out.append(f"{t['id']}: a Hist with {n} torchbug spawners within {REACH / 70:.0f} m, fewer than {HIST_SWARM}")
    for p in ext:
        if p.get("base") in sap.POOLS and (n := sum(math.dist(b, sap.centre(p)) <= REACH for b in bugs)) < HIST_SWARM:
            out.append(f"{p['id']}: a sap pool with {n} torchbug spawners within {REACH / 70:.0f} m, fewer than {HIST_SWARM}")
    for r in spawners:
        if (n := sum(math.dist(b, r["pos"][:2]) <= REACH for b in bugs)) < SWARM:
            out.append(f"{r['id']}: a torchbug spot of {n} spawners within {REACH / 70:.0f} m, fewer than {SWARM}")
    return out


def subject(finding: str) -> str:
    """The Hist, pool or spawner a finding is about (its ref id before the colon): an owed row holds its subject
    whatever the finding's wording, so a reworded rule never turns a reasoned row into a new fault."""
    return finding.split(": ", 1)[0]


def owed(pdir: Path) -> dict[str, str]:
    """The owed subjects with the reason each is let stand ("" where a row gives none)."""
    f = pdir / OWED
    rows = json.loads(f.read_text())["owed"] if f.exists() else []
    return ({subject(r): "" for r in rows if isinstance(r, str)}
            | {subject(r["finding"]): r.get("why") or "" for r in rows if isinstance(r, dict)})


def faults(ext: list[dict], bases: dict, pdir: Path) -> list[str]:
    """Every finding but one the place lets stand with a reason: an owed row with none is still a fault."""
    o = owed(pdir)
    return [f if subject(f) not in o else f"{f} (owed in {OWED} with no reason: add the torchbugs, or give its row a why)"
            for f in findings(ext, bases) if not o.get(subject(f))]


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
        keep = owed(pdir)   # a reason given stays with its subject
        rows = [{"finding": f, "why": keep[subject(f)]} if keep.get(subject(f)) else f for f in sorted(found)]
        (pdir / OWED).write_text(json.dumps({"rule": "every living Hist and sap pool has torchbugs (tools/places/draft/torchbugs.py)",
                                             "owed": rows}, indent=1) + "\n")
    o = owed(pdir)
    for f in found:
        print(("owed  " if subject(f) in o else "NEW   ") + f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
