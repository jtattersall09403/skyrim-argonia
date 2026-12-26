# Whose room it is

An interior is furnished to look as if the people or faction it belongs to furnished it. A stranger who walks in can
tell whose room it is before anybody speaks, and in a room with something to hide a careful player can tell that
something is wrong. The rule is the lead's reading of the owner's question of 24 December 2026 about House Cardruhn's
secret rooms.

## How a room uses its look

1. **Whose.** The room's row in its place's programme gives the owner (`whose`, an id from below) and, for an owner with
   something to hide, the `side`: `front` for what visitors are meant to see, `inner` for the rooms behind it. A
   faction owns a room it runs. A member's own home belongs to the member: it follows the person's culture and trade,
   with at most one small thing of the faction's. A place no faction runs has no faction's rooms, and that is usual.
2. **The defining furniture first.** Of the signature things, take the two or three this room's use calls for and give
   them the best places: the wall seen from the door, the desk, the head of the hall. One room never shows the whole
   list. Two rooms of one owner share one thing and differ in the rest.
3. **The goods follow.** The owner's culture sets the ware, its trade sets what lies about, its wealth sets how much
   ([what goes in a room](room-programme.md), [goods](room-goods.md)). The faction comes over the town's culture where the
   faction built or fitted the room.
4. **A front is honest furniture with two or three wrong things.** Each is a thing a person of that trade might own.
   None is a thing only the hidden faction would own, no banner hangs there, and nothing written explains it. The three
   should add up when they are seen together.
5. **The inner room is where the look is plain.** It has the owner's work in progress, its banner if it has one, its own
   light, and the reason the player came: the chest, the teacher, the enchanter, the way on.
6. **Held pieces.** The pieces listed are ones we hold. A look asks for a made piece only by
   [when a piece is worth making](skyrim-asset-methods.md), with one line on what was tried. Nothing Nordic is added
   ([0006](../decisions/0006-black-marsh-immersion-nothing-we-add-is-nordic.md)). Banners go up by the skill
   `place-signs`, and the kit cities' own signs stay as they are.

`python -m tools.places serves <place>` fails a faction's hall whose row does not say whose it is, a furnished room that
shows nothing of its owner, and a front that shows what its owner hides. `python -m tools.places.whose <place>` lists
each owned room and what shows its owner. A new owner is a new entry in `newworld/sources/art/whose-rooms.json`, with
its sources, and then `python -m tools.places.whose --write`.

