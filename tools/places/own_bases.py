"""Bases of our own that the place layer writes: records made from a vanilla record, changed only where ours differ.

A draft places them by a key of the pseudo plugin `ArgoniaOwn.esp` (never a real plugin: a key of it that reaches the
writer unswapped fails the build). The asset catalogue carries each as a row (catalogue.py, `own_rows`), so the draft,
the studio and the build's checks read its model, bounds and water as they read any base. The build (build.py
`plan_own`) gives each place that uses one its own copy, under the place's form ids, and swaps the refs' base to it;
the writer (tools/ArgoniaPlaces/Build/Own.cs) makes the records.

The Hist sap pool (docs/design/dressing.md, Hist sap): our water type ArgoniaHistSapWater and the placed water that
carries it, ArgoniaHistSapPool.
- The water is a copy of DefaultVolcanicWater (the still hot-spring pools of Eastmarch's volcanic tundra) as the load
  order's winner has it (Tropical Skyrim.esp), its noise textures, noise directions, displacement and sounds kept.
  King of the Murkmire's own DefaultHistSapWater is the same record recoloured, made fully opaque, its reflection
  turned down to 0.02 and its displacement off: an even orange skin. Ours is amber, golden at the rim and dark brown
  in the middle (the fog runs out over the bowl's depth), lets the bank show through at the rim (opacity 70), keeps a
  sky sheen at low angles (reflectivity 0.6, fresnel 0.25, reflection magnitude 0.35: Blackreach's and MurkyWater's
  fresnel, the hot spring's magnitude raised) and moves at half the hot spring's noise speed, near DefaultMarshWater's
  stillness, as a thick liquid does. No current, no damage.
- The placed water is vanilla's round puddle (Skyrim.esm WaterPuddleLiteFog's model and bounds, water/waterpuddle01.nif)
  with our water. Vanilla has one round puddle mesh (and the long WaterPuddleLong, and the square Water1024); a pool's
  size is its scale.
"""
from __future__ import annotations

import functools
import json
from pathlib import Path

from tools.places import kit_table

PLUGIN = "ArgoniaOwn.esp"
SAP_POOL = f"{PLUGIN}:000A01"
SAP_WATER = f"{PLUGIN}:000A02"

WATER = {
    SAP_WATER: {
        "edid": "ArgoniaHistSapWater",
        "copy": "Tropical Skyrim.esp:DefaultVolcanicWater",   # the winner of Skyrim.esm:0713C4
        "set": {
            "ShallowColor": [196, 128, 24],      # golden amber at the rim
            "DeepColor": [86, 40, 6],            # dark brown amber in the middle
            "ReflectionColor": [150, 106, 44],
            "Opacity": 70,
            "FogAboveWaterDistanceNearPlane": 0.0, "FogAboveWaterDistanceFarPlane": 56.0, "FogAboveWaterAmount": 1.0,
            "FogUnderWaterDistanceNearPlane": 0.0, "FogUnderWaterDistanceFarPlane": 56.0,
            "WaterReflectivity": 0.6, "WaterFresnel": 0.25, "WaterReflectionMagnitude": 0.35,
            "NoiseLayerOneWindSpeed": 0.007, "NoiseLayerTwoWindSpeed": 0.0145, "NoiseLayerThreeWindSpeed": 0.0225,
            "DamagePerSecond": 0, "LinearVelocity": [0, 0, 0],   # damage is a whole number in the record (ushort)
        },
    },
}

# A sick Hist's fouled pool: the same water, its sap gone black and scummed a sickly yellow-green at the rim, with no
# amber glow through it, slow and thick. It still reads as a liquid, never a flat plate: the bank shows faintly through
# the rim, its surface keeps a dark oily sheen that moves, and its fog runs out over the bowl's depth.
FOUL_POOL = f"{PLUGIN}:000A0E"
FOUL_WATER = f"{PLUGIN}:000A0D"
WATER[FOUL_WATER] = {
    "edid": "ArgoniaHistSapFoulWater",
    "copy": WATER[SAP_WATER]["copy"],
    "set": {**WATER[SAP_WATER]["set"],
            "ShallowColor": [88, 92, 30],        # yellow-green scum at the rim
            "DeepColor": [10, 10, 6],            # black in the middle
            "ReflectionColor": [44, 46, 26],     # a dark sheen: grey sky in it read as plain water in the game
            "Opacity": 85,
            "FogAboveWaterDistanceFarPlane": 40.0, "FogUnderWaterDistanceFarPlane": 40.0,
            "WaterReflectivity": 0.5, "WaterReflectionMagnitude": 0.3,
            "NoiseLayerOneWindSpeed": 0.004, "NoiseLayerTwoWindSpeed": 0.008, "NoiseLayerThreeWindSpeed": 0.012},
}

# Clear water in a round basin a kit built (a well, a cistern, a pool in a court): vanilla has no round sheet, its
# puddle's rim is ragged by a third of its width. Ours is vanilla's square sheet (water/water1024.nif) with its points
# drawn in to a circle of radius 512 (tools/newart/still.py `disc`); a basin's radius over 512 is the ref's scale. The
# water is the creeks' and ponds' own, DefaultCreekWater, darkened over a basin's depth.
BASIN, BASIN_WATER = f"{PLUGIN}:000A2E", f"{PLUGIN}:000A2F"
WATER[BASIN_WATER] = {
    "edid": "ArgoniaBasinClearWater",
    "copy": "Update.esm:DefaultCreekWater",
    "set": {"ShallowColor": [71, 78, 67], "DeepColor": [35, 35, 24], "ReflectionColor": [55, 65, 80], "Opacity": 40,
            "FogAboveWaterDistanceNearPlane": 0.0, "FogAboveWaterDistanceFarPlane": 110.0, "FogAboveWaterAmount": 1.0,
            "WaterReflectivity": 0.6, "WaterFresnel": 0.25, "WaterReflectionMagnitude": 0.35,
            "NoiseLayerOneWindSpeed": 0.007, "NoiseLayerTwoWindSpeed": 0.0145, "NoiseLayerThreeWindSpeed": 0.0225,
            "DamagePerSecond": 0, "LinearVelocity": [0, 0, 0]},
}

ACTIVATORS = {
    SAP_POOL: {"edid": "ArgoniaHistSapPool", "model_from": "Skyrim.esm:0FD0DC", "water": SAP_WATER,
               "model": "water/waterpuddle01.nif", "bounds": [[-154, -152, -2], [148, 199, 0]]},
    FOUL_POOL: {"edid": "ArgoniaHistSapPoolFoul", "model_from": "Skyrim.esm:0FD0DC", "water": FOUL_WATER,
                "model": "water/waterpuddle01.nif", "bounds": [[-154, -152, -2], [148, 199, 0]]},
    BASIN: {"edid": "ArgoniaBasinWater", "model_from": "Skyrim.esm:0FD0DC", "water": BASIN_WATER, "own_model": True,
            "model": "argonia/still/water/waterdisc.nif", "bounds": [[-512, -512, -1], [512, 512, 0]]},
}
# Still water in the outline a kit gives (a salt pan, a rock pool): one activator a row, over its own shaped sheet
# (tools/newart/still.py `sheet`).
for _w in json.loads((Path(__file__).resolve().parents[2] / "newworld/sources/own/water_sheets.json").read_text())["sheets"]:
    _x, _y = zip(*_w["outline"])
    ACTIVATORS[_w["key"]] = {"edid": _w["edid"], "model_from": "Skyrim.esm:0FD0DC", "water": BASIN_WATER, "own_model": True,
                             "model": "argonia/still/" + _w["model"], "bounds": [[int(min(_x)) - 1, int(min(_y)) - 1, -1], [int(max(_x)) + 1, int(max(_y)) + 1, 0]]}


# The Hist's states (place-story, quest states), shown as Skyrim shows the Eldergleam and the Gildergreen dead and
# alive: a second static of the same model, its shapes' alternate textures (MODS) pointed at other texture sets, swapped
# in by an enable parent.
# - Dead: King of the Murkmire's dead Hists are the living tree's model with the crown shapes' MODS pointed at
#   Skyrim.esm:000028, the engine's hardcoded NullTextureSet (no textures; that it hides the shape in game is inferred
#   from the mods' use, not proven). Ours do not lean on it: ours are copies of those statics with those rows pointed
#   at our clear texture set, vanilla's sky alpha (textures/sky/alpha.dds, Skyrim - Textures5.bsa, alpha 3 of 255 at
#   most), under the crown shapes' own alpha test (threshold 128), so the crown is cut away whole; and the bark and
#   vines swapped to the dead looks (bleached bone-grey bark, the vines dried and mostly gone). Places keep the mod's
#   dead bases; the build swaps each ref of a replaced base to the place's copy, and the studio draws it as the copy.
# - Sick: copies of the living statics with the bark, crown and vines swapped to the sick looks (bark greyed with black
#   weeping lesions ringed in yellow, the crown yellowed, browned and half bare). Places use our key directly.
# The looks are textures of ours derived from the Hist's own (tools/places/hist_states.py, made on the machine,
# decision 0014); each set keeps the source's normal map.
# Hist sap from a living Hist's spigot (docs/design/dressing.md, Hist sap). The tap the places carry is Skyrim's
# dunSleepingTreeSapSpigot, a harvestable activator (defaultFakeHarvestableScript) whose PotionHarvested is the
# Sleeping Tree's sap. Every place's copy hands out our own drink instead: Hist Sap, the Sleeping Tree Camp's sap
# jar (dunSleepingTreeCampSap) with our name and effects, each grounded in the lore (story/lore/loading-facts.json,
# Lore:Hist Sap): drunk, the sap strengthens the body (the Hist make behemoths of those who drink it), opens the
# drinker to the Hist's visions (communion, "sap-speakers"), and poisons the one who takes too much (sap-poisoning).
HIST_SAP = f"{PLUGIN}:00F000"
HIST_SPIGOT = f"{PLUGIN}:00F001"
# White saltrice, the crop the drowned crew of the Pale Harvest grow in her hold (the place record's harvest-rare give):
# "eaten raw it gives breath under water and sight in the dark". The plant is the saltrice of Journey to Baan Malur's
# model under our name; what it yields is a raw food of ours with vanilla's own two effects: the Potion of
# Waterbreathing's, and the night eye of the Khajiit's power and the vampire's sight, each a self effect of a minute.
WHITE_RICE = f"{PLUGIN}:00F002"
WHITE_RICE_PLANT = f"{PLUGIN}:00F003"
POTIONS = {
    HIST_SAP: {"edid": "ArgoniaHistSap", "copy": "Skyrim.esm:0AED90", "name": "Hist Sap",
               # (magic effect's editor id in Skyrim.esm, magnitude, duration in seconds)
               "effects": [["AlchFortifyHealth", 20, 60],      # the body strengthened, as the Hist's behemoths are
                           ["AlchRestoreMagicka", 40, 0],      # communion: the Hist speaks through the sap
                           ["AlchFortifyIllusion", 10, 60],    # its visions
                           ["AlchDamageMagickaRate", 50, 60]]},  # sap-poisoning: the mind slow to recover
    WHITE_RICE: {"edid": "ArgoniaWhiteSaltrice", "copy": "Skyrim.esm:0669A5", "name": "White Saltrice",
                 "model": "creationclub/bgssse037/clutter/ingredients/saltrice.nif",
                 "effects": [["AlchWaterbreathing", 0, 60], ["NightEyeEffect", 0, 60]]},
}
# A plant of ours that yields a food of ours: vanilla's harvested plant (its sound, yield and seasons) under our name
# and a held model. The game's own harvest gives the crop, so no script is on it.
CROPS = {
    WHITE_RICE_PLANT: {"edid": "ArgoniaWhiteSaltricePlant", "copy": "Skyrim.esm:0F675F", "potion": WHITE_RICE,
                       "model": "morrowind/pancake/plants/saltrice.nif", "bounds": [[-71, -76, -25], [87, 59, 107]]},
}
HARVESTS = {
    HIST_SPIGOT: {"edid": "ArgoniaHistSapSpigot", "copy": "Skyrim.esm:0E1FC1", "property": "PotionHarvested",
                  "potion": HIST_SAP, "model": "clutter/meadery/spigot01.nif", "bounds": [[-3, -8, 0], [3, 8, 2]]},
}
HARVEST_REPLACES = {h["copy"]: k for k, h in HARVESTS.items()}   # a carried spigot: every place's copy hands out ours


