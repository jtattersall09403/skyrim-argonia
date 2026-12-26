"""The kit's furnishing code (kits/core/furnish/put.py) with the few lines nearly all its time goes in done quicker, to the same bits.

A room asks where a wall is some thousands of times, and each time put.py asks every box of the room of every point and turns every
outline of what stands there again. `quicken` gives the module it is handed the same answers by a loop in C, by keeping an outline
as long as the thing stands as it does, and by reading each wall of the shell once. Every city's own copy of put.py is read this way, so each is quick with no copy of it changed;
a function that is no longer the one written here for is left as the kit has it."""
from __future__ import annotations

import functools
import hashlib
import inspect
import re

import numpy as np

from . import fast

FROM = {"Boxes.inside": "5f500f33", "Thing.world": "a119cf72", "Thing.layers": "498e9070", "Thing.half": "673489bf", "Thing.middle": "d51d3220",
        "Drawn.__init__": "c50b8f28", "Drawn.cast": "a42f63df", "Floors.maps": "a83b9d29", "Floors.at": "20d6f574"}      # sha1 of each as the kit has it


def same(cls, name: str) -> bool:
    """Whether the kit's own function is the one written here for."""
    f = vars(cls).get(name)
    try:
        return hashlib.sha1(inspect.getsource(f).strip().encode()).hexdigest()[:8] == FROM[f"{cls.__name__}.{name}"]
    except (OSError, TypeError):
        return False


def _inside(self, p, skin=0.):
    if len(self.c) and getattr(self, "_reach", None) is None:
        self._reach = np.array([np.abs(R) @ h + 1e-6 for h, R in zip(self.h, self.R)])
    return fast.inside(np.asarray(p, float), self.c, self.h, self.R, self._reach if len(self.c) else self.c, skin)


WALLS = ("stands", "true", "run", "leans")        # Room's readings of a wall: of the room's shell alone, whatever stands in it


def reads_the_shell_alone(cls, name: str) -> bool:
    """Whether what a reading gives follows from its own words and the shell: it asks nothing else of the room and changes nothing of it."""
    try:
        said = inspect.getsource(vars(cls)[name])
    except (KeyError, OSError, TypeError):
        return False
    return set(re.findall(r"self\.(\w+)", said)) <= {"world", *WALLS} and not re.search(r"global |setattr", said)


def _once(f, name: str):
    """A reading of a wall, made once for as long as the room's shell is held: every piece tried on a wall asks it again."""
    def said(v):
        return (type(v).__name__, v.dtype.str, v.shape, v.tobytes()) if isinstance(v, np.ndarray) else (type(v).__name__, repr(v))

    def own(v):
        return v.copy() if isinstance(v, np.ndarray) else list(v) if isinstance(v, list) else v

    @functools.wraps(f)
    def asked(self, *a, **k):
        if k:
            return f(self, *a, **k)
        known = self.world.__dict__.setdefault("_walls", {})
        key = (name, *map(said, a))
        if key not in known:
            known[key] = own(f(self, *a))
        return own(known[key])
    return asked


def quicken(m):
    """The kit's put.py module, quicker. Said back."""
    if getattr(m, "_quick", False):
        return m
    m._quick = True
    if same(m.Boxes, "inside"):
        m.Boxes.inside = _inside
    for n in WALLS:
        if reads_the_shell_alone(m.Room, n):
            setattr(m.Room, n, _once(vars(m.Room)[n], n))
    if hasattr(m, "Drawn") and all(same(m.Drawn, n) for n in ("__init__", "cast")):
        def drawn(self, tris, rows):
            from .geom import Rays
            m.Boxes.__init__(self, rows)
            self.drawn = Rays.of(tris)

        def cast(self, o, d, most=30.):
            return self.drawn.far(np.asarray(o, float), np.asarray(d, "f"), most).astype(float)
        m.Drawn.__init__, m.Drawn.cast = drawn, cast
    T = m.Thing
    if all(same(T, n) for n in ("world", "layers", "half", "middle")):
        def stood(self):
            """Its layers where it stands and all their points in one, kept while it stands so."""
            got = self.__dict__.get("_stood")
            if got is None or got[0] != self.pose or got[1] is not self.piece:
                layers = [(l["z"][0] + self.pose[2], l["z"][1] + self.pose[2], [self.world(o) for o in l["outlines"]]) for l in self.piece["layers"]]
                got = self._stood = (list(self.pose), self.piece, layers, np.concatenate([o for _a, _b, outs in layers for o in outs]) if layers else None, self.world(self.piece["middle"]))
            return got

        def layers(self):
            return [(a, b, list(outs)) for a, b, outs in stood(self)[2]]

        def middle(self):
            return stood(self)[4].copy()

        def half(self, d):
            got = stood(self)
            return float(((got[3] - got[4]) @ np.asarray(d, float)).max())
        T.layers, T.middle, T.half = layers, middle, half
    return m


