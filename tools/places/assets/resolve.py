"""A model or texture path to its bytes exactly as the game finds it in the NewWorld profile.

Loose files win over archives. The loose winner of each path is the NewWorld profile's install record
(`~/.argonia/stack/installed-NewWorld.json`: data path -> [mod, sha256], written by infra/gpu-box/stack.ps1 in the
profile's mod order, so Tropical Skyrim's file wins over vanilla wherever it has one); a mod's files live in
`~/.argonia/stack/MO2/mods/<mod>` or, for the new world's asset-only mods, `~/games/skyrimse/newworld-assets/<mod>`.
Archives come next: each profile mod's BSAs in the profile's priority (modlist.txt lists the highest first), then
the game's own `Data/*.bsa`. Paths are matched case-insensitively, as the game does.

Our derived folders (`~/.argonia/derived/<name>`, `ARGONIA_DERIVED`; decision 0014: files made on the machine from the
player's own, such as tools/places/hist_states.py's sick and dead Hist textures) lie over every mod, as stack.ps1 lays
`ours/derived-NewWorld/<name>` over the profile in game. A path under `textures/argonia/hist/` that is not there yet
is made on first ask, as are the banners' textures and the still copies of models whose body falls
(`meshes/argonia/still/` and the swaying `meshes/argonia/sway/`, tools/newart/still.py)."""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path

from tools.places import cold

HOME = Path.home()
STACK = Path(os.environ.get("ARGONIA_STACK", HOME / ".argonia" / "stack"))
DATA = Path(os.environ.get("ARGONIA_DATA", HOME / "games" / "skyrimse" / "Data"))
ASSET_MODS = Path(os.environ.get("ARGONIA_NW_ASSETS", HOME / "games" / "skyrimse" / "newworld-assets"))
PROFILE = "NewWorld"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", HOME / ".argonia" / "derived"))
REMADE = ".remade"         # its time: when a derived file was last written
MADE_ON_ASK = "textures\\argonia\\hist\\"
BANNERS_ON_ASK = "textures\\argonia\\banners\\"
STILL_ON_ASK = ("meshes\\argonia\\still\\", "meshes\\argonia\\sway\\")


def norm(path: str, root: str) -> str:
    """Data-relative, lower case, backslashes; `root` ('meshes' or 'textures') prefixed when missing."""
    p = path.strip().replace("/", "\\").lower().lstrip("\\")
    if p.startswith("data\\"):
        p = p[5:]
    return p if p.startswith(root + "\\") else f"{root}\\{p}"


def _decompress(arc, key: str) -> bytes:
    import zlib
    foff, size, comp = arc.files[key]
    data = arc.read(foff, size)
    if arc.flags & 0x100:
        data = data[1 + data[0]:]
    if not comp:
        return data
    body = data[4:]
    if arc.version == 105:
        try:
            import lz4.frame
            return lz4.frame.decompress(body)
        except ImportError:
            from tools.navmesh.bsa import lz4_frame
            return lz4_frame(body)
    return zlib.decompress(body)


class Listed:
    """An archive whose list is a kept table (tools/places/cold.py): what a reader here asks of one."""

    def __init__(self, p: Path):
        from tools.navmesh import bsa
        self.read = bsa.local(p)
        magic, self.version, _, self.flags, *_ = bsa.HEADER.unpack(self.read(0, bsa.HEADER.size))
        if magic != b"BSA\0" or self.version not in bsa.FOLDER:
            raise ValueError(f"not an SSE/LE BSA ({magic!r}, version {self.version})")
        self.files = cold.opened("archive-" + p.stem, cold.stat_of(p), lambda: bsa.Archive(self.read).files)


def _archive(p: Path):
    from tools.navmesh import bsa
    return Listed(p) if cold.used() else bsa.Archive(bsa.local(p))


def remade(derived: Path = DERIVED) -> None:
    """Said by whatever writes models or textures into a derived folder, once they are all there: every reader that is
    running looks again (a look's server that had met a model before it was made showed its stand-in for good)."""
    derived.mkdir(parents=True, exist_ok=True)
    (derived / REMADE).touch()


