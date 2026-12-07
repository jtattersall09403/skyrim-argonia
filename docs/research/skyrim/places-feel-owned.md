# How Bethesda makes a place read as belonging to whoever rules it (Skyrim.esm + Update.esm)

Measured 2026-12-07 with a throw-away Mutagen reader (not kept) over Skyrim.esm and Update.esm, latest record wins: 713,023 placed refs, 17,682 cells, 1,087 factions, 5,120 NPC_, 481 outfits, 638 locations. Dialogue is read from /home/ubuntu/argonia-private/dialogue/skyrim/infos.jsonl (31,604 INFOs of the two files). The DLC plugins are not read. No dialogue text is copied here.

Live docs that already cover part of this: docs/research/skyrim/town-life.md (section 2 guards and patrols, section 5 crime factions, section 4 beds), routines-and-locks.md (locks, ownership), living-towns.md (section 2 identity, section 14 rank), people-in-places.md (section 13 signs; says only "city and hold banners are another 2,500 refs"). This study confirms town-life section 5 (hold crime factions carry no rival relations) and supplies what those leave out: banners per hold and per kind, how the civil war swaps them, guard outfits per hold, the guard dialogue conditions, the ownership counts and the scale by kind of place.

Terms. REFR = a placed object, ACHR = a placed actor. "Settlement" = the nearest location in a cell's location chain that carries a location-type keyword (LocTypeCity, Town, Settlement, MilitaryFort, BanditCamp ...). A hold is the location named `<Hold>HoldLocation`; every settlement's ParentLocation chain ends in one (e.g. RiverwoodLocation -> WhiterunHoldLocation, 17 settlements named in the study).

## Findings first

1. A hold's identity is mostly a texture on one shared banner mesh plus a hold-named set of guard gear plus a hold-named crime faction. It is not a set of special buildings. 9 holds have 9 crime factions, 9 guard outfits, 9 helmet lists, about 9 cuirass/shield pairs; the banner is `CityBanner<Hold>01` (a MoveableStatic using `Clutter\Banners\GenericBannerRed01.nif` with its own texture set) in 5 of them and a hold-named custom mesh in the other 4.
2. A ruler's banners are mostly indoors: Windhelm's 66 banner refs are all interior (palace), Markarth's 10 `MarkarthBanner01` all interior, Whiterun 55 of 71 `CityBannerWhiterun*` interior, Riften 26 of 35, Solitude 4 of 18 (exterior 14: Solitude flies its flags outside).
3. Towns and villages have almost no ruler banners and, in peacetime, almost no guards: 0 banners in Riverwood, Rorikstead, Shor's Stone and Karthwasten; guards in towns: 89 of 90 exist only as civil-war garrison refs (the other is 1 at Dragon Bridge); in villages 10 of 18. Ownership is not rare in small places though: Riverwood has 102 owned refs; what is owned is households and shops, not the ruler.
4. Guards never test what the player belongs to. 0 of 437 guard lines test a faction of the player. They test the guard's own faction (hold, civil-war side), where they stand, quest stage, crime gold, race, sex, what the player wears.
5. Players' membership shows up in the talk of the guild's own people (Companions 60 INFOs, College 66, Thieves Guild 48, Orc-friend 42), not in city guards or shopkeepers.
6. The civil war is a pair of enable markers per place: 5,320 refs hang from markers named CW*; the guards of a hold are two full copies (Imperial / Stormcloak), one enabled.
7. Law is the same number in every hold (murder 1000, assault 40, trespass 5, pickpocket 25 ...). Only the Reach differs. What differs per hold is who arrests you and in what colours.

## 1. Banners

Mechanism. A banner is a REFR whose base is a STAT or MSTT named `*Banner*`. Identity = the MSTT's alternate-texture (MODS) entry on one mesh, or a separate mesh. Swapping on the civil war = REFR with an XESP enable parent that is an XMarker named `CWGarrisonEnableMarker<Imperial|Sons><Place>` / `CWIntClutterEnable<Imp|Sons|Monster><Fort>NN`; XESP flag "SetEnableStateToOppositeOfParent" gives the default (bandit) state. 2,378 banner refs in all; 538 have an enable parent.

