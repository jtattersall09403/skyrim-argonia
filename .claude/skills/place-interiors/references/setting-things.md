# Setting things

How each thing is set once the plan has chosen it, for every family ([place-interiors](../SKILL.md)); the walls,
the day's spots, point sounds and collision boxes of any interior.

Every thing is put in position by `place-look`, Placing a thing: the hand says what and roughly where, the verb
finds the free pose from the real triangles of everything there, or refuses. What the baseline carried from the
source (its collision boxes) stays as it came; a carried room is never stripped to start again.

Where a piece (a building, a frame, a leaf, a fixture, a piece of furniture) is used in more than one mod, how and where it is used (its leaf, offset, scale, setting, what stands with it) is read from a mod other than Black Marsh & Valenwood first; Black Marsh & Valenwood's own use of it is followed only when no other mod uses that piece.

A trader's stall or counter is dressed with the trader's own goods (`place-stock`, Goods on show), never with the
source's display pieces.

## The rules
1. **One set, one band.** One culture's set and one wealth band per room, unless the household gives the reason (a
   trader's one foreign piece, a border family, a servant's cot in a rich house); a poor home may hold one or two
   better pieces, a gift or an heirloom, never a rich man's set. What a family sleeps on and walks on is in its reference. Tableware and soft goods by culture and band: [room goods](../../../../docs/design/room-goods.md), one row per culture, each
   piece marked canon, extrapolated or chosen from what we hold; take the row, and what tells that culture apart.
