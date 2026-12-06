"""How tall the ground's grass stands: every GRAS a painted material carries, against Skyrim's tallest.

    python3 -m tools.newworld.world.grasscheck [--data <Skyrim Data>]

A GRAS has no scale of its own: its height is its mesh's (the record's OBND top, in game units) and the engine varies
each blade's scale by up to the record's height range (DATA float at 16), so the tallest a grass stands is
top x (1 + range). Skyrim.esm's tallest land grass is TundraGrass01, 69 x 1.30 = 90 units (1.28 m); FieldGrass01
stands 87, every other land grass under 80; its kelp (up to 371) stands under water only. A third-person camera
sits at the head of a 1.0-scale race (about 120 units), so a grass no taller than Skyrim's own never hides the
player's view. A blade also reaches sideways from where it grows: its OBND's widest horizontal half extent x
(1 + range); a road's or a walk's grassless corridor is its half width plus the widest land grass's reach
(roadpatch.GRASS_REACH_M), so no blade grown beside it stands over it. The rows: every grass a land material carries
(texture.py material_rows) stands at most GRASS_MAX and reaches at most GRASS_REACH_M;
underwater grass (the river and sea floor materials) is not held to it. A record whose OBND is unset (Flower Fields'
flowers) is listed under no_bounds, not judged. Each record is read from the plugin that
wins it in the load order (newworld/sources/dressing/grass_census.json), else from the plugin its key names.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

from tools.newworld.world import texture as tx
from tools.newworld.world.roadpaint import M_PER_UNIT
from tools.newworld.world.roadpatch import GRASS_REACH_M

GRASS_MAX = 90  # game units: Skyrim.esm's tallest land grass at full height range (TundraGrass01, 69 x 1.30)
UNDERWATER = {"river_bottom", "river_mud", "ocean_floor"}
DATA = Path.home() / "games/skyrimse/Data"
CENSUS = tx.REPO / "newworld/sources/dressing/grass_census.json"


def heights(keys: set[str], data: Path = DATA) -> dict[str, tuple[int, float, float, float]]:
    """'plugin:edid' -> (OBND top, height range, tallest, sideways reach in units) read from the winning plugin."""
    from tools.argonia_world.esm import Plugin
    win = {}
    if CENSUS.exists():
        for g in json.loads(CENSUS.read_text())["grasses"]:
            win[f"{g['key'].split(':', 1)[1]}:{g['edid']}"] = g.get("winner")
    by_plugin: dict[str, set[str]] = {}
    for k in keys:
        plugin, edid = k.split(":", 1)
        by_plugin.setdefault(win.get(k) or plugin, set()).add(edid)
    out = {}
    for plugin, edids in by_plugin.items():
        p = Plugin.read(data / plugin, {"GRAS"})
        for r in p.records("GRAS"):
            if r.edid not in edids:
                continue
            ob, d = r.sub("OBND"), r.sub("DATA")
            b = struct.unpack("<6h", ob) if ob else (0,) * 6
            top = b[5]
            hr = struct.unpack_from("<f", d, 16)[0] if d and len(d) >= 20 else 0.0
            for k in keys:
                if k.split(":", 1)[1] == r.edid and (win.get(k) or k.split(":", 1)[0]) == plugin:
                    out[k] = (top, round(hr, 3), round(top * (1 + hr), 1),
                              round(max(abs(v) for v in b[0:2] + b[3:5]) * (1 + hr), 1))
    return out


def check(data: Path = DATA) -> dict:
    keys = {g for m in tx.material_rows() if m["id"].partition("~")[0] not in UNDERWATER for g in m["grass"]}
    h = heights(keys, data)
    tall = sorted((v[2], k) for k, v in h.items() if v[2] > GRASS_MAX)
    reach = GRASS_REACH_M / M_PER_UNIT
    wide = sorted((v[3], k) for k, v in h.items() if v[3] > reach)
    missing = sorted(keys - set(h))
    return {"grasses": len(keys), "tallest": max(((v[2], k) for k, v in h.items()), default=(0, None)),
            "no_bounds": sorted(k for k, v in h.items() if v[0] == 0),
            "over": [{"grass": k, "tallest": t} for t, k in tall], "unread": missing, "limit": GRASS_MAX,
            "widest": max(((v[3], k) for k, v in h.items()), default=(0, None)), "reach_limit": round(reach, 1),
            "too_wide": [{"grass": k, "reach": r} for r, k in wide],
            "pass": not tall and not missing and not wide}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=DATA)
    a = ap.parse_args(argv)
    r = check(a.data)
    print(json.dumps(r, indent=1))
    print("grasscheck", "PASS" if r["pass"] else f"FAIL: {len(r['over'])} grasses over {GRASS_MAX} units, "
          f"{len(r['too_wide'])} reaching past the walked corridor's {r['reach_limit']} units, {len(r['unread'])} unread")
    return 0 if r["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
