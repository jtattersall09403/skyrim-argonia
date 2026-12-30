"""Every base, reference, cell and water type of the game's plugins as small tables, read once, for the water study.

    python -m tools.water.census            writes out/water/<plugin>.{bases,cells,watr,snd}.jsonl and <plugin>.refs.npz

A reference's row: form id, base's key, cell, x y z, turn, scale. All of them are kept, not water's alone: what stands round
a waterfall (its rocks, sounds, lights and mist) is found by place, never by guessing names."""
from __future__ import annotations

import argparse
import json
import struct
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from tools.argonia_world import esm

DATA = Path.home() / "games" / "skyrimse" / "Data"
OUT = Path(__file__).resolve().parents[2] / "out" / "water"
GAME = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
BASES = {"ACTI", "MSTT", "STAT", "FURN", "LIGH", "SOUN", "TXST", "HAZD", "ADDN", "TREE", "FLOR", "DOOR", "CONT", "MISC", "TACT", "ASPC",
         "EXPL", "PROJ", "GRAS", "SCRL", "IDLM", "SNDR", "SOPM", "SCOL"}
SKIP_NAV = {"NAVM", "LAND", "INFO", "DIAL", "NPC_", "PACK", "QUST"}


def key(p: esm.Plugin, d: bytes | None, off: int = 0) -> str | None:
    if not d or len(d) < off + 4:
        return None
    v = struct.unpack_from("<I", d, off)[0]
    return p.form_key(v) if v else None


