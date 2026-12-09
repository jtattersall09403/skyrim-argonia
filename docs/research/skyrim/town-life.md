# Town life in Skyrim.esm: how Bethesda sets up a town's people (decision 0034)

Measured 2026-11-09 from Skyrim.esm with Update.esm's overrides (880,130 records, 713,023 placed refs). Towns: Riverwood
(TownRiverwoodFaction, 14 NPCs), Ivarstead (TownIvarsteadFaction, 10), Whiterun (TownWhiterunFaction). Spriggit `serialize`
of Skyrim.esm stops on Linux at the localized-string step, so a throw-away raw record reader was used (not kept). Every
figure names its record by editor id. Hours are game hours; `h8 dur12` = starts 8:00, lasts 12 h. Bethesda names a PACK
`<Who><What><start>x<hours>` (AlvorWork8x12). "Linked ref" is an XLKR with no keyword. Not decoded: PKDT flags, Papyrus bodies.

## 1. The shape of a day

PACK = PSDT (hour, minute, duration in minutes) + PKCU (template) + PLDT (location). A town NPC_ lists 3-6 PACKs in PKID.
Template mix (PACKs on town NPCs): Riverwood Sandbox 27, Eat 18, Sleep 14, SandboxWorking 6, Travel 6, Patrol 3.
Ivarstead Eat 19, Sleep 9, Sandbox 5, SandboxMultiLocation 4, SandboxWorking 2. Whiterun Sandbox 118, Sleep 51, Eat 22,
Travel 18, Patrol 15, Sit 10, SitTarget 4. Also seen once or twice: SandboxAndKeepEyeOn, CarryAndDropItem, Activate,
ActivateSpecialFurniture, UseIdleMarker, ForceGreet.
- Sleep starts: Riverwood 0:00 x9, 22:00 x3, 23:00, 2:00; lasts 5-9 h (mode 7). Ivarstead 0:00 x7, 4:00 (Narfi), 22:00
  (BassianusAxius); lasts 4-8 h (mode 5-6). Whiterun 0:00 x17, 22:00 x7, 20:00-21:00 x5; 8 h x26 (DefaultSleepEditorLoc24x8).
- Eat is always 60 min. Riverwood starts 6 (x6), 7, 12, 18, 20 (x4). Ivarstead 4-6 (breakfast), 11-13, 15-18 (dinner), 20.
- Sleep location: either `NearEditorLoc r500/r2000` (DefaultSleepEditorLoc22x7 r2000, AlvorSleepPackage r500), or `InCell`
  home (GerdurSleepHome22x9, FaendalSleepHome23x5), or `NearRef <the owned bed> r0` (all nine Ivarstead sleepers,
  e.g. IvarsteadBotiSleepPackage on bed 0658AD CommonBed01L). Eat: `NearEditorLoc r500` (DefaultEatEditorLoc6x1), `InCell` home
  (IvarsteadBotiEatBreakfastPackage), or a table XMarker r100-512 (IvarsteadGwilinEatDinnerPackage r100, EmbryEat7x1 r512).
- Work/wander location: `NearRef <XMarker or XMarkerHeading> r128-800` (AlvorWork8x12 r600, HildeLoiter8x12 r128,
  EmbryLoiter8x9 r700); multi-spot work uses SandboxMultiLocation / SandboxWorkingMultiLocation with 3-4 XMarkers r200-800
  plus empty NearEditorLoc r0 slots (GerdurWorkPackage7x12, IvarsteadBotiFarmingPackage r200). Default fallback with no hours:
  DefaultSandboxEditorLocation512 (NearEditorLoc r512), DefaultSandboxHomeowner (r1500).
- Per role (editor ids):
  - Smith Alvor: Sleep 0 dur6 (AlvorSleepPackage); AlvorWork8x12 SandboxWorking at forge marker 02C308; Eat 20 dur1
    (AlvorSigridDortheEat20x1); AlvorTavernPackage21x2 Sandbox at the inn marker 08AFC4 r768.
  - Merchant Lucan (LucanValerius): LucanSleep0x6 in shop cell; LucanBreakfast6x1; LucanValeriusTraderServices7x13
    (SandboxAndKeepEyeOn at 0801F9 r128, 7-20); LucanRiverwoodEatInn20x4 (Eat at a bench r500). Belethor: 8-20
    WhiterunBelethorGeneralGoodsSellPackage (SandboxAndKeepEyeOn); 20 dur4 WhiterunBelethorPatrolCityPackage (Patrol).
  - Innkeepers: Orgnar has one PACK, OrgnarWorkInn0x24 (SandboxWorking, 24 h, marker 0BD056 r256) and no Sleep. Hulda one
    (WhiterunInnkeeperPackage Sandbox r100). Wilhelm one (SitTarget at IvarsteadInnkeeperMarker). Lynly sleeps 0 dur5, else Sit
    at CounterBarLeanMarker or SandboxAndKeepEyeOn InCell the inn (barmaid).
  - Farmers (Ivarstead Boti, Fastred, Jofthor): sleep 0 (6-8 h), meals 6 / 11 / 15 in the farm cell, farming default pack
    (no hours) SandboxMultiLocation. Boti housework 16 dur7; Jofthor drinks at the inn 18 dur4 (IvarsteadJofthorDrinkInnPackage).
  - Residents: Hilde loiters 8 dur12, eats 18, sleeps 22 dur7. Citizens Gwilin / Temba visit the inn 17 dur7 / 20 dur4.
    Narfi (beggar): sleeps bedroll 4 dur5, eats 10 and 20, wanders 4 markers r128-256.
  - Lumberjack Hod: sleep 0 dur8, eat 6, sawmill 8 dur11 (HodSawmillSawLog8x11 Activate lever, ...LoadLog ActivateSpecialFurniture,
    ...Sandbox), inn 19 dur3 (SandboxMultiLocation, 2 inn markers). Child Frodnar: play 7 dur12, eat 6, sleep 0 dur8.
  - Priest Heimskr: shrine 5 dur15 (Travel to PrayerIdleMarker), home 20 dur4. Trainer Amren: sit and repair 8 dur3, home 19
    dur4, tavern 23 dur3. Smith Adrianne: forge 6 dur11, home 17 dur3, city walk 20 dur4.
