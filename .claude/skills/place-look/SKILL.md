---
name: place-look
description: The drafter's eyes and hands in the studio's own 3D scene, outside and inside a room - probe for faults, section, at, orbit, walk and overview to judge, move, turn, sink, delete, duplicate, lay steps and set a piece flush into a wall, post or roof in a scratch session, compare fixes and commit the session into the place files as the agent's draft edits; and the hand-over look every place passes before the owner sees it. Use for any floating, buried or missing piece, any piece or structure to move, and before handing a place over.
---

# Look, probe and act

The inner loop of every step of the place path ([place-system](../place-system/SKILL.md)), and its hand-over look. The
tool is `python -m tools.places look <place> <verb> [args]`; its contract is `docs/design/agent-view.md`.

## Which verb

- **Measure for truth, look for judgement.** Whether a piece is held up, buried or floating is a number: `probe`.
  Whether a place reads well, a street is open or a group of huts looks right is a picture. A measure is in game
  units and is written down with its metres ([place-system](../place-system/SKILL.md), The working method).
- **Name what to look at; the tool places the camera**: a structure (`b04`), a piece id or its last characters, a
  door by its room, a person, a quest spot id, a unit (`house.SeekhatEldersHut`, `dock.03`), or `x,y`.
- **A source place by itself**: `look --source <source_id> <verb> [--ring <m>] [--centre x,y]` (overview, at, `in <room>` for any of its interiors,
  section, units), for choosing a source and its ground (`place-plan`, `place-site`); `look --source stop` ends its
  daemon.
- **Any spot of the world**: `look --world x,y <verb> [--radius m] [--refs <dir>]` (the world file's ground there,
  with the world stages' rows not yet in it, roads and road-kit, and the road-kit's ground patches); read-only.

## Reading a capture

Every view answers, per image, what it shows: `subject_seen` (the share of the subject's own pixels visible and in
the frame), `subject_fills` (its share of the frame), `occluders` (the three biggest things over the rest). `at` frames by those numbers by itself (other sides,
further, higher, the canopy cut); no failed stand is struck through or boxed on it: look at the picture and decide
by eye whether it shows its subject well enough to judge, say so in a line, and take another angle only when by your
own eye it does not. A camera fault is never a fault of the place. A room is drawn in its cell's own
ambient and lights as the game mixes them (no shadows, no flicker), its walls with their relief, lit fires with a
simple flame and glazes with a sheen; a still shows each light's effect, never its mark (`--helpers` shows the
marks). Outside, the view is lit by day. How light or dark a room or a thing in it is gets judged in the game, never
from a studio still: the game draws rooms lighter than the studio does, so a still decides nothing about brightness,
and a doubt about it becomes a walk row with its stand. When something looks impossible, suspect the viewer first: read the
view's `census` and `drew`, and run `look truth`; run `look truth` whenever the look tool or the studio's drawing
code changes.

