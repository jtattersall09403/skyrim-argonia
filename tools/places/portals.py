"""Every portal of a room of ours joins two rooms: a portal marker (Skyrim.esm PortalMarker 000020) carries its two
room markers (XPOD), as its source cell's did. A copied cell that keeps its room markers and portals but loses the
portals' rooms draws only the room the player stands in: a room beyond a portal is never drawn, and the player sees
the void through the opening.

    python3 -m tools.places.portals [ArgoniaNWPlaces.esp]    # one line per portal that joins nothing; exit 1 when any
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

from tools.places.room_music import ESP, _subs

PORTAL = 0x000020   # Skyrim.esm PortalMarker (master index 0)


def faults(data: bytes) -> list[str]:
    hsz = struct.unpack_from("<I", data, 4)[0]
    names: dict[int, str] = {}
    bad: list[tuple[int, int]] = []

    def body(o: int, sz: int, fl: int) -> dict:
        b = data[o + 24:o + 24 + sz]
        return dict(_subs(zlib.decompress(b[4:]) if fl & 0x40000 else b))

    def walk(o: int, end: int, cell: int | None) -> None:
        while o < end:
            if data[o:o + 4] == b"GRUP":
                sz, label, gt = struct.unpack_from("<IIi", data, o + 4)
                walk(o + 24, o + sz, label if gt in (6, 8, 9, 10) else cell)
                o += sz
                continue
            sz, fl, fid = struct.unpack_from("<III", data, o + 4)
            if data[o:o + 4] == b"CELL":
                d = body(o, sz, fl)
                names[fid] = d.get(b"EDID", b"?\0")[:-1].decode("cp1252")
            elif data[o:o + 4] == b"REFR":
                d = body(o, sz, fl)
                if b"NAME" in d and struct.unpack("<I", d[b"NAME"])[0] == PORTAL and b"XPOD" not in d:
                    bad.append((cell or 0, fid))
            o += 24 + sz

    walk(24 + hsz, len(data), None)
    return [f"{names.get(c, f'{c:08X}')}: portal {f:08X} joins no rooms (no XPOD): the room beyond it is never drawn"
            for c, f in bad]


def main(argv: list[str]) -> int:
    esp = Path(argv[0]) if argv else ESP
    bad = faults(esp.read_bytes())
    for b in bad:
        print("FAIL portals:", b)
    print(f"portals: {len(bad)} portals of {esp.name} join no rooms")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
