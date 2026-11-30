"""Places of the new world: extract, draft, build, studio, finalise (docs/design/place-studio.md)."""
import os as _os
from pathlib import Path as _Path

if "PLACES_OUT" not in _os.environ:  # a lane's worktree shares the main tree's out/ (outlink.py)
    from tools.places import outlink as _outlink
    _outlink.ensure(_Path(__file__).resolve().parents[2])
