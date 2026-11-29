# Room goods by culture and wealth

What a household's tableware and soft goods are, by its culture (the eighteen of
`newworld/sources/research/cultures.json`) and its wealth band (`place-people`, W1 to W5). The one table `place-dressing`
(Furnishing a room) and `place-stock` (Food, drink and books) read. Pieces are the ones we hold (the piece index,
`look find`); a lower band may hold one piece of the band above.

Each cell is marked: **CANON** (the lore says it, cited), **EXTRAPOLATED** (reasoned from the lore, the reason in a
clause) or **HELD-ONLY** (the lore says nothing; chosen because it is the piece we hold that fits).

## The common ground

- **Argonian tableware is organic** (CANON: "baby haj mota shells make bowls, turtle shells platters, wasso leaves
  napkins", `story/lore/loading-facts.json`, Lore:Argonian Cuisine; `story/lore/topics/loading-facts.md` line 636).
  Small foods are served in **painted clay bowls**, xeech-boks (CANON, `loading-facts.md` line 637; the Bright-Throats'
  painted white clay bowls, line 422). Bowls are made by hand from shell, bone or clay (CANON, the Trial of the Perfect
  Bowl, line 665).
- We hold no shell bowl or turtle-shell platter. The organic ladder is carried by bone bowls
  (`ALPAShamanBoneBowl01-03`), wood (`BasicWoodenPlate01`, `BasicWoodenBowl01`), baskets, and the native clay of King
  of the Murkmire, Argonian Lake House (`00GV_Cup`, `00GV_Plate01-03`) and Curse of Cipactli
  (`CIPHTBMJunglePitcher1-2`): HELD-ONLY.
- **Glazed ware** (`GlazedBowl01`, `GlazedJugSmall01`, `GlazedPlate01`, `Glazed02Urn01`, `DDRGlazed*`; never the
  `Nordic` variants) is the marsh's fired and painted clay at the middle band: EXTRAPOLATED (the xeech-bok is painted
  clay; Black Marsh fires pottery with washtongue powder, `loading-facts.md` line 22).
