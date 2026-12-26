"""The kit's walking check of a room (review/roomcheck.validate) asked many times in one run, the room itself read once.

The proof is made again for every thing that may be what cuts a way, and between two of them nothing of the room has changed. So the
room's own triangles are laid in Recast's heightfield once, in a process that is copied for each asking and given the things alone
(`Spans`), and are sorted once for the sweep of a body along each line, whose answer stands until a thing comes to that line, leaves
it or moves beside it (`Sweep`). Both say what roomcheck.spans and roomcheck.direct say, and stand in for them only while those are the
functions they were written from."""
from __future__ import annotations

import hashlib
import inspect
import os
import struct
import subprocess
from pathlib import Path

import numpy as np

from . import fast

WROTE = "1b77d85e7208"      # sha1 of the kit's DRIVER, spans and direct these stand for: another version of them is run as it is
REACHED = 0.55              # m: the body is 0.46 m about its line; what lies farther from it in plan it never meets
UNDER, OVER = 0.6, 2.3      # m: what lies lower or higher than this from a walked line neither bears the body nor meets it


def known(nav) -> bool:
    """Whether the kit's check is the one this stands for."""
    if not hasattr(nav, "_placing_known"):
        was = nav.DRIVER + inspect.getsource(nav.spans) + inspect.getsource(nav.direct)
        nav._placing_known = hashlib.sha1(was.encode()).hexdigest()[:12] == WROTE
    return nav._placing_known


def _driver(nav, base: Path) -> Path:
    """The kit's walk driver, with the one change that it lays its first triangles once and is copied for each lot after."""
    a = nav.DRIVER.index(" int n;\n while(fread(&n,4,1,stdin)){")
    b = nav.DRIVER.index(" rcFilterLowHangingWalkableObstacles")
    lay = """ auto lay=[&](std::vector<float>& v){
  int n=v.size()/9;if(!n)return true;
  std::vector<int> ids(n*3);std::iota(ids.begin(),ids.end(),0);
  std::vector<unsigned char> area(n);
  rcMarkWalkableTriangles(&ctx,45.f,v.data(),n*3,ids.data(),n,area.data());
  return rcRasterizeTriangles(&ctx,v.data(),area.data(),n,hf,climb);
 };
 auto take=[&](std::vector<float>& v){
  int n;if(fread(&n,4,1,stdin)!=1)return false;
  v.resize(size_t(n)*9);return fread(v.data(),4,v.size(),stdin)==v.size();
 };
 std::vector<float> v;
 if(!take(v)||!lay(v))return 4;
 while(take(v)){
  pid_t kid=fork();
  if(kid<0)return 5;
  if(kid){int st;waitpid(kid,&st,0);if(st){int bad=-1;fwrite(&bad,4,1,stdout);fflush(stdout);}continue;}
  if(!lay(v))_exit(5);
"""
    tail = nav.DRIVER[b:]
    end = tail.rindex("}")
    tail = tail[:end].replace("if(fwrite(r,4,8,stdout)!=8)return 8;", "rows.insert(rows.end(),r,r+8);")
    text = nav.DRIVER[:a] + lay + "  std::vector<int> rows;\n" + tail + "  int many=rows.size()/8;\n  fwrite(&many,4,1,stdout);fwrite(rows.data(),4,rows.size(),stdout);fflush(stdout);_exit(0);\n }\n}\n"
    text = text.replace("#include <cstdlib>", "#include <cstdlib>\n#include <unistd.h>\n#include <sys/wait.h>")
    exe = base.resolve() / f"walk-kept-{hashlib.sha1(text.encode()).hexdigest()[:12]}"
    if not exe.exists():
        rc = Path(os.getenv("RECAST", nav.ROOT.parent / "scratch/recast")) / "Recast"
        src = [rc / "Source" / ("Recast" + n + ".cpp") for n in ("", "Alloc", "Assert", "Area", "Filter", "Rasterization")]
        cpp, tmp = exe.with_suffix(".cpp"), exe.with_suffix(f".{os.getpid()}.tmp")
        cpp.write_text(text)
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", rc / "Include", cpp, *src, "-o", tmp], check=True)
        os.replace(tmp, exe)
    return exe