| Need | Verb |
|---|---|
| Every fault in the place | `probe --all` (floats, missing base, unresolved model, walkway end with nothing under it, door with no ground) |
| One piece's feet, rest and neighbours | `probe <thing>`; its `crosses` lists every crossing its real triangles are part of, either way round (it laid through a lit candle and its holder, or a jug laid through it): the same crossings `in <room> probe --all` lists with that piece for every piece of ours |
| Every leg of every structure on the ground, every door's sill clear of it | `python -m tools.places footing <place>` (the seating measure, `place-site`) |
| Where each stair, bridge and walkway end meets its deck or the ground | `python -m tools.places units <place> --joints`, then a `section` through each end it names |
| Heights at a glance; proof a piece is seated | `section <thing> --axis` or `section <x1,y1> <x2,y2>` |
| Judge a structure from every side at once | `survey <place> [<structure or unit> ...]`, `survey <place> --changed`, `survey <place> --all` (every unit in one call); a sheet that runs past its time budget fails the tiles it did not reach, said so: the sheet is the index; read each tile in `survey/<structure>/tiles/` (1280x960, listed with its score in `table.txt`) for detail |
| One more look at a structure | `at <thing> [--from n..nw] [--eye\|--high\|--top]` (1920x1440; `--grid` adds the ground grid, off by default); by water the eye stands no lower than a swimmer's, over the surface, so piles or a boat on bare sand in a still mean the ground there is dry (its height against the water: `probe <x,y>`), unless `--stand x,y,z` put the eye lower itself, `orbit <thing>` (each panel its own file); `at <thing> --stand x,y[,z]` when the automatic camera lands in a roof: the eye over the deck under x,y, or at z when given (with `--eye`, z is the floor and the eye stands over it); a stand x,y inside a mesh (a stall, a crown, a shrub) or over nothing is moved to the nearest stand with the thing in view (as `stand` reads it), and the caption and the answer's `moved_stand` (from, to, why) say so; `--stand-report` refuses instead and names the free stand |
| A thing as a player walking the street sees it | `at <thing> --street D`: the stand on a path's centre line D metres from the thing, walked along the place's paths from its door (never straight through a field), eye at walking height, looking at it; of the streets at that distance, the one with the thing most in front of its door; the answer's `street` names the path, the metres walked and the other streets. `at <a> <b> ... --street D --sheet`: one contact sheet, each tile labelled with its thing and distance; a thing with no stand is listed under `missed` |
| Signs, trades and colours as by day | any verb with `--noon`: the stills outside lit at midday by the place's own weather (its day colours, the sun near overhead), not a flat fill; a room keeps its own light |
| The place's people where their day puts them | any verb with `--people`: each person a named stand-in at the stop their routine gives them; `--hour H` (0 to 24) draws them at H, else at nine |
| Where a person can stand to see a thing | `stand --for <ref id, unit, thing or x,y[,z]> [--from x,y[,z]]`: a point a person can walk to (the built walking mesh, any island, else the ground or a deck), stood off far enough to fit the thing in the frame (a building from 10 m at least, on its door's side; else on `--from`'s side), with the most of it in view by the real triangles (lines to points over its surface, met by the thing before any trunk, tree, deck or wall); printed as position, heading, pitch (up positive: a fire on a rock, a deck's underside) and the share in view, ready for the game walk's spots |
| The numbers of every house, deck, door, tree and loose piece | `measure` |
| See what stands under trees | any view with `--no-canopy` (from high or above it is cut by itself when the canopy hides most of the subject; the subject itself, a Hist looked at, keeps its crown, and a sap pool is never cut) |
| Is the way open | `walk <from> <to>` |
| A way in judged station by station | `strip <way id \| path id \| x,y[,z] x,y[,z] ...> [--stations 300,150,60,20,0] [--no-inside] [--no-grass]`: eye-height stills at each station out from the threshold (the line's end, or the way's in `approaches.json`), the threshold and the first view inside, each looking 40 m on along the way, with the grass the land grows and a legend of what is not drawn (light, weather, people); points with a height stand on that surface (a bridge's deck, from a navmesh); one sheet to read against the way's storyboard |
| A street or lane judged end to end | `along <path id or name \| x,y x,y ...> [--n 3]`: standing on it at eye height looking along it; a stop under a crown steps a pace on or back, then lowers the eye |
| The built town in a forest | any view with `--no-plants` (trees, plants and ground cover left out, as the studio's hide-plants switch); the hand-over looks with plants on, by day |
| A town's plan from above | `python -m tools.places planview <place> [--working]` (footprints, walks by level, porch fronts, ways in, squares) |
| How a player meets the place, walking it | `playwalk` (the tour), `playwalk <from> <to>`, `playwalk --rooms`; after every change to a stair, bridge, door or street, `playwalk` across it |
| Several rooms' views or stands at once, on one sheet | `stills` (Many stills and one sheet, below) |
| Where to look next | `overview` |
| What is at a pixel | `pick <png> <px> <py>`: what is drawn there, then what lies behind it |
| A piece drawn black or plain | `look materials [<place>]`: every placed piece's shapes as the scene draws them (glass, effects, glow and alternate textures as the game does); each that would draw black or plain is listed with its cause (model unread, texture not held, no texture, a near-black opaque diffuse, an alternate texture not held, which keeps the model's own, a skinned shape drawn in its bind pose rather than hung by its bones as the game rests it: its lean in a still is not the game's); a texture on the wrong shape of a carried piece is a moved swap: `place-site` (Lay the baseline, step 6) |
| A thing the game draws that a still shows as nothing | `look undrawn [<place> ...]` (every drafted place by default): each base whose model holds shapes the game draws while the studio draws nothing (a model not read, a thing named like a marker taken for one), with its refs; a view whose subject holds one says so in its answer (`undrawn`, `warning`): judge that piece in the game, never from the still |
| What the game never draws (markers, collision boxes, triggers) | any view with `--helpers`, each labelled |
| Why a door or deck is cut off; where the built mesh breaks | `probe --mesh [<a> <b>]`; any view with `--mesh` (doors and street points judged by the build check's own rule) |
| Anything inside a room | `in <room> <verb> ...` (below) |

## The cold look

Before a picture is judged against its brief, it is read as a stranger would read it, with the brief put away.
Say in words what is in the picture, thing by thing and surface by surface, as if describing it to someone who
cannot see it; only then ask whether it is what was wanted. A room can hold everything its brief asked for and
still be plainly wrong.

**Read it tile by tile.** A fault hides at whole-picture size: a basin on a chair seat, a plank through a barrel
and a dish floating in an oven's mouth were all in one still that had been read whole and passed. Cut every still
that is judged, from the studio or from the game, into six enlarged tiles (a 3 by 2 grid, 40 px of overlap,
enlarged three times, `python -m tools.places look tiles <image>`) and read each tile on its own. For each tile write the list of every thing in it, and for
each thing what it rests on and whether a person would have put it there. A thing on a seat, on the floor of a
walkway, in the air, through another thing, or twice over is a fault until it is proven otherwise. The lists go
with the stills at hand-over; a room or a view without them is not handed over. A room is read from at least three
views: from its door, from the opposite corner, and close on its hearth, counter or other centre. A thing with depth
that is judged is seen from at least two directions about 90 degrees apart (and once from low or above where height
matters) before it is called a fault or called fine.

Ask of every thing and every surface in view:
- **Would it be here?** An outdoor campfire of logs and field stones does not burn on a timber floor; a house has
  a hearth built for it. A market stall does not stand in a bedroom. A thing made for outdoors, for another
  culture, for another trade or for a ruin is named.
- **What holds it up, and what does it stand on?** A pot hangs from a hook on a beam or a spit over the fire; a
  lantern from a bracket; a shelf from a wall. Nothing hangs from the air, and nothing rests a hand's width above
  or inside its surface.
- **What is it made of?** Each wall, floor and roof reads as a material with its own grain (boards, timber,
  cracked mud, wattle, reed, root). An open field of one plain colour, of any colour, is a fault of the room even
  where the game draws it so (glazed or painted plaster panels): take a plan without such panels, or face each
  panel as a builder of the town would (plank walling, woven reed or mat panels, hides, nets, shelves, hangings),
  varied from room to room. `look materials` names what a surface is.
- **Is it whole and in use?** A fire that is meant to burn is lit and lights the room; a fire ring that is "off"
  is a dead prop. A bed has its bedding, a table its settings, a counter its goods.
- **Is the scale right** against the 1.8 m figure: doors, tables, seats, the room itself.
- **Where does the light come from?** Every glow has a fixture; every fixture glows.
- **What is left over from the source** that tells another story, and what is missing that any such room has.
- **What would the owner say in the first three seconds?** Write that sentence. If it is a complaint, the room is
  not done.

The same look is how Bethesda's own room of the kind is read: open a vanilla room of the same use (an inn's
common room, a smith's shop, a temple) and say how it solves the same thing (the fire pit sunk in a stone-edged
bed in the floor, the pot on an iron arm), then do the same with the pieces held.

A second pair of eyes that has not seen the brief finds what the maker cannot: before a room or a view is handed
over, the work's one sitting (`place-system`, The 90 per cent bar) is run: a `reader` agent, or the `inspector` of The
hand-over look, is given only the stills and asked what is odd, wrong or unfinished in each, as a player.
Its list is answered item by item: cured where the bar cures it, written "left at 90", or shown to be the viewer and
not the place.

After the cold look, the [reviewer's sheet](../../../docs/design/reviewers-sheet.md) is read over the same stills:
its questions are what Project Tamriel's reviewers and Bethesda's own rooms and towns teach to look for. Its first
table says what a still cannot show (fire, glows drawn as bulbs, light, the backdrop past an open side, people) and
how to tell the viewer from a real fault in one step; a question marked for the game goes on the walk sheet.

## Placing a thing

A room's furnishing and dressing is laid out whole, never thing by thing: `place-interiors`, step 6 (`python -m
tools.places layout`: each thing by a relation to a wall, a corner or another thing, makers' whole arrangements from
`furniture_kit`, the room judged at once, applied as one stroke with `op`). An outdoor space is filled the same way,
from the place's one outdoor list (`place-grounds`, Placing). The verbs below are the hand's way to
mend or add a single thing outside a layout (a maker's piece in a carried room, a sign, a plant, a story thing, a
thing outdoors): the hand says what and roughly where, and the verb finds the free pose from the real triangles of
everything there and writes that, or writes nothing. A pose is never typed and then tested, and never forced.

1. **Say what and roughly where.** Look at the room's sheet or the outdoor `at` view, then give the verb the thing and
   where it belongs, built things first:
   - a spot its maker authored: `in <room> spots` lists them, a kit room's reserves by role (`place-kit-intake`)
     or, in a carried room, each piece its maker stood (a bed, a table, a shelf, a chest, a seat) with what the maker
     set on it; with no other where given, the verb tries the spots of the thing's own role first, nearest the
     point; `--spot x,y,z,yaw` names one (its underside and turn). A role with no authored spot in the room (a
     table, a cupboard, a chest in a kit home that reserves only the bed) gets spots learnt from where makers stand
     that role in rooms of this kind ([where makers stand pieces](../../../docs/design/where-makers-stand-pieces.md):
     against a wall, its distance from the hearth, a door, a bed for a chest, a table for a seat), best first;
     `in <room> spots <base>` shows them, and the finder still tests each clear;
   - a wall: `--wall` (spots along the room's walls, the long side to the wall), starting from the point given;
   - a surface: `--within <the table, shelf or chest's id>` (spots on its real upward faces: the top, each shelf
     board, a lid, a sill; the board nearest the point's height first);
   - otherwise the floor, or outdoors the ground, near the point given.
   Decide case by case whether more than one held piece would serve (chests of two sizes, a lockbox; the piece index
   gives held pieces of that use and culture): if so, `in <room> fits <base> <base> ... --near x,y [--wall | --within
   <id> | --spot x,y,z,yaw]` gives, for each, the pose the finder would write, how far from the point and its size,
   or why none fits; place the one that suits the spot. It writes nothing.
   A wall or post thing is set by `flush`, a hung thing from its limb or beam (`place-light`, `place-signs`). These
   verbs mend a maker's piece in a carried place and a thing that stands alone; a room's or a space's furnishing and
   dressing is authored and placed by code in one run (`place-interiors`, step 6).
2. **The verb finds the pose (tools/places/finder.py).** `place`, `move`, `turn`, `tilt`, `roll`, `scale`,
   `duplicate` and `swap` write the first pose nearest the hand's point (the kit's spot first) at which, in a room:
   - settle seats it on the real surface under it without pushing it sideways (onto the floor unless `--within`
     names a surface: a thing is never lifted onto a bench it cuts);
   - the rooms rule's one judge (`rooms_rest.judge`, the same the lane check runs) adds no finding: it floats on
     nothing; it cuts into nothing deeper than contact, the kit's own shell (its hearth kerbs, benches, posts and
     steps) and every other piece included, whatever their names; a bed, bedroll, chair or bench can be used (its
     sleeping room clear, a way in its markers allow with standing room no door leaf sweeps, floor under its whole
     footprint); a chest's lid has room to swing and a long side has standing room to open it from; and nothing of
     ours stands at a stair's head or foot, a doorway or an arrival.
   Outdoors its seat rule sets its height on the ground or deck (`place-site`, `--above`, `--on`) and the spot is the
   nearest where it cuts no hard neighbour (a wall, a post, a tree, a stall) deeper than contact.
   The search walks out from the point in rings 16 units apart, each spot in each quarter turn from the turn given.
   The answer's `_seated` says where it was put and by what; none is refused with how many spots were tried and why
   they failed: choose another base or spot. `--force` changes nothing of this. Look at the result at eye height
   (`in <room> at <id> --eye`) before the next stroke.
3. **What stands on a thing goes with it.** A thing rests on another only when that one bears it from beneath (its
   underside on the other's upward faces); a wall thing belongs to the wall, never to a piece it touches
   below it, and settle never pushes a piece out of what rests on it. A `move` or `sink` carries what rests on the
   thing and its light, and its answer lists `carried` and `left`: read both before the next stroke; a
   `swap` puts the new mesh's underside where the old one's was, keeps what rides on it at its height and lists what
   the new mesh cuts into; a world run that moves the ground under a place sets what stood on a moved world thing
   down again (`place-change`, after a world run). A thing whose support you delete or move by `--piece` is moved or
   deleted with it in the same stroke.
4. **How a thing is held.**
   - A thing is held as its kind is: a standing piece on a surface; a hung piece (made to hang, its hook or ring at
     its top, its body fixed) from a rope, hook or beam, its hook meeting the rope's or beam's end; a moveable static
     with a loose body (a torchbug jar, a woven disc) only ever on a surface, since the game drops a hung one at cell
     load (`draft check`, falls). A swapped-in piece is held as the original was (`probe <piece>` first) and set to
     its maker's scale (`scale <piece> 1` unless its maker places it otherwise).
   - Nothing stands on its rim or through a wall: a disc, shield or dish stands against something or lies flat; a
     trough, rack or stack stands against a wall, never in it; on a deck or tier a thing stands on the paving
     (`place` with z on the walking surface), never `--above 0`, which seats it on the ground under the deck.
   - Loose things by relation, never by coordinates: each against, on or under what it belongs to, seen at eye
     level. In a heap each piece has its own turn, some leaning on or laid over another (`place --within
     <the one under it>`); never a row at even spacing with one turn, a mirrored pair either side of a way, a grid,
     or one thing alone on open ground or in a way (`interiors check` lists things alone and ruled rows).
   - A thing of several models (a ship's hull, masts and rigging; a weir's fences, walk and what lies on it) is one
     unit: each piece resting on another placed `--within` it, every piece given one `unit` (a `ref.move` of its
     `unit` through `look <place> op`), so it moves as one in the session and the studio.
   - A building moved or rescaled whole: what is hung on its walls is hung again by `signhang` on it as it now
     stands (`place-signs`).
5. **The check is the same standard.** The lane check judges every thing of ours by its triangles: `rooms` in each
   room a change touched (on a real surface, cut into nothing) and `seat` outdoors (at the height its seat rule
   gives on the ground or deck under it); `probe` and `interiors check` show the same numbers while you work.


### A run along a seam

`look <place> edge <structure> --side n|e|s|w --palette <groups or form keys> --every <m> --why "<why>"` (or
`--from x,y --to x,y` for a stretch between two points) lays one run of dressing along one stretch of the structure's
seam: the line the `seams` tool walks, where the mesh's triangles come out of the land. A piece goes every `--every`
metres (never under 1 m), half a metre out from the seam (a wide plant that cuts there is stepped out to a metre,
the seams check's reach), the bases drawn from the palette in a seeded shuffled order
(`--seed k` for another), turned and sized at random. A point with dressing within a metre is skipped, doors and walks
are left clear, and each piece is laid on the ground and cleared from the triangles above the land (its roots in a
kit piece's buried skirt cut nothing); one that cuts a neighbour above the land is tried as the next base, then
refused with the neighbour and its distance. The answer lists what it laid, what was already
dressed and what it refused. Palette groups: `grass`, `fern`, `stone`, `rubble`. The rock piles in `stone` stand on a grassy plate: use that group where the ground is grass, and `rubble` with `fern` on mud, paving or sand. One stretch a call, never a place,
and never `place` looped by a script.

### Laying a thing on a surface

**Lay each thing as it rests under gravity.** A fish, a blade, a tool or a feather lies on its side, its thinnest
axis upright; a jar, a bottle or a bundle stands on a face of its own shape that holds its centre over what it
stands on, never on a point, an edge or its fins. Choose the face from the mesh, never its bounds:
`python -m tools.places.rest <place> [--space <room>]` names every laid thing that does not rest so, and the draft
check fails it. A thing set as it is used (a rope, a stake, a woven panel, a book on a shelf) is not laid. Turn a
thing only to set it as the thing rests, never to make the studio's drawing of it look right: where a model's own
bounds (OBND, in the catalogue) and its drawn box disagree by a turn, the drawing is at fault; report it to the
process lane and leave the row as the thing rests in the game.
**Put it on the surface by the finder, level by level.** A room is placed down one hierarchy, each level found on
the real faces of the level above and clear of what is already there: the room's parts; the large pieces of a part;
the surfaces of a piece (its top, each shelf board, a lid, a sill, a mantel); the groups on a surface; the things in a
group. `look place <base> <x,y,z> --within <the piece or thing it rests on>` puts it on that piece's real upward
faces nearest the point (a plate's top for its food, a board for a pot); `--beside <a thing of the group>` puts it on
the surface that thing rests on, touching it first and walking out. A group is laid as the makers of Skyrim's rooms
lay one, measured over 589 interiors ([how makers group small things](../../../docs/design/how-makers-group-small-things.md)),
never to a template:
- a place setting is sparse and mixed: about two things by a plate; cooked food on the plate (one or two, within
  about 6 of its middle, turned freely) on about a quarter of plates; a cup about 29 from the plate on any side; a
  jug or bowl about 33; a knife or fork, on fewer than one plate in fourteen, about 23 away at any turn; spare plates
  stacked about 4 up per plate, about 1 off its axis, a third turned;
- a shelf run is about four things to a board, packed: neighbours touching or nearly (a gap of 15 or more on one
  pair in ten), on the board's middle front to back within about 12, half squared to the shelf and the rest turned;
- a stack nests: bowls about 5 up per bowl, plates about 4; a food heap lies loose, about 6 off its axis and turned;
  baskets and sacks stand side by side on the floor, almost never stacked.
`at <surface> --top` shows what stands there before choosing the point. On a sloped or uneven top, `tilt` and `roll`
in small steps (a degree, then a tenth), each judged by the verb, until it
rests flat; then `at <thing> --eye` from close by on two sides: the thing's lower edge meets the surface's edge,
with no light under it and nothing of it hidden in the surface. Turn it about the vertical last, freely. Practise
on round and square things before bones and skulls, which need the turn first and all three axes.


### Settling a room

A thing the placing verbs put is seated already. `python -m tools.places interiors <place> settle --space <room>
[--ids <id> ...]` is for rows written another way (a carried room, the owner's studio edits, rows from before the
finder): each drops (or comes up out of a sink) onto the surface truly under it and moves the least way out of a wall
or a neighbour, its heading kept, never off its surface; the rooms rule decides, and a piece it cannot clear is listed
with what it still cuts and is placed again by the verbs. Only a surface meant to bear a piece holds it: the floor
bears anything; a table, shelf, counter, desk, cupboard, chest, crate, barrel or bench bears small things on it; an
open basket, bowl, tub, trough or nest bears small things in it, never furniture. It leaves alone the room's shell,
walls, frames, beams and doors, a wall thing by its base's record (`settle.on_wall`), a pot over its fire, a lantern
or rope with no surface under its foot, an accepted fault (`draft.accepted_faults`) and a row the owner placed. Its
moves are one stroke in the look session (`look undo`, `look commit`); `--dry` only reports, `--commit "<why>"`
writes it as your draft edit.

## Working a fault

1. `overview`, `probe --all` and `measure`; the measure table's flags are the fault list to start from. A probe
   fault seen to be the source's own arrangement and reading as built (posts on roots, a span's end on a deck) is
   accepted in `place.json` `draft.accepted_faults` `[{id, fault, why}]`: listed apart.
2. For each fault a `section` through it; `pick` anything in the image the probe did not name. A fault seen in a
   game still is found from the still's own stand: `at <x,y,z> --stand <the still's pos, eye 120 up> --plain`, then
   `pick` at the fault's pixel; the answer's `ground` is the world point to cure, never a point guessed from the
   still.
3. `snapshot <name>`; act with a hand and its `--view`: `move <thing> dx dy dz`, `turn <thing> deg`, `tilt <piece> deg` (about its own across axis, front end down) and `roll <piece> deg` (about its own length), `sink <thing>
   [units | --until-feet-buried [--depth 8] [--force]]` (the mesh's feet go that deep; over 200 is refused without --force), `delete <thing> [<thing> ...]` (every thing named goes in one stroke, or none if one names nothing), `duplicate <thing> [dx dy] --why "<why>"`, `swap <piece> <base> [--same] --why "<why>"` (the piece's model changed for another held base, keeping its id, pose, owner and seat, its new mesh's underside where the old one's was; the session's views draw it as its new model at once, so swap, look and decide in one sitting and commit only what you keep; the answer lists what the new mesh cuts into: `place-adapt`, the swap pass), `place <base> <x,y[,z]> [--rot deg] [--above dz [--on surface|ground]] [--radius r] [--within <id>] --why "<why>"` (one piece of any base, of its own kind; a marker or furniture `--above` sits on the walked surface of a deck or platform over the ground there, `--on ground` for the terrain under it; a sound marker (a SOUN, drawn as a green bulb with a ring where it falls silent) takes `--radius` to be heard nearer or farther than its sound's own; `--within` the thing it rests in: an egg in its nest or pool, a basket on a stall), `flush <base> <target ref> <heading deg | x,y[,z]> [--height h | --roof [--along d]] [--scale s] [--sink d] [--roll deg] [--face +y|-y|+x|-x] --why "<why>"` (a window into a mud wall, a sign or hanging onto a wall or post, a chimney onto a roof: a ray from outside at the target's floor plus `--height`, aimed at its centre from the heading or the point, strikes the target's real triangles; the piece's face (its model +y unless `--face`) turns along the normal there, stays as upright as the face allows, so a wall leaning in tilts it back with it, turns `--roll` about the normal, and its back goes `--sink` into the surface; `--roof` casts straight down at the point or `--along` units out on the heading, stands the piece upright turned `--roll`, its underside at the lowest roof under its footprint less `--sink`; the answer prints the hit, the normal and what was struck; "no hit" when nothing is struck, refused naming the other ref when that is struck first), `steps <deck,
   structure, walkway or door> <point or thing>`, `land <x,y> <radius> <dz> --why "<why>"` (raise or lower the ground
   inside the footprint, eased to nothing at the radius, refused past the land bound: a mud mound under legs that
   stop short, a ramp to an added door; when a mound would need more, bring the unit down instead; `land <x,y>
   <radius> --level <z>` makes the inner part level at z for a square, eased back at the radius). A structure named by its unit id (`units <place>`, `place-site`) moves, turns or sinks whole, and a house's body
   is never moved without its deck unless `--piece` is given. A piece named by its exact id that is not a building
   moves or sinks with only what rests on it (a cup on the plate, the plates on the table, a jar on a post: most of a
   thing's bottom, or the middle of it, within 10 units over the piece's real triangles), never its neighbours or
   what it stands on; a light seated on what moves always goes with it, `--piece` included; the answer's
   `carried` lists what rode and `left` what touches it and stayed. Read both before the next stroke: `left` is
   right for a plate among plates; when the named piece truly holds the `left` rows up (a post hung with a lamp),
   `undo` and repeat with `--with-touching`; `--piece` moves the piece alone with its own light. `move` and
   `sink` answer with each deck's height over the ground before and after, which is the number to judge; a move's
   after tile is the same camera carried with the thing, so it shows the thing at its new spot. After every move,
   look at the thing where it now is (`at <thing>` from two sides) and `probe` its height over the real ground
   there (Placing a thing, below, says how each stroke is seated). A copy
   is seated where it stands and carries the reason you give it. `steps` lays one flight of the place's own kit
   from the deck edge facing the point down to the ground. Seat by sinking; never stretch.
4. `probe <thing>` to prove it held, and `survey <place> --changed` after every structure placed or changed
   (seconds a structure on a warm daemon); `survey <place>` of the whole after each group. When two fixes compete, `compare` them on one view, keep the better,
   `restore` it; `undo` takes back a stroke.
5. `look commit -m "<why>"` writes the session into the place files as the agent's draft edits
   (`agent-edits/<save_id>.json`), never over a row of an owner's finalised save (those strokes are listed in
   `left_for_owner`). A new piece's id carries the lane's two-letter tag after its number (`helstrom.LOOK123KQPLACE`),
   so two lanes working one place never mint the same form id; never write a LOOK id by hand. Then, before the next
   stroke, `tooling/check_my_place.sh <place>`: the lane check's place step over the rows you changed (place-change,
   Finishing a change); mend each `FAIL` now, while the stroke is fresh. Commit the place files by path.

A door is read, seated and restored by its own verbs, each a hand of [place-doors](../place-doors/SKILL.md):
`doors [<door> ...]` reads each door of the space (outside or in a room) as the door check does, with every number,
the findings and how the door departs from its maker's sitting; `restoredoor <door> [--frame <frame>] --why "<why>"`
puts back the leaf its building's maker set, at its sitting relative to the building; `seatdoor` and `fitleaf` serve
only an opening no source building owns (a quest hatch, a kit room's inner door), set as its kit or source pairs it.

Faults with a known cause:

- **Missing bases** across many pieces: the draft bundle is older than the catalogue. Rebuild it with
  `python -m tools.places draft-bundle <place_id> --force` and probe again.
- **A lantern in the air**: its tree moved; `draft hang` (`place-interiors`).
- **A piece floating over a pruned floor or a moved deck**: sink or move its whole structure, never the piece alone.

A stage run rewrites the rows it owns: commit the look session first.

## Inside a room

`look <place> in <room> <verb> ...` runs every verb inside a room, named by its space id or the name its door
shows; `door` names its way out. A daemon whose first call is inside a room loads that room alone (its rows, its
own light, the bases it uses; never the town, its land or its source): work a room's whole pass with `in <room>`
calls, one room after another, and make a call outside only when the pass needs the outside, since from then on
the daemon holds the whole place. The room is drawn in its own light, as the game lights it (`--lit`
adds a neutral fill for judging shape; the plan from above always has it); its shell (walls, a cave dome round it) is the backdrop, never a
blocker, and its plan view is framed on its furnishing with what roofs it left out.

1. `in <room> view <Name>`: a kit room's own judging views by use (its room.json: Entry, Hearth, Work, Craft, Rise,
   Loft), each from the kit's own eye; a wrong name lists the room's views. `at --stand x,y` with no height stands
   on the lowest floor there (under a loft, the room's floor).
2. `in <room> overview`: from above with the ceiling cut away, and from where the way in lands at eye height,
   facing as the arrival turns the player (what the game shows first). `overview --walls` is the room's sheet: those
   two and each wall at eye height from the furnished middle, six tiles in one call; it is the look a room's work is
   judged by (`place-interiors`, The loop, step 6).
3. `in <room> probe --all` (where floors stack, as in a ship's hold under its deck, each piece is judged against the
   floor under it): floating and unresolved pieces, a door with no floor, and every **opening onto the
   void** (a cut room's edge left open, a hole in the shell), each with the side it lies to and where. An opening
   seen only from floor behind a closed door is one the player meets only by opening it: say which.
4. `in <room> at <thing>` for what a player sees: the camera stands on the room's floor at eye height (or a tall
   person's, over a rail or bars) round the thing, at the stand from which rays to the thing's own triangles meet
   least of the shell, partitions and bars and the eye is closed in by the room, judged by the still's id buffer;
   `--from <side>` keeps the stands to that side. Where no stand sees 80% of it, the answer's `finding` says so
   with the best share, and the still is the cut-away from above with the ceiling cut just over the thing when that
   shows more. A thing left near black by the room's own light is drawn again with the neutral fill, said in the
   caption and the answer's `light`: the fill is for seeing the thing's shape, never for judging how dark the room
   is. `--high` and `--top` look down on it with the ceiling cut. `in <room> walk door <thing>` from the way in.
5. The hands work there as outside; a copy keeps its height.
6. `python -m tools.places interiors <place> check --space <room> --session` (it loads that room alone): floaters, hard things cut into
   another or into a wall, loose things alone, ruled rows, scale against the rule, picked-up things sunk into a
   table, shelf or wall's collision (thrown: the game pushes them out to the floor at cell load, though the studio
   draws them in place; lift them clear), furniture half on a rug, books
   doubled or too many, more than two tapestry designs and kit pieces off the grid, of what the hands placed, moved
   or swapped (`--all` reads the source's own too); `interiors <place> alike` for rooms that are near copies
   (`place-rooms`).

### The hand-over look: a room

Each furnished room is judged by eye from its way in, from the far side and close to each surface, before and
after the pass: first the cold look, then the reviewer's sheet's questions for a room, then these lines (the tools
cannot see them):

1. Who lives here reads at once: their trade, how many, their wealth and their culture, and one or two things that
   tell their story.
2. One culture's set and one wealth band, or the household's reason for the exception; tableware and soft goods of
   that culture and band (`docs/design/room-goods.md`).
3. Enough clutter for the household and no more, against a comparable room of Skyrim's or the source's: a poor
   hut sparse, a trader's house full; nothing laid out by arithmetic.
4. Every small thing rests on its surface: from close by on two sides its lower edge meets the surface, no light
   under it and nothing of it hidden; soft things sag where they lie and show no untextured underside.
5. Books shelved as if read; hangings one design or two; rugs with the furniture wholly on or off them.
6. Light: every piece of furniture lit by one of the room's lights, nothing pressed to a flame, the room warm
   if it is lived in and dark between lights if it is a ruin or a cave.
7. The room fits its building outside and its door faces the way the outside door does (`place-rooms`, Fitting the
   building outside).
8. It can be walked: from the door to every bed, seat and work spot, round every piece, up every stair.
9. It is no copy of another room, of this place or its source.

## The hand-over look

Before a place goes to the owner (the bar in `place-system`):

1. `probe --all` reports nothing open.
   `look materials <place>` lists nothing, or only what no held texture can mend.
2. `survey <place>` and `survey <place> --all` (every unit, one sheet each, in one call), every tile good or
   struck through with its reason; for each room a story needs, its `in <room> overview` and `probe --all`; each
   furnished room passes The hand-over look: a room (above).
3. `playwalk` of the whole place (one tour past every door, stall, station, the Hist and quest spot; its plan's counts print first) and `playwalk --rooms`; read the forward filmstrip of the tour, then its strips.
   A red struck tile is the camera's: judge nothing from it. An orange PLACE tile (the way passes through a piece,
   a door opens onto a wall, no boards under a bridge, the void in a room) is a fault: fix it. Every "cannot be
   walked to" is a fault for `place-streets`. Grass on a street or at a door is judged on the `strip` sheets, which
   draw it, and in the game (`place-walk`).
   Read the tour at full size.
4. Read every image. A room's or a place's stills go to an `inspector` agent first, the work's one sitting (the stills, one line naming the
   kind of place, a path for its reading): it cuts each into tiles with `look tiles <image>` and writes a table per
   tile of every thing, what it rests on and its fault. Its tables go with the hand-over; a room without them is
   not handed over. Match each sentence of the record's `look` to an image that shows it; name each line not yet
   met in the hand-over.
5. Judge the whole, by the cold look and then the reviewer's sheet's questions for a building, a street, a way in
   and a whole town: does it read as the record's place sitting naturally on our land? If not, go back to the skill
   that owns what is wrong.
6. Then the walk in the game (`place-walk`): what the studio cannot show (fade-in, physics, light, music, door
   text) is judged there, before the owner sees the place.
7. The owner captures: each side at eye level, each structure the record names, each room a story needs, saved in
   one folder the hand-over names. A view you compose yourself is `at <thing> --stand x,y,z --clean`: the eye where
   you put it, nothing drawn over the image; its verdict stays in the JSON, and you judge the picture.

## Many stills and one sheet

```
python -m tools.places look <place> stills <target> ... [--sheet <out.jpg>] [--cols <n>] [--tag <word>]
    [--rooms <folder of room folders>] [--taken <folder>] [--out <folder>]
```

A target is `Room` or `Room:View,View` (a kit room's own views by use, its first when none is named; with `--taken`,
the placing run's own shots `taken0`, `taken1`, ...), `at:<thing>` or `at:<thing>@x,y,z` (outside, clean, at midday,
from that stand), or an image or job log whose stills join the sheet. `--rooms` names the room folders when they are
not the staged kit's own; `--tag before` and `--tag after` keep the two sets apart. Each still is its own file (under
`out/places/stills/<place>/` for rooms); a still with a piece not drawn from its real model is refused. `--sheet`
puts them all on one captioned contact sheet, in the order named: the sheet is the index, each still is read at its
own size. It is for studio stills; a walk in the game is taken by hand (`place-walk`).

## Stills for the owner

A still anyone else sees (the owner's gallery, a hand-over, a post) is shot `--clean`: `look <place> at <thing>
[--stand x,y,z] --clean --clear`, or `look <place> in <room> at|view <name> --clean --clear`. It carries no commit
stamp, caption, label, marker or box. A furnished room or a dressed space is shown only with its real pieces drawn: a still
with a stand-in or a missing piece is taken again once they load. Add the png the answer names to your lane's gallery, saying in the words what
the picture shows: `python3 tooling/gallery.py add <lane> <png> --title "<thing>" --note "<one sentence>"`. Your own
working stills are shot without `--clean`: the stamp says which files they drew.

## The machine

The first call starts the daemon, admitted by the machine's memory for what it opens: a place, or one room of it
(`look daemon <place> room <space>`, each room its own measured peak); a call for more than it was admitted for
(another place, the outside of a place whose room it holds) restarts it for that. Numbers and hands (probe, move, commit, undo) run on its scene alone; its studio
server and headless browser start with the first call that draws, so a room's daemon that only probes and moves
holds its scene and no more. It holds that memory until it leaves: 15 minutes after its last call inside a room (5 outside), a
memory ask honoured only after a minute with no call, or when the agent session ends; a call made inside a job_guard
job starts it in a scope of its own, so it outlives that job and the next call finds it warm. Every agent that looked (a place or a source) runs `look stop` (with no place;
`look --source stop` for a source's) as the last step before it returns. The pictures and the numbers both draw the place's working files with
the session's strokes on them, so the loop is edit, look, and commit only what you keep; each still's caption and
each answer's `drew_from` say which (`commit <sha>`, or `working files (uncommitted changes) on <sha>`). The daemon
reloads by itself when the place files change. Each checkout has its own daemon, session and port. Every call is logged to
`out/places/look/<tree>/session.log`.
