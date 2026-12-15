#!/usr/bin/env python3
"""File sums kept by each file's size, time and inode, so a file that did not change is not read again.

    sums.py manifest CACHE DIR [SUBDIR...]    "sha256  ./rel" for every file under DIR (or its named subdirs), sorted
                                              by name as bytes: what `find | sort -z | xargs sha256sum` prints

The cache is one JSON file; a file whose size, modification time (nanoseconds) and inode are as kept takes its kept
sum. A file rewritten in place with the same size, time and inode would be missed: no tool of ours writes so.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path


def sha(p: str) -> str:
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


class Kept:
    def __init__(self, cache: Path):
        self.cache, self.dirty = cache, False
        try:
            self.d = json.loads(cache.read_text())
        except (OSError, ValueError):
            self.d = {}

    def sum(self, p: str) -> str:
        st = os.stat(p)
        stamp = [st.st_size, st.st_mtime_ns, st.st_ino]
        real = os.path.realpath(p)
        got = self.d.get(real)
        if got and got[0] == stamp:
            return got[1]
        s = sha(p)
        self.d[real] = [stamp, s]
        self.dirty = True
        return s

    def save(self) -> None:
        if not self.dirty:
            return
        live = {k: v for k, v in self.d.items() if os.path.exists(k)}
        self.cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.cache.with_name(self.cache.name + f".{os.getpid()}")
        tmp.write_text(json.dumps(live))
        os.replace(tmp, self.cache)


def manifest(cache: Path, d: str, subs: list[str]) -> list[str]:
    kept = Kept(cache)
    rels = []
    for s in subs or ["."]:
        top = os.path.join(d, s)
        if os.path.isfile(top):
            rels.append("./" + s.removeprefix("./"))
        for root, _, files in os.walk(top):
            for f in files:
                rels.append("./" + os.path.relpath(os.path.join(root, f), d))
    out = [f"{kept.sum(os.path.join(d, r))}  {r}" for r in sorted(set(rels), key=lambda r: r.encode())]
    kept.save()
    return out


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) >= 3 and argv[0] == "manifest":
        if not os.path.isdir(argv[2]):
            return 1
        print("\n".join(manifest(Path(argv[1]), argv[2], argv[3:])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
