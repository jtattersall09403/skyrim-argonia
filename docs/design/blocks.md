# The block set: the quest form's vocabulary

A quest is data in one fixed form ([quest-form](quest-form.md)); the blocks are the words that form may use. Each
block has one engine shape, made by the one generic builder (`tools/ArgoniaPlugin/QuestForm.cs`) from one of three
things: our generic scripts (`papyrus/ARG_QuestStages.psc`, `ARG_Effects.psc`, `ARG_LineEffects.psc`,
`ARG_AliasEffects.psc`), Skyrim's own default scripts, or the one force-greet package. Each block's Skyrim precedent
is counted in Skyrim.esm where [quest-block-precedent](../research/skyrim/quest-block-precedent.md) or
[quest-form-engine-facts](../research/skyrim/quest-form-engine-facts.md) gives it (decision 0034).

Because every quest is built from the same blocks by the same builder, a block's shape proven in game is proven for
every quest built in that shape. Each shape is proven at the proving ground ([block-test](block-test.md)): a station
per shape, or per pair of shapes that meet in real quests, walked by the owner on a new game with a recorder that
logs each step's state; a passed shape enters the proven set at the hash of the builder and scripts it is built
from, and a quest is built only from proven shapes. A quest needing anything outside these blocks is rewritten (the
dramatic jobs table in [principles/general.md](../../.claude/skills/quest-write/principles/general.md)); a new block
is a change to the form, the builder, the reader and the paper game together, with its station at the proving ground.

## Triggers: what moves a stage

