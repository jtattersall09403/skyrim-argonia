"""Skyrim's settlements measured for living towns (decision 0034; docs/research/skyrim/living-towns.md): per settlement
location (LCTN keyword LocTypeCity, LocTypeTown or LocTypeSettlement), its child locations by type, its people (NPCs
placed in its cells) by job faction, its relationships (RELA) between its own people by rank, its interiors with an
acoustic space and a music type, and the lights, books, sound markers, idle markers, furniture and load doors placed
in its cells; and Skyrim's world-interaction (WI) and freeform quests. Numbers only; nothing of the game's is written
(decision 0003). Reads Skyrim.esm ($ARGONIA_GAME_ROOT/Data or ~/games/skyrimse/Data) in one pass, about 13 s.

    python -m tools.places townstudy [--out newworld/sources/life/skyrim_towns.json]
"""
import argparse
import json
import os
import struct
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "life" / "skyrim_towns.json"


def subs(b):
    out, i, big = [], 0, None
    while i + 6 <= len(b):
        sig = b[i:i + 4]; size = struct.unpack_from("<H", b, i + 4)[0]; i += 6
        if sig == b"XXXX":
            big = struct.unpack_from("<I", b, i)[0]; i += size; continue
        if big is not None:
            size, big = big, None
        out.append((sig, b[i:i + size])); i += size
    return out


def z(b): return b.split(b"\0", 1)[0].decode("latin1")
def u32(b, o=0): return struct.unpack_from("<I", b, o)[0]



