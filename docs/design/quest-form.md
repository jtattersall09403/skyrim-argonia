# The quest form

A quest is data only: one JSON file per quest in one fixed form, `tools/questform/schema.json` (version 1). The
form has a field for each thing on the ceiling's list ([quest-system](../../.claude/skills/quest-system/SKILL.md)) and for
nothing else, so a quest above the ceiling cannot be written in it; how each added block is built is in [blocks](blocks.md),
"Blocks approved, all built". The generic builder turns a form into plugin records; the plugin reader turns the built plugin back
into a form; the paper game plays a form. Every field not listed here is refused (`additionalProperties: false`
throughout). Ids, form keys, editor ids and positions are plain strings and numbers.

## The fields

| Field | Holds |
|---|---|
| `version` | `1` |
| `names` | optional: the name the player sees for each item id the form names that is not a ref (a given page, a stock item), and ids the records cannot carry (a number's id, a faction's id); the reader writes them back |
| `texts` | optional: a readable item's words, by item id, for an item the form names that is not a ref (a page a line gives) |
| `places` | optional: every cell a ref stands in or a door leads to, as the player knows it: `{cell: {name, interior, entrance}}`, `entrance` an interior's outside door position. The paper game needs no other source of names |
| `quest` | `id` (the record's quest id), `editor_id` (`ARG_<code>`), `name`, `kind` (its line: `main`, `faction` for a faction's quest line, `minor` for any other; compiled from the record's group), `start`: `{by: game, stage}` (running from a new game at that stage; with `opening`, a place ref's form key, the game's opening: MQ101 moves a new game's player to that ref and starts the quest, which is then not start-game enabled itself), `{by: quest_stage, quest, quest_stage, stage}` (set to `stage` when that quest's stage is set), `{by: start_quest, stage}` (started by another form's `start_quest` result) or `{by: actor_dialogue, stage, speakers, spot, reach, hours, reset_hours}` (a town scene: started when its two speakers meet, blocks.md "A town scene") |
| `stages[]` | `number` (0 to 255); `shown` (it shows in the journal); `journal` (its text, or null when not shown); `ending`: `none`, `completed` or `failed`; `results` (applied as the stage begins) |
| `objectives[]` | `number`, `text`, `shown_at` and `completed_at` (stage numbers), `targets` (one or more ref ids: the marker points at each; the compiler reads a comma-separated record target as several) |
| `refs[]` | every person, thing, door or marker of the record's placements: `id`, `kind` (`person`, `thing`, `door`, `marker`), `placement`, `enabled` (on at the start), `hostile` (a person the quest asks the player to fight: the builder sets aggression from it), `lock` (`{level: novice, apprentice, adept, expert, master or key, key: <item id>}` on a container or door), `owner` (a container's: a person ref or a faction id), `contents` (a new container's exact contents, each `{item, count}`), `count` (a stock item's count in one placed reference), `allies` (a new person's groups: factions by load-order key, a place's among them, or by the form's faction id; members of one never fight each other; the compiler gives every person it places in a hostile-held place its town faction), `held` (a new person of ours held captive, who stays on her spot through any fight), `freed` (`{stage, to}` beside `held`: from that stage on she walks out of her cage and away to the form's ref `to`), `crime_faction` (a new person's law: the place's crime faction by load-order key, which the compiler gives a person it places at a drafted place; never on a hostile or existing person), `parent` (a marker ref of the form this new thing or person hangs on: it shows while the marker is on; with `parent_opposite: true`, while it is off: a set that changes together), `level` (a new person's or creature's fixed level), `name`, `destination` and `text` (what the player sees: the ref's name, a door's destination, a readable's words; the reader writes back what is built), `at` (where it stands: `cell`, `interior`, `x`, `y`, `z`, and `rz`, its heading in radians, 0 facing +y; at a new-world place, the placement's row of the place's `quests.jsonl`, set in the place studio's Quests layer, where an exterior spot names the new world's worldspace `000800:ArgoniaNewWorld.esm` as its `cell` and the builder takes the cell holding x, y, and a room's spot names that room's cell in `ArgoniaNWPlaces.esp`; a placement with no row has no `at` and is not placed yet) |
| `placement` | `{existing: <form key>}`, or a new placement `{base: {kind, id}, anchor}` with `kind` `template_person` (a person or creature of ours on a template), `template_item` (a new item of ours on a template item, called by the ref's `name`), `item` (a stock item, or an item whose id is the ref's own) or `existing_base`, (an `existing_base` that is a static or an activator, with the ref's `name`, is built as an activator of ours of that shape and name, and the base's `sound` is what it sounds when used), and `anchor` `{near: <existing reference's form key>, rule}` or `{place: <census place id>, rule}`, `rule` `surface` or `navmesh` (the builder resolves the exact spot); a thing may instead sit in `container` (another thing's ref id) or be `carried_by` a person ref |
| item ids | a condition, a result, an `if_held` and a lock's key name a unique thing (a `template_item`, or an item whose id is the ref's own) by its ref id, and a stock item by its item id; never a unique thing's base |
| `lines[]` | `id`, `speaker` (ref id), `kind` (`greeting`, `topic`, `answer`, `speaks_first`, `scene`: a line of a scene, with `scene`, its scene's id; a scene's lines are said in the form's order when a `play_scene` starts it, and only its last line has results), `prompt` (the player's words, with the label of each check the prompt's lines make; null for a greeting or speaks-first), `text` (the spoken words, or the gist when `written` is false), `conditions`, `results`, `first_stage`, `last_stage`, `answers` (for a question: its answer lines' ids), `leads` (an exchange the speaker starts). Lines of one speaker are tried in order: the first whose conditions hold is said |
| `triggers[]` | `id`, `kind` (`take`, `use`, `death`: with `ref`; `arrive`: with `ref`, a `marker` on defaultSetStageTRIG (`033F50:Skyrim.esm`), the trigger box the player walks into; `yield`: with `ref`, a person a stage's `fight_to_yield` fights, who yields instead of dying; `cast`: with `ref` (a person), `school` and optional `effect` (a spell or magic effect of the load order: only that one passes), either `prerequisite` and `sets` or, with neither, `number` (set to 1 by the cast, for a line to be gated on); `quest_stage`: with `quest`, `quest_stage`; `theft`: the player steals anything (OnItemAdded on the player, the stat Items Stolen risen since the quest started); `wake`: the player wakes from sleep; `timer`: with `hours`, that many game hours after its prerequisite stage begins), `prerequisite`, `sets`; a take, use or death may carry `until` (a stage: it no longer fires once the quest's stage is at or above it); a take with an `until` may carry `seen` {`by` (a person's ref), `sets`, `until`}: taken while that person, alive, detects the player, and with the quest's stage below that `until`, it sets that stage and not the take's own, which is at or above the take's `until`; a death may carry `choice: true` (killing them is the player's choice) |
| `must_live[]` | `ref`, `fail_stage` (a failed ending), `main_message` (the death also shows the kind's message once: only on a main or faction quest, where it is true; a minor quest's death only fails it), optional `message` (must be the kind's own words), optional `from` and `to` (stages: the row holds only while the quest's stage is from `from` up to `to`; either may be left out; `from` is never before the quest's first shown stage; a person must live until a stage: `to` is the stage below it, and a `death` trigger of the same ref may open only above `to`, so the death fails the quest up to `to` and from the next stage moves it on or does nothing, never both at one stage, which the compiler refuses as `death both ways`); the builder makes the quest's start check they are alive when its window holds the start stage |

A **speaks-first** line is the one package a quest has: the person stands where `at` says, a few steps from where the player appears, and says it; he does not walk.
The line is the person's own opening: he knows the player and says what he came to say, and the player's choices
that follow answer it: its `answers`, which its response links to, are what keeps the dialogue open after it (a
force-greet whose response links nowhere is said in passing and the menu never opens). The opening moves no stage:
its answers set the stage that closes the window (Dralin's five gear picks), so a player who walks away meets it
again. A line with nothing to follow (a threat before a fight) carries `passing: true`, links nowhere and may move
the stage. It is never copied as a topic the player starts or as a greeting. `speaks-first-leads` refuses a copy, an
unmarked opening with no answers, and an opening with answers that moves the stage. The force-greet package sits on the
person's quest alias, whose packages outrank his own routine; a person the quest places greets a player within 500
units of his spot (farther when the door the player comes out of is farther), a person of the place within 2000 of his
post. A person in a core exchange offers no other player-chosen topic while it is open: the quests' seed adds
GetStage != n to his other quests' topics and overrides the places' talk and rumours (ArgoniaScenes.esp, loaded before
it) with the same holds. `plugin.sh quests` reads the built plugin back for both: `coreholds --check` and
`speaksfirst`. An exchange in order is a chain, as Bethesda builds a report then a decision (MQ104
05DD45, MS05 0534DF): a topic's `replies` (on the record, or on its written line) are offered only as linked replies to
its line, in its branch and never as top-level topics, and a reply may have replies of its own; the last step sets the
stage, and a reply open after the stage its line moves to keeps the stage it lands on in its window. `speaksfirst`
fails a reply that is also a top-level topic. An optional step (a reply gated on what the player holds, whose own replies the line before
also offers: the jar between the report and the choice) is offered alone: each later step is said two ways, as
Bethesda pairs a topic's responses: once the optional step is said (a `chain.` number it sets as it begins, which the
line before resets), and when the optional step's gate fails; `speaksfirst` fails a line that offers both at once.

**Core exchange first.** A line may carry `core: true`: it belongs to its speaker's core exchange (a first meeting the
quest stages, the naming, the offer, the choice, the report back: what the player must finish for the quest to make
sense). At a stage where a person has a core line open, that person offers nothing else the player can choose: no
other topic of the quest (the compiler refuses one: `core exchange first`), no other quest's topic, no place talk and
no rumour (the builder adds GetStage(quest) != n for each such stage to every other player-chosen response of that
person, in whichever plugin it is built: `CoreHolds`). The general topics come back the moment the stage moves on. A
greeting stands beside a core line: it is the person's own opening, never a choice.

**Who leads.** A person the player would expect to take the initiative (one who sent for the player, one the player
is brought before, a guard who stops them, one reacting to what the player carries or did) leads: he speaks first
where he would walk up, else his greeting at that stage is his opening line and the player's first prompt answers it.

**Topic order.** A quest's topics have topic priority 60 and place talk and rumours 40, so the quest's head the menu
(Skyrim's quest-line topics sit at 50 to 99, its town talk at 30 to 40).

**Stages are by done.** As in the engine, setting a stage that is already done does nothing (its journal entry and
results never come twice), and a quest's stage as a line's window reads it is the highest stage done: `stage-order`
keeps every stage set above the stage it is set from, so nothing rests on what the engine reports after a lower stage
is set (never measured).

**Windows.** A line is open while the quest's stage is from its first stage to its last. A trigger is open while its
prerequisite stage is done and the stage it sets is not (the vanilla scripts' test), so it can still fire after the
quest has moved past its prerequisite; with `until`, only while the quest's stage is below `until`. A take, use or
death that stands for one step (a fail-forward: the broker's death in place of talking to him) carries `until`, so it
never sets its stage, and shows its journal entry, after the quest has moved on. An objective is active at a stage it
is shown at and not completed at.

**Checks on the prompt.** As in Skyrim, a prompt shows the check its line makes, in brackets: `(Persuade)` for a
Speech check (`(Intimidate)` is also Speech's), the skill's name for another (`(Alchemy)`, `(One-handed)`),
`(<n> gold)` for a gold check, both where both apply; never a threshold. The lines of one speaker and prompt (a check
and the fallback said when it fails) share the label.

**Ownership.** As in Skyrim, a thing taken from a container another owns is stolen, whoever opened it and however: a
key opens a lock without a crime, but does not make what is inside the player's. Where a quest means "she lets you
have it", the stage the giving line sets carries `give_ownership` on the container, and what it holds is the
player's.

## The vocabularies

**Conditions** (`is`; all of a line's conditions must hold; any condition but `number_compare` may carry `not: true`, which turns it round: its comparison is inverted, and `number_compare` says it with its `op`):
`stage_is`, `stage_at_least`, `stage_done` {quest, stage}; `number_compare` {number, op (`=`, `!=`, `<`, `<=`, `>`,
`>=`), value}; `in_faction` {faction}; `rank_at_least` {faction, rank}; `item_count_at_least` {item, count};
`gold_at_least` {gold}; `skill_at_least` {skill, value}; `alive`, `dead`, `speaker_is` {ref}; `regard_at_least`
{ref, value}; `race_is`, `sex_is` {value} (the player's); `spoken_before`, `not_spoken_before` (the speaker to the
player); `speaker_at` {ref} (the speaker stands at a marker of the form); `kind_count_at_least` {kind, count} (the player holds so many items of a kind
of the form's `kinds`). The last two are designed and not built ([blocks](blocks.md), "Designed, not built").

**Results** (`do`): `set_stage` {stage} (this quest), with optional `if_number` {number} (a stage's result only: it moves on only if that number is set already, for a thing whose reading, or a spot whose arrival, is counted) or `if_held` {item} (a stage's result only: set
the stage as this stage begins if the player already holds the item); `give_item`, `take_item` {item, count}; `give_gold`,
`take_gold` {amount}; `set_number`, `add_number` {number, value} (a stored number: a flag, a counter, a standing, a
quest's own liking); `join_faction`, `leave_faction` {faction}; `set_rank` {faction, rank}; `make_enemy`,
`make_peace` {faction} (a faction of the load order by its form key: its people attack the player on sight, or no
longer do); `teach_spell`, `forget_spell` {spell} (a spell, power or lasting ability of the load order by its form
key, which the form's `names` must name: the player learns or loses it under that name; a power of ours sits in the
voice slot, [blocks](blocks.md) "A power of ours"); `add_perk`, `remove_perk`
{perk} (a perk of the load order by its form key, which the form's `names` must name: the player gains or loses it
under that name); `mark_on_map` {ref} (a ref of kind `marker`: shown on the map, fast travel once visited);
`set_bounty` {faction, amount} (a crime faction of the load order by its form key; `amount` 0 or more, 0 clears the
bounty); `own_room` {cell} (an interior cell of the load order by its form key: the room and the unowned things in it
become the player's); `raise_skill` {skill, by} (one of the schema's skills, `by` 1 to 10); `open_recipe` {item, at, needs} (a stage's result only: from that stage on the player can make `item` at the workbench `at`, one of `forge`, `cookpot`, `tanning`, `smelter`, from `needs`, 1 to 6 {item, count}); `learn_ingredient` {item} (an ingredient of the load order: the player knows every effect of it); `change_regard` {ref, by};
`switch_on`, `switch_off` {ref}; `lock_door`, `unlock_door` {ref}; `give_ownership` {ref} (an owned thing, a
container, becomes the player's: what it holds is theirs to take); `show_message` {text}; `speaker_hostile` (a
line's only: the speaker attacks); `start_quest` {quest, stage}; `kill` {ref} (the person dies, and their death triggers fire as for any death); `fade` {to: `black` or `clear`} (the screen fades to black and holds, or fades back in: what the results between do happens behind the black, so a switch there may be beside the player); `character_menu` (the name entry alone: the player names their character; looks and body were made at the new game); `choice` {text, buttons} (a stage's result only: a message box whose 2 to 10 buttons {label, stage, conditions} each set their stage; a button whose conditions fail is not shown and the others keep their numbers); `fight_to_yield` {ref} (a stage's result: the person fights the player until beaten, then yields instead of dying: a `yield` trigger on them, whose prerequisite is that stage); `learn_power` {spell} (a stage's result only: the Greybeards' word-giving effect and the word wall's sound, then the power taught, named in `names` as for `teach_spell`); `bring_to_player` {ref} (the person, switched off until then, stands a few steps in front of the player, facing them); `play_scene` {scene} (the scene of the form's `scene` lines plays); `take_made_potion` {effect, stage, poison?} (a potion the player made, a poison with `poison`, carrying the effect is taken and the stage set; a bought one never counts; with none, nothing happens); `give_ally` {ref, call, dismiss} (a stage's result only: two powers taught under those names: the call brings the person to the player's side to follow them, the other sends them home; a dead ally's call says so and does nothing); `move_to` {ref, to, side} (a person moved to a spot); and, designed and not built ([blocks](blocks.md), "Designed, not built"), `move_player` {to} (the player moved to a marker behind a fade) and `take_kind` {kind, count} (so many items of a kind taken from the player).

**A ref that moves about** (the same section of blocks): a person's `day` {from, to, at} and `errands` {while, at, hours, metres, then}; a thing's `uses` {conditions, results}; a seller's `sells`; an `arrive` trigger with `number` in place of a stage, which is counted from the start of the game.

## The rules

`python3 -m tools.questform check <file...>` runs the schema and then each rule (`tools/questform/rules.py`); each
failure is one line naming its rule.

| Rule | Fails when |
|---|---|
| `schema`, `vocabulary` | a field is missing, of the wrong type or not in the form; a condition or result word is not in its vocabulary; `speaker_hostile` is a stage's result; `if_held` or `if_number` is a line's; `not` is on `number_compare` |
| `unique-ids` | two stages, objectives, refs, lines, triggers or who-must-live rows share an id |
| `stages-exist`, `refs-exist` | a stage or ref named anywhere is not in the form; an answer is not a line; a locked door is not a door |
| `not-placed` | a ref anchored at a place has no `at`: its spot is not set yet (at a new-world place, in the place studio's Quests layer) |
| `block-owed` | the form uses a block that is designed and not built; `compile --paper` lets it through for the paper game |
| `moves-about` | a spot of a day, an errand, a move or `speaker_at` is not a marker; a line or a use moves somebody before a fade to black; an errand doesn't clear its number as it ends; an errand's end or a use sets a stage |
| `placement` | a new placement has not exactly one of an anchor, a container and a carrier; a container holds a non-thing; a carried thing is not an item or its carrier not a person; a `template_item` has no `name`; a `level` is on anything but a new person; a `count` on anything but a stock item placed by an anchor |
| `lock`, `owner`, `contents` | a lock on anything but a door or a thing, or its key not an item; an owner on anything but a thing, or not a person or faction; `give_ownership` of anything but a thing with an owner; contents on anything but a new container, or naming a ref |
| `item-id` | an item is named by a unique thing's base, or a stock thing by its ref, or a ref that is no item thing |
| `journal-text` | a shown stage has no journal text; an ending does not show |
| `way-out` | a stage that is not an ending has no line, trigger or result that moves the quest on |
| `reachable` | a stage cannot be reached from the start (a who-must-live death reaches its failed ending) |
| `objective-target-on` | a shown stage that is not an ending has no active objective, or a target of an active objective is not on there: on means enabled, switched on by a stage at or before it, or left on by every stage of another quest that starts this one (its `quest_stage` start or a `start_quest` result); the forms checked together are where that stage is read from, so a quest started by another is checked with that quest's form. `questcheck`'s `target-on` judges the built plugin by the same rule |
| `asked-is-target` | a thing to take or use is not a target at its prerequisite stage; a person whose line moves the quest is not a target at that stage (a thing that can be had before the quest asks for it is a target only at the later stage that asks, where the same act sets the same stage: an earlier marker would show what no one has told; the same for a person met before the quest sends the player to them) |
| `completes-on-target` | the line (its speaker, or a thing its conditions or results name) or the take or use trigger that completes an objective concerns none of its targets |
| `hand-in` | a line that takes a thing is not gated on holding it, or is not open from the stage a take trigger of that thing opens to the stage the trigger sets (holding it early still works; the take moves only an in-between stage) |
| `held-take` | a take trigger's prerequisite stage does not set the trigger's stage `if_held` its item (a thing taken before the stage began would move nothing) |
| `line-window` | a first stage is after the last; a line offered before the first ending stays open into it |
| `switch-cause` | a stage that switches a reference can be set by a death, another quest's stage, the start or another stage (the player could be anywhere); a line, a take, a use, an open, a timer's end or the player's arrival in a zone may set it |
| `away` | a switched reference is in the same cell as the speaker or the taken or used thing, or, both outdoors, under `AWAY_UNITS` (18,000) from it; a position is missing (another interior, or across the interior/exterior line, is away) |
| `result-limits` | the stages hold more than `MAX_STAGE_RESULTS` (128) rows once built, counted as the builder writes them (`rules.built_rows`: the start checks, every result with `if_held` as two, each objective completed and shown, SetActive, and on each ending its closing row, the side-quest count and Stop; `check --set` adds the rows other forms put on its stages), or a line more than `MAX_LINE_RESULTS` (128) |
| `must-live-fails` | a who-must-live row's stage is not a failed ending |
| `must-live-window` | a who-must-live row holds before the quest's first shown stage (its death would fail a quest the player has not begun), or its `from` is after its `to` |
| `main-message` | a minor quest's who-must-live row shows the message |
| `death-hostile` | a death trigger names a person neither hostile nor who-must-live, and the kill is not marked the player's choice |
| `leads` | a line marked `leads` (an exchange its speaker starts) whose speaker has no speaks-first line or greeting open at its first stage |
| `speaks-first-leads` | a speaks-first line is copied as a topic or greeting of the same speaker and words in its window (the person leads; the player answers) |
| `stage-order` | a stage's result sets a stage not above it, a line's not above its last stage, a trigger's not above its prerequisite, or a who-must-live row's failed ending is not above every stage of its window |
| `trigger` | a ref carries two death or two use triggers (a who-must-live row without the message is a death script too), or a thing is taken towards more stages than the builder can watch (two for a new placement of ours, one for any other) |
| `speaks-first` | more than one speaks-first line |
| `answer`, `prompt`, `speaker` | an answer line is no topic's answer, or a line's answer is not an answer line; an answer that sets a stage waits at a stage where no line that can be said first leads to it; a topic or answer has no prompt; a line's speaker is not a person |
| `hostile`, `created` | a hostile ref is not a new person; a thing made in a container starts off, or is switched, locked, given or used |
| `line-said` | a line has every condition of an earlier line of the same speaker, kind and prompt whose window covers its own: the engine says the first that holds, so it is never said |
| `spell`, `enemy` | a taught or forgotten spell is not named by a form key, or the form's `names` give it no name; a faction made enemy or at peace is not a form key |
| `perk`, `bounty`, `room` | a given or taken perk is not named by a form key, or the form's `names` give it no name; a bounty's faction, or an owned room's cell, is not a form key |
| `map-marker` | `mark_on_map` names a ref that is not of kind `marker` |
| `recipe` | `open_recipe` has no needs or more than six, names one thing twice, names a ref of the form that is not a thing, or `learn_ingredient` names a ref of the form; the builder also refuses an unknown workbench |
| `regard-range` | a `change_regard` step is 0 or beyond 4 either way, or a `regard_at_least` value is outside -4 to 4 (regard is Skyrim's relationship rank, kept between -4 and 4) |
| `late-trigger` | a take, use or death trigger can fire while the quest stands at a later stage than the one it sets (not an ending): walked over what is done from the start (`rules.ways`: every result, line and trigger taken as able to fire, but a line asking for a thing a take trigger still waits for), it is open at such a stage; or its `until` is not above its prerequisite |
| `check-label` | a line's skill or gold check is not labelled on its prompt, or the prompt of a speaker's lines carries a label none of them checks, another amount, or a threshold (`(Speech 25)`) |
| `prompt-self` | a line's prompt calls its own speaker by the name the game shows over them ("Are you Nesh-Deeka?" said to Nesh-Deeka) |
| `objective-left` | the quest can move from a stage an objective is shown at (by the stage's results, a line open there or a trigger whose prerequisite it is) to a stage that is not an ending and does not complete it |

**The set.** `python3 -m tools.questform check --set <dir or forms...>` also checks the forms as the quests one game
holds (`rules.check_set`):

| Rule | Fails when |
|---|---|
| `set-start` | a quest is started more than one way (its `quest_stage` start and a `start_quest` result, or a new game and a result); a `start_quest` quest has no result that starts it, or results that can both fire in one play (more than one stage, unless each is an ending of one quest); a result starts a quest at another stage than its start |
| `set-stages` | a form names a quest that is not in the set, or a stage that quest does not have (its start, a quest-stage trigger, a stage condition, a `start_quest` result) |

## How a form becomes records

`tools/ArgoniaPlugin/QuestForm.cs` is the one builder: every form becomes the same shape of records, and no quest has
code of its own. Anything it cannot build exactly fails the build with one line naming the quest and the rule
(`questform <quest>: <rule>: <what>`); it never approximates.

**The quest.** One quest record: Run Once; type Main Quest for kind `main`, Side Quest otherwise; Start Game Enabled
when the form starts `by: game`, and that start stage carries the Start Up Stage flag; priority 50. A quest started
`by: start_quest` has neither: another form's `start_quest` result starts it. Each stage is one log
entry: its journal text when shown, and the flag Complete Quest or Fail Quest for an ending. A form started by another
quest's stage adds a start row to that quest's stage (below), so that quest must be built from a form too.

**The aliases.** One alias per ref, named by the ref's id, in the order the form lists them. An existing or a placed ref
is a forced reference (allowed disabled when it starts off); a thing whose placement is a container is a
create-in-container alias into the container thing's alias (an item thing only, on from the start). A ref two forms name
by one id is one placement: both must state it alike, and a thing made in a container belongs to one quest. A made thing
has no reference, so no result switches or locks it and no trigger watches it.

**The placements.** An existing ref is made persistent in our plugin with its starting state (on or off); it is refused
when it hangs on an enable parent or is the wrong kind (a person must be an actor, a door a door). A new ref is a
persistent placed reference (flagged disabled when it starts off) at the spot its anchor gives:
- the spot is the form's `at` when it has one, else the anchor ref's own position (`near`); a `place` anchor needs `at`
  (refused as `not-placed` without it); an `at` whose `cell` is a worldspace stands in that worldspace's cell holding
  x, y; a ref faces the form's `rz` (a person by a load door faces where the player comes out of it);
- a load door as the anchor of the person who speaks first (or of a ref with no `at`) means where the player comes out
  of it, a step (100 units) further on, so the spot is in
  front of the door and clear of the arrival point;
- then the rule: `navmesh` takes the centre of the nearest free triangle of the cell's navmeshes (an exterior spot also
  looks in the eight cells round it, at the height of the ground under the spot nearest the form's, or at the form's
  own height when a navmesh lies right under the spot there, as on a giant tree's roots the surface reader does not see)
  and is refused when that is over 300 units from the spot; `surface` seats a person on the modelled surface or land
  under the spot nearest its height, and a thing by its mesh's real triangles, never its bounds: its feet are the
  mesh's lowest vertices in its heading; a spot whose every foot is on a surface or sunk into one by no more than 24
  units was seated by hand and keeps its origin exactly; otherwise it sinks until every foot of the surface most feet
  stand on reaches it; a door at the very spot of another surface thing of the form (a cage's door) takes that
  frame's seat; an editor marker (an X marker, a zone, an auto load door's) or a base with no mesh settles its origin
  on the surface under it and rests its bounds' floor there;
- a loose thing (an item the form places in the world) stays exactly where it is seated: its reference carries Don't
  Havok Settle, as Bethesda's placed quest pieces do (DA01's broken Azura's Star, C01's blade piece); a thing meant to
  fall or roll says `falls: true` and is left to the game's physics. It still lies across what holds it (two logs, a
  board), never along one round crest;
- a thing `picked` from a plant (a TREE or FLOR form key) is our copy of that plant, named for the thing, its harvest
  giving the thing, at the form's exact spot (never seated, never settled: a plant is static); a `take` trigger on it
  fires on the plant's activation (vanilla's set-stage-on-activate, or `ARG_AliasEffects` On activate with an
  `until`), as Bethesda's quest plants are picked (A Return to Your Roots' Crimson Nirnroot);
- by a load door, the navmesh must lie within 150 units (`DoorStand`) of that spot at the player's height; where none
  does, the person stands on the surface there (a deck, a floor), a step from the player, and will not walk (the build
  log says so); no surface at that height is refused;
- where there is no navmesh within 300 units, a person the player does not fight stands at the form's exact `at` and
  will not walk (the build log says so); a person the player fights, or one with no `at`, is refused;
- a creature whose `at` is more than 50 under the water swims at that depth, over a navmesh no more than 300 units
  across from it and any depth below: 92 of Skyrim's 98 outdoor slaughterfish are placed so (measured in Skyrim.esm);
- a thing fixed on a wall or a trunk has a turn about x or y in its `at` (`rx`, `ry`, from its spot's `rot`), and stands
  exactly as set, never seated on the ground under it;
- a person placed by a load door faces where the player comes out of it.

**The persons.** A new person is a base of ours (`ARG_R_<ref>_Base`) templated on the form's base with everything taken
from the template but the stats (the form's `level`, else the template's own; automatic stats; its sex) and, when the
form names them, the base data: the name the player sees is the ref's `name`. A person the player is asked to
fight (`hostile`) keeps its template's AI data with the aggro radius on, as Skyrim's placed hostiles do: the
template's ring, else Skyrim's commonest ring for its race, so it never engages or chases beyond it; its aggression is
the template's when Aggressive or more (it fights by its factions), else very aggressive inside the ring; brave at
least, no crime. An existing person cannot be hostile.
A new person keeps the law of where it stands, never a Skyrim hold's: its template's factions are written on the base
without any faction that tracks crime outside our plugins, and its crime faction is the place's own (`crime_faction`,
which the compiler gives a person it places at a drafted place with a crime faction) or none (a hostile person, or a
place with no people); questcheck's `law` check fails a base that takes its template's factions or keeps a foreign
crime faction.

**The stage rows.** The quest carries `ARG_QuestStages` (`papyrus/ARG_QuestStages.psc`), one script for every form. Its
properties:
- `Op` (ints), `What` (forms), `Num` (floats): the rows, three parallel arrays, at most 128 in all;
- `Stages` the stage numbers that have rows; `StageFrom[k]` and `StageTo[k]` the slice of rows of `Stages[k]` (from, up
  to but not including to); each such stage has a fragment that runs its slice through `ARG_Effects.Run`;
- `QuestId` and `Kind` the form's quest id and kind; `Labels` what the records cannot carry, for the reader:
  `quest=<id>`, `kind=<kind>`, `name=<kind>|<what it became>|<the form's word>` (a number, story item, faction, race,
  skill or quest id the records hold under another form), and `trigger=<id>|<kind>|<ref or quest>|...` for each
  trigger (with `choice` for a death the player chose).

A stage's rows run in this order: the who-must-live start check (the start stage only); the stage's own results; the
objectives it completes, then those it shows (the stage that shows the first objective then sets the quest active);
the rows other forms added to this stage (a quest it starts, a trigger of another form's quest on it); the ending's
closing rows (one row, CompleteAll or FailAll, closing every objective still open; Side Quests Completed counted for a completed
minor or faction quest); and Stop, always last, on an ending.

**The operations** (`papyrus/ARG_Effects.psc` carries them out; the numbers are the script's):

| No. | Name | What | Num |
|---|---|---|---|
| 1 | SetStage | | a stage of this quest |
| 2, 3, 4 | ShowObjective, CompleteObjective, FailObjective | | an objective |
| 5, 6 | SetActive, StopQuest | | |
| 7 | IncSideQuests | Skyrim.esm's AchievementsQuest | |
| 8 | FailIfDead | a person | the failed ending (set when dead; the rest of the rows are skipped) |
| 9 | SetStageIfRunning | a quest | its stage |
| 10, 13 | IfStageDone, IfStageAtMost | a quest | a stage: guard the next row |
| 14 | IfHolds | an item | how many the player must hold: guards the next row |
| 15, 16 | CompleteAll, FailAll | | the highest objective: every objective up to it shown and open is closed, in number order |
| 11 | IfQuestOpen | a quest | guards the next row |
| 12, 35 | StartOnStage, StartQuest | a quest | the stage it is set to |
| 20, 21 | GiveItem, TakeItem | the item | how many |
| 22, 23 | GiveGold, TakeGold | Gold001 | how much |
| 24, 25 | SetNumber, AddNumber | the number's global | the value |
| 26, 27 | JoinFaction, SetRank | the faction | (27) the rank |
| 28 | ChangeRegard | the person | by how much |
| 29, 30 | SwitchOn, SwitchOff | the reference | |
| 31, 32 | LockDoor, UnlockDoor | the door | |
| 36 | GiveOwnership | the reference | its owner becomes the player (`SetActorOwner` with the player's base) |
| 37, 38 | TeachSpell, ForgetSpell | the spell under its own name, else our copy | (`AddSpell`, `RemoveSpell` on the player) |
| 39, 40 | MakeEnemy, MakePeace | the faction | (`SetPlayerEnemy` true or false) |
| 41 | LeaveFaction | the faction | (`RemoveFromFaction` on the player) |
| 42, 43 | AddPerk, RemovePerk | our copy of the perk | (`AddPerk`, `RemovePerk` on the player) |
| 44 | MarkOnMap | the marker's reference | (`AddToMap(false)`: shown, fast travel once visited) |
| 45 | SetBounty | the crime faction | the bounty (`SetCrimeGold`; 0 clears it) |
| 46 | OwnRoom | the interior cell | (`SetActorOwner` with the player's base) |
| 48 | OpenRecipe | our recipe (a ConstructibleObject) | (nothing: the recipe's own condition, this quest's stage done, opens it) |
| 49 | LearnIngredient | the ingredient | (`LearnAllEffects`, SKSE) |
| 47 | RaiseSkill | | `by` + 100 times the skill's index in the schema's skill list (`ARG_Effects.SkillName` names it; `IncrementSkillBy`) |
| 33 | ShowMessage | the message box | |
| 34 | SpeakerHostile | | the line's speaker attacks the player |

A `set_stage` result is row 1 (with `if_held`, IfHolds before it); the other form results are rows 20 to 49 by their word. A number is a global
(`ARG_N_<id>`), a faction (when the form gives no form key) a faction record of ours, a message a message box named by
the quest and a hash of its words. An item is a form key; a thing of this or another form being built (a stock thing:
its item; a `template_item` or an item whose id is the ref's own: our new item, below); a page of the form's `texts`;
or a story item whose first Skyrim record (`item_asset_record`) is an item of the load order. A taught spell named by the
winning record's own name is that spell itself, so a tome of it later teaches nothing new; under another name it is our
copy of the load order's spell (`spell:<form key>`, `ARG_S_<name>`) carrying the name the form's `names` give it, so
the player sees our name on its fixed effects; one copy per spell, and two forms naming it differently are refused
(`spell`). A faction made enemy or at peace, or given a bounty, is the load order's own (`faction`: one of ours has no people). A
given perk is our copy of the load order's perk (`perk:<form key>`, `ARG_P_<name>`, playable as the template is) carrying
the name the form's `names` give it, one copy per perk, as a spell. A home's cell and a bounty's faction are the load
order's own, by form key (`form-key` when no plugin holds it); a recipe is a ConstructibleObject of ours
(`recipe:<quest>:<stage>:<item>`, `ARG_C_<name>`) making the item, one of it, at Skyrim's own crafting keyword for the bench
(`CraftingSmithingForge`, `CraftingCookpot`, `CraftingTanningRack`, `CraftingSmelter`) from the needs, open while its stage
is done (the one condition, `GetStageDone` on this quest), the way Skyrim gates its own recipes; the reader reads the
recipe back from the order of op 48 and its record (`recipe` when the needs are not 1 to 6 or the bench is none of the
four; `vocabulary` when a line holds it); a learned ingredient must be an ingredient of the load order (`item`). A map marker must be a ref of the form of kind `marker`
(`map-marker`).

**New items.** One record of ours per id (`item:<id>`), whichever form names it first: a `template_item` is a copy of
its template; an item whose id is the ref's own, or a page of `texts`, is a copy of Skyrim's iron key
(`RiftenConfiscatedGoodsChestKey`) when a lock names it as its key, else of a note (`WIAddItem07Note`) when it has
words, else of a glazed pot (`GlazedPot01`); named by the ref's `name` (or the form's `names`), a book with the ref's
`text` (or `texts`), its scripts dropped. Those three are stand-ins: a thing the player sees is a `template_item` on an
item of the load order whose model reads as what the thing is called (a lidded jar for a jar of sap, a bucket, a
necklace), never a Nordic-specific model. A door that a result unlocks starts locked.

**The lines.** A line's words become responses (one subtitle each) by whole sentences, packed while a response
stays within 120 characters; a sentence longer than 150 is split across responses at a word boundary (after the last comma,
semicolon or dash before 150, else at the last space), each piece at most 150, never inside a word; the pieces read back
joined by a space equal the designed line (`QuestForm.Pieces`).
Every response carries `ARG_LineEffects` with the line's rows (`Op`, `What`, `Num`), `Owner` (the form's quest),
`Line` (the line id) and `Written`; a line with rows runs them as it ends, except the speaks-first line, which runs
them as it begins. Every line's conditions, in this order: the speaker is the person; the quest's stage is at least the
first stage; at most the last stage; then the form's conditions (`not` inverts the comparison).
- A `topic` is a topic under its own top-level branch; lines with the same prompt share one topic and are tried in
  order. An `answer` is a topic in its question's branch, and the question's response links to it.
- A `greeting` is a Hello response of the quest.
- A `speaks_first` line is the start topic of a Blocking branch, alone (Bethesda's shape: MQ103FarengarIntroForcegreet,
  MQ102AlvorHelpForcegreet), its response gated on the force-greet package being current (GetIsCurrentPackage), so it
  opens the dialogue whenever the package brings him to the player; its answers are top-level topics it links to
  (Bethesda's continuation sits in a Top-level branch, MQ103FarengarIntroA0), offered in the menu while the window
  holds. With it goes the quest's one force-greet package on the speaker: a copy of vanilla's
  `MS05InductionForcegreet` (template ForceGreet), held while the line's window is open, never in combat or while the
  player moves into a new space. He waits at his reference, greets a player within 500 units and walks up to 300. A quest
  has one such package, so one person speaks first. Placed by a load door, he stands a step from where the player comes
  out of it, at the player's height, facing it: on the navmesh there when the player comes out on navmesh (then within
  the 500 units, with a walk over navmesh between them), else on the surface there, within 150 units, so he greets
  without walking. Anyone else who speaks first stands on navmesh (one standing where there is none is refused). The
  build log prints his spot and the distance.
- A line open only after the quest ends (its window holds an ending stage) lives on `ARG_Talk`, the always-running
  quest, because a stopped quest's topics are never offered; such a line may not be open before the first ending and
  into it, and cannot speak first.

**The triggers.** Each is a vanilla script on the ref's alias, but one with `until`:
- `take` (a thing): `defaultSetStageOnPlayerAcquire` with the prerequisite and the stage to set. Takes of one thing that
  set one stage from several stages are one script, from the lowest of them (deaths of one person likewise). A second take of a placed thing that sets
  another stage is vanilla's reference script `defaultSetStageOnPlayerAcquireItem` on the thing itself. A thing held
  before its take opens is the stage's `set_stage` with `if_held`: IfHolds (the item, 1), then SetStage;
- `use`: `defaultSetStageOnCloseBook` for a book, else `defaultSetStageAliasScript` (activation) for the thing or
  door; a made thing is taken, not used;
- `death` (a person): `defaultSetStageOnDeathRefAlias`; one open from the start also adds the start check, so a death
  before the quest began moves it as it starts;
- a take, use or death with `until` is `ARG_AliasEffects` on the ref's alias instead, its rows guarded as a
  who-must-live window is: IfStageDone(prerequisite), IfStageAtMost(until - 1), then SetStageIfRunning(sets), its label
  carrying `until=<stage>`. Its `On` names the event the vanilla script of the kind hooks: left out for a death
  (OnDeath), 1 for a take (OnContainerChanged into the player), 2 for a use (OnActivate by the player), 3 for a book's
  use (OnRead). A take's `seen` puts four rows before those: IfStageDone(prerequisite), IfStageAtMost(its until - 1),
  IfSeenBy(the person), SetStageIfRunning(its sets), the label carrying `seen=<person>~<sets>~<until>`;
- `open` (a door or a container the player opens, picked, keyed or unlocked, never only tried): always `ARG_AliasEffects` On 9
  (OnOpen by the player) on the door's alias, its rows IfStageDone(prerequisite), an `until`'s IfStageAtMost(until - 1),
  SetStageIfRunning(sets);
- `quest_stage` (another form's quest): two guarded rows on that quest's stage, IfStageDone(prerequisite) then
  SetStageIfRunning(sets).

A ref carries one trigger script of a kind.

**Who must live.** Every row adds the start check (FailIfDead) while its window holds the start stage. A row without
`main_message` sets the failed ending on the person's death: with vanilla's death script from any stage, or, with a
`from` or `to`, through `ARG_AliasEffects` with the window's guards. A row with `main_message` (main or faction quest
only; a minor quest's is refused) is held by the mortal watch: `ARG_MortalWatch`, one always-running quest with an
alias per person, named `<quest>|<ref>`, running `ARG_AliasEffects` on the death: if the quest has not ended, the window
guards, the message box, the window guards again, then the failed ending if the quest runs. There are two messages, by
kind: the main quest's ("... the main story can no longer be finished ...") and a faction's ("... this faction's story
can no longer be finished ..."); a row's `message`, when given, must be its kind's own.

**Nobody essential or protected.** At the end of the seed `Mortality.Clear` takes Essential and Protected off the base
of every person placed in our plugin (the people of our places, whatever mod they were carried from) (through Use Base Data templates) and off every alias of our
quests. `questcheck` reads it back.

**Form ids** come from `plugin/questform-formids.json` (block `questform`, `0x800000-0x8FFFFF`), by name, so adding a
quest never moves another's id: `quest:<quest>`, `ref:<ref>`, `npc:<ref>`, `dial:<quest>:<key>`,
`branch:<quest>:<key>`, `info:<quest>:<line>`,
`pack:<quest>:<line>`, `msg:<quest>:<hash>`, `glob:<number>`, `fac:<faction>`, `watch`, `watchmsg:<kind>`.

**How the seed gets the forms.** `plugin.sh seed` compiles every quest record that fits to `out/questform`
(`compile --all --owed-ok`) and builds those forms; `QUESTFORM_DIRS` overrides the directories. The proving ground's
stations ([block-test](block-test.md)) are seeded alone over the new world by `seed-forms` (`plugin.sh pg-test`)
and never ship. Every quest of ours is built from its form; no quest has a builder of its own. A refused form is left
out (found by a trial build on a copy of the plugin, so a form that fails for want of it is left out too) and listed
only when its quest is on the seed's short list of quests being rewritten whole (`rewriting` in `plugin.sh`); any
other refusal fails the seed, so no quest is dropped silently. `plugin.sh seed --refused-ok` leaves out every refused
form and seeds the rest.

**Talk that points at a quest.** A talker's rumour of a quest that can start (`Talk.Rumours`, after the forms are built)
holds while the form's start window does: the quest's stage at its start (a quest started by another's stage: not past
its start, and that stage done), and every other quest's stage that each opening line (open at the start, setting a
stage) asks for. A quest's people answer "Who are you?" from the form's own lines.

**The reader and the tests.** `plugin.sh questform-read <dir>` turns every form-built quest of the built plugin back
into its form from the records alone (a record the form cannot say fails the read). `plugin.sh questform-test` seeds the
example into a scratch plugin, reads it back, compares it with the forms and runs the gate's quest
rules on it. `ArgoniaPlugin questform --selftest` (`tools/tests/test_questform_build.py`) proves each refusal on
hand-made forms with no game data.

**The refusals** (the rule named in the line): `unique`, `unique-ids` (two forms of a quest, or two refs, lines or
triggers of one id); `editor-id` (a quest of that editor id is already in the plugin); `start` (a start stage that is not a stage, or started by a quest with no form);
`vocabulary` (no such result, condition, trigger kind, line kind, op, sex or skill; `speaker_hostile` as a stage's
result; `not` on `number_compare`); `refs-exist`, `stages-exist` (a ref or a stage the form does not hold);
`placement` (wrong kind, neither or both of an anchor and a container, a spot with no navmesh within 300 units for a
person the player fights, no surface, an existing ref with an enable parent); `not-placed` (a place anchor with no `at`); `hostile` (a hostile ref that is not a new person); `person`,
`created`, `speaker` (a person's act on a thing, or a made thing's reference used); `form-key`, `item`, `race`, `quest`
(a word that resolves to no record); `shared-ref`; `trigger`; `must-live`, `main-message`, `message`; `line-window`,
`owner`, `speaks-first` (two, after the ending, standing with no navmesh away from a door, or out of reach of the door), `answer`, `schema`; `result-limits` (over 128 rows).

## Compiling a quest record

`python3 -m tools.questform compile <quest id...> [--out dir]` (or `--all`; default `out/questform`) reads the quest
record (`quest_record export`) and writes its form, or prints each refused term with where it stands and a re-author
hint.

| Record | Form |
|---|---|
| `startWhen` a topic or a take | `{by: game, stage: 0}`, a hidden stage 0, and the line or trigger that sets `start` |
| `startWhen` another quest's stage | `{by: quest_stage}` |
| no `startWhen` and another quest's `setStage` of it | `{by: start_quest}` (that quest's stage carries the `start_quest` result) |
| no `startWhen`, a `start`, nothing that starts it | `{by: game, stage: start}` |
| `opening` (a place's own ref, `<place>:<formids key>`), a `start` | `{by: game, stage: start, opening}` |
| stage `journalText`, `hidden`, `ending`; its `onEnter` and its ending's `world` and `rewards` | stage `journal`, `shown`, `ending`, `results` |
| objective `objectiveText`, `target` (one ref, or several separated by commas); the stages its stage moves to by a successor or a fail-forward, but an ending (which closes every objective) | objective `text`, `targets`, `shown_at`, `completed_at`; objectives of the same words, targets and completion at several stages are one, shown at each |
| successor or fail-forward `topicHeardFrom` (with gates under `all`) | a line at that stage that sets the stage, with those gates; when every line of the stage is gated, the fallback line after them (the topic's written `fail` info, else its `fallback` gist; refused as `fallback` without one when a skill or gold check no other line catches has none), gated on every gate but the check it can fail: the skill or gold check, or, with neither, the thing it asks the player to hold; never an ungated copy; a fallback left with every gate of the line before it is refused as `unsaid line` |
| a topic's `when` | a gate on every line of the topic |
| `hasItem`; `not npcAlive`; `questStage`/`stageEverReached`; a `flag` a `thing_hook` sets | take, death, quest-stage, use trigger (an `open` hook: an open trigger); a take also gives its prerequisite stage the result `set_stage` to the trigger's stage `if_held` the item; two triggers of a kind on one ref that set one stage are one, from the lower prerequisite, when every way to the other passes it; any other pair (but a placed thing's takes towards two stages) is refused as `trigger` |
| a take, use or death trigger that `late-trigger` finds | its `until`: the row's own `until` when the successor or fail-forward states one, else the lowest other stage (not an ending) its prerequisite moves to, so it applies only while the step it stands for is open; still late, refused as `late trigger` |
| a check of skill or gold on a topic's lines | each check's label appended to the prompt (`(Persuade)`, `(<skill>)`, `(<n> gold)`) unless the written prompt carries it; the fallback shares it |
| `not npcAlive` to a failed ending | a who-must-live row (`main_message` for the main and faction groups), its `from` and `to` the first and last stage whose fail-forwards name the person, `from` raised to the first shown stage; while the quest waits at a hidden start stage, every line that moves it on is gated on that person alive (a death before the quest is shown leaves it unable to start, saying nothing) |
| `hasItem`, `giveItem`, `takeItem` of a ref | the ref's item id (a unique thing's ref id, a stock thing's base); naming a unique thing's base is refused (`item id`) |
| `objectiveComplete` | the objective's own completion test |
| gates: `questStage`, `stageEverReached`, `flag` (`[flag, true\|false]`; a bare flag is true), `counterAtLeast`, `not counterAtLeast` (below), standings, `factionRankAtLeast`, `hasItem`, `goldAtLeast`, `skillAtLeast`, `npcAlive`, `dispositionAtLeast`, `raceIs`, `sexIs` | the matching condition (`number_compare` `<` for a counter below) |
| `showMessage` [text] | `show_message` |
| `showChoice` {text, buttons: [{label, sets, when}]} | `choice`; a button's `when` as gates; a `when` that is an `any` is one button per case, each case also holding the opposite of the cases before it, so no two show at once |
| `fightToYield` [person] in a stage's `onEnter`, and a successor `yielded` [the same person] | `fight_to_yield`, and a `yield` trigger that moves the stage when the person gives up |
| `takenInSight` [thing, person], with its `until`, on a successor beside another that moves by `hasItem` [the same thing, 1] | the take trigger's `seen`: `ARG_AliasEffects` runs IfSeenBy (op 75, `Actor.IsDetectedBy`) and that stage before the plain take's rows |
| `giveAlly` [person, the calling power's name, the sending power's name] in a stage's `onEnter` | `give_ally`: the person stands where the plugin places them until called |
| `joinFaction` [faction form key, or `town:<place>`] | `join_faction`: the player is one of that people; a hostile camp's own never attack one of the camp |
| a placement's `parent` [a marker of the record], `parentOpposite` | the ref's `parent`, `parent_opposite`: one `enableRef` or `disableRef` of the marker switches every ref that hangs on it |
| `speakerHostile` in a topic's `grants` | `speaker_hostile`: the line's speaker attacks the player |
| `killNpc` [ref]; `fadeToBlack`; `setPlayerName` | `kill`; `fade` to black, with the fade back in as the stage's last result; `character_menu` |
| `endingScene` {before, messages} | `fade` to black, the `before` results, one `show_message` per message, `fade` back in |
| `placeEntered` [place] | an `arrive` trigger on a trigger box of the quest at the place (a `marker` ref `zone.<code>.<place>` on defaultSetStageTRIG, anchored at the place) |
| `sequenceStruck` [things], `sequenceWrong` [the same things] | a `sequence` trigger {`refs` in order, `prerequisite`, `sets`, `wrong`}: on each thing's alias `ARG_AliasEffects` On 2 (activation) counts the order on in a number `sequence.<trigger id>` (IfNumberIs, AddNumber), a thing out of its place shows the `message` of the `sequenceWrong` successor each time, sets `wrong` and resets it (IfNumberNot, SetNumber 0), the first thing begins the order again whenever it is struck, the last right thing sets `sets`; a next stage that asks for the same order (the way there told) states the same two moves, and it is the one sequence, still open |
| `spellCastNear` [school, person] in a topic's `when` | a `cast` trigger on the person that sets the number `cast.<code>.<person>.<school>`, and the line gated on it; the cast counts as a check the player can fail, so the topic's fallback is said until it is done |
| a record's `waitsForPlace: <place id>` | `quest.waits_for_place`: only the start is written, and the quest rests at its last stage until that place is built (then `way-out` fails until it goes on) |
| `spellCastBeside` [school, person] in a topic's `when` | the same with `beside: true`: any spell of the school that the player casts within 1,000 units of the person, whatever it lands on (a summoning, a bound weapon); the number is `cast.<code>.<person>.<school>.beside` |
| `setFlag`, `addCounter`, `changeStanding`, `changeSettlementStanding` | `set_number`, `add_number` |
| `grantAbility`, `removeAbility` [form key, the name the player sees]; `expel`; `makeEnemy`, `makePeace` | `teach_spell`, `forget_spell` (the name into `names`; refused without one); `leave_faction`; `make_enemy`, `make_peace` (a faction by its form key, or a place's own: `guard:<place>` its watch, `town:<place>` all its people) |
| `learnPower` [form key, the name the player sees] in a stage's `onEnter` | `learn_power` (a tree's communion: the word wall's look, then the power; the name into `names`) |
| `grantPerk`, `removePerk` [form key, the name the player sees]; `grantMapMarker` [marker]; `setBounty` [faction form key, amount]; `giveHome` [interior cell form key, or `<place>:space:<room>` as the place's `formids.json` has it]; `raiseSkill` [skill, 1 to 10]; `openRecipe` [item, bench, [[item, count], ...]]; `learnIngredient` [item] | `add_perk`, `remove_perk` (the name into `names`; refused without one); `mark_on_map`; `set_bounty`; `own_room`; `raise_skill` (the skill through the form's skill names); `open_recipe`; `learn_ingredient` |
| `changeDisposition`, `enableRef`/`disableRef`, `setDoorAccess`, `giveOwnership`, `give`/`take` `Item`/`Gold`, `setFactionRank`, `setStage` | `change_regard` (a step of 1 to 4 either way, and `dispositionAtLeast` -3 to 4: regard is Skyrim's relationship rank; refused otherwise), `switch_on`/`off`, `lock_door`/`unlock_door`, `give_ownership`, the item and gold results, `set_rank`, `set_stage` or `start_quest` |
| `grantTopic`, `removeTopic` | dropped: a line's window opens and closes it |
| the record's `topics` (`kind` greeting or speaks-first; an answer is a reply of a written question) | lines, in the record's order (the engine says the first that holds); words from `story/data/quest_lines/<code>.json` (a topic's `infos`, or one info written as `prompt` and `lines`; variant `main` for the line, `fail` for its fallback; any other variant is refused as `variant`: words said under another condition are a topic of their own with that condition), else the written `dialogue_line` rows, else the `intent` as a gist; a speaks-first topic's first line is also its one speaks-first line |
| every row of the record's `placements` | `refs`, with its `lock`, `owner`, `count`, `level`, `carriedBy`; an existing actor's or door's `at` from the census; a placement at a new-world place's `at` from its row of the place's `quests.jsonl` (none: not placed yet); the `name` the player sees (the row's, else the thing's, else the cast's, else the census's) |
| the record's things' `name` and `text` for items that are not refs | `names`, `texts` |
| the cells the refs stand in and the doors lead to | `places`: the census's name (a cell's own, else its settlement's: the designed place it lands as, else BM&V's map marker, else the settlement), a row's `placeName` over it; a door into a worldspace's persistent cell is named by the grid square it opens on; refused as `place name` when nothing names it. A cell more than one quest names takes one neutral name true of all of it, as a `placeName` in each record (the builder refuses two forms naming one interior differently) |

Refused, each with its hint: walking into or standing in a place (`inZone`, `inSettlement`, `inCell`, `inRegion`,
`discovered`); a door's access other than `locked` or `unlocked`; the clock (`timeOfDay`, `daysSince`, dates, seasons, weather, tide, `startTimer`); being seen, but for a taking in
sight (`takenInSight`) (`detectedBy`, `seenBy`, `witnessed`, `recordWitnessed`); scenes (`sceneEnded`, `startScene`); people walked or
moved (`npcAtMark`, `setSchedule`, `moveRef`, the player included); `knowsTopic`; `placeCleared`; local variants;
an `any` or a `not` as a gate; an `all` around a trigger; a flag moving a stage; any other term; and missing data:
`placement` (a named ref without a placements row), `objective target`, `objective text`, `start`, `death both
ways` (a death that both fails and moves the quest), `fallback`, `unsaid line`, `variant`, `trigger`, `late trigger`, `item id`,
`place name`, `caught` (a `goesWrong` that promises a fight when the player is caught taking a thing whose owner keeps a place's law: such a person reports a seen theft to that law as a bounty, and nothing of ours makes a fight; the owner and those who fight beside them take `band`), and a regard step or gate outside Skyrim's (`changeDisposition`, `dispositionAtLeast`). A value of the
wrong kind (a rank by name, not number) stops the compile and is refused as `record`. The terms of the approved blocks
(blocks.md: `setPlayerName`, `showChoice`, `killNpc`, `fadeToBlack`, `endingScene`, `spellCastNear` and
`placeEntered`) compile to their blocks; the blocks a record does not yet say in its own terms (a scene with
speakers, a called ally, the theft, the visitor, the defence's hour, a set that changes, the made potion) are written
in the form's words.

A record kept as its YAML view (its places not in the story database yet) is compiled from the file:
`python3 -m tools.questform compile <view.yaml>` prints every refused term but what only the built places give
(`placement`, `place name`), and the owed terms apart; `python3 -m tools.questform gate` (make check) fails on any
view under `newworld/story/quests/` that refuses a term.


## The outline's sketch

`python3 -m tools.questform sketch <story file> [--quest <id>] [--paths] [--no-cache] [--time-limit <s>]`
(`tools/questform/sketch.py`) checks a story outline before its places are built: each fenced `sketch` block (format in `.claude/skills/story-line/
buildable.md` §4) is expanded to the form a record would compile to (a line only moves a stage; a take's held check,
a late trigger's `until`, a check's refusal line and the hidden start's who-must-live gates added as `compile` adds
them), each reference standing at a stand-in spot per named place (`far` places beyond `AWAY_UNITS`), then checked by
every rule above, `check_set`, the design rules (`sketch.DESIGN`) and `reach`. It is a relaxed entry to the same
rules: a built quest is still checked in full. What stands for a thing no place is built for yet is a word `sketch:<id>`, so a
rule on a form key, a base or a place takes that word too, and is run on the sketches: `pytest tools/tests/test_questform_sketch.py`.

A writer checks the quest in hand with `--quest <id>` (the rules over the file; the walk of that quest alone, from each
state the quests before it can leave) and the whole file before it goes to readers. Each quest's walk, and each play of
an earlier quest to one of its endings, is kept in `out/sketch-cache` under a hash of the forms its game loads, the
world entries they name, the walk's settings and the walker's code, so only what a change reaches is walked again
(`--no-cache` keeps nothing; the folder is safe to delete). Each quest's walk stops at a time limit (180 s,
`--time-limit`) with a `reach-time` fault naming what it had not reached and how many states it searched.

## Directions

Every quest can be finished by following what people say and what the world shows (road signs, the boats, coaches and
rootworms of the [travel network](travel-network.md)), without the marker; the marker stays as well. A stage that sends
the player to another place (its `place` differs from the stage before it, in its quest or in the quest that starts
it) carries `sends`, and the giver's line tells the way, which the stage's journal entry writes down:

    sends:
      from: jal-veesa                      # where the player stands when told
      to: helstrom                         # where they go
      lines: [mn04:topic.mn04-ride]        # the topics that tell the way (`<code>:` for another record's)
      why: the overland way is too dangerous for the player yet   # only for a travel route told alone
      routes:                              # the author's notes of the way told, legs in order (optional)
      - - {by: rootworm, to: helstrom, fare: 25}

How a way is told. Bethesda's givers place a thing by landmark and leg, not by length: a distance word is the
exception, never paces, and a compass point is a broad brushstroke, the whole of the directions only for something
close by ("the hide is west of the weir"), or the opening of a far way ("it lies far to the north-west of here")
followed by the proper directions. A way is told as the player will walk it: where to leave, each turn or choice (a
fork and its signpost's arm, a bridge, a ford), what is crossed and passed in order (streams and which way they run,
places in sight and which side of the road or water they stand on), and the landmark that says you have arrived. It
pieces together whatever makes most sense: a road, a boat, a rootworm, a river or coast to follow, a walk across
country. A far place gets the travel network's way and a way on foot; a travel route is told alone only with the
reason the line gives (`why`). A minor place near a major one (a cave by a town, a wreck off a hamlet) is told as the
way to the major place and "ask there"; its people give the last stretch ([ask around](blocks.md#ask-around)), some
only for Speech or a bribe, varied across a quest line. A person named at a place is a topic of most of that place's
people ([ask for a person](blocks.md#ask-for-a-person)). A place not drafted yet may be named where it will be a good
landmark; the use is promised to its draft (`python3 -m tools.questform.routes promise PLACE QUEST "<seen from>"`,
read by place-plan's promise list). A riddle side quest's place is the one exception: no directions and no marker
until it is found.

Who checks it. Agents, against the world, never a tool reading the prose: the author walks each sent journey on the
world's data and writes from it (`python3 -m tools.questform.directions facts FROM TO`: the sensible ways, the usual
mix and the one with most walking, each leg with what a walker meets in order, from the roads, signposts, travel
network, water bodies, relief, the places in sight and each drafted place's ways in; `python3 -m
tools.questform.routes walk FROM TO --way road|marsh|water` for one leg); a fresh reviewer follows the written
directions and the journal alone, leg by leg, as a player would, and says where they would go wrong or miss the place
(quest-review). Variety of wording is judged by the reviewer reading the quest line whole, with the shapes measured in
Morrowind and Skyrim as the writer's guide (dialogue-write). What stays automatic is bookkeeping:
`python3 -m tools.questform.directions check <record>` fails a sending stage with no `sends`, no journal entry or an
unwritten teller's line, and an ask-around or ask-for-a-person topic open where no stage sends the player there or
with no line, or a sending or `told` stage whose journal has fewer than two of the landmarks its lines tell
(`python3 -m tools.questform.journal_ways`, which it runs; a way told after the sending stage moves the quest to a `told`
stage whose journal writes it down); the lane check runs it for every changed record and the record of every changed line file. Records
written before the rule are listed in `story/data/directions_owed.json` and leave it when their directions are
written.

## The gate

`make check` runs the form's unit tests and `python3 -m tools.questform gate`: the example
(`tools/questform/examples/opening.json`) and the proving ground's stations (`tools/questform/provingground/forms/`,
also as a set, held to the tally of shapes) pass, the
forms of every record that fits pass as a set, and every quest record with stages is compiled and checked against
`story/data/questform_owed.json`, which lists each quest that does not fit with its refused terms (a failed rule is
`check:<rule>`). The gate fails on a quest that does not fit and is not listed, on a listed quest that now fits, and
on a listed quest whose terms changed. The list only shrinks: `python3 -m tools.questform owed --write` rewrites the
listed quests' terms and never adds a quest.

To fit a quest: re-author its record to the ceiling (quest-write), add a `placements` row for every person, thing,
door and marker it names, give every objective its words and its target, run `compile`, then `owed --write`.
