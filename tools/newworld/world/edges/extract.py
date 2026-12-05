"""Stream Skyrim.esm (and Update.esm / Tropical Skyrim.esp overrides of refs) into a compact pickle.
    python -m tools.newworld.world.edges.extract <plugin> <out.pkl>"""
import pickle
import struct
import sys
import zlib

BASES = {b"STAT", b"TREE", b"FLOR", b"MSTT", b"DOOR", b"FURN", b"CONT", b"LIGH", b"ACTI", b"MISC", b"SCOL", b"GRAS"}


def subs(body):
    out, i, big = [], 0, None
    while i + 6 <= len(body):
        s = body[i:i + 4]
        n = struct.unpack_from("<H", body, i + 4)[0]
        if s == b"XXXX":
            big = struct.unpack_from("<I", body, i + 6)[0]
            i += 6 + n
            continue
        if big is not None:
            n, big = big, None
        out.append((s, body[i + 6:i + 6 + n]))
        i += 6 + n
    return out


def z(b):
    return b.split(b"\0")[0].decode("cp1252", "replace") if b else ""


def run(path, out):
    data = open(path, "rb").read()
    hs = struct.unpack_from("<I", data, 4)[0]
    masters = [z(d) for s, d in subs(data[24:24 + hs]) if s == b"MAST"]
    nm = len(masters)

    def g(v):  # normalise to a Skyrim.esm-relative id when from master 0, else tag
        return v if (v >> 24) == 0 else (v | 0x40000000 if (v >> 24) >= nm else v)
    bases, ltex, cells, refs, lands, worlds = {}, {}, {}, [], {}, {}
    st = []  # stack of (end, gtype, label)
    off, end = 24 + hs, len(data)
    while off < end:
        while st and off >= st[-1][0]:
            st.pop()
        sig = data[off:off + 4]
        size = struct.unpack_from("<I", data, off + 4)[0]
        if sig == b"GRUP":
            label = struct.unpack_from("<I", data, off + 8)[0]
            gt = struct.unpack_from("<i", data, off + 12)[0]
            if gt == 0 and data[off + 8:off + 12] not in BASES | {b"WRLD", b"CELL", b"LTEX"}:
                off += size
                continue
            st.append((off + size, gt, label))
            off += 24
            continue
        flags, fid = struct.unpack_from("<II", data, off + 8)
        body = data[off + 24:off + 24 + size]
        off += 24 + size
        if flags & 0x20:
            continue
        if sig in BASES or sig in (b"LTEX", b"WRLD", b"CELL", b"REFR", b"LAND"):
            if flags & 0x40000:
                body = zlib.decompress(body[4:])
        else:
            continue
        ss = subs(body)
        d = dict(ss)
        fid = g(fid)
        world = next((lb for e, t, lb in reversed(st) if t == 1), None)
        cell = next((lb for e, t, lb in reversed(st) if t in (6, 8, 9)), None)
        if sig in BASES:
            bases[fid] = (sig.decode(), z(d.get(b"EDID")), z(d.get(b"MODL")))
        elif sig == b"LTEX":
            ltex[fid] = (z(d.get(b"EDID")), sum(1 for a, _ in ss if a == b"GNAM"))
        elif sig == b"WRLD":
            worlds[fid] = z(d.get(b"EDID"))
        elif sig == b"CELL":
            xy = struct.unpack_from("<ii", d[b"XCLC"]) if b"XCLC" in d else None
            cells[fid] = (world, xy, z(d.get(b"EDID")))
        elif sig == b"REFR":
            if flags & 0x800 or b"DATA" not in d or b"NAME" not in d:
                continue
            x, y, zz, rx, ry, rz = struct.unpack_from("<6f", d[b"DATA"])
            sc = struct.unpack_from("<f", d[b"XSCL"])[0] if b"XSCL" in d else 1.0
            tel = g(struct.unpack_from("<I", d[b"XTEL"])[0]) if b"XTEL" in d else 0
            refs.append((fid, g(struct.unpack_from("<I", d[b"NAME"])[0]), x, y, zz, rz, sc, cell, world, tel))
        elif sig == b"LAND":
            quads = {}
            cq = None
            for a, b in ss:
                if a == b"BTXT":
                    quads.setdefault(b[4], {"layers": []})["base"] = g(struct.unpack_from("<I", b)[0])
                elif a == b"ATXT":
                    cq = b[4]
                    quads.setdefault(cq, {"layers": []})["layers"].append([g(struct.unpack_from("<I", b)[0]), {}])
                elif a == b"VTXT" and cq is not None:
                    quads[cq]["layers"][-1][1] = {struct.unpack_from("<H", b, i)[0]: struct.unpack_from("<f", b, i + 4)[0]
                                                 for i in range(0, len(b), 8)}
            lands[cell] = (quads, d.get(b"VCLR"))
    pickle.dump({"bases": bases, "ltex": ltex, "cells": cells, "refs": refs, "lands": lands, "worlds": worlds,
                 "masters": masters}, open(out, "wb"))
    print(path, len(bases), len(cells), len(refs), len(lands))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2])
