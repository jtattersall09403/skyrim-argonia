"""`python -m tools.places look materials [<place> ...]`: every placed piece's shapes resolved to the material the
studio and the look tools draw (a copied room's carried source pieces too: its shell and furniture), and each shape that would draw black or plain listed with its cause. No browser:
the converter's own record of each model (its GLB sidecar: tools/places/assets/nifglb.py, `materials`) and the
textures the profile holds.

Causes (each a fault, the piece drawn wrong):
- `placeholder`: the model could not be read; a magenta stand-in box is drawn.
- `pose_not_shown`: a skinned shape the converter could not carry by its bones, drawn in its bind pose; the game
  rests it otherwise, so its lean or droop in a still is not the game's.
- `missing_texture`: the shape's diffuse (or glow map) is held by no plugin, archive or loose file; drawn in a plain
  colour of the piece's kind.
- `no_texture`: a lit shape with neither a diffuse nor vertex colours; drawn in a plain colour.
- `black`: a lit, opaque shape (no alpha test or blend: a cut-out's empty texels are black) whose diffuse is near black (mean brightness under DARK) with no light of its own:
  a solid black blob where the game draws something else (glass, an effect).
- `swap_missing`: an alternate texture (MODS) names a file not held; the shape keeps the model's own texture.

With no place named, the drafted places (newworld/places/*, not the `@` variants). Exit 1 when any piece faults."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLACES = ROOT / "newworld" / "places"
DARK = 0.03   # mean brightness (0..1) of a diffuse under which an opaque surface with no light or sheen of its own is black


def places() -> list[str]:
    from tools.places import variant
    return variant.game_places(PLACES)


def pieces(place: str, places_dir: Path | None = None, bundles: Path | None = None) -> list[dict]:
    """Everything the place draws: each space's rows, and in a copied room the source cell's refs it carries (the
    shell and furniture keep their source ids, with no row of their own), as the draft bundle composes the room."""
    from tools.places import draft_bundle
    places_dir = places_dir or PLACES
    bundles = bundles or draft_bundle.BUNDLES
    src = None
    out = []
    for f in sorted((places_dir / place / "spaces").glob("*/refs.jsonl")):
        rows = draft_bundle.jsonl(f)
        sp = f.parent / "space.json"
        info = json.loads(sp.read_text()) if sp.exists() else {}
        if f.parent.name != "exterior" and info.get("copy_of"):
            if src is None:
                src = bundles / f"src.{draft_bundle.place_json(place, places_dir)['source_id']}"
            if (draft_bundle.copy_src(info, src) / "spaces" / info["copy_of"].split("/", 1)[1] / "refs.jsonl").exists():
                rows = draft_bundle.copy_space(info, rows, src)
        out += [{"id": r.get("id"), "base": r.get("base"), "space": f.parent.name} for r in rows if not r.get("removed")]
    return out


def brightness(avg: str) -> float:
    h = avg.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def faults_of(meta: dict, held, avg) -> list[dict]:
    """A model's faults from its converter meta. `held(path) -> bool`; `avg(path) -> '#rrggbb' | None`."""
    if meta.get("placeholder"):
        return [{"cause": "placeholder", "why": meta.get("why", "")}]
    out = [{"cause": "pose_not_shown", "why": "a skinned shape drawn in its bind pose: the game hangs it by its bones"}] \
        if meta.get("pose_not_shown") else []
    out += [{"cause": "swap_missing", "shape": m.get("shape"), "texture": m.get("diffuse")} for m in meta.get("swap_missing") or []]
    for m in meta.get("materials") or []:
        for slot in ("diffuse", "glow"):
            if m.get(slot) and not held(m[slot]):
                out.append({"cause": "missing_texture", "shape": m["shape"], "texture": m[slot]})
        if m.get("look") != "lit" or str(m.get("shape", "")).lower().startswith("editormarker"):   # never drawn
            continue
        if not m.get("diffuse") and not m.get("vertex_colors"):
            out.append({"cause": "no_texture", "shape": m["shape"]})
        elif m.get("diffuse") and not m.get("blend") and held(m["diffuse"]) and not m.get("emissive") and not m.get("env"):
            a = avg(m["diffuse"])
            if a and brightness(a) < DARK:
                out.append({"cause": "black", "shape": m["shape"], "texture": m["diffuse"], "avg": a})
    return out


def check(names: list[str]) -> dict:
    from tools.places import assets, draft_bundle
    cat = draft_bundle.catalogue()
    held_c: dict[str, bool] = {}
    avg_c: dict[str, str | None] = {}

    def held(p):
        if p not in held_c:
            held_c[p] = assets.held(p)
        return held_c[p]

    def avg(p):
        if p not in avg_c:
            avg_c[p] = (assets.tex_info(p, 64) or {}).get("avg")
        return avg_c[p]

    models: dict[tuple, list] = {}
    res = {"places": {}, "faults": [], "counts": {}}
    for place in names:
        n = 0
        for pc in pieces(place):
            b = cat.get(pc["base"] or "") or {}
            if not b.get("model"):
                continue
            n += 1
            mk = (b["model"], b["key"] if b.get("alt_tex") else None)
            if mk not in models:
                models[mk] = faults_of(assets.mesh_info(b["model"], 0, b.get("bounds"), mk[1]), held, avg)
            for f in models[mk]:
                res["faults"].append({"place": place, "piece": pc["id"], "base": b["key"], "edid": b.get("edid"),
                                      "model": b["model"]} | f)
        res["places"][place] = n
    for f in res["faults"]:
        res["counts"][f["cause"]] = res["counts"].get(f["cause"], 0) + 1
    res["models"] = len(models)
    res["models_faulted"] = sorted({(f["model"], f["cause"]) for f in res["faults"]})
    res["ok"] = not res["faults"]
    return res


def main(argv: list[str]) -> int:
    r = check(argv or places())
    by: dict[tuple, int] = {}
    for f in r["faults"]:
        k = (f["cause"], f["model"], f.get("shape") or "", f.get("texture") or f.get("why") or "")
        by[k] = by.get(k, 0) + 1
    print(json.dumps({"ok": r["ok"], "places": r["places"], "models": r["models"], "counts": r["counts"],
                      "faults": [{"cause": c, "model": m, "shape": s, "detail": d, "pieces": n}
                                 for (c, m, s, d), n in sorted(by.items())]}, indent=1))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
