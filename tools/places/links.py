"""Every link and enable parent a place's rows write in our ids is a row of the place: one to a row that was never
carried, or was removed, stops the place's build, so the lane check says it first (`check --only links`)."""
from __future__ import annotations

import json
import re
from pathlib import Path

FORM_KEY = re.compile(r".+:[0-9A-Fa-f]{6}$")   # a record of the game's: the build maps or drops it


def problems(place_id: str, places: Path) -> list[str]:
    rows = [json.loads(ln) for f in sorted((places / place_id / "spaces").glob("*/refs.jsonl"))
            for ln in f.read_text().splitlines() if ln.strip()]
    rows = [r for r in rows if not r.get("removed")]
    held = {r["id"] for r in rows}
    out = []
    for r in rows:
        ep = r.get("enable_parent")
        to = [("linked ref", x.get("ref")) for x in r.get("linked") or []]
        to.append(("enable parent", ep.get("ref") if isinstance(ep, dict) else ep))
        out += [f"{r['id']}: its {what} {ref} is no row of the place, so the build stops: carry the row or drop the link"
                for what, ref in to if ref and not FORM_KEY.match(str(ref)) and ref not in held]
    return out