def measure(blob: bytes) -> dict:

    rec = defaultdict(dict)   # sig -> fid -> subs dict(list)
    cells = {}                 # fid -> dict
    refs = []                  # (cell fid, sig, base, data)
    KEEP = {b"LCTN", b"KYWD", b"NPC_", b"FACT", b"RELA", b"QUST", b"SOUN", b"LIGH", b"BOOK", b"IDLM", b"ASPC", b"MUSC",
            b"FURN", b"STAT", b"MSTT", b"ACTI", b"WRLD", b"CELL", b"REFR", b"ACHR", b"SCEN", b"DIAL"}


    def walk(i, end, cell):
        while i < end:
            sig = blob[i:i + 4]; size = u32(blob, i + 4)
            if sig == b"GRUP":
                gtype = struct.unpack_from("<i", blob, i + 12)[0]
                label = u32(blob, i + 8)
                walk(i + 24, i + size, label if gtype in (6, 8, 9) else cell)
                i += size; continue
            flags, fid = struct.unpack_from("<II", blob, i + 8)
            if sig in KEEP:
                b = blob[i + 24:i + 24 + size]
                if flags & 0x40000:
                    b = zlib.decompress(b[4:])
                s = subs(b)
                if sig == b"CELL":
                    d = dict(s)
                    cells[fid] = {"edid": z(d.get(b"EDID", b"")), "loc": u32(d[b"XLCN"]) if b"XLCN" in d else None,
                                  "aspc": u32(d[b"XCAS"]) if b"XCAS" in d else None,
                                  "music": u32(d[b"XCMO"]) if b"XCMO" in d else None,
                                  "interior": bool(u32(d[b"DATA"][:1] + b"\0\0\0") & 1) if b"DATA" in d else False}
                elif sig in (b"REFR", b"ACHR"):
                    d = dict(s)
                    if b"NAME" in d:
                        refs.append((cell, sig, u32(d[b"NAME"]), b"XTEL" in d))
                else:
                    rec[sig][fid] = s
            i += 24 + size


    walk(u32(blob, 4) + 24, len(blob), None)
    edid = {}
    for sig, m in rec.items():
        for fid, s in m.items():
            for k, v in s:
                if k == b"EDID":
                    edid[fid] = z(v); break
    base_sig = {fid: sig for sig, m in rec.items() for fid in m}

    # locations
    loc_parent, loc_kw = {}, {}
    for fid, s in rec[b"LCTN"].items():
        d = dict(s)
        loc_parent[fid] = u32(d[b"PNAM"]) if b"PNAM" in d else None
        kw = []
        for k, v in s:
            if k == b"KWDA":
                kw = [edid.get(u32(v, j), hex(u32(v, j))) for j in range(0, len(v), 4)]
        loc_kw[fid] = kw

    SETTLE = {"LocTypeCity", "LocTypeTown", "LocTypeSettlement"}


    def settlement(loc):
        seen = 0
        while loc and seen < 12:
            if any(k in SETTLE for k in loc_kw.get(loc, [])):
                return loc
            loc = loc_parent.get(loc); seen += 1
        return None


    S = defaultdict(lambda: {"kind": None, "children": Counter(), "people": set(), "jobs": Counter(), "rela": Counter(),
                             "aspc": 0, "music": 0, "interiors": 0, "lights": 0, "books": 0, "sounds": 0, "idles": 0,
                             "furn": 0, "doors": 0})
    for loc, kws in loc_kw.items():
        if any(k in SETTLE for k in kws):
            S[loc]["kind"] = [k for k in kws if k in SETTLE]
    for loc in loc_kw:
        st = settlement(loc_parent.get(loc))
        if st and loc != st:
            for k in loc_kw[loc]:
                if k.startswith("LocType"):
                    S[st]["children"][k] += 1

    cell_set = {}
    for cfid, c in cells.items():
        st = settlement(c["loc"]) if c["loc"] else None
        if st:
            cell_set[cfid] = st
            if c["interior"]:
                S[st]["interiors"] += 1
                S[st]["aspc"] += c["aspc"] is not None
                S[st]["music"] += c["music"] is not None

    npc_set = {}
    sound_bases = Counter()
    for cfid, sig, base, tel in refs:
        st = cell_set.get(cfid)
        if not st:
            continue
        bs = base_sig.get(base)
        if sig == b"ACHR" and bs == b"NPC_":
            npc_set[base] = st; S[st]["people"].add(base)
        elif bs == b"LIGH": S[st]["lights"] += 1
        elif bs == b"BOOK": S[st]["books"] += 1
        elif bs == b"SOUN":
            S[st]["sounds"] += 1
            sound_bases[edid.get(base, hex(base))] += 1
        elif bs == b"IDLM": S[st]["idles"] += 1
        elif bs == b"FURN": S[st]["furn"] += 1
        if tel: S[st]["doors"] += 1

    for fid, s in rec[b"NPC_"].items():
        st = npc_set.get(fid)
        if not st:
            continue
        for k, v in s:
            if k == b"SNAM":
                f = edid.get(u32(v), "")
                if f.startswith("Job") or f in ("FavorJobsBeggarsFaction",) or "Bard" in f or "Fence" in f:
                    S[st]["jobs"][f] += 1

    RANK = ["Lover", "Ally", "Confidant", "Friend", "Acquaintance", "Rival", "Foe", "Enemy", "Archnemesis"]
    rela_total = Counter()
    for fid, s in rec[b"RELA"].items():
        d = dict(s)
        if b"DATA" not in d:
            continue
        p, c, r = struct.unpack_from("<IIH", d[b"DATA"])
        a = u32(d[b"DATA"], 12) if len(d[b"DATA"]) >= 16 else 0
        rk = RANK[r] if r < 9 else str(r)
        assoc = edid.get(a, "")
        rela_total[(rk, assoc)] += 1
        sp, sc = npc_set.get(p), npc_set.get(c)
        if sp and sp == sc:
            S[sp]["rela"][rk + ("/" + assoc if assoc else "")] += 1

    quests = sorted(edid[f] for f in rec[b"QUST"])
    qpre = Counter()
    for q in quests:
        for pre in ("WI", "Favor", "Freeform", "Dialogue", "MS", "BQ", "DB", "TG", "DA", "CW", "MG", "C0", "T0", "WE", "RelationshipMarriage"):
            if q.startswith(pre):
                qpre[pre] += 1; break

    out = {"settlements": {}, "rela_total": {f"{a}|{b}": n for (a, b), n in rela_total.most_common()},
           "quest_prefix": dict(qpre), "wi_quests": [q for q in quests if q.startswith("WI")],
           "sound_bases": dict(sound_bases.most_common(40)),
           "freeform": [q for q in quests if q.startswith("Freeform") or q.startswith("Favor")],
           "aspc": sorted(edid[f] for f in rec[b"ASPC"])[:400]}
    for st, v in S.items():
        if not v["kind"]:
            continue
        out["settlements"][edid.get(st, hex(st))] = {"kind": v["kind"], "people": len(v["people"]),
            "children": dict(v["children"]), "jobs": dict(v["jobs"]), "rela": dict(v["rela"]),
            "interiors": v["interiors"], "interiors_aspc": v["aspc"], "interiors_music": v["music"], "lights": v["lights"],
            "books": v["books"], "sound_markers": v["sounds"], "idle_markers": v["idles"], "furniture": v["furn"],
            "load_doors": v["doors"]}
    return out



def data_dir() -> Path:
    root = os.environ.get("ARGONIA_GAME_ROOT")
    return (Path(root) / "Data") if root else Path.home() / "games" / "skyrimse" / "Data"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="townstudy")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    out = measure((data_dir() / "Skyrim.esm").read_bytes())
    out.pop("aspc", None)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(f"{len(out['settlements'])} settlements -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
