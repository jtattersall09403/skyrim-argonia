"""Pieces the game draws and the studio draws as nothing: a base whose model holds shapes the game shows but which
the studio leaves out (taken for a marker by its name, a model the converter could not read, every shape dropped).
`python -m tools.places look undrawn [<place> ...]` lists them per base over every space of each place; a look whose
subject holds one says so in its answer (`undrawn`), so no still is judged with an invisible thing in it.

The game hides a model's EditorMarker shapes and shapes culled by their flag; whatever else a model holds it draws.
"""
from __future__ import annotations

import functools
import json
import sys

from tools.places.look import capture


def _real(shape: str) -> bool:
    return not str(shape or "").lower().startswith("editormarker")


@functools.lru_cache(maxsize=4096)
def model_facts(model: str) -> dict:
    """{tris: the model's drawn triangles as the studio converts it, real: shapes other than editor markers,
    stand_in: the converter's stand-in, why}."""
    from tools.places import assets
    try:
        m = assets.mesh_info(model)
    except Exception as e:   # noqa: BLE001 - a model that will not convert is the finding
        return {"tris": 0, "real": [], "stand_in": True, "why": f"{type(e).__name__}: {e}"}
    real = [x["shape"] for x in m.get("materials") or [] if _real(x.get("shape"))]
    stand_in = bool(m.get("placeholder") or m.get("retry") or str(m.get("source", "")).startswith("missing"))
    return {"tris": int(m.get("tris") or 0), "real": real, "stand_in": stand_in, "why": m.get("why") or m.get("error") or ""}


def why_undrawn(p: dict) -> str | None:
    """Why the studio draws nothing for a piece the game draws; None when both draw it, or neither (a true marker)."""
    model = str(p.get("model") or "")
    if not model or p.get("kind") in ("light", "marker", "sound") or capture.HELPER_RE.search(model):   # a marker's own model
        return None
    f = model_facts(model)
    if f["stand_in"]:
        return f"its model was not read ({f['why'] or 'a stand-in'})"
    if not f["real"]:
        return None   # nothing but editor markers: the game draws nothing either
    if capture.helper_kind(p):
        return f"taken for a helper ({capture.helper_kind(p)}) though its model holds {', '.join(f['real'][:3])}"
    if f["tris"] == 0:
        return "every shape of its model was left out"
    return None


def drafted() -> list[str]:
    """Every drafted place (one with spaces), its variants (name@variant) left out."""
    from tools.places.look.scene import PLACES
    return sorted(d.parent.name for d in PLACES.glob("*/spaces") if "@" not in d.parent.name)


def run(places: list[str]) -> dict:
    from tools.places.look.scene import Scene
    from tools.places import edits
    from tools.places.look.scene import PLACES
    out: dict[str, dict] = {}
    for place in places:
        spaces = list((edits.load_place(PLACES / place).get("spaces") or {}).keys())
        for sid in spaces:
            for p in Scene(place, [], space=sid).everything():
                why = why_undrawn(p)
                if why:
                    row = out.setdefault(p["base"], {"base": p["base"], "edid": p.get("edid"), "model": p.get("model"),
                                                     "why": why, "tris": model_facts(p["model"])["tris"], "refs": []})
                    row["refs"].append(f"{place}/{sid}/{p['id']}")
    rows = sorted(out.values(), key=lambda r: -len(r["refs"]))
    return {"bases": len(rows), "refs": sum(len(r["refs"]) for r in rows), "rows": rows}


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1:] or drafted()), indent=1))
