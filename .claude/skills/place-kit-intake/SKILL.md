---
name: place-kit-intake
description: Take a place built whole by the owner's city kit (jtattersall09403/codex-city-kit-builder) into our world - the order of its steps with the skill for each, and this skill's own part, the outside - take the made models its session pushed, checked by hash against its commit, then its models, bases, placements and plants in as statics, doors and refs of ours, give each door its way, and match our records, services and people to what is built. Use for the first draft of a kit-built place, the way every place is made unless the owner allows it a source, and to take in a change the kit has made to a place that stands; place-system routes here in place of place-site and place-adapt, after place-source settles the choice.
---

# Taking in a kit-built place

A kit-built place is built whole off the game by the city kit: its buildings, walls, roads, bridges, lamps, door leaves and
interiors. Step 2a of the place path ([place-system](../place-system/SKILL.md)) puts what the kit gives into our world. The place's design and every later step are the same skills as any other place's; where they come in between, the table below says so. Decision 0043; the design is
[kit-built places](../../../docs/design/kit-built-places.md).

What should look better or cost less is changed in the kit by the Opus 5.6 kit agents, who lead every kit, and that change alone is taken in (After the kit changes);
made for the part's general case, since no kit is made for one place alone ([place-kit-session](../place-kit-session/SKILL.md), "Use, extend or make new");
it is never patched on our copy, and the kit's work is never designed again during an intake. The kit's signs alone stay as the owner authored them
(`place-signs`).

## The order

Before starting, put in your ledger ([rulings-ledger](../rulings-ledger/SKILL.md)) the rulings list's section on taking a kit city into the
world, and, once the cast is put on its floors, the section on people.

| # | Step | Where |
|---|---|---|
| 1 | What the kit builds serves the place's programme; its hand-over complete; a fault sent back | `place-kit-session` |
| 2 | Its made models taken; models and bases; placements; plants; each door's way; the table of its services | below, sections 1 to 3 and 5 |
| 3 | Backs, before anything is fitted to the pieces | `place-kit-finish`, 1 |
| 4 | The ground, its paint, its road, the wilds round it | `place-kit-ground` |
| 5 | Lanterns and windows | `place-kit-finish`, 2 |
| 6 | The rooms (before or after the outside), with their fires, lamps, beds and spots | `place-kit-interiors` |
| 7 | Our records matched to what is built, then the design and the cast from the table of services | below, section 4; `place-design`, `place-npcs` |
| 8 | People on its floors, once the cast has its days and the place is built; the walked check | below, section 6; `place-kit-finish`, 1 |
| 9 | The streets joined, then the whole cost counted | `place-kit-finish`, 3 and 4 |

A small site made of pieces the game has already takes its steps from `place-kit-compose`.

**In every step**, write rows only by the tools or through
`hands.write_rows`. After any change run the rules it reaches alone (`draft check <place> --only ...`), the whole check once before the
place is built.

## 1. Take the kit's made models

**A light kit is built, drawn and tested by its session**, which pushes what it made. (The first kit is taken otherwise for a place's first
intake: below.) In a kit checkout of your own,
level with the kit's main:

    python tools/export.py take <city> <commit of the hand-over>

