# Need trawl: tables (cultures, regions, gear, dressing, travel)

Set: 18 cultures (`culture.jsonl`, same text as `cultures.json`), 24 regions (`region_culture`, `region_profile`, `region_note`, `identity/regions.json`), `kits.json` (23 trade kits, 5 overlays, 18 tribe kits), `item_material.json` (774 gear rows, 155 wares), `dressing/kinds.json` (29 kinds), `swaps.json` (17), `travel/network.json` (40 stops, 4 operators) with `travel_mode`/`travel_operator` rows. All covered. Held pieces from have-get-make 1 to 4 and catalogue searches (windchime, whip, claw, rapier, halberd, shrine of Dibella, tablet, weir, raft). Files are under `newworld/story/data/db/` or `newworld/sources/`.

| record | thing | quote (a few words) | where (file:line or field) | verdict | held piece or rewrite target | why (the hard requirement, or why it can go) |
|---|---|---|---|---|---|---|
| crimson-red | Imperial stone forts held by Argonians | stone forts, keeps and posts the Empire built | culture.jsonl:crimson-red about | HELD | Fort Dulan/Imperial fort sources; sunken fort and KotM old Imperial ruin (have-get-make 1) | the forts are the culture; source places held |
| crimson-red | Archwarden pike and Imperial-pattern heavy cuirass | Pike=copper-steel,imperial; heavy cuirass | kits.json:tribe-crimson-red | HELD | NewArmoury pike 153BA6/153BB4; Legion/imperial rows (item_material imperial 73) | generic pike, Imperial issue fits "old-pattern issue" |
| crimson-red | Blackrose Prison held by the Blackguards heirs | Blackrose Prison is the exception | culture.jsonl:crimson-red about | ? | Blackrose Imperial prison source not checked here | the place agent owns it; not judged in this table |
| forest-green | root-grown buildings and root-hollow homes | live on stilts and in root-hollows | culture.jsonl:forest-green about | NEED | none (have-get-make 4 #1: Hist trunks and root tunnels only) | 19 Root-Folk places and Helstrom depend on the culture's defining dwelling; rewriting to stilt/mud huts erases the trait |
| forest-green | Hist trees, rope lanterns, sap spigot and jar | sap-gathering and egg-tending stations | kinds.json:hanging-hist-lanterns | HELD | KotM DLC2DarkElfLantern05Rope/04Rope; Skyrim.esm:0E1FC1 Sap Spigot; KotM Hist Sap jar 394B35 | held and used |
| forest-green | quarterstaff signature weapon | QtrStaff=wood,bone | kits.json:tribe-forest-green | HELD | Bamboo_Quarterstaffs_MasterCollection (17 wood rows) | held |
| forest-green | Root Talk convocation hall at Helstrom | great Root Talk convocation | culture.jsonl:forest-green about | REWRITE | Hist rooms from KotM root-hall kit (HistRootHall2way/3way...) | a gathering at the city Hist; no building named; root-hall kit stands in |
| gold | amphibious guar and underwater cargo | guar are kept that breathe underwater | culture.jsonl:gold about | VIBE | none (creature; no underwater mooring pieces held) | distinctive but nothing depends on it |
| gold | harbour pier, wharf and East Empire Company buildings | East Empire Company's old buildings | culture.jsonl:gold about | HELD | Ships and Boats of Tamriel (56 statics); Riften dock pieces; Hlaalu docks | Archon is a held source place |
| gold | saxhleel harness and bone-plate greatsword | Greatsword=bog-iron,bone-plate; saxhleel | kits.json:tribe-gold | HELD | Saxhleel light harness (37 rows); bone-plate Noct items | have-get-make 1: gold wears saxhleel |
| indigo | small river stations, osheeja gar | fish the black rivers with osheeja gars | culture.jsonl:indigo about | HELD | KotM stilt/mud huts | held |
| indigo | chimes hung in memory of the Kothringi | still hang chimes in their memory | culture.jsonl:indigo about | HELD | KotM ALPAClutterWindchime01Yellow (tamwindchime01.nif) | search "wind chime": held |
| indigo | greatsword of flint/bone, wood and chitin bow | Greatsword=flint,bone,wood | kits.json:tribe-indigo | HELD | Naga flint macahuitl set; Black Marsh stone weapons (flint 26) | held |
| jade | reed boats, fish weirs, sedge beds | reed-cutting, weir-building people | culture.jsonl:jade about | REWRITE | KotM ALPABoat02/03 as reed boats; ALPAFenceWoven01 as weir | search "fish weir trap": none; no quest depends on a weir model |
| jade | reed mats | market of reed boats, mats and dried fish | culture.jsonl:jade about | DROP | jars and bedrolls stand in (have-get-make 4 #8) | small; the mention can go |
| jade | Ayleid ruins guarded as sick ground | guard the Ayleid ruins | culture.jsonl:jade about | HELD | Ayleid Ruins Building Kit (189 statics); KotM Xanmeer | held |
| lime | one-person razor-thin tail-driven raft | razor-thin one-person rafts driven by the tail | culture.jsonl:lime about; network.json:raft-master why | NEED | none (0 matches for raft/canoe/dugout; have-get-make 4 #2) | the culture's defining vehicle; ALPABoat02/03 are 7 m plank boats, wrong for a one-person raft; the travel operator names it |
| lime | claw signature weapon | Claw=bone,chitin | kits.json:tribe-lime | REWRITE | NewArmoury claws 19AAA5/19AAA6 (bog-iron/copper-steel) | a held claw serves; bone make missing |
| lime | books taken from dead missions | keep books taken from dead missions | culture.jsonl:lime about | HELD | vanilla book statics | ordinary |
| magenta | rune totems marking ground | totems carved in runes only they can read | culture.jsonl:magenta about; kinds.json:landing-totems | HELD | 00GV_ArgonianTotem01 (ArgonianLakeHouse.esl) | held and used in Murkwood |
| magenta | fortified river outposts | only fortified outposts along the river | culture.jsonl:magenta about | HELD | stockade sources (Haj-Uxith, KotM palisade) | held |
| magenta | bow and flint dagger | Bow=wood; Dagger=flint,bone | kits.json:tribe-magenta | HELD | Black Marsh stone weapons; wood bows | held |
| olive | stilt villages ring and island city | lake-island city and ring of stilt villages | culture.jsonl:olive about | HELD | Blackrose source place; KotM blackwood stilt shells | held |
| olive | drowned Hist reached by boat and dive | Hist is drowned in the lake | culture.jsonl:olive about | NEED | none: no sunken Hist tree or drowned-Hist pool piece held | Blackrose's defining trait (island core controls hatching and naming) and a story state; needs a Hist model that sits below the lake surface |
| olive | warhammer and crossbow, Imperial/corsair mix | Warhammer=bog-iron,wood | kits.json:tribe-olive | HELD | Legion and corsair rows | held |
| oxblood | stone footings under stilt houses | stone footings under stilt houses | culture.jsonl:oxblood about | HELD | HTBM Kothringi huts and greathouse CIPHTBMVillKothGreatHouse+Int, KothHut1-3 | have-get-make 3: held, not yet placed |
| oxblood | tin and copper chimes at every eave | chimes of tin and copper hung from every eave | culture.jsonl:oxblood about | HELD | KotM ALPAClutterWindchime01Yellow; AshlanderWindChimes | held |
| oxblood | sail-and-paddle shallow-draft boats | shallow-draft sail-and-paddle boats | culture.jsonl:oxblood about | REWRITE | KotM ALPABoat02/03 (no sail); Ships and Boats statics | no sail-and-paddle canoe held; plank boats read as shallow-draft; not a hard trait |
| oxblood | Z'en and Dibella shrines | regard for Z'en and Dibella | culture.jsonl:oxblood about | REWRITE | Skyrim.esm:0D9881 ShrineofDibella; Z'en: chime-hung post | Z'en has no model; a chime-hung post serves; no quest need |
| oxblood | Kothringi relic mace and heavy plate | Mace=kothringi-relic; heavy=kothringi-relic | kits.json:tribe-oxblood | HELD | HTBM Kothringi relics (32 rows) | held |
| pale-green | Governor's Mansion, courthouse, Imperial town | courthouse and civic council in the old Governor's Mansion | culture.jsonl:pale-green about | HELD | Gideon source place; Imperial house kit | held |
| pale-green | Dibella shrine | Dibella is worshipped here | culture.jsonl:pale-green about | HELD | Skyrim.esm:0D9881 ShrineofDibella (swap row) | swaps.json shrine |
| pale-green | Castle Giovesse ruin; Slough Point customs post | Castle Giovesse and Slough Point | culture.jsonl:pale-green about | HELD | Imperial ruin and fort sources (sunken fort, KotM old Imperial ruin) | held |
| pale-green | red-clay pottery | red-clay pottery | culture.jsonl:pale-green about | HELD | vanilla pottery clutter | ordinary |
| pearl | cliff-and-surf village, nests on shoals, votives in spray | nest on the shoals, leave votives in the spray | culture.jsonl:pearl about | REWRITE | Stroti stilt house and KotM stilt shells (have-get-make 3); egg nests; pots and knotted cords | no sea-nest piece; no quest depends |
| pearl | death-dancers' burial rite props | keep death-dancers for their burials | culture.jsonl:pearl about | VIBE | saxhleel funerary mask held | rite not a build; masks give the feel |
| pearl | shell greatsword and shell heavy cuirass | Greatsword=bone-plate,shell,bone; heavy=shell | kits.json:tribe-pearl | HELD | Shellback set (6 rows, heavy); Naga Spiked Shield | have-get-make 1 |
| plum | raft-houses and reed stilt houses that move with channels | hamlets of reed houses on rafts and stilts | culture.jsonl:plum about; region_note.jsonl:nushara-bayou look | NEED | none: no raft-house piece held | Nushara's defining look, 6 plum places; reed stilt houses held but no floating house; a stilt house on a raft base could be composed (open) |
| plum | whip signature weapon | Whip=copper-steel,bog-iron | kits.json:tribe-plum | NEED | none (0 whip rows in item_material; search "whip": none; have-get-make 4 #6) | tribe signature weapon; the slaver kit also names a whip |
| plum | back-water raft routes | back-water routes the customs officers do not see | culture.jsonl:plum about | REWRITE | KotM ALPABoat02/03 | no raft model; rewrite to plank boats |
| rose | rebuilt stilt town over the drowned Imperial quarter | stilts over the mass grave; Old Imperial quarter left drowned | culture.jsonl:rose about | HELD | Lilmoth source place; sunken fort / drowned domes | held |
| rose | rapier signature weapon | Rapier=copper-steel,corsair | kits.json:tribe-rose | HELD | NewArmoury rapier 019D0C/019D0D; corsair rapier 005903 | held (generic make) |
| rose | masu-plate armour | masu-plate | kits.json:tribe-rose | HELD | Reel-ka and Masu Skin set (5 rows) | held |
| rose | rice estates, ferries and barge | rice estates, ferries | culture.jsonl:rose about | HELD | KotM ALPABoat04 barge; Harvestables saltrice | held |
| rust | clay mounds with huts and kilns | raised mounds of red clay; fire pottery | culture.jsonl:rust about; region_note.jsonl:okuwun-rahei look | REWRITE | Keeba Hollow / ALPA mud huts on land-brush mounds; kiln: 00GV ovennew.nif or Haj-Uxith dome | no kiln model held; stand-in fine (as places-eastcoast arorha) |
| rust | bone-plate heavy cuirass, flint mace | heavy=bone-plate | kits.json:tribe-rust | HELD | bone-plate Noct rows (16), Bone Cultist plate | have-get-make 1 |
| sky-blue | terraced stone and timber town over Velothi and Ayleid foundations | terraced stone and timber around a Hist | culture.jsonl:sky-blue about | HELD | Phitt's Velothi (17), Ayleid kit (189), Hlaalu (113) | held |
| sky-blue | cairns for the sleeping Hist | hamlets keep cairns for it | region_note.jsonl:arnesian-jungle faith | REWRITE | stacked rocks; cairn-skulls dressing | no cairn piece |
| sky-blue | halberd and obsidian dagger | Halberd=obsidian,flint | kits.json:tribe-sky-blue | REWRITE | NewArmoury halberd 167FFF, feathered bone halberd 16801C; Xanmeer obsidian dagger | no obsidian halberd; bone halberd stands in (have-get-make 4 #6) |
| steel-blue | fortified towns, burned-mine shrines, scorched timber | fortified towns; burned mine shrines | culture.jsonl:steel-blue about; region_note.jsonl:banujha-basin look | REWRITE | palisades; Imperial mine ruin; Dragonborn RedoranAshPile01 | no burned-mine or scorched-timber piece; ash and burnt wood stand in |
| steel-blue | heavy bog-iron cuirass and war axe | heavy=bog-iron; WarAxe | kits.json:tribe-steel-blue | HELD | bog-iron 50 rows | held |
| stone-grey | stone causeways and raised-stone farmsteads | stone causeways and farmsteads on raised ground | culture.jsonl:stone-grey about | HELD | Stormhold source place; Imperial stone road | held |
| stone-grey | Dunmer bonemold/chitin gear and ancestor stones | Sword=bonemold,chitin | kits.json:tribe-stone-grey; region_note.jsonl:valley-of-storms faith | HELD | bonemold 47, chitin 24; Morvayn ancestor tomb urns/stones (Dragonborn) | held |
| stone-grey | grave-stake tradition | grave-stake | region_note.jsonl:valley-of-storms faith | HELD | HTBM CIPHTBMRuinsXanGraveStake3 | kinds.json grave-stakes |
| umber | Soulrest Imperial government quarter, half empty | Imperial government quarter | culture.jsonl:umber about | HELD | Soulrest source; Imperial fort/house kit | held |
| umber | Bramman's river hidden channel and smugglers | Bramman's river | culture.jsonl:umber about | HELD | KotM boats, Ships statics | held |
| umber | caravan-steel and corsair sword | Sword=caravan-steel,corsair | kits.json:tribe-umber | HELD | caravan-steel 55, corsair 13 | held |
| althii-archipelago | paddies, stilt villages, brick ruins, crab mounds | green rice paddies, stilt villages and brick ruins in vines | region_note.jsonl:althii-archipelago look | HELD | saltrice (Harvestables), crab-mounds dressing, stilt shells | held |
| aphon-isle | white-washed lookout, small Nine shrine | small Nine shrine at the belvedere | region_note.jsonl:aphon-isle faith | HELD | Skyrim.esm shrines of the Nine; Imperial watch | held |
| arnesian-jungle | terraced stone towns, Velothi ruins under vines, glowing fungi | terraced stone towns among tall hardwoods | region_note.jsonl:arnesian-jungle look | HELD | Phitt Velothi; GKB trees; glowing-fungi kind | held |
| aunike-ridge | tin chimes and watchfires on the peaks | tin chimes in every doorway | region_profile.jsonl aunike-ridge; region_note.jsonl:aunike-ridge faith | HELD | KotM windchime; XanmeerBrazier03 | held |
| banujha-basin | tiered stilt halls and scorched timber | tiered stilt halls | region_note.jsonl:banujha-basin look | HELD | KotM blackwood stilt halls | held |
| barsaebica | white Ayleid stone in reed beds, weirs | White Ayleid stone in reed beds; weirs | region_note.jsonl:barsaebica look | REWRITE | Ayleid kit held; weirs as woven fence | no weir piece |
| benthic-yobesh | coral spires and trench on the sea floor | spires standing from the floor, a black trench | region_note.jsonl:benthic-yobesh look | VIBE | Skyrim coral/kelp clutter; rock spires; no trench piece | no one lives there; a spire/coral set would lift the feel |
| blackwood | cairn-fields and bone piles | cairn-fields | region_note.jsonl:blackwood look; kinds.json:cairn-skulls | HELD | cairn-skulls kind (KotM BoneArgSkull) | held |
| cape-percar | grey-stone Imperial ruins, burn-scars, clay mounds | grey-stone Imperial ruins | region_note.jsonl:cape-percar look | HELD | Imperial ruins source; ash-drifts and clay-mounds kinds | held |
| chixathe-mesa | pale cliffs, dry stone stores | dry stone stores | region_profile.jsonl chixathe-mesa; region_note.jsonl:chixathe-mesa look | HELD | cliff rock kits; Velothi stone | held |
| hatandros-bight | Velothi ancestor tablets on the ruins | Velothi ancestor tablets mark the ruins | region_note.jsonl:hatandros-bight faith | REWRITE | Phitt Velothi statics; standing stone or grave-stake | search "ancestor tablet": none; cosmetic |
| hatandros-bight | salt pans | salt pans and pottery | region_profile.jsonl hatandros-bight | VIBE | none held (flat salt basins) | a salt-pan set would add to the coast; nothing depends |
| kotherra-mangroves | Imperial grey stone road, stilt houses, chimes | grey Imperial stone along the road | region_note.jsonl:kotherra-mangroves look | HELD | Imperial road stones; stilt shells; windchimes | held |
| lake-ulaish | silt islets with lantern posts, eel traps | silt islets with lantern posts | region_note.jsonl:lake-ulaish look; region_profile.jsonl lake-ulaish | REWRITE | KotM TorchbugLantern01 / SOMRLanternPost; FishRack02 for eel traps | held lantern post; no eel trap piece |
| murkwood | Hist groves, hanging rope lanterns, sap jars | huge roots, hanging moss; rope lanterns hung | region_note.jsonl:murkwood look; kinds.json:hanging-hist-lanterns | HELD | KotM Hist trunks, rope lanterns, sap jar | held and used |
| nha-enasa | stilt platforms, grey ruin stones, Dibella wayside shrines | Dibella wayside shrines | region_note.jsonl:nha-enasa faith | HELD | Skyrim.esm:0D9881 shrine of Dibella | held |
| nushara-bayou | lines of raft-houses and raft-bridges | lines of raft-houses; hummocks joined by raft-bridges | region_note.jsonl:nushara-bayou look, landscape | NEED | none (see plum raft-house) | same requirement as plum; a raft-bridge also carries walking over the channels |
| okuwun-rahei | kilns smoking, reed thatch, black Velothi ruins | kilns smoking | region_note.jsonl:okuwun-rahei look | REWRITE | ovennew.nif / Haj-Uxith dome | as rust kiln |
| padomaic-ocean | knotted cords and painted shells for the lost | knotted cords and painted shells | region_note.jsonl:padomaic-ocean faith | VIBE | wreck statics held; offering not held | a small shore-dressing kind would add feel |
| sea-of-mists | Sithis token on boat stems | Argonian boats carry a Sithis token on the stem | region_note.jsonl:sea-of-mists faith | DROP |  | small token; the mention can go |
| skeith-isle | keep on a rise with crates in the Imperial shrine; figureheads | keep on a rise; ships' figureheads | region_note.jsonl:skeith-isle look, faith | HELD | Skeith source keep; Ships and Boats of Tamriel | held |
| topal-bay | sandbars, mangrove coast | mangrove coast | region_note.jsonl:topal-bay look | HELD | mangroves, shell piles | held |
| tulmek-washes | stilt towns, boardwalks, drowned domes | drowned domes | region_note.jsonl:tulmek-washes look | HELD | Blackrose drowned domes; Kothringi dome sources | held |
| ultherus-swamp | metal-chimed stilt towns, Z'en shrine at Korydon | chime-hung shrine for Z'en | region_note.jsonl:ultherus-swamp faith | REWRITE | chimes held; Dibella shrine as stand-in | as oxblood Z'en |
| valley-of-storms | wisps, Dunmer ancestor stones, grey Imperial forts, causeways | Dunmer ancestor stones; grey Imperial forts | region_note.jsonl:valley-of-storms look, faith | HELD | Morvayn ancestor tomb pieces; wisps kind; Imperial fort sources | held |
| kits.json (trade kits) | light shell and light bone-plate armour for the tribes | pearl/rust light cuirass | kits.json:tribe-pearl, tribe-rust | NEED | none: only heavy Shellback and Bone Cultist held (have-get-make 4 #4) | pearl wears saxhleel and rust hide as stand-ins; a light shell piece would make the tribe read; no quest depends (could be VIBE) |
| kits.json (trade kits) | Argonian clothing beyond KotM few pieces | w:clothing=cloth, fine-cloth | kits.json:all trade kits; have-get-make 4 #5 | VIBE | KotM robes, hoods, hats, Naga loincloth, 55 filed items | commoners read neutral; more designs add the native feel |
| kits.json (trade kits) | shadowscale assassin kit | Dagger=shadowscale | kits.json:assassin | HELD | BM&V ShadowScale set (35 rows) | held |
| kits.json (trade kits) | slaver whip | Whip=bog-iron,copper-steel | kits.json:slaver | NEED | none (as plum whip) | slaver identity; a held rapier or sword can replace it (the kit lists Sword first), so only the whip itself is missing: could be REWRITE if the owner accepts |
| kits.json (trade kits) | guard cuirass Argonian Scale Armor | guard_issue altscalearmor | kits.json:guard | HELD | Argonian Scale Armor (altscalearmor) | held |
| item_material.json | Kothringi, Xanmeer, Naga, Shadowscale, Masu gear rows | makes | item_material.json gear | HELD | HTBM, KotM, BM&V sets (774 rows) | all rows are held records |
| dressing kinds.json | 29 kinds: bones, nests, insects, lanterns, grave-stakes, totems | 29 kinds | kinds.json:kinds | HELD | all bases named are held | used |
| dressing kinds.json | taller grave-stakes (only stake 3 passes the size gate) | stakes 1, 2 and 5 are taller than MAX_HALF | kinds.json:grave-stakes | VIBE | CIPHTBMRuinsXanGraveStake3 only | tall stakes would suit the valley tradition |
| dressing swaps.json | 17 swaps: tents, lamp post, braziers, doors, Dibella shrine | swaps | swaps.json swaps | HELD | Black Marsh small/large tent; XanmeerBrazier03; CIPHTBMVillageHutDoorLoad; MudHutLDoor02; ShrineofDibella | all rows held |
| dressing swaps.json | Nordic pieces with no swap row | n/a | swaps.json | ? | unknown: the table lists 17 swaps only | it does not say what other Nordic stand-ins remain; place-adapt judges |
| travel network.json | boat stops: 22 raft-master (15 boats, 7 barges) and 9 sea-coaster | raft-master; sea-coaster | network.json:stops | HELD | KotM ALPABoat02/03, barge ALPABoat04; Ships and Boats of Tamriel | boats held |
| travel network.json | "a poled raft or a paddled canoe" | poled raft or paddled canoe | network.json:raft-master craft; travel_operator.jsonl raft-master | REWRITE | ALPABoat02/03 (7 m plank boats) | have-get-make 4 #2: no canoe/raft held; the stop works with the held boat; the operator words can say river boat |
| travel network.json | Agaceph one-person raft as a promised boat | Agaceph pole a one-person raft | network.json:raft-master why | NEED | none | as lime: the culture's defining vehicle, named in a travel operator |
| travel network.json | rootworm bubble spire and root pool at 5 stops | spire of bubbles from an underground stream | travel_mode.jsonl rootworm needs | NEED | none: no bubbling root-pool or worm piece found; Hist sap pool held | 5 rootworm stops (Helstrom hub, Gideon) are promised; the spire is the stop's visible sign; an FX spire could be composed (open) |
| travel network.json | 4 coach stops: covered cart drawn by a horse-lizard | covered cart drawn by a horse-lizard | network.json:carter; travel_mode.jsonl coach | REWRITE | vanilla carriage with a horse stand-in | 4 coach stops promised; the horse-lizard is a creature, not a piece |
| travel_operator.jsonl | harbour boatman coaster with a sail, Dunmer/Imperial build | small-draft coaster or lighter with a sail | travel_operator.jsonl sea-coaster | HELD | Ships and Boats of Tamriel Breton/Imperial boats | held |

## Kinds

| kind | rows | HELD | REWRITE | DROP | NEED | VIBE | ? |
|---|---|---|---|---|---|---|---|
| tribe gear | 20 | 17 | 2 | 0 | 1 | 0 | 0 |
| Imperial fort | 7 | 6 | 0 | 0 | 0 | 0 | 1 |
| stilt huts | 5 | 5 | 0 | 0 | 0 | 0 | 0 |
| canoe or raft | 5 | 0 | 3 | 0 | 2 | 0 | 0 |
| shrine | 5 | 3 | 2 | 0 | 0 | 0 | 0 |
| boat | 4 | 4 | 0 | 0 | 0 | 0 | 0 |
| chimes | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| region look | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| lantern or sap | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| fish weir | 2 | 0 | 2 | 0 | 0 | 0 | 0 |
| Imperial building | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| raft-house | 2 | 0 | 0 | 0 | 2 | 0 | 0 |
| signature weapon | 2 | 0 | 0 | 0 | 2 | 0 | 0 |
| kiln | 2 | 0 | 2 | 0 | 0 | 0 | 0 |
| Velothi/Ayleid stone | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| cairn | 2 | 1 | 1 | 0 | 0 | 0 | 0 |
| grave-stake | 2 | 1 | 0 | 0 | 0 | 1 | 0 |
| root-grown building | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| Hist hall | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| underwater harbour | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| harbour | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| reed mat | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| ruin | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| book | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| totem | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| stockade | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| drowned Hist | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| Kothringi building | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| pottery | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| coastal village | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| funerary mask | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| scorched ruin | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| stone causeway | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| underwater set | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| ancestor tablet | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| salt pan | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| eel trap | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| shore offering | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| boat token | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| Argonian clothing | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| dressing kind | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| swap | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| Nordic stand-in | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| rootworm pool | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| horse-lizard cart | 1 | 0 | 1 | 0 | 0 | 0 | 0 |

Total rows 98: HELD 59, ? 2, NEED 10, REWRITE 18, VIBE 7, DROP 2
