"""Game distances as an agent reads and writes them: game units, always with their metres beside them.

    python3 -m tools.game_units 3186          3,186 units (45.5 m)
    python3 -m tools.game_units lint "<text>"  each distance in the text without its unit, or with metres that do not
                                               match the units figure beside it, with the conversion; exit 1 on any

Skyrim measures in game units. Bethesda's own scale, as the Creation Kit documents it ("Unit": one unit is 1.428 cm,
so 70 units make a metre), is the one every tool of ours uses: the player stands 128 units tall, about 1.8 m, and an
exterior cell is 4,096 units, 58.5 m, a side. A distance is printed by `say()` and written by an agent as the tool
printed it, never converted in the head: 3,186 units is 45 m, not 3.2 km.

A tool that prints a distance (a check's finding, a hand verb's refusal, a log line) prints it through `say`, never
`{d:.0f} units`; `pytest tools/tests/test_game_units.py` (1 s) runs before such a change lands.
"""
from __future__ import annotations

import re
import sys

UNITS_PER_M = 70.0      # Bethesda's scale: 1 unit = 1.428 cm (Creation Kit, "Unit")
CELL_UNITS = 4096       # an exterior cell's side: 58.5 m


def metres(units: float) -> float:
    return units / UNITS_PER_M


def say(units: float, signed: bool = False) -> str:
    """A distance as both: '3,186 units (45.5 m)', '12 units (0.17 m)', '+40 units (+0.57 m)' when signed."""
    m = metres(units)
    mm = f"{m:.2f}" if abs(m) < 1 else f"{m:.1f}" if abs(m) < 100 else f"{m:,.0f}"
    if signed:
        return f"{units:+,.0f} units ({'+' if m >= 0 else ''}{mm} m)"
    return f"{units:,.0f} units ({mm} m)"


_NUM = r"[-+]?\d[\d,]*(?:\.\d+)?"
_UNITS = re.compile(rf"({_NUM})\s*(?:game\s+)?(?:units?|u)\b(?!\s*\()", re.I)
_PAIRED = re.compile(rf"({_NUM})\s*(?:game\s+)?(?:units?|u)\s*\(\s*({_NUM})\s*(km|m)\b", re.I)
_METRIC = re.compile(rf"({_NUM})\s*(km|m)\b(?![a-z])", re.I)
_BARE = re.compile(rf"\b({_NUM})\s+(?:away|off|apart|distant|from (?:the|its|a|each|here))\b", re.I)


def _f(s: str) -> float:
    return float(s.replace(",", ""))


def _near(a: float, b: float) -> bool:
    return abs(a - b) <= max(0.15 * max(abs(a), abs(b)), 0.5)


def lint(text: str) -> list[str]:
    """Each distance in a text an agent records that a reader could misread: a units figure without its metres, metres
    beside a units figure that do not match it, a metre or km figure where the text's units figures give another, or a
    bare number away or off. Each with the conversion. Empty: the text is clear."""
    bad = []
    unit_m = []
    for m in _PAIRED.finditer(text):
        u, d, k = _f(m.group(1)), _f(m.group(2)), m.group(3).lower()
        got = d * 1000 if k == "km" else d
        unit_m.append(metres(u))
        if not _near(got, metres(u)):
            bad.append(f"'{m.group(0)})': {say(u)}, not {m.group(2)} {k}")
    paired_spans = [m.span() for m in _PAIRED.finditer(text)]
    for m in _UNITS.finditer(text):
        if any(a <= m.start() < b for a, b in paired_spans):
            continue
        u = _f(m.group(1))
        unit_m.append(metres(u))
        bad.append(f"'{m.group(0)}' without its metres: write {say(u)}")
    for m in _METRIC.finditer(text):
        if any(a <= m.start() < b for a, b in paired_spans):
            continue
        d = _f(m.group(1)) * (1000 if m.group(2).lower() == "km" else 1)
        if unit_m and not any(_near(d, x) for x in unit_m):
            near = min(unit_m, key=lambda x: abs(x - d))
            bad.append(f"'{m.group(0)}' matches no units figure of the text (the nearest, {say(near * UNITS_PER_M)}): "
                       "convert by the tool (python3 -m tools.game_units <units>), never in the head")
    for m in _BARE.finditer(text):
        bad.append(f"'{m.group(0)}': a distance without its unit; write it as the tool printed it, e.g. "
                   f"{say(_f(m.group(1)))} if it is in game units")
    return bad


def refuse(text: str, what: str = "the text") -> None:
    """SystemExit with each misreadable distance of the text, or nothing."""
    bad = lint(text)
    if bad:
        raise SystemExit(f"{what} refused: a distance is not clear (game units, 70 to a metre; "
                         f"python3 -m tools.game_units <units>):\n  " + "\n  ".join(bad))


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "lint":
        bad = lint(argv[1])
        print("\n".join(bad) or "clear")
        return 1 if bad else 0
    if len(argv) == 1:
        try:
            print(say(_f(argv[0])))
            return 0
        except ValueError:
            pass
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
