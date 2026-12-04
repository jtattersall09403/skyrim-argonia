"""Stand here and look at that: one still of the running game from a chosen spot, facing a chosen thing.

    python3 -m tools.ingame.look <place> <from> <at> [--label L] [--third] [--width 1920] [--dry]

`from` and `at` are each a reference id of the place's files (`jal-veesa.KW6A8AR0...`, the id's tail alone is enough)
or a point `x,y[,z]` in world units. The player is moved to `from` and seated on the first surface under it (a deck or
a floor, else the ground: cast down from 160 units over the point's z; with no z given, over the place's own ground
there, or the water's top where that is higher, so the player is never dropped from the sky into cells not yet loaded),
set to first person (`--third` for third), faced at `at` with the camera's pitch towards it, and the still is taken
only when ArgoniaHandState reports the move applied and the game settled (no loading, every grid cell attached, the
player still for a second), never after a fixed time. The still comes back with its state line (tools/ingame/state.py);
the look is refused, with the reason, when the camera is inside something, pressed against the player's body, or the
game did not settle: exit 4, the still kept for the record. `--dry` prints the hand.sh call without making it.

`from` given as `stand` takes the stand the studio chooses for `at` (`python -m tools.places look <place> stand --for
<at>`): on the place's built walking mesh, else its ground or a deck; at the stand-off that fits the subject in frame;
the candidate whose sight lines to 48 points on the subject's real triangles meet the subject first (a tent wall
between is a blocked line). A look at a thing is taken from there, never from a fixed offset off it: an offset stands
in a channel or behind a wall as often as not. A subject with no such stand is refused (exit 2) with the reason.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PLACES = REPO / "newworld" / "places"
HAND = REPO / "tools" / "ingame" / "hand.sh"
OVER = 160.0        # the seat ray starts this far over a given z (a step over a deck's planks, under a roof)
SKY = 30000.0       # with no z: from high over the world, the topmost surface
EYE = 120.0         # the head over the feet, for the pitch


def refs(place: str, places: Path = PLACES) -> dict[str, list[float]]:
    from tools.places import edits
    P = edits.load_place(places / place)
    out = {}
    for sp in P["spaces"].values():
        for r in sp.get("refs") or []:
            if r.get("pos") and not r.get("removed"):
                out[r["id"]] = [float(v) for v in r["pos"]]
    return out


def where(spec: str, place: str, known: dict | None = None) -> tuple[list[float], bool]:
    """A point (x, y, z) and whether its z was given, from `x,y[,z]` or a reference id (or the id's tail)."""
    parts = spec.split(",")
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        nums = None
    if nums is not None:
        if len(nums) not in (2, 3):
            raise ValueError(f"{spec!r}: a point is x,y or x,y,z")
        return (nums + [0.0])[:3], len(nums) == 3
    known = refs(place) if known is None else known
    hits = [k for k in known if k == spec or k.endswith("." + spec) or k == f"{place}.{spec}"]
    if len(hits) != 1:
        raise ValueError(f"{spec!r}: {'no' if not hits else len(hits)} reference{'s' if len(hits) != 1 else ''} of {place} by that id")
    return known[hits[0]], True


def facing(src: list[float], dst: list[float], eye: float = EYE) -> tuple[float, float]:
    """(pitch, heading) in degrees as the game takes them: heading 0 north (+y), clockwise; pitch positive looks down."""
    dx, dy, dz = dst[0] - src[0], dst[1] - src[1], dst[2] - (src[2] + eye)
    heading = math.degrees(math.atan2(dx, dy)) % 360
    pitch = -math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return round(pitch, 1), round(heading, 1)


def ground_z(place: str, x: float, y: float) -> float | None:
    """The place's ground (its bundle with its land patches) or the water's top over it, whichever is higher; None
    off the place's ground."""
    try:
        from tools.places import seat
        g = seat.ground_for(place)
    except ImportError:   # no numpy in this python: the studio's python reads the ground
        return _ground_z_in_venv(place, x, y)
    except (OSError, ValueError, KeyError):
        return None
    if not g.has(x, y):
        return None
    w = g.water(x, y)
    return g.height(x, y) if w is None else max(g.height(x, y), w)


PY = Path.home() / ".argonia" / "venv" / "bin" / "python"   # the studio's tools need numpy


def _ground_z_in_venv(place: str, x: float, y: float) -> float | None:
    """ground_z read by the studio's python (system python3 has no numpy); None when that python is missing or fails."""
    if not PY.exists() or Path(sys.prefix).resolve() == PY.parent.parent.resolve():   # already the studio's python
        return None
    r = subprocess.run([str(PY), "-c", "import sys; from tools.ingame.look import ground_z; "
                        "z = ground_z(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])); print('' if z is None else z)",
                        place, str(x), str(y)], capture_output=True, text=True, cwd=REPO)
    try:
        return float(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None


def studio_stand(place: str, at: str) -> tuple[list[float], list[float]]:
    """The feet (x, y, z) of the stand the studio chooses for `at`, and the subject's centre, from `look <place> stand
    --for <at>`; ValueError with its reason when there is none."""
    py = str(PY) if PY.exists() else sys.executable
    r = subprocess.run([py, "-m", "tools.places", "look", place, "stand", "--for", at], capture_output=True, text=True, cwd=REPO)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        last = ((r.stderr or r.stdout or "").strip().splitlines() or ["no answer"])[-1]
        raise ValueError(f"stand --for {at}: {last}") from None
    if not d.get("ok", True) or not d.get("stand"):
        raise ValueError(f"stand --for {at}: {d.get('error') or d.get('why') or 'no stand'}")
    eye = [float(v) for v in d["stand"]]
    return [eye[0], eye[1], eye[2] - EYE], [float(v) for v in d["subject"]]   # the studio's eye is EYE over the feet


def command(src: list[float], has_z: bool, dst: list[float], third: bool = False) -> str:
    start = src[2] + OVER if has_z else SKY
    # feet of unknown height are taken at the subject's own level (a level look), never at z 0: from z 0 a look at a
    # fire on ground 217 pitched 23 degrees up and the fire fell out of the frame (Karsh-Naal 868, 903)
    pitch, heading = facing(src if has_z else [src[0], src[1], dst[2] - EYE], dst)
    pitch += 0.0   # never -0.0
    return "|".join([f"pos={src[0]:.1f},{src[1]:.1f},{start:.1f}", "drop=1", f"angle={pitch},{heading}",
                     f"view={'third' if third else 'first'}"])


LAST = ".look-last-refusal"   # kept beside the stills, so a test's own stills folder holds its own


def repeated(reason: str | None, last: Path) -> bool:
    """Whether this look's refusal repeats the last look's (the reason up to its brackets); a settled look clears it."""
    key = (reason or "").split("(")[0].strip()
    prev = last.read_text().strip() if last.exists() else ""
    if key:
        last.parent.mkdir(parents=True, exist_ok=True)
        last.write_text(key)
    else:
        last.unlink(missing_ok=True)
    return bool(key) and key == prev


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.ingame.look", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("frm", metavar="from")
    ap.add_argument("at")
    ap.add_argument("--label")
    ap.add_argument("--third", action="store_true")
    ap.add_argument("--hour", type=float, default=12.0,
                    help="the game hour the still is taken at (default midday, so it is lit); -1 leaves the clock")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.frm == "stand":   # the studio's stand and the subject's real centre
            (src, dst), has_z, dst_z = studio_stand(a.place, a.at), True, True
        else:
            src, has_z = where(a.frm, a.place)
            dst, dst_z = where(a.at, a.place)
        if not has_z and (z := ground_z(a.place, src[0], src[1])) is not None:
            src, has_z = [src[0], src[1], z], True
        if not dst_z and (z := ground_z(a.place, dst[0], dst[1])) is not None:
            dst = [dst[0], dst[1], z + EYE]   # a point given without a height is looked at level, at eye height
    except ValueError as e:
        print(f"look: {e}", file=sys.stderr)
        return 2
    cmd = ["bash", str(HAND), a.label or f"look-{a.place}", "-Cmd", command(src, has_z, dst, a.third) + (f"|hour={a.hour:g}" if a.hour >= 0 else ""),
           "-Wait",
           "-Width", str(a.width)]
    if a.dry:
        print(" ".join(cmd))
        return 0
    r = subprocess.run(cmd, capture_output=True, text=True)
    sys.stderr.write(r.stderr)
    if r.returncode != 0:
        return r.returncode
    still = Path(r.stdout.strip().splitlines()[-1])
    side = json.loads(still.with_suffix(".json").read_text())
    print(still)
    if side.get("refused"):
        if repeated(side["refused"], still.parent / LAST):
            print(f"look STOPPED: refused twice running for the same reason ({side['refused']}): the game is stuck; "
                  f"stop the walk and mend the game (bench relaunch) before another still", file=sys.stderr)
            return 5
        print(f"look refused: {side['refused']}. Choose another spot (a step out from under an eave, off a wall) "
              f"and look again; the still is kept for the record.", file=sys.stderr)
        return 4
    repeated(None, still.parent / LAST)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
