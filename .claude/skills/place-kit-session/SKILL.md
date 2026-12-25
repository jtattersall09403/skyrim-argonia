---
name: place-kit-session
description: Working with a city kit's own session (jtattersall09403/codex-city-kit-builder), from its brief to a hand-over we can take in - what the brief orders, how a session builds, checking what it builds against the place's programme, judging a hand-over by its pictures, drawing its rooms with the game's real pieces, and sending a fault back. Use when a kit is briefed or changed, when a hand-over arrives, and whenever a piece the kit made looks or behaves wrong in our world.
---

# Working with a kit's session

Part of step 2a of the place path ([place-system](../place-system/SKILL.md)): the Opus 5.6 kit agents build a place whole in the
kit's repository, and every fault of a kit's piece is cured there, never patched on our copy. What a place's kit is asked for is
`place-source`, section 0; taking the hand-over in is `place-kit-intake`.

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
  again: `python -m tools.places.placing held <kit repository>`.

The kit's exporter, room viewer, register check and hand-over refuse a covering laid by hand and a space that stands bare, and the
intake runs the hand-over's check.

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
  never sent to the game while a picture is broken, renewed or cleared when `refs` runs on the cured hand-over. A hole, a missing side
  or a floating piece is owed, never written off as `left` (a finding accepted in the kit's `seen.json`).
- A session that has ended with only pictures or readings missing is succeeded in the cloud; the drawing never moves to this machine.

## Its rooms drawn with the real pieces

A kit session has none of the game's pieces, so its own pictures are for itself and its reader; the gallery refuses them. Pictures for
people are drawn here, as soon as it has pushed a furnished space and its export:

    python -m tools.places.placing stills <city> <place> --kit <checkout with the export> --rooms A,B
    python -m tools.places.placing stills <city> <place> --hang A,B

The first places and draws the rooms with their real pieces and changes no place; open each still. The second puts those that are
right into the city's lane of the gallery.

## A fault goes back to the kit

- **Where it is said:** on the kit's pull request, with the model's name, its spot in kit metres, its cure and the session's next
  item, so that nobody is left idle. No picture of a game's piece goes there: that repository is public.
- **Whose it is.** Draw the kit's own model from the same stand first: what shows there too is the kit's, and what shows only on our side is
  the intake's or the street cut's (`place-kit-finish`).
- **What is looked for.** When the city stands in our world, one reader sitting with no brief (`place-system`, The 90 per cent bar)
  looks at its streets drawn at eye height (`tools.kits.shot`): at least one stand in each street, at each gate and at the foot of
  each stair and terrace. Such a fault looks like:
  - a face of one plain colour with no joints; one mark or bay repeated along a wall; courses that do not meet at a seam;
  - a pier or a post that ends in the air; a kerb that stops at nothing; stones that stand up through the paving, or a paving edge
    that ends in points;
  - a hole, looked for above all behind a cut-out sheet (fallen plaster, lattice, leaves), which hides nothing of the wall it lies on;
  - a door's leaf with its own house's wall in front of it, looked for from the step before each door.
- **The cure comes back** as a change of the city's own code, exported alone (`tools/changed.py` in the kit repository) and taken in by
  `place-kit-intake`, After the kit changes. A finding on a room's models holds nothing else up: the rooms' records, doors and homes stay, the
  outdoors goes on, and only the models whose names changed are taken again.

## A finding that is no fault

A check's finding that comes from the kit as it was built (a hatch named in camel case, a hostile band's sentry with no bed or
  patrol, a place with no source of its own) is settled once by a rule in the check that knows the kit's case, with its test, never
  accepted row by row.
