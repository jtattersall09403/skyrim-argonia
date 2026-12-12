"""Every band copy in the written world file is searchable as its source is and carries its loot.

The world writer copies each placed creature's or person's source record whole into the world file and then makes
its band copy (`ANW_Eco_<source>_<band>...`). This check reads the written file and holds each band copy, field by
field, to the source copy beside it: only the fields the band sets may differ (EDID; ACBS level, health offset and the
Unique, Essential, Protected and AutoCalc flags; the band ability in SPLO/SPCT; for a person given a kit, CNTO, COCT,
DOFT and the template's Inventory flag; for a calm kind made unaggressive, AIDT's aggression and the template's AI Data flag). It fails a copy that is a ghost, invulnerable or summonable, carries a
script, or has nothing to drop: no item, no death item, no outfit and no inventory template.

    python -m tools.newworld.ecology.loot_check [--esm PATH]

Exit 1 on a fault."""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ESM = REPO / "out/newworld/plugin/ArgoniaNewWorld.esm"
BAND_FIELDS = {"EDID", "ACBS", "SPLO", "SPCT", "DNAM"}   # DNAM: the band's health
KIT_FIELDS = {"CNTO", "COCT", "DOFT"}
ACBS_BAND = 0x2 | 0x10 | 0x20 | 0x800 | 0x4000   # Essential, AutoCalc, Unique, Protected, Summonable: the band clears
ACBS_BAD = {0x4000: "summonable", 0x20000000: "ghost", 0x80000000: "invulnerable"}
TPL_INVENTORY = 0x100
TPL_AIDATA = 0x10


def calmed(f: dict, src: dict) -> bool:
    """A benign or defensive kind's copy made unaggressive (NewWorld.cs): its AIDT is its source's but for the
    aggression byte, set to 0 (Unaggressive), and its aggro ring: off (a calm kind), or, for shy prey, EncDeer's
    (Cowardly, the ring on at warn 0, warn-or-attack 0, attack 1500)."""
    import struct
    a, s = (f.get("AIDT") or [b""])[0], (src.get("AIDT") or [b""])[0]
    if not (len(a) == len(s) > 0 and a[0] == 0):
        return False
    a, s = a.ljust(20, b"\0"), s.ljust(20, b"\0")
    ring = (a[6], *struct.unpack_from("<3I", a, 8))
    if a[1:6] + a[7:8] + a[20:] == s[1:6] + s[7:8] + s[20:] and (ring == (s[6], *struct.unpack_from("<3I", s, 8))
                                                                  or a[6] == 0):
        return True
    shy = a[1] == 0 and ring == (1, 0, 0, 1500)
    return shy and a[2:6] + a[7:8] + a[20:] == s[2:6] + s[7:8] + s[20:]


def fields(r) -> dict:
    out: dict = {}
    for s, b in r.subs:
        out.setdefault(s, []).append(b)
    return out


def _kw(f: dict) -> list[int]:
    b = b"".join(f.get("KWDA") or [])
    return list(struct.unpack(f"<{len(b) // 4}I", b))


def shown_names() -> dict[str, str]:
    """Each renamed kind's record editor ids -> the name its copies show: the `shown_name` of the kind's row in
    newworld/sources/ecology/bindings.json, the table the ecology stage writes the name from."""
    import json
    kinds = json.loads((REPO / "newworld/sources/ecology/bindings.json").read_text())["kinds"]
    return {r.split(":", 1)[1]: k["shown_name"] for k in kinds.values() if k.get("shown_name") for r in k["records"]}


def check(npcs: dict, band_keywords: set[int] = frozenset(), shown: dict[str, str] | None = None) -> tuple[list, int]:
    """npcs: editor id -> subrecord dict; band_keywords: the keywords a band adds (the alarm calls' predator marks,
    NewWorldAlarm.Mark); shown: a renamed kind's source editor id fragment -> the name its copies must carry (FULL is
    the one field that then must differ from the source, and equal that name). -> (faults, band copies checked)."""
    shown = shown or {}
    faults, n = [], 0
    for ed, f in sorted(npcs.items()):
        if not ed.startswith("ANW_Eco_"):
            continue
        n += 1
        base = ed[len("ANW_Eco_"):]
        src = next((npcs[k] for k in (base.rsplit("_D", 1)[0],) if k in npcs), None)
        if src is None:
            faults.append(f"{ed}: no source copy {base.rsplit('_D', 1)[0]} in the file")
            continue
        kit = "DOFT" in f and f.get("DOFT") != src.get("DOFT")
        calm = calmed(f, src)
        kws = [x for x in _kw(f) if x not in band_keywords] == [x for x in _kw(src) if x not in band_keywords]
        srcname = base.rsplit("_D", 1)[0]
        new = next((v for e, v in shown.items() if e in srcname), None)
        if new is not None and f.get("FULL") != [new.encode() + b"\0"]:
            faults.append(f"{ed}: FULL is not the kind's shown name {new!r}")
        for k in set(f) | set(src):
            if k == "FULL" and new is not None:
                continue
            if k in ("KWDA", "KSIZ") and kws:
                continue
            if k in BAND_FIELDS or (kit and k in KIT_FIELDS) or (calm and k == "AIDT") or f.get(k) == src.get(k):
                continue
            faults.append(f"{ed}: {k} differs from its source")
        a, s = f["ACBS"][0], src["ACBS"][0]
        fa, fs = struct.unpack_from("<I", a)[0], struct.unpack_from("<I", s)[0]
        if (fa ^ fs) & ~ACBS_BAND:
            faults.append(f"{ed}: ACBS flags {fa:08x} differ from its source's {fs:08x} beyond the band's")
        for bit, why in ACBS_BAD.items():
            if fa & bit:
                faults.append(f"{ed}: {why}")
        ta, ts = struct.unpack_from("<H", a, 18)[0], struct.unpack_from("<H", s, 18)[0]
        if (ta ^ ts) & ~((TPL_INVENTORY if kit else 0) | (TPL_AIDATA if calm and not ta & TPL_AIDATA else 0)):
            faults.append(f"{ed}: template flags {ta:04x} differ from its source's {ts:04x}")
        if "VMAD" in f and "VMAD" not in src:
            faults.append(f"{ed}: carries a script its source does not")
        if not (f.get("CNTO") or f.get("INAM") or f.get("DOFT") or (ta & TPL_INVENTORY and f.get("TPLT"))):
            if src.get("CNTO") or src.get("INAM") or src.get("DOFT"):
                faults.append(f"{ed}: drops nothing, though its source does")
    return faults, n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="tools.newworld.ecology.loot_check")
    ap.add_argument("--esm", default=str(ESM))
    a = ap.parse_args(argv)
    from tools.argonia_world.esm import Plugin
    p = Plugin.read(a.esm, {"NPC_", "KYWD"})
    npcs = {r.edid: fields(r) for r in p.records("NPC_") if r.edid}
    band = {r.formid for r in p.records("KYWD") if (r.edid or "").startswith("ANW_AlarmPredator")}
    faults, n = check(npcs, band, shown_names())
    print(f"loot check: {n} band copies, {len(faults)} faults")
    for x in faults[:30]:
        print("  " + x)
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
