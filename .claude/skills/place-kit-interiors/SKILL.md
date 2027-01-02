---
name: place-kit-interiors
description: Take a kit-built place's rooms into our world - each exported room written as a cell of ours with its header, its door paired with the street's, its fires, lamps, plants, built beds and reserved spots, checked for backs and reach, ready to furnish before or after the outside is in. Use when a kit's rooms are taken in, when the kit has changed one of them, when a kit room lacks its fire, light, bed or way in, or when a room is to be furnished before its city's outside is taken.
---

# A kit's rooms

Part of step 2a of the place path ([place-system](../place-system/SKILL.md)), after or beside the outside (`place-kit-intake`). What a room is
furnished with is `place-interiors`'; a room made from a modular kit of the game's is `place-kit-rooms`'.

## The order

1. Take the rooms in (below), then `kit_beds` where the kit built bunks into its rooms, then `clear-ways`.
2. The fires, lights and plants come with the rooms; the checks of The room is whole are run.
3. The rooms are furnished, the inn first: the plugin is refused while an inn has no bed to rent, which the innkeeper's service names as
   `room_bed` in `people.jsonl`. Until it stands, `build --keep-going` gives the walking mesh the people's spots need.
4. As soon as a room is furnished, `python -m tools.places.kit walk <place> <room>` says which beds and seats the room's ways in do not reach.
   For one it finds, `--why` gives the fewest laid things that shut the way (a table, rack or basket at a doorway or at the
   foot or head of a stair): move them along their wall or take them out, never a piece of the kit. `--join` writes the crossing
   into the place's `walk.jsonl` where a body passes a gap the walking mesh leaves open. A bed that neither frees is laid
   somewhere else in the room. Run it again until every bed and seat is reached. To see why one is shut, `kit gaps <place> <room>` gives
   each island of the mesh and what lies between it and the next, and `kit map <place> <space> x0,y0,x1,y1 z` draws the walls at a height.

## Take the rooms in

### A light kit

Its city (`docs/light-kit.md` in the kit repository) exports its rooms in one run of its own
`cities/<city>/interior/export.py`. Then, in seconds:

    python -m tools.places.kit_intake rooms <export> <place> --namespace <ns> --rooms <Room>... [--draft <ProjectDraft>] [--copy-of <header cell>]

It copies the models, makes each room's folder under the kit's `work/<City>/atlas/rooms/` from the exported models' own triangles
and solids, and writes the room's place files. `<export>` is `<out>/rooms` of the stage (`place-kit-intake`, 1).

- **The outside is in**: with `--draft`, every street door is written and paired both ways, a room's second and third doors too.
- **The outside is not in yet**: without it, the rooms are written with no street door, which is the exterior's model. Those place files
  stay on the furnishing lane's branch, since a `place.json` on main joins the place to every build; they reach main with the city's
  own intake.
- Each room's header cell and name are place.json `kit.rooms.heads` (`{<Room>: {copy_of, name}}`, `*` for the rest), else `--copy-of`
  (The header cell, below).

### The Blackwood kit

Its rooms are not in `ProjectDraft`: each is exported as a game folder from `work/<City>`, one or two at a time (one
export of a whole city holds the machine), `python src/roomset.py RoomBuild-<tag> --export $PWD/RoomDraft-<tag> --only
<Shell>...` (both folders new). Then

    python -m tools.places.kit_intake room <RoomDraft-<tag>/<Shell>> <place> <space> --door <our exterior door id>
        --name "<the room's name>" --copy-of <source_id>/<cell edid>

writes the room as an empty copy of the header cell (its lighting template, sound and flags; `cut: {empty: true}`), every kit
piece a row in the room's frame, and the room's door paired with the exterior door both ways, the arrival where the kit set it. The
exterior door is the one whose kit slot (`interactions.json` `slot`) the room's `room.json` names. A place's rooms are taken in by
one loop over `work/<City>/atlas/rooms/*/room.json`, each room's door found by its slot's kit id among the places' exterior rows.

### Both

**The header cell** is chosen by what the room is, from a Skyrim.esm cell whose editor id is read from the plugin first (a name that is
not there fails the plan; a flooded room says its `water` in `space.json`):

| The room | Header cell |
|---|---|
| an Imperial cellar, gaol or hold, or an old stone hall | `AbandonedPrison01` or `RiftenRatway01` |
| a home | `WhiterunAmrensHouse` |
| an inn | `WhiterunBanneredMare` |
| a shop or a smithy | the Whiterun one of its trade |
| a temple | `MarkarthTempleofDibella` or `SolitudeTempleoftheDivines` |
| a hall of rule | `WindhelmPalaceoftheKings` or `SolitudeCastleDour` |

