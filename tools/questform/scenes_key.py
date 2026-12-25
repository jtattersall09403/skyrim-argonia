"""What the places' scenes plugin is made of and what each scene's read-back read, as keys: the quest check
(tooling/check_my_quests.sh) makes the plugin again only when something it is made of moved, and reads back only the
scenes whose own inputs moved.

    python3 -m tools.questform.scenes_key whole <forms> <rumours> <places esp> <built scenes esp> <load order...>    the plugin's key
    python3 -m tools.questform.scenes_key each <forms> <places esp> <scenes esp> <out.json>
                                          writes {scene: key} there and prints the scenes with no good read-back held
    python3 -m tools.questform.scenes_key keep <out.json>    holds each of those keys as read back to its design

The whole plugin: the scenes' forms and the quest forms their rumours read, the talk and the people, the form ids, the
scripts, what the plugin as it was built reads of the places plugin (places_view.digest: what it names and what stands
round what it places, never the whole file; with none built yet, the whole file), and the rest of the load order. One scene: its form, and its own slice of the
places plugin (places_view.per_quest: what it names and what stands round what it places). The seed's and the checks'
code enters by its declared version (tools/output_versions.json, scenes), never by its source.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

from tools import output_versions

READ = ("newworld/story/talk", "newworld/sources/people", "newworld/story/scenes/formids.json", "out/questform-windows.json",
        "newworld/sources/magic/patch.json", "newworld/story/data/service_gates.json",
        "newworld/story/data/db/place_give.jsonl", "papyrus")
HELD_DAYS = 14


def store() -> Path:
    return Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "scene-read-back"


def _tree(h, p: Path) -> None:
    for f in sorted(p.rglob("*")) if p.is_dir() else [p]:
        if f.is_file():
            h.update(f"{f.relative_to(p) if p.is_dir() else f.name}\0".encode() + hashlib.sha256(f.read_bytes()).digest())


def whole(forms: Path, rumours: Path, places: Path, built: Path, order: list[Path], root: Path = Path(".")) -> str:
    from tools.questform import places_view
    h = hashlib.sha256(output_versions.version("scenes").encode())
    for p in (forms, rumours, *(root / r for r in READ)):
        h.update(b"\1")
        _tree(h, p)
    h.update(places_view.digest(places, [built], [forms]).encode())
    for p in order:
        if p.name == places.name:
            continue
        st = p.stat()
        # our own plugins by content (rebuilt, so their times move), the staged masters by size and time
        h.update(f"{p.name}\0".encode() + (hashlib.sha256(p.read_bytes()).digest() if st.st_size < 32 << 20
                                           else f"{st.st_size}\0{st.st_mtime_ns}".encode()))
    return h.hexdigest()


def each(forms: Path, slices: dict[str, str]) -> dict[str, str]:
    """{scene: the key of its read-back}."""
    v = output_versions.version("scenes")
    return {f.stem: hashlib.sha256(f"{v}\0{f.stem}\0{slices.get(f.stem, '')}\0".encode() + f.read_bytes()).hexdigest()
            for f in sorted(forms.glob("*.json"))}


def owed(keys: dict[str, str], held: Path) -> list[str]:
    return [s for s, k in keys.items() if not (held / k).exists()]


def keep(keys: dict[str, str], held: Path) -> None:
    held.mkdir(parents=True, exist_ok=True)
    for s, k in keys.items():
        (held / k).write_text(s + "\n")
    for f in held.iterdir():   # a key nobody has read back again for a fortnight
        if time.time() - f.stat().st_mtime > HELD_DAYS * 86400:
            f.unlink(missing_ok=True)


def main(argv: list[str]) -> int:
    if argv[0] == "whole":
        print(whole(Path(argv[1]), Path(argv[2]), Path(argv[3]), Path(argv[4]), [Path(a) for a in argv[5:]]))
    elif argv[0] == "each":
        from tools.questform import places_view
        forms = Path(argv[1])
        keys = each(forms, places_view.per_quest(Path(argv[2]), [forms], [Path(argv[3])]))
        Path(argv[4]).write_text(json.dumps(keys))
        print("\n".join(owed(keys, store())))
    else:
        keep(json.loads(Path(argv[1]).read_text()), store())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
