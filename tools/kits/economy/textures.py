"""A kit's textures held to 2048 a side, as every wall, floor and roof texture of Skyrim's towns is (docs/design/
skyrim-asset-methods.md): the largest copy inside each bigger file is taken off and the next, already made and packed, is
the file. Nothing is encoded again, so a file costs its reading and writing. `night` makes the picture a window glows by.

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


def night(src: Path, out: Path, size: int = 512, colour=(1., .74, .40)) -> None:
    """What a leaded window shows lit from inside: its panes in candle colour, each as bright as it is clear, its lead black.
    512 a side, as Solitude's `SWindow01_g`; its lit panes there stand between 130 and 210 of 255."""
    import io

    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(src).convert("RGB").resize((size, size), Image.LANCZOS)
    soft = lambda r: np.asarray(im.filter(ImageFilter.GaussianBlur(r)), float).mean(2)
    clear = soft(size / 170)                               # the grime of a pane, not its grain
    clear = np.clip((clear - np.quantile(clear, .05)) / (np.ptp(np.quantile(clear, (.05, .95))) + 1e-6), 0, 1)
    lead = np.clip((soft(.7) / soft(size / 64) - .72) / .16, 0, 1)
    a = ((95 + 110 * clear) * lead)[..., None] * colour
    a = a.clip(0, 255).astype("u1")
    body, head, im, n = b"", b"", Image.fromarray(a), 0
    while True:
        b = io.BytesIO()
        im.save(b, "DDS", pixel_format="DXT1")
        head = head or b.getvalue()[:128]
        body, n = body + b.getvalue()[128:], n + 1
        if im.width == 1:
            break
        im = im.resize((im.width // 2,) * 2, Image.BOX)
    h = bytearray(head)
    struct.pack_into("<I", h, 8, 0x000A1007)                  # with its size and its smaller copies
    struct.pack_into("<I", h, 20, (size // 4) ** 2 * 8)
    struct.pack_into("<I", h, 28, n)
    struct.pack_into("<I", h, 108, 0x401008)
    out.write_bytes(bytes(h) + body)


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
