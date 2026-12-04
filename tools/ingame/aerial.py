"""A drafted place seen whole from the air, in the game: the overview still for the dashboard and the Atlas.

    tools/ingame/hand.sh aerial <place>... [--from se] [--dry]      (python3 -m tools.ingame.aerial)

How: the player is the camera. Collision is turned off (`tcl`), so the player hangs where it is put and never falls,
and is moved by the hand plugin's own move (no seat) to a point up and back from the place's middle, faced at the
middle, in first person (no body in view). The player, not a free camera, because the game loads and attaches the
cells round the player and the plugin's settle wait (every grid cell attached, the scene still) is measured there; a
free camera leaves the player's cells behind and has no settle to wait on.

The view is found by eye: the first frame is a guess (aimed at the median of the place's buildings, a far building
dropped, from the side the main way in faces, PITCH degrees down, back no more than MAX_BACK across and MAX_OVER_ROOFS
over the roofs, since the game draws full detail only about two cells round the player; raised until its line of
sight clears every tree of the place by TREE_CLEAR; a place too wide for one frame in two or three parts). The agent
looks at it and moves the camera itself with `--pose x,y,z,yaw,pitch` (up over the canopy, back, round to the open
side) until the buildings fill the middle third with no tree in front, five tries a place at most; `--save` keeps the
accepted pose in newworld/stills/aerials.json, and every later take of that place uses it without a search.
Midday. The weather: the region's own
fair weather of the family the game is showing there (ANW_W_<Region>_Fair, its form id read from the world file and
the load index from the game's state), forced (`fw`) and set at once (`sw`) in the console call whose settled still is the aerial (no move after it: a
move lets the region's weather back). The HUD hidden (`tm`) for the still only. Every place's still is refused when the game reports the player fell (collision on), the weather is not the
fair one, or the scene did not settle; refused stills are kept with the reason. After the last place the HUD and
collision are put back. The stills are candidates for tools/newworld/stills.py (`stills approve` after a `reader`
agent reads each cold).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

from tools.ingame.look import EYE, HAND, PLACES, facing

REPO = Path(__file__).resolve().parents[2]
WORLD = REPO / "out" / "newworld" / "plugin" / "ArgoniaNewWorld.esm"
AERIAL_DIR = Path.home() / ".argonia" / "state" / "stills" / "aerial"
PITCH = 35.0        # degrees down (30 to 40)
FOV = 60.0          # the view the buildings are fitted to (Skyrim's horizontal 75 less its 16:9 crop and the sides)
MARGIN = 1.25
MAX_BACK = 5000.0   # the camera (the player) this near the buildings' middle across: the game loads full detail
                    # only about two cells round the player, so a camera further off sees far terrain and no building
MAX_OVER_ROOFS = 3500.0
ROOF = 800.0        # a building's roof over its reference
MIN_SLANT = 3500.0  # a small camp is still seen from over its trees (2000 up), where its ground reads
FALL = 100.0        # the player this far under where it was put has fallen: collision was on
SPREAD = 0.8        # the frame holds this share of the buildings round their middle (the rest at its edges)
TREE_H = 2500.0     # a tree's height at scale 1 (the province's tall cypress and Hist crowns)
TREE_NEAR = 1200.0  # a tree this near the line of sight across can stand in front of it
TREE_CLEAR = 300.0
NEAR_END = 0.85     # trees among the buildings themselves (the sight line's last stretch) are part of the view
POSES = REPO / "newworld" / "stills" / "aerials.json"
MAX_PARTS = 3       # a place too wide for one frame is taken as this many parts at most, never from higher
SIDES = {"n": 0, "ne": 45, "e": 90, "se": 135, "s": 180, "sw": 225, "w": 270, "nw": 315}


def exterior(place: str, places: Path = PLACES) -> list[dict]:
    from tools.places import edits
    sp = edits.load_place(places / place)["spaces"].get("exterior") or {}
    return [r for r in sp.get("refs") or [] if r.get("pos") and not r.get("removed")]


def buildings(refs: list[dict]) -> list[list[float]]:
    """The place's buildings' positions (statics where it has none), the far outliers dropped: a building further from
    the median than three times the median distance."""
    pts = [[float(v) for v in r["pos"]] for r in refs if r.get("kind") == "building"] or \
          [[float(v) for v in r["pos"]] for r in refs if r.get("kind") == "static"]
    if len(pts) < 3:
        return pts
    mx, my = pct([p[0] for p in pts], .5), pct([p[1] for p in pts], .5)
    d = [math.hypot(p[0] - mx, p[1] - my) for p in pts]
    cut = 3 * max(pct(d, .5), 300.0)
    return [p for p, k in zip(pts, d) if k <= cut]


def pct(v: list[float], q: float) -> float:
    s = sorted(v)
    k = (len(s) - 1) * q
    i = int(k)
    return s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (k - i)


def fits() -> float:
    """The widest radius of buildings one frame holds within MAX_BACK across and MAX_OVER_ROOFS up."""
    slant = min(MAX_BACK / math.cos(math.radians(PITCH)), MAX_OVER_ROOFS / math.sin(math.radians(PITCH)))
    return slant * math.tan(math.radians(FOV / 2)) / MARGIN


def parts(pts: list[list[float]], k: int) -> list[list[list[float]]]:
    """The buildings split into k groups along their longest axis (equal counts), each a frame."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    axis = 0 if max(xs) - min(xs) >= max(ys) - min(ys) else 1
    s = sorted(pts, key=lambda p: p[axis])
    n = len(s)
    return [s[i * n // k:(i + 1) * n // k] for i in range(k)]


def frame(pts: list[list[float]], bearing: float, side: str) -> dict:
    """One view of a group of buildings: aimed at their median, from `bearing` (degrees, compass, from the middle)."""
    mid = [pct([p[0] for p in pts], .5), pct([p[1] for p in pts], .5), pct([p[2] for p in pts], .5)]
    r = pct([math.hypot(p[0] - mid[0], p[1] - mid[1]) for p in pts], SPREAD) if pts else 0.0
    slant = max(MIN_SLANT, r * MARGIN / math.tan(math.radians(FOV / 2)))
    back = min(MAX_BACK, slant * math.cos(math.radians(PITCH)))
    roofs = max(p[2] for p in pts) + ROOF
    up = min(back * math.tan(math.radians(PITCH)), roofs + MAX_OVER_ROOFS - mid[2])
    a = math.radians(bearing)
    eye = [mid[0] + back * math.sin(a), mid[1] + back * math.cos(a), mid[2] + up]
    feet = [eye[0], eye[1], eye[2] - EYE]
    pitch, heading = facing(feet, mid)
    return {"feet": [round(v, 1) for v in feet], "mid": [round(v, 1) for v in mid], "radius": round(r),
            "pitch": pitch, "heading": heading, "side": side}


def views(refs: list[dict], arrival: dict | None = None, side: str | None = None) -> list[dict]:
    """The frames of a place: from the side its main way in faces (the arrival's bearing from the buildings' middle)
    unless `side` is named; one frame, or up to MAX_PARTS along its length when the buildings are too wide for one."""
    pts = buildings(refs)
    if not pts:
        return []
    mx, my = pct([p[0] for p in pts], .5), pct([p[1] for p in pts], .5)
    if side:
        bearing = SIDES[side]
    elif arrival:
        bearing = math.degrees(math.atan2(float(arrival["x"]) - mx, float(arrival["y"]) - my)) % 360
    else:
        bearing = SIDES["se"]
    r = pct([math.hypot(p[0] - mx, p[1] - my) for p in pts], SPREAD)
    k = min(MAX_PARTS, max(1, math.ceil(r / fits())))
    return [frame(g, bearing, side or "way-in") for g in (parts(pts, k) if k > 1 else [pts])]


def clear_of_trees(v: dict, refs: list[dict]) -> dict:
    """The view raised (same x and y, re-aimed at the middle) until its line of sight passes TREE_CLEAR over every tree
    of the place near it: a tree's top is its reference's z plus TREE_H times its scale."""
    trees = [([float(c) for c in r["pos"]], float(r.get("scale") or 1)) for r in refs if r.get("kind") == "tree"]
    f, m = list(v["feet"]), v["mid"]
    top = m[2] + ROOF + MAX_OVER_ROOFS + 2000.0     # the guess never climbs past where the buildings stop loading
    for _ in range(40):
        eye = [f[0], f[1], f[2] + EYE]
        L = math.dist(eye[:2], m[:2]) or 1.0
        low = None
        for (x, y, z), sc in trees:
            t = ((x - eye[0]) * (m[0] - eye[0]) + (y - eye[1]) * (m[1] - eye[1])) / (L * L)
            if not 0 < t < NEAR_END or math.hypot(eye[0] + t * (m[0] - eye[0]) - x, eye[1] + t * (m[1] - eye[1]) - y) > TREE_NEAR:
                continue
            short = z + TREE_H * sc + TREE_CLEAR - (eye[2] + t * (m[2] - eye[2]))
            low = max(low or 0.0, short)
        if not low or f[2] + EYE >= top:
            break
        f[2] = min(top - EYE, f[2] + max(200.0, low))
    pitch, heading = facing(f, m)
    return {**v, "feet": [round(c, 1) for c in f], "pitch": pitch, "heading": heading}


def pose_view(pose: str | list) -> dict:
    """A view at an explicit camera pose `x,y,z,yaw,pitch` (the eye; yaw a compass heading, pitch down positive)."""
    x, y, z, yaw, pitch = [float(c) for c in (pose.split(",") if isinstance(pose, str) else pose)]
    return {"feet": [x, y, round(z - EYE, 1)], "mid": None, "pitch": pitch, "heading": yaw, "side": "pose",
            "pose": [x, y, z, yaw, pitch]}


def as_pose(v: dict) -> list[float]:
    return [v["feet"][0], v["feet"][1], round(v["feet"][2] + EYE, 1), v["heading"], v["pitch"]]


def saved_poses(path: Path = POSES) -> dict:
    d = json.loads(path.read_text()) if path.exists() else {}
    return {k: r["pose"] for k, r in d.items() if isinstance(r, dict) and r.get("pose")}


def save_pose(name: str, pose: list[float], path: Path = POSES) -> None:
    d = json.loads(path.read_text()) if path.exists() else {}
    d.setdefault(name, {})["pose"] = pose
    path.write_text(json.dumps(d, indent=1, sort_keys=True, ensure_ascii=False) + "\n")


def move(v: dict) -> str:
    f = v["feet"]
    return f"pos={f[0]:.1f},{f[1]:.1f},{f[2]:.1f}|angle={v['pitch']},{v['heading']}|view=first|hour=12"


def fair(weather: str, table: dict[str, int]) -> str | None:
    """The console form id of the fair weather of the family `weather` (the state's 'EDID 0AXXXXXX') is of; None when
    it is not one of our region weathers or the world file has no fair one for it."""
    m = re.match(r"(ANW_W_[A-Za-z0-9]+?)_(?:Fair|Cloudy|Mist|Rain|Steam|Storm)(?:_[BC])?\s+([0-9A-Fa-f]{8})$", weather or "")
    if not m or f"{m.group(1)}_Fair" not in table:
        return None
    return f"{m.group(2)[:2]}{table[m.group(1) + '_Fair'] & 0xFFFFFF:06X}"


def weathers(world: Path = WORLD) -> dict[str, int]:
    from tools.argonia_world.esm import Plugin
    return {r.edid: r.formid for r in Plugin.read(world, {"WTHR"}).records("WTHR") if r.edid}


def refusal(side: dict, v: dict, want: str | None) -> str | None:
    """Why an aerial still cannot be used, from its state line; None when it can."""
    st = side.get("state") or {}
    if side.get("refused"):
        return side["refused"]
    if not st.get("settled"):
        return "the game did not settle"
    pos = st.get("pos") or [0, 0, 0]
    if math.dist(pos[:2], v["feet"][:2]) > 200 or pos[2] < v["feet"][2] - FALL:
        return f"the player is at {pos}, not held at {v['feet']}: collision was on and it fell (tcl)"
    if want and not (st.get("weather") or "").upper().endswith(want.upper()):
        return f"the weather is {st.get('weather')}, not the fair one {want}"
    if abs((st.get("hour") or 0) - 12) > 1:
        return f"the hour is {st.get('hour')}, not midday"
    return None


def hand(label: str, *args: str, dry: bool = False) -> Path | None:
    cmd = ["bash", str(HAND), label, *args]
    if dry:
        print(" ".join(cmd))
        return None
    r = subprocess.run(cmd, capture_output=True, text=True)
    sys.stderr.write(r.stderr)
    if r.returncode:
        raise SystemExit(r.returncode)
    return Path(r.stdout.strip().splitlines()[-1])


def take(places: list[str], side: str | None = None, dry: bool = False, out: Path = AERIAL_DIR,
         pose: str | None = None, save: bool = False) -> int:
    table = {} if dry else weathers()
    shots, kept = {}, saved_poses()
    for p in places:
        if pose:                       # the agent's own pose for one frame (the place or one of its parts by name)
            shots[p] = (p, pose_view(pose))
            continue
        arr = PLACES / (p if (PLACES / p).is_dir() else p.rsplit("-", 1)[0])
        refs = exterior(arr.name)
        a = arr / "arrival.json"
        vs = views(refs, json.loads(a.read_text()) if a.exists() else None, side)
        for i, v in enumerate(vs):
            name = arr.name if i == 0 else f"{arr.name}-{i + 1}"
            if p != arr.name and name != p:
                continue
            shots[name] = (arr.name, pose_view(kept[name]) if name in kept else clear_of_trees(v, refs))
    bad = 0
    hand("aerial-tcl", "-Console", "tcl", dry=dry)
    try:
        for p, (place, v) in shots.items():
            first = hand(f"aerial-{p}-arrive", "-Cmd", move(v), "-Wait", dry=dry)
            want = None
            if first:
                st = json.loads(first.with_suffix(".json").read_text()).get("state") or {}
                want = fair(st.get("weather", ""), table)
                if not want:
                    print(f"{p}: the weather there is {st.get('weather')!r}, no region family of ours: refused", file=sys.stderr)
                    bad += 1
                    continue
            try:   # the still is the weather call's own, after its settle: a move after it lets the region's weather back
                still = hand(f"aerial-{p}", "-Console", f"fw {want or 'ID'}|sw {want or 'ID'}|tm", "-Wait", "-Width", "1920",
                             dry=dry)
            finally:
                hand(f"aerial-{p}-hud", "-Console", "tm", dry=dry)
            if still:
                why = refusal(json.loads(still.with_suffix(".json").read_text()), v, want)
                if why:
                    print(f"{p}: refused: {why} ({still})", file=sys.stderr)
                    bad += 1
                    continue
                out.mkdir(parents=True, exist_ok=True)
                shutil.copy(still, out / f"{p}.candidate.jpg")
                (out / f"{p}.candidate.json").write_text(json.dumps({"from": side, "still": still.stem, "view": v,
                                                                    "weather": want, "kind": "in game"}))
                print(f"{p}: {out / f'{p}.candidate.jpg'} at pose {','.join(f'{c:g}' for c in as_pose(v))} (look at it; "
                      f"move with --pose x,y,z,yaw,pitch; keep it with --save; then a reader, then stills approve)")
                if save:
                    save_pose(p, as_pose(v))
    finally:
        hand("aerial-tcl-off", "-Console", "tcl", dry=dry)
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="tools/ingame/hand.sh aerial", description=__doc__.split("\n\n")[0])
    ap.add_argument("places", nargs="+")
    ap.add_argument("--from", dest="side", choices=sorted(SIDES), help="the side to look from (default: the main way in)")
    ap.add_argument("--pose", help="x,y,z,yaw,pitch: one frame at this camera pose (one place or part)")
    ap.add_argument("--save", action="store_true", help="keep the frame's pose in newworld/stills/aerials.json")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    if a.pose and len(a.places) != 1:
        ap.error("--pose takes one place (or part, e.g. helstrom-2); write it --pose=x,y,z,yaw,pitch")
    return take(a.places, a.side, a.dry, pose=a.pose, save=a.save)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
