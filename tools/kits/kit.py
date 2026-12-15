"""A culture kit's folder and what is owed in it.

A kit folder (~/.argonia/state/kits/<kit>/) holds everything for one culture's made kit; nothing culture-specific lives
in code. brief.json says what differs per culture (culture, places, lore, style words, palette, grid, doors, the owned
pieces it mixes with, dressing); kit.json says the pieces (grid box or height, which face is the front), the planned
pieces, the reach matrix and the trial layout. Each piece keeps its own folder pieces/<piece>/ with concept.png,
raw.glb (the generator's mesh), piece.glb (cleaned and cut) and piece.json (request ids, costs, clean-up measures).
Steps are keyed by what they read, so a rerun does only what changed (decision 0037)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

BRIEF_KEYS = ("kit", "culture_id", "culture", "regions", "lore", "style", "grade_target_rgb", "grid", "doors", "models")
STYLE_KEYS = ("stone", "motifs", "never", "concept_framing")


class KitError(ValueError):
    pass


def load(folder: str | Path) -> tuple[Path, dict, dict]:
    k = Path(folder).expanduser()
    brief, kit = json.loads((k / "brief.json").read_text()), json.loads((k / "kit.json").read_text())
    check(brief, kit)
    return k, brief, kit


def check(brief: dict, kit: dict) -> None:
    miss = [x for x in BRIEF_KEYS if x not in brief] + [f"style.{x}" for x in STYLE_KEYS if x not in brief.get("style", {})]
    if miss:
        raise KitError(f"brief.json lacks {', '.join(miss)}")
    if "{what}" not in brief["style"]["concept_framing"]:
        raise KitError("style.concept_framing must hold {what}")
    for name, p in kit.get("pieces", {}).items():
        if not ("box" in p and len(p["box"]) == 3) and "height" not in p:
            raise KitError(f"piece {name}: needs box [x, y, z] or height")
    known = set(kit.get("pieces", {})) | set(kit.get("planned", []))
    for name in kit.get("reach", {}):
        if name not in known:
            raise KitError(f"reach names {name}, which is neither a piece nor planned")
    for pl in kit.get("trial", {}).get("placements", []):
        if not pl["piece"].startswith("own:") and pl["piece"] not in kit["pieces"]:
            raise KitError(f"trial places unknown piece {pl['piece']}")
        if pl["piece"].startswith("own:") and pl["piece"][4:] not in brief.get("owned_mix", {}):
            raise KitError(f"trial places owned {pl['piece']} missing from brief.owned_mix")


def key(*parts) -> str:
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]


def concept_prompt(brief: dict, what: str) -> str:
    st = brief["style"]
    return st["concept_framing"].format(what=what, stone=st["stone"])


def piece_state(k: Path, name: str) -> dict:
    d = k / "pieces" / name
    meta = json.loads((d / "piece.json").read_text()) if (d / "piece.json").exists() else {}
    return {"concept": (d / "concept.png").exists() or (d / "concept.jpg").exists(), "raw": (d / "raw.glb").exists(),
            "piece": (d / "piece.glb").exists(), "meta": meta}


def plan(k: Path, brief: dict, kit: dict) -> list[dict]:
    """the Fal requests still owed: a concept for each piece with a description and no concept, a mesh for each piece
    with a concept and no raw mesh. Each carries a submission key from its input, so a resubmit is recognised."""
    out = []
    for name, p in kit["pieces"].items():
        s = piece_state(k, name)
        if not s["concept"] and p.get("what"):
            inp = {"prompt": concept_prompt(brief, p["what"]), "resolution": "2K", "aspect_ratio": "1:1", "output_format": "png"}
            out.append({"piece": name, "step": "concept", "endpoint_id": brief["models"]["concept"],
                        "submission_key": f"{brief['kit']}-{name}-c-{key(inp)}", "input": inp})
        elif s["concept"] and not s["raw"] and s["meta"].get("concept", {}).get("url"):
            inp = {"image_url": s["meta"]["concept"]["url"], "texture": True, "pbr": True, "texture_quality": "detailed",
                   "texture_alignment": "original_image"}
            out.append({"piece": name, "step": "mesh", "endpoint_id": brief["models"]["mesh"],
                        "submission_key": f"{brief['kit']}-{name}-m-{key(inp)}", "input": inp})
    return out


def take(k: Path, name: str, step: str, request_id: str, url: str, cost: float, fetch=None) -> Path:
    """fetch one result into the piece's folder and note its request id and cost in piece.json"""
    import urllib.request
    d = k / "pieces" / name
    d.mkdir(parents=True, exist_ok=True)
    dest = d / ("concept.png" if step == "concept" else "raw.glb")
    (fetch or (lambda u, p: urllib.request.urlretrieve(u, p)))(url, dest)
    meta = json.loads((d / "piece.json").read_text()) if (d / "piece.json").exists() else {"piece": name}
    meta.setdefault(step, {}).update({"request_id": request_id, "url": url, "cost_usd": cost})
    (d / "piece.json").write_text(json.dumps(meta, indent=1))
    return dest


def spent(k: Path) -> float:
    tot = 0.0
    for pj in (k / "pieces").glob("*/piece.json"):
        m = json.loads(pj.read_text())
        tot += sum(float(m.get(s, {}).get("cost_usd", 0) or 0) for s in ("concept", "mesh"))
    cj = k / "concepts" / "concepts.json"
    if cj.exists():
        tot += sum(float(r.get("cost_usd", 0)) for r in json.loads(cj.read_text()))
    return round(tot, 4)


def end_trim_scale(xs: list[float], length: float, q: float = 0.03, cap: float = 1.15) -> float:
    """The x stretch that carries a piece's ragged ends past its grid length, so the ends cut square at the grid meet
    their neighbours with no daylight: the q quantile of the vertices at each end is taken as the end's inner face,
    and the piece is stretched until both inner faces reach the grid end, never more than cap (a piece whose ends
    taper away, such as a crest of roots, is stretched only that far). 1.0 when the ends already reach it."""
    s = sorted(xs)
    n = len(s)
    lo, hi = s[int(q * (n - 1))], s[int((1 - q) * (n - 1))]
    inner = min(-lo, hi)
    return min(cap, max(1.0, (length / 2) / inner)) if inner > 0 else cap
