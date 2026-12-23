"""The source rows our drafted places stand on.

    python3 -m tools.places.sources_in_use     # exit 1 when a drafted place names a source no list declares

A room copied from a source (`copy_of` in its space.json) and a place made from one (`source_id` in its place.json) name
a row of newworld/places/sources.jsonl or sources_mined.jsonl. Without the row the place's plan fails, and with it every
plugin that must hold the place. The match of places to sources (sources_match.py) keeps every row named here, and the
lane check runs this whenever a place file or a source list changed.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from tools.places.variant import game_places

PLACES = Path(__file__).resolve().parents[2] / "newworld" / "places"
LISTS = ("sources.jsonl", "sources_mined.jsonl")


def in_use(places: Path = PLACES) -> dict[str, list[str]]:
    """{source id: who names it}, over every place the game holds (variant.game_places); a plugin's own file name is no source row."""
    out: dict[str, list[str]] = {}
    for pid in game_places(places):
        pj = places / pid / "place.json"
        named = [(json.loads(pj.read_text(encoding="utf-8")).get("source_id") or "", pid)]
        for f in sorted(pj.parent.glob("spaces/*/space.json")):
            copy = json.loads(f.read_text(encoding="utf-8")).get("copy_of") or ""
            named.append((copy.split("/", 1)[0], f"{pid}/{f.parent.name}"))
        for src, who in named:
            if src and not src.startswith("kit.") and not src.lower().endswith((".esm", ".esp", ".esl")):
                out.setdefault(src, []).append(who)
    return out


def declared(places: Path = PLACES) -> set[str]:
    return {json.loads(ln)["source_id"] for name in LISTS if (places / name).exists()
            for ln in (places / name).read_text(encoding="utf-8").splitlines() if ln.strip()}


def faults(places: Path = PLACES) -> list[str]:
    """Each missing source with every place and room that stands on it, and how many rows the lists do hold."""
    have = declared(places)
    return [f"source {s} is in neither {' nor '.join(LISTS)} ({len(have)} rows between them); {', '.join(who)} cannot be "
            f"built without it: put its row back (git log -S'{s}' -- newworld/places/sources_mined.jsonl)"
            for s, who in sorted(in_use(places).items()) if s not in have]


if __name__ == "__main__":
    bad = faults()
    print("\n".join(bad) or f"sources in use: {len(in_use())} named, every one declared")
    sys.exit(1 if bad else 0)