2. **Things stand by something.** Floor-standing things stand against a wall or furniture (within about a metre, as
   96% do in Skyrim's houses); small things go in groups of three or more on a surface or a shelf; nothing stands
   alone in the middle of the floor or in a way. Stacks lean and vary: a heap of baskets each turned its own way.
   Shelved books look read: leaning on each other, at different depths, some laid flat, broken by a bookend, a pot
   or a candle of the room's own set, never a row squared to the shelf edge. Hangings: one tapestry or banner
   design in a room, or two alternating; a great hall may hold more; each hung centred on its wall section, its pole
   and cords clear of the beams and ceiling. A hanging, a rack or a wall shelf has wall behind all of its back: where an
   arch, a window's bay or a corner is behind part of it, it goes along the wall or takes a smaller piece (the placing
   code asks for wall within 20 cm behind 85% of it). A loose thing that looks takeable is either an item a player takes or a
   fixed static, never a moveable static made as clutter (a rag, a hook, a pot, a skull, a chisel: Skyrim's MSTT),
   which rolls when nudged and gives no prompt: swap it for the item of its model (`look swap`, the candidates tool),
   a static of it (Skyrim keeps one for most clutter pots: `RuinsPot02` has `RuinsPot02Static`), or take it out. The
   build's `takeable` check fails one, and a thing to take or open whose record carries no name.
3. **Each thing is held the way it was made to be held.** Look at the model before it is given a place: ears, a hook, a
   ring, a cord or a pole along its top mean it was made to hang. It hangs from what such a thing hangs from (a cooking pot
   over its own fire: `place-light`, A camp fire; a lantern, herbs, a basket or a net from a
   beam, a roof or a bracket; a hide from a frame, a rail or a wall), touching it by its own top, or the room goes without
   it. It never stands or lies on a floor or a table (the candle lantern alone may). Every other thing rests as it lies under gravity, on a clear stretch
   of the real surface (`place-look`, Placing a thing, Laying a thing on a surface), the way Skyrim's own cells lay that
   base (`resting.json`): nothing long and thin stands on end unless a rack or a basket holds it, and one surface holds a
   few of one thing, never a row of copies.
4. **Soft things give, hard things never.** A sack or a pillow sinks a little into what it leans on or lies on, as a
   filled sack would, but never along its sewn seam and never into the floor so its seam vanishes. Beside an open box, a crate or
   a basket it leans on the outside, its foot on the floor, and never stands in it: a thing meant to be inside is written as what the box holds; a cushion sinks
   into nothing and nothing sinks into it but a sack or a pillow. Clothing laid on a chest or a bed may sink a little,
   and its underside (seldom textured) never shows from any angle: look from below eye height. A thick rug sinks
   into the floor, a fringed one until its fringe barely clears it; nothing on a rug sinks into it, and furniture
   stands wholly on or wholly off a rug. A round-bottomed bowl or pot is first set level by its own base, then sunk
   the same small depth everywhere in the room, never so deep the surface shows through its bottom. A thing that
   lies on another for real (a pelt over a chair, a net over a rail) is placed lying, never left to fall.
5. **Scale.** A thing a player can pick up keeps scale 1 (dropped again, it comes back at 1); crates, barrels,
   chests and strongboxes are never scaled; furniture not under 0.9; baskets, urns and jars 0.9 to 1.1; sacks not
   under 0.75 (a small sack is its own piece); plants and rocks freely. To fit a rug or floor cover to its room,
   move it first, then swap it for a held one of the right size (`look swap`, the candidates tool); only a cover
   that neither move nor swap can fit is scaled by hand (`look scale <piece> <s>`, which refuses furniture, standard
   containers and what a player picks up), and within Skyrim's own range so the weave does not stretch: 0.9 to
   1.5 (nine in ten of the 295 rugs in Skyrim's interiors we hold; never past 2.1, its largest). A source's cover
   already scaled past that is drawn back toward it, never further out.
6. **Lights in a room.** A room is lit by its fixtures as `place-light` (A room's light) lays it: its template, the
   strength of each light, how many reach one spot. Dressing keeps a thing a hand's breadth off a flame or a lamp's
   glass (a pot pressed to a candle reads as burning). A hearth has its fuel and flame, logs or peat under a lit fire and no
   kindling stacked above it; what cooks over it is `place-light`'s (A camp fire).
7. **Keep it walkable.** The way from the door to every bed, seat and work spot stays open (`in <room> walk door
   <thing>`, `playwalk --rooms`); a moved piece that blocks the room's walking mesh is moved again (`place-streets`,
   A room's walking mesh). In a carried room, set every bed, seat and work piece where the maker's own walking mesh
   reaches (beside the floor it meshed, never under a gallery or in a corner it left out): one piece off it and the
   build meshes the room afresh from its collision, which can drop the maker's stair to a loft and leave the loft's
   sleepers on an island. The build's note names each piece off it (`the source's navmesh misses ...`); move it back
   on, then `python -m tools.places reach <place> --space <room>` from the door to each bed. Stair heads and feet,
   doorways, arrivals, a door's swing, a bed's or seat's use and a chest's lid and opening side are kept clear by the
   placing verbs themselves (`place-look`, Placing a thing).
8. **Check, then look.** `python -m tools.places interiors <place> check --space <room> --session` names every
   floater, every hard thing cut into another or into a wall, every piece of ours whose real triangles pass through
   another's (`crosses`: a blade through a candle), every loose thing alone, every ruled row, every
   piece scaled against the rule of 5, every furniture piece half on a rug, two copies of one book or more than
   three books in a home, more than two tapestry designs, a kit's shell piece off its grid, and a light whose spot too many lights reach;
   mend each. It also
   says whether the room holds more pieces than nine in ten of Skyrim's own interiors (`over_refs`: then thin it, or
   split a great room in two cells) and whether it has a north marker. `interiors <place> alike` confirms the room
   is no copy of another. Then the hand-over look for a room (`place-look`, The hand-over look: a room); commit the
   session (`look commit`) room by room.

Never copy another room's layout whole: a maker's arrangement round one piece, from `furniture_kit` (`place-interiors`, step 6), is what is
used; clutter
only as the household needs, judged by eye against Skyrim's comparable rooms, never to a count. Never build a piece
we lack out of others (chairs bled through a wall to make a shelf, a heap of small rocks for a stair): take another
held piece that does the job, or name the gap to the lead.

## Things people use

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

## Walls of one colour

No wall, floor or ceiling a player sees is one plain colour, and one plain board laid over every wall is one plain
colour too. The cheapest cure is the plan: before carrying, take the candidate plan with the least glaze and stone
that suits the household (`place-rooms`, The plan); a room that needs no facing is an hour's work, a faced one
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
that one back or leave it out. Look at every door of every faced room from the room at eye height, straight on and
from a slant (`look <place> in <room> at <door> --eye --stand x,y --face deg --lit`), and at the room from its far
corners; read each still for bare plaster before calling the room faced.

The draft check holds every room of ours to this: a patch of open glaze over 1.5 m2 fails it (a faced wall leaves
only edge patches under that), and so does any open glaze in a door's surround, however small. A glazed room
carried before it is faced is listed in the place's `glaze_owed.jsonl` with its open area, held there and never
worse, and its row goes the day it is faced; a room a player can see is never left owed once its facing is begun.

## Where people spend the day

People do what the place lets them do: a sandbox uses the idle markers, seats and work furniture within its radius,
and with none there a person stands. Each place carries, per resident (guards apart), at least 1.5 idle markers, 3
seats and 0.7 to 2 pieces of work furniture ([town-life rule 33](../../../../docs/research/skyrim/town-life.md)); a third
of a village's or camp's outdoors.

1. **Stand the idle markers and the point sounds by the tool, last**, once the people have their days, the rooms are
   furnished and the place is built: `python -m tools.places idles <place>` prints what it would stand, by room and by
   kind, and `--write` lays the rows. It works from the built walking mesh and the pieces' real triangles: a marker
   stands on floor the arrival reaches, inside the radius of someone's stop, within a hand's reach of its thing and
   facing it, with nothing between, and clear of every seat, bed, door and other person's spot. After a change of the
   people, the furnishing or the floor, build, then run it again: it takes its own older rows (`IDLE...`, `SOUND...`)
   out first and leaves every row a hand laid.
2. **Seats and work furniture are the furnishing's.** `python -m tools.places.life handwork <place>` lists what is
   short. Work furniture stands at least half a metre clear of a rail or wall beyond it: a worker leans over the
   bench as they hammer, and a rail at its far edge takes their head. A trade's own marker (net-mending, a chopping
   block) goes in by hand where its worker stops.
3. An idle marker plays at a thing: warm-hands at a lit fire, spit or brazier within 3.7 m; browse at a stall,
   counter or table; chopping at a block; a lean at a wall. A marker carried without its thing drawn (its fire's
   enable parent left disabled, or the fire pruned) is a person acting at nothing: give it its thing or take it out.
4. The marsh kit: SweepIdleMarker, BrowseIdleMarker, IdleFarmingMarker, WarmHandsIdleMarker (and its stand and
   crouch kin), LookFarMarker, PrayerIdleMarker, King of the Murkmire's PrayCrouchedSandboxMarker at the Hist,
   SitLedgeMarker and SitCrossLeggedMarker, the chopping block and the Cypress block, the tanning rack, the Argonian
   cooking pot and spit, NPCCarpentersWorkbench, HammerTableMarker and HammerWallMarker, the alchemy workbench,
   WoodPileCypress, King of the Murkmire's ALPA rustic chairs, benches and beds, and the fish rack. Net-mending is
   SitCrossLegged with a net beside it; reed-cutting the chopping block; drying fish the tanning rack; boat work the
   carpenter's bench with a boat on its rack beside it (Black Marsh's `01boatracked`); watching the water LookFar.
   A trade the record promises shows its work at its worker's spot: the thing being made or mended lies there, so a
   player who walks up sees the trade before anyone names it.
5. Run `life check` again: the floors met, every marker with its thing.

## Point sounds

`python -m tools.places idles <place> --write` lays them with the idle markers (above), from the fires, boats, landings, inns
and caves the place holds, or the water's edge by its people where it has no boat; a sound the record alone tells of (a weir, a
mill) is laid by hand. The place record (`look`, `economy`) and its people's stations say where it is heard. They are Skyrim's own sound markers
(vanilla `SOUN` records, placed refs, no art), the kinds Skyrim's towns use most (`newworld/sources/life/skyrim_towns.json`,
`sound_bases`): boats lapping at a landing or jetty (`AMBWaterBoatLapExteriorSmallLP`), water through a weir or over
rapids (`AMBWaterfallRapidsSmall`), the inn's bed at its door and inside (`AMBTavernExteriorLP`,
`AMBTavernInteriorA2DLP`), embers at a fire (`FXFireEmbers02LP`), drips in a cave or a cellar (`AMBDungeonCaveDripsA2DLP`). Skyrim's cities place 13 to 72, its towns 3 to 54;
a camp needs two or three. A forge or a market is heard from its people at work, never from a marker. The region's
bed and the music are the world's and the sound design's (`docs/design/soundscape.md`, `docs/design/music.md`): a
place's music cells set the place's music themselves, so a town plays its own music inside its streets; the walk
listens for it (`place-walk`).

## Collision boxes and triggers

The baseline carries the source's collision boxes; `draft primitives` keeps one that touches a kept piece (a
balcony wall, a doorway plug) and drops one that met only the source's ground or a pruned piece (look with
`--helpers`). A wall for a ledge people would fall from is added with its own reason. A trigger whose script reaches no kept piece is dropped; a trap's trigger
stays with its trap. The build's `primitives` check enforces both.

