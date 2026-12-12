"""Every power and lesser power we author sits in the voice slot (EquipType Voice, 025BEE), as Skyrim.esm's own do.

A power in a hand slot is cast by a click of that hand (walk fault jal-veesa F060: the travel power opened its box on
a left click with fists raised). Three ways a power of ours is made, each read here:
  - the world file's built records (the nwverify dump's "powers": edid, formkey, type, equip),
  - Argonia.esp's Spriggit YAML (plugin/Argonia/Spells, our own records, "_Argonia.esp" in the file name),
  - the C# that writes the other plugins (tools/ArgoniaPlugin/*.cs): a `new Spell` of type Power or LesserPower
    whose statement block does not set the voice slot.
verify.py's start group shows all three as rows; each failure names the record and where it is written.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

VOICE = "025BEE:Skyrim.esm"
REPO = Path(__file__).resolve().parents[2]
POWER_TYPES = ("Power", "LesserPower")


def copied_ids(formids: Path = REPO / "newworld/sources/world_formids.json") -> set[int]:
    """The world file's ids given to copies of another plugin's records ("copy:<source>", ForeignCopy.cs)."""
    if not formids.is_file():
        return set()
    ids = json.loads(formids.read_text(encoding="utf-8")).get("ids", {})
    return {int(i, 16) for block in ids.values() for n, i in block.items() if n.startswith("copy:")}


def off_voice(powers: list[dict], copies: set[int] | None = None) -> list[str]:
    """The built powers we author not in the voice slot, each as `edid (formkey): <type> in <slot>`.

    A copy of another plugin's power (a creature's power carried with it, Dawnguard's spriggan heal) keeps its
    author's slot, as every carried record behaves as its author made it; Skyrim.esm's own creature powers sit in
    hand slots too."""
    copies = copied_ids() if copies is None else copies
    return [f"{p.get('edid')} ({p.get('formkey')}): {p.get('type')} in {p.get('equip') or 'no slot'}"
            for p in powers or [] if p.get("type") in POWER_TYPES and p.get("equip") != VOICE
            and int(str(p.get("formkey", "0:")).split(":")[0] or "0", 16) not in copies]


def yaml_off_voice(spells_dir: Path = REPO / "plugin/Argonia/Spells") -> list[str]:
    """Our own Argonia.esp powers (YAML) not in the voice slot, each as `<file>: <type> in <slot>`."""
    out = []
    for f in sorted(spells_dir.glob("*_Argonia.esp.yaml")):
        t = f.read_text(encoding="utf-8")
        ty = re.search(r"^Type: (\w+)", t, re.M)
        if not ty or ty.group(1) not in POWER_TYPES:
            continue
        eq = re.search(r"^EquipmentType: (\S+)", t, re.M)
        if not eq or eq.group(1) != VOICE:
            out.append(f"{f.name}: {ty.group(1)} in {eq.group(1) if eq else 'no slot'}")
    return out


def source_off_voice(src: Path = REPO / "tools/ArgoniaPlugin") -> list[str]:
    """The C# power constructions whose block never sets the voice slot, each as `<file>:<line>`.

    A block runs from a `new Spell(` to the next `.Add(` of a spell (`Spells.Add(`); it passes when it sets the
    EquipmentType to Magic.VoiceSlot (VoiceSlot inside Magic.cs) or the literal voice id."""
    ok = re.compile(r"EquipmentType\.SetTo\((?:Magic\.)?VoiceSlot\)|025BEE:Skyrim\.esm")
    out = []
    for f in sorted(src.glob("*.cs")):
        text = f.read_text(encoding="utf-8")
        for m in re.finditer(r"new Spell\(", text):
            end = text.find("Spells.Add(", m.end())
            block = text[m.start(): end if end > 0 else len(text)]
            if not re.search(r"SpellType\.(?:Power|LesserPower)\b", block):
                continue
            if not ok.search(block):
                out.append(f"{f.relative_to(REPO).as_posix()}:{text.count(chr(10), 0, m.start()) + 1}")
    return out


def rows(powers: list[dict]) -> list[tuple]:
    """verify.py's rows: (requirement, value, ok, detail)."""
    built, yml, src = off_voice(powers), yaml_off_voice(), source_off_voice()
    return [
        ("every power of the world file sits in the voice slot (025BEE), as Skyrim's", f"{len(powers or [])} powers",
         not built, "; ".join(built)),
        ("every power of Argonia.esp's YAML sits in the voice slot", f"{len(yml)} off", not yml, "; ".join(yml)),
        ("every power the plugin tool writes sets the voice slot", f"{len(src)} off", not src, "; ".join(src)),
    ]
