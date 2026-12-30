"""One index of what a set of plugins places indoors, read once and kept on the machine (never in the tree).

    HEAVY_NEED_MB=6000 ~/.argonia/bin/heavy ~/.argonia/venv/bin/python -m tools.dungeon_measure.index [vanilla|mods]

Form ids are renumbered to one load order (the plugin's place in the set, then the record's own number), so a form of any
plugin is one integer. A later plugin's record replaces an earlier one's, as in the game. Kept for every interior cell:
its header, its refs, its actors and its walking mesh; for the outdoors only a count of each base per worldspace, and the
doors that lead inside."""
from __future__ import annotations

import pickle
import struct
import sys
from collections import Counter
from pathlib import Path

HOME = Path.home()
DATA = HOME / "games" / "skyrimse" / "Data"
MODS = HOME / ".argonia" / "stack" / "MO2" / "mods"
CACHE = HOME / ".argonia" / "cache" / "dungeon-measure"
VANILLA = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
WORLD_SIGS = {"CELL", "WRLD"}
SKIP = {"NAVI", "INFO", "DIAL", "LAND", "WTHR", "REGN", "IDLE", "TXST", "CLIM", "WATR", "SNDR", "SOUN", "MUST", "MUSC", "LSCR"}
DISABLED, DELETED, PERSISTENT, STARTS_DEAD = 0x800, 0x20, 0x400, 0x200


def zs(d: bytes | None) -> str | None:
    return d.split(b"\0", 1)[0].decode("cp1252", "replace") if d else None


def _wstr(b: bytes, i: int) -> tuple[str, int]:
    n = struct.unpack_from("<H", b, i)[0]
    return b[i + 2:i + 2 + n].decode("latin1"), i + 2 + n


def vmad(b: bytes | None, gid=lambda f: f) -> dict:
    """{script name in lower case: {property in lower case: value}}; a form is ('f', id, alias)."""
    if not b or len(b) < 6:
        return {}
    ver, fmt, count = struct.unpack_from("<hhH", b, 0)
    i, out = 6, {}

    def obj(i):
        fid, alias = (struct.unpack_from("<Ih", b, i) if fmt == 1 else struct.unpack_from("<hI", b, i + 2)[::-1])
        return ("f", gid(fid) if fid else 0, alias), i + 8

    def one(t, i):
        if t == 1:
            return obj(i)
        if t == 2:
            return _wstr(b, i)
        if t == 3:
            return struct.unpack_from("<i", b, i)[0], i + 4
        if t == 4:
            return round(struct.unpack_from("<f", b, i)[0], 4), i + 4
        if t == 5:
            return bool(b[i]), i + 1
        raise ValueError(f"property type {t}")
    for _ in range(count):
        name, i = _wstr(b, i)
        if ver >= 4:
            i += 1
        n = struct.unpack_from("<H", b, i)[0]
        i += 2
        props = {}
        for _ in range(n):
            p, i = _wstr(b, i)
            t = b[i]
            i += 2 if ver >= 4 else 1
            if t > 10:
                k = struct.unpack_from("<I", b, i)[0]
                i += 4
                v = []
                for _ in range(k):
                    x, i = one(t - 10, i)
                    v.append(x)
            else:
                v, i = one(t, i)
            props[p.lower()] = v
        out[name.lower()] = props
    return out