- Gaps between PACKs (Alvor 23-0 and 6-8) fall to the last or default package: engine behaviour not measured.

## 2. Guards and patrols (Whiterun only; Riverwood and Ivarstead have none)

- No NPC of TownRiverwoodFaction or TownIvarsteadFaction is in a guard faction. Their crimes go to the hold's CrimeFaction.
- Whiterun guard NPC_ (GuardWhiterunSonsPatrolDayExterior) is templated on GuardWhiterunSonsTemplate (-> LvlGuardSons). Factions:
  CrimeFactionSons, CrimeFactionWhiterun, CWSonsFaction, GuardFactionWhiterun, IsGuardFaction, GuardDialogueFaction, TownWhiterunFaction.
- Two shifts of 12 h, each with its own sleep PACK in cell WhiterunGuardHouse (4 beds, owner GuardFactionWhiterun):
  day = GuardWhiterunPatrolExteriorDayA (Patrol, 9:30 dur12) + GuardWhiterunDaySleepGuardTowerA (Sleep 21:30 dur12);
  night = GuardWhiterunPatrolNightPatrol (Patrol 21:00 dur12) + GuardWhiterunNightSleepGuardTower (Sleep 9:00 dur12).
- Patrol PACK target is the placed ref's own linked ref (PTDA type 3 = linked ref). The ref links to a PatrolIdleMarker that links to the next
  (a chain): marker 02C934 chain 21 markers, 02C935 chain 8 (XPRD wait 6 s, then 0), 0370A3 chain 6, 0370C7 chain 12.
  Placed groups per shift: PatrolDay1/2 (2 guards each), PatrolNight1/2 (2 each), PostDay2/PostNight1/2 (single XMarkerHeading).
- Fixed posts: GuardWhiterunSonsGate x2 (WhiterunGateGuardTravel, linked XMarkerHeading), GuardWhiterunSonsDragonsreach x6
  (linked XMarkerHeading or SoldierWallIdle), PorchPatrol x2 (two links), watchtower patrol x3 (WhiterunWatchtowerExterior), jail x3
  (WhiterunDragonsreachBasement, markers PatrolIdleMarker / NobleChair02R). Total 39 ACHR for the Sons side, a parallel set for the Imperial
  side (civil war swaps them). Hold-outer guards: farms (PelagiaFarmExterior) link CWLinkGuardContested1 for the contested-hold PACK.
- Guard AIDT: aggression 0, confidence 2, energy 50, responsibility 3 (GuardWhiterunSonsPatrolDayExterior).

## 3. Merchants

A vendor is a FACT `Services<Town><Shop>` with: VEND (FLST of keywords), VENC (ref of the vendor chest), VENV (start hour, end hour, radius,
flags) and PLVD (the shop area). Seller NPCs hold the Services faction, JobMerchantFaction, a Job<Trade>Faction, the town and crime factions.
| Vendor faction | VEND list (keywords) | hours | area (PLVD) | chest (CONT) owner |
|---|---|---|---|---|
| ServicesRiverwoodAlvor | VendorItemsBlacksmith (6) | 0-24 r256 | NearRef 02C308 forge marker | MerchantRiverwoodAlvorBlacksmithChest, persistent exterior ref; RiverwoodAlvorsHouseFaction |
| ServicesRiverwoodRiverwoodTrader | VendorItemsMiscLucan (3) | 7-20 r0 | InCell RiverwoodRiverwoodTrader | MerchantRiverwoodTraderChest in shop; RiverwoodRiverwoodTraderFaction |
| ServicesRiverwoodSleepingGiantInn | VendorItemsInnkeeperOrgnar (3) | 0-23 r256 | InCell the inn | MerchantRiverwoodSleepingGiantChest; RiverwoodSleepingGiantInnFaction |
| ServicesIvarsteadVilemyrInn | VendorItemsInnkeeper (2) | 0-24 r0 | InCell the inn | MerchantIvarsteadVilemyrInnChest; the Services faction itself |
| ServicesWhiterunBelethorsGoods | VendorItemsMisc (2) | 8-20 r0 | InCell shop | MerchantWhiterunBelethorsGoodsChest; no owner |
| ServicesWhiterunArcadiasCauldtron | VendorItemsApothecary (7) | 8-20 | InCell shop | ...ArcadiasCauldronChest; WhiterunArcadiasCauldronFaction |
| ServicesWhiterunWarmaidens / ...Forge | VendorItemsBlacksmith (6) | 8-20 / 6-20 r600 | InCell / tanning rack marker | MerchantWhiterunWarmaidensBlacksmithChest |
| ServicesWhiterunEorlund | VendorItemsBlacksmith (6) | 0-23 r700 | skyforge ref | MerchantWhiterunEorlundChest (shared exterior cell) |
- VENV byte 9 = 1 on the two general-goods vendors (Lucan, Belethor): they buy and sell everything except their list.
- Stock lists (FLST): VendorItemsBlacksmith = AnimalHide, Arrow, Weapon, OreIngot, Tool, Armor; VendorItemsInnkeeper = FoodRaw, Food;
  VendorItemsMisc = VendorNoSale, Key. Gold in the chest is a LVLI: VendorGoldInn 100, VendorGoldMisc 750, VendorGoldBlacksmith 1000.