CLEAR_TXST = f"{PLUGIN}:000A03"
HIST_SRC = "textures/skyfall/sleeping tree overhaul/"
SICK_BARK, SICK_LEAVES, SICK_VINES, DEAD_BARK, DEAD_VINES = (f"{PLUGIN}:000A{n}" for n in ("06", "07", "08", "09", "0A"))
TEXTURE_SETS = {
    CLEAR_TXST: {"edid": "ArgoniaClearTextureSet", "diffuse": "textures/sky/alpha.dds"},
    SICK_BARK: {"edid": "ArgoniaHistSickBark", "diffuse": "textures/argonia/hist/sick_bark.dds",
                "normal": HIST_SRC + "crackedbark_n.dds"},
    SICK_LEAVES: {"edid": "ArgoniaHistSickLeaves", "diffuse": "textures/argonia/hist/sick_leaves.dds",
                  "normal": HIST_SRC + "cluste_col_n.dds"},
    SICK_VINES: {"edid": "ArgoniaHistSickVines", "diffuse": "textures/argonia/hist/sick_vines.dds",
                 "normal": HIST_SRC + "vinesb_col_n.dds"},
    DEAD_BARK: {"edid": "ArgoniaHistDeadBark", "diffuse": "textures/argonia/hist/dead_bark.dds",
                "normal": HIST_SRC + "crackedbark_n.dds"},
    DEAD_VINES: {"edid": "ArgoniaHistDeadVines", "diffuse": "textures/argonia/hist/dead_vines.dds",
                 "normal": HIST_SRC + "vinesb_col_n.dds"},
}
# White saltrice's leaf and ear (hist_states.py makes them from the held plant's own textures)
WHITE_LEAF, WHITE_EAR = f"{PLUGIN}:00F004", f"{PLUGIN}:00F005"
TEXTURE_SETS |= {
    WHITE_LEAF: {"edid": "ArgoniaWhiteSaltriceLeaf", "diffuse": "textures/argonia/saltrice/white_leaf.dds",
                 "normal": "textures/morrowind/pancake/plants/kreshweed_saltrice_n.dds"},
    WHITE_EAR: {"edid": "ArgoniaWhiteSaltriceEar", "diffuse": "textures/argonia/saltrice/white_ear.dds",
                "normal": "textures/creationclub/bgssse037/clutter/ingredients/saltrice_n.dds"},
}
CROPS[WHITE_RICE_PLANT]["swaps"] = [["Ebene01:1", 0, WHITE_LEAF], ["Saltrice:36", 1, WHITE_EAR], ["Saltrice:28", 2, WHITE_EAR],
                                    ["Saltrice:8", 3, WHITE_EAR], ["Saltrice:24", 4, WHITE_EAR], ["Saltrice:32", 5, WHITE_EAR],
                                    [":15:12", 6, WHITE_LEAF], [":15:20", 7, WHITE_EAR], [":15:28", 8, WHITE_EAR]]
# the shapes of the two Hist models (name, 3D index: the shape's place among the NIF's geometry)
TREE01_BARK = (("Scene Root:16", 0), ("cedartree1:0", 1), ("Scene Root:0", 5))
TREE01_CROWN = (("cedartree1:2", 2), ("cedartree1:1", 3))
TREE01_VINES = (("cedartree1:5", 4),)
TREE04_BARK = (("2 0", 0),)
TREE04_CROWN = (("Plane.001", 1),)


def _swaps(*groups) -> list[list]:
    return [[shape, index, txst] for shapes, txst in groups for shape, index in shapes]


HIST_TREE01_SICK, HIST_TREE04_SICK = f"{PLUGIN}:000A0B", f"{PLUGIN}:000A0C"
STATICS = {
    f"{PLUGIN}:000A04": {"edid": "ArgoniaHistTree01Dead", "copy": "King of the Murkmire.esp:52D306", "clear": CLEAR_TXST,
                         "swaps": _swaps((TREE01_BARK, DEAD_BARK), (TREE01_VINES, DEAD_VINES))},
    f"{PLUGIN}:000A05": {"edid": "ArgoniaHistTree04Dead", "copy": "King of the Murkmire.esp:551538", "clear": CLEAR_TXST,
                         "swaps": _swaps((TREE04_BARK, DEAD_BARK))},
    HIST_TREE01_SICK: {"edid": "ArgoniaHistTree01Sick", "copy": "King of the Murkmire.esp:035B34", "own": True,
                       "model": "argonia/trees/hist trees/histtree01.nif", "bounds": [[-904, -902, -99], [844, 1003, 1612]],
                       "swaps": _swaps((TREE01_BARK, SICK_BARK), (TREE01_CROWN, SICK_LEAVES), (TREE01_VINES, SICK_VINES))},
    HIST_TREE04_SICK: {"edid": "ArgoniaHistTree04Sick", "copy": "King of the Murkmire.esp:0D72B8", "own": True,
                       "model": "argonia/trees/hist trees/histtree02b.nif", "bounds": [[-254, -278, -24], [333, 296, 593]],
                       "swaps": _swaps((TREE04_BARK, SICK_BARK), (TREE04_CROWN, SICK_LEAVES))},
}
# Mud domes: the Black Marsh mod's dome houses are Phitt's Sheogorad Velothi and stronghold models, drawn in grey
# Velothi and stronghold stone. Ours are copies with the stone shapes' alternate textures pointed at King of the
# Murkmire's own mud (its mud huts' cracked dried mud) and, for the lower drum, the resource pack's marsh mud, darker
# and wet, each with its held normal map; the trim rings keep their own textures and read as bands. The shapes are
# alpha tested, so a mud texture whose alpha channel holds anything (the river muds) would cut the wall away: only
# textures without alpha serve. Places use our key directly.
MUD_CRACKED, MUD_WET = f"{PLUGIN}:000A20", f"{PLUGIN}:000A21"
TEXTURE_SETS[MUD_CRACKED] = {"edid": "ArgoniaMudCracked", "diffuse": "textures/_resourcepack/landscape/desertcracked02_d.dds",
                             "normal": "textures/_resourcepack/landscape/desertcracked02_n.dds"}
TEXTURE_SETS[MUD_WET] = {"edid": "ArgoniaMudWet", "diffuse": "textures/_resourcepack/landscape/marshmud01_d.dds",
                         "normal": "textures/_resourcepack/landscape/marshmud01_n.dds"}
TIMBER, PLANKS = f"{PLUGIN}:000A24", f"{PLUGIN}:000A25"
TEXTURE_SETS[TIMBER] = {"edid": "ArgoniaTimberBand", "diffuse": "textures/architecture/riften/riftencanalwood01.dds",
                        "normal": "textures/architecture/riften/riftencanalwood01_n.dds"}
TEXTURE_SETS[PLANKS] = {"edid": "ArgoniaPlankSkirt", "diffuse": "textures/architecture/riften/riftencanalplanks01.dds",
                        "normal": "textures/architecture/riften/riftencanalplanks01_n.dds"}
# The tower: its drum in cracked mud, its two trim rings in timber, its foot a plank skirt (a lit, grained foot where
# the stone's dark band read as a gap under the house).
MUD_TOWER, MUD_TOWER_ENTRANCE = f"{PLUGIN}:000A22", f"{PLUGIN}:000A23"
STATICS[MUD_TOWER] = {"edid": "ArgoniaMudDomeTower", "copy": "Black Marsh.esm:1CE8D8", "own": True,
                      "model": "architecture/phitt/velothi/exttower.nif", "bounds": [[-667, -833, -513], [667, 833, 518]],
                      "swaps": [["Objekt02", 0, TIMBER], ["Objekt01:4", 2, PLANKS], ["Objekt01:3", 3, MUD_CRACKED],
                                ["Objekt01:2", 4, TIMBER]]}
