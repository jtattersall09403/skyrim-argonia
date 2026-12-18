"""The part of the places plugin the LOD reads, as one hash: what replaces the plugin's whole bytes in lodkeys.py's
grass and dyndolod keys, so a room, a person or a line of talk changed in the places plugin reruns no LOD.

    python -m tools.newworld.world.placeskey <ArgoniaNWPlaces.esp>   -> the hash

Read: every record inside a worldspace group (the world's cells and every reference in them, map and teleport markers
apart, as lodkeys.esm_parts reads the world file) and every top group of base records a reference can place.
Left out: the interior cells' top group (CELL: no worldspace, so no LOD), and the top groups no reference places: talk
(DIAL with its INFO), quests, scenes, packages, factions, messages, and people (NPC_, placed as actors, never LOD).
The file header (TES4) is left out: its counts and next id move with any record.
"""
from __future__ import annotations

import hashlib
import struct
import sys
from pathlib import Path

from tools.newworld.world.lodkeys import MARKER_BASES, _subs, COMPRESSED
import zlib

NOT_PLACED = {b"CELL", b"DIAL", b"QUST", b"SCEN", b"PACK", b"FACT", b"MESG", b"NPC_"}


def _body(h: bytes, raw: bytes) -> bytes:
    return zlib.decompress(raw[4:]) if struct.unpack_from("<I", h, 8)[0] & COMPRESSED else raw


def world_part(esp: Path) -> str:
    h_all = hashlib.sha256()
    with open(esp, "rb") as f:
        size = f.seek(0, 2)
        f.seek(0)
        while f.tell() < size:
            h = f.read(24)
            if len(h) < 24:
                break
            sig, n = h[:4], struct.unpack_from("<I", h, 4)[0]
            if sig == b"GRUP":
                label, kind = h[8:12], struct.unpack_from("<i", h, 12)[0]
                if kind == 0 and label in NOT_PLACED:
                    f.seek(n - 24, 1)   # the whole top group skipped
                continue   # walk into the group
            raw = f.read(n)
            if sig == b"TES4":
                continue
            if sig == b"REFR":
                name = next((d for s, d in _subs(_body(h, raw)) if s == b"NAME"), b"")
                if len(name) == 4 and struct.unpack("<I", name)[0] in MARKER_BASES:
                    continue
            # the record's type, form id and body; never its version-control stamp or the flags' compression bit alone
            h_all.update(h[:4] + h[12:16] + struct.pack("<I", struct.unpack_from("<I", h, 8)[0] & ~COMPRESSED)
                         + _body(h, raw))
    return h_all.hexdigest()


if __name__ == "__main__":
    print(world_part(Path(sys.argv[1])))
