"""A city drafted by its kit and not yet taken into our world, read outdoors from its own draft folder: `spaces.json`
in the form docs/design/spaces-for-dressing.md asks for, its placements, models, ground and named spots. It answers
the same questions the kit survey of a taken-in city answers (layout_site.Site, a look Scene), so outdoors.py reads
either and its solver, proof and drawing are one.

Lengths in the city's own metres: (world - project) / 70. A turn in a draft is clockwise from above, in radians.
"""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np

UNITS = 70.0
OPEN = {"street", "gate"}          # where people only pass: a thing stands there as on a pavement, a clear way left past it
SPOT = 0.5                         # half the ground a named spot keeps for who stands there
DOORSTEP = 1.2                     # the ground before a door
KEEPS = re.compile(r"plant|water|fire|hist|tree|worm|mud", re.I)      # a draft's reservations that are not the dressing's to fill
CLOUD = Path.home() / "codex-kit-cloud"


def folder(place: str) -> Path | None:
    """The draft on this machine: the kit's own work folder for the city, else a checkout of the branch it is made on."""
    from tools.places.kit_intake import KIT_REPO
    for root in (KIT_REPO, *sorted(CLOUD.glob("*"))):
        f = root / "work" / place.capitalize() / "ProjectDraft"
        if (f / "spaces.json").exists():
            return f
    return None


@lru_cache(maxsize=None)
def tris_of(path: str) -> np.ndarray | None:
    """A drafted model's triangles in its own frame, by the studio's own reader of models."""
    from tools.places.assets import glb, nifglb
    from tools.places.look.outline import drawn
    f = Path(path)
    return drawn(*glb.read(nifglb.build(nifglb.dump(f.read_bytes()), 0)[0])) if f.exists() else None


class Land:
    """The draft's own ground: heights on the world's samples, straight between them; the sea at its level."""

    def __init__(self, root: Path):
        f = next(p for p in (root / "LAND.npz", root / "land.npz") if p.exists())
        z = np.load(f)
        self.x, self.y, self.z = z["x"].astype(float), z["y"].astype(float), z["z"].astype(float)
        if self.y[0] > self.y[-1]:
            self.y, self.z = self.y[::-1], self.z[::-1]
        meta = root / "integration.json"
        self.sea = float((json.loads(meta.read_text()) if meta.exists() else {}).get("water") or 0.0)

    def height(self, x: float, y: float) -> float | None:
        i, j = np.searchsorted(self.x, x) - 1, np.searchsorted(self.y, y) - 1
        if not (0 <= i < len(self.x) - 1 and 0 <= j < len(self.y) - 1):
            return None
        u, v = (x - self.x[i]) / (self.x[i + 1] - self.x[i]), (y - self.y[j]) / (self.y[j + 1] - self.y[j])
        q = self.z[j:j + 2, i:i + 2]
        return float((q[0, 0] * (1 - u) + q[0, 1] * u) * (1 - v) + (q[1, 0] * (1 - u) + q[1, 1] * u) * v)

    def water(self, _x: float, _y: float) -> float:
        return self.sea


class Draft:
    def __init__(self, root: Path):
        self.root = root
        got = json.loads((root / "spaces.json").read_text())
        self.spaces = {s["id"]: s for s in (got["spaces"] if isinstance(got, dict) else got)}
        reg = next(iter(json.loads((root / "registration.json").read_text()).values())) if (root / "registration.json").exists() else {}
        self.project = np.asarray(reg.get("project") or self._project(), float)
        self.ground = Land(root)

    def _project(self):
        s = json.loads((self.root / "spots.json").read_text())[0]     # a spot is told in both measures
        return (np.asarray(s["at"], float) - np.asarray(s["metres"], float) * UNITS).tolist()

    def _rows(self, *names) -> list:
        f = next((self.root / n for n in names if (self.root / n).exists()), None)
        return [] if f is None else json.loads(f.read_text())

    def m(self, p) -> np.ndarray:
        p = np.asarray(p, float)
        return (p - self.project[:p.shape[-1]]) / UNITS

    def rows(self, ids) -> list:
        lost = [i for i in ids if i not in self.spaces]
        if lost or not ids:
            raise SystemExit(f"outdoors: no space '{', '.join(lost)}' in the draft: {', '.join(self.spaces)}")
        return [self.spaces[i] for i in ids]

    def zone(self, row: dict):
        import shapely as sh
        return sh.Polygon(self.m(row["outline"])).buffer(0)

    def look(self) -> SimpleNamespace:
        """Its pieces as a look scene gives them: id, model, 4 x 4 in world units; each a built piece of the kit's."""
        from tools.places import xform
        rows = [json.loads(x) for f in [*sorted((self.root / "refs").glob("*.jsonl")), self.root / "refs.jsonl"] if f.exists()
                for x in f.read_text().splitlines() if x.strip()]
        files = {f.stem: f for f in self.root.rglob("*.nif") if "LOD" not in f.parts}
        out = []
        for r in rows:
            name = r.get("key") or re.split(r"[\\/]", r["model"])[-1].rsplit(".", 1)[0]
            f = files.get(name)
            if f is None:              # a stand-in (the Hist): what is held stands there when the city is taken in
                continue
            turn = r["rot"] if r.get("rot") else [0.0, 0.0, float(r.get("turn") or 0.0)]
            door = "leaf" in name.lower() or "door" in name.lower()
            out.append(dict(id=r["id"], model=name + ".nif", file=str(f), kit=True, kind="door" if door else "static",
                            m=xform.matrix(r["pos"], turn, float(r.get("scale") or 1.0))))
        return SimpleNamespace(pieces=out, world=[], refs={r["id"]: r for r in rows}, ground=self.ground)

    def site(self, rows: list, mid, z0: float) -> "Site":
        return Site(self, rows, mid, z0)


