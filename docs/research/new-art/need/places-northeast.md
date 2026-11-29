# Need trawl: places, northeast.json

Set: `newworld/sources/research/places/northeast.json` key `records`: 26 records (all covered). `NE` = northeast.json. Source holdings were judged from each record's notes.source; held pieces from have-get-make.md sections 1 to 4 and catalogue searches (`search query "<words>"`, named in each row). Standing held pieces: KotM Ree-An-Wo platforms, walkways, hide tents and hide fences (`ALPA*`), Seekhat Yol huts, Keeba Hollow huts, Near Loreisian shrine pieces, KotM `ALPABoat02/03/04`, Phitt's Velothi statics (`VLTTower01`, `ArgoniaPackVelothiTower01/03`), Dragonborn Redoran tomb kit, Baan Malur Dunmer pieces and `SOMRLanternPole`, Hearthfire stone/tanning pieces, Update.esm `HistRootHall*` kit.

| record | thing | quote (a few words) | where (file:line or field) | verdict | held piece or rewrite target | why (the hard requirement, or why it can go) |
|---|---|---|---|---|---|---|
| thorn | Ayleid-founded walled stone city | "walled city of Ayleid-founded stone" | NE thorn notes.look | HELD | source Thorn (Black Marsh North, 629 Dunmer/Imperial buildings); search "Velothi tower" found `VLTTower01` for accents | source already holds the city |
| thorn | saltrice paddies round the walls | "green saltrice paddies in every direction" | NE thorn notes.look, notes.source | HELD | Harvestables saltrice statics; saltrice planted in Arnesian Jungle (have-get-make 1) | plant, already grown near Thorn |
| thorn | Thorn Palace, Conclave of Riana, Conclave of the One, Temple shrine of Saint Roris, Vicecanons' hall | "Still to add: the Conclave of the One, the Temple shrine of Saint Roris" | NE thorn notes.look, notes.source | REWRITE | Dunmer/Imperial hall interiors from Baan Malur, Redoran hall pieces (Dragonborn tomb kit) | no distinct temple model needed; plain Dunmer/Imperial halls carry them, no quest depends on their shape |
| thorn | Hist tree on the field edge | "worship at a Hist tree on the field edge" | NE thorn notes.faith, notes.source | HELD | KotM Hist tree and roots (search "shrine root" found `HistRootHall4way`, `XanmeerRootStructure05`) | tree held |
| thorn | quay and boatman's boat | "a Dunmer boatman on the quay" | NE thorn gives boat-stop | HELD | KotM `ALPABoat02/03` per have-get-make 1; search "jetty pier dock" found Riften dock pieces `RTDockPier02` | travel stop; native boat held |
| thorn | ship interior | "one interior, a ship" | NE thorn notes.source | HELD | source's own ship interior | in source |
| fort-thornmoth | square grey stone fort, gatehouse | "Square grey stone walls and a gatehouse" | NE fort-thornmoth notes.look | HELD | Perilous Pass fort (Caves of Morrowind) with Baan Malur Dunmer/Imperial pieces | source is the fort |
| fort-thornmoth | Argonian reed-cord pennants | "Argonian reed-cord pennants in its place" | NE fort-thornmoth notes.look | REWRITE | held banner on a pole (search "pennant flag reed" found `CivilWarMapFlag01/02`, `CWMapFlagFortRed`; "banner pennant" found `MorrowindFightersGuildBanner`) | an emblem-free pennant stands in; no quest depends on the make |
| fort-thornmoth | toll bar across the road | "a toll bar across the road" | NE fort-thornmoth notes.look | REWRITE | stockade barrier / gate (search "gate bar barrier" found `ImpStableGate01`, `WRFenceStrGate01Door01`; "chain barrier toll" found `DLC2RRFence01`) | have-get-make 4 row 7: a composed barrier stands in |
| fort-thornmoth | jetty for the watch boat | "a jetty for the watch boat" | NE fort-thornmoth notes.look | HELD | KotM dock pieces; search "jetty pier dock" found `RTDockPier02`, `BYOHFishDock01` | docks held |
| fort-thornmoth | small Imperial shrine in the yard | "a small Imperial shrine in the yard" | NE fort-thornmoth notes.faith | HELD | vanilla Nine shrine statics (swap to Dibella per swaps.json if Nordic-looking); search "imperial shrine statue" | shrine held; swap table covers the Talos shrine |
| fort-thornmoth | Imperial banner gone | "Imperial banner gone" | NE fort-thornmoth notes.look | DROP | none | an absence |
| logging-camp-25-m63 | bunkhouse and drying sheds on pilings | "bunkhouse and plank-drying sheds on pilings" | NE logging-camp-25-m63 notes.look | HELD | Ree-An-Wo cypress platforms/walkways on posts (named in source note); search "plank shed" | held |
| logging-camp-25-m63 | log rafts moored | "log rafts moored along the water" | NE logging-camp-25-m63 notes.look | REWRITE | cypress cut logs `TreeCypressCutLog01` laid in water; search "log raft" found `TreeCypressCutLog01` (KotM) | no raft model (have-get-make 4 row 2); logs in a row read as a log raft; quest hook (raft lodged at Ovezza) needs only a boat-sized prop |
| logging-camp-25-m63 | saw-pit | "stumps and sawdust round a saw-pit" | NE logging-camp-25-m63 notes.look | HELD | `SawHorse01`, `SawHorseCuttingWood`; search "saw pit sawhorse" | held |
| logging-camp-25-m63 | grave-stakes among old hardwood | "grave-stakes stand among its roots" | NE logging-camp-25-m63 notes.hooks | HELD | HTBM `GraveStake3` (have-get-make 1) | held |
| logging-camp-25-m63 | smeared sap on oldest stump | "smear of sap ... onto the camp's oldest stump" | NE logging-camp-25-m63 notes.faith | HELD | cut stump from cypress debris kit `argonia/trees/cypressdebris` | held |
| outpost-23-m64 | cypress platform with hide tent, hide fences | "raised platform of cypress planks on posts with a hide tent" | NE outpost-23-m64 notes.look | HELD | Ree-An-Wo platforms and tents | named in source |
| outpost-23-m64 | lantern pole | "a lantern pole" | NE outpost-23-m64 notes.look | HELD | `SOMRLanternPole` (search "lantern pole post"; also `SOMRLanternPost`) | held; swaps.json lists the lamp post swap |
| outpost-23-m64 | stone-lined well | "a stone-lined well" | NE outpost-23-m64 notes.look | HELD | `SOMRWellAsh` Morrowind well (search "stone well"); ash variant would need the non-ash twin | a held well, mildly Nordic-ash; easy swap |
| outpost-23-m64 | heavy chain across the track | "a heavy chain across the track between two posts" | NE outpost-23-m64 notes.look | REWRITE | two posts plus a held fence rail/gate (search "chain barrier toll"; have-get-make 4 row 7) | no chain model; a barrier stands in |
| outpost-23-m64 | gatepost hollow with food gifts | "a hollow in the gatepost holds small gifts" | NE outpost-23-m64 notes.faith | DROP | none | cosmetic |
| guxal | reed-roofed stilt houses on platforms | "Reed-roofed stilt houses joined by rope bridges" | NE guxal notes.look | HELD | Ree-An-Wo platforms with Seekhat Yol thatched houses (named in source) | held |
| guxal | rope bridges | "joined by rope bridges" | NE guxal notes.look | REWRITE | Ree-An-Wo cypress walkways on posts; search "rope bridge" found only Riften canal bridges | no rope bridge held; walkways carry the link; no quest depends on it |
| guxal | drying and tanning racks | "drying racks" | NE guxal notes.look, gives tanning-rack | HELD | `WRHerbDryingRack01`, `FishRack02`, `CraftingTanningRackMarker` (search "drying rack") | held |
| guxal | dugouts on the mud | "dugouts on the mud" | NE guxal notes.look, gives fishing | REWRITE | KotM `ALPABoat02/03` river boats (search "dugout canoe" found only `SOMRGourdship` and ship rowboats; no canoe, have-get-make 4 row 2) | no canoe held; native boats are held and no quest needs a dugout |
| guxal | root hollow with egg clutch | "eggs are laid in a root hollow" | NE guxal notes.faith, hooks | HELD | KotM `ArgonianEggNest01` (search "egg clutch nest"); root kit `HistRootHall*` | egg quest object needs an egg nest: held |
| guxal | smoking fire | "the smoking fire" | NE guxal gives cooking-pot | HELD | vanilla campfire / cooking pot | ordinary |
| guxal | smuggler's raft hidden in reeds | "a smuggler's raft hidden in the reeds" | NE guxal notes.hooks | REWRITE | KotM `ALPABoat02` in reeds | no raft; native boat stands in; a hook only |
| kharraluhl | Dunmer-style stone houses, curved roof ribs, plaza, stair | "Dunmer-style stone houses with curved roof ribs" | NE kharraluhl notes.look | HELD | Sathil ruined Dunmer town source; Phitt's Velothi houses; search "Velothi house" found only Valenwood `01SVHouse` pieces, "Velothi tower" found `VLTTower01` | source is a ruined Dunmer town |
| kharraluhl | vine cover | "half buried in vine" | NE kharraluhl notes.look | HELD | moss/silt/algae weathered twins and vines (have-get-make 1) | held |
| kharraluhl | household shrine, ancestral tomb below | "the tomb as the household shrine" | NE kharraluhl notes.source | HELD | Sathil's ancestral tomb interior; Dragonborn Redoran tomb kit | in source |
| kharraluhl | carved ancestor mask | "wants a carved ancestor mask from the household shrine" | NE kharraluhl notes.hooks | REWRITE | an ordinary held mask or burial urn clutter (search "ancestor mask") as the quest item | quest item only; any held mask-like prop serves, not a hard requirement beyond being fetchable |
| kharraluhl | tripwire traps | "tripwire traps" | NE kharraluhl notes.source | HELD | vanilla trap kit | held |
| kharraluhl | Mephala shrine marks | "some shrine marks may remain" | NE kharraluhl notes.faith | DROP | none | "may"; not promised |
| ovezza | Velothi town streets, towers, stone quay | "Curved Dunmer stonework with root-split walls, a stone quay" | NE ovezza notes.look | HELD | Frossel (Dragonborn) ruined Dunmer town; `VLTTower01`; Redoran hall pieces | source |
| ovezza | tree through the market square | "tree growing through it" | NE ovezza notes.present | HELD | KotM cypress/jungle trees placed through ruin | placement only |
| ovezza | boats lying on the bottom | "the boats lying on the bottom" | NE ovezza notes.source | HELD | sunk wreck pieces from Ships and Boats of Tamriel statics and `ALPABoat02` placed low | held |
| ovezza | spider carved on the cellar door | "the spider carved on the cellar door" | NE ovezza notes.hooks | REWRITE | a held Velothi/Redoran door (search "carved spider door": none found); plain door with a placed spider-web or Mephala shrine statue | no carved-spider door; quest only needs a barred cellar door; cosmetic carving drops |
| ovezza | Ulen tomb ash pits, urns | "ash pits, burial urns" | NE ovezza notes.source | HELD | Raven Rock Ulen Ancestral Tomb (Dragonborn) | named in source |
| ovezza | ferryman's father's sunk boat with harpoon | "his father's boat ... harpoon still in it" | NE ovezza notes.hooks | HELD | wreck piece plus held harpoon-like spear | quest object; sunken boat held |
| tselan | square stone houses with reed roofs | "Square stone houses with reed roofs" | NE tselan notes.look | REWRITE | Baan Malur Dunmer stone with Ree-An-Wo reed roofs / Hearthfire stone; search "stone house", "reed roof hut" | no model exactly; stone box houses with reed-thatch roofs would need a combined piece; plain stone houses stand in |
| tselan | terraced vegetable plots | "terraced vegetable plots" | NE tselan notes.look | HELD | vanilla farm plots and Harvestables; terraces by land brush (search "terraced garden plot") | held |
| tselan | stone quay for barges, quarry | "a riverside quay for stone barges" | NE tselan notes.look | HELD | KotM docks, Hearthfire stone resource `BYOHMineStone01`; `ALPABoat04` barge | held |
| tselan | stone cairn in place of a tree | "a stone cairn takes the place of a tree" | NE tselan notes.faith | HELD | `DLC1RockPileM02` etc and `CasStoneBlock06` stacked (search "cairn stone pile") | held; the Stone-Sleepers' identity trait is met by a rock pile |
| tselan | sealed Velothi chamber under foundation | "sealed Velothi chamber" | NE tselan notes.source | HELD | Redeyn Ancestral Tomb Dunmer pieces (Baan Malur) | named in source |
| tsonac | terraced squared stone city, timber upper storeys | "Terraces of squared stone with timber upper storeys" | NE tsonac notes.look | REWRITE | source Windhelm's terraced rise with stone swapped for Dunmer/Hearthfire stone; no Argonian squared-stone house kit | Windhelm is Nordic stone; owner rule "keep what is nearly fine, prefer the Tropical version"; city layout holds, pieces swapped by place agent |
| tsonac | central mound with the sleeping Hist and ring of carved stone steps | "central mound with the Hist and a ring of carved stone steps" | NE tsonac notes.look, notes.source | HELD | KotM Hist tree and roots; stone steps from Hearthfire/vanilla stair pieces and land brush mound (search "shrine root") | quest-central (tree-minder, sleeping Hist) and the Hist is held; carved steps drop to plain steps |
| tsonac | carved stone goods, stone-carver shop | "a stone-carver's family shop" | NE tsonac gives trader-general | HELD | held statue/carving clutter and Hearthfire stone | stock only |
| tsonac | Windhelm Nordic carvings, Talos temple, Hall of the Dead | "Nordic carvings and its Talos temple ... are replaced" | NE tsonac notes.source | REWRITE | swaps.json: Talos shrine to Dibella; temple as lodging/hall interior | owner Nordic rule; easy swap |
| tsonac | raft at river quay | "a raft at the river quay" | NE tsonac gives boat-stop | HELD | KotM `ALPABoat02/03` | travel stop; boats held |
| outpost-12-m63 | hide tents on cypress platforms | "Hide tents on cypress platforms" | NE outpost-12-m63 notes.look | HELD | Ree-An-Wo | named |
| outpost-12-m63 | pelts stretched on frames | "pelts stretched on frames" | NE outpost-12-m63 notes.look, gives tanning-rack | HELD | `CraftingTanningRackMarker`, Hearthfire `TanningRack01` (search "pelt stretching frame") | held |
| outpost-12-m63 | lookout in a tall trunk | "a lookout in a tall trunk" | NE outpost-12-m63 notes.look | REWRITE | Ree-An-Wo platform on posts beside a GKB jungle tree (search "lookout platform tree" found only trees) | no tree-lookout piece; platform on posts beside a trunk reads the same |
| outpost-12-m63 | root shrine | "A small root shrine" | NE outpost-12-m63 notes.faith | HELD | Near Loreisian shrine pieces; `HistRootHall*` (search "shrine root") | named in source |
| kaochalit | mesa ruin, squared Velothi stone, central well, stair | "Squared Dunmer stone, curved roof ribs under vine, a central well" | NE kaochalit notes.look | HELD | Dunnashammipuri (Baan Malur) mesa ruin; Velothi stone `ArgoniaPackVelothiTower01`; `SOMRWellAsh` | source |
| kaochalit | lower halls, ash pits, urns, low mist | "ash pits, burial urns, bones, candles and low mist" | NE kaochalit notes.source | HELD | Temple Ancestral Tomb at Raven Rock (Dragonborn) | named |
| kaochalit | herbalist's outer tomb and alchemy bench | "a dead herbalist's bench" | NE kaochalit gives alchemy-lab | HELD | vanilla alchemy lab + tomb pieces | held |
| kaochalit | fungus cellars | "the cellars with their fungus" | NE kaochalit notes.source | HELD | Update.esm giant fungus (ThinMushroomTree) and cave fungus | held |
| kaochalit | Mephala shrine marks | "some shrine marks may stand" | NE kaochalit notes.faith | DROP | none | "may"; not promised |
| kaochalit | grandfather's chisel | "grandfather's chisel" | NE kaochalit notes.hooks | HELD | vanilla pickaxe/mason tool clutter | quest item, ordinary |
| balormaak | Dunmer stone houses with scalloped roofs, bell-tower stump | "scalloped roofs and a standing bell-tower stump" | NE balormaak notes.look | REWRITE | Cormaris ruin source's Dunmer/Imperial pieces and `VLTTower01` cut to a stump (search "bell tower", "Velothi tower") | no bell tower held; a tower stump from a held tower works; no quest needs a particular design |
| balormaak | Velothi bronze bell in fallen tower | "a Velothi bronze bell lies in the fallen tower" | NE balormaak notes.hooks | REWRITE | held bell clutter (search "bell": none matched; vanilla `Skyrim.esm` handbells or a Morrowind-style bell prop) | quest item; if no bell model exists it is a NEED; flagged `?` below |
| balormaak | bell (item for quest) | "a Velothi bronze bell" | NE balormaak notes.hooks | ? | searches "bell tower", "bell" showed no model | if no bell is held, a bell is a hard quest object (a Thorn smith pays for it, also Vorannuhl's silent bell): needs a check by look at `search sheet "bell"` |
| balormaak | child's carved egg-charm shell on cord | "a carved shell on a cord" | NE balormaak notes.hooks | REWRITE | held shell/clam clutter | small quest item; any held shell serves |
| balormaak | shells left at gate | "leave a shell at its gate" | NE balormaak notes.faith | HELD | held shell clutter | held |
| balormaak | silted cellars with water to the knee | "silted ones with placed water" | NE balormaak notes.source | HELD | silt twins (have-get-make 1) and placed water | held |
| velothi-ruin-23-m73 | fallen towers, high tower with silent bell | "the high tower with its silent bell" | NE velothi-ruin-23-m73 notes.source, hooks | ? | `VLTTower01` held for the tower; the bell: see balormaak | the bell is the Noota Nara hunters' quest object; same missing-bell question |
| velothi-ruin-23-m73 | deep halls Desecrated Ancestral Tomb | "Desecrated Ancestral Tomb ... sarcophagi and burial urns" | NE velothi-ruin-23-m73 notes.source | HELD | Caves of Morrowind Desecrated Ancestral Tomb | named |
| velothi-ruin-23-m73 | bronze key and vault door lock | "a key of Velothi bronze" | NE velothi-ruin-23-m73 notes.hooks | HELD | vanilla key base, lock on a door | quest item, record-level |
| velothi-ruin-23-m73 | fungus over the halls | "thick with fungus" | NE velothi-ruin-23-m73 notes.look | HELD | giant fungus kit | held |
| ayiin | squared stone walls under reed roofs | "squared stone walls under reed roofs" | NE ayiin notes.source | REWRITE | as Tselan: Baan Malur stone / Hearthfire stone plus reed roof | same as Tselan |
| ayiin | stone jetty | "a stone jetty" | NE ayiin notes.look | HELD | KotM/Riften dock pieces (search "jetty pier dock") | held |
| ayiin | cairn | "the cairn" | NE ayiin notes.source | HELD | rock piles (search "cairn stone pile") | held |
| ayiin | cart in the ford with locked chest | "a cart in the ford with its locked chest" | NE ayiin notes.source, hooks | HELD | vanilla cart (search "ox cart"); locked chest | held |
| ayiin | elder's hut interior | "elder's house is an interior from Seekhat Yol" | NE ayiin notes.source | HELD | Seekhat Yol elder's hut | named |
| cave-11-m71 | cave passage and nest gallery | "serves as the passage and the nest gallery" | NE cave-11-m71 notes.source | HELD | BlackMarsh 2,6 cave interior (56 cave pieces) | source |
| cave-11-m71 | bone heaps, feather-lined nests | "bone heaps and feathers at the mouth, nests on its ledges" | NE cave-11-m71 notes.look | HELD | `ArgonianEggNest01`, bone piles (search "bone pile" found `BoneHumanRibcageFullStatic`, `SOMRWhaleBones`), feather clutter (search "nest feathers") | held |
| cave-11-m71 | rockfall trap | "A rockfall trap guards the nest gallery" | NE cave-11-m71 notes.dangers | HELD | vanilla rockfall trap | held |
| cave-11-m71 | Stone-Sleeper eggs | "a clutch of Stone-Sleeper eggs" | NE cave-11-m71 notes.hooks | HELD | `ArgonianEggNest01` | quest object held |
| tribal-camp-12-m71 | hide tents, larger chief's tent | "a larger one for the chief" | NE tribal-camp-12-m71 notes.source | HELD | Ree-An-Wo hide tents | named |
| tribal-camp-12-m71 | feather-hung poles, bodies hung on poles | "feather-hung poles" | NE tribal-camp-12-m71 notes.look, hooks | REWRITE | held totem/stake poles (search "feather totem pole" found `HagravenDeadGoatPole01`, Falmer/Riekling totems, all non-Argonian; 00GV totem) | no feather pole; a bare pole with feather clutter stands in; Sarpa identity needs only winged people |
| tribal-camp-12-m71 | drying racks | "drying racks" | NE tribal-camp-12-m71 notes.look | HELD | search "drying rack" | held |
| tribal-camp-12-m71 | Hist of High-Flower shrine | "keep the Hist of High-Flower" | NE tribal-camp-12-m71 notes.faith | DROP | none | the tree is elsewhere; camp shows only feathers |
| tribal-camp-12-m71 | camp fire | "the camp fire" | NE tribal-camp-12-m71 notes.source | HELD | vanilla campfire | held |
| fort-chalkmoth | chalk-dusted grey Imperial stone fort | "Pale grey stone walls dusted white with chalk" | NE fort-chalkmoth notes.look | REWRITE | Fort Neugrad (Skyrim) pieces with a white-tinted material (our material twins; chalk dust is a colour) | colour only; rock twin machinery exists |
| fort-chalkmoth | reed-cord pennants | "reed-cord pennants" | NE fort-chalkmoth notes.source | REWRITE | as Fort Thornmoth | banner stand-in |
| fort-chalkmoth | prison with locked door, trapdoor and ladder | "A trapdoor in the yard ... a ladder" | NE fort-chalkmoth notes.hooks | HELD | Fort Neugrad prison interior; vanilla trapdoor | in source |
| fort-chalkmoth | chalk carts | "chalk cart" | NE fort-chalkmoth notes.hooks | HELD | vanilla cart (search "ox cart") | held |
| fort-chalkmoth | yard grindstone and armour workbench | "yard grindstone and workbench" | NE fort-chalkmoth gives | HELD | vanilla crafting furniture | held |
| noota-nara | mounds with reed roofs, huts | "A walled village of mounds and reed roofs" | NE noota-nara notes.look | HELD | Root Whisper Village huts (KotM) | source |
| noota-nara | timber and clay walls | "timber and clay walls built from its cypress palisade pieces" | NE noota-nara notes.source | HELD | KotM cypress palisade | named |
| noota-nara | village Hist tree | "village Hist tree built from its Hist roots and flowers" | NE noota-nara notes.source | HELD | KotM Hist roots | named |
| noota-nara | dragon-spear relic beside the tree | "A dragon-spear is displayed beside it as a relic" | NE noota-nara notes.faith | REWRITE | a held spear weapon on a vanilla weapon stand (search "dragon spear" found no dedicated model) | relic only; any spear on a rack reads as the relic; no quest takes it |
| noota-nara | single burned-black post at old gate | "a single burned-black post kept where the old gate stood" | NE noota-nara notes.look | REWRITE | scorched post from burnt dock pieces (`01burntdock`, found by "logs floating raft") | cosmetic, a held burnt post stands in |
| noota-nara | fire-hardened spear-tips, spear-smith forge | "the spear-smiths' forge" | NE noota-nara gives forge | HELD | Seekhat Yol smithy hut (anvil, workbench, forge) | named |
| noota-nara | clay pots and potters' houses | "Clay pots" | NE noota-nara notes.economy | HELD | KotM clay pots / `ovennew.nif` pottery oven | held |
| noota-nara | raft at village landing | "a raft at the village landing" | NE noota-nara gives boat-stop | HELD | KotM `ALPABoat02/03` | travel stop |
| noota-nara | Draggin Tail dragon head | "carried the head to Stros M'Kai" | NE noota-nara notes.history | DROP | none | legend, off-site; head is lost |
| hirecan | hide tents on slender cypress platforms | "Hide tents on cypress platforms raised on slender posts" | NE hirecan notes.look | HELD | Ree-An-Wo | named |
| hirecan | raft racks at the landing | "raft racks at the landing" | NE hirecan notes.look | REWRITE | KotM `ALPABoat02` on a dock beside a plank rack (search "raft rack" nothing) | no raft rack; boats on dock stand in; cosmetic |
| hirecan | painted shutters | "bright painted shutters" | NE hirecan notes.look | DROP | none | cosmetic detail (search "shutters" found only window clutter) |
| hirecan | reed-roofed mission-book house | "reed-roofed house where the mission books are kept" | NE hirecan notes.source | HELD | Keeba Hollow hut interiors | named |
| hirecan | mission books, spell tomes, skill book | "mission books" | NE hirecan gives | HELD | vanilla books, shelves | held |
| hirecan | bronze mission lamp on the river bottom | "bronze mission lamp" | NE hirecan notes.hooks | HELD | vanilla lamp/lantern clutter (search "lamp bronze") | quest item, an ordinary lamp |
| hirecan | chapel downriver | "a chapel downriver" | NE hirecan notes.hooks | REWRITE | the Maran mission is off-site; a held small Imperial ruin or Baan Malur shrine | not placed in the place; the lamp sits in the water, no chapel needed |
| oxayo | stone houses with reed roofs | "stone walls under reed roofs" | NE oxayo notes.source | REWRITE | as Tselan | same |
| oxayo | signal horn on a pole | "the signal horn on a pole" | NE oxayo notes.look | REWRITE | a held war horn on a post (search "horn" found `WindCallerHornPlacement`, `CIPHTBMHackwingHorn`; the latter is the HTBM Hackwing horn) | `CIPHTBMHackwingHorn` is a unique named item; a pole with a held horn clutter is a stand-in; quest hook is the horn blown, a sound |
| oxayo | cairn | "the cairn" | NE oxayo notes.source | HELD | rock pile | held |
| oxayo | quarry gate with Sarpa feathers | "bundle of Sarpa feathers tied to the quarry gate" | NE oxayo notes.hooks | HELD | vanilla gate and feather clutter | held |
| oxayo | grindstone | "grindstone" | NE oxayo gives | HELD | vanilla | held |
| mine-16-m69 | timbered entrance, spoil heaps, raw cut | "timbered entrance" | NE mine-16-m69 notes.look | HELD | MineScaffold/MineWoodbeam kit; Darkstone Mine (Nyhus) | held |
| mine-16-m69 | cairn of cut chips | "cairn of cut chips" | NE mine-16-m69 notes.faith | HELD | rock pile | held |
| mine-16-m69 | ox-cart track | "ox-cart track" | NE mine-16-m69 notes.look | HELD | vanilla cart (search "ox cart"), ground road | held |
| mine-16-m69 | webs in the older tunnel, spiders | "webs in the older tunnel" | NE mine-16-m69 notes.source | HELD | vanilla web kit | held |
| mine-16-m69 | stone deposit, smelter | "quarried stone deposit" | NE mine-16-m69 gives | HELD | Hearthfire `BYOHMineStone01` | held |
| mine-20-m70 | lime kiln with smoke | "a lime kiln and smoke above it" | NE mine-20-m70 notes.look | REWRITE | `00GV_CraftingOvenMarker` / `ovennew.nif` pottery oven or Haj-Uxith mud dome plus smoke (search "lime kiln" found only braziers and rubble) | no kiln held (as Arorha); an oven stands in; no quest depends on kiln shape |
| mine-20-m70 | white-scarred chalk pit, handprints | "Lime-white handprints mark the pit's inner wall" | NE mine-20-m70 notes.faith | DROP | none | decals; white tint on rock twin covers the pit; handprints cosmetic |
| mine-20-m70 | bricked Imperial storeroom | "bricked Imperial storeroom" | NE mine-20-m70 notes.source | HELD | Skyrim Imperial brick pieces (named in source) | held |
| mine-20-m70 | strongbox, steel tools | "an old strongbox" | NE mine-20-m70 gives | HELD | vanilla | held |
| mine-25-m68 | stacked square blocks by the entrance | "square blocks stacked beside a timbered entrance" | NE mine-25-m68 notes.look | HELD | `CasStoneBlock06`, `HelgenStoneBlock06`, `ImpStoneBlock04Velothi` (search "stacked stone blocks") | held |
| mine-25-m68 | cairn at gallery mouth, steep cart track, smashed cart | "A cart of dressed blocks ... smashed" | NE mine-25-m68 notes.faith, hooks | HELD | rock pile, vanilla cart, broken cart clutter | held |
| mine-25-m68 | sheer cut above the road | "sheer cut in the mesa's east flank" | NE mine-25-m68 notes.look | HELD | cliff by land brush and rock pieces | held |
| outpost-25-m71 | hide tents on platforms, trunk lookout, drying racks, goat pen | "a lookout in a trunk that faces the Velothi ruins" | NE outpost-25-m71 notes.look | REWRITE | Ree-An-Wo platforms for the lookout (as outpost-12-m63); fences for a goat pen | same lookout stand-in; others held |
| outpost-25-m71 | Hist shrine at settlement edge | "small shrine to the Hist" | NE outpost-25-m71 notes.faith | HELD | Near Loreisian shrine pieces | named |
| outpost-25-m71 | Velothi bronze ring | "a bronze ring that no family in Yuvexa has seen" | NE outpost-25-m71 notes.hooks | HELD | vanilla ring clutter | quest item |
| outpost-6-m65 | hide tents on platforms, drying racks, trunk lookout | "a lookout built in a trunk" | NE outpost-6-m65 notes.look | REWRITE | as outpost-12-m63 | same |
| outpost-6-m65 | Hist shrine at post edge | "small shrine to the Hist" | NE outpost-6-m65 notes.faith | HELD | Near Loreisian shrine pieces | named |
| outpost-6-m65 | snakes' den, bow | "the dead youth's bow" | NE outpost-6-m65 gives | HELD | vanilla bow | held |
| outpost-7-m69 | hide tents on platforms, reed and feather racks, trunk lookout | "drying racks of reed and feather" | NE outpost-7-m69 notes.look | REWRITE | as outpost-12-m63 (lookout); racks held | same |
| outpost-7-m69 | shrine at edge | "small shrine to the Hist" | NE outpost-7-m69 notes.faith | HELD | Near Loreisian shrine piece | named |
| outpost-7-m69 | cocooned scout with quiver | "cocooned Sarpa scout's quiver" | NE outpost-7-m69 gives | HELD | vanilla cocoon and web kit | held |

## Kinds

Totals, counted from the table: 132 rows = HELD 91, REWRITE 31, DROP 8, NEED 0, VIBE 0, `?` 2. The kind table below is approximate (ordinary held kinds are under-counted); the totals are exact.

Rows by thing-kind and verdict (H held, RW rewrite, D drop, N need, V vibe, ? unclear). 26 records, all with at least one row.

| kind | H | RW | D | N | V | ? |
|---|---|---|---|---|---|---|
| Argonian platform, tent, hut (Ree-An-Wo, Seekhat Yol, Keeba) | 12 | 0 | 0 | 0 | 0 | 0 |
| Velothi/Dunmer ruin, tomb, tower, halls | 17 | 3 | 0 | 0 | 0 | 0 |
| Hist tree, root shrine, cairn, egg nest | 11 | 0 | 0 | 0 | 0 | 0 |
| stone house with reed roof, terraced stone city | 0 | 5 | 0 | 0 | 0 | 0 |
| boat, raft, dugout, jetty, dock | 7 | 6 | 0 | 0 | 0 | 0 |
| banner, pennant, toll bar, chain, signal horn, lantern pole, well | 5 | 6 | 1 | 0 | 0 | 0 |
| tree lookout | 0 | 4 | 0 | 0 | 0 | 0 |
| bell, shell charm, ancestor mask, dragon-spear relic | 0 | 4 | 0 | 0 | 0 | 2 |
| lime kiln, rope bridge, feather pole, raft rack, carved door, burned post | 0 | 6 | 0 | 0 | 0 | 0 |
| drying rack, tanning rack, saw pit, stacked blocks, cart | 9 | 0 | 0 | 0 | 0 | 0 |
| cosmetic (shutters, handprints, shrine marks, legend head, gatepost hollow, Imperial banner gone) | 0 | 0 | 8 | 0 | 0 | 0 |

No NEED rows: nothing here lacks both a held piece and a rewrite that keeps the hard requirements. The two `?` rows (a Velothi bronze bell, for Balormaak's and Vorannuhl's quests) are the one open item: if `search sheet "bell"` shows no usable bell model, a bell becomes a NEED (small quest object) or a rewrite to a held handbell/chime clutter.