- Chest contents are mostly levelled lists (LItem..., VendorBlacksmithEnchWeaponsLevel20): our chests must be fixed lists (0035).
  Chest sizes: Alvor 22 entries, Lucan 26, Orgnar 12, Ivarstead inn 4 (SaltPile, VendorGoldInn, LItemInnRuralDrink x7, LItemFoodInnCommon x10).
- Ownership in the shop cell (RiverwoodRiverwoodTrader): goods (ALCH 28, WEAP 5, AMMO 3, MISC 2, ARMO 1) owned by the Services faction
  (taking = theft); CONT x4 and DOOR x2 by RiverwoodRiverwoodTraderFaction; the person's own CONT / FURN by LucanValerius.

## 4. Beds and houses

- Bed refs (FURN CommonBed01, 01L, 01R, Bedroll01, NobleBedSingle01) carry XOWN: a person (single occupant), a one-person faction
  (IvarsteadTembaFaction, IvarsteadKlimmekFaction), or the house faction (RiverwoodAlvorsHouseFaction etc.). CommonBedDouble01 and
  NobleBedDouble01 have 2 FNPR sleep markers; the rest 1.
- Riverwood: Alvor's House 3 spots (CommonBed01R + CommonBedDouble01, both house faction) for Alvor, Sigrid, Dorthe; Gerdur's 3 (double + 01L)
  for Gerdur, Hod, Frodnar; Faendal 1; Sven's House 2 (owners Sven, Hilde); Trader 2 (Camilla faction, LucanValerius); inn 3 (2 owned by
  RiverwoodSleepingGiantInnFaction, NobleBedSingle01 owned by Delphine; Embry sleeps in the inn).
- Ivarstead: farm 3 (owners Fastred, Boti, Jofthor); Klimmek's House 2 (BassianusAxius, IvarsteadKlimmekFaction); inn 5 (Gwilin, Lynly, IvarsteadTembaFaction,
  IvarsteadVilemyrInnFaction CommonBed01L, Bedroll01L); Narfi's Bedroll01 outdoors. Whiterun: 54 sleepers with a Sleep PACK, house beds 1-6 per house (WhiterunHouseBattleBorn 6).
- Spots versus sleepers (a double counts 2): Riverwood 14 spots, 13 NPCs with a Sleep PACK (Orgnar none): 1 spare. Ivarstead 11 spots, 9 sleepers
  (Wilhelm none): 2 spare, both inn-faction beds (the rentable ones).
- House doors are owned by the house faction (RiverwoodAlvorsHouse DOOR), idle markers inside by the person (4 IDLM owned by Sigrid).

## 5. Crime factions

- Every Riverwood NPC is in CrimeFactionWhiterun, every Ivarstead NPC in CrimeFactionRift (165 and 193 members), plus the town faction and a house faction.
  TownRiverwoodFaction / TownWhiterunFaction / GuardFactionWhiterun carry only DATA 0x8000 (can be owner); no crime fields.
- CrimeFactionWhiterun: DATA 0x9040 (track crime, gold defaults, can be owner); JAIL PrisonMarker 0267E5, WAIT XMarkerHeading 0267E6 (both in cell 0001A270);
  STOL EvidenceChestStolenGoods 09DC64 and PLCN EvidenceChestPlayerInventory 0267E8 (WhiterunDragonsreachBasement); JOUT BeggarOutfit; CRGR CrimeFactionsList (FLST).
  CRVA: arrest yes, attack on sight yes, murder 1000, assault 40, trespass 5, pickpocket 25, steal x0.5, escape 100, werewolf 1000. XNAM: PlayerWerewolfFaction, VampirePCFaction.
- CrimeFactionRift: same CRVA; JAIL = WAIT = PrisonMarker 03EF58 (Riften), STOL 0A9069 and PLCN 0A8F33 in RiftenJail01. The two small towns have no jail of their own.

## 6. Innkeepers, trainers, carriages, shrines

