# How often the drafted places place each piece, by function

Counted over the built bundles of the six drafted places (`out/places/bundles/draft.<place>/spaces/*/refs.jsonl`, every reference, exterior and interior), joined with each bundle's `bases.jsonl`; function by name and model path. Script: one pass, reproducible.

## Summary

| function | total uses | distinct pieces | uses of pieces the catalogue marks Nordic | uses of Skyrim.esm or DLC pieces |
|---|---|---|---|---|
| bedroll | 27 | 3 | 0 | 27 |
| hammock | 2 | 2 | 0 | 0 |
| bed | 161 | 17 | 0 | 124 |
| light | 1722 | 71 | 40 | 1592 |
| banner/sign | 91 | 11 | 1 | 59 |
| table | 150 | 31 | 0 | 113 |
| seat | 301 | 49 | 0 | 227 |
| shelf | 173 | 29 | 0 | 68 |
| container | 1336 | 160 | 0 | 921 |
| hearth/cooking | 109 | 14 | 0 | 15 |
| boat | 607 | 34 | 0 | 531 |
| shrine | 12 | 4 | 12 | 12 |

## bedroll

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 22 | Skyrim.esm:03B3CD | Bedroll01F | furniture/bedroll/bedroll01.nif | False | jal-veesa 1, outpost-m11-m63 5, outpost-m13-m65 12, outpost-m6-m66 2, tribal-camp-m2-m68 2 |
| 4 | Skyrim.esm:036ED3 | Bedroll01 | furniture/bedroll/bedroll01.nif | False | helstrom 1, jal-veesa 1, outpost-m11-m63 1, outpost-m6-m66 1 |
| 1 | Skyrim.esm:03B3CE | Bedroll01L | furniture/bedroll/bedroll01.nif | False | tribal-camp-m2-m68 1 |

## hammock

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 1 | Journey to Baan Malur.esp:29BD45 | SOMRHammockLegs | morrowind/sheogorad/dagon fel/tcz_phitt_hammockstatic_uvremap_darkelf.nif | False | outpost-m13-m65 1 |
| 1 | Journey to Baan Malur.esp:0FFA2B | SOMRHammockLeft | furniture/common/commonbed01.nif | False | outpost-m13-m65 1 |

## bed

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 108 | Skyrim.esm:030091 | CommonBed01 | furniture/common/commonbed01.nif | False | helstrom 108 |
| 8 | King of the Murkmire.esp:08EADA | ALPARusticBed01R | argonia/furniture/rusticbed.nif | False | jal-veesa 5, outpost-m6-m66 3 |
| 8 | King of the Murkmire.esp:08EAD9 | ALPARusticBed01L | argonia/furniture/rusticbed.nif | False | jal-veesa 8 |
| 8 | King of the Murkmire.esp:0259DC | ALPAFurnSingleBed01L | argonia/furniture/bedsingle01.nif | False | helstrom 5, jal-veesa 3 |
| 7 | King of the Murkmire.esp:0259DD | ALPAFurnSingleBed01R | argonia/furniture/bedsingle01.nif | False | helstrom 4, jal-veesa 3 |
| 4 | Skyrim.esm:042B67 | OrcBedSingle01L | furniture/orcfurniture/orcbedsingle01.nif | False | tribal-camp-m2-m68 4 |
| 3 | Skyrim.esm:042B02 | OrcBedSingle01R | furniture/orcfurniture/orcbedsingle01.nif | False | tribal-camp-m2-m68 3 |
| 3 | Skyrim.esm:03B430 | UpperBedSingle01R | clutter/upperclass/upperbedsingle01.nif | False | helstrom 2, outpost-m13-m65 1 |
| 3 | Skyrim.esm:03B420 | CommonBed01R | furniture/common/commonbed01.nif | False | helstrom 2, outpost-m13-m65 1 |
| 2 | King of the Murkmire.esp:B8E6ED | ALPARusticBedDouble01 | argonia/furniture/rusticbeddouble.nif | False | jal-veesa 2 |
| 1 | Skyrim.esm:06B3D3 | NobleBedDouble01 | furniture/noble/noblebeddouble01.nif | False | helstrom 1 |
| 1 | Skyrim.esm:042AC7 | OrcBedDouble01 | furniture/orcfurniture/orcbeddouble01.nif | False | tribal-camp-m2-m68 1 |
| 1 | Skyrim.esm:03B436 | UpperBedSingle01L | clutter/upperclass/upperbedsingle01.nif | False | outpost-m13-m65 1 |
| 1 | King of the Murkmire.esp:0F7B05 | AltenBunkhouseKeeperChest | clutter/containers/chest01/chest01.nif | False | jal-veesa 1 |
| 1 | King of the Murkmire.esp:0259EC | ALPAFurnDresser01 | argonia/furniture/furnbedfoottable01.nif | False | jal-veesa 1 |
| 1 | King of the Murkmire.esp:0259E0 | ALPAFurnDoubleBed01R | argonia/furniture/beddouble01.nif | False | helstrom 1 |
| 1 | King of the Murkmire.esp:0259DF | ALPAFurnDoubleBed01L | argonia/furniture/beddouble01.nif | False | jal-veesa 1 |