# The small stronghold dwelling: its stone walls in cracked mud and its moulding in timber; posts and ragged roof
# keep their own.
MUD_DWELLING = f"{PLUGIN}:000A26"
STATICS[MUD_DWELLING] = {"edid": "ArgoniaMudDwelling", "copy": "Black Marsh.esm:1CE8D5", "own": True,
                         "model": "architecture/phitt/stronghold/dwelling.nif", "bounds": [[-295, -295, -128], [295, 295, 229]],
                         "swaps": [["Objekt02:2", 1, TIMBER], ["Objekt02:0", 3, MUD_CRACKED]]}
# The tower's entrance: its wall in cracked mud, its arch rings in wet mud (one moulded mud arch, never banded
# blocks that read as cut stone).
STATICS[MUD_TOWER_ENTRANCE] = {"edid": "ArgoniaMudDomeTowerEntrance", "copy": "Black Marsh.esm:1CE8D9", "own": True,
                               "model": "architecture/phitt/velothi/extentrance.nif",
                               "bounds": [[-262, -351, -233], [262, 350, 221]],
                               "swaps": [["Objekt01:2", 0, MUD_WET], ["Objekt01:1", 1, MUD_WET],
                                         ["Objekt01:0", 2, MUD_CRACKED]]}
# The small stronghold entrance that goes with the dwelling: walls in cracked mud, its trim in timber.
MUD_DWELLING_ENTRANCE = f"{PLUGIN}:000A27"
STATICS[MUD_DWELLING_ENTRANCE] = {"edid": "ArgoniaMudDwellingEntrance", "copy": "Black Marsh.esm:1CE8D6", "own": True,
                                  "model": "architecture/phitt/stronghold/entrance.nif",
                                  "bounds": [[-176, -207, -128], [142, 207, 169]],
                                  "swaps": [["Objekt01:4", 0, TIMBER], ["Objekt01:3", 1, MUD_CRACKED],
                                            ["Objekt01:0", 4, MUD_CRACKED]]}
# The large stronghold dome: its stone wall and plain wall in cracked mud, its moulding and trim in timber; posts and
# ragged roof keep their own.
MUD_DOME = f"{PLUGIN}:000A28"
STATICS[MUD_DOME] = {"edid": "ArgoniaMudDome", "copy": "Black Marsh.esm:1CE8FC", "own": True,
                     "model": "architecture/phitt/stronghold/dome.nif", "bounds": [[-640, -640, -256], [640, 640, 328]],
                     "swaps": [["Objekt01:4", 2, TIMBER], ["Objekt01:3", 3, MUD_CRACKED], ["Objekt01:2", 4, MUD_CRACKED],
                               ["Objekt01:1", 5, TIMBER]]}
# Mud wall facings for a room inside a mud house: King of the Murkmire's two plank wall panels (a stockade scaffold
# top stood on its edge) with the siding in the towers' cracked mud and the battens kept in timber, so a hall whose
# shell is planks reads from inside as the mud tower it stands in.
MUD_FACING, MUD_FACING_B = f"{PLUGIN}:000A29", f"{PLUGIN}:000A2A"
STATICS[MUD_FACING] = {"edid": "ArgoniaMudFacing01", "copy": "King of the Murkmire.esp:0158D7", "own": True,
                       "model": "argonia/stockades/stockadescaffoldtop0sided01.nif",
                       "bounds": [[-125, -131, -15], [123, 131, 4]],
                       "swaps": [["StockadeScaffoldTop0Sided01:1 - L2_Accessories:1", 1, MUD_CRACKED]]}
STATICS[MUD_FACING_B] = {"edid": "ArgoniaMudFacing02", "copy": "King of the Murkmire.esp:0158D8", "own": True,
                         "model": "argonia/stockades/stockadescaffoldtop0sided01b.nif",
                         "bounds": [[-125, -131, -8], [123, 131, 4]],
                         "swaps": [["StockadeScaffoldTop0Sided01B:1", 0, MUD_CRACKED]]}
# A carried static drawn by a mesh another mod of ours overwrites, with the shapes in another order: the maker's
# alternate textures name a shape and its place among the mesh's shapes (its 3D index), and the game puts the texture
# on the shape at that place. Ours is a copy whose rows take each named shape's place in the mesh the game loads
# (`reindex`: [shape, the maker's 3D index, the shipped one], read from both meshes' shape lists). Black Marsh's white
# mangrove (01MANGROVEwhite, a giant white tree by Helstrom's Xanmeer at scale 8) names its own mesh's bark shapes
# BSX_1 to BSX_4 and TundraDriftWood01 at 6 to 10; GKB Green Trees ships the same file with those at 1 to 5 and the
# branch cards at 6 to 10, so the maker's snow bark lay over the branch cards as white planes in the crown (F131).
MANGROVE_WHITE = f"{PLUGIN}:000A2B"
STATICS[MANGROVE_WHITE] = {"edid": "ArgoniaMangroveWhite", "copy": "Black Marsh.esm:1B32E2",
                           "reindex": [["BSX_1", 6, 1], ["BSX_2", 7, 2], ["TundraDriftWood01", 8, 3], ["BSX_3", 9, 4],
                                       ["BSX_4", 10, 5],
                                       ["TundraDriftWood01:0 - L1_TundraDriftWood01:0", 0, 6]]}
# Nyhus's wide Ayleid rooms: one shape of these two wall pieces names the maker's dirty wall texture in a folder no
# file of ours is in (textures/bscyrodiil), where every other shape names the same file in the folder he shipped it in
# (textures/igsresources). Ours are copies with that one shape given the shipped file.
AYLEID_DIRTY = f"{PLUGIN}:000C00"
TEXTURE_SETS[AYLEID_DIRTY] = {"edid": "ArgoniaAyleidWallDirty",
                              "diffuse": "textures/igsresources/dungeons/ayleidruins/arwalldirty01.dds",
                              "normal": "textures/igsresources/dungeons/ayleidruins/arwalldirty01_n.dds"}
STATICS[f"{PLUGIN}:000C01"] = {"edid": "ArgoniaAyleidWallExitNarrow", "copy": "Nyhus.esp:0798AE",
                               "swaps": [["Object001:5", 4, AYLEID_DIRTY]]}
STATICS[f"{PLUGIN}:000C02"] = {"edid": "ArgoniaAyleidWallCornerRight", "copy": "Nyhus.esp:073A5C",
                               "swaps": [["Object001:6", 6, AYLEID_DIRTY]]}
# The held one-masted boat (Ships and Boats of Tamriel's Rennen boat, a pack static) with its side's band of carved knotwork
# planed off: the band is a shape of its own, and takes the picture of the plain side planks beside it. Nothing we add is
# Nordic (decision 0006); the pack's other hulls with a mast have the Empire's oars and ferry deck, or are ships.
BOAT_SIDE, PLAIN_BOAT = f"{PLUGIN}:000C20", f"{PLUGIN}:000C21"
TEXTURE_SETS[BOAT_SIDE] = {"edid": "ArgoniaBoatSidePlain",
                           "diffuse": "textures/bstamriel/dungeons/ships/breticships/shipbreticwoodside01.dds",
                           "normal": "textures/bstamriel/dungeons/ships/breticships/shipbreticwoodside01_n.dds"}
STATICS[PLAIN_BOAT] = {"edid": "ArgoniaPlainBoat", "own": True,   # no "copy": a model-only pack has no record
                       "model": "BSTamriel/dungeons/ships/Breticships/shipbreticRennenboat01.nif",
                       "bounds": [[-127, -351, -45], [175, 351, 523]],
                       "swaps": [["Shipwoodside-carved", 0, BOAT_SIDE]]}
# The same for every other carried base whose swaps land on another shape in the shipped mesh: one copy each, its
# `reindex` read from the shipped mesh by `python -m tools.places.own_bases moved --write` into reindex.json (the
# draft check fails a place with a moved swap and names this command).
REINDEX_FILE = Path(__file__).resolve().parent / "reindex.json"
for _k, _r in (json.loads(REINDEX_FILE.read_text()) if REINDEX_FILE.exists() else {}).items():
    # the maker's rows that name no texture set (the engine's NullTextureSet) take our clear set, as the dead Hist's do
    STATICS[_r["key"]] = {"edid": _r["edid"], "copy": _k, "reindex": _r["reindex"], "clear": CLEAR_TXST}
REPLACES = {s["copy"]: k for k, s in STATICS.items() if not s.get("own")}


# The hammock bed (blocks.md, the hammock bed): the held hammocks (Black Marsh North.esp `01hammock`, Journey to Baan
# Malur `SOMRHammock`) are statics with no sleep marker. Journey to Baan Malur's own answer is the one used here: the
# hammock static stays the look and a furniture of the mod's (SOMRHammockLeft, named Hammock, a single sleeper's half
# of vanilla's commonbed01 markers) lies at the same spot. Ours is a copy of that furniture under our name with one
# change: its model is vanilla's invisible lie-down marker (furniture/invisible/laydownmarker01.nif, the same single
# sleep marker as commonbed01), since commonbed01 itself is a fur-covered bed that would show inside the net. A draft
# places it at the hammock's origin, the hammock static beside it unchanged.
HAMMOCK_BED = f"{PLUGIN}:000A10"
FURNITURE = {
    HAMMOCK_BED: {"edid": "ArgoniaHammockBed", "copy": "Journey to Baan Malur.esp:0FFA2B", "name": "Hammock",
                  "model": "furniture/invisible/laydownmarker01.nif", "model_file": "furniture/invisible/laydownmarker01.nif",
                  "bounds": [[-84, -88, 0], [52, 88, 74]], "keywords": ["RaceToScale"]},
}