- Rent: innkeepers hold JobRentRoomFaction (rank 255) with JobInnkeeperFaction (Orgnar, Lynly, Wilhelm, Saadia). RentRoomTopic (DIAL 0009CC92, quest DialogueGeneric)
  INFO 0009CC94 needs the speaker in JobRentRoomFaction and Gold001; cost GLOB RoomCost = 10; fragment TIF__0009CC94 sets the rental (compiled Papyrus: how the rented
  bed is assigned is not measured). Beds to rent are the inn-faction-owned ones (section 4). Delphine has her own DelphineRentRoomBranch.
- Trainers: the class record teaches one skill to a maximum level (CLAS DATA): TrainerMarksmanJourneyman (Faendal) Archery 50; TrainerOneHandedJourneyman (Amren)
  OneHanded 50; TrainerAlchemyExpert (Arcadia) Alchemy 75; TrainerSmithingMaster (Eorlund) Smithing 90; TrainerRestorationMaster (Danica) Restoration 90.
  Plus JobTrainerFaction and Job Trainer<Skill>Faction. GMST fTrainingMultCost 10, iTrainingExpertCost 3, iTrainingMasterCost 5.
- Carriage (Skyrim.esm has no boats; Solstheim ferries are in Dragonborn.esm: not measured): NPC_ CarriageDriverWhiterun (CarriageSystemFaction + the hold crime
  faction) with two PACKs, CartDriverOnCart (SitTarget) and CartDriverOnCartForcegreet (ForceGreetFromSitting, r325). ACHR 013698 links: no-keyword -> CartFurnitureDriver
  1070F1, LinkCarriageSeat -> CartFurniturePassenger 1070F0, LinkCarriageHorse -> HorseForCarriageNew 09B7A9. Quest DialogueCarriageSystem (script CarriageSystemScript) holds
  one driver property per town and one stop per destination; fares are GLOB CarriageCost 20 and CarriageCostSmall 50.
- Shrines: ACTI ShrineofAkatosh, ...ofTalos, ...ofKynareth etc. carry TempleBlessingScript (TempleBlessing = SPEL AltarAkatoshSpell / AltarTalosSpell ..., BlessingMessage,
  AltarRemoveMsg). Placed only inside temples: WhiterunTempleofKynareth 1, WhiterunHalloftheDead 2, Solitude 18. None in Riverwood or Ivarstead.

## 7. Indoors and outdoors (measured 2026-11-30)

Read from Skyrim.esm, Update.esm (overrides win) and King of the Murkmire.esp by a streaming scan of CELL, REFR,
ACHR, NPC_, PACK, FACT, LCTN, FLST and CLAS. A cell belongs to a settlement when its location (`XLCN`) has the
settlement's location among its parents; an outdoor persistent ref by the cell at its coordinates. A service is
indoors when its shop area (`PLVD`) is an interior cell, or its chest or shop-area ref stands in one; a trainer
(class `Trainer*`) and a carriage driver by where they spend the day. A named person is a Unique NPC with a name,
guards and animals left out; each hour takes the first package in list order whose schedule covers it, placed
indoors by its cell, its reference's cell, its linked reference's cell, or the person's placement. Day is 8 to 20.
A building is an interior reached by a load door from outdoors, with the rooms behind it.
Limits: package conditions are ignored, schedule gaps (2 to 4%) count as no package, sandbox hours "near the editor
location" follow the placement, and King of the Murkmire's villages carry few Unique people (thin figures).

Services (counts of services, not people):

