"""A still body in a pose of our own: held worn models carried by the held skeleton (nifposed.cpp), on this machine only.

    python -m tools.newart.posed                  every body of bodies.py made again, each a container of ours
    from tools.newart.posed import pose, make

`pose(bones, pelvis, turns, aims)` gives every bone its place: `turns` {bone: (axis, degrees)} turns a bone, and all that
hangs from it, about a world axis; `aims` {(bone, child): direction} points the bone at its child along a direction. Bones
are taken from the root down, so a later joint starts from where the one above it left it."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

TOOL = Path.home() / ".argonia" / "bin" / "nifposed"


def bones(skeleton: Path) -> dict[str, tuple[str, np.ndarray]]:
    """{name: (parent, 3 by 4 transform to the root)}, a parent before its children."""
    out = {}
    for line in subprocess.run([str(TOOL), "--bones", str(skeleton)], capture_output=True, text=True, check=True).stdout.splitlines():
        r = json.loads(line)
        out[r["name"]] = (r["parent"], np.array(r["m"], float).reshape(3, 4))
    done, left = {}, dict(out)
    while left:
        ready = [k for k, (p, _) in left.items() if p not in left or p == k]
        done.update({k: left.pop(k) for k in ready})
    return done


def turn(axis, degrees: float) -> np.ndarray:
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    t = np.radians(degrees)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k


def between(a, b) -> np.ndarray:
    """The least turn that takes direction a to direction b."""
    a, b = np.asarray(a, float) / np.linalg.norm(a), np.asarray(b, float) / np.linalg.norm(b)
    axis = np.cross(a, b)
    if np.linalg.norm(axis) < 1e-8:
        return np.eye(3) if a @ b > 0 else turn(np.cross(a, [1, 0, 0]) if abs(a[0]) < .9 else [0, 1, 0], 180)
    return turn(axis, np.degrees(np.arctan2(np.linalg.norm(axis), a @ b)))


def pose(rest: dict, root: str, at, turns: dict, aims: dict) -> dict[str, np.ndarray]:
    """{bone: 3 by 4} with `root` (the pelvis) moved to `at`."""
    aim = {b: (c, d) for (b, c), d in aims.items()}
    spin, place = {}, {}
    for name, (up, m) in rest.items():
        r = spin.get(up, np.eye(3))
        p = place[up] + r @ (m[:, 3] - rest[up][1][:, 3]) if up in place else m[:, 3].copy()
        if name == root:
            p = np.asarray(at, float)
        if name in turns:
            r = turn(*turns[name]) @ r
        if name in aim:
            child, way = aim[name]
            r = between(r @ (rest[child][1][:, 3] - m[:, 3]), way) @ r
        spin[name], place[name] = r, p
    return {n: np.hstack([spin[n] @ rest[n][1][:, :3], place[n][:, None]]) for n in rest}


def make(at: dict, donor: Path, worn: list[Path], out: Path, skins: dict[str, str] | None = None,
         solid=(0, 0, 0)) -> dict:
    """The posed models written as one still model with the donor's root and collision; `skins` {map: the race's own in its
    place}, as the game dresses a body; `solid` moves
    the donor's collision under it. {shapes, tris}"""
    text = "".join(f"{n}\t{' '.join(f'{v:.6g}' for v in m.reshape(-1))}\n" for n, m in at.items())
    text += "".join(f"texture\t{a}\t{b}\n" for a, b in (skins or {}).items())
    text += "collision\t" + " ".join(str(v) for v in solid) + "\n"
    lines = out.with_suffix(".pose.txt")
    lines.write_text(text)
    r = subprocess.run([str(TOOL), str(lines), str(donor), str(out), *map(str, worn)], capture_output=True, text=True)
    lines.unlink()
    if r.returncode or "left out" in r.stderr or "no bone" in r.stderr:
        raise RuntimeError(r.stderr.strip() or "nifposed failed")
    return json.loads(r.stdout)
