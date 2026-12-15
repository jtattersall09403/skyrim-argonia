"""What the scenes and quests builds read of Argonia.esp, as one digest: the key of those steps in place of the whole
plugin's bytes, so a change of it that moves nothing they read never rebuilds them.

They load it as a master of their own plugins and read its records through the load order (the spells, books, items
and generic quests their forms name, by form key and by content). They never read its header's own fields (author,
description, the record count, the next form id: 2026-12-15, a change of the header's author line alone rebuilt 74
scenes and every quest) nor its loading screens (LSCR: text and a model the game shows while loading, which no quest
form can name and no quest check reads). The masters, in order, are read: every form key stands on them.

    python3 -m tools.questform.argonia_view <Argonia.esp>   prints the 16-hex digest
"""
import hashlib
import sys
from pathlib import Path

from tools.argonia_world.esm import Plugin

UNREAD = {"TES4", "LSCR"}


def digest(esp: Path) -> str:
    h = hashlib.sha256()
    pl = Plugin.read(esp)
    h.update("\0".join(pl.masters).encode())
    for r in pl.records():
        if r.sig in UNREAD:
            continue
        h.update(f"{r.sig}{r.formid:08X}{r.flags}".encode())
        for s, d in r.subs:
            h.update(s.encode() + len(d).to_bytes(4, "little") + d)
    return h.hexdigest()[:16]


if __name__ == "__main__":
    print(digest(Path(sys.argv[1])))
