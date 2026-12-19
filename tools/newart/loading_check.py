"""Every loading screen in Argonia.esp that is not ours is held off by the never-true condition alone (#131).

A condition list is read top to bottom with OR binding a condition to the next, so a never-true condition added after
a record's own conditions is OR-ed with them where the last of them carries the OR flag; 32 of Skyrim's and the
DLCs' screens (CrimeAutoAttack among them) still showed so. This reads the built plugin and fails on any screen of
another plugin's that has more than the one condition, or any of ours whose last condition carries OR.

    python -m tools.newart.loading_check <Argonia.esp>
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path


def records(b: bytes, typ: bytes):
    i = 0
    while i < len(b):
        t, sz = b[i:i + 4], struct.unpack_from("<I", b, i + 4)[0]
        if t == b"GRUP":
            yield from records(b[i + 24:i + sz], typ)
            i += sz
            continue
        flags, fid = struct.unpack_from("<II", b, i + 8)
        data = b[i + 24:i + 24 + sz]
        if t == typ:
            yield fid, zlib.decompress(data[4:]) if flags & 0x40000 else data
        i += 24 + sz


def fields(d: bytes):
    i = 0
    while i < len(d):
        n = struct.unpack_from("<H", d, i + 4)[0]
        yield d[i:i + 4], d[i + 6:i + 6 + n]
        i += 6 + n


def faults(esp: bytes) -> list[str]:
    body = esp[24 + struct.unpack_from("<I", esp, 4)[0]:]
    out = []
    for fid, d in records(body, b"LSCR"):
        fs = list(fields(d))
        edid = next((v[:-1].decode("latin-1") for t, v in fs if t == b"EDID"), "")
        conds = [v for t, v in fs if t == b"CTDA"]
        if edid.startswith("ARG_Load_"):
            if conds and conds[-1][0] & 1:
                out.append(f"{edid}: its last condition carries OR")
        elif len(conds) != 1:
            out.append(f"{edid or hex(fid)} {fid:08X}: {len(conds)} conditions, not the never-true one alone")
    return out


def main(argv: list[str]) -> int:
    f = faults(Path(argv[0]).read_bytes())
    print("\n".join(f) or "loading screens: every other screen held off")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