# Beds without fur (blocks.md, the cloth bed): every framed bed we hold lays its cover as separate pelt parts over a
# straw mattress, a pillow and a frame. Our bed is a copy of the mod's bed furniture (markers, keywords, flags, sleep
# interaction all kept) whose pelt parts' alternate textures (MODS) point at a texture set of a held cloth with that
# cloth's own normal map (a pelt's normal map under a cloth colour still reads as fur). The mesh is never edited.
# Cloths, each a flat weave with its own normal map: the Ashlanders' sleeping-mat sheet (Camp New Zainab, the cloth the
# poor already sleep on) and the game's dyed burlap (natural, green, burgundy, dark blue: the Creation Club resource
# pack's generic burlap). "Bare" lays our clear set over the pelt parts (their alpha test cuts them away whole, as the
# dead Hist's crown), leaving the straw mattress and pillow. Looked at and refused: Skyrim's rugs 07 and 08 (a streaked
# weave over a pelt's folds reads as hide) and Solstheim's Dunmer bedding (plainly Dunmer: Dunmer households take
# Solstheim's own beds, HELD_BEDS).
_BURLAP = "textures/_resourcepack/_genericmaterials/burlap/"
BED_CLOTHS = {   # name: (texture set key, diffuse, normal)
    "Mat": (f"{PLUGIN}:000A30", "textures/vvardenfell/sheet01.dds", "textures/vvardenfell/sheet01_n.dds"),
    "Natural": (f"{PLUGIN}:000A31", _BURLAP + "burlap01natural_d.dds", _BURLAP + "burlap01_n.dds"),
    "Green": (f"{PLUGIN}:000A32", _BURLAP + "burlap01green_d.dds", _BURLAP + "burlap01_n.dds"),
    "Burgundy": (f"{PLUGIN}:000A33", _BURLAP + "burlap01burgundy_d.dds", _BURLAP + "burlap01_n.dds"),
    "Blue": (f"{PLUGIN}:000A34", _BURLAP + "burlap01bluedark_d.dds", _BURLAP + "burlap01_n.dds"),
}
for _n, (_k, _d, _nm) in BED_CLOTHS.items():
    TEXTURE_SETS[_k] = {"edid": f"ArgoniaBedCloth{_n}", "diffuse": _d, "normal": _nm}
BED_CLOTHS["Bare"] = (CLEAR_TXST, TEXTURE_SETS[CLEAR_TXST]["diffuse"], None)

# The frames (stem, source furniture, model, bounds, size, wealth band, the cover's parts as (shape, 3D index), the
# cloths it is made in). Wealth bands are place-people's: rich, middle, poor. Bounds are the model's.
_X1, _X2 = (("Furniture_Bed:6", 6),), (("Furniture_Bed_Double:6", 6),)
BED_FRAMES = (
    ("XanmeerBed", "King of the Murkmire.esp:5DD308", "architecture/xanmeer/furniture/xanmeer_murkmire_bed_covered.nif",
     [[-84, -133, -1], [87, 133, 158]], "single", "rich", _X1, ("Burgundy", "Green", "Blue")),
    ("XanmeerBedDouble", "King of the Murkmire.esp:5DD30B",
     "architecture/xanmeer/furniture/xanmeer_murkmire_bed_covered_double.nif",
     [[-119, -133, -1], [121, 133, 158]], "double", "rich", _X2, ("Burgundy", "Green", "Blue")),
    ("Bed", "King of the Murkmire.esp:0259DB", "argonia/furniture/bedsingle01.nif", [[-84, -92, 0], [87, 90, 74]],
     "single", "middle", (("BedPelt01:0", 2), ("BedPelt01:1", 3), ("BedPelt01:2", 4)), ("Natural", "Burgundy", "Blue", "Bare")),
    ("BedDouble", "King of the Murkmire.esp:0259DE", "argonia/furniture/beddouble01.nif", [[-116, -94, 0], [119, 89, 74]],
     "double", "middle", (("BedPelt01:0", 0), ("BedPelt01:1", 1), ("BedPelt01:2", 2)), ("Natural", "Burgundy", "Blue", "Bare")),
    ("RusticBed", "King of the Murkmire.esp:08EAD8", "argonia/furniture/rusticbed.nif", [[-84, -81, 0], [87, 81, 66]],
     "single", "middle", (("BedPelt01:0", 2), ("BedPelt01:1", 3)), ("Mat", "Natural", "Green", "Bare")),
    ("RusticBedDouble", "King of the Murkmire.esp:B8E6ED", "argonia/furniture/rusticbeddouble.nif",
     [[-116, -80, 0], [119, 76, 66]], "double", "middle", (("BedPelt01:0", 0), ("BedPelt01:1", 1), ("BedPelt01:2", 2)),
     ("Mat", "Natural", "Green", "Bare")),
)
BED_BASE = 0x000A40
BEDS: dict[str, dict] = {}
for _i, (_stem, _src, _model, _bounds, _size, _band, _parts, _cloths) in enumerate(BED_FRAMES):
    for _j, _c in enumerate(_cloths):
        BEDS[f"{PLUGIN}:{BED_BASE + _i * 4 + _j:06X}"] = {
            "edid": f"Argonia{_stem}{_c}", "copy": _src, "name": "Bed", "model": _model, "bounds": _bounds,
            "keywords": ["RaceToScale"], "size": _size, "wealth": "poor" if _c == "Bare" else _band, "cloth": _c,
            "swaps": [[sh, ix, BED_CLOTHS[_c][0]] for sh, ix in _parts]}
FURNITURE.update(BEDS)
# every held bed model whose cover is pelt parts (the frames above and Journey to Baan Malur's Dagon Fel common beds):
# the swap pass reads a base of one of them as fur unless it is ours
FUR_BED_MODELS = {f[2] for f in BED_FRAMES} | {"morrowind/sheogorad/dagon fel/commonbed01.nif",
                                              "morrowind/sheogorad/dagon fel/commonbeddouble01.nif"}

# Beds of the marsh by wealth band, held as they are and ours (place-adapt, the swap pass): rich the Xanmeer stone beds
# in cloth, middle King of the Murkmire's wooden beds in cloth, poor the bare frames and the Ashlanders' cloth sleeping
# mat (Camp New Zainab); Solstheim's Dunmer beds (fur-free as made, Dunmer in look) for Dunmer households.
HELD_BEDS = {
    "SolstheimExpand.esp:047957": {"wealth": "rich", "size": "double", "culture": "dunmer"},
    "SolstheimExpand.esp:07AD0B": {"wealth": "rich", "size": "single", "culture": "dunmer"},
    "CampNewZainab.esp:000036": {"wealth": "poor", "size": "single"},   # the Ashlander cloth sleeping mat (a bedroll)
    HAMMOCK_BED: {"wealth": "poor", "size": "single"},   # placed with a hammock static (blocks.md, the hammock bed)
}


def bed_band(key: str) -> dict | None:
    """A bed's wealth band and size ({wealth, size}) when it is one of the marsh's graded beds, else None."""
    b = BEDS.get(key) or HELD_BEDS.get(key)
    return {"wealth": b["wealth"], "size": b["size"]} if b else None


