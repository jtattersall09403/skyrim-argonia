# Need trawl: places, eastcoast.json

Set: `newworld/sources/research/places/eastcoast.json` key `records`: 40 records (all covered). `E` = eastcoast.json. Rank-0 sources from `place_source.jsonl`; the `why` fields there are generic (score parts), so source holdings were judged from each record's notes.source. Held pieces from have-get-make.md sections 1 to 4 and catalogue searches.

| record | thing | quote (a few words) | where (file:line or field) | verdict | held piece or rewrite target | why (the hard requirement, or why it can go) |
|---|---|---|---|---|---|---|
| arorha | mud huts on red clay mounds | "low red mounds, each carrying two or three mud huts with reed roofs" | E arorha notes.look | HELD | Keeba Hollow huts (KotM, rank-0 source) / ALPA huts; mounds by land brush | the source already holds Argonian mud/reed huts |
| arorha | pottery kilns at water's edge | "kilns smoke at the water's edge" | E arorha notes.look | REWRITE | 00GV_CraftingOvenMarker `gv_meshes/argoniannest/ovennew.nif` (ArgonianLakeHouse) or Haj-Uxith mud dome | no kiln model held; a mud oven/dome stands in; no quest depends on the kiln's shape |
| arorha | mud-brick and wattle quay | "stone-free quay of piled mud-brick and wattle" | E arorha notes.present | REWRITE | KotM dock pieces + ALPAFenceWoven01 | no wattle quay held; dock pieces with woven fence read the same |
| arorha | clay votive shrine on quay | "small clay shrine on the quay holds votive pots" | E arorha notes.faith | REWRITE | held pot/urn clutter on a plain post | pots are clutter; no shrine piece needed |
| arorha | flat boat at the quay | "a flat-boat at the quay" | E arorha gives | REWRITE | KotM ALPABoat02/03 (barge ALPABoat04) | boat stop in the travel network; native boats held (have-get-make 1) |
| bala-karag | Velothi hold, broken tower, causeway | "heavy, battered Velothi courses" | E bala-karag notes.look | HELD | Fort Dulan (JtBM) Velothi walls; VLTTower01 `morrowind/sheogorad/velothi/tower01.nif`; Phitt's Velothi statics | rank-0 source is a Velothi/Dunmer fort |
| bala-karag | ancestor tablets in niches; carved ash urn | "ancestor tablets in the niches"; "ash urn ... carved with his family's sign" | E bala-karag notes.source, notes.hooks | REWRITE | Morvayn tomb burial urns and ash pits (Dragonborn) | no carved tablet held; the urn is one quest chest item and an ordinary burial urn serves |
| bala-karag | braziers | "braziers from Masvos" | E bala-karag notes.source | HELD | Masvos braziers (JtBM) | named in source note |
| kornakim | Velothi watch-hold, broken watch-tower | "broken watch-tower at the seaward end" | E kornakim notes.look | HELD | Fort Blacklight bulwark (JtBM), Frossel Dunmer ruin pieces | alt sources are Dunmer ruin |
| kornakim | ancestor shrine niches | "ancestor shrine niches line the inner hall" | E kornakim notes.faith | REWRITE | bulwark hall pieces with Morvayn urns | no niche piece; plain hall stands in |
| kornakim | signal brazier, never-dying fire | "spell-lit fire that has never gone out" | E kornakim notes.hooks | HELD | Masvos/JtBM brazier with fire light | a brazier and a light |
| mine-28-m65 | headframe, carts, salt blocks | "timber headframe, wooden carts and stacked salt blocks under reed roofs" | E mine-28-m65 notes.look | HELD | Broken Tusk Mine layout; vanilla MineScaffold/MineWoodbeam kit; Salt Pile harvest | mine timber kit nearly fine; Nordic bits swapped for reed roofs |
| outpost-29-m66 | blockhouse on mud-brick plinth | "square stone-and-timber blockhouse on a mud-brick plinth" | E outpost-29-m66 notes.look | REWRITE | JtBM Imperial keep pieces (MorrImpKeep*) with reed huts | rank-0 source Lair of the Kraken holds none (why: hamlet of 9); Imperial stone and timber is held; plinth is cosmetic |
| outpost-29-m66 | toll bar and signal pole | "toll bar across the road, a signal pole" | E outpost-29-m66 notes.look | REWRITE | composed stockade barrier and post | have-get-make section 4 row 7: composed barrier stands in |
| shipwreck-33-m67 | freighter hull with hold, barnacles, silt | "listing timber hull on grey silt, barnacled ribs" | E shipwreck-33-m67 notes.look | HELD | Katariah (Skyrim) Imperial ship; Icerunner hold | rank-0 Katariah |
| tribal-camp-28-m76 | Sarpa woven reed and hide tents | "Tents of woven reed and hide" | E tribal-camp-28-m76 notes.look | HELD | Ree-An-Wo hide tents (KotM) | named in source note |
| tribal-camp-28-m76 | high perches of timber and rock | "high perches of timber and rock" | E tribal-camp-28-m76 notes.source | REWRITE | KotM cypress and vine-grown platforms on posts (Loreisian) | no perch piece; platforms serve; Sarpa read as raised roosts |
| tribal-camp-28-m76 | feathered streamer poles, bone-rack boundary poles, slung nets | "tall poles with feathered streamers"; "rack of old Velothi ancestor-bones on a post" | E tribal-camp-28-m76 notes.look, notes.faith | REWRITE | BanditPole02/03 poles with bone and net clutter | streamers cosmetic; boundary marking by poles and bones |
| tribal-camp-28-m76 | stolen Velothi bone-flute | "stolen Velothi bone-flute" | E tribal-camp-28-m76 notes.hooks | ? | none found | one quest hook object; no flute searched or held; judge if a held clutter flute exists |
| virtluush | Velothi river-fort ruin, tall broken tower, cistern | "Black stone courts and a tall broken tower" | E virtluush notes.look | HELD | Morvayn Ancestral Tomb halls; Thirsk ruin; VLTTower01 | Dunmer ruin held |
| virtluush | altar niches, carved family tablets in every room | "altar niches to a Daedric lord and carved family tablets" | E virtluush notes.faith | REWRITE | Morvayn tomb urns and candles | no tablet or niche piece; urns carry it |
| virtluush | Sarpa perches at the edge | "Sarpa perches at the edge" | E virtluush notes.source | REWRITE | as tribal-camp-28-m76 | same |
| ysan | dry-stone jetty, stacked stone blocks, lime kiln, loading sheds | "neat dry-stone jetty with its stacked blocks sorted by size, the lime kiln" | E ysan notes.look | REWRITE | held dock pieces (DockStrEnt02, RTDock); rock-pile clutter blocks; mud oven as kiln | the stone-versus-tent look sets Ysan apart, but dock plus blocks gives it |
| ysan | hide tents on cypress platforms on posts | "hide tents on cypress platforms raised on posts" | E ysan notes.look | HELD | KotM Ree-An-Wo / Seekhat Yol platforms and tents | named in source note |
| yuva-goli | hide tents on cypress platforms | "hide tents on cypress platforms raised on posts" | E yuva-goli notes.look | HELD | Ree-An-Wo (KotM) | named in source note |
| yuva-goli | canoes drawn up on mud | "canoes drawn up on mud" | E yuva-goli notes.look | REWRITE | KotM ALPABoat02/03 | have-get-make 4 row 2: no canoe held |
| yuva-goli | kelp drying racks, nets, salt piles | "drying racks of kelp, nets in a line" | E yuva-goli notes.look | HELD | FishRack01/02, 00GV_FishRack, Salt Pile | held |
| yuva-goli | sap-jar on a shrine, cloudy | "stoppered sap-jar from Helstrom on a shrine" | E yuva-goli notes.faith | HELD | KotM "Hist Sap" jar `394B35` | quest object; have-get-make 5 |
| shipwreck-32-m62 | slaver brig on its side, split hull, stern cabin | "hull split amidships, the stern cabin whole" | E shipwreck-32-m62 notes.present | HELD | Pilgrims Trench hull; Icerunner interior; ShipCaptainsBroken01 | rank-0 Pilgrims Trench |
| shipwreck-32-m62 | shackles on hatch and in hold | "rusted shackles trailing from the hatch" | E shipwreck-32-m62 notes.look | HELD | vanilla manacle/shackle clutter | ordinary clutter |
| shipwreck-35-m71 | small clinker sloop, painted gull, broken mast | "small clinker hull with a painted gull on the bow" | E shipwreck-35-m71 notes.look | REWRITE | ShipLongBoatWreck01/03 or DepthsOfSkyrim wreck; drop painted gull | rank-0 'Wreck?' is bare statics with no interior; the painting is cosmetic |
| shipwreck-42-m78 | Septim man-of-war with bronze crest figurehead | "bronze figurehead of a crest worn smooth" | E shipwreck-42-m78 notes.look | HELD | Pilgrims Trench hull scaled; TBPImperialShipMasts | figurehead cosmetic |
| outlaw-camp-36-m80 | lean-tos of driftwood and reed, boats hauled up | "Lean-tos of driftwood, tarred canvas and reed roofs" | E outlaw-camp-36-m80 notes.look | HELD | Bonestrewn Grove lean-tos (KotM); New Zainab | named in source note |
| outlaw-camp-36-m80 | drying rack | "smoking drying-rack" | E outlaw-camp-36-m80 notes.look | HELD | FishRack02 | held |
| outlaw-camp-38-m77 | hide tents, cypress walkways, moored hulks, stone jetty | "hulks and hide tents on cypress walkways" | E outlaw-camp-38-m77 notes.look | HELD | Bonestrewn Grove walkways and tents; Skyrim ship pieces; Forth Isle docks | source note |
| outlaw-camp-38-m77 | a carved figurehead on each ship, sworn by its crew | "each ship has a carved figurehead" | E outlaw-camp-38-m77 notes.faith | VIBE | Ships and Boats of Tamriel hulls with figureheads | not needed; adds pirate feel |
| outlaw-camp-38-m77 | emblem or banner of Bramman's Brethren | "outpost of Bramman's Brethren" | E outlaw-camp-38-m77 summary | NEED | none: no held banner carries the Brethren; flat emblem on a held banner model = cheap make | faction presence of Bramman's Brethren at Marque Landing (and the keep); pirates' own sign |
| peak-39-m79 | seamen's cairn | "A rough cairn stands at the top" | E peak-39-m79 notes.present | HELD | DLC1RockPileM02/S02 rock piles | rock pile stands as cairn |
| peak-39-m79 | hackwing nesting ledges, lookout post | "Collector's men's lookout post" | E peak-39-m79 notes.source | HELD | KotM egg nest; held tent clutter | ordinary |
| rainbreaker-keep | Imperial sea-watch keep, signal tower, sea-wall, stone jetty | "squat square keep of grey stone with a signal tower" | E rainbreaker-keep notes.look | HELD | Fort Tulis (JtBM) Imperial keep; Forth Isle docks | rank-0 source |
| rainbreaker-keep | Akatosh shrine in chapel | "Imperial shrine to Akatosh in the chapel" | E rainbreaker-keep notes.faith | HELD | Fort Tulis chapel shrine | the keep is Imperial; a Divine shrine fits |
| rainbreaker-keep | hung fishing nets, ships' lanterns | "hung with fishing nets and ships' lanterns" | E rainbreaker-keep notes.look | HELD | held net and lantern clutter | ordinary |
| shipwreck-36-m82 | beached galleon, figurehead of a veiled woman | "figurehead of a veiled woman" | E shipwreck-36-m82 notes.look | REWRITE | Icerunner hull; drop or reuse a held figurehead | Icerunner is rank-0 and quest-fixed (main-quest hold and stern cabin); figurehead cosmetic |
| shipwreck-36-m82 | sealed strongbox with brass key | "captain's strongbox is still sealed" | E shipwreck-36-m82 notes.hooks | HELD | vanilla chest and key | main-quest object |
| aroxhu | terraced red clay mound-town, reed-thatched houses | "terraced red mounds ... reed-thatched houses on each terrace" | E aroxhu notes.look | HELD | Lilmoth/KotM Argonian huts; terraces by land brush | source note holds the huts; mounds are ground |
| aroxhu | the great Hist with root pool of sap | "great gnarled Hist" | E aroxhu notes.look; gives rootworm-stop | HELD | BM&V / KotM Hist pieces; sap pool recipe (Sap Spigot `Skyrim.esm:0E1FC1`, "Hist Sap" `394B35`) | culture's defining tree; held |
| aroxhu | kilns with smoke streamers, clay bread oven | "kilns with long streamers of smoke" | E aroxhu notes.look; gives oven | REWRITE | `00GV_CraftingOvenMarker` ovennew.nif / HearthFires oven | no kiln model; oven stands in |
| aroxhu | madder-red and ochre cloth on drying racks | "drying racks of cloth in madder red and ochre yellow" | E aroxhu notes.look | HELD | WRHerbDryingRack01 / held rack clutter | dye colour is texture/colour of cloth, no build |
| aroxhu | council hall and potters' market hall | "Genoag Manor as the council hall" | E aroxhu notes.source | HELD | Genoag Manor and Plantation Storehouse (KotM) | named in source note |
| aroxhu | clay-paved moot-ground | "clay-paved moot-ground at the foot of the tree" | E aroxhu notes.look | HELD | ground paint/ flat pad | terrain |
| inoja | terraced mounds, stilted inns over water, reed awnings | "stilted inns over the water" | E inoja notes.look | HELD | Alten Meerhleel market hall and lodging house; Keeba Hollow huts | rank-0 source is Argonian river town |
| inoja | rope ferry and river barge | "a rope ferry" | E inoja notes.look; gives boat-stop | REWRITE | KotM ALPABoat04 25 m reed-roofed barge | travel stop; no rope-ferry piece, barge held |
| inoja | small clay shrines along the market | "Small clay shrines to the dead line the market" | E inoja notes.faith | REWRITE | pot/urn clutter | cosmetic |
| inoja | stacks of red and brown pots | "stacks of pots in red and brown" | E inoja notes.look | HELD | held pottery clutter (urns, pots) | ordinary |
| joxhi | stilted mounds and huts | "Stilted mounds beside a river bend" | E joxhi notes.look | HELD | Root Whisper Village huts (KotM) | named in source note |
| joxhi | domed village kiln and bread oven | "a domed kiln" | E joxhi notes.look; gives oven | REWRITE | Haj-Uxith mud dome or ovennew.nif | no kiln; dome serves |
| joxhi | buried stone hall of Ayleid make | "buried stone hall of old Ayleid make" | E joxhi notes.hooks | HELD | Ayleid Ruins Building Kit (converted, 189 statics); source Ayleid pieces and hall interior | quest hook (the hall the diggers break into); held |
| joxhi | reed fencing at clay pits, drying clay blocks | "raw red pits edged with reed fencing" | E joxhi notes.look | HELD | ALPAFenceWoven01/02 | held |
| gaweja | thatched huts on plank platforms, walkways, woven fences | "thatched huts on plank platforms along the lake edge" | E gaweja notes.look | HELD | Seekhat Yol (KotM) huts, walkways, fences | named in source note |
| gaweja | reed boats and rafts pulled up | "reed boats pulled up" | E gaweja notes.look | REWRITE | KotM ALPABoat02/03 | no raft or reed boat held except these |
| gaweja | rice terraces with lilies, eel racks | "rice terraces with water-lilies, drying racks of eel" | E gaweja notes.look | HELD | Harvestables saltrice, HTBM lily clusters, FishRack01/02, 00GV_FishRack | held |
| gaweja | stone cairn and fishers' post of woven reeds with knotted cords | "stone cairn on the point" | E gaweja notes.faith, notes.look | HELD | DLC1RockPile cairn; ALPAFenceWoven | held |
| renhu | reed-thatched stilt houses on mounds, guesthouse | "Reed-thatched stilt houses on three low mounds" | E renhu notes.look | HELD | Seekhat Yol (KotM) accommodation hut and huts | named in source note |
| renhu | grave-stakes of drowned netters | "Grave-stakes of drowned netters stand along the mound edge" | E renhu notes.faith | HELD | HTBM GraveStake3 (dressing kind grave-stakes) | held dressing kind |
| renhu | signal lamp on the bluff | "A signal light shows on the bluff" | E renhu notes.hooks | HELD | held lantern/brazier | ordinary light |
| khiar | reed stilt houses, fish racks, breakwater of piled clay | "breakwater of piled clay" | E khiar notes.look | REWRITE | rock-pile clutter + dock pieces | no clay breakwater; piled rock stands in |
| khiar | half-built hull on the slip | "half-built hull on the slip" | E khiar notes.source | REWRITE | ShipLongBoatWreck01/03 ribs or ALPABoat02 on blocks | cosmetic; a hook only |
| khiar | Mazurath ruin glowing on headland | "The ruin glows after dark" | E khiar notes.hooks | HELD | Mazurath is a Velothi ruin: velthi-ruin-28-m92 source Ashimmidarum / Fort Velothi Pass | the glow is the spell-fire of that ruin (velothi-ruin-28-m92)
| outpost-28-m86 | clay mound ringed with hide fence, hide tent, spear rack | "ringed with a fence of stretched hide on poles, a hide tent" | E outpost-28-m86 notes.look | HELD | Ree-An-Wo hide tent and fence (KotM); weapon rack | named in source note |
| outpost-28-m86 | bar across the road | "a bar across the road" | E outpost-28-m86 notes.look | REWRITE | composed stockade barrier/post | have-get-make 4 row 7 |
| vicrium | plank-lined adit, headframe, ore carts, smelter, locked timber door | "plank-lined adit, a Company-era timber headframe, ore carts" | E vicrium notes.look | HELD | Gloombound Mine (rank-0 source) and Whistling Mine; vanilla smelter, mine timber kit | mine kit held; Nordic bits judged nearly fine |
| vicrium | East Empire Company marks | "Company-era" | E vicrium notes.look | REWRITE | no Company sign held; plain timber | East Empire Company has no emblem; text mention only |
| seafalls | stilt houses and nest-platforms on cliff, rope-bridges | "rope-bridges over the spray" | E seafalls notes.look | REWRITE | KotM cypress walkways/platforms on posts; bridge pieces | no rope-bridge piece; plank bridges stand in; the cliff-stack look is the place's identity |
| seafalls | pilot's boat at landing | "pilot's boat at the landing" | E seafalls gives | REWRITE | KotM ALPABoat02/03 | boat stop; native boats held |
| seafalls | painted shells, knotted cords at the falls | "painted shells and knotted cords" | E seafalls notes.faith | DROP | none | cosmetic offerings |
| seafalls-lighthouse | tall lighthouse, gallery, great brass lamp | "white-lime tower of stone on the point, a gallery with a great brass lamp" | E seafalls-lighthouse notes.look | HELD | Solitude Lighthouse Exterior (Skyrim, rank-0) / Wyrmstooth WTSLighthouse01 | Nordic/Imperial stone swapped for coast stone |
| seafalls-lighthouse | boat-slip, keeper's hut | "keeper's hut, a boat-slip" | E seafalls-lighthouse notes.look | HELD | Alten Meerhleel dockmaster hut (KotM); dock pieces | source note |
| farm-28-m87 | salt pans, boiling shed with stack, sedge stacks | "flat grey salt-pans, stacked sedge, a boiling shed with a stack" | E farm-28-m87 notes.look | REWRITE | clay pots and Salt Pile harvest; Farmhouse (JtBM) shed with reed | no salt-pan model; shallow pans of pots stand in |
| farm-28-m87 | reed house, drying racks | "a single reed house on a mound, drying racks" | E farm-28-m87 notes.look | HELD | Hlaalu Farm reed house; FishRack | held |
| farm-28-m89 | reed house, clay fence, guar pen | "a clay fence" | E farm-28-m89 notes.look | REWRITE | ALPAFenceWoven01 | no clay fence; woven fence serves |
| farm-28-m89 | rice paddy | "a rice paddy" | E farm-28-m89 notes.look | HELD | Harvestables saltrice | held |
| homestead-29-m88 | plank shack on raised timber platform | "single plank shack on a raised timber platform above the shingle" | E homestead-29-m88 notes.look | HELD | Crabbers Shanty / Meekos Shack (Skyrim); reed-hut interior | rank-0; shack plank is Nordic-ish but nearly fine |
| homestead-29-m88 | net frames, rope walk, nets on fence, tarred boat | "tarred boat pulled up the beach" | E homestead-29-m88 notes.look | HELD | ShipRowBoat01 / ALPABoat02, net clutter | held |
| icalca | raft-houses lashed together on the water | "Raft-houses lashed together on a blue-green lake" | E icalca notes.look | REWRITE | KotM cypress platforms on posts with hide tents (Ree-An-Wo) | no floating house held; platforms stand in; Agaceph identity is the rainbow scales, the books and the rafts |
| icalca | razor-thin rafts hauled on mats | "long thin rafts hauled onto mats" | E icalca notes.look | REWRITE | KotM ALPABoat02/03 | have-get-make 4 row 2: no raft; native boats |
| icalca | reed screens painted in scale-colours | "reed screens painted in bright scale-colours" | E icalca notes.look | REWRITE | ALPA hide fences; drop painting | paint is cosmetic |
| icalca | shelf of Maran books | "shelf of them" | E icalca gives | HELD | held bookshelf clutter | books are items |
| xibcan | raft-houses and hide tents on posts on marsh pond | "Raft-houses and hide tents on platforms raised on posts on a marsh pond" | E xibcan notes.look | REWRITE | Ree-An-Wo platforms and hide tents (KotM) | as Icalca |
| xibcan | books drying on lines | "books drying on lines in the sun" | E xibcan notes.look | HELD | held rope/line clutter and books | ordinary |
| xibcan | raft with locked coffer | "the raft with its locked coffer" | E xibcan notes.source | REWRITE | ALPABoat02 with a held chest | no raft held |
| xibcan | mission lamp-glass | "mission lamp-glass" | E xibcan notes.hooks | HELD | held lantern item | one quest item |
| yina | stilt-houses and raft-houses leaning on a Velothi wall, painted reed screens | "Raft-houses on the river, tied to the black Velothi wall" | E yina notes.look | REWRITE | Ree-An-Wo platforms on posts + Seekhat Yol thatched houses; ALPA hide fence | no raft-house; platforms stand in (as Icalca) |
| yina | Velothi ruin wall, sealed humming door | "sealed door in the ruin hums by night" | E yina notes.hooks | HELD | Redeyn Ancestral Tomb (JtBM) halls; Fort Dulan/Masvos walls | the door is a locked door plus a sound |
| yina | river landings | "river landings below the hamlet" | E yina notes.dangers | HELD | KotM Ree-An-Wo landings | source note |
| yulca | beached ship as hall and tavern, docks, Dunmer outbuildings | "beached ship, its hold opened up as hall and tavern" | E yulca notes.look | HELD | Murkmire (BM&V) ship interior; Dunmer pieces; Alten Meerhleel market hall and lodging | rank-0 'fixed: Alten Corimont's docks, Dunmer outbuildings and ship' |
| yulca | stilt houses and plank walks | "Stilt houses and plank walks over the shallows" | E yulca notes.look | HELD | King of the Murkmire stilt houses and walkways | source note |
| yulca | figurehead on the quay | "a figurehead on the quay stands for the ships that sailed to Thras" | E yulca notes.faith | VIBE | a ship-bow figurehead piece (Ships and Boats of Tamriel, none looked at) | not needed; a monument for the port's lost ships would add feel |
| yulca | enchanting table, alchemy bench | "enchanting table and alchemy bench in the hall" | E yulca notes.source | HELD | vanilla stations | ordinary |
| yulca | sea-chart drawn aboard the Golden Era | "sea-chart" | E yulca notes.hooks | HELD | vanilla map item | an item |
| outpost-22-m77 | root-hollow lodges | "Root-hollow lodges and a cypress platform on posts" | E outpost-22-m77 notes.look | REWRITE | open-sided Argonian hut from near Loreisian (KotM) with bedroll and fire | have-get-make 4 row 1: no root-grown building; the source note already builds the lodge as an open hut; the Root-Folk's root-hollow look is lost at this one station |
| outpost-22-m77 | egg rack, tanning rack, trap line | "egg-racks, drying hides" | E outpost-22-m77 notes.look | HELD | KotM egg nest; vanilla tanning rack; held trap clutter | held |
| tribal-camp-19-m79 | tall perches with streamers, reed shelters on bank crown | "Tall perches and streamers over a mud-bank" | E tribal-camp-19-m79 notes.look | REWRITE | KotM cypress platforms on posts, BanditPole02/03 | as tribal-camp-28-m76: no perch piece; platforms and poles stand in |
| tribal-camp-19-m79 | Sarpa tents of reed and hide, rope nets | "tents of reed and hide, rope nets" | E tribal-camp-19-m79 notes.look | HELD | Ree-An-Wo hide tents (KotM); rope net clutter | source note |
| tribal-camp-19-m79 | perch-pole stolen from Aroxhu | "stolen perch-pole" | E tribal-camp-19-m79 notes.hooks | ? | none found | one quest hook item; needs a held pole clutter chosen by its writer |
| velothi-ruin-24-m84 | half-sunk Velothi ruin, leaning tower, drowned courtyard | "Dark Velothi stonework in heavy courses, tilted and sunk, a leaning tower" | E velothi-ruin-24-m84 notes.look | HELD | Cursed Tomb (SolsthDungeonPack, rank-0) halls; Redeyn Ancestral Tomb outside pieces; VLTTower01 | Dunmer ruin held; sinking and a water plane are place changes |
| velothi-ruin-24-m84 | altar niches and carved family tablets, one tablet that unlocks the vault | "A sealed vault door opens only to the right family tablet" | E velothi-ruin-24-m84 notes.hooks | REWRITE | an item (tablet) that exists as held book/note; urns and coffers from Cursed Tomb | the tablet is a key item, not a visible piece; carved niche is cosmetic; vault door a locked door |
| velothi-ruin-28-m82 | black keep with broken tower, reed rafts moored under the wall | "black stone keep with a broken tower ... reed rafts moored" | E velothi-ruin-28-m82 notes.look | HELD | Masvos ruin and Fort Dulan rubble (JtBM); rafts as ALPABoat02/03 | rank-0 Masvos |
| velothi-ruin-28-m82 | Daedric shrine in the lower hall, tablets and niches | "The lower hall's Daedric shrine is shut" | E velothi-ruin-28-m82 notes.faith, notes.source | HELD | held Daedric shrine/altar pieces (Journey's DDR kit, Redeyn altar) | Redeyn tomb holds an altar; Daedric series held |
| velothi-ruin-28-m92 | Velothi sea-cliff hold, broken sea-tower, cages, anchor chains | "Black stone on a cliff edge, a broken sea-tower" | E velothi-ruin-28-m92 notes.look | HELD | Ashimmidarum (JtBM, rank-0); Fort Velothi Pass (Caves of Morrowind) main hall and cages | source note |
| velothi-ruin-28-m92 | spell-fire on upper tier; Daedric shrine in lower hall | "spell-fire on the upper tier still burns" | E velothi-ruin-28-m92 notes.faith | HELD | held brazier/fire light; Daedric shrine pieces | held |
| rainbreaker-keep | emblem or banner of Bramman's Brethren on the keep | "the Brethren of Marque Landing now use it" | E rainbreaker-keep held_by, notes.present | NEED | none: no held banner carries the Brethren; flat emblem on a held banner model = cheap make | faction presence of Bramman's Brethren (same sign as outlaw-camp-38-m77) |

## Kinds

| thing-kind | HELD | REWRITE | DROP | NEED | VIBE | ? |
|---|---|---|---|---|---|---|
| Hist or sap jar | 1 | 0 | 0 | 0 | 0 | 0 |
| Sarpa perch, pole or net | 0 | 5 | 0 | 0 | 0 | 1 |
| Velothi ruin | 8 | 0 | 0 | 0 | 0 | 1 |
| ancestor tablet or niche | 1 | 4 | 0 | 0 | 0 | 0 |
| cairn or stone | 2 | 0 | 0 | 0 | 0 | 0 |
| canoe or raft | 4 | 10 | 0 | 0 | 0 | 0 |
| dock, jetty or quay | 1 | 2 | 0 | 0 | 1 | 0 |
| faction banner or emblem | 0 | 0 | 0 | 2 | 0 | 0 |
| fence or barrier | 0 | 1 | 0 | 0 | 0 | 0 |
| hut, house or platform | 9 | 4 | 0 | 0 | 0 | 0 |
| kiln or oven | 3 | 4 | 0 | 0 | 0 | 0 |
| mine kit | 2 | 0 | 0 | 0 | 0 | 0 |
| other item | 14 | 3 | 1 | 0 | 0 | 0 |
| rack, net or clutter | 6 | 0 | 0 | 0 | 0 | 0 |
| salt works or farm | 1 | 1 | 0 | 0 | 0 | 0 |
| ship hull or wreck | 4 | 3 | 0 | 0 | 1 | 0 |
| shrine or pottery | 5 | 1 | 0 | 0 | 0 | 0 |
| tent or lean-to | 5 | 0 | 0 | 0 | 0 | 0 |
| total (111 rows) | 66 | 38 | 1 | 2 | 2 | 2 |
