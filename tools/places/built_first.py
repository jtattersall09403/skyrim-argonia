"""What a place already has is given out first, in the cast's order (skill place-design, Built things first).

    python -m tools.places built_first <place>      the faults, else PASS

Each person's row carries `cast`, their class in the order the place's built things are given out (CLASSES, first
first). A built thing is a ref the place's source or kit placed (a ref key of a source plugin, or a row with `src`,
`source` or `kit`); an added thing is one we placed (a row of ours with none of them). The check fails a person whose
bed is an added bed while a built bed is held by someone of a later class: the built bed goes to the earlier class,
and a bed is added only for whoever is left. A row with no `cast` is not judged. A `cast` that is a story person's
key (`npc.<line>.<name>`, which identities.py matches to the story's cast) is of the class `quest`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
CLASSES = ("quest", "faction", "service", "guard", "gameplay", "colour", "householder")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def _refs(pdir: Path) -> dict[str, dict]:
    out = {}
    for f in (pdir / "spaces").glob("*/refs.jsonl"):
        for r in _jsonl(f):
            out[r["id"]] = r
    return out


def built(ref: str, refs: dict[str, dict]) -> bool:
    r = refs.get(ref)
    if r is None:
        return ".esp:" in ref or ".esm:" in ref     # a source's own ref, carried by its key
    return bool(r.get("kit") or r.get("src") or r.get("source"))


def cast_class(cast: str) -> str:
    """The class of a row's `cast`: a story person's key (`npc.mn.neetra-lai`) is a quest person."""
    return "quest" if cast.startswith("npc.") else cast


def faults(place: str, places: Path = PLACES) -> list[str]:
    pdir = places / place
    people = [dict(p, cast=cast_class(p["cast"])) for p in _jsonl(pdir / "people.jsonl") if p.get("cast")]
    bad = [f"built_first: {p.get('name')} has cast {p['cast']!r}, not one of {CLASSES}" for p in people
           if p["cast"] not in CLASSES]
    people = [p for p in people if p["cast"] in CLASSES]
    if not people:
        return bad
    refs = _refs(pdir)
    rank = {c: i for i, c in enumerate(CLASSES)}
    bed = {p["id"]: ((p.get("bed") or {}).get("ref")) for p in people}
    on_built = [p for p in people if bed[p["id"]] and built(bed[p["id"]], refs)]
    for p in people:
        b = bed[p["id"]]
        if not b or built(b, refs):
            continue
        lower = [q for q in on_built if rank[q["cast"]] > rank[p["cast"]]]
        if lower:
            q = max(lower, key=lambda q: rank[q["cast"]])
            bad.append(f"built_first: {p.get('name')} ({p['cast']}) sleeps in an added bed while {q.get('name')} "
                       f"({q['cast']}) holds a built one: give {p.get('name')} the built bed and add a bed, if one is "
                       f"needed, for the later class (place-design, Built things first)")
    return bad


def main(argv: list[str]) -> int:
    bad = faults(argv[0])
    print("\n".join(bad) or "built_first: PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
