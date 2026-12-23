"""Meshes side by side in one picture, each with its measured figures: as drawn, its triangles as a wireframe, and its
collision over it. The picture that goes beside a kit piece's numbers (tools/kits/budgets.py measures them).

    python -m tools.kits.picture <out.jpg> <mesh> [<mesh> ...] [--from 35] [--rows look,wire,coll] [--size 620]

A mesh is a nif on disk (a kit's, its textures under the same Data folder) or a data path of Skyrim's own
(`meshes/architecture/whiterun/...nif`); `Label=<mesh>` puts words of yours over it. Drawn by Blender's path tracer
on the processor (KITS_BLENDER, as tools/kits/__main__.py)."""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tools.kits import budgets as B
from tools.kits.__main__ import BLENDER, HERE
from tools.places.assets import dds, nifglb


def source(spec: str):
    """(nif bytes, texture head reader, texture bytes reader)"""
    p = Path(spec).expanduser()
    if p.is_file():
        data = next(q for q in p.parents if q.name.lower() == "meshes").parent

        def raw(t):
            f = data
            for part in nifglb.tex_uri(t).split("/"):
                f = next((x for x in f.iterdir() if x.name.lower() == part), f / part) if f.is_dir() else f / part
            return f.read_bytes() if f.is_file() else B.vanilla().read(nifglb.tex_uri(t))
        return p.read_bytes(), lambda t: B._kit_texture(data, t), raw
    blob = B.vanilla().read(spec)
    if not blob:
        raise SystemExit(f"no such mesh: {spec}")
    return blob, B.vanilla().texture, lambda t: B.vanilla().read(nifglb.tex_uri(t))


def pack(spec: str, folder: Path) -> dict:
    blob, head, raw = source(spec)
    shapes, arrays = [], {}
    for i, s in enumerate(nifglb.dump(blob)["shapes"]):
        if s["hidden"] or not s["tris"] or s.get("shader", {}).get("type") != "BSLightingShaderProperty":
            continue
        m = np.asarray(s["m"], float).reshape(3, 4)
        arrays[f"P{i}"], arrays[f"I{i}"] = (s["P"] @ m[:, :3].T + m[:, 3]) / B.UNITS, s["I"]
        if s["UV"] is not None:
            arrays[f"U{i}"] = np.nan_to_num(np.asarray(s["UV"], float), posinf=0, neginf=0)
        if s["C"] is not None and s["shader"].get("vertex_colors"):
            arrays[f"C{i}"] = s["C"]
        tex = None
        if s.get("tex") and (b := raw(s["tex"][0])):
            tex = folder / (Path(nifglb.tex_uri(s["tex"][0])).stem + ".png")
            if not tex.exists():
                im = dds.decode(b)
                im.thumbnail((1024, 1024))
                im.save(tex)
        shapes.append({"i": i, "tex": str(tex) if tex else None,
                       "cut": s["alpha"]["threshold"] / 255 if s.get("alpha", {}).get("flags", 0) & nifglb.ALPHA_TEST else None})
    arrays["coll"] = np.asarray(B.collision_tris(blob), float).reshape(-1, 3, 3) / B.UNITS
    np.savez(folder / "mesh.npz", **arrays)
    return {"npz": str(folder / "mesh.npz"), "shapes": shapes, "figures": B.piece(blob, head)}


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("out", type=Path)
    a.add_argument("meshes", nargs="+")
    a.add_argument("--from", dest="az", type=float, default=35, help="the camera's bearing in degrees")
    a.add_argument("--rows", default="look,wire")
    a.add_argument("--size", type=int, default=620)
    o = a.parse_args(argv)
    with tempfile.TemporaryDirectory(dir=Path.home() / ".argonia" / "scratch") as t:
        jobs = []
        for n, spec in enumerate(o.meshes):
            label, _, path = spec.rpartition("=")
            d = Path(t) / str(n)
            d.mkdir()
            jobs.append({**pack(path, d), "label": label or Path(path).stem, "out": str(d)})
        (Path(t) / "jobs.json").write_text(json.dumps({"jobs": jobs, "az": o.az, "rows": o.rows.split(","), "size": o.size}))
        r = subprocess.run([BLENDER, "-b", "-P", str(HERE / "blender" / "picture.py"), "--", str(Path(t) / "jobs.json")],
                           capture_output=True, text=True)
        if r.returncode or "Error" in r.stderr:
            raise SystemExit((r.stdout + r.stderr)[-1500:])
        rows, w, h, top = o.rows.split(","), o.size, int(o.size * .8), 74
        im = Image.new("RGB", (w * len(jobs), top + h * len(rows)), (250, 249, 246))
        d = ImageDraw.Draw(im)
        big, small = (ImageFont.load_default(s) for s in (19, 15))
        for n, j in enumerate(jobs):
            f = j["figures"]
            d.text((n * w + 12, 8), j["label"], fill=(25, 25, 25), font=big)
            d.text((n * w + 12, 34), f"{f['tris']:,} triangles, {f['shapes']} shapes, {f['textures']} textures, longest side {f['size_m']} m",
                   fill=(70, 70, 70), font=small)
            d.text((n * w + 12, 52), f"{f['px_m'] or 0:.0f} texture pixels a metre, collision {f['coll'] or 0:,} triangles",
                   fill=(70, 70, 70), font=small)
            for k, row in enumerate(rows):
                im.paste(Image.open(Path(j["out"]) / f"{row}.png").convert("RGB"), (n * w, top + k * h))
        im.save(o.out, quality=90)
    print(o.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
