"""What of a place the game has, for the studio's line under its header (web/js/ingame.js words it).

The game is built from the place's committed files alone (tools/places/build.py reads `newworld/places/<id>/`), by
the places build, and only for a place, never a variant draft (tools/places/variant.py game_places). So what the
studio shows and the game lacks is: the open session's edits (the autosave, until Save and finalise records them in
the place files), named saves not yet finalised, and committed changes the last places build has not read.

    status(place_id, places_dir, out_dir) -> {in_game, game_place, unfinalised: [{name, edits}], build_behind}
"""
from __future__ import annotations

import json
from pathlib import Path


def _saves(pdir: Path) -> list[dict]:
    out = []
    for f in sorted((pdir / "edits").glob("*.json")) if (pdir / "edits").is_dir() else []:
        try:
            s = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not s.get("final") and s.get("ops"):
            out.append({"name": s.get("name") or f.stem, "edits": len(s["ops"])})
    return out


def status(place_id: str, places: Path, out: Path) -> dict:
    from tools.places import variant
    game_place = variant.record_id(place_id)
    res = {"in_game": not variant.is_variant(place_id), "game_place": game_place,
           "unfinalised": _saves(places / place_id), "build_behind": False}
    if res["in_game"]:
        try:
            from tools.places import build as B
            res["build_behind"] = bool(B.plan_stale(places / place_id, out / "shards" / place_id))
        except Exception:      # no build yet, or its files unreadable: said as behind
            res["build_behind"] = True
    return res
