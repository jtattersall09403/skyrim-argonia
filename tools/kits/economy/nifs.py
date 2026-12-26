"""The game models of a kit's street blocks: each block one drawn model without collision, each piece in it its own
collision alone. Written by join.cpp, which reads every file back."""
from __future__ import annotations

import hashlib
import os
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOOLS = Path.home() / ".argonia" / "tools"
UNITS = 70.0


def writer() -> Path:
    """The compiled writer, made once a version of join.cpp. NIFLY gives nifly's folder (built there by its own script)."""
    src = HERE / "join.cpp"
    nifly = Path(os.environ.get("NIFLY", TOOLS / "nifly"))
    out = TOOLS / "kit-economy" / f"join-{hashlib.sha1(src.read_bytes()).hexdigest()[:10]}"
    if not out.exists():
        lib = nifly / "build" / "libnifly.a"
        if not lib.exists():
            raise SystemExit(f"nifly is not built in {nifly}: the kit repository's targets/skyrim-se/compile.sh builds it")
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".tmp")
        subprocess.run(["g++", "-std=c++17", "-O1", f"-I{nifly}/include", f"-I{nifly}/external", str(src), str(lib),
                        "-o", str(tmp)], check=True)
        tmp.rename(out)
    return out


def _text(t) -> bytes:
    b = str(t).encode()
    return struct.pack("<I", len(b)) + b


def split(P, U, N, I, C=None):
    """A shape in pieces the format can hold: at most 65,535 corners and triangles each."""
    a = 0
    while a < len(I):
        b = min(a + 65000, len(I))
        while len(np.unique(I[a:b])) > 65535:
            b = a + (b - a) // 2
        v, t = np.unique(I[a:b], return_inverse=True)
        yield P[v], U[v], N[v], t.reshape(-1, 3), None if C is None else C[v]
        a = b


def _model(q: dict) -> bytes:
    """q: path, name, far, groups [(donor nif, donor shape, P metres, UV, N, I[, the corners' colours])]"""
    parts = []
    for donor, at, *shape in q["groups"]:
        for p, u, n, i, c in split(*shape):
            parts.append(_text(donor) + struct.pack("<IIII", at, len(p), len(i), c is not None) + (p * UNITS).astype("<f4").tobytes()
                         + u.astype("<f4").tobytes() + n.astype("<f4").tobytes() + i.astype("<u2").tobytes()
                         + (b"" if c is None else c.astype("<f4").tobytes()))
    return _text(q["path"]) + _text(q["name"]) + struct.pack("<II", bool(q.get("far")), len(parts)) + b"".join(parts)


def _run(how: str, models: list[bytes], jobs: int) -> None:
    exe = writer()

    def one(part):
        p = subprocess.run([str(exe), how], input=struct.pack("<I", len(part)) + b"".join(part), capture_output=True)
        if p.returncode:
            raise RuntimeError(f"join {how}: {p.stderr.decode().strip()}")
    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(one, [models[i::jobs] for i in range(min(jobs, len(models)))]))


def write_blocks(models: list[dict], jobs: int = 3) -> None:
    for q in models:
        Path(q["path"]).parent.mkdir(parents=True, exist_ok=True)
    _run("join", [_model(q) for q in models], jobs)


def write_solids(pairs: list[tuple[Path, Path]], jobs: int = 3) -> None:
    """(a piece's model, where its collision alone is written)"""
    for _, out in pairs:
        out.parent.mkdir(parents=True, exist_ok=True)
    _run("solid", [_text(a) + _text(b) for a, b in pairs], jobs)


def write_lean(models: list[tuple[Path, dict]], jobs: int = 3) -> None:
    """Fewer faces put into shapes of models that stand (each changed in place, its collision, materials and markers with it):
    (the model, {a shape's number: (P game units in the shape's own frame, UV, N, I, the corners' colours or None)})."""
    out = []
    for path, shapes in models:
        b = [_text(path), struct.pack("<I", len(shapes))]
        for at, (P, U, N, I, C) in shapes.items():
            b.append(struct.pack("<IIII", at, len(P), len(I), C is not None) + b"".join(np.asarray(x).astype(t).tobytes() for x, t in
                     ((P, "<f4"), (U, "<f4"), (N, "<f4"), (I, "<u2"), *([(C, "<f4")] if C is not None else []))))
        out.append(b"".join(b))
    _run("lean", out, jobs)


def write_floors(models: list[tuple[Path, list]], material: int = 3741512247, jobs: int = 3) -> None:
    """Collision put into models that have none: (the model, its hulls), each hull (corners, planes) in metres, planes
    outward as (normal, -distance). Stone is Skyrim's own material number. In a street block's square a piece stands as its
    collision-only copy, so each copy there is of a model is made again with it."""
    k = UNITS / 69.99125        # game units to Havok's metres
    out = []
    for path, hulls in models:
        b = [_text(path), struct.pack("<II", material, len(hulls))]
        for P, N in hulls:
            P, N = np.column_stack([P * k, np.zeros(len(P))]), np.column_stack([N[:, :3], N[:, 3] * k])
            b.append(struct.pack("<II", len(P), len(N)) + P.astype("<f4").tobytes() + N.astype("<f4").tobytes())
        out.append(b"".join(b))
    _run("floor", out, jobs)
    if copies := [(f, o) for f, _ in models if (o := f.parent / "solids" / f.name).is_file()]:
        write_solids(copies, jobs)


def write_glow(models: list[Path], glass: str, jobs: int = 3, window: bool = False) -> None:
    """The glass (a texture's name) of these models made to shine by itself: a lantern's always; a window's by its
    `<glass>_g` picture and by the hour, as strong as the emittance its reference is given."""
    _run("glow", [_text(p) + _text(glass) + struct.pack("<I", window) for p in models], jobs)


def nights(models: list[Path], glass: str) -> list[int]:
    """Of each model: 0 no such glass (by its texture's name, or its shape's), 1 it is dark or glows at every hour, 2 it
    glows by the hour."""
    if not models:
        return []
    b = struct.pack("<I", len(models)) + b"".join(_text(p) + _text(glass) + struct.pack("<I", 1) for p in models)
    r = subprocess.run([str(writer()), "night"], input=b, stdout=subprocess.PIPE, check=True)
    return [int(x) for x in r.stdout.split()]