Black Marsh is not a bureaucratic place ([the owner's bar](../../story/design/owner-bar.md)), so papers are a signature thing only
for the few outsiders and houses that live by them. An Argonian owner is shown by what its people make, grow, carve,
wear and remember.

## House Cardruhn, room by room

The first use of the rule, because the house has a respectable front and two places where it does its work.

**Thorn: `Cardruhn` and `Cardruhn_1`, the front.** A good Dunmer trading family's rooms. The three wrong things: the
book under the ancestor shelf is about conjuration and not a prayer book; the small shrine beside the family's urns is
Mephala's; and the bills on the shipping desk give a weight for "old Velothi pieces" that is the weight of a grown
person, crate after crate. Soul gems may stand in a bowl on the desk, sold as curios from Morrowind. There is no black
gem, bone, body, stake or banner, and the spider in a circle is not shown.

**Ovezza: the barred cellar.** The way in is the door carved with the spider, barred from inside, opened by the key
with the spider on its bow. Past it, in this order:

- The first room is a warehouse. Coffins stand open like shipping crates, with grave-stakes stacked and tagged beside
  them and saltrice sacks to hide them under.
- The hall is a long room with the bound dead standing in rows on both sides and a clear way between them. They are
  Argonian skeletons without clothes, and a few bare Dunmer ones carrying bonemold and chitin arms, by the settled
  choice in [the walking dead](ecology.md): never draugr. They let a member pass. The purple banner hangs once, at the far end.
- The working room is Dalvela's: the table with blades, picks and linen, black soul gems on stands, the enchanter,
  urns by the rank with the lidless ones apart, her teaching shelf.
- The inner room, where a wraith guards the door, is Morvayn's. It has the best chair and rug, a fire pit where papers
  are burned, and the bills of sale. A member's bed and chest are in a side room.
- If Dalvela ends as its mistress, the rows are full and the table is in use. If Ervyn ends the trade, the rows are
  empty, the stands are bare and the coffins are nailed shut.

**Kaochalit: the halls under the well.** The makers' tomb is read first (black Velothi stone, webs, ash pits, the
[Cantemiric Velothi](#the-cantemiric-velothi-dead)) and House Cardruhn's things are laid over it: lanterns only where
they work, tables set across old ash pits, new urns beside old ones, the flu dead laid in a line with a stake by each,
waiting to be bound. Morvayn's table, with the bill of sale for the town's dead, stands before Mephala's altar in the
lowest hall under the banner. Above ground nothing shows but one kept roof and one lamp in the eleventh house. When the
hall becomes the player's, the line of dead is gone and the table, the enchanter, the chest and a bed are theirs.

<!-- written by `python -m tools.places.whose --write` from newworld/sources/art/whose-rooms.json: below here is never edited by hand -->

## Factions, houses, orders and faiths

### House Cardruhn

`house-cardruhn`

**Shows.** In Thorn, a respectable Dunmer trading family: good chests, plain food, an ancestor shelf, bills of lading squared on a desk. At Ovezza and Kaochalit nothing is pretended: this is where the dead are brought in, raised, bound, counted and sold.

**Hides.** That its goods are corpses. The front shows two or three small wrong things and never a bone, a body, a black gem in plain sight or a stake.

**Colours and materials.** Front: lime plaster, dark timber, muted purple and ash-white cloth. Halls: black Velothi stone, ash-grey, bone, tarnished silver, the purple banner and the violet of soul gems. No red gore: bodies are stock here, handled cleanly.

**Light.** Front: daylight, one lantern at the desk, one candle always lit at the ancestor shelf. Halls: Dunmer lanterns only where somebody works, ash pits glowing low, candles at the binding table and the shrine, soul gems giving their own faint light, the rows of the dead left at the edge of the dark. **Sound.** Front: the canal and the street. Halls: dripping water, a low hum by the gems, the small shifting sounds of the bound dead, and no talk.

**Mark.** The banner (a hand with a ring in a spiked shield, ash-white on purple) hangs on the market stall and, once, at the head of each hall. The spider in a circle is the inner mark: on Ovezza's cellar door, the key's bow and the silver token. It is never shown in Thorn.

**The private or secret room.** The front could be any careful merchant's house until a player reads the bills, the bookshelf and the shrine together. Behind the spider door every thing in the room has to do with the dead.

**For the player.** Thorn: Morrowind goods at the desk, a Conjuration book, the family chest. Ovezza: spells and soul gems from Dalvela, an arcane enchanter, robes, a bed for a member, tomes on the shelf and urns to rob. Kaochalit: Morvayn's table and papers, the enchanter, his chest, and at the end the hall itself as a home.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| a Conjuration book lying where a prayer book should | front | `SkillConjuration1`, `SkillConjuration2`, `SkillConjuration3`, `SkillConjuration4`, `SkillConjuration5`, `Book2ReligiousAncestorsandtheDunmer` |
| a small shrine of Mephala set among the ancestors' things | front | `MephalaShrineSmall`, `DLC2ShrineMephala02` |
| soul gems offered as Morrowind curios, in a bowl by the scales | front | `MorrClutterSoulgemBowl`, `MorrClutterSoulgemBasket01`, `MorrClutterSoulgemPile01` |
| Dunmer ash urns: one too many at home, whole ranks of them in the halls, some lidless and empty | front and inner | `DLC2DarkElfUrn`, `DLC2DarkElfUrn01Food`, `DLC2DarkElfUrnLidless`, `DLC2DarkElfUrn01AshSalts`, `DLC2DarkElfUrn01Loot`, `AshlanderUrn01`, `AshlanderUrn02` |
| black soul gems, empty and filled, on stands at the binding table | inner rooms only | `SoulGemBlack`, `SoulGemBlackFilled`, `SoulGemHolder`, `SoulGemHolderWithStand`, `MorrClutterSoulgemPile02`, `MorrClutterSoulgemPile03`, `MorrClutterSoulgemChest` |
| pulled grave-stakes, stacked like timber and tagged, one lying by each body | inner rooms only | `CIPHTBMRuinsXanGraveStake1`, `CIPHTBMRuinsXanGraveStake2`, `CIPHTBMRuinsXanGraveStake3`, `CIPHTBMRuinsXanGraveStake4`, `CIPHTBMRuinsXanGraveStake5` |
| coffins used as shipping crates, open and waiting | inner rooms only | `CommonCoffin01`, `CommonCoffinOpen01`, `CommonCoffinOpen02`, `SOMRCoffin01`, `SOMRCoffin02`, `SOMRCoffin03` |
| a working table of blades, picks and linen for making a body fit to stand | inner rooms only | `RuinsScalpel`, `RuinsScrewTool`, `RuinsEmbalmingPick`, `RuinsScissor`, `RuinsLinenPile01` |
| Argonian skulls and bones, sorted, never scattered | inner rooms only | `BoneArgSkull`, `BoneArgSkullFull`, `BoneArgSkullFullStatic`, `BoneArgSkullStatic`, `BoneArgTail`, `BoneArgTailStatic`, `CIPHTBMRuinsXanBonePile1`, `CIPHTBMRuinsXanBonePile2`, `CIPHTBMRuinsXanBonePile3` |
| ash pits with the old dead of the house in them | inner rooms only | `RedoranAshPit01`, `RedoranAshPit02`, `RedoranAshPit03`, `RedoranAshPit01Light`, `RedoranAshPit02Light` |
| Mephala's altar, webs left on it on purpose | inner rooms only | `DLC2ShrineMephala` |
| the purple banner | inner rooms only | `ArgoniaBannerHouseCardruhn` |
| an arcane enchanter that is used every night | inner rooms only | `CraftingEnchantingWorkbench` |

Sources: story/design/quests/lines/house-cardruhn.md sections 1, 2, 5 (quests 8 and 13), 8; newworld/story/data/db/place_note.jsonl (ovezza, kaochalit); story/lore/topics/sithis-nisswo-shadowscales.md, Other Argonian religion; docs/decisions/0006 point 7 and docs/design/ecology.md, The walking dead.

### House Ulvarys

`house-ulvarys`

**Shows.** A Dunmer counting-house that is proud of being lawful: rolls in racks, a clerk's desk, silver on the scales, a strongbox nobody tries to hide.

**Hides.** What the rolls are. Each is a person, with days added in a second ink.

**Colours and materials.** Lime plaster, dark polished timber, saltrice gold, brown ledger leather, a little silver.

**Light.** A good lantern over the desk, the rest of the room in shade; two watchmen's lights by night. **Sound.** A pen, a lock, someone waiting outside.

**Mark.** No banner is made for it (it cannot be joined). Its mark is its own paper.

**The private or secret room.** No secret room: what is wrong is on the open shelf for anyone who reads it. The strongroom behind is iron, with shackles on a nail that nobody has a use for any longer.

**For the player.** The strongbox, the great roll to steal, a debt to read about and act on.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| racks and piles of work rolls | any room | `ALPAClutterScrolls01`, `ALPAClutterScrolls02`, `ALPAClutterScrolls03`, `ALPAClutterScrolls04`, `ALPAClutterScrolls05`, `ALPAClutterScrolls06`, `ALPAClutterScrolls07`, `ALPAClutterScrolls08`, `ALPAClutterPapers01`, `ALPAClutterPapers02`, `ALPAClutterPapers03`, `01scrolls`, `PIANOScrollPile` |
| the business ledger, open | any room | `TGDummyLedger`, `TGRFOBusinessLedger` |
| the strongbox | any room | `DLC2TreasStrongBox`, `DLC2RRF05Strongbox`, `SafewithLock` |
| Dunmer hangings and rugs of the good kind | any room | `Tapestry01`, `Tapestry02`, `Tapestry03`, `TapestryRug01`, `TapestryRug04` |
| Dunmer urns and a family shrine, dusted | any room | `DLC2DarkElfUrn`, `DLC2DarkElfUrn01Food`, `DunmerShrineVeloth`, `DLC2ShrineBoethiah02` |
| old shackles | any room | `ImperialWallShackle01` |

Sources: story/design/quests/lines/owing-house.md; story/lore/topics/labour-and-bondage.md; newworld/sources/programmes/thorn.json (Ulvarys).

### The Chainbreakers

`chainbreakers`

**Shows.** A plain house with two lanterns by the door, more beds than family and a pot that is always too big. The Well-Room shows its work openly.

**Hides.** The people sleeping behind the wall, the rolls taken, the boats.

**Colours and materials.** Undyed ochre and brown cloth, rope, old Ayleid white stone in the Well-Room.

**Light.** Two lanterns side by side wherever they live, Skyrim's iron lantern. The room behind the wall has one shaded candle. **Sound.** Low voices, a kettle, someone listening at the door.

**Mark.** Two lanterns outside. The banner (a broken chain scratched into ochre cloth) hangs only inside a hidden room.

**The private or secret room.** The front is a lampwick maker's, a chandler's, a farm. The hidden room is mats edge to edge, packed bundles, cut shackles and a way out.

**For the player.** A bed for a friend, a chest that fills as rank rises, rope, lockpicks, a password that works in the next town.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| the two lanterns, always a pair | front and inner | `CandleLanternwithCandle01` |
| cut shackles, saved | inner rooms only | `ImperialWallShackle01` |
| stolen work rolls, some half burnt | inner rooms only | `ALPAClutterPapers01`, `ALPAClutterPapers02`, `ALPAClutterPapers03`, `RuinedBook`, `RuinedBook02`, `PaperRoll` |
| spare beds and packed bundles | front and inner | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `SOMRHammock`, `SOMRHammockLeft`, `SOMRHammockRight` |
| lockpicks for the coffle chains | inner rooms only | `Lockpick`, `SkillLockpicking3` |
| their banner | inner rooms only | `ArgoniaBannerChainbreakers` |

Sources: story/design/quests/lines/chainbreakers-newworld.md sections 1, 2 and 7; story/lore/topics/loading-facts.md:724.

### The Eelskins

`eelskins`

**Shows.** Nothing: a hulk that looks abandoned, a door in a drowned cellar.

**Hides.** Everything. Their hall is under Pusbottom and no outsider knows of it.

**Colours and materials.** Dark blue, black wet stone, green water-light, stolen gilt that matches nothing.

**Light.** Lamps low on the water; light moving on the ceiling; a bright table where goods are counted. **Sound.** Water under the boards, eels turning, dice.

**Mark.** An eel biting its tail, scratched small at a cache and hung as cloth only in the hall.

**The private or secret room.** The hall is half flooded and rich: other people's treasures stand where ordinary people would put a stool.

**For the player.** A fence, trainers in theft, a practice chest, lockpicks, a share chest, a bed in the hulk.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| stolen fine things that do not belong together | front and inner | `SilverCandleStick01`, `SilverCandleStick02`, `TGRCandlestick`, `TGTQ01Candlestick` |
| coin purses, cut | front and inner | `CoinPurseSmall`, `CoinPurseMedium`, `CoinPurseLarge`, `TGCoinPurseLargeNEW`, `TGCoinPurseMediumNEW`, `TGCoinPurseSmallNEW` |
| lockpicks and books on locks | front and inner | `Lockpick`, `SkillLockpicking1`, `SkillLockpicking2`, `SkillLockpicking3`, `SkillLockpicking4`, `SkillLockpicking5` |
| eels: skins, scales and jars of slime | front and inner | `CIPHTBMRipperEelScales`, `ALPAClutterPottery01`, `ALPAClutterPottery02`, `ALPAClutterPottery03`, `ALPAClutterPottery04`, `ALPAClutterPottery05`, `ALPAClutterPottery06` |
| hooks and rope for wet entries | front and inner | `SOMRHangingRope1`, `SOMRHangingRope2`, `CTQGrapplingHook` |
| their banner | inner rooms only | `ArgoniaBannerEelskins` |

Sources: story/design/quests/lines/thieves.md section 1; story/lore/lilmoth.md:46-47; story/lore/topics/guilds-and-orders.md section 3.

### The Shadowscales

`shadowscales`

**Shows.** An old judge's tidy house in Archon and a brew-house in Lilmoth.

**Hides.** That the order lives. Nothing written, no mark on any wall, one brass medallion where a guest would not look.

**Colours and materials.** Black, reed-brown, old brass.

**Light.** One small flame. The trial rooms at Ra'tal Den are lit only where a novice must not step. **Sound.** Silence kept on purpose; water.

**Mark.** It has no banner. A brass medallion with the face of Sithis is worn, never hung.

**The private or secret room.** The house has a shrine of Sithis behind a hanging. Ra'tal Den is a school: archery targets, bedrolls in a rank, poisons labelled in Jel.

**For the player.** Contracts, an Archery trainer, poisons at Black-Tongue Brews, an alchemy table, a bed.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| a shrine of Sithis | inner rooms only | `00GV_SithisShrine` |
| archery targets | inner rooms only | `ArcheryTarget`, `ArcheryTargetTripod` |
| an alchemy table and jars of poison | front and inner | `CraftingAlchemyWorkbench`, `CraftingAlchemyWorkbenchTabletop`, `DOWJarDeathbells`, `PIANOJarDeathBell` |
| Argonian lanterns, one lit | front and inner | `00GV_ArgonianLantern01`, `00GV_ArgonianLantern02`, `00GV_ArgonianLantern03` |
| bone chimes hung to betray a clumsy foot | front and inner | `00GV_ArgonianBoneChimes01`, `00GV_ArgonianBoneChimes02` |

Sources: story/design/quests/lines/shadowscales.md section 1; story/lore/topics/sithis-nisswo-shadowscales.md, The Shadowscales.

### The Lampbearers

`lampbearers`

**Shows.** A shabby Imperial government office at work: evidence laid out on a long table, papers pinned up, a hearing room with three seats.

**Hides.** Who pays them, and what their arbiter once was.

**Colours and materials.** Pale linen, sooty stone, brown ink, lamp gold.

**Light.** The best lit rooms in Soulrest, a lamp to every desk. **Sound.** Pens, questions, rain in a bucket.

**Mark.** The lantern banner over the hall and the hearing room, open to all.

**The private or secret room.** The evidence store is locked, with the reason written on each shelf.

**For the player.** Cases for pay, a bed, Illusion teaching, a locked store of evidence worth stealing.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| lamps, one to a desk | any room | `CandleLanternwithCandle01`, `CandleHornTable01` |
| evidence laid out on a table | any room | `BoneHumanSkullFull`, `MugsumpNecromancerMask01`, `Lockpick` |
| papers and case rolls | any room | `ALPAClutterPapers01`, `ALPAClutterPapers02`, `ALPAClutterPapers03`, `PaperRoll`, `PIANOScrollPile` |
| old Imperial office desks | any room | `NobleDesk01`, `NobleDesk02`, `DLC2CommonDesk01` |
| the arbiter's lectern | any room | `NobleLectern01` |
| their banner | any room | `ArgoniaBannerLampbearers` |

Sources: story/design/quests/lines/lamps.md section 1; story/lore/soulrest.md:41-50.

### The Topal Bay Company

`topal-bay-company`

**Shows.** A rich Cyrodilic merchant house that wants to be taken for older than it is: a sign-on hall, polished desks, a sea chart on the wall, samples of cargo.

**Hides.** The letter that proves its founder sold the Brethren to the Archwardens.

**Colours and materials.** Blue-grey, pale oak, brass, good silver.

**Light.** Daylight from the harbour, candelabra at dusk. **Sound.** Gulls, a clerk calling weights.

**Mark.** The cog on three waves at its own house, ships and warehouses; never in a town it does not own.

**The private or secret room.** The strongroom is the private side: the gold, the letters, the founder's things.

**For the player.** Joining and pay, a mage's counter, the Company's recipes at its forge, the strongroom for a thief.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| shipping charts | any room | `TGLT04EastEmpireShippingRoutes`, `MapofCyrodiil`, `MapofTamriel` |
| Imperial desks and chairs of the good kind | any room | `NobleDesk01`, `NobleDesk02`, `NobleChair01`, `NobleChair02Front`, `NobleChair02L` |
| the strongbox and safe | any room | `SafewithLock`, `DLC2RRF05Strongbox`, `DLC2TreasStrongBox` |
| candelabra and silver | any room | `ImpCandelabraCandle01`, `ImpCandelabraCandle02`, `SilverCandleStick01` |
| the cargo ledger | any room | `TGDummyLedger`, `TGRFOBusinessLedger` |
| banner | any room | `ArgoniaBannerTopalBayCompany` |

Sources: story/design/quests/lines/merchants.md sections 1 and 2; newworld/sources/programmes/gideon.json (HomeCompany).

### Bramman's Brethren

`brammans-brethren`

**Shows.** A crew ashore: hammocks slung where a customs clerk once sat, prizes stacked still in their crates, a chart with knives in it.

**Hides.** Which harbour master is paid.

**Colours and materials.** Dark brown, bone-white, tar, faded sail.

**Light.** Ship's lanterns, a big fire, open shutters toward the sea. **Sound.** Drink, dice, rope on timber.

**Mark.** The long-snouted skull over boathook and cutlass, flown openly on their own ground.

**The private or secret room.** The captain's corner has the letter of marque and the Stormwidow's things, locked.

**For the player.** Scrolls, a share chest, a forge and bed at each fort taken, a fence at Soulrest.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| hammocks | any room | `SOMRHammockLeft`, `SOMRHammockRight`, `SOMRHammock`, `ArgoniaHammockBed` |
| harpoons, oars and boathooks | any room | `HTBMWeaponsHarpoonIrnLg`, `HTBMWeaponsHarpoonIrnSm`, `ShipOar01`, `ShipOar01Murkmire` |
| a ship's wheel or anchor wheel taken as a trophy | any room | `SOMRShipWheel`, `ShipWheelHangingStatic`, `MurkmireAnchorWheel01` |
| sea charts | any room | `TGLT04EastEmpireShippingRoutes`, `DLC2MapSolstheim01` |
| rope | any room | `SOMRHangingRope1`, `SOMRHangingRope2`, `CTQGrapplingHook` |
| their banner | any room | `ArgoniaBannerBrammansBrethren` |

Sources: story/design/quests/lines/pirates.md sections 1 and 2; story/lore/archon.md:43-47.

### The Sisei-Xul

`sisei-xul`

**Shows.** A working hall of healers: herbs hung to dry, pots over low heat, a mat for the sick, a carver's bench where stakes are written.

**Hides.** The urns. An urn here is a sentence: a soul bound and refused its Hist.

**Colours and materials.** Teal, cream, reed, red clay, living green.

**Light.** Soft daylight, clay lamps at the benches, Hist sap glowing in its jars. **Sound.** A grave-singer practising under her breath, water, frogs.

**Mark.** A leaf and drop over an urn, cream on teal, on either side of the hall's own door.

**The private or secret room.** The urn room is locked and very clean, with one urn to a niche and its reason carved below.

**For the player.** Healing, potions, an alchemy table, Alteration and Restoration teachers, an enchanter, herbs to pick.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| drying herbs in bunches | any room | `HangingGarlicBraid`, `HangingFrostMirriam`, `HangingElvesEar01` |
| an alchemy table with clay jars round it | any room | `CraftingAlchemyWorkbench`, `CraftingAlchemyWorkbenchTabletop`, `DOWJarLavender`, `DOWJarTaproot`, `ALPAClutterPottery01`, `ALPAClutterPottery02`, `ALPAClutterPottery03`, `ALPAClutterPottery04`, `ALPAClutterPottery05`, `ALPAClutterPottery06` |
| painted Argonian urns | any room | `00GV_PaintedUrn01`, `CIPHTBMTreasXanUrn1`, `CIPHTBMTreasXanUrnLg` |
| half-carved grave-stakes on the bench | any room | `CIPHTBMRuinsXanGraveStake1`, `CIPHTBMRuinsXanGraveStake2`, `CIPHTBMRuinsXanGraveStake3`, `CIPHTBMRuinsXanGraveStake4`, `CIPHTBMRuinsXanGraveStake5` |
| Hist sap in jars | any room | `HistSap`, `CIPHTBMJungleHistSap` |
| bone bowls and carving tools | any room | `ALPAShamanBoneBowl01`, `ALPAShamanBoneBowl02`, `ALPAShamanBoneBowl03` |
| incense | any room | `ALPAClutterIncense01Green`, `ALPAClutterIncense01Yellow`, `ALPAClutterIncense01Red` |
| their banner | any room | `ArgoniaBannerSiseiXul` |

Sources: story/design/quests/lines/sisei-xul.md section 1; story/lore/topics/sithis-nisswo-shadowscales.md, Other Argonian religion; story/lore/topics/material-culture.md, Craft and materials.

### The Archwardens

`archwardens`

**Shows.** An Imperial fort lived in by Argonian soldiers: a toll table, racks of arms in order, mats beside old Imperial bunks.

**Hides.** What is let through the gate for money, and in some forts who is in the cellar.

**Colours and materials.** Grey stone, marsh green, bone-white, iron.

**Light.** Braziers and torches, few and well placed; the toll table is lit all night. **Sound.** Boots, a chain hoist, a card game.

**Mark.** The arch and toll chain on green, at the gate, the keep door and the captain's wall.

**The private or secret room.** The bond store and the cells are shut to travellers.

**For the player.** A bed for whoever pays the toll, a smith, a trainer, the pay chest, seized goods.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| weapon racks, full and in order | any room | `WeaponRackMid`, `01weaponrack2`, `WeaponRackPlaque` |
| the toll table: ledger, coin and strongbox | any room | `TGDummyLedger`, `CoinPurseMedium`, `DLC2TreasStrongBox`, `SafewithLock` |
| seized goods in the bond store | any room | `01skooma`, `patMoonSugarBarrel01`, `patMoonSugarBarrel02` |
| Argonian baskets and mats in a stone barrack | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `ALPAClutterRugs` |
| a practice target | any room | `ArcheryTarget`, `ArcheryTargetTripod` |
| their banner | any room | `ArgoniaBannerArchwardens` |

Sources: story/lore/extrapolation/argonia-4e201-state.md sections 1 and 2.5; story/design/quests/lines/consistency.md section 1; newworld/sources/research/cultures.json (crimson-red).

### The Xeech-Leel

`xeech-leel`

**Shows.** A ruling council that sits in the open, on mats in a ring, with planted seed-nuts by the door.

**Hides.** That its secret arm exists.

**Colours and materials.** Deep indigo, pale gold, living wood.

**Light.** Hist-light and many clay lamps. **Sound.** Several people speaking in turn; a drum to end a sitting.

**Mark.** The split nut with its shoot, gold on indigo, on the ways into Helstrom and its own halls.

**The private or secret room.** Closed business is done in the council house, behind an ordinary door.

**For the player.** Hearings, Speech teaching, the main quest's orders, a strongroom.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| their banner | any room | `ArgoniaBannerXeechLeel`, `ArgoniaBannerXeechLeelXanmeer` |
| a sun drum | any room | `00GV_Drum` |
| Argonian lanterns in number | any room | `00GV_ArgonianLantern01`, `00GV_ArgonianLantern02`, `00GV_ArgonianLantern03`, `00GV_ArgonianLantern04`, `ALPAClutterLantern01` |
| Xanmeer rugs and long banners, their own again | any room | `CIPHTBMXanRug1`, `CIPHTBMXanRug2`, `ALPAClutterRugs` |
| woven seats in a ring | any room | `00GV_WovenChair01LR`, `CIPHTBMNativeChair`, `CIPHTBMNativeSofa` |

Sources: story/lore/extrapolation/argonia-4e201-state.md section 1; story/design/quests/lines/consistency.md section 1.

### The Toh-Reel-Ka

`toh-reel-ka`

**Shows.** Somebody else's ordinary room: a runners' office, a quiet house.

**Hides.** Everything. Outsiders see no mark, and their papers never say what they know or how.

**Colours and materials.** Whatever the cover uses. In the cellar: bare stone, amber sap, clean linen.

**Light.** The cover's own. In the cellar one covered lamp and the sap's glow. **Sound.** In the cellar, people murmuring in their sleep.

**Mark.** None, ever.

**The private or secret room.** The dreamers' cellar at Fort Chalkmoth: beds in a row, sap in measured cups, straps, and a stool with a writing board by each bed.

**For the player.** Orders, a bed in every fort, rank rewards; in the cellar, the dreamers to free.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| Hist sap, measured out | inner rooms only | `HistSap`, `CIPHTBMJungleHistSap` |
| a writing board by a bed | front and inner | `ALPAClutterPapers01`, `ALPAClutterPapers02`, `ALPAClutterPapers03`, `PaperRoll` |
| restraints | inner rooms only | `ImperialWallShackle01` |
| a map with places marked on it | front and inner | `MapofTamriel`, `DwaSpPAMap01`, `DwaSpPAMap02` |

Sources: story/lore/extrapolation/argonia-4e201-state.md sections 2.5 and 11.2; story/design/quests/lines/main-plot.md.

### The Unbound

`unbound`

**Shows.** A rough camp of the tribeless.

**Hides.** What the sap is for, and the name of their leader.

**Colours and materials.** Mud, hide, amber, the grey of the sealing paste.

**Light.** One guarded fire; amber light from the sap casks. **Sound.** Dripping, coughing, nobody singing.

**Mark.** None. They have cut the tribal marks off what they own.

**The private or secret room.** The brewing place is set apart from the beds: casks, grey paste, tapping tools.

**For the player.** The sap to take or destroy, a prisoner to free, papers that lead on.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| drawn Hist sap | any room | `HistSap`, `CIPHTBMJungleHistSap` |
| grey paste in bone bowls | any room | `ALPAShamanBoneBowl01`, `ALPAShamanBoneBowl02`, `ALPAShamanBoneBowl03` |
| a cage | any room | `MetalCageLongSingle01`, `MetalCage01`, `WTSmallCage` |
| naga chests and hides | any room | `ALPARusticChest01LootNaga`, `SwampStalkerHide`, `CrocodilePelt` |

Sources: story/design/quests/lines/main-plot.md, The truth and quest 4; story/lore/extrapolation/argonia-4e201-state.md section 1.

### The Blackguards' heirs

`blackguards-heirs`

**Shows.** A prison run by the prisoners' grandchildren: cells as bedrooms, doors off their hinges, trophies of wardens.

**Hides.** How few of them are left.

**Colours and materials.** Black, rust, old stone, bone.

**Light.** Big fires in old guardrooms, long dark cell rows. **Sound.** Shouting that carries, iron on stone.

**Mark.** The black rose on its broken chain, on the upper wall and in the mess.

**The private or secret room.** The old warden's rooms are the leader's, and nothing there is broken.

**For the player.** Toll or fight, a black market, the warden's chest.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| shackles hung up as trophies | any room | `ImperialWallShackle01` |
| cages used for stores | any room | `MetalCageLongSingle01`, `MetalCageLongDouble01`, `MetalCage01` |
| the prison registry, defaced | any room | `TGTQ03Ledger`, `RuinedBook` |
| racks of taken arms | any room | `WeaponRackMid`, `01weaponrack2` |
| hides and skulls | any room | `CrocodilePelt`, `BoneArgSkull`, `BoneArgSkullFull`, `BoneArgSkullFullStatic`, `BoneArgSkullStatic`, `00GV_TrollSkullStatic` |
| their banner | any room | `ArgoniaBannerBlackguardsHeirs` |

Sources: story/design/quests/lines/thieves.md (Blackrose); story/lore/topics/prisons.md:35-53; story/lore/topics/foreign-powers.md:114.

### The Gideon civic council

`gideon-council`

**Shows.** The Imperial order kept up without an Empire: a speaker's chair, records on every wall, a court that writes things down.

**Hides.** Its debts, and the council letters about the Company.

**Colours and materials.** Red brick, cream plaster, oak, council red.

**Light.** Tall windows, chandeliers, a candelabrum at each seat. **Sound.** A gavel, pages, echo.

**Mark.** The kit's own signs and flags, left as the owner placed them; no banner of ours is made for the council.

**The private or secret room.** The locked letters and sealed orders are in the seat, not in a hidden room.

**For the player.** Speech teaching, the archive's books, the law, the strongbox.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| record shelves and rolls | any room | `PIANOScrollPile`, `01scrolls`, `PaperRoll`, `Book0ArgonianAccountBook1`, `Book0ArgonianAccountBook3` |
| Imperial chandeliers and candelabra | any room | `ImpChandellierCandle01`, `ImpChandellierCandle02`, `ImpCandelabraCandle01`, `ImpCandelabraCandle02` |
| the speaker's lectern | any room | `NobleLectern01` |
| noble desks and chairs | any room | `NobleDesk01`, `NobleDesk02`, `NobleChair01`, `NobleChair02Front`, `NobleChair02L` |
| the city register, open | any room | `TGDummyLedger`, `TGTQ03Ledger` |
| the watch's racked arms | any room | `WeaponRackMid`, `01weaponrack2`, `WeaponRackPlaque` |

Sources: story/lore/gideon.md:10, 68-70, 106; newworld/sources/programmes/gideon.json; story/lore/extrapolation/argonia-4e201-state.md (Gideon).

### The Vicecanons

`vicecanons`

**Shows.** A magistrate's room in a Dunmer-built house: evidence on a table, benches facing one seat, tea.

**Hides.** The gifts that arrived this month.

**Colours and materials.** Lime white, dark timber, one good rug.

**Light.** Lanterns over the hearing table. **Sound.** People waiting their turn.

**Mark.** None made; the room is known by its board and its bench.

**The private or secret room.** The locked chest of stolen goods and the log the captives were written in.

**For the player.** Pay a bounty, hand in evidence, a Speech book, the stolen-goods chest.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| evidence set out and labelled | any room | `Lockpick`, `CoinPurseSmall`, `01skooma` |
| case papers | any room | `ALPAClutterPapers01`, `ALPAClutterPapers02`, `ALPAClutterPapers03`, `PaperRoll`, `PIANOScrollPile` |
| the clerk's desk and lectern | any room | `DLC2CommonDesk01`, `NobleLectern01`, `NobleDesk01` |
| Dunmer lanterns | any room | `DLC2DarkElfLantern01`, `DLC2DarkElfLantern02`, `DLC2DarkElfLanternGlow01`, `DLC2DarkElfLanternGlow04` |
| a Dunmer rug or hanging | any room | `TapestryRug01`, `TapestryRug04`, `Tapestry01` |
| the watch's racked arms | any room | `WeaponRackMid`, `01weaponrack2`, `WeaponRackPlaque` |

Sources: story/lore/thorn.md:6-8; story/lore/extrapolation/argonia-4e201-state.md sections 1, 2.2 and 4; newworld/sources/programmes/thorn.json (rule).

### The Tsonac elders

`tsonac-elders`

**Shows.** Elders on stone steps before a sleeping Hist, with offerings laid where water runs.

**Hides.** That the dreams have changed.

**Colours and materials.** Honey stone, green, sky-blue, clay.

**Light.** Shafts of daylight, clay lamps on the steps. **Sound.** Water under stone.

**Mark.** None: the Stone-Sleepers are a people, not a party.

**The private or secret room.** The treasury lies behind the sitting place, under the hardest lock in the city.

**For the player.** What the council will pay for, the dreams told, the treasury.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| Argonian lanterns and candle stands | any room | `00GV_ArgonianLantern01`, `00GV_ArgonianLantern02`, `00GV_ArgonianLantern03`, `00GV_ArgonianLantern04`, `00GV_ArgonianCandle01`, `ALPAClutterLantern01` |
| Xanmeer rugs and banners | any room | `CIPHTBMXanRug1`, `CIPHTBMXanRug2`, `CIPHTBMXanBannerA1`, `CIPHTBMXanLongBannerA1` |
| a dream-reader's bone bowl | any room | `ALPAShamanBoneBowl01`, `ALPAShamanBoneBowl02`, `ALPAShamanBoneBowl03` |
| offerings: painted urns and incense | any room | `00GV_PaintedUrn01`, `CIPHTBMTreasXanUrn1`, `ALPAClutterIncense01Green`, `ALPAClutterIncense01Red`, `ALPAClutterIncense01Yellow` |
| a totem | any room | `00GV_ArgonianTotem01` |

Sources: newworld/places/tsonac/runner.json; newworld/sources/research/cultures.json (sky-blue).

### The Ruction Ring

`ruction-ring`

**Shows.** Nothing above ground but a door the council looks away from.

**Hides.** The fights, the bets and whose stolen cargo pays for them.

**Colours and materials.** Sand, sweat-dark timber, brass coin.

**Light.** A ring of light on the floor and dark benches round it. **Sound.** A crowd, then nothing.

**Mark.** None; it is told by word of mouth.

**The private or secret room.** The whole hall is the secret room, and the fixer's screened counter is the secret inside it.

**For the player.** Bets and bouts, a fence, the fixer's two chests.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| weapon racks for the fighters | any room | `WeaponRackMid`, `01weaponrack2` |
| coin purses and the betting book | any room | `CoinPurseSmall`, `CoinPurseMedium`, `CoinPurseLarge`, `TGDummyLedger`, `TGRFOBusinessLedger` |
| a champion's skull or trophy | any room | `00GV_TrollSkullStatic`, `BoneTrollSkull01` |
| the fixer's strongbox | any room | `SG1ArenaStrongBox`, `patStrongBox`, `SafewithLock` |

Sources: newworld/sources/programmes/gideon.json:21, 326; story/design/quests/lines/merchants.md.

### The smuggling rings of Thorn and Gideon South Watch

`smugglers`

**Shows.** A hide store: skins, salt, a smell that ends most searches.

**Hides.** Moon sugar in the hides, a counting room over the shop, the nights the fort gate is left open.

**Colours and materials.** Raw hide, salt white, sugar crystal.

**Light.** Shuttered. One lamp on the scales. **Sound.** Scraping, a barge knocking.

**Mark.** None.

**The private or secret room.** The counting room is as neat as the shop is foul.

**For the player.** A fence, moon sugar and skooma, the tally that says which night.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| hides over everything | front | `CrocodilePelt`, `SwampStalkerHide`, `mihailcrocodileleatherSALT`, `SwampLeviathanHide` |
| moon sugar and skooma | inner rooms only | `01skooma`, `patMoonSugarBarrel01`, `patMoonSugarBarrel02`, `DwaSpMoonSugar`, `patSkoomaChest` |
| the ring's tally and money | inner rooms only | `TGDummyLedger`, `CoinPurseLarge`, `patStrongBox`, `SafewithLock` |

Sources: newworld/sources/research/places/northeast.json:274; newworld/sources/programmes/thorn.json (HideStore, Canal13_1).

### The saltrice gangs

`saltrice-gangs`

**Shows.** Field labourers' common hall: one great pot, a board of day work, sickles by the door.

**Hides.** Who has run from an Owing and is asleep in the loft.

**Colours and materials.** Rice gold, mud, washed-out blue.

**Light.** The cooking fire and the open door. **Sound.** A work song, bowls.

**Mark.** None.

**The private or secret room.** No hidden room, only a loft nobody mentions.

**For the player.** Cheap food, the common pot, rice to sell to the foreman.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| saltrice, sheaved, cooked and baked | any room | `ArgoniaPackHarvCITSSaltrice`, `ArgoniaPackHarvCITSSaltriceINGR`, `ArgoniaPackHarvCITSSaltriceLeaf`, `SaltriceNoodles`, `SaltriceFlatbread`, `SOMRSaltricePorridge` |
| baskets, stacked | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket` |
| a drum and a bone flute | any room | `InstrumentDrumSTATIC`, `00GV_Drum`, `SaxhleelBoneFlute` |

Sources: newworld/sources/programmes/thorn.json (Canal14); story/lore/topics/labour-and-bondage.md.

### The Conclave of the One

`conclave-of-the-one`

**Shows.** A shrunken foreign chapel that sells spells to pay for its roof.

**Hides.** How few still come to pray.

**Colours and materials.** Faded blue, chalk, brass.

**Light.** Candles in clusters, more than the congregation needs. **Sound.** One voice where there was a choir.

**Mark.** None made.

**The private or secret room.** No secret room is recorded.

**For the player.** Spell tomes, soul gems, scrolls, an enchanter to use.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| candles in clusters | any room | `GlazedCandles01`, `GlazedCandlesStatic`, `GlazedCandlesStatic02`, `CandlePlateSilver`, `CandleBowlSilver01` |
| an arcane enchanter | any room | `CraftingEnchantingWorkbench`, `CraftingEnchantingWorkbenchTabletop` |
| scroll racks and tomes | any room | `01scrolls`, `PIANOScrollPile`, `ALPAClutterScrolls01`, `ALPAClutterScrolls02`, `ALPAClutterScrolls03`, `ALPAClutterScrolls04`, `ALPAClutterScrolls05`, `ALPAClutterScrolls06`, `ALPAClutterScrolls07`, `ALPAClutterScrolls08` |
| soul gems for sale | any room | `MorrClutterSoulgemBowl`, `MorrClutterSoulgemBasket01`, `SoulGemHolder` |

Sources: story/lore/topics/guilds-and-orders.md, The Conclaves and the cult of Seth; story/lore/thorn.md:16.

### The priests of Saint Roris

`saint-roris`

**Shows.** A Dunmer saint's shrine in a mainly Argonian town: careful, scrubbed and open to all.

**Hides.** That Roris died at the hands of an Argonian revolt, and what people here think of that.

**Colours and materials.** Ash-white, saffron, dark timber.

**Light.** Hanging censers, lanterns, a bank of candles before the saint. **Sound.** Chanting in Dunmeris.

**Mark.** None made; the saint himself is the sign.

**The private or secret room.** The vestry has the old Dres gifts, put away.

**For the player.** A blessing, a pilgrim's bed, a Restoration book.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| a Dunmer saint's shrine | any room | `DunmerShrineVeloth`, `DunmerShrineNerevar`, `DunmerShrineAralor01`, `DunmerShrineDelyn`, `DunmerShrineFelms01`, `DunmerShrineJiub` |
| censers | any room | `DDRCenserHanging`, `DDRCenserFloor` |
| ash urns of the faithful | any room | `DLC2DarkElfUrn`, `DLC2DarkElfUrn01Food`, `AshlanderUrn01` |
| Dunmer lanterns | any room | `DLC2DarkElfLantern01`, `DLC2DarkElfLantern02`, `DLC2DarkElfLantern03`, `DLC2DarkElfLanternGlow01` |
| Dunmer temple hangings | any room | `Tapestry04`, `Tapestry05`, `Tapestry06`, `DLC2BannerTemple01` |

Sources: story/lore/topics/history-timeline.md:66; story/lore/loading-facts.json:5868; newworld/sources/programmes/thorn.json (SaintRoris).

### The temples of the Nine

`nine-divines`

**Shows.** Cyrodilic temple rooms: altar, benches, flowers for Dibella in Gideon, five small shrines in Thorn.

**Hides.** Nothing but an empty collection box.

**Colours and materials.** Cream, rose, gilt.

**Light.** Many candles and one tall window. **Sound.** Bells are not used; a lute in Dibella's house.

**Mark.** The divine's own statue or shrine.

**The private or secret room.** None.

**For the player.** Blessings, Restoration and Illusion spells, music, teaching.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| the divine's shrine or statue | any room | `StatueDibella`, `StatueDibellaFlower`, `StatueDibellaGold`, `LoadScreenShrineDibella`, `ShrineOfZenithar` |
| banks of candles | any room | `GlazedCandles01`, `GlazedCandlesStatic`, `ImpCandelabraCandle01`, `ImpCandelabraCandle02`, `SilverCandleStick01` |
| a lute in Dibella's house | any room | `Lute` |

Sources: newworld/sources/programmes/gideon.json (Dibellaseum); newworld/sources/programmes/thorn.json (Nine); story/lore/topics/foreign-powers.md, The Empire.

### The Nisswo

`nisswo`

**Shows.** Hardly anything: a mat, a stone, a bowl. A Nisswo owns nothing that would be missed.

**Hides.** They will tell you.

**Colours and materials.** Black, undyed cloth, wet stone.

**Light.** One lamp, let go out. **Sound.** A question, then quiet.

**Mark.** None.

**The private or secret room.** No secret room. The old temples have their sacrifice floors, dry now.

**For the player.** Riddles answered, a blessing of a kind, a coin to give away.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| a small shrine of Sithis | any room | `00GV_SithisShrine` |
| Nisswo coins left for whoever wants them | any room | `XanmeerNisswoCoin` |
| a single Argonian candle | any room | `00GV_Candle01`, `00GV_ArgonianCandle01` |

Sources: story/lore/topics/sithis-nisswo-shadowscales.md, The two Sithises and Named Sithis sites.

## Peoples, and the dead makers

### The Root-Folk of Helstrom

`forest-green`

**Shows.** Living root for a wall, wood and bone even in a rich house, Hist sap on the shelf. Nothing in stone.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Bark, moss, amber.

**Light.** Sap-glow and clay lamps. **Sound.** Water, reeds, talk in Jel.

**Mark.** A totem by the door.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Sap, forage, a story about the tree.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| Hist sap jars | any room | `HistSap`, `CIPHTBMJungleHistSap` |
| bone bowls | any room | `ALPAShamanBoneBowl01`, `ALPAShamanBoneBowl02`, `ALPAShamanBoneBowl03` |
| a totem | any room | `00GV_ArgonianTotem01` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |
| bone chimes | any room | `00GV_ArgonianBoneChimes01`, `00GV_ArgonianBoneChimes02` |

Sources: newworld/sources/research/cultures.json (forest-green); docs/design/room-goods.md, By culture.

### The Sedge-Wardens of Jal-Veesa

`jade`

**Shows.** Reed everywhere: mats, baskets, bundles in place of shelves, fish drying over it all.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Straw, black and gold weaving.

**Light.** Reed-shaded lamps. **Sound.** Water, reeds, talk in Jel.

**Mark.** The black-and-gold tapestry, where the tribe runs the ground.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Mats, dried fish, a boat ride.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| their weaving | any room | `ALPAClutterTapestry01` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |
| a fish drying rack | any room | `00GV_FishRack` |
| woven table and chair | any room | `00GV_WovenTable01`, `00GV_WovenChair01LR` |

Sources: newworld/sources/research/cultures.json (jade); docs/design/room-goods.md, By culture.

### The Naka-Desh

`indigo`

**Shows.** The barest rooms in the marsh, with fishing gear on every surface and a riddle scratched on a post.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Dark wood, river brown.

**Light.** One lamp. **Sound.** Water, reeds, talk in Jel.

**Mark.** Tin chimes in memory of the Kothringi.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** A riddle traded for passage; fish.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| a fish drying rack | any room | `00GV_FishRack` |
| oars and fish spears | any room | `ShipOar01Murkmire`, `HTBMWeaponsHarpoonIrnSm` |
| chimes | any room | `ALPAClutterWindchime01Red`, `ALPAClutterWindchime01Green`, `ALPAClutterWindchime01Yellow`, `00GV_ArgonianBoneChimes01` |

Sources: newworld/sources/research/cultures.json (indigo); docs/design/room-goods.md, By culture.

### The Agaceph

`lime`

**Shows.** A light raft-house with more books than plates, taken from dead missions and dried page by page.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Scale-bright cloth on pale reed.

**Light.** A reading lamp. **Sound.** Water, reeds, talk in Jel.

**Mark.** None.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Books, Illusion teaching.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| mission books | any room | `Book0ArgonianAccountBook1`, `Book0ArgonianAccountBook3`, `RuinedBook`, `RuinedBook02`, `Book2CommonPensionOfAncestorMoth` |
| Argonian bookshelf | any room | `00GV_ArgonianBookshelf` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |

Sources: newworld/sources/research/cultures.json (lime); docs/design/room-goods.md, By culture.

### The Hutan-Tzel

`magenta`

**Shows.** Carving on every post, in runes only they can read; a guest is told which ones not to touch.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Red ochre, dark timber.

**Light.** A fire in the middle. **Sound.** Water, reeds, talk in Jel.

**Mark.** Their own totems, at the edge of their ground.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** A bargain, hides, a warning worth heeding.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| rune totems | any room | `00GV_ArgonianTotem01`, `CIPHTBMRuinsXanGraveStake1` |
| carved bone | any room | `00GV_ArgonianBone01`, `ALPAShamanBoneBowl01` |
| hides | any room | `CrocodilePelt`, `SwampStalkerHide` |

Sources: newworld/sources/research/cultures.json (magenta); docs/design/room-goods.md, By culture.

### The Three Waters Tribe

`plum`

**Shows.** Everything can be lifted into a boat by nightfall, and one smuggled luxury never leaves the shelf.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Shell, silver-grey reed.

**Light.** A boat lantern brought in. **Sound.** Water, reeds, talk in Jel.

**Mark.** None.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** A quiet route past customs, shellfish.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| clam shells as dishes | any room | `00GV_ClamDish01` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |
| hammocks | any room | `ArgoniaHammockBed`, `SOMRHammockLeft`, `SOMRHammockRight` |
| one piece of silver | any room | `SilverCandleStick01`, `CandlePlateSilver` |

Sources: newworld/sources/research/cultures.json (plum); docs/design/room-goods.md, By culture.

### The Spray-Folk of Seafalls

`pearl`

**Shows.** Sea things among the plates: votives of shell and drift, because the sea remembers for them.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Salt white, sea grey.

**Light.** Shuttered lamps against the spray. **Sound.** Water, reeds, talk in Jel.

**Mark.** Votives hung in the falls.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Votives to buy, a dive.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| shells | any room | `00GV_ClamDish01` |
| chimes in the wind | any room | `00GV_ArgonianBoneChimes01`, `00GV_ArgonianBoneChimes02`, `ALPAClutterWindchime01Green` |
| candles for the drowned | any room | `00GV_Candle01`, `00GV_ArgonianCandle01` |

Sources: newworld/sources/research/cultures.json (pearl); docs/design/room-goods.md, By culture.

### The Warden Marches

`crimson-red`

**Shows.** Soldiers' families in old stone: tankards, plain plates, an Archein grandfather's sword over the bed.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Grey stone, iron.

**Light.** Torches and a hearth. **Sound.** Water, reeds, talk in Jel.

**Mark.** The Archwardens' banner on the fort, none at home.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** A bed for a toll, arms.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| weapon plaques | any room | `WeaponRackPlaque`, `WeaponRackMid`, `01weaponrack2` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |
| Argonian lanterns | any room | `00GV_ArgonianLantern01`, `00GV_ArgonianLantern02`, `00GV_ArgonianLantern03`, `00GV_ArgonianLantern04`, `ALPAClutterLantern01` |

Sources: newworld/sources/research/cultures.json (crimson-red); docs/design/room-goods.md, By culture.

### The Chime-Keepers

`oxblood`

**Shows.** Tin and copper where every other marsh people has clay, and chimes at every eave and beam.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Tin, copper, oxblood red.

**Light.** Light thrown off metal. **Sound.** Chimes.

**Mark.** A chime for each of the family.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Metalwork, a Kothringi song.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| chimes | any room | `ALPAClutterWindchime01Red`, `ALPAClutterWindchime01Green`, `ALPAClutterWindchime01Yellow`, `Windchime` |
| metal plates | any room | `SOMRShipMetalPlate`, `VLTMetalPlate` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |

Sources: newworld/sources/research/cultures.json (oxblood); docs/design/room-goods.md, By culture; story/lore/topics/kothringi.md, Music and chimes.

### The Clay-Mound People of Aroxhu

`rust`

**Shows.** Fired clay at every wealth, dye pots by the door, handprints in the wall.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Red clay, indigo and madder dyes.

**Light.** Oil lamps of clay. **Sound.** Water, reeds, talk in Jel.

**Mark.** The potter's own stamp.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Pots, dyes, clay.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| painted pots | any room | `ALPAClutterPottery01`, `ALPAClutterPottery02`, `ALPAClutterPottery03`, `ALPAClutterPottery04`, `ALPAClutterPottery05`, `ALPAClutterPottery06`, `00GV_PaintedUrn01` |
| paint and dye | any room | `ALPAClutterPaintRed`, `ALPAClutterPaintBlue`, `ALPAClutterPaintBrown`, `ALPAClutterPaintGreen` |
| clay plates and cups | any room | `00GV_Plate01`, `00GV_Plate02`, `00GV_Plate03`, `00GV_Cup` |

Sources: newworld/sources/research/cultures.json (rust); docs/design/room-goods.md, By culture.

### The Stone-Sleepers of Tsonac

`sky-blue`

**Shows.** Stone benches and niches older than the family, a bowl for reading dreams, a quarryman's tools.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Honey stone, sky-blue cloth.

**Light.** A lamp in each niche. **Sound.** Water, reeds, talk in Jel.

**Mark.** None; they are a people, not a party.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** A dream read, stone, Alteration.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| Argonian lanterns | any room | `00GV_ArgonianLantern01`, `00GV_ArgonianLantern02`, `00GV_ArgonianLantern03`, `00GV_ArgonianLantern04`, `ALPAClutterLantern01` |
| bone bowls | any room | `ALPAShamanBoneBowl01`, `ALPAShamanBoneBowl02`, `ALPAShamanBoneBowl03` |
| pots and urns | any room | `00GV_PaintedUrn01`, `ALPAClutterPottery01`, `ALPAClutterPottery02`, `ALPAClutterPottery03`, `ALPAClutterPottery04`, `ALPAClutterPottery05`, `ALPAClutterPottery06` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |
| native wicker seats | any room | `CIPHTBMNativeChair`, `CIPHTBMNativeSofa` |

Sources: newworld/sources/research/cultures.json (sky-blue); docs/design/room-goods.md, By culture.

### The Mine-Burners of the Banujha

`steel-blue`

**Shows.** Iron plates from burned concessions and one Imperial thing hung up as a trophy, scorched.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Char, iron, steel-blue.

**Light.** A banked fire. **Sound.** Water, reeds, talk in Jel.

**Mark.** A burnt beam over the door.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Iron, a grudge to serve.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| metal plates | any room | `SOMRShipMetalPlate`, `VLTMetalPlate` |
| an Imperial trophy, spoilt | any room | `ImpCandelabraNoCandle`, `ImpChandellierNoCandle01`, `RuinedBook` |
| racked weapons | any room | `WeaponRackMid`, `01weaponrack2`, `WeaponRackPlaque` |

Sources: newworld/sources/research/cultures.json (steel-blue); docs/design/room-goods.md, By culture.

### The Archon Harbour Folk

`gold`

**Shows.** One foreign piece in most houses, and doors that open on the water as often as the street.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Brick, gold, harbour green.

**Light.** Lamps that can be read from a boat. **Sound.** Water, reeds, talk in Jel.

**Mark.** A pilot's number.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Passage, foreign goods.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| sea charts | any room | `TGLT04EastEmpireShippingRoutes`, `MapofTamriel` |
| oars and rope | any room | `ShipOar01`, `ShipOar01Murkmire`, `SOMRHangingRope1`, `SOMRHangingRope2` |
| Argonian lanterns | any room | `00GV_ArgonianLantern01`, `00GV_ArgonianLantern02`, `00GV_ArgonianLantern03`, `00GV_ArgonianLantern04`, `ALPAClutterLantern01` |

Sources: newworld/sources/research/cultures.json (gold); docs/design/room-goods.md, By culture.

### The Gideon Frontier

`pale-green`

**Shows.** An Imperial town house with an Argonian living in it: Cyrodilic furniture, red clay beside silver, no tribal thing without its story.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Brick, cream, pale green.

**Light.** Candles and candelabra. **Sound.** Water, reeds, talk in Jel.

**Mark.** None in a home.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Town trades, books, Imperial cooking.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| Imperial candelabra and candles | any room | `ImpCandelabraCandle01`, `ImpCandelabraCandle02`, `ImpCandle01`, `SilverCandleStick01`, `GlazedCandles01` |
| noble or town chairs and desks | any room | `NobleChair01`, `NobleChair02Front`, `NobleDesk01`, `NobleDesk02`, `DLC2CommonDesk01` |
| books | any room | `Book0ArgonianAccountBook1`, `Book0ArgonianAccountBook3` |

Sources: newworld/sources/research/cultures.json (pale-green); docs/design/room-goods.md, By culture; story/lore/gideon.md.

### Lilmoth and the Murkmire Coast

`rose`

**Shows.** A new stilt house with drowned Old Lilmoth in it: a tide-marked chair, a tile fished up.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Rose wash, driftwood.

**Light.** Lanterns over water. **Sound.** Water, reeds, talk in Jel.

**Mark.** None.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Dock goods, a dive into the old quarter.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| Murkmire pottery | any room | `ALPAClutterPottery01`, `ALPAClutterPottery02`, `ALPAClutterPottery03`, `ALPAClutterPottery04`, `ALPAClutterPottery05`, `ALPAClutterPottery06` |
| Argonian lanterns | any room | `00GV_ArgonianLantern01`, `00GV_ArgonianLantern02`, `00GV_ArgonianLantern03`, `00GV_ArgonianLantern04`, `ALPAClutterLantern01` |
| Argonian tapestry | any room | `ALPAClutterTapestry02` |
| rustic Murkmire furniture | any room | `ALPARusticTable01`, `ALPARusticBench01`, `ALPARusticChair01`, `ALPARusticShelf01` |

Sources: newworld/sources/research/cultures.json (rose); docs/design/room-goods.md, By culture.

### The Island of Blackrose

`olive`

**Shows.** One piece from every neighbour, and a bolt on the inside of every door.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Olive, old grey stone.

**Light.** Low, shuttered. **Sound.** Water, reeds, talk in Jel.

**Mark.** None.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Anything, at a price.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| goods of many rivers | any room | `ALPAClutterTapestry02`, `CandlePlateSilver`, `00GV_PaintedUrn01` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |
| prison iron put to use | any room | `ImperialWallShackle01`, `MetalCage01` |

Sources: newworld/sources/research/cultures.json (olive); docs/design/room-goods.md, By culture.

### The Shadowfen Border

`stone-grey`

**Shows.** A Dunmer house or an Argonian one on the same causeway, never the two on one shelf.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Grey stone, ash, reed.

**Light.** Dunmer lanterns or clay lamps. **Sound.** Water, reeds, talk in Jel.

**Mark.** A Dunmer shop banner on a Dunmer shop.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** Customs papers, both peoples' cooking.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| Dunmer lanterns | any room | `DLC2DarkElfLantern01`, `DLC2DarkElfLantern02`, `DLC2DarkElfLantern03`, `DLC2DarkElfLanternGlow01`, `DLC2DarkElfLanternGlow04` |
| Dunmer urns and shelves | any room | `DLC2DarkElfUrn`, `DLC2DarkElfUrn01Food`, `DLC2DarkElfShelf01`, `DLC2DarkElfShelf03`, `DLC2DarkElfUrn01AshYams` |
| reed baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02`, `00GV_ArgonianBasketContainer`, `CIPHTBMNativeBasket`, `00GV_BasketSmall01` |

Sources: newworld/sources/research/cultures.json (stone-grey); docs/design/room-goods.md, By culture.

### Soulrest and the Topal Coast

`umber`

**Shows.** Imperial pieces gone shabby: chipped, odd, mended with rope.

**Hides.** What a guest should not see is taken to the Hist, not locked up.

**Colours and materials.** Umber, faded red.

**Light.** Half a candelabrum. **Sound.** Water, reeds, talk in Jel.

**Mark.** None.

**The private or secret room.** Their private corner is the sleeping mat and what lies under it.

**For the player.** A mixed port's goods and talk.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| worn Imperial candelabra | any room | `ImpCandelabraCandleOff01`, `ImpCandelabraNoCandle`, `ImpCandelabraCandle01` |
| rope and nets of the coast | any room | `SOMRHangingRope1`, `SOMRHangingRope2`, `ShipOar01` |
| ruined books | any room | `RuinedBook`, `RuinedBook02` |

Sources: newworld/sources/research/cultures.json (umber); docs/design/room-goods.md, By culture.

### The Naga and the Naga-Kur

`naga`

**Shows.** Hides, bone and height: racks no other people could reach. Weapons made from their own honoured dead.

**Hides.** Whose bones they are, until asked.

**Colours and materials.** Mud, bone, red face paint.

**Light.** A smoky fire of Starblossom. **Sound.** Low drums.

**Mark.** A skull on a post at the edge of their ground.

**The private or secret room.** The chief sits apart with the best hide and the oldest blade.

**For the player.** A fight, a trade in hides, a dream if they let you.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| hides | any room | `CrocodilePelt`, `SwampStalkerHide`, `SwampLeviathanHide` |
| Naga chests | any room | `ALPARusticChest01LootNaga` |
| skulls and bones | any room | `BoneArgSkull`, `BoneArgSkullFull`, `BoneArgSkullFullStatic`, `BoneArgSkullStatic`, `mihailgiantsnakeskull`, `00GV_TrollSkullStatic` |
| drums | any room | `InstrumentDrumSTATIC`, `00GV_Drum` |
| bone chimes | any room | `00GV_ArgonianBoneChimes01`, `00GV_ArgonianBoneChimes02` |

Sources: story/lore/tribes.md:5-17; story/lore/topics/material-culture.md, Craft and materials.

### The Dunmer of the north and east

`dunmer`

**Shows.** An ancestor shelf before anything else, urns, low lanterns, a good rug on a plain floor. Dres houses in Thorn, the old minority in Stormhold.

**Hides.** Which side of the coffles the family stood on.

**Colours and materials.** Ash, ochre, deep red, dark timber.

**Light.** Paper-coloured Dunmer lanterns; a candle that is never let go out at the shelf. **Sound.** Quiet; a prayer to the family's dead.

**Mark.** A trade's cloth banner, never a tribe's.

**The private or secret room.** The ancestors' niche is the private heart of the house.

**For the player.** Morrowind goods and food, a skill book, an heirloom chest.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| ancestor or saint shrine | any room | `DunmerShrineVeloth`, `DunmerShrineNerevar`, `DLC2ShrineAzura02`, `DLC2ShrineBoethiah02`, `DLC2ShrineMephala02`, `AzuraShrineDunmeri` |
| Dunmer urns | any room | `DLC2DarkElfUrn`, `DLC2DarkElfUrn01Food`, `DLC2DarkElfUrn01Drinks`, `DLC2DarkElfUrn01Grain`, `DLC2DarkElfUrn01AshYams` |
| Dunmer lanterns | any room | `DLC2DarkElfLantern01`, `DLC2DarkElfLantern02`, `DLC2DarkElfLantern03`, `DLC2DarkElfLanternGlow01`, `DLC2DarkElfLanternGlow04` |
| hung rugs and tapestries | any room | `TapestryRug01`, `TapestryRug04`, `TapestryRug05`, `Tapestry01`, `Tapestry02` |
| Dunmer shelves | any room | `DLC2DarkElfShelf01`, `DLC2DarkElfShelf03`, `DLC2DarkElfShelf04`, `DLC2DarkElfShelf05` |

Sources: story/lore/thorn.md:9-11; story/lore/extrapolation/argonia-4e201-state.md section 4, Thorn; cities/thorn/CULTURAL-IDENTITY.md in the kit repository.

### The Cantemiric Velothi (dead)

`velothi`

**Shows.** Tombs under towns, all doors facing inward, webs carved in black stone.

**Hides.** What the Flu left.

**Colours and materials.** Black stone, ash.

**Light.** None of their own: ash glow, a gap in the roof. **Sound.** Dripping, mist.

**Mark.** The web of Mephala.

**The private or secret room.** The lowest hall is the oldest.

**For the player.** Urns, grave-goods, a shrine.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| ash pits | any room | `RedoranAshPit01`, `RedoranAshPit02`, `RedoranAshPit03` |
| burial urns | any room | `DLC2DarkElfUrn`, `DLC2DarkElfUrn01Food`, `DLC2DarkElfUrnLidless`, `AshlanderUrn01`, `AshlanderUrn02` |
| Mephala's shrine | any room | `DLC2ShrineMephala`, `MephalaShrineSmall`, `DLC2ShrineMephala02` |

Sources: story/lore/topics/lost-peoples.md, Cantemiric Velothi; newworld/story/data/db/place_note.jsonl (kaochalit).

### The Kothringi (dead)

`kothringi`

**Shows.** Ordered halls and barracks, silver-bright once, meals left half eaten in the year of the Flu.

**Hides.** Sealed doors they shut on their own sick.

**Colours and materials.** Tin, silver, sea blue.

**Light.** Sky through broken roofs. **Sound.** A chime still hung.

**Mark.** Chimes, and the sign of their gods.

**The private or secret room.** The tomb is behind the shield wall.

**For the player.** Arms, chimes, tablets.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| chimes | any room | `Windchime`, `ALPAClutterWindchime01Red`, `ALPAClutterWindchime01Green` |
| human bones where they lay | any room | `BoneHumanSkullFullStatic`, `BoneHumanRibcageFullStatic`, `BoneHumanSpineStatic` |

Sources: story/lore/topics/kothringi.md sections 1 to 7.

### The Barsaebic Ayleids (dead)

`barsaebic-ayleids`

**Shows.** White halls sunk in mud, blue stones still burning, slave quarters below.

**Hides.** What was done to the Argonians in the lower rooms.

**Colours and materials.** White stone, cold blue.

**Light.** Welkynd stones. **Sound.** A ringing silence.

**Mark.** None.

**The private or secret room.** Behind the treasury, the breeding pits.

**For the player.** Welkynd stones, chests, Alteration tablets.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| welkynd stones | any room | `ccBGS_ARWelkyndStoneWhite01`, `ccBGS_ARWelkyndStoneWhite02`, `ArgoniaPackAyldArStoneWelkynd01`, `ArgoniaPackAyldArStoneWelkyndGreat01`, `ccBGSSSE037_WelkyndStone` |
| Ayleid chests and jars | any room | `AYLDChest01Loot`, `AYLDChest02Loot`, `AYLDJar01Loot`, `AYLDJar01Potions`, `ccBGS_ARJar01Empty` |
| stone beds | any room | `ccBGS_ARFurnitureBedSingle01`, `ccBGS_ARFurnitureBedSingle02` |

Sources: story/lore/topics/lost-peoples.md, Barsaebic Ayleids.

### The Lilmothiit (dead)

`lilmothiit`

**Shows.** Low round dens of turf, made for people half our height.

**Hides.** That some may have hidden instead of dying.

**Colours and materials.** Leaf, earth, fox red.

**Light.** Holes in the turf. **Sound.** Wind over a burrow.

**Mark.** None.

**The private or secret room.** A back burrow behind each den.

**For the player.** Small buried hoards.

| Signature thing | Where it is seen | Held pieces |
|---|---|---|
| small bones | any room | `BoneDeerSkullStatic`, `BoneDeerSkull` |
| rotted baskets | any room | `ALPAClutterBasket01`, `ALPAClutterBasket02` |

Sources: story/lore/topics/lost-peoples.md, Lilmothiit; newworld/story/data/db/building_style.jsonl (kind.lilmothiit-ruin).
