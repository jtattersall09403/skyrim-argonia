"""What the owner's city kit itself knows of a built place's outdoors, for the kit side of `layout` (run by the kit's
python from the place's kit work folder, beside layout_kit.py; never imported by our own interpreter's tools).

The kit dresses its own streets and courts in kits/core/ground_dress.py: `exclusions` lists what it keeps free (each
road's cartway, each walk, each space's arrival, each door's entrance fan, its wall fonts, seats, throats, drains,
gullies and hatches, each with the clearance it keeps), and `furnish` reserves the empty pitches its station
programme (plans/stations.json) asks for (a stall, a cart, a table and where its attendant stands), written to
survey/ground-dressing.json. Here those are read as they are and handed to the layout in its own metres:

    kept      the kit's `exclusions`, called as it is, with the three kinds `furnish` adds (its ground fittings, its
              cisterns, grilles and urn piers, each arcade bay's throat); a house's own rectangle is left out, since a
              thing of ours is backed to the wall's real triangles (a street's pavement is kept by what a thing
              beds on, in layout_kit: the lane piece is the street's whole built section)
    pitches   the kit's reserved envelopes and the two it authors outside its spaces
    zones     the kit's named open spaces (survey/spaces.json), each with its kind, purpose and arrival

A thing is judged by its real triangles' own outline on the ground, never the box round it.
"""
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from shapely import affinity


def outline(local):
    """A thing's real outline on the ground in its own frame: the union of its triangles seen from above."""
    t = np.asarray(local, float).reshape(-1, 3, 3)[:, :, :2]
    u, v = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    area = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])
    flat = sh.polygons(t[area > 1e-8])
    thin = sh.linestrings(t[area <= 1e-8][:, [0, 1, 2, 0]]) if (area <= 1e-8).any() else []
    return sh.union_all([*flat, *thin], grid_size=0.001)


def standing(plan, position):
    """That outline where the thing stands."""
    x, y, _, a = position
    return affinity.translate(affinity.rotate(plan, a, origin=(0, 0), use_radians=True), x, y)


def envelope(x, y, a, w, d):
    """A kit pitch as the layout holds a reserve: the kit's envelope runs w along its own X and d across, its open
    side (where its attendant stands) at its own -Y, exactly a thing's own frame and front here."""
    return [float(x), float(y)], float(a), [float(w), float(d)]


