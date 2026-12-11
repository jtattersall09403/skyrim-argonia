# Rounds 5 and 6: every place typed, the set in obsidian and bone (2026-12-11)

## How Skyrim types its places (measured)

Every placed map marker in Skyrim.esm and Dragonborn.esm, by type, with the first places that carry it (read with
`tools/argonia_world/esm.py`). Villages of a few houses are Town (Riverwood, Ivarstead); a lone farm, lodge or estate
is Settlement (Goldenglow Estate); bandit and Forsworn camps are Camp; forts, keeps and redoubts are Fort;
watchtowers and beacons Imperial tower; cabins and abandoned lodges Shack; peaks and monuments Landmark; landings
Docks.

| Type | Markers | First places |
|---|---|---|
| Cave | 77 | Benkongerike; Bleakcoast Cave; Blind Cliff Cave; Bloated Man's Grotto; Bonechill Passage |
| NordicRuin | 40 | Angarvunde; Ansilvund; Arcwind Point; Bleak Falls Barrow; Bloodskal Barrow |
| Fort | 30 | Ashfallow Citadel; Bloodlet Throne; Broken Tower Redoubt; Cracked Tusk Keep; Darklight Tower |
| Shack | 19 | Abandoned Lodge; Abandoned Shack; Alchemist's Shack; Angi's Camp; Anise's Cabin |
| Landmark | 19 | Altar of Thrond; Bard's Leap Summit; Brodir Grove; Deep Folk Crossing; Frykte Peak |
| DwemerRuin | 15 | Alftand; Avanchnzel; Bthardamz; Fahlbtharz; Great Lift at Alftand |
| ImperialCamp | 13 | Eastmarch Imperial Camp; Falkreath Imperial Camp; Hjaalmarch Imperial Camp; Markarth Military Camp; Pale Imperial Camp |
| StormcloakCamp | 13 | Falkreath Stormcloak Camp; Haafingar Stormcloak Camp; Hjaalmarch Stormcloak Camp; Markarth Military Camp; Pale Stormcloak Camp |
| Mine | 12 | Bilegulch Mine; Broken Tusk Mine; Damphall Mine; Darkwater Crossing; Embershard Mine |
| GiantCamp | 12 | Bleakwind Basin; Blizzard Rest; Broken Limb Camp; Cradlecrush Rock; Guldun Rock |
| Settlement | 12 | Black-Briar Lodge; Brandy-Mug Farm; Dark Brotherhood Sanctuary; Dawnstar Sanctuary; Goldenglow Estate |
| Camp | 11 | Bujold's Retreat; Dragon Bridge Overlook; Druadach Redoubt; Haknir's Shoal; Halted Stream Camp |
| NordicDwelling | 11 | Four Skull Lookout; Hamvir's Rest; Journeyman's Nook; Kjenstag Ruins; Lost Valkygg |
| Doomstone | 11 | The Apprentice Stone; The Atronach Stone; The Guardian Stones; The Lady Stone; The Lord Stone |
| DragonLair | 11 | Ancient's Ascent; Autumnwatch Tower; Bonestrewn Crest; Dragontooth Crater; Eldersblood Peak |
| ImperialTower | 10 | Abandoned Prison; Falkreath Watchtower; Pinefrost Tower; Refugees' Rest; Rift Watchtower |
| Shipwreck | 10 | Dainty Sload; Hela's Folly; Orphan's Tear; Pilgrim's Trench; The Katariah |
| NordicTower | 9 | Bannermist Tower; Bleakwind Bluff; Cradle Stone Tower; Dead Crone Rock; Nilheim |
| Town | 8 | Dragon Bridge; Helgen; Ivarstead; Karthwasten; Riverwood |
| WheatMill | 7 | Battle-Born Farm; Chillfurrow Farm; Loreius Farm; Pelagia Farm; Salvius Farm |
| Clearing | 5 | Autumnshade Clearing; Clearpine Pond; Clearspring Tarn; Headwaters of Harstrad; Mara's Eye Pond |
| Stable | 5 | Katla's Farm; Markarth Stables; Riften Stables; Whiterun Stables; Windhelm Stables |
| Shrine | 5 | Sacellum of Boethiah; Shrine of Azura; Shrine of Mehrunes Dagon; Shrine to Peryite; Statue to Meridia |
| Grove | 5 | Evergreen Grove; Giant's Grove; Greenspring Hollow; Shrouded Grove; Witchmist Grove |
| WoodMill | 5 | Anga's Mill; Half-Moon Mill; Heartwood Mill; Mixwater Mill; Solitude Sawmill |
| DLC02StandingStones | 5 | Beast Stone; Earth Stone; Sun Stone; Water Stone; Wind Stone |
| Pass | 4 | Moesring Pass; North Cold Rock Pass; South Cold Rock Pass; Wayward Pass |
| Farm | 4 | Hlaalu Farm; Hollyfrost Farm; Merryfair Farm; Old Attius Farm |
| OrcStronghold | 4 | Dushnikh Yal; Largashbur; Mor Khazgur; Narzulbur |
| Lighthouse | 2 | Frostflow Lighthouse; Solitude Lighthouse |
| Docks | 2 | East Empire Company Warehouse; Northshore Landing |
| WinterholdCapitol | 1 | Winterhold |
| MorthalCapitol | 1 | Morthal |
| FalkreathCapitol | 1 | Falkreath |
| DawnstarCapitol | 1 | Dawnstar |
| WinterholdCastle | 1 | College of Winterhold |
| WindhelmCastle | 1 | Palace of the Kings |
| WindhelmCapitol | 1 | Windhelm |
| RiftenCastle | 1 | Mistveil Keep |
| RiftenCapitol | 1 | Riften |
| MarkarthCastle | 1 | Understone Keep |
| MarkarthCapitol | 1 | Markarth |
| WhiterunCastle | 1 | Dragonsreach |
| WhiterunCapitol | 1 | Whiterun |
| SolitudeCastle | 1 | Blue Palace |
| SolitudeCapitol | 1 | Solitude |
| DLC02ToSolstheim | 1 | Solstheim |
| DLC02ToSkyrim | 1 | Skyrim |
| DLC02TelvanniTower | 1 | Tel Mithryn |
| DLC02RavenRock | 1 | Raven Rock |
| DLC02MiraakTemple | 1 | Temple of Miraak |

