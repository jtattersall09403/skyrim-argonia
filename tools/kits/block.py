"""A built block of one of our places as a person sees it, from one eye, once for each version of its kit's meshes: the
before and after of a change to a kit, at the same spot.

    python -m tools.kits.block <out.jpg> <place,place> --eye X,Y,Z --at X,Y,Z [--lens 28] [--reach 60]
                               --of "Label=<folder of nifs>" [--of ...] [--rows look,wire] [--size 1200]

Eye and target are metres in the kit's own frame (its survey/views.json; `--view <name>` reads one of them), put on our
ground by the kit's anchor. A folder `mid` stands for the kit's far cut, `now` for the models as they stand; a model a
folder lacks is drawn as it stands. Every kit piece within `reach` metres of the eye or the target is drawn, with its
colour and normal textures. Decoded meshes and textures stay in ~/.argonia/cache/kit-block."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tools.kits import budgets as B
from tools.kits.__main__ import blender_line
from tools.places.assets import dds, nifglb
from tools.places.kit_intake import DERIVED, load

CACHE = Path.home() / ".argonia" / "cache" / "kit-block"
SITES = {"gideon": ((-242503.7, -450.6, 0.0), Path.home() / "codex-city-kit-builder" / "work" / "Gideon")}


def decoded(nif: Path) -> tuple[Path, list]:
    st = nif.stat()
    f = CACHE / f"{nif.stem}-{hashlib.sha1(f'{nif}{st.st_mtime_ns}{st.st_size}'.encode()).hexdigest()[:12]}.npz"
    if not f.exists():
        arr, tex = {}, []
        for s in nifglb.dump(nif.read_bytes())["shapes"]:
            if s["hidden"] or not s["tris"]:
                continue
            m, i = np.asarray(s["m"], float).reshape(3, 4), len(tex)
            arr[f"P{i}"], arr[f"I{i}"] = ((s["P"] @ m[:, :3].T + m[:, 3]) / B.UNITS).astype("f4"), np.asarray(s["I"], "i4")
            arr[f"U{i}"], arr[f"N{i}"] = np.asarray(s["UV"], "f4"), np.asarray(s["N"], "f4")
            if s["C"] is not None:
                arr[f"C{i}"] = np.asarray(s["C"], "f4")
            tex.append(nifglb.tex_uri(s["tex"][0]))
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez(f, tex=np.array(tex), **arr)
    return f, [str(x) for x in np.load(f)["tex"]]


def picture(data: Path, uri: str, wide: int) -> str | None:
    """The texture as a png of at most `wide` pixels, made once; None when the kit has no such file."""
    f = data
    for part in uri.split("/"):
        f = next((x for x in f.iterdir() if x.name.lower() == part), f / part) if f.is_dir() else f / part
    if not f.is_file():
        return None
    out = CACHE / "tex" / f"{f.parent.name}-{f.stem}-{wide}-{f.stat().st_mtime_ns}.png"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        im = dds.decode(f.read_bytes())
        im.thumbnail((wide, wide))
        im.save(out)
    return str(out)


def rows_near(places: list[str], points: list, reach: float) -> list[tuple[str, dict]]:
    root, kits, out = Path(__file__).resolve().parents[2] / "newworld" / "places", load(), []
    for p in places:
        for line in (root / p / "spaces" / "exterior" / "refs.jsonl").read_text().splitlines():
            r = json.loads(line)
            if (k := kits.get(r["base"])) and min(np.hypot(*(np.array(r["pos"][:2]) - q[:2])) for q in points) < reach * B.UNITS:
                out.append((k["model"].removeprefix("meshes/"), r, k["namespace"]))
    return out


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("out", type=Path)
    a.add_argument("places")
    a.add_argument("--view")
    a.add_argument("--eye")
    a.add_argument("--at")
    a.add_argument("--lens", type=float, default=28)
    a.add_argument("--reach", type=float, default=60)
    a.add_argument("--of", action="append", required=True)
    a.add_argument("--rows", default="look")
    a.add_argument("--size", type=int, default=1200)
    a.add_argument("--samples", type=int, default=32)
    o = a.parse_args(argv)
    places = o.places.split(",")
    base, work = SITES[places[0]]
    if o.view:
        eye, at, o.lens = json.loads((work / "survey" / "views.json").read_text())[o.view]
    else:
        eye, at = ([float(x) for x in v.split(",")] for v in (o.eye, o.at))
    pts = [np.array(base) + np.array(v) * B.UNITS for v in (eye, at)]
    rows = rows_near(places, pts, o.reach)
    jobs, tex = [], {}
    for spec in o.of:
        label, _, folder = spec.rpartition("=")
        models, tris, draws = {}, 0, 0
        if folder.startswith("blocks:"):   # joined street blocks: <name>.npz and blocks.json, {name: [middle, ...]} in the site's metres
            d, data = Path(folder[7:]).expanduser(), DERIVED / f"argonia-{places[0]}"
            for name, (org, *_) in json.loads((d / "blocks.json").read_text()).items():
                at = np.array(org) * B.UNITS + base
                if min(np.hypot(*(at[:2] - q[:2])) for q in pts) > (o.reach + 14) * B.UNITS:
                    continue
                z = np.load(d / f"{name}.npz")
                for u in (uris := [str(x) for x in z["tex"]]):
                    if u not in tex:
                        tex[u] = {"d": picture(data, u, 1024), "n": picture(data, u.replace(".dds", "_n.dds"), 1024)}
                models[name] = {"npz": str(d / f"{name}.npz"), "tex": uris, "at": [[*((at - pts[0]) / B.UNITS), 0, 0, 0, 1]],
                                "tris": sum(len(z[f"I{i}"]) for i in range(len(uris)))}
        for model, r, ns in rows if not models else []:
            data = DERIVED / f"argonia-{ns}"
            near = data / "meshes" / model
            f = (near.with_name(near.stem + "_lod_0.nif") if folder == "mid" else near if folder == "now"
                 else Path(folder).expanduser() / near.name)
            f = f if f.is_file() else near
            if str(f) not in models:
                npz, uris = decoded(f)
                for u in uris:
                    if u not in tex:
                        tex[u] = {"d": picture(data, u, 1024), "n": picture(data, u.replace(".dds", "_n.dds"), 1024)}
                z = np.load(npz)
                models[str(f)] = {"npz": str(npz), "tex": uris, "at": [], "tris": sum(len(z[f"I{i}"]) for i in range(len(uris)))}
            m = models[str(f)]
            m["at"].append([*((np.array(r["pos"]) - pts[0]) / B.UNITS), *r["rot"], r["scale"]])
            tris, draws = tris + m["tris"], draws + len(m["tex"])
        jobs.append({"label": label or folder, "models": list(models.values()), "tris": tris, "draws": draws})
    with tempfile.TemporaryDirectory(dir=Path.home() / ".argonia" / "scratch") as t:
        land = work / "ProjectDraft" / "LAND.npz"
        cfg = {"jobs": jobs, "tex": tex, "to": ((pts[1] - pts[0]) / B.UNITS).tolist(), "lens": o.lens, "size": o.size, "out": t,
               "rows": o.rows.split(","), "samples": o.samples, "land": str(land) if land.is_file() else None, "eye": pts[0].tolist()}
        (Path(t) / "job.json").write_text(json.dumps(cfg))
        r = subprocess.run(blender_line("block.py", str(Path(t) / "job.json")),
                           capture_output=True, text=True)
        if r.returncode or "Error" in r.stderr:
            raise SystemExit((r.stdout + r.stderr)[-2000:])
        kinds, w, h, top = cfg["rows"], o.size, int(o.size * .62), 58
        im = Image.new("RGB", (w * len(jobs), top + h * len(kinds)), (250, 249, 246))
        d = ImageDraw.Draw(im)
        for n, j in enumerate(jobs):
            d.text((n * w + 12, 6), j["label"], fill=(25, 25, 25), font=ImageFont.load_default(22))
            d.text((n * w + 12, 34), f"in view and near it: {len(rows)} pieces, {j['tris']:,} triangles, {j['draws']:,} draws",
                   fill=(70, 70, 70), font=ImageFont.load_default(16))
            for k, row in enumerate(kinds):
                im.paste(Image.open(Path(t) / f"{n}-{row}.png").convert("RGB"), (n * w, top + k * h))
        im.save(o.out, quality=92)
    print(o.out, " | ".join(f"{j['label']}: {j['tris']:,} triangles, {j['draws']:,} draws" for j in jobs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
