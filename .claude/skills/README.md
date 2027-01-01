# Skills

The skills are one modular system, built with what carries over from good code. A skill is a recipe a person
follows, not a function called with arguments.

- **One job each, said in one place.** A skill has one job and is the only place that thing is said. It says what it
  owns, when it is used, and which skills it relies on and passes work to.
- **Reached through a map.** A job is entered at its map skill, which says when to open each skill: `place-system` for a place, `quest-system` for a
  quest or a story line, `place-npcs` for a person, `world-build` for the open world. A job with many parts of its own inside a map keeps their
  order in one of its skills (`place-kit-intake` for a kit-built place). The map names every part of the job, in order, with the one
  skill that owns it, and routes to it.
- **Every part owned once.** Each part of a job is owned by exactly one skill and named in a map; nothing is said
  twice. A part that lives only as a clause inside another part's skill is a fault: it gets its owner and its route.
- **Several skills for one subject** are right when they are designed and routed so; wrong when they grew apart
  unplanned or are not connected.
- **Reworked and tested, never patched or copied.** Nothing in one skill is copied into another. A skill that grows a
  second job, or drifts, is reworked: split, merged or re-routed. Before a rewrite lands, grep `tools/tests` and
  `tooling/tests` for the skill's path and folder and run every test that reads it (`make land GATE_BASE=origin/main`
  picks them); a rewrite that changes what such a test asserts changes the test in the same commit.
- **Taste is left open.** A skill fixes the owner's rules, measured facts and checks. For a matter of taste it gives the questions to decide and a wide range
  of examples, said to be examples: never one way of doing it, an order to follow or a set to complete. Variety comes from comparing with what is
  already made.
- **A clean recipe.** Each skill reads simply as how to do the thing correctly: never a patchwork, never a history of
  feedback or decisions; internally consistent, nothing important from before lost when it is rewritten.

The skills, under their maps (`python3 tooling/skill_lessons.py routes` checks that every skill is here and routed, and that every link and routed section exists):

## The maps (open first)

- `place-system`: The map of Argonia's place skills.
- `quest-system`: The map of Argonia's quest skills.
- `place-npcs`: A person of a place, any person (a child, an elder at home, a guard, a beggar, a bandit, a trader, a quest person), made whole.
- `world-build`: The open world changed by local patches over a fixed base, and rebuilt with one command.

## A place, in place-system's order

