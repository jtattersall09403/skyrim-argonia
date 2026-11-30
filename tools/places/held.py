"""python -m tools.places held [<place_id>]: studio work the owner's browsers hold and the server has not stored
(tools/places/studio/held.py), and every batch kept in quarantine (studio/frames.py). Read before calling a place's
notes done: work on his tablet is on no disk an agent reads. Exit 1 when anything is held or quarantined."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from tools.places.studio import held

OUT = Path(os.environ.get("PLACES_OUT", Path(__file__).resolve().parents[2] / "out" / "places"))


def refused_writes(pid: str | None = None, since_days: float = 14) -> list[str]:
    """The owner's writes the server refused (out/places/studio-writes.log and its rotated .1): when, what, why."""
    import json
    import time
    cut = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - since_days * 86400))
    out = []
    for p in (OUT / "studio-writes.log.1", OUT / "studio-writes.log"):
        try:
            lines = p.read_text().splitlines()
        except OSError:
            continue
        for ln in lines:
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if r.get("status", 0) >= 400 and r.get("at", "") >= cut and (not pid or r.get("place") == pid):
                out.append(f"{r['place']}: {r['kind']} refused {r['at']} ({r['status']}, {r.get('bytes', 0)} bytes): "
                           f"{r.get('reason') or 'no reason given'}")
    return out


def main(argv: list[str]) -> int:
    pid = argv[0] if argv else None
    said = held.lines(OUT, pid)
    q = sorted((OUT / "quarantine").glob(f"{pid or '*'}/*.json"))
    said += [f"{p.parent.name}: quarantined batch {p.name} (kept whole, not applied; place it by hand)" for p in q]
    said += refused_writes(pid)
    print("\n".join(said) if said else f"nothing held in any browser{' for ' + pid if pid else ''}, nothing quarantined")
    return 1 if said else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
