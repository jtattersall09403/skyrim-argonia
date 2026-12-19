"""What of a written plugin each deploy check reads, as digests: the key of `borders`, `vmad` and `seq`
(infra/gpu-box/places_deploy.sh), so a change to a record none of them reads (a reference moved, a person's package)
leaves their result standing.

    python3 -m tools.places.plugin_parts <borders|vmad|seq> <plugin>...   one line a plugin: its digest, its name

What each reads, from its code:
- borders (tools/ArgoniaPlugin/NewWorldBorders.cs): the worldspaces, the regions (their borders), every exterior
  cell (the regions it lists), and each reference whose base is a marker the game moves a player to (Skyrim.esm's
  XMarkerHeading 0x34, COCMarkerHeading 0x32, MapMarker 0x10): its base, flags and place;
- vmad (tools/newworld/world/vmad.py): the masters, every record's type by its form id, every script record (VMAD);
- seq (tools/ArgoniaPlugin/Seq.cs): the quests (their flags and editor ids).
Each digest reads the records' bytes as written (decompressed where compressed), never the file's other bytes."""
from __future__ import annotations

import hashlib
import struct
import sys
import zlib
from pathlib import Path

MARKERS = {0x34, 0x32, 0x10}


def _subs(body: bytes) -> list[tuple[bytes, bytes]]:
    out, i, big = [], 0, None
    while i + 6 <= len(body):
        sig = body[i:i + 4]
        size = struct.unpack_from("<H", body, i + 4)[0]
        i += 6
        if sig == b"XXXX":
            big = struct.unpack_from("<I", body, i)[0]
            i += size
            continue
        if big is not None:
            size, big = big, None
        out.append((sig, body[i:i + size]))
        i += size
    return out


def parts(path: Path, kind: str) -> str:
    blob = Path(path).read_bytes()
    hsize = struct.unpack_from("<I", blob, 4)[0]
    masters = [v.split(b"\0")[0] for s, v in _subs(blob[24:24 + hsize]) if s == b"MAST"]
    skyrim = masters.index(b"Skyrim.esm") if b"Skyrim.esm" in masters else -1
    h = hashlib.sha256(kind.encode() + b"\0" + b"\0".join(masters))
    types = hashlib.sha256()

    def body(i: int, fl: int, size: int) -> bytes:
        b = blob[i + 24:i + 24 + size]
        if fl & 0x40000:
            try:
                return zlib.decompress(b[4:])
            except zlib.error:
                return b
        return b

    def walk(i: int, end: int, exterior: bool) -> None:
        while i < end:
            sig = blob[i:i + 4]
            size = struct.unpack_from("<I", blob, i + 4)[0]
            if sig == b"GRUP":
                gtype = struct.unpack_from("<i", blob, i + 12)[0]
                # a world's children (1), its blocks (4, 5) and their cells are exterior; an interior block (2, 3) not
                walk(i + 24, i + size, exterior if gtype in (6, 8, 9, 10) else gtype in (1, 4, 5))
                i += size
                continue
            fl, fid = struct.unpack_from("<II", blob, i + 8)
            head = sig + struct.pack("<II", fl, fid)
            if kind == "vmad":
                types.update(head[:4] + struct.pack("<I", fid))
                if fl & 0x40000 or b"VMAD" in blob[i + 24:i + 24 + size]:
                    d = dict(_subs(body(i, fl, size)))
                    if b"VMAD" in d:
                        h.update(head + d[b"VMAD"])
            elif kind == "seq":
                if sig == b"QUST":
                    h.update(head + body(i, fl, size))
            elif kind == "borders":
                if sig in (b"WRLD", b"REGN") or (sig == b"CELL" and exterior):
                    h.update(head + body(i, fl, size))
                elif sig == b"REFR" and exterior:
                    d = dict(_subs(body(i, fl, size)))
                    base = struct.unpack_from("<I", d.get(b"NAME", b"\0\0\0\0"))[0]
                    if base >> 24 == skyrim and base & 0xFFFFFF in MARKERS:
                        h.update(head + d.get(b"NAME", b"") + d.get(b"DATA", b""))
            i += 24 + size
    walk(24 + hsize, len(blob), False)
    if kind == "vmad":
        h.update(types.digest())
    return h.hexdigest()[:16]


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("borders", "vmad", "seq"):
        print(__doc__, file=sys.stderr)
        return 2
    for p in argv[1:]:
        print(f"{parts(Path(p), argv[0])} {Path(p).name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