## light

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 405 | Skyrim.esm:02D847 | CandleLanternwithCandle01 | clutter/common/candlelanternwithcandle01.nif | False | helstrom 393, jal-veesa 3, outpost-m13-m65 5, tribal-camp-m2-m68 4 |
| 263 | Skyrim.esm:0B735D | SLightCandleStreet01 | None | False | helstrom 260, outpost-m13-m65 3 |
| 162 | Skyrim.esm:0B33F7 | BleakFallsCandleLight01_Flicker | None | False | helstrom 162 |
| 127 | Skyrim.esm:0A0F3F | HHIntLightFireLG | None | False | helstrom 127 |
| 108 | Skyrim.esm:01B065 | RuinsSconceRopeShort | clutter/ruins/ruinsceilingropeshort.nif | False | helstrom 106, jal-veesa 2 |
| 95 | Skyrim.esm:033DA9 | FXfireWithEmbersLight | effects/fxfirewithembers02.nif | False | helstrom 94, tribal-camp-m2-m68 1 |
| 72 | Skyrim.esm:0B345A | DBFireLight01 | None | False | helstrom 72 |
| 53 | Skyrim.esm:02EE05 | BleakFallsCandleLight01NS | None | False | helstrom 51, outpost-m13-m65 2 |
| 34 | Skyrim.esm:0C9F38 | LightTorchOutdoors | None | False | helstrom 34 |
| 34 | Skyrim.esm:0C842B | GlazedCandlesStatic02 | clutter/glazedcandlesstatic02.nif | False | helstrom 21, jal-veesa 13 |
| 34 | Black Marsh.esm:1DEE16 | 01lightpost | architecture/solitude/clutter/slightpost01.nif | True | helstrom 34 |
| 34 | Black Marsh.esm:1DE96F | 01redlight | vvardenfell/ashlanderhut/allight05.nif | False | helstrom 34 |
| 26 | Skyrim.esm:0C841C | GlazedCandlesStatic | clutter/glazedcandles01.nif | False | helstrom 18, jal-veesa 8 |
| 20 | Skyrim.esm:09659B | CandlelightScroll | clutter/common/scroll02.nif | False | helstrom 20 |
| 20 | Skyrim.esm:035F49 | Campfire01Burning | clutter/woodfires/campfire01burning.nif | False | helstrom 18, jal-veesa 1, outpost-m13-m65 1 |
| 15 | Skyrim.esm:086015 | SilverCandleStick03 | clutter/silver/silvercandlestick03.nif | False | helstrom 12, outpost-m13-m65 2, tribal-camp-m2-m68 1 |
| 13 | Skyrim.esm:088238 | DefaultCandleLight01NS | None | False | helstrom 8, outpost-m13-m65 5 |
| 13 | Skyrim.esm:05F222 | ImpCandelabraCandle01 | clutter/imperial/impcandelabracandle01.nif | False | helstrom 8, outpost-m13-m65 5 |
| 13 | King of the Murkmire.esp:644F72 | XanmeerLightGold | None | False | helstrom 13 |
| 12 | King of the Murkmire.esp:090BFE | WallMountedFuneraryMaskPlain | bogblightmask/bogblightmask_gnd.nif | False | jal-veesa 12 |
| 9 | Skyrim.esm:0C56C4 | ImpCandle01 | clutter/imperial/impcandle01.nif | False | helstrom 8, outpost-m13-m65 1 |
| 9 | Skyrim.esm:09151E | RemovableTorchSconce01 | clutter/common/removabletorchsconce01.nif | False | helstrom 6, outpost-m13-m65 3 |
| 9 | Skyrim.esm:08824B | DefaultSunlightBounceAmb01NS | None | False | tribal-camp-m2-m68 9 |
| 9 | Skyrim.esm:01F24A | CandleHornTable01 | clutter/candles/candlehorntable01.nif | False | helstrom 2, outpost-m13-m65 1, tribal-camp-m2-m68 6 |
| 8 | Skyrim.esm:0BBAE5 | WRFireLightNS | None | False | helstrom 8 |

