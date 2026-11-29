# Need trawl: places, northwest.json

Set: `newworld/sources/research/places/northwest.json` key `records`: 35 records (all covered). Cited as `northwest.json <id> <field>`. Source holdings judged from each record's notes.source; held pieces from have-get-make.md sections 1 to 4 and catalogue searches (`s:` names the search query that found the piece). Where a search found nothing the row says so.

| record | thing | quote (a few words) | where (file:line or field) | verdict | held piece or rewrite target | why (the hard requirement, or why it can go) |
|---|---|---|---|---|---|---|
| stormhold | Dunmer stone city - ornate stone, light posts, long wooden bridges | "Dunmer ornate stone, stone roads, light posts and long wooden bridges" | northwest.json stormhold notes.look | HELD | Hlaalu and Velothi packs (pack_statics); `RTLampPost01` (s: "lamp post"); `SOMRNorthernBridge` (s: "stone causeway bridge") | source note already swaps Nordic for Dunmer stone |
| stormhold | Argonian mud huts - large mud huts on the mounds | "large Argonian mud huts on the mounds" | northwest.json stormhold notes.look, notes.source | HELD | KotM `MudHutAwning01-03`, `MudHut01Int01` (s: "mud hut argonian"); Lilmoth huts | source names Lilmoth huts |
| stormhold | Hist tree - Hist tree in sap pool ringed by pillars and low wall | "Hist tree stands in the town square in the middle of a pool of its sap, ringed by ancient pillars" | northwest.json stormhold notes.faith, notes.source | HELD | KotM `HistTree05`/`HistTree02`; `ArgoniaHistSapPool`; Ayleid columns `AYLDExtColumn03` (s: "hist tree sap pool", "ayleid column") | all pieces held |
| stormhold | Ayleid ruin - white Ayleid compound and sunken well-room | "sunken Ayleid well-room under the tunnels" | northwest.json stormhold notes.hooks, notes.source | HELD | KotM `AYLD*` exterior and interior kit, `ArgoniaPackAyld*` (s: "ayleid arch", "ayleid column") | kit covers halls and a water-level room |
| stormhold | ore vein - Stormhold Crystal geode veins in the tunnels | "crystal galleries"; gives ore-vein x4 | northwest.json stormhold notes.hooks, gives | HELD | Skyrim `MineOreBlackreach01-04` Geode Vein (s: "geode amethyst vein") | geode veins held |
| stormhold | official building - customs office | "Still to add: ... the customs office" | northwest.json stormhold notes.source | REWRITE | a Hlaalu or Velothi hall from the pack statics with a desk; no special model | no customs-office piece exists; it is only a room |
| stormhold | grave-stake - Argonian grave-stake tradition | "grave-stake tradition of the Argonians" | northwest.json stormhold notes.faith | HELD | HTBM `CIPHTBMRuinsXanGraveStake1-5` (s: "grave stake") | held, already a dressing kind |
| stormhold | boat - riverboat at the quay | "a riverboat at the quay" | northwest.json stormhold gives boat-stop | HELD | KotM `ALPABoat02/03`, barge `ALPABoat04` | travel stop; native boats held |
| jal-veesa | stilt house - reed-thatched stilt houses round the Hist | "pale reed-thatched stilt houses" | northwest.json jal-veesa notes.look, notes.source | HELD | Seekhat Yol houses (KotM); Stroti's stilt house | source gives them |
| jal-veesa | Hist tree - sick Hist with closed scar and cooling pool | "the tree is sick: its bark is dry and dark, its scar has closed" | northwest.json jal-veesa notes.faith, notes.source | REWRITE | KotM `HistTree04Dead` (dead twin) for the sick state, `HistTree05` healthy (s: "hist tree sap pool") | no half-sick model; the quest state builds from the living and dead twins |
| jal-veesa | jetty - reed jetties and jetty market | "reed jetties on the creek" | northwest.json jal-veesa notes.present, gives | HELD | KotM dock pieces; Alten Meerhleel jetty market | source note adds three Alten Meerhleel houses |
| jal-veesa | fish weir - weirs in the creek | "weir channels: eels and gar" | northwest.json jal-veesa gives fishing, notes.economy | REWRITE | `ALPAFenceWoven01/02` (KotM) across the creek (s: "woven reed fence"; "fish weir trap" found none) | no weir model; woven fence reads the same; fishing is a node |
| jal-veesa | drying rack - net and fish racks, fish-smoker stall | "Nets dry on racks" | northwest.json jal-veesa notes.look | HELD | Skyrim `FishRack01/02`, `00GV_FishRack` (s: "fish drying rack") | racks held |
| jal-veesa | hide tent - hide tents and cypress posts | "Ree-An-Wo's hide tents and cypress posts" | northwest.json jal-veesa notes.source | HELD | KotM Ree-An-Wo pieces; `00GV_ArgonianTent01/02` (s: "hide tent argonian") | source named |
| fort-willowmoth | Imperial fort - gate, yard, watch-tower | "squat grey Imperial stone fort" | northwest.json fort-willowmoth notes.look, notes.source | HELD | Dawnguard Valley01 layout with Imperial stone; KotM old Imperial ruin | source note swaps Nordic for Imperial stone |
| fort-willowmoth | Imperial eagle - relief over the gate | "old Imperial relief is still over the gate" | northwest.json fort-willowmoth notes.look, notes.source | REWRITE | HTBM `CIPHTBMImperialBanner1-4` hung over the gate (s: "imperial banner"; "imperial eagle relief" found none) | no relief piece; an Imperial banner carries the eagle; nothing depends on a relief |
| fort-willowmoth | toll bar - toll-bar and timber jetty on the road | "toll-bar on the road outside" | northwest.json fort-willowmoth notes.look, notes.source | REWRITE | stockade `CypressStockadePalisadeStraight` as a barrier; KotM docks for the jetty (s: "toll bar barrier") | have-get-make section 4 row 7: a composed barrier stands in |
| fort-willowmoth | moss on ruin - moss on the walls | "moss climbs the walls" | northwest.json fort-willowmoth notes.look | HELD | our mossy ruin twins (have-get-make section 1) | held |
| surkina | stone-footed house - mud-plaster and reed houses | "Low stone-footed houses with mud-plaster walls" | northwest.json surkina notes.look, notes.source | HELD | Dres village Dunmer stone-footed houses (BM North); Seekhat Yol houses | source named |
| surkina | saltrice paddy | "saltrice paddies" | northwest.json surkina gives harvest-common | HELD | Harvestables saltrice statics (pack_statics) | saltrice held |
| surkina | causeway - stone causeway with drowned lower stretch | "stone causeway with its drowned lower stretch" | northwest.json surkina notes.source | REWRITE | Skyrim `WRBridgeStone01` / Hlaalu stone walk pieces in a line, ground by land brush (s: "stone causeway bridge") | no causeway piece; drowned stretch is water level |
| surkina | Hist-shoot shrine | "small Hist-shoot shrine" | northwest.json surkina notes.faith | REWRITE | KotM `HistFlower01` on a post (s: "hist sapling shoot") | no shoot model; HistFlower01 is nearest |
| surkina | drying rack - drying frames in yards | "drying frames" | northwest.json surkina notes.look | HELD | Skyrim `WRHerbDryingRack01`, `FishRack01` (s: "fish drying rack") | racks held |
| tenmal | landing - timber landing stages | "landing of timber stages" | northwest.json tenmal notes.look | HELD | Seekhat Yol landing, KotM dock pieces | source names it |
| tenmal | stilt house - wayhouse with stone chimney | "long wayhouse with a stone chimney" | northwest.json tenmal notes.look, notes.source | HELD | Seekhat Yol guides' quarters; Stroti's stilt house | chimney a small add |
| tenmal | Hist-shoot shrine - shrine and ancestor stones | "A Hist-shoot shrine and Dunmer ancestor stones" | northwest.json tenmal notes.faith | REWRITE | KotM `HistFlower01`; `TG08AMarkerStone` as ancestor stone (s: "ancestor stone") | no ancestor-stone model; a small standing stone stands in |
| tenmal | ore vein - crystal pit workings | "crystal pit above it" | northwest.json tenmal notes.economy, notes.hooks | HELD | Skyrim `MineOreBlackreach01-04` Geode Vein | held |
| farm-m1-m64 | farmstead - stone barn and mud-plaster house on mound | "long stone barn and a two-storey mud-plaster house" | northwest.json farm-m1-m64 notes.look, notes.source | HELD | Baan Malur Ruined Farmhouse, Storehouse of Farmhouse, Cormar Crossing walls | source named |
| farm-m1-m64 | paddy dike - paddy dikes and causeway | "ringed by paddy dikes and a stone causeway" | northwest.json farm-m1-m64 notes.look | REWRITE | ground by land brush; Hlaalu stone walk pieces | no dike model; earthwork |
| farm-m1-m64 | Hist-shoot shrine - ancestor stones and Hist shoot in a clay pot | "Ancestor stones by the door and a Hist shoot in a clay pot" | northwest.json farm-m1-m64 notes.faith | REWRITE | `TG08AMarkerStone`, `HistFlower01` in a pot (s: "ancestor stone", "hist sapling shoot") | stand-ins; hook not tied to them |
| outpost-1-m67 | fish weir - woven weir of stakes across creek | "woven weir of stakes across the creek" | northwest.json outpost-1-m67 notes.source | REWRITE | `ALPAFenceWoven01/02` (s: "woven reed fence"; "fish weir trap" found none) | hook is stakes pulled at night; woven fence posts serve |
| outpost-1-m67 | hide tent - tents on cypress platforms, drying racks | "Pale hide tents on cypress platforms" | northwest.json outpost-1-m67 notes.look | HELD | KotM Ree-An-Wo tents and walkways; `FishRack02` | named in source |
| outpost-1-m67 | Hist-shoot shrine fed with first eel | "small Hist-shoot shrine" | northwest.json outpost-1-m67 notes.faith | REWRITE | KotM `HistFlower01` (s: "hist sapling shoot") | stand-in |
| outpost-2-m68 | boat - flat barge moored at timber landing | "a flat barge moored beside it" | northwest.json outpost-2-m68 notes.look, notes.source | HELD | KotM barge `ALPABoat04` | barge held |
| outpost-2-m68 | grave-stake - row of grave-stakes on the rise | "a row of grave-stakes" | northwest.json outpost-2-m68 notes.faith | HELD | HTBM `CIPHTBMRuinsXanGraveStake1-5` (s: "grave stake") | held |
| outpost-2-m68 | roadhouse - long low house of stone and reed | "long low house of stone and reed" | northwest.json outpost-2-m68 notes.look | HELD | Velothi Victuals (Nyhus) interior and hut | source named |
| outpost-m1-m61 | toll bar - bar across the causeway | "wooden bar across a causeway" | northwest.json outpost-m1-m61 notes.look, notes.source | REWRITE | stockade barrier post `CypressStockadePalisadeStraight` (s: "toll bar barrier") | have-get-make section 4 row 7; composed barrier |
| outpost-m1-m61 | lamp post at the toll-house | "a lamp post" | northwest.json outpost-m1-m61 notes.look | HELD | `RTLampPost01` or KotM glowing bog beacons (s: "lamp post") | beacons named in source |
| outpost-m1-m61 | grave-stake - grave-stake and Dunmer ancestor stone | "A grave-stake ... and a Dunmer ancestor-stone" | northwest.json outpost-m1-m61 notes.faith | HELD | HTBM grave stake; `TG08AMarkerStone` (s: "grave stake", "ancestor stone") | small |
| outpost-m3-m60 | hide tent - reed lean-tos with thatch over hide tents | "Reed-thatched lean-tos" | northwest.json outpost-m3-m60 notes.look, notes.source | HELD | KotM Ree-An-Wo hide tents, thatch laid over | source named |
| outpost-m3-m60 | reed stack - bundled reed stacked like haystacks | "bundled reed stacked like haystacks" | northwest.json outpost-m3-m60 notes.look | REWRITE | haystack or hay bundle; `MorrClutterStickBundleAsh` (s: "reed bundle stack" found no reed bundle) | no reed-bundle model; a bundle stands in |
| outpost-m3-m60 | boat - work barge with locking hatch | "work barge ... a door that locks from outside" | northwest.json outpost-m3-m60 notes.present, notes.source | HELD | KotM `ALPABoat04` barge; hatch is a locked door record | quest-relevant lock is a record |
| outpost-m3-m60 | Hist-shoot shrine on a post | "A Hist-shoot is set on a post" | northwest.json outpost-m3-m60 notes.faith | REWRITE | KotM `HistFlower01` (s: "hist sapling shoot") | stand-in |
| mine-5-m64 | mine entrance - timber-propped adit, spoil tipping-yard | "A timber-propped adit in a hillside" | northwest.json mine-5-m64 notes.look | HELD | Skyrim Whistling Mine pieces and mine timbering | source named |
| mine-5-m64 | ore vein - geode and iron veins | "geode and iron veins" | northwest.json mine-5-m64 gives ore-vein | HELD | Skyrim `MineOreBlackreach01-04` (s: "geode amethyst vein") | held |
| mine-5-m64 | ancestor shrine at adit mouth | "A small ancestor shrine" | northwest.json mine-5-m64 notes.faith | REWRITE | `TG08AMarkerStone` with candles (s: "ancestor stone") | no shrine model |
| nenria | Ayleid ruin - broken arches, fallen columns, flooded undercroft | "White stone arches and fallen columns" | northwest.json nenria notes.look, notes.source | HELD | Ranmora (Nyhus); KotM `AYLD*`; Valenwood `ayArch`, `ayArchBroke` (s: "ayleid arch") | water level for the undercroft |
| nenria | grave-stake - ward-stakes ring the mound | "ward-stakes ring the mound" | northwest.json nenria notes.faith, notes.source | HELD | HTBM `CIPHTBMRuinsXanGraveStake1-5` (s: "ward stake" returned the grave stakes) | stakes held |
| nenria | Welkynd stone - stones in sconces | "Welkynd stone that lights by itself" | northwest.json nenria notes.hooks, notes.source | HELD | `NyhusinArStoneWelkynd`, `ArgoniaPackAyldArStoneWelkynd01` (s: "welkynd stone") | held |
| imperial-ruin-m7-m61 | Imperial eagle - worn eagle on plinth, chest in hollow | "a plinth with a worn Imperial eagle" | northwest.json imperial-ruin-m7-m61 notes.faith, notes.hooks, gives | REWRITE | a plinth with `CIPHTBMImperialBanner1` or a statue (s: "imperial statue plinth eagle" found none) | no eagle plinth; chest is a record |
| imperial-ruin-m7-m61 | Imperial ruin - arch and low stone wall | "A low stone wall and arch in a field of reeds" | northwest.json imperial-ruin-m7-m61 notes.look | HELD | Black Marsh North Imperial ruin (arch, plinth, shrine piece); Dawnguard `SERuinsArchwayFree01/02` (s: "imperial ruin arch plinth") | source named |
| tribal-camp-m2-m68 | hide tent - Naga tents on stilt watch towers | "Hide tents stand on stilt watch towers" | northwest.json tribal-camp-m2-m68 notes.look, notes.source | HELD | KotM Ree-An-Wo cypress platforms and tents | source named |
| tribal-camp-m2-m68 | bone totem - bone totems and shrine of bones | "bone totems beside them"; "shrine of bones" | northwest.json tribal-camp-m2-m68 notes.look, notes.faith | HELD | `00GV_ArgonianTotem01`, Skyrim `CRTotem1`, `DLC2RieklingTotemSkull` (s: "bone totem") | totem and bone pieces held |
| tribal-camp-m2-m68 | trophy pole | "a pole of trophies" | northwest.json tribal-camp-m2-m68 notes.look | HELD | Skyrim `BanditPole02-04` (s: "trophy pole") | held |
| tribal-camp-m2-m68 | cage at the camp's edge | "a cage stands at the camp's edge" | northwest.json tribal-camp-m2-m68 notes.present | HELD | Skyrim `MetalCage01`, `MetalCageLongGate01` (s: "cage") | named in source |
| tribal-camp-m2-m68 | Xanmeer ruin - ruin and steps in the camp | "a Xanmeer ruin stands in the middle" | northwest.json tribal-camp-m2-m68 notes.source | HELD | KotM Xanmeer kit `XanmeerExtArch01`, `XanmeerBrazier04` (s: "xanmeer") | held |
| tribal-camp-m2-m68 | longhouse - timber longhouse | "timber longhouse on a knoll" | northwest.json tribal-camp-m2-m68 notes.look | HELD | Dushnikh Yal longhouse (Skyrim) | orc longhouse; named by source, kept as nearly fine |
| tribal-camp-m2-m68 | sap jar - jars of sap stacked | "jars of sap stacked by its wall" | northwest.json tribal-camp-m2-m68 notes.look | HELD | generic clay jars and KotM jar clutter | ordinary clutter |
| slough-point | bridge - broken white bridge, middle span missing | "white bridge broken in the middle" | northwest.json slough-point notes.look, notes.source | REWRITE | Skyrim `WRBridgeStone01` halves with a gap (s: "stone causeway bridge") | no white Imperial bridge piece; two halves stand in |
| slough-point | Imperial eagle - customs house with weathered eagles | "stone customs house with weathered Imperial eagles" | northwest.json slough-point notes.look | REWRITE | Cyrodiil Morrowind Border guard house with HTBM `CIPHTBMImperialBanner` (s: "imperial banner") | eagle relief not held |
| slough-point | mud hut - mud huts and plank-platform thatched huts | "mud huts, thatched huts on raised plank platforms" | northwest.json slough-point notes.look | HELD | Root Whisper Village mud huts, Seekhat Yol thatched huts | source named |
| slough-point | Dibella shrine | "Dibella shrine in the old customs house" | northwest.json slough-point notes.faith | HELD | Skyrim `ShrineofDibella` (s: "shrine of dibella") | held |
| slough-point | boat - rope ferry stage and moored boat | "rope ferry stage with a moored boat" | northwest.json slough-point notes.present | HELD | KotM `ALPABoat02/03`, dock pieces | boat held |
| fort-rustmoth | Imperial fort - keep, corner towers, yard | "A square stone keep with corner towers" | northwest.json fort-rustmoth notes.look | HELD | Ashfallow citadel (Dragonborn), Fort Tulis (Baan Malur) | source named |
| fort-rustmoth | Imperial eagle - eagle over the gate | "Imperial eagle over the gate" | northwest.json fort-rustmoth notes.look, notes.source | REWRITE | HTBM `CIPHTBMImperialBanner1-4` (s: "imperial banner") | banner carries the eagle |
| fort-rustmoth | reed pond for the moat | "a moat that is now a reed pond" | northwest.json fort-rustmoth notes.look | HELD | water level and KotM reeds | ground and water |
| gemin | Ayleid ruin - collapsed vault entrance, half-sunk columns | "collapsed stone vault entrance ... rune-marked walls" | northwest.json gemin notes.look | HELD | Feren Tarn interior (KotM) with `AYLD*` pieces | source named |
| gemin | tablet - seal-stone and Murkwood tablet fragment | "A seal-stone of the old kings ... a tablet cut beside it" | northwest.json gemin notes.hooks, gives unique-item | REWRITE | Skyrim `dunLabyrinthianMazeTablet` Etched Tablet; KotM `AYLDTablet*` sigils (s: "stone tablet inscribed") | quest unique item; tablet pieces held in Ayleid form |
| gemin | rockfall trap | "Rockfall traps are set in the lower halls" | northwest.json gemin notes.dangers | HELD | Skyrim rockfall traps; KotM `XanmeerTrapWall` | trap records held |
| loriasel | Ayleid ruin - amphitheatre ring of seats, inner bailey | "hilltop amphitheatre with a ring of ruined seats" | northwest.json loriasel notes.look, notes.source | REWRITE | KotM `AYLDExtRingInnerArch01` and ring wall pieces set in a ring | no seat tiers; ring arches serve |
| loriasel | keystone - Ayleid keystones and keystone hall | "keystone that still holds a soul" | northwest.json loriasel notes.hooks, gives | REWRITE | `ccBGS_ARGreatWelkyndStoneStatic01` Great Welkynd stone (s: "ayleid keystone" found only caskets, switches) | no keystone model; great Welkynd stone reads the same |
| loriasel | enchanting station - Enchanter's workbench | "the Enchanter's workbench" | northwest.json loriasel gives arcane-enchanter | HELD | Skyrim `CraftingEnchantingWorkbench` (s: "enchanting workbench") | held |
| loriasel | Hist-shoot shrine - shoot outside walls | "a Hist-shoot tended by the Veesa-Teeleel" | northwest.json loriasel notes.faith | REWRITE | KotM `HistFlower01` (s: "hist sapling shoot") | stand-in |
| gandranen | bookshelf - library shelves and reading stand | "shelves of books with their reading stand" | northwest.json gandranen notes.source, gives | HELD | Black Marsh.esm `01bookshelf`; Skyrim bookshelves (s: "bookshelf full of books") | held |
| gandranen | sarcophagus - Fenlord's sarcophagus | "the Fenlord's sarcophagus and vault" | northwest.json gandranen notes.source | HELD | Dragonborn `DLC2IldarisSaroaphagus` (s: "sarcophagus") | held |
| agia-nero | Imperial ruin - tower stump, arch, worn plinth | "a stump of a tower and an archway" | northwest.json agia-nero notes.look, notes.source | HELD | Tamriel 18,35 sunken fort pieces (Depths of Skyrim), Imperial rubble | source named |
| ayleid-ruin-m8-m65 | Ayleid ruin - white arches in sedge, fallen column | "White arches stand in sedge" | northwest.json ayleid-ruin-m8-m65 notes.look | HELD | ArgoniaWorld -33,-26 exterior (KotM) arches | source named |
| ayleid-ruin-m8-m65 | grave-stake - ward-stakes ring and altar under vine | "worn Ayleid altar ... ward-stakes set facing in" | northwest.json ayleid-ruin-m8-m65 notes.faith | HELD | HTBM grave stakes; KotM Ayleid altar pieces (s: "grave stake") | held |
| ayleid-ruin-m8-m65 | nirnroot at the water's edge | "nirnroot at the water's edge" | northwest.json ayleid-ruin-m8-m65 gives harvest-rare | HELD | vanilla nirnroot | held |
| ayleid-ruin-m15-m69 | Ayleid ruin - arches, shrine-stone, ward-stakes, Welkynd stones | "cracked Ayleid shrine-stone ... ward-stakes ringed at its foot" | northwest.json ayleid-ruin-m15-m69 notes.faith, notes.source | HELD | Teeth of Sithis ruin, Loreisian; HTBM grave stakes; Welkynd stones (s: "welkynd stone") | held |
| outpost-m11-m63 | fish weir - woven weir with log walk, moss on fences | "woven weir across the creek with a log walk along its top" | northwest.json outpost-m11-m63 notes.look, notes.source | REWRITE | `ALPAFenceWoven01/02` plus cypress decks; Skyrim `TreeFloraHangingMoss01-03` for the moss (s: "woven reed fence", "hanging moss") | no weir model; hanging moss held |
| outpost-m11-m63 | Hist-shoot shrine - post at landing | "A Hist-shoot post stands at the landing" | northwest.json outpost-m11-m63 notes.faith | REWRITE | KotM `HistFlower01` | stand-in |
| outpost-m11-m63 | hide tent - tents on cypress decks | "Pale hide tents on cypress platforms" | northwest.json outpost-m11-m63 notes.look | HELD | KotM Ree-An-Wo | source named |
| outpost-m13-m65 | stone hut with reed thatch | "low stone hut stands on the river bank" | northwest.json outpost-m13-m65 notes.look | HELD | Baan Malur dark-stone house under reed thatch | source named |
| outpost-m13-m65 | boat - work barge with furnished hold and jetty | "Imperial ship ... hold ... Raven Rock jetty" | northwest.json outpost-m13-m65 notes.source | HELD | Black Marsh.esm `0ShipImperial`, interior `01dock3to4` | built per source note |
| outpost-m13-m65 | reed stack - bundled reed by the landing | "bundled reed stacked by the landing" | northwest.json outpost-m13-m65 notes.look | REWRITE | Imperial hide tents of the Hjaalmarch camp; hay bundles (s: "reed bundle stack") | no reed-bundle model |
| outpost-m16-m68 | Hist tree - young Hist in sap pool, sap bench, tapping cuts | "young Hist tree in its pool of Hist sap, the sap bench" | northwest.json outpost-m16-m68 notes.source | HELD | KotM `HistTree05`/`HistTree02`; `ArgoniaHistSapPool`; cuts texture-level | young Hist held; cuts droppable |
| outpost-m16-m68 | hide tent - tents on cypress platforms in ring | "Hide tents on cypress platforms" | northwest.json outpost-m16-m68 notes.look | HELD | KotM tent and platform pieces | named |
| outpost-m6-m66 | Hist tree - young Hist and dead twin, sap pool | "King of the Murkmire's young Hist and the young tree's dead twin" | northwest.json outpost-m6-m66 notes.source | HELD | KotM young Hist and `HistTree04Dead`; `ArgoniaHistSapPool` (s: "hist tree sap pool") | quest states built by twin |
| outpost-m6-m66 | fish weir - woven weir with log boom | "woven weir across the creek with its log boom" | northwest.json outpost-m6-m66 notes.source | REWRITE | `ALPAFenceWoven01/02` and a cypress log | no weir model |
| outpost-m6-m66 | reed hide - hide by a lone dead tree | "reed hide stands by a lone dead tree" | northwest.json outpost-m6-m66 notes.look, gives | REWRITE | `ALPAFenceWoven` screens and a dead tree `HistTree04Dead` (s: "reed thatch lean-to hut") | no reed-hide model; woven screen serves; quest spot for the Unbound |
| outpost-m6-m66 | hide tent - scale-hide tents, platforms, boats, drying rack | "Dark scale-hide tents on cypress platforms" | northwest.json outpost-m6-m66 notes.look | HELD | Huluxinoag platforms, Ree-An-Wo tents, `FishRack02` | named |
| farm-m6-m64 | farmstead - stone barn and house on mound | "A stone barn and a stone house stand on a mound" | northwest.json farm-m6-m64 notes.look | HELD | Katlas Farm (Skyrim) interior with Dunmer stone | source named |
| farm-m6-m64 | Hist-shoot shrine - ancestor stones, shoot, eel racks | "Ancestor stones ... beside a Hist shoot" | northwest.json farm-m6-m64 notes.faith | REWRITE | `TG08AMarkerStone`, `HistFlower01`, `FishRack02` (s: "ancestor stone", "hist sapling shoot") | stand-ins |
| tribal-camp-m9-m70 | hide tent - tents hung with bones, fire pit | "Hide tents hung with bones" | northwest.json tribal-camp-m9-m70 notes.look | HELD | KotM Ree-An-Wo tents, bone piles (s: "bone totem") | named |
| tribal-camp-m9-m70 | bone totem - bone shrine and standing stones | "shrine made of bones beside the fire pit" | northwest.json tribal-camp-m9-m70 notes.faith | HELD | Loreisian camp standing stones and bones (KotM) | named |
| tribal-camp-m9-m70 | palisade - stakes and stockade door | "palisade of stakes round the camp and the stockade door" | northwest.json tribal-camp-m9-m70 notes.source | HELD | KotM `CypressStockadePalisadeStraight`, `CypressStockadePalisadeGate` (s: "palisade wall stakes") | the gate is the quest door |
| tribal-camp-m9-m70 | trophy pole | "a pole hung with trophies" | northwest.json tribal-camp-m9-m70 notes.look | HELD | Skyrim `BanditPole02-04` (s: "trophy pole") | held |
| umpholo | chapel - stone chapel with fallen roof, vines | "stone chapel with a fallen roof" | northwest.json umpholo notes.look, notes.source | REWRITE | Root Whisper Village hall interior and ruin pieces as a broken-roof ruin; Skyrim `ShrineofMara` (s: "amulet of mara") | no chapel piece; ruined hall stands in; Maran identity via the shrine |
| umpholo | amulet - silver Mara amulet under the floor | "silver Mara amulet" | northwest.json umpholo notes.hooks | HELD | Skyrim `ReligiousMaraLove` Amulet of Mara (s: "amulet of mara") | quest item held |
| umpholo | Hist-shoot shrine and potter's stall | "Hist-shoot shrine beside it" | northwest.json umpholo notes.faith | REWRITE | KotM `HistFlower01`; pot clutter | stand-in |
| umpholo | stilt house - houses along the bank | "stilt houses along the bank" | northwest.json umpholo notes.look | HELD | Root Whisper Village stilt houses; Dres village | named |
| outpost-m15-m73 | palisade - dark posts and landing | "palisade of dark posts" | northwest.json outpost-m15-m73 notes.look | HELD | KotM `CypressStockadePalisade*` (s: "palisade wall stakes") | held |
| outpost-m15-m73 | rune totem - totem carved with runes | "rune-carved totem"; "runes cut into the totem" | northwest.json outpost-m15-m73 notes.look, notes.source | VIBE | carved Argonian bust or `00GV_ArgonianTotem01` as totem; runes as a texture | totem held; runes only a texture; they add Hutan-Tzel feel |
| outpost-m15-m73 | hide tent - tents and tanning rack | "a few hide tents" | northwest.json outpost-m15-m73 notes.look | HELD | KotM Ree-An-Wo tents; Skyrim tanning rack | named |
| outpost-m21-m74 | palisade - dark palisade above landing | "A dark palisade stands above a landing" | northwest.json outpost-m21-m74 notes.look | HELD | KotM stockade | held |
| outpost-m21-m74 | rune totem - totem from a carved bust | "totem made from a carved bust" | northwest.json outpost-m21-m74 notes.source | HELD | KotM carved Argonian bust (Loreisian camp) | named; runes as above |
| imperial-ruin-m19-m74 | Imperial ruin - tower stump and wall | "A broken tower and a wall" | northwest.json imperial-ruin-m19-m74 notes.look | HELD | Old Laboratory exterior (KotM) tower; Bloodlet Throne walls | source named |
| imperial-ruin-m19-m74 | shrine niche - empty niche of the Divines | "A small shrine niche of the Divines is cut into the tower base" | northwest.json imperial-ruin-m19-m74 notes.faith | REWRITE | a small Divine shrine `ShrineofDibella` in the base (s: "shrine of dibella") | no niche piece |
| kothringi-ruin-m14-m71 | cairn - cairns heaped with glass beads | "cairns heaped with glass beads" | northwest.json kothringi-ruin-m14-m71 notes.look, gives | HELD | DLC2 `DLC2RockCairn01-04Ash`; bead strings (s: "stone cairn") | cairn held; beads small clutter |
| kothringi-ruin-m14-m71 | stone footings - rings and standing walls | "Rings of stone footings" | northwest.json kothringi-ruin-m14-m71 notes.look | HELD | Root Whisper Village ruin pieces | source named |
| kothringi-ruin-m14-m71 | chime - chime-hung thorn tree | "chime-hung thorn tree" | northwest.json kothringi-ruin-m14-m71 notes.faith | HELD | KotM `ALPAClutterWindchime01Yellow`; a dead tree (s: "wind chime hanging") | held |
| kothringi-ruin-m23-m76 | cairn - four coloured cairns | "four small cairns ... a different colour of glass" | northwest.json kothringi-ruin-m23-m76 notes.faith | HELD | DLC2 cairns; colour by material swap (s: "stone cairn") | cairn held |
| kothringi-ruin-m23-m76 | chime - tin chime-frame | "one tin frame" | northwest.json kothringi-ruin-m23-m76 notes.faith | REWRITE | `ALPAClutterWindchime01Yellow` or `AshlanderWindChimes` on a post (s: "wind chime hanging") | stand-in |
| kothringi-ruin-m23-m76 | pottery heap - Kothringi bowls | "pottery heap" | northwest.json kothringi-ruin-m23-m76 notes.economy | REWRITE | broken pottery clutter, KotM pots | small |
| ayleid-ruin-m18-m71 | Ayleid ruin - white arches, flooded hall, Welkynd stone | "White arches stand half-covered in vine" | northwest.json ayleid-ruin-m18-m71 notes.look, notes.source | HELD | Loreisian exterior arches and interior (KotM); Welkynd stone (s: "welkynd stone") | source named |

