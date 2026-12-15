"""A place's building style: read from its own row, its kind's, its culture's, else its region's, with its grounding.

    python -m tools.places style <place_id>
"""
from __future__ import annotations

from tools.newworld import stylesdb


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    out = stylesdb.show(argv[0])
    print(out)
    return 1 if out.startswith("no place") or out.endswith("no building style") else 0