## banner/sign

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 30 | Skyrim.esm:01ED86 | BannerAnchor01 | clutter/skuldafn/skuldafnbanneranchor02.nif | False | helstrom 20, outpost-m13-m65 10 |
| 14 | Skyrim.esm:0D201D | GenericBannerYellow01 | clutter/banners/genericbannerred01.nif | False | helstrom 10, outpost-m13-m65 4 |
| 11 | King of the Murkmire.esp:4BADE9 | XanmeerBannerAnchor | dlc02/dungeons/dwemer/clutter/dlc2dweclutterbannerbar01.nif | False | helstrom 11 |
| 10 | Skyrim.esm:0D2019 | GenericBannerBlue01 | clutter/banners/genericbannerred01.nif | False | helstrom 6, jal-veesa 1, outpost-m13-m65 3 |
| 10 | King of the Murkmire.esp:4B5B24 | XanmeerBanner01 | argonia/xanmeer/detail/xanmeerbanner01.nif | False | helstrom 10 |
| 8 | King of the Murkmire.esp:01FC6B | ALPAClutterFlagLine01 | argonia/clutter/buntingline01.nif | False | jal-veesa 8 |
| 4 | Skyrim.esm:044E70 | Flagon | clutter/common/flagon01.nif | False | helstrom 2, outpost-m13-m65 1, tribal-camp-m2-m68 1 |
| 1 | Skyrim.esm:09625B | SignWRAlchemyShop01 | clutter/signage/whiterun/signwralchemyshop01.nif | True | helstrom 1 |
| 1 | King of the Murkmire.esp:0157EC | ALPAClutterTapestry01 | argonia/clutter/saxhleeltapestry01.nif | False | jal-veesa 1 |
| 1 | Journey to Baan Malur.esp:230F51 | TapestryRug12 | morrowind/rug01.nif | False | outpost-m13-m65 1 |
| 1 | Journey to Baan Malur.esp:230F44 | TapestryRug01 | morrowind/rug01.nif | False | outpost-m13-m65 1 |

## table

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 54 | Skyrim.esm:0B0104 | CommonTableTwoBenches | furniture/commontabletwobenches.nif | False | helstrom 54 |
| 9 | Skyrim.esm:02F239 | CommonTableSquare01 | clutter/common/commontablesquare01.nif | False | helstrom 6, outpost-m13-m65 3 |
| 8 | King of the Murkmire.esp:08EAC8 | ALPARusticTable03 | argonia/furniture/rustictable03.nif | False | jal-veesa 7, outpost-m6-m66 1 |
| 7 | Skyrim.esm:021366 | UpperEndTable01 | clutter/upperclass/upperendtable01.nif | False | helstrom 4, outpost-m13-m65 3 |
| 6 | Skyrim.esm:02EC1F | CommonTableRound01 | clutter/common/commontableround01.nif | False | helstrom 2, outpost-m13-m65 3, tribal-camp-m2-m68 1 |
| 6 | King of the Murkmire.esp:08EAC7 | ALPARusticTable02 | argonia/furniture/rustictable02.nif | False | jal-veesa 5, tribal-camp-m2-m68 1 |
| 5 | Skyrim.esm:07724B | UpperTable01 | clutter/upperclass/uppertable01.nif | False | helstrom 4, outpost-m13-m65 1 |
| 4 | Skyrim.esm:0C07F5 | UpperTableBench02 | clutter/upperclass/uppertablebench02.nif | False | helstrom 4 |
| 4 | Skyrim.esm:08C4B1 | NobleTableLong01 | furniture/noble/nobletablelong01.nif | False | helstrom 4 |
| 4 | King of the Murkmire.esp:5E2493 | XanmeerFurnitureTable04 | architecture/xanmeer/furniture/xanmeer_murkmire_table.nif | False | helstrom 4 |
| 4 | King of the Murkmire.esp:0259F8 | ALPAFurnTable04 | argonia/furniture/table03sq.nif | False | helstrom 1, jal-veesa 3 |
| 4 | King of the Murkmire.esp:0259F7 | ALPAFurnTable03 | argonia/furniture/table03end.nif | False | helstrom 2, jal-veesa 2 |
| 4 | King of the Murkmire.esp:0259F5 | ALPAFurnTable01 | argonia/furniture/table03.nif | False | helstrom 3, jal-veesa 1 |
| 3 | Skyrim.esm:0C4D58 | NobleTableThin01 | furniture/noble/nobletablethin01.nif | False | helstrom 3 |
| 3 | Skyrim.esm:042D91 | OrcEndTable01 | furniture/orcfurniture/orcendtable01.nif | False | tribal-camp-m2-m68 3 |
| 3 | Skyrim.esm:024CA6 | EndTable01 | clutter/common/endtable01.nif | False | helstrom 2, outpost-m13-m65 1 |
| 3 | Skyrim.esm:02136B | UpperTableRound01 | clutter/upperclass/uppertableround01.nif | False | helstrom 2, outpost-m13-m65 1 |
| 3 | King of the Murkmire.esp:08EAC6 | ALPARusticTable01 | argonia/furniture/rustictable01.nif | False | jal-veesa 3 |
| 2 | Skyrim.esm:0C29DE | NobleTableRound01 | furniture/noble/nobletableraound01.nif | False | helstrom 2 |
| 2 | Skyrim.esm:042D30 | OrcTable01 | furniture/orcfurniture/orctable01.nif | False | tribal-camp-m2-m68 2 |
| 2 | King of the Murkmire.esp:0D399C | BYOHDraftingTableNPC | _byoh/furniture/draftingtable01.nif | False | helstrom 1, jal-veesa 1 |
| 1 | ccBGSSSE001-Fish.esm:0008F5 | ccBGSSSE001_CleaningTable | creationclub/bgssse001/clutter/fishcleaningtable01.nif | False | jal-veesa 1 |
| 1 | Skyrim.esm:0E25DC | CommonTableLow02 | clutter/common/commontablelow02.nif | False | outpost-m13-m65 1 |
| 1 | Skyrim.esm:0D54FF | CraftingAlchemyWorkbenchTabletop | furniture/alchemyworkstation.nif | False | jal-veesa 1 |
| 1 | Skyrim.esm:0D4A2C | NobleTableSquare01 | furniture/noble/nobletablesquare01.nif | False | helstrom 1 |

