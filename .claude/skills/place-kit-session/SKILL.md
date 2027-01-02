---
name: place-kit-session
description: Working with a city kit's own session (jtattersall09403/codex-city-kit-builder), which kits a place is built from (use one, extend it or make a new one), and from a kit's row in the register to a hand-over we can take in - the register and the rock and cliff kits, the programme and brief, what the brief orders, how a session builds and judges its rounds, checking what it builds against the place's programme, judging a hand-over by its pictures, drawing its rooms with the game's real pieces, and sending a fault back. Use when a place is to be built and its kits are not settled, when a kit is started, briefed or changed, when a hand-over arrives, and whenever a piece the kit made looks or behaves wrong in our world.
---

# Working with a kit's session

Part of step 2a of the place path ([place-system](../place-system/SKILL.md)): the Opus 5.6 kit agents build a place whole in the
kit's repository, and every fault of a kit's piece is cured there, never patched on our copy. Whether a place is built from kits
is `place-source`, section 0; taking the hand-over in is `place-kit-intake`.

## Use, extend or make new

Settle which kits a place is built from before anything is briefed or made; nobody is asked.

1. `python3 -m tools.newworld.which_kit <place>` (its id or its name). It reads the place's design, the register and each kit
   where it stands, on its own branch while it is being made, and prints for each kit whether it exists, its latest score, what it gives
   (`USE.md`), what this place asks of it, what other cities lend, and the pieces that are particular to this place. A place
   whose design has no kit: find who built it in `newworld/sources/styles/identities.json`, run it on another place of that
   people, and write the kits and the part of each in the design (`made.kits` of its record, skill `place-research`).
2. Open each `USE.md` it prints, and take every thing the place needs in turn:
   - **Use** the part that is there, or that comes from it by other sizes, colours, people, wear or seed. Most of a new place
     is known parts in a combination nobody has made.
   - **Extend** the kit where it is of the right people, material or way of building and lacks a part: the part is added to
     that kit in the kit repository, on its branch while a session works there, never in a second kit beside it.
   - **Make new** only where no kit has that people, material or way of building: a row first, then every place that could
     want it read before its first part (How a session builds it, step 5).
3. **A kit under 95 is brought to 95 in the same work.** The score is the latest reading of each of its scenes and rooms against
   its study, and the list under it is what is short, poorest first. Under 95, or never scored: curing the kit is part of building
   the place, the parts this place uses first and then the rest of the list, until every scene and room has passed. It is done in
   the kit repository on the kit's branch, in the kit's own parts and never in a copy for this place (How a session builds it, step 6).
   What has passed is not read again, and a place that is already in the game stays as it is. `tools/closeup.py keep` writes each new score into the register by itself: push the branch
   after each reading. At 95 the kit is used as it stands. Every kit's score: `python3 -m tools.newworld.which_kit --scores`.
4. **No kit is made for one place alone.** Before a part is modelled, ask what its general case is: which other places have, or
   should have, something of this shape, this stuff or these people. Make the part that serves them all, and get this place's
   version by its arguments. The plan, the landmark, the outline and the emblems are the place's own and are never copied
   whole; what they are put together from is lent like any other part.
5. What the place's `design.md` says of the choice (`place-source`, section 0): what is used, the score each kit had and what was cured in it, what is added to which kit and for
   which other places, what is new and why no kit could give it.

The same rule, as the kit's builders read it: `docs/light-kit.md` in the kit repository, under the same heading.

## The kit's row and its brief

Start its kit from the register of kits, which lists every kit and what each may take from the others
(`docs/kits.md` in the kit repository; our copy is `newworld/places/kits.jsonl`, printed by
`python3 -m tools.newworld.place_designs register [<kit>|<kind>]` with where each stands today).

All of it comes before anything is designed.

1. **The programme comes first** ([place-programme](../../../docs/design/place-programme.md)): what its people,
   stories, services and law need of each building, room and street, exported to the kit repository's main before
   anything is designed.
2. **Find the row**: `python tools/register.py show <kit>` in the kit repository. The place's design says which
   families it is built from. A place with a kit of its own gets a row before any work starts: its look in one line, its
   family, branch, folders and places.
   A row's `models` tells which game models are the kit's. Its words (`own`, `lends`, a count in a sentence) are for a reader, never
   read by code as a list: a fact that a tool needs gets a field of its own, and a check of a new field is changed with it in the same commit. After a row is added or changed on the kit repository's main,
   `python3 -m tools.newworld.place_designs kits` brings our copy level; a place that stands on a model no row owns
   fails its check.
