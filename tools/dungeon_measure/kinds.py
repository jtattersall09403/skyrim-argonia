"""What a placed base record is to a player: a trigger, a trap, a control, a barrier, a puzzle piece, a web. By editor id and
script, the first rule that matches; the whole list of what it caught was read by eye against every activator placed in the game."""
from __future__ import annotations

import re

# (group, plain name, editor id pattern, script pattern or None)
RULES = [
    ("skip", "", r"TurnedOff|Dummy|TestTrap", None),
    ("trigger", "tripwire", r"TripWire", None),
    ("trigger", "tension trigger on a door or lid", r"TriggerHinge", None),
    ("trigger", "weight pedestal", r"PressurePedestal|TrapPedestal", None),
    ("puzzle", "safe floor plate", r"FirePlateSafe", None),
    ("trigger", "pressure plate", r"Pressure(Stone)?Plate|PressureTile|MarkarthWizardPlate", r"^pressureplate$|pressuretile|pressureplate$"),
    ("trigger", "trigger volume for a trap", r"^TrapTriggerBox", None),
    ("relay", "trap timer", r"TrapTriggerTimeInterval", None),
    ("relay", "trap relay", r"TrapLinker|LinkMarkerEmpty", None),
    ("alarm", "bone alarm", r"BoneAlarm", None),
    ("trap", "bear trap", r"^BearTrap", None),
    ("trap", "dart port", r"DartPort", None),
    ("trap", "flame jet", r"Flamethrower", None),
    ("trap", "flame pillar", r"FlamePillar", None),
    ("trap", "fire plate", r"NorFirePlate01|TombTrapPlate|TombPuzzlePlate", None),
    ("trap", "swinging blade", r"BladeSwinging", None),
    ("trap", "spinning blade on a rail", r"Thresher", None),
    ("trap", "spears", r"TrapSpear", None),
    ("trap", "battering ram", r"BatteringRam", None),
    ("trap", "mace or skull on a chain", r"TrapMace|SkullRam", None),
    ("trap", "swinging spiked wall", r"TrapWall(Wood|Falmer|Dwe|Riekling)", None),
    ("trap", "leaning trap", r"LeanToTrap", None),
    ("trap", "spell trap with a soul gem", r"MagicCaster", None),
    ("trap", "falling rock", r"FallingRock(Sm|Lg)|RiggedRockFall01$", None),
    ("effect", "rock fall dust", r"FallingRocksDust|RockFall01FX", None),
    ("trap", "rigged beam", r"RiggedBeam", None),
    ("trap", "oil pool", r"TrapOilPool", None),
    ("trap", "hanging oil lamp", r"FallingOilLamp01", None),
    ("effect", "lamp rope", r"OilLampExtender", None),
    ("trap", "explosive gas", r"ExplosiveGas", None),
    ("trap", "poison gas", r"PoisonGas", None),
    ("trap", "piston", r"PipePiston01|DwePipe1wayPiston", None),
    ("trap", "steam", r"SteamDamage", r"ld_steamtrigger"),
    ("trap", "beam that casts a spell", r"TrapSpotLight", None),
    ("trap", "deadly volume", r"KillPlayerTrig|ApoKillTrig|FireDamageTrigger|LightDamageTrigger", None),
    ("trap", "ballista or crossbow trap", r"TrapDweBallista|TrapCrossbow", None),
    ("trap", "spike bed", r"WoodSpikeBed|LongSpikes", None),
    ("trap", "rising platform with spikes", r"NorPlatform01", None),
    ("trap", "floor that opens over a shaft", r"DweShaftTrap", None),
    ("trap", "tentacle", r"ApoTentacle|VineTrap|HistRootTrap", None),
    ("trap", "infected bones", r"InfectedBones", None),
    ("trap", "poison flower", r"PoisonBloom", None),
    ("trap", "exploding spider egg", r"ExpSpider.*Egg", None),
    ("trap", "falling debris", r"FallingDebris", None),
    ("trap", "lava", r"LavaTrig", r"lavatrigger"),
    ("relay", "lever", r"AnimatingNoPlayer|AnimNoPlayer|ChainAnim01NoPlayer", None),
    ("control", "puzzle lever", r"PuzzleLever", None),
    ("control", "lever", r"Lever0?[0-9]*$|SimpleLever|soljundLever|^(Nor|Dwe|Metal|Imp|Gen)Lever", r"norlever01script"),
    ("control", "pull chain", r"PullChain", None),
    ("control", "pull bar", r"^(Nor|Gen|DLC\w*?)PullBar", None),
    ("control", "button", r"Button", r"traplever|button"),
    ("control", "valve", r"Valve", None),
    ("barrier", "portcullis", r"PortGate|Portcullis|dunUstenPuzGate|SmallPortGate|DIntGate|KagrumezGate|SkeeverGate|ApoParArchGates", None),
    ("barrier", "secret wall", r"SecRmSmDoor|SecretDoor|SecretCabinet|DoorSecret", None),
    ("barrier", "retractable bridge", r"RetractableBridge|DrawBridge", None),
    ("barrier", "cage door of a bridge", r"BridgeCage", None),
    ("barrier", "folding stairs", r"RetractableStairs|PlatformStairs|PitRetractable", None),
    ("barrier", "trap door", r"ShaftTrapDoor|FastTrapDoor", None),
    ("barrier", "door bar", r"DeadBolt", r"^doorbar$"),
    ("barrier", "rotating wall", r"RotatingDoor", None),
    ("barrier", "water gate", r"DoorSeal", None),
    ("barrier", "web across the way", r"WebKit(Actor)?Destructible|WebKitDoorSpecial|SpiderwebHitStrip", None),
    ("barrier", "falmer fence gate", r"FalmerBigFenceGate", None),
    ("puzzle", "rotating pillar", r"PuzzlePillar|RuinsPuzzlePillar", None),
    ("puzzle", "claw door ring", r"PuzzleDoor|KeyholeActivator", None),
    ("puzzle", "rune floor plate", r"RunePlatform", None),
    ("puzzle", "resonator", r"Resonator|DweSteamTrigger", None),
    ("puzzle", "cube pedestal", r"Nchardak\w*Pedestal|KagrumezControlGem", None),
    ("puzzle", "moving water", r"AnimWater|KolbjornWater", None),
    ("puzzle", "crystal or light puzzle", r"KilkreathCrystal", None),
    ("puzzle", "brazier puzzle", r"PuzzleBrazier", None),
    ("puzzle", "spell stone", r"MazeTablet", None),
    ("puzzle", "gear puzzle", r"PuzzleGear", None),
    ("coffin", "coffin lid that opens", r"NorSarcophagus(VertTop|TopAnim)", None),
    ("ambush", "trigger that wakes ambushers", r"^defaultActivateSelfTRIG$", None),
    ("ambush", "gargoyle statue that wakes", r"GargoyleAmbushStatue", None),
    ("ambush", "riekling barrel", r"RieklingBarrelDest", None),
]
_C = [(g, n, re.compile(a, re.I), re.compile(b, re.I) if b else None) for g, n, a, b in RULES]
_memo: dict = {}


def kind(b: dict | None) -> tuple[str, str]:
    """(group, plain name) of a base record; ('', '') for anything else."""
    if not b or b["sig"] not in ("ACTI", "MSTT", "DOOR", "FURN", "TACT"):
        return "", ""
    e = b["edid"] or ""
    k = (e, tuple(b["vmad"]))
    if k not in _memo:
        _memo[k] = next(((g, n) for g, n, a, s in _C if a.search(e) and (n != "button" or s is None or any(s.search(v) for v in b["vmad"]))
                         or (s and n != "button" and any(s.search(v) for v in b["vmad"]))), ("", ""))
        if _memo[k][0] == "skip":
            _memo[k] = ("", "")
    return _memo[k]
