---
name: place-kit-intake
description: Take a place built whole by the owner's city kit (jtattersall09403/codex-city-kit-builder) into our world - take the made models its session pushed, checked by hash against its commit, then its models, bases, placements and interiors in as statics, doors, refs and rooms of ours, patch our ground under it with the kit's own terrain tool, pair its doors, and match our records to what is built. Use for the first draft of a kit-built place, the way every place is made unless the owner allows it a source, and whenever the kit's commit changes; place-system routes here in place of place-site and place-adapt, after place-source settles the choice.
---

# Taking in a kit-built place

A kit-built place is built whole off the game by the city kit: its buildings, walls, roads, bridges, lamps, door
leaves and interiors. This skill puts what the kit gives into our world. What should look better or cost less is
changed in the kit by the Opus 5.6 kit agents, who lead every kit, and taken in again; it is never patched on our
copy. The kit's signs alone stay as the owner authored them (`place-signs`).
It owns the kit-built place's steps from the kit's commit to place files that build; from there the place takes the
same skills as any other (`place-system`, from step 3a). Decision 0043; the design is
`docs/design/kit-built-places.md`.

Never re-design the kit's work during an intake (a fault goes to the kit agents with the model's name), never combine its survey-frame output with its project
output, and never apply its transform twice: use only `work/<City>/ProjectDraft`, at our coordinates already.

## Before the intake: the kit serves the place's programme

The intake's ledger ([rulings-ledger](../rulings-ledger/SKILL.md)) has the list's section on taking a kit city into the world, and that on people once the cast
is put on its floors.

`python -m tools.places programme check <place> --kit <the kit's cities/<city>>` (one `--kit` a branch where the outside
and the rooms are on two) lists each need of the place's programme no building, room or space serves, and each person
whose bed is not there ([place-programme](../../../docs/design/place-programme.md)). A firm need left on the list goes back to the kit
agents before the intake; a soft one is settled by changing our records to what is built.

The kit's own list of what each room gives the player (`gives` in each room's record) is read against the
programme's `rooms` (`place-design`, What each door gives) in the same sitting, and the rows are made to say what is
built. `python -m tools.places serves <place>` has no fault before the rooms are placed: a room with no use is
settled while its shell is empty, never after it is furnished.

## How a kit session works

Two rules hold for every kit, and the kit's own tools stop whatever breaks them.

- **Every surface is finished as it is laid.** The first step for a surface is a call to the kit's library of solved
  materials (`docs/solved-materials.md` in the kit repository: thatch, reed walls, mats, wattle, boards, shingles, rope,
  moss, stone, plaster, tile, rock, metal), with the place's own shapes and colours. A material the library lacks is made
  once, with a line saying which library material was tried, and moved into the library the day it reads well. A better
  way of laying one replaces the library's, so that every place has it.
- **A space is finished before the next one is begun.** Its shell, furniture, dressing and loose things are made
  together. The builder places furniture by relation and chooses each loose thing by its id from the kit's list of held
  things. When what we can lay changes, write that list again: `python -m tools.places.placing held <kit repository>`.

A brief for a kit says both in its order of work: the spaces are listed in the order they are built, and for each material
of the place the library's call is given. It has no step that builds shells to be furnished later. The kit's exporter,
room viewer, register check and hand-over refuse a covering laid by hand and a space that stands bare, and the intake
runs the hand-over's check.

**Pictures for people are drawn here.** A kit session has none of the game's pieces, so its own pictures are for itself and
its reader. As soon as it has pushed a furnished space and its export:

    python -m tools.places.placing stills <city> <place> --kit <checkout with the export> --rooms A,B
    python -m tools.places.placing stills <city> <place> --hang A,B

The first places and draws the rooms with their real pieces and changes no place; open each still. The second puts those
that are right into the city's lane of the gallery. The gallery refuses a kit's own picture of a room or yard.

## A small site from pieces already exported

A ruin, a camp or a post made only of kit pieces the game has already is composed, not rebuilt. In a worktree of the
kit repository on the place's own branch, `cities/<place>/ruin.py` lists each piece with its spot in metres from the
site's middle and its turn, and writes `draft/refs.jsonl` in the staged pose (Calvian's is the pattern). Then:
1. Read the ground under the site first and choose one street level; the kit's walls are tall, so a low wall is a tall
   piece standing deep. Set the level by the gate: measure the clear height under its arch.
2. Leave the site square to the world where you can. An outdoor space drawn about axes of its own (`turn` in its room.json)
   is squared by the placing itself; in it, each thing stands by a spot or by another thing, never against a wall by the compass.
3. Make a piece only for what no held piece does; its maker script stands beside the composition, its base is one row of
   the place's file under `newworld/sources/own/kit_statics/`, and its docstring says what was tried.
4. Take the pieces in with section 3's command, with `--sections` as the composition's own name.
5. Lay a level pad of ground (`land.jsonl`) under each corner that will be furnished, before it is furnished.
6. Furnish the corners by relation: `draft/outdoors/<space>/` needs its room, furnish and solids files, and the draft needs
   `spots.json`, `land.npz` (the ground with the pads in it) and the pieces' models under `draft/Data`.
   A tent, a head with a room in it or any space its people enter and leave by one way says `one_way_in: true` in
   `draft/spaces.json`, so its counter and chests are judged by who uses them. A room the kit holds open to the outdoors
   (`rooms/<Room>` with `world` in its room.json) is furnished as an outdoor space: its folder under `draft/outdoors/`, its
   row in `draft/spaces.json` (outline from its zones, its way in, `one_way_in`). A spot that names a thing to be placed
   (a mat, a chest) leaves `spots.json` before the run, or its own thing is refused there. Each such home has its row in
   the programme's `rooms`, its built beds from `built_first beds`.
7. Commit the place's files before the map, the seams check or the build's checks: each reads the place from the commit.

## 1. Take the kit's made models