## Our places, typed the same way

Owner, chat 2026-12-11: "Yes of course fill! ... Do it sensibly based on what each place is." Every place kind now
has its type in `tools/newworld/world/mapdata.py` (`MARKER_TYPE`), and six places whose record sets them apart have
their own (`MARKER_TYPE_OF`). Before: Settlement 53, Camp 41, City 11, Town 10, Landmark 1; 143 places had none.
After: Settlement 56, Camp 55, Fort 15, Velothi ruin (TelMithryn) 12, Mine 12, City 11, Shipwreck 11, Town 10,
Shack 9, Imperial tower 9, Farm 9, Lilmothiit den (NordicDwelling) 9, Kothringi ruin (NordicTower) 8, Ayleid ruin
(DwemerRuin) 7, drowned xanmeer (NordicRuins) 7, Landmark 6, Docks 5, Wood mill 3, Cave 2, Lighthouse 2, Clearing 1.
Plainly the wrong sort before: Ranvos Landing and Ukeel Station, from Camp to Docks. The world's map stage and its
markers are stale until the next world build.

Possible splits, for the owner's choice: City (stilt cities, Imperial-stone cities, mound capitals), Camp (friendly
tribal posts, hostile tribal camps, outlaw camps), Settlement (villages, rice estates), Mine (working pits, burned
gold shafts), Landmark (peaks, a pirate tower).

## The bars, and how they are met

- No two glyphs in use more alike than Skyrim's own closest pair, Dwemer and Fort, 0.738
  (shapes overlaid at the map's 24 px, plain and after a 1 px blur). Ours: DLC02TelvanniTower and Shack, 0.600.
- Every glyph in use reads in both states on the in-game map (owner: the game has no compass strip or paper map).
  No still of the world map exists, so its ground colours are sampled from four outdoor walk stills (5th to 95th
  luminance percentile) with a light grey for cloud. A glyph reads when its edge ring or its fill clears 3 to 1:
  36 of 36 cases, worst 3.03 to 1, for flat, hand-textured and
  photo-textured obsidian and bone. What makes it work is Skyrim's edge weight (16 of 256 units); the thin edge we
  drew from round 2 on failed.
- Stilts only where most of a type's places stand on stilts: one glyph, the broken hut (5 of 9 places).

## The page

The owner's page shows only the set, the finish and a short note: glyphs are vector (traced from the cleaned shape),
textures are 1024 px swatches drawn inside the vector outline. Only obsidian and bone go forward. Earlier rounds,
the other finishes and the measurements are on a second, linked working page.

Fal fees for all six rounds: about 5.61 US dollars, 97 pictures.
