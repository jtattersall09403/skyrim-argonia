"""The guards each place has at a new game's start -> guards_at_start.json: {place: {guards, day, night, patrol, bases}}.

A guard of a city hangs on an enable parent, a marker for the side of the war that holds it: both sides' garrisons are
placed, one is off. A guard counts when that marker is on (followed through its own parents). People of a guard's faction
who are no guards (the Companions, a siege's soldiers, a visiting commander) have no Guard in their record's id."""
import collections
import json
import re
import struct
import zlib

from .analyse import build2, chain_ids, role
from .extract import ORDER, data_dir, subs
from .model import DB, e, ref, sd, u32
from .paths import work

NOT = re.compile("CWSiege|Caravan|Companion")


def markers(want: set) -> dict:
    """{ref: (off at the start, its own enable parent, opposite)} for each wanted ref, the last file's word."""
    got: dict = {}
    for plug in ORDER:
        blob = (data_dir() / plug).read_bytes()
        head = subs(blob[24:24 + u32(blob, 4)])
        masters = [b.split(b"\0")[0].decode() for s, b in head if s == "MAST"]

        def key(fid, masters=masters, plug=plug):
            i = fid >> 24
            return (masters[i] if i < len(masters) else plug, fid & 0xFFFFFF)
        todo = [(24 + u32(blob, 4), len(blob))]
        while todo:
            i, end = todo.pop()
            while i < end:
                sig, size = blob[i:i + 4], u32(blob, i + 4)
                if sig == b"GRUP":
                    if struct.unpack_from("<i", blob, i + 12)[0] or blob[i + 8:i + 12] in (b"CELL", b"WRLD"):
                        todo.append((i + 24, i + size))
                    i += size
                    continue
                flags, fid = struct.unpack_from("<II", blob, i + 8)
                if sig in (b"REFR", b"ACHR") and key(fid) in want:
                    b = blob[i + 24:i + 24 + size]
                    x = dict(subs(zlib.decompress(b[4:]) if flags & 0x40000 else b)).get("XESP")
                    got[key(fid)] = (bool(flags & 0x800), key(u32(x)) if x else None, bool(x and x[4] & 1))
                i += 24 + size
    return got


def main() -> None:
    rows = []
    for r in build2():
        ids = " ".join(chain_ids(r["npc"]))
        if r["person"] and r["place"] and not r["excl"] and role(r["npc"], r["base"]) in ("guard", "soldier") \
                and "Guard" in ids and not NOT.search(ids):
            d = DB["ACHR"][r["key"]]
            x = sd(d).get("XESP", [None])[0]
            rows.append((r, ref(d, x) if x else None, bool(x and x[4] & 1)))
    got: dict = {}
    asked: set = set()
    want = {p for _, p, _ in rows if p}
    while want:                                     # a marker may hang on another marker
        got.update(markers(want))
        asked |= want
        want = {p for _, p, _ in got.values() if p} - asked

    def on(parent, opposite) -> bool:
        if parent not in got:
            return parent is None
        off, up, opp = got[parent]
        return (not off and on(up, opp)) != opposite
    out: dict = collections.defaultdict(lambda: {"guards": 0, "day": 0, "night": 0, "patrol": 0, "bases": collections.Counter()})
    for r, parent, opposite in rows:
        if not on(parent, opposite):
            continue
        o, said = out[e(r["place"])], " ".join([r["npc"]["edid"] or "", *(e(p) or "" for p in r["npc"]["pkids"])])
        o["guards"] += 1
        o["night"] += "Night" in said
        o["day"] += "Day" in said and "Night" not in said
        o["patrol"] += "Patrol" in said.replace("CWPatrolAndGuard", "")
        o["bases"][r["npc"]["edid"]] += 1
    (work() / "guards_at_start.json").write_text(json.dumps(out, indent=1))
