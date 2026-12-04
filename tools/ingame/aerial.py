"""A drafted place seen whole from the air, in the game: the overview still for the dashboard and the Atlas.

    tools/ingame/hand.sh aerial <place>... [--from se] [--dry]      (python3 -m tools.ingame.aerial)

How: the player is the camera. Collision is turned off (`tcl`), so the player hangs where it is put and never falls,
and is moved by the hand plugin's own move (no seat) to a point up and back from the place's middle, faced at the
middle, in first person (no body in view). The player, not a free camera, because the game loads and attaches the
cells round the player and the plugin's settle wait (every grid cell attached, the scene still) is measured there; a
free camera leaves the player's cells behind and has no settle to wait on.

The view: the middle and size of the place from its exterior pieces (the 5th to 95th percentile of their x and y,
so a lone far piece does not pull it); the camera at an oblique PITCH degrees down, back along the chosen side, at a
distance that fits the footprint in a FOV-degree view with MARGIN to spare. Midday. The weather: the region's own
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
PITCH = 35.0        # degrees down
FOV = 60.0          # the view the footprint is fitted to (Skyrim's horizontal 75 less its 16:9 crop and the sides)
MARGIN = 1.25
MIN_RADIUS = 1500.0  # a small camp is still seen from a height where its ground reads
FALL = 100.0        # the player this far under where it was put has fallen: collision was on
SIDES = {"n": 0, "ne": 45, "e": 90, "se": 135, "s": 180, "sw": 225, "w": 270, "nw": 315}


def exterior(place: str, places: Path = PLACES) -> list[list[float]]:
    from tools.places import edits
    sp = edits.load_place(places / place)["spaces"].get("exterior") or {}
    return [[float(v) for v in r["pos"]] for r in sp.get("refs") or [] if r.get("pos") and not r.get("removed")]


def pct(v: list[float], q: float) -> float:
    s = sorted(v)
    k = (len(s) - 1) * q
    i = int(k)
    return s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (k - i)


def view(pts: list[list[float]], side: str = "se") -> dict:
    """The camera's feet, the middle it looks at, and (pitch, heading), from the place's exterior pieces."""
    xs, ys, zs = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
    x0, x1, y0, y1 = pct(xs, .05), pct(xs, .95), pct(ys, .05), pct(ys, .95)
    mid = [(x0 + x1) / 2, (y0 + y1) / 2, pct(zs, .5)]
    r = max(MIN_RADIUS, math.hypot(x1 - x0, y1 - y0) / 2)
    slant = r * MARGIN / math.tan(math.radians(FOV / 2))
    back, up = slant * math.cos(math.radians(PITCH)), slant * math.sin(math.radians(PITCH))
    a = math.radians(SIDES[side])          # the side the camera stands on, a compass bearing from the middle
    eye = [mid[0] + back * math.sin(a), mid[1] + back * math.cos(a), mid[2] + up]
    feet = [eye[0], eye[1], eye[2] - EYE]
    pitch, heading = facing(feet, mid)
    return {"feet": [round(v, 1) for v in feet], "mid": [round(v, 1) for v in mid], "radius": round(r),
            "pitch": pitch, "heading": heading, "side": side}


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


def take(places: list[str], side: str = "se", dry: bool = False, out: Path = AERIAL_DIR) -> int:
    table = {} if dry else weathers()
    views = {p: view(exterior(p), side) for p in places}
    bad = 0
    hand("aerial-tcl", "-Console", "tcl", dry=dry)
    try:
        for p, v in views.items():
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
                print(f"{p}: {out / f'{p}.candidate.jpg'} (read it cold, then: python3 -m tools.newworld.stills approve {p} --note ...)")
    finally:
        hand("aerial-tcl-off", "-Console", "tcl", dry=dry)
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="tools/ingame/hand.sh aerial", description=__doc__.split("\n\n")[0])
    ap.add_argument("places", nargs="+")
    ap.add_argument("--from", dest="side", default="se", choices=sorted(SIDES))
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    return take(a.places, a.side, a.dry)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
