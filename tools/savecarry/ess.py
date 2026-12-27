"""Read a Skyrim SE save's header and plugin list, from a copy, never writing it.

    python3 -m tools.savecarry.ess SAVE.ess      name, level, location, race, the game date and the plugins it names

Layout as measured on the owner's own saves (2026-12-15, Autosave1 ... Seeks-Far, version 12): "TESV_SAVEGAME",
u32 header size, then version, save number, name, level, location, game date, race (u32 or u16-prefixed strings),
sex u16, two f32 experience, 8 bytes file time, screenshot width and height u32, compression u16 (2 is LZ4 block);
the header ends at 17 + header size. Then the screenshot (width * height * 4 bytes), u32 uncompressed and u32
compressed sizes and the LZ4 block, which opens with form version u8, plugin info size u32, plugin count u8 and the
plugin names, then u16 light-plugin count and their names.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path


def lz4_block(src: bytes, size: int) -> bytes:
    """An LZ4 block decoded (the format's own spec, lz4/doc/lz4_Block_format.md), stopping at `size` bytes out."""
    out = bytearray()
    i = 0
    while i < len(src) and len(out) < size:
        tok = src[i]
        i += 1
        n = tok >> 4
        if n == 15:
            while True:
                b = src[i]
                i += 1
                n += b
                if b != 255:
                    break
        out += src[i:i + n]
        i += n
        if i >= len(src) or len(out) >= size:
            break
        off = src[i] | src[i + 1] << 8
        i += 2
        m = tok & 15
        if m == 15:
            while True:
                b = src[i]
                i += 1
                m += b
                if b != 255:
                    break
        m += 4
        start = len(out) - off
        for k in range(m):   # byte by byte: a match may overlap what it copies
            out.append(out[start + k])
    return bytes(out[:size])


class _R:
    def __init__(self, b: bytes, o: int = 0):
        self.b, self.o = b, o

    def take(self, fmt: str):
        v = struct.unpack_from("<" + fmt, self.b, self.o)
        self.o += struct.calcsize("<" + fmt)
        return v[0] if len(v) == 1 else v

    def ws(self) -> str:
        n = self.take("H")
        s = self.b[self.o:self.o + n].decode("utf-8", "replace")
        self.o += n
        return s


def read(path: Path, plugins: bool = True) -> dict:
    b = Path(path).read_bytes()
    if b[:13] != b"TESV_SAVEGAME":
        raise ValueError(f"{path}: not a Skyrim save")
    r = _R(b, 13)
    hsize = r.take("I")
    h = {"version": r.take("I"), "save_number": r.take("I"), "name": r.ws(), "level": r.take("I"),
         "location": r.ws(), "game_date": r.ws(), "race": r.ws(), "sex": r.take("H")}
    h["xp"], h["xp_next"] = r.take("ff")
    r.take("Q")
    w, hgt = r.take("II")
    h["compression"] = r.take("H")
    if r.o != 17 + hsize:
        raise ValueError(f"{path}: header read {r.o - 17} bytes, the file says {hsize}")
    if not plugins:
        return h
    r.o += w * hgt * 4
    raw, packed = r.take("II")
    body = b[r.o:r.o + packed]
    if h["compression"] == 2:
        body = lz4_block(body, raw)
    elif h["compression"] != 0:
        raise ValueError(f"{path}: compression {h['compression']} not read")
    s = _R(body)
    h["form_version"] = s.take("B")
    s.take("I")
    h["plugins"] = [s.ws() for _ in range(s.take("B"))]
    h["light_plugins"] = [s.ws() for _ in range(s.take("H"))]
    return h



def changed_forms(path: Path) -> dict[str, set[int]]:
    """{plugin: local form ids} of every changed form the save holds (its change forms, by RefID through the form id
    array). Offsets in the file location table count from the screenshot's end, as measured: the change forms then
    read to globalDataTable3's offset exactly."""
    h = read(path)
    b = Path(path).read_bytes()
    hsize = struct.unpack_from("<I", b, 13)[0]
    r = _R(b, 17 + hsize)
    r.o -= 8 + 2   # back to the screenshot size fields
    w, hgt = struct.unpack_from("<II", b, r.o)
    pre = 17 + hsize + w * hgt * 4
    raw, packed = struct.unpack_from("<II", b, pre)
    body = b[pre + 8:pre + 8 + packed]
    if h["compression"] == 2:
        body = lz4_block(body, raw)
    s = _R(body)
    s.take("B")
    end = 5 + s.take("I")
    loc = struct.unpack_from("<10I", body, end)
    o = loc[0] - pre
    n = struct.unpack_from("<I", body, o)[0]
    fa = struct.unpack_from(f"<{n}I", body, o + 4)
    o, last = loc[4] - pre, loc[5] - pre
    names = h["plugins"]
    out: dict[str, set[int]] = {}
    for _ in range(loc[9]):
        ref = body[o:o + 3]
        typ = body[o + 7]
        o += 9
        sz = {0: "B", 1: "H", 2: "I"}[typ >> 6]
        l1, _l2 = struct.unpack_from("<" + sz * 2, body, o)
        o += 2 * struct.calcsize(sz) + l1
        v = ref[0] << 16 | ref[1] << 8 | ref[2]
        kind, idx = v >> 22, v & 0x3FFFFF
        fid = (fa[idx - 1] if idx else 0) if kind == 0 else idx if kind == 1 else 0xFF000000 | idx
        top = fid >> 24
        if top < len(names):
            out.setdefault(names[top], set()).add(fid & 0xFFFFFF)
    if o != last:
        raise ValueError(f"{path}: change forms read to {o}, the table says {last}")
    return out



if __name__ == "__main__":
    print(json.dumps(read(Path(sys.argv[1])), indent=1))
