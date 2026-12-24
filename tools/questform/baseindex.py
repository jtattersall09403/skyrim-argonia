"""The load order's base records by form key: their record type, editor id and the name the player sees.

A quest form names load-order bases (a person's template, an item, a container, a spell, a faction) by form key.
The generic builder refuses a key that is in no plugin, and the read-back gives each item the name the game shows;
both are known only after a ten-minute seed. This index answers both in seconds from the plugins themselves
(`tools/argonia_world/esm.py`, localized names from the game's own strings), cached under ~/.argonia/cache by the
plugins' paths, sizes and times, so the form check and `stations check` catch a wrong key or a wrong name at once.

    python3 -m tools.questform.baseindex <form key> ...        what each key is
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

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


def new_world() -> dict[str, dict]:
    """The index over the new world's load order (tools/questform/provingground/loadorder.py), its places plugin the
    one the quests are built over (ARGONIA_PLACES_DIR, as compile.PLACES_ESP and plugin.sh read it), else the main
    tree's: a design and its build read one plugin."""
    import os
    from pathlib import Path
    from tools.questform.provingground import loadorder
    places = Path(os.environ["ARGONIA_PLACES_DIR"]) if os.environ.get("ARGONIA_PLACES_DIR") else loadorder.MAIN / "out/places/plugin"
    return load(loadorder.order(loadorder.MAIN / "out/newworld/plugin", places))


def form_faults(form: dict, idx: dict[str, dict]) -> list[str]:
    """Every load-order key the form names that is in no plugin or of the wrong kind, and every item name the form
    gives (in `names`, or on a thing lying or carried) that is not the name the game shows."""
    out = []
    names = form.get("names") or {}

    def need(key, sigs, what):
        if not isinstance(key, str) or ":" not in key or key.endswith(("ArgoniaNWPlaces.esp", "ArgoniaNewWorld.esm")):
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
        row = idx.get(k)
        need(k, set(), "names")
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
        print(k, idx.get(k))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
