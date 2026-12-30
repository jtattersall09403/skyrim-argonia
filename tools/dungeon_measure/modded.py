"""The traps and moving pieces that the installed dungeon mods bring and the game itself lacks."""
from __future__ import annotations

from collections import Counter, defaultdict

from tools.dungeon_measure import index, sites
from tools.dungeon_measure.kinds import kind

SHORT = {"Black Marsh.esm": "Black Marsh", "Black Marsh North.esp": "Black Marsh North", "Valenwood.esp": "Valenwood", "XanmeerResources.esp": "Xanmeer tileset", "CCAyliedRuinsResources.esp": "Ayleid resources",
         "DepthsOfSkyrim.esp": "Depths of Skyrim", "King of the Murkmire.esp": "King of the Murkmire", "evgSIRENROOT.esm": "Sirenroot", "Here There Be Monsters.esp": "Here There Be Monsters",
         "Here There Be Monsters - Curse of Cipactli.esp": "Curse of Cipactli", "VendesMorrowindSolstheimDungeons.esp": "Bloodmoon dungeons", "SolsthDungeonPack.esp": "Solstheim dungeon pack",
         "Dwarfsphere.esp": "Project AHO", "CavesofMorrowind.esp": "Caves of Morrowind", "moonpath.esp": "Moonpath to Elsweyr", "Wyrmstooth.esp": "Wyrmstooth", "Nyhus.esp": "Nyhus", "Journey to Baan Malur.esp": "Journey to Baan Malur"}
K, S, W, A = "King of the Murkmire.esp", "evgSIRENROOT.esm", "Wyrmstooth.esp", "Dwarfsphere.esp"
# set-ups made by a script of the mod's own: plugin, what it is, the scripts whose placed pieces are counted, how it is worked, who is hurt, what undoes it
WORKS = [
    (K, "barrier that lets a stone's bearer through", ["xanmeermagicbarrierscript"], "the player walks into the volume in front of it with one of the listed Vakka stones on him; the barrier goes", "nobody", "comes back when he leaves the volume"),
    (K, "roots that block a way", ["histrootblockerscript"], "the player hits them with anything; they draw back and what they block opens", "nobody", "no"),
    (K, "corrupted amber on a Hist", ["corruptedhistamberscript", "kotmhuluxinoagcorruptedamberscript"], "the player takes the amber; the healed tree is switched on in place of the sick one", "nobody", "no"),
    (K, "pedestal that asks for its crystal", ["kajinjatquestpedestalscript"], "the player uses it with the crystal on him and picks an answer", "nobody", "no"),
    (S, "climb along a fixed line", ["evgsrvanillatraversalscript"], "the player uses a marked spot; his controls are taken and he is slid along two or three points at 125 to 145 units a second", "nobody", "can be used again; says so when the way is blocked"),
    (S, "tremor that drops stones", ["evgsr06quakes"], "the player, or one companion at one point of the story, walks into a volume; the camera shakes for 1 s and the linked fall is let go", "whoever stands under the linked falling rock", "no, once each"),
    (S, "rising or falling water", ["evgsr02waterrisescript", "evgsr04waterrisescr", "evgsr07leverbreak", "evgsr08waterrise1", "evgsr08waterrisesecond", "evgsr09waterraisetop1", "evgsrescape02"], "a button, a lever, a gem lifted from its pedestal or a volume; the water plane slides to a marker at 40 to 70 units a second", "nobody by the script", "no, each once; it is how the player reaches a higher level"),
    (S, "water on a timer", ["evgsr05watertimer"], "a button; the door shuts, the water rises, stands for about 17 s and falls again", "nobody by the script", "ready again after about 30 s"),
    (S, "button on a timer that shuts its own way", ["evgsr03basicwater1"], "a button works a linked piece and works it back after a set time", "nobody", "ready again after the same wait"),
    (S, "pressure ring", ["evgsrbasicactivateringonce", "evgsrbasicactivateringmult"], "anything that walks into the ring works a linked button from afar", "nobody", "one kind works once, the other again and again"),
    (S, "gem pedestal", ["evgsr02sapphire2script", "evgsr03placeeemerald", "evgsr04topazscript", "evgsr05citrineplace", "evgsr06takeruby", "evgsr07emeraldtake", "evgsr08prismatic1"], "the player takes a gem from one pedestal and sets it in another; a door opens", "nobody", "no"),
    (S, "lever whose handle breaks", ["evgsr08cubeleverss", "evgsr08takelever"], "the lever moves three stone cubes and its handle snaps; a handle taken from another lever mends it", "nobody", "yes, with the other handle"),
    (S, "stone cubes that slide into steps", ["evgsr07leverbreak", "evgsr07shortcutlever", "evgsr08cubeleverss"], "a lever; each cube slides to its marker at 90 to 125 units a second with a chain's noise, and a climbing spot is switched on", "nobody by the script", "no"),
    (S, "soul gems that feed a barrier", ["evgsr10blacksoulgems"], "the player takes both gems; each beam dies, then the barrier bursts", "nobody", "no"),
    (S, "assassin set behind the player", ["evgsr05activatesin1"], "a volume switches on a killer at a marker, only while the player is under the place's curse", "the player, by the fight", "no, once"),
    (W, "lightning at random", ["wtrandomlightningstrikesscript"], "always, while the cell is loaded: a bolt every 8 to 10 s at one of a chain of markers", "whoever stands at the marker, by the spell", "never stops"),
    (W, "draugr that keep coming out of fog", ["wtdraugrswarmscript"], "a volume, by chance; fog rises round the player, and after 8 s draugr appear one by one behind him, never more than five at a time", "the player, by the fight", "ends by itself after half an hour of the game's time or when he leaves"),
    (W, "room that floods", ["wtrisingwaterscript"], "a trigger volume; the roar starts, after 2 s the jet, after 4 s the water rises at 70 units a second", "nobody by the script: the player can drown", "goes back when the cell loads again"),
    (W, "lake that drains", ["wtlexiconlakedrain"], "the player sets the lexicon in its stand; the water falls at 60 units a second for 56 s", "nobody", "no"),
    (W, "sword or claw that is a key", ["wtbarrowswordinstonemanager", "wtrustedclawpedestalscript"], "the player sets the thing in its stand or takes it back; the gate opens or shuts with it", "nobody", "yes, by taking it back"),
    (W, "claw plate that opens a hidden wall", ["wtrefectorykeyholeactivator"], "the player uses it with the claw on him", "nobody", "no"),
    (W, "font that casts on the player", ["wtmagickafontscript"], "the player uses it", "nobody: it helps", "again and again"),
    (W, "piece that answers one draugr only", ["wtdraugrswitchactivate"], "a draugr that the player controls walks into the volume", "nobody", "no"),
    (A, "way through a portal", ["dimonoidershipportal"], "whoever the script allows walks in and is moved to the other end with a flash and a boom", "nobody", "again and again"),
    (A, "acid tank", ["dimonoiderdsq04acidtrigger"], "a volume, at one stage of its quest; steam is switched on", "one actor of the quest", "no"),
    (A, "spheres that wake together with their doors", ["dimonoiderbhalzarf10"], "a sphere joins a fight or dies; up to three doors move", "nobody by the script", "not readable: the script is held compiled only"),
    (A, "pipe valves that change water's heat", ["dimonoid25water"], "a valve; the lamps and meters change, and the water's spell turns from hot to cold", "not readable: the script puts a hot, a cold or a plain spell on the player", "yes, by the valve"),
    (A, "organ whose valves change its pitch", ["dimonoidertonchanger", "dimonoiderorgan"], "four valves each move a needle; the organ then plays", "nobody", "yes"),
    (A, "cube port", ["dimonoidermqcube01", "dimonoidermqcube02"], "the player uses it with the cube on him; the cube goes in and a button wakes", "nobody", "no"),
    ("CCAyliedRuinsResources.esp", "Welkynd stone that casts", ["samagictrapnosoulgem"], "a linked trigger; it casts one of nine spells straight ahead, at a marker or at whoever set it off, first after half a second", "whoever the spell hits", "not disarmed: it has no soul gem to take"),
    ("Here There Be Monsters - Curse of Cipactli.esp", "sick Hist set alight", ["ciphtbmhistburnscript"], "the player uses it; the burning tree is switched on and screams", "nobody", "no"),
]