def updating() -> bool:
    """Whether an update of the play machine runs (tooling/update_play_machine.sh sets the mark at its start and takes it
    away at its end): it reads the made models from the first check to the last file sent."""
    try:
        return time.time() - (Path(os.environ.get("ARGONIA_STATE", HOME / ".argonia" / "state")) / "play-machine-updating").stat().st_mtime < 86400
    except OSError:
        return False


def live(derived: Path) -> bool:
    return derived.resolve() == (HOME / ".argonia" / "derived").resolve()


def when_free(derived: Path = DERIVED) -> None:
    """Waits, before a long job's own models are written, until no update reads the folder they go to."""
    while live(derived) and updating():
        time.sleep(20)


def to_write(derived: Path = DERIVED) -> None:
    """Asked by whatever is about to change made models: refused while an update reads them, for one whose models change
    under it sends rows of one state with models of another; and refused to a unit test at any hour (tools/tests/conftest.py sets
    ARGONIA_TEST, which whatever it starts has too). A folder beside them may be written at any hour."""
    if os.environ.get("ARGONIA_TEST") and derived.resolve() == (Path.home() / ".argonia" / "derived").resolve():
        raise SystemExit(f"a unit test was about to write the made models every tree reads ({derived}): give it a folder of its own")
    if live(derived) and updating():
        raise SystemExit("an update of the play machine is reading the made models: nothing written. Make them beside: run this again with "
                         "ARGONIA_DERIVED=<a full copy of ~/.argonia/derived/argonia-<kit> in a folder of yours>, then `python -m tools.places.kit_intake swap <folder>`, "
                         "which waits for the update's end, and land at once")


def swap(beside: Path, made: Path = HOME / ".argonia" / "derived") -> int:
    """Models made beside set over the live ones once no update reads them. Returns how many files changed."""
    import shutil
    n = 0
    when_free(made)
    for f in sorted(p for p in beside.glob("argonia-*/**/*") if p.is_file()):
        to = made / f.relative_to(beside)
        if to.is_file() and to.stat().st_size == f.stat().st_size and to.read_bytes() == f.read_bytes():
            continue
        to.parent.mkdir(parents=True, exist_ok=True)
        part = to.with_name(to.name + ".part")
        shutil.copy2(f, part)
        part.replace(to)
        n += 1
    remade(made)
    return n