## seat

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 75 | Skyrim.esm:02E6CF | CommonBench01 | furniture/common/commonbench01.nif | False | helstrom 71, outpost-m13-m65 3, tribal-camp-m2-m68 1 |
| 44 | Skyrim.esm:0D932F | CraftingBlacksmithArmorWorkbench | furniture/blacksmithworkbench01.nif | False | helstrom 43, jal-veesa 1 |
| 24 | Skyrim.esm:06D90F | CommonChair01R | furniture/common/commonchair01.nif | False | helstrom 22, outpost-m13-m65 2 |
| 18 | Skyrim.esm:0BAD0D | CraftingEnchantingWorkbench | furniture/enchantingworkbench.nif | False | helstrom 18 |
| 18 | Skyrim.esm:0B9C04 | CommonChair02 | clutter/common/commonchair02.nif | False | helstrom 18 |
| 9 | Skyrim.esm:043D5D | CommonChair01Static | furniture/common/commonchair01.nif | False | helstrom 4, outpost-m13-m65 2, tribal-camp-m2-m68 3 |
| 9 | King of the Murkmire.esp:19DFA1 | ALPARusticChair01STATIC | argonia/furniture/rusticchair01.nif | False | jal-veesa 7, outpost-m6-m66 2 |
| 6 | Skyrim.esm:06D911 | CommonChair01L | furniture/common/commonchair01.nif | False | helstrom 4, outpost-m13-m65 2 |
| 6 | King of the Murkmire.esp:5DD304 | XanmeerFurnitureBench02 | architecture/xanmeer/furniture/xanmeer_murkmire_bench2sit.nif | False | helstrom 6 |
| 5 | Skyrim.esm:03B4B1 | UpperChair01LR | clutter/upperclass/upperchair01.nif | False | helstrom 4, outpost-m13-m65 1 |
| 5 | King of the Murkmire.esp:08EACD | ALPARusticChair01L | argonia/furniture/rusticchair01.nif | False | jal-veesa 5 |
| 5 | King of the Murkmire.esp:01AA40 | ALPARusticStoolSTATIC | argonia/furniture/rusticchair04.nif | False | jal-veesa 5 |
| 4 | Skyrim.esm:0C2A00 | NobleBench02Front | furniture/noble/noblebench02.nif | False | helstrom 4 |
| 4 | Skyrim.esm:042B8A | OrcChair01F | furniture/orcfurniture/orcchair01.nif | False | tribal-camp-m2-m68 4 |
| 4 | King of the Murkmire.esp:0D8B61 | ALPAClutterChestTools01 | loliceptresource/chest/workbenchchest01.nif | False | jal-veesa 4 |
| 4 | King of the Murkmire.esp:08EACE | ALPARusticChair01R | argonia/furniture/rusticchair01.nif | False | jal-veesa 4 |
| 4 | King of the Murkmire.esp:0259EA | ALPAFurnBarStool01 | argonia/furniture/stool01.nif | False | jal-veesa 4 |
| 4 | King of the Murkmire.esp:0259E9 | ALPAFurnChair02R | argonia/furniture/chair03.nif | False | helstrom 1, jal-veesa 3 |
| 4 | King of the Murkmire.esp:01ACBA | ALPAFurnBarStool01STATIC | argonia/furniture/stool01.nif | False | jal-veesa 4 |
| 3 | Skyrim.esm:042BE8 | OrcChair01L | furniture/orcfurniture/orcchair01.nif | False | tribal-camp-m2-m68 3 |
| 3 | King of the Murkmire.esp:08EACF | ALPARusticChair02 | argonia/furniture/rusticchair02.nif | False | jal-veesa 3 |
| 3 | King of the Murkmire.esp:08EAC9 | ALPARusticBench01 | argonia/furniture/rusticbench01.nif | False | jal-veesa 2, outpost-m6-m66 1 |
| 3 | King of the Murkmire.esp:036161 | NPCCarpentersWorkbench | _byoh/furniture/craftingworkbench01.nif | False | jal-veesa 2, outpost-m6-m66 1 |
| 3 | King of the Murkmire.esp:0259E8 | ALPAFurnChair02L | argonia/furniture/chair03.nif | False | helstrom 1, jal-veesa 2 |
| 3 | King of the Murkmire.esp:0259E5 | ALPAFurnChair01L | argonia/furniture/chair01.nif | False | jal-veesa 3 |