# Weathered twins (blocks.md, the weathered twin): King of the Murkmire's pattern, one extra static per model with a
# directional material (a layer drawn over the upward-facing surfaces by angle), the model and its alternate textures
# unchanged. Our materials are copies of the mod's MossMaterialArgonia01 (a single-pass colour; the mod's moss colour
# is Dragonborn's MossMaterialSolstheim01's) with the colour set: moss kept as the mod has it, silt a pale grey brown
# (what settles below a waterline), algae a thin bright green. Falloff, thickness and projection are the mod's.
MOSS_MATERIAL, SILT_MATERIAL, ALGAE_MATERIAL, ROCK_MOSS_MATERIAL = (f"{PLUGIN}:000A{n}" for n in ("20", "21", "22", "23"))
# the moss on a rock: Moss Shaders Restored (Nexus SE 55279, Exalderan) puts moss on 28 Skyrim rock statics with
# EVE_ReachMossMaterialObject / EVE_TundraMossMaterialObject, one set of values for all: falloff scale 0.5 and bias 0.55
# (the ruin walls' material has 0.4 and 0.71), noise scale 64 (large blotches across a big rock, not the walls' 1280 fine
# grain) and normal dampener 0.4 (the walls' 0.7). Ours takes those four; colour and projection stay the walls'.
ROCK_MOSS_SET = {"FalloffScale": 0.5, "FalloffBias": 0.55, "NoiseUvScale": 64.0, "NormalDampener": 0.4}
MATERIALS = {
    MOSS_MATERIAL: {"edid": "ArgoniaMoss", "copy": "King of the Murkmire.esp:MossMaterialArgonia01", "set": {}},
    SILT_MATERIAL: {"edid": "ArgoniaSilt", "copy": "King of the Murkmire.esp:MossMaterialArgonia01",
                    "set": {"SinglePassColor": [0.52, 0.47, 0.38]}},
    ALGAE_MATERIAL: {"edid": "ArgoniaAlgae", "copy": "King of the Murkmire.esp:MossMaterialArgonia01",
                     "set": {"SinglePassColor": [0.14, 0.30, 0.10]}},
    ROCK_MOSS_MATERIAL: {"edid": "ArgoniaRockMoss", "copy": "King of the Murkmire.esp:MossMaterialArgonia01",
                         "set": ROCK_MOSS_SET},
}
VARIANTS = (("Moss", MOSS_MATERIAL), ("Silt", SILT_MATERIAL), ("Algae", ALGAE_MATERIAL))
ROCK_VARIANTS = (("Moss", ROCK_MOSS_MATERIAL), ("Silt", SILT_MATERIAL), ("Algae", ALGAE_MATERIAL))
# the first family: the Ayleid, old Imperial and Xanmeer ruin pieces of King of the Murkmire that Black Marsh's ruins
# source (id in the mod, editor id, model, bounds); the angle is the surface slope the layer takes: 90 the mod's
# default, 75 for rubble (docs/research/new-art/ruins-and-weathering.md, R1)
TWIN_FAMILY = (
    ("03A82E", "AYLDExtArch01", "argonia/ayleidruins/exterior/ararch01.nif", [[-62, -267, -523], [62, 267, 937]]),
    ("03A82F", "AYLDExtArch02", "argonia/ayleidruins/exterior/ararch02.nif", [[-62, -267, -523], [62, 267, 832]]),
    ("03A830", "AYLDExtArch03", "argonia/ayleidruins/exterior/ararch03.nif", [[-62, -267, -523], [62, 267, 534]]),
    ("03A831", "AYLDExtArchColumn01", "argonia/ayleidruins/exterior/ararchcolumn01.nif", [[-69, -222, -61], [61, 125, 807]]),
    ("03FB4B", "AYLDExtColumn01", "argonia/ayleidruins/exterior/arcolumn01.nif", [[-146, -146, 0], [146, 146, 729]]),
    ("03A836", "AYLDExtBlock01", "argonia/ayleidruins/exterior/arblock01.nif", [[-96, -96, -30], [96, 96, 32]]),
    ("03A871", "AYLDExtStairs02", "argonia/ayleidruins/exterior/arstairs02.nif", [[-355, -1450, -284], [355, -366, 140]]),
    ("03A877", "AYLDExtTower01", "argonia/ayleidruins/exterior/artower01.nif", [[0, -460, -650], [460, 0, 978]]),
    ("03A86C", "AYLDExtRingOuterWall01", "argonia/ayleidruins/exterior/arringouterwall03.nif", [[645, 1556, 0], [1432, 2036, 552]]),
    ("045C4F", "OldImpExtRuin01", "argonia/imperialruins/redruin1.nif", [[-692, -497, -65], [656, 462, 650]]),
    ("045C50", "OldImpExtRuin02", "argonia/imperialruins/redruin2.nif", [[-1102, -473, -340], [1101, 473, 340]]),
    ("045C51", "OldImpExtRuin03", "argonia/imperialruins/redruin3.nif", [[-486, -505, -629], [472, 519, 611]]),
    ("045C52", "OldImpExtRuin04", "argonia/imperialruins/redruin4.nif", [[-701, -639, -272], [777, 745, 243]]),
    ("045C53", "OldImpExtRuin05", "argonia/imperialruins/redruingate.nif", [[-432, -267, -9], [499, 77, 995]]),
    ("015689", "OldImpRubblePile02", "tesak1243/mwimperialarchitecture/architecture/keep/rubbles/mwimparchrubblepile02.nif", [[-466, -439, -3], [461, 452, 580]]),
    ("015683", "OldImpRubblePiece01", "tesak1243/mwimperialarchitecture/architecture/keep/rubbles/mwimparchrubblepiece01.nif", [[-294, -89, -74], [294, 89, 74]]),
    ("005C85", "OldImpExtRuinWall01", "argonia/xanmeer/rubble/ruinedwall01.nif", [[-18, -469, -453], [21, 121, 573]]),
    ("04B5D8", "XanmeerRubbleFloor03", "argonia/xanmeer/rubble/floorchunk01.nif", [[-280, -246, 0], [256, 286, 19]]),
    ("5E249A", "XanmeerRubbleBlocks05", "architecture/xanmeer/furniture/xanmeer_murkmire_rubblewall1_1.nif", [[-27, -174, -1], [98, 158, 88]]),
    ("01A81C", "AYLDRubble01", "creationclub/_shared/dungeons/ayleidruins/exterior/arextrubble01.nif", [[-466, -439, 55], [461, 452, 292]]),
)
RUBBLE = {"015689", "015683", "04B5D8", "5E249A", "01A81C", "005C85"}
TWIN_BASE = 0x00B000
# the second family: the rocks our world plants most (newworld/story/data/db/region_flora.jsonl density: King of the
# Murkmire's rock bases and Valenwood's mountain trims) among those Moss Shaders Restored gives a moss material, each at
# the surface angle that mod gives it (plugin, id in it, editor id, model, bounds, angle). Their keys follow the ruin
# pieces', so no key moves.
ROCK_FAMILY = (
    ("King of the Murkmire.esp", "03A89E", "ArgoniaRockM01", "landscape/rocks/rockm01.nif", [[-128, -74, -13], [119, 90, 110]], 100),
    ("King of the Murkmire.esp", "065B5C", "ArgoniaRockPileM01Mud", "landscape/rocks/rockpilem01.nif", [[-268, -300, -41], [267, 306, 51]], 90),
    ("King of the Murkmire.esp", "065BD4", "ArgoniaRockPileM02Mud", "landscape/rocks/rockpilem02.nif", [[-180, -244, -34], [202, 231, 67]], 90),
    ("King of the Murkmire.esp", "0ADFE9", "ArgoniaRockPileL01Rainforest", "landscape/rocks/rockpilel01.nif", [[-274, -439, -49], [253, 438, 323]], 90),
    ("King of the Murkmire.esp", "07A3D8", "ArgoniaRockPileL02Rainforest", "landscape/rocks/rockpilel02.nif", [[-465, -415, -83], [445, 491, 90]], 90),
    ("King of the Murkmire.esp", "07524A", "ArgoniaRockPileL03Rainforest", "landscape/rocks/rockpilel03.nif", [[-596, -592, -112], [509, 539, 148]], 90),
    ("King of the Murkmire.esp", "138592", "ArgoniaRockPileS01Mud", "landscape/rocks/rockpiles01.nif", [[-102, -153, -17], [125, 126, 42]], 120),
    ("King of the Murkmire.esp", "36B5B6", "ArgoniaRockPileS02Mud", "landscape/rocks/rockpiles02.nif", [[-121, -133, -22], [129, 118, 56]], 120),
    ("King of the Murkmire.esp", "02ACCB", "ArgoniaRockCliff02MarshGrass", "landscape/rocks/rockcliff02.nif", [[-358, -1157, -27], [659, 1017, 733]], 90),
    ("King of the Murkmire.esp", "02ACCE", "ArgoniaRockCliff05MarshGrass", "landscape/rocks/rockcliff05.nif", [[-447, -969, -72], [667, 972, 838]], 90),
    ("King of the Murkmire.esp", "06AE8A", "ArgoniaRockCliff07Rainforest", "landscape/rocks/rockcliff07.nif", [[-440, -1075, -6], [1037, 1009, 838]], 90),
    ("King of the Murkmire.esp", "02FE30", "ArgoniaMountainTrim03MarshGrass", "landscape/mountains/mountaintrim03.nif", [[-1144, -1128, 38], [1145, 1155, 225]], 90),
    ("Valenwood.esp", "069401", "01MountainTrim01FieldGrass01", "landscape/mountains/mountaintrim01.nif", [[-916, -1118, -144], [916, 1118, 205]], 80),
    ("Valenwood.esp", "069407", "01MountainTrim02Rocks01", "landscape/mountains/mountaintrim02.nif", [[-744, -1126, -88], [787, 1126, 241]], 80),
)


def _twins() -> dict[str, dict]:
    out = {}
    for i, (fid, edid, model, bounds) in enumerate(TWIN_FAMILY):
        for j, (name, mat) in enumerate(VARIANTS, 1):
            out[f"{PLUGIN}:{TWIN_BASE + i * 4 + j:06X}"] = {
                "edid": f"Argonia{edid}{name}", "copy": f"King of the Murkmire.esp:{fid}", "material": mat,
                "angle": 75 if fid in RUBBLE else 90, "model": model, "bounds": bounds}
    for i, (plug, fid, edid, model, bounds, angle) in enumerate(ROCK_FAMILY, len(TWIN_FAMILY)):
        for j, (name, mat) in enumerate(ROCK_VARIANTS, 1):
            out[f"{PLUGIN}:{TWIN_BASE + i * 4 + j:06X}"] = {
                "edid": f"Argonia{edid.removeprefix('Argonia')}{name}", "copy": f"{plug}:{fid}", "material": mat,
                "angle": angle, "model": model, "bounds": bounds}
    return out


TWINS = _twins()


# Model-only packs (asset-only rows with no plugin: Ships and Boats of Tamriel, Incaendo's banners, Morrowind Hlaalu
# Architecture and the others the file names): one static of ours per chosen model, key and bounds in
# newworld/sources/own/pack_statics.json ({key: {edid, model, pack, bounds}}; keys ArgoniaOwn.esp:00C000 up), the model
# path as the pack lays it under meshes/. The writer makes a plain static of that model (kind "modelstatic").
PACK_FILE = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "own" / "pack_statics.json"
PACK_STATICS = json.loads(PACK_FILE.read_text()) if PACK_FILE.exists() else {}
# The statics of a place built whole by the owner's city kit (tools/places/kit_intake.py): one model of ours each, in
# the kit block of keys, written by the build as the pack statics are (a `modelstatic` under the place's form ids)
KIT_STATICS = kit_table.read()
# the record a kit door copies (its sounds, flags and the name the crosshair shows): Skyrim.esm's Imperial "Wooden
# Door" (ImpDoorExtSingleSmallLoad01), as the load order's winner has it; a kit row's own `copy` overrides it
KIT_DOOR_COPY = "Skyrim.esm:04E33D"
# A held model whose rigid body the game drops at cell load is placed as its still copy (tools/newart/still.py)
STILL_FILE = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "own" / "still_models.json"
_STILL_SPEC = json.loads(STILL_FILE.read_text()) if STILL_FILE.exists() else {}
STILL = {m.lower() for m in _STILL_SPEC.get("models", [])}
# Another plugin's base set to stay whose placed copies are hung inside one another (tools/places/draft/falls.py): every
# ref of it takes a pack static of ours over its still copy
STILL_REPLACES: dict[str, str] = _STILL_SPEC.get("replaces", {})
# a base listed in "sway_bases" places the model's swaying copy instead (hinged to a fixed body as Bethesda's shop
# signs hang), where the model has one ("sway"); every other base its still copy
SWAY = {m.lower() for m in _STILL_SPEC.get("sway", {})}
SWAY_BASES = set(_STILL_SPEC.get("sway_bases", []))


def still_model(model: str, key: str | None = None) -> str:
    """The model a static of ours places: the held one, or its still copy where the held one's body falls, or its
    swaying copy where the base is one of the swaying ones."""
    m = model.replace("\\", "/").lower()
    if key in SWAY_BASES and m in SWAY:
        return f"argonia/sway/{m}"
    return f"argonia/still/{m}" if m in STILL else model


for _t in PACK_STATICS.values():
    _t["held"] = _t["model"]; _t["model"] = still_model(_t["model"])
PACK_STATICS.update({k: {**t, "held": t["model"]} for k, t in KIT_STATICS.items()})


