"""Furniture a city's own session made for its rooms (`kits/core/furnish/made/<city>.json` in the kit), taken in as
things people use: a bed, a seat or a chest whose model came with the rooms' models gets the game's marker written into it
and a row that copies the held record of its kind, as our own ware has. Asked by the furnishing run for the pieces its
rooms use; done once for each model and again only when the model or its row changes.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

CHEST = dict(sig="CONT", copy="Skyrim.esm:09AF19", name="Chest")       # as our own chests (pieces.py)


def of(form: str) -> tuple[str, str] | None:
    """(the city, its model's word) of a made row's form (`made:tsonac:Bed-Pole`, `thorn:FurnitureDresBed`), None for a held piece or ours."""
    q = form.split(":")
    if q[0] == "made" and len(q) == 3:
        return q[1], q[2]
    return (q[0], q[1]) if len(q) == 2 and "." not in q[0] and q[0] != "ware" else None


def _files(derived: Path, city: str) -> Path:
    return derived / f"argonia-{city}" / "meshes" / "Argonia" / city.title()


def model_of(row: dict, folder: Path) -> Path | None:
    """The handed-over model of a made row: the name it gives, else the one that ends in its word."""
    word = row["form"].split(":")[-1]
    names = [row["model"]] if row.get("model") else [word, *(f.stem for f in folder.glob("*.nif") if f.stem.endswith(word.replace("-", "")))]
    return next((folder / f"{n}.nif" for n in names if (folder / f"{n}.nif").exists()), None)


CURE = "kits/core/lite/goods_solids.py"
NIFLY = Path.home() / ".argonia/tools/nifly"


def bear(files: list, kit: Path, run=subprocess.run) -> dict:
    """{model: what still drops its goods}. Each of these models that goods are laid on is solid at its drawn boards, by the kit's own cure (goods_solids):
    a rack solid only as slabs at other heights let its jars fall ten centimetres. A model is read once, and again when its bytes change."""
    lost: dict = {}
    for folder in {f.parent for f in files}:
        kept = folder.parents[2] / "bears.json"
        was = json.loads(kept.read_text()) if kept.exists() else {}
        sha = lambda f: hashlib.sha1(f.read_bytes()).hexdigest()[:16]  # noqa: E731
        todo = [f for f in files if f.parent == folder and was.get(f.stem) != sha(f)]
        if not todo:
            continue
        if not (kit / "work/scratch/nifly").exists() and NIFLY.exists():
            (kit / "work/scratch").mkdir(parents=True, exist_ok=True)
            (kit / "work/scratch/nifly").symlink_to(NIFLY)
        out = folder.parents[2] / f"bears.{os.getpid()}"
        p = run([sys.executable, str(kit / CURE), str(folder), str(out), *(f.stem for f in todo)], capture_output=True, text=True)
        still = {w.split(":")[0]: w.split("STILL: ")[1] for w in p.stdout.splitlines() if "STILL: " in w}
        if p.returncode and not still:
            raise SystemExit(f"{CURE}: {(p.stderr or p.stdout).strip().splitlines()[-1]}")
        for f in todo:
            if (out / f.name).exists():
                (out / f.name).replace(f)
            if f.stem in still:
                lost[f.stem] = still[f.stem]
            else:
                was[f.stem] = sha(f)
        for q in out.glob("*") if out.exists() else ():      # a model whose name begins as one asked for does
            q.unlink()
        if out.exists():
            out.rmdir()
        kept.write_text(json.dumps(was))
    return lost


def take_in(pieces: dict, derived: Path | None = None, statics: Path | None = None, kit: Path | None = None) -> tuple[dict, dict]:
    """({word: the key of its base}, {word: why it cannot stand}) for the made rows among these pieces of the table."""
    from tools.navmesh.nif_bounds import bounds
    from tools.places import draft_bundle, kit_intake, own_bases

    from .build import DERIVED, seated
    from .use import use_of
    derived, statics = derived or DERIVED, statics or kit_intake.KIT_FILE
    want, lost, bases = {}, {}, {}
    for w, row in pieces.items():
        if not (whose := of(row["form"])):
            continue
        f = model_of(row, _files(derived, whose[0]))
        if f is None:
            lost[w] = f"the model of '{w}' did not come with the rooms ({row['form']})"
            continue
        try:
            use = use_of(row) or (CHEST if row["kind"] == "container" else {})
        except ValueError as e:
            lost[w] = str(e)
            continue
        data = f.read_bytes()
        if use.get("markers") and b"BSFurnitureMarkerNode" not in data:
            data = seated(data, use["markers"])
            f.write_bytes(data)
        b = bounds(data)
        want[w] = (whose[0], f.stem)
        bases.setdefault(whose[0], {})[f.stem] = {"sig": "STAT", "model": f"Argonia\\{whose[0].title()}\\{f.name}",
                                                  "obnd": [*map(math.floor, b["lo"]), *map(math.ceil, b["hi"])], **{k: use[k] for k in ("sig", "copy", "name") if k in use}}
    if kit and (kit / CURE).exists():
        carry = [_files(derived, want[w][0]) / f"{want[w][1]}.nif" for w in want if pieces[w].get("tops")]
        for n, why in bear(sorted(set(carry)), kit).items():
            print(f"{n}: goods laid on it would fall: {why}; its maker gives it solids of its own")
    for city, rows in bases.items():
        rows = {k: {**r, **kit_intake.opens({**r, "kit": k})} for k, r in rows.items()}
        have = {v["kit"]: v for v in kit_intake.load(statics).values() if v["namespace"] == city}
        if any(any((have.get(k) or {}).get(q) != r.get(q) for q in ("sig", "copy")) or [*have[k]["bounds"][0], *have[k]["bounds"][1]] != r["obnd"] for k, r in rows.items()):
            tmp = derived / f"argonia-{city}" / "made.json"
            tmp.write_text(json.dumps(rows))
            kit_intake.statics(derived, city, statics, bases_file=tmp)
            tmp.unlink()
            draft_bundle._catalogue.clear()
    now = kit_intake.load(statics)
    own_bases.KIT_STATICS.update(now)
    own_bases.PACK_STATICS.update({k: {**t, "held": t["model"]} for k, t in now.items()})
    key = {(v["namespace"], v["kit"]): k for k, v in now.items()}
    return {w: key[k] for w, k in want.items()}, lost
