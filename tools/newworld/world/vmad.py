"""Every script property of a plugin's records binds in the game: read back from the written file.

A record's scripts (its VMAD) name forms in their object properties. The game finds such a form through the plugin's
own master list only in the newer layout (VMAD version 5, object format 2: unused, alias, form id), the layout every
record a plugin of ours writes; a record copied whole from Skyrim.esm keeps Skyrim's old layout (version 4, object
format 1: form id, alias, unused), whose form ids the game reads as they stand, by load order. In Skyrim.esm itself
that is the same thing; in our plugin a form of ours or of a later master is then a form of whatever plugin stands at
that load index (a critter spawner of ours, 2026-12-07: "Property CritterTypes on script critterspawn ... cannot be
bound because 03021C9A is not the right type").

    python3 -m tools.newworld.world.vmad <plugin.esp|esm>...  every property's fault, and the count read; exit 1 on a fault

A fault: an object property in the old layout naming a form outside Skyrim.esm; a form whose file index is past the
plugin's masters; a form of the plugin's own that the plugin does not hold; a property whose expected record type
(EXPECT) the form is not.
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

EXPECT = {"CritterTypes": b"FLST"}   # what Skyrim's own scripts of these names take (critterspawn.psc: FormList)


def _subs(body: bytes):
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


def _wstr(b: bytes, i: int) -> tuple[str, int]:
    n = struct.unpack_from("<H", b, i)[0]
    return b[i + 2:i + 2 + n].decode("latin1"), i + 2 + n


def properties(vmad: bytes, bools: dict | None = None):
    """[(script, property, object format, form id)] of every object property (and object array member) of the scripts;
    with `bools`, every bool property's value is put there by (script, property)."""
    ver, fmt, count = struct.unpack_from("<hhH", vmad, 0)
    i, out = 6, []

    def obj(i):
        if fmt == 1:
            fid = struct.unpack_from("<I", vmad, i)[0]
        else:
            fid = struct.unpack_from("<I", vmad, i + 4)[0]
        return fid, i + 8
    for _ in range(count):
        name, i = _wstr(vmad, i)
        if ver >= 4:
            i += 1
        (n,) = struct.unpack_from("<H", vmad, i)
        i += 2
        for _ in range(n):
            prop, i = _wstr(vmad, i)
            typ = vmad[i]
            i += 2 if ver >= 4 else 1
            if typ == 1:
                fid, i = obj(i)
                out.append((name, prop, fmt, fid))
            elif typ == 2:
                _, i = _wstr(vmad, i)
            elif typ in (3, 4):
                i += 4
            elif typ == 5:
                if bools is not None:
                    bools[(name.lower(), prop)] = bool(vmad[i])
                i += 1
            elif typ in (11, 12, 13, 14, 15):
                (k,) = struct.unpack_from("<I", vmad, i)
                i += 4
                for _ in range(k):
                    if typ == 11:
                        fid, i = obj(i)
                        out.append((name, prop, fmt, fid))
                    elif typ == 12:
                        _, i = _wstr(vmad, i)
                    elif typ in (13, 14):
                        i += 4
                    else:
                        i += 1
            else:
                raise ValueError(f"script {name}: property {prop} of unknown type {typ}")
    return out


def read(path: Path) -> tuple[list[str], dict, list]:
    """(masters, own form id -> record type, [(record type, form id, editor id, vmad)])."""
    blob = Path(path).read_bytes()
    hsize = struct.unpack_from("<I", blob, 4)[0]
    masters = [v.split(b"\0")[0].decode("latin1") for s, v in _subs(blob[24:24 + hsize]) if s == b"MAST"]
    own, scripted = {}, []

    def walk(i, end):
        while i < end:
            sig = blob[i:i + 4]
            size = struct.unpack_from("<I", blob, i + 4)[0]
            if sig == b"GRUP":
                walk(i + 24, i + size)
                i += size
                continue
            fl, fid = struct.unpack_from("<II", blob, i + 8)
            if fid >> 24 == len(masters):
                own[fid & 0xFFFFFF] = sig
            body = blob[i + 24:i + 24 + size]
            if fl & 0x40000 or b"VMAD" in body:
                try:
                    b = zlib.decompress(body[4:]) if fl & 0x40000 else body
                    d = dict(_subs(b))
                except (zlib.error, struct.error):
                    d = {}
                if b"VMAD" in d:
                    scripted.append((sig, fid, d.get(b"EDID", b"").split(b"\0")[0].decode("latin1"), d[b"VMAD"]))
            i += 24 + size
    walk(24 + hsize, len(blob))
    return masters, own, scripted


def faults(path: Path) -> tuple[int, list[str]]:
    """(object properties read, their faults) of a written plugin."""
    masters, own, scripted = read(path)
    n, out = 0, []
    for sig, fid, edid, v in scripted:
        try:
            props = properties(v)
        except (ValueError, struct.error) as e:
            out.append(f"{edid or hex(fid)}: its scripts could not be read ({e})")
            continue
        for script, prop, fmt, f in props:
            n += 1
            idx, local = f >> 24, f & 0xFFFFFF
            where = f"{sig.decode()} {edid or hex(fid)} script {script} property {prop} -> {f:08X}"
            if f == 0:
                continue
            if fmt == 1 and idx != 0:
                out.append(f"{where}: the old layout (object format 1) names a form outside Skyrim.esm; the game reads it by load order")
            elif idx > len(masters):
                out.append(f"{where}: file index {idx:02X} past the plugin's {len(masters)} masters")
            elif idx == len(masters) and local not in own:
                out.append(f"{where}: no record of the plugin's own holds it")
            elif idx == len(masters) and prop in EXPECT and own[local] != EXPECT[prop]:
                out.append(f"{where}: a {own[local].decode()}, not the {EXPECT[prop].decode()} the property takes")
    return n, out


def rain_faults(path: Path) -> tuple[int, list[str]]:
    """(critter spawners read, those that start nothing in rain): every critterspawn activator of the plugin's own sets
    bSpawnInPrecipitation (NewWorld.cs RainSpawner); Skyrim's critterspawn holds its critters back in rain and snow
    without it."""
    masters, _, scripted = read(path)
    n, out = 0, []
    for sig, fid, edid, v in scripted:
        if sig != b"ACTI" or fid >> 24 != len(masters):
            continue
        bools: dict = {}
        try:
            properties(v, bools)
        except (ValueError, struct.error):
            continue
        scripts = {k[0] for k in bools} | {sc for sc, _, _, _ in properties(v)}
        spawn = sorted(sc for sc in scripts if sc.lower().startswith("critterspawn"))
        if not spawn:
            continue
        n += 1
        if not all(bools.get((sc.lower(), "bSpawnInPrecipitation")) for sc in spawn):
            out.append(f"{edid or hex(fid)}: a critter spawner of ours that starts nothing in rain (bSpawnInPrecipitation unset)")
    return n, out


def main(argv: list[str]) -> int:
    bad = 0
    for p in argv:
        n, f = faults(Path(p))
        print(f"{p}: {n} object properties read, {len(f)} faults")
        for x in f[:20]:
            print("  " + x)
        bad += len(f)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
