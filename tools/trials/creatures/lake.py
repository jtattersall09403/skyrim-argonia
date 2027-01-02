"""The lake's trials: how far off each of Lake Ulaish's beasts notices a swimmer, and which of them fight each other.

    python3 tools/trials/creatures/lake.py <out folder>     ARGT_Lake.esp and Scripts/*.pex

Each trial is a quest that's started by hand (startquest), puts the world's own D4 creatures in the water round the player, and
writes what they do in the Papyrus log."""
from __future__ import annotations

import sys
from pathlib import Path

from make import plugin, prop

W = "ArgoniaNewWorld.esm:"
KINDS = {"small-crocodile": W + "020591", "bull-crocodile": W + "020593", "leviathan": W + "0207B9", "giant-leech": W + "020026",
         "slaughterfish": W + "020A04"}
LEVI_FACTION = W + "020784"                # the world file's copy of King of the Murkmire's 000932: that plugin is never active
FAR = [45, 35, 30, 25, 20, 17, 13, 9]


def quests() -> list[dict]:
    out = []
    for i, (tag, kind, deep) in enumerate((("leviathan-still", "leviathan", -350.0), ("bull-still", "bull-crocodile", -350.0),
                                           ("small-still", "small-crocodile", -350.0), ("leviathan-swim", "leviathan", -350.0),
                                           ("bull-swim", "bull-crocodile", -350.0), ("leviathan-deep", "leviathan", -900.0),
                                           ("bull-deep", "bull-crocodile", -900.0))):
        out.append({"id": f"{0x800 + i:X}", "edid": "ARGT_" + "".join(x.title() for x in tag.split("-")), "script": "ARGT_Notice",
                    "props": [prop("Kind", "object", KINDS[kind]), prop("Tag", "string", tag), prop("Metres", "floats", FAR), prop("Deep", "float", deep),
                              prop("Seconds", "float", 20.0)]})
    names = list(KINDS)
    pairs = [("leviathan", "bull-crocodile"), ("leviathan", "slaughterfish"), ("leviathan", "leviathan"), ("bull-crocodile", "small-crocodile"),
             ("bull-crocodile", "slaughterfish"), ("bull-crocodile", "giant-leech"), ("leviathan", "giant-leech")]
    out.append({"id": "810", "edid": "ARGT_Feud", "script": "ARGT_Feud", "props": [
        prop("Kinds", "objects", list(KINDS.values())), prop("Tags", "strings", names), prop("PairA", "ints", [names.index(a) for a, _ in pairs]),
        prop("PairB", "ints", [names.index(b) for _, b in pairs]), prop("TakenOff", "object", LEVI_FACTION),
        prop("TakenOffFrom", "int", names.index("leviathan")), prop("Seconds", "float", 40.0)]})
    return out


if __name__ == "__main__":
    plugin("ARGT_Lake.esp", {"quests": quests()}, Path(sys.argv[1]))
