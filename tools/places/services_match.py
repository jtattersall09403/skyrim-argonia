"""Each drafted place's people give the services the place record promises, word for word, read from the files.

    python -m tools.places.services_match [place_id ...]     # every place with a people file when none is given

A person's service (newworld/places/<place>/people.jsonl, `services`) copies the record's give at its seq: its kind and
its detail (tools/places/draft/people.py, service_problems). A change to a record's give, its wording among them,
leaves the copy behind until `python -m tools.places draft people <place>` reads it again. This reads the database's
gives (newworld/story/data/db/place_give.jsonl) and the people files in seconds; the lane check runs it whenever
either changes, so the game files check never meets the fault first.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from tools.places.draft.people import service_problems

ROOT = Path(__file__).resolve().parents[2]
PLACES = Path("newworld/places")
GIVES = Path("newworld/story/data/db/place_give.jsonl")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def problems(places: list[str] | None = None, root: Path = ROOT) -> list[str]:
    gives: dict[str, list[dict]] = {}
    for g in _jsonl(root / GIVES):
        gives.setdefault(g["place_id"], []).append(g)
    out = []
    for f in sorted((root / PLACES).glob("*/people.jsonl")):
        pid = f.parent.name
        if "@" in pid or (places and pid not in places):
            continue
        out += [f"{pid}: {b}" for b in service_problems(_jsonl(f), gives.get(pid, []))]
    return out


def main(argv=None) -> int:
    bad = problems(list(sys.argv[1:] if argv is None else argv) or None)
    for b in bad:
        print(b)
    print(f"services match: {len(bad)} problem(s)"
          + ("; cure: python -m tools.places draft people <place>, or put the record's give back" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
