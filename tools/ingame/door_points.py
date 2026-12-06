"""Points for tools/ingame/door.sh: a door's outside arrival, where to look at it and its room's door, read from a
place's spaces; and, given a still's state, the heading turned round and the heading to the room's door."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.places import door_reach  # noqa: E402


EYE = 120.0     # the player's eye over the feet


def aim(ref: dict, base: dict | None, arrival: list[float]) -> tuple[float, float, float]:
    """Where the crosshair finds a door from its arrival: the middle of the model's bounds across (its x and y turned
    with the door: a carried door's panel may sit off its origin), at the player's eye height held inside the bounds'
    height. Never the bounds' mid-height: a mud hut's door model holds its arch (26..341), whose middle stands over
    the panel and, from an arrival a step away, sends the look steeply up past the door."""
    p, k = ref["pos"], float(ref.get("scale") or 1.0)
    b = (base or {}).get("bounds")
    if not b:
        return p[0], p[1], door_reach.middle(ref, base)
    cx, cy = (b[0][0] + b[1][0]) / 2 * k, (b[0][1] + b[1][1]) / 2 * k
    t = float((ref.get("rot") or [0, 0, 0])[2])
    x = p[0] + cx * math.cos(t) + cy * math.sin(t)       # Skyrim's z turn is clockwise seen from above
    y = p[1] - cx * math.sin(t) + cy * math.cos(t)
    lo, hi = p[2] + b[0][2] * k, p[2] + b[1][2] * k
    z = min(max(arrival[2] + EYE, lo + 20.0), hi - 20.0)
    return x, y, z


def points(spaces: Path, tail: str) -> str:
    for line in (spaces / "exterior" / "refs.jsonl").open():
        r = json.loads(line)
        if r["id"].endswith(tail) and r.get("door") and not r.get("removed"):
            d = r["door"]
            a = d["arrival"]
            x, y, z = aim(r, door_reach.bases().get(r.get("base")), a)
            rows = [json.loads(m) for m in (spaces / d["to_space"] / "refs.jsonl").open()]
            inner = next(q["pos"] for q in rows if d["to_ref"] in (q["id"], q.get("src")))
            return f"{a[0]:.0f},{a[1]:.0f},{a[2]:.0f} {x:.0f},{y:.0f},{z:.0f} {inner[0]:.0f},{inner[1]:.0f}"
    raise SystemExit(f"no door ending {tail} in {spaces}/exterior")


def turn(state: dict, inner: str) -> str:
    x, y = state["pos"][:2]
    ix, iy = map(float, inner.split(","))
    return f"{round(state['facing']['z'] + 180) % 360} {round(math.degrees(math.atan2(ix - x, iy - y)) % 360)}"


def pointed(state: dict) -> str:
    """The hex id of the reference under the crosshair, for `-Cmd 'ref=<id>'`; '' when none."""
    p = state.get("pointer") or {}
    return (p.get("ref") or "").split()[-1] if p.get("ref") and not p.get("picked") else ""


def lock(state: dict) -> str:
    """'locked <level>' when the reference read with `ref=` is locked, else 'open'. A locked door is unlocked by the
    console before E: E on it opens the lockpicking screen, and leaving that screen leaves the game without its HUD
    or a working E, which wedges every later still."""
    from tools.ingame.state import LOCKS
    r = state.get("ref") or {}
    return f"locked {LOCKS.get(r.get('lock_level'), r.get('lock_level'))}" if r.get("found") and r.get("locked") else "open"


def where(state: dict) -> str:
    """'outside' when the player stands in a world (an exterior cell), 'inside <cell>' in a room; with what the crosshair
    rested on, so a door that took nobody anywhere says whether the tool aimed at it."""
    p = state.get("pointer")
    aim = (f"pointer {p['ref']}" if p and not p.get("picked") else
           "pointer none (the tool aimed at nothing)" if not p else f"pointer none (only the console's pick, {p['ref']})")
    return ("outside" if state.get("worldspace") else f"inside {state.get('cell')}") + f" | {aim}"


if __name__ == "__main__":
    if sys.argv[1] in ("--pointed", "--lock"):
        st = json.load(open(sys.argv[2]))["state"] or {}
        print(pointed(st) if sys.argv[1] == "--pointed" else lock(st))
    elif sys.argv[1] == "--where":
        print(where(json.load(open(sys.argv[2]))["state"] or {}))
    elif sys.argv[1] == "--turn":
        print(turn(json.load(open(sys.argv[2]))["state"], sys.argv[3]))
    else:
        print(points(Path(sys.argv[1]), sys.argv[2]))