def read(path: Path, out: Path) -> dict:
    p = esm.Plugin.stream(path)
    name = path.name
    bases, cells, watr, snd = [], [], [], []
    ids, base_of, cell_of, pos, extra = [], [], [], [], []
    seen: dict[str, int] = {}
    world = None
    worlds: dict[int, str] = {}
    for r in p.records():
        s = r.sig
        if s in SKIP_NAV:
            continue
        if s == "WRLD":
            worlds[r.formid] = r.edid or r.key
            d = r.sub("DNAM")
            watr.append({"what": "world", "id": r.key, "edid": r.edid, "water": key(p, r.sub("NAM2")), "far_water": key(p, r.sub("NAM3")),
                         "land_water_height": struct.unpack("<2f", d[:8]) if d and len(d) >= 8 else None})
        elif s == "CELL":
            w = next((lab for g, lab in r.parents if g == 1), None)
            d = r.sub("DATA") or b"\0"
            xy, h = r.sub("XCLC"), r.sub("XCLW")
            cells.append({"id": r.key, "edid": r.edid, "world": worlds.get(w) if w else None, "flags": int.from_bytes(d[:2], "little"),
                          "xy": list(struct.unpack_from("<2i", xy)) if xy else None, "h": struct.unpack("<f", h)[0] if h else None,
                          "water": key(p, r.sub("XCWT")), "sound": key(p, r.sub("XCAS")), "music": key(p, r.sub("XCMO")),
                          "region_noise": r.zstr("XNAM"), "env": r.zstr("XWEM"), "image": key(p, r.sub("XCIM")),
                          "current": list(struct.unpack_from("<3f", r.sub("XWCU"))) if r.sub("XWCU") and len(r.sub("XWCU")) >= 12 else None})
        elif s == "REFR":
            d = r.sub("DATA")
            b = r.ref("NAME")
            if not d or not b or len(d) < 24:
                continue
            g = [lab for t, lab in r.parents if t in (6, 8, 9, 10)]
            sc = r.sub("XSCL")
            ids.append(r.formid)
            base_of.append(seen.setdefault(b, len(seen)))
            cell_of.append(g[-1] if g else 0)
            pos.append(struct.unpack_from("<6f", d) + (struct.unpack("<f", sc)[0] if sc else 1.0,))
            x = {k: v for k, v in (("water", key(p, r.sub("XWCN"))), ("parent", key(p, r.sub("XESP"))), ("emit", key(p, r.sub("XEMI"))),
                                   ("attach", key(p, r.sub("XATR"))), ("script", (r.sub("VMAD") or b"")[:0] or (len(r.sub("VMAD")) if r.sub("VMAD") else None)),
                                   ("vel", list(struct.unpack_from("<3f", r.sub("XWCU")))
                                    if r.sub("XWCU") and len(r.sub("XWCU")) >= 12 else None),
                                   ("radius", struct.unpack_from("<f", r.sub("XRDS"))[0] if r.sub("XRDS") else None),
                                   ("off", True if r.flags & 0x800 else None), ("edid", r.edid),
                                   ("full_lod", True if r.flags & 0x10000 else None),
                                   ("prim", list(struct.unpack_from("<3f", r.sub("XPRM"))) if r.sub("XPRM") else None)) if v is not None}
            if x:
                extra.append({"id": r.key, **x})
        elif s == "WATR":
            dn = r.sub("DNAM") or b""
            watr.append({"what": "watr", "id": r.key, "edid": r.edid, "opacity": (r.sub("ANAM") or b"\0")[0], "flags": (r.sub("FNAM") or b"\0")[0],
                         "material": key(p, r.sub("TNAM")), "sound": key(p, r.sub("SNAM")), "spell": key(p, r.sub("XNAM")), "image": key(p, r.sub("INAM")),
                         "damage": struct.unpack("<H", r.sub("DATA")[:2])[0] if r.sub("DATA") and len(r.sub("DATA")) >= 2 else 0,
                         "noise": [d.split(b"\0")[0].decode() for g, d in r.subs if g in ("NNAM", "NAM2", "NAM3", "NAM4", "NAM5") and len(d) > 4],
                         "flow": list(struct.unpack("<3f", r.sub("NAM0")[:12])) if r.sub("NAM0") and len(r.sub("NAM0")) >= 12 else None,
                         "turn": list(struct.unpack("<3f", r.sub("NAM1")[:12])) if r.sub("NAM1") and len(r.sub("NAM1")) >= 12 else None,
                         "dnam": [round(v, 5) for v in struct.unpack(f"<{len(dn) // 4}f", dn[:len(dn) // 4 * 4])],
                         "dnam_hex": dn.hex()})
        elif s in BASES:
            m = r.zstr("MODL")
            row = {"sig": s, "id": r.key, "edid": r.edid, "model": m.lower() if m else None, "flags": r.flags}
            for k, f in (("water", "WNAM"), ("sound", "SNAM"), ("sound2", "VNAM")):
                if (v := r.sub(f)) and len(v) == 4:
                    row[k] = key(p, v)
            if (v := r.sub("OBND")) and len(v) == 12:
                row["bounds"] = list(struct.unpack("<6h", v))
            if r.sub("VMAD"):
                v = r.sub("VMAD")
                n = struct.unpack_from("<H", v, 4)[0]
                row["scripts"] = n
                if n:
                    k = struct.unpack_from("<H", v, 6)[0]
                    row["script"] = v[8:8 + k].decode("cp1252", "replace")
            if s == "STAT" and (v := r.sub("MNAM")):
                row["far"] = [v[i:i + 260].split(b"\0")[0].decode("cp1252", "replace") for i in range(0, len(v), 260)]
            if s == "LIGH" and (v := r.sub("DATA")) and len(v) >= 28:
                row["light"] = {"radius": struct.unpack_from("<I", v, 4)[0], "rgb": list(v[8:11]), "flags": struct.unpack_from("<I", v, 12)[0],
                                "fade": struct.unpack("<f", r.sub("FNAM"))[0] if r.sub("FNAM") else None}
            if s in ("SOUN", "SNDR", "SOPM", "ASPC"):
                if s == "SOUN":
                    row["descr"] = key(p, r.sub("SDSC"))
                elif s == "SNDR":
                    row.update(out=key(p, r.sub("ONAM")), cat=key(p, r.sub("GNAM")), files=[f.split(b"\0")[0].decode("cp1252") for f in r.all("ANAM")],
                               loop=(r.sub("LNAM") or b"").hex(), bnam=(r.sub("BNAM") or b"").hex())
                elif s == "SOPM":
                    row.update(nam1=(r.sub("NAM1") or b"").hex(), anam=(r.sub("ANAM") or b"").hex(), mnam=(r.sub("MNAM") or b"").hex())
                snd.append(row)
            if s not in ("SNDR", "SOPM"):
                bases.append(row)
    out.mkdir(parents=True, exist_ok=True)
    for k, v in (("bases", bases), ("cells", cells), ("watr", watr), ("snd", snd), ("extra", extra)):
        (out / f"{name}.{k}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in v))
    np.savez(out / f"{name}.refs.npz", id=np.array(ids, "u4"), base=np.array(base_of, "i4"), cell=np.array(cell_of, "u4"),
             pos=np.array(pos, "f4").reshape(-1, 7), keys=np.array(list(seen), "U60"), masters=np.array(p.masters, "U60"))
    return {"plugin": name, "bases": len(bases), "refs": len(ids), "cells": len(cells)}


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("plugins", nargs="*", default=GAME)
    a.add_argument("--out", type=Path, default=OUT)
    q = a.parse_args()
    with ProcessPoolExecutor(2) as pool:
        for r in pool.map(read, [Path(x) if "/" in x else DATA / x for x in q.plugins], [q.out] * len(q.plugins)):
            print(json.dumps(r))


if __name__ == "__main__":
    main()