| Kind of place | Settlements | Trade in / out | Trainers in / out | Carriage out | Indoors |
|---|---|---|---|---|---|
| Skyrim cities | 5 | 69 / 22 | 22 / 4 | 5 | 91 of 122 = 75% |
| Skyrim towns | 11 | 19 / 5 (2 unknown) | 3 / 3 | 0 | 22 of 30 = 73% |
| Orc strongholds | 4 | 1 / 6 | 2 / 2 | 0 | 3 of 11 = 27% |
| Inns (Old Hroldan, Nightgate) | 2 | 2 / 0 | 0 | 0 | 100% |
| Lilmoth (King of the Murkmire's city) | 1 | 9 / 3 | 1 / 0 | 0 | 10 of 13 = 77% |
| Alten Meerhleel (its town) | 1 | 3 / 0 | 0 / 1 | 0 | 3 of 4 |
| Its villages | 10 | 3 / 0 | 0 | 0 | 3 of 3 (three services in ten villages) |

The outdoor services are the forge, the stall and the driver: Whiterun's Skyforge and Adrianne's forge, Carlotta's,
Anoriath's and Fralia's stalls, Bjorlam's carriage; Riverwood's smith works at an outdoor forge while its trader, inn
and trainer are indoors.

Named people's hours:

| Kind of place | Named | Day indoors | Day outdoors | 24 h indoors | Work hours indoors | Idle hours indoors |
|---|---|---|---|---|---|---|
| Skyrim cities | 367 | 73% | 25% | 78% | 72% | 78% |
| Skyrim towns | 156 | 63% | 33% | 70% | 75% | 62% |
| Orc strongholds | 38 | 64% | 34% | 75% | 100% | 45% |
| Inns | 7 | 77% | 8% | 79% | 100% | 87% |
| Lilmoth | 113 | 75% | 23% | 81% | 96% | 76% |
| Alten Meerhleel | 6 | 42% | 53% | 60% | n/a | 42% |
| Its villages | 48 | 40% | 58% | 56% | 82% | 35% |

Eating and sleeping are indoors throughout Skyrim. A named person spends a quarter (cities) to a third (towns) of the
day outdoors: walking, patrolling, idling, at the forge or the stall.

Buildings with a reason to enter:

| Kind | Buildings | With a service | With a named person (home or work) | With neither |
|---|---|---|---|---|
| Skyrim cities | 128 | 66 (52%) | 110 (86%) | 3 (2%) |
| Skyrim towns | 69 | 27 (39%) | 61 (88%) | 0 |
| Orc strongholds | 10 | 4 (40%) | 7 (70%) | 0 |
| Lilmoth | 43 | 14 (33%) | 42 (98%) | 0 |
| Its villages | 30 | 3 (10%) | 22 (73%) | 1 |

## 8. Hostiles and hidden places round a friendly settlement (measured 2026-11-30)

Read from the same plugins, outdoor refs of Tamriel and of King of the Murkmire's world. A settlement is a location
whose keywords say city, town, settlement (villages, mines and mills), farm or lumber mill, Orc stronghold, inn or
military camp; its **edge points** are its outdoor non-hostile actors and its outdoor load doors (the people and the
ways into its buildings), initially disabled refs left out. A **hostile actor** is an outdoor actor whose base (or
the levelled list's majority, through templates) is in a hostile faction (bandit, Forsworn, necromancer, vampire,
warlock, draugr, Falmer, Dwarven automaton, hagraven, predator, bear, sabre cat, skeever, slaughterfish, spider,
spriggan, troll, wolf, chaurus, ice wraith, wisp, dragon, creature, horker) with aggression of aggressive or more,
prey and farm animals and placed corpses left out. A **den** is a location keyed bandit camp, animal den, dragon lair,
draugr crypt, Forsworn camp, hagraven nest, vampire or warlock lair, Falmer hive, spriggan grove, Dwarven ruin or
hideout, at its map marker. Distances are in plan, from the hostile to the nearest edge point (70 units to the
metre). **In sight** is terrain only: the eye 110 units over the land at both ends, the land sampled every 96 units
along the line, blocked where it rises 20 units over the line; for a hostile within 150 m of an edge point, any edge
point within 150 m of it seeing it counts. Limits: buildings, walls, rocks and trees are not in the line, so in sight
over-counts (a city's walls hide what this calls seen); patrols and quest-enabled hostiles are counted where placed.

Nearest land hostile to the edge (slaughterfish in water and quest ambushes listed apart):

| Kind | Settlements | Minimum | 10th percentile | Median | Nearest in sight | Within 100 m (in sight) |
|---|---|---|---|---|---|---|
| Cities | 5 | 4 m (a quest ambush at Riften) | 4 m | 132 m | 3 of 5 (no walls in the line) | 21 (21) |
| Towns | 10 | 72 m | 75 m | 128 m | 2 of 10 | 13 (4) |
| Farms and lumber mills | 13 | 67 m | 87 m | 150 m | 2 of 13 | 3 (0) |
| Villages, mines and mills | 12 | 8 m (Kolskeggr, held by Forsworn at the start) | 69 m | 149 m | 2 of 12 | 6 (3) |
| Orc strongholds | 4 | 119 m | 119 m | 173 m | 0 of 4 | 0 |
| Military camps | 16 | 4 m (a wisp mother) | 67 m | 119 m | 5 of 16 | 14 (8) |
| King of the Murkmire villages | 3 | 52 m | 52 m | 80 m | 2 of 3 | 3 (3) |
| Lilmoth | 1 | 101 m (a crocodile in the water) | | | in sight | 0 |

Hostiles in water stand nearer: slaughterfish 32 to 128 m from farms (Salvius 32 m, Dragon Bridge 46 to 53 m), King
of the Murkmire's crocodiles 52 m from Seekhat Yol and 101 m from Lilmoth, always in open water off the shore people
use. No hostile stands on a dock, a landing or a work spot of a friendly place.

Nearest den (its map marker) to the edge: towns 68 m minimum, 69 m at the 10th percentile, 159 m median (in sight
2 of 10); farms 153, 156, 219 m (6 of 13); villages 11 m (Soljund's Sinkhole, the mine is the den), 134, 163 m;
strongholds 120, 120, 192 m (1 of 4); King of the Murkmire's settlements 314 to 994 m. A den by a
town is a cave or a crypt whose hostiles are inside: Riverwood to Embershard Mine 205 m, out of sight; Ivarstead to
Pinepeak Cavern 69 m and Morthal to Movarth's Lair 79 m, both in sight of the land but only their entrances are
outdoors. What a den hides stands inside it, never by the town.

## 9. How deep and how high a placed thing stands (measured 2026-11-30)

Tamriel's outdoor refs against the land under their origin (the load order's VHGT, bilinear), initially disabled
left out. Containers: 1,802, 99% within 0.6 m under the land; 6 deeper than 2 m, all but one a merchant's chest the
player never sees (Rustleif's 8.8 m, Heljarchen's 6.0 m, Filnjar's 4.6 m, Alvor's 2.4 m, Largashbur's 2.3 m), and one
sack at 54.6 m, the only thing deeper than 10 m. Actors: 4,350, 99% within 0.4 m; 21 deeper than 2 m. Furniture:
3,115, 2 deeper than 2 m. Doors 496, books 237, armour 257, potions 826: none deeper than 2 m beyond a handful of load
doors set into hillsides. A thing high over the land stands on a rock, a bridge or a building; the land alone cannot
tell a floater, so a thing above the ground is judged against the solid pieces under it.
Merchant chests (editor id `Merchant*`), units under: outdoors 11, at 60, 73, 77, 80, 130, 138, 164, 171, 320, 423
and 616 under the land (median 138); indoors 80, against the median height of their room's furniture (a rough
floor), 85 at the 10th percentile, 160 median, deepest 1,027 (15 m). The jails' chests stand in their rooms: every
hold's `EvidenceChestStolenGoods` and `EvidenceChestPlayerInventory` beside each other in the jail (Dawnstar,
Falkreath, Morthal barracks; Riften, Solitude jails; Dragonsreach's basement; Windhelm's Bloodworks; Cidhna Mine), on
the floor, within reach of a player who breaks out. None is hidden. Cellars, mines and caves
are interiors, measured against their own floors.

## 10. Where people are in the late evening (measured 2026-12-01)

The question: how many of a settlement's people spend the evening at its inn, how full that leaves the inn, and where
the others are, by kind and size of place.

**Method.** `ArgoniaPlacesBuild evenings <Data dir> <out.json> Skyrim.esm Update.esm Dawnguard.esm HearthFires.esm
Dragonborn.esm` (tools/ArgoniaPlaces/Build/Evenings.cs), read through Mutagen. A settlement is a location keyed city,
town, Orc stronghold, farm or lumber mill, or settlement, nearest ancestor first. Its people are the named adults
placed in it: a Unique NPC with a name, not a child, a guard, a soldier, an animal, a creature or an undead, its
placed reference not initially disabled (517 in all). A cell's references are read from every plugin's version of
it, the latest version of each winning (an override such as Update.esm carries only the references it changes). For
each person, at 18:30, 19:30, 20:30, 21:30, 22:30 and 23:30, the first package of their list whose schedule covers
the time is read, and the cell it stands in kept. An inn's **own people** (who sleep in it or are placed in it: its
keeper, staff, bard, lodgers, hirelings, the Thieves Guild in the Ragged Flagon) are counted apart from its
**residents** (everyone else). An inn's room is counted from its own pieces: seats (one per chair or stool, two per
bench), idle markers (a standing spot each), beds, and the floor its walking mesh covers.

