# Putting a quest system onto a world

How to take a written quest system (its lines, quests, factions, people, lore and voice) and make it play in a world
someone else built, with small edits to that world. This is the recipe as it stands, kept current in the same commit
as any change to the method; the quest skills carry it step by step, and their map is
[quest-system](../../.claude/skills/quest-system/SKILL.md).

| Part | What | Carried by |
|---|---|---|
| 1 | Make the world the game's world | stack and plugin setup |
| 2 | Measure the world | census tools, `plugin.sh inspect` |
| 3 | Fit the story to the world | story-line, quest-write, quest-review, quest-playtest |
| 4 | Edit the world lightly | the quest form's placements; clean-up per host place |
| 5 | Build every quest from the one form | quest-build: the generic builder and scripts |
| 6 | Give everyone something to say | talk-write |
| 7 | Write the quest dialogue | dialogue-write (written once, the writer's own checks; no review) |
| 8 | Read back, integrate, deploy | quest-build |
| 9 | Hand it to the owner | owner checks |
| 10 | Run it as parallel work | lanes |

## 1. Make the world the game's world

- **A new game starts in the world**, through a start quest of our own that replaces the vanilla opening: MQ101's
  stage-0 fragment (`ARG_QF_MQ101`) moves the player to the start and stops, as Live Another Life's does. The story's
  first quest is the opening: its record names a place's own ref as `opening`, the quest plugin overrides MQ101 with
  that ref as the start and the quest as the one it starts. A new game opens the race, face and body screen once, with
  no name asked (Done closes it), then the player wakes in third person, as the game is mostly played; the opening asks the name by
  `character_menu`, the race menu's name entry alone (our SKSE plugin ArgoniaNaming). With no opening built, the start
  is the world's start marker and the menu opens at once, name and all, as Skyrim's. The player's base record carries no starting spell; the start quest's trade teaches one
  novice spell for each school of magic it raises, from one table (`newworld/story/data/opening-school-spells.yaml`),
  each the game's own spell under its own name, so a tome of it later teaches nothing new.
- **The base game is quarantined:** its main quest, radiant and courier quests, world events and start-game quests
  that would reach the player are switched off (Start Game Enabled off, text stripped), listed in one shutdown file and
  read back. The world's own start-game quests are held back until the story releases them.
- **The world works as a world:** its map has a pan box from its measured land; its regions have music; its marker
  and cell names are spelled right; a cell has one name, so one that more than one quest uses takes a neutral name
  true of all of it in each record ("Dock Houses, Soulrest").
- **The mod stack** is a list of rows (source, version, why, credit), fetched and staged from the player's own copies;
  a mod's files are changed only at stage time on the player's copy, never committed.
- **Gameplay settings** (HUD, quest markers on the map and over the target; the compass strip is off, combat, movement) live in the plugin or the
  staged ini files, each with one owner check.

## 2. Measure the world

- **Census tables** of the loaded world, one row per thing with its form key and position: worldspaces, settlements
  and their cells, map markers, doors and interiors, placed people (race, class, factions, voice, status), walk-in
  shell buildings and the navmesh inside each, containers, flora, books, hostile placements, quests the world already
  has ([census](../research/bmv/census.md)).
- **Read the winner:** a record's live version is the last plugin in the load order that overrides it, never the
  master alone; every override copies the winner.
- **Ground truth for a spot:** a person stands on the winning navmesh (`plugin.sh inspect navnear`), or, where they
  never walk or fight, on a modelled floor with none; a swimmer is set at its own depth no more than 300 units across
  from a navmesh of the bed below it (quest-form, "the rule"); a thing rests on a modelled surface or the land (`plugin.sh
  surface`, `inspect cellat`, `cellgrid`). Every spot is measured, never taken from a record's guess.
- **What a place reads as** is what its built things show: a place is named for what it is only where something
  built clearly reads as that.

## 3. Fit the story to the world

- **The story first.** The main quest's and each faction's story is written whole inside the ceiling, each quest an
  outline set in places the game loads, and read on paper by fresh readers quest by quest until a round converges
  ([story-line](../../.claude/skills/story-line/SKILL.md)). The old quest system is its foundation: its premises,
  factions and spirit kept, its set pieces brought under the ceiling.
- **The ceiling** is the closed list in quest-system: stages moved by talk, taking, using, a death or another quest;
  people placed standing; nothing staged in view; anyone can die. An event the story needs has already happened and
  is found, is told, or happens where the player is not.
- **Each quest is a record** ([quest-write](../../.claude/skills/quest-write/SKILL.md)) that compiles to the quest
  form ([quest-form](quest-form.md)), routed to the design principles for its shape, with every person, thing, door
  and marker a measured placement. Each stage carries its information plan: what the player must know
  then (what is going on, the next step and where, the ways through) and the channel on the path that gives each
  point (journal, objective, marker, a line, a name the game shows, a message); every new term has a plain gloss at
  first use and a topic to ask more. A fresh [quest-review](../../.claude/skills/quest-review/SKILL.md) reader judges
  it, and a fresh paper player plays the designed record milestone by milestone
  ([quest-playtest](../../.claude/skills/quest-playtest/SKILL.md)), saying at each what is going on and what they
  will do next; the writer grades that against the plan and changes the record until a run passes. The passing
  run's notes are what the next quest's player knows. A record on a world whose places are not yet in the story
  database is kept as its YAML view and played from it.
- **Skill use.** Every step that asks something names the skills it uses, and each way through can go wrong as
  Skyrim's own systems make it go wrong (a check, a lock, a theft seen, a fight lost). Every main quest has at least
  two ways through on different skills, so any build can finish it; faction quests lean on the faction's own skills.
- **Grounding.** Every fact is a world record or a lore line; where the world and the lore disagree on something the
  player can see, the world wins. A speaker states only facts measured from where they stand.
- **A slice first:** fit the opening and a few lines that do not clash, play them, then the rest.

## 4. Edit the world lightly

- **What a quest may place** is in its form: people standing where they are needed (our base templated on a world
  base, our name, a fixed level), things on a measured surface or in a container (a lock level, a key, an owner),
  doors locked or unlocked. Nothing is built or moved for a quest; no structure, dock, hut or fire is added.
- **Clean-up per host place:** placements that break the setting or level with the player are disabled by override;
  each templated survivor gets a fixed level (nothing levelled against the player). A person given talk is kept.
- **Anyone can die:** no person of our places (placed by us, or carried into a place from any source mod) is made unkillable; each quest names those it cannot go on
  without, and up to which stage: a death-to-failed fail-forward on each stage where the quest needs them, and from the
  next stage on either a death-to-another-stage fail-forward or none. A person dead before their quest starts fails it
  at its start stage, by the same start check.
- **Enemies a quest places** are switched on at the stage that needs them, never earlier, and stand where nothing
  friendly is within their reach. An enemy that waits at a spot is switched on by the player's arrival in a zone
  there, as Bethesda's ambush trigger enables its attackers when the player walks in. In a place full of friendly people, the enemy starts unhostile and turns on the
  player by his own line, because a person whose base is made hostile fights everyone near him.
- **A foe the place's record promises** is the quest's placement at a fixed `level`, and the place's stock source
  marks that promise `by: record`, `delivered`, listing each `<quest id>/<ref>` in its why.
- **A band outside the place's law** (a go-between and his hired blades, a crew the levy looks away from): each is
  a new person with `band: <one faction id of ours>`, the same for the whole band. The band's faction is its
  members' crime faction, built as Skyrim's caravans' own law (a copy of CrimeFactionKhajiitCaravans' flags and crime
  values, read from Skyrim.esm: Track Crime, no arrest, attack on sight; MS07BanditFaction and the hirelings' crime
  factions are made the same way): a theft one of them sees is a bounty with the band, and its members set on the
  thief; the place's law never hears of it, and a fight with them is no crime there. The read-back refuses a band law
  that does not track crime or attack on sight. Every free new person of ours (not hostile, not held), a band's among
  them, is built with its template's AI data made Unaggressive and Morality "No crime", as 643 of Skyrim.esm's 750
  people with their own AI data and a crime faction are; the read-back refuses one that keeps "Any crime". A person
  left under the place's law (the default at a drafted place) is in its crime faction (a seen theft is a bounty:
  value times 0.5). A record whose `goesWrong` promises a fight on being caught gives the thing's owner a band, and
  the compiler refuses it otherwise (`caught`).
