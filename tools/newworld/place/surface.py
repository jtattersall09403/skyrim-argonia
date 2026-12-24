"""Pose a water plant by the water's surface: the edits stage's `water` row over one family (tools/newworld/place/edits.py).
A file of its own, so a change to it leaves the plants' patch, which reads seat.py, as it stands."""
from __future__ import annotations

import hashlib

from tools.newworld.place import audit as A
from tools.newworld.place import place as P
from tools.newworld.place.seat import mesh_points


class Water:
    """pose(o, how) -> (z, scale) of a water plant posed by the water's surface (height 0 over the whole province,
    terrain.py), None when it stands right, or "drop" when it cannot stand there. The placement poses every plant from the
    bed, so a weed taller than its water stood out of it, and a pad hung at its base's middle height over the bed.

    under: the highest point of its mesh, as it is turned, stays below the surface: its scale is brought down until it
           does, as the maker of Depths of Skyrim fits its seaweed to its depth (scales 0.23 to 1.02, nine in ten wholly
           under; ours stood at 0.85 to 1.15 with 2,026 of 4,295 out of the sea, up to 40 m). The tops stop at depths of
           their own, so a bed is no mown lawn.
    on:    its pivot lies on the surface, as every maker's pads do (King of the Murkmire: 0.00 m at the median of each)."""
    UNDER_M = 0.3        # a fitted plant's top at least this far under
    UNDER_SHARE = 0.25   # and at most this share of its depth
    SCALE_MIN = 0.15
    ON_M = 0.15          # a pad this near the surface lies on it

    def __init__(self, resolver=None):
        self.resolver, self._pts = resolver, {}

    def top(self, o: dict, scale: float = 1.0) -> float | None:
        """The height over its pivot of a thing's highest vertex, as it is turned, at `scale` (None: no mesh)."""
        m = o["model"]
        if m not in self._pts:
            self._pts[m] = mesh_points(m, self.resolver)
        V = self._pts[m]
        return None if V is None else float((V @ A.rotation(*o["rot"]).T)[:, 2].max()) * scale

    def pose(self, o: dict, how: str):
        z, sc = float(o["pos"][2]), float(o["scale"])
        if how == "on":
            return None if abs(z) <= self.ON_M * P.UPM else (0.0, sc)
        top = self.top(o)
        if top is None or top <= 0 or z + top * sc <= 0:
            return None
        depth = -z
        u = int(hashlib.sha256(o["id"].encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
        lo = self.UNDER_M * P.UPM
        new = (depth - lo - u * max(self.UNDER_SHARE * depth - lo, 0.0)) / top
        return (z, round(new, 4)) if new >= self.SCALE_MIN else "drop"
