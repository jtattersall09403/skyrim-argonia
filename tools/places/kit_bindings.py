"""Measure selected city-kit choices on the asset machine before layout.

    python -m tools.places.kit_bindings selected.json --out measured.json
    python -m tools.places.kit_bindings measured.json --check

Input is the alias -> selected choice mapping from finish_items.py, never the
whole candidate list. Use measured.json as the bindings file. Keep both local.
Run each command in a new process with a current catalogue and profile. The
resolver, model conversion and markers cache results for the process lifetime.

Pin both the winning NIF (including moving parts) and the triangles layout
actually places. The latter omit moving nodes. Neither checks sweep clearance,
ownership, linked records, or activation in game.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from tools.places import layout, use_space


def _nif(model: str) -> bytes | None:
    from tools.places.assets import resolver
    from tools.places.assets.resolve import norm
    return resolver().read(norm(model, "meshes"))


def _measure(base: str, model: str) -> dict:
    data = _nif(model)
    if not data:
        raise ValueError(f"{base}: no winning NIF for {model}")
    shape = layout.measure(base)
    tris = np.asarray(shape["tris"], dtype="<f8", order="C")
    if (shape["model"] != model or tris.ndim != 3 or tris.shape[1:] != (3, 3)
            or not len(tris) or not np.isfinite(tris).all()):
        raise ValueError(f"{base}: missing, invalid or changed layout geometry")
    lo, hi = shape["lo"], shape["hi"]
    marks = []
    for x, y, z, heading, kind, entry in use_space.markers(model):
        if not np.isfinite([x, y, z, heading]).all():
            raise ValueError(f"{base}: invalid furniture marker")
        marks.append(dict(xyz_m=(np.array([x, y, z]) / layout.UNITS).tolist(),
                          heading=heading, kind=kind, entry=entry))
    return dict(nif_sha256=hashlib.sha256(data).hexdigest(),
                triangles_sha256=hashlib.sha256(tris).hexdigest(), triangles=len(tris),
                lo_m=(lo / layout.UNITS).tolist(), hi_m=(hi / layout.UNITS).tolist(),
                size_m=((hi - lo) / layout.UNITS).tolist(), markers=marks)


def measure(choices: dict, catalogue: dict) -> dict:
    """Keep kit fields unchanged. Sample once per distinct selected model."""
    if not isinstance(choices, dict) or not choices:
        raise ValueError("select at least one binding")
    measured, models = {}, {}
    for alias, choice in choices.items():
        if not isinstance(choice, dict) or not isinstance(choice.get("base"), str):
            raise ValueError(f"{alias}: select one base")
        base = choice["base"]
        row = catalogue.get(base)
        if not row or not row.get("model") or not row.get("has_model", True) or row.get("nordic"):
            raise ValueError(f"{alias}: no eligible winning model for {base}")
        # Same record digest as the kit's finish_items.discover.
        record = hashlib.sha256(json.dumps(row, sort_keys=True, allow_nan=False).encode()).hexdigest()
        model = row["model"]
        if record != choice.get("record") or model != choice.get("model"):
            raise ValueError(f"{alias}: stale {base}, review the catalogue choice again")
        if model not in models:
            models[model] = _measure(base, model)
        measured[alias] = dict(choice, measured=models[model])
    return measured


def verify(choices: dict, catalogue: dict) -> None:
    """Fail before solving if any reviewed measurement is missing or changed."""
    for alias, fresh in measure(choices, catalogue).items():
        old = choices[alias].get("measured")
        if not isinstance(old, dict):
            raise ValueError(f"{alias}: missing measurement, run tools.places.kit_bindings")
        changed = sorted(k for k in old.keys() | fresh["measured"].keys()
                         if k not in old or k not in fresh["measured"] or old[k] != fresh["measured"][k])
        if changed:
            raise ValueError(f"{alias}: changed {', '.join(changed)}, remeasure and review")


def main(argv=None) -> None:
    from tools.places.draft_bundle import catalogue
    from tools.places.heavy_lock import heavy_lock

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bindings", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--out", type=Path)
    action.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        choices = json.loads(args.bindings.read_text())
        with heavy_lock("places layout kit bindings"):
            if args.check:
                verify(choices, catalogue())
                print(f"Verified {len(choices)} measured bindings")
            else:
                result = json.dumps(measure(choices, catalogue()), indent=2, allow_nan=False)
                with args.out.open("x") as out:
                    out.write(result + "\n")
                print(f"Review {len(choices)} measurements in {args.out}")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