A made model under `~/.argonia/derived` is changed only by a tool, never copied there by hand, and never while an update of
the play machine runs: the update would send rows of one state with models of another. `data`, `changed`, `room`, `rooms` and
the makers of the ware and the bodies refuse while one runs, and `blocks --write` waits for its end. For a change to a
place that stands in the game's files, work beside: copy the kit's `argonia-<name>` folder into a folder of yours, run the
intake and the street blocks with `ARGONIA_DERIVED=<that folder>`, bring the lane check green, then
`python -m tools.places.kit_intake swap <that folder>`, which waits for a running update and makes again the atlas of each
room that uses a changed model (the placing run reads a room's faces there), and land at once. A lane that places from a
kit checkout of its own runs `ARGONIA_KIT=<it> python -m tools.places.kit_intake atlases <namespace>` before it places.

**Nothing of a kit is built, drawn or tested here.** Its session does that and pushes what it made. In a kit checkout of
your own, level with the kit's main: `python tools/export.py take <city> <commit of the hand-over>` fills
`cities/<city>/draft/Data` from the branch `export/<city>` and stops when the export was made at another commit or a file
is not the one its manifest lists; compare its count of models with the hand-over's. A batch of rooms is
`take <city>-rooms <commit> <folder>`. When the branch is missing or stale, one line on the pull request asks its session
for `tools/export.py push`. A build here (the commands in the city's own `draft/handover.md`, one to four minutes) is only
for a piece that is made over a mesh of the game or of a mod, which no session has, or when the session is gone; it runs
through the admission with one worker.

A city built on the light kit hands over what `docs/light-kit.md` in the kit repository (section 4) lists: models and bases, placements, doors by slot, rooms,
fires, plants, lights, ground, far models, reserved spots, spaces, expected counts and its cost against the budget. Read the handover
against that list first; a thing that is missing goes back to the kit agents, never made up here.

**A hand-over is judged by its pictures, never by its counts, and its own session has judged them.** The session draws one
clean picture from eye height, with no stand-in trees, of every district, outwork, outlying building and room, starts a
reader subagent of its own with the message `python tools/handover.py reader <city>` prints, records the rows in
`draft/seen.json`, cures what is broken or basic and goes on to its next item (the kit repository's `docs/handover.md`).
It waits for no verdict of ours, and we ask for none. `kit_intake data` runs `handover.py check` and refuses an outside
while a big piece stands in no picture, a picture is unread or broken, or a finding is neither cured nor answered; rooms are
taken before their reading (section 4, "Rooms before their reading"). A fault the intake
itself finds goes on the pull request with its cure and the next item, so that nobody is left idle. A session that has ended with only pictures or readings missing is
succeeded in the cloud; the drawing never moves to this machine.

`statics` and `refs` below read a light kit's one `refs.jsonl` as they read the first kit's
`refs/cy*.jsonl`.

A light kit is taken in from worktrees of your own, one for the outside and one for the rooms, each inside a folder of
its own (the rooms' export writes to `work/<City>` beside its checkout). `ARGONIA_KIT` names that kit's folder and
`ARGONIA_DERIVED` a models folder of your own, so an intake never changes the models a running build reads; copy both
over the shared ones just before the landing. In our worktree link `out/Argonia.esp` to the main tree's, or the plugin
cannot be written. Commit the place's files as soon as they exist and read them back with
`git ls-tree -r HEAD newworld/places/<place>`: an exclude line in the shared `.git/info/exclude` hides a new folder
without a word.

Where one kit draft holds two of our places (Thorn and Fort Thornmoth), or its rooms are on a branch of their own, stage
it first: `python -m tools.places.kit_stage <draft> <Data> <Interiors> <out> --place <City> --part <Name> x0 y0 x1 y1
--own <Name> <section words>` writes one `ProjectDraft` whose sections begin with the place's name, the Hist as a piece,
and each room beside it; every step below reads that folder with `--sections <Name>/`. A small place is staged the same way: its rooms' models come up beside the others. A kit that paints its interior
sheets itself paints them before the rooms' export (its `palette.py`). When the kit moves to a new commit, take its export again and run the stage again.

A city's occlusion planes (`occlusion.json`, or a light kit's `occluders.json`) go in once its pieces and ground stand:
`python -m tools.places.kit_intake planes <ProjectDraft> <place>` lays each one that is wholly inside closed solids here
and prints those that are not. A kit hands over at most 45 in any 25 cells, the biggest first
(`docs/design/skyrim-asset-methods.md`, 2.9).

The first kit's pieces (`kits/core/fabric.py`: Gideon, Castle Giovesse, South Watch and all their rooms) have two
settings. Every command that builds or exports them for the game runs with `KIT_PROFILE=game`; without it each piece
comes at the master's own detail, four to seven times the triangles. `data` and `changed` below count the models over
6,000 triangles, and a list of them is a hand-over made the wrong way: it goes back before anything is placed. The light
kit (Tsonac, Thorn) has the one setting.

The whole rebuild below is the first kit's alone (`kits/blackwood`: Gideon and its forts), for a place's first intake: it
reads held things of the game's. After a change to a kit, take only the models and rooms it touches and rerun only the
steps of sections 2 to 7 that read them; a kit change never waits on a long run.

1. Clone the kit's branch beside the main checkout (`/home/ubuntu/codex-city-kit-builder`, never inside the repo)
   and read its `docs/handover.md` (the commit, the commands, the expected counts), `docs/argonia.md`,
   `docs/terrain-delta.md`, `docs/performance.md` and the site's own docs. A file of the kit's named in our tree (a
   skill, a design, a docstring) is listed as `<our file>::<kit path>` in `tooling/dead_paths_allow.txt` in the same
   change, or the repo's dead-paths test reads it as a missing file of ours.
2. Tools: Python 3.12 in the kit's `.venv` (`pip install -r requirements.txt`), Blender 4.3 (the release tarball under
   `~/.local/opt`, linked as `~/.local/bin/blender`), ImageMagick 6 and g++. Install everything before the first long
   step, never during one: a system package upgrade under a running Python breaks its standard library mid-run.
3. Link `work/project` to the worktree whose records the kit reads.
4. For the first intake, run the steps one at a time under `tooling/job_guard.sh`, each through the admission with no world
   (`python3 ~/.argonia/lib/heavy_lock/heavy_lock.py run --world none --declare <GB> -- ...`, so a world rebuild does
   not hold it), each leaving a done marker so a rerun starts at the first step not done: `assets`, `build`,
   `interiors`, `review`, the pack budget, `transfer`. On a fresh work folder the interiors step comes before review:
   review reads `survey/interiors.json`, which the interiors step writes. Measured on the build machine (4 cores):
   build 73 min at 2.5 GB, interiors 29 min at 4.7 GB, review 64 min at 8.9 GB, pack 3.5 min at 1.7 GB, transfer
   29 min at 3.4 GB.
5. Compare `work/<City>/Review/transfer.json`'s `project` counts with the handover's "Expected counts" (placements,
   NIFs, DDS, journeys on both streams, door slots). A failure or a count that differs stops the intake: report it to
   the lead with the file and the numbers. Report any change, since the kit's checked commit, of our place anchors
   (`world_x`, `world_y` in `newworld/story/data/db/place.jsonl`).

## 2. Models and bases

1. `python -m tools.places.kit_intake data <ProjectDraft> --namespace <ns>` copies the kit's models and textures to
   `~/.argonia/derived/argonia-<ns>/` (decision 0014: made on the machine, never committed). The models' paths must begin
   `argonia\<ns>\`: the asset resolver finds them there, and every update of the play machine sends the folders whose
   names the plugins' own paths hold (`python3 tooling/update_base.py kits <set of game files> <plugin>...` lists
   them), so a new kit needs no list extended. Models put into an export by hand come from the kit's own export, never
   from its `solids` folder, whose files are collision with nothing to see: the intake refuses those, and `draft check`
   lists every piece of the place that would stand unseen. A place's, a room's and a road's intake each stop at a sheet
   that the models name and nobody has painted, and print its name: paint it by the kit's own command and run again. The
   draft check reads the placed models the same way against every folder of made models. A kit folder made again after a build is built with again before it is
   sent: the copy stops when the two differ.
2. Give a new place its own block of keys first (`OWN_BLOCK` in `tools/places/kit_intake.py`, 0x1000 keys after the
   last), so two places taken in side by side never draw the same key; every tool reads the places' files as one table
   (`tools/places/kit_table.py`), which refuses a key held twice.
   `python -m tools.places.kit_intake statics <ProjectDraft> --namespace <ns>` writes one row a model to
   `newworld/sources/own/kit_statics/<namespace>.json`: key `ArgoniaOwn.esp:0E....`, model, bounds, signature. A key once given is
   never given to another model, so a rerun after a kit rebuild keeps every id. The build writes a STAT row as a
   static of ours and a DOOR row as a door of ours over the kit's leaf, with the sounds and name of Skyrim's Imperial
   "Wooden Door" (`own_bases.KIT_DOOR_COPY`, as the load order's winner has it).
3. Everything a person walks on is solid, the paving with the rest: the game stands a person on what is solid, so over
   paving without collision they wade to the shins in it, and the walking mesh is cut on the land beneath. Once the
   pieces are placed and the walking mesh is built, `python -m tools.kits.economy.walked <place[,place]>`
   finds three things. A piece under a walked point that has no collision: `--write` gives it the shape people see, as
   flat stone prisms, so the walking mesh is then cut on the paving. A floor nobody can see, where the walking mesh runs
   over a kit solid with neither a drawn piece nor our land within 0.6 m (a doorway whose sill was never drawn): the piece
   goes back to the kit agents with its spot, to draw the floor or take the solid back to its stone. A bank steeper than a
   stair that rises from where people walk: a town's ground meets a height with a wall or a stair, so it goes back too. The
   kit agents change the city's own code and export that change alone (`tools/changed.py` in the kit repository), taken in by
   `python -m tools.places.kit_intake changed <the folder it ran in> <place> [<place>=<Section>,...] --origin X Y
   --registration <the first ProjectDraft>/registration.json` (where the first transfer set each place off the city's plan) with
   every other row as it is: all the places the city was taken into in one run, each with the beginnings of its kit
   sections. A piece the transfer joined to its neighbours comes back apart, so its change is seen; the run prints each
   piece we had already moved or taken out, which stays ours.
   A piece the hand-over asks to wait with is named by `--leave`, which leaves its row and our models of it as they are:
   no file is ever put into or taken out of the export's own folder by hand. The run stops when a model of the export is
   only its collision, and the draft check lists every piece that has nothing to see.
   The run deletes the change's models once ours hold them all (`--keep` leaves them, for a second run).
   Walls, stairs, bridges and quays come with collision from the kit; one without is a kit fault. Roofs, chimneys,
   creepers and drains need none. A ramp, a tilted slab or a leaf may be one convex solid: the walking mesh reads every
   face of it, though rounding has left its corners a hair off one plane (`tools/navmesh/nif.py`, `_closed_hull`), so no
   kit cuts its walked faces into threes for our sake.

4. When the outside and every room are taken in, `python -m tools.places.kit_intake clear <ProjectDraft> <each room's
   export folder> --namespace <ns>` deletes the export's models and pictures, 1 to 3 GB a stage, after checking that
   ours hold every file. Its records stay, since the checks and the furnishing read them. The kit's own `Data` beside
   `ProjectDraft` goes the same way.

## 3. Placements

Each place takes the kit sections the kit's own staging gives it (its `stage.py`: `Giovesse*` to Giovesse, `Watch*`
to South Watch, the rest to the city); `python -m tools.places.kit_intake sections <ProjectDraft>` lists them with
their counts.

`python -m tools.places.kit_intake refs <ProjectDraft> <place> --sections <prefix>... [--exclude <prefix>...]` writes
the place's `spaces/exterior/refs.jsonl`: an id minted from the kit's own identity (stable across rebuilds), the kit
key's base, the staged pose as it stands, seated `free` (the ground is patched to the kit's heights, never the kit
to the ground), and `kit.pose`, the hash of that pose (`kit_intake.pose_key`): a row whose pose still hashes to its
stamp is the kit's untouched (`kit_intake.untouched`), and the door and sign rules judge only what we add around it.
A row moved by hand loses that standing by itself; never re-stamp a moved row. `place.json` holds `source_id: "kit.<place>"`, `kind: "kit"` and `kit` (repo, branch, commit,
namespace, sections), and the place has empty `people`, `paths`, `clear` and `ledger` files from the start.

A Hist tree in our world is always the held model (King of the Murkmire's `HistTree01` to `HistTree05`), so a kit's
Hist is a stand-in, under a name that ends in `Hist` (`ThornHist`). `refs` puts the held Hist nearest its height in
its place, at its foot, turn and height, whether the stand-in has a model of its own or none, and prints each one. Look at every one: its trunk must stand clear of what
the kit built round it, read from the real triangles, and where another held Hist fits the kit's space better, swap the
base. Where its bed is narrower than a walker's way round it, the slimmest held Hist of that height is taken
(`kit_plants.held_hist`). Then give it its sap pool (`place-grounds`). `draft check` fails a kit's own Hist model left standing.

Before the first plan, extract the place's ground bundle wide enough for its land rows
(`python -m tools.places extract --ground <place> --radius-m <m>`: the farthest land cell's corner from the pin). The
source bundle `src.kit.<place>` is then made on demand by the tools that read it, from the kit table and that ground
(`kit_intake.ensure_bundle`, the studio page among them); nothing is extracted for it.

Every row keeps its `kit` field: by it the checks take the kit's pieces as built. Two pieces the kit placed together
(ivy on a wall, a stair cheek in its flight) are never an overlap, and a door with a kit `slot` stands as the kit
hung it in its building. A piece of ours laid into a kit piece is still judged, so never copy a `kit` field onto a
row you add.

The kit models no plant that grows from earth. Each pot, trough, bed and garden tree is a row of `plants.json` (the
outside) or of `plants` in a `room.json`, by kind and height (`docs/plant-kit.md` in the kit repository). `refs`, `room`
and `rooms` turn each row into the held plant of its kind that fits the height, the pot and the room beside it. After
the kit changes a row, plant a place again, alone:

`python -m tools.places.kit_plants <place> [--draft <the kit's draft folder>] [--rooms A,B] --write`

A plant stands only on bare earth, in a pot or a bed, or in a joint of the paving that the space's record marks as planted
(`fixture` `joint`, with `why`). A plant in a tree ring, a planter or a bed names that piece as its `fixture` (with `bed` where the soil is open enough for a tree). The draft check fails a row whose foot is on paving or a floor (the soil of a terrace or a bed, drawn as its own shape called soil or earth, is bare earth), and a bush or tree of ours out on a paved road
(`kit_plants <place> --off-paving` takes those out; run it after every planting outdoors). Flowers or grass all over
a square are not plant rows: they are grass growing up through the paving (section 5, "Under paving").

A kit stands its plants on the ground it drew; past its own patch ours is another, with a hill or a hollow the kit never saw. So
after every change of the ground, once the ground's own steps have run (section 5), `python -m tools.places.kit_plants <place> --ground`
(12 s) stands each plant that grows from open earth on our ground, and takes out for good the ones that would come on or under
a piece of the kit or on a way in; then `python -m tools.places draft clearance <place> --whole` takes the world's own
plants out of the pieces. A kit piece moved by hand after that (a fallen rock our hill had buried) sends its street square
back through `blocks --write` (section 5a, step 3) before the landing.

`clear-ways` ends by easing the plants out of the doorways: it turns, makes smaller or takes out each plant
whose real leaves stand in a street door's way (`kit_plants <place> --doorways` is that step alone); what it takes out is listed in place.json `kit.plants_out`, so the next
taking-in leaves it out. Add there, with a line to the kit agents, a plant the kit stood on bare paving.

A kind or a size no held plant fits stops the intake, and the row goes back to the kit agents. A city whose export still
holds plants of its own, or pots with nothing in them, goes back the same way
(`python kits/core/lite/plants.py check cities/<city>/draft` in the kit repository lists them). A better held plant for a
kind is added to `KINDS` in `tools/places/kit_plants.py`, looked at and measured from its triangles first, never swapped
on one place's rows. Creepers and what hangs over a wall are part of the kit's own wall; one that looks flat from along
its wall is a kit fault. Where the heaviest 25 cells stand over the budget, the kit agents take out rows. What grows
beyond the kit's pots and beds is `place-grounds`'.

## 4. Interiors

The kit's rooms are not in `ProjectDraft`: each is exported as a game folder from `work/<City>`,
`python src/roomset.py RoomBuild-<tag> --export $PWD/RoomDraft-<tag> --only <Shell>...` (both folders new). Then

`python -m tools.places.kit_intake room <RoomDraft-<tag>/<Shell>> <place> <space> --door <our exterior door id>
--name "<the room's name>" --copy-of <source_id>/<cell edid>`

writes the room as an empty copy of the header cell (its lighting template, sound and flags; `cut: {empty: true}`),
every kit piece a row in the room's frame, and the room's door paired with the exterior door both ways, the arrival
where the kit set it. The exterior door is the one whose kit slot (`interactions.json` `slot`) the room's
`room.json` names. Choose the header cell by what the room is, from a Skyrim.esm cell whose editor id is read from the
plugin first (a name that is not there fails the plan; a flooded room says its `water` in `space.json`): an Imperial
cellar, gaol or hold, or an old stone hall `AbandonedPrison01` or
`RiftenRatway01`, a home `WhiterunAmrensHouse`, an inn `WhiterunBanneredMare`, a shop or smithy the Whiterun one of
its trade, a temple `MarkarthTempleofDibella` or `SolitudeTempleoftheDivines`, a hall of rule
`WindhelmPalaceoftheKings` or `SolitudeCastleDour`. A kit place's rooms are taken in by one loop over
`work/<City>/atlas/rooms/*/room.json`, each room's door found by its slot's kit id among the places' exterior rows.

A city built on the light kit (`docs/light-kit.md` in the kit repository) exports its rooms in one run of its own
`cities/<city>/interior/export.py`. To furnish some of them before the city's exterior is taken in, run

`python -m tools.places.kit_intake rooms <export> <place> --namespace <ns> --rooms <Room>...`

(seconds). It copies the models, makes each room's folder under the kit's `work/<City>/atlas/rooms/` from the exported
models' own triangles and solids, and writes the room's place files without its street door, which is the exterior's
model. Those place files stay on the furnishing lane's branch: a `place.json` on main joins the place to every build,
so it goes there with the city's own intake.

**Rooms before their reading.** Furnishing never waits for a picture. `rooms` takes each room whose files, cost, collision
and doors pass, and prints what stops one that does not: a piece with no model, or over 6,000 triangles
(40,000 for one the kit's `cost.json` marks `big`: a cave's walls, a house), a standing point with nothing solid under it, a door the outside has no leaf for. Leave out a room with a fault that would stop a player (a
stair through a vault) until the kit's session has cured it. A room with any picture unread, broken or basic and uncured is
marked by the run in its `space.json`, `kit.provisional` with the kit's commit and the reading. Then:

1. Send whoever furnishes the landed commit; they author and place at once.
2. Put what the reader found on the kit's pull request, room by room, in the reader's words. A reading is never changed or
   marked cured by us. A mark that is real, small and stays is the lead's to rule: he is sent the picture, and his ruling is
   the row's `left` in the kit's `seen.json`.
3. A provisional room is not counted as at 90. `python -m tools.places.kit_provisional <place>` lists those left.
4. When the session has cured or read a room, take that room again alone (`rooms ... --rooms <Room>`, then `clear-ways`),
   which renews or clears its mark, and run its placing again, that room's only.

An update of the play machine stops while a room's reading is broken, and says each unread one first.

**An outside with pictures owed.** Where a session has passed its date and only pictures are owed, the lead may order the
outside in: `kit_intake data ... --owed "lead, <date>: <why>"` prints each owed picture and goes on; cost, collision, doors
and sheets stop it still. `refs` writes what is owed into `place.json`, `kit.provisional`, and it stands to the rooms' rules
1 to 4: not at 90, never sent to the game while a picture is broken, renewed or cleared when `refs` runs on the cured
hand-over. A hole, a missing side or a floating piece is owed, never written as `left`.

A room is ready to furnish when it offers what
[rooms made to be furnished](../../../docs/design/rooms-for-furnishing.md) lists: its free walls and clear floor by use,
every fixed fitting built in, nothing loose standing in it, and in `room.json` its arrival, checks, routes, views,
reserves, `uses`, `built`, `fires` and `plants`. A room of a new kit that lacks one goes back to the kit agents before it is furnished.

The kit models each hearth, fire bowl, forge, candle and lamp with its bed bare, and says in one row where it burns
(`docs/fire-kit.md` in the kit repository: `fires.json` for the outside, `fires` in a `room.json`). `refs`, `room` and
`rooms` turn each row into Skyrim's own flame for that kind of fire, sized to the bed, and Skyrim's light for it; the
flame brings its crackle, so no sound is placed. After the kit changes a row, lay a place's fires again, alone:

`python -m tools.places.kit_fires <place> [--draft <the kit's draft folder>] [--rooms A,B] --write`

Before a kit's fires are taken in, read each row's kind and `width` against the cases Skyrim has a flame for, in metres:

| `kind` | least bed | widest bed |
|---|---|---|
| hearth | 0.56 | 2.34 |
| brazier | 0.59 | 1.57 |
| cook | 0.56 | 1.78 |
| forge | 0.59 | 1.57 |
| coals | 0.56 | 1.86 |

A hearth under 0.85 m is too small for logs and takes the cook fire's flame by itself. A candle, a lantern, a torch, a
smoke and a shut oven have no bed. A row outside the table stops the intake. Then either Skyrim has a flame for it,
and the case joins `KINDS` in `tools/places/kit_fires.py`, this table and `test_places_kit_fires.py` in one change, or
it has none and the row goes back to the kit agents: no flame is picked by hand for it. A kit city with fixtures and
no `fires` goes back the same way. The studio draws a stand-in for each flame; the game draws the real one.

The kit's `lights` in `room.json` (daylight at a window, a lamp) go in with the room, round
the fires' own: `python -m
tools.places.kit_lights <place>` prints each room's count and with `--write` places them as Skyrim's own lights of a
Solitude or Whiterun house, never more than six reaching a spot; it says which rooms have no light at all, and that is
none when a place is handed on. A light the furnishing already set where the kit's would stand counts as the kit's.

The kit's `reserves` (a bed, a chest, a seat, a sentry's or a follower's spot, a cell's gate) in
`room.json` are the kit's spots for things of ours; they make nothing by themselves. `python -m tools.places.kit_intake
spots <room dir>` lists a room's spots, read only: each role, where the thing's underside stands (the kit's reserve
height is an underside, never an origin), its turn and its extent. Each spot is filled from what is
authored for its room, placed by code: by `place-interiors` (beds, chests, seats), `place-stock` (what is in them), `place-light` and `place-story`, as any
room of ours is furnished. The kit's street brings containers and goods on stalls of its own: after an intake `python -m
tools.places.stock.fill <place> --placed` writes each new container's row, and `python -m tools.places.stock.rules <place>` names
each ware on a stall its seller does not sell (`place-stock`, section 5). Every door, hatch and gate leaf the kit built (its DOOR rows and their slots) is the
kit's, never placed, moved, swapped or fitted by us, and an opening it left without a leaf stays as built
(`place-doors`, rule 3); a leaf whose slot says `.gate-` (a cell, a store's cage) is hung by `room` and `rooms`, shut under an Adept lock. Inside, a room wears the leaf its kit made for that side: a street leaf's back is left out, and its opening may be wider. A light kit models its leaf from the hinge; `refs` hangs it by its own edge, and every door of
a room is paired, the second and the third with the first.

`python -m tools.places.kit_intake clear-ways <place>` then gives each door its way: what stands in the first steps out
of a leaf is moved aside, each way out stands straight before its own leaf, on the side it opens to, on the kit's floor or
on our bare earth, whichever a body walks on there, each arrival looks into the open room or street, an arrival the kit set
in a wall or off the floor is set at the free spot nearest a step in from its door, and each signpost stands on the paving. It prints each
door with no free spot: a leaf its own house walls over goes back to the kit agents by name. Run
it after every `refs`: a door the kit moved leaves its way out behind until then. The plugin is refused while an inn has no bed to rent, so the inn is the first room furnished; until
then `build --keep-going` gives the walking mesh the people's spots need.

`~/.argonia/bin/heavy python -m tools.places.kit_backs <place> --rooms [Room1,Room2]` looks at each room from every half
metre of its floor a person can reach, and lists each model of a kit that shows its back there: the shell, and every made
piece of furniture whoever placed it. The game does not draw a back, so a listed table has no top. Run it when the rooms
are taken in and again when they are furnished; a listed model goes back to its kit as in 5a, step 1.

A finding on a room's models waits for the kit's next commit and holds nothing else up: the rooms' records, doors and
homes stay, the outdoors goes on, and only the models whose names changed are taken again. A basin's water (a cistern,
a well, a pool) is a round water disc of ours only where a held one fits the basin; otherwise it is asked of the kit.

A bed or a seat the kit modelled itself is taken in as furniture, never as a static: nobody can lie or sit on a static.
Its row (`kits/core/furnish/made/<city>.json` in the kit) says `enter`, and `lie` or `sit`.
`tools/places/ware/use.py` `use_of(row)` gives the held record it is copied from and the marker, whose heading looks to a
sleeper's feet and the way a sitter faces; `tools/places/ware/build.py` `seated` writes the marker into the model. A row
without `lie` or `sit`, or a model without a solid of its own, goes back to the kit agents.

A bunk the kit built into a room's own model is a bed people sleep in: say each such model in place.json
`kit.built_beds` (`form`, `lie` and `enter`, read from its triangles) and run `python -m tools.places.kit_beds <place>`
after the rooms are taken in. It gives the model its place to lie down, makes its rows furniture and leaves every room's
rows in the canonical text.

Where a kit takes the place of an older one, each room's old rows go first (its `refs.jsonl` emptied), so its doors are paired
with the new leaves and nothing of the old shell stays; its people lose their beds until the furnishing has laid the new ones.

A new outside is taken by `refs`, then `clear-ways`; a new set of rooms by `rooms`, then `kit_beds`, then `clear-ways`. Rows are only ever
written by the tools or through `hands.write_rows`; after any change run the rules it reaches alone (`draft check <place> --only ...`), the whole check once
before the place is built.

The kit's rooms are exported from its checkout one or two at a time: one export of a whole city holds the machine.

## 5. The ground

The kit's ground is written only where the kit's own patch reaches, with the kit's heights there, falling to our
untouched ground inside that patch; outside it not one vertex changes. All three kit places (Gideon, Castle
Giovesse, South Watch) read one grid, so one formula gives every place the same value at a shared vertex.

1. The heights: `ProjectDraft/LAND.npz` (`z` and a blend `weight` on the world's 128-unit samples, `x` and `y` world
   units, row zero north), one file for every kit place. The kit's own words: "Optional height suggestion in project
   units, row zero north. Blend using the weight array. Do not replace existing terrain wholesale"
   (`docs/argonia.md:45`), and LAND.npz "already holds the city's heights on the world's samples with a blend weight.
   It is the natural body of the patch" (`docs/terrain-delta.md:68`). The kit's pieces stand on it: at South Watch's
   19 pieces no foot is left above it, while on `Delta/terrain-applied.npz` the apron floats 180 units.
2. The region: the vertices where `Delta/terrain-applied.npz` (the kit's `tools/terrain_delta.py`: the required
   footprint and its skirt) changes the ground by at least one 8-unit step. LAND.npz's weight is 1 far past it (6,357
   more vertices in South Watch's cells alone), so LAND is never laid wherever its weight is 1.
   A light kit's LAND.npz is a fine grid with no weight, and `heights.json` beside it is the ground it was drawn on:
   the region is where the two differ (`fine_change`), never where LAND differs from our live ground.
3. The feet (`tools.places.kit_ground.grounded_feet`): the corners of every 128-unit square holding a cell of a kit
   piece's underside (the footing check's per-model field, `shape.posed`) that stands within 200 units of LAND's height
   there, so a terrace's or a house's whole footprint and not a deck, a wall top or a pile in water; all the kit
   places' pieces together (Gideon's 2,639 pieces in 11 s). A footprint's corners and not only its leg points, or the
   ground falls away under a terrace and what stands on it sinks off the walking mesh.
4. The change at each vertex of the region (`tools.places.kit_ground.land_change`): LAND's height blended by its
   weight, `w * z + (1 - w) * ours`, at the feet, falling linearly to our untouched ground over 8 vertices from the
   nearest foot, rounded to the 8-unit step; `ours` is the world file's
   ground with its road beds in it (`tools.navmesh.world.Land.finished()`): the build lays our rows over that file, so a
   height read before the road beds were laid (`Land.heights()`) leaves a hill or a hollow wherever a road crosses. On the top edge of a raised
   piece (a podium, a quay, a terrace whose wall runs down to the ground below) the kit's height is not the top's: a
   foot whose LAND stands more than 128 units (`FACE`) over a grid neighbour's takes the lowest of those neighbours'
   heights (`tools.places.kit_ground.faces`), so the raised ground stays inside the wall. The top's height at the
   face's vertex would slope out past the face across the 128-unit step and stand in front of the wall as spikes (the
   Spice market podium, 784 over a 176 street). A slope gentler than that keeps LAND's height at every foot.
5. `python -m tools.places.kit_ground` gives each cell to the one place whose kit rows already hold it, else to the
   place whose pin is nearest its middle (to deal a cell again after a pin was set or moved, drop the kit rows of both
   places first), each check reading the neighbour's rows beside the place's own, and with `--write` writes into each place's `land.jsonl` only the kit rows
   whose vertices change (rewritten where they stand, a new cell appended, a cell gone dropped): every other line
   stays byte for byte, and it prints the count per place. A vertex on the edge of two cells is written in both with
   its one value; no other place writes in a cell it does not hold. A cell that a kit place outside the run holds is left to
   it, our edge takes its heights there, and the run prints each such cell: a piece of ours that stands in one is settled
   with that place before anything is furnished. The province's base is never touched. Then
   `python -m tools.places seat <place>` for each place whose rows changed, so what stands on the moved ground keeps
   its seat rule, and `tooling/check_my_place.sh <place>` for each; a thing that dropped far was dressing ground
   that is gone, and is looked at and moved or deleted by the place's agent.
   No walled yard lies in a hollow: the patch gives the kit's heights at its pieces' feet and falls to our ground between
   them, so look down each open yard, and where ours lies under the kit's, `python -m tools.places.kit_land <places>
   --level <two corners> --land <ProjectDraft>/LAND.npz --write` raises it before anything is furnished there.
   Then walk the main way through each court in pictures (`look <place> walk <gate> <gate>`): the paving runs unbroken from gate to gate.
   No land stands over the paving: `python -m tools.places.kit_land <place[,place]> --write`, all the places whose ground
   meets in one run, lowers the land under every yard, lane and square to lie just under it, and without `--write` it
   is the check (nought points). Where the province's ground is dry it lowers the land no further than the water, so
   paving less than 4 units above the water stays counted, and the run says so: that spot goes to the kit agents, for the
   kit's own ground to be dug under it (steps 1 to 4).
   A new kit's paving is first said in its `OF_KIT` row (each court, quay, road and gate floor by
   name): the run refuses a kit without one.
   No road ends in the air: `python -m tools.places.kit_ends <place[,place]> --land <ProjectDraft>/LAND.npz --write`, the
   same places in one run, finds paving on the rim of the kit's patch, where its ground gives way to ours, that stands
   over 40 units above the land with no wall between, and raises the land to it with a fall of 28 in 100 on every open
   side, as far as the water's edge, so the city's roads run out onto the country; without `--write` it is the check (none
   printed). A road that ends over water needs a landing or a bridge of the kit's, never raised ground.
   No land stands in teeth before a wall: `python -m tools.places.kit_spikes <place[,place]> --write`, the same places in one
   run, after every change of the pieces or of the ground. Land behind a wall that is higher than the land before it
   climbs through the wall between two vertices 128 units apart, and what is on the near side shows as a row of brown
   spikes; the run lowers the vertex behind it wherever the kit's own floor or road covers it, and lists the rest, where
   the high ground is open: look at each over 60 units, and bring it down with the yard's own ground (`--level`) or a bank.
   No step of land between two vertices is over 1,016 units: the game's land record holds no more, and one steeper stops the
   build of every place beside it. A drop that deep is graded over more vertices. The ground tools stay inside it and refuse
   to write past it; after ground written any other way, `python -m tools.places draft check <place> --only land` finds none.
   The ground tools refuse to write a row that newly takes a vertex across the water. They ask the draft check's own rule
   (`kit_land.crossings`, its two exceptions in step 11), which adds up every row on the vertex. A run that stops there prints
   the vertices: change the ground beside them, never the rule.
   The base's own rivers and shores drop straight into the water, which beside a wall or a moat stands as a bare cliff
   taller than the city: `python -m tools.places.kit_banks <place[,place]> --write`, the same places in one run, lowers
   such a hill to a bank rising from the shore at Skyrim's pitch, never under water, within 256 units of a piece, or
   upwards, and wears down the crests at the water (one vertex or a thin dyke over its neighbours), which a player sees
   as shards with their paint drawn out in streaks. A strip one or two vertices wide between two waters shows its shore as a
   dark zigzag: one that our rows raised out of the province's water goes back under it, and one of the province's own dry
   ground stays dry, worn no lower than 48 units over the water. Without `--write` it is the check (no group of 16
   squares over 45 degrees, no crest, no strip of ours, no strip of the province's that this tool's own rows wore low:
   take the entries it prints out of `land.jsonl` and run it again). The check also
   finds each shore whose edge runs as a stair of square steps or as a saw (a slant across the land's squares), and is red until
   each is cured or accepted. Look at each from where a player stands. Where the steps show, `--lay=X,Y,RADIUS --write` lays
   the lip back round that spot and takes out its teeth, clear of walls and of our own pieces' feet, and the plain run after it settles the ends; a
   corner under a wall takes one of the place's own rocks over it. Where they do not show, accept it in `place.json`
   `draft.accepted_checks` (check `shore`, ids `["x,y"]`, why). Two places that share a bank go in one run. Run it before
   the walking mesh, then steps 9 and 10 again for the plants that stood on the lowered ground, and look at each bank a
   road or a bridge passes: bare river bed that shows above the water is painted as a bank is, mud at
   the edge and grass above it (`look <place> paint`, clear of the roads).
6. Compare LAND.npz with our live ground before the run, corner to corner: a kit drawn on an older ground lacks a hill or a
   bank of ours, and its road can end in one. The patch falls from the kit's feet to our ground (`--band` widens the fall where
   it would be steep), and a road that ends short is carried on by `--feet` rows along a line the heights show is easy.
   Test the ground before writing it: at the feet of every kit piece the ground meets the foot or stands over it. A
   foot that stands clear of a bed under the water is met by stone, never by raised ground, which would turn the water's
   edge dry: a course of the kit's own long blocks (Gideon's `ARGGidProcessionSeat`, 406 by 84 by 47 units) along the
   wall's outer foot, its top 3 units into the foot, course under course until the lowest lies in the bed, every top
   under the water, so the look from the bank is unchanged; each block a row of the place's `refs.jsonl` with its
   `why`, looked at from the bed (`at x,y --stand x,y --eye --plain --height -20`).
7. The kit's ground paint (`ProjectDraft/ground-intent.json`, textures by editor id), in this order:
   - The rows: `kit_intake.paint_rows` writes each place's `paint.jsonl`, each stroke to the place nearest its middle,
     each editor id as the world's own land texture key (`ANW_Ground_<id>` is `ltex:<id>` in
     `newworld/sources/world_formids.json`: the kit's earth track is our `earth_track`, gravel track our
     `gravel_track`), whether or not the place's ground bundle lists it yet (the studio's land table holds every world
     ground material, `tools/places/assets/land.world_ltex`, and the draft check refuses a paint key that table
     lacks). A stroke's breadth is its `size`, in units. A light kit says its ground in plain words (`want`, `ground`: "trodden dark earth"): `paint_rows` takes a
     table of those words to our keys, each chosen by looking at the texture. Only an id the world lacks takes our
     nearest, by its look against the kit's draft.
   - Round a Hist's pool: the `sap` stage digs no cell that the kit's patch writes, so shape the bowl in rows of your own
     (`by: "agent"`) after `kit_ground`: the floor under the sheet, the bank over it at every point of the sheet's outline,
     raised where the land falls away; then set the eggs, nests and plants on the new ground. The test is the sheet's outline
     against the land, no point of it in the open, and a still from the low side.
   - Under a floor, a fire and a bed: `python -m tools.places draft bare <place>` once the pieces and furniture stand
     (`place-grounds`, No grass through it), and again after each new kit commit.
   - Under paving: every land vertex beneath the kit's streets, yards and squares is painted with a grassless texture
     (its GNAM list is empty), as Whiterun's is under its road and stairs (`LDirt01`, `LFieldGrass01NoGrass`; no
     grassy layer above 0 on any of the 126 vertices round them). Any opacity above 0 of a grassy texture grows its
     grass at full density up through the paving.
   - In the plugin: build the place (`python -m tools.places build <place>`), then
     `python -m tools.places ground-paint <place>` (ten seconds), which reads the plugin's own LAND records. The
     plugin holds one LAND a cell, so places whose ground meets (Gideon, Castle Giovesse, South Watch) each lay all
     their paths and paint together (`neighbour_land.ground_rows`) and are planned again together when one's rows
     change; the build refuses plans that disagree on a cell. A plan or a studio picture that shows the paint is not
     this proof.
   - By eye: read the painted road cold, from above and from eye height beside it with both edges in frame: a track
     that reads as the ground round it, or as a coloured wash, is wrong. Judge it by difference: the same stand with
     the stroke and without it (a raised view from beside the road and one at eye height 6 to 8 m off it, a large
     structure as the subject so the capture passes). On marsh the world's track textures (`mud_track`,
     `gravel_track`, `verge`) are as dark as the ground and vanish; the kit's earth track narrowed to about 5 m with a
     crisp edge (softness 0.15) reads as a worn track with the marsh's own grassed ground either side.
8. Where the kit's own road meets the world's, the gap between them inside the place's pad is the intake's, never a
   world patch: find the world road's last dry point (a road that ends on a map pin in water stops being used where it
   gets wet), lay the kit's road from its gate to that point with the rows of steps 3 to 5 and 7 (its ground, its
   paint) inside the footprint, and stop the world's road there with a row of `newworld/sources/roads/ends.jsonl`
   (`road`, `place`, `at` the point where the kit's road begins, `why`), so the next world run lays none of its own
   road over the kit's. A place that is one end of a road between two places (a fort and its city) lays the whole of
   the road on its own ground, through the gates the kit gives it, and the road is in the world's database too, or the
   Atlas and every reader of the network show none: a `link` row of class `place` (world-build, changes.md, Roads),
   named as the way's `road` in both places' `approaches.json`; `python -m tools.newworld.roadnet check` names a
   neighbour left unjoined. Prove it once the walking mesh is built: `python -m tools.places reach <place> --from
   <the world road's dry point, x,y,z> --to <the gate, x,y,z>`, and from gate to gate. Where a river lies between the road and the gate, the gate stays where the kit built it
   and the road comes to it by a held bridge: its spans meet pier to pier, and the way's row in `approaches.json`
   lists their ids under `bridge`, so the checks carry the road over the water.
9. The open country's calm animals and critter spawners that stand on the place's cells (its `land.jsonl`), and its
   wild plants wherever the place moved the ground 15 units or more (`ecology.place.ground_moved`; the place's edge cells
   too: `python -m tools.newworld.ecology.patch lane --removes` lists each plant left with its base and cell), are taken
   out by one `remove` row a record in `newworld/sources/ecology_patches.jsonl`, its `base` and exactly the cells it stands in, placed just
   before the first `foes` row: every row that shares out animals has then run, so nothing beyond the place moves (the
   skill `world-build`, the creatures' rows). A spawner's landing markers go with it. Never a `replace`
   row for this, which also lays the cells' harvest plants again.
10. The country comes up to the walls. The base left every place a bare circle (`radius_m`, 300 m for a city) with no
   plant in it, and a kit city fills about a quarter of its circle. When the pieces, the paint and the ground are
   right, `python -m tools.newworld.place.openpad <place[,place]> --look <png> --write` (all the places that share the
   circle; about 90 s) gives the rest back: a `flora_patches.jsonl` row for the world's own plants on the untouched
   ground, laid by the next world run (add its line to what that run carries), and rows of the place itself (layout
   "the ground the place moved, outside its walls") on the ground it moved. Read the picture: green is country, grey
   the city, its roads and their foot. Run it again after any change of the city's outline or its ground; it replaces
   its own rows. Then run `python -m tools.places.approach <place>`: a plant of the place's own that stands before a
   gate, or on the world road (the build's `streets` check), is taken out by its id in place.json `kit.plants_out` and
   its row deleted, and the next run leaves it out.
11. The draft check bounds `by: "kit"` rows by the kit's own cap (`place.kit.ground_cap`, else 20 m) and lets them
   cross the waterline, since the kit lays its quays and canals by design; other rows may not, with two exceptions:
   `kit_banks` and `kit_land` rows may take ground raised out of the province's water back under it, and `kit_ends` rows
   may stand where they raised water at a road's end. It refuses (`tools.places.draft.landshare`)
   a vertex with two values, within a place or between neighbouring places; a cell written by two places; and any
   separate easing row (`feather_of`): the fall to our ground is part of the kit's rows. Read a patch's edges with
   the neighbour places' rows loaded, since each place's studio shows only its own rows and a neighbour's kit cell
   looks unpatched there.

## 5a. Its lanterns, and its streets at Skyrim's cost

1. `~/.argonia/bin/heavy python -m tools.places.kit_backs <place[,place]>` as soon as the refs are in, before the ground
   and the build are fitted to them: walkers' eyes over the paving and the fields round it list each model that shows
   them its back, which the game does not draw, so a wall, a road's side or a roof turned about is a hole there. A
   listed model is refused: it goes back to the kit's session with its spot (its own check is
   `lite.faces.backs(triangles, eyes)`, and its previews draw one side), and only its model is taken again.
   The same run looks at each street door's leaf from the step before it and lists a door that stands behind its own
   wall (`lite.leaves.hidden` is the kit's check, before it exports): the house is refused the same way.
   In the kit's checkout `python kits/core/lite/walked.py <city>` walks a light kit's export, its outside and each room whose
   models are in it. A drawn step with nothing solid under it, or a solid that hangs in clear air over a walk, breaks our
   walking mesh there and goes back with its spot; only that model's solids are made again, its look untouched. A floor
   nobody can see (a solid to stand on with nothing drawn) goes back with its spot too: a missing sill is drawn, and a
   solid that stands out from its stone is made again.
2. `python -m tools.places.kit_lights <place> --outside --write` gives every pane of lantern glass the glow Skyrim gives
   a lit window and sets Solitude's street light, brighter by night, at the glass of as many lanterns as can have one
   8.4 m or more from the next. The glass is the kit's texture for it (`--glass`, Gideon's `amber`). It fails on a
   lantern left dark or two lights too near. The same run gives every house window its night, dark
   by day and full after dark: a glow picture made from the kit's window texture (`--window`, Gideon's `quarry`), and on
   each piece with a window the region Solitude's houses name. A light kit's lamps are lit by its fires, so for it run
   `--windows` in place of `--outside`; its windows come with a picture of their own that glows at every hour until this
   step (Tsonac's glass is `glow`, Thorn's the shapes called `paneglass`). Run it for every place of the kit before the
   streets are drawn (step 3): a street's joined model takes its glass from these. A new kit's glass has its row in
   `kit_lights.NIGHT`; from then on every model `data`, `changed` or `swap` writes gets its glow as it is written, and the
   draft check fails on a placed lantern or window that stays dark.
3. Last, once every piece, floor and light above is right, the streets are drawn as one model for each 40 m of ground,
   each part cut to the nearest spot a walker can see it from. A picture from a stand shows only what that stand sees,
   so the cut is proved by glances first and looked at second:
   a. `python -m tools.kits.economy.blocks <place[,place]> --out <folder>` makes the cut and changes nothing.
   b. `python -m tools.kits.economy.holes <place[,place]> <folder>` sends some 1.5 million glances from walkers' eyes all
      over the city into the pieces and into the blocks. It lists each piece with a hole wider than one degree of the eye, or that lets more than one in twenty through,
      and writes them to `<folder>/leaks.json`.
   c. `blocks` again with `--mend <folder>/leaks.json` leaves those pieces whole; then b again, until it lists none. A
      kind of thing on the list everywhere (hung cloth, thatch, panes, hanging moss) is a fault of the cutting code,
      cured there once for every city (`CLOTH`, `FIBRE`, `LEAFY` in `blocks.py`), never by mending each.
   d. `tools.kits.shot` compares both from the same stands: an outline change under 0.2 in 100, nothing seen from
      behind, and one `reader` sitting that finds nothing plainly broken by the cut. The stands include a banner, a lit lantern, a thatched roof
      and a tree's moss close to, since those are what a cut spoils.
   e. `blocks` with the same `--mend` and `--write` makes the game models and each place's `kit_blocks.json`, all the
      kit's places in one run. It is the last step of any change to a kit place's fixed pieces or their models, the
      windows' glow included, and lands with that change: until it has run the changed pieces are drawn alone, right
      but dear, and the draft check and `tooling/check_my_place.sh` fail on each square that is behind. Each written cut leaves its
      `leaks.json` for the next one, which starts from it without `--mend`; only the squares that changed are looked at again.

A light kit (its shade in its models' corners) is right-sized as made, so nothing of it is cut and a to e are one command of
seconds, `python -m tools.kits.economy.blocks <place> --write`, run and landed as e says.

A light kit places its own street lights, one row each in `fires.json`: `kit_fires` lays them and gives them the night,
so `kit_lights --outside --write` is not run for it. Its windows still take their night glow
(`kit_lights <place> --windows --window <the kit's glass> --write`); a sheet the kit made glow because the day
shines through it from above (a great leaf's under side) takes the sun's hours by the same command with `--sun`. Under a
roof of rock no day shines through anything: a room's model with such a sheet at its daylight strength reads as fire, and
goes back to the kit.

4. A round basin the kit built (a well, a cistern, a court's pool) and left dry is filled with `ArgoniaBasinWater`
   (`own_bases.BASIN`), one ref at the basin's middle and its water's height, its scale the basin's radius over 512.

## 6. Records to what is built

Read the kit's own list of differences (its site docs) and our records of each place; where they disagree, the
record changes to what is built and says so where the record is (`docs/design/consistency.md`). Its number of people
and its radius were only estimates: a kit is never made larger, smaller or fuller to meet them; both are rewritten
from the built place (`place-check`, step 3). A pin moves only to
stand on what is built, by its measured distance, with its reason. An intake drops the pieces the kit no longer has, and a
scene or a quest may stand at one of them: `python3 -m tools.questform.scenes check <place>` names each scene whose
thing is gone or whose speakers no longer meet at it, and each gets a thing that stands where they now work.

## 7. What the kit built for its services

`python -m tools.places kit_services table <place> --draft <ProjectDraft>` writes the place's `kit_services.json`
and prints it: one row per kit building or outdoor piece with its door slots, its reserved spots by role (a smith's,
a weaver's, a seat, a strongbox), its outdoor stations (moored boats, rafts and canoes for boat travel, stalls,
pitches, carts and coach stops) and the signs and banners the kit hung on it; then every kit sign with its pose.
Read it with the building names before the cast is designed (`place-design`, The cast, which also needs the
place's call of who runs it and its `the_state` entries first): it is the place's list of services, each staffed,
which is made only when each room has its use and its beds in the programme (`python -m tools.places built_first beds
<place> <the kit's cities/<city>>`, again whenever the kit's commit changes), and its things are given out by
`place-design`, Built things first (an empty pitch is made up from the kit's own
pieces there); a travel server stands at the boat or stop the kit built. The kit's signs are kept as it
placed them (`place-signs`, A kit-built place's signs); where a light kit leaves a spot for a sign of ours
(`reservations.json`, role `sign`), `refs` hangs the held piece it asks for, a trade disc on an arm with a second one
at its back so it reads from both ways up the street; and the draft check `kitsigns` judges them against this file.
Make it again whenever the kit's commit changes.

## 8. Its people on its floors

A kit gives where a thing stands (a stall, a capstan, a table), never where a person stands at it, and a kit
building whose rooms are elsewhere is a shut shell with ground inside. So every person's spot is set and proven on
the built mesh, once the cast has its days and before the place is handed on:

1. Set each work stop beside the piece it serves, on floor a body wide that joins the street: the worker's side where
   that side is open, else the walk in front of it with the piece at their back. A kit piece's own `pos` is inside the
   piece and is never a stop. Read which side is open from the built mesh, not from the piece's plan: a stall set
   against a wall has a bay behind its counter that nobody can enter.
2. Build the place, then `python -m tools.places people_mesh <place>` (`--all` prints every spot): each person's first
   spot, stops, bed, work spot and patrol points against the walking mesh the place's arrival (`arrival.json`)
   reaches, through its doors. It names each spot `off` the mesh, `cut off`, with `no way out` of its room, `in a solid`, or
   `beside a shut island`. Cure every one: `--fix` moves the points written in `people.jsonl`; a stop that is a room
   alone stands on its door's arrival, so its cure is the room's floor or door (`place-streets`, A room's walking
   mesh). `--fix` then stands apart every two people who keep to one spot at one hour, on the free floor beside it: people
   are given the place's named spots freely, and this makes them each their own. Where a quest places the
   same person, that person keeps the spot, and its row in `quests.jsonl`, the quest's placement words and the promise row take the same.
3. A shut shell carries no walking mesh: the build drops the mesh inside one (`tools/places/shut_in.py`) and the
   `navmesh` check fails one that is left. A building that should be entered needs its door or its open side, never
   mesh left inside its walls.
4. A quarter built out past the province's walked edge, where the world has no walking mesh, is meshed by the build
   wherever the kit's solids stand (`build.edge_cells`): a door there that lands off the mesh is a fault of its landing.

5. As soon as a room is furnished, before any build, `python -m tools.places.kit walk <place> <room>` says which beds and
   seats its ways in do not reach. A table, rack, shelf or basket at a doorway, or at the foot or head of a stair, shuts
   what lies past it: move it along its wall and run it again until every bed and seat is reached.
6. The place's law is built last, by `draft jail <place>` (`place-law`, The law), with the spots given from the kit's rooms.

The built checks `people`, `navmesh` and `jail` hold every kit place to these.

## 9. Findings on what the kit built

A check's finding that comes from the kit as it was built (a hatch named in camel case, a hostile band's sentry with
no bed or patrol, a place with no source of its own) is settled once by a rule in the check that knows the kit's
case, with its test, never accepted row by row; the kit place's source bundle (`src.kit.<place>`) is made from the
kit table and the place's ground on demand, so every tool reads a kit place as it reads a carried one.

A model shaped or clad wrong is cured in the kit's own code, never on our side. When it stands in our world, one reader
sitting with no brief (`place-system`, The 90 per cent bar) looks at its streets drawn at eye height (`tools.kits.shot`), and is shown at least one stand in each
street, at each gate and at the foot of each stair and terrace. What such a fault looks like: a face of one plain colour
with no joints; one mark or bay repeated along a wall; a pier or a post that ends in the air; stones that stand up
through the paving, or a paving edge that ends in points; a kerb that stops at nothing; courses that do not meet at a
seam; a hole, looked for above all behind a cut-out sheet (fallen plaster, lattice, leaves), which hides nothing of the wall it
lies on; a door's leaf with its own house's wall in front of it, looked for from the step before each door. For each, draw the kit's own model from the same stand first: what shows there too goes to the kit's
session with its place in kit metres, and what shows only on our side is the intake's or the street cut's. Then take in
what its hand-over lists by `python -m tools.places.kit_intake changed`. A light kit's hand-over is exported whole and taken by
`data`, `statics`, `refs`, `planes` and `clear-ways`, in that order: `refs` leaves our own rows, door pairs and the pieces
a hand of ours moved, and prints those. A new hand-over of the rooms is
exported whole and taken by `rooms ... --draft`, then `clear-ways`: each shell, light and fire is taken again and the
furnishing stays; whoever furnished is told the rooms where a piece of the kit is new or moved.

The things a player works at are rows of their own, for a kit's forge or oven is only its shape: the anvil, grindstone,
workbench and tanning rack go at the kit's standing points for the smith and the hunters (`points.json`) and are listed
in place.json `stations.added`, and the shrine or Hist that blesses in `stations.found.shrine`. The cooking pot and the
alchemy table come with the furnishing of the rooms that are said to have them. The inn's guest bed is furnished before
the place is first built, as the innkeeper's `room_bed`: the build stops without it.

## Its whole cost, counted

`~/.argonia/bin/heavy python -m tools.kits.view_cost <place[,place]>`, the places a player sees together in one run, counts
the heaviest view with everything in it: kit, dressing, plants, lamps. Run it when a kit is taken in and again when its dressing is in; `--check` fails over the
budget: 1,750 draws, 1.45 million triangles, 330 textures, 60 lamps, 90 layers of leaves and other cut-out cards, no lamp
that casts a shadow outdoors. That is what Jal-Veesa and Helstrom cost, which run at 60 frames a second, with the room
they leave ([what stands in one view](../../../docs/design/skyrim-asset-methods.md)). `--at=X,Y,Z,HEADING` counts one stand. Gideon alone is over it, in triangles, by a reading (the asset methods say which); a new place is made inside it. It prints which things make the draws. Then, in this order:

1. The kit's own share (750 draws, 1.0 million triangles, 90 sheets) is its session's: put the figures on its pull
   request with the model that costs most. `tools/handover.py check` there fails over it, so a new hand-over is inside.
2. The build joins all fixed dressing of a kit place by squares of 20 m (`tools/places/joined.py`); there is nothing to run.
   It joins a row only when it is a plain static with no more to it than its place: a thing that opens, sways, burns,
   glows by the hour, is taken, or has its picture swapped by its record costs its draws each time it is placed.
3. So what is left is goods a hand can take, fires, ferns and shrubs. Fewer fires near one another first; then shrubs of
   one model in clumps, not singly; goods last, since a full stall is what the place is for.
4. Lamps and shadow lamps by `place-light`.

## Tested on

`python3 -m pytest tools/tests/test_kit_intake.py tools/tests/test_kit_services.py tools/tests/test_kit_lights.py
tools/tests/test_kit_ground_walked.py tools/tests/test_kit_banks.py tools/tests/test_kit_spikes.py tools/tests/test_kit_ends.py
tools/tests/test_kit_economy.py tools/tests/test_places_people_mesh.py
tools/tests/test_kit_stage.py tools/tests/test_places_kit_plants.py
tools/tests/test_places_joined.py tools/tests/test_kit_provisional.py`; then the place's build and `draft check` (`place-check`).
