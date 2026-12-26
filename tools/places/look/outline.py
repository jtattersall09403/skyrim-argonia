"""A piece's mesh as a section draws it: its model's own triangles (the studio's converted model, the same one the
page draws), placed by the piece's matrix, kept to the section's slab and projected; their union's outline is the
piece's shape in the cut. A flight's treads seen edge-on render as nothing in an orthographic side view, so the
outline is drawn from the triangles, never from the box. A piece with no readable model keeps its box."""
from __future__ import annotations

import functools
import re

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from tools.places.look import geom

_TRIS: dict[str, np.ndarray | None] = {}


def let_go(most: float = 0.0) -> None:
    """The models read so far let go of where they hold more than `most` bytes: a city's rooms held 1.7 GB of them to
    the end of its draft check, and a model asked for again is read again in milliseconds."""
    if sum(t.nbytes for t in _TRIS.values() if t is not None) > most:
        _TRIS.clear()


def model_tris(model: str | None, wood: bool = False) -> np.ndarray | None:
    """The model's triangles in its own frame (n, 3, 3), read from the studio's converted model; None for a model the
    converter could not read (its stand-in box). A shape that moves on its own (node extras `moves`: a rock's circling
    birds, drawn at their rest pose tens of metres out) is not where the model stands and is left out, unless nothing
    else is drawn. `wood`: the solid part alone, the shapes drawn opaque (a tree's bark, a log, a stump; its leaves,
    branches, ivy and splinters are alpha-tested cards one sees through), None when it has none."""
    if not model:
        return None
    k = str(model).lower() + ("#wood" if wood else "")
    if k not in _TRIS:
        got = None
        try:
            from tools.places import assets
            from tools.places.assets import glb
            info = assets.mesh_info(str(model).lower())
            if info.get("tris") and not info.get("placeholder"):
                got = drawn(*glb.read(open(info["glb"], "rb").read()), wood)
        except Exception:  # noqa: BLE001  an unreadable model draws as its box
            got = None
        _TRIS[k] = got
    return _TRIS[k]


EARTH = re.compile(r"soil|earth|mud|dirt", re.I)


@functools.lru_cache(maxsize=None)
def earth_tris(model: str) -> np.ndarray | None:
    """The triangles of a model its maker drew as bare earth (the shapes of its soil), in its own frame; None where it has none."""
    from tools.places import assets
    from tools.places.assets import glb
    try:
        info = assets.mesh_info(model.lower())
        return None if info.get("placeholder") else drawn(*glb.read(open(info["glb"], "rb").read()), only=EARTH)
    except Exception:  # noqa: BLE001  an unreadable model shows no earth
        return None


LEAF = re.compile(r"moss|leaf|leaves|fern|ivy|creeper|vine|reed", re.I)


@functools.lru_cache(maxsize=None)
def leaf_split(model: str) -> tuple:
    """(the rest of a model, what grows on it): the shapes its maker cut out of a sheet of leaves or moss, apart from the wall or the
    figure they are joined into; (None, None) where it has none."""
    from tools.places import assets
    from tools.places.assets import glb
    try:
        info = assets.mesh_info(model.lower())
        if info.get("placeholder"):
            return None, None
        j, b = glb.read(open(info["glb"], "rb").read())
    except Exception:  # noqa: BLE001  an unreadable model shows no leaves
        return None, None
    mine = {n for n, m in enumerate(j.get("materials") or []) if m.get("alphaMode") == "MASK" and LEAF.search(str(m.get("name")))}
    return (drawn(j, b, but=mine), drawn(j, b, but=set(range(len(j["materials"]))) - mine)) if mine else (None, None)


def drawn(j: dict, b: bytes, wood: bool = False, only: re.Pattern | None = None, but: set = frozenset()) -> np.ndarray | None:
    """A converted model's drawn triangles in its own frame (`wood`: its solid part alone; `only`: the shapes of these materials; `but`: not
    those of these, by number)."""
    from tools.places.assets import glb
    parts = []
    nodes = [n for n in j.get("nodes", []) if "mesh" in n]
    for n in [n for n in nodes if not (n.get("extras") or {}).get("moves")] or nodes:
        m = np.array(n.get("matrix", [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]), float).reshape(4, 4).T
        for p in j["meshes"][n["mesh"]]["primitives"]:
            if wood and j["materials"][p["material"]].get("alphaMode") in ("MASK", "BLEND"):
                continue
            if but and p.get("material") in but:
                continue
            if only and not only.search(str(j["materials"][p["material"]].get("name") if "material" in p else "")):
                continue
            P = glb.accessor(j, b, p["attributes"]["POSITION"]) @ m[:3, :3].T + m[:3, 3]
            parts.append(P[glb.accessor(j, b, p["indices"]).reshape(-1, 3)])
    return np.concatenate(parts).astype(float) if parts else None


def world_tris(p: dict, tris: np.ndarray) -> np.ndarray:
    M = np.asarray(p["m"], float)
    flat = tris.reshape(-1, 3)
    return (flat @ M[:3, :3].T + M[:3, 3]).reshape(-1, 3, 3)


def in_slab(W: np.ndarray, line, slab: float) -> np.ndarray:
    """The triangles with a corner within `slab` of the section's plane (through the line, upright)."""
    a, b = np.asarray(line[0][:2], float), np.asarray(line[1][:2], float)
    t = (b - a) / max(float(np.linalg.norm(b - a)), 1e-9)
    n = np.array([-t[1], t[0]])
    dist = np.abs((W[:, :, :2] - a) @ n)
    return W[(dist <= slab).any(axis=1)]


def mask(cam: dict, W: np.ndarray, size) -> Image.Image | None:
    """The projected triangles filled into a mask the size of the image."""
    if not len(W):
        return None
    pp = geom.project(cam, W.reshape(-1, 3)).reshape(-1, 3, 3)
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    for tri in pp:
        if (tri[:, 2] <= 0).any():
            continue
        d.polygon([(float(x), float(y)) for x, y, _ in tri], fill=255, outline=255)
    return m


def edge(m: Image.Image, width: int = 1) -> Image.Image:
    """The mask's outline: the mask less its own erosion."""
    er = m.filter(ImageFilter.MinFilter(1 + 2 * width))
    return ImageChops.subtract(m, er)


def piece_outline(cam: dict, p: dict, size, slab: float) -> Image.Image | None:
    """A crossed piece's outline in a section, from its mesh; None when its model has no triangles to read."""
    T = model_tris(p.get("model"))
    if T is None:
        return None
    W = in_slab(world_tris(p, T), cam["line"], slab)
    m = mask(cam, W, size)
    return edge(m) if m is not None else None
