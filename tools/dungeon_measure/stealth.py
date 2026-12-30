"""Section 8: the detection settings, the movement speeds and the noise traps, read from the records."""
from __future__ import annotations

import re
import struct
from collections import Counter

from tools.dungeon_measure import index, sites

SETTING = re.compile(r"^[fiu](Sneak|Detect|PlayerDetect|SoundLevel|Combat(Search|Stealth|Detection|Sneak|DamageBonusSneak)|DamageSneak|SkillUsageSneak|TargetSearch|SpellCastingDetection|ObjectWeightPickupDetection)")
EXE = index.HOME / "games" / "skyrimse" / "SkyrimSE.exe"
MOVES = ("NPC_Default_MT", "NPC_1HM_MT", "NPC_Bow_MT", "NPC_BowDrawn_MT", "NPC_Sneaking_MT", "NPC_Sprinting_MT", "AIControlledNPC_Sprinting_MT", "FalmerDefault_MT",
         "Falmer_Default_MT", "DraugrDefault_MT", "SpiderDefault_MT", "ChaurusDefault_MT", "Wolf_Default_MT")
SPED = ("left walk", "left run", "right walk", "right run", "forward walk", "forward run", "back walk", "back run")
NOISE = ("TrapBoneAlarmVertical", "TrapBoneAlarmHorizontal")


def value(e: str, d: bytes):
    return round(struct.unpack("<f", d)[0], 4) if e[0] == "f" else struct.unpack("<i", d[:4])[0]


def records() -> dict:
    """Settings with every plugin that writes them, last wins; movement types; speed multipliers of the player and guards."""
    from tools.argonia_world import esm
    got: dict = {"settings": {}, "moves": {}, "speed": {}, "guards": Counter()}
    for n in index.VANILLA:
        for r in esm.Plugin.stream(index.DATA / n).records():
            if r.sig not in ("GMST", "MOVT", "NPC_"):
                continue
            e = index.zs(r.sub("EDID")) or ""
            if r.sig == "GMST" and (SETTING.search(e) or e.startswith("fMove")):
                got["settings"].setdefault(e, []).append((n, value(e, r.sub("DATA"))))
            elif r.sig == "MOVT" and e in MOVES:
                got["moves"][e] = (n, dict(zip(SPED, (round(x, 1) for x in struct.unpack_from("<8f", r.sub("SPED"))))))
            elif r.sig == "NPC_":
                s = struct.unpack_from("<H", r.sub("ACBS"), 14)[0]
                if e == "Player":
                    got["speed"]["player"] = s
                elif (r.name or "").endswith("Guard"):
                    got["guards"][s] += 1
    return got


def exe_only(have: set[str]) -> list[str]:
    """Setting names that stand as plain text in the game's program and in no record: their values are not readable here."""
    t = {m.decode() for m in re.findall(rb"[fiu][A-Z][A-Za-z0-9_]{5,60}(?=\0)", EXE.read_bytes())}
    return sorted(x for x in t if SETTING.search(x) and x not in have)


def noise(ix: dict) -> tuple[dict, dict]:
    """The bone alarms of each interior, and of each outdoor world."""
    ids = {g: b["edid"] for g, b in ix["bases"].items() if b.get("edid") in NOISE}
    where = {}
    of = {c: (n, k) for n, (k, cs) in sites.dungeons(ix).items() for c in cs}
    for c, rs in ix["refs"].items():
        n = Counter(ids[r["base"]] for r in rs.values() if r["base"] in ids)
        if n and c in ix["cells"] and sites.is_real(ix["cells"][c]):
            where[c] = (n, of.get(c))
    out = Counter()
    for (b, w), n in ix["out"].items():
        if b in ids:
            out[(ix["worlds"].get(w) or {}).get("edid")] += n
    return where, out