## shelf

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 36 | Black Marsh.esm:1DE573 | 01CommonShelf01 | clutter/common/commonshelf01.nif | False | helstrom 36 |
| 16 | King of the Murkmire.esp:0259F2 | ALPAFurnShelf01 | argonia/furniture/furnbook3shelf01.nif | False | helstrom 12, jal-veesa 4 |
| 15 | King of the Murkmire.esp:08EAC5 | ALPARusticShelf01 | argonia/furniture/rusticshelf.nif | False | jal-veesa 15 |
| 11 | Skyrim.esm:02E6CD | CommonShelf01 | clutter/common/commonshelf01.nif | False | helstrom 8, outpost-m13-m65 1, tribal-camp-m2-m68 2 |
| 10 | Skyrim.esm:02136E | UpperShelf01 | clutter/upperclass/uppershelf01.nif | False | helstrom 9, outpost-m13-m65 1 |
| 9 | Skyrim.esm:024CA4 | Cupboard01 | clutter/common/cupboard01.nif | False | helstrom 4, outpost-m13-m65 2, tribal-camp-m2-m68 3 |
| 7 | King of the Murkmire.esp:0259F3 | ALPAFurnShelf02 | argonia/furniture/furnbook4shelf01.nif | False | helstrom 2, jal-veesa 5 |
| 7 | King of the Murkmire.esp:0259F0 | ALPAFurnCupboard01Food | argonia/furniture/furncupboard01.nif | False | helstrom 2, jal-veesa 5 |
| 6 | Skyrim.esm:0E2626 | CommonShelf05 | clutter/common/commonshelf05.nif | False | helstrom 4, outpost-m13-m65 2 |
| 6 | Skyrim.esm:021364 | UpperCupboard01 | clutter/upperclass/uppercupboard01.nif | False | helstrom 5, outpost-m13-m65 1 |
| 5 | Skyrim.esm:0C4BE5 | NobleWallShelf01 | furniture/noble/noblewallshelf01.nif | False | helstrom 5 |
| 5 | King of the Murkmire.esp:5E2494 | XanmeerFurnitureBookshelf01 | architecture/xanmeer/furniture/xanmeer_murkmire_bookshelf1.nif | False | helstrom 5 |
| 5 | King of the Murkmire.esp:08EAD6 | ALPARusticCupboard01Food | argonia/furniture/rusticcupboard.nif | False | jal-veesa 5 |
| 4 | Skyrim.esm:042D44 | OrcShelf01 | furniture/orcfurniture/orcshelf01.nif | False | tribal-camp-m2-m68 4 |
| 4 | King of the Murkmire.esp:0259EB | ALPAFurnWardrobe01 | argonia/furniture/furnwardrobe01.nif | False | helstrom 2, jal-veesa 2 |
| 4 | Journey to Baan Malur.esp:005A7D | SOMRShelfWall | morrowind/sheogorad/dagon fel/wallshelf.nif | False | helstrom 2, outpost-m13-m65 2 |
| 3 | Skyrim.esm:0DF47B | CommonShelf04Open | clutter/common/commonshelf04open.nif | False | helstrom 2, outpost-m13-m65 1 |
| 3 | Skyrim.esm:0CE786 | CommonShelf04 | clutter/common/commonshelf04.nif | False | helstrom 2, outpost-m13-m65 1 |
| 2 | Skyrim.esm:0C29DC | NobleShelf03 | furniture/noble/nobleshelf03.nif | False | helstrom 2 |
| 2 | Skyrim.esm:06B303 | NobleWardrobe01 | furniture/noble/noblewardrobe01.nif | False | helstrom 2 |
| 2 | Skyrim.esm:06B2AF | NobleShelf01 | furniture/noble/nobleshelf01.nif | False | helstrom 2 |
| 2 | Skyrim.esm:024CA7 | CommonWardrobe01 | clutter/common/wardrobe01.nif | False | helstrom 2 |
| 2 | King of the Murkmire.esp:251447 | ALPAFurnCupboard01Misc | argonia/furniture/furncupboard01.nif | False | helstrom 2 |
| 2 | Journey to Baan Malur.esp:005A7F | SOMRShelfTall | morrowind/sheogorad/dagon fel/bookshelf.nif | False | helstrom 1, outpost-m13-m65 1 |
| 1 | Skyrim.esm:0C4BE3 | NobleWallShelf02 | furniture/noble/noblewallshelf02.nif | False | helstrom 1 |

