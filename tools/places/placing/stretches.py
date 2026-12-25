"""What a street is, stretch by stretch, for whoever writes its rows: whose doors open on it and what they do, the zones it
passes, where it is roofed and how long its walls run.

    python -m tools.places.placing stretches <place> [--of 30]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def cut(name: str, road: dict, long: float = 30.0) -> list:
    """A street in stretches of about `long` metres, each {space, street, between}."""
    from shapely.geometry import LineString
    whole = LineString([p[:2] for p in road["line"]]).length
    n = max(1, round(whole / long))
    return [dict(space=f"{name.lower()} {k + 1}", street=name, between=[round(k * whole / n, 1), round((k + 1) * whole / n, 1)]) for k in range(n)]


def of(place: str, long: float = 30.0) -> list:
    import shapely as sh

    from tools.places import layout

    from . import outdoors
    from .household import facts
    site = layout.kit_site(place)
    zones = outdoors.zones_of(Path(site["dir"]))
    ground = {n: sh.geometry.shape(z["geometry"]) for n, z in zones.items()}
    city = json.loads((Path(site["dir"]) / "atlas" / "city.json").read_text())["layout"]
    out = []
    for name, road in zones.roads.items():
        for row in cut(name, road, long):
            try:
                area = outdoors.outline_of(row, zones)
            except SystemExit:
                continue
            homes = []
            for r, _p in outdoors.homes_in(row, place, site):
                f = facts(place, r, {})
                homes.append(f"{r}: {f.get('trade') or 'home'} (wealth {f.get('wealth')})")
            kinds: dict = {}
            for key, x, y, *_ in city:
                if area.contains(sh.Point(x, y)):
                    w = "".join(c for c in key.split("_")[0] if not c.isdigit())
                    kinds[w] = kinds.get(w, 0) + 1
            out.append(dict(row, area=round(area.area), wide=road["width"], homes=homes, passes=[z for z, g in ground.items() if g.distance(area) < 1.0],
                            built=dict(sorted(kinds.items(), key=lambda q: -q[1])[:16])))
    return out


def main(argv: list) -> int:
    for r in of(argv[0], float(argv[argv.index("--of") + 1]) if "--of" in argv else 30.0):
        print(f"{r['space']} {r['between']} {r['area']} m2, cartway {r['wide']} m; passes {', '.join(r['passes']) or 'no zone'}\n    homes: {'; '.join(r['homes']) or 'none'}\n    built: {r['built']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
