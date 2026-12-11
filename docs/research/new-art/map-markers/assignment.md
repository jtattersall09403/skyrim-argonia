# Which Skyrim marker type each place of the new world is given (measured 2026-12-11)

Where it lives: `tools/newworld/world/mapdata.py:54` (`MARKER_TYPE`) gives a type by place kind, and `build()` (line ~285) makes a world marker only for places whose kind is in the settlement family. `tools/ArgoniaPlugin/NewWorldMap.cs:159` writes that type into each marker. The place records (`newworld/story/data/db/place.jsonl`) hold no marker field; their `symbol_id` is the symbol of the source map.

Places: 259. With a world marker: 116. With none: 143.

| Marker type | Count | Place kinds | Places |
|---|---|---|---|
| Settlement | 53 | village 29, hamlet 24 | Acra-Tiin, Amalaja, Armanias, Arorha, Ayiin, Badal, Chasepoint, Gaweja, Giovesse, Guxal, Hirecan, Hixinoag, Icalca, Inoio, Joxhi, Julo, Ka-Asei, Karketa, Khiar, Lujei, Luntoc, Marzai, Myroleon, Nacydes, Natai, Naxan, Nemeon, Noota Nara, Nundi, Oeneas, Oju, Olvani, Oxayo, Renhu, Sal-Axan, Salaxul, Seafalls, Shalaia, Siluo, Slough Point, Surkina, Tapauo, Tei-Kur, Tenmal, Tselan, Tydeos, Umpholo, Xi-Inou, Xibcan, Yalugo, Yina, Ysan, Yuva-Goli |
| Camp | 41 | outpost 41 | Sedgeweir, Tseli-Oon, Gaxu-Reet, Xuvagol, Neexa-Lul, Ranvos Landing, Orji-Hael, Tazhul, Thornway Watch, Yuvexa, Redclay Watch, Marshgate Watch, Nuxhal, Hokal-Ush, Reeka-Veesa, Uzu-Tegh, Causeway-Head Post, Banu-Veeth Post, Reed-Sill Weir, Ashgate Landing, Tzel-Haar, Jal-Resh Post, Ukeel Station, Xal-Tarek, Hutan-Aru, Vel-Sapha Stand, Xul-Banu Post, Olaxa Station, Sakeepa Station, Deshaa Post, Ixu-Maan, Nahk-Zeel Station, Hutan-Veel, Reek-Anu, Sarth-Hul Station, Teth-Kasa Station, Sedge-Kal Camp, Vesh-Aneel, Teel-Fen Weir, Hutan-Ketu, Zul-Meeka Station |
| City | 11 | city 11 | Archon, Aroxhu, Blackrose, Gideon, Helstrom, Lilmoth, Soulrest, Stormhold, Thorn, Truowa, Tsonac |
| Town | 10 | town 10 | Gul-Tej, Inoja, Jal-Veesa, Jarecai, Kharaxos, Korydon, Mir-Xal, Toklea, Uluo, Alten Corimont |
| Landmark | 1 | belvedere 1 | Bramman's Watch |

## Places with no marker type

| Place kind | Count | Places |
|---|---|---|
| tribal-camp | 14 | Hanaxi Roost, Seth-Alaxh Roost, Zeeraxun Roost, Tumnatu Cattail Camp, Tumnatu Reed Camp, Hiss-Bank Camp, Mud-Croak Camp, Ixha-Neeth Camp, Veshu-Taal Camp, Karsh-Naal Camp, Dry-Fang Camp, Nul-Sakeesh Camp, Salt-Tooth Camp, Ushaan Camp |
| imperial-ruin | 12 | Agia Nero, Fort Sallowmoth, Brackwater Waystation, Mudmoth, Fort Lowmoth, Mistwatch, Aldanus Watchtower, Nine Reeds Waystation, Wrackmoth, Gideon South Watch, Aphon Signal Tower, Calvian Waystation |
| velothi-ruin | 12 | Bala Karag, Balormaak, Kaochalit, Kharraluhl, Kornakim, Ovezza, Vorannuhl, Ruined Velothi Shrine of Nyrath-Ven, Anvadas, Sethiral, Mazurath, Virtluush |
| shipwreck | 11 | Wreck of the Salt Heron, The Kelp Lantern, Wreck of the Tidewarden, Wreck of the Silt Bride, Wreck of the Pale Harvest, Wreck of the Brindle Gull, Wreck of the Stormwidow, Wreck of the Resolute Crest, Wreck of the Brine Gull, The Grey Heron, The Sallow Anne |
| mine | 10 | Xanuc Diggings, Chalkmoth Pit, Kalaxo Cut, Coldbrine Mine, Tenmal Pits, Old Goldseam, Blackdrift, Ninth Shaft, Ashfall Cut, Vicrium |
| farm | 9 | Ixa-Ruu Farm, Seeku Farm, Wattle-Pool Farm, Tal-Neesh Farm, Brineflat Farm, Saltmeadow Farm, Reedfall Farm, Vandrel Farm, Urvyn Farm |
| lilmothiit-ruin | 9 | Kit Mounds, Brushmound, Ashiit Den, Kitsa Burrow, Reknaa-iit Mound, Rushiit Den, Tailfall Mound, Tailhollow, Ra'tal Den |
| abandoned-village | 8 | Sheh-Ara, Oru-Neel, Meris-Keth, Zeh-Orun, Zul-Etha, Bucalos, Khariton, Tarak Shan |
| fort | 8 | Fort Chalkmoth, Fort Gysilla, Fort Reedmoth, Fort Shellmoth, Fort Silvermoth, Fort Thornmoth, Fort Willowmoth, Southwatch Keep |
| kothringi-ruin | 8 | Kyrenos, Meliton, Pelaxis, Dorianth, Mnemosa, Aithros, Calyphe, Eurydike |
| ayleid-ruin | 7 | Orimel, Anutasil, Mirasel, Gandranen, Gemin, Loriasel, Nenria |
| sunken-ruin | 7 | Teku-Sul Spire, Haxtil-Meht Spire, Zeshul-Tha Spire, Naxiil-Ru Spire, Okhu-Thteel Spire, Va-Seeth Spire, Thul-Kesh Spire |
| landmark | 3 | Echo Deep, Percar Scar, Proving Ground |
| estate | 3 | Dunhallow Plantation, Silt-Orrel Estate, Mereweather Estate |
| keep | 3 | Fort Rustmoth, Fort Swiftmoth, Rainbreaker Keep |
| logging-camp | 3 | Cutbank Camp, Redtimber Camp, Redgum Camp |
| peak | 3 | The Grey Tooth, Nacydes Watch, Aunike Crown |
| cave | 2 | Sahlpesh Cave, Kelp-Mouth Cave |
| ferry | 2 | Delta Ferry, Lujei Ferry |
| lighthouse | 2 | Mistfall Light, Seafalls Lighthouse |
| outlaw-camp | 2 | Hollow Tide Camp, Marque Landing |
| quarry | 2 | Stonecut Quarry, Redbank Quarry |
| station | 1 | Bell Station |
| prison | 1 | Blackrose Prison |
| homestead | 1 | Tidewatch Homestead |
