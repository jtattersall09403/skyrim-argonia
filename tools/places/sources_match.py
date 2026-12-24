"""python -m tools.places sources-match

Matches every place of ours (newworld/story/data/db/place.jsonl) to the mined candidate source places
(out/newworld/sources/mined/*.jsonl, `python -m tools.places sources-mine`) and writes the committed match:

- newworld/sources/source_match/source_place.jsonl  every source place that is allocated or an alternate, its signals
- newworld/sources/source_match/place_source.jsonl  per place: rank 0 the allocated source (the first match gives each place its own; a pin may share one),
  ranks 1-3 the next most similar (may be shared), each with its score and the score's parts; rank 0 also carries
  the record's population (never the source's residents; decision 0040)
- newworld/places/sources_mined.jsonl                each of those sources as an extractor row, so
  `python -m tools.places extract <source_id>` (or `source <place_id>`) writes its bundle on demand; the row of a
  source a drafted place stands on stays, matched or not (sources_in_use.py)
- out/newworld/sources/ranked.json                   the top ten per place and the run's numbers, for the page

Similarity is a weighted sum of explainable parts (WEIGHTS): kind (KIND_FIT), the text of the summary against the
candidate's description (bge-small, tools/places/search/embed.py), size, status, culture or tileset, water and
interior. The allocation is one linear assignment (scipy) whose cost is (1 - score) times the place's importance
weight, so a major place gets the most similar source. Fixed: FIXED (a drafted place keeps its source, or a place
is given a source by hand); excluded: EXCLUDE (the owner did not like BM&V's Lilmoth).

    python -m tools.places sources-match --pin <place_id>...   apply FIXED to those places in the committed match
                                                               without re-matching the rest
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.places import sources_in_use
from tools.places.bundle import REPO
from tools.places.sources_mine import GROUPS, OUT as MINED

DB = REPO / "newworld" / "story" / "data" / "db"
MATCH = REPO / "newworld" / "sources" / "source_match"
ROWS = REPO / "newworld" / "places" / "sources_mined.jsonl"
RANKED = REPO / "out" / "newworld" / "sources" / "ranked.json"

WEIGHTS = {"kind": 0.38, "text": 0.14, "size": 0.14, "status": 0.10, "culture": 0.10, "water": 0.08, "interior": 0.06}
NAME_BONUS = 0.3            # the same place by name, over the weighted parts
NAME_GROUPS = {"bmv", "kotm"}   # the Black Marsh mods: a shared name there is the same place
IMPORTANCE_WEIGHT = {1: 1.0, 2: 1.5, 3: 2.5, 4: 4.0, 5: 6.0}
FIXED = {"helstrom": ("bmv.helstrom", re.compile(r"^blackmarsh\.cluster\.helstrom\.")),
         "yulca": ("blackmarsh.cluster.murkmire.-23.20", re.compile(r"^blackmarsh\.cluster\.murkmire\.-23\.20$")),
         "jarecai": ("nyhus.cluster.nyhus.51.-39", re.compile(r"^nyhus\.cluster\.nyhus\.51\.-39$")),
         "bala-karag": ("journeytobaanmalur.marker.fort-dulan",
                        re.compile(r"^journeytobaanmalur\.(marker\.fort-dulan|dulanfortlocation)$")),
         "velothi-ruin-28-m82": ("journeytobaanmalur.cluster.masvos.-1.-20",
                                 re.compile(r"^journeytobaanmalur\.cluster\.masvos\.-1\.-20$"))}
FIXED_WHY = {"helstrom": "the place is drafted from this source",
             "yulca": "Alten Corimont's docks, Dunmer outbuildings and ship are canon's (owner, 2026-11-17)",
             "jarecai": "swapped with Alten Corimont: Nyhus's fort, smithy and inn serve the fortified town (owner, 2026-11-17)",
             "bala-karag": "Fort Dulan's Dunmer tower by the water holds the halls; no other place uses it (2026-11-18)",
             "velothi-ruin-28-m82": "Masvos's Velothi ruin by the water holds the halls; no other place uses it (2026-11-18)"}
# Sources judged by hand for the places the main quest uses (decision 0040, 4): place -> (source id, why). A source
# may serve several places, each adapted differently (owner, 2026-11-19); the source note says how.
JUDGED = {
    "nenria": ("nyhus.cluster.ranmora.55.-43",
               "a round roofless hall of white Ayleid stone with its stair, and under it one sanctum cell holding a "
               "chapel and, down a stair, a crypt to drown: both of the record's levels stand today, while the "
               "ayleid-white kit has no piece built (lead's decision under owner #131, 2026-12-23; source view, "
               "2026-12-24)"),
    "outpost-m11-m63": ("kingofthemurkmire.marker.ree-an-wo",
                        "one small platform of Ree-An-Wo's pale hide tents with its landing and cooking pot, by the "
                        "creek beside the weir; the camp near Loreisian has no camp in the footprint (source view, "
                        "2026-11-21)"),
    "outpost-m6-m66": ("kingofthemurkmire.huluxinoagvillagelocation",
                       "Huluxinoag's Hist with its roots and glands, some dead, on platforms and mud-hut walkways by "
                       "water: its trunk swapped for a young Hist, Ree-An-Wo's tents and a tanning rack added "
                       "(source view, 2026-11-21)"),
    "outpost-m13-m65": ("skyrim.marker.militarycamphjaalmarchimperialmapmarker",
                        "Military Camp Hjaalmarch's Imperial tents, bedrolls and fire with a spit are the old road "
                        "post, its Civil War props and smithy pruned; the ship and its hold are carried from Black "
                        "Marsh & Valenwood's Imperial barge, which the main quest names (source view, 2026-11-21)"),
    "jal-veesa": ("kingofthemurkmire.seekhatyollocation",
                  "pale reed-thatched stilt houses on platforms round a Hist: the closest match to the record's look"),
    "natai": ("kingofthemurkmire.seekhatyollocation", "Seekhat Yol's huts and docks strung along a salvage beach"),
    "lujei": ("kingofthemurkmire.keebahollowlocation", "Keeba Hollow's stilt village and fisher's hut on a lakeshore"),
    "lilmothiit-ruin-14-m113": ("kingofthemurkmire.hiddennestplayerhomeextlocation",
                                "Haj-Uxith's mud domes and its one burrow interior, sunk in dune sand"),
    "bell-station": ("kingofthemurkmire.cluster.alten-meerhleel.-6.-56",
                     "an Argonian islet dock with a bunkhouse and a store, the size of an eight-crew station"),
    "blackrose-prison": ("skyrim.marker.crackedtuskmapmarker",
                         "a walled fort with two keep interiors for the hall and the cells"),
    "echo-deep": ("kingofthemurkmire.spirelandshistlocation", "an Argonian grove ruin whose one interior is the lair"),
    "imperial-ruin-m25-m85": ("kingofthemurkmire.cluster.oldimplaboratoryext.-23.-37",
                              "no longer its source: South Watch is built from the owner's city kit (codex-city-kit-builder, "
                              "owner #128, 2026-12-18); kept until kit-built places have their own column"),
    "peak-39-m79": ("dragonborn.marker.dlc2mountmoesringmapmarker", "a bare crag with no buildings, the size of the tooth"),
    "shipwreck-36-m82": ("skyrim.icerunnerlocation",
                         "the Stormwidow's hold and stern cabin are Icerunner's two interiors (MN11)"),
    "archon": ("journeytobaanmalur.baanmalurlocation",
               "a waterside port city whose halls and shops hold the Company house, the tavern and the sealed school"),
    "arorha": ("kingofthemurkmire.keebahollowlocation",
               "an Argonian lakeshore village of sixteen with nine huts for the mound houses and a dock for the tolls"),
    "ayleid-ruin-m18-m71": ("blackmarshnorth.cluster.shack.-17.17",
                            "the closest small Ayleid ruin by water: its broken columns and arch are the white arches"),
    "blackrose": ("blackmarshnorth.cluster.black-rose.31.-17",
                  "the canon island town of Black Rose, its boardwalks and docks over the lake"),
    "fort-chalkmoth": ("skyrim.fortneugradlocation",
                       "a walled fort whose keep and prison interiors are the keep, the store and the guardroom (MN12)"),
    "gemin": ("kingofthemurkmire.ferentarnlocation",
              "a sunken Ayleid ruin whose one interior is the vaults, its lowest hall drowned for the seal-stone (MN15)"),
    "gideon": ("skyrim.riftenlocation",
               "no longer its source: Gideon is built from the owner's city kit (codex-city-kit-builder, "
               "owner #128, 2026-12-18); this row only keeps the match from choosing another base until kit-built "
               "places have their own column (docs/design/kits-audit.md)"),
    "imperial-ruin-m17-m113": ("dragonborn.dlc2highpointtowerlocation",
                               "an Imperial tower by the water whose one interior is the signal tower's base"),
    "inoja": ("kingofthemurkmire.altenmeerhleellocation",
              "an Argonian river town with a market hall and a lodging house for the trading post and the inn"),
    "kothringi-ruin-m25-m80": ("skyrim.driftshadesanctuarylocation",
                               "a stone ruin whose two interiors are the barracks and the sealed tomb the keystone opens (MN9)"),
    "lilmoth": ("kingofthemurkmire.lilmothlocation", "the canon Argonian stilt port of Lilmoth with its sewers and drowned quarter"),
    "lujei-ferry": ("dragonborn.marker.0143da", "a small landing with no room, the size of a ferry stage"),
    "mir-xal": ("bloodmoondungeonsrestoredfortfrostmothexpansion.cluster.dlc2fortfrostmoth.13.5",
                "a walled town on a rise whose two interiors are the toll house and the guards' quarters"),
    "noota-nara": ("kingofthemurkmire.rootwhispervillagelocation",
                   "an Argonian village of nineteen with eight hut interiors and a palisade for the rebuilt walls"),
    "outpost-m3-m60": ("skyrim.marker.militarycampwinterholdsonsmapmarker",
                       "a fourteen-tent camp by water with no room, the size of a reed-cutters' camp"),
    "seafalls": ("kingofthemurkmire.seekhatyollocation",
                 "an Argonian village by water with docks and seven huts for the pilots' houses and the inn"),
    "shipwreck-33-m67": ("skyrim.katariahlocation",
                         "an Imperial ship whose hold interior is the freighter's hold with the strongbox (MN7)"),
    "sunken-ruin-23-m112": ("kingofthemurkmire.teethofsithislocation",
                            "Xanmeer towers whose three interiors are the east halls, the great gate and the last chamber"),
    "thorn": ("journeytobaanmalur.baanmalurlocation",
              "no longer its source: Thorn is built custom from kits (owner, #131, 2026-12-23); this row only keeps "
              "the match from choosing another base until kit-built places have their own column"),
    "toklea": ("heretherebemonsterscurseofcipactli.cluster.toil-s-end.-15.0",
               "a Kothringi river town whose one interior, the greathouse, holds the Chime-Keepers' elder (MN8)"),
    "tribal-camp-m2-m68": ("kingofthemurkmire.marker.ree-an-wo",
                           "a Naga camp in the marsh: hide tents, bedrolls, a campfire and cook spot, cypress watch "
                           "platforms and a Naga loot chest in a Xanmeer ruin's lee; the longhouse and its cellar are "
                           "added from Dushnikh Yal (owner, 2026-11-21: close matches for main quest places)"),
    "abandoned-village-m10-m100": ("kingofthemurkmire.rootwhispervillagelocation",
                                   "Root Whisper's tiered Argonian halls, emptied, for the clan's stilt halls round a dead Hist"),
    "khariton": ("kingofthemurkmire.cluster.eimeenuruinsext.-10.-44",
                 "an Argonian ruin by water, the dead stilt town on its stone footings"),
    "imperial-ruin-22-m105": ("skyrim.abandonedprisonlocation",
                              "an Imperial fort ruin whose one interior of cells is the strongroom"),
    "vicrium": ("skyrim.gloomboundminelocation",
                "a timbered mine whose one interior is the worked upper galleries above the locked door (MN10)"),
    "korydon": ("heretherebemonsterscurseofcipactli.cluster.shedet.-4.0",
                "Shedet's stilt town on water gives the moorings the main quest's boats call at and the market ring"),
    # Sources whose culture the lore contradicts (a Dwemer, Daedric, snowy Nordic or Nordic-stone source for a
    # Lilmothiit, Velothi, Imperial or Kothringi ruin), re-chosen from the match's own candidates.
    "lilmothiit-ruin-m6-m97": ("kingofthemurkmire.hiddennestplayerhomeextlocation",
                               "Haj-Uxith's mud domes for a ruined turf-and-leaf dome of the Lilmothiit, not the Dwemer "
                               "hall it was matched to (story/lore/topics/lost-peoples.md)"),
    "ovezza": ("dragonborn.dlc2frossellocation",
               "Frossel's ruined Dunmer town on the water for a Velothi town emptied by the Flu; the Daedric ruin "
               "it was matched to is not Velothi"),
    "agia-nero": ("depthsofskyrim.cluster.tbpimpfortsunk.17.36",
                  "a sunken Imperial fort for a broken Imperial post with its yard sunk; the snowy Nordic-held Fort "
                  "Kastav it was matched to is the wrong look"),
    "imperial-ruin-14-m109": ("depthsofskyrim.cluster.tbpimpfortsunk.17.36",
                              "a sunken Imperial fort for the road fort the Legion left; the snowy Fort Hraggstad it "
                              "was matched to is the wrong look"),
    "imperial-ruin-m19-m74": ("kingofthemurkmire.cluster.oldimplaboratoryext.-23.-37",
                              "King of the Murkmire's old Imperial tower ruin for a ruined watchtower; the snowy "
                              "Bloodlet Throne it was matched to is the wrong look"),
    "kothringi-ruin-m12-m93": ("kingofthemurkmire.teethofsithislocation",
                               "a long hall of columns in old stone for the music-hall of chimes; the Nordic hamlet "
                               "it was matched to has no such stone"),
    "kothringi-ruin-m14-m71": ("kingofthemurkmire.rootwhispervillagelocation",
                               "an emptied tiered village on stone footings for the dead town of cairns; the Nordic "
                               "hamlet it was matched to is the wrong people"),
    "kothringi-ruin-m23-m76": ("kingofthemurkmire.rootwhispervillagelocation",
                               "an emptied tiered village on stone footings for the dead town above a stream; the "
                               "Dunmer lava caves it was matched to are the wrong place"),
    "proving-ground": ("kingofthemurkmire.keebahollowlocation",
                       "Teiba's Hut alone, one plain domed Argonian hut whose one room holds every hall station, carried "
                       "onto the dry clearing; the rest of Keeba Hollow is left behind"),
    "outlaw-camp-36-m80": ("campnewzainab.cluster.new-zainab.30.-1",
                           "New Zainab's beach camp of twenty-five buildings by water, its yurts replaced by open "
                           "lean-tos from Bonestrewn Grove: the one candidate with an interior for the leader's hut "
                           "(Bonestrewn Grove has none, Wyrmstooth three people, the Stormcloak camp is Nordic) and "
                           "with twelve people for the lookouts and boat crew (MN11's landing, the Hollow Tide Run)"),
    "tsonac": ("kingofthemurkmire.marker.ixtaxh-thtithil-meht",
               "hand-placed round a Xanmeer-and-Hist square in Mesoamerican stone (owner, 2026-12-14): King of the "
               "Murkmire's Xanmeer pieces are its main components, the four-stair pyramid with its temple as the "
               "Xanmeer and Ixtaxh's door group (the Xanmeer door with its pillars) as the Xanmeer's door; "
               "the open pavilions and colonnades for the open trades; stone houses kit-built"),
    # The lethal places re-authored for the owner's #128 item 62 (docs/design/d5-places-sources.md, 2026-12-18)
    "outpost-m2-m79": ("kingofthemurkmire.marker.ree-an-wo",
                       "Ree-An-Wo's Argonian platforms and hide tents for the wardens' huts round the nest-pit; the "
                       "Dwemer and Nordic homestead of the old allocation read as another culture"),
    "outpost-1-m75": ("kingofthemurkmire.spirelandshistlocation",
                      "Hajsetha-Tzel's Hist grove interior with cave pieces becomes the dead rootworm tunnel"),
    "outpost-1-m81": ("kingofthemurkmire.marker.xocei-tluthek",
                      "Xocei-Tluthek's Argonian ruin interior by water becomes the drowned hatchery under the delta"),
    "outpost-6-m77": ("kingofthemurkmire.wajeemkronalocation",
                      "Wajeem-Krona's Argonian cave by water is the gorgon's grotto under the hummock"),
    "outpost-m3-m83": ("kingofthemurkmire.marker.ixtaxh-thtithil-meht",
                       "Ixtaxh-Thtithil-Meht's Argonian shrine interior is the burial passage inside the mound"),
    "outpost-m7-m77": ("skyrim.broodcavernlocation",
                       "Brood Cavern, a cave by water, is the flooded pen under the Hutan-Tzel post"),
    "tribal-camp-m2-m71": ("kingofthemurkmire.cluster.oldimplaboratoryext.-23.-37",
                           "the Old Laboratory's Imperial ruin by water gives the plantation post and its cellars"),
    "tribal-camp-m7-m80": ("skyrim.sleepingtreecamplocation",
                           "Sleeping Tree Camp's cave interior becomes the Naga's salt caves"),
    "tribal-camp-m13-m77": ("kingofthemurkmire.marker.bonestrewn-grove",
                            "Bonestrewn Grove's Argonian camp by water is the Paatru camp on the mere; Largashbur's "
                            "Orc longhouse read as another culture"),
    "cave-11-m71": ("wyrmstooth.wtcragwatercavernlocation",
                    "Cragwater Cavern's one interior is the chimney's lower passages; the Black Marsh mod's cave "
                    "comes last by rule"),
    "orestheia": ("heretherebemonsterscurseofcipactli.cluster.toil-s-end.-15.0",
                  "placed by hand: Curse of Cipactli's Kothringi huts and greathouse for the round houses and the "
                  "barracks, Ayleid halls below from Feren Tarn, Ranmora and Loreisian (owner #128, option B)"),
    "tribal-camp-12-m71": ("skyrim.morkhazgurlocation",
                           "Mor Khazgur's shelf for the Sarpa camp above the gorge, its Orc pieces replaced"),
    "farm-m6-m64": ("skyrim.katlasfarmlocation",
                    "Katlas Farm as Tropical Skyrim leaves it: a house, a barn with a loft room and a silo, which no kit "
                    "of ours holds (owner #131 item 42; the lead's choice of the source way, 2026-12-24)"),
}
for _pid, (_sid, _why) in JUDGED.items():
    FIXED[_pid] = (_sid, re.compile("^" + re.escape(_sid) + "$"))
    FIXED_WHY[_pid] = _why + " (decision 0040)"
EXCLUDE = [("bmv", re.compile(r"l[io]lmoth(?!iit)", re.I))]
LIVED = {"inhabited", "garrisoned", "occupied"}
WET_SITING = {"coast", "riverbank", "swamp", "lakeshore", "island", "seabed"}

# our kind -> the candidate kinds that fit it, best first (1 = the same kind of place)
RUINS = ("ruin-argonian", "ruin-ayleid", "ruin-dwemer", "ruin-imperial", "ruin-nordic", "ruin-dunmer", "ruin-falmer",
         "ruin-daedric", "ruin")
KIND_FIT: dict[str, dict[str, float]] = {
    "city": {"city": 1, "town": 0.75, "village": 0.4},
    "town": {"town": 1, "city": 0.75, "village": 0.65},
    "village": {"village": 1, "hamlet": 0.75, "town": 0.6, "camp-tribal": 0.45},
    "hamlet": {"hamlet": 1, "village": 0.8, "homestead": 0.6, "farm": 0.6, "camp-tribal": 0.5, "dock": 0.4},
    "abandoned-village": {"village": 0.9, "hamlet": 0.9, "ruin-argonian": 0.7, "ruin": 0.6, "homestead": 0.5},
    "tribal-camp": {"camp-tribal": 1, "camp-outlaw": 0.7, "hamlet": 0.55, "camp-military": 0.5},
    "outlaw-camp": {"camp-outlaw": 1, "camp-tribal": 0.7, "cave": 0.5, "fort": 0.45},
    "outpost": {"hamlet": 0.9, "tower": 0.85, "camp-military": 0.8, "camp-tribal": 0.75, "dock": 0.6,
                "homestead": 0.6, "fort": 0.5, "camp-outlaw": 0.45},
    "fort": {"fort": 1, "keep": 0.8, "camp-military": 0.65, "tower": 0.6, "ruin-imperial": 0.5},
    "keep": {"keep": 1, "fort": 0.9, "tower": 0.6},
    "prison": {"prison": 1, "fort": 0.8, "keep": 0.7},
    "station": {"dock": 0.85, "tower": 0.75, "camp-military": 0.6, "hamlet": 0.55},
    "ferry": {"dock": 1, "hamlet": 0.55, "homestead": 0.45},
    "mine": {"mine": 1, "quarry": 0.8, "cave": 0.5},
    "quarry": {"quarry": 1, "mine": 0.8},
    "cave": {"cave": 1, "mine": 0.5, "ruin": 0.4},
    "farm": {"farm": 1, "homestead": 0.8, "hamlet": 0.6},
    "homestead": {"homestead": 1, "farm": 0.8, "hamlet": 0.5},
    "estate": {"estate": 1, "keep": 0.6, "farm": 0.65, "homestead": 0.6},
    "logging-camp": {"mill": 1, "camp-outlaw": 0.45, "camp-tribal": 0.5, "farm": 0.4},
    "lighthouse": {"lighthouse": 1, "tower": 0.6, "dock": 0.4},
    "shipwreck": {"shipwreck": 1, "ship": 0.75, "dock": 0.3},
    "landmark": {"landmark": 1, "shrine": 0.8, "ruin": 0.5, "grove": 0.8},
    "peak": {"peak": 1, "landmark": 0.85, "shrine": 0.6},
    "belvedere": {"tower": 0.85, "estate": 0.75, "landmark": 0.6, "homestead": 0.55},
    "imperial-ruin": {"ruin-imperial": 1, "fort": 0.55, "ruin": 0.6, "ruin-nordic": 0.45, "ruin-ayleid": 0.45},
    "velothi-ruin": {"ruin-dunmer": 1, "ruin-daedric": 0.8, "ruin": 0.55, "ruin-dwemer": 0.3},
    "ayleid-ruin": {"ruin-ayleid": 1, "ruin": 0.55, "ruin-imperial": 0.45},
    # Kothringi: no tileset anywhere. By the lore (story/lore/topics/lost-peoples.md) they were human villagers
    # of the swamp, later Imperial-influenced (Gideon's garrison), who buried their dead in cairns: an abandoned
    # hamlet or village, an Imperial ruin, a native ruin; never a cave or a Dwemer city
    "kothringi-ruin": {"hamlet": 0.9, "village": 0.9, "ruin-imperial": 0.85, "ruin-argonian": 0.75, "ruin": 0.7,
                       "homestead": 0.6, "ruin-nordic": 0.4, "ruin-dwemer": 0.15, "ruin-falmer": 0.15},
    "lilmothiit-ruin": {"ruin-argonian": 1, "ruin": 0.6, "cave": 0.45, "ruin-ayleid": 0.4},
    "sunken-ruin": {"ruin-argonian": 0.95, "ruin": 0.6, "ruin-ayleid": 0.5, "ruin-imperial": 0.5, "shipwreck": 0.4},
}
FAMILY = {
    "city": "settlement", "town": "settlement", "village": "settlement", "hamlet": "settlement", "homestead": "settlement",
    "farm": "settlement", "estate": "settlement", "abandoned-village": "settlement", "outpost": "settlement",
    "ferry": "water", "station": "water", "dock": "water", "lighthouse": "water", "shipwreck": "water", "ship": "water",
    "tribal-camp": "camp", "outlaw-camp": "camp", "logging-camp": "camp", "camp-tribal": "camp", "camp-outlaw": "camp",
    "camp-military": "camp", "mill": "camp",
    "fort": "military", "keep": "military", "prison": "military", "tower": "military", "belvedere": "military",
    "mine": "underground", "quarry": "underground", "cave": "underground",
    "landmark": "landmark", "peak": "landmark", "shrine": "landmark", "grove": "landmark",
}
CULTURE_WANT = {
    "ayleid-ruin": ("ayleid",), "velothi-ruin": ("dunmer", "daedric"), "imperial-ruin": ("imperial",),
    "kothringi-ruin": ("imperial", "argonian"), "lilmothiit-ruin": ("argonian",), "sunken-ruin": ("argonian",),
    "fort": ("imperial", "argonian"), "keep": ("imperial", "argonian"), "prison": ("imperial", "argonian"),
    "belvedere": ("imperial", "argonian"), "estate": ("imperial", "argonian", "dunmer"),
}
CULTURES = ("ayleid", "dwemer", "imperial", "nordic", "dunmer", "argonian", "bosmer", "redguard", "khajiit", "falmer",
            "daedric", "orc")

KW_KIND = [  # Skyrim's location keywords -> a kind (decision 0034: Bethesda's own type of a place)
    ("LocTypeCity", "city"), ("LocTypeTown", "town"), ("LocTypeJail", "prison"), ("LocTypeMilitaryFort", "fort"),
    ("LocTypeCastle", "keep"), ("LocTypeMine", "mine"), ("LocTypeLumberMill", "mill"), ("LocTypeShipwreck", "shipwreck"),
    ("LocTypeShip", "ship"), ("LocTypeOrcStronghold", "camp-tribal"), ("LocTypeGiantCamp", "camp-tribal"),
    ("LocTypeForswornCamp", "camp-tribal"), ("LocTypeMilitaryCamp", "camp-military"), ("LocTypeBanditCamp", "camp-outlaw"),
    ("LocTypeHagravenNest", "camp-outlaw"), ("LocTypeDwarvenAutomatons", "ruin-dwemer"), ("LocTypeFalmerHive", "ruin-falmer"),
    ("LocTypeDraugrCrypt", "ruin-nordic"), ("LocTypeDragonPriestLair", "ruin-nordic"), ("LocTypeFarm", "farm"),
    ("LocTypeAnimalDen", "cave"), ("LocTypeDragonLair", "landmark"), ("LocTypeSettlement", "village"),
    ("LocTypeVampireLair", "cave"), ("LocTypeWarlockLair", "cave"), ("LocTypeSprigganGrove", "grove"),
]
MARKER_KIND = {
    "City": "city", "Town": "town", "Settlement": "village", "Cave": "cave", "Camp": "camp-outlaw", "Fort": "fort",
    "NordicRuin": "ruin-nordic", "DwemerRuin": "ruin-dwemer", "Shipwreck": "shipwreck", "Grove": "grove",
    "Landmark": "landmark", "DragonLair": "landmark", "Farm": "farm", "WoodMill": "mill", "Mine": "mine",
    "ImperialCamp": "camp-military", "StormcloakCamp": "camp-military", "Doomstone": "landmark", "WheatMill": "farm",
    "Smelter": "mine", "Stable": "farm", "ImperialTower": "tower", "Clearing": "landmark", "Pass": "landmark",
    "Altar": "shrine", "Rock": "landmark", "Lighthouse": "lighthouse", "OrcStronghold": "camp-tribal",
    "GiantCamp": "camp-tribal", "Shack": "homestead", "NordicTower": "tower", "NordicDwelling": "homestead",
    "Docks": "dock", "DaedricShrine": "shrine", "SkyrimCity": "city", "WindhelmCity": "city",
    "RavenRockCity": "town", "DLC02MiraakTemple": "ruin-daedric", "DLC02RavenRock": "town", "DLC02StandingStone": "shrine",
    "DLC02TelvanniTower": "tower", "DLC02ToSkyrim": "dock", "DLC02ToSolstheim": "dock", "DLC02CastleKarstaag": "ruin",
}
NAME_KIND = [  # tokens of a name or editor id, when no keyword or marker says
    (r"lighthouse", "lighthouse"), (r"wreck", "shipwreck"), (r"quarry", "quarry"), (r"mine(?!r)|smelter", "mine"),
    (r"prison|jail", "prison"), (r"fort\b|fort[A-Z_]|fortress|garrison", "fort"), (r"keep|castle|citadel", "keep"),
    (r"tower|watch|lookout|outpost", "tower"), (r"plantation|farm|homestead", "farm"), (r"mill|lumber", "mill"),
    (r"dock|port|harbou?r|pier|ferry", "dock"), (r"camp", "camp-outlaw"), (r"cave|grotto|cavern|den\b|hollow", "cave"),
    (r"temple|shrine|altar", "shrine"), (r"hist|grove", "grove"), (r"peak|summit|mount", "peak"),
    (r"ruin|xanmeer|ziggurat|crypt|tomb|barrow", "ruin"), (r"village|hamlet", "village"), (r"town", "town"),
    (r"city", "city"), (r"manor|estate|villa|plantation", "estate"), (r"ship\b", "ship"), (r"house|shack|hut", "homestead"),
]


def camel_words(s: str) -> str:
    s = re.sub(r"Location$|^marker\.|^cluster\.|Exterior\d*$", "", s or "")
    s = re.sub(r"^(DLC0?[12]|cc[A-Z]{3}SSE\d+)", "", s)
    return re.sub(r"(?<=[a-z])(?=[A-Z])|[_\-.]+", " ", s).strip()


def cand_name(c: dict) -> str:
    for n in (c.get("name"), (c.get("marker") or {}).get("name")):
        if n and not re.fullmatch(r".*\d+ -?\d+", n):
            return re.sub(r"\s*map ?marker( ?ref)?\s*", "", n, flags=re.I).strip() or n
    names = [n for n in c.get("interior_names") or [] if n.lower() not in ("ship", "house", "ruin", "ruins", "cavern")]
    if names:
        return names[0]
    edid = re.sub(r"(?i)map ?marker( ?ref)?", "", c.get("edid") or "")
    if edid and not edid.startswith("cluster"):
        return camel_words(edid)
    return f"{c.get('worldspace_edid') or 'world'} {c['cells'][0][0]},{c['cells'][0][1]}" if c.get("cells") else c["candidate_id"]


def ruin_culture(tags: dict) -> str:
    cult = {k: v for k, v in tags.items() if k in CULTURES}
    if not cult:
        return "ruin"
    top = max(cult, key=cult.get)
    return f"ruin-{'dunmer' if top == 'daedric' and cult.get('dunmer') else top}" if f"ruin-{top}" in RUINS else "ruin"


SETTLEMENTS = {"city", "town", "village", "hamlet"}
SETTLE_KW = {"LocTypeCity", "LocTypeTown", "LocTypeSettlement", "LocTypeDwelling", "LocTypeHabitation"}
SETTLE_MARKER = {"City", "Town", "Settlement", "SkyrimCity", "WindhelmCity", "RavenRockCity", "DLC02RavenRock"}
HOSTILE_KW = {"LocTypeDungeon", "LocTypeClearable", "LocTypeMilitaryFort", "LocTypeBanditCamp", "LocTypeVampireLair",
              "LocTypeWarlockLair", "LocTypeDraugrCrypt", "LocTypeFalmerHive", "LocTypeDwarvenAutomatons",
              "LocTypeForswornCamp", "LocTypeHagravenNest", "LocTypeAnimalDen", "LocTypeDragonPriestLair"}


def settled(c: dict) -> bool:
    """A settlement only on a settlement signal: Bethesda's keyword or map marker, or a built-up cluster of houses
    with people living in it (beds and furniture)."""
    kws = set(c.get("keywords") or [])
    if re.search(r"sanctuary|hideout|barrow|temple|cave|crypt|tomb|ruin|\bdun\b", f"{c.get('name')} {c.get('edid')}", re.I):
        return False  # a lair Bethesda files under a town keyword is still a lair
    if kws & SETTLE_KW or (c.get("marker") or {}).get("type") in SETTLE_MARKER:
        return True
    return bool("cluster" in kws or c.get("marker")) and c["counts"].get("building", 0) >= SMALL_CLUSTER \
        and (c["counts"].get("furniture", 0) > 0 or c.get("residents", 0) >= 3) and (c.get("residents", 0) > 0 or not c.get("enemies"))


SMALL_CLUSTER = 6   # buildings: a few huts with beds or furniture are a hamlet (a cluster with nobody in it, an empty one)


def cluster_kind(c: dict) -> tuple[str, str] | None:
    """A built-up cluster (or a bare map marker's cell) under a town's size (Mine.cs links a plugin's own buildings within 2048 units): ruin
    pieces of one tileset are a ruin of that culture, tents with people a camp (a tribe's when its tileset is a
    native people's), a few huts with beds or people a hamlet; None leaves it to the rules for big clusters."""
    t, b = c.get("tags") or {}, c["counts"].get("building", 0)
    res, en, furn = c.get("residents", 0), c.get("enemies", 0), c["counts"].get("furniture", 0)
    cult = culture_tags(c)
    top = max(cult, key=cult.get) if cult else None
    if t.get("ruin", 0) >= max(5, 0.3 * b) or (res == 0 and en > 0 and t.get("ruin", 0) >= 3):
        return ruin_culture(t), f"cluster of ruin pieces ({top or 'no'} tileset)"
    if t.get("camp", 0) >= 3 and b < 25 and (res or furn):
        return ("camp-tribal" if top in ("argonian", "dunmer", "bosmer", "khajiit") else "camp-outlaw"), "cluster of tents"
    if b < 40 and b >= SMALL_CLUSTER and (furn > 0 or res >= 3) and (res > 0 or not en):
        return "hamlet", f"cluster of {b} buildings, {res} people"
    return None


def hostile_people(c: dict) -> None:
    """In a place Bethesda types as a dungeon, a fort or a lair, everyone placed there is a foe (bandits, a
    garrison of the war): none of them is a resident."""
    if set(c.get("keywords") or []) & HOSTILE_KW and not set(c.get("keywords") or []) & SETTLE_KW:
        c["enemies"] = c.get("enemies", 0) + c.get("residents", 0)
        c["residents"] = 0


def classify(c: dict) -> tuple[str, str]:
    """(kind, why): a location keyword first, then the map marker's type, then the name, then the counts."""
    kws = set(c.get("keywords") or [])
    tags = c.get("tags") or {}
    res, en = c.get("residents", 0), c.get("enemies", 0)
    kind, why = None, ""
    own = f"{cand_name(c)} {c.get('edid') or ''}"
    if re.search(r"cave|grotto|cavern", own, re.I) and ("LocSetCave" in kws or (c.get("marker") or {}).get("type") == "Cave"):
        return "cave", "a cave by its name and keyword"
    if re.search(r"hrothgar|monastery", own, re.I):
        return "shrine", "a monastery by its name"
    for kw, k in KW_KIND:
        if kw in kws:
            kind, why = k, kw
            break
    if kind is None and c.get("marker") and MARKER_KIND.get(c["marker"]["type"]):
        kind, why = MARKER_KIND[c["marker"]["type"]], f"marker {c['marker']['type']}"
    if kind in (None, "landmark", "village"):
        inner = " ".join(c.get("interior_names") or [])
        hit = next(((rx, k) for rx, k in NAME_KIND if re.search(rx, own, re.I)), None) \
            or next(((rx, k) for rx, k in NAME_KIND if re.search(rx, inner, re.I)), None)
        for rx, k in [hit] if hit else []:
                if kind == "village" and k not in ("town", "city", "farm", "dock", "estate"):
                    break
                kind, why = k, f"name '{rx}'"
                break
    if kind == "fort" and re.search(r"temple|barrow|crypt|tomb|sanctuary|cave", own, re.I):
        kind, why = "ruin", f"a {why} named as a dungeon"
    if kind is None:
        if tags.get("ship", 0) >= 10:
            kind = "shipwreck"
        elif tags.get("ruin", 0) >= 5 or en > res:
            kind = "ruin"
        else:
            kind = "landmark"
        why = f"counts ({res} residents, {en} enemies)"
    blds = c["counts"].get("building", 0)
    if ("cluster" in kws and kind in (None, "landmark", "ruin", "homestead", "ship", "shipwreck")
            or not c.get("location") and kind in (None, "landmark")) and cluster_kind(c):
        kind, why = cluster_kind(c)
    if "cluster" in kws and tags.get("ruin", 0) < 0.3 * blds and (
            kind in ("ship", "landmark", "homestead", "shipwreck", None) and blds >= 40 or blds >= 150 and res >= 10):
        kind = "city" if blds >= 400 else "town" if blds >= 150 else "village"
        why = f"built-up cluster of {blds} buildings"
    if re.search(r"BYOHHouse", c.get("edid") or "") or (kind in ("town", "village") and res < 3 and blds < 25):
        kind, why = "homestead", why + "; a single house"
    if kind in SETTLEMENTS and not settled(c):
        kind = ruin_culture(tags) if en or tags.get("ruin", 0) >= 5 else "landmark"
        why += "; no settlement signal"
    if kind == "village" and res < 6:
        kind = "hamlet"
    if kind == "city" and res < 25:
        kind = "town"
    if kind in ("ruin", "ruin-nordic") and kind == "ruin":
        kind = ruin_culture(tags)
    if kind == "cave" and tags.get("mine", 0) >= 8 and tags.get("mine", 0) > tags.get("cave", 0):
        kind, why = "mine", why + "; mine tileset"
    if kind == "landmark" and (res + en) == 0 and c["counts"].get("refs", 0) < 30:
        kind = "landmark"
    return kind, why


def culture_tags(c: dict) -> dict:
    return {k: v for k, v in (c.get("tags") or {}).items() if k in CULTURES}


def description(c: dict) -> str:
    kind = c["kind"].replace("-", " ")
    ct = sorted(culture_tags(c).items(), key=lambda x: -x[1])[:2]
    other = sorted(((k, v) for k, v in (c.get("tags") or {}).items() if k not in CULTURES), key=lambda x: -x[1])[:3]
    wet = c.get("wet_cells", 0) / max(1, c.get("land_cells", 0))
    parts = [f"{c['name']}: a {kind}"]
    if ct:
        parts.append(f"built in {' and '.join(k for k, _ in ct)} style")
    if other:
        parts.append(f"with {', '.join(k for k, _ in other)} pieces")
    s = " ".join(parts) + "."
    s += f" {c.get('residents', 0)} people live there, {c.get('enemies', 0)} hostile."
    if c.get("interior_count"):
        names = ", ".join(c.get("interior_names")[:3]) if c.get("interior_names") else ""
        s += f" {c['interior_count']} interiors{(' (' + names + ')') if names else ''}."
    s += " By water." if wet > 0.4 else (" Near water." if wet > 0.1 else " Dry ground.")
    return s


def load_candidates() -> tuple[list[dict], dict]:
    status = json.loads((MINED / "status.json").read_text())
    out, dropped = [], Counter()
    for g, (_load, _mine, credit) in GROUPS.items():
        p = MINED / f"{g}.jsonl"
        if not p.exists() or not status.get(g, {}).get("mined"):
            continue
        seen = set()
        for line in p.open():
            c = json.loads(line)
            if not c.get("cells") or not c.get("worldspace"):
                dropped["no exterior"] += 1
                continue
            if {"LocTypeHold", "LocTypeHoldMajor", "LocTypeHoldCapital"} & set(c.get("keywords") or []) \
                    or re.search(r"Hold(Location)?$|Apocrypha|Worldspace|Region", c.get("edid") or ""):
                dropped["a hold or a whole worldspace"] += 1
                continue
            if c["counts"].get("refs", 0) < 15:
                dropped["under 15 refs"] += 1
                continue
            c["group"], c["credit"], c["name"] = g, credit, cand_name(c)
            if any(g == eg and (rx.search(c["name"]) or rx.search(c.get("edid") or "") or rx.search(c["candidate_id"]))
                   for eg, rx in EXCLUDE):
                dropped["owner excluded (Lilmoth)"] += 1
                continue
            sid = c["candidate_id"]
            n = 2
            while sid in seen:
                sid, n = f"{c['candidate_id']}.{n}", n + 1
            seen.add(sid)
            c["source_id"] = sid
            hostile_people(c)
            c["kind"], c["kind_why"] = classify(c)
            c["description"] = description(c)
            out.append(c)
    reps = physical_groups(out)
    dropped["aliases of one physical place"] = len(out) - len(reps)
    name_unnamed(reps)
    return reps, dict(dropped)


OVERHAULS = {"dawnofskyrim", "greyquarter", "dosgq"}   # mods that rebuild a vanilla town in its own cells
UNNAMED = re.compile(r"^\S+ -?\d+,-?\d+$")


QUARTER = 1024.0   # a quarter of a cell's side, the grain places are told apart at
CITY_WORLD = re.compile(r"^(Whiterun|Solitude|Markarth|Riften|Windhelm)World$")


def footprint(c: dict) -> set:
    """The quarter cells (QUARTER) that stand for a candidate when telling places apart: a bare map marker's own
    quarter, a cluster's bounds, else all its cells; an overhaul's cluster reaches a cell beyond it (it belongs to
    the town it extends); a walled city's own worldspace is one place whatever cells of it a candidate holds."""
    m = CITY_WORLD.match(c.get("worldspace_edid") or "") or re.match(
        r"^(Whiterun|Solitude|Markarth|Riften|Windhelm)Location$", c.get("edid") or "")
    if m:
        return {("city", m.group(1))}
    ws, q = c["worldspace"], QUARTER
    mk = c.get("marker") or {}
    if mk and not c.get("location") and "cluster" not in (c.get("keywords") or []):
        if mk.get("x") is not None:
            return {(ws, int(mk["x"] // q), int(mk["y"] // q))}
        cells = [mk["cell"]]
    elif c.get("box") and c.get("group") not in OVERHAULS:
        x0, y0, x1, y1 = c["box"]
        own = {(x, y) for x, y in c["cells"]}
        return {(ws, i, j) for i in range(int(x0 // q), int(x1 // q) + 1) for j in range(int(y0 // q), int(y1 // q) + 1)
                if (i // 4, j // 4) in own}
    elif c.get("group") in OVERHAULS:
        cells = {(x + dx, y + dy) for x, y in c["cells"] for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    else:
        cells = c["cells"]
    return {(ws, 4 * x + i, 4 * y + j) for x, y in cells for i in range(4) for j in range(4)}


def physical_groups(cands: list[dict]) -> list[dict]:
    """One row per physical place: candidates whose cells overlap in one worldspace
    are one place (a location and its map marker, a mod's overhaul of a vanilla town). The richest (most refs)
    stands for the group; the rest are its aliases."""
    parent = list(range(len(cands)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    owner: dict = {}
    for i, c in enumerate(cands):
        for k in footprint(c):
            if k in owner:
                parent[find(i)] = find(owner[k])
            else:
                owner[k] = i
    groups = defaultdict(list)
    for i in range(len(cands)):
        groups[find(i)].append(cands[i])
    reps = []
    for members in groups.values():
        members.sort(key=lambda c: -c["counts"].get("refs", 0))
        rep = dict(members[0])
        rep["aliases"] = [m["source_id"] for m in members[1:]]
        town = next((m for m in members if m["group"] == "skyrim" and m.get("location")), None)
        if rep["group"] in OVERHAULS and town:  # an overhauled town keeps the town's name
            rep["name"] = f"{town['name']} ({rep['credit']})"
            rep["description"] = description(rep)
        if UNNAMED.match(rep["name"]):
            rep["name"] = next((m["name"] for m in members if not UNNAMED.match(m["name"])), rep["name"])
        reps.append(rep)
    return reps


def name_unnamed(reps: list[dict]) -> None:
    named = [(r["worldspace"], r["cells"][0], r["name"]) for r in reps if not UNNAMED.match(r["name"])]
    for r in reps:
        if not UNNAMED.match(r["name"]):
            continue
        x, y = r["cells"][0]
        near = min(((abs(cx - x) + abs(cy - y), n) for ws, (cx, cy), n in named if ws == r["worldspace"]), default=None)
        if near and near[0] <= 3:
            r["name"] = f"near {near[1]}"
            r["description"] = description(r)


def check_unique(srcs: list[dict]) -> None:
    """No two allocated sources stand on one cell of one worldspace."""
    seen: dict = {}
    for c in srcs:
        for k in footprint(c):
            if k in seen and seen[k] != c["source_id"]:
                raise AssertionError(f"allocated sources {seen[k]} and {c['source_id']} share cell {k}")
            seen[k] = c["source_id"]


def place_features() -> tuple[list[dict], dict]:
    """Our places that are made from a source place (a kit-built one, place_designs.py, takes none), each with `population` set to the research's own estimate (newworld/sources/research/places),
    never the table's, which this match overwrites: a rerun on unchanged inputs writes the same numbers."""
    from tools.newworld.build_db import RESEARCH, load_json_dir
    from tools.newworld import place_designs, place_record
    est = {r["id"]: place_record.population(r) for r in load_json_dir(str(RESEARCH / "places" / "*.json"))}
    kit = {d["place_id"] for d in place_designs.rows() if d["method"] == "kit"}
    places = [p for p in map(json.loads, filter(str.strip, (DB / "place.jsonl").open())) if p["id"] not in kit]
    for p in places:
        p["population"] = est.get(p["id"])
    gives = defaultdict(list)
    for line in (DB / "place_give.jsonl").open():
        g = json.loads(line)
        gives[g["place_id"]].append(g)
    return places, gives


def scores(places, gives, cands, emb_p, emb_c) -> tuple[np.ndarray, dict]:
    P, C = len(places), len(cands)
    parts = {k: np.zeros((P, C), np.float32) for k in WEIGHTS}
    ckind = [c["kind"] for c in cands]
    res = np.array([c.get("residents", 0) for c in cands], float)
    en = np.array([c.get("enemies", 0) for c in cands], float)
    wet = np.array([c.get("wet_cells", 0) / max(1, c.get("land_cells", 0)) for c in cands])
    ints = np.array([c.get("interior_count", 0) for c in cands], float)
    size = np.array([max(max(c["footprint_m"]) if c.get("footprint_m") else 0, 40.0) if c.get("footprint_m")
                     else 58.0 * math.sqrt(len(c["cells"])) for c in cands])
    ctag = [culture_tags(c) for c in cands]
    text = np.clip((emb_p @ emb_c.T - 0.55) / 0.35, 0, 1)
    parts["text"][:] = text
    for i, p in enumerate(places):
        k = p["place_kind_id"]
        fit = KIND_FIT.get(k, {})
        parts["kind"][i] = [fit.get(ck, fit.get("ruin", 0.0) * 0.8 if ck.startswith("ruin") else 0.0) for ck in ckind]
        diam = 2 * (p.get("footprint_radius_m") or 60)
        s_size = np.exp(-np.abs(np.log(diam / size)) / 1.2)
        lived = p["status"] in LIVED
        pop = p.get("population") or 0
        if lived:
            s_pop = np.exp(-np.abs(np.log((pop + 1) / (res + 1))) / 1.5)
            parts["size"][i] = 0.5 * s_size + 0.5 * s_pop
            parts["status"][i] = np.where(res > 0, 1.0, 0.3)
        else:
            parts["size"][i] = s_size
            parts["status"][i] = np.where(res > 5, 0.3, 1.0)
        want_wet = bool(p.get("on_water")) or p.get("siting") in WET_SITING
        if p.get("siting") == "seabed" or k in ("sunken-ruin", "shipwreck"):
            parts["water"][i] = np.clip(wet * 1.5, 0, 1)
        elif want_wet:
            parts["water"][i] = np.clip(0.3 + wet, 0, 1)
        else:
            parts["water"][i] = 1 - 0.5 * wet
        want = CULTURE_WANT.get(k, ("argonian", "bosmer"))
        cs = []
        for t in ctag:
            tot = sum(t.values())
            if tot == 0:
                cs.append(0.5)
                continue
            good = sum(t.get(x, 0) for x in want) / tot
            nordic = t.get("nordic", 0) / tot
            cs.append(max(0.0, min(1.0, 0.35 + 0.65 * good - 0.5 * nordic)))
        parts["culture"][i] = cs
        gk = {g["give_kind_id"] for g in gives.get(p["id"], [])}
        want_int = bool(gk & {"combat-boss", "boss-chest", "inn-room"}) or k in ("mine", "cave", "prison", "keep")
        parts["interior"][i] = np.where((ints > 0) == want_int, 1.0, 0.4)
        _ = en
    # the same place by name (BM&V's Thorn for our Thorn): a bonus over the parts, kept as its own part
    parts["name"] = np.zeros((P, C), np.float32)
    cn = [norm(c["name"]) if c["group"] in NAME_GROUPS else "" for c in cands]
    for i, p in enumerate(places):
        pn = norm(p["name"])
        if len(pn) >= 4:
            parts["name"][i] = [1.0 if n == pn or (n.startswith(pn) and len(n) - len(pn) <= 4) else 0.0 for n in cn]
    total = sum(WEIGHTS[k] * parts[k] for k in WEIGHTS) + NAME_BONUS * parts["name"]
    return total, parts


def norm(s: str) -> str:
    return re.sub(r"[^a-z]", "", (s or "").lower())


def population(p: dict, gv: list, src: dict | None) -> tuple[int, str]:
    """The record's researched estimate, unchanged (decision 0040, 1): a source's residents never set a place's
    population, whether the source comes from the match or from a pin."""
    before = p.get("population") or 0
    return int(before), f"the record's researched estimate of {before} kept (decision 0040)"


def repopulate() -> int:
    """Rewrite only the population of each allocated row from the committed match (no re-match, no model)."""
    places, gives = place_features()
    byid = {p["id"]: p for p in places}
    src = {json.loads(line)["id"]: json.loads(line) for line in (MATCH / "source_place.jsonl").open() if line.strip()}
    rows = [json.loads(line) for line in (MATCH / "place_source.jsonl").open() if line.strip()]
    for r in rows:
        if r["rank"] == 0 and r["place_id"] in byid:
            p = byid[r["place_id"]]
            pop, why = population(p, gives.get(p["id"], []), src.get(r["source_place_id"]))
            r.update(population_before=p.get("population"), population_after=pop, population_why=why)
    write_jsonl(MATCH / "place_source.jsonl", rows)
    a0 = [r for r in rows if r["rank"] == 0]
    print(f"{len(a0)} places; population {sum(r['population_before'] or 0 for r in a0)} estimated -> "
          f"{sum(r['population_after'] for r in a0)} from sources")
    return 0


def fixed_columns(cands: list[dict]) -> dict:
    """Each FIXED place: (its source id, the candidate column it is pinned to or None, every column of that place)."""
    fixed = {}
    for place_id, (source_id, rx) in FIXED.items():
        js = [j for j, c in enumerate(cands) if rx.search(c["source_id"]) or any(rx.search(a) for a in c.get("aliases") or [])]
        fixed[place_id] = (source_id, js[0] if js else None, js)  # every piece of the fixed place leaves the pool
    return fixed


def rank_rows(i: int, p: dict, j0: int, total, parts: dict, cands: list[dict], fixed: dict, gives: dict) -> list[dict]:
    """A place's rows: rank 0 its allocated candidate j0, ranks 1-3 the next most similar."""
    order = np.argsort(-total[i])
    alts = [int(j) for j in order if int(j) != j0][:3]
    out = []
    for rank, j in enumerate([j0] + alts):
        c = cands[j]
        sid = fixed[p["id"]][0] if rank == 0 and p["id"] in fixed else c["source_id"]
        part = {k: round(float(parts[k][i, j]), 3) for k in (*WEIGHTS, "name")}
        why = (f"{c['kind']} ({c['kind_why']}) for a {p['place_kind_id']}; best parts: "
               + ", ".join(f"{k} {v:.2f}" for k, v in sorted(part.items(), key=lambda x: -x[1] * WEIGHTS.get(x[0], NAME_BONUS))[:3]))
        row = {"place_id": p["id"], "rank": rank, "source_place_id": sid, "score": round(min(1.0, float(total[i, j])), 3),
               **{f"score_{k}": v for k, v in part.items()}, "why": why}
        if rank == 0:
            pop, pwhy = population(p, gives.get(p["id"], []), c)
            row.update(population_before=p.get("population"), population_after=pop, population_why=pwhy)
            if p["id"] in fixed:
                row["why"] = "fixed: " + FIXED_WHY[p["id"]] + "; " + why
        out.append((row, dict(c, source_id=sid)))
    return out


def source_rows(sid: str, c: dict) -> tuple[dict, dict | None]:
    """A named source's row of source_place.jsonl and its extractor row of sources_mined.jsonl (None for a source
    declared by hand in newworld/places/sources.jsonl)."""
    src = {
        "id": sid, "title": f"{c['name']} ({Path(c['plugin']).stem})", "name": c["name"], "plugin": c["plugin"],
        "mod_id": c["credit"], "mined_group": c["group"], "kind": c["kind"], "kind_why": c["kind_why"],
        "worldspace": c["worldspace"], "worldspace_edid": c.get("worldspace_edid"), "location": c.get("location"),
        "cells": len(c["cells"]), "interiors": c.get("interior_count", 0), "residents": c.get("residents", 0),
        "enemies": c.get("enemies", 0), "buildings": c["counts"].get("building", 0), "refs": c["counts"].get("refs", 0),
        "footprint_m": max(c["footprint_m"]) if c.get("footprint_m") else None,
        "wet_share": round(c.get("wet_cells", 0) / max(1, c.get("land_cells", 0)), 2),
        "aliases": ",".join(c.get("aliases") or []) or None,
        "culture_tags": ",".join(k for k, _ in sorted(culture_tags(c).items(), key=lambda x: -x[1])[:3]) or None,
        "description": c["description"],
    }
    if sid in FIXED.get("helstrom", ("",))[0:1]:
        return src, None
    ext = {"source_id": sid, "title": f"{c['name']} ({Path(c['plugin']).stem}, mined)", "plugins": GROUPS[c["group"]][0],
           "worldspace": c["worldspace"], "cells": sorted(c["cells"], key=lambda x: (x[1], x[0])), "follow_doors": True,
           **({"extent_m": [c["footprint_m"][0], c["footprint_m"][1]]} if c.get("footprint_m") else {})}
    return src, ext


def merge_pinned(rows: list[dict], new: dict[str, list[dict]]) -> list[dict]:
    """The match rows with each pinned place's rows replaced by its new ranked rows, in place; a place added after the
    last full match has no rows yet, and its ranked rows are added."""
    out, done = [], set()
    for r in rows:
        if r["place_id"] not in new:
            out.append(r)
        elif r["place_id"] not in done:
            out += new[r["place_id"]]
            done.add(r["place_id"])
    for pid in new:
        if pid not in done:
            out += new[pid]
    return out


def pin(place_ids: list[str]) -> int:
    """Apply FIXED to the named places in the committed match without re-matching the rest: each named place's rows
    are rewritten (rank 0 its pinned source), every other place keeps its rows, and the source rows follow the
    sources the match now names (a new one added, one no longer named dropped). A pinned source may already serve
    other places (each adapts it differently, and its source note says how); it must share no cell with a
    different allocated source."""
    from tools.places.search.embed import Embedder
    unknown = [x for x in place_ids if x not in FIXED]
    if unknown:
        raise SystemExit(f"not in FIXED: {unknown}")
    cands, _ = load_candidates()
    places, gives = place_features()
    byid = {p["id"]: p for p in places}
    sub = [byid[x] for x in place_ids]
    emb = Embedder()
    emb_p = emb([f"{p['place_kind_id'].replace('-', ' ')}: {p.get('summary') or p['name']}" for p in sub])
    emb_c = emb([c["description"] for c in cands])
    total, parts = scores(sub, gives, cands, emb_p, emb_c)
    fixed = fixed_columns(cands)
    rows = [json.loads(line) for line in (MATCH / "place_source.jsonl").open() if line.strip()]
    new, named = {}, {}
    for i, p in enumerate(sub):
        j = fixed[p["id"]][1]
        if j is None:
            raise SystemExit(f"the FIXED source of {p['id']} matches no candidate")
        pairs = rank_rows(i, p, j, total, parts, cands, fixed, gives)
        new[p["id"]] = [r for r, _ in pairs]
        named.update({r["source_place_id"]: c for r, c in pairs})
    out = merge_pinned(rows, new)
    by_sid = {c["source_id"]: c for c in cands}
    alloc = {r["place_id"]: r["source_place_id"] for r in out if r["rank"] == 0}
    check_unique([by_sid[s] for s in alloc.values() if s in by_sid])
    src = {json.loads(line)["id"]: json.loads(line) for line in (MATCH / "source_place.jsonl").open() if line.strip()}
    ext = {json.loads(line)["source_id"]: json.loads(line) for line in ROWS.open() if line.strip()}
    still = {r["source_place_id"] for r in out}
    for sid, c in named.items():
        if sid not in src:
            s, e = source_rows(sid, c)
            src[sid] = s
            if e:
                ext[sid] = e
    write_jsonl(MATCH / "place_source.jsonl", out)
    write_jsonl(MATCH / "source_place.jsonl", [src[s] for s in sorted(src) if s in still])
    write_rows(ext, still)
    for x in place_ids:
        print(f"{x}: {alloc[x]} (score {new[x][0]['score']})")
    return 0


def write_rows(ext: dict[str, dict], matched: set[str]) -> None:
    """The extractor rows: every matched source's, and every source a drafted place is made from or copies a room of,
    matched or not (sources_in_use.py: Helstrom's plan failed on main when a match let two of its rooms' sources go)."""
    keep = matched | set(sources_in_use.in_use(ROWS.parent))
    write_jsonl(ROWS, [ext[s] for s in sorted(ext) if s in keep])


def main(argv: list[str]) -> int:
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    if argv[:1] == ["--population"]:
        return repopulate()
    if argv[:1] == ["--pin"]:
        return pin(argv[1:])
    from scipy.optimize import linear_sum_assignment
    from tools.places.search.embed import Embedder
    cands, dropped = load_candidates()
    places, gives = place_features()
    emb = Embedder()
    emb_p = emb([f"{p['place_kind_id'].replace('-', ' ')}: {p.get('summary') or p['name']}" for p in places])
    emb_c = emb([c["description"] for c in cands])
    total, parts = scores(places, gives, cands, emb_p, emb_c)
    pid = {p["id"]: i for i, p in enumerate(places)}
    # fixed allocations leave the pool first
    fixed = fixed_columns(cands)
    cost = np.empty_like(total)
    for i, p in enumerate(places):
        cost[i] = (1 - total[i]) * IMPORTANCE_WEIGHT[p.get("importance") or 1]
    big = 1e6
    # a fixed place takes its source outright (several fixed places may share one); the rest are assigned one each
    pinned = {pid[place_id]: j for place_id, (_sid, j, _js) in fixed.items() if j is not None and place_id in pid}
    for _sid, _j, js in fixed.values():
        cost[:, js] = big
    free = [i for i in range(len(places)) if i not in pinned]
    rows, cols = linear_sum_assignment(cost[free])
    alloc = {free[r]: c for r, c in zip(rows.tolist(), cols.tolist())} | pinned
    check_unique([cands[j] for j in set(alloc.values())])
    MATCH.mkdir(parents=True, exist_ok=True)
    used: dict[str, dict] = {}
    match_rows, ranked = [], {}
    for i, p in enumerate(places):
        ranked[p["id"]] = [int(j) for j in np.argsort(-total[i])[:10]]
        for row, c in rank_rows(i, p, alloc[i], total, parts, cands, fixed, gives):
            used.setdefault(row["source_place_id"], c)
            match_rows.append(row)
    src_rows, ext_rows = [], []
    for sid, c in sorted(used.items()):
        s, e = source_rows(sid, c)
        src_rows.append(s)
        if e:
            ext_rows.append(e)
    write_jsonl(MATCH / "source_place.jsonl", src_rows)
    write_jsonl(MATCH / "place_source.jsonl", match_rows)
    standing = {json.loads(line)["source_id"]: json.loads(line) for line in ROWS.open() if line.strip()} if ROWS.exists() else {}
    write_rows({**standing, **{r["source_id"]: r for r in ext_rows}}, {r["source_id"] for r in ext_rows})
    RANKED.parent.mkdir(parents=True, exist_ok=True)
    RANKED.write_text(json.dumps({
        "dropped": dropped, "candidates": len(cands),
        "by_group": Counter(c["group"] for c in cands), "kinds": Counter(c["kind"] for c in cands),
        "top10": {pid_: [{"source_id": cands[j]["source_id"], "name": cands[j]["name"], "kind": cands[j]["kind"],
                          "group": cands[j]["group"], "score": round(float(total[pid[pid_], j]), 3)} for j in js]
                  for pid_, js in ranked.items()},
    }))
    a0 = [r for r in match_rows if r["rank"] == 0]
    print(f"{len(cands)} candidates, {len(a0)} places allocated, {len(src_rows)} sources kept; mean score "
          f"{np.mean([r['score'] for r in a0]):.3f}; dropped {dropped}")
    return 0


def write_jsonl(path: Path, rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    tmp.replace(path)