**Limits.** Package conditions are not evaluated (5 of the 59 inn visits at 21:30 run on a condition); the 92
packages that name a day of the week are skipped, so this is an ordinary evening.

| Settlement | Residents | Inn's own people | Residents at the inn 18:30 / 19:30 / 20:30 / 21:30 / 22:30 / 23:30 | Share at 21:30 | Inn: seats, standing spots, floor |
|---|---|---|---|---|---|
| Whiterun | 47 | 9 | 3 / 6 / 8 / 8 / 9 / 9 (7 Bannered Mare, 1 Drunken Huntsman) | 17% | Bannered Mare 28 seats, 12 spots, 325 m² |
| Solitude | 56 | 6 | 2 / 2 / 6 / 6 / 5 / 5 | 11% | Winking Skeever 34, 5, 466 m² |
| Riften | 58 | 14 | 1 / 3 / 8 / 8 / 7 / 7 | 14% | Bee and Barb 26, 4, 380 m² |
| Windhelm | 40 | 11 | 8 / 8 / 10 / 9 / 7 / 7 (5 Candlehearth, 4 Cornerclub) | 23% | Candlehearth 16, 5, 371 m²; Cornerclub 14, 5, 288 m² |
| Markarth | 53 | 7 | 2 / 5 / 7 / 7 / 5 / 2 | 13% | Silver-Blood 22, 17, 462 m² |
| Raven Rock | 17 | 4 | 5 / 5 / 9 / 7 / 5 / 5 | 41% | Retching Netch 32, 0, 662 m² |
| Dawnstar | 22 | 4 | 0 / 0 / 3 / 3 / 3 / 3 | 14% | Windpeak 17, 5, 248 m² |
| Falkreath | 15 | 3 | 4 / 5 / 4 / 4 / 4 / 3 | 27% | Dead Man's Drink 21, 4, 244 m² |
| Riverwood | 9 | 3 | 2 / 3 / 4 / 5 / 3 / 2 | 56% | Sleeping Giant 29, 6, 299 m² |
| Rorikstead | 5 | 2 | 1 / 2 / 3 / 2 / 1 / 0 | 40% | Frostfruit 18, 3, 245 m² |

**What it says.**

- An inn takes 2 to 9 residents at its busiest hour, whatever the size of the place: the five cities 6 to 9 each
  (38 of 254 residents at 21:30, **15%**), the three towns 3 to 7 (14 of 54, **26%**), the two villages 2 to 5 (7
  of 14, **50%**). The share falls with size because the inn does not grow with the town.
- No inn is ever full. With its own people, the busiest is the Bannered Mare at 11 people on 28 seats and 12
  standing spots; the Retching Netch 11 on 32 seats; the rest 4 to 13 on 21 to 39. Every inn at its busiest holds
  under half of its seats and standing spots.
