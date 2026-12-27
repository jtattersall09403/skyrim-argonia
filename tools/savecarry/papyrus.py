"""The script values a save holds, read from a copy: each script instance on a record, with the value of every
variable and property the game stored for it. A running quest's properties are loaded from here, never again from the
plugin, so a value the plugin has changed since the save was made is still the old one in his game.

    python3 -m tools.savecarry.papyrus SAVE.ess [PLUGIN [XXXXXX]]    the instances on a plugin's records, or one's

Global data 1001 of the save, laid out as measured on the owner's saves (2026-12-27, form version 78): every table
read to its count and the array data read to its end. String indexes u32, ids u64.
"""
from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

from tools.savecarry import ess

SCALAR = {3: "i", 4: "f", 5: "I"}


class Save:
    """One save's body with its tables: `forms` the form id array, `plugins`, `changes` {form id: (type, version,
    flags, data)} on demand."""

    def __init__(self, path: Path):
        h = ess.read(path)
        b = Path(path).read_bytes()
        hsize = struct.unpack_from("<I", b, 13)[0]
        w, hgt = struct.unpack_from("<II", b, 17 + hsize - 10)
        self.pre = 17 + hsize + w * hgt * 4
        raw, packed = struct.unpack_from("<II", b, self.pre)
        body = b[self.pre + 8:self.pre + 8 + packed]
        self.body = ess.lz4_block(body, raw) if h["compression"] == 2 else body
        self.header = h
        self.plugins, self.light = h["plugins"], h["light_plugins"]
        end = 5 + struct.unpack_from("<I", self.body, 1)[0]
        self.loc = struct.unpack_from("<10I", self.body, end)
        o = self.loc[0] - self.pre
        n = struct.unpack_from("<I", self.body, o)[0]
        self.forms = struct.unpack_from(f"<{n}I", self.body, o + 4)
        o += 4 + 4 * n
        n = struct.unpack_from("<I", self.body, o)[0]
        self.worlds = struct.unpack_from(f"<{n}I", self.body, o + 4)

    def fid(self, ref: bytes) -> int:
        v = ref[0] << 16 | ref[1] << 8 | ref[2]
        kind, idx = v >> 22, v & 0x3FFFFF
        return ((self.forms[idx - 1] if idx else 0) if kind == 0 else idx if kind == 1 else 0xFF000000 | idx)

    def name(self, fid: int) -> tuple[str, int]:
        """(plugin, local id) of a form id of this save."""
        top = fid >> 24
        if top == 0xFE:
            i = fid >> 12 & 0xFFF
            return (self.light[i] if i < len(self.light) else "?", fid & 0xFFF)
        return (self.plugins[top] if top < len(self.plugins) else "(made in play)" if top == 0xFF else "?", fid & 0xFFFFFF)

    def tables(self, which: int):
        """(type, data offset, size) of each global data entry of table 1, 2 or 3."""
        o = self.loc[{1: 2, 2: 3, 3: 5}[which]] - self.pre
        n = self.loc[5 + which]
        for _ in range(n):
            t, size = struct.unpack_from("<II", self.body, o)
            yield t, o + 8, size
            o += 8 + size


def changes(save: Save):
    """(form id, type, change flags, version, data) of every change form. The type is the engine's own number: 0 a
    reference, 1 an actor's reference; the flags are the game's change flags of that type."""
    b = save.body
    o, last = save.loc[4] - save.pre, save.loc[5] - save.pre
    for _ in range(save.loc[9]):
        fid, flags, typ, ver = save.fid(b[o:o + 3]), struct.unpack_from("<I", b, o + 3)[0], b[o + 7], b[o + 8]
        o += 9
        sz = {0: "B", 1: "H", 2: "I"}[typ >> 6]
        l1, l2 = struct.unpack_from("<" + sz * 2, b, o)
        o += 2 * struct.calcsize(sz)
        data = b[o:o + l1]
        o += l1
        yield fid, typ & 0x3F, flags, ver, zlib.decompress(data) if l2 else data
    if o != last:
        raise ValueError(f"change forms read to {o}, the table says {last}")