# The factions' banners (docs/phases/nw-art.md A6; records newworld/sources/art/faction-banners.json): a static of ours
# over Incaendo's held banner model (a model-only pack, so a "modelstatic"), its one cloth shape's alternate texture
# swapped to a texture set of our painted cloth (tools/newart/banners.py, made on the machine) and the held cloth's own
# normal map. Each row carries what the piece index tells a drafter: whose it is, where it hangs and what it replaces.
BANNER_FILE = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "art" / "faction-banners.json"
BANNERS: dict[str, dict] = {}
if BANNER_FILE.exists():
    _bspec = json.loads(BANNER_FILE.read_text())
    _bpack = {t["held"].lower(): t for t in PACK_STATICS.values()}
    for _p in _bspec["pieces"]:
        _model = _p["model"].removeprefix("meshes/")
        TEXTURE_SETS[_p["txst"]] = {"edid": _p["edid"] + "Cloth", "diffuse": f"textures/argonia/banners/{_p['id']}.dds",
                                    "normal": _p.get("normal") or _bspec["normal"]}
        # a held plugin's banner model (a mod's banner given our mark) carries its own bounds; Incaendo's are pack statics
        _mb = (still_model(_model, _p["key"]), _p["bounds"]) if _p.get("bounds") else (_bpack[_model]["model"], _bpack[_model]["bounds"])
        BANNERS[_p["key"]] = {"edid": _p["edid"], "name": _p["name"], "model": _mb[0],
                              "bounds": _mb[1], "swaps": [[*_bspec["shape"], _p["txst"]]],
                              "faction": _p["faction"], "shown": _p["shown"], "where": _p["where"],
                              "shown_name": _p.get("shown_name") or _p["faction"],
                              "replaces": _p["replaces"], "look": _p["look"], "line": _p["line"]}


# The made trade signs (docs/phases/nw-art.md A7; records newworld/sources/art/trade-marks.json, `build`): the six marks
# on Mud Mother Grove's woven disc, the trade banners (Incaendo's banner 42 in four materials, each with the six trades'
# emblems) and the Topal Bay Company's board, each a static of ours over the held model with its one painted shape
# swapped to a texture set of our texture (tools/newart/signs.py, made on the machine). Each row carries what the piece
# index tells a drafter: the trade, the material, whose hand it reads as, where it serves and how it hangs.
SIGN_FILE = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "art" / "trade-marks.json"
SIGNS: dict[str, dict] = {}
if SIGN_FILE.exists():
    _sb = json.loads(SIGN_FILE.read_text()).get("build")
    if _sb:
        _d, _b = _sb["disc"], _sb["banner"]
        for _p in _sb["discs"]:
            TEXTURE_SETS[_p["txst"]] = {"edid": _p["edid"] + "Face", "diffuse": f"textures/argonia/signs/{_p['id']}.dds", "normal": _d["normal"]}
            SIGNS[_p["key"]] = {"edid": _p["edid"], "name": _p["name"], "model": still_model(_d["model"], _p["key"]), "bounds": _d["bounds"],
                                "swaps": [[*_d["shape"], _p["txst"]]],
                                "about": f"Argonian trade sign, woven disc sign: {_p['name'].split(': ', 1)[1]}; a painted woven reed disc in the Argonian hand, "
                                         f"for Argonian and BM&V towns; hangs as {_d['hang']}"}
        _bpack = {t["held"].lower(): t for t in PACK_STATICS.values()}
        for _m, _mat in _b["materials"].items():
            _nrm = f"textures/argonia/signs/ban-{_m}-n.dds"
            for _t in _b["trades"]:
                _key = f"{PLUGIN}:{_mat['key0'] + _t['n']:06X}"; _tx = f"{PLUGIN}:{_mat['txst0'] + _t['n']:06X}"
                _edid = _t["edid"].format(Material=_mat["Name"]); _name = _t["name"].format(material=_mat["label"])
                TEXTURE_SETS[_tx] = {"edid": _edid + "Cloth", "diffuse": f"textures/argonia/signs/ban-{_m}-{_t['trade']}.dds", "normal": _nrm}
                SIGNS[_key] = {"edid": _edid, "name": _name, "model": _bpack[_b["model"].lower()]["model"], "bounds": _bpack[_b["model"].lower()]["bounds"],
                               "swaps": [[*_b["shape"], _tx]],
                               "about": f"Argonian trade banner, {_mat['label']}: {_name.split(': ', 1)[1]}; a {_mat['label']} hanging with the trade's mark, "
                                        f"a second kind of Argonian shop sign beside the woven disc; serves {_mat['serves']}; hangs as {_b['hang']}"}
        _bd = _sb["board"]
        TEXTURE_SETS[_bd["txst"]] = {"edid": _bd["edid"] + "Face", "diffuse": f"textures/argonia/signs/{_bd['id']}.dds", "normal": _bd["normal"]}
        SIGNS[_bd["key"]] = {"edid": _bd["edid"], "name": _bd["name"], "model": _bd["model"], "bounds": _bd["bounds"], "swaps": [[*_bd["shape"], _bd["txst"]]],
                             "shown_name": _bd.get("shown_name"),
                             "about": f"Company sign, the Topal Bay Company factor's shop sign: the Company's ship on a hanging timber board (Imperial and Nordic timber style); hangs at {_bd['where']}, with its own post and beam"}

def _swap_rows(st: dict) -> list[dict]:
    """A static's own swaps as catalogue alt_tex rows."""
    return [{"shape": sh, "index": ix, "txst": t, "edid": TEXTURE_SETS[t]["edid"],
             "textures": {"diffuse": TEXTURE_SETS[t]["diffuse"], "normal": TEXTURE_SETS[t].get("normal")}}
            for sh, ix, t in st.get("swaps") or []]


def alt_tex(key: str, alt: list[dict] | None) -> list[dict] | None:
    """A base's alternate textures as the game will draw them with our plugin: a replaced base's rows take their shape's
    place in the shipped mesh (`reindex`), those that resolve to no texture set take our clear set, and its swaps take
    their sets. A palette piece placed under other textures (sign-palette.json `textures`: a signpost arm's board in
    plain wood, never the town its maker painted on it) draws them on that shape."""
    if key in RETEXTURE:
        return [{**a, "txst": f"palette:{key}:{a.get('shape')}", "edid": "Plain" + "".join(c for c in str(a.get("shape")) if c.isalnum()),
                 "textures": RETEXTURE[key][a["shape"]]} if a.get("shape") in RETEXTURE[key] else a for a in alt or []]
    if key not in REPLACES:
        return alt
    st = STATICS[REPLACES[key]]
    moved = {(sh, a): b for sh, a, b in st.get("reindex") or []}
    rows = [{**a, "index": moved.get((a.get("shape"), a.get("index")), a.get("index"))} for a in alt or []]
    if st.get("clear"):
        t = TEXTURE_SETS[st["clear"]]
        rows = [a if a.get("textures") else {**a, "txst": st["clear"], "edid": t["edid"],
                                             "textures": {"diffuse": t["diffuse"], "normal": None}} for a in rows]
    swaps = _swap_rows(st)
    have = {(x["shape"], x["index"]) for x in swaps}
    return [a for a in rows if (a.get("shape"), a.get("index")) not in have] + swaps


def moved_shapes(key: str, model: str, rows: list[dict] | None, read) -> list[str]:
    """Each alternate texture of base `key` (its rows as our plugin draws them: `alt_tex`) whose named shape stands at
    another 3D index in `model`, the mesh the game loads (`read(model) -> bytes`): the texture lands on another shape
    there (F131: the white mangrove's snow bark on its branch cards)."""
    from tools.navmesh.nif import Nif
    b = read(model)
    if not b:
        return []
    sh = Nif(b).shapes()
    out = []
    for a in rows or []:
        name, ix = a.get("shape"), a.get("index")
        here = sh[ix] if ix is not None and ix < len(sh) else None
        if name and here != name and name in sh:
            out.append(f"{key}: its texture for {name!r} (3D index {ix}) lands on {here!r}; that shape is at "
                       f"{sh.index(name)} in {model}")
    return out


def own_copy(key: str) -> str:
    """The form id name of a place's copy of a kit's own thing (a static, a chest, a door leaf)."""
    return f"stat:own:{key}"


def is_own(key: str) -> bool:
    return str(key).startswith(PLUGIN + ":")


def key_of_copy(edid: str | None) -> str | None:
    """The key of ours a place's built copy was made from, by the copy's editor id (ours + "_" + the place), or None.
    A built ref names the place's copy; what it is drawn with (its texture swaps) is the key's."""
    stem = str(edid or "").rsplit("_", 1)[0]
    return next((k for table in (STATICS, ACTIVATORS) for k, s in table.items() if s.get("edid") == stem), None)


def look(water_key: str) -> dict:
    """A water of ours as the catalogue's `water` entry (what the studio shades a placed water from)."""
    w = WATER[water_key]
    s = w["set"]
    return {"edid": w["edid"], "shallow": s["ShallowColor"], "deep": s["DeepColor"], "reflect": s["ReflectionColor"],
            "opacity": s["Opacity"], "reflectivity": s["WaterReflectivity"], "fresnel": s["WaterFresnel"],
            "fog_far": s["FogAboveWaterDistanceFarPlane"]}


def own_rows() -> list[dict]:
    """The catalogue rows of our own placed bases, each the caller's own copy."""
    of = ACTIVATORS, FURNITURE, TWINS, STATICS, PACK_STATICS, BANNERS, SIGNS, HARVESTS, CROPS
    return [dict(b) for b in _own_rows(tuple((id(t), len(t)) for t in of))]


