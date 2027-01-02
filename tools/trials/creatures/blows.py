"""The bosses' trials: how far each blow reaches with Precision's shapes on the flesh, and how often one blow lands.

    python tools/trials/creatures/blows.py <out folder>     ARGT_Blows.esp, Scripts/*.pex and Precision's two files

Each blow of each boss of newworld/sources/precision/bosses.json has a creature of its own that can do nothing else. A quest started by
hand puts the player in front of it at one distance after another and writes each swing and each hit in the Papyrus log. The blocks that
wait for records of ours are written here to this plugin's own copies of the body part data."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from make import plugin, prop

from tools.newworld import precision as P
from tools.newworld import precision_fit as F

NAME = "ARGT_Blows.esp"
VANILLA = ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm")
HOME = (-900.0, 600.0, 12.0)                            # the deck of ARG_Try01Lining, which stands 1,300 units clear
# one blow for each thing that a boss strikes with, and the bone whose place is written down
BLOWS = {
    "xalbok-wamasu": {"attackStart_Attack1": "Sabrecat_Head[jaw]", "attackStart_Attack2": "Sabrecat_Head[jaw]", "attackStart_AttackLeft1": "Sabrecat_LeftHand[LHnd]",
                      "attackStart_AttackLeft2": "Sabrecat_LeftHand[LHnd]", "attackStart_AttackRight1": "Sabrecat_LeftHand[LHnd]"},
    "spire-sunfed": {"attackStart_Attack1": "Sabrecat_Head[jaw]", "attackStart_AttackLeft1": "Sabrecat_LeftHand[LHnd]", "attackStart_ForwardPower": "Sabrecat_Head[jaw]"},
    "xalbok-slime": {"attackStart_Attack2": "Horker_Neck3", "attackStart_AttackLeft1": "Horker_Neck3", "attackStart_ForwardPowerShort": "Horker_Neck3"},
    "gemin-centipede": {"attackStart_Bite1": "NPC Head [Head]", "AttackStart_LeftChop": "NPC Head [Head]", "AttackStart_ComboChop": "NPC Head [Head]",
                        "AttackStartLungeBite": "NPC Head [Head]"},
    "root-kept-one": {"attackStartLeft": "NPC L Hand [RHnd]", "attackStartRight": "NPC R Hand [RHnd]", "AttackStartBackHand": "NPC L Hand [RHnd]",
                      "AttackStartLeftSprinting": "NPC L Hand [RHnd]"},
    **{f"hydra-{i}": {"attackStart_Bite1": "Leg_L[34]", "AttackStart_LeftChop": "Leg_L[04]", "AttackStart_RightChop": "Leg_R[34]" if i < 3 else "Leg_R[04]",
                      "AttackStart_ComboChop": "Leg_L[04]", "AttackStartLungeBite": "Leg_L[34]"} for i in (1, 2, 3)},
    "hydra-4": {"AttackStartLungeBite": "[body]"},
    "hydra-head": {"attackStart_Bite1": "NPC Head [Head]", "AttackStart_ComboChop": "NPC Head [Head]"},
}

# what each does over an area, watched from beyond the reach of its blows
WHOLE = {"root-kept-one": 420, "hydra-1": 800, "hydra-2": 800, "hydra-3": 800, "hydra-4": 500, "hydra-head": 560}


def trial() -> tuple[dict, dict[str, str]]:
    files = {n: str(F.where(n)) for n in VANILLA}
    beasts, quests, bodies, ids = [], [], {}, iter(range(0x820, 0xA00))
    by_boss: dict[str, list[dict]] = {}
    for boss, blows in BLOWS.items():
        row, who = F.named(boss)
        mod = row["actor"].split(":", 1)[1]
        files[mod] = str(F.archive(row) or F.where(mod))
        if "block" in row and row["block"] not in bodies:
            bodies[row["block"]] = {"id": f"{next(ids):X}", "from": who["bptd"].split(":")[1] + ":" + who["bptd"].split(":")[0]}
        flesh = F.rest(who)
        front = max(float(b["flesh"][:, 1].max()) for b in flesh.values() if len(b["flesh"])) * who["scale"]
        whole = {"": next(iter(blows.values()))} if boss in WHOLE else {}
        for event, bone in {**blows, **whole}.items():
            tag = f"{boss} {event.split('_')[-1].removeprefix('attackStart').removeprefix('AttackStart') or 'whole'}"
            b = {"id": f"{next(ids):X}", "race": f"{next(ids):X}", "edid": "ARGT_" + tag.replace("-", "").replace(" ", "_"), "event": event,
                 "actor": mod + ":" + row["actor"].split(":")[0], "body": bodies[row["block"]]["id"] if "block" in row else None, "reach": 1200.0}
            beasts.append(b)
            by_boss.setdefault(boss, []).append({"tag": tag, "bone": bone, "id": NAME + ":" + b["id"], "far": round(front * 1.6 + 120) if event else -WHOLE[boss]})
    for i, (boss, bs) in enumerate(by_boss.items()):
        quests.append({"id": f"{0x800 + i:X}", "edid": "ARGT_Reach" + "".join(x.title() for x in boss.split("-")), "script": "ARGT_Reach", "props": [
            prop("Kinds", "objects", [b["id"] for b in bs]), prop("Tags", "strings", [b["tag"] for b in bs]), prop("Bones", "strings", [b["bone"] for b in bs]),
            prop("Furthest", "floats", [b["far"] for b in bs]), *(prop(n, "float", v) for n, v in zip(("HomeX", "HomeY", "HomeZ"), HOME))]})
    copied = [n for n in files if n not in VANILLA]
    return {"quests": quests, "beasts": beasts, "bodies": list(bodies.values()), "files": files, "copied": copied}, {k: v["id"] for k, v in bodies.items()}


if __name__ == "__main__":
    out = Path(sys.argv[1])
    t, ids = trial()
    plugin(NAME, t, out)
    blocks = json.loads(P.BLOCKS.read_text())
    toml = out / P.TOML_PATH
    toml.parent.mkdir(parents=True, exist_ok=True)
    toml.write_text(P.render(blocks))
    mine = {**blocks, "blocks": [{**b, "bptd": [f"{int(ids[b['id']], 16):06X}:{NAME}"]} for b in blocks["blocks"] if b["id"] in ids]}
    toml.with_name("Precision_ArgoniaTrial.toml").write_text(P.render(mine))
    for q in t["quests"]:
        print(q["edid"], len(q["props"][0]["value"]), "blows, to", max(q["props"][3]["value"]))
