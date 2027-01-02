# The block set: the quest form's vocabulary

A quest is data in one fixed form ([quest-form](quest-form.md)); the blocks are the words that form may use. Each
block has one engine shape, made by the one generic builder (`tools/ArgoniaPlugin/QuestForm.cs`) from one of three
things: our generic scripts (`papyrus/ARG_QuestStages.psc`, `ARG_Effects.psc`, `ARG_LineEffects.psc`,
`ARG_AliasEffects.psc`, `ARG_PowerEffects.psc`), Skyrim's own default scripts, or a copied vanilla package (the one
force-greet, an ally's follow). Each block's Skyrim precedent
is counted in Skyrim.esm where [quest-block-precedent](../research/skyrim/quest-block-precedent.md) or
[quest-form-engine-facts](../research/skyrim/quest-form-engine-facts.md) gives it (decision 0034).

Because every quest is built from the same blocks by the same builder, a block's shape proven in game is proven for
every quest built in that shape. Each shape is proven by a walk in the game: the quest walk is the proof, and a proving-ground station ([block-test](block-test.md)) is made only to narrow down a fault a quest walk found and could not explain, hand-driven by an agent on a new game, who reads the recorder's log and the screen for each result and loops cure-and-retry until it passes; a shape a quest walk or a station has passed enters the proven set, and nothing refuses a quest for a shape no station has walked. A quest needing anything outside these blocks is rewritten (the
dramatic jobs table in [principles/general.md](../../.claude/skills/quest-write/principles/general.md)); a new block
is a change to the form, the builder, the reader and the paper game together, with the quest walk that proves it.

## Triggers: what moves a stage

