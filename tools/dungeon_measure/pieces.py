"""Every moving or workable piece of the game's dungeons that is not a trap: how it is worked, by whom, whether it can be undone
(in our own words after reading each script's source), what works it where it is placed, how far off, and in how many dungeons."""
from __future__ import annotations

import math
import re
import statistics as st
import struct
from collections import Counter, defaultdict

from tools.dungeon_measure import explore, sites, traps
from tools.dungeon_measure.kinds import kind

# pieces the walk of a dungeon has no use for, so kinds.py leaves them out: (plain name, editor id, script or None)
EXTRA = [
    ("lift worked by a lever", r"FacadeLiftLever", None),
    ("platform that slides or turns", r"TransPlatform|TranlatePlatform|RotateHelper", None),
    ("Dwemer wall that rises", r"DwePtnWallAnim|KagrumezWall", None),
    ("bridge, stair or hall that unfolds", r"ApoBendingBridge|ApoPlat\w*StairAnim|ApoExtendingHallway|SwingingBridge|ScaffoldBridge", None),
    ("piece that breaks and falls", r"CollapsingBalcony|WallCollapse|DestroyedBridge|DesColumn|DestructableColumn$|BoulderDes|TestStatueFall|CollapseTrigger", None),
    ("spell barrier", r"EyeBarrier|MorokeiBarrier|MagicBarrier|CasStoneBarrier|ForebearsBarrier", None),
    ("barricade that is broken down", r"StockadeBarricade\w*Activator", None),
    ("cocoon that bursts", r"ChaurusCocoon", None),
    ("ice that breaks off a frozen creature", r"IceFalmerPose|IceChaurusPose|FrozenInIce|VampFrozenPose", None),
    ("cage or cell door", r"MetalCage|ImpWallcage|JailDoor|WallGrate", None),
    ("socket for a carried thing", r"DynamoTrigger|ScryeTrigger|EmptyTotemSlot|SkullLock", r"slotteditemactivator"),
    ("statue puzzle struck by the right weapon", r"DLC1DBDun(Melee|Mage|Archer)Statue", None),
    ("torch taken from the wall", r"RemovableTorchSconce", None),
    ("font that heals or restores", r"Apo(Head|Mouth)Sc", r"apofontact"),
    ("shackle or wall chain", r"WallShackle", None),
    ("plant that shuts when touched", r"Caveworm", None),
]
_X = [(n, re.compile(a, re.I), re.compile(b, re.I) if b else None) for n, a, b in EXTRA]
# plain name -> how it is worked, who else can work it, whether it goes back
ONE = "anyone: the script asks for nobody in particular"
KNOWN = {
    "lever": ("pulled by hand", ONE, "yes, every pull sends its signal again"),
    "pull chain": ("pulled by hand", ONE, "yes, it springs back"),
    "pull bar": ("pulled by hand", ONE, "yes, it springs back"),
    "button": ("pressed by hand", ONE, "yes"),
    "valve": ("turned by hand", ONE, "yes; a placed one can turn back and forth"),
    "puzzle lever": ("pulled by hand; opens the way if every pillar is right, else fires up to four things", ONE, "yes"),
    "portcullis": ("a signal", "nobody by hand", "yes, each signal turns it over; a placed one can be set to move once only"),
    "secret wall": ("a signal, or by hand where it is a door", "as its lever", "yes, a scripted one"),
    "retractable bridge": ("a signal", "nobody by hand", "yes"),
    "cage door of a bridge": ("a door: opened by hand", "anyone", "yes"),
    "folding stairs": ("a signal", "nobody by hand", "yes"),
    "trap door": ("by hand or by a signal: all but one are door records. The one in Rannveig's Fast opens when it is trodden on", "anyone who may use the door; any creature's weight in Rannveig's Fast", "yes; Rannveig's shuts 4 s after the last foot leaves it"),
    "door bar": ("lifted by hand, from its own side only", ONE, "yes, it can be dropped again when the door is shut"),
    "rotating wall": ("a signal", "nobody by hand", "not readable: it has no script, only an animation in its mesh"),
    "water gate": ("its own pedestal in Nchardak", "nobody else", "yes, and it seals itself when the water covers it"),
    "web across the way": ("any blow or spell: it has 1 or 10 health", "anyone who strikes it", "no, until the cell resets"),
    "falmer fence gate": ("a door: opened by hand", "anyone", "yes"),
    "rotating pillar": ("turned by hand to one of three faces", "anyone", "yes"),
    "claw door ring": ("turned by hand; the keyhole takes the claw", "the keyhole can be set to the player only", "the rings yes, the door no"),
    "rune floor plate": ("appears when the plate before it is reached, goes 2 s later unless it is on the right path", "nobody else", "yes, after 4 s"),
    "resonator": ("struck by a weapon, an arrow or a spell", "anyone who strikes it", "a Dragonborn one yes, by a second blow; Arkngthamz's Dwemer pipe shuts itself or stays open"),
    "cube pedestal": ("a carried cube or gem is set in it", "the player only for the gems; not in a fight", "yes, the cube or gem can be taken back"),
    "moving water": ("a signal", "nobody by hand", "yes; Nchardak's has numbered heights, and what it covers cannot be worked"),
    "crystal or light puzzle": ("by hand at its pedestal; the light then runs to the next", "anyone", "no"),
    "brazier puzzle": ("not readable from the base: it has no script, its quest works it", "not readable", "not readable"),
    "safe floor plate": ("trodden on: it only sinks", "anyone", "yes"),
    "spell stone": ("a spell of its own school cast on it", "anyone who casts it", "no"),
    "gear puzzle": ("a thing that jams it is taken out", "anyone", "no"),
    "coffin lid that opens": ("a signal, most often from the sleeper inside", "nobody by hand", "no, until the cell resets"),
    "lift worked by a lever": ("by hand: the lever is a load door, and the ride is the loading", "anyone who may use the door", "yes, by the lever at the other end"),
    "platform that slides or turns": ("a signal; other pieces are fixed to it and move with it", "nobody by hand", "some"),
    "Dwemer wall that rises": ("a signal", "nobody by hand", "yes"),
    "bridge, stair or hall that unfolds": ("a signal; one rope bridge breaks", "nobody by hand", "yes, those of Apocrypha"),
    "piece that breaks and falls": ("a signal", "nobody by hand", "no"),
    "spell barrier": ("switched off by its quest; the one in the Forebears' Holdout takes a carried key piece", "nobody by hand", "no"),
    "barricade that is broken down": ("struck until its health (125 or 150) is gone", "anyone who strikes it", "no"),
    "cocoon that bursts": ("struck, or by a signal", "anyone who strikes it", "no"),
    "ice that breaks off a frozen creature": ("a signal, or its 100 health is gone", "anyone who strikes it", "no"),
    "cage or cell door": ("a door: by hand, by key or by lockpick", "anyone", "yes"),
    "socket for a carried thing": ("the carried thing is set in it", "anyone, unless set to the player only", "yes, unless set to stay"),
    "statue puzzle struck by the right weapon": ("struck by a blade, an arrow or a spell, each statue its own", "anyone who strikes it", "a wrong blow turns it back"),
    "torch taken from the wall": ("by hand: gives a torch, and takes one back", "anyone", "yes"),
    "font that heals or restores": ("by hand, once a visit", "the player", "yes, when the cell loads again"),
    "shackle or wall chain": ("by hand, a door in the records", "anyone", "yes"),
    "plant that shuts when touched": ("touched or struck", "anyone", "yes, when nobody touches it"),
}
GROUPS = ("control", "barrier", "puzzle", "coffin")