3. **The brief.** Write the brief from the place's design (the `made` part of its record: its
   **silhouette**, outline, form, landmark and kits). Where the ground or the story asks for another form, change the row
   first, the mass before the words, until `python3 -m tools.newworld.place_designs check` is clean
   (`docs/design/province-silhouettes.md`, section 7).
   Its interiors are as
   much its own as its outside: the design's `interiors` says about how many it has and of what kinds, and what sets
   them apart, as a set, from other places'. They are laid out now, when the place is built. The brief then says what the kit makes, and the needs of the
   programme each part serves.
   Everything promised is something the kit can build.
4. **Made to its cost the first time.** The brief gives the kit's share of its heaviest view (`docs/cost.md` there: at most 529,000
   triangles, 404,000 of them buildings, paving and rock and 125,000 wares and furniture; 750 draws; 90 sheets) and orders it shared out over the buildings
   of the massing plan, each one's figure in `order.json`, before the first model. The kit's model writer stops at a model over the
   limit of its kind, and its export and hand-over stop over the view. A kit found too heavy goes back to its makers, never to our cut (`place-kit-finish`).
5. **Take what is shared**: all the code of a light kit and its budgets (`docs/light-kit.md` there, "Starting a
   kit"), costed as Skyrim's own by every one of its methods, never by triangles alone; the recipes for timber,
   stone, plaster, metal, reed, cloth and weather and the methods for joints, cranes, roofs and rooms
   (`docs/materials-and-methods.md` there), each given this place's own kind, colour, working and age; and the parts of
   its own family.
6. **What is held is used**: every Hist tree (`place-grounds`, Hist sap), every loose thing, and any piece that already looks right. What no kit
   gives and nobody has is made, as `docs/design/skyrim-asset-methods.md` (when a piece is worth making) decides,
   nothing Nordic in it.
7. **Say what is its own and what it lends**: in the row's `own`, the finished landmark, the plan and the emblems that give
   this place its outline, which nobody copies whole; in `lends`, what the rest can build elsewhere and for which places, with
   the files others may call in `parts`. A city's row without `lends` fails the register's check.
8. **Rocks and cliffs are everyone's**: `register rocks` lists the rock and cliff kits, each with its picture, its
   country, its pieces and their ids, its cost and how to take it. Pick the row that says this country, look at its picture
   beside the place's study, and place its pieces as they are, by hand like any other static: runs end to end where `ends`
   says, turned up to 20 degrees at a joint; banks and boulders set into what stands beside them; an end or a corner
   where a run stops; the ground brought up behind the top edge and down to the foot (`cities/rocks/use/<kit>.md` in the
   kit repository, half a page with pictures). Where none fits, make one: sculpt it with
   `kits/core/lite/rock.py` in the kit repository by `docs/design/skyrim-asset-methods.md`, for this country's stone,
   and in the same push give it a row of its own (kind `rocks`: picture, pieces, measured cost, how to take it, and the
   start of its models' names in `models`), so that the next place finds it.
## How a session builds it

1. **Work in the order** of `docs/design/kit-approach.md`: the whole place coarse and walked, the list of its materials
   and parts, each part on it with its general case beside it, then all three levels raised together in rounds.
   Once the kit has laid the place out, compare it with its design: `python3 -m tools.newworld.place_designs built <place> --mesh <place.obj>`.
2. **Everything in it can be walked and touches what it hangs on.** A body of the player's size goes along every passage, through every door and up
   and down every stair with headroom the whole way; staircases stand clear of each other; a window frame, a lamp, a shelf or a carving meets its wall.
   It is settled in the kit's own part, so that every place built from it has it right.
3. **Water is a kit of its own** (`water` in the register): how Skyrim does each kind is measured first, and its moving pieces are judged by their movement,
   never by a still alone. Every other kit builds only what holds the water (a lip, a chute, a basin, a bank) and gives each spot a row in its `water.json`.
4. **Books are never a building material.** No wall, hill or ceiling is made of them, whatever a study shows: they stand on shelves, and lie in drifts
   or in heaps where a shelf gave way.
5. **A kit for a people, before any of its places is built**: `docs/identities/README.md` in the kit repository is the whole recipe. Its
   builder reads every place of that people in full, writes the parts they ask for, and builds the fewest complete scenes, insides joined
   to outsides, that use most of those parts. Its kit folders and its show stand together in `folders` of its register row, or no check
   reads the kit's own code. How its sessions are started and directed: `docs/identities/handover.md` there.
6. **Each round is judged in squares, twice** (`docs/studies.md` in the kit repository holds both readings whole):
   - first the kit's own pictures, by a fresh reader with `tools/ownlook.py` who is told nothing of what they should show. There are enough pictures that
     everything built is seen large once, and no more;
   - then each render against its study, by a fresh reader with `tools/closeup.py`: the whole, and each of the study's twelve squares beside the
     same thing in the render. The bar is 95 per cent of the study's quality and detail, never likeness.

   What the kit's viewer makes of light, haze, mist, sky and water is no part of either reading. What a player walking by would see is wrong is cured
   before the next step, the plainest fault first and where it is made; lesser things are written down. After a cure only the squares that changed are
   read again, and what has passed is not. Two readers of one picture differ by 5 to 10 points, so a smaller change is no change. The tool writes the verdict,
   and the hand-over's check refuses a scene or room without both readings.
7. `python tools/register.py check <kit>` passes before each push of the kit.
8. **What others can use is sent the hour it works**, by `docs/kits.md` there: code, painters, methods and checks go to its main with
   `python tools/shared.py send`, a family's parts stay in the family's folder, and what gives the place its character stays its own. A step of a page or a skill
   that led a builder wrong is rewritten where it stands. The hand-over's check fails while anything is held back. While kits are built the lead runs a
   **lesson keeper** (a `deliver` agent) about hourly, by "How a lesson gets here" in `docs/materials-and-methods.md` there: it joins two versions of one thing into
   one on main, proves that what stands comes out the same, and tells each branch in one comment which files to take.

## What the brief orders

Two rules hold for every kit, and the kit's own tools stop whatever breaks them. A brief says both in its order of work.

- **Every surface is finished as it is laid.** The first step for a surface is a call to the kit's library of solved materials
  (`docs/solved-materials.md` in the kit repository: thatch, reed walls, mats, wattle, boards, shingles, rope, moss, stone, plaster,
  tile, rock, metal), with the place's own shapes and colours; the brief gives the library's call for each material of the place. A
  material the library lacks is made once, with a line saying which library material was tried, and moved into the library the day it reads
  well. A better way of laying one replaces the library's, so that every place has it.
- **A space is finished before the next one is begun.** Its shell, furniture, dressing and loose things are made together; the brief
  lists the spaces in the order they are built and has no step that builds shells to be furnished later. The builder places furniture by
  relation and chooses each loose thing by its id from the kit's list of held things. When what we can lay changes, write that list
  again: `python -m tools.places.placing held <kit repository>`. The measure of every other piece we hold, its name, id, kind and size in
  metres, is `kits/core/furnish/measures.jsonl` there, so that a shelf or a niche is made to the size of what will lie in it; write it again
  with `python -m tools.places.placing.measures <kit repository>`. A cloud session has the measures and never the models.

The kit's exporter, room viewer, register check and hand-over refuse a covering laid by hand, a space that stands bare and a model
over the cost of its kind, and the intake runs the hand-over's check.

## What it builds serves the place's programme

Before anything is taken in:

1. `python -m tools.places programme check <place> --kit <the kit's cities/<city>>` (one `--kit` a branch where the outside and the
   rooms are on two) lists each need of the place's programme no building, room or space serves, and each person whose bed is not
   there ([place-programme](../../../docs/design/place-programme.md)). A firm need left on the list goes back to the kit agents; a
   soft one is settled by changing our records to what is built.
2. Read the kit's own list of what each room gives the player (`gives` in each room's record) against the programme's `rooms`
   (`place-design`, What each door gives) in the same sitting, and make the rows say what is built.
   `python -m tools.places serves <place>` has no fault before the rooms are placed: a room with no use is settled while its shell is
   empty, never after it is furnished.

## A hand-over is judged by its pictures

Never by its counts, and by its own session, never by us (the kit repository's `docs/handover.md`). What we read is that the hand-over is complete. The session draws one clean picture from
eye height, with no stand-in trees, of every district, outwork, outlying building and room, starts a reader subagent of its own
with the message `python tools/handover.py reader <city>` prints, records the rows in `draft/seen.json`, cures what is broken or
basic and goes on to its next item. It waits for no verdict of ours, and we ask for none.

- `kit_intake data` runs `handover.py check` and refuses an outside while a big piece stands in no picture, a picture is unread
  or broken, or a finding is neither cured nor answered. Rooms are taken before their reading (`place-kit-interiors`, Rooms before
  their reading).
- A light kit hands over what `docs/light-kit.md` in the kit repository (section 4) lists: models and bases, placements, doors by
  slot, rooms, fires, plants, lights, ground, far models, reserved spots, spaces, expected counts and its cost against the budget. Read the
  hand-over against that list first; a thing that is missing goes back to the kit agents, never made up here.
- **An outside with pictures owed.** Where a session has passed its date and only pictures are owed, the lead may order the outside
  in: `kit_intake data ... --owed "lead, <date>: <why>"` prints each owed picture and goes on; cost, collision, doors and sheets stop it
  still. `refs` writes what is owed into `place.json`, `kit.provisional`, and it stands to the rules of a provisional room (`place-kit-interiors`, Rooms before their reading): not counted as at the 90 per cent bar,
  sent to the game with its open pictures said, unless its mark says a player is stranded (`place-kit-intake`), renewed or cleared when `refs` runs on the cured hand-over. A hole, a missing side
  or a floating piece is owed, never written off as `left` (a finding accepted in the kit's `seen.json`).
- A session that has ended with only pictures or readings missing is succeeded in the cloud; the drawing never moves to this machine.

## Its rooms drawn with the real pieces

A kit session has none of the game's pieces, so where a room's real pieces must be judged it is drawn here, from the space
and export the session has pushed:

    python -m tools.places.placing stills <city> <place> --kit <checkout with the export> --rooms A,B

It places and draws the rooms with their real pieces and changes no place, from the views the kit's `scenes.json` gives of each
room (three at most, or two of its own choosing), and leaves them with what each shows in `~/.argonia/scratch/kit-stills/<city>/pictures`.
A show of scenes is drawn the same way, its own name given for the place: `stills show-<kit> show-<kit>`. A room where a needed piece
finds no place is drawn with what does stand, and says which. Open each still, and send what is wrong back (A fault goes
back to the kit). No picture of a game's piece goes into the kit repository.

## A fault goes back to the kit

- **Where it is said:** on the kit's pull request, with the model's name, its spot in kit metres, its cure and the session's next
  item, so that nobody is left idle. No picture of a game's piece goes there: that repository is public.
- **Whose it is.** Draw the kit's own model from the same stand first: what shows there too is the kit's, and what shows only on our side is
  the intake's or the street cut's (`place-kit-finish`).
- **What is looked for.** When the city stands in our world, one reader sitting with no brief (`place-system`, The 90 per cent bar)
  looks at its streets drawn at eye height (`tools.kits.shot`): at least one stand in each street, at each gate and at the foot of
  each stair and terrace. Such a fault looks like:
  - a face of one plain colour with no joints; one mark or bay repeated along a wall; courses that do not meet at a seam;
  - scales or carving cut or changing size at each stone's joint, a picture drawn out into streaks on a stone's returns, or grain
    that runs round a pole: each is a mapping, cured by the rows of the kit's `docs/materials-and-methods.md`;
  - a lantern or a cord whose top meets nothing, measured on the made roof above it;
  - a pier or a post that ends in the air; a kerb that stops at nothing; stones that stand up through the paving, or a paving edge
    that ends in points;
  - a hole, looked for above all behind a cut-out sheet (fallen plaster, lattice, leaves), which hides nothing of the wall it lies on;
  - a door's leaf with its own house's wall in front of it, looked for from the step before each door.
- **A shelf that is drawn and not solid** (`python -m tools.places.placing borne <place>` finds the goods that fall): the goods stay and the piece is made solid there.
  `python -m tools.places.kit_baked spots <place> <points.json>` lists the spots by model; the kit's `kits/core/lite/goods_solids.py <meshes> <folder> --at
  <points.json>` writes those models with boards at them, their drawn faces untouched, never a door's leaf; `kit_intake swap <folder>` sets them in with the rooms' new solids; `placing
  borne <place> --settle` lays small drops down. The kit's own writer does it for each shelf, tray and niche of a new city as it writes it.
- **Past its own kit, the same day.** The fault is looked for and cured wherever else it can occur: the other kits of the register and
  the shared code (`kits/core` in the kit repository, our intake and street cut). Its principle is written into the skill that owns the
  step that made it.
- **The cure comes back** as a change of the city's own code, exported alone (`tools/changed.py` in the kit repository) and taken in by
  `place-kit-intake`, After the kit changes. A finding on a room's models holds nothing else up: the rooms' records, doors and homes stay, the
  outdoors goes on, and only the models whose names changed are taken again.