def place(save: Save, flags: int, data: bytes) -> dict | None:
    """Where a moved reference's change form says it stands: its cell or worldspace, position and rotation. None when
    its flags hold no move."""
    if not flags & 0b110 or len(data) < 27:   # moved, or moved by havok
        return None
    v = struct.unpack_from("<6f", data, 3)
    return {"in": save.name(save.fid(data[:3])), "pos": [round(x, 1) for x in v[:3]], "rot": [round(x, 3) for x in v[3:]]}


def read(save: Save) -> list[dict]:
    """[{form, script, type, vars: {name: value}}]: arrays as lists, a form as "(plugin, id)", a script on a form as
    that form."""
    at = [(o, n) for k in (1, 2, 3) for t, o, n in save.tables(k) if t == 1001]
    if len(at) != 1:
        raise ValueError(f"{len(at)} script tables in the save")
    b, (o, size) = save.body, at[0]
    stop = o + size

    def take(f):
        nonlocal o
        v = struct.unpack_from("<" + f, b, o)
        o += struct.calcsize("<" + f)
        return v[0] if len(v) == 1 else v

    def ix():
        return strings[take("I")]

    take("H")
    n = take("I")
    strings = []
    for _ in range(n):
        k = take("H")
        strings.append(b[o:o + k].decode("utf-8", "replace"))
        o += k
    scripts = {}
    for _ in range(take("I")):
        nm, parent = ix(), ix()
        scripts[nm.lower()] = (parent.lower(), [(ix(), ix())[0] for _ in range(take("I"))])

    def members(nm):
        out, seen = [], set()
        nm = nm.lower()
        chain = []
        while nm in scripts and nm not in seen:
            seen.add(nm)
            chain.append(scripts[nm][1])
            nm = scripts[nm][0]
        for c in reversed(chain):
            out += c
        return out

    inst = {}
    for _ in range(take("I")):
        i, nm = take("Q"), ix()
        take("H")
        alias = take("h")
        ref = b[o:o + 3]
        o += 3
        take("B")
        inst[i] = {"form": save.fid(ref), "script": nm, "alias": alias, "vars": {}}
    refs = {}
    for _ in range(take("I")):
        i = take("Q")
        refs[i] = ix()
    arrays = {}
    for _ in range(take("I")):
        i, t = take("Q"), take("B")
        if t == 1:
            ix()
        arrays[i] = (take("I"), [])
    take("I")
    for _ in range(take("I")):
        take("IB")

    def var():
        t = take("B")
        if t == 0:
            take("I")
            return None
        if t == 1:
            nm = ix()
            i = take("Q")
            return ("ref", nm, i) if i else None
        if t == 2:
            return ix()
        if t in SCALAR:
            v = take(SCALAR[t])
            return bool(v) if t == 5 else v
        if t == 11:
            ix()
            return ("array", take("Q"))
        if 12 <= t <= 15:
            return ("array", take("Q"))
        raise ValueError(f"variable type {t} at {o:#x}")

    def data(k, into):
        nonlocal o
        for _ in range(k):
            i, fl = take("Q"), take("B")
            take("II")
            if fl & 4:
                take("I")
            vals = [var() for _ in range(take("I"))]
            if i in into and into is inst:
                names = members(inst[i]["script"])
                inst[i]["vars"] = dict(zip(names if len(names) == len(vals) else map(str, range(len(vals))), vals))

    data(len(inst), inst)
    data(len(refs), refs)
    for _ in range(len(arrays)):
        i = take("Q")
        arrays[i][1].extend(var() for _ in range(arrays[i][0]))
    if o > stop:
        raise ValueError("script table read past its end")

    def plain(v):
        if isinstance(v, tuple) and v[0] == "array":
            return [plain(x) for x in arrays[v[1]][1]] if v[1] in arrays else None
        if isinstance(v, tuple):
            x = inst.get(v[2])
            return (save.name(x["form"]), x["alias"]) if x else (v[1], v[2])
        return v

    for x in inst.values():
        x["vars"] = {k: plain(v) for k, v in x["vars"].items()}
    return list(inst.values())


if __name__ == "__main__":
    s = Save(Path(sys.argv[1]))
    for r in read(s):
        pl, i = s.name(r["form"])
        if len(sys.argv) > 2 and pl.lower() != sys.argv[2].lower():
            continue
        if len(sys.argv) > 3 and i != int(sys.argv[3], 16):
            continue
        print(f"{pl} {i:06X} {r['script']} " + json.dumps(r["vars"]))