## Kinds

Counted by script over the table above (116 rows, 35 records).

| kind | verdict | rows |
|---|---|---|
| Argonian mud huts | HELD | 1 |
| Ayleid ruin | HELD | 6 |
| Ayleid ruin | REWRITE | 1 |
| Dibella shrine | HELD | 1 |
| Dunmer stone city | HELD | 1 |
| Hist tree | HELD | 3 |
| Hist tree | REWRITE | 1 |
| Hist-shoot shrine | REWRITE | 6 |
| Hist-shoot shrine and potter's stall | REWRITE | 1 |
| Hist-shoot shrine fed with first eel | REWRITE | 1 |
| Hist-shoot shrine on a post | REWRITE | 1 |
| Imperial eagle | REWRITE | 4 |
| Imperial fort | HELD | 2 |
| Imperial ruin | HELD | 3 |
| Welkynd stone | HELD | 1 |
| Xanmeer ruin | HELD | 1 |
| amulet | HELD | 1 |
| ancestor shrine at adit mouth | REWRITE | 1 |
| boat | HELD | 5 |
| bone totem | HELD | 2 |
| bookshelf | HELD | 1 |
| bridge | REWRITE | 1 |
| cage at the camp's edge | HELD | 1 |
| cairn | HELD | 2 |
| causeway | REWRITE | 1 |
| chapel | REWRITE | 1 |
| chime | HELD | 1 |
| chime | REWRITE | 1 |
| drying rack | HELD | 2 |
| enchanting station | HELD | 1 |
| farmstead | HELD | 2 |
| fish weir | REWRITE | 4 |
| grave-stake | HELD | 5 |
| hide tent | HELD | 9 |
| jetty | HELD | 1 |
| keystone | REWRITE | 1 |
| lamp post at the toll-house | HELD | 1 |
| landing | HELD | 1 |
| longhouse | HELD | 1 |
| mine entrance | HELD | 1 |
| moss on ruin | HELD | 1 |
| mud hut | HELD | 1 |
| nirnroot at the water's edge | HELD | 1 |
| official building | REWRITE | 1 |
| ore vein | HELD | 3 |
| paddy dike | REWRITE | 1 |
| palisade | HELD | 3 |
| pottery heap | REWRITE | 1 |
| reed hide | REWRITE | 1 |
| reed pond for the moat | HELD | 1 |
| reed stack | REWRITE | 2 |
| roadhouse | HELD | 1 |
| rockfall trap | HELD | 1 |
| rune totem | HELD | 1 |
| rune totem | VIBE | 1 |
| saltrice paddy | HELD | 1 |
| sap jar | HELD | 1 |
| sarcophagus | HELD | 1 |
| shrine niche | REWRITE | 1 |
| stilt house | HELD | 3 |
| stone footings | HELD | 1 |
| stone hut with reed thatch | HELD | 1 |
| stone-footed house | HELD | 1 |
| tablet | REWRITE | 1 |
| toll bar | REWRITE | 2 |
| trophy pole | HELD | 2 |

Totals by verdict: HELD 80, REWRITE 35, VIBE 1
