# Need trawl: places, west.json

Set: `newworld/sources/research/places/west.json` key `records`: 41 records (all covered). Judged from notes.source and the other aspects; held pieces from have-get-make.md sections 1 to 4 and `tools.places search query` (the search that found each piece is named in the row). Chime: KotM ALPAClutterWindchime01Yellow.

| record | thing | quote (a few words) | where (file:line or field) | verdict | held piece or rewrite target | why (the hard requirement, or why it can go) |
|---|---|---|---|---|---|---|
| gideon | Imperial brick-and-timber city, mansion, temple | Imperial brick and timber | west.json gideon notes.source | HELD | Riften (Skyrim) pieces with Nordic swapped to Imperial; Hlaalu/Imperial packs | source carries 34 interiors; no quest depends on exact make |
| gideon | Ayleid white-stone stumps | white-stone stumps in the plaza | west.json gideon notes.look | HELD | KotM Ayleid kit (AYLD*, 189 statics, search "white stone ayleid stump") | held ruin pieces (also moss twins) |
| gideon | courthouse and arena (Ruction Ring pit) | the courthouse, the arena | west.json gideon notes.source | REWRITE | Riften Ratway hall interior for the pit (as the note plans); courthouse = a larger Riften/Imperial hall; Ayleid pit pieces ccBGS_ARPitStairs02 (search "arena pit") | no courthouse/arena model held; source note already plans hand-built from Riften halls |
| gideon | mud bathhouse | mud bathhouses | west.json gideon notes.source | HELD | Baan Malur bathhouse interior (JtBM, as the source note) | named in source |
| gideon | Hist garden cutting | Hist garden holds a planted cutting | west.json gideon notes.faith | HELD | KotM HistTree02-05 (search "Hist tree sap") | hook; held Hist trees |
| gideon | Temple of Dibella / Dorcia Martius manor shrine | Dibella is worshipped openly | west.json gideon notes.faith | HELD | Riften Temple of Mara interior + StatueDibella 08F965 / T01DibellasAltarActivator (search "Dibella statue") | held statue and altar |
| gideon | east gate, quay, rootworm stop | from the east gate | west.json gideon notes.source | HELD | dock pieces KotM / Riften walls | ordinary |
| giovesse | root-split castle walls and ruin interior with cell | No source holds the castle | west.json giovesse notes.source | HELD | Cracked Tusk keep pieces (Skyrim) re-dressed grey | named in source; Imperial stone after swap |
| giovesse | hide tents on raised cypress platforms | hide tents and cypress platforms | west.json giovesse notes.source | HELD | Ree-An-Wo (KotM) tents and platforms | source note |
| giovesse | grave-stake by north gate | carved on a grave-stake | west.json giovesse notes.hooks | HELD | HTBM CIPHTBMRuinsXanGraveStake1-5 (search "grave stake") | used in dressing kinds |
| giovesse | roadside shrine for the dead | roadside shrine | west.json giovesse notes.faith | REWRITE | StatueDibella / plain stone altar | no dedicated roadside shrine piece; small statue stands in |
| hixinoag | house-rafts roped end to end | house-rafts moored to stakes | west.json hixinoag notes.look | REWRITE | plank platforms of Seekhat Yol on water + ALPABoat04 barge hulls (KotM) | no raft held (have-get-make 4 #2; search "raft" found none); the village is a platform village |
| hixinoag | thatched huts on raised plank platforms | thatched huts on raised plank platforms | west.json hixinoag notes.source | HELD | Seekhat Yol (KotM) huts and walkways | named in source |
| hixinoag | ferry stage and ferry boat | keep a ferry | west.json hixinoag notes.present | HELD | ALPABoat04 reed-roofed barge (KotM) | travel network ferry stop |
| hixinoag | Sithis shrine on a raft | small Sithis shrine on a raft | west.json hixinoag notes.faith | REWRITE | plain platform with a Hist sapling or bone totem | no Sithis piece; shrine on a platform serves |
| olvani | stilt houses on mudflat | Stilt houses on a long mudflat | west.json olvani notes.look | HELD | Seekhat Yol huts on dock pieces | source note |
| olvani | drying racks | drying racks | west.json olvani notes.look | HELD | FishRack02 Skyrim.esm:0A56FD / 00GV_FishRack (search "drying rack fish") | held |
| olvani | upturned punts | upturned punts | west.json olvani notes.look | REWRITE | ALPABoat02/03 (KotM) laid on the flat, or 01boatracked (Black Marsh.esm) (search "punt boat") | no punt held; a boat on the flat reads the same |
| olvani | jetty and ferry | ferry landing | west.json olvani notes.source | HELD | dock pieces (Seekhat Yol / KotM) | travel stop |
| olvani | shrine to the drowned with grave-stake each | grave-stake for each one lost | west.json olvani notes.faith | HELD | HTBM GraveStake + StatueDibella | held |
| fort-silvermoth | Imperial stone fort, gate and tower | Grey stone walls and a tower | west.json fort-silvermoth notes.source | HELD | Cracked Tusk (Skyrim) Imperial wall pieces, two keep interiors | named in source |
| fort-silvermoth | toll chain across the road | a toll chain across the road | west.json fort-silvermoth notes.look | REWRITE | CypressStockade barrier / gate (KotM) as the bar (search "toll chain barrier"; have-get-make 4 #7) | no chain held; the record also says "bar"; a barrier stands in; toll is a service |
| fort-silvermoth | flag of the Xeech-Leel | a flag of the Xeech-Leel | west.json fort-silvermoth notes.look | NEED | none: held banners (Incaendo ArgoniaPackBanner*, HTBM XanLongBanner) carry no Xeech-Leel emblem; flat emblem on a held banner = cheap make (search "banner flag") | Archwardens faction presence at their toll fort |
| fort-silvermoth | shrine to Zenithar | small Imperial shrine to Zenithar | west.json fort-silvermoth notes.faith | REWRITE | held vanilla statue (StatueDibella 08F965) with an Imperial altar | no Zenithar statue found (search "statue Zenithar") |
| fort-silvermoth | saltrice paddy | saltrice from the fort paddy | west.json fort-silvermoth gives | HELD | saltrice plantings (have-get-make 1) | held |
| armanias | round clay kilns | Round clay kilns smoking along the road | west.json armanias notes.look | REWRITE | 00GV_CraftingOvenMarker ovennew.nif (ArgonianLakeHouse) or Haj-Uxith mud domes (search "kiln", "clay oven") | no kiln held; a mud oven/dome stands in; kilns are the village look but no quest needs their shape |
| armanias | drying racks for pots | drying pots on racks | west.json armanias notes.look | HELD | 00GV_FishRack / WRHerbDryingRack01 (search "drying rack fish") with pots | held |
| armanias | clay-walled thatched huts on platforms | clay-walled thatched huts | west.json armanias notes.present | HELD | Seekhat Yol huts (named in source) | source note |
| armanias | rice paddies, red-clay pits | rice paddies | west.json armanias notes.source | HELD | saltrice plants; ore-vein statics for pits | held |
| gul-tej | plank market, reed stalls | A plank market on a river fork | west.json gul-tej notes.look | HELD | Alten Meerhleel (KotM) dock town; tents | source note |
| gul-tej | chimes on the eaves / chime post | chimes on the eaves | west.json gul-tej notes.look | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| gul-tej | Dibella wayside shrine | Dibella wayside shrine | west.json gul-tej notes.faith | HELD | StatueDibella 08F965 | held |
| gul-tej | river boats in rows | boats tied in rows | west.json gul-tej notes.look | HELD | ALPABoat02/03 | travel boat stop |
| gul-tej | tanning rack | tanning rack | west.json gul-tej notes.source | HELD | vanilla tanning rack | ordinary |
| kothringi-ruin-m24-m89 | leaf-carved altar slab (Dibella) | leaf-carved altar slab | west.json kothringi-ruin-m24-m89 notes.source | REWRITE | AYLDAltar01 (KotM) or T01DibellasAltarActivator (search "Dibella altar") | no leaf-carved Kothringi altar; the held altar stands in; no quest |
| kothringi-ruin-m24-m89 | half-sunk ruin pillars and bridge pieces | ruin bridge and building pieces | west.json kothringi-ruin-m24-m89 notes.source | HELD | HTBM Swampy Grotto ruin pieces (source) | source |
| kothringi-ruin-m24-m89 | chimes over altar | hang chimes over the altar | west.json kothringi-ruin-m24-m89 notes.faith | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| kothringi-ruin-m24-m89 | mangrove roots over pillars | mangrove roots | west.json kothringi-ruin-m24-m89 notes.source | HELD | Tropical Skyrim / KotM cypress knees and roots | plants |
| kothringi-ruin-m25-m80 | roofless Kothringi hall, columns, gable, barracks | roofless hall of grey-white stone | west.json kothringi-ruin-m25-m80 notes.source | HELD | Driftshade Sanctuary Imperial ruin pieces (960) in grey-white stone | named in source |
| kothringi-ruin-m25-m80 | shield-hook on wall | rusted shield-hook | west.json kothringi-ruin-m25-m80 notes.look | HELD | Skyrim.esm:06D617 Hook (search "shield wall hook") | held |
| kothringi-ruin-m25-m80 | sealed stone door with keystone socket | socket for a Kothringi keystone | west.json kothringi-ruin-m25-m80 notes.hooks | REWRITE | held Imperial ruin stone door; keystone as an ordinary key item | the lock is a record; the socket is dressing |
| kothringi-ruin-m25-m80 | wave-and-wind carving on end wall | worn wave-and-wind carving | west.json kothringi-ruin-m25-m80 notes.faith | DROP |  | texture detail; nothing depends |
| kothringi-ruin-m21-m84 | stepped burial terrace and grave-stones | terrace of burial stones | west.json kothringi-ruin-m21-m84 notes.source | HELD | Nightcaller Temple ruin blocks + HTBM GraveStake1-5 | source note |
| kothringi-ruin-m21-m84 | ring of chime-posts hung with tin and copper | ring of chime-posts | west.json kothringi-ruin-m21-m84 notes.look | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes on any post (search "chime post" found only posts; the chime is held) | chime-post is composed: post + windchime |
| kothringi-ruin-m17-m86 | stone quay with mooring posts | A stone quay with mooring posts | west.json kothringi-ruin-m17-m86 notes.look | HELD | Imperial ruin stone + KotM dock pieces | source note |
| kothringi-ruin-m17-m86 | boat-house and slip with half-built hull | half-built hull still on it | west.json kothringi-ruin-m17-m86 notes.look | REWRITE | Alten Meerhleel plank shed + ShipLongBoatWreck02 or Baan Malur rowboat BoatTravel03 as the hull (search "ship hull wreck", "boat shed slip") | no Kothringi boat design held; a broken hull stands in; no quest |
| kothringi-ruin-m17-m86 | Kynareth wind-chime on quay end | Kynareth wind-chime | west.json kothringi-ruin-m17-m86 notes.faith | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| kothringi-ruin-m19-m79 | longhouse with leviathan-horn carved lintel | leviathan horn carved over its doorway | west.json kothringi-ruin-m19-m79 notes.look | REWRITE | HTBM CIPHTBMVillKothGreatHouse (Kothringi round house) / Imperial ruin hall; BoneLeviathanVertebrae (KotM) hung over the door (search "leviathan horn carving") | no carved lintel held; a mounted bone stands in; the horn is a hook only |
| kothringi-ruin-m19-m79 | spiked grate pressure-plate trap | drops a spiked grate | west.json kothringi-ruin-m19-m79 notes.dangers | REWRITE | XanmeerTrapWall (KotM) (search "spiked grate trap") | trap piece held, shape differs |
| kothringi-ruin-m19-m79 | wind-chime hook, bone charm | wind-chime hook | west.json kothringi-ruin-m19-m79 notes.faith | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| kothringi-ruin-m12-m93 | long music-hall of tall columns | tall stone columns open to the sky | west.json kothringi-ruin-m12-m93 notes.source | HELD | Teeth of Sithis (KotM) column hall (source) | named in source |
| kothringi-ruin-m12-m93 | iron arms on columns with tuned chimes | iron arm at the top | west.json kothringi-ruin-m12-m93 notes.look | REWRITE | held wall sconce arm (XanmeerBrazier05 sconce2metal; search "kiln" surfaced it) with ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | no iron arm held; sconce arm stands in; chimes held |
| imperial-ruin-m19-m82 | square stone tower with granary and hearth platform | square stone tower | west.json imperial-ruin-m19-m82 notes.source | HELD | Driftshade Sanctuary Imperial ruin pieces | named in source |
| imperial-ruin-m19-m82 | broken shrine to the Nine and Zenithar statue | a statue of Zenithar | west.json imperial-ruin-m19-m82 notes.faith | REWRITE | vanilla broken statue (StatueDibella) with Imperial altar | no Zenithar statue found; an unnamed statue serves |
| imperial-ruin-m19-m82 | signal fire hearth | signal fire | west.json imperial-ruin-m19-m82 notes.look | HELD | brazier with fire light (Masvos / vanilla) | held |
| imperial-ruin-m25-m85 | leaning round watch-tower on a pier | round stone watch-tower that leans | west.json imperial-ruin-m25-m85 notes.source | HELD | Old Laboratory (KotM) Imperial ruin tower and dock | named in source |
| imperial-ruin-m25-m85 | Akatosh candle-niche | Akatosh candle-niche | west.json imperial-ruin-m25-m85 notes.faith | HELD | ImpWallSconceCandle01 Skyrim.esm:05D6E4 in a niche | candle held |
| imperial-ruin-m25-m85 | rotted pier | rotted pier | west.json imperial-ruin-m25-m85 notes.look | HELD | KotM dock pieces, weathered twin (silt/algae) | held |
| imperial-ruin-m34-m96 | signal tower with outside stair and lamp-room | tall tower of grey stone | west.json imperial-ruin-m34-m96 notes.source | HELD | Old Laboratory (KotM) Imperial pieces + Cracked Tusk | named in source |
| imperial-ruin-m34-m96 | rope knot on door | knot of rope | west.json imperial-ruin-m34-m96 notes.faith | DROP |  | trivial clutter |
| tribal-camp-m16-m82 | reed and hide lean-tos or shelters | reed and hide | west.json tribal-camp-m16-m82 notes.look | HELD | Ree-An-Wo / Loreisian tribal camp pieces (KotM); swap-table tents (search "tent hide lean-to") | source note |
| tribal-camp-m16-m82 | smoke-rack and hides | smoke-rack | west.json tribal-camp-m16-m82 notes.look | HELD | FishRack01/02 (Skyrim.esm:01769A / 0A56FD) | held |
| tribal-camp-m16-m82 | drawn-up boat | a boat drawn up on the mud | west.json tribal-camp-m16-m82 notes.look | HELD | ALPABoat02/03 | held |
| tribal-camp-m16-m82 | totem-stone at the landing, feather charms | tiny totem-stone | west.json tribal-camp-m16-m82 notes.faith | HELD | 00GV totem / Loreisian stone circle and Xanmeer busts (KotM) (search "totem") | held |
| tribal-camp-m16-m82 | reed platform for cache | reed platform | west.json tribal-camp-m16-m82 notes.source | HELD | Ree-An-Wo cypress platform | held |
| tribal-camp-m18-m91 | reed and hide lean-tos or shelters | reed and hide | west.json tribal-camp-m18-m91 notes.look | HELD | Ree-An-Wo / Loreisian tribal camp pieces (KotM); swap-table tents (search "tent hide lean-to") | source note |
| tribal-camp-m18-m91 | smoke-rack and hides | smoke-rack | west.json tribal-camp-m18-m91 notes.look | HELD | FishRack01/02 (Skyrim.esm:01769A / 0A56FD) | held |
| tribal-camp-m18-m91 | boundary stone with bones, reed mound for dead | boundary stone with a few bones | west.json tribal-camp-m18-m91 notes.look | HELD | HTBM GraveStake + vanilla bones (BoneTrollSkull01) | held |
| tribal-camp-m22-m83 | reed and hide lean-tos or shelters | reed and hide | west.json tribal-camp-m22-m83 notes.look | HELD | Ree-An-Wo / Loreisian tribal camp pieces (KotM); swap-table tents (search "tent hide lean-to") | source note |
| tribal-camp-m22-m83 | smoke-rack and hides | smoke-rack | west.json tribal-camp-m22-m83 notes.look | HELD | FishRack01/02 (Skyrim.esm:01769A / 0A56FD) | held |
| tribal-camp-m22-m83 | shelters on a broken Kothringi wall; chimes on lintel | Chimes hang from the ruin lintel | west.json tribal-camp-m22-m83 notes.look | HELD | grey-white Imperial ruin stone + ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| outpost-m14-m89 | reed-thatched plank platform on posts | plank platform raised on posts | west.json outpost-m14-m89 notes.source | HELD | Ree-An-Wo (KotM) cypress platforms, ramps; thatch from Seekhat Yol | source note |
| outpost-m14-m89 | chime-post at landing | chime-post | west.json outpost-m14-m89 notes.faith | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| outpost-m14-m89 | fish-rack | fish-rack | west.json outpost-m14-m89 notes.look | HELD | FishRack02 / 00GV_FishRack | held |
| outpost-m14-m89 | net-drying frame | net-drying frame | west.json outpost-m14-m89 notes.look | HELD | ccBGSSSE001_HangingNet01 (search "net drying frame") | held |
| outpost-m18-m84 | reed-thatched plank platform on posts | plank platform raised on posts | west.json outpost-m18-m84 notes.source | HELD | Ree-An-Wo (KotM) cypress platforms, ramps; thatch from Seekhat Yol | source note |
| outpost-m18-m84 | chime-post at landing | chime-post | west.json outpost-m18-m84 notes.faith | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| outpost-m18-m84 | fish-rack | fish-rack | west.json outpost-m18-m84 notes.look | HELD | FishRack02 / 00GV_FishRack | held |
| outpost-m18-m84 | poled barges moored beneath | Poled barges lie moored | west.json outpost-m18-m84 notes.look | HELD | ALPABoat04 / ALPABoat02 | held |
| outpost-m18-m84 | signal lamp on chime-post | chime-post with a signal lamp | west.json outpost-m18-m84 notes.look | HELD | lamp post of swap table (swaps.json) | held |
| outpost-m20-m77 | reed-thatched plank platform on posts | plank platform raised on posts | west.json outpost-m20-m77 notes.source | HELD | Ree-An-Wo (KotM) cypress platforms, ramps; thatch from Seekhat Yol | source note |
| outpost-m20-m77 | chime-post at landing | chime-post | west.json outpost-m20-m77 notes.faith | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| outpost-m20-m77 | fish-rack | fish-rack | west.json outpost-m20-m77 notes.look | HELD | FishRack02 / 00GV_FishRack | held |
| outpost-m20-m77 | lamp-post and hide-drying frame | lamp-post | west.json outpost-m20-m77 notes.look | HELD | swap-table lamp post; WRHerbDryingRack01 for hides | held |
| outpost-m25-m90 | reed-thatched plank platform on posts | plank platform raised on posts | west.json outpost-m25-m90 notes.source | HELD | Ree-An-Wo (KotM) cypress platforms, ramps; thatch from Seekhat Yol | source note |
| outpost-m25-m90 | chime-post at landing | chime-post | west.json outpost-m25-m90 notes.faith | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| outpost-m25-m90 | fish-rack | fish-rack | west.json outpost-m25-m90 notes.look | HELD | FishRack02 / 00GV_FishRack | held |
| outpost-m25-m90 | rope-walk and hidden landing | a rope-walk | west.json outpost-m25-m90 notes.look | REWRITE | rope clutter on the platform | no rope-walk piece; plain rope coils |
| outpost-m23-m80 | plank post with egg-hut | egg-hut | west.json outpost-m23-m80 notes.source | HELD | Ree-An-Wo platforms + Egg Tender's Quarters interior (Seekhat Yol) | named in source |
| outpost-m23-m80 | young Hist sapling ringed with stones | young Hist sapling with a ring of stones | west.json outpost-m23-m80 notes.look | HELD | KotM HistTree05 / small Hist with held rocks (search "Hist tree sap") | Root-Folk Hist presence (sap resin harvest) |
| outpost-m23-m80 | drying rack | a drying rack | west.json outpost-m23-m80 notes.look | HELD | FishRack02 | held |
| outpost-m17-m97 | plank post with egg-hut | egg-hut | west.json outpost-m17-m97 notes.source | HELD | Ree-An-Wo platforms + Egg Tender's Quarters interior (Seekhat Yol) | named in source |
| outpost-m17-m97 | long drying rack, hidden boat landing | long drying rack | west.json outpost-m17-m97 notes.look | HELD | FishRack02 x n; ALPABoat | held |
| outpost-m9-m99 | plank post with egg-hut | egg-hut | west.json outpost-m9-m99 notes.source | HELD | Ree-An-Wo platforms + Egg Tender's Quarters interior (Seekhat Yol) | named in source |
| outpost-m9-m99 | lookout post, boat landing | a lookout post | west.json outpost-m9-m99 notes.look | HELD | Ree-An-Wo ramps/platform | held |
| outpost-m11-m102 | plank watch-post on posts with lookout | plank post raised on posts | west.json outpost-m11-m102 notes.source | HELD | Ree-An-Wo cypress platforms; Seekhat Yol walkways | source note |
| outpost-m11-m102 | toll chain across channel | toll chain across the channel | west.json outpost-m11-m102 notes.look | REWRITE | CypressStockade barrier / floating stakes | no chain; barrier serves |
| outpost-m11-m102 | fang charm over landing | A fang charm hangs | west.json outpost-m11-m102 notes.faith | REWRITE | vanilla bone clutter (search "bone charm fang": BoneTrollSkull01) hung | no fang charm; bone stands in; nothing depends |
| outpost-m11-m102 | salt-sack lean-to | salt sacks under a lean-to | west.json outpost-m11-m102 notes.look | HELD | sacks + tent (swap table) | ordinary |
| outpost-m13-m96 | plank watch-post on posts with lookout | plank post raised on posts | west.json outpost-m13-m96 notes.source | HELD | Ree-An-Wo cypress platforms; Seekhat Yol walkways | source note |
| outpost-m13-m96 | lookout tower with signal horn | lookout tower with a signal horn | west.json outpost-m13-m96 notes.look | REWRITE | Ree-An-Wo platform tower; horn dropped (search "signal horn": only Nordic NordWarHorn) | horn is a Nordic piece; drop it |
| outpost-m13-m96 | two war-canoes drawn up | two war-canoes | west.json outpost-m13-m96 notes.look | REWRITE | ALPABoat02/03 (KotM) (search "war canoe", "raft": none) | no canoe held; native riverboats stand in; no quest |
| outpost-m16-m87 | plank watch-post on posts with lookout | plank post raised on posts | west.json outpost-m16-m87 notes.source | HELD | Ree-An-Wo cypress platforms; Seekhat Yol walkways | source note |
| outpost-m16-m87 | gate-tower, trading float, burn-marks on gate | a gate-tower facing Nha Enasa | west.json outpost-m16-m87 notes.look | HELD | Reach Imperial camp fort piece + KotM platform; float = dock piece | source note |
| outpost-m19-m103 | plank watch-post on posts with lookout | plank post raised on posts | west.json outpost-m19-m103 notes.source | HELD | Ree-An-Wo cypress platforms; Seekhat Yol walkways | source note |
| outpost-m19-m103 | toll gate, wagon yard, fang-charm | a toll gate | west.json outpost-m19-m103 notes.look | REWRITE | CypressStockadePalisadeGate (KotM) as gate (search "palisade stake"); fang charm as above | gate held; charm stands in |
| jarecai | tiered stilt halls and stake palisade | Tiered timber halls on stilts | west.json jarecai notes.source | HELD | Alten Meerhleel / KotM stilt halls; CypressStockadePalisade* (search "palisade stake") | named in source |
| jarecai | scorched mine timbers and burned stakes | black-scorched mine timbers | west.json jarecai notes.look | REWRITE | held mine timber (MineWoodbeam) and palisade; no burnt material held | scorch is a texture; plain timber stands in |
| jarecai | Mine-Burner Hist and hatching grounds | nearest Hist to Soulrest | west.json jarecai notes.faith | HELD | KotM HistTree02-05 (search "Hist tree sap") | Hist at Jarecai is a story anchor; held |
| jarecai | smelter and forge | smelter | west.json jarecai gives | HELD | vanilla smelter and forge | held |
| jarecai | boats at every landing | boats at every landing | west.json jarecai notes.look | HELD | ALPABoat02/03 | held |
| kharaxos | stilt halls, scorched palisade | Dark timber halls on stilts | west.json kharaxos notes.source | HELD | Alten Meerhleel plank stilt houses; Root Whisper cypress palisade | named in source |
| kharaxos | tin chimes on market posts | tin chimes from Oeneas | west.json kharaxos notes.look | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | held |
| kharaxos | burned-timber grave posts | Posts of burned timber mark their graves | west.json kharaxos notes.faith | HELD | HTBM GraveStake | held |
| kharaxos | spoil heaps and ore | iron ore in the old mine spoil heaps | west.json kharaxos gives | HELD | ore-vein statics, mine kit (Broken Tusk, MineScaffold) | held |
| oeneas | stilt houses on stone footings | Stone footings under stilt houses | west.json oeneas notes.look | HELD | Alten Meerhleel painted plank houses (source note) + ruin stone | source note |
| oeneas | tin and copper chimes on every eave | chimes on every eave | west.json oeneas notes.look | HELD | ALPAClutterWindchime01Yellow (KotM, search "wind chime") / AshlanderWindChimes | the hamlet identity; windchime held |
| oeneas | chime-smith forge | chime-smith forge | west.json oeneas gives | HELD | vanilla forge | held |
| logging-camp-m19-m101 | log huts, skid-road, piled logs, sawmill | lumber mill and water-wheel pieces | west.json logging-camp-m19-m101 notes.source | HELD | Solitude Sawmill pieces (Skyrim) re-roofed; Lady Padomay (KotM) ship/dock | named in source |
| logging-camp-m19-m101 | Y'ffre charm over door | Y'ffre charm | west.json logging-camp-m19-m101 notes.faith | DROP |  | trivial |
| abandoned-village-m10-m100 | tiers of rotting stilt halls | Grey timber halls lean on their stilts | west.json abandoned-village-m10-m100 notes.source | HELD | Root Whisper Village (KotM) huts, unroofed; weathered twins | named in source |
| abandoned-village-m10-m100 | leafless dead Hist in a root-hut | the leafless Hist stands in the middle | west.json abandoned-village-m10-m100 notes.look | HELD | KotM HistTree04Dead (search "Hist tree sap") | dead Hist held |
| abandoned-village-m10-m100 | grave-stakes to carve; clan totem in headman hall | Grave-stakes to carve | west.json abandoned-village-m10-m100 notes.hooks | HELD | HTBM GraveStake; 00GV totem | hook; held |
| lilmothiit-ruin-m6-m97 | grass-covered turf dome with door and hearth ring | low grass-covered dome | west.json lilmothiit-ruin-m6-m97 notes.source | HELD | Haj-Uxith (KotM) mud domes and interior (have-get-make 3) | named in source |
| lilmothiit-ruin-m6-m97 | orange paper charms to fox spirits | faded orange paper | west.json lilmothiit-ruin-m6-m97 notes.faith | REWRITE | SOMRLanternPaper02 (JtBM) orange paper lantern hung (search "orange paper charm talisman"), or drop | nearest held is a paper lantern; no quest |
| aphon-belvedere | white-washed view-house with verandah | white-washed house with a verandah | west.json aphon-belvedere notes.look | REWRITE | Seekhat Yol hut interior + Morrowind Hlaalu Architecture statics for the verandah house | source adds only a hut room; no whitewashed verandah house named; composed from Hlaalu |
| aphon-belvedere | stone tower on the water, stair | stone tower on the water | west.json aphon-belvedere notes.source | HELD | Waylayer Watch tower (source) + Cracked Tusk Imperial walls | named in source |
| aphon-belvedere | figurehead at head of the stair | crews swear by a figurehead | west.json aphon-belvedere notes.faith | REWRITE | held Bretic ship prow or a bone totem (search "figurehead ship": only whole ships) | no standalone figurehead; a totem stands in; the oath is dialogue |
| aphon-belvedere | Nine shrine | small Nine shrine | west.json aphon-belvedere notes.source | HELD | Stendarrs Beacon shrine pieces (source) | named in source |
| aphon-belvedere | Brethren boat and landing | landing for the Brethren boat | west.json aphon-belvedere gives | HELD | Bretic/Imperial ship statics (Ships and Boats of Tamriel) / Baan Malur BoatTravel03 | held |
| aphon-belvedere | Bramman's Brethren emblem | seat of Bramman's Brethren | west.json aphon-belvedere held_by | NEED | none: no held banner carries the Brethren; flat emblem on a held banner model = cheap make (search "banner flag") | faction presence of the pirate seat (same sign as eastcoast rainbreaker-keep) |
| cave-m32-m92 | Argonian cave interior with deep pool | open cavern of palms | west.json cave-m32-m92 notes.source | HELD | Wajeem-Krona (KotM) cave interior | named in source |
| cave-m32-m92 | kelp hung at mouth | kelp hung | west.json cave-m32-m92 notes.source | HELD | 01kelp Black Marsh North.esp:0EA2C2 (search "kelp hanging") | held |
| cave-m32-m92 | moon-shaped shell charm | moon-shaped shell | west.json cave-m32-m92 notes.faith | DROP |  | trivial; search "sea shell charm" found no charm |
| shipwreck-m30-m91 | broken merchantman hull, ribs, stern post | broken hull lies on the sand | west.json shipwreck-m30-m91 notes.source | HELD | Wreck of the Winter Sparrow (Wyrmstooth) / Icerunner hold; ShipLongBoatWreck01-03 (search "ship hull wreck") | named in source |
| shipwreck-m30-m91 | wine casks, iron ingots | Cyrodiilic wine casks | west.json shipwreck-m30-m91 gives | HELD | vanilla casks and ingots | ordinary |
| shipwreck-m36-m95 | sloop hull in rock cleft, snapped mast | narrow hull jammed into a rock cleft | west.json shipwreck-m36-m95 notes.look | HELD | Winter Sparrow hull + rocks (source note) | named in source |
| shipwreck-m36-m95 | kelp on deck | kelp netted over | west.json shipwreck-m36-m95 notes.look | HELD | 01kelp | held |
| fort-shellmoth | coastal Imperial fort with signal tower and sea-gate | signal tower and a sea-gate | west.json fort-shellmoth notes.source | REWRITE | Whiterun Watchtower walls/tower + Cracked Tusk interiors; sea-gate = Forth Isle dock pieces + fort gate | sea-gate not in source; composed |
| fort-shellmoth | shrine to the Nine | small shrine to the Nine | west.json fort-shellmoth notes.faith | HELD | Imperial altar + statue (held) | held |

## Kinds

| thing-kind | HELD | REWRITE | DROP | NEED | VIBE | ? |
|---|---|---|---|---|---|---|
| Hist tree or sap | 4 | 0 | 0 | 0 | 0 | 0 |
| Kothringi ruin | 3 | 1 | 0 | 0 | 0 | 0 |
| Velothi or Ayleid ruin | 1 | 0 | 0 | 0 | 0 | 0 |
| bathhouse | 1 | 0 | 0 | 0 | 0 | 0 |
| canoe, raft or river boat | 5 | 3 | 0 | 0 | 0 | 0 |
| cave | 1 | 0 | 0 | 0 | 0 | 0 |
| chime or wind-chime | 12 | 1 | 0 | 0 | 0 | 0 |
| civic hall or arena | 0 | 1 | 0 | 0 | 0 | 0 |
| crafting station | 2 | 0 | 0 | 0 | 0 | 0 |
| dock, quay or pier | 5 | 0 | 0 | 0 | 0 | 0 |
| faction banner or emblem | 0 | 0 | 0 | 2 | 0 | 0 |
| fort, tower or castle | 7 | 1 | 0 | 0 | 0 | 0 |
| grave-stake or totem | 7 | 0 | 0 | 0 | 0 | 0 |
| hut, house or platform | 23 | 1 | 0 | 0 | 0 | 0 |
| kiln or oven | 0 | 1 | 0 | 0 | 0 | 0 |
| light or brazier | 4 | 0 | 0 | 0 | 0 | 0 |
| mine kit | 1 | 0 | 0 | 0 | 0 | 0 |
| other small item | 2 | 5 | 4 | 0 | 0 | 0 |
| plant as built thing | 5 | 0 | 0 | 0 | 0 | 0 |
| rack or net frame | 13 | 0 | 0 | 0 | 0 | 0 |
| ship hull or wreck | 3 | 1 | 0 | 0 | 0 | 0 |
| shrine, altar or statue | 4 | 6 | 0 | 0 | 0 | 0 |
| tent or lean-to | 5 | 0 | 0 | 0 | 0 | 0 |
| toll bar or barrier | 0 | 3 | 0 | 0 | 0 | 0 |
| tower dressing | 0 | 1 | 0 | 0 | 0 | 0 |
| trap or mechanism | 0 | 1 | 0 | 0 | 0 | 0 |
| total (140 rows) | 108 | 26 | 4 | 2 | 0 | 0 |