| Block (form) | Engine shape | Skyrim precedent |
|---|---|---|
| a line (`lines[]` with a `set_stage` result): a topic, an answer, a greeting | a topic and its responses with the speaker, the stage window and the form's conditions; `ARG_LineEffects` on each response runs the line's rows as it ends | 5,540 INFOs with a fragment, in 475 quests |
| an answer to a question (`answer`) | a topic in the question's own branch, the question's response linking to it | Skyrim's question-and-answer pairs |
| taking a thing (`take`) | `defaultSetStageOnPlayerAcquire` on the thing's alias; a second take of a placed thing: `defaultSetStageOnPlayerAcquireItem` on the reference; a thing held before the take opens: the prerequisite stage's IfHolds then SetStage | 16 quests |
| using or reading a thing (`use`) | `defaultSetStageOnCloseBook` for a book, else `defaultSetStageAliasScript` (activate) on the alias | 119 quests use the alias set-stage family; 6 read-book set-stage |
| opening a door or a container (`open`) | `ARG_AliasEffects` On 9 on the door's alias (OnOpen by the player), its rows IfStageDone (prerequisite), an `until`'s IfStageAtMost, SetStageIfRunning: a locked door the player only tries raises no OnOpen, as it raises OnActivate | vanilla's doors that move a quest once open (OnOpen on a door's reference); proven at station pg36 for a door; a container (MS01's strongbox, opened by its key or its pick) is the same rows on the container's alias, not yet walked |
| a death (`death`) | `defaultSetStageOnDeathRefAlias` on the person's alias; with `until`, `ARG_AliasEffects` with the window's guards | 20 quests |
| another quest's stage (`quest_stage`) | two rows on that quest's stage: IfStageDone (prerequisite), SetStageIfRunning | 86 quests read another quest's stage; 1,596 INFOs do |
| the player's first theft (`theft`) | `ARG_AliasEffects` On 7 on an alias of the player, `OnItemAdded` with the stat "Items Stolen" risen since the quest started | TGRNTPlayer's OnItemAdded on the Thieves Guild's player alias (TGRNT 060990) |
| things struck in an order (`sequence`: a chime door) | `ARG_AliasEffects` On 2 on each thing's alias, its rows counting the order in a number of ours (IfNumberIs, AddNumber), a wrong thing setting the `wrong` stage and resetting it (IfNumberNot, SetNumber 0), the last setting the stage | Dawnguard's Arkngthamz resonators (DLC01dunDBChimeMasterSCRIPT over DLC01dunDBChime, its guardians woken by a wrong order) |
| the player waking from sleep (`wake`) | `ARG_AliasEffects` On 6 on an alias of the player (RegisterForSleep, OnSleepStop) | the Dark Brotherhood's visit on the player's sleep |
| two of a place's people meeting (`start: {by: actor_dialogue}`) | a quest of the Story Manager's Actor Dialogue event (ADIA): two aliases filled from the event's actors, each a speaker, awake, in no scene, loaded and within reach of the spot; a quest node of ours with the scene's hours and a 24-hour reset; the scene begins with the quest and stops it | the 66 `DialogueWhiterun...Scene` quests: Actor1 and Actor2 from ADIA, `WhiterunConvoScenes`' quest nodes, 24 hours each |
| game hours passing (`timer`, with `hours`) | `ARG_AliasEffects` On 8 on an alias of the player, its clock started by the prerequisite stage (RegisterForSingleUpdateGameTime) | the sieges' and the civil war's game-time updates |
| a person speaking first (`speaks_first`) | the quest's one package, a copy of vanilla's `MS05InductionForcegreet` (template ForceGreet), held while the line's window is open and the player is within its reach (GetDistance to the player on the package: a force-greet that is current while it cannot greet stays pending, and the game then refuses every save and opens the talk wherever the player is; the read-back refuses a held person's without it); a held person's (a captive in a cage) greets where she stands, within 260 units, on nearness alone (no sight test: the cage's collision blocks sight through its bars; the read-back refuses one), without walking, so the player never aims at her through the cage's collision; the line itself the start topic of a Blocking branch, gated on the package being current (Bethesda's 0DD039, 0996DB), linking to its answers (top-level topics), which keep the menu open after it and set the closing stage, the opening never; a line with nothing to follow is marked `passing` and is said in passing | 302 packages use the ForceGreet template, 214 of them alias packages in 124 quests |
| a core exchange (`core: true` on a person's lines) | the person's other player-chosen responses (the quest's own by its stage windows, the compiler refusing an overlap; other quests', place talk and rumours by GetStage(quest) != n for each core stage, added by `CoreHolds` in each seed in front of the response's own conditions, so a response whose own last condition carries OR stays its own block), lifted as the stage moves on | Skyrim's Blocking branches pre-empt the person's other dialogue for their stage window: 728 in 249 quests, 572 gated on GetStage or GetStageDone (MQ101HadvarBlocking to stage 900, MQ104BalgruufBlocking 40 to 80); [core-exchange-first](../research/skyrim/core-exchange-first.md); proven at pg02 |

## Conditions: what gates a line or a stage

All are conditions on the response (or the start check's rows); `not` inverts the comparison.

| Block (form) | Function | Uses in Skyrim.esm (QUST, INFO, PACK, SCEN) |
|---|---|---|
| `stage_is`, `stage_at_least`, `stage_done` | GetStage, GetStageDone | 8,029 / 4,175 |
| `number_compare` | GetGlobalValue on one of our globals (`ARG_N_<id>`) | 1,579 |
| `in_faction`, `rank_at_least` | GetInFaction, GetFactionRank | 6,904 / 259 |
| `item_count_at_least`, `gold_at_least` | GetItemCount (gold as Gold001) | 678 |
| `skill_at_least` | GetActorValue on the skill | 150 on skills |
| `alive`, `dead` | GetDead | 1,028 |
| `speaker_is` | GetIsReference on the placed person (every line also carries its speaker this way) | GetIsID: 19,169 uses |
| `regard_at_least` | GetRelationshipRank with the player (-4 to 4) | not counted |
| `race_is`, `sex_is` | GetIsRace, GetIsSex on the player | not counted |
| `spoken_before`, `not_spoken_before` | GetTalkedToPC | not counted |

## Results: what a line or a stage does

Every result is a row (`Op`, `What`, `Num`) that `ARG_Effects.Run` carries out; the numbered list is in
[quest-form](quest-form.md) "The operations". Each operation is safe to repeat.

| Block (form) | Operation | Skyrim precedent |
|---|---|---|
| the next stage, its journal entry, its objectives with targets | the stage's log entry; SetStage, ShowObjective, CompleteObjective, SetActive; objectives target a forced-reference alias | 726 log stages in 203 quests; 1,452 objectives in 396 quests, each on an alias |
| an ending | the stage's Complete Quest or Fail Quest flag; CompleteAll or FailAll, IncSideQuests for a completed side or faction quest, Stop last | QF_dunVolunruudQST: SetObjectiveCompleted, IncSideQuests, Stop; 21 of 23 completing side quests count the stat |
| `give_item`, `take_item`, `give_gold`, `take_gold` | AddItem, RemoveItem on the player | every vanilla reward |
| `set_number`, `add_number` | a global's SetValue, Mod | backs the 1,579 GetGlobalValue uses |
| `join_faction`, `set_rank` | AddToFaction, SetFactionRank | 1,215 alias factions in 140 quests |
| `change_regard` | SetRelationshipRank with the player | the favour quests' death scripts (46 quests) |
| `switch_on`, `switch_off` (away from the player) | Enable, Disable on a persistent reference | 4,072 placements start disabled |
| `lock_door`, `unlock_door` | Lock, Unlock on the door | 762 locked door refs, 398 naming a key; 43 quests' scripts take a locked door or key |
| `give_ownership` | the container's owner set to the player | not counted |
| `teach_spell`, `forget_spell` | AddSpell, RemoveSpell on the player: a load-order spell named by its own name is that spell itself (a tome of it then teaches nothing new); under another name, our copy carrying that name | the Nightingale and Black Book powers, the standing stones; Morrowind's AddSpell (the Corprus cure) |
| `make_enemy`, `make_peace` | the faction's SetPlayerEnemy | the civil war's sides; Morrowind's SetPCFacRep and hostile houses |
| `leave_faction` | RemoveFromFaction on the player | expulsion from a guild (Morrowind's PCExpell) |
| `add_perk`, `remove_perk` | AddPerk, RemovePerk on the player, of our copy of a load-order perk under our name | Morrowind's AddSpell of an ability; the dragon shouts' and standing stones' perks |
| `mark_on_map` | AddToMap(false) on a marker reference | Morrowind's journal naming a place; the quests that reveal a location |
| `set_bounty` | SetCrimeGold on a crime faction | forgiving or fining a crime (Morrowind's SetPCCrimeLevel) |
| `own_room` | SetActorOwner on the interior cell, the player's base | the player's homes (Hearthfires, Breezehome); Morrowind's house purchases |
| `open_recipe` | a ConstructibleObject of ours at a crafting keyword, open while the stage is done (GetStageDone) | the 38 vanilla recipes gated on a stage or a finished quest: Dragonborn's Stalhrim, Skyrim's armour table |
| `learn_ingredient` | Ingredient.LearnAllEffects (SKSE) | the alchemy trainers and the ingredient lore books |
| `raise_skill` | Game.IncrementSkillBy | the skill books and trainers; Morrowind's ModSkill |
| `show_message` | a message box of ours, `Show()` | DA06FailMessage from QF_DA06 |
| `start_quest` | Start, then SetStage | a chained quest started at its first stage |
| `bring_to_player` | the person moved a few steps in front of the player and switched on | the Dark Brotherhood's Astrid by the waking player |
| `play_scene` | Start() on a Scene of the quest whose lines are the form's `scene` lines; in a quest the Actor Dialogue event starts, the scene's Begin on Quest Start | the main quest's spoken scenes; a place's arrival and town scenes (town-character.md) |
| a quest's `rumours` (a record's, not a stage's) | one INFO each in the top-level "Rumours" topic of ARG_PlaceTalk (ArgoniaScenes.esp, after the places plugin, its start window from the seed's `out/questform-windows.json`), said by a place person outside the cast, gated GetIsReference to their ref and to the quest's start window (`QuestForm.StartWindow`); built by `Talk.Rumours`, proven by `talk --selftest` | Skyrim's DialogueGeneric rumours, which point at a quest only while it can start (the WI quests' "Any rumors?") |
| a place person's topic told two ways (a place talk row's third column, its gate: `faction:<faction id>` or `stage:<quest editor id>:<stage>`, `!` for the opposite) | one top-level topic of ARG_PlaceTalk with one INFO per person and gate, gated GetIsReference to the person's ref and GetInFaction on the player (or GetStageDone), the other INFO the opposite; two answers of one topic must be a gate and its exact opposite, or a gate and the opposite of a gate it implies (`newworld/story/talk/implies.json`: being in the order implies being its contact, so between joining the contact and the order neither answer shows and the quest's own lines carry the talk), a greeting is never gated; built by `Talk.Place`, read back by `Talk.ReadBack`, proven by `talk --selftest` and in game on Nesh-Deeka at Helstrom: (1) in the Runners' Room ask her "The Runners' Room": the cover answer; (2) `help ARG_F_faction_toh_reel_ka_contact 4` gives the contact faction's form id, `player.addfac <that id> 0`, ask again: neither answer; (3) `help ARG_F_faction_toh_reel_ka 4`, `player.addfac <that id> 0`, ask again: the order's answer, never the cover's; (4) `player.removefac` both, ask again: the cover answer | Skyrim's Dialogue<Town> quests, running from the start, with GetStageDone or GetInFaction on each INFO (a jarl's steward before and after the player is Thane) |
| a new person's own kit (a placement's `outfit`: an outfit form key the load order holds, or a place's `<place>:otft:stock:<person>`; `weapons`: weapon form keys) | the built NPC's default outfit set to it and the weapons in its inventory, the template's inventory no longer taken; read back by `QuestFormRead` and diffed to zero by `plugin.sh quests`; seen in game on a hired blade in a quest's walk at Helstrom's Boatmen's Lodge: she wears a Helstrom fisher's woven clothes and bamboo hat and carries an Argonian hunting bow and bone dagger, no Dark Brotherhood armour | Skyrim's NPC_ DOFT and CNTO, set on any named NPC over its template (a hired sword dressed apart from the levelled list) |
| `take_made_potion` (a line's or a stage's) | a potion the player made with the effect is taken and the stage set; else nothing | none in Skyrim (quests ask for a named potion): Morrowind's alchemy hand-ins |
| `give_ally` (a stage's) | two powers of ours taught: the call and the sending away | Skyrim's summoned allies (Arvak, Durnehviir) called by a power |
| `speaker_hostile` (a line's only) | the speaker attacks the player | common in Morrowind (the smuggler who draws a blade when refused) |

## World edits: what a quest may place

| Block (form) | Record shape | Skyrim precedent |
|---|---|---|
| a person or creature of ours (`template_person`) | our base templated on a load-order base, with the ref's name and a fixed level; placed persistent at a measured spot; a `hostile` one takes aggressive AI | 3,651 of 5,118 NPC_ have a template; 4,664 are fixed level |
| a ghost of a place's dangers (`template_person` on Skyrim's unlevelled `dunWaywardPassGhost`, `0F6768:Skyrim.esm`) | our base templated on the ghost at its fixed level 9 (its chain ends at EncBandit00Template, no levelled list), hostile, enabled from the game's start in a hidden quest found at its site (GG01, Castle Giovesse's gaol); a friendly place holds no hostile person, so the quest form places it | Wayward Pass's ghosts (`dunWaywardPassGhost`); the Ysgramor, Forelhost and Rannveig ghosts are levelled and never used. Walk trial owed: whether the ghost ability (SPLO GhostAbility) and its shader come through our template, and what the body does on death |
| an existing person, thing or door (`existing`) | made persistent in our plugin with its starting state | forced-reference aliases: 2,687 in 425 quests |
| a thing of ours (`template_item`, `item`) | our item copied from a load-order item whose model reads as the thing; placed on a measured surface, in a container or carried | every vanilla quest item |
| a container's lock, key, owner, contents | the reference's lock level and key, its owner, its items; a container given contents is our own copy of its base, named from the form, its names table, else its kind (a base's name lives in the strings files the builder does not read, and a container with no name shows no prompt and cannot be opened) | 762 locked doors; owned containers throughout |
| a door locked or unlocked | the door's lock; a door a result unlocks starts locked | as above |
| a set that changes together (`parent`, `parent_opposite` on a ref) | the ref's enable parent is a marker of the form (opposite: shown while it is off); a switch of the marker changes the set | the Hist's two states, Whiterun's siege, Helgen: sets on one enable parent |
| a person who stands with a group (`allies` on a new person) | our base writes its template's factions and adds the group's (a place's faction by its key, or a faction of the form); members of one faction never fight each other | Skyrim's bandit camps: every bandit in BanditFaction (very aggressive), their captives held as friends (BanditFaction's reactions to CaptiveFaction and dunPrisonerFaction) |
| a band outside a place's law (`band` on a new person: a faction id of ours) | the band's faction of ours is its members' crime faction, its flags and crime values copied from CrimeFactionKhajiitCaravans (Track Crime, no arrest, attack on sight; the read-back refuses one that is not), so a theft a member sees is a bounty with the band and its members set on the thief, and the place's law never hears of it; each member is built Unaggressive with Morality "No crime" (QuestForm.WitnessAI). Unproven in the game: MN05's walk at the lodge sees it. The compiler refuses a record whose `goesWrong` promises a fight on being caught taking a thing whose owner keeps a place's law (`caught`) | Skyrim.esm's own small groups outside a hold's law: CrimeFactionKhajiitCaravans (11 members), MS07BanditFaction (10), the hirelings' and housecarls' crime factions, each Track Crime with attack on sight and no arrest |
| a held person (`held: true`: a captive in a cage or bonds) | our one copy of vanilla `DefaultStayAtEditorLocation` (`ARG_HeldStayAtEditorLocation`) with the Ignore Combat flag, her own AI data Unaggressive and helping nobody (Bethesda's captives, so her captors' fight never takes her into combat), and the caged prisoner's interrupts (override Combat, no observing combat, no hellos, no greeting corpses): she stands on her spot and no fight nearby takes her out to watch it (the stay's own interrupts let a fight hand her the engine's watch-the-fight package, which walks her about the cage while the fight lasts); the cage keeps her in only when its door is Skyrim's named `MetalCageDoor01` (0AA043) at the cage's own origin and turn, its lock always has a key, the record's own, carried by the person the record names (an actor may unlock a door with no key and no owner, so a captive whom a fight reaches opens her own cage; the builder refuses a keyless cage lock; a station whose design has no key holder uses Fellglow's key, which no one in Black Marsh carries), and the walking mesh inside the bars joins the outside only through the door | Bethesda's caged prisoner `dunFellglow_CagedPrisonerStandStill` (09362C, Ignore Combat, interrupt override Combat with interrupt flags 0xFE00), Fellglow's prisoners and MQ201's prisoner in his cell (Ignore Combat); nine MetalCage01/MetalCageDoor01 pairs in Skyrim.esm, door at the cage's origin, the locked ones keyed and none owned (044E69 with key 044E78, 05E811 with key 05E4A8) (`captivestudy cage`, `captivestudy flags`) |
| a person waiting at her post (`waits: {from, to, at}` on a person) | an alias package (`<quest>_Waits_<ref>`), a copy of Bethesda's quest-giver's stage-gated sandbox, on the quest's stage from `from` to `to`, within 128 of `at` (a place's own ref or a ref of the form), after the alias's force-greet; the stages `from` and the one after `to` re-evaluate her package: she keeps her post at any hour while the quest needs her, and her place routine comes back after | `MG02TolfdirSandboxSaarthal` (04B2C5: Sandbox near a ref on GetStage >= 25), `TG01BrynjolfRemainsAtFlagon` (0A2797), `MS05BardsCollegeWaitViarmoForPlayerSandbox` (GetStage 75 to 100); MG02's and TG01's stage fragments call EvaluatePackage |
| a thing picked from a plant (`picked: <TREE or FLOR>` on a new item thing) | our copy of the plant (`ARG_P_<ref>`), named for the thing, its ingredient the thing, placed at the form's exact spot in the thing's stead; a take on it is the plant's activation (`defaultSetStageOnActivate`, or `ARG_AliasEffects` On activate) | Bethesda's quest plants are flora (A Return to Your Roots' Crimson Nirnroot); Skyrim's hanging moss is a TREE whose harvest is its ingredient (`TreeFloraHangingMoss03` 0BB951); proven by MN02's walk |
| who must live; the message | `ARG_MortalWatch`, one always-running quest with an alias per person, running `ARG_AliasEffects` on the death | Morrowind's death message; DA06's failure box |
| a person must live until a stage (`must_live` with `to`, a `death` trigger only above it) | the watch's alias script guarded by IfStageAtMost(`to`), so a later death shows nothing and fails nothing; the quest's own `defaultSetStageOnDeathRefAlias` from the later stage moves it on | Morrowind's thread of prophecy, severed only while the person still carries it |
| nobody unkillable | the seed takes Essential and Protected off every base of a person placed in our plugin (the people of our places, whatever mod they were carried from), and off every alias of ours | the flags live on the base, through Use Base Data templates, and on the alias ([quest-form-engine-facts](../research/skyrim/quest-form-engine-facts.md) §3) |

Every alias is a forced reference to a persistent placed reference, never "find matching". A spot is measured, never
typed: a person on the winning navmesh (`plugin.sh inspect navnear`), a thing on the modelled surface under it
(`plugin.sh surface`, `inspect cellat`); `plugin.sh placecheck` reads every placement back.

## Where the argument could fail, and the guard for each

| Failure | Why it breaks | Guard |
|---|---|---|
| Two triggers racing for one stage | two takes, uses or deaths that set one stage can fire in one frame | stages are by done: setting a done stage does nothing, so a stage's rows run once; a trigger is open only while its prerequisite is done and its stage is not (`until` closes it at a later step), and `late-trigger` refuses one that can fire after the quest has moved past it |
| Forced persistent aliases | a forced alias whose reference is not persistent, or is in an unloaded cell, fails to fill and the quest will not start | every reference a form names is made persistent by the builder; an existing reference on an enable parent is refused; `questcheck` reads every alias back |
| Save and reload | a script running at the save is cut short; a trigger may fire again | every operation is safe to repeat; triggers carry their prerequisite, so a refire on a done stage does nothing; property values bind when the instance is made, so a changed quest needs a new game |
| A death before the quest starts | a person the quest needs, or whose death it waits for, is already dead when it starts | the start stage carries FailIfDead for each who-must-live row whose window holds it, and a death trigger open from the start adds its own start check, so the quest moves at once |
| A quest started with the game | a start-game quest starts before a new game's first frame only when the plugin's SEQ file names it; without it the quest's people say their hello and offer none of its topics | every lay of a plugin with start-game quests carries its SEQ file (`plugin.sh seq`): the deploy and the proof lay both send it |
| A quest's enemy | a person whose base is made hostile fights everyone near him, so the place's people kill him before the player's step, or his fight drags another quest person off his spot | an enemy is switched on at the stage that needs him (a line, or the player's arrival at his spot) and stands where nothing friendly is within reach; among friendly people he starts unhostile and turns on the player by his own line (`speaker_hostile`); the read-back's `away`, `switch-cause` and `death-hostile` rules refuse the rest |
| A person speaking first | the ForceGreet package plays only while it holds and the player is near; walked past, he must still be heard | the opening moves no stage when it has answers, so its window stays open until an answer; while the force-greet holds he walks up and opens with it again, and its answers stay offered as top-level topics (Bethesda's MQ103FarengarIntroTopic at priority 90 serves the same exchange after a walk-away); it has no twin a player starts (`speaks-first-leads`) |
| Aliases filled in order | Skyrim fills a quest's aliases in order, so a thing made in a container or on a person whose holder's alias comes later finds no holder and the quest will not start | the builder fills a made thing after its holder; `queststarts` refuses an alias made in a later alias and fails every alias that is not Optional and cannot fill |
| An empty array property | the game refuses an empty array property at load and leaves it None, so the script's rows are lost | the builder writes no empty array; `queststarts` reads every script property's type against `papyrus/*.psc` and fails an empty array |
| A person who speaks first, caged | a cage's collision blocks sight, so a force-greet that waits on detection never fires through the bars | a held person speaks first on nearness alone, where she stands; the read-back refuses a speaks-first package that waits on sight |
| Arrays past their limit | Papyrus arrays hold 128 entries | `result-limits` refuses a quest whose stage rows or a line's rows pass 128, counted as the builder writes them |

## Blocks approved, all built

The owner approved these six on 2026-11-13 and opened them to any quest on 2026-11-16 (the "Only for" column is
where each was first asked for), and ten more below. Each is a change to the form, the builder, the reader and the
paper game together, with the quest walk that proves it (a station only to narrow down a fault that walk could not explain).

Every one is in the form, with its station (block-test.md) and its recipe below: the ending with no speakers, the
ending scene with speakers, the choice, the kill, the arrival, the name, the fight to a yield, the fade and the fade
after which a person is gone, the hearing after a fade (a fade and a line), the spell test, a quest found at its site,
the power learnt with the word wall's look, the called ally, the first theft, the visitor who wakes the player, the
defence with an hour to prepare, the place that changes and the potion the player made. Sick Hist bark is a place
block (place-story).

| Block | Only for | Likely engine shape |
|---|---|---|
| a staged ending scene (this one only for the use named, never elsewhere) | a line's ending vision: a fade to black, the ending's music, named things switched in view, then the vision's messages | ImageSpaceModifier fade, a MusicType, Enable and Disable, the message boxes; vanilla's ending sequences (MQ305) |
| a choice on a message box | a line's final choice, each button setting a stage and shown while its condition holds | `Message.Show()` returning the button; a message button's own conditions; vanilla's message-box choices |
| a called ally | an ending's reward: one named person called to the player's side by a power and sent away by another | two powers of ours whose effects bring the person to the player and send them home, with the ally's own follow quest |
| a stage that kills a named person | an ending that costs that person's life | `Kill()` on the alias, with the person's must-live row closed first |
| an objective with no marker until found | a riddle side quest's place, until the player stands in it | the objective shown without a target; the player's arrival in the place's location (a location-change event) sets the next stage, whose objectives carry markers |
| sick Hist bark | the look of a sick Hist | our recolour tool's darkened copy of the Hist bark texture, a placed base of ours |

The owner approved ten more on 2026-11-16 (#73; its "short film" was the staged ending scene above under another
name, so it is not a block of its own), and the same day opened them to any quest that wants them
("Let the quest authoring thing use all these blocks though if they want to"). Each is still built and proven once
before its first use. The middle column is where each was first asked for:

| Block | First asked for | Likely engine shape |
|---|---|---|
| the player's name set from a conversation | the main quest's opening | the game's own name entry opened by a stage |
| a fight that ends in a yield | a duel or brawl a quest calls for (Blackrose's gate, the pirates' tavern, the merchants' and the Chainbreakers' fights) | Skyrim's brawl: the person yields when badly hurt, which sets a stage |
| a visitor who wakes the player from rest | the thieves' recruiter | the sleep event Skyrim's Dark Brotherhood visit uses |
| the player's first theft starts a quest | the thieves' recruiter | OnItemAdded on an alias of the player, the stat Items Stolen risen |
| a fade to black after which a person is gone | a person who leaves at the end of a talk (the thieves' visitor, people the Chainbreakers free, the Sisei-Xul's dying man) | an ImageSpaceModifier fade with the person disabled behind it |
| a spell cast in front of a person as a test | joining the necromancers | a spell-cast event near the named person; a gate on Conjuration 20 stands in until proven |
| handing in a potion the player made | the Sisei-Xul's healing potion and painless poison | a created potion with the named effect found in the inventory (SKSE's Papyrus) and taken |
| a defence with an hour to prepare | the Chainbreakers' safe house | a message starts a game-hours timer; the attackers are enabled when it ends |
| a hearing after a fade | the Lampbearers' cases and the Chainbreakers' last quest | a fade, the player moved to the hearing room, the magistrate speaking first |
| a place that changes after a line ends | Gideon held by the pirates; the merchants' post on Skeith Isle growing in three steps | sets of people and things on one enable parent each, switched away from the player |

The owner chose one more on 2026-12-18 (#128, "option B"), built and proven once before its first use:

| Block | First asked for | Likely engine shape |
|---|---|---|
| a door opened by things struck in a set order (the chime-sequence door) | the main quest's quest 15, the knights' door at Orestheia | N named things (the chimes), each a `use` trigger on its alias; one number of ours (`ARG_N_<quest>_chimes`) counts the right strikes; the k-th thing used while the number is k-1 sets it to k, the first thing begins the order again whenever it is struck, any other strike out of its place sets it to 0 with a message (the chimes jar) and, the first time, switches on a band of the dead in a hall out of the player's sight (quest-write rule 7, a switch made away from the player), who then come for the player; the number reaching N sets the stage that unlocks the door. Only the form's own pieces: `use`, `number_compare`, the number result, a message, unlock a door |

How it is written in a record: `sequence: {things: [the chimes in the right order], door: <the door>, wrong:
<message>, wrong_wakes: <a set of people switched on at the first wrong strike>, done_stage: <stage>}`, gated on the stage at which the player has been told the order, so a player who
strikes before it hears only the jar. The order is told by a person and written into the journal; the things carry
their names on sight and stand out of the order's sequence. The walk proves it: the walker strikes one wrong chime
(the number back to 0, the message seen), then the right order, and the door opens.

### Travel with a fade, a shake and a journey text

A travel line's INFO runs `TIF_ARG_BoatTravel` with `Journey` (a message box of ours), `FadeOut`, `FadeHold`,
`FadeBack` (Skyrim.esm FadeToBlackImod 0F756D, FadeToBlackHoldImod 0F756E, FadeToBlackBackImod 0F756F, read by editor
id) and `ShakeStrength`. The script takes the fare, shakes the camera (`Game.ShakeCamera`), applies FadeOut, waits 2 s,
pops to FadeHold, shows Journey, fast-travels, then shakes again, pops FadeHold to FadeBack and removes FadeHold.
Precedent: vanilla's CarriageSystemScript (the fade, hold, move, fade back, with no text) and
DLC1VQ04BloodbowlFurnitureScript (the shake). Used by the rootworm ride; proven by the walk of a rootworm ride.

### Camera shake

The shared starting table for every place, dungeon and fight in the game. **It's a starting point and not a rule.** Whoever builds the thing looks at the case in front of them, changes the figures
or does it another way where that suits it better, and keeps it in proportion to the others. When to use a shake at all is in [the dungeon guide](dungeon-design.md), "When the camera shakes".

`Game.ShakeCamera` takes what the shake comes from, a strength from 0 to 1 and a length in seconds. The rootworm ride above already calls it. The figures are our own first guesses. **None has been
felt in the game,** and they're put right in this table once somebody has.

| What happens | Strength | Seconds | How it goes | With it |
|---|---|---|---|---|
| A big bolt or stone clunks into place | 0.1 | 0.2 | One knock | The clunk |
| A great gate or slab drops shut | 0.3 | 0.4 | One jolt as it lands | A thud, dust along its foot |
| Something enormous lands, or a roof falls | 0.6 | 0.8 | One jolt that dies away | A crash, dust, grit |
| Stone drags on stone | 0.08 | While it moves | A low tremble, then the knock | Grinding, a line of dust |
| A lot of water comes in or runs out | 0.05 to 0.15 | While it moves | Builds, holds and dies away | The roar, spray |
| A big monster's step | 0.05 far off, 0.15 near | 0.2 | One for each footfall | The footfall |
| A big monster slams the ground, lands or runs into a wall | 0.4 | 0.4 | One jolt at the blow, wherever it strikes | Dust or spray |
| A big monster falls dead | 0.3 | 0.6 | One jolt as the body lands | The fall |
| The building shakes | 0.1 to 0.5 | 0.5 to 2 each | Uneven jolts, 3 to 12 seconds apart | Groaning stone, falling grit, swinging lamps |
| The whole building moves, or comes down | 0.7 | Up to 2 | The strongest in the game. Once or twice in a dungeon | Everything |

- **One setting for all of it.** Every shake of ours goes through one small script that multiplies its strength by a number the player can set, down to nothing. Nothing of ours calls the shake directly, and the rootworm ride moves over to it when the script is made.
- **One at a time.** If two fall together, the stronger one plays.
- **Ordinary blows don't shake the picture from here.** Precision's own shake on a hit is off in our settings ([controls](../controls.md)), and Stop On Slash, which we have, is described by its makers as adding one. Look at what it does before adding anything to a boss's blows, so that one blow doesn't shake twice.
- **A monster first.** Read its records and watch it before adding steps or slams, because its own mod may shake the picture already. If it doesn't, the shake goes on the moment that the foot or the blow lands.

**To be tried in the game, and nothing rests on it until then:** whether the shake gets weaker with distance by itself when it's given something to come from, or the script has to work that out;
whether short ones played one after another feel like one long tremble; whether a footfall and a slam can be caught at the right instant; how each feels in third person, while aiming and while climbing. The plainer version of
each is one jolt at the start and one at the end, with the sound in between.

## Designed, not built

The owner asked for these in main quest 5, The House of the Eye (#169, 2027-01-01), and the form, the rules and both paper games have them. The builder
(`QuestForm.cs`), its reader and the generic scripts don't. A form that uses one is refused for the game by the rule `block-owed`, which
`compile --paper` lets through so that the quest can be read and played on paper. The word comes off `NOT_BUILT` in `tools/questform/rules.py` in the
commit that builds the block. Nothing in this section says how the engine behaves: each row's way of building is a plan, and its trial is the
measurement that settles it. The trials are walked on The House of the Eye itself.

| Block (record, then form) | What it is | When a quest may use it | The plainest way to build it | The trial that proves it |
|---|---|---|---|---|
| a line said at one spot only (`speakerAt: <marker>`, negated by `not`; `speaker_at {ref}`) | the speaker says the line only while they stand at a marker of the quest, about 9 metres round. With a day (below) that makes a line of the evening, or of one tavern | the same person talks differently in two places, and the player is told both | a distance condition on the response, run on the speaker, against the marker's alias, as the force-greet's package already reads the distance to the player. Where a room holds only one such spot, the cell condition does the same | she's asked about the island at her boat by day and at her seat in the evening. Each menu holds only its own line, and the menu opened while she's walking between them holds the first |
| a person's day in the quest's words (`day: [{from, to, at}]`) | the hours that the person spends at each of the quest's markers. It's the place's routine, said again so that the paper games and the checks can read it | the quest sends the player to somebody at an hour | nothing in the quest's plugin: the person is one of the place's people and the place's routine has the same hours (`place-npcs`). The quest's build compares the two and refuses a difference | she's at her boat at 10, at her seat at 20 and in her loft at 2 |
| any item of a kind (`hasKind: [alcohol, n]`, `takeKind: [alcohol, n]`; `kind_count_at_least`, `take_kind`) | the player has, or hands over, any one thing of a kind. The kinds and their items are `tools/questform/item_kinds.json` | the story says "anything will do" and means it | a list of ours (FormList) for each kind, filled from that file and from the load order's own drinks. The line's condition counts the list, and a new operation walks the list and removes one of the first item that the player holds. The list's order decides which goes first | the player has one ale and one Colovian brandy. The line shows, and one drink goes, the one that's first on the list. The other stays. With neither, the line doesn't show. A modded drink on the list works |
| a person's errand (`errands: [{while, at, leftFor: {hours, metres}, then}]`) | while a number is 1 the person leaves what they're doing, walks to a marker and waits there, whatever the hour. When the player has been farther off than `metres` for `hours` game hours, the errand ends by its `then`, which sets the number back, and they go back to their day. A line may start it again another day | somebody walks to a place in the same town that the player already knows, and the player may go with them, go ahead or wander off. It's never a walk that the player has to keep up with | a travel-and-wait package on the person's alias, above their day, conditioned on the number, with its package re-evaluated by the line that starts it. An `ARG_AliasEffects` row wakes each game hour while the number is 1 and counts the hours that the player has been away. Any room of the marker's own place counts as near | she's persuaded in the tavern, walks down the stair and stands by her boat. The player walks beside her once, goes ahead once, and goes away for 3 hours once. After that she's at her day again, and "tonight?" sends her down a second time. It's done with a save and a load in the middle of the walk, and with her hit by a crocodile on the way |
| the player moved behind a fade (`movePlayer: [<marker>]`; `move_player {to}`), a person with them (`movePerson: [<npc>, <marker>]`; `move_to`) and a boat (two placed boats, one switched off and the other on) | the screen goes black, and the player, the person and the boat are somewhere else | a crossing or a journey that nothing happens on, between two spots outside | `fade` to black, a new operation that moves the player to the marker, `move_to` for the person, `switch_off` and `switch_on` for the boats, `fade` clear. The travel menu's own fast travel is the other way to move the player (`TIF_ARG_BoatTravel.psc`). The trial picks the one that loads the far shore cleanly | there and back three times at night, once in a fight, once over-burdened and once with a follower. The player stands on dry ground facing the door, she's two steps away, and only one of the boats is anywhere. Her next line works at once |
| a thing worked again and again (`uses: [{when, does}]`) | using the thing does the first row whose `when` holds. It moves no stage, so it works every time | a boat, a bell or a winch that stays useful | an `ARG_AliasEffects` On activate with its rows guarded by their conditions and the last row without one | she's alive: the boat says whose it is. She's dead: it takes the player over, and the boat on the island takes them back |
| an arrival that's only counted (`arrivalSets: <flag>` on a placed thing; an `arrive` trigger with `number`) | the player's coming to a spot sets a number, whether or not the quest has begun | what the player saw before they were sent has to count | the arrival zone's `ARG_AliasEffects` with an AddNumber in place of its SetStage, in a quest that runs from the start of the game | the player goes in before meeting anybody, comes out, and the giver has the line about having been there |

| a stone whose words can be read, and a reading that's counted (`readSets: <flag>` on a placed thing with a `text`, with `readCounts: <counter>`; in the form, the thing's `uses` and a stage's `set_stage` with `if_number`) | the player uses the stone and its words come up, as often as they like. The first reading sets a number, whether or not the quest has begun. A stage may wait for the reading, and if the thing was read before that stage was waiting, the quest moves on at once. A scroll, a book or a letter does the same when it's opened, without the message | the player has to find words and read them, in any order, perhaps before they're sent | three blocks together. The words: *a thing worked again and again* with a message box (`show_message`). The stage: *using or reading a thing* (`use`), which is built, on activate for a stone and on close for a book. The count: a number set by the use, and on the waiting stage an IfNumberIs row before its SetStage, beside the IfHolds row that a take has. A stone that's also a door is used once for both: the words come up and it swings open | each tablet read in order, then two read out of order, then all of them before the quest begins. Each time the journal stands at the first one that's still unread. A stone that's a door is open after its first reading, and its words can still be read. The longest text is read to its end on the screen; if the message box cuts it, the stone opens a page instead, as a book does |

**What may never happen with them.** An errand's end and a use set no stage, because each may come again. Nobody is moved in sight. The person on an errand can die on
it, and the quest has a way on when they do. The quest counts the errand's hours, so it ends by its `then` with its person dead as well (her boat is home again), and a body is never moved. If the player says nothing to them at the far end, the errand runs out and nothing is lost.

## How each approved block is built

The recipe each approved block is built to, from how Skyrim's own quests build the same thing. Each is proven by a quest walk that uses it; the block test's walk note names the station that narrows down a fault. What every
block shares: the work runs in a stage's rows or an alias event, never in a script of the quest's own; conditions are
only ever AND-ed (a row with the OR flag binds to the row after it before the ANDs around it, so an "A or B" is two
lines, never an OR row); a reused vanilla spell or effect is checked for conditions that tie it to its own quest
(`questcheck` rule `spell-gated`).

- **A choice on a message box.** A Message record of ours with the Message Box flag and one button per choice, each
  button with its own conditions (a hidden button keeps its place: the numbers of the buttons after it do not move).
  `Show()` waits for the player and returns the pressed button's number in the record's list; the row that shows it
  is followed by one SetStage per button. It is shown from a stage's rows once the line that leads to it has ended,
  never from inside a conversation. `Debug.MessageBox` is not a choice: it does not wait and returns nothing.
  Measured: MQ101 holds its two-button choice (`MQ101TempChooseSidesMessage`) as a property of the quest's own
  fragment script; ours is the Message in the generic stage script's `What` row, the same arrangement.
- **A thing taken in someone's sight** (`seen` on a take trigger). One event, two outcomes: as the player takes the thing,
  the rows ask whether the person detects the player (IfSeenBy, op 75: `player.IsDetectedBy(person)`, false for a dead
  person), and set the stage of the taking in sight, or else the plain take's stage. The thing is unowned, so no crime is
  charged beside it. Bethesda: `dunRiftenJailSetStageOnOpen` sets its stage as the player opens the door and a guard
  detects him, and TG04's Gulum-Ei script reads `IsDetectedBy` the same way. Nothing polls: detection is read once, at
  the take.
- **A fight that ends in a yield** (`fight_to_yield` on a stage, `yield` trigger; station 24). A quest of its own for the
  fight (priority 90, as Skyrim.esm's `DGIntimidateQuest`), its one alias the person, Essential only while that quest
  runs: a beaten person drops to bleedout instead of dying, from the player's blows and from anyone else's. The
  stage's row starts the fight quest and sets the person fighting the player; the bleedout (`ARG_AliasEffects` On 5)
  sets the stage, stops the combat and stops the fight quest, which clears the alias and leaves the person mortal.
  Every other stage of the quest stops the fight quest too, so no way out (the player walking off, another stage, an
  ending) leaves the person essential, and nothing of theirs is changed on their base. This is a fight with weapons,
  as MN14's duel is ("any fighting skill serves alike"), so it is not Skyrim's brawl: no brawl faction and no
  unarmed rule. A brawl with fists (`DGIntimidateFaction` 04CFA6, `DGIntimidateAliasScript` with the unarmed weapon
  0001F4 on the opponent, `DGIntimidatePlayerScript` on the player, an opponent's voice in `VoicesBrawling`) is built
  the day a quest asks for one. `questcheck`'s `mortal` rule allows an Essential alias only on such a fight quest.
  Measured: `DGIntimidateQuest`'s opponent and player aliases are Essential, with `DGIntimidateAliasScript`
  (UnarmedWeapon 0001F4, DGIntimidateFaction 04CFA6) and `DGIntimidatePlayerScript` as alias scripts; the bleedout
  is read on the alias. Ours ends the fight by StopCombat on the person and StopCombatAlarm on the player, then the fight
  quest's stop clears the alias.
- **An ending with no speakers is not a Scene** (MN19's `endingScene`; station 22). The fade to black, the switches
  behind it, each message in turn (a message box waits for the player), the fade back in: `fade` black, the results,
  `show_message` rows, `fade` clear. A switch behind the black may stand beside the player.
- **An ending scene with speakers** (`scene` lines, `play_scene`; station 29). The form's lines of kind `scene`, each
  naming its `scene`, in the order they are spoken. The builder makes one Scene owned by the quest: its actors are the
  speakers' aliases, one phase per line, each phase one dialogue action by the line's speaker saying a topic of the
  Scene subtype (SCEN) whose one response carries the speaker's condition and the stage window, as every line does.
  A `play_scene` row of a stage or line starts it (`Start()`, which waits while its actors are in another scene; never
  "Begin on Quest Start", which stops a scene from being started again). Only the last line has rows: the generic
  line script runs them as it ends, so no scene fragment is written. The reader proves every line is said by the alias
  of the speaker the form names, phase by phase. A fade or music around it is the ending's own rows (`fade`).
- **A town scene** (`start: {by: actor_dialogue}`; station 36). Two of a place's people talk when they meet, as
  Skyrim's town scenes do (measured in Skyrim.esm with `scenestudy`: the `DialogueWhiterun...Scene` quests, Whiterun's
  market and house scenes). The engine raises the Story Manager's Actor Dialogue event (ADIA) only when two loaded,
  awake people who are idle and in no scene stand together and are about to chat. The form's `start` names the two
  `speakers`, a marker `spot`, a `reach` (units), the `hours` [from, to) and `reset_hours`. The builder makes the quest
  a Story Manager quest on ADIA (not Start Game Enabled, not Run Once), with two aliases filled from the event's Actor1
  and Actor2 (R1, R2), each asking that its actor is one of the speakers (GetIsReference), within `reach` of the spot
  (GetDistance), awake (GetSleeping 0), in no scene (IsInScene 0) and loaded (HasLoaded3D): if either does not fill,
  the quest does not start. Its quest node, one per scene in our branch `ARG_TownScenes` after the event node's last
  child, holds the hours as GetCurrentTime conditions and the quest with `reset_hours` (ours 24 for a street scene and
  576 for a hearing; of Skyrim.esm's 366 quest resets 250 are 576 and 52 are 24). The start stage's
  `play_scene` is the scene's Begin on Quest Start, with Stop Quest on End, so the quest stops as the scene ends and can
  start again after the reset. The scene's actors end it on a death or a fight (DeathEnd, CombatEnd, DialoguePause, as
  Skyrim's town scenes). Each line is one phase with one dialogue action and no completion conditions, as in every
  town chat scene of Skyrim.esm: a phase with completion conditions waits until they are true, whatever was said, so
  only a phase without them ends when its line is said and the scene holds no one past its lines' time (a heard scene's silent first phase alone waits, below); `scenes held
  <plugin>` names any built scene that breaks this. The reader reads the start
  back from the event aliases and the node, and the start stage's `play_scene` from the scene's flags.
- **A hearing in a hall** (a place's scene of kind `hearing`; stations 36 and 37). A quarrel between two people of the
  place put to an elder, two or three speakers, heard once in a game and only by a player in the hall. The place's
  court (`quest.scene.<place>.court`, started with the game) holds the hearings in the file's order: at its stage
  10(i+1) hearing i is next. Over the hall's way in (`enter` on the first hearing; every door of the room that leads
  out lies inside it, `scenes check`) the court has one trigger box per hearing, as Skyrim.esm starts what is due when
  the player walks through a box with its own script (`WETriggerScript` 146 boxes, `WICommentTriggerScript` 130,
  `defaultStartSceneTrigScript` 47): an `enter` trigger, `ARG_AliasEntryEffects` on the box's alias, whose rows run
  each time the player comes in (On 10) and set 10(i+1)+1 while the court is at 10(i+1) and the hour is one of the
  hearing's hours (op 71, a mask of the day's hours: every sitting of its elder in the hall). That stage starts the
  hearing's quest (`start_quest`), whose start stage moves its parties to their marks beside the spot and its elder to her seat (the seat her sitting's stop in the hall names, else beside them), never left to a person's day (`move_to`:
  op 68 names the mark, op 72 moves the person, 80 units apart, and re-chooses her package), keeps them there (a
  wait, `waits`, until the hearing's stage 20) and plays its scene; its first line waits until the player is within
  1000 of its speaker (the silent first phase of an overheard scene, below), and the scene's end stops its quest (Stop Quest on End), so it holds nobody after.
  The hearing's stage 20 sets the court's 10(i+1)+5, which rests 48 game hours (a timer) before the next is next: a
  player who comes in two days on, in hours, hears the next one. After the last there is no timer and nothing more. A
  player who never comes in hears none, and nobody waits in the hall for him. Its last line sets stage 20, whose results are its outcome: things put into a
  container of the world (`put_item`, `take_from`: a valuable in the winner's locked chest at home; generic ops 68 to
  70) and a grudge (`set_number grudge.<loser>.<winner> 1`). A container a put or take changes never respawns, since a
  restock would undo it (`scenes build` proves it on the built places plugin). A trader's stock or gold changes as
  Skyrim gates a merchant's stock: a `stock` effect (`{stock: <trader>, item, count, now: on|off}`) is a one-entry
  levelled list in the trader's merchant chest base whose chance of none is a global, set by the hearing to 0 (`on`)
  or 100 (`off`), so the change outlasts every restock. Skyrim.esm does this for Eorlund's Skyforge steel
  (`VendorEorlundSkyforgeSteelSet` 0x10FDEB under `CompanionsGearChanceNone` 0x10FDEA) and for the fences' gold
  (`VendorGoldFenceStage00` to `04`, 0xD54BF to 0xD54C3, under `TGFenceStage00` to `04`). The place build reads the
  place's `stock` effects (tools/places/stock/hearing_stock.py) and writes the lists and globals into the places
  plugin; a chest no hearing touches builds as before. The place's talk tells it after (the hall guard on a topic
  named for the thing, each party their own way, the town in its answers about each party), each gated on
  GetStageDone of the hearing at 20 and the answer before it on the opposite; `talk_names hearings` writes those rows
  from the scene's `outcome` row.
- **An overheard scene** (a place's scene of kind `overheard`, with `while` and `within`). Two people of a place,
  often a hostile one, talk at a spot while a quest stands at the stages that send the player there, and a player who
  comes near unseen hears them, as Skyrim's camp scenes are made (`dunHaltedStreamCampQST` 0A409D, `dunPinewatchQST`
  0786B9, `DLC1dunRedwaterDenQST` 02007C4F: the speakers already in place, the first phase waiting on GetDistance to
  the player, the actors ending the scene on a fight or a death). Built with the quests, since it follows one: its quest
  starts at the `from` stage; a wait (`waits`, an alias sandbox within 128 of the spot) holds each speaker there at any
  hour; its scene starts only when the player comes into an entry box over the spot (an `enter` trigger, stage 5), so
  it never runs while its speakers are unloaded in another cell, where its lines would pass unheard; the scene's first
  phase is silent and completes only when the player is within `within` of the first speaker (its completion
  condition, GetDistance to the player on the speaker's alias, as `dunHaltedStreamCaveScene` and
  `dunPinewatchBanditChatter01` hold their lines from phase 1: a start condition skips its phase when false, so a hold
  there lets the lines run unheard; the read-back refuses one), each later phase is
  one line, and its actors end it on a fight or a death, so a camp that sees the player is never heard; the last line,
  or the quest passing `to`, sets the quest's resting stage, where the wait ends and their routines take them back.
- **A hearing that follows the main quest** (a hearing with `while`): its Story Manager node holds the quest's stage
  window as GetStage conditions, as Windhelm's palace scenes hold `DialogueWindhelm` 03502E's stage; built with the
  quests, whose plugin can read the main quest.
- **A chest and a bed given** (`give_ownership`; station 38). The ref's owner set to the player
  (`SetActorOwner` of the player's base), as a quest gives a room's chest and bed: taking from it is no theft, and
  the bed may be slept in. A chest given in a room is station 11's, a mat given outside station 38's; a chest given
  outside and a bed given in a room have no station, because no quest uses or plans them (main quest 5 gives a room's chest
  and a mat); the first quest that does is walked as their proof.
- **A sequence** (`sequenceStruck`, `sequenceWrong`, `sequence` trigger; MN15's chime door; no station, unproven:
  MN15's walk is its proof). Bethesda's own: Dawnguard's Arkngthamz resonators, one master activator
  (`DLC01dunDBChimeMaster`, its script `DLC01dunDBChimeMasterSCRIPT`) holding its chimes (`DLC01dunDBChime`) by linked
  refs, its properties the guardians a wrong order wakes (spiders, a ballista) and the stages success sets; Skyrim's
  Karthspire plates and Skuldafn pillars keep each piece's script pointing at a controller the same way. Ours: each
  thing's alias carries `ARG_AliasEffects` On 2; its rows, under the prerequisite and below the stage, count the order
  on in a number of ours (`IfNumberIs` k-1, `AddNumber` 1), set the wrong stage and reset the count on a wrong thing
  (`IfNumberNot` k: `SetStageIfRunning` wrong, `SetNumber` 0), and on the last thing set the stage (`IfNumberIs` n).
  A thing struck again at its own place in the order does nothing.
- **An arrival** (`placeEntered`, `arrive` trigger; station 23). A trigger box of the quest at the place: a ref of
  the form on `defaultSetStageTRIG` (033F50, the base of 288 of Skyrim.esm's 330 set-stage boxes), a box primitive
  1,200 by 1,200 by 900 units, and vanilla's `defaultSetStageTrigScript` on the box with `myQuest`, `stage` and
  `prereqStageOPT`. The box is the quest's own ref, anchored at the place, so the place's quest spots give it its spot;
  the form check's `zones-scenes` rule allows exactly such a box. An objective with no marker until the place is found
  is then the record's choice: its target is a ref the stage switches on.
  Measured in Skyrim.esm (`precedentstudy`): the boxes on defaultSetStageTRIG carry bounds 606.8 by 613.2 by 452.0 (the half
  sizes of a room-sized box), primitive Unknown 0.15, and on the reference only `myQuest`, `stage` and `prereqStageOPT`
  (no player property: the base's own `defaultsetStageTrigSCRIPT` takes the player only); ours match field for field.
- **A spell cast before a person as a test** (`spellCastNear`, `cast` trigger; station 25). As MG01 hooks its spell
  test on its target's alias (`MG01StoneScript`, `MG01NiryaScript`, with the spells as properties): `ARG_AliasEffects`
  On 4 on the person's alias, on `OnMagicEffectApply` from the player, passing a spell of the named school or, with
  `effect`, only that one spell or effect. Only a spell that lands on the person passes: Calm, Fear, Courage, a ward
  or a bolt cast at them; a self-cast (Oakflesh, Healing, Clairvoyance) never does. Its rows set a number a line is
  gated on, or the stage.
  Measured: MG01's spell test sits on quest alias scripts (`MG01StoneScript` on `MG01GateAlias`, `MG01NiryaScript` on
  `MG01NiryaAlias` and `MG01FaraldaAlias`), the spells as alias script properties, never on the person's base.
- **A spell cast beside a person** (`spellCastBeside`, a `cast` trigger with `beside`). For a person who asks to be shown a
  school of magic whose spells never land on them: a summoned creature, a bound weapon. `ARG_AliasCastBesideEffects` on an
  alias of the player of the quest's own hears `OnSpellCast`, reads the school of the spell's first effect (SKSE's
  `GetNthEffectMagicEffect`) and, with the player within 1,000 units of the person, sets the number a line is gated on.
  Precedent: `MQ104PlayerScript` and `MGBridgePlayerQuest` hear the player's casts by `OnSpellCast` on the player's alias.
  A scroll is no test of the player's own skill and sets nothing (the event's form is no Spell).
- **A quest found at its site** (station 27). The quest runs from the game's start at a hidden stage 0; a take of its
  thing or the death of its creature there sets its first shown stage. No giver, no story manager.
- **The player's first theft starts a quest** (`theft` trigger; station 31). The quest runs from the game's start at
  a hidden stage 0 (as a quest found at its site); a `theft` trigger from 0 is `ARG_AliasEffects` On 7 on an alias of
  the player: it counts the stat "Items Stolen" when the quest starts and, on each `OnItemAdded` to the player, sets
  the first shown stage once the count has risen, as the Thieves Guild's TGRNTPlayer reads the stolen value on its
  player alias's OnItemAdded (no vanilla alias script uses the tracked-stats event); any theft, anywhere, sets it, once. No story manager node is needed.
- **A visitor who wakes the player** (`wake` trigger, `bring_to_player`; station 31). As the Dark Brotherhood's visit:
  a `wake` trigger is `ARG_AliasEffects` On 6 on an alias of the player (`RegisterForSleep`, `OnSleepStop`), moving the
  quest when the player wakes in its window. The stage's `bring_to_player` row moves the visitor (placed switched off)
  a few steps in front of the player, facing them, and switches them on; their `speaks_first` line greets the player.
- **A defence with an hour to prepare** (`timer` trigger; station 32). The stage that tells the player (a
  `show_message` row) starts the clock: a `timer` trigger with `hours` is `ARG_AliasEffects` On 8 on an alias of the
  player, armed by its prerequisite stage's `StartTimer` row (`RegisterForSingleUpdateGameTime`), so waiting or
  sleeping passes it. Its stage switches on the attackers, placed switched off at fixed levels (`level`) away from the
  post; a death trigger on their leader ends it. Nothing reads the player's level.
- **A place that changes after a line ends** (`parent` on refs; station 28). Each set is a marker of the form placed
  switched off; the things and people of a set name it as their `parent` (with `parent_opposite`, the old things the
  set replaces). The builder writes each one's enable parent; a `switch_on` of the marker changes the whole set at
  once, as Skyrim's sets on one enable parent do. A change in view is made behind a fade (`fade` black, the switch, a
  message of days passing, `fade` clear), or away from the player.
- **A called ally** (`give_ally`; station 30). A stage's `give_ally` {ref, call, dismiss} teaches two lesser powers of
  ours (each in the voice slot: a power of ours below), each a script effect running `ARG_PowerEffects` (the rows in its properties). The call brings the person
  beside the player and starts the ally's own quest (its one alias, the person, carries a copy of Skyrim's alias
  follow package `CR12AelaFollowPlayer`, so the ally follows while that quest runs); the sending away stops that quest
  and returns the person to where the plugin places them. The ally is mortal like anyone: a dead ally's call shows
  "<name> cannot come: <name> is dead." and does nothing else. No alias of it is essential or protected.
- **A person who stands with a place's people** (`allies`; station 34). A new person's `allies` names factions: the
  builder clears the base's "use the template's factions", writes the template's factions on it and adds each ally
  faction at rank 0, so a very aggressive fighter never attacks a member. The record compiler gives every person it
  places in a hostile-held place (its law row: no law, hostile) its town faction, from the place's draft, captives
  included, as Skyrim's bandits share BanditFaction and hold their captives as friends. A person the place already
  holds is in its people's factions and takes no `allies`.
- **A potion the player made, handed in** (`take_made_potion`; station 33). Skyrim has no precedent (its quests ask
  for a named potion: `item_count_at_least`); measured on SKSE's own Papyrus, which the plugin already uses, no plugin
  of ours is needed. A potion the player brews is a created form (its form id's top byte is FF); the `IfMadePotion`
  row walks the player's inventory (`GetNumItems`, `GetNthForm`), takes the first potion that is a created form, of
  the kind asked (a potion, or with `poison` a poison) and carrying the named effect (`GetNthEffectMagicEffect`), and
  only then lets the stage be set. Holding several made ones, one is taken; a bought or found potion of the same
  effect is never taken, and with none made nothing happens.
- **A stage that kills a named person.** The person's who-must-live row closes at the stage before (`must_live` with
  `to`), then the stage's row kills the person's alias (`Kill()`), which fires the person's death triggers as any death.
- **A fade after which a person is gone.** The fade in, the person disabled behind it (a row like `switch_off`), the
  fade out; the person is disabled, never deleted, so a later stage can bring them back.
- **The player's name set from a conversation** (`setPlayerName`, `character_menu`; station 21). Skyrim's race menu
  opened by a stage's rows after the line ends on its name entry alone (`ArgoniaNaming.NameOnly`, our SKSE plugin: the
  race, face and body panels hidden, the name given closes it). A new game opens the race, face and body screen once,
  with no name asked (`ArgoniaNaming.Shape`: Done closes it), so the name is given only when the opening asks it.
- **A power of ours** (any power or lesser power we author: an ally's call, a taught power, the travel power). Its
  equip slot is the voice slot (`EquipmentType` Voice, 025BEE:Skyrim.esm), as every power of Skyrim.esm sits; a power
  in a hand slot is cast by a click of that hand. Whoever writes the record (Spriggit YAML, the builder, the C#) sets
  it; `tools/newworld/power_slot.py` (verify.py's start rows) fails a power of ours in any other slot.
- **Learning a power with the word-wall look** (`learn_power`; station 26). The Greybeards' word-giving effect shader
  on the player (`GreybeardPlayerPowerAbsorbFXS` 091870, five seconds) and their rumble (`QSTGreybeardRumbleSD`
  10F85E), then the power taught as `teach_spell`; a vanilla power reused under our name passes `spell-gated`.
- **A stage that kills, a fade, a choice** (stations 17, 16, 15): built as above, by `kill`, `fade` and `choice`.

## Place blocks: records of ours the place layer mints

Our own bases (`tools/places/own_bases.py`, key `ArgoniaOwn.esp:...`) are copies of a held record under our name; the
draft places them by key, the build (`plan_own`, `Own.cs`) gives each place its own copy and swaps the refs' base. Each
is proven once, then copied by adding a row to its table.

### The cloth bed

A held bed whose cover is pelt parts (King of the Murkmire's single, double, rustic and Xanmeer beds) becomes a bed
without fur by a copy of its furniture record whose model's alternate textures point those parts at a texture set of a
held cloth with the cloth's own normal map (`own_bases.BEDS`, written by `Own.cs` like the Hist's state statics). The
copy keeps every other field (markers, keywords, flags, sleep interaction); `own_bases.furniture_check()` proves it
field by field. No mesh is edited and no texture is made. Which bed for which household: `place-adapt`, the swap pass.

### The hammock bed

A held hammock (Black Marsh North `01hammock`, Journey to Baan Malur `SOMRHammock`) is a static with no sleep marker.
Place the hammock static as the look and `ArgoniaHammockBed` (`own_bases.HAMMOCK_BED`) at the hammock's origin, same
rotation. The bed is a copy of Journey to Baan Malur's `SOMRHammockLeft` (one sleeper) with its model set to vanilla's
invisible `furniture/invisible/laydownmarker01.nif`, which has the same single sleep marker as the mod's `commonbed01`
(a fur bed that would show inside the net). A second sleeper is a second ref of the bed turned half a metre aside.
Precedent: that mod places exactly this pair (a hammock static and a bed furniture), and vanilla puts invisible
furniture in odd frames (`DA11AltarInvisibleBed`, `InvisibleChair*`). Owner check: stand at one placed hammock, press activate, and
the player lies down in the net.

### The weathered twin

A ruin piece in a second state by record, King of the Murkmire's pattern: one extra static per model with a
directional material (drawn over upward-facing surfaces by angle), model and alternate textures unchanged. Our three
materials (`ArgoniaMoss`, `ArgoniaSilt` pale grey brown, `ArgoniaAlgae` thin green) are copies of the mod's
`MossMaterialArgonia01` with the single-pass colour set. `TWIN_FAMILY` lists the 20 Ayleid, old Imperial and Xanmeer
ruin pieces (3 twins each: key `0x00B000 + 4 * index + 1..3`); a draft places a twin by its key where the piece stands
weathered. Angle 90, 75 for rubble. One material per static, never changed in play. Owner check: one placed
`ArgoniaAYLDExtArch01Moss`, `...Silt` and `...Algae` beside the clean arch, seen from above at daylight.

### A place's location

Every built place (a folder of `newworld/places/` with an exterior, never a variant) is one location record in the
world file, `ANW_Loc_Place_<id>`, as Skyrim.esm gives Riverwood `RiverwoodLocation` (measured by ArgoniaPlugin
`locationstudy`). Its name is the place record's name; its parent is its region's location (`ANW_Loc_<region>`, as
Riverwood's is `WhiterunHoldLocation`); its keywords are its kind's (`mapdata.LOC_KEYWORDS`: a city `LocTypeCity` and
`LocTypeHabitation`, a town `LocTypeTown`, a village or camp `LocTypeSettlement`, each with `LocTypeHabitation`; a ruin
`LocTypeDungeon` and `LocTypeClearable`). It is set (XLCN) on every exterior cell the place covers: the cells of its own
buildings, doors and what stands among them, its music region's cells, its map marker's and its teleport's cell; a
cell two places claim is the one's with the more doors into its rooms there, else the nearer one's. Its map marker carries the ref type `MapMarkerRefType` and the location names
the marker in its static references and as its world location marker, as `RiverwoodLocation` and
`BleakFallsBarrowLocation` do. Its rooms name it because a room takes the location of the cell its outside door stands
in (the places plugin, `Write.RoomLocations`). The record lives in the world file because the exterior cells are there
and the places plugin, whose master it is, can name it; the places plugin cannot hold a record the world's cells name.

Built by `mapdata.place_locations` (the map stage, `map/locations.json`, form ids in idspace's `place-locations`) and
`NewWorldMap.PlaceLocations` (`nwmap apply`, the esm stage). Proved by `nwmap selftest` (the record, its cell, its
marker, three applies the same bytes), `test_newworld_place_locations.py`, and the read-back's `location` rows (every
built place has its location, rightly named, parented and keyed, on each cell it covers). What it makes possible: the
map, the save list and the journal say the place's name; a quest alias or condition can find a place by its location or
its keywords (`GetInCurrentLoc`, `LocationHasKeyword`); the "cleared" state of a ruin; a child location per room
(Bethesda's `RiverwoodSleepingGiantInnLocation`, parent `RiverwoodLocation`, `LocTypeInn`) is the next step when a
quest or a service needs one room told apart.

### A door's name

A load door's prompt names its destination. Into an interior it is the room's name. Into an exterior it is the
destination worldspace's name: a door out of a Riverwood room reads "Skyrim" though Riverwood's cells carry
`RiverwoodLocation`, so the engine does not read the location; a door out of a Whiterun room reads "Whiterun" because
Whiterun is its own worldspace, `WhiterunWorld`. Skyrim.esm never sends a door into a named exterior cell (ArgoniaPlugin
`doornamestudy`: 0 of 458 doors into Tamriel's exterior, 0 of every walled world's), so a cell name on the outside is not
Bethesda's way and is unproven. Our cities are cells of the one mainland worldspace, so our SKSE plugin
`ArgoniaDoorNames` gives the city's door its name: after the engine writes a door's text, a door into an exterior cell
of our world (editor id `Argonia...`) whose location, or a parent of it, carries `LocTypeCity` reads that location's
name in the world's place ("Open Helstrom"); every other door, a town's, a village's, reads the world's name, as
Riverwood's reads "Skyrim". The rule is data: a place whose record's kind is city gets `LocTypeCity` (above), and only
that. Proved by `skse/ArgoniaDoorNames/tests` (the rule) and one in-game reading per deploy; shipped in the stack's
`argonia-skse` row (`infra/gpu-box/skse_build.sh pack`).

### A room below a hatch

Skyrim enters a room below by a hatch in the floor above and leaves it by a ceiling trapdoor with its ladder: two load
doors paired both ways, no door in a wall. Measured from Skyrim.esm (bundles `src.skyrim.*`):

| Place | Shellcutters' Landing above (base, pose) | Inside (base, pose) | Arrival below | Arrival above | Lock |
|---|---|---|---|---|---|
| Dushnikh Yal longhouse to its cellar | `ShipTrapdoor01` 02834E in the longhouse floor, rot (1.57, -0.24, 3.14) | `TrapdoorLadder01` 05AD3C, z 232, rot (0, 0, 0) | 18 off the ladder's foot, 2 over it | 5 off the hatch, 3 over it | key 06566A, level 0 |
| Cracked Tusk Keep from outside | `ShipTrapdoor01` 02834E in the ground, rot (1.57, -1.38, 3.14) | `TrapdoorLadder01` 05AD3C, z 208, rot (0, 0, 2.36) | 34 off the ladder's foot, level with it | 44 off the hatch, 6 over it | none |
| The Katariah, deck to below | `ShipKatariahTrapdoor01` 098584 in the deck, rot (-1.58, 0.3, 6.28) | `TrapdoorLadder01` 05AD3C, z 467, rot (0, 0, 3.14) | 25 off the ladder's foot, on the deck 147 over it | on the hatch, 6 over it | none |

Black Marsh North builds the same block with the farmhouse pair, measured from its own cells (bundle
`src.blackmarsh.cluster.blackmarsh-5-0.5.0` and `01LilmothDungeon`): `FarmBTrapdoor02` 0E9E08 lying on the ground above
(rot (0.2, 0, 4.68), its frame 17 thick standing on the ground) and `FarmBTrapdoor01` 0E9E07 below (its ladder 232
tall with the trapdoor at its head, rot (0, 0, 3.2), standing on the cellar's floor).

So: the hatch above is a flat trapdoor door lying on the floor, and the inside end is a ladder whose trapdoor meets
the ceiling straight over it, standing on the room's floor; the ladder carries the teleport up; arrivals stand a step
from each end on the floor that end opens onto; door flags 0; the prompt reads the room's name going down and the
place's going up (A door's name); a lock only where the story keeps the room shut. Our place layer builds it with
Black Marsh North's pair: `FarmBTrapdoor02` on the floor above, `FarmBTrapdoor01` below where the ceiling stands 232
over the floor, its trapdoor within a person's reach from the ladder's foot (place-rooms, A room below a hatch).
`ShipTrapdoor01` is a hatch only with Bethesda's quarter turn about x: unturned, the game stands it on edge with its
back to a person above (the studio draws its mesh lying flat either way), and nothing shows but the prompt.

### A sign's name

Bethesda's signs are unnamed statics (Skyrim.esm, Update, Dawnguard, Dragonborn: 38 STAT, 40 MSTT, 5 ACTI with "sign"
in the editor id, none named), so the crosshair never picks one up, and no record or flag shows a name without the
activate key: a named activator reads "E Activate" over its name, and `BlockActivation(true, true)`'s flags leave the
prompt as it was (tried in game). The engine's own name-alone line is the HUD's text-only crosshair message, so our
SKSE plugin `ArgoniaSignNames` sends that for every activator of the places plugin whose model sits in a sign or
banner folder: the sign reads "General trader" alone. Proved by `skse/ArgoniaSignNames/tests` and
`tools/tests/test_sign_names.py` (every sign and banner model is in its folders, no harvest is) and one in-game
reading per deploy; shipped in the stack's `argonia-skse` row.

### A shop that opens at its hour and whose keeper trades

Skyrim's shop, measured on all 145 of Skyrim.esm's vendor factions and its 22 locked shops (`ArgoniaPlacesBuild
shopday`): the room owned by the shop's faction and private, the lock on the inner side of its way-in door in that
door's own record (Adept, the shop's key, owned by the faction), the outer side unlocked and no one's, the keepers on
the room's Lock List; the keeper's work package from the opening hour with Unlock On Arrival, placed inside the shop;
a vendor faction whose hours never wrap midnight and whose place is the shop's cell (77 of 145), a stall's marker
with a radius (40) or the trader himself (28), with its chest and the keeper at rank 0; the keeper in our barter
faction, whose one sale line (`ServiceTalk.cs`, our copy of OfferServicesTopic, never Random, with
GetOffersServicesNow) is the only one that passes for him, as Bruma's and Solstheim's people have their own; never
in JobMerchantFaction, whose Random lines showed the topic in only some conversations for our people. The build makes every field from the people source (`tools/places/people.py`,
`People.cs`), and the place check reads each back (`check.py` vendor_day_problems, services, doors). The recipe is
`place-npcs`, A service-giver, step by step. Unproven in the game: its proof is owed at the next walk, at one shop first
(the Feather Exchange: locked before 08:00, open with Ishaxa inside and trading from her arrival, locked after she
leaves), then copied to every shop.

### A service opened by a quest number

A person's trade or training that a quest opens. Skyrim gates a person's service on a quest's state in the service
line's own conditions, never in the person's factions (measured: `plugin.sh inspect` on Skyrim.esm, vanilla line
below). The data is a row of `newworld/story/data/service_gates.json` (place, the give's seq in the place record,
the person's id, the quest number's id: a global some quest form sets) beside the place's gives; the place record and
`place_give.jsonl` are unchanged. The places build (`tools/places/people.py`) keeps a gated person out of our barter
and trainer factions (their vendor faction, Job faction, class and skill faction stay, so barter and training work once
a line passes), so none of ServiceTalk's lines passes for them. The quest seed (`tools/ArgoniaPlugin/ServiceGate.cs`,
run by `plugin.sh quests`) overrides ServiceTalk's topic in the quests plugin and adds a copy of the barter line, or
of the training line of the person's skill, conditioned on GetIsID of the person's base, GetGlobalValue of the
number == 1 and, for barter, GetOffersServicesNow (for training, the skill faction as the original). The check reads a
gated person as served (`check.py`). The proof is the quest's walk: the service is refused before the number is 1 and
offered after.


## Ask around

While a stage sends the player to a place (its `sends`, quest-form.md "Directions"), people who would know the place
hold a topic named for it and tell their own way there from where they live. It is the form's own vocabulary, with
no engine piece of its own: each teller is a ref of the record placed on the drafted place's person
(`formKey: <place>:actor:<person id>`), and each speaks a topic row of one shared id (`topic.<code>-ask-<place>`,
its prompt "What do you know of <the place>?") whose `stages` are the stages that send the player there, with `tells`: `{to, routes}`
measured from the teller's place exactly as a `sends` is.

- **Who.** `python3 -m tools.questform.askaround pick <record> <stage>` applies the rule: the place's own people (not a
  hostile camp's); then the place the player is sent from and the stops and places on the routes; then the places
  within 1.2 km where the line has already taken the player; then the other places within 1.2 km, nearest first; in
  each place its travel operators, innkeepers and merchants first, then residents, then guards; never the quest's
  cast; two a place, four in all. A place within reach that is not drafted is listed as owed: when it is drafted, its
  people are picked and given the topic.
- **Direct.** The topic tells the way at once.
- **Hint, then tell.** The giver names only a town to ask in ("ask around in Stormhold; you may need to grease some
  palms"). Several people there hold the topic. Their first line hints that they know something and offers the
  player choices, built as Skyrim builds them (measured in Skyrim.esm: a `(Persuade)` prompt gated GetActorValue
  Speechcraft >= the SpeechAverage global, 50, its fallback the same prompt with no check; a bribe's prompt names the
  gold, `(25 gold)`, gated GetItemCount Gold >= 25 and paid by the line's fragment): a persuade answer gated
  `skill_at_least {skill: speechcraft, value: 50}` with its fallback, a bribe answer gated `gold_at_least` that
  `take_gold`s, and a way to leave. The telling answer sets the stage that records it: a shown stage numbered between
  the sending stage and the next, marked `told: <the sending stage>`, whose journal writes down the way as told, whose objectives are the sending stage's,
  and which every topic and successor open at the sending stage also lists.
- **Checks.** `directions check` fails a teller's topic open at a stage that neither sends the player to its place
  nor is `told` of one that does, and a teller with no line; whether the way told is true is the reviewer's (quest-form
  "Directions"). Core exchange first holds: a teller with a core line open says only that.
- **Station.** At the proving ground, one station for each shape (direct; hint then persuade, bribe or leave), each
  showing the topic only while its stage sends the player, the way told matching the measured way, and the telling's
  journal entry.


## A name heard

Once a line has said a person's name to the player, that person's topic opens with the people of their place, as a
topic opens in Morrowind once its word has been said. Skyrim gates every "where can I find" topic on a stage set when
the player learnt the thing (155 measured, from MS08's Kematu to DA16's Vaermina); ours is the same, with a global for
each person: `ARG_Heard_<person>` (ArgoniaScenes.esp), set to 1 by `ARG_LineEffects` (op 24) as any line that says the
name ends. The talk builder (Talk.cs) adds that row to every place-talk line, and the quest builder (QuestForm.HeardRows)
to every quest and scene line, from the places' people sources; no record writes it. The topic is
`talk.name:<person id>` in the place's talk store, its prompt the person's name, each answer gated
`GetGlobalValue(ARG_Heard_<person>) == 1`; its answers are talk-write's (rule 11). A person a quest sends the player to
also has the quest's own topic (Ask for a person, below), offered while the stage holds and listed first. Proven in the
game once by the walk rows of the asks `asked-about-names` and `services-topic` at Helstrom: hear a name, ask a third
person, follow the way told, find the person; ask for a service and follow it.

## Ask for a person

While a stage sends the player to a named person at a place, most of that place's people hold a topic named for the
person and tell, each in their own words, what they would know of them and the way to them inside the place: the
building and the street, quarter or landmark it stands by, true to the place's design (`design.md`). A few, where it
fits who they are, say they do not know, and may say who would. It is the form's own vocabulary, as the ask-around's:
each teller a ref of the record placed on the drafted place's person (`formKey: <place>:actor:<person id>`), one topic
id `topic.<code>-find-<person>` with the person's name as its prompt, `stages` the stages it is open at (the stage
that sends the player there, or whose journal names the person), and `tells: {person, place, within, knows}`.

- **Who.** `python3 -m tools.questform.findperson plan <record> <stage> <person ref>` applies the rule, and `add`
  writes the rows: three in five of the place's people with lines, never the quest's cast or the person sought (all of
  them where there are three or fewer); those who meet strangers first (travel operators, innkeepers, traders,
  guards), then residents; about one in six of the residents does not know. A person who is the target of several
  stages' topics is one ref with one topic row per person sought.
- **Lines.** Written by dialogue-write, one speaker at a time from their sheet, in the place's voice; no two share a
  sentence, and the way is the street-level way from where the speaker lives or works.
- **Checks.** `directions check` fails a row open where no stage sends the player to the person, and a row with no
  line; the reviewer reads the ways told against the place's design.
## How record terms map to blocks

The compiler maps every record term to the form's blocks, and refuses each term outside them, in
[quest-form](quest-form.md) "Compiling a quest record". `python3 -m tools.argonia_world.quest_record export <quest id>`
prints a quest's record; `python3 -m tools.questform compile <quest id>` shows the blocks it becomes.
