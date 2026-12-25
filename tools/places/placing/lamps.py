"""No spot of a room has more lights on it than Skyrim's rooms let reach one (interiors.lit_spots): every flame we lay down
brings its light, so a room filled to its shelves is asked before it is written which of its lamps are too many.

    python -m tools.places.placing lamps <place> [--rooms A,B] [--write "<why>"]
        the lamps a run laid that are too many in the rooms as they stand, taken away with --write
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .hung import frames      # what is made to hang over a fire: a pot brings its fire's light and is no lamp

HERE = Path(__file__).parent


def too_many(lamps: dict, others: list, ours: set) -> dict:
    """{a lamp of `ours`: how many things it is one light too many for}, the worst first, until no spot has too many or none of
    ours is among the lights there. lamps: {id: (its own row, its light's row)}; others: every other row of the room."""
    from tools.places import interiors
    table, out, up, ours = interiors.light_table(), {}, dict(lamps), set(ours)
    while ours:
        said = [set(w.split("): ", 1)[1].split(", ")) for w in interiors.lit_spots([*others, *(r for v in up.values() for r in v)], table)]
        often = {k: sum(up[k][1]["id"] in w for w in said) for k in sorted(ours)}
        worst = max(often, key=often.get)
        if not often[worst]:
            break
        out[worst] = often[worst]
        ours.discard(worst)
        up.pop(worst)
    return out


def too_lit(refs: dict, by_raw: dict, stand: list) -> dict:
    """{a lamp our own filling added to a layout: why it is left out}. The builder's own lamps are never the ones to go."""
    from tools.places.light_pairs import light_row
    rows = {k: dict(v, id=k) for k, v in refs.items()}
    lit = {k: (v, x) for k, v in rows.items() if (x := light_row(v, k + " light", exterior=False))}
    ours = {k for k in lit if (t := by_raw.get(k)) and lit[k][0].get("base") not in frames() and t.get("optional") and (t.get("role") != "light" or k.startswith("more-"))}
    return {k: f"it would be one light too many on {n} things here, by Skyrim's own rooms"
            for k, n in too_many(lit, [*stand, *(v for k, v in rows.items() if k not in lit)], ours).items()}


def standing(rows: list) -> dict:
    """{a lamp a run laid down: why it goes} of a room's rows as they stand in the place's files."""
    by = {r["id"]: r for r in rows if not r.get("removed")}
    lit = {i: (r, by[i + "L"]) for i, r in by.items() if i + "L" in by}
    ours = {i for i, (r, _x) in lit.items() if r.get("base") not in frames() and r.get("layout") and i.split(".")[-1].startswith("LAY")}
    return too_many(lit, [r for i, r in by.items() if i not in lit and i.removesuffix("L") not in lit], ours)


def main(argv: list) -> int:
    from tools.places.look import verbs
    place, only = argv[0], argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else None
    ops = []
    for f in sorted((HERE.parents[2] / "newworld/places" / place / "spaces").glob("*/refs.jsonl")):
        if f.parent.name == "exterior" or only and f.parent.name not in only:
            continue
        rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        gone = standing(rows)
        by = {r["id"]: r for r in rows}
        ops += [dict(op="ref.remove", space=f.parent.name, id=i, call="fault", before=by[i]) for k in gone for i in (k, k + "L")]
        if gone:
            print(f"{f.parent.name}: {len(gone)} lamps too many")
    if ops and "--write" in argv:
        print(verbs.write_agent_save(place, [ops], argv[argv.index("--write") + 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