fills `cities/<city>/draft/Data` from the branch `export/<city>` and stops when the export was made at another commit or a file is not
the one its manifest lists; compare its count of models with the hand-over's. A batch of rooms is `take <city>-rooms <commit>
<folder>`. When the branch is missing or stale, one line on the pull request asks its session for `tools/export.py push`. A build here
(the commands in the city's own `draft/handover.md`, one to four minutes) is only for a piece that is made over a mesh of the game or
of a mod, which no session has, or when the session is gone; it runs through the admission with one worker.

**`<ProjectDraft>`**, in every command below, is the kit's output at our coordinates already; never apply its transform twice, and never combine the
kit's survey-frame output with it.

- The first kit's is `work/<City>/ProjectDraft`.
- A light kit's is made from its hand-over: `python -m tools.places.kit_stage <draft> <Data> <rooms export> <out> --place <City> [--part
  <Name> x0 y0 x1 y1 --own <Name> <section words>]` writes `<out>/ProjectDraft`, whose sections begin with the place's name, the Hist as
  a stand-in, and `<out>/rooms` beside it; the steps read it with `--sections <Name>/`. `--part` and `--own` split a draft that holds two of our places (Thorn and Fort
  Thornmoth). A kit that paints its interior sheets itself paints them before the rooms' export (its `palette.py`). A new commit
  of the kit is taken and staged the same way; what of it reaches a place that stands is After the kit changes.

**Worktrees of your own.** A light kit is taken in from two, one for the outside and one for the rooms, each inside a folder of its own
(the rooms' export writes to `work/<City>` beside its checkout). `ARGONIA_KIT` names that kit's folder and `ARGONIA_DERIVED` a
models folder of your own, so an intake never changes the models a running build reads; `kit_intake swap` (below) sets them in just before the landing. In our worktree link `out/Argonia.esp` to the main tree's, or the plugin cannot be written. Commit the place's files as soon
as they exist and read them back with `git ls-tree -r HEAD newworld/places/<place>`: an exclude line in the shared
`.git/info/exclude` hides a new folder without a word.

**Made models change only by a tool.** A model under `~/.argonia/derived` is never copied there by hand, and never while an update of
the play machine runs: the update would send rows of one state with models of another (`kit_intake`'s `data`, `changed`, `room` and `rooms` and the ware and body builders refuse while one runs, and the street join,
`blocks --write`, waits for its end). For a change to a place that stands in the game's files, work on a copy:

1. Copy `~/.argonia/derived/argonia-<ns>` to `<work>/argonia-<ns>`; run the intake and the street join with `ARGONIA_DERIVED=<work>`;
   bring the lane check green.
2. `python -m tools.places.kit_intake swap <work>` waits for a running update, sets the models in, those that changed, with the atlas of
   each room that uses one (the placing run reads a room's faces there), and records them as the built ones. Then the place's edit
   (`place-change`, Making the change into what is built) and land at once.

A lane that places from a kit checkout of its own runs `ARGONIA_KIT=<it> python -m tools.places.kit_intake atlases <namespace>`
before it places.

**The first kit's pieces** (`kits/core/fabric.py`: Gideon, Castle Giovesse, South Watch and all their rooms) have two settings. Every
command that builds or exports them for the game runs with `KIT_PROFILE=game`; without it each piece comes at the master's own
detail, four to seven times the triangles. `data` and `changed` count the models over 6,000 triangles, and a list of them is a hand-over made the wrong
way: it goes back before anything is placed. The light kit (Tsonac, Thorn) has the one setting. The first kit alone is rebuilt whole here, once, for a place's first intake, in
place of `export.py take`: [first-kit-rebuild.md](first-kit-rebuild.md).

## 2. Models and bases

1. **A block of keys first** for a new place (`OWN_BLOCK` in `tools/places/kit_intake.py`, 0x1000 keys after the last), so two places
   taken in side by side never draw the same key; every tool reads the places' files as one table (`tools/places/kit_table.py`),
   which refuses a key held twice.
2. `python -m tools.places.kit_intake data <ProjectDraft> --namespace <ns>` copies the kit's models and textures to
   `~/.argonia/derived/argonia-<ns>/` (decision 0014: made on the machine, never committed).
   - The models' paths begin `argonia\<ns>\`: the asset resolver finds them there, and every update of the play machine sends the
     folders whose names the plugins' own paths hold (`python3 tooling/update_base.py kits <set of game files> <plugin>...` lists
     them), so a new kit needs no list extended.
   - Models put into an export by hand come from the kit's own export, never from its `solids` folder, whose files are collision with
     nothing to see: the intake refuses those, and `draft check` lists every piece of the place that would stand unseen.
   - Each intake (a place's, a room's, a road's) stops at a sheet that the models name and nobody has painted, and prints its name:
     paint it by the kit's own command and give the command again. The draft check reads the placed models the same way.
   - A model on the disk that is not the one the place was built with, with no edit that put it there, fails `python -m tools.places built check`.
3. `python -m tools.places.kit_intake statics <ProjectDraft> --namespace <ns>` writes one row a model to
   `newworld/sources/own/kit_statics/<namespace>.json`: key `ArgoniaOwn.esp:0E....`, model, bounds, signature. A key once given is
   never given to another model, so a changed kit keeps every id. A row the kit left as it was stays as it stands here. The build writes a STAT row as a static of ours,
   a CONT row as a container that opens (every piece that shuts with a door or a lid: a coffer, a chest, a wardrobe, a cupboard, a
   cabinet, a press, known by its model's last word in `kit_intake.SHUTS`; a kit's new word for one is added there before `statics`
   runs, and each one placed gets its row by `stock.fill`), and a DOOR row as a door of ours over the kit's leaf, with the sounds and name of Skyrim's Imperial "Wooden Door"
   (`own_bases.KIT_DOOR_COPY`, as the load order's winner has it).

### Things people use

A seat, a bed, a work station or a container works because of its record and the marker in its model, never its shape.
Use the held piece wherever it looks right. A made look for one is a copy of the held record, as the load order's
winner has it, with our model on it, and our model carries the same marker at the same place:

| Thing | Record | What makes it work |
|---|---|---|
| Seat | FURN | a sit marker in the model (34 units over the floor) and the record's own marker rows |
| Bed | FURN | a lie-down marker, the keyword `RaceToScale` (a bedroll `FurnitureBedRoll` too), the owner on the placed bed |
| Cooking pot, grindstone, enchanter, alchemy bench | FURN | the record's bench type, its keywords, one standing marker |
| Barrel, sack | CONT | a still model of one body |
| Chest, cupboard, wardrobe, end table | CONT | a model with its open and close movements |

Whatever moves (a lid, a door, a bellows) and every crafting station stays the held piece. The room's list says which
containers open and whose they are, and `place-stock` fills those; the rest are fixed dressing.

**Everything a person walks on is solid**, the paving with the rest: the game stands a person on what is solid, so over paving without
collision they wade to the shins in it, and the walking mesh is cut on the land beneath. Walls, stairs, bridges and quays come with
collision from the kit; one without is a kit fault. Roofs, chimneys, creepers and drains need none. A ramp, a tilted slab or a leaf may be
one convex solid: the walking mesh reads every face of it, though rounding has left its corners a hair off one plane
(`tools/navmesh/nif.py`, `_closed_hull`), so no kit cuts its walked faces into threes for our sake. Whether each is so is read
once the walking mesh is built (`place-kit-finish`, 1).

When the outside and every room are taken in, `python -m tools.places.kit_intake clear <ProjectDraft> <each room's export folder>
--namespace <ns>` deletes the export's models and pictures, 1 to 3 GB a stage, after checking that ours hold every file. Its records
stay, since the checks and the furnishing read them. The kit's own `Data` beside `ProjectDraft` goes the same way.

## 3. Placements

**Which sections.** Each place takes the kit sections the kit's own staging gives it (its `stage.py`: `Giovesse*` to Giovesse, `Watch*`
to South Watch, the rest to the city); `python -m tools.places.kit_intake sections <ProjectDraft>` lists them with their counts.
`statics` and `refs` read a light kit's one `refs.jsonl` as they read the first kit's `refs/cy*.jsonl`.

**The rows.** `python -m tools.places.kit_intake refs <ProjectDraft> <place> --namespace <ns> --sections <prefix>... [--exclude <prefix>...]` writes the
place's `spaces/exterior/refs.jsonl`: an id minted from the kit's own identity (stable across rebuilds), the kit key's base, the
staged pose as it stands, seated `free` (the ground is patched to the kit's heights, never the kit to the ground), and `kit.pose`,
the hash of that pose (`kit_intake.pose_key`).

- A row whose pose still hashes to its stamp is the kit's untouched (`kit_intake.untouched`), and the door and sign rules judge only
  what we add around it. A row moved by hand loses that standing by itself; never re-stamp a moved row.
- Every row keeps its `kit` field: by it the checks take the kit's pieces as built. Two pieces the kit placed together (ivy on a wall, a
  stair cheek in its flight) are never an overlap, and a door with a kit `slot` stands as the kit hung it in its building. A piece
  of ours laid into a kit piece is still judged, so never copy a `kit` field onto a row you add.
- `place.json` holds `source_id: "kit.<place>"`, `kind: "kit"` and `kit` (repo, branch, commit, namespace, sections), and the place
  has empty `people`, `paths`, `clear` and `ledger` files from the start.

**The ground bundle.** Before the first plan, extract it wide enough for the place's land rows (`python -m tools.places extract --ground
<place> --radius-m <m>`: the farthest land cell's corner from the pin). The source bundle `src.kit.<place>` is made on demand by the
tools that read it, from the kit table and that ground (`kit_intake.ensure_bundle`, the studio page among them); nothing is extracted for
it, and every tool reads a kit place as it reads a carried one.

**The Hist.** A Hist tree in our world is always the held model (King of the Murkmire's `HistTree01` to `HistTree05`), so a kit's Hist is
a stand-in, under a name that ends in `Hist` (`ThornHist`). `refs` puts the held Hist nearest its height in its place, at its foot, turn
and height, whether the stand-in has a model of its own or none, and prints each one. Look at every one: its trunk must stand clear of
what the kit built round it, read from the real triangles, and where another held Hist fits the kit's space better, swap the base.
Where its bed is narrower than a walker's way round it, the slimmest held Hist of that height is taken (`kit_plants.held_hist`). Then
give it its sap pool (`place-grounds`). `draft check` fails a kit's own Hist model left standing.

**Occlusion planes** (`occlusion.json`, or a light kit's `occluders.json`) go in once the city's pieces and ground stand:
`python -m tools.places.kit_intake planes <ProjectDraft> <place>` lays each one that is wholly inside closed solids here and prints
those that are not. A kit hands over at most 45 in any 25 cells, the biggest first
([skyrim-asset-methods](../../../docs/design/skyrim-asset-methods.md), 2.9).

**A round basin** the kit built (a well, a cistern, a court's pool) and left dry is filled with `ArgoniaBasinWater` (`own_bases.BASIN`), one
ref at the basin's middle and its water's height, its scale the basin's radius over 512.

**Containers and goods on the kit's stalls.** `python -m tools.places.stock.fill <place> --placed` writes each new container's row, and
`python -m tools.places.stock.rules <place>` names each ware on a stall its seller does not sell (`place-stock`, section 5).

**Each door's way**, after every `refs` and every `rooms`: `python -m tools.places.kit_intake clear-ways <place>`. What stands in the first
steps out of a leaf is moved aside, plants among them; each way out stands straight before its own leaf, on the side it opens to, on the kit's
floor or on our bare earth, whichever a body walks on there; each arrival looks into the open room or street; an arrival the kit set in a wall or off the
floor is set at the free spot nearest a step in from its door; each signpost stands on the paving. It prints each door with no free
spot: a leaf its own house walls over goes back to the kit agents by name.

### The kit's plants

The kit models no plant that grows from earth. Each pot, trough, bed and garden tree is a row of `plants.json` (the outside) or of
`plants` in a `room.json`, by kind and height (`docs/plant-kit.md` in the kit repository). `refs`, `room` and `rooms` turn each row into
the held plant of its kind that fits the height, the pot and the room beside it.

| When | Run |
|---|---|
| the kit changed a row: the plants of the rooms or the outside it changed | `python -m tools.places.kit_plants <place> [--draft <the kit's draft folder>] [--rooms A,B] --write` (without `--draft` the outside is left as it is) |
| after planting outdoors | the same command with `--off-paving` alone: it takes out each bush or tree of ours that grows out of a paved road |
| after a change of the place's own ground, once its own steps have run | with `--ground` alone (12 s): it stands each plant that nothing of the kit's bears on our ground, since past its own patch the kit never saw our hills and hollows (one on the soil of a raised bed or a terrace stays there), and takes out for good the ones that would come on or under a piece of the kit or on a way in; then `python -m tools.places draft clearance <place>` takes the world's own plants out of the pieces that are new |
| a plant's real leaves stand in a street door's way, or a tree stands in the face of a player who has just stepped out of a room | `clear-ways` ends with it, and `--doorways` is that step alone: each is turned, made smaller or taken out |

- A plant taken out is listed in place.json `kit.plants_out`, so the next taking-in leaves it out. Add there, with a line to the kit
  agents, a plant the kit stood on bare paving.
- A plant stands only on bare earth, in a pot or a bed, or in a joint of the paving that the space's record marks as planted
  (`fixture` `joint`, with `why`). One in a tree ring, a planter or a bed names that piece as its `fixture` (with `bed` where the soil
  is open enough for a tree). The draft check fails a row whose foot is on paving or a floor (the soil of a terrace or a bed, drawn as
  its own shape called soil or earth, is bare earth).
- A kind or a size no held plant fits stops the intake, and the row goes back to the kit agents. So does a city whose export holds
  plants of its own, or pots with nothing in them (`python kits/core/lite/plants.py check cities/<city>/draft` in the kit repository
  lists them). A better held plant for a kind is added to `KINDS` in `tools/places/kit_plants.py`, looked at and measured from its
  triangles first, never swapped on one place's rows.
- Creepers and what hangs over a wall are part of the kit's own wall; one that looks flat from along its wall is a kit fault. Where
  the heaviest 25 cells stand over the budget, the kit agents take out rows. What grows beyond the kit's pots and beds is
  `place-grounds`'.

## After the kit changes

A place taken in stands as it is; the kit's change to it is an edit, of the pieces and rooms the change touches and nothing else. The export is read
against the last one taken in (`newworld/built/exports/`), so each command below applies only what the kit itself changed since: a piece it left as
it was stays as it stands here, whoever set it since. A piece that both the kit and we have changed is a clash: it is listed with what each says, and ours stands. Look at each, and
give the kit's for those you want with `--take <id or model>,...`; put the rest in your ledger with why ours is right.

1. **A change exported alone** (`tools/changed.py` in the kit repository) is taken by

       python -m tools.places.kit_intake changed <the folder it ran in> <place> [<place>=<Section>,...] --namespace <ns> --origin X Y
           --registration <the first ProjectDraft>/registration.json

   (the registration says where the first transfer set each place off the city's plan): all the places the
   city was taken into in one run, each with the beginnings of its kit sections. A piece the transfer joined to its neighbours comes
   back apart, so its change is seen. `--leave` names a
   piece the hand-over asks to wait with, which leaves its row and our models of it as they are: no file is ever put into or taken out
   of the export's own folder by hand. The run stops when a model of the export is only its collision, and deletes the change's models
   once ours hold them all (`--keep` leaves them, for a second run).
   A place with pieces taken this way takes every later change this way too: `refs` refuses a whole export for it.
   **A light kit's new hand-over** is exported whole and taken by `data`, `statics`, `refs`, `planes` and `clear-ways`, in that order. A changed
   room: `place-kit-interiors`, A room the kit has changed.
2. **The ways through stay as they stand.** A door whose leaf did not move lands the player where it did: read
   `git diff origin/main -- newworld/places/<place>/spaces` and put back each `to_pos`, `to_rot` or `arrival` that changed under an unmoved leaf.
3. The ground's own steps for the pieces that moved (`place-kit-ground`, The order), and section 5 below for a service the kit added or took away.
4. `python -m tools.places built changed <place>` lists what the files now say: every line is the kit's change or an answer to it. Then
   `built edit <place> --changed --why "<the kit's change>"` makes those parts, each changed piece's street block and collision among them
   (`place-change`, Making the change into what is built).

## A fault that strands a player

Where the outside or a room drops a player or shuts them in (a fall through a floor, a way shut), measured by the draft check or
`reach`, run `python -m tools.places.kit_provisional <place> --strands "<what, and where>"` (`--room <Room>` for a room) and commit
the file: no update carries the place until you run it again with `--strands no`, once the cured pieces are in. A fault of look
(daylight through a seam, a bare wall) gets no such word: the place goes to the game with it said.

## 4. Records to what is built

Read the kit's own list of differences (its site docs) and our records of each place; where they disagree, the record changes to what
is built and says so where the record is (`docs/design/consistency.md`). Its number of people and its radius were only estimates: a kit is
never made larger, smaller or fuller to meet them, and both are rewritten from the built place (`place-check`, step 3). A pin moves only
to stand on what is built, by its measured distance, with its reason. An intake drops the pieces the kit has given up, and a scene or a
quest may stand at one of them: `python3 -m tools.questform.scenes check <place>` names each scene whose thing is gone or whose
speakers cannot meet at it, and each gets a thing that stands where they work.

**The things a player works at** are rows of their own, for a kit's forge or oven is only its shape: the anvil, grindstone, workbench and
tanning rack go at the kit's standing points for the smith and the hunters (`points.json`) and are listed in place.json
`stations.added`, and the shrine or Hist that blesses in `stations.found.shrine`. The cooking pot and the alchemy table come with the
furnishing of the rooms that are said to have them.

## 5. What the kit built for its services

`python -m tools.places kit_services table <place> --draft <ProjectDraft>` writes the place's `kit_services.json` and prints it; it is written afresh when the kit adds or takes away a building or a service. It has one row per kit building or outdoor piece with its door slots, its reserved spots by role (a
smith's, a weaver's, a seat, a strongbox), its outdoor stations (moored boats, rafts and canoes for boat travel, stalls, pitches,
carts and coach stops) and the signs and banners the kit hung on it; then every kit sign with its pose.

- **It is the place's list of services**, each staffed. Read it with the building names before the cast is designed (`place-design`, The cast, which
  says what must stand before it). Its
  things are given out by `place-design`, Built things first; a travel server stands at the boat or stop the kit built.
