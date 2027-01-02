"""A Skyrim SE animation clip opened as bones in space: where each bone of a creature is at any moment of it.

Read from the hkx packfiles themselves (64 bit, Havok 2010.2): hkaSkeleton for the bones and how they hang, and
hkaSplineCompressedAnimation for the movement. Used to see where a jaw or a claw goes while a blow's shapes are out
(precision_fit.py). Nothing here writes a file of the game's.

    python -m tools.newworld.hkanim <skeleton.hkx> <clip.hkx> [bone ...]     the clip's length, its events and the bones' ways"""
from __future__ import annotations

import struct
import sys
from functools import lru_cache

import numpy as np


class Pack:
    """A packfile's data section: what object stands where, and where each pointer goes."""

    def __init__(self, b: bytes):
        n = struct.unpack_from("<i", b, 0x14)[0]
        o, secs = 64 + max(0, struct.unpack_from("<h", b, 0x3E)[0]), []
        for _ in range(n):
            secs.append(struct.unpack_from("<7I", b, o + 20))
            o += 48
        names, (self.base, local, glob, virt, ex, *_) = secs[0][0], secs[-1]
        self.b, self.kinds, self.at = b, {}, {}
        for p in range(self.base + virt, self.base + ex - 11, 12):
            src, _, off = struct.unpack_from("<iii", b, p)
            if src >= 0:
                self.kinds[src] = b[names + off:names + off + 60].split(b"\0")[0].decode("latin1")
        for p in range(self.base + local, self.base + glob - 7, 8):
            src, dst = struct.unpack_from("<ii", b, p)
            if src >= 0:
                self.at[src] = dst
        for p in range(self.base + glob, self.base + virt - 11, 12):
            src, _, dst = struct.unpack_from("<iii", b, p)
            if src >= 0:
                self.at[src] = dst

    def of(self, kind: str) -> list[int]:
        return [o for o, k in sorted(self.kinds.items()) if k == kind]

    def get(self, fmt: str, o: int):
        return struct.unpack_from("<" + fmt, self.b, self.base + o)

    def array(self, o: int, fmt: str) -> list:
        n = self.get("i", o + 8)[0]
        if not n or o not in self.at:
            return []
        size = struct.calcsize("<" + fmt)
        return [self.get(fmt, self.at[o] + size * i) for i in range(n)]

    def text(self, o: int) -> str:
        if o not in self.at:
            return ""
        p = self.base + self.at[o]
        return self.b[p:self.b.index(b"\0", p)].decode("latin1")


@lru_cache(maxsize=8)
def skeleton(b: bytes) -> dict:
    """{names, parents, rest: [(move, turn as x y z w, scale)]} of the creature's own skeleton (the ragdoll's, which has no more bones, is passed over)."""
    p = Pack(b)
    o = max(p.of("hkaSkeleton"), key=lambda s: p.get("i", s + 48)[0])
    bones = p.at[o + 40]
    return {"names": [p.text(bones + 16 * i) for i in range(p.get("i", o + 48)[0])], "parents": [x[0] for x in p.array(o + 24, "h")],
            "rest": [(np.array(v[:3]), np.array(v[4:8]), np.array(v[8:11])) for v in p.array(o + 56, "12f")]}


def _spline(knots: np.ndarray, degree: int, n: int, t: float) -> tuple[int, np.ndarray]:
    """(the first control point that counts, the weight of each) at a time."""
    k = degree
    while k < n and knots[k + 1] <= t:
        k += 1
    w = np.zeros(degree + 1)
    w[0] = 1.0
    for d in range(1, degree + 1):
        for j in range(d, -1, -1):
            i = k - d + j
            a = 0.0
            if j > 0:
                den = knots[i + d] - knots[i]
                a += w[j - 1] * ((t - knots[i]) / den if den else 0.0)
            if j < d:
                den = knots[i + d + 1] - knots[i + 1]
                a += w[j] * ((knots[i + d + 1] - t) / den if den else 0.0)
            w[j] = a
    return k - degree, w


def _quat(b: bytes, o: int, kind: int) -> tuple[np.ndarray, int]:
    if kind == 1:                                     # 40 bits: three parts of 12, which part is missing, its sign
        v = int.from_bytes(b[o:o + 5], "little")
        parts, skip, neg, end = [((v >> 12 * i & 0xFFF) - 2047) * 0.000345436 for i in range(3)], v >> 36 & 3, v >> 38 & 1, o + 5
    elif kind == 2:                                   # 48 bits: three parts of 15
        x, y, z = struct.unpack_from("<3H", b, o)
        parts, skip, neg, end = [((q & 0x7FFF) - 16383) * 0.000043161 for q in (x, y, z)], y >> 14 & 2 | x >> 15 & 1, z >> 15, o + 6
    elif kind == 5:
        return np.array(struct.unpack_from("<4f", b, o)), o + 16
    else:
        raise ValueError(f"a turn stored in way {kind}, which no clip of ours has needed yet")
    w = max(0.0, 1.0 - sum(p * p for p in parts)) ** 0.5
    parts.insert(skip, -w if neg else w)
    return np.array(parts), end


ALIGN = {1: 1, 2: 2, 5: 4}