- The visit is two to four hours, most arriving 19:30 to 20:30 and leaving 22:30 to 23:30.
- The others: Lilmoth (King of the Murkmire's Argonian city, 82 adults) spends the evening 42% at home, 14% at
  another household's home, 11% outdoors, 23% at its taverns. Skyrim's towns with an inn 33% home, 3% visiting, 13%
  outdoors. A place with no inn: villages, mines and mills about two thirds at home and a third outdoors (7
  settlements, 21 adults), farms and lumber mills 65% and 35% (16 settlements, 26 adults).

**The earlier measure (2026-11-30) and why it said "a third".** It gave cities 21% and towns 39% of person-times at
the inn, and the drafter sent that share of a place's adults to its one inn. Three faults: it counted each inn's own
people (keepers, bards, lodgers, hirelings, the Thieves Guild living in the Ragged Flagon) as evening guests; it read
each cell from its latest plugin only, so cells Update.esm or a DLC overrides lost their master's references (Solitude
and Dawnstar read with nobody going to the inn); and nothing capped the guests at what the inn holds, so a share
measured on a village of nine was applied to a city of a hundred. Helstrom (a city of 110) sent 30 people to a lodge
with 13 seats.

**The drafter's rule** (`tools/places/draft/people.py`: `INN_GUESTS`, `venue_holds`, `venue_cap`, `EVENING_REST`,
`EVENING_NO_VENUE`): a venue's guests are the kind's share of the adults (city 15%, town 26%, village and the rest
50%), never more than half of what the venue holds (its seats and standing spots, counted from its own pieces round
its way in) less its own people; the rest go home, to another household or outdoors by the kind's split (a city by
Lilmoth's); a place with no venue sends nobody to one. `draft check` and the `people` stage fail a venue that has more
people at any hour than it has seats and standing spots.

## Rules our drafter follows

