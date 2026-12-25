"""The load order's base records by form key: their record type, editor id and the name the player sees.

A quest form names load-order bases (a person's template, an item, a container, a spell, a faction) by form key.
The generic builder refuses a key that is in no plugin, and the read-back gives each item the name the game shows;
both are known only after a ten-minute seed. This index answers both in seconds from the plugins themselves
(`tools/argonia_world/esm.py`, localized names from the game's own strings), cached under ~/.argonia/cache by the
plugins' paths, sizes and times, so the form check and `stations check` catch a wrong key or a wrong name at once.

A clone has no game: there `new_world()` gives the kept table (tools/cloud_data/ids.jsonl, written on the build machine
by `python -m tools.cloud_inputs ids`), the records our own files named that day. Being in no plugin is a thing only the
load order knows, so a key the table lacks is never a fault there: it is written down in `Kept.left` for the caller to
say. A machine that has the game never opens the table.

    python3 -m tools.questform.baseindex <form key> ...        what each key is
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

KEPT = Path(__file__).resolve().parents[1] / "cloud_data" / "ids.jsonl"
FORM_KEY = re.compile(r"[0-9A-Fa-f]{6}:.+\.es[mpl]")
OURS = ("ArgoniaNWPlaces.esp", "ArgoniaNewWorld.esm")     # made after the forms are: the seed judges their keys
CACHE = Path(os.environ.get("ARGONIA_CACHE", Path.home() / ".argonia" / "cache")) / "baseindex"
# the base record types a quest form names (top-level groups: never the world's cells and references)
BASE_SIGS = {"NPC_", "CONT", "ACTI", "BOOK", "MISC", "INGR", "ALCH", "WEAP", "ARMO", "KEYM", "SLGM", "AMMO", "SCRL",
             "STAT", "DOOR", "FURN", "LIGH", "FLOR", "SPEL", "FACT", "PERK", "MSTT", "TREE", "COBJ"}
ITEM_SIGS = {"BOOK", "MISC", "INGR", "ALCH", "WEAP", "ARMO", "KEYM", "SLGM", "AMMO", "SCRL", "LIGH"}
KIND_SIGS = {"template_person": {"NPC_"}, "item": ITEM_SIGS, "template_item": ITEM_SIGS}


def _key(paths: list[Path]) -> str:
    h = hashlib.sha256()
    for p in paths:
        st = p.stat()
        h.update(f"{p}\0{st.st_size}\0{int(st.st_mtime)}\0".encode())
    return h.hexdigest()[:16]


def build(paths: list[Path]) -> dict[str, dict]:
    """Form key -> {sig, edid, name} over the load order, the last plugin that holds a key winning."""
    from tools.argonia_world.esm import Plugin
    out: dict[str, dict] = {}
    for path in paths:
        p = Plugin.read(path, BASE_SIGS)
        for r in p.records():
            if r.sig not in BASE_SIGS:
                continue
            subs = dict(r.subs)
            edid = subs.get("EDID", b"").split(b"\0", 1)[0].decode("cp1252", "replace") or None
            full = subs.get("FULL")
            if full is None:
                name = None
            elif p.strings is not None and len(full) == 4:
                name = p.strings.get(int.from_bytes(full, "little"))
            else:
                name = full.split(b"\0", 1)[0].decode("cp1252", "replace")
            out[p.form_key(r.formid)] = {"sig": r.sig, "edid": edid, "name": name or None}
    return out


def load(paths: list[Path]) -> dict[str, dict]:
    paths = [Path(p) for p in paths]
    f = CACHE / f"{_key(paths)}.json"
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        pass
    idx = build(paths)
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(idx, separators=(",", ":")))
    tmp.replace(f)
    return idx


class NoSource(SystemExit):
    """Neither the game's plugins nor the kept table is on this machine."""


class Kept(dict):
    """The kept table as an index. `left`: each form key asked for that it lacks, with what asked for it first."""

    def __init__(self, rows=()):
        super().__init__(rows)
        self.left: dict[str, str] = {}

    def get(self, key, default=None):
        if key not in self and isinstance(key, str) and FORM_KEY.fullmatch(key):     # a step also asks of ids of our own
            self.leave(key, "a record's name or kind")
        return super().get(key, default)

    def leave(self, key: str, what: str) -> None:
        self.left.setdefault(key, what)

    def rows(self) -> list[str]:
        return [f"{what}: {k} is not in the kept table: judged on the build machine" for k, what in sorted(self.left.items())]


_KEPT: dict[Path, Kept] = {}


def game_master() -> Path:
    """The file whose absence says this machine has no game (found as loadorder.order finds it)."""
    return Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games" / "skyrimse")) / "Data" / "Skyrim.esm"


