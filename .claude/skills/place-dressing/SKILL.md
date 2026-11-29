---
name: place-dressing
description: A place's dressing - each room furnished by hand for its household (furniture, clutter, tableware, things seated on real surfaces, no floaters, bleeders or lone things), lights with their fixtures, lights on what we add, rope lanterns hung from the Hist and its trees, each living Hist's sap pool, crafting stations added by their workers, a promised shrine's Hist, and the source's collision boxes and triggers. Use when a room is furnished or refurnished, and when a light, lantern, sap pool, station or invisible wall is judged, missing or wrong, including a lantern floating in the air.
---

# Furnishing, lights, lanterns, sap and stations

Step 9 of the place path ([place-system](../place-system/SKILL.md)). Stages: `lights`, `hang`, `sap`, `stations`,
`primitives`. Each runs on the place as it stands (`draft <stage> <place_id>`) and is then looked at; what the
baseline carried from the source (its lights with fixtures, its lanterns, its collision boxes) stays as it came.

## Lights

- A light belongs to its fixture: the nearest lantern, sconce, window or fire within 128 units in the source. It
  stands at its source offset and goes when the fixture goes; `draft check` fails a light more than 16 units off.
- What we add is lit as Skyrim lights it: an added forge carries LightForgeFire01 in its own frame (`draft check`
  fails an unlit added forge); an added smelter or alchemy lab carries none. Added walks and steps are lit at the rate
  the source lit its own, usually none.
