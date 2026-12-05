"""How a place's own paths hand over to the ground beside them (docs/design/road-edges.md). A place's street, lane,
path, dirt track or boardwalk is Skyrim's village street: trodden 0.97 on it, 0.04-0.13 one vertex (1.8 m) out. It
takes the world road's rule (tools/newworld/world/roadpaint.py) with the `lane` ramp, LANE_SCALE as long: gone 2.6 m
past its edge, its steepest vertex step 0.59 (texcheck's step_max 0.75). A place's `road` keeps the world road's
major ramp. Kept apart from roadpaint.py, which the world's fixed ground paint reads. The studio's path_paint.js holds
the same numbers."""
from __future__ import annotations

LANE_SCALE = 0.3
SCALE = {"major": 1.0, "minor": 0.8, "lane": LANE_SCALE}
STYLE_CLASS = {"road": "major", "street": "lane", "path": "lane", "dirt": "lane", "track": "lane", "boardwalk": "lane"}


def scale_of(style: str) -> float:
    """A path style's ramp scale; an unknown style (a picked land texture) is a lane."""
    return SCALE[STYLE_CLASS.get(style, "lane")]
