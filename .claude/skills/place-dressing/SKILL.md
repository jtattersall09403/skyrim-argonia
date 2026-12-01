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
- A promised shrine blessing is carried by one thing: the source's Hist or shrine, a Hist placed by hand, else a young
  Hist the tools add in the town's middle; never a gland, a root or a dead twin. Where the Hist has quest states (a
  sick and a healed tree are two refs), name the one ref standing in every living state, the tap where its minder
  kneels, as `draft.shrine.ref` and run `draft stations`; the place map then shows one shrine. Look at it.
- The blessing is what the record's shrine-blessing give names (waterbreathing, resist poison, resist fire, fortify
  health and the rest, each for eight hours at vanilla's magnitude; "for an Argonian, ..." gives what follows to that
  race alone and what comes before to every other): the build reads the give's words (`build.blessing_effects`),
  and a give that names none blesses with Resist Disease. Word the give as the blessing it is.

## Banners and signs

- A faction that holds the place or keeps a house in it (the record's holder, its line's halls, camps, forts and
  ships) hangs its own banner, a base of ours: `ArgoniaBannerArchwardens`, `…TopalBayCompany`, `…Lampbearers`,
  `…BrammansBrethren`, `…BlackguardsHeirs`, `…SiseiXul`, `…HouseCardruhn`, `…Eelskins`, `…Chainbreakers`
  (`python -m tools.places search query "faction banner"` lists them, each with whose it is, where it hangs and
  what it replaces; records in `newworld/sources/art/faction-banners.json`). It hangs where Skyrim hangs a hold's
  banners: over the gate, in the hall behind the seat, on the keep's wall, one or a matched pair, never a row down a
  street. A place no faction holds hangs none. The Eelskins and the Chainbreakers are secret: their scratched banner
  hangs only inside their hidden room, never on a street, a door or a public room. Other secret orders (the
  Toh-Reel-Ka, the Shadowscales) show nothing.
- A carried source's banner of another power (Imperial, Legion, Stormcloak, Thalmor, a hold's, an unmarked cloth
  standing for a house) where one of ours now holds the ground is swapped for that faction's banner in place
  (`look <place> swap <piece> ArgoniaOwn.esp:<key>`), keeping its spot; where no faction of ours holds it, it is
  deleted or swapped for a plain held cloth. Every banner of ours hangs straight down: its model's rest pose leans
  27 degrees, so it is turned upright when hung or swapped in. The trade signs below are a separate set.
- Every trader the record gives hangs the sign of its trade at its door, on the board and bracket over the door or
  on a post beside it, the made trade marks on the sourced boards; never another culture's sign (Whiterun's, Riverwood's).
- Each is hung by Hang on a wall (Lights, above) and looked at from the street at eye level.

## Furnishing a room

Each room is furnished by hand inside it, for the household `place-rooms` gave it, looking from the way in at eye
level (`look <place> in <room> overview`, `at <thing> --eye`, `--lit` to judge shape). The tools are the hands
(`move`, `turn`, `tilt`, `roll`, `sink`, `scale`, `delete`, `duplicate`, `swap`, `place --within`) in a scratch session.
The shell is right first (`place-rooms`, Fitting the building outside): every piece set on a table is set again if
the table moves, so the large pieces are settled before anything goes on them.

1. **Who lives here decides it.** Read the household's people (`place-people`): trade, wealth band, culture, the
   line of story, and how many sleep here and of which sex and age. Lay the large furniture first, to set each
   part's use (beds or mats, the hearth and its pot, the table, the workbench, the store); then the small things on
   the surfaces; then a vignette or two that tells something of them (a net half mended over a stool, two cups and a
   bowl for a visitor, a sick child's mat by the fire, a drinker's jugs by his bed and his tally of debts on the
   table). The furniture says who sleeps here: one bed and two mats is a mother and her young; a double bed and a
   floor mat are a couple and their grown child; a chest of women's clothes beside a smaller one of men's tells a
   house of more women than men.
2. **One set, one band.** One culture's set and one wealth band per room, unless the household gives the reason (a
   trader's one foreign piece, a border family, a servant's cot in a rich house); a poor home may hold one or two
   better pieces, a gift or an heirloom, never a rich man's set. Sleeping follows the dwelling: a hut, a raft or a
   stilt deck over water sleeps on hammocks, mats, hay and bedrolls; over water, hammocks and mats only; a bed is a
   richer house's. Floor covers in a marsh house are reed and grass mats, reeds and woven rugs where we hold
   them, never fur: the swap pass (`place-adapt`) judges floor pelts as it judges fur bedding, with the candidates
   tool. Tableware and soft goods by culture and band: [room goods](../../../docs/design/room-goods.md), one row per culture, each
   piece marked canon, extrapolated or chosen from what we hold; take the row, and what tells that culture apart.