class Resolver:
    """read(path) -> bytes or None; where(path) -> 'mod:<id>' | 'bsa:<archive>' | None."""

    def __init__(self, stack: Path = STACK, data: Path = DATA, asset_mods: Path = ASSET_MODS, profile: str = PROFILE,
                 derived: Path | None = DERIVED):
        self.stack, self.data, self.asset_mods, self.derived = stack, data, asset_mods, derived
        rec = stack / f"installed-{profile}.json"
        self.loose: dict[str, str] = cold.opened("loose", cold.stat_of(rec), lambda: {
            k.replace("/", "\\").lower(): v[0] for k, v in json.loads(rec.read_text())["files"].items()}) if rec.exists() else {}
        ml = stack / "MO2" / "profiles" / profile / "modlist.txt"
        self.order = [ln[1:].strip() for ln in ml.read_text(errors="replace").splitlines() if ln.startswith("+")] if ml.exists() else []
        self._dirs: dict[Path, dict[str, str]] = {}
        self._idents: dict[str, tuple | None] = {}   # a path's ident in this process (made-on-ask paths never kept)
        self._arcs = None
        self._lock = threading.Lock()
        self._remade = self._stamp()

    def _stamp(self) -> int:
        try:
            return os.stat(self.derived / REMADE).st_mtime_ns if self.derived else 0
        except OSError:
            return 0

    def _look_again(self) -> None:
        """Forget what was read of the folders where a derived file was written since."""
        if (now := self._stamp()) != self._remade:
            self._dirs, self._idents = {}, {}
            self._remade = now

    # ---- loose files
    def _ls(self, d: Path) -> dict[str, list[str]]:
        """A folder's entries by lower-case name: every spelling, since a mod may hold both `Meshes` and `meshes`."""
        names = self._dirs.get(d)
        if names is None:
            names = {}
            try:
                for n in sorted(os.listdir(d)):
                    names.setdefault(n.lower(), []).append(n)
            except OSError:
                pass
            self._dirs[d] = names
        return names

    def _find(self, root: Path, key: str) -> Path | None:
        """The file a lower-case data path names under a mod's folder, whatever the case of any folder or of the file
        along the way (the game's loader ignores case on the whole path): every spelling of each part is followed."""
        def walk(p: Path, parts: list[str]) -> Path | None:
            if not parts:
                return p if p.is_file() else None
            for n in self._ls(p).get(parts[0], ()):
                f = walk(p / n, parts[1:])
                if f:
                    return f
            return None
        return walk(root, key.split("\\"))

    def derived_file(self, key: str) -> Path | None:
        if self.derived is None:
            return None
        self._look_again()
        if key.startswith(MADE_ON_ASK):
            from tools.places import hist_states
            if hist_states.ensure():
                self._dirs.clear()   # the folder listings read before the outputs were made
        if key.startswith(BANNERS_ON_ASK):
            from tools.newart import banners
            if banners.ensure():
                self._dirs.clear()
        if key.startswith(STILL_ON_ASK):
            from tools.newart import still
            if still.ensure():
                self._dirs.clear()
        for d in sorted(self.derived.iterdir()) if self.derived.is_dir() else []:
            f = self._find(d, key) if d.is_dir() else None
            if f:
                return f
        return None

    def loose_file(self, key: str) -> Path | None:
        f = self.derived_file(key)
        if f:
            return f
        mod = self.loose.get(key)
        if mod:
            for root in (self.stack / "MO2" / "mods" / mod, self.asset_mods / mod):
                f = self._find(root, key)
                if f:
                    return f
        return None

    # ---- archives
    def archives(self):
        with self._lock:
            if self._arcs is None:
                mods = self.stack / "MO2" / "mods"
                paths = [p for m in self.order for p in sorted((mods / m).glob("*.bsa"))] + sorted(self.data.glob("*.bsa"))
                arcs = []
                for p in paths:
                    try:
                        arcs.append((p.name, _archive(p)))
                    except (ValueError, OSError):
                        continue
                self._arcs = arcs
        return self._arcs

    def ident(self, key: str) -> tuple | None:
        """What a path resolves to, without reading it: the loose winner's file, size and time, else the archive
        entry that holds it; None when nothing does. Equal idents mean equal bytes. Kept per path for the process
        (a Helstrom streets check asked 10,935 times, 27 s of folder walks), except a path made on asking."""
        if key.startswith((MADE_ON_ASK, BANNERS_ON_ASK, *STILL_ON_ASK)):
            return self._ident(key)
        self._look_again()
        if key in (kept := self._idents):
            return kept[key]
        got = kept[key] = self._ident(key)
        return got

    def _ident(self, key: str) -> tuple | None:
        f = self.loose_file(key)
        if f:
            st = f.stat()
            return ("loose", str(f), st.st_size, st.st_mtime_ns)
        k = key.replace("\\", "/")
        for name, arc in self.archives():
            if k in arc.files:
                return ("bsa", name, *arc.files[k])
        return None

    def where(self, key: str) -> str | None:
        d = self.derived_file(key)
        if d:
            return f"derived:{d.relative_to(self.derived).parts[0]}"
        if self.loose_file(key):
            return f"mod:{self.loose[key]}"
        k = key.replace("\\", "/")
        for name, arc in self.archives():
            if k in arc.files:
                return f"bsa:{name}"
        return None

    def read(self, key: str) -> bytes | None:
        f = self.loose_file(key)
        if f:
            return f.read_bytes()
        k = key.replace("\\", "/")
        for _, arc in self.archives():
            if k in arc.files:
                return _decompress(arc, k)
        return None


_default: Resolver | None = None
_dlock = threading.Lock()


def default() -> Resolver:
    global _default
    with _dlock:
        if _default is None:
            _default = Resolver()
        return _default
