"""Points for tools/ingame/door.sh: a door's outside arrival, where to look at it and its room's door, read from a
place's spaces; and, given a still's state, the heading turned round and the heading to the room's door."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path


def points(spaces: Path, tail: str) -> str:
    for line in (spaces / "exterior" / "refs.jsonl").open():
        r = json.loads(line)
        if r["id"].endswith(tail) and r.get("door") and not r.get("removed"):
            d, p = r["door"], r["pos"]
            a = d["arrival"]
            rows = [json.loads(m) for m in (spaces / d["to_space"] / "refs.jsonl").open()]
            inner = next(q["pos"] for q in rows if q["id"] == d["to_ref"])
            return f"{a[0]:.0f},{a[1]:.0f},{a[2]:.0f} {p[0]:.0f},{p[1]:.0f},{p[2] + 90:.0f} {inner[0]:.0f},{inner[1]:.0f}"
    raise SystemExit(f"no door ending {tail} in {spaces}/exterior")


def turn(state: dict, inner: str) -> str:
    x, y = state["pos"][:2]
    ix, iy = map(float, inner.split(","))
    return f"{round(state['facing']['z'] + 180) % 360} {round(math.degrees(math.atan2(ix - x, iy - y)) % 360)}"


if __name__ == "__main__":
    if sys.argv[1] == "--turn":
        print(turn(json.load(open(sys.argv[2]))["state"], sys.argv[3]))
    else:
        print(points(Path(sys.argv[1]), sys.argv[2]))