- **The kit's signs** are kept as it placed them (`place-signs`, A kit-built place's signs). Where a light kit leaves a spot for a sign of
  ours (`reservations.json`, role `sign`), `refs` hangs the held piece it asks for, a trade disc on an arm with a second one at its back so it
  reads from both ways up the street. The built check `kitsigns` judges them against this file.

## 6. Its people on its floors

A kit gives where a thing stands (a stall, a capstan, a table), never where a person stands at it, and a kit building whose rooms are
elsewhere is a shut shell with ground inside. How a person's spot is chosen and proved is `place-npcs` (On the source's own furniture; A
service-giver, step by step). In a kit place, once the cast has its days and before the place is handed on:

1. A kit piece's own `pos` is inside the piece and is never a stop. The stop stands beside it on floor a body wide that joins the
   street: the worker's side where that side is open, else the walk in front of it with the piece at their back. Read which side is open
   from the built mesh, not from the piece's plan: a stall set against a wall has a bay behind its counter that nobody can enter.
2. Build the place, then `python -m tools.places people_mesh <place>` (`--all` prints every spot). It names each spot `off` the mesh, `cut off`, with `no way
   out` of its room, `in a solid`, or `beside a shut island`; cure every one. `--fix` moves the points written in `people.jsonl`, and stands
   apart every two people who keep to one spot at one hour, on the free floor beside it. A stop that is a room alone stands on its
   door's arrival, so its cure is the room's floor or door (`place-streets`, A room's walking mesh). Where a quest places the same
   person, that person keeps the spot, and its row in `quests.jsonl`, the quest's placement words and the promise row take the same.
3. A shut shell carries no walking mesh: the build drops the mesh inside one (`tools/places/shut_in.py`) and the `navmesh` check
   fails one that is left. A building that should be entered needs its door or its open side, never mesh left inside its walls.
4. A quarter built out past the province's walked edge, where the world has no walking mesh, is meshed by the build wherever the
   kit's solids stand (`build.edge_cells`): a door there that lands off the mesh is a fault of its landing.
5. The place's law is built last (`place-law`, The law), with the spots given from the kit's rooms.

The built checks `people`, `navmesh` and `jail` hold every kit place to these.

## Tested on

`python3 -m pytest tools/tests/test_kit_intake.py tools/tests/test_kit_last.py tools/tests/test_kit_services.py tools/tests/test_places_people_mesh.py
tools/tests/test_kit_stage.py tools/tests/test_places_kit_plants.py`; then the place's edit and `draft check` (`place-check`).