def kept() -> Kept:
    """The kept table, read once a run and said once on stderr."""
    if KEPT not in _KEPT:
        try:
            lines = KEPT.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            raise NoSource(f"The records cannot be looked up: this machine has no {game_master()} and no {KEPT}, the "
                           "table kept in its place (written on the build machine by python -m tools.cloud_inputs ids).") from None
        rows = [json.loads(ln) for ln in lines if ln.strip()]
        _KEPT[KEPT] = Kept((r.pop("key"), r) for r in rows)
        print(f"no game on this machine: records are looked up in {KEPT} ({len(rows)} of them); any other is judged on "
              "the build machine", file=sys.stderr)
    return _KEPT[KEPT]


def read_kept() -> list[Kept]:
    """The kept tables this run has read: none on a machine with the game."""
    return list(_KEPT.values())


def new_world() -> dict[str, dict]:
    """The index over the new world's load order (tools/questform/provingground/loadorder.py), its places plugin the
    one the quests are built over (ARGONIA_PLACES_DIR, as compile.PLACES_ESP and plugin.sh read it), else the main
    tree's: a design and its build read one plugin. On a machine without the game, the kept table (`Kept`); a load order
    that is there and cannot be read stops the step as it is, never answered from the table."""
    from tools.questform.provingground import loadorder
    places = Path(os.environ["ARGONIA_PLACES_DIR"]) if os.environ.get("ARGONIA_PLACES_DIR") else loadorder.MAIN / "out/places/plugin"
    try:
        return load(loadorder.order(loadorder.MAIN / "out/newworld/plugin", places))
    except (OSError, SystemExit):
        if game_master().exists():
            raise
    return kept()


def form_faults(form: dict, idx: dict[str, dict]) -> list[str]:
    """Every load-order key the form names that is in no plugin or of the wrong kind, and every item name the form
    gives (in `names`, or on a thing lying or carried) that is not the name the game shows. Over the kept table, a key it
    lacks, one of our own plugins' among them, is a row of `idx.left` and no fault."""
    out = []
    names = form.get("names") or {}

    def need(key, sigs, what):
        if not isinstance(key, str) or ":" not in key:
            return
        if isinstance(idx, Kept) and key not in idx:
            idx.leave(key, what)
            return
        if key.endswith(OURS):
            return
        row = idx.get(key)
        if row is None:
            out.append(f"{what}: {key} is in no plugin of the load order")
        elif sigs and row["sig"] not in sigs:
            out.append(f"{what}: {key} ({row['edid']}) is a {row['sig']}, not one of {sorted(sigs)}")
    for r in form.get("refs") or []:
        b = (r.get("placement") or {}).get("base") or {}
        if r.get("picked"):
            need(r["picked"], {"TREE", "FLOR"}, f"ref {r['id']}: picked")
        if b:
            need(b.get("id"), KIND_SIGS.get(b.get("kind"), set()), f"ref {r['id']}")
            row = idx.get(b.get("id") or "")
            if row and b.get("kind") == "template_person":
                # no draugr, and bare bones without their template's Ancient Nord arms (0006, point 7; ecology.md)
                if "draugr" in (row["edid"] or "").lower():
                    out.append(f"ref {r['id']}: {row['edid']} is a draugr, a Nordic body (docs/design/ecology.md, The walking dead)")
                elif (row["edid"] or "").startswith("EncSkeleton") and not r.get("outfit"):
                    out.append(f"ref {r['id']}: {row['edid']} carries Ancient Nord arms; give it `outfit: none` and "
                               "weapons of its people (docs/design/ecology.md, The walking dead)")
            if row and b.get("kind") == "item" and r.get("name") and "text" not in r and r["name"] != row["name"]:
                out.append(f"ref {r['id']}: named {r['name']!r}, but the game names {b['id']} {row['name']!r}")
    for k, v in names.items():
        need(k, set(), "names")
        row = idx.get(k)
        if row and row["sig"] in ITEM_SIGS and v != row["name"]:
            out.append(f"names: {k} is named {v!r}, but the game names it {row['name']!r}")

    def walk(o, where):
        if isinstance(o, dict):
            for f, sigs in (("item", ITEM_SIGS), ("spell", {"SPEL"}), ("perk", {"PERK"}), ("faction", {"FACT"})):
                if f in o:
                    need(o[f], sigs, where)
            for v in o.values():
                walk(v, where)
        elif isinstance(o, list):
            for v in o:
                walk(v, where)
    walk(form.get("stages"), "a stage's results")
    walk(form.get("lines"), "a line")
    return out


def main(argv: list[str]) -> int:
    idx = new_world()
    for k in argv:
        kept_lacks = isinstance(idx, Kept) and k not in idx
        print(k, "is not in the kept table: judged on the build machine" if kept_lacks else idx.get(k))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
