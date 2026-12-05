"""Every proving-ground station placement has its promise row, keyed by its reference (`PGnn placement <ref>`), so a
new station never leaves the place's draft check red with an unsaid placement (stations.py `_promise_rows`)."""

import json
from pathlib import Path

from tools.places import promises

REPO = Path(__file__).resolve().parents[2]
FORMS = REPO / "tools/questform/provingground/forms"
PLACE = REPO / "newworld/places/proving-ground"


def test_each_station_placement_has_its_promise_row():
    said = {s.get("key") for r in promises.load(PLACE) for s in r.get("said") or []}
    missing = []
    for f in sorted(FORMS.glob("*.json")):
        form = json.loads(f.read_text())
        for r in form["refs"]:
            if "at" in r or "existing" in r["placement"]:
                where = f"{f.stem.upper()} placement {r['id']}"
                if promises.key(where, "") not in said:
                    missing.append(where)
    assert not missing, missing
