# What keeps an NPC's other topics away during a scripted core exchange

Measured from Skyrim.esm + Update.esm with a small Mutagen reader (DLBR, QUST priority and dialogue conditions, PACK
templates) and the INFO extract of `ArgoniaPlacesBuild dialogue` (conditions only; game text stays out of the repo).
The engine's reading of the flag is the Creation Kit wiki's (ck.uesp.net/wiki/Branch), not measurable from records.

## Counts

- 3,072 DLBR. Top-level 2,127 (one also Exclusive); Blocking 728 in 249 quests (16 also Exclusive); Exclusive only 13;
  neither flag 204. No branch is both Top-level and Blocking. Update.esm adds no Blocking branch.
- Of 721 Blocking branches that hold INFOs: 572 gate on GetStage/GetStageDone, 702 on GetIsID or GetIsAliasRef, 13 on
  GetIsCurrentPackage. Their topics are 4,176 Custom and 18 ForceGreet; 1,869 INFOs are Goodbye, 408 InvisibleContinue.
- 336 packages use a ForceGreet template; 37 sampled in the cases below are gated by GetStage, GetStageDone or a quest
  variable. AUDIT.md: of 434 topics force-greet packages name, 384 sit in Blocking branches.
- Quest priorities of core quests: MQ101 80, MQ102 82 (MQ102A/B 80), MQ103 81, MQ104 83, MG01 70, C00-C02 70, DB01 70,
  MS01 60, MS02 60. Town and generic quests: DialogueGeneric 0, DialogueWhiterun/WinterholdCollege/CompanionsJorrvaskr 30.
  Blocking branches sit in quests of every priority (0 to 96), so priority is not the mechanism.

## Mechanism

A core exchange is one or more Blocking branches in the quest, each starting at a Custom topic (never Hello) whose INFO
is gated on the person (GetIsID or GetIsAliasRef) and a stage window. While that INFO is valid the engine lets the
branch's start topic pre-empt all the NPC's other dialogue; a ForceGreet package, gated on the same stage, walks the
NPC to the player and opens that topic (the INFO often adds GetIsCurrentPackage). The general quests carry no
suppressing conditions: DialogueGeneric has three quest-level conditions (command/voice-type), DialogueFavor and the
town quests have none, and 306 of 7,717 town/generic INFOs mention a core quest's stage, nearly all hellos and guard
barks (e.g. DialogueWhiterun guard RechargeExit lines on MQ102 stage 150). No Hello topic in MQ101-104, MG01, C00, C01
exists. The suppression is therefore the Blocking flag acting on a stage window, nothing in the town quests.

## Cases (EditorID: window in which the block holds; it lifts when the window's last condition fails)

- MQ101: MQ101HadvarBlocking, MQ101RalofBlocking, MQ101SoldierBlocking, MQ101TorturerBlocking, MQ101Decision (Ralof or
  Hadvar, stage 100 to 200). Hadvar and Ralof: GetStage(MQ101) <= 900 (Goodbye lines banded 440, 470, 500, 630, 700, 720);
  force-greet packages MQ101RalofForceGreet/HadvarForceGreet at stages 180 to 200.
- MQ102: MQ102AlvorHelpForcegreet (MQ102A stage > 47 until 50 done, current package MQ102AlvorForceGreet);
  MQ102GerdurHelpForcegreet (42 done, 50 not); MQ102RalofIntro / MQ102AHadvarIntroNew (stage 10 to 20, then walk-away
  window 20 to 40 while 25 undone); MQ102BalgruufIntro (stage 150 done until 160); MQ102IrilethForcegreet.
- MQ103: MQ103FarengarIntroForcegreet (stage 20 done, 50 not, package MQ103FarengarForcegreetPlayer);
  MQ103FarengarRetrieveBook (180 done, 190 not); MQ103BalgruufBlocking (10 done to 15 or 20; 20 done to 50).
- MQ104: MQ104FarengarBlocking (12 or 13 done, until 15); MQ104BalgruufBlocking (40 to 80; 90 to 150; 150 to 160);
  MQ104IrilethBlocking/Intro, MQ104HrongarBlocking, MQ104BSoldierBlocking.
- MG01: MG01FaraldaInitialBranch (quest variable FaraldaProgress, the Faralda alias), MG01FaraldaShoutForcegreetBranch,
  MG01FaraldaBridgeForcegreetBranch, MG01TolfdirSkipSceneDialogue (stage == 50), MG01TolfdirStage50SceneBranch,
  MG01NiryaStage20Branch, MG01TolfdirClassroomScene2Branch; DialogueWinterholdCollegeFaraldaInitBranch (the
  generic college quest, Blocking, 12 such "InitBranch" blocks, one per teacher).
- Companions: C01SkjorStartFGBranch (GetStage(C01) <= 10, SkjorGaveLowdown == 0, IsInDialogueWithPlayer == 0);
  C00EorlundIntro (Blocking and Exclusive, stage == 30); C02KodlakForceGreetPlayer (stage == 20);
  C00AelaCanYaTakeHim, C00FarkasPostJoinBranch (variable-gated); C01OtherCompanionsPointToSkjorBranch.
- Ordinary givers: MS01ThonarBlocking (38 done, 52 not), MS02MadanachIntroduction (30 and 200 not done),
  DB01GrelodFirstGreetBranch (stage == 20), TG01BrynjolfIntroductionBranch.

## When general topics return

When the stage window ends (the closing GetStageDone is set, or the stage passes the upper GetStage bound) or the quest
variable flips, no Blocking INFO is valid, so the NPC's top-level branches, town topics and rumours show again.
Exclusive branches are the exception: once entered they hold until the NPC speaks a line from them (CK wiki), so
C00EorlundIntro is the one to copy only with a certain exit. Prior art: an exclusive+blocking greeting branch muted an NPC
for good (prior-art-world-to-skyrim.md, gotcha 19).

## Topic order in the menu

Measured on 2,115 Top-level Custom start topics (DIAL priority, Skyrim.esm + Update.esm). Quest-line topics of MQ, MG, C,
DB, MS, TG and similar (937): 50 is the mode (551), then 90 (144), 60 (53), 80 (46), 70 (33), 99 (27). Town, generic,
favour and freeform quests (836): 50 (493), 60 (125), 40 (104), 30 (21), 70 (18). So 50 is the plain default for both;
Bethesda moved a quest's own topics above it (60 to 99: e.g. TG01 Riften giver topics 99, MQ103 retrieve-book 90) and
town talk below it (Whiterun, Riften, Markarth, Windhelm town topics mostly 30 to 40). CK wiki (ck.uesp.net Topic and
Topic/Choice Lists): topic priority sorts the top-level menu only; quest priority only decides which quest's INFO wins
and which Blocking branch wins; the wiki does not say whether higher shows first (verify in game; the 90/99 quest
topics against 30/40 town talk suggest higher first). Recommend: our quest topics 60 to 90 (90 for the live call to action), place talk 40.
