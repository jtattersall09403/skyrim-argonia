"""The land of a source worldspace (Skyrim's Tamriel, a source mod's world): the load order's winning LAND heights
and each cell's water, read from the plugins for measuring our ground against (tools/newworld/terrain_quality.py).

    from tools.newworld.source_land import lands, vhgt
    lands(Load(...))[world key][(grid x, grid y)] -> (33x33 heights in units, water height or None)
"""
from __future__ import annotations

import struct
from collections import defaultdict

import numpy as np

from tools.argonia_world.bmv_census import Load, is_interior

NO_WATER = 1e30              # XCLW at FLT_MAX means "the worldspace's default"


def vhgt(d: bytes) -> np.ndarray:
    """A LAND's VHGT as a 33x33 array of heights in game units, row 0 the cell's south edge, column 0 its west."""
    off = struct.unpack_from("<f", d)[0]
    g = np.frombuffer(d, dtype=np.int8, count=33 * 33, offset=4).astype(np.float64).reshape(33, 33)
    g[:, 0] = np.cumsum(g[:, 0])
    return (off + np.cumsum(g, axis=1)) * 8.0


def lands(L: Load) -> dict[str, dict[tuple[int, int], tuple[np.ndarray, float | None]]]:
    """Per worldspace form key: (grid x, grid y) -> (33x33 heights, water height or None when the cell has none), from
    the load order's winning LAND of each exterior cell."""
    default = {}
    for w in L.live("WRLD"):
        dn = w.sub("DNAM")
        default[w.key] = struct.unpack_from("<ff", dn) if dn else (0.0, 0.0)
    cells = {}
    for c in L.live("CELL"):
        if not is_interior(c) and c.sub("XCLC") and not c.flags & 0x400:
            wk = L.world_key(c)
            gx, gy = struct.unpack_from("<ii", c.sub("XCLC"))
            d = c.sub("DATA")
            has = bool(d and d[0] & 2)
            xw = c.sub("XCLW")
            wl = struct.unpack_from("<f", xw)[0] if xw else NO_WATER * 2
            if wl > NO_WATER:
                wl = default.get(wk, (0.0, 0.0))[1]
            cells[c.key] = (wk, gx, gy, wl if has else None)
    out: dict = defaultdict(dict)
    for r in L.live("LAND"):
        ck = L.cell_key(r)
        if ck in cells:
            ws, gx, gy, wl = cells[ck]
            d = r.sub("VHGT")
            h = vhgt(d) if d else np.full((33, 33), default.get(ws, (0.0, 0.0))[0])
            out[ws][(gx, gy)] = (h, wl)
    return out