class Site:
    def __init__(self, spec, lo, hi):
        """spec: {"dir": the place's kit work folder, "shift": layout metres to the kit's metres (kit = layout +
        shift)}. lo, hi: the layout's own box in layout metres; only what reaches it is held."""
        root = Path(spec["dir"])
        self.shift = np.asarray(spec["shift"], float)
        self.lo, self.hi = np.asarray(lo, float)[:2], np.asarray(hi, float)[:2]
        self.box = sh.box(*self.lo, *self.hi)

        def read(key):
            return json.loads((root / "survey" / (key + ".json")).read_text())
        import ground_dress  # the kit's own, from its work folder's src
        from land import width
        site, spaces, walks = read("district"), read("spaces")["zones"], read("walks")
        if (root / "survey" / "arena.json").exists():
            walks.update({"arena/" + k: v for k, v in read("arena")["walks"].items()})
        layout = json.loads((root / "atlas" / "city.json").read_text())["layout"]
        dressing = read("ground-dressing")
        open_spaces = sorted((v for v in spaces if v["kind"] != "arena"), key=lambda v: v["name"])
        rows = [b for b in ground_dress.exclusions(site, open_spaces, layout, walks, width)
                if not b[0].startswith("house/")]
        # the three kinds the kit's `furnish` adds to its exclusions before it reserves a pitch
        rows += [("fitting/" + r["slot"], sh.Point(r["pose"][:2]), r["radius"] + 0.2) for r in dressing["placements"]]
        rows += [(f"{g}/{k}/{i}", sh.Point(x, y), 1.3) for i, (k, x, y, z, a, g, *_) in enumerate(layout)
                 if k.startswith(("Cistern", "Grille", "UrnPier"))]
        rows += [(f"{g}/arch/{i}", ground_dress.rectangle(x, y, a, ground_dress.THROAT[0], -ground_dress.THROAT[1],
                                                          ground_dress.THROAT[1]), 0.05)
                 for i, (k, x, y, z, a, g, *_) in enumerate(layout) if k.startswith("PassageArch")]
        dx, dy = -self.shift[0], -self.shift[1]
        self.kept = []
        for name, shape, margin in rows:
            shape = affinity.translate(shape, dx, dy)
            if shape.distance(self.box) <= margin + 3.0:
                self.kept.append((name, shape, float(margin)))
        self.tree = sh.STRtree([b[1] for b in self.kept]) if self.kept else None
        self.reach = max((b[2] for b in self.kept), default=0.0)
        stations = dressing.get("stations") or {}
        self.pitches = []
        for r in (stations.get("reserved") or []) + (stations.get("outside") or []):
            x, y, z, a = r["pose"]
            at, turn, size = envelope(x + dx, y + dy, a, *r["size"])
            if not self.box.covers(sh.Point(at)):
                continue
            self.pitches.append(dict(role=r["role"], zone=r.get("zone"), position=[*at, float(z - self.shift[2]), turn],
                                     size=size, actor=[r["actor"][0] + dx, r["actor"][1] + dy,
                                                       float(r["actor"][2] - self.shift[2])]))
        self.zones, areas = {}, []
        for v in spaces:
            c = [v["centre"][0] + dx, v["centre"][1] + dy, float(v["centre"][2] - self.shift[2])]
            area = affinity.translate(sh.geometry.shape(v["geometry"]).buffer(0), dx, dy)
            if area.intersects(self.box) and v["kind"] != "arena":
                areas.append(area)
            if self.box.covers(sh.Point(c[:2])):
                self.zones[v["name"]] = dict(at=c, kind=v["kind"], purpose=v.get("purpose"))
        # the open ground of the kit's spaces here with all it keeps clear taken out: where a thing may stand
        self.open = sh.union_all(areas).intersection(self.box).difference(
            sh.union_all([g.buffer(m) for _, g, m in self.kept])) if areas else sh.Polygon()

    def blocked(self, shape):
        """What the kit keeps free that this outline stands in or too near: (its name, how far short), the worst."""
        if self.tree is None:
            return None
        worst = None
        for i in self.tree.query(shape, predicate="dwithin", distance=self.reach):
            name, kept, margin = self.kept[i]
            short = margin - kept.distance(shape)
            if short > 0.005 and (worst is None or short > worst[1]):
                worst = (name, float(short))
        return worst

    def step_clear(self, shape, within):
        """How far [dx, dy] an outline must move to stand clear of what the kit keeps, staying inside `within` (the
        reserve it fills): straight away from the kept ground it reaches into, by exactly how far it reaches. None
        where no such step exists."""
        move = [0.0, 0.0]
        for _ in range(4):
            hit = self.blocked(shape)
            if hit is None:
                return move
            kept = next(g for k, g, _ in self.kept if k == hit[0])
            near = sh.shortest_line(kept, shape.centroid)
            (ax, ay), (bx, by) = near.coords
            n = math.hypot(bx - ax, by - ay)
            if n < 1e-6:
                return None
            ux, uy = (bx - ax) / n * (hit[1] + 0.01), (by - ay) / n * (hit[1] + 0.01)
            shape = affinity.translate(shape, ux, uy)
            move = [move[0] + ux, move[1] + uy]
            if not within.buffer(0.02).covers(shape):
                return None
        return None

    def reserves(self):
        """Each pitch as a reserve of the layout (`fills`, the datum kit:<role>) and its attendant's standing spot."""
        seen, out = {}, []
        for p in self.pitches:
            seen[p["role"]] = seen.get(p["role"], 0) + 1
            role = p["role"] if seen[p["role"]] == 1 else f"{p['role']} {seen[p['role']]}"
            out.append((dict(id="kit:" + role, role=role, position=list(p["position"]), extent=[*p["size"], 1.0],
                             kind="object", advisory=False, sillLift=0, zone=p["zone"]), p["actor"]))
        return out


def plain(name):
    """A kept thing's name as a person reads it."""
    kind, _, rest = name.partition("/")
    words = {"road": "the street {0}", "walk": "the walk {0}", "arrival": "the arrival of {0}",
             "entrance": "the door ground of {0}", "lane": "{0}", "fitting": "a drain or cover ({0})"}
    if kind in words:
        return words[kind].format(rest.rsplit("/", 1)[0] if kind == "entrance" else rest)
    parts = name.split("/")
    return f"{parts[1]} of {parts[0]}" if len(parts) >= 2 else name

