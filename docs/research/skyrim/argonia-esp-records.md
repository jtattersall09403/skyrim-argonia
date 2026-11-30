# Argonia.esp: every record, read back from the built plugin

Written by `make plugin-check` (tools/ArgoniaPlugin `list`) from `out/Argonia.esp`; masters: Skyrim.esm, Update.esm, Dawnguard.esm, HearthFires.esm, Dragonborn.esm, ccBGSSSE001-Fish.esm, ccQDRSSE001-SurvivalMode.esl, ccBGSSSE025-AdvDSGS.esm, unofficial skyrim special edition patch.esp, Black Marsh.esm, Valenwood.esp, RimExecutionHitSA.esp, Magic.esp, Odin - Skyrim Magic Overhaul.esp, Apocalypse - Magic of Skyrim.esp, Elemental Destruction Magic Redux.esp, Triumvirate - Mage Archetypes.esp, ArgoniaNewWorld.esm. 324 records. Quest overrides keep the winning record (aliases, stages, scripts) with Start Game Enabled off and their player-visible text removed; story-manager overrides gain a first condition `GetGlobalValue ARG_VanillaStoryManager == 1` (the global is 0), so nothing under the node starts. The why is in `tools/ArgoniaPlugin/shutdown.json` and `mods/allowed-quests.json`.

