"""Points for tools/ingame/door.sh: a door's outside arrival, where to look at it and its room's door, read from a
place's spaces; and, given a still's state, the heading turned round and the heading to the room's door."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.places import door_reach  # noqa: E402


def points(spaces: Path, tail: str) -> str:
    for line in (spaces / "exterior" / "refs.jsonl").open():
        r = json.loads(line)
        if r["id"].endswith(tail) and r.get("door") and not r.get("removed"):
            d, p = r["door"], r["pos"]
            # aim at the door's middle from its model's bounds: a carried door's origin may be mid-height (a thatch
            # hut door spans -75..73), where a fixed lift over the origin aims over the door at its lintel
            mid = door_reach.middle(r, door_reach.bases().get(r.get("base")))
            a = d["arrival"]
            rows = [json.loads(m) for m in (spaces / d["to_space"] / "refs.jsonl").open()]
            inner = next(q["pos"] for q in rows if d["to_ref"] in (q["id"], q.get("src")))
            return f"{a[0]:.0f},{a[1]:.0f},{a[2]:.0f} {p[0]:.0f},{p[1]:.0f},{mid:.0f} {inner[0]:.0f},{inner[1]:.0f}"
    raise SystemExit(f"no door ending {tail} in {spaces}/exterior")


def turn(state: dict, inner: str) -> str:
    x, y = state["pos"][:2]
    ix, iy = map(float, inner.split(","))
    return f"{round(state['facing']['z'] + 180) % 360} {round(math.degrees(math.atan2(ix - x, iy - y)) % 360)}"


def where(state: dict) -> str:
    """'outside' when the player stands in a world (an exterior cell), 'inside <cell>' in a room; with what the crosshair
    rested on, so a door that took nobody anywhere says whether the tool aimed at it."""
    p = state.get("pointer")
    aim = f"pointer {p['ref']}" if p else "pointer none (the tool aimed at nothing)"
    return ("outside" if state.get("worldspace") else f"inside {state.get('cell')}") + f" | {aim}"


if __name__ == "__main__":
    if sys.argv[1] == "--where":
        print(where(json.load(open(sys.argv[2]))["state"] or {}))
    elif sys.argv[1] == "--turn":
        print(turn(json.load(open(sys.argv[2]))["state"], sys.argv[3]))
    else:
        print(points(Path(sys.argv[1]), sys.argv[2]))