class Site:
    """What the draft keeps free and the pitches it gives, in the space's own metres (as layout_site.Site answers)."""

    def __init__(self, draft: Draft, rows: list, mid, z0: float):
        import shapely as sh
        shift = np.array([*np.asarray(mid, float)[:2], float(z0)])

        def m(p):
            q = draft.m(p)
            return q - shift[:q.shape[-1]]
        area = sh.union_all([sh.Polygon(m(r["outline"])).buffer(0) for r in rows]).buffer(3.0)
        self.kept, self.pitches, self.marks = [], [], []
        for s in draft.spaces.values():       # a neighbour's way that runs into this space is kept here too
            for n, w in enumerate(s.get("ways") or []):
                line = sh.LineString(m(w["line"])[:, :2])
                if line.intersects(area):
                    kind = "road" if w.get("for") == "carts" else "walk"
                    self.kept.append((f"{kind}/{s['name']} {n + 1}" + (" to a door" if w.get("door") else ""),
                                      line.buffer(float(w["wide"]) / 2, cap_style="flat"), 0.0))
        for r in rows:
            for w in r.get("ways_in") or []:
                p = m(w["at"])
                self.marks.append(p)
                self.kept.append((f"arrival/{r['name']} from {w['from']}", sh.Point(p[:2]), 1.0))
            for n, q in enumerate(r.get("pitches") or []):
                x, y, z = m(q["at"])
                a = -float(q.get("turn") or 0.0)
                built = "built" in q["role"] or bool(q.get("frame"))
                role = "built stall" if built else "pitch"
                self.pitches.append(dict(role=role, built=built, trade=q.get("trade"), size=[float(v) for v in q["size"]],
                                         position=[float(x), float(y), float(z), a], space=r["id"], n=n + 1,
                                         actor=[float(x) - 0.25 * math.sin(a), float(y) + 0.25 * math.cos(a), float(z)]))
        self._points(draft, area, m)

    def _points(self, draft, area, m) -> None:
        import shapely as sh
        for p in draft._rows("points.json", "spots.json"):
            if p.get("kind") == "bed":       # where the bed itself goes, so nothing is kept clear of it
                continue
            q = m(p["at"])
            if area.contains(sh.Point(q[:2])):
                self.kept.append((f"spot/{p['id']}", sh.Point(q[:2]), SPOT))
        for r in draft._rows("reservations.json"):
            if r.get("pos") and KEEPS.search(str(r.get("role"))):
                q = m(r["pos"])
                w, d = (list(r.get("extent") or []) + [1.0, 1.0])[:2]
                a = -float(r.get("yaw") or 0.0)
                ring = np.array([[-w, -d], [w, -d], [w, d], [-w, d]]) / 2 @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + q[:2]
                if area.contains(sh.Point(q[:2])) and abs(q[2]) < 2.0:
                    self.kept.append((f"held/{r['role']}", sh.Polygon(ring), 0.1))
        for d in draft._rows("interactions.json"):
            if d.get("pos") and area.contains(sh.Point(m(d["pos"])[:2])):
                self.kept.append((f"entrance/{d.get('slot') or d['id']}/0", sh.Point(m(d["pos"])[:2]), DOORSTEP))

    def reserves(self) -> list:
        """Each pitch as a reserve (`fills`) and where its keeper stands, numbered where a role comes more than once."""
        seen, out = {}, []
        for p in self.pitches:
            seen[p["role"]] = seen.get(p["role"], 0) + 1
            role = p["role"] if seen[p["role"]] == 1 else f"{p['role']} {seen[p['role']]}"
            out.append((dict(id="kit:" + role, role=role, position=list(p["position"]), extent=[*p["size"], 1.0],
                             kind="object", built=p["built"], trade=p["trade"]), p["actor"]))
        return out


def frame_of(tris: np.ndarray, reserve: dict) -> tuple[np.ndarray, np.ndarray]:
    """A stall the kit built, taken out of the fabric about its pitch: which triangles are its own (each whole
    within the pitch and its roof's reach, over the paving), and those in the stall's own frame, its buyer at -y."""
    x, y, z, a = reserve["position"]
    w, d = reserve["extent"][:2]
    c, s = math.cos(a), math.sin(a)
    q = (np.asarray(tris, float) - [x, y, z]) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    lo, hi = np.array([-w / 2 - 0.5, -d / 2 - 0.9, -0.05]), np.array([w / 2 + 0.5, d / 2 + 0.6, 3.6])
    own = ((q >= lo) & (q <= hi)).all((1, 2)) & (q[:, :, 2].max(1) > 0.04)
    return own, q[own]
