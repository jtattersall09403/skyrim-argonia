"""Our kits' own things that the game draws one by one (what opens, what is sat or lain on, a door's leaf), cut as the streets are.

    python -m tools.kits.economy.alone <kit[,kit]> | --all [--dry]

A thing that only stands is drawn with its square of ground, and cut there (tools/places/joined.py). These cannot be: each stays its own model,
so the model itself is cut, once, to the same figure (`joined.leaner`), its collision, its markers and its materials as they were. A model cut
already is known by its content (`lean.json` in the kit's derived folder). The intakes run it on what they write (`after`)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from tools.places.kit_intake import DERIVED, UNITS, load

ALONE = ("CONT", "FURN", "DOOR")


def models(kit: str, table: dict | None = None, derived: Path = DERIVED) -> list[Path]:
    home = derived / f"argonia-{kit}" / "meshes"
    got = {t["model"].replace("\\", "/").removeprefix("meshes/") for t in (load() if table is None else table).values() if t["namespace"] == kit and t["sig"] in ALONE}
    return [f for m in sorted(got) if (f := home / m).is_file()]


def own_frame(f: Path) -> dict[int, tuple]:
    """A model's leaner shapes in each one's own frame, by the shape's number in the file."""
    from tools.kits.economy import blocks as E
    from tools.places.assets import nifglb
    from tools.places.joined import leaner
    made, shapes, out = E.as_made(f), nifglb.dump(f.read_bytes())["shapes"], {}
    for k, (P, U, N, I, C) in leaner(f, made).items():
        at = int(made[k][1].rpartition("|")[2])
        s = shapes[at]
        if s["block"] != "BSTriShape" or s["skinned"] or s["moves"]:
            continue
        m = np.asarray(s["m"], float).reshape(3, 4)
        back = np.linalg.inv(m[:, :3])
        n = N @ back.T
        out[at] = ((P * UNITS - m[:, 3]) @ back.T, U, n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None], I, C if s["C"] is not None else None)
    return out


def after(kit: str, derived: Path = DERIVED, dry: bool = False, table: dict | None = None) -> tuple[int, int, int]:
    """(models cut, their faces before, after)"""
    from tools.kits.economy import nifs
    from tools.places.assets.resolve import remade, to_write
    kept = derived / f"argonia-{kit}" / "lean.json"
    done = json.loads(kept.read_text()) if kept.is_file() else {}
    sha = lambda f: hashlib.sha1(f.read_bytes()).hexdigest()
    todo, was, now = [], 0, 0
    if not kept.parent.is_dir():
        return 0, 0, 0
    looked = [f for f in models(kit, table, derived) if done.get(f.name) != sha(f)]
    for f in looked:
        if new := own_frame(f):
            from tools.places.assets import nifglb
            tris = {i: s["tris"] for i, s in enumerate(nifglb.dump(f.read_bytes())["shapes"])}
            was += sum(tris.values())
            now += sum(len(new[i][3]) if i in new else n for i, n in tris.items())
            todo.append((f, new))
    if looked and not dry:
        to_write(derived)
        if todo:
            nifs.write_lean(todo)
            remade(derived)
        kept.write_text(json.dumps(done | {f.name: sha(f) for f in looked}, indent=1, sort_keys=True))
    return len(todo), was, now


def main(argv: list[str]) -> int:
    kits = sorted({t["namespace"] for t in load().values()}) if "--all" in argv else argv[0].split(",")
    for kit in kits:
        n, was, now = after(kit, dry="--dry" in argv)
        print(f"{kit}: {n} models that stand alone cut, {was:,} faces to {now:,}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