| Block (form) | Engine shape | Skyrim precedent |
|---|---|---|
| a line (`lines[]` with a `set_stage` result): a topic, an answer, a greeting | a topic and its responses with the speaker, the stage window and the form's conditions; `ARG_LineEffects` on each response runs the line's rows as it ends | 5,540 INFOs with a fragment, in 475 quests |
| an answer to a question (`answer`) | a topic in the question's own branch, the question's response linking to it | Skyrim's question-and-answer pairs |
| taking a thing (`take`) | `defaultSetStageOnPlayerAcquire` on the thing's alias; a second take of a placed thing: `defaultSetStageOnPlayerAcquireItem` on the reference; a thing held before the take opens: the prerequisite stage's IfHolds then SetStage | 16 quests |
| using or reading a thing (`use`) | `defaultSetStageOnCloseBook` for a book, else `defaultSetStageAliasScript` (activate) on the alias | 119 quests use the alias set-stage family; 6 read-book set-stage |
| a death (`death`) | `defaultSetStageOnDeathRefAlias` on the person's alias; with `until`, `ARG_AliasEffects` with the window's guards | 20 quests |
| another quest's stage (`quest_stage`) | two rows on that quest's stage: IfStageDone (prerequisite), SetStageIfRunning | 86 quests read another quest's stage; 1,596 INFOs do |
| a person speaking first (`speaks_first`) | the quest's one package, a copy of vanilla's `MS05InductionForcegreet` (template ForceGreet), held while the line's window is open, plus the same line under the quest's Hello | 302 packages use the ForceGreet template, 214 of them alias packages in 124 quests |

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
| `speaker_hostile` (a line's only) | the speaker attacks the player | common in Morrowind (the smuggler who draws a blade when refused) |

## World edits: what a quest may place

| Block (form) | Record shape | Skyrim precedent |
|---|---|---|
| a person or creature of ours (`template_person`) | our base templated on a load-order base, with the ref's name and a fixed level; placed persistent at a measured spot; a `hostile` one takes aggressive AI | 3,651 of 5,118 NPC_ have a template; 4,664 are fixed level |
| an existing person, thing or door (`existing`) | made persistent in our plugin with its starting state | forced-reference aliases: 2,687 in 425 quests |
| a thing of ours (`template_item`, `item`) | our item copied from a load-order item whose model reads as the thing; placed on a measured surface, in a container or carried | every vanilla quest item |
| a container's lock, key, owner, contents | the reference's lock level and key, its owner, its items | 762 locked doors; owned containers throughout |
| a door locked or unlocked | the door's lock; a door a result unlocks starts locked | as above |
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
| Arrays past their limit | Papyrus arrays hold 128 entries | `result-limits` refuses a quest whose stage rows or a line's rows pass 128, counted as the builder writes them |

## Blocks approved: built, and still owed

The owner approved these six on 2026-11-13 and opened them to any quest on 2026-11-16 (the "Only for" column is
where each was first asked for), and ten more below. Each is a change to the form, the builder, the reader and the
paper game together, with its station at the proving ground, which the owner walks before a quest uses it.

In the form now, each with its station (block-test.md) and its recipe below: the ending with no speakers, the choice,
the kill, the arrival, the name, the fight to a yield, the fade and the fade after which a person is gone, the hearing
after a fade (a fade and a line), the spell test, a quest found at its site and the power learnt with the word wall's
look. Still owed, because no quest record uses them and the plots that plan them are with the owner: the called
ally, the visitor who wakes the player, the first theft, the potion the player made, the defence with an hour to
prepare, the place that changes, and the ending scene with speakers. Sick Hist bark is a place block (place-story).

| Block | Only for | Likely engine shape |
|---|---|---|
| a staged ending scene (this one only for the use named, never elsewhere) | a line's ending vision: a fade to black, the ending's music, named things switched in view, then the vision's messages | ImageSpaceModifier fade, a MusicType, Enable and Disable, the message boxes; vanilla's ending sequences (MQ305) |
| a choice on a message box | a line's final choice, each button setting a stage and shown while its condition holds | `Message.Show()` returning the button; a message button's own conditions; vanilla's message-box choices |
| a called ally | an ending's reward: one named person called to the player's side by a power and sent away by another | two spells of ours whose effects move the person to the player and back, with a follower package |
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
| the player's first theft starts a quest | the thieves' recruiter | a story-manager event on the first stolen thing |
| a fade to black after which a person is gone | a person who leaves at the end of a talk (the thieves' visitor, people the Chainbreakers free, the Sisei-Xul's dying man) | an ImageSpaceModifier fade with the person disabled behind it |
| a spell cast in front of a person as a test | joining the necromancers | a spell-cast event near the named person; a gate on Conjuration 20 stands in until proven |
| handing in a potion the player made | the Sisei-Xul's healing potion and painless poison | a hand-in gated on a held potion with the named effect |
| a defence with an hour to prepare | the Chainbreakers' safe house | a message starts a timer; the attackers are enabled when it ends |
| a hearing after a fade | the Lampbearers' cases and the Chainbreakers' last quest | a fade, the player moved to the hearing room, the magistrate speaking first |
| a place that changes after a line ends | Gideon held by the pirates; the merchants' post on Skeith Isle growing in three steps | sets of people and things enabled and disabled away from the player |

## How each approved block is built

The recipe each approved block is built to, from how Skyrim's own quests build the same thing. Each is still proven once
at its block-test station before a quest uses it; the station is named in the block test's walk note. What every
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
- **An ending scene with speakers** (owed until a record needs one). A Scene record owned by the quest: its actors are
  the quest's aliases by alias number, its phases run in order, its actions name an actor by alias number and a topic
  of the Scene subtype (SCEN) whose one response carries that speaker's condition. It is started from a stage's rows
  (`Start()`), never "Begin on Quest Start", which stops a scene from being started again. `ForceStart()` ends any
  other scene its actors are in; `Start()` waits. The fade is an image space modifier applied and removed around the
  change (`FadeToBlackImod`), the music a music type added for the scene and removed at its end; the last phase's end
  sets the stage.
- **An arrival** (`placeEntered`, `arrive` trigger; station 23). A trigger box of the quest at the place: a ref of
  the form on `defaultSetStageTRIG` (033F50, the base of 288 of Skyrim.esm's 330 set-stage boxes), a box primitive
  1,200 by 1,200 by 900 units, and vanilla's `defaultSetStageTrigScript` on the box with `myQuest`, `stage` and
  `prereqStageOPT`. The box is the quest's own ref, anchored at the place, so the place's quest spots give it its spot;
  the form check's `zones-scenes` rule allows exactly such a box. An objective with no marker until the place is found
  is then the record's choice: its target is a ref the stage switches on.
  Measured in Skyrim.esm (`owedstudy`): the boxes on defaultSetStageTRIG carry bounds 606.8 by 613.2 by 452.0 (the half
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
- **A quest found at its site** (station 27). The quest runs from the game's start at a hidden stage 0; a take of its
  thing or the death of its creature there sets its first shown stage. No giver, no story manager.
- **The player's first theft starts a quest.** An always-running quest's player alias registers for the tracked stat
  "Items Stolen" (`RegisterForTrackedStatsEvent`); the first event starts the quest. The story manager is used only
  where a story event exists: its own node under the event's branch node (never a change to a vanilla node), the
  quest's event code on the quest, no Run Once on a quest the manager starts more than once.
- **A stage that kills a named person.** The person's who-must-live row closes at the stage before (`must_live` with
  `to`), then the stage's row kills the person's alias (`Kill()`), which fires the person's death triggers as any death.
- **A fade after which a person is gone.** The fade in, the person disabled behind it (a row like `switch_off`), the
  fade out; the person is disabled, never deleted, so a later stage can bring them back.
- **The player's name set from a conversation** (`setPlayerName`, `character_menu`; station 21). The character menu
  (`Game.ShowRaceMenu`) opened by a stage's rows after the line ends, as Skyrim's opening opens it at a stage: looks
  and name together. The new world's start opens the same menu as a new game begins, so a record that sets the name
  later is the moment the opening's menu moves to.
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

## How record terms map to blocks

The compiler maps every record term to the form's blocks, and refuses each term outside them, in
[quest-form](quest-form.md) "Compiling a quest record". `python3 -m tools.argonia_world.quest_record export <quest id>`
prints a quest's record; `python3 -m tools.questform compile <quest id>` shows the blocks it becomes.