## container

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 121 | Skyrim.esm:08771D | BarrelEmpty01 | clutter/barrel01.nif | False | helstrom 121 |
| 91 | Skyrim.esm:10C0E3 | Barrel02Static | clutter/barrel02.nif | False | helstrom 54, jal-veesa 5, outpost-m13-m65 14, outpost-m6-m66 1, tribal-camp-m2-m68 17 |
| 71 | Skyrim.esm:07A617 | CrateSmall03 | clutter/common/cratesmall03.nif | False | helstrom 63, outpost-m13-m65 8 |
| 60 | Skyrim.esm:0C2C05 | CrateSmall03Weathered | clutter/common/cratesmall03.nif | False | helstrom 56, jal-veesa 2, outpost-m6-m66 1, tribal-camp-m2-m68 1 |
| 47 | Black Marsh.esm:1C40C6 | 01foodbarrel2 | barrel01potatoes.nif | False | helstrom 47 |
| 46 | Skyrim.esm:01E3A3 | MeadBarrel01 | clutter/meadery/meadbarrel01.nif | False | helstrom 32, outpost-m13-m65 4, tribal-camp-m2-m68 10 |
| 36 | Skyrim.esm:0FC597 | ChestOpen | clutter/containers/chestopen01.nif | False | helstrom 36 |
| 36 | Black Marsh.esm:08ABAF | 0Kitchen | architecture/furniture/kitchenstoveandovencombo.nif | False | helstrom 36 |
| 36 | Black Marsh.esm:08ABA4 | 0cratesack | architecture/clutter and containers/crateandsack.nif | False | helstrom 36 |
| 30 | Skyrim.esm:07A619 | CrateSmall04 | clutter/common/cratesmall04.nif | False | helstrom 20, outpost-m13-m65 10 |
| 30 | Skyrim.esm:07A609 | CrateSmall02 | clutter/common/cratesmall02.nif | False | helstrom 20, outpost-m13-m65 10 |
| 27 | Skyrim.esm:07A60D | CrateSmallLong03 | clutter/common/cratesmalllong03.nif | False | helstrom 20, outpost-m13-m65 7 |
| 27 | Skyrim.esm:07A603 | CrateSmall01 | clutter/common/cratesmall01.nif | False | helstrom 18, outpost-m13-m65 9 |
| 23 | Skyrim.esm:07A60B | CrateSmallLong02 | clutter/common/cratesmalllong02.nif | False | helstrom 16, outpost-m13-m65 7 |
| 23 | Skyrim.esm:000845 | BarrelFood01 | clutter/barrel01.nif | False | helstrom 10, outpost-m13-m65 6, tribal-camp-m2-m68 7 |
| 22 | Skyrim.esm:0DAE80 | CommonCrate01 | clutter/common/commoncrate01.nif | False | helstrom 20, jal-veesa 1, outpost-m13-m65 1 |
| 21 | Black Marsh.esm:1C40D1 | 01foodbarrel3 | barrel01tomatoes.nif | False | helstrom 21 |
| 20 | Black Marsh.esm:16B74B | 01barrelCabbage | barrel01cabbages.nif | False | helstrom 20 |
| 20 | Black Marsh.esm:0A53BB | 001foodbarrel | barrel01cabbages.nif | False | helstrom 20 |
| 19 | Skyrim.esm:012FE7 | Basket01 | clutter/basket01.nif | False | helstrom 4, jal-veesa 13, tribal-camp-m2-m68 2 |
| 18 | Skyrim.esm:0B9FC9 | WallBasketLarge01 | clutter/wallbasketlarge01.nif | False | helstrom 18 |
| 17 | King of the Murkmire.esp:08EADB | BasketFish01Murkmire | argonia/clutter/basketcontainer.nif | False | helstrom 2, jal-veesa 14, outpost-m11-m63 1 |
| 16 | Skyrim.esm:10CD5B | BarrelFish01 | clutter/barrel01.nif | False | helstrom 15, outpost-m13-m65 1 |
| 13 | Skyrim.esm:0C2C1B | CrateSmallLong03Weathered | clutter/common/cratesmalllong03.nif | False | helstrom 8, jal-veesa 4, tribal-camp-m2-m68 1 |
| 13 | Skyrim.esm:097F54 | MiscSackLarge | clutter/containers/miscsacklarge.nif | False | helstrom 8, outpost-m13-m65 2, tribal-camp-m2-m68 3 |