class Spans:
    """roomcheck.spans of a room with some things in it, the room laid once."""

    def __init__(self, nav, base: Path, room: np.ndarray, scale: int):
        self.nav, self.exe, self.room, self.scale, self.proc, self.at = nav, _driver(nav, base), room, scale, None, None
        P = room.reshape(-1, 3)
        self.box = P.min(0), P.max(0)

    def _lay(self, tri: np.ndarray):
        for i in range(0, len(tri), 65536):
            part = tri[i:i + 65536, :, [0, 2, 1]]
            part[:, :, 2] *= -1
            self.proc.stdin.write(part.astype("<f4", copy=False).tobytes())
        self.proc.stdin.flush()

    def __call__(self, things: list, boxes: list):
        from scipy.sparse import csr_matrix
        cs = 16 / (70 * self.scale)
        ch = cs / 2
        size = np.array([cs, ch, cs])
        low, high = self.box
        for a, b in boxes:
            low, high = np.minimum(low, a), np.maximum(high, b)
        lo = (np.floor([low[0], low[2], -high[1]] / size) - 4.5) * size
        hi = (np.ceil([high[0], high[2], -low[1]] / size) + 4.5) * size
        if np.prod(((hi - lo) / size)[[0, 2]]) > 5000000 or (hi[1] - lo[1]) / ch >= 8191:
            raise ValueError("Recast bounds exceed supported interior size")
        at = np.asarray([lo, hi], "<f4").tobytes()
        if at != self.at:            # the first asking, or a thing that reaches past the room's own box
            self.close()
            self.proc, self.at = subprocess.Popen([self.exe, str(self.scale)], stdin=subprocess.PIPE, stdout=subprocess.PIPE), at
            self.proc.stdin.write(at + struct.pack("<i", len(self.room)))
            self._lay(self.room)
        self.proc.stdin.write(struct.pack("<i", sum(len(t) for t in things)))
        for t in things:
            self._lay(t)
        self.proc.stdin.flush()
        many = struct.unpack("<i", self.proc.stdout.read(4))[0]
        if many < 0:
            raise ValueError("the walk driver failed")
        rows = np.frombuffer(self.proc.stdout.read(32 * many), "<i4").reshape(-1, 8)
        if not len(rows):
            return np.empty((0, 3)), None
        points = rows[:, 1:4] * [cs, -cs, ch] + [lo[0] + cs / 2, -lo[2] - cs / 2, lo[1]]
        ids = np.full(rows[:, 0].max() + 1, -1, dtype="i")
        ids[rows[:, 0]] = np.arange(len(rows))
        p, q = np.where(rows[:, 4:] >= 0)
        q = ids[rows[p, 4 + q]]
        if np.any(q < 0):
            raise ValueError("invalid Recast neighbour")
        graph = csr_matrix((np.linalg.norm(points[p] - points[q], axis=1), (p, q)), shape=(len(points),) * 2)
        return points, graph

    def close(self):
        if self.proc is not None:
            self.proc.stdin.close()
            self.proc.stdout.close()
            self.proc.wait()
        self.proc = self.at = None

    def __del__(self):
        self.close()


class Lot:
    """Some triangles as the sweep asks of them: a ray down, and which of them lie in a box."""

    def __init__(self, tri: np.ndarray, room: bool = False):
        from .geom import Rays
        self.tri, self.by, self.rays = tri, fast.Near(tri), Rays.of(tri) if room else Rays(tri)
        self.lo, self.hi = self.by.lo.min(0), self.by.hi.max(0)


