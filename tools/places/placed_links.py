"""Every placed thing that a list or a script of ours names is persistent, read from the written plugins.

A reference the game must find while its cell is not loaded carries the persistent record flag (0x400), as each of
the ones Skyrim.esm's own form lists name does. A script that takes such a reference out of a form list
(FormList.GetAt) when it lacks the flag crashes the game: on 2026-12-26 the settings page read the world's map
markers so, and every new game crashed.

    python3 -m tools.places.placed_links <world.esm> <plugin.esp>...   in load order; each fault, the count; exit 1 on one

A fault: a reference in a cell's persistent group without the flag, or in its temporary group with it; an entry of a form
list that is a placed reference whose last record in these files lacks the flag. Seconds, the 514 MB world file
included; run on every set of game files before it is made, whatever checks are off (places_deploy.sh, fast_places.sh).
"""
from __future__ import annotations

import mmap
import struct
import sys
import zlib
from pathlib import Path

PERSISTENT, COMPRESSED, DELETED = 0x400, 0x40000, 0x20
PLACED = {b"REFR", b"ACHR", b"PGRE", b"PHZD", b"PMIS", b"PARW", b"PBAR", b"PBEA", b"PCON", b"PFLA"}
GROUP_PERSISTENT, GROUP_TEMPORARY = 8, 9


def _subs(d: bytes):
    i, big = 0, None
    while i + 6 <= len(d):
        sig, n = d[i:i + 4], struct.unpack_from("<H", d, i + 4)[0]
        i += 6
        if sig == b"XXXX":
            big = struct.unpack_from("<I", d, i)[0]
        else:
            n, big = (n if big is None else big), None
            yield sig, d[i:i + n]
        i += n


def read(path: Path):
    """(placed: (file, id) -> (flags, in the persistent group), lists: [(name, [(file, id)])]) of one plugin."""
    placed, lists = {}, []
    with open(path, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as b:
        head, end = struct.Struct("<4sIII"), len(b)
        i = 24 + struct.unpack_from("<I", b, 4)[0]
        files = [v.split(b"\0")[0].decode("latin1").lower() for s, v in _subs(b[24:i]) if s == b"MAST"] + [path.name.lower()]

        def key(fid: int):
            return files[min(fid >> 24, len(files) - 1)], fid & 0xFFFFFF
        kind = None
        while i < end:
            sig, size, a, c = head.unpack_from(b, i)
            if sig == b"GRUP":
                kind = c
                i += 24
                continue
            if sig in PLACED:
                placed[key(c)] = (a, kind == GROUP_PERSISTENT)
            elif sig == b"FLST":
                d = b[i + 24:i + 24 + size]
                subs = list(_subs(zlib.decompress(d[4:]) if a & COMPRESSED else d))
                name = next((v.split(b"\0")[0].decode("latin1") for s, v in subs if s == b"EDID"), f"{c:08X}")
                lists.append((name, [key(struct.unpack("<I", v)[0]) for s, v in subs if s == b"LNAM"]))
            i += 24 + size
    return placed, lists


def faults(paths: list[Path]) -> tuple[int, int, list[str]]:
    """(placed references read, form list entries that are placed references, faults)."""
    last, named, out, n = {}, [], [], 0
    for p in map(Path, paths):
        placed, lists = read(p)
        n += len(placed)
        for k, (flags, group) in placed.items():
            last[k] = (p.name, flags, group)
        named += [(p.name, name, k) for name, ks in lists for k in ks]
    # the last record of each reference is the one the game reads: a later plugin's override cures an earlier file's
    wrong: dict[tuple[str, bool], list[str]] = {}
    for k, (by, flags, group) in last.items():
        if not flags & DELETED and bool(flags & PERSISTENT) != group:
            wrong.setdefault((by, group), []).append(f"{k[1]:06X}:{k[0]}")
    for (by, group), ks in wrong.items():
        out.append(f"{by}: {len(ks)} references in " + ("a persistent group without the persistent flag"
                   if group else "a temporary group with the persistent flag") + ": " + ", ".join(ks[:5]))
    refs = 0
    for by, name, k in named:
        if k in last:
            refs += 1
            if not last[k][1] & PERSISTENT:
                out.append(f"{by}: form list {name} names {k[1]:06X}:{k[0]}, a placed reference that is not persistent")
    return n, refs, out


def main(argv: list[str]) -> int:
    n, refs, out = faults([Path(p) for p in argv])
    for f in out[:40]:
        print("FAIL " + f)
    print(f"placed links: {n} placed references, {refs} named by form lists, {len(out)} faults")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