Hold banners (own texture on the shared mesh, base editor id (form id)):
- Whiterun: CityBannerWhiterun01 (0D2025), 02Inside (0DEE4F), 03 (0D2027), 01Inside (0DEE46), 01InsideTall (0DEE54): 71 refs (55 interior, 16 exterior). Jorrvaskr's own banner WRJovaskrBanner01 (078020) / 02 (0BBCE8): 40 refs, 34 inside the hall.
- Solitude: CityBannerSolitude01-03 (0D2035-0D2037) 18 refs (14 exterior) plus the S-series imperial banners SBannerlTall01 64, SBannerlMid01 40, SBannerlong01 21, SBannerPost01 24 (about 150).
- Windhelm: WHStormcloaksfancybanner01 (0C10D4) 30 and ...trim01 (0C10D8) 36, all interior; none swap (Windhelm's guard markers swap, its banners do not).
- Markarth: MarkarthBanner01 (10EA43) 10, all interior, plus 32 DweBanner01 (the city's Dwemer look).
- Riften: CityBannerRiften01/02 (0D2039/3A) 35, RTBannerAnchor01 40, TempleBannerRiften01 (0EB389) 10 (the Temple of Mara), TGBanner01 8 (Thieves Guild).
- Four small holds, one banner each: CityBannerFalkreath01 (0D2029) 14, CityBannerDawnstar01 (0D203E) 4, CityBannerHjaalmarch01 (0D202D) 4 (Morthal), CityBannerWinterhold01 (0D2031) 4. A hold's town has 4 flags, a capital 35 to 150.
- Generic coloured banners any place may use: GenericBannerRed/Blue/Green/Yellow 01-04 (0D2007-0D2020) 300+ refs; they are decoration, not rule.

Faction banners, each its own record family: College of Winterhold WinterholdBanner01 (109676) + WinterholdBannerPost01 (10967C) 35 + 35 (all in the college halls, 4 exterior); Dark Brotherhood DBBannerAnim01/02 + DBBannerAnchor 82 (Falkreath sanctuary 34, Dawnstar 44); Thalmor ThalmorsBanner01 (0FED43) 14 + ThalmorsBannerRod01 (0FEDEE) 14, all in the embassy; Thieves Guild TGBanner01 (0F7F47) 8, all in the guild halls; Nightingales NightingaleBanner* 25 (Nightingale Hall, Twilight Sepulcher); Mythic Dawn 12; Companions: no own banner, they use the Whiterun Jorrvaskr banner family; Imperial and Stormcloak soldier banners CivilWarBannerImp01-04 (097ED9 ...) 182 refs, CivilWarBannerStorm01-04 (02BEBB ...) 122, CivilWarBanner01/02 (060166/060165) 96 neutral (bandit-held) refs.

Per settlement (banner refs, how many swap with the war):
- Capitals: Solitude 170 (48 with an enable parent), Riften 112 (30), Whiterun 129 (6), Windhelm 64 (0), Markarth 46 (0).
- Towns: Falkreath 36 (0), Dawnstar 22 (5), Morthal 10 (0), Winterhold 10 (0), Dragon Bridge 12 (0), Riverwood 0, Rorikstead 0, Ivarstead 1, Shor's Stone 0, Karthwasten 9 (0), Kynesgrove 0.
- Forts: Greymoor 75 (74), Dunstad 75, Greenwall 78, Snowhawk 39 (30), Neugrad 45, Sungard 15 (12), Amol 9 (9), Hraggstad 9 (9), Kastav 9. Fort banners are a trio: CivilWarBannerImp (Imperial-held), CivilWarBannerStorm (Stormcloak-held), CivilWarBanner (bandit-held), each under its own enable marker. Fort Hraggstad and Fort Amol use the 04 variants (3 + 3 + 3).
- Who is under the capital swap: Riften 5 Imperial banner refs against 5 Stormcloak refs (the Stormcloak side re-shows CityBannerRiften01); Solitude 2 against 4; Whiterun 2 against 2. The bulk of a capital's banners do not change.

How the swap is done: a quest script enables one of each pair of XMarkers. For a fort the markers are `CWIntClutterEnableImp<Fort>01..03`, `...Sons...`, `...Monster...`; the three sets carry everything that makes the fort read as someone's: banners, dummies with helmets and cuirasses (CWDummyHelmetSons, CWDummyBootsImperial), a treasure chest (TreasCWSonsChest / TreasCWImperialChest), tents. 120 refs hang from one fort's monster marker, 205 at Kastav.

## 2. Guard dialogue by hold and by ruler

The record chain on a guard NPC_ (413 guard NPC_ with Guard in the editor id, 113 of the 119 unspecific ones are templates):
- IsGuardFaction (086EEE), GuardDialogueFaction (02BE3B), a hold crime faction (the player's bounty goes to it), a hold guard faction for the 10 places that have one: Whiterun 02BE39, Solitude 02EBEE, Windhelm 0D27F3, Riften 0D27F2, Markarth 018AAC, Falkreath 02EBEC, Dawnstar 03B693, Dragon Bridge 02EBED, Karthwasten 0242B2, Haafingar 0367BA; plus Soljund 061369, Kolskeggr 01FD6B, Cidhna Mine 04E852.
- Hold crime factions (9): CrimeFactionWhiterun 0267EA, Haafingar 029DB0, Reach 02816C, Rift 02816B, Eastmarch 0267E3, Falkreath 028170, Winterhold 02816F, Pale 02816E, Hjaalmarch 02816D; also CrimeFactionImperial 028848 and CrimeFactionSons 028849 for the war's side, CrimeFactionOrcs 028713.
- Each guard exists as a base template and as Imperial and Stormcloak copies (names like GuardWhiterunImperialDragonsreach / GuardWhiterunSonsJail); the copies add CWImperialFaction 02BF9A or CWSonsFaction 02BF9B, CWImperialFactionNPC / CWSonsFactionNPC, and CrimeFactionImperial / CrimeFactionSons.
- Guards per hold (guard NPC_ counts): Riften 72, Whiterun 53, Windhelm 33, Solitude 26, Markarth 25, Dawnstar 16, Morthal 10, Falkreath 10, Ivarstead 10, Winterhold 9, Shor's Stone 8, Riverwood 6, Rorikstead 4, Karthwasten 3.

Guard lines: 437 INFOs are guard lines (speaker in GuardDialogueFaction, or GetIsVoiceType a guard voice, or quest DialogueGuardsGeneral). Almost all are the guard's own unprompted greeting (category Misc, Mutagen subtype RechargeExit: 280 of 294 in DialogueGuardsGeneral).
- Conditioned on a hold: 190 lines carry a hold GuardFaction or hold CrimeFaction test (GetInFaction on the speaker). By hold: Whiterun 51, Markarth 37, Solitude 35, Riften 33, Windhelm 27, Dawnstar 7, Dragon Bridge 4, Haafingar 4, Falkreath 4, Karthwasten 0. So five capitals have 183 lines of their own, the small holds 19. 
- Shared pool: DialogueGuardsGeneral 294 INFOs, with a faction test (GetInFaction 411 conditions) and a voice test (GetIsVoiceType 154); other functions: GetStageDone 91, GetEquipped 77 (what the player wears), GetStage 49, GetQuestCompleted 36, GetPCIsRace 25, GetInCurrentLoc 18 (e.g. DawnstarLocation 9, WinterholdHoldLocation 5), GetCurrentTime 12, GetInCell 11. The guard talks to what the player wears and is (race, quest progress, a famous deed), and where it stands (hold location).
- Per-capital quest files: DialogueWhiterun 17, DialogueRiften 22, DialogueMarkarth 20, DialogueSolitude 15, DialogueWindhelm 14, DialogueDawnstar 7, each with its own hold GuardFaction condition.
- Civil war: 90 guard lines mention a CW side or the Imperial/Stormcloak crime faction; 6 lines CWSharedInfos. Test functions: GetInFaction of CWImperialFaction / CWSonsFaction on the speaker, GetStageDone of the CW quest, and GetKeywordDataForLocation(<Hold>HoldLocation, CWOwner) (12 conditions in guard lines, 4 per hold in the "How goes the war?" family).
- By the jarl: 0 guard lines name a jarl in a condition; 25 guard-line condition sets name a specific guard actor (GetIsID GuardRiftenImperialKeepPrison01 13, GuardRiftenSonsKeepPrison01 13, GuardWhiterunImperialGate 12, GuardWindhelmSonsGateMain 4, GuardMarkarthImperialMuseum 4). Guards do not know their jarl by identity; the ruler's name comes through the hold test and the war side.
- Gate guards at Whiterun: DialogueWhiterunGuardGateStop 12 INFOs (a scene when the dragon-time stops the player).
- Arrest: DialogueCrimeGuards 85 INFOs (category Topic Custom 65). Conditions: GetInFaction 69, GetCrimeGold 33, GetStageDone 28, GetAlarmed 20, GetDaysInJail 6, IsTrespassing 5. Hold crime factions tested: Reach 18, Whiterun 4, Haafingar 4, Winterhold 3, Rift 3, Eastmarch 3, Pale 2, Falkreath 2, Hjaalmarch 2, plus CWImperialFaction 10 and CWSonsFaction 10 (each guard side has its own arrest lines), ThievesGuildFaction 4 (guards treat a guild member's crime differently).
- The Thane lines: 20 INFOs with the prompt "I'm the Jarl's Thane. I demand you let me go at once." (DialogueCrimeGuards): one per hold-and-side pair (9 holds x CW sides, 10 Imperial, 10 Sons); thaneship is read from a VM variable of the quest FavorJarlsMakeFriends (GetVMQuestVariable, 20 conditions), not from a faction.

## 3. Lines to the player by faction, rank and deed

Only the guild's own people test the player's membership. Test = GetInFaction or GetFactionRank, run on the player (RunOn Target or Reference in the dialogue, i.e. the one being spoken to).
- Companions (CompanionsFaction 048362): 60 INFOs. 37 conditions "is a member", 23 "is not", rank tests 15 (rank 3 = the Harbinger's room has 7). Quest DialogueCompanionsJorrvaskr 71 of the conditions; all but 5 are greetings.
- College of Winterhold (CollegeofWinterholdFaction): 66 INFOs, mostly rank: GetFactionRank = 6 (the Arch-Mage) 35, below 6 11; GetInFaction 13; quest DialogueWinterholdCollege 48. Greetings change with rank, ending in the Arch-Mage's title.
- Thieves Guild (ThievesGuildFaction 029DA9): 48 INFOs, member 35 / not member 13; Riften quests DialogueRiften 15, FreeformRiften22 15, DialogueRiftenMaul 7; the guards' arrest line has 4 guild-aware INFOs (see section 2).
- Orc strongholds (OrcFriendFaction): 42 INFOs, friend 22 / not friend 21; quests DialogueOrcs 28, DialogueDushnikhYal 5, DialogueMorKhazgur 4, DialogueTrainers 4. The stronghold's own people are the only townsfolk who refuse or admit by a faction of the player.
- Dark Brotherhood: 192 INFOs mention it, 0 as a player-faction test (the brotherhood tests quest stage).
- Civil war side of the player: CWImperialFaction 30 and CWSonsFaction 30 INFOs, 25-27 positive (a soldier greets as an ally of the same side), run on the player; most are in MQ302, CWSiege, MQ201Party.
- Thane of a hold: "Thane" occurs in 28 INFOs (FreeformRiftenThane 22 for Riften's own thane quest). No global per hold was found; the test is a quest variable (see section 2).
- Dragonborn: the title appears in 20 INFOs, all BardSongs. Guards do not greet the Dragonborn differently.
- Guard lines test the player's gear and race: GetEquipped 77 and GetPCIsRace 25 inside DialogueGuardsGeneral. They never test a guild membership (0 of 437).
- Ragged Flagon refusal: not measured as a line; the Flagon is a public cell (see section 6) behind a door; TGRShell 488 and TGDialogue 225 INFOs are the guild's own talk.

## 4. Faction relations (FACT XNAM)

Of 1,087 factions, 388 carry any relation line (35.7%); 1,036 relation lines in all: Friend 348, Ally 317, Enemy 302, Neutral 69. Engine meaning: Enemy and Ally/Friend feed combat (who attacks whom, who comes to help) and the player's reaction-based assist; relations are not read for crime or greetings. 
- The nine hold crime factions have exactly 2 relation lines each, both Enemy toward PlayerWerewolfFaction and VampirePCFaction. No hold is Enemy or Ally to another hold; there is no inter-hold hostility record. The hold guard factions (GuardFactionWhiterun, Solitude, Windhelm, Riften, Falkreath, Dawnstar, Dragon Bridge, Haafingar, Karthwasten) have 0 relation lines; GuardFactionMarkarth has 7 (Ally to its own wizards).
- War sides: CWImperialFactionNPC 01C9FC: Friend GovImperial, Enemy CWSonsFactionNPC, Enemy DragonFaction; CWSonsFactionNPC 01C9FD the mirror. CWImperialFaction 02BF9A: Ally to itself, Friend CWImperialAlly, Ally CWSurrenderTemporaryAllies; the Sons mirror 02BF9B. So the war is two mutual-enemy faction pairs, not a relation table between holds.
- Guild factions: CompanionsFaction 048362 5 relations (Enemy to WERJ10EnemyFaction, ghost and giant-hunt factions; Friend SilverHandFactionPacified), SilverHandFaction 0AA0A4 Enemy to Companions and to the player, ThievesGuildFaction 029DA9 1 (Ally to itself), DarkBrotherhoodFaction 01BDB3 2 (Ally to itself and to the sanctuary family), ThalmorFaction 039F26 9 relations (Friend to PenitusOculatus; Enemy to its own MQ201 enemy faction; Ally to Northwatch), VigilantOfStendarrFaction 0B3292 10 (Enemy to vampires, ghosts, skeletons, necromancers), ForswornFaction 043599 9, BanditFaction 01BCC0 15, PlayerFaction 000DB1 85 (every "hates the player" faction relates here).
- Crime flags on guild factions: ThievesGuildFaction crime faction and DarkBrotherhoodFaction carry IgnoreMurder, IgnoreAssault, IgnoreStealing, IgnoreTrespass, DoNotReportCrimesAgainstMembers (their members are not reported); CompanionsFaction has DoNotReportCrimesAgainstMembers; ThalmorFaction has all the Ignore flags (a Thalmor is not turned in for crime).

## 5. Ownership

Mechanism: the XOWN field of a REFR (owner: faction or NPC), XRNK (minimum rank, 4 refs in the game have one), and a CELL's XOWN (cell owner; with "public area" flag set it is not a trespass zone). 7,913 refs carry an owner: 5,500 a faction, 2,413 an NPC or the player. Only 4 refs in the whole game require a rank (rank 6). Faction owners read as: the building's household or shop faction (ServicesRiverwoodRiverwoodTrader 41, HonningbrewMeaderyFaction 68, TG04EastEmpireFaction 503, KhajiitCaravanFaction 203), then the ruler's: 

Ruler-owned factions (ref counts): MarkarthJarlOwnershipFaction 140, MarkarthCastleServantsFaction 139, MarkarthHousecarlOwnershipFaction 37, MarkarthStewardOwnershipFaction 30, DawnstarJarlOwnershipFaction 47, DawnstarHousecarlOwnershipFaction 33, GuardFactionWhiterun 22, GuardFactionSolitude 22, GuardFactionDawnstar 17, GuardFactionMarkarth 16, GuardFactionWindhelm 12, SolitudeBluePalaceServants 15, DragonsreachOccupants 5, plus Job faction owners JobJarlFaction 8, JobHousecarlFaction 8, JobStewardFaction 4, JobCourtWizardFaction 5. All of these together are 634 of 7,913 owned refs (8%). So Skyrim marks a ruler's rooms by who owns the bed and chest, a few hundred refs per palace, not by a hold-wide system.

Interior cells: 621 interior cells; 230 have a cell owner (200 faction, 30 NPC); 133 are public; 87 owned and public; 143 owned and not public (trespass zones); 345 not owned and not public.

Named halls (refs / owned / beds / chests / locked doors):
- Dragonsreach (WhiterunDragonsreach, cell owner DragonsreachOccupants 065794): main hall 1,440 refs, 31 owned (FarengarSecretFire 17, WhiterunDragonsreachServants 9); Jarl's Quarters 961 refs, owned by DragonsreachOccupants, WhiterunJarlOwnershipFaction, Hrongar, Proventus, Fianna; Basement owned by DragonsreachBasementGuards 065795 (10 beds etc. owned by GuardFactionWhiterun).
- Whiterun guard house WhiterunGuardHouse: cell owner GuardFactionWhiterun 02BE39, public area, 4 beds all owned by that faction.
- Jorrvaskr: cell owner CompanionsFaction. Hall 727 refs, 94 owned (VignarBrillFaction 90). Basement (the living quarters) 1,082 refs, 471 owned (CompanionsHarbingerFaction 141, Skjor 82, Farkas 75), 13 beds of which 8 owned by CompanionsFaction, 14 doors with 5 locked (Expert, owner CompanionsHarbingerFaction): the Harbinger's room is the locked one.
- College of Winterhold: halls owned by named masters or the College (Arcanaeum UraggroShub; Hall of Attainment 192 owned by Arniel Gane 43, Tolfdir 36, Enthir 29; Hall of Countenance 248 owned); Arch-Mage quarters cell owner CollegeofWinterholdArchMageFaction 103372, 2 locked doors with key CollegeArchMageKey (4 locked doors in all).
- Thieves Guild: RiftenRaggedFlagon (cell owner RiftenRaggedFlagonFaction 0A2522, public, 826 refs, 19 owned: Vekel 6) and RiftenThievesGuildHeadquarters (cell owner ThievesGuildFaction, not public, 824 refs, 31 owned, 20 beds owned by the members themselves: Brynjolf 2, Rune 2, Niruin 2 ...; 1 locked door).
- Riften Mistveil Keep: cell owner RiftenMistveilKeepFaction 0A251F; keep 733 refs, 47 owned (ServicesRiftenWylandriahVendor 24, JobHousecarlFaction 5, JobCourtWizardFaction 5); the Jarl's chambers: JobJarlFaction owns a bed; barracks: 10 beds, 8 owned by IsGuardFaction.
- Solitude Blue Palace: cell owner SolitudeBluePalaceFaction 0C13D0, public, 2,120 refs, 55 owned (SolitudeBluePalaceServants 15, ServicesSolitudeSybilleStentor 14); beds 13 (6 owned by the palace faction, Elisif's own by her NPC). Castle Dour: owner SolitudeCastleDourFaction, public, 9 of 11 beds owned by GuardFactionSolitude.
- Black-Briar Manor: owner RiftenBlackBriarHouseFaction, not public, 4 doors locked Expert with key RiftenBlackBriarManorKey (the household faction owns them).

Pattern: the owner of a ruler's room is the role (JobJarlFaction, JobHousecarlFaction, JobStewardFaction, JobCourtWizardFaction), the hold's servants faction or the guard faction, set per bed and chest, with the cell owner set to the building's faction and the cell flagged public. A member's own bed belongs to the member or to the house faction, never a rank.

## 6. Who may enter

- 595 locked doors (REFR of a door with a lock level): Adept 229, 255 ("needs key") 127, Apprentice 107, Expert 98, Master 26, Novice 8; 292 name a key; 134 have an owner (115 a faction). Keys by name show hold law: dunSolitudeJailKey 6, dunRiftenJailKey 6, WhiterunJailKey 4, WindhelmJailKey 4, MarkarthKeepKey 4, MarkarthMuseumKey 4, MarkarthLaboratoryKey 5, CollegeArchMageKey 4, RiftenBlackBriarManorKey 4, SolitudeHouseKey 3, FortSnowhawkJailKey 4, FortSungardJailKey 3. Each hold has its jail key; jails are its own ring, not a door lock by the player's faction.
- Doors owned by a faction: GuardFactionSolitude 6, GuardFactionWhiterun 5, CrimeFactionRift 5, CompanionsHarbingerFaction 3, MarkarthWizardFaction 3, ThalmorFaction 3, PlayerFaction 6 (the player's houses), Markarth household factions 4, 3 ... These are the "members' doors".
- Trespass: a cell owner without the public flag. 143 cells. Entering one is a trespass crime (hold crime faction value 5 gold) for any actor who sees it.
- The member's key is given by the joining quest, not by the rank test; only 4 refs in the game test a rank.
- No ordinary service door or street in a city tests membership: no city shop, inn or gate was found conditioned on a player faction.

## 7. Uniforms and gear

Mechanism: NPC_ DOFT -> OTFT with ARMO and leveled items; per hold. Guard outfits (OTFT editor id: items):
- Whiterun GuardWhiterunOutfit: OutfitListGuardWhiterun (a leveled list); Riften GuardOutfitRift: ArmorGuardCuirassRiften, ArmorStormcloakBoots, ArmorGuardShieldRiften, OutfitListHoldGuardHelmetsRift; Windhelm GuardWindhelm: ArmorStormcloakBoots/Cuirass/Gauntlets, ArmorGuardShieldEastmarch, OutfitListHoldGuardHelmetsEastmarch; Solitude ArmorHaafingarAllOutfit: ArmorGuardShieldSolitude, ArmorGuardCuirassSolitude, ArmorImperialGauntlets, ArmorImperialBoots, OutfitListHoldGuardHelmetsHaafingar; Markarth ReachHoldGuardOutfit: ArmorGuardCuirassMarkarth, ArmorGuardShieldMarkarth, boots and gauntlets Stormcloak, OutfitListHoldGuardHelmetsReach; Pale GuardPaleOutfit; Hjaalmarch GuardOutfitHjaalmarch; Falkreath GuardFalkreathOutfit (OutfitListGuardFalkreath); Winterhold GuardWinterholdOutfit (OutfitListGuardWinterhold).
- So the hold shows on the cuirass, the shield and the helmet (per-hold ARMO); boots and gauntlets are the ruling side's shared pieces (Stormcloak in the Stormcloak-leaning holds, Imperial in Haafingar).
- Villages wear their hold's outfit: Riverwood and Rorikstead GuardWhiterunOutfit; Ivarstead and Shor's Stone GuardOutfitRift; Karthwasten ReachHoldGuardOutfit; Dragon Bridge ArmorHaafingarAllOutfit. A village has no uniform of its own.
- War side: GuardImperialOutfit (OutfitListGuardImperial), GuardSonsOutfit (OutfitListGuardSons), soldiers CWSoldierImperialSoldierOutfit, CWSoldierSonsSoldierOutfit; the CW copies of a hold's guards wear the side's outfit instead of the hold's.
- Faction outfits: Thalmor ThalmorArmorWithHelmetOutfit (LItemThalmorArmorWithHelmetBest); Companions ArmorCompanionsAllOutfit + 2 variants; College CollegeNovice/Adept/Expert/Master x 5 schools (about 36 outfits: the rank is the robe); Thieves Guild 16 named outfits (one per member: ThievesGuildBrynjolfOutfit, ...Mercer, ...Vex, ...Delvin); Penitus Oculatus 2; Blades 2; Vigilants of Stendarr 4; Cidhna Mine guards CidhnaMineGuardOutfit (steel, no helmet); Beggar / Prisoner outfit is the jail outfit (BeggarOutfit for 8 hold crime factions, PrisonerOutfit for Reach).
- The College is the rank-by-clothing case: 5 schools x 4 ranks x hood/no hood; a member's rank is readable at a glance.

## 8. Shop and service access by membership

- Services are owned by the shop faction (ServicesX), not by the hold; 5,500 faction-owned refs, most of them shops.
- Trainers and merchants gated by player faction: DialogueTrainers 70 INFOs, of which 5 test College rank and 4 OrcFriend. Orc strongholds sell to friends only (42 INFOs, 21 positive / 21 negative tests). College trainers: the 5 College-rank tests in DialogueTrainers are the whole of it.
- The Ragged Flagon fence and the guild's training: not measured at the record level (vendor data is present on every faction record in Mutagen's reader, so the vendor flag cannot separate fences; the gating is in dialogue and quest stage).
- Housing: HousePurchase 128 INFOs, aliases WhiterunDoor, WindhelmDoor, MarkarthDoor, RiftenCityDoor, SolitudeFrontDoor ...; 120 of these are conditioned on JobStewardFaction: the steward sells the house, and the quest has no hold-specific form, it fills a door alias.

## 9. Idle talk and rumours about the ruler

- Lines mentioning a jarl, steward, housecarl, thane or "hold": 1,231 INFOs; per town quest: Whiterun 56 of 605 lines, Windhelm 48 of 439, Solitude 41 of 577, Markarth 39 of 395, Riften 38 of 649, Falkreath 38 of 182, Dawnstar 25 of 129, Morthal 16 of 117, Winterhold 9 of 123, Rorikstead 3 of 48, Dragon Bridge 1 of 57; Riverwood (own quest has 0), Ivarstead 0 of 87, Karthwasten 0 of 27, Shor's Stone 0 of 35, Kynesgrove 0 of 34. Capitals mention the ruler in 6 to 11% of their lines (Riften 5.8, Solitude 7.1, Whiterun 9.3, Markarth 9.9, Windhelm 10.9); mid towns more (Falkreath 21, Dawnstar 19, Morthal 14, Winterhold 7); villages 0 to 6 (Rorikstead 6, Dragon Bridge 2, others 0).
- 349 town-talk INFOs (quests named Dialogue<Place>) are conditioned on the civil war: Solitude 55, Morthal 45, Markarth 41, Windhelm 34, Whiterun 32, Winterhold 31, Dialogue Generic 21, Riften 21, Stonehills 16. Tests: the CW quest stage, a side faction, GetKeywordDataForLocation(<Hold>HoldLocation, CWOwner).
- "How goes the war?" (32 INFOs, quest CW): the one question asked of any town's people, answered by the city leader (GetIsID GeneralTullius 16 / Ulfric 16) conditioned on CWOwner of each hold (4 per hold x 7 holds + 2 x 2 holds).
- Rumours: 50 INFOs; "What's the word around town?" 9; Riften 9, Dawnstar 4.
- Speaker-is-a-jarl: JobJarlFaction on the speaker in 135 INFOs (MS14 28, FreeformRiftenThane 22, DialogueWindhelm 12, DialogueWhiterun 9, DialogueRiften 8); steward lines 149 (HousePurchase 120); housecarl 9 (Riften 8); court wizard 3 (all DialogueGeneric).
- GetInCurrentLoc on a hold location is in 126 INFOs (CWSiege 31, then the radiant CR quests 9 each: the war's hold-by-hold counters).

## 10. Quest hooks from the ruler's people

- BQ01-BQ04 (0BD77F, 0BD78C, 0CBA9A, 095125): four copies of one bounty quest, each with 11 aliases Location, LocationCenterMarker, Hold, Jarl, Steward, Innkeeper and so on, with 3 INFOs apiece and shared BQShared 2: one generic quest form that fills a hold by alias, 4 can run at once; no hold has a quest of its own.
- FavorJarlsMakeFriends 087E24: one quest, starts on any speaker in JobJarlFaction (the Jarl's favour, the way to become Thane).
- HousePurchase 0A7B33: 16 aliases (5 door aliases), 128 INFOs.
- FreeformRiftenThane 065BDF: Riften's thane quest (jarl aliases Laila and Maven, steward aliases Anuriel and Hemming; 22 INFOs); the only per-hold thane quest of the 9 holds in these two files, the others use the favor chain.
- Radiant jobs: Favor* (about 30 quests, 250 INFOs, from the favor jobs of Whiterun's Honningbrew or the Windhelm shop, not the ruler); FavorJobs* 28.
- The jarl's housecarl: JobHousecarlFaction owns 8 beds; HousecarlRiften and others have their own crime factions (HousecarlWhiterunCrimeFaction 10336E, HousecarlSolitude 10336D, Windhelm 10336F, Riften 10336C, Markarth 10336B; these are the Hearthfire follower records).

## 11. Anything else that reads as someone's

- Throne: NorThroneSTATIC / NorThroneShadow in each jarl's hall, 205 throne refs across the game; the court is a set of three role beds, role-owned (Jarl, housecarl, steward, court wizard).
- Court wizard, steward, housecarl: JobCourtWizardFaction 5, JobStewardFaction 4, JobHousecarlFaction 8 owned refs; DawnstarCourtWizard owns 55 refs of Dawnstar (the town's wizard owns a tower).
- Hold-specific crime law: murder 1000, assault 40, trespass 5, pickpocket 25, steal x0.5, escape 100, werewolf 1000 in all 9 hold crime factions, same numbers. Differences: Reach (escape 0, jail outfit PrisonerOutfit, stolen-goods chest CidhnaMineStolenGoodsChestREF, evidence chest CidhnaMinePlayerInventoryChestREF); Falkreath (FalkreathStolenGoodsChest, FalkreathEvidenceChest); Whiterun (WhiterunJailEvidenceChest, follower-wait marker); Winterhold arrests but does not attack on sight. Each hold has its own stolen-goods chest and jail key.
- After the war: the hold's garrison swaps, 12 to 20 banners, the jarl's name changes in the dialogue conditions, the town's re-dressing is burnt-down banners (CivilWarBannerImpBurnt01/03/04 refs, 5 exterior) and rubble sets (CWWHClutterToggle 74, CWSolClutterToggle 68, CWSiegeWhiterunFireEnablerMrk 124).
- Wanted posters: not measured.

## What changes when the ruler changes (counts)

- Guards: every capital is two parallel garrisons under XMarkers CWGarrisonEnableMarkerImperial<Place> / ...Sons<Place>. Guard refs under each (Imperial / Sons): Markarth 36 / 34, Riften 34 / 34, Whiterun 32 / 33, Windhelm 28 / 28 (marker CWWindhelmEnableMarkerImperial / Sons), Solitude 24 / 24, Falkreath 12 / 12, Dawnstar 10 / 11, Morthal 10 / 10, Winterhold 4 / 4, Ivarstead 4 / 4, Riverwood 3 / 3, Shor's Stone 3 / 3, Karthwasten 2 / 2, Rorikstead 2 / 2, Dragon Bridge 0.
- Forts: guards per side Amol 16, Dunstad 13, Greenwall 16, Greymoor 18, Hraggstad 18, Kastav 16, Neugrad 17, Snowhawk 17, Sungard 12; each fort also has a third (Monster) set of 15 to 205 refs for the bandits (Kastav 205).
- Banners under the capital markers (Imperial / Sons): Riften 5 / 5, Solitude 2 / 4, Whiterun 2 / 2; forts 3-5 per side.
- Camps: 8 Imperial camps and 8 Stormcloak camps (CWGarrisonEnableMarker*Camp<Hold>, 59-117 refs each) rise in the field.
- Dialogue: 349 town INFOs and 90 guard INFOs test the side.
- Hold keyword data: 60 locations carry CWOwner (the state), 17 CWGarrison, 10 CWFort, 9 CWCapital, 9 CWCapitalHQ, 8 CWCampSons.

## Scale by kind of place (the small-place question)

Question: "Skyrim has little in the way of place ownership and banners for small places." Verdict: TRUE for banners and peacetime guards, FALSE for ownership. Numbers (refs, settlements counted by nearest location-type keyword):

| Kind (n) | Ruler/hold banners | Guards (peace / war garrison) | Faction-owned refs | NPC-owned | Faction-owned beds | Locked doors (faction-owned) |
|---|---|---|---|---|---|---|
| City (6) | 315 ruler banners of 382 | 36 / 321 | 2,489 | 662 | 200 | 195 (88) |
| Town (12) | 31 of 94 | 1 / 89 | 659 | 215 | 64 | 26 (7) |
| Village (8) | 0 | 8 / 10 | 55 | 10 | 10 | 0 |
| Fort (17) | 280 of 362 (245 swap) | 14 / 289 | 23 | 8 | 0 | 33 (0) |
| Orc stronghold (4) | 0 | 24 / 0 | 242 | 0 | 12 | 2 (2) |
| Farm (17) | 0 | 10 / 19 | 101 | 12 | 15 | 3 (3) |
| Mill (6) | 0 | 0 / 4 | 23 | 12 | 6 | 1 |
| Mine (17) | 12 (none ruler) | 13 / 2 | 17 | 3 | 6 | 1 |
| Inn (18) | 7 | 0 | 477 | 201 | 38 | 3 |
| War camp (16) | 32 (all swap) | 48 / 96 | 146 | 0 | 0 | 0 |
| Bandit camp (30) | 22 (1 ruler) | 18 / 0 | 0 | 0 | 0 | 33 |
| Forsworn camp (9) | 6 | 0 | 0 | 3 | 0 | 10 |
| Guild hall (11) | 137 (guild banners 48 ruler-style) | 6 / 0 | 245 | 812 | 11 | 12 (3) |

(Counts above leave out siege-attack troops, which are disabled refs (CWFortSiege*) of 40 per town.)

Named small places (guards peace/war, banners, faction-owned refs, locked doors): Riverwood 0/6, 0, 89, 2; Rorikstead 0/4, 0, 2, 0; Ivarstead 0/8, 1, 7, 9; Shor's Stone 0/6, 0, 13, 0; Karthwasten 0/4, 0, 12, 0; Kynesgrove 6/0, 0, 12, 0; Dragon Bridge 1/0, 7, 10, 0; Stonehills 0/2, 0, 2, 0; Soljund's Sinkhole 2/0, 0, 3, 0; Darkwater Crossing 0/4, 0, 16, 0; Old Hroldan Inn 0 guards, 0 banners, 28 owned; Falkreath 0/18, 20, 159, 5; Morthal 0/18, 6, 94, 2; Winterhold 0/6, 6, 11, 0; Dawnstar 0/19, 15, 260, 7. The owners in small places are households and shops (Riverwood: ServicesRiverwoodRiverwoodTrader 41, ServicesRiverwoodAlvor 17, RiverwoodGerdursHouseFaction 7; Karthwasten: TownKarthwastenFaction 5), never a ruler faction, apart from the Penitus Oculatus at Dragon Bridge (5).

Camps: bandit camps hold 22 generic banners over 30 camps, none ruler's; Forsworn camps 6; war camps (CW tents) 32 side banners, guards 48 static plus 96 by garrison marker. A bandit-held fort uses the third banner (CivilWarBanner01/02) and a Monster marker set. Mines: guards 13 of 15 are static (Cidhna Mine's 53 refs owned by GuardFactionCidhnaMine, the one mine run as the Reach's prison).

Skyrim's own answer: small places have a household and a trade; the ruler is a presence only through guards who come when the civil war puts one there, banners at fort and keep, and the shared law of the crime faction.

## Membership perks at a faction's own hall versus anything that bars a city

Perks inside a faction's own hall (counts): Jorrvaskr Basement 13 beds (8 owned by CompanionsFaction), 51 containers (25 owned: Harbinger 10, Vilkas 8), 14 doors, 5 locked (Harbinger-owned Expert); Thieves Guild HQ 20 beds owned by members, 51 containers (2 the player's), 1 locked door; Ragged Flagon public, 2 beds; College 4 locked doors keyed to the Arch-Mage's key plus the dormitories (192 and 246 refs owned by individual students and masters); Mistveil/Dragonsreach: role-owned beds. Members' keys and perks: ~25 locked doors in guild halls. 
What bars a city's ordinary services or streets by faction: 0 city shops, inns, gates or streets are conditioned on a player faction. The only entry tests by faction are: Orc stronghold (21 not-friend INFOs), the guild halls (members' doors above), trespass cells (143), and the crime system (a guard's arrest line is conditioned on a guild member 4 INFOs). So perks inside a hall (about 100 owned beds/containers, 25 locked doors) versus barring in cities (0 shops, 0 streets, 143 trespass cells that are houses and rooms).

## What this means for a place of ours

Our setting: Black Marsh 4E 201, native towns ruled by elders or assemblies, province ruled by the Xeech-Leel; guards must not name a Jarl, hold or Skyrim; banners mark the running faction, never the town; nothing is levelled against the player. "Hold" is rendered as the town's own ruling body.

1. A place's ruler shows in 3 to 6 flags, mostly indoors, because Skyrim does it: a hold's own banner (CityBanner<Hold>01, one texture on a shared mesh) appears 4 times in Dawnstar, Morthal and Winterhold, 14 in Falkreath, 35 in Riften, 71 in Whiterun, and 75% of them are inside the ruler's keep (Windhelm 66 of 66, Markarth 10 of 10). So our elder's hall holds the flags (3 to 6) and the rest of the town holds none.
2. A town's own identity is a texture on one shared flag mesh, never a new mesh, because Skyrim reuses GenericBannerRed01.nif with 20+ texture sets (CityBannerFalkreath01 0D2029, TempleBannerRiften01 0EB389, WinterholdBanner01 109676). Our faction banners are texture sets on one mesh.
3. A faction banner marks the faction's own rooms and nothing else, because Skyrim confines the Thalmor flag to the embassy (28 of 28), the Thieves Guild flag to the guild halls (8 of 8), the College flag to the college (70 of 70) and the Dark Brotherhood flag to the two sanctuaries (78 of the 82 located there). Our Xeech-Leel banner stands at the Xeech-Leel's own post and tribute house only, never as a town's flag.
4. Guards wear the ruling body's cuirass, shield and helmet because Skyrim gives each of 9 holds its own cuirass, shield and helmet list (GuardOutfitRift, ReachHoldGuardOutfit ...) and shares boots and gauntlets with the side; the village wears the hold's outfit (Riverwood GuardWhiterunOutfit) rather than a town one. Our guards: one outfit per ruling body, the town's elder-guard in the body's colour, a village watch in the nearest authority's outfit, no outfit per hamlet.
5. A hamlet has no guards, no banners and a house-by-house ownership, because Skyrim has 0 banners in Riverwood, Rorikstead, Shor's Stone and Karthwasten, 1 guard of 90 in towns in peacetime and 89 only under a war marker, while owned refs run to 102 in Riverwood (shop and household factions). Scale: a city carries the full set, a town a keep flag set and a watch of 6 to 18 only when a ruler sends one, a village owns its houses and its shop only, a farm or mill owns its beds and its door (3 to 15 refs), a camp holds either a war banner trio or none.
6. Guard greetings are conditioned on the guard's ruling body and where it stands, never on the player's guild, because Skyrim's 437 guard lines test faction of the speaker (the hold 190, the war side 90) and the player's gear or race (GetEquipped 77, GetPCIsRace 25) and 0 test a guild of the player. Our guard lines: speaker faction + location + quest stage; naming no jarl (Skyrim's guards are never conditioned on a jarl by name either: 0 lines).
7. One generic guard line pool shared by all places, with a small place-specific pool on top, because Skyrim has DialogueGuardsGeneral 294 INFOs for all holds and 5 to 22 lines per capital (Whiterun 17, Riften 22, Markarth 20, Solitude 15, Windhelm 14, Dawnstar 7). Our towns get a pool of 6 to 12 lines of their own and share the rest.
8. Law is one table for the province, with one crime faction per authority, because Skyrim's 9 hold crime factions share the same fines (murder 1000, assault 40, trespass 5, pickpocket 25, escape 100) and differ in 2 chests and a jail key; the hold-specific part is who arrests and which jail. Our authorities: one fine table, one jail marker and one evidence chest each; the Reach's exception (escape 0, prisoner outfit) is the model for a place with its own penal arrangement.
9. Ownership is by role and household faction on the bed, chest and door; the cell owner is the building's faction, and public cells are the ordinary services: because Skyrim sets 5,500 faction-owned refs, 230 owned cells, 87 of them public, 4 refs with a rank requirement, and the ruler's rooms by JobJarlFaction / JobStewardFaction / JobHousecarlFaction (a few hundred refs per palace: Markarth 346, Dawnstar 80). Ours: the elder's hall beds owned by the elder's role faction, the assembly hall public, ordinary houses owned by their household faction, no rank requirement.
10. Who may enter is a locked door with a key the joining gives, plus trespass cells, never a gate check on the player's faction, because Skyrim has 0 city shops or streets conditioned on a player faction, 595 locked doors (292 with a key, Adept 229 and "key" 127 the largest classes), 143 owned non-public cells, and only the Orc strongholds (21 INFOs) test the player's standing to speak. Ours: members' doors and keys inside a faction hall (about 5 locked doors and 20 owned beds per hall), an assembly hall or a stronghold may test standing, no village road or shop does.
11. A change of ruler is one pair of enable markers per place, and the pair carries the people and the flags together, because Skyrim swaps with CWGarrisonEnableMarker<Imperial|Sons><Place> 28 to 36 guard refs per side in a capital, 2 to 12 per town, 12 to 18 per fort, with 2 to 5 banners per side; 349 town-talk INFOs and 90 guard INFOs test the side through the faction of the speaker and the CWOwner location keyword. Ours: one enable marker per authority per place carrying guards, flags and a chest; the talk keyed on the place's owner state, not on a hold name.
12. Guild halls get their own outfits and their own greeting by rank, because Skyrim has about 36 college robes by school and rank, 16 named Thieves Guild outfits, 60 Companions and 66 College INFOs conditioned on membership or rank; a member's rank is read by robe and by greeting. Our faction gets 2 to 5 outfits and one greeting set by membership at its own hall; the plain town never tests it.