@functools.lru_cache(maxsize=1)
def _own_rows(_of: tuple) -> list[dict]:
    """Made once a run: a draft check asked for them 189 times, a fortieth of a second each."""
    return [{"key": k, "edid": a["edid"], "type": "ACTI", "model": a["model"], "bounds": a["bounds"],
             "name": None, "plugin": PLUGIN, "keywords": [], "water": look(a["water"])} for k, a in ACTIVATORS.items()] + [
        {"key": k, "edid": f["edid"], "type": "FURN", "model": f["model"], "bounds": f["bounds"], "name": f["name"],
         "plugin": PLUGIN, "keywords": f["keywords"]} | ({"alt_tex": _swap_rows(f)} if f.get("swaps") else {})
        for k, f in FURNITURE.items()] + [
        {"key": k, "edid": t["edid"], "type": "STAT", "model": t["model"], "bounds": t["bounds"], "name": None,
         "plugin": PLUGIN, "keywords": []} for k, t in TWINS.items()] + [
        {"key": k, "edid": t["edid"], "type": "STAT", "model": t["model"], "bounds": t["bounds"], "name": None,
         "plugin": PLUGIN, "keywords": [], "alt_tex": _swap_rows(t)} for k, t in STATICS.items() if t.get("own")] + [
        {"key": k, "edid": t["edid"], "type": t["sig"] if t.get("sig") in ("FURN", "CONT") else "STAT", "model": t["model"], "bounds": t["bounds"], "name": t.get("name"),
         "plugin": PLUGIN, "keywords": [], **({"about": t["about"]} if t.get("about") else {})} for k, t in PACK_STATICS.items()] + [
        {"key": k, "edid": t["edid"], "type": "STAT", "model": t["model"], "bounds": t["bounds"], "name": t["name"],
         "plugin": PLUGIN, "keywords": [], "alt_tex": _swap_rows(t),
         "about": f"faction banner of {t['faction']}, a faction of ours ({t['look']}); {t['shown']}; hangs at {t['where']}; replaces {t['replaces']}"}
        for k, t in BANNERS.items()] + [
        {"key": k, "edid": t["edid"], "type": "STAT", "model": t["model"], "bounds": t["bounds"], "name": t["name"],
         "plugin": PLUGIN, "keywords": [], "alt_tex": _swap_rows(t), "about": t["about"]} for k, t in SIGNS.items()] + [
        {"key": k, "edid": h["edid"], "type": "ACTI", "model": h["model"], "bounds": h["bounds"],
         "name": POTIONS[h["potion"]]["name"], "plugin": PLUGIN, "keywords": []} for k, h in HARVESTS.items()] + [
        {"key": k, "edid": c["edid"], "type": "FLOR", "model": c["model"], "bounds": c["bounds"],
         "name": POTIONS[c["potion"]]["name"], "plugin": PLUGIN, "keywords": [], "alt_tex": _swap_rows(c)} for k, c in CROPS.items()]


# Every other banner and sign of the palette (newworld/sources/art/sign-palette.json, a row with `shown_name`): a held
# piece or a pack static of ours, placed as a named activator over its own model so the crosshair shows its name alone
PALETTE_FILE = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "art" / "sign-palette.json"
NAMED: dict[str, str] = {}
# a piece each placing of which names its own way (`named_by_ref`: a direction post and its arms): the ref's `shown`
# is what the crosshair shows on it ("To the Hist Square"), the row's `shown_name` when it has none
BY_REF: set[str] = set()
# a piece drawn under other textures than its maker's (`textures`: {shape: {diffuse, normal}})
RETEXTURE: dict[str, dict] = {}
if PALETTE_FILE.exists():
    for _p in json.loads(PALETTE_FILE.read_text()).get("pieces", []):
        if _p.get("shown_name") and _p["key"] not in SIGNS and _p["key"] not in BANNERS:
            NAMED[_p["key"]] = _p["shown_name"]
        if _p.get("named_by_ref"):
            BY_REF.add(_p["key"])
        if _p.get("textures"):
            RETEXTURE[_p["key"]] = _p["textures"]
_SHOWN = {}
if PALETTE_FILE.exists():
    _SHOWN = {p["key"]: p["shown_name"] for p in json.loads(PALETTE_FILE.read_text()).get("pieces", []) if p.get("shown_name")}


def shown_name(key: str) -> str:
    """What the crosshair shows on a sign or banner, as it shows a named thing: what it stands for, the name alone. A
    faction banner is "Banner of <its faction>" ("Banner of the Xeech-Leel"), a trade sign the trade it offers
    ("General trader"), another palette piece its row's `shown_name` ("Elders' house")."""
    if key in BANNERS:
        return BANNERS[key]["shown_name"]
    if key in SIGNS:
        if SIGNS[key].get("shown_name"):
            return SIGNS[key]["shown_name"]
    elif key in _SHOWN:
        return _SHOWN[key]
    n = SIGNS[key]["name"].split(": ", 1)[-1]
    return n[:1].upper() + n[1:]


def own_name(key: str, ref: dict) -> str:
    """What the crosshair shows on one placing of a named palette piece: the ref's own `shown` where the piece names
    its way by the ref (a direction post's arm, `named_by_ref`), else the piece's `shown_name`."""
    return (ref.get("shown") if key in BY_REF else None) or NAMED[key]


def named_model(key: str) -> tuple[str, list, list] | None:
    """The model (its still or swaying copy where it has one), bounds and alternate textures (the catalogue's alt_tex
    rows: a held banner's painted cloth) a named palette piece is placed with."""
    if key in PACK_STATICS:
        return PACK_STATICS[key]["model"], PACK_STATICS[key]["bounds"], []
    from tools.places.draft import io
    row = io.catalogue_bases({key}).get(key)
    if not row or not row.get("model"):
        return None
    return still_model(row["model"], key), row.get("bounds"), alt_tex(key, row.get("alt_tex")) or []


def plan_own(refs: list[dict], ids, place_id: str, rooms: list[dict] | tuple = ()) -> list[dict]:
    """The records of ours one place needs, under the place's form ids (`ids(name)` -> its form key), and every ref
    whose base is ours, and every room (`rooms`) whose water type is, swapped to the place's copy (editor id: ours + "_"
    + the place). Returns the writer's rows."""
    tag = "".join(c for c in place_id.title() if c.isalnum())
    for r in refs:   # a replaced base (a dead Hist of the mod's, the Sleeping Tree's spigot): the ref takes our copy
        if r.get("base") in REPLACES:
            r["base"] = REPLACES[r["base"]]
        elif r.get("base") in HARVEST_REPLACES:
            r["base"] = HARVEST_REPLACES[r["base"]]
        elif r.get("base") in STILL_REPLACES:
            r["base"] = STILL_REPLACES[r["base"]]
    # a stocked chest's ref already holds its stock copy, which is made from our own: that one is needed too
    used = sorted({k for r in refs for k in (r.get("base"), r.get("stock_base_from"))
                   if is_own(k or "") and k not in NAMED})
    out, fk = [], {}
    # a palette banner or sign that is not one of ours made: a named activator over its own model, no script
    named_refs = [r for r in refs if r.get("base") in NAMED]
    for k in sorted({r["base"] for r in named_refs}):
        got = named_model(k)
        if not got:
            continue
        swaps = []
        for at in got[2]:   # the held piece's own painted cloth or board, as a texture set of ours
            tk = f"txst:sign:{at['txst']}"
            if tk not in fk:
                fk[tk] = ids(tk)
                tx = at.get("textures") or {}
                out.append({"kind": "txst", "fk": fk[tk], "edid": f"ArgoniaSign{at.get('edid') or ''}_{tag}",
                            "diffuse": tx.get("diffuse")} | ({"normal": tx["normal"]} if tx.get("normal") else {}))
            swaps.append([at["shape"], at["index"], fk[tk]])
        # one record a name: a direction post's arm "To the Hist Square" is its own record beside "To the Xanmeer"
        names = sorted({own_name(k, r) for r in named_refs if r["base"] == k})
        for name in names:
            nk = k if name == NAMED[k] else f"{k}|{name}"
            fk[nk] = ids(f"acti:sign:{k}" if nk == k else f"acti:sign:{k}:{name}")
            out.append({"kind": "modelactivator", "fk": fk[nk], "edid": f"ArgoniaSign{''.join(c for c in name.title() if c.isalnum())}{'' if nk == k else k[-6:]}_{tag}",
                        "model": got[0], "bounds": got[1], "name": name} | ({"swaps": swaps} if swaps else {}))
    for r in named_refs:
        name = own_name(r["base"], r)
        nk = r["base"] if name == NAMED[r["base"]] else f"{r['base']}|{name}"
        if nk in fk:
            r["base"] = fk[nk]
    for k in [u for u in used if u in STATICS]:
        s = STATICS[k]
        for tk in ([s["clear"]] if s.get("clear") else []) + [t for _, _, t in s.get("swaps") or []]:
            if tk not in fk:
                fk[tk] = ids(f"txst:own:{tk}")
                t = TEXTURE_SETS[tk]
                out.append({"kind": "txst", "fk": fk[tk], "edid": f"{t['edid']}_{tag}", "diffuse": t["diffuse"]}
                           | ({"normal": t["normal"]} if t.get("normal") else {}))
        fk[k] = ids(f"stat:own:{k}")
        # a static over a model-only pack's mesh has no record to copy: a plain static of that model, its swaps on it
        head = ({"kind": "static", "copy": s["copy"]} if s.get("copy")
                else {"kind": "modelstatic", "model": s["model"], "bounds": s["bounds"]})
        out.append({**head, "fk": fk[k], "edid": f"{s['edid']}_{tag}"}
                   | ({"clear": fk[s["clear"]]} if s.get("clear") else {})
                   | ({"reindex": s["reindex"]} if s.get("reindex") else {})
                   | ({"swaps": [[sh, ix, fk[t]] for sh, ix, t in s["swaps"]]} if s.get("swaps") else {}))
    wet = [I["water"] for I in rooms if is_own((I.get("water") or {}).get("type") or "")]
    for wk in dict.fromkeys([ACTIVATORS[u]["water"] for u in used if u in ACTIVATORS] + [w["type"] for w in wet]):
        fk[wk] = ids(f"watr:own:{wk}")
        out.append({"kind": "water", "fk": fk[wk], "edid": f"{WATER[wk]['edid']}_{tag}", "copy": WATER[wk]["copy"],
                    "set": WATER[wk]["set"]})
    for w in wet:
        w["type"] = fk[w["type"]]
    for k in [u for u in used if u in ACTIVATORS]:
        a = ACTIVATORS[k]
        fk[k] = ids(f"acti:own:{k}")
        out.append({"kind": "activator", "fk": fk[k], "edid": f"{a['edid']}_{tag}", "model_from": a["model_from"], "water": fk[a["water"]]}
                   | ({"model": a["model"], "bounds": a["bounds"]} if a.get("own_model") else {}))
    for k in [u for u in used if u in HARVESTS or u in CROPS]:
        h = HARVESTS.get(k) or CROPS[k]
        pk, pt = h["potion"], POTIONS[h["potion"]]
        if pk not in fk:
            fk[pk] = ids(f"alch:own:{pk}")
            out.append({"kind": "potion", "fk": fk[pk], "edid": f"{pt['edid']}_{tag}", "copy": pt["copy"],
                        "name": pt["name"], "effects": pt["effects"]} | ({"model": pt["model"]} if pt.get("model") else {}))
        if k in CROPS:
            for tk in sorted({t for _, _, t in h.get("swaps") or []} - set(fk)):
                fk[tk] = ids(f"txst:own:{tk}")
                out.append({"kind": "txst", "fk": fk[tk], "edid": f"{TEXTURE_SETS[tk]['edid']}_{tag}",
                            "diffuse": TEXTURE_SETS[tk]["diffuse"], "normal": TEXTURE_SETS[tk]["normal"]})
            fk[k] = ids(f"flor:own:{k}")
            out.append({"kind": "crop", "fk": fk[k], "edid": f"{h['edid']}_{tag}", "copy": h["copy"], "name": pt["name"],
                        "model": h["model"], "bounds": h["bounds"], "potion": fk[pk],
                        "swaps": [[sh, ix, fk[t]] for sh, ix, t in h.get("swaps") or []]})
            continue
        fk[k] = ids(f"acti:own:{k}")
        out.append({"kind": "harvest", "fk": fk[k], "edid": f"{h['edid']}_{tag}", "copy": h["copy"],
                    "property": h["property"], "potion": fk[pk]})
    for k in [u for u in used if u in FURNITURE]:
        f = FURNITURE[k]
        for tk in [t for _, _, t in f.get("swaps") or []]:
            if tk not in fk:
                fk[tk] = ids(f"txst:own:{tk}")
                t = TEXTURE_SETS[tk]
                out.append({"kind": "txst", "fk": fk[tk], "edid": f"{t['edid']}_{tag}", "diffuse": t["diffuse"]}
                           | ({"normal": t["normal"]} if t.get("normal") else {}))
        fk[k] = ids(f"furn:own:{k}")
        out.append({"kind": "furniture", "fk": fk[k], "edid": f"{f['edid']}_{tag}", "copy": f["copy"]}
                   | ({"swaps": [[sh, ix, fk[t]] for sh, ix, t in f["swaps"]]} if f.get("swaps") else {})
                   | ({"model_file": f["model_file"]} if f.get("model_file") else {}))
    for k in [u for u in used if u in TWINS]:
        t = TWINS[k]
        if t["material"] not in fk:
            m = MATERIALS[t["material"]]
            fk[t["material"]] = ids(f"mato:own:{t['material']}")
            out.append({"kind": "material", "fk": fk[t["material"]], "edid": f"{m['edid']}_{tag}", "copy": m["copy"],
                        "set": m["set"]})
        fk[k] = ids(f"stat:own:{k}")
        out.append({"kind": "static", "fk": fk[k], "edid": f"{t['edid']}_{tag}", "copy": t["copy"],
                    "material": fk[t["material"]], "angle": t["angle"]})
    for k in [u for u in used if u in PACK_STATICS]:
        t = PACK_STATICS[k]
        fk[k] = ids(own_copy(k))
        if t.get("sig") == "DOOR":   # a kit's door leaf: a door record of ours over its model, the sounds of KIT_DOOR_COPY
            out.append({"kind": "modeldoor", "fk": fk[k], "edid": f"{t['edid']}_{tag}", "model": t["model"],
                        "bounds": t["bounds"], "copy": t.get("copy") or KIT_DOOR_COPY})
            continue
        if t.get("sig") in ("FURN", "CONT"):    # a new look of a usable thing: a copy of the held record, our model
            out.append({"kind": "furniture" if t["sig"] == "FURN" else "container", "fk": fk[k], "edid": f"{t['edid']}_{tag}",
                        "copy": t["copy"], "model_file": t["model"], "bounds": t["bounds"]})
            continue
        out.append({"kind": "modelstatic", "fk": fk[k], "edid": f"{t['edid']}_{tag}", "model": t["model"], "bounds": t["bounds"]})
    for k in [u for u in used if u in BANNERS or u in SIGNS]:
        t = BANNERS.get(k) or SIGNS[k]
        for tk in [s for _, _, s in t["swaps"]]:
            if tk not in fk:
                fk[tk] = ids(f"txst:own:{tk}")
                ts = TEXTURE_SETS[tk]
                out.append({"kind": "txst", "fk": fk[tk], "edid": f"{ts['edid']}_{tag}", "diffuse": ts["diffuse"],
                            "normal": ts["normal"]})
        fk[k] = ids(f"stat:own:{k}")
        # a named activator with no script: the crosshair shows what it stands for, activating it does nothing
        out.append({"kind": "modelactivator", "fk": fk[k], "edid": f"{t['edid']}_{tag}", "model": t["model"], "bounds": t["bounds"],
                    "name": shown_name(k), "swaps": [[sh, ix, fk[s]] for sh, ix, s in t["swaps"]]})
    for r in refs:
        if r.get("base") in fk:
            r["base"] = fk[r["base"]]
    # a base of ours with no row (a kit's refs taken without its kit_statics file) is the plan's fault to say, never the
    # writer's, which finds no plugin of that name once every place is planned
    left = sorted({r["base"] for r in refs if str(r.get("base")).startswith(PLUGIN)})
    if left:
        raise ValueError(f"{place_id}: no row of ours makes {', '.join(left[:6])}: a kit's pieces are rows of "
                         "newworld/sources/own/kit_statics/<kit>.json, which lands with the place's refs")
    return out