# a mod's base whose own script works otherwise than the game's piece of that kind: script -> (how it is worked, can it be undone)
OTHERWISE = {"xanmeermagicbarrierscript": ("the player walks into it with a Vakka stone on him", "yes, it comes back when he leaves"), "da16barriereffectscript": ("switched off by its volume, the row below", "yes"),
             "kajinjatquestpedestalscript": ("the player uses it with the crystal on him; no weight is felt", "no")}


def used(ix: dict) -> list[dict]:
    """Each mod: its interiors, and the traps and moving pieces placed in them, the game's own and the mod's."""
    O, B = ix["order"], ix["bases"]
    out = []
    for p in SHORT:
        cells = [c for c, v in ix["cells"].items() if O[c >> 24] == p and sites.is_real(v)]
        held, own = Counter(), Counter()
        for c in cells:
            for r in ix["refs"].get(c, {}).values():
                k = kind(B.get(r["base"]))
                if k[0] in ("trap", "trigger", "control", "barrier", "puzzle", "alarm"):
                    (own if O[r["base"] >> 24] not in index.VANILLA else held)[k[1]] += 1
        out.append({"plugin": p, "interiors": len(cells), "game": held, "own": own})
    return out


def scripted(ix: dict) -> dict[str, Counter]:
    """plugin -> how many placed pieces carry each script, on the piece or on its base."""
    n = defaultdict(Counter)
    B = ix["bases"]
    for rs in ix["refs"].values():
        for g, r in rs.items():
            for k in {*((B.get(r["base"]) or {}).get("vmad") or {}), *r.get("vmad", {})}:
                n[ix["order"][g >> 24]][k] += 1
    for (b, _), m in ix["out"].items():                                    # outdoors a piece is counted by its base's scripts, then by its own
        for k in (B.get(b) or {}).get("vmad") or {}:
            n[ix["order"][b >> 24]][k] += m
    for g, r in ix["outdoors"].items():
        for k in set(r.get("vmad", {})) - set((B.get(r["base"]) or {}).get("vmad") or {}):
            n[ix["order"][g >> 24]][k] += 1
    return n