def ref_row(rec, gid) -> dict | None:
    """What this measuring asks of a placed thing or person; only the fields it has."""
    pos = rec.sub("DATA")
    base = rec.sub("NAME")
    if not base or not pos or len(pos) < 24:
        return None
    r = {"id": gid(rec.formid), "base": gid(struct.unpack_from("<I", base)[0]), "sig": rec.sig,
         "pos": struct.unpack_from("<3f", pos), "rot": struct.unpack_from("<3f", pos, 12)}
    if rec.flags & DISABLED:
        r["off"] = True
    if rec.sig == "ACHR" and rec.flags & STARTS_DEAD:
        r["dead"] = True
    if rec.flags & PERSISTENT:
        r["persistent"] = True
    for sig, d in rec.subs:
        n = len(d)
        if sig == "EDID":
            r["edid"] = zs(d)
        elif sig == "VMAD":
            r["vmad"] = vmad(d, gid)
        elif sig == "XSCL":
            r["scale"] = struct.unpack("<f", d)[0]
        elif sig == "XLKR":
            a = struct.unpack_from("<I", d)[0]
            kw, to = (a, struct.unpack_from("<I", d, 4)[0]) if n >= 8 else (0, a)
            r.setdefault("links", []).append((gid(kw) if kw else 0, gid(to)))
        elif sig == "XESP":
            r["enable"] = (gid(struct.unpack_from("<I", d)[0]), d[4] if n > 4 else 0)
        elif sig == "XAPR":
            r.setdefault("act", []).append((gid(struct.unpack_from("<I", d)[0]), round(struct.unpack_from("<f", d, 4)[0], 2) if n >= 8 else 0))
        elif sig == "XLOC":
            key = struct.unpack_from("<I", d, 4)[0] if n >= 8 else 0
            r["lock"] = (d[0], gid(key) if key else 0)
        elif sig == "XTEL":
            r["door"] = (gid(struct.unpack_from("<I", d)[0]), struct.unpack_from("<3f", d, 4))
        elif sig == "XPRM":
            r["prim"] = (struct.unpack_from("<3f", d), struct.unpack_from("<I", d, 28)[0] if n >= 32 else 0)
        elif sig == "XLRT":
            r["lrt"] = [gid(x) for x in struct.unpack(f"<{n // 4}I", d[:n // 4 * 4])]
        elif sig == "XLRM":
            r.setdefault("rooms", []).append(gid(struct.unpack_from("<I", d)[0]))
        elif sig == "XLCM":
            r["lvlmod"] = struct.unpack_from("<i", d)[0]
        elif sig == "XRDS":
            r["radius"] = struct.unpack_from("<f", d)[0]
        elif sig == "XEZN":
            r["ez"] = gid(struct.unpack_from("<I", d)[0])
        elif sig == "XPOD" and n >= 8:
            r["portal"] = tuple(gid(x) if x else 0 for x in struct.unpack_from("<2I", d))
        elif sig == "XRGD":
            r["ragdoll"] = True
        elif sig == "XNDP":
            r["navdoor"] = True
    return r


def base_row(rec, gid, table=()) -> dict:
    """A base record: its names, model and scripts, and its other subrecords as they stand (read where they are asked)."""
    b = {"sig": rec.sig, "flags": rec.flags, "edid": zs(rec.sub("EDID")), "name": rec.name, "vmad": vmad(rec.sub("VMAD"), gid),
         "table": table, "subs": [(s, d) for s, d in rec.subs if s not in ("EDID", "VMAD", "FULL", "MODT", "OBND")]}
    m = rec.sub("MODL")
    if m and rec.sig not in ("ARMO",):
        b["model"] = zs(m)
    o = rec.sub("OBND")
    if o and len(o) == 12:
        b["obnd"] = struct.unpack("<6h", o)
    return b


def build(paths: list[Path], order: list[str]) -> dict:
    """The index of `paths` in load order `order` (every plugin and every master, by name)."""
    from tools.argonia_world import esm
    from tools.navmesh import nvnm
    low = {n.lower(): i for i, n in enumerate(order)}
    ix = {"order": order, "bases": {}, "cells": {}, "refs": {}, "navs": {}, "out": Counter(), "outdoors": {}, "ref_cell": {},
          "worlds": {}, "gone": set()}
    for path in paths:
        p = esm.Plugin.stream(path)
        table = [low[m.lower()] for m in p.masters] + [low[path.name.lower()]]
        me = len(p.masters)

        def gid(f: int, table=table, me=me) -> int:
            return (table[min(f >> 24, me)] << 24) | (f & 0xFFFFFF)
        for rec in p.records():
            s = rec.sig
            if s in SKIP or s == "TES4":
                continue
            g = gid(rec.formid)
            cell = next((gid(lbl) for t, lbl in reversed(rec.parents) if t in (6, 8, 9)), None)
            world = next((gid(lbl) for t, lbl in rec.parents if t == 1), None)
            if rec.flags & DELETED:
                ix["gone"].add(g)
                if cell in ix["refs"]:
                    ix["refs"][cell].pop(g, None)
                continue
            if s in ("REFR", "ACHR", "PHZD", "PGRE", "PMIS", "PARW", "PBAR", "PBEA", "PCON", "PFLA"):
                if world is not None:
                    base = rec.sub("NAME")
                    if base:
                        ix["out"][(gid(struct.unpack_from("<I", base)[0]), world)] += 1
                    r = ref_row(rec, gid) if rec.sub("XTEL") or rec.sub("VMAD") or rec.sub("XAPR") or rec.sub("XPRM") or s == "ACHR" else None
                    if r:
                        r["world"], r["cell"] = world, cell
                        ix["outdoors"][g] = r
                    continue
                r = ref_row(rec, gid)
                if r:
                    old = ix["ref_cell"].get(g)
                    if old is not None and old != cell:
                        ix["refs"][old].pop(g, None)
                    ix["refs"].setdefault(cell, {})[g] = r
                    ix["ref_cell"][g] = cell
            elif s == "CELL":
                if world is not None:
                    continue
                ix["cells"][g] = {"edid": zs(rec.sub("EDID")), "name": rec.name, "subs": [(a, d) for a, d in rec.subs if a not in ("EDID", "FULL")],
                                  "lctn": gid(struct.unpack("<I", rec.sub("XLCN"))[0]) if rec.sub("XLCN") else None, "from": p.name}
            elif s == "NAVM":
                if world is not None or not rec.sub("NVNM"):
                    continue
                n = nvnm.decode(rec.sub("NVNM"))
                ix["navs"].setdefault(cell, {})[g] = {
                    "v": n.verts, "t": n.tris["v"].astype("i4"), "e": n.tris["e"].astype("i4"), "f": n.tris["flags"],
                    "links": [(int(a), gid(int(b)), int(c)) for a, b, c in n.links],
                    "doors": [(int(a), gid(int(c))) for a, _, c in n.doors]}
            elif s == "WRLD":
                ix["worlds"][g] = {"edid": zs(rec.sub("EDID")), "name": rec.name}
            else:
                ix["bases"][g] = base_row(rec, gid, table)
        print(path.name, "read:", len(ix["bases"]), "bases,", len(ix["cells"]), "cells", flush=True)
    return ix


def mod_plugins() -> list[Path]:
    """Every plugin of the NewWorld profile's mods, lowest priority first, found under its mod folder."""
    prof = MODS.parent / "profiles" / "NewWorld" / "modlist.txt"
    mods = [ln[1:].strip() for ln in prof.read_text(errors="replace").splitlines() if ln.startswith("+")]
    out = []
    for m in reversed(mods):
        for root in (MODS / m, HOME / "games" / "skyrimse" / "newworld-assets" / m):
            if root.is_dir():
                out += sorted(f for f in root.iterdir() if f.suffix.lower() in (".esm", ".esp", ".esl"))
    return out


PLACED = ["Black Marsh.esm", "Black Marsh North.esp", "Valenwood.esp", "XanmeerResources.esp", "CCAyliedRuinsResources.esp", "DepthsOfSkyrim.esp",
          "King of the Murkmire.esp", "evgSIRENROOT.esm", "Here There Be Monsters.esp", "Here There Be Monsters - Curse of Cipactli.esp",
          "VendesMorrowindSolstheimDungeons.esp", "SolsthDungeonPack.esp", "Dwarfsphere.esp", "CavesofMorrowind.esp", "moonpath.esp",
          "Wyrmstooth.esp", "Nyhus.esp", "Journey to Baan Malur.esp"]          # the profile's plugins with dungeons of their own, or pieces for them


def found() -> dict[str, Path]:
    """Plugin name in lower case -> its file: the mod folders of the profile, the assets kept apart, then the game's Data folder."""
    out = {f.name.lower(): f for f in DATA.iterdir() if f.suffix.lower() in (".esm", ".esp", ".esl")}
    out.update({f.name.lower(): f for f in (HOME / "games" / "skyrimse" / "newworld-assets").glob("*/*.es[mpl]")})
    out.update({f.name.lower(): f for f in mod_plugins()})
    return out


def masters(p: Path) -> list[str]:
    from tools.argonia_world import esm
    return esm.Plugin.stream(p, set()).masters


def load(which: str = "vanilla") -> dict:
    with (CACHE / f"{which}.pkl").open("rb") as f:
        return pickle.load(f)


def main(which: str = "vanilla") -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    if which == "vanilla":
        ix = build([DATA / n for n in VANILLA], VANILLA)
        with (CACHE / "vanilla.pkl").open("wb") as f:
            pickle.dump(ix, f, 4)
        return
    have, order = found(), list(VANILLA)

    def add(n: str) -> None:
        if n.lower() in (o.lower() for o in order):
            return
        if n.lower() not in have:
            print("not held:", n)
            return
        for m in masters(have[n.lower()]):
            add(m)
        order.append(have[n.lower()].name)
    for n in PLACED:
        add(n)
    print(order)
    ix = build([have[n.lower()] for n in order], order)
    with (CACHE / "mods.pkl").open("wb") as f:
        pickle.dump(ix, f, 4)


if __name__ == "__main__":
    main(*sys.argv[1:])