class Sweep:
    """roomcheck.direct of a room with some things in it."""

    def __init__(self, nav, room: np.ndarray):
        self.nav, self.room, self.lots, self.said, self.hits = nav, Lot(room, True), {}, {}, {}

    def __call__(self, things: list, lines: dict) -> dict:
        """`things`: [(which thing stands how and where, its triangles, its box)]."""
        out = {}
        for name, line in lines.items():
            q = np.asarray(line, float).reshape(-1, 3)
            lo, hi = q.min(0) - [REACHED, REACHED, UNDER], q.max(0) + [REACHED, REACHED, OVER]
            by = [t for t in things if (t[2][0] <= hi).all() and (t[2][1] >= lo).all()]
            key = q.tobytes(), *sorted(t[0] for t in by)
            if key not in self.said:
                for t in by:
                    if t[0] not in self.lots:
                        self.lots[t[0]] = Lot(t[1])
                self.said[key] = self._line([self.room, *(self.lots[t[0]] for t in by)], [None, *(t[0] for t in by)], line)
            out[name] = self.said[key]
        return out

    def _hit(self, lots: list, names: list, p, q):
        """What one step of a line meets, asked once of the same things near it: the ways from a door share their first steps,
        and most stand between one round and the next."""
        nav, at = self.nav, (p.tobytes(), q.tobytes())
        if np.linalg.norm(q[:2] - p[:2]) < 1e-7:
            q = q + [1.e-6, 0, 0]
        low = [*(np.minimum(p[:2], q[:2]) - nav.RADIUS), min(p[2], q[2]) + nav.STEP]
        high = [*(np.maximum(p[:2], q[:2]) + nav.RADIUS), max(p[2], q[2]) + nav.HEIGHT]
        near = [k for k, t in enumerate(lots) if not k or (t.lo <= high).all() and (t.hi >= low).all()]
        key = *at, *(names[k] for k in near[1:])
        if key not in self.hits:
            pool = np.concatenate([lots[k].tri[lots[k].by.ask(low, high, strict=True)] for k in near])
            self.hits[key] = nav.test(pool.astype(float), p, q) if len(pool) else None
        return self.hits[key]

    def _line(self, lots: list, names: list, line) -> dict:
        nav = self.nav
        path = np.asarray(line, float)
        if len(path) == 1:
            path = np.repeat(path, 2, axis=0)
        stations = nav.samples(path)
        o = (stations + [0, 0, nav.STEP]).astype("f")
        d = np.tile([0., 0., -1.], (len(stations), 1)).astype("f")
        delta, missing = np.full(len(o), -np.inf, "f"), np.ones(len(o), bool)
        for t in lots:
            if not len(t.tri):
                continue
            h = t.rays.scene.run(o, d, output=1)
            met = h["geomID"] >= 0
            delta = np.where(met, np.maximum(delta, nav.STEP - h["tfar"]), delta)       # the first face down is the least fall
            missing &= ~met
        delta[missing] = np.inf
        worst = int(abs(delta).argmax())
        contacts, seen = [], {}
        for idx, (p, q) in enumerate(zip(path, path[1:])):
            key = tuple(p), tuple(q)
            if key not in seen:
                seen[key] = self._hit(lots, names, p, q)
            if seen[key]:
                contacts.append(dict(segment=idx, **seen[key]))
        limit = .16 if len(line) == 1 else .24
        return dict(clear=not contacts, supported=bool(np.max(abs(delta)) <= limit), contacts=contacts, stations=len(stations),
                    worst=stations[worst].round(4).tolist(), missing=int(missing.sum()),
                    floorError=None if missing.any() else round(float(delta[worst]), 4))


class Walker:
    """roomcheck.validate of one room, asked with one lot of things after another."""

    def __init__(self, nav, driver, base: Path, room: np.ndarray, scale: int = 4):
        self.nav, self.driver, self.scale, self.room = nav, driver, scale, room
        self.own, self.had = known(nav), {}
        if self.own:
            self.spans, self.sweep = Spans(nav, base, room, scale), Sweep(nav, room)

    def __call__(self, stands: dict, marks: dict, lines: dict, shell: str) -> dict:
        """`stands`: {thing: its body, posed}."""
        nav = self.nav
        if len(self.had) > 2000:
            self.had.clear()
        for p in stands.values():
            if p.key not in self.had:
                t = np.ascontiguousarray(p.tris(), "f")
                self.had[p.key] = p.body.tris, t, (t.min((0, 1)), t.max((0, 1))) if len(t) else None
        got = {i: self.had[p.key] for i, p in stands.items()}
        tris = {i: t for i, (_b, t, _x) in got.items()}
        mesh = np.ascontiguousarray(np.concatenate([self.room, *tris.values()]), "f")
        if not self.own:
            return nav.validate(mesh, self.driver, self.scale, marks, lines, shell)
        things = [((i, p.at.tobytes(), repr(p.turn)), tris[i], got[i][2]) for i, p in stands.items() if len(tris[i])]
        was = nav.spans, nav.direct
        nav.spans = lambda tri, driver, scale: self.spans(list(tris.values()), [x for _b, _t, x in got.values() if x])
        nav.direct = lambda tri, ask: self.sweep(things, ask)
        try:
            return nav.validate(mesh, self.driver, self.scale, marks, lines, shell)
        finally:
            nav.spans, nav.direct = was
