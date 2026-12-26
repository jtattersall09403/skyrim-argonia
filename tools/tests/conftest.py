"""Every test stands alone: it writes the pass ledger under its own tmp dir, never ~/.argonia/round/passes.jsonl,
and it never reads or writes the tree's own build outputs (out/), which change with every build and are absent in a
worktree. A module's path constant under out/ points into a tmp dir for the whole session; out/tools (the compiled
tools the dotnet tests run) stays."""
import os

os.environ.setdefault("ARGONIA_HEAVY_TEST", "1")   # tests judge this tree's admission code, not the machine's
# a test works on tmp data and never queues in the machine's heavy lock behind real builds (it waited there for
# minutes behind place builds and the shared test); the heavy lock's own tests point it at a lock of their own
os.environ.setdefault("ARGONIA_PLACES_NO_LOCK", "1")
# nor is the admission the suite itself runs under: `heavy pytest ...` hands its children ARGONIA_HEAVY_HELD and the
# world grant, which turn the heavy lock's own tests into no-ops; the tests that want them set them themselves
for _k in ("ARGONIA_HEAVY_HELD", "ARGONIA_WORLD_GRANT"):
    os.environ.pop(_k, None)
# the blackout trial's switch (tooling/blackout.py) is the machine's, never a test's: the code under test reads a
# switch that never exists, so a unit test is the same with the trial on or off
import tempfile as _tempfile
import atexit as _atexit, shutil as _shutil
_nb = _tempfile.mkdtemp(prefix="argonia-no-blackout-")
_atexit.register(_shutil.rmtree, _nb, True)   # the run leaves no folder behind
os.environ["ARGONIA_BLACKOUT_SWITCH"] = os.path.join(_nb, "blackout")
os.environ["ARGONIA_WORLD_COPY"] = os.path.join(_nb, "world-copy")   # a test never writes under ~/.argonia/backup
os.environ["ARGONIA_BUILT_CHECKS"] = os.path.join(_nb, "built-checks")   # nor among the built checks kept for every tree
os.environ["ARGONIA_BUILT"] = os.path.join(_nb, "built")   # nor in the one store of what is built (tools/places/built.py), nor the bucket

# the made models every tree and the play machine's update read are never a test's to write: what asks before it writes is refused
# (tools/places/assets/resolve.py `to_write`), and so is any write of a test's own there
os.environ["ARGONIA_TEST"] = "1"

import sys
from pathlib import Path

import pytest

LIVE = os.path.realpath(Path.home() / ".argonia" / "derived") + os.sep


def _never_live(event: str, args: tuple) -> None:
    if event == "open":
        paths = args[:1] if isinstance(args[2], int) and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC) else ()
    elif event in ("os.rename", "os.remove", "os.mkdir", "os.rmdir", "os.link", "os.symlink", "os.truncate", "os.utime", "shutil.rmtree"):
        paths = args[:2]
    else:
        return
    for p in paths:
        if isinstance(p, (str, os.PathLike)) and os.path.abspath(p).startswith(LIVE):
            raise PermissionError(f"a unit test was about to write the made models every tree reads: {p}")


sys.addaudithook(_never_live)

REPO = Path(__file__).resolve().parents[2]
OUT, KEEP = REPO / "out", REPO / "out" / "tools"


def _reroot(root: Path) -> None:
    for name, mod in list(sys.modules.items()):
        if not name.startswith(("tools.", "tooling.")) or mod is None:
            continue
        for attr, v in list(vars(mod).items()):
            if isinstance(v, Path) and v.is_relative_to(OUT) and not v.is_relative_to(KEEP):
                setattr(mod, attr, root / v.relative_to(OUT))


@pytest.fixture(scope="session", autouse=True)
def _own_out_session(tmp_path_factory):
    root = tmp_path_factory.mktemp("tree-out")
    _reroot(root)
    return root


@pytest.fixture(autouse=True)
def _own_out(_own_out_session):
    _reroot(_own_out_session)   # modules a test imported late


@pytest.fixture(autouse=True)
def _isolated_pass_ledger(monkeypatch, tmp_path):
    monkeypatch.setenv("ARGONIA_PASSES", str(tmp_path / "passes.jsonl"))