- **Silver** (`SilverPlate01`, `SilverGoblet01`, `SilverJug01`, `SilverBowl01`) and **gold** (`WTGold*`) are imported
  wealth: EXTRAPOLATED (Black Marsh mines little precious metal of its own; a rich household shows the Empire's trade).
- **Never in a home**: Dwemer, Falmer and Ayleid ware (ruins and quests only), Nordic pieces (decision 0006), the
  bloodied Dawnguard cups.

## By culture

| Culture | Poor (W1-W2) | Middle (W3) | Upper and rich (W4-W5) | What tells it apart |
|---|---|---|---|---|
| Root-Folk of Helstrom (forest-green) | wood, bone bowls, baskets (CANON organic; they "build nothing new in stone", cultures.json line 15) | native clay and painted glazed bowls (EXTRAPOLATED, xeech-boks) | glazed whole, at most one silver cup for a guest (EXTRAPOLATED: the most traditional people buy least) | the most organic: bone and wood even in a rich house; Hist sap jars on the shelf |
| Sedge-Wardens of Jal-Veesa (jade) | wood, baskets, reed mats (CANON: a market of reed boats and mats, line 39) | native clay, glazed bowls (EXTRAPOLATED) | glazed, one silver piece (EXTRAPOLATED) | reed everywhere: mats, baskets, reed bundles in place of shelves |
| Naka-Desh, Riverbacks (indigo) | wood, bone, baskets (CANON organic) | native clay (HELD-ONLY) | one iron or metal plate (`VLTMetalPlate`) (EXTRAPOLATED: they deal with Gideon "for salt and iron", line 31) | the sparest: no glazed ware, fish-gear on every surface |
| Agaceph (lime) | wood, bone (CANON organic) | glazed (EXTRAPOLATED) | glazed with books beside (CANON: they "read, keep books taken from dead missions", line 47) | books and mission goods in a poor house, more than its band would hold |
| Hutan-Tzel (magenta) | wood, bone, baskets (CANON organic) | native clay (HELD-ONLY) | carved bone and a totem piece (EXTRAPOLATED: they carve rune totems, line 55) | carved and rune-marked things |
| Three Waters Tribe (plum) | wood, baskets, shellfish shells as bowls where held (CANON: they gather shellfish and rice, line 95) | native clay (HELD-ONLY) | a smuggled silver piece (EXTRAPOLATED: they run the routes customs do not see, line 95) | a raft house's goods, light and portable; one smuggled luxury |
| Spray-Folk of Seafalls (pearl) | wood, bone, baskets (CANON organic) | native clay (HELD-ONLY) | glazed (EXTRAPOLATED) | votives and sea things kept among the tableware (CANON: votives in the spray, line 87) |
| Warden Marches (crimson-red) | wood, plain clay; tankards (EXTRAPOLATED: garrison households in Imperial forts, line 7) | glazed and pewter-grey `BasicPlate01` (EXTRAPOLATED) | silver beside glazed for an officer (EXTRAPOLATED) | soldiers' ware: tankards and plain plates, few baskets |
| Chime-Keepers (oxblood) | wood, bone, native clay (CANON organic) | tin and copper: metal cups and plates (`VLTMetalPlate`, `SOMRShipMetalPlate`) (CANON: "chimes of tin and copper hung from every eave, metal-woven rope", line 71) | metal and silver (EXTRAPOLATED) | metal at the middle band, where every other marsh people has clay |
| Clay-Mound People of Aroxhu (rust) | native clay, more than their band would hold elsewhere (CANON: they "fire pottery and trade clay and dye", line 111) | glazed whole (CANON, as left) | glazed, painted; one silver piece (EXTRAPOLATED) | clay and painted ware at every band; dye pots |
| Stone-Sleepers of Tsonac (sky-blue) | wood, bone, native clay (CANON organic) | glazed (EXTRAPOLATED) | glazed and stone vessels where held (EXTRAPOLATED: they build in stone, line 119) | stone and old-foundation pieces; a dream-reader's bowl |
| Mine-Burners of the Banujha (steel-blue) | wood, bone (CANON organic) | iron plates and cups from burned concessions (`VLTMetalPlate`) (EXTRAPOLATED: they burned the Imperial mines, line 127) | metal with an Imperial piece kept as a trophy (EXTRAPOLATED) | iron where others have clay; no Imperial luxury given freely |
| Archon Harbour Folk (gold) | wood, plain clay | glazed whole, pewter-grey plates (EXTRAPOLATED: the province's legal port, East Empire Company buildings, line 23) | silver whole; gold only a merchant councillor's | the most traded: one foreign piece in most houses |
| Gideon Frontier (pale-green) | wood, red-clay pottery (CANON: they deal in red-clay pottery, line 79) | glazed whole (EXTRAPOLATED, Imperial habits) | silver whole (EXTRAPOLATED: "the most Cyrodiilic country", line 79) | red clay and Cyrodiilic silver side by side |
| Lilmoth and the Murkmire Coast (rose) | wood, native clay | glazed | silver (EXTRAPOLATED: a merchant council, line 103) | foreign goods only on the docks' side of town |
| Island of Blackrose (olive) | wood, plain clay | glazed | silver (EXTRAPOLATED: everything moving south passes the island, line 63) | goods of every river: one piece from each neighbour |
| Soulrest and the Topal Coast (umber) | wood, plain clay | glazed, pewter-grey | silver, an Imperial set left from the old capital (EXTRAPOLATED: the half-empty Imperial quarter, line 143) | Imperial pieces gone shabby: chipped and odd |
| Shadowfen Border, Stormhold (stone-grey) | wood, plain clay | glazed; in a Dunmer house Dunmer ware (`DLC2DarkElfUrn`, `DLC2ChitinPlate`, Raven Rock's pots) (CANON: the oldest Dunmer minority, line 135) | silver; Dunmer ware in a Dunmer house | the one place Dunmer and Argonian ware share a street, never a shelf |

## Soft goods

The same ladder (EXTRAPOLATED from the dwellings in each culture's record): reed and grass mats, hay and bedrolls
(poor, and every raft or stilt house over water); woven rugs (middle; never fur pelts, which read as Nordic); Dunmer and Imperial rugs and cushions
only in a town household or a trader's house of the upper bands (Stormhold's Dunmer at any band).
