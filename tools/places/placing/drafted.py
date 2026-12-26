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
from functools import cached_property, lru_cache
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
def named(place: str) -> tuple[list, str, str]:
    """The spaces a taken-in place's builder names, with the commit and the folder of the kit's repository they are read from, at
    the branch the place was taken from; or the place's own yards.json, where no kit built it."""
    from tools.places.kit_intake import KIT_REPO
    d = Path(__file__).resolve().parents[3] / "newworld/places" / place
    if (d / "yards.json").exists():       # a place no kit built: its open ground as whoever dresses it wrote it, in the same form
        return json.loads((d / "yards.json").read_text())["spaces"], "", ""
    kit = json.loads((d / "place.json").read_text()).get("kit") or {}
    refs = [json.loads(x)["pos"][:2] for x in (d / "spaces/exterior/refs.jsonl").read_text().splitlines() if '"kit"' in x]
    heart = np.median(np.asarray(refs, float), axis=0) if refs else np.zeros(2)
    best, near = ([], "", ""), 1e9
    for at in (f"origin/{kit.get('branch')}", str(kit.get("commit"))):
        for f in _git(KIT_REPO, "ls-tree", "-r", "--name-only", at, "cities").decode().splitlines():
            if not f.endswith("draft/spaces.json"):
                continue
            got = json.loads(_git(KIT_REPO, "show", f"{at}:{f}"))
            got = got["spaces"] if isinstance(got, dict) else got
            pts = [q[:2] for s in got for q in s.get("outline") or []]
            far = float(np.linalg.norm(np.median(np.asarray(pts, float), axis=0) - heart)) if pts else 1e9
            if far < near:
                best, near = (got, at, f.rsplit("/", 1)[0]), far
        if best[0]:
            break
    return best if near < 200 * UNITS else ([], "", "")


def _git(repo, *a) -> bytes:
    import subprocess
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True).stdout


TOLD = ("registration.json", "spots.json", "points.json", "reservations.json", "interactions.json", "integration.json", "plants.json")


def written(place: str, home: Path | None = None) -> Path | None:
    """A folder on this machine with what the builder of a taken-in place says of its spaces, under a name made from what it says; None where
    nobody names any. Its pieces and its ground are read from our world, where the place now stands."""
    import hashlib

    from tools.places.kit_intake import KIT_REPO
    got, at, where = named(place)
    if not got:
        return None
    files = {"spaces.json": json.dumps({"spaces": got}).encode()}
    if at:
        files |= {n: t for n in TOLD if (t := _git(KIT_REPO, "show", f"{at}:{where}/{n}"))}
    if "registration.json" not in files and "spots.json" not in files:
        files["registration.json"] = json.dumps({place: {"project": [0.0, 0.0, 0.0]}}).encode()
    d = (home or Path(__file__).resolve().parents[3] / "out/places/drafts") / f"{place}-{hashlib.sha1(b''.join(files[k] for k in sorted(files))).hexdigest()[:8]}"
    if not (d / "spaces.json").exists():
        d.mkdir(parents=True, exist_ok=True)
        for n, t in sorted(files.items(), key=lambda q: q[0] == "spaces.json"):       # the list last: a folder with it is whole
            (d / n).write_bytes(t)
    return d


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


def walks_of(place: str, area, m, folder: Path | None = None, paint=None) -> list:
    """The place's own trodden ways and the world's road where they cross a space, as kept ground: what its builder says of where
    people walk has neither the road that runs through nor a way laid by hand since. `m`: the world's units to the space's metres;
    `area`: the space's, in metres; `paint`: the road as its ground shows it (tools/places/ways.py, what the lane check judges by)."""
    import shapely as sh
    from tools.places import ways
    at_ = folder or Path(__file__).resolve().parents[3] / "newworld/places" / place

    def read(f, only=""):
        return [json.loads(q) for q in f.read_text().splitlines() if q.strip() and only in q] if f.exists() else []
    doors = {f.parent.name: {"refs": read(f, '"door"')} for f in sorted(at_.glob("spaces/*/refs.jsonl"))}
    out = []
    for p in ways.ways({"paths": read(at_ / "paths.jsonl"), "spaces": doors}):       # the lane check's own list: the paths, and each door's way to them
        line = sh.LineString(np.array([m(q[:2])[:2] for q in p["points"]]))
        if line.intersects(area):
            out.append((f"walk/{p['id']}", line.buffer((p["width"] / 2 + ways.SHOULDER) / UNITS), 0.0))
    paint = paint or ways.road_paint(place)
    step, (x0, y0, x1, y1), (cx, cy) = 0.25, area.bounds, m([0.0, 0.0])[:2]
    X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
    at = np.column_stack((X.ravel(), Y.ravel()))
    on = at[paint.on((at - [cx, cy]) * UNITS)]
    if len(on):
        out.append(("walk/" + ways.ROAD_WAY, sh.union_all(sh.box(*(on - step / 2).T, *(on + step / 2).T)), 0.15))
    return out


class Draft:
    def __init__(self, root: Path):
        self.root = root
        got = json.loads((root / "spaces.json").read_text())
        self.spaces = {s["id"]: s for s in (got["spaces"] if isinstance(got, dict) else got)}
        reg = next(iter(json.loads((root / "registration.json").read_text()).values())) if (root / "registration.json").exists() else {}
        self.project = np.asarray(reg.get("project") or self._project(), float)

    @cached_property
    def ground(self) -> Land:
        return Land(self.root)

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

    def trod(self, rows: list) -> np.ndarray:
        """Where people stand in and about these spaces, at the height of their feet: the ways in, and each door and way's
        end near by. A street up a hill is walked at every height of these, not only near its own middle."""
        import shapely as sh
        near = sh.union_all([self.zone(r) for r in rows]).buffer(2.0)
        at = [w["at"] for r in rows for w in r.get("ways_in") or []]
        at += [p for s in self.spaces.values() for w in s.get("ways") or [] for p in w["line"]]
        at += [d["pos"] for d in self._rows("interactions.json") if d.get("pos")]
        got = np.array([self.m(p) for p in at]).reshape(-1, 3)
        return np.unique(np.round(got[sh.contains_xy(near, got[:, 0], got[:, 1])], 3), axis=0) if len(got) else got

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
                    if w.get("for") != "carts":       # a person's way is a line across the space, not a strip of it: the walk proof keeps it open
                        continue
                    self.kept.append((f"road/{s['name']} {n + 1}" + (" to a door" if w.get("door") else ""),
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
