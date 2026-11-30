"""python -m tools.places held [<place_id>]: studio work the owner's browsers hold and the server has not stored
(tools/places/studio/held.py), and every batch kept in quarantine (studio/frames.py). Read before calling a place's
notes done: work on his tablet is on no disk an agent reads. Exit 1 when anything is held or quarantined."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from tools.places.studio import held

OUT = Path(os.environ.get("PLACES_OUT", Path(__file__).resolve().parents[2] / "out" / "places"))


def main(argv: list[str]) -> int:
    pid = argv[0] if argv else None
    said = held.lines(OUT, pid)
    q = sorted((OUT / "quarantine").glob(f"{pid or '*'}/*.json"))
    said += [f"{p.parent.name}: quarantined batch {p.name} (kept whole, not applied; place it by hand)" for p in q]
    print("\n".join(said) if said else f"nothing held in any browser{' for ' + pid if pid else ''}, nothing quarantined")
    return 1 if said else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