1. Every named townsperson gets 3-6 PACKs on templates, named `<Who><What><start>x<hours>`, ordered eat, work, social, sleep.
2. Sleep (Sleep template) starts 0:00 (22:00 for children's households and elders), lasts 6-8 h, target the owned bed `NearRef r0`, else `NearEditorLoc r500-2000`.
3. Meals are Eat, 60 min: breakfast 6-7, midday 12-13, dinner 18-20, in the home cell or at a table marker r100-512.
4. Workers use SandboxWorking, start 7-8, last 11-13 h, `NearRef` a work XMarker r512-800; forge, mill and saw use Activate / ActivateSpecialFurniture PACKs.
5. A shopkeeper's shop hours are VENV 8-20 (0-24 with a marker radius 256 for smiths and inns); sleeps 0 dur6 in the shop cell; eats dinner at the inn 20 dur4.
6. Innkeepers have one 24 h Sandbox / SandboxWorking PACK at a counter marker r100-256 and no Sleep PACK; vendor 0-23; JobRentRoomFaction 255; rent 10 gold.
7. Every vendor is one `Services<Town><Shop>` FACT: a VEND FLST of 2-7 keywords, a VENC chest CONT of its own, VENV hours and a PLVD area; chests hold fixed items (no levelled lists).
8. Shop goods are owned by the Services faction, the chest, doors and containers by the shop faction, personal items by the person.
9. Beds: one per sleeper (a double counts 2), owned by the person or a one-person faction, else the house faction; every inn has at least 2 inn-faction beds to rent.
10. Spare beds per town: 1-2, all in the inn; the drafter fails a town with fewer beds than sleepers.
11. Every NPC joins CrimeFaction<Hold>, the town faction and a house or shop faction; a town without guards uses the hold's jail.
12. A crime faction sets JAIL, WAIT, STOL, PLCN, JOUT, CRGR and CRVA (arrest, attack on sight, murder 1000, assault 40, trespass 5, pickpocket 25, steal x0.5, escape 100).
13. Guards exist only in hold capitals: two 12 h shifts (patrol 9:30 / 21:00, sleep the other half in the guardhouse), patrol = Patrol PACK on a linked PatrolIdleMarker chain of 6-21 markers.
14. Posts and gates are one guard linked to one XMarkerHeading; a hold capital's guards number about 39 per allegiance.
15. Trainers' class names the skill and cap (Journeyman 50, Expert 75, Master 90); the trainer has an 8-20 work PACK and a job faction for that skill.
16. A carriage driver is an NPC with CarriageSystemFaction, 2 PACKs, a linked seat, horse and passenger seat; fares 20 / 50 gold.
17. Shrines are ACTI with TempleBlessingScript and an altar SPEL, placed inside temples only.
18. Children play 7 dur12 near a sibling, eat 6, sleep 0 dur8.
19. Beggars and wanderers use SandboxMultiLocation over 3-4 XMarkers r128-256 and sleep on a bedroll 4 dur5.
20. Leave no gap that matters at night: not measured how Bethesda fills gaps, so the drafter never relies on one.
21. Services indoors by kind of place (section 7): a city or town keeps at least 70% of its trade and training in a
    building whose shop is an interior; a stronghold or hut camp a quarter; a village or a camp with no building has no
    share. The forge, the tanning rack and the stall may stand outdoors; the innkeeper, apothecary, spell seller,
    healer and a trainer who needs books or tools are indoors.
22. A named person's day (8 to 20) is indoors 65 to 75% in a city, 60 to 65% in a town, about 60% in a stronghold or
    hut camp; eating and sleeping indoors wherever there is a building.
23. Every building a player can enter holds a service or a named person by day, or a stated reason (a store, a
    shrine, a quest's room); half a city's buildings and a third of a town's hold a service.
24. No hostile stands within 75 m of a city's or town's edge, or 60 m of a village's, farm's, camp's or outpost's
    (its people's stops, beds, doors and arrivals), nor in sight of one within 150 m (section 8); a hostile in water
    stands in open water at least 30 m off, never at a dock, landing or work spot.
25. What a story needs left unfound stands as far and as hidden as a hostile, inside its den where it has one.
26. A placed thing stands at most 2 m under its ground or floor (section 9); a chest the player must never reach (a
    merchant's stock) about 1 to 5 m under (60 to 320 units), never deeper than 15 m. A jail's stolen goods and
    belongings chests stand in a room of the jail, where the player can reach them.
27. The late evening goes by the kind of place (section 10): a place with an inn sends a quarter of a city's adults,
    four in ten of a town's and a fifth of a village's to it; a place with no inn sends nobody, and about half its
    adults are at home (two thirds or more on a farm or in a camp), the rest outdoors or at work.
28. A place holds no more people than Skyrim's places of its kind (people-in-places.md, section 2), unless a story needs
    them: a camp or outpost 6 to 11, a farm, mill, mine or landing 1 to 5, a village 4 to 9, a town 10 to 20, a hold
    capital 21 to 44, a city 42 to 100 residents plus guards. The place record's population is an upper bound. Above
    the kind's maximum is a warning; above one and a quarter times it is a fault unless `draft.plan.people.why` gives
    the story's reason.
29. A house sleeps its people in beds (CommonBed, UpperBed; a double bed holds two), 1.0 to 1.3 bed spots per resident.
    Bedrolls are for tents, camps, guards' barracks, safe houses and beggars only.
30. A bedroll stands in or against a tent, hut or lean-to, or within a few metres of a camp's fire; never alone beside a
    shrine, an altar or a Hist.
31. People do not live the same day. Each person's night rest starts between 22:00 and 2:00 (midnight for about six
    in ten) and lasts 6 to 9 hours, breakfast falls between 6 and 8 and dinner between 18 and 20, each from a hash of
    the person's id. People who share a bed share their hours. No more than 40% of a place's people share one rest
    (start, length). Shop and service hours are not staggered: they are the trade's fixed hours.
32. Each role has its own stack of packages, each a copy of a vanilla package: a resident sleeps, eats twice, and
    spends the day in a sandbox at their own spots; a worker works at their station for 11 to 13 hours from 7 or 8;
    a shopkeeper is in the shop for all its hours (8 to 20), with Unlock On Arrival, and never outdoors in those
    hours; an innkeeper keeps the bar all day; guards patrol 12 hours and sleep 12. Eat and work packages carry
    Unlock On Arrival. No more than three people share one wander or work target.
33. Per resident a place holds at least 1.5 idle markers (patrol markers apart), 3 seats, 1 bed spot and 0.7 to 2
    pieces of work furniture; every fire has a warm-hands marker and a seat, every stall a browse marker, every jetty
    a look-far marker. Markers lie inside the radius of the sandbox meant to use them. Below half these floors is a
    fault.
34. Every shop and service door is open, with its keeper inside, for the whole of its posted hours. Inns, temples,
    halls, jails and guild halls are never locked. About half of a city's homes are locked, a fifth of a town's, and
    up to three in ten of a village's or farm's; the richest stay locked.
35. Every shop and service building shows a sign on its street side that names the trade by its shape.
36. Everyone with a trade or service, a household's people, children and leaders are named; guards, soldiers, bandits
    and the crowd with no trade of a mine, dock or camp are generic (at most a quarter of a place's civilians).
37. Scenes and hellos: counted (2,141 SCEN records), no rule yet.
38. For testing, a chest in the proving ground holds every room's key; nothing in the player's game changes.
39. No two people of a place look alike, guards included. Bethesda draws a hold's guards from a levelled list of
    nine baked faces (LCharGuardSons, LCharGuardImperial: nine each), so about 39 guards repeat nine faces, often under a
    full helmet; we go further: every person has a face of their own (looks.py, baked at the build), and each person is
    built on a source person of their own while the held sources last (owner, #118, 2026-12-02).
40. No two neighbours sound alike. Bethesda gives every Argonian one voice per sex (35 men MaleArgonian, 9 women
    FemaleArgonian); we deal each place's Argonians over thirteen or so vanilla voice types per sex with full shared
    lines, by age and standing, about a third on the native voice, no household of three on one voice and no voice
    over 35% of a sex (tools/places/voices.py; owner, #118, 2026-12-03).
41. No two people stand on one point. A package sets its actor on its location's one point, so two people kept at one
    room or one spot at the same hour (at work, eating, a scene's pair) each have a marker or piece of their own (a
    seat may take two), never a stop naming only the room (which falls on its door's arrival) and never two points
    within a body's width (40 units); a stop of 512 or wider is a wander over ground (tools/places/life.py).
