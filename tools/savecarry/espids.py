"""The records a built plugin of ours holds, by form id, read straight from the file (Skyrim's record and group
layout: 24-byte headers, a GRUP's size counts its header, a compressed record's data is a u32 size and zlib).

    python3 -m tools.savecarry.espids diff OLD.esp NEW.esp     records moved to another id, or an id now another record
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path


def records(path: Path) -> dict[int, tuple[str, str]]:
    """{local id: (type, editor id)} of every record the plugin itself makes (top byte = its master count); its
    overrides of masters' records are left out."""
    b = Path(path).read_bytes()
    out: dict[int, tuple[str, str]] = {}
    masters = 0

    def walk(o: int, end: int) -> None:
        nonlocal masters
        while o < end:
            typ = b[o:o + 4]
            size = struct.unpack_from("<I", b, o + 4)[0]
            if typ == b"GRUP":
                walk(o + 24, o + size)
                o += size
                continue
            flags, fid = struct.unpack_from("<II", b, o + 8)
            data = b[o + 24:o + 24 + size]
            o += 24 + size
            if typ == b"TES4":
                masters = data.count(b"MAST")
                continue
            if fid >> 24 != masters:
                continue
            if flags & 0x40000:
                data = zlib.decompress(data[4:])
            edid = ""
            if data[:4] == b"EDID":
                n = struct.unpack_from("<H", data, 4)[0]
                edid = data[6:6 + n - 1].decode("latin1")
            out[fid & 0xFFFFFF] = (typ.decode("latin1"), edid)

    walk(0, len(b))
    return out


def diff(old: dict[int, tuple[str, str]], new: dict[int, tuple[str, str]]) -> list[str]:
    """moved: an editor id now on another id; reused: an id now another kind or another editor id."""
    out = []
    at = {e: i for i, (_t, e) in new.items() if e}
    for i, (t, e) in sorted(old.items()):
        if e and e in at and at[e] != i:
            out.append(f"moved  {t} {e} {i:#08x} -> {at[e]:#08x}")
        elif i in new and (new[i][0] != t or (e and new[i][1] and new[i][1] != e)):
            out.append(f"reused {i:#08x} was {t} {e}, now {new[i][0]} {new[i][1]}")
    return out


def held_gone(held: set[int], new: dict[int, tuple[str, str]]) -> list[int]:
    """The ids a save holds that the new plugin no longer makes."""
    return sorted(i for i in held if i not in new)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "diff":
        sys.exit(__doc__)
    faults = diff(records(Path(sys.argv[2])), records(Path(sys.argv[3])))
    print("\n".join(faults) or "no record moved")
    sys.exit(1 if faults else 0)