class Clip:
    def __init__(self, b: bytes):
        p = Pack(b)
        kind = next((k for k in p.kinds.values() if k.endswith("Animation")), None)
        if kind != "hkaSplineCompressedAnimation":
            raise ValueError(f"a clip of kind {kind}")
        o = p.of(kind)[0]
        self.seconds, self.tracks, floats = p.get("fii", o + 20)
        self.frames, _, self.per, mask = p.get("4i", o + 56)
        self.frame = p.get("f", o + 80)[0]
        self.starts = [x[0] for x in p.array(o + 88, "I")]
        n, at = p.get("i", o + 160)[0], p.base + p.at[o + 152]
        self.data, self.head = b[at:at + n], mask
        bind = p.of("hkaAnimationBinding")
        self.bones = [x[0] for x in p.array(bind[0] + 32, "h")] if bind else []
        self.events: list[tuple[float, str]] = []
        for i in range(p.get("i", o + 48)[0]):
            t = p.at[o + 40] + 24 * i
            for j in range(p.get("i", t + 16)[0]):
                q = p.at[t + 8] + 16 * j
                self.events.append((round(p.get("f", q)[0], 3), p.text(q + 8)))
        self.events.sort()
        self._blocks: dict[int, list] = {}

    def _vector(self, o: int, types: int, wide: int, empty: float):
        d = self.data
        if types & 0x70:
            n, deg = struct.unpack_from("<HB", d, o)
            knots = np.frombuffer(d, np.uint8, n + deg + 2, o + 3).astype(float)
            o = o + 3 + n + deg + 2
            o += -o % 4
            ends, still = {}, np.full(3, empty)
            for a in range(3):
                if types >> 4 + a & 1:
                    ends[a] = struct.unpack_from("<2f", d, o)
                    o += 8
                elif types >> a & 1:
                    still[a] = struct.unpack_from("<f", d, o)[0]
                    o += 4
            pts = np.tile(still, (n + 1, 1))
            full, fmt, size = (65535, "<H", 2) if wide else (255, "<B", 1)
            for i in range(n + 1):
                for a, (lo, hi) in ends.items():
                    pts[i, a] = lo + (hi - lo) * struct.unpack_from(fmt, d, o)[0] / full
                    o += size
            return (knots, deg, n, pts), o + -o % 4
        still = np.full(3, empty)
        for a in range(3):
            if types >> a & 1:
                still[a] = struct.unpack_from("<f", d, o)[0]
                o += 4
        return still, o + -o % 4

    def _turns(self, o: int, types: int, kind: int):
        d = self.data
        if types & 0xF0:
            n, deg = struct.unpack_from("<HB", d, o)
            knots = np.frombuffer(d, np.uint8, n + deg + 2, o + 3).astype(float)
            o = o + 3 + n + deg + 2
            o += -o % ALIGN.get(kind, 4)
            pts = np.zeros((n + 1, 4))
            for i in range(n + 1):
                pts[i], o = _quat(d, o, kind)
            return (knots, deg, n, pts), o + -o % 4
        if types & 0x0F:
            o += -o % ALIGN.get(kind, 4)
            q, o = _quat(d, o, kind)
            return q, o + -o % 4
        return np.array([0, 0, 0, 1.0]), o

    def _block(self, i: int) -> list:
        if i not in self._blocks:
            o, out = self.starts[i], []
            heads = [self.data[o + 4 * t:o + 4 * t + 4] for t in range(self.tracks)]
            o += self.head
            for q, mv, tn, sc in heads:
                m, o = self._vector(o, mv, q & 3, 0.0)
                r, o = self._turns(o, tn, q >> 2 & 15)
                s, o = self._vector(o, sc, q >> 6 & 3, 1.0)
                out.append((m, r, s))
            self._blocks[i] = out
        return self._blocks[i]

    def at(self, t: float) -> list[tuple]:
        """Each track's (move, turn, scale) at a time in seconds."""
        f = min(max(t / self.frame, 0), self.frames - 1)
        i = min(int(f // max(self.per - 1, 1)), len(self.starts) - 1)
        f -= i * (self.per - 1)

        def val(x):
            if not isinstance(x, tuple):
                return x
            knots, deg, n, pts = x
            a, w = _spline(knots, deg, n, f)
            return w @ pts[a:a + deg + 1]
        out = []
        for m, r, s in self._block(i):
            q = val(r)
            out.append((val(m), q / np.linalg.norm(q), val(s)))
        return out


def matrix(q: np.ndarray) -> np.ndarray:
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def pose(sk: dict, clip: Clip | None, t: float = 0.0) -> dict[str, tuple[np.ndarray, np.ndarray, float]]:
    """bone -> (place, turn, scale) in the actor's own space at a moment of a clip, or at rest."""
    own = list(sk["rest"])
    if clip:
        for k, v in enumerate(clip.at(t)):
            b = clip.bones[k] if clip.bones else k
            if 0 <= b < len(own):
                own[b] = v
    out: list[tuple] = []
    for (m, q, s), up in zip(own, sk["parents"]):
        r, sc = matrix(q), float(s[0])
        if up < 0:
            out.append((m, r, sc))
        else:
            M, R, S = out[up]
            out.append((M + R @ (m * S), R @ r, S * sc))
    return dict(zip(sk["names"], out))


def main(argv: list[str]) -> int:
    from tools.places.assets import resolve
    R = resolve.default()
    sk = skeleton(R.read(resolve.norm(argv[0], "meshes")))
    c = Clip(R.read(resolve.norm(argv[1], "meshes")))
    print(f"{c.seconds:.2f} s, {c.frames} frames, {c.tracks} tracks; {c.events}")
    for n in argv[2:]:
        print(n, *(pose(sk, c, c.seconds * i / 8)[n][0].round().tolist() for i in range(9)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
