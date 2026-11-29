# Need trawl: places, southwest.json

Set: `newworld/sources/research/places/southwest.json` key `records`: 43 records (all covered). `SW` = southwest.json. Source holdings judged from each record's notes.source (the source pool names the pieces); held pieces from have-get-make.md sections 1 to 4 and catalogue searches (`tools.places search query`, the search that found a piece is named in its row). Ordinary crates, pots, chairs and stations are not rows.

| record | thing | quote (a few words) | where (file:line or field) | verdict | held piece or rewrite target | why (the hard requirement, or why it can go) |
|---|---|---|---|---|---|---|
| soulrest | stone Imperial quarter, gate, shops | "stone Imperial quarter at the peninsula's neck" | SW soulrest notes.look, notes.source | HELD | Solitude (Skyrim) Imperial stone and gate pieces, rank-0 source | Imperial stone, not Nordic |
| soulrest | stilt and timber wharves, harbour | "timber and stilt wharves below" | SW soulrest notes.look, notes.source | HELD | Lilmoth (KotM) harbour and wharf pieces; RTDockBld* docks (search "boatyard") | named in source note |
| soulrest | xanmeers etched with wraxu | "xanmeers etched with wraxu" | SW soulrest notes.look | REWRITE | Root Whisper xanmeer ruin pieces (KotM), plain | xanmeer held; wraxu etching cosmetic, no quest uses it |
| soulrest | shrine of the Nine | "small shrines" of the Nine | SW soulrest notes.faith, gives shrine-blessing | HELD | SNineDivineShrine `Skyrim.esm:072178` (search "Divines shrine niche") | Imperial, not Nordic |
| soulrest | harbour smelter | "harbour smelter" | SW soulrest gives smelter, notes.source | HELD | Skyrim smelter set | vanilla station |
| blackrose | stilt districts, boardwalks, docks | "stilt and boardwalk districts" | SW blackrose notes.look, notes.source | HELD | Lilmoth stilt houses and dock pieces (KotM); Black Rose source docks | named in source note |
| blackrose | walled island core of stone | "walled island core of stone" | SW blackrose notes.look | HELD | Lilmoth stone ruin pieces (KotM) | named in source note |
| blackrose | canoes everywhere; canoe-men at the landing | "canoes everywhere" | SW blackrose notes.look, gives boat-stop | REWRITE | KotM ALPABoat02/03 (search "pole boat") | no canoe held; boat stop uses native boats |
| blackrose | drowned Hist as a placed tree and shrine on the lake floor | "drowned Hist as a placed tree" | SW blackrose notes.source, gives shrine-blessing | HELD | KotM HistTree02-05 (search "Hist tree") | Hist trees held; water plane over it |
| blackrose | enchanting table in the beached hulk | "enchanting table in the beached hulk" | SW blackrose notes.source | HELD | BYOHHouseInteriorPart033EnchantingTable01 (search "enchanting table"); ShipLongBoatWreck01-03 | held |
| blackrose | toll gate on the core's landing | "toll gate on the core's landing" | SW blackrose notes.source | REWRITE | stockade barrier + CypressStockadeScaffoldPosts01 | have-get-make s4 row 7: composed barrier |
| blackrose | earthworks in the marsh | "old siege earthworks" | SW blackrose notes.present | HELD | land brush mounds, CaveGDirtMound (search "turf dome mound") | ground work |
| blackrose-prison | Blackguard banners and fires on the upper wall | "Blackguard banners and fires on the upper wall" | SW blackrose-prison notes.look, notes.source | NEED | none: HTBM Xan/Imperial banners and Incaendo banners carry no Blackguard emblem (search "Blackguard banner"); flat emblem on a held banner = cheap make | the prison is held by the Blackguards' heirs; a banner is how the player reads who holds it (faction presence) |
| blackrose-prison | grey Lilmothiit rubble fortress part sunk in water | "grey stone fortress of Lilmothiit rubble" | SW blackrose-prison notes.look | HELD | Cracked Tusk (Skyrim) walls refaced with Lilmothiit rubble (KotM) | named in source note |
| blackrose-prison | prison gate | "the prison gate where the map marker stands" | SW blackrose-prison notes.source | HELD | ImpSmallPortGate `Skyrim.esm:06D023`, PortGateBase01 (search "prison gate portcullis") | Imperial portcullis held |
| blackrose-prison | yard forge | "yard forge" | SW blackrose-prison gives forge | HELD | vanilla forge | vanilla station |
| toklea | stilt houses on stone footings | "stilt houses on stone footings" | SW toklea notes.look, notes.source | HELD | Toil's End Kothringi huts and CIPHTBMVillKothGreatHouse (HTBM); Root Whisper footings | named in source note |
| toklea | tin and copper chimes on every eave | "chimes of tin and copper hanging from every eave" | SW toklea notes.look, notes.economy | HELD | ALPAClutterWindchime01Yellow `King of the Murkmire.esp:198D13`; AshlanderWindChimes (search "wind chime") | held chimes stand for tin/copper |
| toklea | rope-walks and a boatyard on the channel | "neat rope-walks and a boatyard" | SW toklea notes.look, notes.source | REWRITE | dock pieces (Toil's End) with BanditPole posts and ALPABoat02/03 | no boatyard model (search "boatyard"); cosmetic |
| toklea | chime-smith's smelter and forge | "chime-smith's smelter" | SW toklea gives smelter, forge | HELD | vanilla smelter and forge | vanilla stations |
| mir-xal | toll gate, pentagon walls, timber and reed buildings | "toll gate on the road" | SW mir-xal notes.look, notes.source | HELD | Fort Frostmoth Lost Quarters walls and gate; Alten Meerhleel (KotM) timber and reed buildings | named in source note |
| mir-xal | small Sithis shrines on the main street | "Small Sithis shrines" | SW mir-xal notes.faith | REWRITE | small held clutter shrine of urn and candle on a post | no Sithis shrine model; no quest depends |
| mir-xal | warehouse quay, teamsters' yard | "warehouse quay" | SW mir-xal notes.source | HELD | Alten Meerhleel dock pieces and CartFurnStatic01 (search "cart wagon") | held |
| lujei | Argonian stilt houses on a muddy shore | "Stilt houses on a muddy shore" | SW lujei notes.look | HELD | Keeba Hollow huts (KotM, rank-0 source) | named in source note |
| lujei | fish-drying rack frame | "a fish-drying rack frame" | SW lujei notes.look | HELD | FishRack02 `Skyrim.esm:0A56FD`, 00GV_FishRack (search "drying rack fish") | found by that search |
| lujei | lantern post at the landing | "a lantern post at the landing" | SW lujei notes.look | HELD | SOMRLanternPost `Journey to Baan Malur.esp:0489DF`, LightPost (search "lantern post") | found by that search |
| lujei | tarred pole-boat yard; pole-boats | "tarred pole-boat yard" | SW lujei notes.look, notes.economy | REWRITE | KotM ALPABoat02/03 (search "pole boat") | no pole-boat or yard model; native boats stand in |
| lujei-ferry | raft moored at the post | "a raft moored at the post" | SW lujei-ferry notes.source, gives boat-stop | REWRITE | KotM ALPABoat02/03 (barge ALPABoat04 for a ferry) | ferry is a travel stop; native boats held (have-get-make s1) |
| lujei-ferry | plank landing, cable post, thatched shelter on stilts | "plank landing, a cable post" | SW lujei-ferry notes.look | HELD | Alten Meerhleel dock and hut pieces (KotM) | named in source note |
| lujei-ferry | lantern pole | "a lantern pole" | SW lujei-ferry notes.look | HELD | SOMRLanternPost (search "lantern post") | found by that search |
| lujei-ferry | eel-skin knot Sithis-token on the landing post | "A knot of eel-skin" | SW lujei-ferry notes.faith | DROP | none | tiny cosmetic token, nothing depends on it |
| natai | low stilt houses on the beach | "Low stilt houses along the beach" | SW natai notes.look | HELD | Seekhat Yol huts on dock pieces (KotM) | named in source note |
| natai | salt pans | "salt pans" | SW natai notes.look | REWRITE | SaltPile `Skyrim.esm:034CDF` and shallow water patches (search "salt pan") | no pan model; piles read the same |
| natai | drying racks | "drying racks" | SW natai notes.look | HELD | FishRack02 (search "drying rack fish") | found by that search |
| natai | driftwood shrine of Sithis | "a driftwood shrine of Sithis" | SW natai notes.faith | HELD | CoastDriftWood03 `Skyrim.esm:086929`, TBPCoastDriftwood (search "driftwood") | found by that search; arranged as a shrine |
| natai | wreck offshore from Skyrim's sunken ship pieces | "the wreck offshore" | SW natai notes.source | HELD | ShipLongBoatWreck01-03 (search "ship hull wreck") | the wreck is its own place shipwreck-0-m111 |
| ka-asei | stilt village of tall stilts, longhouse, moorings | "Houses on tall stilts" | SW ka-asei notes.look | HELD | Keeba Hollow stilt huts and docks (KotM) | named in source note |
| ka-asei | rope bridges between stilt houses | "joined by rope bridges" | SW ka-asei notes.look | REWRITE | plank walkways (KotM cypress walkways, SOMRPlatformPole) | no rope bridge held (search "rope bridge": Riften canal bridges only); walkways read the same |
| ka-asei | fish traps; nets drying on walkways | "nets drying on the walkways" | SW ka-asei notes.look, gives fishing | HELD | ccBGSSSE001_HangingNet01/03, FishingGearNetBasket (search "fishing net rack") | found by that search |
| ka-asei | cord of knots under the longhouse eaves; reeds on stilts | "a knot in a cord under the longhouse eaves" | SW ka-asei notes.faith | DROP | none | cosmetic token |
| ka-asei | boats moored below | "boats moored below" | SW ka-asei notes.look | REWRITE | ALPABoat02/03 | native boats held |
| amalaja | reed houses on a sandy headland | "Reed houses on a sandy headland" | SW amalaja notes.look | HELD | Seekhat Yol reed huts (KotM) | named in source note |
| amalaja | line of fishing boats on the beach | "a line of fishing boats on the beach" | SW amalaja notes.look | REWRITE | ALPABoat02/03 beached | native boats held |
| amalaja | rice-straw shrine on the dune | "small rice-straw shrine" | SW amalaja notes.faith | REWRITE | SOMRThatchBale / RP_IndianRiceGrass on a post (search "rice straw shrine") | no shrine model; cosmetic |
| amalaja | rice sacks under tarps | "rice sacks under tarps" | SW amalaja notes.look | HELD | MiscSackLargeFlat02Yam `Journey to Baan Malur.esp:0D0B12`, MorrClutterBasketSacks (search "rice sack") | found by that search |
| tei-kur | thatched huts on raised plank platforms with rice stores | "thatched huts on raised platforms" | SW tei-kur notes.look | HELD | Seekhat Yol huts on plank platforms (KotM) | named in source note |
| tei-kur | terraced paddies, boardwalk road | "Paddies in shallow terraces" | SW tei-kur notes.look | HELD | saltrice planting in the delta regions (have-get-make s1) | planted, not built; terraces by land brush |
| tei-kur | channel fish traps | "fish traps" | SW tei-kur notes.source | REWRITE | fence pieces plus ccBGSSSE001_FishingGearBasketOfFish01 (search "fish trap") | no trap model; cosmetic |
| delta-ferry | raft moored at landing | "a raft moored at the landing post" | SW delta-ferry notes.source, gives boat-stop | REWRITE | KotM ALPABoat02/03, barge ALPABoat04 | ferry stop uses native boats |
| delta-ferry | moored ship The Lady Padomay, hold as ferry house | "moored ship, The Lady Padomay" | SW delta-ferry notes.source | HELD | The Lady Padomay (KotM), rank-0 source | named in source note |
| delta-ferry | lamp post at the landing end | "a lamp post at the end" | SW delta-ferry notes.look | HELD | SOMRLanternPost (search "lamp post") | found by that search |
| delta-ferry | carved gar-tooth on the landing post | "a carved gar-tooth" | SW delta-ferry notes.faith | REWRITE | 00GV_ArgonianBoneChimes01 `ArgonianLakeHouse.esl:00002D` on the post | no gar-tooth model (search "gar tooth": other teeth only); bone token stands in |
| farm-6-m97 | stilted house, rice shed | "stilted house stands above the paddies" | SW farm-6-m97 notes.look | HELD | Seekhat Yol stilt pieces (KotM) | named in source note |
| farm-6-m97 | rice paddies, reed beds | "above the paddies" | SW farm-6-m97 notes.source | HELD | saltrice planting, reeds (have-get-make s1) | planted |
| farm-6-m97 | family boat at the landing | "the family's boat at the landing" | SW farm-6-m97 notes.source, notes.hooks | REWRITE | ALPABoat02 | native boat held |
| salaxul | wooden jetty | "A wooden jetty runs out" | SW salaxul notes.look | HELD | dock pieces from Alten Merihall / Seekhat Yol (KotM) | named in source note |
| salaxul | drying racks above the beach | "drying racks above the beach" | SW salaxul notes.look | HELD | FishRack02 (search "drying rack fish") | found by that search |
| salaxul | Sithis shrine of piled conch shells | "shrine of piled conch shells" | SW salaxul notes.faith | HELD | Shell01 `King of the Murkmire.esp:0B7A9B` piled (search "conch shell") | found by that search |
| salaxul | salt pan behind the huts | "a salt pan behind them" | SW salaxul notes.look | REWRITE | SaltPile (search "salt pan") | as natai |
| salaxul | thatched huts on raised platforms | "low thatched huts on raised platforms" | SW salaxul notes.look | HELD | Seekhat Yol huts (KotM) | named in source note |
| khariton | stilt houses on stone footings, rotted and roofless | "stilt houses on stone footings stand rotted" | SW khariton notes.present, notes.source | HELD | Keeba Hollow stilt-hall pieces (KotM) roofless; ArgoniaWorld -10,-44 footings | named in source note |
| khariton | tin chimes rusting in the central tree | "tin chimes rusting in the reeds" | SW khariton notes.faith, notes.look | HELD | ALPAClutterWindchime01Yellow; moss and silt twins (own_bases) | found by search "wind chime" |
| khariton | Blackguard watch post of hide tents | "Blackguard watch post of hide tents" | SW khariton notes.source | HELD | Ree-An-Wo hide tents (KotM) | named in source note |
| khariton | Blackguard watch post (no banner named) | "Blackguard watch post" | SW khariton held_by | VIBE | none; a Blackguard flat emblem | record names no banner; a mark would help read the post |
| bucalos | stone footings and half-fallen hall | "Stone footings, a half-fallen hall" | SW bucalos notes.look, notes.source | HELD | Root Whisper Village xanmeer ruin pieces (KotM) | named in source note |
| bucalos | rusted chimes; bead cords on doorposts | "rusted chimes"; "bead strings on the doorposts" | SW bucalos notes.look, notes.faith | REWRITE | ALPAClutterWindchime01Yellow with moss twin; bead cords dropped | no bead-string model (search "bead string": necklaces); chime held |
| tarak-shan | ring of tiered halls on the water | "ring of tiered halls standing on the water" | SW tarak-shan notes.look, notes.source | HELD | Teeth of Sithis (KotM) tiered halls | named in source note |
| tarak-shan | Legion banner | "a Legion banner" | SW tarak-shan notes.hooks, notes.source | HELD | CIPHTBMImperialBanner1-4 (HTBM) (search "Imperial banner") | Imperial banner held; Imperial is not our own faction |
| tarak-shan | pile of rusted Imperial arms | "A pile of Imperial arms" | SW tarak-shan notes.hooks | HELD | vanilla weapon clutter | ordinary |
| abandoned-village-2-m104 | leaning stilt halls, ring of black posts, rotting ladder | "Black posts stand in a ring" | SW abandoned-village-2-m104 notes.look | HELD | Keeba Hollow stilt halls and posts (KotM) | named in source note |
| abandoned-village-2-m104 | dead sapling tree on a mud spit | "dead sapling tree" | SW abandoned-village-2-m104 notes.look | HELD | TreeDeadShrub `Skyrim.esm:0A731C` (search "sapling dead tree") | found by that search |
| abandoned-village-9-m97 | ring of grey posts, tilted hall platform | "ring of grey posts" | SW abandoned-village-9-m97 notes.look | HELD | Seekhat Yol platform posts and thatched huts (KotM) | named in source note |
| abandoned-village-9-m97 | dyke with hanging sluice gates | "sluice gates still hanging" | SW abandoned-village-9-m97 notes.look | REWRITE | WRFenceStrGate01 / OldImpRuinWallGate01 gates in a mud bank (search "sluice gate") | no sluice model; gate pieces stand in |
| abandoned-village-9-m97 | grave-stake pulled from the paddy | "grandmother's grave-stake" | SW abandoned-village-9-m97 notes.hooks | HELD | CIPHTBMRuinsXanGraveStake2 (search "grave stake") | also a held dressing kind (GraveStake3) |
| abandoned-village-m4-m109 | three thatched stilt huts sunk to roof peaks, tilted platform | "three roof peaks" | SW abandoned-village-m4-m109 notes.look, notes.source | HELD | KotM thatched stilt huts, plank platform, cypress stumps | named in source note |
| abandoned-village-m4-m109 | fish-bone shrine on the roof; carved grave-stake in the chest | "A fish-bone shrine"; "carved grave-stake" | SW abandoned-village-m4-m109 notes.faith, notes.hooks | HELD | 00GV_ArgonianBoneChimes01; CIPHTBMRuinsXanGraveStake2 | the chest and stake are the main quest's object; stake model held |
| imperial-ruin-2-m109 | broken stone tower and wall, cold forge | "broken stone tower and wall" | SW imperial-ruin-2-m109 notes.look | HELD | Tamriel 18,35 (DepthsOfSkyrim) Imperial ruin; Old Laboratory (KotM) | named in source note |
| imperial-ruin-2-m109 | Imperial crest under creepers | "creepers over its Imperial crest" | SW imperial-ruin-2-m109 notes.look | HELD | CIPHTBMImperialBanner1-4 | Imperial banner held |
| lilmothiit-ruin-1-m107 | three low turf domes, flooded burrows | "Three low turf domes" | SW lilmothiit-ruin-1-m107 notes.look | HELD | Huluxinoag cave pieces (KotM), Haj-Uxith mud domes (have-get-make s3) | held; CaveGDirtMound03 (search "turf dome mound") |
| lilmothiit-ruin-1-m107 | rotting fox-kite poles, carved fox-kite pole | "A line of rotting fox-kite poles" | SW lilmothiit-ruin-1-m107 notes.look, notes.hooks | REWRITE | BanditPole03 / CypressStockadeScaffoldPosts01 with ALPAClutterWindchime01Yellow cloth | no kite pole (searches "fox kite pole", "kite"); the carved pole is one carried item, an ordinary pole carries it; Lilmothiit feel kept by domes |
| lilmothiit-ruin-10-m103 | thorn-wrapped mound, three burrow mouths | "thorn-wrapped mound of turf" | SW lilmothiit-ruin-10-m103 notes.look | HELD | Haj-Uxith mud domes (KotM) + 01THORN `Valenwood.esp:0A695D` (search "bramble thorn") | found by that search |
| lilmothiit-ruin-10-m103 | notched spirit stones facing the lake | "cluster of spirit stones" | SW lilmothiit-ruin-10-m103 notes.faith, notes.hooks | REWRITE | DLC2StoneCircle01 stones (search "spirit stone") | no notch model; one stone is a carried item, a plain stone serves |
| lilmothiit-ruin-m6-m104 | roofless turf hollow half under water, ring of black stumps | "roofless turf hollow" | SW lilmothiit-ruin-m6-m104 notes.look | HELD | Huluxinoag cave pieces; cypress stumps (KotM) | named in source note |
| lilmothiit-ruin-m6-m104 | fox-kite poles and cloth in a tree | "Fox-kite poles lie fallen" | SW lilmothiit-ruin-m6-m104 notes.look, notes.faith | REWRITE | BanditPole03 fallen; ALPAClutterWindchime01Yellow for cloth | as Kit Mounds |
| shipwreck-0-m111 | Khajiit coaster hull on a sand bar, ribs | "broken hull on a sand bar" | SW shipwreck-0-m111 notes.look, notes.source | HELD | ShipLongBoatWreck01-03 and Lair of Ymir hull pieces (search "ship hull wreck") | hull held; Khajiit make not distinct (search "Khajiit ship coaster": Katariah, longboat) so it reads a plain hull |
| shipwreck-0-m111 | cargo: casks of salt, false bottom | "casks of salt" | SW shipwreck-0-m111 notes.hooks | HELD | BarrelSalt `King of the Murkmire.esp:85F8BF`, Satchel of Moon Sugar `Skyrim.esm:0D8E43` | found by searches "salt casks", "moon sugar" |
| chasepoint | timber and stone stilt houses on a spit | "Timber and stone stilt houses on a spit" | SW chasepoint notes.look | HELD | Seekhat Yol huts (KotM) and Imperial pieces | named in source note |
| chasepoint | carts under sheds | "carts under sheds" | SW chasepoint notes.look | HELD | CartFurnStatic01 `Skyrim.esm:104F6F`, DBBrokenWagon (search "cart wagon") | found by that search |
| chasepoint | salvage yard of ship timber | "a salvage yard of ship timber" | SW chasepoint notes.look | HELD | Docks (BM&V) ship pieces; ShipLongBoatWreck | named in source note |
| chasepoint | stone slab Sithis shrine, toll post | "a plain stone slab" | SW chasepoint notes.faith | HELD | HelgenStoneBlock06 slab (search "stack stone blocks"); stockade barrier for the toll post | plain stone |
| acra-tiin | low stilt houses, boat slip | "Low stilt houses stand along the shore" | SW acra-tiin notes.look | HELD | Seekhat Yol huts and docks (KotM) | named in source note |
| acra-tiin | drying racks | "drying racks" | SW acra-tiin notes.look | HELD | FishRack02 | found by "drying rack fish" |
| acra-tiin | salt-white stone at the head of the landing | "salt-white stone" | SW acra-tiin notes.faith | HELD | HelgenStoneBlock06 / DLC2 stone | plain stone |
| naxan | timber stilt houses | "Timber stilt houses stand on the shore" | SW naxan notes.look | HELD | Seekhat Yol stilt and dock pieces (KotM) | named in source note |
| naxan | log landing, logs | "a log landing at the water" | SW naxan notes.look | HELD | CypressLogPileHuge `King of the Murkmire.esp:24710A`, WoodPileCypress (search "log pile") | found by that search |
| naxan | ring of pale stones on the headland | "ring of pale stones" | SW naxan notes.faith | HELD | DLC2StoneCircle01 `Dragonborn.esm:03D447` (search "stone circle pale stones") | found by that search |
| naxan | tanning rack, drying racks | "tanning rack" | SW naxan gives tanning-rack | HELD | CraftingTanningRackScaleMarker `King of the Murkmire.esp:0AAE85` (search "tanning rack") | found by that search |
| mine-m12-m107 | derelict mine: rusted rails, collapsed props, broken sluice, winch house | "Rusted rails run from the mine mouth" | SW mine-m12-m107 notes.look | HELD | MineRailTop*Sided01 `Skyrim.esm:0BA41B`, MineWoodbeam01, Gloombound Mine (search "mine rails cart") | found by that search; sluice by a gate piece |
| mine-m12-m107 | Hist-token on a pole | "crooked Hist-token on a pole" | SW mine-m12-m107 notes.faith | REWRITE | BanditPole03 with a bone token (00GV_ArgonianBoneChimes01) (search "Hist token pole") | no token model; a pole with bone stands in |
| mine-m17-m106 | black-scorched timbers, collapsed portal, overseer's shed | "Black-scorched timbers lean over a collapsed portal" | SW mine-m17-m106 notes.look | HELD | MineWoodbeam01 with ash twin; MineScaffold kit | mine kit held |
| mine-m17-m112 | timber headframe over shaft mouth | "A timber headframe stands over a wide shaft mouth" | SW mine-m17-m112 notes.look | HELD | MineScaffoldBase3Sided01 `Skyrim.esm:045597`, MineRailTop3Sided01 composed (search "mine headframe timber") | no single headframe; the scaffold kit composes it |
| mine-m17-m112 | cracked Imperial votive niche with drowned lamp | "cracked Imperial votive niche" | SW mine-m17-m112 notes.faith | REWRITE | a lamp in a wall niche of the mine kit (search "votive niche") | no niche model; cosmetic |
| mine-m22-m103 | open cut, gas vents, ash slopes, charred post | "black pit with gas shimmering" | SW mine-m22-m103 notes.look | REWRITE | TrapPoisonGasSmoke effect, fire light, ash/dead pieces (searches "fire vent flame", "steam vent gas") | no vent model; effects stand in |
| mine-m22-m103 | scorched Hist-token nailed to a post | "scorched Hist-token" | SW mine-m22-m103 notes.faith | REWRITE | BanditPole03 burned | as m12 |
| quarry-m14-m107 | terraced cut, stacked blocks | "stacked grey blocks" | SW quarry-m14-m107 notes.source | HELD | HelgenStoneBlock06 / ImpStoneBlock04Velothi stacks (search "stack stone blocks") | found by that search |
| quarry-m14-m107 | stone sled | "stone sled track" | SW quarry-m14-m107 notes.look | DROP | none (search "sled") | a track is ground; no sled needed |
| quarry-m14-m107 | Sithis niche in the cutting shed | "small Sithis niche" | SW quarry-m14-m107 notes.faith | DROP | none | a niche in a shed wall; cosmetic |
| quarry-m18-m109 | red-stained cut, shed, niche in the face | "red-stained cut" | SW quarry-m18-m109 notes.look | HELD | Frostmoon Crag mine and camp pieces (Dragonborn) | named in source note |
| logging-camp-m20-m107 | bunk house, log yard, felling post | "a bunk house, a log yard stacked with red gum" | SW logging-camp-m20-m107 notes.look | HELD | Chillwater Mill lumber pieces (Wyrmstooth); CypressLogPileHuge; CypressStockadeScaffoldPosts01 (search "felling post") | found by those searches |
| logging-camp-m20-m107 | gar jaw on the felling post | "a gar jaw" | SW logging-camp-m20-m107 notes.faith | REWRITE | 00GV_ArgonianBoneChimes01 | as delta-ferry gar-tooth |
| logging-camp-m20-m107 | tanning rack | "tanning rack by the bunkhouse" | SW logging-camp-m20-m107 gives tanning-rack | HELD | CraftingTanningRackScaleMarker | found by "tanning rack" |
| imperial-ruin-m17-m113 | broken stone tower open at top | "broken stone tower stands on a rise" | SW imperial-ruin-m17-m113 notes.look | HELD | Highpoint Tower (Dragonborn) Imperial fort tower, rank-0 | named in source note |
| imperial-ruin-m17-m113 | brass signal mirror bolted to the top, signal lamp | "brass signal mirror" | SW imperial-ruin-m17-m113 notes.hooks | REWRITE | SOMRLamp `Journey to Baan Malur.esp:005A8C` as lamp; MorrClutterMirror (search "brass signal mirror") | mirror is a hook for a keeper's request; a held mirror or lamp serves |
| imperial-ruin-m17-m113 | Divines' niche with a rain bowl | "Divines' niche" | SW imperial-ruin-m17-m113 notes.faith | REWRITE | SNineDivineShrine / a bowl clutter | no niche model; cosmetic |
| imperial-ruin-m23-m103 | flooded Imperial fort, gatehouse, standard-shrine | "standard-shrine at the gate has lost its image" | SW imperial-ruin-m23-m103 notes.faith, notes.source | HELD | Morvunskar (Skyrim) Imperial fort with CIPHTBMImperialBanner | standard image lost, a bare pole works (search "standard shrine Imperial") |
| imperial-ruin-m23-m103 | Legion forge and grindstone | "Legion forge" | SW imperial-ruin-m23-m103 gives forge, grindstone | HELD | vanilla forge and grindstone | vanilla |
| abandoned-village-m11-m107 | ring of rotted mud-hut halls, sagging walkways | "ring of rotted halls" | SW abandoned-village-m11-m107 notes.look | HELD | Keeba Hollow mud huts with reed roofs and plank walkways (KotM) | named in source note |
| abandoned-village-m11-m107 | hollow stump shrine with bird bones | "hollow stump with a ring of bird bones" | SW abandoned-village-m11-m107 notes.faith | HELD | KotM cypress stumps and 00GV_ArgonianBoneChimes01 | held pieces compose it |
| outpost-m15-m112 | tall stilt platform, lookout, watchers' tents | "tall stilt platform rises from the water" | SW outpost-m15-m112 notes.look, notes.source | HELD | Ree-An-Wo cypress platforms on posts and hide tents (KotM) | named in source note |
| outpost-m15-m112 | boat tied below | "a boat tied below" | SW outpost-m15-m112 notes.look | REWRITE | ALPABoat02 | native boat held |
| outpost-m15-m112 | Banujha tree-token shrine | "tree-token shrine" | SW outpost-m15-m112 notes.faith | REWRITE | 00GV_ArgonianBoneChimes01 on a post | no token model; cosmetic |
| outpost-m22-m98 | hide tents on cypress platforms | "hide tents on cypress platforms" | SW outpost-m22-m98 notes.look | HELD | Ree-An-Wo hide tents and cypress platforms (KotM) | named in source note |
| outpost-m22-m98 | fishing weirs running into the water | "fishing weirs" | SW outpost-m22-m98 notes.look, notes.source | REWRITE | dock pieces + fence stakes (searches "fish weir", "fishing weir") | no weir model; stakes in a line stand in |
| percar-scar | glassy black ground, white ash, dead snags, gas and fire vents | "fire vents burn from the glassy crust" | SW percar-scar notes.look, notes.dangers | REWRITE | TreeDeadShrub, CraglandsDeadTree, TrapPoisonGasSmoke and fire light | no vent model; ground retint is a land patch |
| percar-scar | fire salts, sulphur fungus at vents | "fire salts at the vents" | SW percar-scar gives harvest-rare | HELD | vanilla Fire Salts ingredient | ordinary |
| lighthouse-9-m114 | lighthouse lamp and tower | "A stone tower on a rock" | SW lighthouse-9-m114 notes.look, notes.source | HELD | Abandoned Lighthouse (Wyrmstooth) and SOMRLamp (search "lighthouse lamp") | named in source note |
| lighthouse-9-m114 | reed-roofed mud keeper's house | "reed-roofed mud keeper's house" | SW lighthouse-9-m114 notes.look | HELD | Keeba Hollow hut (KotM) | named in source note |
| lighthouse-9-m114 | net-knot Sithis token on the stair | "knotted net" | SW lighthouse-9-m114 notes.faith | DROP | none | tiny token |
| shipwreck-m25-m113 | Bosmer coaster hull on the sea floor | "dark hull lies on the sea floor" | SW shipwreck-m25-m113 notes.look | HELD | Wreck of the Serpent's Wake hull; Valenwood.esp SHIP `0x022158` (search "Bosmer ship") | found by that search |
| shipwreck-m25-m113 | oilcloth bundles of silk and bows | "oilcloth bundles" | SW shipwreck-m25-m113 notes.hooks | REWRITE | 01bundle `Valenwood.esp` (search "oilcloth bundle") | ordinary cloth bundle |

## Kinds

| thing-kind | HELD | REWRITE | DROP | NEED | VIBE | ? |
|---|---|---|---|---|---|---|
| Hist or sap jar | 1 | 0 | 0 | 0 | 0 | 0 |
| Imperial or stone quarter | 1 | 0 | 0 | 0 | 0 | 0 |
| burrow or den | 3 | 0 | 0 | 0 | 0 | 0 |
| canoe or raft | 0 | 8 | 0 | 0 | 0 | 0 |
| chime | 2 | 1 | 0 | 0 | 0 | 0 |
| dock, jetty or quay | 5 | 1 | 0 | 0 | 0 | 0 |
| faction banner or emblem | 2 | 0 | 0 | 1 | 1 | 0 |
| farm or paddy | 2 | 0 | 0 | 0 | 0 | 0 |
| fox-kite pole | 0 | 2 | 0 | 0 | 0 | 0 |
| hut, house or platform | 19 | 0 | 0 | 0 | 0 | 0 |
| lamp or lantern | 4 | 0 | 0 | 0 | 0 | 0 |
| mine kit | 3 | 1 | 0 | 0 | 0 | 0 |
| other item | 14 | 5 | 1 | 0 | 0 | 0 |
| quarry | 2 | 0 | 0 | 0 | 0 | 0 |
| rack, net or clutter | 7 | 2 | 0 | 0 | 0 | 0 |
| rope bridge | 0 | 1 | 0 | 0 | 0 | 0 |
| ruin or xanmeer | 6 | 1 | 0 | 0 | 0 | 0 |
| salt works | 0 | 2 | 0 | 0 | 0 | 0 |
| ship hull or wreck | 5 | 0 | 0 | 0 | 0 | 0 |
| shrine | 5 | 5 | 1 | 0 | 0 | 0 |
| stones and cairns | 1 | 1 | 0 | 0 | 0 | 0 |
| tent or lean-to | 4 | 0 | 0 | 0 | 0 | 0 |
| tokens and charms | 3 | 4 | 3 | 0 | 0 | 0 |
| total (130 rows) | 89 | 34 | 5 | 1 | 1 | 0 |
