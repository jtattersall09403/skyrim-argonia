---
name: place-rooms
description: A place's interiors - the source's rooms carried with their door pairs and arrivals, a building's rooms added from one other source, a room made new from a kit when no held cell serves, inner and back doors, cuts and strips, locks, each household its own room (a different carried plan where many buildings share one, the rooms' use and furnishing per household, no two rooms near copies), a wall that is one plain colour faced, and the name each room's door shows. Use when the baseline's rooms are carried, when several buildings share one source interior, when a story needs a room the source lacks, when a room keeps too much or too little, when a wall reads as one colour, and when a room's name is wrong.
---

# Rooms

Step 5 of the place path ([place-system](../place-system/SKILL.md)). Stages: `add`, `names`. Every door of a room,
its leaf, frame, pair and arrival, is [place-doors](../place-doors/SKILL.md)'s.
Things are put in position as [place-look](../place-look/SKILL.md) (Placing a thing) says.

## Carried rooms

`draft wholesale <place_id> --offset <u> --rooms` (`place-site`) gives every laid source door its room: the copy of
the source cell, the pair of doors, the way out landing where the source landed it. A cell several houses share is
the one room behind its way out, and a house given a room of its own keeps its source leaf, re-pointed to the new
room (place-doors); a room's inner doors are the source room's own leaves in their own frames, Nordic or not, never
swapped or stripped, and only the pairs and arrivals are ours; a cell whose ways out all serve one building is copied whole
(`--whole <room,...>`). A copied room keeps the source's lights and its source navmesh (a cut copy's cut to its box, each triangle by
its centre) when that is one island reaching every arrival and every piece of furniture; else it is meshed
from what stands in it, with why: set a cut copy's furniture on the source's own walked floor, never in a dead end its maker left
unmeshed. Every room takes
the location of the ground its way out opens onto (a room reached only from another room, that room's), as Skyrim's
rooms do: the map, the save list and an arrival trigger read it. The `doors` check fails a room left with none, which
means no door from the ground leads to it.

Strip what the record does not want from a room: the door's `room.drop` `{source ref id: why}` (a container of
levelled treasure, a king's guards, traps), `room.strip` `{base editor id: why}` (every piece of a base), Nordic
pieces judged as outside (`place-site`). Part of a large cell is copied by a cut, `room.cut` `{"box": [x1, y1, x2,
y2]}` (`"less"`: boxes left out of it, for a wing standing in its corner; its walking mesh goes with it); close every opening the cut leaves with the kit's own door or wall piece.

Every load door carried into a room leads somewhere: it is paired with a room of ours, or, where the room beyond it is
not carried, it is its maker's own non-load twin of the same look (the shut leaf the maker ships beside the load one,
`ImpDoorExtHoleDoor01` for `ImpDoorExtHoleDoorLoad01`), so the room shows a shut door. A load door with no pair
fails the plugin's parity check, and `restoredoor` refuses to put a load leaf back on a door with no room beyond.

## A building's rooms from one other source

A building's rooms and its door pairs come from the source `place-adapt` (Whose use of a piece is followed) picks
for that building.

The building is placed by `place-adapt`. Its door row carries `room`: `copy_of` `<source_id>/<cell>`, `door` (the
cell's way out), `space` (our space id), `arrival` (in front of the door, on the walk it is reached by: `[x, y]` on the ground, `[x, y, z]` on a deck or a
ship), `drop`.
Where the door opens onto a porch, set the door `on` its building and the arrival at the porch's foot. Run
`python3 -m tools.places draft add <place_id>`: it copies the room, pairs the doors and removes every further way
out. A room's own inner door (a cellar off a hall) is kept by copying the cell whole.

## A room made new, or grown from a kit

Carry a room wherever a held cell serves the record as it is, or with a strip, a cut or its furnishing redone. Make
one new only when none does: a ruin, a cave run or a chamber the story needs whose plan no held cell has.

- **Made new**: the door row's `room` with `cut` `{"empty": true}` copies only the source cell's header (lighting
  template, sound, flags), none of its refs; `door` names the key of an added door row standing in the room
  (`space`, `pos`, `rot_z`, `base`, `arrival` [x, y, z] on its floor), and `draft add` pairs it with the outer door
  both ways. Every piece is laid by hand from the kit (`place-kit-rooms`).
- **Grown**: a cut copy keeping the source's entrance, extended by the kit's pieces (`place-kit-rooms`).