def piece(b: dict | None) -> str:
    grp, name = kind(b)
    if grp in GROUPS:
        return name
    if grp or not b or b["sig"] not in ("ACTI", "MSTT", "DOOR", "FURN"):
        return ""
    e = b["edid"] or ""
    return next((n for n, a, s in _X if a.search(e) or s and any(s.search(v) for v in b["vmad"] or {})), "")


def health(b: dict) -> int | None:
    d = sites.field(b, "DEST")
    return struct.unpack_from("<i", d)[0] if d else None


def gather(ix: dict) -> tuple[list[dict], dict, dict]:
    """(a row per base, {piece: what works the placed ones}, {piece: metres from each to the nearest thing that works it})."""
    B, D = ix["bases"], sites.dungeons(ix)
    home = {c: n for n, (_, cs) in D.items() for c in cs}
    want = {g: piece(b) for g, b in B.items()}
    want = {g: p for g, p in want.items() if p}
    n = defaultdict(lambda: {"in": 0, "dungeons": set(), "out": 0})
    for (b, _), k in ix["out"].items():
        if b in want:
            n[b]["out"] += k
    by, far, groups = defaultdict(Counter), defaultdict(list), defaultdict(list)
    for c, rs in ix["refs"].items():
        v = ix["cells"].get(c)
        if v and sites.is_real(v) and any(r["base"] in want for r in rs.values()):
            groups[home.get(c, c)].append(c)
    for name, cells in groups.items():
        site = explore.Site(ix, cells)
        for g, r in site.refs.items():
            p = want.get(r["base"])
            if not p:
                continue
            x = n[r["base"]]
            x["in"] += 1
            if isinstance(name, str):
                x["dungeons"].add(name)
            if kind(B[r["base"]])[0] == "control":
                continue
            by[p].update(traps.fired_by(site, g) or {"nothing linked"})
            near = [math.dist(r["pos"], site.refs[a]["pos"]) / 70 for a in site.openers(g, 30) if site.where[a] == site.where[g] and kind(B.get(site.refs[a]["base"]))[0] in ("control", "trigger")]
            if near:
                far[p].append(min(near))
    rows = []
    for g, p in want.items():
        b, x = B[g], n[g]
        rows.append({"id": f"{g & 0xFFFFFF:06X}", "plugin": traps.SOURCE[g >> 24], "edid": b["edid"], "piece": p, "record": b["sig"], "model": b.get("model") or "", "scripts": sorted(b["vmad"] or {}),
                     "health": health(b), "placed_indoors": x["in"], "dungeons": len(x["dungeons"]), "in": sorted(x["dungeons"]), "placed_outdoors": x["out"]})
    rows.sort(key=lambda r: (list(KNOWN).index(r["piece"]), -r["placed_indoors"] - r["placed_outdoors"]))
    return rows, by, far


def gates(ix: dict, reach: float = 180.0) -> dict:
    """How many gates the placed portcullis pieces make: pieces of one base that stand within `reach` units are one gate."""
    out = {}
    for c, rs in ix["refs"].items():
        v = ix["cells"].get(c)
        if not v or not sites.is_real(v):
            continue
        by = defaultdict(list)
        for r in rs.values():
            if kind(ix["bases"].get(r["base"]))[1] == "portcullis":
                by[r["base"]].append(r["pos"])
        for b, ps in by.items():
            left, n = set(range(len(ps))), 0
            while left:
                todo, n = [left.pop()], n + 1
                while todo:
                    a = todo.pop()
                    near = {i for i in left if math.dist(ps[a], ps[i]) < reach}
                    left -= near
                    todo += near
            e = ix["bases"][b]["edid"]
            p, g = out.get(e, (0, 0))
            out[e] = (p + len(ps), g + n)
    return out


def spread(v: list[float]) -> str:
    q = st.quantiles(v, n=4) if len(v) > 1 else [v[0]] * 3
    return f"{q[1]:.0f} ({q[0]:.0f} to {q[2]:.0f})"
