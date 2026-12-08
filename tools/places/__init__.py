"""Places of the new world: extract, draft, build, studio, finalise (docs/design/place-studio.md)."""
import os as _os

# The memory a place job holds, as a program: raised whenever a change lowers (or raises) what the place tools hold, so
# the heavy lock's charges count only runs of this program (tools/places/heavy_lock.py). 2: a posed piece's world
# cloud is no longer kept (2026-12-08: a Helstrom draft check 5.0 to 3.0 GB). 3: the extractor resolves records by
# type, never through an index of every record (an extract 6.4 to 2.1 GB). 4: the writer resolves a shrine's model
# source by type, or through the plugin's light index, never through every record of every master (a write 3.6 to 2.1 GB).
MEMORY_VERSION = 4
from pathlib import Path as _Path

if "PLACES_OUT" not in _os.environ:  # a lane's worktree shares the main tree's out/ (outlink.py)
    from tools.places import outlink as _outlink
    _outlink.ensure(_Path(__file__).resolve().parents[2])