def furniture_check(keys=None) -> list[dict]:
    """Each furniture of ours (the beds, the hammock) made as the writer makes it and compared with its source field by
    field (ArgoniaPlacesBuild ownfurn, Own.Check): one row each with fields_equal, model_file_equal, model_data_equal,
    other_alt_equal and the swaps it carries."""
    import tempfile
    from tools.places import build
    rows = [{"edid": f["edid"], "copy": f["copy"]} | ({"swaps": [[sh, ix, t] for sh, ix, t in f["swaps"]]}
                                                     if f.get("swaps") else {})
            | ({"model_file": f["model_file"]} if f.get("model_file") else {})
            for k, f in FURNITURE.items() if keys is None or k in keys]
    build.build_tool()
    with tempfile.TemporaryDirectory() as d:
        src, out = Path(d) / "rows.json", Path(d) / "out.json"
        src.write_text(json.dumps(rows))
        build.tool("ownfurn", str(src), str(out))
        return json.loads(out.read_text())


def texture_files_missing() -> list[str]:
    """Every texture path our texture sets name that resolves to no file in the load order (loose or archive); our
    derived textures (textures/argonia/) are made on the machine and are left out."""
    from tools.places.assets.resolve import default, norm
    r = default()
    return sorted({p for t in TEXTURE_SETS.values() for p in (t["diffuse"], t.get("normal")) if p
                   and not p.startswith("textures/argonia/") and r.where(norm(p, "textures")) is None})


def moved_audit(places: list[str] | None = None) -> list[str]:
    """`python -m tools.places.own_bases moved [place ...]`: every base a place uses whose texture swaps, as our plugin
    draws them, land on another shape in the mesh the game loads (moved_shapes), with the places that use it."""
    import glob
    from tools.places.assets.resolve import default
    from tools.places.draft import io
    r = default()
    used: dict = {}
    for f in sorted(glob.glob(str(io.PLACES / "*" / "spaces" / "*" / "refs.jsonl"))):
        pid = Path(f).parents[2].name
        if places and pid not in places:
            continue
        for ln in open(f, encoding="utf-8"):
            row = json.loads(ln) if ln.strip() else {}
            if row.get("base") and not row.get("removed"):
                used.setdefault(row["base"], set()).add(pid)
    rows = io.catalogue_bases(set(used))
    out = []
    for k in sorted(used):
        b = rows.get(k) or {}
        if b.get("alt_tex") and b.get("model"):
            for m in moved_shapes(k, b["model"], alt_tex(k, b["alt_tex"]),
                                  lambda p: r.read("meshes\\" + p.replace("/", "\\"))):
                out.append(f"{', '.join(sorted(used[k]))}: {m}")
    return out


def write_reindex() -> int:
    """Each carried base of every place whose swaps land on another shape in the shipped mesh gets a copy in
    reindex.json: its swaps moved to their named shapes' places there (a key of ours kept once given). Returns how
    many bases it holds."""
    import glob
    from tools.navmesh.nif import Nif
    from tools.places.assets.resolve import default
    from tools.places.draft import io
    r = default()
    have = json.loads(REINDEX_FILE.read_text()) if REINDEX_FILE.exists() else {}
    used = {json.loads(ln).get("base") for f in glob.glob(str(io.PLACES / "*" / "spaces" / "*" / "refs.jsonl"))
            for ln in open(f, encoding="utf-8") if ln.strip()} - {None}
    rows = io.catalogue_bases(used)
    taken = {int(k.rsplit(":", 1)[1], 16) for k in STATICS} | {int(v["key"].rsplit(":", 1)[1], 16) for v in have.values()}
    for k in sorted(used):
        b = rows.get(k) or {}
        if not (b.get("alt_tex") and b.get("model")) or (k in REPLACES and k not in have) or is_own(k):
            continue
        data = r.read("meshes\\" + b["model"].replace("/", "\\"))
        if not data:
            continue
        sh = Nif(data).shapes()
        moves = [[a["shape"], a["index"], sh.index(a["shape"])] for a in b["alt_tex"]
                 if a.get("shape") in sh and (a["index"] >= len(sh) or sh[a["index"]] != a["shape"])]
        if not moves:
            have.pop(k, None)
            continue
        key = have.get(k, {}).get("key")
        if not key:
            n = next(i for i in range(0xB00, 0xFFF) if i not in taken)
            taken.add(n)
            key = f"{PLUGIN}:{n:06X}"
        stem = "".join(c for c in str(b.get("edid") or "Static") if c.isalnum())
        have[k] = {"key": key, "edid": f"{stem if stem.startswith('Argonia') else 'Argonia' + stem}Shipped",
                   "reindex": moves}
    REINDEX_FILE.write_text(json.dumps(dict(sorted(have.items())), indent=1) + "\n")
    return len(have)


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["moved"] and "--write" in sys.argv:
        print(f"reindex.json: {write_reindex()} carried bases drawn by a copy with their swaps on their shapes")
    elif sys.argv[1:2] == ["moved"]:
        got = moved_audit(sys.argv[2:])
        print("\n".join(got) or "none")
        print(f"{len(got)} texture swaps land on another shape")