- Every light source we add carries its light: a candle, chandelier, sconce, brazier, fire, forge, glowing crystal or
  anything else the measured pairing holds (`tools/places/light_pairs.json`: what Skyrim, its DLCs and our source mods
  place with a light beside it, that light and its offset in the thing's own frame). The `lights` stage, `look place`
  and the studio's Add things all add it, seated on the thing; `draft check` fails an added source without it. A thing
  that looks lit but was never placed lit takes the light of the measured thing of its class nearest its size, at the
  flame or glow its own mesh shows; one named an unlit variant, or not a source at all, gets none.
  A new source plugin is measured again (`ArgoniaPlacesBuild lightpairs`, then `python -m tools.places.light_pairs`)
  before its things are added.
- A sconce, torch holder, shelf, sign or banner hangs on a wall: in the studio Hang on a wall and a tap on the face
  (or tap a wall when adding one) puts its back on the wall's real face, turned to face out, seated on that wall.
- A guard's torch is stock (`place-stock`).

## Hanging lanterns

A place's Hist and the trees within 15 m carry King of the Murkmire's rope lanterns (`DLC2DarkElfLantern05Rope`,
`04Rope`, self-lit), 1 to 5 per tree (`newworld/sources/dressing/kinds.json`), each on a hang point of the tree's
mesh, seated `on` the tree and switched by the tree's enable parent; a dead twin (enabled opposite to its parent)
carries none, since no one is left to hang them in the ending that shows it. Run `draft hang <place>` (dry run:
`python3 -m tools.places.draft.hang <place>`) after a tree is moved, turned or swapped. A lantern floating in the
air means its tree moved: `look probe` it, then `draft hang`. `draft check` fails a lantern not on a limb of its
tree. A source's own hanging lanterns come with the baseline.

A promised station, stall, pool or shrine is a promise-list row; it turns `built` with the refs placed here. A camp's
fire, its spit and pot, its seats and the stall beside it, and every stack, crate and rack of clutter, stand off the
world's road and the walks (`place-streets`, Walks first): beside the way, near enough that the cook works at her
fire and its light falls on the tents, never in it; moved, they move together with their lights. A
Hist's sap pool, its clutch and its lanterns go on the living tree's enable parent where the place has quest states,
so a dead ending takes them with the tree (`place-story`, Quest states). A sick Hist's pool is fouled: our
`ArgoniaHistSapPoolFoul` (black sap scummed yellow-green) at the amber pool's spot and scale, on the sick state's
parent, the amber pool on the healthy tree's.

## Hist sap

Every living Hist has a still pool of its own amber sap at its roots: our `ArgoniaHistSapPool` (vanilla's round
puddle) carrying our water type `ArgoniaHistSapWater` (tools/places/own_bases.py), in a bowl the `sap` stage digs
(`land.jsonl` rows `by` "sap"): the surface a few units under a level rim, the floor falling smoothly to 64 units at
the middle, so the water has depth to shade. Never on open water: a Hist standing in our water has its pool on the
nearest dry bank at its foot, or none (place.json `sap.none`, and the draft's plan says how the place shows its
sap). A pool placed by hand on the trunk is kept, and so is one at the tree's foot whose sap reaches the trunk (where
roots or rocks hide the trunk's own ground, bring the pool out to the side the player comes from). A Hist built of
a crown over trunk bases is one Hist with one pool. Run `sap` after a Hist is added, moved, swapped or dies. `draft
check` fails a living Hist with no pool that `sap.none` does not list. How the pool must read in the game, and which
field to change if it does not: [dressing](../../../docs/design/dressing.md), Hist sap.

Where the record, its people or a quest say eggs are kept or hatched at the Hist (an egg-pool, hatchlings at the
pool), the pool holds them: King of the Murkmire's `ArgonianEgg*01` (Pale, Bronze, Black, Blue, Red) at scale 1.3
to 1.5, tilted on their sides as Seekhat Yol's hatchery lays them (rot x about 2 to 2.7, y up to 1), their middles
at the sap's surface so each shows a dome over the amber, a hand's breadth apart over most of the pool; and on its
rim a few `ArgonianEggNest01` (scale about 1.9) with an egg or two in each. The size of the clutch says whose it
is: a town's egg-pool fills the pool, a small warden's or a camp's clutch keeps to one side of it. Each egg is
probed: one over the pool's deeper middle is sunk until its feet are in the sap. The tree-minder or the egg-tenders
the people rows name are the eggs' keepers (`place-people`), and an ending that kills the Hist takes the eggs with
it (the quest's dead-tree state).

A pool the record's look promises that is not a Hist's (black mud, a still pond) is the same puddle outline with the
water type that reads as it (Skyrim's `WaterPuddle`, `PuddleWater`, near black, for black mud), set by hand as an
exterior row seated `stilts` on a flat low spot between roots, clear of streets, houses and the water line.

## Stations and a shrine

- The `stations` stage adds each promised crafting station the source lacks by the person who works it, as Skyrim's
  towns do (the smith's yard as Riverwood's outside the smithy, the alchemy lab with the apothecary, the enchanter
  with the spell trader, the cooking pot at the inn), from bases carrying the station's keyword in the place's style
  (`draft.style_order` for a place of another people). The place's own outdoor station is worked before one added in
  a room. Look at each (`stations.added`); move one with `draft.add` and `draft.roles`.
- A promised shrine blessing is carried by the source's Hist or shrine, a Hist placed by hand, else a young Hist the
  tools add in the town's middle; look at it.

## Furnishing a room

Each room is furnished by hand inside it, for the household `place-rooms` gave it, looking from the way in at eye
level (`look <place> in <room> overview`, `at <thing> --eye`, `--lit` to judge shape). The tools are the hands
(`move`, `turn`, `tilt`, `roll`, `sink`, `delete`, `duplicate`, `swap`, `place --within`) in a scratch session.

1. **Who lives here decides it.** Read the household's people (`place-people`): trade, wealth band, culture, the
   line of story. Lay the large furniture first, to set each part's use (beds or mats, the hearth and its pot, the
   table, the workbench, the store); then the small things on the surfaces; then a vignette or two that tells
   something of them (a net half mended over a stool, two cups and a bowl for a visitor, a sick child's mat by the
   fire). The furniture says who sleeps here: one bed and two mats is a mother and her young.
2. **One set, one band.** One culture's set and one wealth band per room, unless the household gives the reason
   (a trader's one foreign piece, a servant's cot in a rich house). Marsh households sleep on mats, hay and
   hammocks in a hut or on a stilt deck, beds in a richer house; tableware runs from wood, gourd and clay (poor)
   through glazed pottery (middle) to fine glazed and metal ware (rich); food is the marsh's own (fish, eggs, roots,
   saltrice, sap) with traded goods in a trader's house. One to three books in a home, never a series or two of one.
3. **Things stand by something.** Floor-standing things stand against a wall or furniture (within about a metre, as
   96% do in Skyrim's houses); small things go in groups of three or more on a surface or a shelf; nothing stands
   alone in the middle of the floor or in a way. Stacks lean and vary: shelved books at different depths, some
   leaning, some laid flat; a heap of baskets each turned its own way.
4. **Seat each thing on the real surface.** `look place <base> <x,y,z> --within <what it rests on>`, then `probe` it:
   its feet meet the surface with neither gap nor cut; on a sloped or uneven top, `tilt` and `roll` in small steps
   until it sits flat, then turn it freely. A soft thing (a sack, a pillow, clothing, a rug, a pelt, a reed bundle)
   may sink a little into what it lies on, never its seam, and never showing an untextured underside; nothing on a
   rug sinks into it, and furniture stands wholly on or wholly off a rug. A picked-up thing keeps scale 1; crates,
   barrels and chests are never scaled; furniture not under 0.9.
5. **Keep it walkable and lit.** The way from the door to every bed, seat and work spot stays open (`in <room> walk
   door <thing>`, `playwalk --rooms`); a moved piece that blocks the room's walking mesh is moved again
   (`place-streets`). Each added light source carries its light (above); light itself is the owner's in-game call.
6. **Check, then look.** `python -m tools.places interiors <place> check --space <room> --session` names every
   floater, every hard thing cut into another or into a wall, every loose thing alone and every ruled row; mend
   each. `interiors <place> alike` confirms the room is no copy of another. Then the before and after from the way
   in, and from the far side; commit the session (`look commit`) room by room.

Never copy a whole arrangement from another room or source (take single pieces, never a set laid out); clutter
only as the household needs, judged by eye, never to a count.

## Collision boxes and triggers

The baseline carries the source's collision boxes; `draft primitives` keeps one that touches a kept piece (a
balcony wall, a doorway plug) and drops one that met only the source's ground or a pruned piece (look with
`--helpers`). A wall for a ledge people would fall from is added with its own reason. A trigger whose script reaches no kept piece is dropped; a trap's trigger
stays with its trap. The build's `primitives` check enforces both.