- **A captive** is `held: true` in a cage or bonds: she stays on her spot through any fight. Her cage is Skyrim's
  named cage door with the cage's own frame (so the Open prompt shows), set on the ground with its door in its own
  doorway at the cage's origin and turn, and its lock always has a key, which the record names and places on the
  person who carries it (with no key she opens it herself; the builder refuses a keyless cage lock). The cage door is
  persistent in its own place (its row's flags: persistent), so the lock the quest gives it holds through a load or a
  cell's reload; the builder refuses a lock on a reference that is temporary there. She speaks first from where she
  stands, never walking up to the player. A captive the player frees leaves as her last line ends: the stage that
  line sets fades to black, switches her off and, where the story has her next, switches that placement on, then
  fades back (`onEnter: fadeToBlack`, `disableRef`, `enableRef`), as Skyrim's people who leave at the end of a talk
  do; she never walks out of her cage, and the compiler refuses `freed`.
- **A person the player is sent to or comes back to** (a go-between the player is sent to find, a quest-giver
  waiting for a hand-in) carries `waits: {from, to, at}` over every stage an objective sends the player to talk with
  her: from
  stage `from` to stage `to` she keeps within a few steps of `at` (her work spot, `<place>:ref:<id>`, or a ref of the
  record) at any hour, whatever her routine says; her routine is her place's, unchanged in its people source, and
  comes back after. A new person of ours at a place has no routine the player can be told, only a sandbox round her
  spot, so the check refuses one an objective sends the player to without `waits` over its stages (`sought-waits`;
  MN05's Keel-Raa was not in his lodge when the owner came).
- **A body to be found** is one the world already contains (an existing reference from the census's corpses) or a
  person the quest places hostile and the player kills; a dead stranger the story needs is told, and what the player
  examines is a thing at the spot (a satchel, a cut net, a note) to take or read.
- **Containers and carried things:** a container carries its lock level, key and owner where the play needs them; a
  person carries a thing to be pickpocketed (`carriedBy`). Where an owner means to give a container's contents, the
  giving line's stage carries `giveOwnership` of it; without it, taking from an owned container is a theft the game
  punishes. A thing made inside a container or on a person belongs to this quest alone, and the build fills it after
  its holder.
- **Things of ours** only where no world or base-game item serves, each a `template_item` on an item whose model
  reads as what it is called (a lidded jar, a bucket, a necklace: `bash tools/ArgoniaPlugin/plugin.sh inspect
  items:<regex>` finds one); never a Nordic-specific model. A thing whose made model nw-art has built (the Eye of
  Argonia's glass copy and setting, tools/newart/eye.py) adds `base.model: argonia/<path>.nif`: the builder gives
  the template's copy that model (a misc item only), the model built on the machine from a held donor of the same
  kind (a gem for a gem) and sent in its derived folder by places_deploy.sh; the walker picks the thing up and drops
  it once, to see it drawn, lit and resting on the ground. A weapon of ours adds `base.enchantment: <form key>` for an
  enchantment of the load order's, and bears it with the charge of the first weapon there that has the same one.
- **A loose thing** stays where it is seated (Don't Havok Settle on its reference, as Bethesda's placed quest pieces);
  a thing meant to fall says `falls: true`. It lies across what holds it (two logs, a board), never along one round
  crest, and clear of grass that would hide it.
- **A thing picked from a plant** (`picked: <a TREE or FLOR form key>` on a new item thing): where a loose item would
  not stay (over moving water, on round logs whose collision lies under their look), the thing stands as our copy of
  that plant, named for it and giving it when harvested by E, exactly at its spot, as Bethesda stands a quest plant;
  its take is the plant's activation. Its spot is set by hand where the whole plant fits: a hanging moss's foot no
  deeper in the bed than a seat's sink, clear of every activator's box.
- **Traders:** a trader whose stock does not fit gets a vendor faction and chest of their own with a fixed stock.
- **Moving a quest spot** within its place is a studio edit of its spot (below), not a redesign.
- **Where a quest's thing stands:** a placement anchored at a place of the new world (`anchor: {place, rule, need,
  room?}`) says in words where it stands; its exact spot is one row of that place's `newworld/places/<id>/quests.jsonl`,
  `{id: "<quest id>/<ref>", quest, ref, space, pos: [x, y, z], rot: [0, 0, heading]}`, and nowhere else. The owner
  sets and moves it in the place studio's Quests layer (gold pins apart from the place's own things, each showing
  when it is in the world: from the start of the game, or the stage or ending that switches it on and off, with links
  to that quest and stage in the story explorer, `#q-<quest>/s-<stage>`). A move is an edit of the studio save
  (`quest.add`, `quest.edit`, `quest.remove`) and finalise writes it to `quests.jsonl` with the place's other files.
  Each placement has a first spot before the owner looks: the place draft's `quests` stage drafts a row for
  every placement at the place with no row, from its words on the place's rows and walking mesh, marked `drafted`
  with its `why` (place-studio.md, "Quest things"); a placement added or changed at a drafted place gets one the
  same way, by that stage alone; the owner's rows are never changed. A placement anchored `near` an existing
  reference takes an `at` measured with `bash tools/ArgoniaPlugin/plugin.sh inspect navnear:<x>:<y>:<z>`, `near:...`,
  `cellrefs:<cell>`, `cellat:<cell>:<x>,<y>` or `cellgrid:...` (a person on navmesh, a thing on a modelled surface). The quest compiler takes the row as the form's `at` (`tools/questform/compile.py` `spot_at`: its `pos`, its
  heading `rot[2]` as `rz`, and its `space`: outdoors the worldspace the spot lies in and its numbers there
  (`tools/newworld/worldspaces.py` `exterior`: the mainland, or an isle at its offset; docs/design/worldspaces.md), the
  builder taking the cell holding the spot; a room's cell from the place's `formids.json`); a placement with no row has no `at`, and the form check
  reports it `not-placed` and the seed refuses it, never building it at 0,0; a row whose placement has left the records shows in the Quests
  layer as no longer asked for (`tools/places/quest_spots.py`, `check`) and is cleared, never kept. A person the place's people are cast as (below) is
  placed as the place's person, not here.
- **A quest's person at a place is the place's person:** one person, never two. Where a quest record places a person
  in a role the place's drafted people have (its cook, its gang-master), the place's people source gives that row
  the placement's ref as its `cast`, the record's name and the spot the record's `need` names; the identities check
  accepts the name on that row alone. A person the place's people lack (a prisoner, a visitor) is the quest's to
  place.

## 5. Build every quest from the one form

Every quest is one form built by one generic builder into the same shape of records; no quest has code of its own
([quest-form](quest-form.md) "How a form becomes records"; the vocabulary and its engine shapes:
[blocks](blocks.md)). A handful of generic scripts carry out every result.

- **A block shape is proved by the quest walk that uses it:** the quest's own walk in the game is the proof of its
  blocks, and a proving-ground station ([block-test](block-test.md)) is made only to narrow down a fault a quest walk
  found and could not explain. `python3 -m tools.questform proven`, run by questcheck and the seed, reports each shape a
  quest uses that no station or quest walk has passed yet; it never refuses the quest, whose walk proves them.
- **A new block** changes the form, the builder, the reader and the paper game together, and is proven by the first
  quest walk that uses it.
- **A door that opens to things struck in an order** (a chime door) is a `sequence` trigger over the things, each an
  activator of the place or of the record (Dawnguard's `DLC01dunDBChime`), the door a place's own door the stage
  unlocks; a wrong strike's stage switches on what it wakes (people placed off, hostile, at their biers).
- **An arrival is a box at the place:** a record's `placeEntered` compiles to the quest's own trigger box
  (defaultSetStageTRIG with vanilla's set-stage trigger script), a ref anchored at the place, so the place's quest
  spots give it its spot like any quest thing; the box is made by the form, never by the place.
- **Quests of the new world are seeded forms-only** over the new world's load order (`seed-forms`, the game's masters,
  `ArgoniaNewWorld.esm` and `ArgoniaNWPlaces.esp`, `tools/questform/provingground/loadorder.py`): the proving
  ground's stations into `ArgoniaProvingGround.esp` (`plugin.sh pg-test`), and every quest record of the new world
  (`newworld/story/quests/<line>/*.yaml`) into the quest plugin, `ArgoniaQuests.esp`, by `plugin.sh quests [ids]`: a dry
  seed first names every quest's refusal in one pass, then the seed, its SEQ and `talkreach` (talk the engine would offer), the read-back compared to zero, the
  quest and placement checks and the proven set. The read-back and the checks that only read the written plugin
  (`questcheck`, `placecheck`, `queststarts`, `coreholds`) run in one process over one opening of the load order
  (`ArgoniaPlugin many`, Many.cs). The checks against the built places (hostiles at switch-on, reach, start states)
  read the forms and the places, never the quests plugin: `plugin.sh quests` runs them last, and the game files check
  runs them as their own step (`plugin.sh quests-world`). The forms alone are compiled by `plugin.sh quests-forms`
  and `plugin.sh scenes-forms`, which the game files check runs first to decide whether a seed is due; beside the
  forms the seed is keyed on what it reads of the places (the records its forms and built records name, its cells and
  squares, the places' talk, and the place form ids it looked up: quest-build, "Seed the plugin"). Its form ids stay in `newworld/story/quests/formids.json`; the places
  deploy builds and lays it after `ArgoniaScenes.esp`. A quest's person or thing that is a place's own (a cast person,
  a door, a key) is named `<place>:<its formids key>` and built as that existing ref.
- **A quest's person keeps her place's routine, and the quest holds her only while it needs her:** a person the
  player comes back to waits at her post on the quest's stage window (`waits`, an alias package that outranks her
  routine, blocks.md); a freed captive walks out at a person's width over the walking mesh the place meshed through
  her cage's doorway (`freed`, refused by the builder otherwise). Her routine in the place's people source says the
  same as the record about where she works and when, and its walk from home to work fits in the hours before work.

A step needing anything outside the form is rewritten. The gate (`make check`) compiles and checks every quest
record that fits the form, holds the ones that do not on a list that only shrinks, walks every compiled quest to a
completed ending, and holds the stations to the tally of shapes
([quest-build](../../.claude/skills/quest-build/SKILL.md)). Each approved block is built to its recipe in [blocks](blocks.md) ("How each approved block is built"),
taken from how Skyrim's own quests build the same thing.

## 6. Give everyone something to say

Every person who can be talked to gets a name, a short backstory, a personality and their own true topics through
[talk-write](../../.claude/skills/talk-write/SKILL.md): facts from the loaded world, directions told the Morrowind way
by landmark, way, compass point and a word for how far (checked against the measured route), a cool first greeting
and warmth only with regard, a trader's services matching their stock, and rumours that point to a quest only while
it can start (the quest record's `rumours` rows: the place, the teller and the line, built into the "Rumours" topic of ARG_PlaceTalk in ArgoniaScenes.esp
topic gated to the quest's start window). A settlement's people do not repeat each other: each fact has one holder there, and anyone else points
to that holder. Everyone the player can walk up to is covered, a quest's people included. Each place's news, told
under "Local news", comes from its people's `news` notes ([town-character](town-character.md)), one teller an item. A city's or
place's arrival moment and its town scenes are its scene data (`newworld/story/scenes/<place>.yaml`), each built by
`tools.questform.scenes` as a small quest of the one form, started as Skyrim's town scenes are: when its two speakers
meet near the scene's spot, awake, in no other scene and in the hours both their routines have them outdoors
(`start: {by: actor_dialogue}`, blocks.md "A town scene"); the two-person scene (`scene` lines, `play_scene`) of the
place's own people is read as subtitles, ends when its last line is said (each line a phase that ends when it is said), and can play again a day later. A
scene whose speakers' routines never have them both outdoors and awake at one hour is named by `scenes check` and
not built: its pair or its people's routines change. A hall's hearings are scenes of the same data (kind `hearing`,
blocks.md "A hearing in a hall"): a quarrel heard once in a game, in order, played by the place's court to a player
who comes into the hall within its elder's sittings, its parties brought to their marks as he comes in, the next two
game days after the last, none after the seventh; its outcome changes a chest the player can open or a trader's stock (a levelled list
under a global the hearing sets, which outlasts a restock) and leaves a grudge, and the place's talk tells it after
(`python3 -m tools.argonia_world.talk_names hearings --place P` writes those rows from the `outcome` row whenever it
is added or changed; the talk store check fails until it is run). A scene that follows a quest (a hostile place's overheard scene, a hearing of
the main quest) is data of the same file with `while`, and is built with the quests, whose plugin can read that quest.

## 7. Write the quest dialogue

Per speaker from the record's briefs with [dialogue-write](../../.claude/skills/dialogue-write/SKILL.md): matched
Morrowind lines as the model; the brief holding that speaker's sourced facts, the measured surroundings where they
stand, each line's stage window, check and result, and what the others in the same place say. The lines are written
once by one writer per person, with no review by another agent: the writer applies every writing rule as it writes,
runs the lint, echoes, lengths, gimmicks and phrases checks on its own lines, and checks each topic against its intent
and the facts its stage's plan needs told there (the paper player played the record with those intents, so the written
quest is not played again). Lines live in the story data (`story/data/quest_lines/<code>.json` beside the record) and nowhere else. A line tells; a question is a
choice with a topic per reply; a line offers only what its result delivers, and a line that moves a stage never
refuses. A prompt is a sentence the player would say with what they know. A stage that sends the player elsewhere has its `sends` (quest-form.md, "Directions"): the giver tells the way as
it is walked, by landmarks and legs (a far place by the travel network and on foot, or the network alone with the
reason said), and the journal writes it down; the author walks each journey on `python3 -m tools.questform.directions
facts FROM TO` and the reviewer follows the written way on the world's data. That paper check is the whole check of directions: nobody walks them in the game. A minor place is told as its major place
and "ask there", whose people tell the rest ([blocks](blocks.md), "Ask around"); a person named at a place is a topic of
most of its people ([blocks](blocks.md), "Ask for a person"). Journal entries tell one step each, in the
first person and the past tense, only what the player has done; objectives are imperatives with a target. Every
word the player reads is plain ASCII (straight quotes, "-" for a dash, "..." for a trailing-off): the game's fonts
draw the typographer's marks as a box or nothing.

## 8. Read back, integrate, deploy

[quest-build](../../.claude/skills/quest-build/SKILL.md) carries it: every form compiled and checked as a set; the
plugin seeded on the merged tree (a refused form fails the seed and is fixed in its record); the Spriggit round trip
clean; every built quest read back into its form and compared with the designed form to zero; the quest check and the
placement check at 0 failures; everyone placed has a line; the built quests played on paper; the plugin, its ini, its
start-quest list and the compiled scripts deployed to the play machine only when no stream is live. The builder never
plays the game.

## 9. Hand it to the owner

- **The agent's walk first:** an agent walks each built quest in the deployed game by hand, stage by stage, making
  the game see each player action by a stand-in (a move, then the real press; an item added for a take out of
  reach; a skill raised before a lock) so the quest's own triggers move it; `setstage` only where no stand-in
  exists, named untested ([agent-walks](agent-walks.md) "A quest's walk").
- **Owner checks:** the fewest checks that prove what was built (a new kind of result, one quest of each line, a
  death that shows the message), each in plain words with the place, what to do and what passing looks like, in
  the phase's walk file in [phases](../phases/README.md); ticked checks stay as the record.
- **A fix the owner passes teaches the recipe:** its class of mistake is written into the skill that produced it, as
  a plain instruction, and applied to every other quest before the next walk.
- **Looks are the owner's call:** a model's or a placement's look goes to the owner, never decided by a reviewer.
- **Rulings** are recorded the day they are made, in [owner-rulings](../owner-rulings.md) and, for quests and story,
  in [owner-bar](../../story/design/owner-bar.md).

## 10. Run it as parallel work

- **One lane per independent deliverable** (a line's story, a quest, a settlement's people, a tool change), in its
  own worktree, with a brief that names the inputs, what not to touch and a measurable acceptance.
- **The lead rules on gaps** at once (a rewrite inside the ceiling, a moved spot, a cut recorded in the review) so a
  lane never waits.
- **Shared things** (a person two quests use, a thing two forms place, form ids) are stated alike in both and agreed
  in the briefs; a lane that runs out of room commits and leaves a hand-off note.
- **Writers are started by the lane that orchestrates**, never through an intermediate driver agent: a
  `dialogue-writer` starts its own `corpus-find` agents, and an agent started by another agent cannot start agents.
- **Scratch** lives in a folder of the lane's own and is deleted by that lane.
- **Costs** are measured per quest and per run and reported with each check-in.

## Quests across a worldspace's edge

Aphon Isle and Skeith Isle are worldspaces of their own (docs/design/worldspaces.md), and fast travel works only inside
a worldspace. A quest whose target lies across a crossing sends the player by the crossing: its marker points at the
near end's boat or operator, which is the thing the player uses (the compass follows load doors, and a boat's move to
a marker is not one), then at the target once the player is across. A quest is never built so that the only way on
is a fast travel across the water. The boat at each end offers the crossing for its fare whether or not its crew
lives.
