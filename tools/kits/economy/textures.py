"""A kit's textures held to 2048 a side, as every wall, floor and roof texture of Skyrim's towns is (docs/design/
skyrim-asset-methods.md): the largest copy inside each bigger file is taken off and the next, already made and packed, is
the file. Nothing is encoded again, so a file costs its reading and writing.

    python -m tools.kits.economy.textures <folder of dds> [--most 2048] [--write]"""
from __future__ import annotations

import argparse
import struct
from pathlib import Path

BLOCK = {b"DXT1": 8, b"DXT3": 16, b"DXT5": 16, b"ATI2": 16, b"BC4U": 8, b"BC5U": 16}
DX10 = {71: 8, 72: 8, 74: 16, 75: 16, 77: 16, 78: 16, 80: 8, 83: 16, 95: 16, 98: 16, 99: 16}


def smaller(b: bytes, most: int = 2048) -> bytes | None:
    """The file with its copies over `most` taken off; None where it has none, or no smaller copy inside."""
    if b[:4] != b"DDS ":
        raise ValueError("not a DDS file")
    high, wide = struct.unpack_from("<II", b, 12)
    copies, four = struct.unpack_from("<I", b, 28)[0], b[84:88]
    head = 148 if four == b"DX10" else 128
    size = DX10.get(struct.unpack_from("<I", b, 128)[0]) if four == b"DX10" else BLOCK.get(four)
    if size is None:
        raise ValueError(f"a texture format this does not read: {four!r}")
    at = head
    while max(high, wide) > most and copies > 1:
        at += max(1, (wide + 3) // 4) * max(1, (high + 3) // 4) * size
        high, wide, copies = max(1, high // 2), max(1, wide // 2), copies - 1
    if at == head:
        return None
    h = bytearray(b[:head])
    struct.pack_into("<II", h, 12, high, wide)
    struct.pack_into("<I", h, 20, max(1, (wide + 3) // 4) * max(1, (high + 3) // 4) * size)
    struct.pack_into("<I", h, 28, copies)
    return bytes(h) + b[at:]


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder", type=Path)
    a.add_argument("--most", type=int, default=2048)
    a.add_argument("--write", action="store_true")
    q = a.parse_args(argv)
    was = now = n = 0
    for f in sorted(q.folder.rglob("*.dds")):
        b = f.read_bytes()
        s = smaller(b, q.most)
        was, now, n = was + len(b), now + len(s or b), n + bool(s)
        if s and q.write:
            tmp = f.with_suffix(".tmp")
            tmp.write_bytes(s)
            tmp.replace(f)
    print(f"{n} files over {q.most}: {was / 2**20:.0f} MB to {now / 2**20:.0f} MB" + ("" if q.write else " (nothing written)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