## hearth/cooking

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 62 | King of the Murkmire.esp:1AD5F1 | ALPAFenceWoven03 | argonia/clutter/saxhleelfence02.nif | False | helstrom 3, jal-veesa 55, outpost-m11-m63 4 |
| 18 | King of the Murkmire.esp:1AD5F2 | ALPAFenceWoven04 | argonia/clutter/saxhleelfence01.nif | False | helstrom 2, jal-veesa 6, outpost-m6-m66 10 |
| 8 | King of the Murkmire.esp:1AD604 | CookingStand01WithStoneArgonian | clutter/woodfires/cookingstand02.nif | False | helstrom 1, jal-veesa 4, outpost-m11-m63 1, outpost-m6-m66 1, tribal-camp-m2-m68 1 |
| 5 | Skyrim.esm:054181 | SpitPotOpenLoose01 | clutter/woodfires/spitpotopenloose01.nif | False | helstrom 2, outpost-m13-m65 1, tribal-camp-m2-m68 2 |
| 3 | King of the Murkmire.esp:1AD605 | CookingStandArgonian | clutter/woodfires/cookingstand01.nif | False | helstrom 1, jal-veesa 2 |
| 2 | Skyrim.esm:108183 | CookingStand | clutter/woodfires/cookingstand01.nif | False | helstrom 1, jal-veesa 1 |
| 2 | Skyrim.esm:1018E2 | CookingStone01 | clutter/cookingstone01.nif | False | jal-veesa 2 |
| 2 | Skyrim.esm:054175 | SpitPotClosed01 | clutter/woodfires/spitpotclosed01.nif | False | tribal-camp-m2-m68 2 |
| 2 | King of the Murkmire.esp:0157FF | ALPAFenceWoven01 | argonia/clutter/fencewoven01.nif | False | jal-veesa 2 |
| 1 | Skyrim.esm:0997FF | SpitPotClosedLoose01AlchemyCommon | clutter/woodfires/spitpotclosedloose01.nif | False | tribal-camp-m2-m68 1 |
| 1 | Skyrim.esm:054174 | SpitPotClosedLoose01 | clutter/woodfires/spitpotclosedloose01.nif | False | outpost-m13-m65 1 |
| 1 | Skyrim.esm:054173 | SpitPotOpen01 | clutter/woodfires/spitpotopen01.nif | False | tribal-camp-m2-m68 1 |
| 1 | Skyrim.esm:035F50 | Spit01 | clutter/woodfires/spit01.nif | False | tribal-camp-m2-m68 1 |
| 1 | King of the Murkmire.esp:1AD60D | SpitPotOpen01Argonian | clutter/woodfires/spitpotopen01.nif | False | jal-veesa 1 |