| Group | Kind | Change | Records (editor id, form id) |
|---|---|---|---|
| ours | global | new | ARG_VanillaStoryManager `000800:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellMireEffect1 `90005F:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureKotuGavaEffect `90002F:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureStormWamasuEffect `900053:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellMireEffect0 `90005E:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureWamasuEffect `900043:Argonia.esp` |
| ours | MagicEffect | new | ARG_PowerCallVipersEffect `900057:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureHackwingEffect `90003F:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellSludgeEffect1 `90005B:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellSludgeBoltEffect0 `90005C:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureBehemothEffect `90004F:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureGiantCentipedeEffect `90003B:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureCrocodileEffect `900037:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureGiantSnakeEffect `900047:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureKagoutiEffect `90004B:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellSludgeBoltEffect1 `90005D:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureSwampLeechEffect `90002B:Argonia.esp` |
| ours | MagicEffect | new | ARG_NoHealthRegenEffect `000C16:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureMudcrabEffect `900027:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellConjureBogDogEffect `900033:Argonia.esp` |
| ours | MagicEffect | new | ARG_SpellSludgeEffect0 `90005A:Argonia.esp` |
| ours | Spell | new | ARG_PowerDrownedSightStrong `90000D:Argonia.esp` |
| ours | Spell | new | ARG_PowerCallVipersStrong `900059:Argonia.esp` |
| ours | Spell | new | ARG_PowerCleanseStrong `900021:Argonia.esp` |
| ours | Spell | new | ARG_PowerHealingSapStrong `900019:Argonia.esp` |
| ours | Spell | new | ARG_PowerBlindingLight `900024:Argonia.esp` |
| ours | Spell | new | ARG_PowerRingOfFireStrong `90000F:Argonia.esp` |
| ours | Spell | new | ARG_PowerBreathOfSpores `900006:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureGiantCentipede `90003C:Argonia.esp` |
| ours | Spell | new | ARG_NoHealthRegen `000C17:Argonia.esp` |
| ours | Spell | new | ARG_PowerStormSkin `900016:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureSwampLeech `90002C:Argonia.esp` |
| ours | Spell | new | ARG_PowerShelterOfTheMoundStrong `90000B:Argonia.esp` |
| ours | Spell | new | ARG_PowerWallOfTreesStrong `90001F:Argonia.esp` |
| ours | Spell | new | ARG_PowerCallVipers `900058:Argonia.esp` |
| ours | Spell | new | ARG_PowerBreathOfSporesStrong `900007:Argonia.esp` |
| ours | Spell | new | ARG_PowerBurningStrikesStrong `900015:Argonia.esp` |
| ours | Spell | new | ARG_PowerDrownedSight `90000C:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureKotuGava `900030:Argonia.esp` |
| ours | Spell | new | ARG_PowerStoneSkin `90001A:Argonia.esp` |
| ours | Spell | new | ARG_SpellSludge `900000:Argonia.esp` |
| ours | Spell | new | ARG_PowerHideInTheReeds `900022:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureStormWamasu `900054:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureBogDog `900034:Argonia.esp` |
| ours | Spell | new | ARG_PowerWallOfTrees `90001E:Argonia.esp` |
| ours | Spell | new | ARG_PowerStillTheBeastsStrong `900011:Argonia.esp` |
| ours | Spell | new | ARG_PowerHealingSap `900018:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureHackwing `900040:Argonia.esp` |
| ours | Spell | new | ARG_PowerStoneSkinStrong `90001B:Argonia.esp` |
| ours | Spell | new | ARG_PowerWalkTheWaterStrong `90001D:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureBehemoth `900050:Argonia.esp` |
| ours | Spell | new | ARG_PowerSwiftSwimmerStrong `900009:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureCrocodile `900038:Argonia.esp` |
| ours | Spell | new | ARG_PowerBurningStrikes `900014:Argonia.esp` |
| ours | Spell | new | ARG_PowerWalkTheWater `90001C:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureMudcrab `900028:Argonia.esp` |
| ours | Spell | new | ARG_SpellSludgeBolt `900002:Argonia.esp` |
| ours | Spell | new | ARG_PowerStormSkinStrong `900017:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureKagouti `90004C:Argonia.esp` |
| ours | Spell | new | ARG_PowerRingOfFire `90000E:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureWamasu `900044:Argonia.esp` |
| ours | Spell | new | ARG_PowerHideInTheReedsStrong `900023:Argonia.esp` |
| ours | Spell | new | ARG_PowerCleanse `900020:Argonia.esp` |
| ours | Spell | new | ARG_PowerBindTheDying `900012:Argonia.esp` |
| ours | Spell | new | ARG_SpellConjureGiantSnake `900048:Argonia.esp` |
| ours | Spell | new | ARG_PowerShelterOfTheMound `90000A:Argonia.esp` |
| ours | Spell | new | ARG_PowerBlindingLightStrong `900025:Argonia.esp` |
| ours | Spell | new | ARG_SpellMire `900004:Argonia.esp` |
| ours | Spell | new | ARG_PowerStillTheBeasts `900010:Argonia.esp` |
| ours | Spell | new | ARG_PowerBindTheDyingStrong `900013:Argonia.esp` |
| ours | Spell | new | ARG_PowerSwiftSwimmer `900008:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureBehemoth `900051:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureCrocodile `900039:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureKotuGava `900031:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeMire `900005:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureSwampLeech `90002D:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeSludge `900001:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureHackwing `900041:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureKagouti `90004D:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeSludgeBolt `900003:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureGiantSnake `900049:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureBogDog `900035:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureWamasu `900045:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureStormWamasu `900055:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureMudcrab `900029:Argonia.esp` |
| ours | Book | new | ARG_SpellTomeConjureGiantCentipede `90003D:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureKagoutiActor `90004A:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureCrocodileActor `900036:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureMudcrabActor `900026:Argonia.esp` |
| ours | Npc | new | ARG_PowerCallVipersActor `900056:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureGiantSnakeActor `900046:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureSwampLeechActor `90002A:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureWamasuActor `900042:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureStormWamasuActor `900052:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureHackwingActor `90003E:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureBogDogActor `900032:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureKotuGavaActor `90002E:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureGiantCentipedeActor `90003A:Argonia.esp` |
| ours | Npc | new | ARG_SpellConjureBehemothActor `90004E:Argonia.esp` |
| ours | quest | new | ARG_Talk `000833:Argonia.esp` |
| ours | VoiceType | new | ARG_TalkSilentVoice `000834:Argonia.esp` |
| intro | quest | replaced: one stage 0 with one empty log entry, which its fragment (ARG_QF_MQ101) binds to (no entry, no fragment: New Game stayed on the menu, 2026-11-06); the fragment moves the player to the new world's start marker (ArgoniaNewWorld.esm), runs its character creation and stops MQ101; no aliases, scenes or Helgen stages | MQ101 `03372B:Skyrim.esm` |
| main quest | quest | Start Game Enabled off | MQ00 `01C5D9`, MQ103 `0D0800` |
| civil war | quest | Start Game Enabled off | CW `019E53`, CWObj `029940`, CW00A `0D3C5F`, CW00B `0E1B5A`, CWSiegeQuickStart `09726A`, CWMissionQuickStart `107987` |
| thieves guild | quest | Start Game Enabled off | TG00 `021556`, TGPre `0B2976`, TGCrown `09DD77`, TGCrownMisc `06D585`, TGRQueue `09EE78`, TGTQ01Handler `1093E4`, TG04EECHandler `1007FC`, TGREnablerHandler `103395` |
| dark brotherhood | quest | Start Game Enabled off | DB01 `01EA50`, DB01Misc `01EA4F`, DarkBrotherhood `01EA5C`, DBOlavaReadingTreasureObjective `02E656` |
| guild and faction openers | quest | Start Game Enabled off | MG01 `01F251`, MGRShell `028A55`, MGRArniel01 `06A086`, MGRitual01 `0A4E82`, MGRitual02 `0B3233`, MGRitual03 `099F27`, MGRitual05 `0D0755`, C00 `04B2D9`, C00GiantAttack `0C97D9`, C00JorrvaskrFight `0BC0BD`, CR00 `01CEEF`, CompanionsRejoinQuest `0880E1`, CompanionsBladeFragmentTracking `108059`, T01 `023B6C`, t02 `0211D5`, T03 `01C48E`, T01DegaineFavor `0D45F4`, VC01 `05C625`, NN01 `0C9BA0` |
| misc and daedric openers | quest | Start Game Enabled off | MS01 `018B4B`, MS01MiscObjectives `0D1958`, MS03 `01DA3C`, MS05 `053511`, MS05Start `042868`, MS05Rumor `0D789C`, MS06Start `093807`, MS06Rumor `0D789A`, MS07 `023A64`, MS07Rumor `0AA9A9`, MS08 `01CF25`, MS09 `01CF26`, MS10 `01DBFC`, MS11PreEssentializing `0AF269`, MS12 `02C258`, MS13 `039645`, MS13LucanCamillaScene `038386`, MS14 `025F3E`, DA01 `028AD6`, DA01Intro `092E25`, DA01dunIlinaltasDeepQST `089CD1`, DA03Start `0D7939`, DA04 `02D512`, DA05 `02A49A`, DA07 `0240B8`, DA08 `04A37B`, DA10MiscObjective `0DC53C`, DA11 `02C358`, DA15 `02AC68`, DA15Rumor `0D7897`, DA16 `0242AF`, DA16MiniScenes `0E16CC`, SolitudeOpening `0B2FD9`, DarkwaterCrossingDerkeethusRescueQuest `076B4A` |
| dawnguard | quest | Start Game Enabled off | DLC1Init `002C09`, DLC1VQ00 `00D90E`, DLC1Radiant `004C1C`, DLC1RadiantDisguised `01574C`, DLC1RV07Post `01434C` |
| dragonborn | quest | Start Game Enabled off | DLC2Init `016E02`, DLC2MQ00 `026242`, DLC2RRArrivalScene `02ADDA`, DLC2CultistOrdersQuestObjectHandler `038FB1` |
| hearthfire | quest | Start Game Enabled off | BYOHHouseFalkreath `00305E`, BYOHHouseHjaalmarch `00BE09`, BYOHHousePale `010BEE` |
| creation club | quest | Start Game Enabled off | ccBGSSSE001_Fish_MQ1 `0009DE`, ccBGSSSE001_Crab_MQ1 `0009D4`, ccBGSSSE001_RadiantQuests `000E56`, ccBGSSSE025_QuestA `000912`, ccBGSSSE025_StaadaQuest `198277`, ccBGSSSE025_MiscQuest_AmberMadnessGear `000C4D`, ccBGSSSE025_MiscQuest_Nerveshatter `0010BF` |
| magic mods' tome injectors (docs/phases/nw-magic.md M3: their tomes reach only our sellers and loot) | quest | Start Game Enabled off | ODN_PopulateLists_Script `1B4E43`, WB_PopulateLists_Quest `03F65D`, TVR_PopulateSpellBooks2_Quest `4381D1`, ZZEDMStartQuest `0009DF` |
| openings-held | quest | Start Game Enabled off | AANEWQuestM `0F0F3E`, 01Captain `03B21E`, 0MainQuest1 `0BCC51` |
| civil war | story-manager node | gated off | CWBranchNode `0236A1`, CWGarrisonNode `03844E`, CWActorHelloNode `06B19B`, CWActorDialogueNode `06B19D`, CWActorDialogueSoldiersNode `06B19E`, CWChangeLocationScenes `0D5176` |
| world interactions and couriers | story-manager node | gated off | WIPlayerRemoveItemNodes `018966`, WIKillActorMournerNodeSHARES `01E490`, WIKillEventsBranchNode `01E491`, WIChangeLocationThiefNode `023F1B`, WISkillIncreaseNode `02D387`, (no editor id) `0F6F1C`, WINewVoicePowerNode `02D38A`, WIAddItemNodes `035B5C`, WIAssautRememberNode `037FBE`, WIDeadBodyNode `03833E`, WICourierNodeSharesEvent `039FBD`, WIScriptEventBranchNode `06D1E6`, WICastMagicEventNode `070216`, WIActorDialogueBranchNode `070222`, WICastMagicNonHostileReactionNode `0A8ABA`, WIKillRunToCorpseSHARES `0ADC8E`, WIFlatterQuestNode `0AE003`, WIGreetingNodeSHARES `0C791B`, WITavernQuestNodeSHARES `0DEE94`, WIAssaultNode `0A39C0`, WIChangeLocationNode `0A39C6`, WICraftItemBranchNode `04F593` |
| main quest and dragons | story-manager node | gated off | MQCallDragonNode `046B8D`, MQResurrectDragonNode `0B39A5`, MQGreybeardCallNode `10EC64`, VoiceoftheSkyNode `10D9F0`, HighHrothgarTrainingNode `10C044`, SkyHavenSparringNode `1092E3`, SovngardeSparringNode `017045`, MainQuestPartyScenes `0BC3EE`, MQSovngardeBranch `108426`, MQSovngardeHallofHeroesNode `0F0A16`, SkyHavenTempleScenesNode `1092DE` |
| guilds | story-manager node | gated off | MagesGuildRadiantNode `028A4C`, MGSuspension `0B1145`, ThievesGuildRadiantNode `0609AD`, TG00QuestNode `0B882C`, TG01KillMonitor `0EAFA6`, TG03KillMonitor `0EAFA7`, TG04KillMonitor `0EAFA8`, TGHeadquartersScenes `04BCCC`, DBSuspensionAssault `02E3FF`, DBSanctuaryScenes `034D02`, DB03JailNode `08D5DC`, CompanionsNode `09002E`, CompanionsRadiantNode `0BFC76`, CompanionsSingleCombatNode `0880F2`, MG01ShoutNode `0B812F`, CompanionsJorrvaskrTheftNode `10FBF4` |
| radiant, misc and bounties | story-manager node | gated off | QuestNode `090028`, FreeformQuestsNode `09002A`, IntroScenesNode `09002B`, FavorsNode `0B2440`, FavorOrcsIntroNode `0763EC`, FavorSimpleDrunksNode `0B0274`, MakeFriendsNode `087E27`, MS08ArgueNode `07F3FD`, DA02KillFriendNodeOBSOLETE `04D918`, DA09IncreaseLevelNodeSHARES `09E1AD`, DA02IncreaseLevelNodeSHARES `09E1AF`, DA06IncreaseLevelNodeSHARES `0A0E73`, DA13IncreaseLevelNodeSHARES `0C4CC5`, MS04IncreaseLevelNodeSHARES `0BD721`, MS06IncreaseLevelNodeSHARES `0D91D2`, DA08KickerNode `0DC9E1`, DA08KillFriendNode `10FAEF`, DA10HauntingNode `0A9B1A`, DA02BluePalaceDeadBodyNode `0B48FC`, FFR09KickerNode `10EA41`, ReachcliffCaveScenes `0A71AB`, BQBranchNodeSHARES `0CBA9F`, WEQuestNode `0896A8`, WE100ObjQuestsNode `0A17B2` |
| dawnguard | story-manager node | gated off | DLC1ScoutQuestNode `0041D3`, DLC1RadiantDisguisedVampireLordQuestNode `004210`, DLC1RadiantQuestNode `004C21`, DLC1RadiantKillActorMonitorQuestNode `004C2F`, DLC1RV01AssaultMonitorQuestNode `004C31`, DLC1HunterBaseScenes `004E25`, DLC1VampireBaseScenes `004E26`, DLC1LD_AetherialItemsNode `00D00E`, DLC1VQ00Node `00D911`, DLC1VQ00VampireAttackNodePM `010DE3`, DLC1VQ00VampireAttackNodeAM `010DE4`, DLC1EclipseAttackNode `0162A0` |
| dragonborn | story-manager node | gated off | DLC2NelothRadiantQuests `01B65E`, DLC2WENode `01E7D9`, DLC2TelMithrynBranchNode `020686`, DLC2dunHaknirTreasureNodeSHARES `024003`, DLC2PillarDestroyedNode `028667`, DLC2EbonyWarriorNode `02C49F`, DLC2WEPriorityQuests `0331C1`, DLC2RRMineNode `03332D`, DLC2CultistAmbushNode `035472`, DLC2AshSpawnAttackNode `03842C` |
| hearthfire letters | story-manager node | gated off | BYOHHouseChangeLocationNode `00308C`, BYOHAdoptionQuestNode `003F7A`, BYOHHouseNode `010A49` |
| creation club | story-manager node | gated off | BGSSSE025_WEQuestNode `220E6E` |

Compared with the load order's winners (50 plugins): stage, alias, condition and script counts, flags, parent and sibling links equal but for the change.

Read-back: every override carries its change (MQ101 one stage with its log entry; no quest named here is Start Game Enabled or keeps text; every node's first condition is the gate).
