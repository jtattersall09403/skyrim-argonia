"""The scripts a built plugin puts on its records, read straight from the file: what a new game would give each script
instance. Against a save's stored values (tools/savecarry/papyrus.py) it shows what an update cannot reach by itself.

    python3 -m tools.savecarry.vmad PLUGIN.esp [XXXXXX]
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path


def records(path: Path):
    """(type, form id as written, flags, [(subrecord, data)]) of every record in file order."""
    b = Path(path).read_bytes()
    stack, o, end = [], 0, len(b)
    while True:
        while o >= end:
            if not stack:
                return
            o, end = stack.pop()
        typ, size = b[o:o + 4], struct.unpack_from("<I", b, o + 4)[0]
        if typ == b"GRUP":
            stack.append((o + size, end))
            o, end = o + 24, o + size
            continue
        flags, fid = struct.unpack_from("<II", b, o + 8)
        data = b[o + 24:o + 24 + size]
        o += 24 + size
        yield typ.decode("latin1"), fid, flags, _lazy(data, flags)


class _lazy:
    def __init__(self, data: bytes, flags: int):
        self.data, self.flags = data, flags

    def __iter__(self):
        d = zlib.decompress(self.data[4:]) if self.flags & 0x40000 else self.data
        o, big = 0, None
        while o < len(d):
            t, n = d[o:o + 4].decode("latin1"), struct.unpack_from("<H", d, o + 4)[0]
            o += 6
            if t == "XXXX":
                big = struct.unpack_from("<I", d, o)[0]
                o += n
                continue
            n, big = (big, None) if big is not None else (n, None)
            yield t, d[o:o + n]
            o += n


def _reader(d: bytes, form):
    o = 0

    def take(f):
        nonlocal o
        v = struct.unpack_from("<" + f, d, o)
        o += struct.calcsize("<" + f)
        return v[0] if len(v) == 1 else v

    def ws():
        nonlocal o
        n = take("H")
        o += n
        return d[o - n:o].decode("utf-8", "replace")

    def obj(fmt):
        if fmt == 2:
            _u, alias, fid = take("HhI")
        else:
            fid, alias, _u = take("IhH")
        return (form(fid), alias) if fid else None

    def scripts(fmt, n):
        out = {}
        for _ in range(n):
            name = ws()
            take("B")
            props = {}
            for _ in range(take("H")):
                p, t, _st = ws(), take("B"), take("B")
                one = {1: lambda: obj(fmt), 2: ws, 3: lambda: take("i"), 4: lambda: take("f"), 5: lambda: bool(take("B"))}
                props[p] = one[t]() if t < 10 else [one[t - 10]() for _ in range(take("I"))]
            out[name] = props
        return out

    return take, ws, obj, scripts, lambda: o


def scripts_of(typ: str, d: bytes, form) -> dict[int, dict[str, dict]]:
    """{alias id, or -1 for the record itself: {script: {property: value}}} of one VMAD; a form is ((plugin, id),
    alias id or -1)."""
    take, ws, obj, scripts, at = _reader(d, form)
    _v, fmt = take("hh")
    out = {-1: scripts(fmt, take("H"))}
    if typ == "QUST" and at() < len(d):
        take("B")
        n = take("H")
        ws()
        for _ in range(n):
            take("HHIB")
            ws()
            ws()
        for _ in range(take("H")):
            _form, alias = obj(fmt) or (None, -1)
            _v, f2 = take("hh")
            out[alias] = scripts(f2, take("H"))
    return out


def plugin(path: Path, kinds: set[str] | None = None) -> dict[tuple[str, int], dict]:
    """{(plugin, id): {"type", "edid", "scripts", "aliases"}} of every record holding a script, and every quest:
    `aliases` its {alias id: (name, forced reference or None)}."""
    path, masters, out = Path(path), [], {}

    def form(fid):
        return (masters[fid >> 24] if fid >> 24 < len(masters) else path.name, fid & 0xFFFFFF)

    for typ, fid, _flags, subs in records(path):
        if typ == "TES4":
            masters = [d[:-1].decode() for t, d in subs if t == "MAST"]
            continue
        if kinds and typ not in kinds or typ != "QUST" and b"VMAD" not in subs.data and not _flags & 0x40000:
            continue
        r = {"type": typ, "edid": "", "scripts": {}, "aliases": {}}
        cur = None
        for t, d in subs:
            if t == "EDID":
                r["edid"] = d[:-1].decode("latin1")
            elif t == "VMAD":
                r["scripts"] = scripts_of(typ, d, form)
            elif t in ("ALST", "ALLS"):
                cur = struct.unpack("<I", d)[0]
                r["aliases"][cur] = ["", None]
            elif cur is not None and t == "ALID":
                r["aliases"][cur][0] = d[:-1].decode("latin1")
            elif cur is not None and t == "ALFR":
                r["aliases"][cur][1] = form(struct.unpack("<I", d)[0])
        if r["scripts"] or typ == "QUST":
            out[form(fid)] = r
    return out


if __name__ == "__main__":
    for key, rec in plugin(Path(sys.argv[1])).items():
        if len(sys.argv) < 3 or key[1] == int(sys.argv[2], 16):
            print(key[0], f"{key[1]:06X}", rec["type"], rec["edid"], rec["scripts"])