Either is then lit, named, furnished and looked at here like any other room; the build meshes its navmesh from the
pieces laid. A room added by hand (its `space.json` marked `added`, its `door_from` a row of the hand's, laid or still
to come) is no stage's to take out or rewrite. A room comes into what is built, or is changed there, by its own edit: `built edit <place> room:<Room>
--why "<what for>"` (`place-change`, Making the change into what is built); every other room stays as it is.

## A room inside another, a back door

- A room behind a door inside another (a strongroom off a hall) is a `draft.add` door standing in that room,
  `space` set, with `room` and an `arrival` [x, y, z] on the room's floor.
- A further way in is a pair of added doors: one in the room, one outside naming it in `pair`, each with `arrival`.
- Put every inner door on a wall whose floor the source's navmesh covers.
- A room below a floor (a cellar, a hideout under a cave) is entered as Skyrim enters one (`docs/design/blocks.md`, A
  room below a hatch): Black Marsh North's pair, a `FarmBTrapdoor02` lying on clear floor above, and inside a
  `FarmBTrapdoor01` standing on the room's floor where the ceiling stands 232 over it (find the spot by casting the
  floor and ceiling over the room), so its trapdoor is in reach from the ladder's foot; the two paired both ways,
  each `arrival` set by [place-doors](../place-doors/SKILL.md) (The arrival); no door stands in the room's wall (a carried room's
  way-in door and frame are taken out and the wall left whole). The studio may draw a trapdoor's mesh lying flat
  where the game stands it on edge: the door check reads each trapdoor we place by the game's own bounds, and fails
  one on edge or with its top under the floor at its spot.

## Who owns and locks a room

- Rooms are kept as Skyrim keeps its towns' (`docs/research/skyrim/routines-and-locks.md`), by the build from who
  lives and works in each: a home is owned by its household and private, its way-in door (the door out to the street, or
  for a room entered from inside another, as a home below a market's hatch, the door back to that room) locked on the inner side by
  the household's richest member (W1 and W2 Novice, W3 Apprentice, W4 Adept, W5 Expert); a shop is built as
  `place-npcs`, A service-giver, step by step, says; an inn, a spell-trader's hall and a room only guards live in are public
  and open, but a spell-trader who works in their own household's home keeps it a private home; every member or
  worker carries the room's key. A private home with people also gets a Lock List (its household) and its way-in
  doors owned by the household: a member's eat or home package unlocks the door when he arrives, and it locks again
  when the last one on the list leaves or goes to bed; entering then is trespass. Every lived-in home is locked so: a
  home with no lock is never opened by its list, and entering it is trespass at any hour.
  A public room has no list. A room nobody lives or works in is left as the source has it, a lock on it a lock only.
- A door's own lock is its row's `lock` ({level, key, flags}) and a room's own owner its space's `owner`: either one
  set by hand stands over the rule. A container's key keeper is a stock row (`place-stock`).

## Each household its own room

A carried room is the source's, made for the source's people; ours live there now, and the place's people source and its
record's `idea` say who they are. No two rooms of a place, and
no room and the source's own, are left near copies: `python -m tools.places interiors <place> alike [--with
<place> ...]` names every pair that holds nearly the same things on nearly the same spots: half or more of their
furnishing by base (0.5) and three tenths or more of the furniture on the same spots from the way in (0.3). Each
named pair is redone until it passes. Skyrim reuses one floor plan for up to about three buildings of a town and never their
furnishing (Windhelm's Argonian Assemblage, warehouse and Shatter-Shield office: one shell, at most a tenth of the
furniture on the same spots).

1. **The plan.** Every Argonian home takes its plan from the Argonian room kit
   (`newworld/sources/rooms/argonian-kit.json`): a held interior shell (King of the Murkmire's, Curse of Cipactli's
   and Argonian Lake House's mud huts, pods, round huts, houses and manor, each paired with the exterior it was made
   for), carried as one unit with the floor pieces and fixed stairs its source cell lays in it (its `with`), its floor
   height and walkable outline measured from the unit's real triangles, never its bounds; and one of the shell's
   layouts, laid inside that outline at that height, the kit's partitions, floors, stairs and door frames set on its
   64-unit grid to divide it (open; sleep and hearth; sleep, hearth and store or work).

   **No repeats.** No two buildings of a place take the same shell and layout, and one shell serves at most three
   buildings of a place, as Skyrim's towns reuse a plan; across a region a shell and layout is used again only turned
   or with another use of its rooms (step 2).

   **Fit.** Choose the shell that fits the building outside, its footprint and door side judged from the real meshes
   of both (`look at <building>`, `section`, `in <room> overview`); where the building's own source cell is one of the
   kit's shells it keeps it, with a layout of its own. The shell is carried by `draft add` with its door pair (above)
   as an empty copy of a cell built on it (`cut` `{"empty": true}`, its light and sound kept), and its layout's pieces
   laid by hand as rows of `draft.add` (`place-kit-rooms`, Lay the pieces by hand: on the grid, every opening a
   doorway a person walks through, `kit walk` one island). A building no shell fits is named to the lead as a made
   shell owed.

   **Other peoples.** A non-Argonian building (an Imperial fort, a Dunmer tower, a ship) takes a carried room of its
   own people.

   **Choosing.** Choose before furnishing, one home for each household by who lives there (trade, wealth, size) and
   the building outside, the reason written in the place's notes. Read every candidate's surfaces first: `python -m
   tools.places interiors <place> surfaces --plan <source_id>/<cell> ... [--planes]` gives each plan's share of stone
   and of plain glaze (the ceramic plaster, one flat colour) from its real triangles, and with `--planes` every glazed
   wall plane. A stone shell is no Argonian home (only the Xanmeer is stone); prefer the plan with no glaze. A
   glazed plan once carried is faced (Walls of one colour, below).

   **Rehousing.** `python -m tools.places rehouse <place> <space> <source_id>/<cell> --why "<why>"` carries the choice
   out (the room keeps its space, name and door; its household is put in the new room's beds; `--refit` takes an
   agent's own furnishing out with the old plan, never an owner's; a room added by hand is re-housed behind its door
   outside, once that door is laid; every other room's files and every row outside stay exactly as they were). A room
   a quest stands in keeps its plan.

   **Who fits.** Choose a home that sleeps the whole household (its beds, doubles for two, and floor for a mat); a
   household moves whole and only by `rehouse`: no stage moves who lives where, and the streets stage refuses a run
   that would. `rehouse` seats the room's doors again in the plan they now stand in, each at its maker's sitting, and
   names any door no maker's pair decides ([place-doors](../place-doors/SKILL.md)).

   **Shared shells.** Small houses share a few shells and differ by household, as Whiterun's do: the first room of a
   shell is made whole as a block (the shell, its layout, its light, its door pair and arrival, furnished, its checks
   clean, its new shape carded for the walk, `place-walk`, The loop), and what the empty shell is gets written in the
   place's notes; only then is it copied. Run `interiors <place> alike` after the third copy of a shell, not at the
   end.
2. **The use.** Within a kept plan, give each household its own use of the rooms from who lives there
   (`place-people`: trade, wealth band, household size, culture): which part sleeps, which cooks, which stores,
   which is the workplace. A smith's house keeps tongs and a quench by the hearth and sleeps in the back; a trader's
   holds her stock nearest the door; a large household sleeps three to a room on mats; a poor one cooks where it
   sleeps.
3. **The furnishing.** Then write what the room holds for that household and have it placed by code:
   `place-interiors`, Furnish a place.

The shell stays as carried: its walls, doors and arrivals, its floor (the navmesh rests on it) and every ref a
person, a quest or a promise names (a swapped piece keeps its id; a moved one is re-pointed). A room that cannot be made to fit its
household within its shell takes another carried room by step 1.

## Walls of one colour

No wall, floor or ceiling a player sees is one plain colour, and one plain board laid over every wall is one plain
colour too. The cheapest cure is the plan: chosen before carrying
(Each household its own room, above); a room that needs no facing is an hour's work, a faced one
two to three. A carried plan whose shell has glazed plaster (`interiors <place> surfaces --space <room> --planes`
lists every glazed wall plane: which way it faces, where it stands, its extent and area) has each field faced so
that no open glaze wider than a hand shows from anywhere a player stands, and faced as a builder frames a wall:

- **The frame.** A post at each corner and at each panel's end, and a horizontal rail along every join between
  rows of facing (Murkmire's cypress beams and platform pillars), the rows meeting or overlapping behind it so no
  seam of plaster shows above or below the rail. The rail and posts make a wall read as built and are where things
  hang.
- **Below the rail**, boards as a dado.
- **Above the rail**, by the household's trade, and no two walls of a room alike: woven reed and mat panels for a
  healer; hides and feather strings for a hide or feather trader; carved and half-finished boards, hides stretched to
  dry, tool racks and a woven mat for carvers; cloth and loom hangings for weavers; nets for a net loft; a wall left
  as reed or daub. A side room or alcove takes a facing other than its hall's. The plain board is used least where
  the eye lands first from the door.
- **Breaks.** Inside one wall, break a long run where the household would: shelves with bowls and jars, hung strings
  of fish, peppers and herbs, a net, a hide, a banner, each hung from a peg, the rail or a post.

A woven reed or mat facing shows the glaze through its weave, so it hangs over boards, never straight on the glaze.
Murkmire's plank walls are one flat face a few units off their origin: measure the face against the wall's plane,
so it stands in front of the glaze, never in it or behind it. Each facing piece stands upright 3 off the wall on its
glazed side.

**The door surround first.** A door is the first thing a player sees of a room, and the wall round it is boarded
before any other: boards on both sides up to the frame's outer edge, from the floor, and a board over the frame's
head, all behind the frame's face so the door still sits in its wall as it sat in the bare one, never across the
leaf. Where furniture stands too near a jamb for a board, a post (a platform pillar) closes the strip between the
frame and the furniture.

**Then every field, and every seam.** `interiors <place> surfaces --space <room> --open [--session]` lists every
patch of glaze still seen from straight on and from a slant: its side, where it stands, its extent and area, and
`door` on a patch in a door's surround. Cover each one: a field with boards; a seam between rows of facing, or a
strip at the floor or under a ceiling, with a thin board flat over it (a rail in front of a seam frames it, but the
seam still shows above and below the rail from a slant); a door's reveal with a frame. A facing piece never stands
inside furniture: set the board behind it 3 off the wall and move the furniture forward against the facing, or use
a post.

**Then the doors and the look.** `python -m tools.places.draft.doors <place>` reads every door again. A door it
now reads proud of its wall or sunk in it is judged against a facing piece near it (a board on the next wall can be
taken for the wall round the door): take the pieces near it out one at a time until the reading clears, and set
that one back or leave it out. A room is faced when `surfaces` lists no patch in a door's surround and none over 1.5 m2, and every door reads flush.

The draft check holds every room of ours to this: a patch of open glaze over 1.5 m2 fails it (a faced wall leaves
only edge patches under that), and so does any open glaze in a door's surround, however small. A glazed room
carried before it is faced is listed in the place's `glaze_owed.jsonl` with its open area, held there and never
worse, and its row goes the day it is faced; a room a player can see is never left owed once its facing is begun.

## Fitting the building outside

A room fits the building it is behind, judged early, once its shell is chosen and before anything is furnished:

- **Made of what the outside is made of.** A cracked-mud house opens on mud walls, a plank hall on planks, a reed
  hut on reed: the shell is chosen for its material as much as its plan, and a shell of another material is never
  carried behind a door. A furnished timber hall already carried behind a mud door is faced inside, wall by wall,
  with the mud facings (`ArgoniaOwn.esp:000A29`, `000A2A`: King of the Murkmire's plank wall panels in the towers'
  cracked mud, timber battens kept), swapped for its plank facings by `swap`; its posts, beams and vault stay timber,
  as the towers' trim rings are.
- **Windows agree.** Outside and room agree wall by wall: a window seen outside is a window in the room's matching
  wall, and a room with no window outside has none inside. How a window, and a room without one, is lit is
  `place-light`'s (A room's light).
- **The room's light** is chosen with its shell (`place-light`, A room's light).
- **Shape and size.** The room is the size the outside promises; its footprint follows the building's (a small square house never opens on a star of halls).
  Skyrim's rooms run 0.9 to 1.6 times their building's width (a farmhouse or inn 0.89 to 1.42, a city house up to
  2.26 in Riften; `docs/research/skyrim/interior-to-exterior-size.md`): a room more than 2.3 times its building's
  width, or with more storeys than the building shows, takes another plan; it is larger only where the building
  gives the room, as Markarth's rooms cut into the rock behind a facade: a house built into a bank or a cliff, a
  cellar under it, a hut whose stilts stand over a deck below. Compare the two from real meshes: `look <place> at
  <building>` and `section` outside, `in <room> overview` inside, the room's plan against the building's. A cave or a
  ruin under a mound is compared with the relief over it.
- **Floors.** A two-storey building has its upper room above the ground floor and its cellar below, joined by
  stairs or a ladder laid without a gap, never by a trapdoor where the source has a stair.
- **The door and the arrival.** The room's way in stands on the side of the room that matches the building's door
  outside; its arrivals both ways are [place-doors](../place-doors/SKILL.md)'s (The arrival). A room's north marker, where its source has one, turns its
  local map to match (the build carries it); a room added from another source or grown from a kit has one, turned
  so the map's north is the world's.
- **Doors.** Both ends of every pair, the street's leaf and the room's, follow [place-doors](../place-doors/SKILL.md):
  the room's own door in its own frame at its maker's sitting, re-pointed and never replaced.
- **Nothing of outside shows.** No piece of the exterior, the void or another cell shows from inside: through a gap
  beside a door, between wall planks, past a cut edge. Each such gap is closed with the shell's own piece.

A room that cannot be made to fit takes another carried room (Each household its own room, step 1).

## Cell settings

A room is a cell, and its cell carries settings the player feels at once:

- **Light.** The cell's lighting template, ambient, directional light, fog and sky ([place-light](../place-light/SKILL.md),
  A room's light).
- **Private or public.** A home or a shop is private (sleeping in its beds or staying after hours is a crime); an
  inn, a guard room or a temple is public: set by the build from who lives there (Who owns and locks a room, above), a
  space's own `public` standing over it.
- **Music.** A room plays its place's own piece, and a room copied from a dungeon cell plays the world's dungeon
  type. A hall-class room (the seat where the place's rulers or elders sit, as Skyrim gives its jarls' halls their own
  music) plays the place's hall music: its `space.json` says `"music": "hall"`, and the music itself is made at the
  draft by the skill `hall-music` (the promise list carries it while it is owed). A room whose use differs from its
  source cell's otherwise (a temple made from a dungeon, a dark cellar made from a house) says it the same way:
  `"music": "place"` or `"music": "dungeon"`.
- **Water.** Where one level fills a room (a flooded room, a grotto, a drowned cellar under a dry hall), it is the
  cell's own water, at the height of the water outside against its door. Any other water in a room (a basin above the
  floor, a second level) is a placed sheet (`place-kit-interiors`, Water in a basin). The room is marked as having
  water in both cases, by its `space.json`: `"water": {"height": <units in the room's frame>, "type": <water type>}`,
  the height below every floor where only sheets are wanted. Skyrim marks all 175 of its rooms with sheets
  (`docs/research/skyrim/water-measured.md`, B2). A room with no water says none;
  Skyrim's own type for wading depth is `Skyrim.esm:0CC7B4`, about 76 units (1.1 m) over the floor. The studio draws it.
  Falls, moving water, and the lip, basin or channel that fits them: `docs/research/skyrim/water-measured.md`, B1 to D.
- **How much.** A room holds what it needs and no more: nine in ten of Skyrim's interiors hold under about 1,000
  references (median about 230). `interiors <place> check` says `over_refs` above that; a great room over it is
  thinned or split into two cells at a door.

## Proving a room

A room is finished by its counts and the checks in code, with no still of each (`place-system`, The 90 per cent bar):
`look <place> in <room> probe --all` (an opening onto the void is closed with the kit's own piece), `interiors <place>
check --space <room>` (its `outside` lists a thing laid past the room's own walls and floors, in the void) and
`playwalk --rooms` (every room reached). A view is taken for the place's end sample (`place-interiors`, step 9) or for
one named fault, as `place-look`, Inside a room, takes it.

## Room names

The tools name each room (`docs/design/place-studio.md`, Room names): the promise kept in it, else its household's
head ("Ixtul-Bei's House"), else the source's name unless it is a builder's leftover. A room nothing names is your
call in `draft.room_names` `{space: {name, why}}`, named for what a player finds inside: the use in the room's row of
the programme (`place-design`, What each door gives), so a store is not named as a house. Run `draft names
<place_id>` after any change to who lives or works where.

The name a door out of a room shows is [place-doors](../place-doors/SKILL.md)'s (The pair, the arrival, the name,
the lock).

Enforced by the checks: every room named, no leftover name, no two alike (`draft check`); doors paired and rooms
reached (the build's `doors` check); a copy holds to the source room it keeps (`rooms`).