def quicken_check(m):
    """The kit's check.py module, quicker: which parts of a storey hang together, read once for each state of its floor. Where a way is
    shut, the check asks it again with each thing of the room taken away in turn, and each time all storeys but one are as they were."""
    F = getattr(m, "Floors", None)
    if F is None or not all(same(F, n) for n in ("maps", "at")):
        return m
    from scipy import ndimage as ndi
    find = F.at

    def parts(free):
        out = [np.zeros(free.shape, np.int32) for _ in range(3)]
        x, y = np.flatnonzero(free.any(1)), np.flatnonzero(free.any(0))
        if len(x):
            on = np.s_[x[0]:x[-1] + 1, y[0]:y[-1] + 1]         # past the open floor all is shut, and the nearest of it is hard by
            far = ndi.distance_transform_edt(np.pad(free[on], 1))[1:-1, 1:-1] * m.CELL
            for lab, w in zip(out, (m.WIDE, m.WALK, m.SLIM)):
                lab[on] = ndi.label(far >= w)[0]
        return out

    def maps(self, things):
        known, out = self.__dict__.setdefault("_parts", {}), []
        for q, bare in zip(self.z, self.bare):
            free = bare.copy()
            for t in things:
                i = self.under(t, q, free.shape)
                free[i[:, 0], i[:, 1]] = False
            key = free.shape, np.packbits(free).tobytes()
            if key not in known:
                known[key] = parts(free)
            out.append(list(known[key]))
        return out

    def at(self, lab, p, r=.45):
        known = self.__dict__.setdefault("_at", {})
        key = id(lab), float(p[0]), float(p[1]), float(r)
        if key not in known:
            known[key] = lab, find(self, lab, p, r)            # the map is held, so no other is ever at its address
        return known[key][1]
    F.maps, F.at = maps, at
    return m


def look_kept() -> None:
    """The look's own readings asked thousands of times a room, answered from what was read, in this process alone: the look's
    files are read whole by every place's draft check, so they stay as they are."""
    from functools import lru_cache

    from tools.places import interiors, shape, use_space
    from tools.places.look import geom
    if hasattr(shape.posed, "just"):
        return

    @lru_cache(maxsize=24)                      # a room has more than its six great pieces
    def in_world(model: str, m: bytes):         # and its shell is put in the world once for the look and for the room's judge
        t = interiors._solid_tris({"model": model, "m": np.frombuffer(m).reshape(4, 4)})
        return None if t is None else (t, t.min(1).T.copy(), t.max(1).T.copy())
    geom._in_world = in_world
    whole, just = shape.posed, {}

    def posed(p):
        """shape.posed, found by the very pose first and by its rounded one where that is new."""
        k = p.get("model"), np.asarray(p["m"], float).tobytes(), tuple(p.get("lo") or ()), tuple(p.get("hi") or ())
        got = just.get(k)
        if got is None:
            got = just[k] = whole(p)
        return got
    posed.just = just
    shape.posed = posed
    beside, last = use_space._others, [None, None, 0, []]

    def others(p, pieces):
        """What stands about a piece, found once for the three things asked of it: its use, its ways in, the floor under it."""
        if last[0] is not p or last[1] is not pieces or last[2] != len(pieces):
            last[:] = p, pieces, len(pieces), list(beside(p, pieces))
        return iter(last[3])
    others.last = last
    use_space._others = others