**In place of an older kit's rooms**, each room's old rows go first (its `refs.jsonl` emptied), so its doors are paired with the new
leaves and nothing of the old shell stays; its people lose their beds until the furnishing has laid the new ones.

**A room the kit has changed.** A room taken in stays as it stands, and the kit's change to it is an edit:

1. `python -m tools.places.kit_intake rooms <export> <place> --namespace <ns> --rooms <Room>... --draft <ProjectDraft>`, the changed rooms alone. The export is
   read against the last one taken: a piece, light, fire or door the kit changed since is changed, what it left alone stays as it
   stands, and the furnishing, a door's lock, key and flags, and whatever was moved by hand stay. A piece the kit changed that we changed too is listed as a clash and ours
   stands; `--take <id>,...` gives the kit's for the ones you have looked at. Then `clear-ways`.
2. A changed model is proved against what stands on it before the game has it, in a folder of models beside the made ones (`ARGONIA_DERIVED=<folder>`,
   `kit_intake data`): the shelf solids we gave the old model are given to the new (`python -m tools.places.kit_baked spots <place>
   <points.json>`, then the kit's `goods_solids.py --at`). `kit_intake swap <folder>` then puts it in, with no update of the play machine between.
3. What a changed wall or bench now cuts is moved, with what lies on it, the least way clear: `placing walled <place> --ease --rooms <Room>`, then
   `placing borne <place> --settle`. Whoever furnished is told where a piece of the kit is new or moved, takes out what of ours the new piece replaces, and sees that a body still
   walks round it to every working spot (`python -m tools.places kit room <place> <Room> --at x,y,z` with each spot, in seconds): a new
   bench in a gallery's mouth shuts the end behind it. A thing of ours that must stand elsewhere is moved by itself (`thing <place> move`, `place-change`, One thing changed); the rest of the room stands.
4. `python -m tools.places built edit <place> --changed --why "<the kit's change>"` makes those rooms and their walking meshes, and it all lands the same hour, because the
   models are live from the swap on.

A door whose way was set by hand carries `"by": "hand"` in its `door`: its arrival is then left as set.

## Rooms before their reading

Furnishing never waits for a picture. `rooms` takes each room whose files, cost, collision and doors pass, and prints what stops one
that does not: a piece with no model, or over 6,000 triangles (40,000 for one the kit's `cost.json` marks `big`: a cave's walls, a
house), a standing point with nothing solid under it, a door the outside has no leaf for. Leave out a room with a fault that would stop
a player (a stair through a vault) until the kit's session has cured it. A room with any picture unread, broken or basic and uncured is
marked by the run in its `space.json`, `kit.provisional`, with the kit's commit and the reading. Then:

1. Send whoever furnishes the landed commit; they author and place at once.
2. Put what the reader found on the kit's pull request, room by room, in the reader's words. A reading is never changed or marked
   cured by us. A mark that is real, small and stays is the lead's to rule: he is sent the picture, and his ruling is the row's
   `left` in the kit's `seen.json`.
3. A provisional room is not counted as at 90. `python -m tools.places.kit_provisional <place>` lists those left.
4. When the session has cured or read a room, take its change in, that room alone (A room the kit has changed), which
   renews or clears its mark.

An update of the play machine takes a provisional room and says its open pictures first. It stops only for a fault that strands
or drops a player, which the place's agent marks (`place-kit-intake`, A fault that strands a player).

## The room is whole

A room is ready to furnish when it offers what [rooms made to be furnished](../../../docs/design/rooms-for-furnishing.md) lists: its
free walls and clear floor by use, every fixed fitting built in, nothing loose standing in it, and in `room.json` its arrival, checks,
routes, views, reserves, `uses`, `built`, `fires` and `plants`. Its `refs` are in metres with every `yaw` counter-clockwise, and it says `"ref_frame": "metres-ccw"`; the
outside's rows are in game units and turn clockwise. A room that mixes the two goes back. A room that lacks one goes back to the kit agents before it is furnished.

**Backs.** `~/.argonia/bin/heavy python -m tools.places.kit_backs <place> --rooms [Room1,Room2]` looks at each room from every half
metre of its floor a person can reach, and lists each model of a kit that shows its back there: the shell, and every made piece of
furniture whoever placed it. The game does not draw a back, so a listed table has no top. Run it when the rooms are taken in and again when they are
furnished; a listed model goes back to its kit (`place-kit-session`, A fault goes back to the kit).

**Fires.** The kit models each hearth, fire bowl and forge with its bed bare, and each candle and lamp with no flame, and says in one row where it burns
(`docs/fire-kit.md` in the kit repository: `fires.json` for the outside, `fires` in a `room.json`). `refs`, `room` and `rooms` turn each row into
Skyrim's own flame for that kind of fire, sized to the bed, and Skyrim's light for it; the flame brings its crackle, so no sound is
placed. A row the kit changes, or one we correct, is laid by itself, in the rooms you say, and then built by the place's edit:

    python -m tools.places.kit_fires <place> [--draft <the kit's draft folder>] [--rooms A,B] --write

(the outside's fires only with `--draft`). Before a kit's fires are taken in, read each row's kind and `width` against the cases Skyrim has a flame for, in metres:

| `kind` | least bed | widest bed |
|---|---|---|
| hearth | 0.56 | 2.34 |
| brazier | 0.59 | 1.57 |
| cook | 0.56 | 1.78 |
| forge | 0.59 | 1.57 |
| coals | 0.56 | 1.86 |

A hearth under 0.85 m is too small for logs and takes the cook fire's flame by itself. A fire with something low
over it (a boiling pan, a griddle) says in `over` how many metres of air it has, and burns as coals where the flame would stand up
through it. A candle, a lantern, a torch, a smoke and a shut oven have no bed. A row outside the table stops the intake. Then either Skyrim has a flame for it, and the case joins `KINDS`
in `tools/places/kit_fires.py`, this table and `test_places_kit_fires.py` in one change, or it has none and the row goes back to the
kit agents: no flame is picked by hand for it. A kit city with fixtures and no `fires` goes back the same way. The studio draws a stand-in
for each flame; the game draws the real one.

**Lights.** The kit's `lights` in `room.json` (daylight at a window, a lamp) go in with the room, round the fires' own.
`python -m tools.places.kit_lights <place>` prints each room's count, and with `--write` places them as Skyrim's own lights of a
Solitude or Whiterun house, never more than six reaching a spot. It says which rooms have no light at all: none when a place is handed on. A light
the furnishing already set where the kit's would stand counts as the kit's.

**Reserved spots.** The kit's `reserves` (a bed, a chest, a seat, a sentry's or a follower's spot, a cell's gate) are its spots for
things of ours; they make nothing by themselves. `python -m tools.places.kit_intake spots <room dir>` lists a room's spots, read
only: each role, where the thing's underside stands (never its origin): `position` for a thing on the floor, and `position` plus `extent[2]` for
goods on a built top, with `head` metres free over them; its turn and its
extent. Each is filled from what is authored for its room, placed by code: by `place-interiors` (beds, chests, seats), `place-stock` (what
is in them), `place-light` and `place-story`.
A spot of kind `thing` in the city's `spots.json` (a smith's workbench and smelter, a strongbox, an offering) is ground left free,
outdoors or in, for one thing the kit did not model: each gets its row in the first draft, a station by `place-grounds`
(Stations), any other by the skill that owns that kind of thing.

**Doors.** The kit's leaves stand as it set them (`place-doors`, rule 3). A leaf whose slot says `.gate-` (a cell, a
store's cage) is hung by `room` and `rooms`, shut under an Adept lock. Inside, a room wears the leaf its kit made for that side: a street
leaf's back is left out, and its opening may be wider. A leaf wholly inside a room, with no partner and no slot of the outside's, is
hung as a plain door of that room. The way in front of each is `place-kit-intake`'s (Placements, `clear-ways`).

**Beds and seats the kit modelled** are taken in as furniture, never as statics: nobody can lie or sit on a static.

- A piece of its own: its row (`kits/core/furnish/made/<city>.json` in the kit) says `enter`, and `lie` or `sit`.
  `tools/places/ware/use.py` `use_of(row)` gives the held record it is copied from and the marker, whose heading looks to a sleeper's
  feet and the way a sitter faces; `tools/places/ware/build.py` `seated` writes the marker into the model. A row without `lie` or
  `sit`, or a model without a solid of its own, goes back to the kit agents.
- A bunk built into a room's own model: say each such model in place.json `kit.built_beds` (`form`, `lie` and `enter`, read from its triangles) and run
  `python -m tools.places.kit_beds <place>` after the rooms are taken in. It gives the model its place to lie down, makes its rows
  furniture and leaves every room's rows in the canonical text.

**Water in a basin** (a cistern, a well, a pool) is a round water disc of ours where a circle fits the basin. One no circle fits
is filled with a sheet of its own: the kit's outline of it (`water.json`), in units about a spot that sees the whole of it, is one
row of `newworld/sources/own/water_sheets.json`; `python -m tools.newart.still build` makes its model and `own_bases` its record,
and one ref stands at that spot and the water's height. A pool that lies below all its room's dry floor is the cell's own water
(`water` in its `space.json`).

## Tested on

`python3 -m pytest tools/tests/test_places_kit_fires.py tools/tests/test_kit_lights.py tools/tests/test_kit_provisional.py
tools/tests/test_kit_intake.py`, then the place's edit and `draft check` (`place-check`).
