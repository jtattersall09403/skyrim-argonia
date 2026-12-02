"""The third-person camera's near plane lies inside the camera's collision sphere at a 16:9 screen (owner #118 item 6).

SmoothCam (and the engine) keep the camera 15 units off any static collision; the near plane's corners must lie within
that radius or the screen's edges draw the inside of a wall or ceiling. The play machine's Skyrim.ini is written by
infra/gpu-box/stack.ps1; this reads the fNearDistance it lays and measures the corner distance.
"""
import math
import re
from pathlib import Path

STACK = Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "stack.ps1"
HULL = 15.0          # SmoothCam's BaseThird::ComputeRaycast hull size
FOV_43 = 70.0        # Skyrim's default world field of view (horizontal, at 4:3)


def corner_factor(aspect: float = 16 / 9) -> float:
    tv = math.tan(math.radians(FOV_43) / 2) * 0.75          # vertical half-angle tangent at 4:3
    th = tv * aspect
    return math.sqrt(1 + th * th + tv * tv)


def test_near_plane_corners_inside_camera_sphere():
    m = re.search(r"'Display'\s*@\{\s*'fNearDistance'\s*=\s*'([\d.]+)'", STACK.read_text())
    near = float(m.group(1)) if m else 15.0                 # the engine's default when the stack lays none
    assert near * corner_factor() < HULL, f"fNearDistance {near}: corners at {near * corner_factor():.1f} > {HULL}"