## boat

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 305 | Skyrim.esm:04F8F6 | ShipWoodBeamStraight01 | dungeons/ship/clutter/shipwoodbeamstraight01.nif | False | helstrom 204, outpost-m13-m65 101 |
| 98 | Skyrim.esm:04F8F4 | ShipWoodWall01 | dungeons/ship/clutter/shipwoodwall01.nif | False | helstrom 66, outpost-m13-m65 32 |
| 51 | Skyrim.esm:04F8F3 | ShipWoodWall02 | dungeons/ship/clutter/shipwoodwall02.nif | False | helstrom 34, outpost-m13-m65 17 |
| 49 | King of the Murkmire.esp:198CE2 | MurkmirePlank05 | argonia/blackwood/shipplank02.nif | False | helstrom 1, jal-veesa 48 |
| 15 | Skyrim.esm:04F8F7 | ShipWoodBeamStraight02 | dungeons/ship/clutter/shipwoodbeamstraight02.nif | False | helstrom 10, outpost-m13-m65 5 |
| 12 | Skyrim.esm:02BD92 | ShipAnchorChain01 | dungeons/ship/questitems/shipanchorchain01.nif | False | helstrom 8, outpost-m13-m65 4 |
| 9 | HearthFires.esm:003035 | BYOHMaterialFittingsIron | _byoh/clutter/house crafting/ironfittings01.nif | False | helstrom 9 |
| 7 | HearthFires.esm:00300F | BYOHMaterialNails | _byoh/clutter/house crafting/nail01.nif | False | helstrom 7 |
| 6 | Skyrim.esm:04F8EC | ShipWoodplanks04 | dungeons/ship/clutter/shipwoodplanks04.nif | False | helstrom 4, outpost-m13-m65 2 |
| 5 | King of the Murkmire.esp:0AAE85 | CraftingTanningRackScaleMarker | argonia/clutter/tanningrackmarker.nif | False | helstrom 2, jal-veesa 1, outpost-m6-m66 1, tribal-camp-m2-m68 1 |
| 5 | King of the Murkmire.esp:0413EF | MurkmirePlank04 | argonia/blackwood/shipplank02.nif | False | jal-veesa 2, outpost-m6-m66 3 |
| 4 | King of the Murkmire.esp:16B9CA | ALPABoat02 | argonia/blackwood/boat01.nif | False | helstrom 1, jal-veesa 2, tribal-camp-m2-m68 1 |
| 3 | Skyrim.esm:04F8E9 | ShipWoodplanks01 | dungeons/ship/clutter/shipwoodplanks01.nif | False | helstrom 2, outpost-m13-m65 1 |
| 3 | Skyrim.esm:04F8CC | ShipLargeInside01 | dungeons/ship/shiplargeinside01.nif | False | helstrom 2, outpost-m13-m65 1 |
| 3 | Skyrim.esm:02BD90 | ShipAnchorWoodhole01 | dungeons/ship/questitems/shipanchorwoodhole01.nif | False | helstrom 2, outpost-m13-m65 1 |
| 3 | Skyrim.esm:02BD8F | ShipAnchorWheel01 | dungeons/ship/questitems/shipanchorwheel01.nif | False | helstrom 2, outpost-m13-m65 1 |
| 3 | Skyrim.esm:01B00D | SkillSpeechcraft1 | clutter/books/basicbook05.nif | False | helstrom 2, outpost-m13-m65 1 |
| 2 | ccBGSSSE001-Fish.esm:000CC7 | ccBGSSSE001_WoodenModelShip | creationclub/bgssse001/clutter/eej_woodenmodelship.nif | False | helstrom 1, jal-veesa 1 |
| 2 | Skyrim.esm:0C227B | ShipDoor01Load | dungeons/ship/shipdoor02.nif | False | helstrom 1, outpost-m13-m65 1 |
| 2 | Skyrim.esm:04F8ED | ShipWoodbeam01 | dungeons/ship/clutter/shipwoodbeam01.nif | False | helstrom 2 |
| 2 | Skyrim.esm:02834E | ShipTrapdoor01 | dungeons/ship/shiptrapdoor01.nif | False | helstrom 1, tribal-camp-m2-m68 1 |
| 2 | Skyrim.esm:026FC2 | ShipLargeKatariahInside01 | dungeons/ship/shiplargekatariahinside01.nif | False | helstrom 2 |
| 2 | King of the Murkmire.esp:16B9CC | ALPABoat03 | argonia/blackwood/boat02.nif | False | helstrom 1, jal-veesa 1 |
| 2 | King of the Murkmire.esp:0F2695 | ShipWheelHangingStatic | dungeons/ship/questitems/shipwheelbreak01.nif | False | jal-veesa 2 |
| 2 | HearthFires.esm:003011 | BYOHMaterialHinge | _byoh/clutter/house crafting/hinge01.nif | False | helstrom 2 |

## shrine

| uses | key | edid | model | nordic | per place |
|---|---|---|---|---|---|
| 4 | Skyrim.esm:0722DA | SShrinelSec01 | architecture/solitude/interiors/sshrinelsec01.nif | True | helstrom 4 |
| 4 | Skyrim.esm:0722D8 | SShrinelFir01 | architecture/solitude/interiors/sshrinelfir01.nif | True | helstrom 4 |
| 2 | Skyrim.esm:0722DB | SShrinelSec02 | architecture/solitude/interiors/sshrinelsec02.nif | True | helstrom 2 |
| 2 | Skyrim.esm:0722D6 | SShrinelFir02 | architecture/solitude/interiors/sshrinelfir02.nif | True | helstrom 2 |