- `place-research`: Research places and regions of the new world (Project Tamriel's Black Marsh, newworld/) as they stand in 4E 201 and write their records for the database, each with who li.
- `place-plan`: Start a place draft of the new world.
- `place-kit-intake`: Take a place built custom from the city kits into our world: the order of its parts, and its outside.
- `place-kit-session`: Which kits a place takes (use, extend or make new), and work with a kit's own session: the kit register and rock kits, its brief, its hand-over judged by its pictures, a fault sent back.
- `place-kit-compose`: Compose a small site from kit pieces the game already has.
- `place-kit-ground`: Our ground under and round a kit-built place, with its paint, its road and the wilds round it.
- `place-kit-interiors`: Take a kit's rooms in, with their fires, lamps, built beds and reserved spots.
- `place-kit-finish`: A kit's outside at Skyrim's cost: backs, lanterns and windows, joined streets, the whole view counted.
- `place-source`: Settle how a place is made (custom from kits; a source place only where the owner allows it), and find and judge an allowed source.
- `place-site`: Put a place's source onto our ground.
- `place-design`: Design a place as a place in a game before its rooms are made or dressed: a settlement's buildings and cast, what moves and why.
- `place-rule`: Who runs a place and how a player can tell, and what the state and its secret order are there.
- `place-adapt`: Adapt a carried source place to what our record says the place is.
- `place-rooms`: A place's interiors.
- `place-kit-rooms`: Build a room from a modular kit. A whole dungeon is designed first (`dungeon-design`).
- `place-kit-structures`: Build an outdoor stone structure from a modular kit.
- `place-doors`: Every door of a place, outside and inside.
- `place-streets`: A place's walking.
- `place-law`: A place's law and its watch.
- `place-story`: What the stories need of a place.
- `place-light`: A place's light and fire.
- `place-grounds`: The ground beyond a place's buildings: bare ground and seams, sap pools, small life, stations, single things outdoors.
- `place-interiors`: "Furnish and dress a place": the recipe and its one command, with one reference per family of kinds and per starting point, and one for streets and spaces.
- `place-signs`: The signs and banners that say whose a place, a locale or a thing is.
- `place-look`: The drafter's eyes and hands in the studio's own 3D scene, outside and inside a room.
- `place-check`: Verify a drafted place once at the end.
- `place-walk`: The agent's walk of a drafted place in the game, walked in a walk session the owner has asked for, after a full update of the play machine, the loop that cures what only the game shows.
- `walk-film`: The film of a walk session and the owner's showcase: recorded, captioned, cut and checked.
- `place-people`: Give every person of one drafted place of the new world a light identity.
- `place-stock`: Stock one place of the new world (a city, a village, a camp, a ruin, a wreck) with what is in it.
- `place-change`: Change a drafted place narrowly.
- `place-notes`: The owner's studio notes and edits of a place, answered over his open session and closed.
- `place-lane`: How a place's agent works in its worktree, logs its time and lands.
- `place-lessons`: Turn the owner's studio edits of one place, as he goes or finalised, into better place recipes.

## A quest, in quest-system's order

- `story-line`: Write the overall story of Argonia's main quest or of one faction's line of quests inside the quest ceiling (first a short plot page the owner reads, then the arc and eac.
- `quest-write`: Write or rework one Argonia quest as a record in the story database (truth, cast, things, placements, stages, objectives, lines, who must live) that compiles to the quest.
- `quest-review`: A fresh reader's review of one Argonia quest record (or a line's record) against the quest ceiling, the owner's bar and the design principles' checklists, as a player and.
- `quest-playtest`: Play an Argonia quest on paper with a fresh headless player who knows nothing of it, milestone by milestone, to prove the player always knows what is going on, what they .
- `quest-build`: Take Argonia's quest records into the game.

## A dungeon, by the guide

The guide is [dungeon-design](../../docs/design/dungeon-design.md). It holds the rules, and a skill holds one job done by it. `place-system` and `quest-system` both lead here.

- `dungeon-design`: The way in to designing or changing a dungeon: what to read, the steps in order with the owner of each, and what's left behind.
- `dungeon-walkthrough`: A fresh reader's walk through one dungeon design's page and map, place by place, for what doesn't make sense and which rules are broken, never taste.

## Talk and text

- `talk-write`: General dialogue for everyone in one drafted place of the new world.
- `dialogue-write`: Write topic dialogue in Morrowind's voice, built as Skyrim topics, for one Argonia NPC of any race from a generated speaker brief, using matched Morrowind lines as the mo.
- `text-review`: Review world-record prose before commit, and any text the owner asks to have reviewed; dialogue is written once by its writer and not sent here unless he asks.

## The world

- `world-ground`: Ground outside any place: a row of land, the relief layer, a thing laid by hand in the wilds.
- `world-roads`: The world's roads on the ground: paint, pieces, crossings, the Imperial roads, the verge.
- `world-plants`: The world's trees, plants, rocks, road dressing and water plants.
- `world-creatures`: The world's creatures, encounters and critters, how they behave and the names they show.
- `world-markers`: The world map's markers, laid by the marker plugin.
- `world-spaces`: The three worldspaces, their borders and pan boxes.
- `world-base`: A new base or a moved origin, only on the owner's word.
- `mod-stack`: The installed mods: a row, its credit, laying them, a magic mod, a shader mod.
- `world-lod`: Make the far landscape and the world map once, and from then on edit them, only the files over what changed; the update's catch-up puts every built place on them; the small test world and the edit's trial.

## The owner's pages

- `story-feedback`: Pick up his notes and thumbs from the pages, act on each through the skill that owns its subject, and answer it.
- `owner-pages`: The Atlas and the story explorer: built, checked in a lane, published when owed.
- `owner-checklist`: His own walk checklist: what goes on it, how a check is written, when it is posted.
- `design-pages`: The design pages he judges: built whole by a builder, given notes, published round by round.

## Art and music

- `banner-make`: Make a new faction banner for Argonia.
- `hall-music`: Make a place's hall music and tavern music.

## The process

- `rulings-ledger`: The owner's rulings a stretch of work is held to: the scout's list, the brief's sections, each agent's ledger.
- `play-machine-update`: One update of the play machine, and the fast update of places the owner asks for.
- `cost-review`: Periodic cost review of our Claude Code usage.
- `grill-me`: Grill the owner relentlessly about a plan, decision or idea until we share one understanding, answering everything the repo already knows first and asking one question at.