3. **Things stand by something.** Floor-standing things stand against a wall or furniture (within about a metre, as
   96% do in Skyrim's houses); small things go in groups of three or more on a surface or a shelf; nothing stands
   alone in the middle of the floor or in a way. Stacks lean and vary: a heap of baskets each turned its own way.
   Shelved books look read: leaning on each other, at different depths, some laid flat, broken by a bookend, a pot
   or a candle of the room's own set, never a row squared to the shelf edge. Hangings: one tapestry or banner
   design in a room, or two alternating; a great hall may hold more; each hung centred on its wall section, its pole
   and cords clear of the beams and ceiling.
4. **Seat each thing on the real surface.** Choose the spot first: a place on the surface flat enough that the
   thing's whole base rests on one face of it (`look in <room> at <surface> --top` shows the surface's real faces;
   the uneven tops of rough marsh furniture have few such spots). `look place <base> <x,y,z> --within <what it rests
   on>`, then `probe` it: its feet meet the surface with neither gap nor cut. On a sloped or uneven top, `tilt` and
   `roll` in small steps (a degree, then a tenth), dropping it again (`sink` to contact) whenever it floats, until it
   rests flat; then `at <thing> --eye` from close by on two sides: the thing's lower edge meets the surface's edge,
   with no light under it and nothing of it hidden in the surface. Turn it about the vertical last, freely. Practise
   on round and square things before bones and skulls, which need the turn first and all three axes.
5. **Soft things give, hard things never.** A sack or a pillow sinks a little into what it leans on or lies on, as a
   filled sack would, but never along its sewn seam and never into the floor so its seam vanishes; a cushion sinks
   into nothing and nothing sinks into it but a sack or a pillow. Clothing laid on a chest or a bed may sink a little,
   and its underside (seldom textured) never shows from any angle: look from below eye height. A thick rug sinks
   into the floor, a fringed one until its fringe barely clears it; nothing on a rug sinks into it, and furniture
   stands wholly on or wholly off a rug. A round-bottomed bowl or pot is first set level by its own base, then sunk
   the same small depth everywhere in the room, never so deep the surface shows through its bottom. A thing that
   lies on another for real (a pelt over a chair, a net over a rail) is placed lying, never left to fall.
6. **Scale.** A thing a player can pick up keeps scale 1 (dropped again, it comes back at 1); crates, barrels,
   chests and strongboxes are never scaled; furniture not under 0.9; baskets, urns and jars 0.9 to 1.1; sacks not
   under 0.75 (a small sack is its own piece); plants and rocks freely. To fit a rug or floor cover to its room,
   move it first, then swap it for a held one of the right size (`look swap`, the candidates tool); only a cover
   that neither move nor swap can fit is scaled by hand (`look scale <piece> <s>`, which refuses furniture, standard
   containers and what a player picks up), and within Skyrim's own range so the weave does not stretch: 0.9 to
   1.5 (nine in ten of the 295 rugs in Skyrim's interiors we hold; never past 2.1, its largest). A source's cover
   already scaled past that is drawn back toward it, never further out.
7. **Lights in a room.** The room's own fixtures carry its light (Lights, above). Light many small sources rather
   than one strong one, so every piece of furniture is lit by at least one: a hanging lantern lights the room, a
   candle its table, a lamp the gaps between; a settled room is warm, a ruin or a cave is lit sparingly and left
   dark between lights, for the player's torch. Keep a thing a hand's breadth off a flame or a lamp's glass (a pot
   pressed to a candle reads as burning). Skyrim's own rooms light sparingly: a median six lights in a room, two of
   them casting shadows, and never more than four shadow-casting lights or six lights in all reaching one spot (63
   vanilla interiors measured); a room of ours keeps within that, and `interiors check` names a spot past it. The room's ambient
   light and fog are its lighting template (`place-rooms`, Cell settings); judged lit in the studio's night view,
   light itself is the owner's in-game call.
8. **Keep it walkable.** The way from the door to every bed, seat and work spot stays open (`in <room> walk door
   <thing>`, `playwalk --rooms`); a moved piece that blocks the room's walking mesh is moved again (`place-streets`,
   A room's walking mesh).
9. **Check, then look.** `python -m tools.places interiors <place> check --space <room> --session` names every
   floater, every hard thing cut into another or into a wall, every loose thing alone, every ruled row, every
   piece scaled against the rule of 6, every furniture piece half on a rug, two copies of one book or more than
   three books in a home, more than two tapestry designs, a kit's shell piece off its grid, and a light whose spot too many lights reach;
   mend each. It also
   says whether the room holds more pieces than nine in ten of Skyrim's own interiors (`over_refs`: then thin it, or
   split a great room in two cells) and whether it has a north marker. `interiors <place> alike` confirms the room
   is no copy of another. Then the hand-over look for a room (`place-look`, The hand-over look: a room); commit the
   session (`look commit`) room by room.

Never copy a whole arrangement from another room or source (take single pieces, never a set laid out); clutter
only as the household needs, judged by eye against Skyrim's comparable rooms, never to a count. Never build a piece
we lack out of others (chairs bled through a wall to make a shelf, a heap of small rocks for a stair): take another
held piece that does the job, or name the gap to the lead.

## Collision boxes and triggers

The baseline carries the source's collision boxes; `draft primitives` keeps one that touches a kept piece (a
balcony wall, a doorway plug) and drops one that met only the source's ground or a pruned piece (look with
`--helpers`). A wall for a ledge people would fall from is added with its own reason. A trigger whose script reaches no kept piece is dropped; a trap's trigger
stays with its trap. The build's `primitives` check enforces both.
