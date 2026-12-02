---
name: place-streets
description: A place's walking - a town's plan (ways in from the world's roads, a main street, lanes to every porch, real squares), the world's road and every walk kept clear, the source's own walking mesh carried by the build, what each hand change (delete, move, add, land brush) does to it, spurs and flights to what is added, carried walks and patrols, and how to read a streets, doors, navmesh or reach failure. Use when a walk, door arrival or patrol is judged, when something stands in a road or a walk, when a streets, doors or navmesh check fails, and when something added needs a way to it.
---

# Walks and the walking mesh

Step 6 of the place path ([place-system](../place-system/SKILL.md)).

## Walks first, then everything keeps off them

A place's ways are laid first and kept clear: the world's road through it as the ground paints it, each street,
path, walkway, boardwalk and gangplank of its own (`paths.jsonl`), and the way from each door's arrival to the
nearest of them. Everything else (buildings, tents, fires and cooking gear, stalls, furniture, crates, reed and
wood stacks, rigging, trees, a creature's quest spot, a person's fixed stop) stands off them, across the way's
walking width and a shoulder, from a step's height to a head's (`tools/places/ways.py`). A thing stands in a way
only when it is meant to stop traffic, and then it says so: `blocks_way` on the ref ("a toll gate that stops the
road"), or the path's `blocked_by` {id: reason} ("a barricade the quest clears", "the jetty's mooring posts either
side of its deck").

- A thing stands in a way where the built walking mesh runs under it: a fence, rail or post the mesh goes round is
  the walk's edge, a surface the mesh runs on is walked on, a tree blocks with its trunk and roots only, and
  hanging fixtures, ground pieces, moss, ferns and vines never block. A ship's rigging, shrouds and stays are not
  hanging fixtures: a line that comes down to the deck or rail between step and head height across a way off the
  ship, along its deck or over a boarding plank blocks it; move the plank or the way to where no line crosses (the
  ship's rigging stays as its source sets it). Look along every way off a ship at eye level from both ends. `look <place> probe --all` lists what stands in a way
  under `ways` (before a build, by the way's width alone), each with the point to look at; the build's `streets`
  check (and so `draft check`) fails it.
- The blockers found when the check came in are owed (`newworld/places/ways_owed.jsonl`): reported, not failing,
  until the place's agent clears each (the row then goes: a row that names no blocker fails until deleted, and no
  row is added). `handover` passes only with none owed, or each with its reason (`why`).
- Move a blocker off as the unit it is: a tent with what is in it (its bedrolls, chests, rugs, lights, markers and
  floor platforms), a camp's fire with its spit, pot, seats and the stall that serves it, a stack with its pieces.
  Move them by the same shift, onto dry ground level enough for them, out of every other solid thing, as near as
  it can be to where it stood (or where the owner left it), and keep what the record says of it true (a cook still
  at her fire, the fire still among the tents); when the words cannot stay true, they follow (the consistency
  ladder). A world tree or rock in the way is cleared (`clear.jsonl`); never repaint or reshape the road to suit.
- A walk that a stack, a fire or a tent now fills is laid again round it, over clear ground, never through it; a
  walk to a door starts at the door's own arrival.
- A load door is linked to the walking mesh on its own side: the triangle holding its partner's arrival is the
  mesh's door triangle and the door's own navmesh door link, both written by the build; people path through a door
  only by that link. The `doors` check fails a door without it.
- Ground on the walking mesh that nothing links to (no edge link, no door) is left as it is: nobody paths there,
  as nobody does on Skyrim's own unlinked ground. Nothing of the place stands on such ground: the `navmesh` check
  fails a stop, patrol point, marker, furniture or door arrival on it, and the fix is to move that thing onto the
  linked mesh or give its ground a way on.
- Entrances stay open like ways: a building's door and a tent's open end keep the ground before them clear for a
  walking width and a pace out (no other building, tent, stack or bedroll there), facing the walk they serve. The
  tool checks door ways; a tent's mouth is looked at, `look <place> at <tent> --eye` from the side it opens.
- After any move or turn of a unit, check its ends and members followed it: a way's end, a door's spur, a walking
  zone or a person's spot left where the unit stood (or carried off with it when it belongs elsewhere) is put back
  on what it serves; `look <place> probe --all` and the build's `doors` and `streets` checks say which.
- A way over a ship's rail, a jetty's end or a stair keeps the walk the source gives it (a jetty laid level with a
  ship's rail as the source moors it); where a source's own pieces stand at a way's edge (posts either side of a
  jetty), they are allowed on the path with that reason.

## A town's plan: ways in, streets, lanes and squares

A town or city is laid out as a person would walk it: from each way in along a main street to its centre, with
lanes off it to every house and open places where people gather. It is designed by hand and by eye, a stretch at a
time, looking and adjusting; the tools measure and check, they never choose a line. Skyrim's own towns are the
measure (Riverwood): each road's arrival is marked on the road's line, the world's road goes on as the main street,
houses front it five to nine metres from its line with their doors facing it or a short lane, and no door faces the
back of another building.

1. **Read the plan.** `python -m tools.places planview <place> [--working] [--box=x0,y0,x1,y1]` draws the ground,
   every footprint from its mesh, the world's roads, the place's walks by level, every porch with its front (green on
   a walk, red off one; a doorless house's porch counts, its front learned from the doored copies of its model),
   the ways in and the open spaces. The studio's Ways in list and `placemap <place>` say which way in no street meets.
2. **Ways in.** Every world road that reaches the place, and the place's own road node where roads meet away from
   its houses, gets a designed arrival: the street continues the road into the place (a street row from the
   arrival, never a gap), and the arrival is marked on the street's line with the place's own culture's pieces either
   side (a carved totem and a banner on its pole for the Root-Folk, a lamp post), with room to stand and a clear
   sightline in. A channel or a creek on the way is crossed by a bridge of the culture's kit (a rope bridge of King of
   the Murkmire's cypress stockade), landing on both banks. Boat and rootworm arrivals are their landings.
3. **The main street and the rest by level.** One main street: the world's road where it runs through, carried on
   to the centre by a painted street (`kind` street, `style` street, 256 wide). A second street is narrower and
   lighter (192, `style` path). Lanes are 192, painted as paths, and each serves several houses; a door's or an
   outlier's own walk is 128, painted as a path. Every street, lane and walk on the ground is painted, so a player
   sees where the town's ways run and no grass stands on them; a walk that runs out of texture slots beside a
   square takes the square's own texture (its `style` the land texture's key). Where two streets meet, make the junction deliberate (a widening, a lamp
   post). A street is laid a stretch at a time on the plan, then `look <place> probe --all` says what stands in it,
   then `look <place> along <street> [--no-plants]` shows it end to end at eye height.
4. **Nothing on the road.** No building stands on the world road's painted bed: move it off to front the road (by
   the least shift that clears the bed and the street's shoulder, then seat it and look); a rock on a city's road
   goes. The ways check misses this where the walking mesh goes round the house; the streets check does not.
   Where the world's road runs on through the carried town (the world drew it before the town stood there), the town
   is never cut for it: the road comes up to the town's way in and the town's ground takes over. Paint the road out
   under the town's pieces with the place's own ground (`look <place> paint "<mud or the town's ground>" --polygon
   ...`, its edge feathered at the way in so the road runs up to the town rather than stopping short), and let the
   town's streets and boardwalks carry the walker on; the checks read the road as the built ground shows it, the
   place's paint over the world's. Look from above and at eye height at each way in.
5. **Every porch on a walk.** A house whose porch faces a bank, a wall or the back of another building is turned or
   moved to face a street or lane, rather than a lane bent round to its back; a cluster gets one lane with a small
   shared yard its porches face; a house standing alone keeps its own short walk. Door walks end on their street.
6. **Squares are places.** The centre the record implies (its tree, hall or market), a market, a landing: each a
   `draft.squares` row {name, at, r, why}, on level ground (`look <place> land <x,y> <r> --level <z>` only where it is
   not), surfaced in the road's own material with a sharp edge (`look <place> paint "mud track" --polygon ...
   --softness 0.15`), cleared (the clearance stage clears the plants inside it), and dressed at its edge facing in
   (stalls, benches, lamp posts), its middle open. Its namesake is in view from the street's mouth. Look from where a
   player arrives, by day.

Enforced by the streets check (`tools/places/townplan.py`, `python -m tools.places townplan <place>`): no building
on the world road's bed (and in a city no rock); in a city every road's way in met by a street and every porch
within 300 units of a walk.

## The source's mesh is the place's

With `place.json` `wholesale.navmesh: "source"` (`place-site`), the build writes the source's own walking mesh
inside the footprint at the place's one transform and generates only round it and where the place was changed by
hand (`docs/design/place-studio.md`, Build, Navmesh). The walks carried with `draft wholesale --walks` and the
source's patrols run on it, so nothing is laid for them. Every stage of the mesh (Recast's cells, the stitch, the
carried cut, each cell's finish) is kept by the inputs it reads, so a rebuild re-makes only the cells a change reaches,
byte for byte what a full build makes. A hand change does this to it:

- **The owner's walking zones** (`walk.jsonl`: No walking here, Walk here, Join these) are authoritative, like hand
  placement: the build applies them on every rebuild; never route a street, patrol or arrival through a block zone,
  nor move or delete a zone.
- **Delete a source piece**: the build drops the triangles over its outline (grown by 64) and meshes that spot from
  what stands there now.
- **Move a piece or a unit**: its own triangles go with it when they meet the mesh round its new spot; else the
  build meshes it where it stands.
- **Add something** (a building, a flight, a deck): the build meshes its outline and joins it to the carried mesh.
  Give it a way to the walk it serves: a flight from its deck (`look steps <deck> <point>`), a ramp graded with
  `look land`, a short walkway; an added door's arrival on that way.
- **Brush the land** (a mound, a bank): carried ground vertices follow our ground; a triangle made steeper than 45
  degrees is meshed again (the build's `nav.seam.carried.steep` counts them).

A door's triangle is the carried one under its arrival; the build notes an arrival more than a step (64) from the
mesh.

## A room's walking mesh

Every room has one, as every Skyrim interior does: it is how its people, its guards and what hunts the player move.
A carried room keeps its source's while that still reaches every arrival and every bed, seat and work spot
(`place-rooms`, Carried rooms); else, and for every room furnished anew or grown from a kit, the build meshes it.
What a hand must keep true for it:

- One island: from each door's arrival to every bed, chair, workbench, container a person uses and quest spot, up
  every stair and ramp, through every inner door (each door on the mesh's edge with its door triangle).
- Round the furniture, never under it: a table or a bed moved after the mesh was made is meshed again by the build;
  a gap between two pieces narrower than a person (about 60 units) is closed or opened, never left as a trap.
- Over water in a flooded room, along its walks and not across its deep water unless the creatures there swim.
- Walked, not only built: `playwalk --rooms` and `in <room> walk door <thing>` from the way in to each end.

## Walks, patrols and spots

- Walks are the source's, carried as path rows; a walk to an added building is a spur from the nearest carried walk
  to its arrival (a `paths.jsonl` row the drafter adds, its points on the walked surface). Where the source's own mesh
  is unlinked patches and gives no walk, route each door's walk over the place's BUILT mesh (after a build), from the
  door's landing along the mesh's own portals, and key the row's `from` as the check keys the door (its `src`, else
  its id). A walk is painted onto the ground by its style. The build keeps grass off it by the world's own rule: a
  quadrant a walk reaches stands on a grassless base (the engine grows a base texture's grass over its whole
  quadrant), the grassy ground kept as a layer of its own weight, so grass stands up to the verge
  (`tools/newworld/world/groundtex.py`). `trodden` paints nothing and is for a walk on a deck or a floor only.
- Patrols are the source's own marker chains, kept where they still run on our place; a chain across water or a
  pruned part is redrawn by hand along the walks (`people.jsonl` `patrol`, at least two points).
- People's ways between their stops follow the walks: the paths and walks are preferred-path triangles on the built
  mesh; a house or tent the mesh runs through is closed by `houses_cut --fix` (walking zones); a way drawn by hand
  on a stop (`route`) is walked as a marker chain (`place-routines`).
- Work stops and day spots stand on the mesh (`place-routines`).

## Read it

After the build: `look <place> probe --mesh` (islands, doors and street points off the main network, by the build
check's own rule), `look <place> probe --mesh <a> <b>` (why two points do not join: the height step, the missing
strip, the pieces there), any view with `--mesh`, `look <place> playwalk`. `units <place> --joints` names every span
end that does not meet.

## A failed check

The build's `streets`, `doors`, `navmesh` and `people` checks list a walk or patrol point off the network, a door off
a path, an island. Full lists: `out/places/shards/<place_id>/check_failures/<check>.txt`; `python3 -m tools.places
check <place_id> --reach [person]` says what is cut off from what. Mend the cause: a flight or ramp missing to an
added thing, an arrival off its deck (put it on the deck), a moved unit whose ends no longer meet, a patrol point
over pruned ground. A street or patrol point's finding says what it is laid on. "Laid on a bank of N degrees: too
steep to walk" means re-lay the line onto the walkable mesh it names (so many units, which way), or, where the way
must climb that bank to serve its doors, grade its bed: `look <place> land <x,y> <x,y> [...] --grade --width <w>
--shoulder <s> [--ends <z0>,<z1>] --why "<why>"` lays a road's bed or a causeway along the course you choose by eye,
level across its width at an even grade end to end, its shoulders blended back to the ground as a cut's bank or a
fill's batter, so it reads as a road worn down a hill or a causeway built across a hollow. Never dab the round brush
along a line (each dab is a lump, and the mesh breaks on lumps); look along the graded bed from both ends and from
the side, and dress a raw cut bank sparingly with rock at its foot, never on the bed. "Laid N units above the ground" means the line's height is wrong, or it needs the deck or stair
it expects. "On the main walkable mesh, but reached from the point before by a climb or drop" means a step between
two points is too steep: add a point, or follow the slope. A finding seen to be right is accepted (`place-check`).

Enforced by the checks: every door on a path, every arrival clear and on ground or a deck, every walk and patrol
point on the main walked network, and the road and every walk clear of solid things and spots
(`draft check`; the build's `streets`, `doors`, `navmesh` and `people` checks).
