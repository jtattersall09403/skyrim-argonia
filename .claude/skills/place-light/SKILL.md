---
name: place-light
description: A place's light and fire - the source's lights kept with their fixtures, a room lit as Skyrim lights its kind (template, each light's strength, no more than six reaching a spot), light on what we add, rope lanterns hung from the Hist and its trees, a camp fire with its spit, pot, seats and stall, a town's forks and lanes by night; every glow from a fixture and every fixture lit. Use when a light, a lantern, a fire or a room's light is placed, judged or missing, including a lantern floating in the air.
---

# Light and fire

Stages: `lights`, `hang`. Part of step 9 of the place path ([place-system](../place-system/SKILL.md)); each stage runs on the place as it stands (`draft <stage> <place_id>`) and is then looked at; what the baseline carried from the source (its lights with fixtures, its lanterns) stays as it came.
Things are put in position as [place-look](../place-look/SKILL.md) (Placing a thing) says.

## The fittings already there

The first step of lighting any place, indoors and out, kit-built or carried, before a light is added:

1. **A kit's fires come first.** In a place built from a kit, the intake lays the flame and the light of every hearth,
   bowl, forge, candle and lamp the kit built (`place-kit-interiors`, Fires; the outside's, `place-kit-finish`). They are changed in the kit's row and laid
   again, never by hand here, and they count in the six lights to a spot.
2. **List every fitting already there**: the kit's own lamps, lanterns, sconces, braziers, hearths and candles, a
   carried room's maker's, a source's street lights; `python -m tools.places fittings <place> [<space>...]` lists each (its base, where, `lit_form`, and `light`: the
   placed light within 128 units, or null), with a tally; `--unlit` lists only those lacking either.
3. **Light each one its users would have burning, in both senses.** It looks lit: the lit form of its base (the
   flame, glow or lit-candle piece its maker uses, never the unlit mesh). It gives light: the light Skyrim pairs
   with that fixture, at its measured offset (`light_pairs.json`, below).
4. **Leave one unlit only for a reason the plan gives** (an abandoned place, a wreck, a store by day), written on its
   row.
5. **Then add** new lights where the plan still needs them (Lights, A room's light, A fork by night).

The check is `fittings` again: it exits 1 while a fitting lacks its lit form or its light; each one left so for the
plan's reason is written in the plan, none unaccounted.

## Lights

- A light belongs to its fixture: the nearest lantern, sconce, window or fire within 128 units in the source. It
  stands at its source offset and goes when the fixture goes; `draft check` fails a light more than 16 units off.
- What we add is lit as Skyrim lights it: an added forge carries LightForgeFire01 in its own frame (`draft check`
  fails an unlit added forge); an added smelter or alchemy lab carries none. A town's streets on a way in are lit as
  [town-approaches](../../../docs/design/town-approaches.md) says (a lamp post, brazier or lantern every 30 m at most,
  and at each threshold and junction; its forks and lanes as A fork by night says); other added walks and steps at the
  rate the source lit its own, usually none.
- A thing a player comes for at night (a held captive's cage, a quest thing out of doors) stands within the light of
  a fixture of the place, lit from dusk as the place's own fires are.
- Every light source we add carries its light: a candle, chandelier, sconce, brazier, fire, forge, glowing crystal or
  anything else the measured pairing holds (`tools/places/light_pairs.json`: what Skyrim, its DLCs and our source mods
  place with a light beside it, that light and its offset in the thing's own frame). The `lights` stage, `look place`
  and the studio's Add things all add it, seated on the thing; `draft check` fails an added source without it. A thing
  that looks lit but was never placed lit takes the light of the measured thing of its class nearest its size, at the
  flame or glow its own mesh shows; one named an unlit variant, or not a source at all, gets none, and so does a
  mushroom its makers placed three times or more and never lit (a plain one, not a glowing one). Whatever `look place`
  adds, read its light row in the output: a light on a thing that does not glow in the game is deleted at once.
  A new source plugin is measured again (`ArgoniaPlacesBuild lightpairs`, then `python -m tools.places.light_pairs`)
  before its things are added. A regeneration keeps the committed row of every base a place already sets and lists
  each it kept with the row it would have become; change one only by editing its row after looking at the places that
  set it, so no place's light changes unseen.
- A sconce, torch holder, shelf, sign or banner hangs on a wall: in the studio Hang on a wall and a tap on the face
  (or tap a wall when adding one) puts its back on the wall's real face, turned to face out, seated on that wall.
- Every glow has a fixture in view and every fixture glows: a lit shell, a white streak on a post or a glow at a
  wall's foot with no lamp or fire is a light to move onto its fixture or take out.
- A light shaft (`FXAmbBeam*`, a sunbeam through mist) hangs as Skyrim hangs it: its origin is its bright top, at
  the opening or the canopy, and its faded foot reaches the ground (`probe` gives the foot's height over the ground:
  raise the shaft until it is 0). One sunk with its origin near the ground puts its bright core at eye level, a white
  glare with no source. The studio does not draw it (`look undrawn`): place it by the probe and judge it in the game.
- Daylight in a room comes through a window the player sees: a lit pane in the wall, with its window light, which
  carries the `emittance` of Skyrim's sunlight (`Skyrim.esm:07548E`, or `075492` for a white one: full at noon, a dim
  blue at night, as 130 of its 138 window lights do), or the room is brightest at its windows at midnight; a room
  with no opening (a mud dome, a root cave) is lit by its fixtures alone.
- The mud hut's amber panes (`MudHutWindow01`, `MudHutWindow02`) carry a back-light map and glow by day as by night:
  use them small and sparingly, in a wall, never as a roof dome.

## A fork by night

A town's ways are lit as Skyrim's walled cities light theirs, measured in Riften and Solitude: the next street light
10 to 13 m on at the median and never past 26 to 29 m; a walked spot's nearest light 7 to 9 m at the median and 19 m
at nine spots in ten; at most 1 to 3 lights reaching a walked spot. No two of Solitude's 28 street lights are nearer
than 588 units (8.4 m): where lanterns stand closer, as a pair at a stair's foot, each has its glass aglow and one of
them the light, or the wall between them burns white.

1. Measure the place's ways the same way: the gaps from light to light along each named way, a fixture within 8 m
   of the way counting as lit. Light only the dark runs.
2. At a fork where a stranger must choose, stand a fire beside its direction post (`place-streets`, Direction posts in a town), clear of the
   post's boards and of every door, so its light falls on the boards. The fire marks "choose here" and nothing else.
3. Along a lane's dark run, set a smaller light of the town's own kind, unlike the fork's fire, so a walker reads
   "the way goes on" against "choose here". Each stands at the lane's edge on the verge, off the walk (its corridor
   plus 45), no more than 24 m from the next light, so each is seen from the last.
4. Choose each fixture from its mesh profile, never its name: a hanging lantern (a hook, a rope and a cage, its top
   the hook) hangs from a limb, beam or arm and is never stood on the ground; a standing fire stands on level ground
   with every foot on it (`draft check` fails feet in the air); a pole stands at a scale its maker uses.
5. In a Root-Folk town the fork's fire is the Xanmeer standing fire (`King of the Murkmire.esp:056D2E`); the lane's
   light is a torchbug jar (`King of the Murkmire.esp:0C1EC5`) on the top of the mud-hut walkway pole (`01FA38`, at
   its maker's scale 2, its top 270 up), the jar seated `on` the pole and its light on the jar. Never another
   culture's street lamp.
6. Measure again after laying (the gaps, the nearest light from walked spots, how many reach one), and look from
   each way in: one lane with its lights in a row, one fork with its post and fire.

## A room's light

A room is lit as Skyrim lights a room of its kind, by its fixtures alone, each light carried by a lamp, torch,
candle, chandelier or fire a player sees:

1. **The template.** The room's ambient, directional light and fog come from a lighting template of its kind. A
   carried room keeps its source cell's lighting, and a room added from another source keeps its own source's, unless
   its `space.json` sets `"light"`: a lighting template's form key (the cell takes every field from it), or an object
   with `"template"` and any of `"ambient"` and `"directional"` (`[r, g, b]`) and `"directional_fade"` (0 to 1) written
   on the cell itself. A room grown new, and a carried room whose source names no template (its ambient then falls back
   to the cell's own fields, often a placeholder white that reads in the game as a blown-out room), takes in `"light"`
   the template of a room of the same kind and light from what we hold (a lit house, a dark cave, a lived-in cave where
   people trade, a ruin), never none and never one colour for ambient and fog alike. Skyrim's own interiors use one
   house template for most homes and a cave or a ruin template for dungeons; a lived-in cave takes the Ratway's and
   Ragged Flagon's (`Skyrim.esm:05C734`, ambient 34,31,19), dark between its lights. The template alone never brightens
   a room; a room that reads bright and flat in the game has too many or too strong lights, not a wrong template.
   - Directional light is low (median 80 of 255 in the 63 vanilla interiors we hold), so the room's own lights do the
     work. A room whose source throws a hard directional light and sharp shadows is softened with a dim directional
     (about `[40, 36, 30]`) and a low `"directional_fade"` (about 0.2), its warmth left to its fixtures.
   - No sky: the build clears ShowSky, UseSkyLighting and the sky region of every room, since a carried hut's thatch and
     gaps let the sun and a sky hole in, unless its `space.json` says `"sky": true` (a roofless ruin, as the
     Labyrinthian maze).
   - A room's daylight has a cause the player sees (a window, a door left open); a room with no window takes no sun
     streak and no leaf shadow: its template's directional light casts no pattern. Every light has its fixture in view
     (Lights).
   - Judge it in the studio's night view, and in the game on the walk (`place-walk`).
2. **Each light's strength.** Read every light the room carries, the source's among them: its base's radius
   (`out/places/catalogue/lights.jsonl`) and fade (the base's record). Skyrim's lived-in caves (the Ratway, the
   Ragged Flagon, Embershard Mine) light by torches and candles of radius 256 and fade 1.0, a hearth of 512. A
   whole-room light with no fixture or hung high over the floor (Whiterun's `WRFireLightNS`, radius 768, fade 3.0)
   is taken out, or swapped for its fixture's measured light (`light_pairs.json`: a horn-candle chandelier carries
   `FarmInteriorLight01`), one per fixture; a street candle's light (`SLightCandleStreet01`, fade 3.0) indoors
   becomes `DefaultCandleLight01NS`, an outdoor torch's `DefaultTorch01NS_Fast`.
3. **How many reach a spot.** No spot a player walks up to is reached by more than six lights, four of them
   casting shadows, as no spot of Skyrim's 63 measured interiors is; a cluster of candles carries the light of one
   or two of them, not one each. The draft check (15h, `interiors.lit_spots`) names each thing whose spot at eye
   height more lights reach.
4. **What a player comes for reads.** Each trader's stall, each work spot and each table has a fixture near it
   whose light falls on it; the dark lies between them.

Light is judged by the walker in the game; the studio's lit view is no judge of it.

## Hanging lanterns

A place's Hist and the trees within 15 m carry King of the Murkmire's rope lanterns (`DLC2DarkElfLantern05Rope`,
`04Rope`, self-lit), 1 to 5 per tree (`newworld/sources/dressing/kinds.json`), each on a hang point of the tree's
mesh, seated `on` the tree and switched by the tree's enable parent; a dead twin (enabled opposite to its parent)
carries none, since no one is left to hang them in the ending that shows it. Run `draft hang <place>` (dry run:
`python3 -m tools.places.draft.hang <place>`) after a tree is moved, turned or swapped. A lantern floating in the
air means its tree moved: `look probe` it, then `draft hang`. `draft check` fails a lantern not on a limb of its
tree. A source's own hanging lanterns come with the baseline.

A Hist's lanterns, sap pool and clutch in each quest state are [place-story](../place-story/SKILL.md)'s (Quest states).

## A camp fire

A fire is one set, laid and checked whole (`tools/places/draft/fires.py`):

- **Off the ways.** The fire with its spit, pot, seats and stall stands beside the way, near enough that its light falls on
  the tents, never in it ([place-streets](../place-streets/SKILL.md), Walks first).
- **The hearth.** A base that reads as a hearth: a ring of stones, the burner `ALPAFurnWoodBurner01`, the oven
  `ALPAFurnWoodBurner02`, or Bethesda's `Campfire01LandBurning` or `Campfire01Burning`, which carry their own rocks,
  logs and flame.
- **The flame in its hearth.** A kit's own hearth or bowl has its flame from the intake (above); this is for a held
  hearth we place. A flame stands only in its burner, hearth, ring or fixture, never against a bare wall
  and never under cloth (a banner, an awning) within its flame's height. A flame model carries an ember disc at its
  foot, and the disc lies in its hearth: on
  the burner's bowl or the oven's floor, never wider than the hearth and never floating over it. Take the flame's
  scale, place and height from the maker's own fires on the same hearth, measured from the built game files, never
  from a flame at scale 1. King of the Murkmire's: on a burner at 1.1, `FXfireWithEmbersLogs01` at 0.49 on the
  burner's origin, 45 units over it (at 1.2, 0.58 and 49); in an oven, the flame on the oven's floor inside its mouth
  (`FXfireWithEmbersLogs01` at 0.7, 51 units in front of the oven's origin and 77 over it), the wood stacked beside
  the oven, never in its mouth. On a ring with no flame of its own, the flame at its middle, its disc inside the stones.
- **Stands clear of it.** Every spot a person takes by a fire (a warm-hands or sitting marker, a watch's patrol
  point, a work or routine spot, a quest person's spot) stands 56 units (0.8 m) clear of the hearth's stones and
  logs, measured from its real triangles, never inside the ring; nearer, the game stands them in the fire
  (`fires.stand_faults`, in `draft check`). The cook at her pot stands at its own marker (below).
- **The light and the embers.** The light at the flame's measured pair offset (`light_pairs.json`), the embers'
  sound at the flame. A fire pit's light or embers with nothing burning is no fire.
- **What cooks, the Skyrim way.** A cooking pot is made to hang (`SpitPotOpen01` is hinged to its hook), so it hangs over its own
  fire, indoors and out, never beside one and never on a floor or a table, a great pot too; a room with no fire has a bin or a jar in
  its place. Skyrim hangs it on its spit over a
  small fire on a flat stone under the pot's bowl (CookingSpitSm01 over CookingStone01, `FXfireWithEmbersLight` at
  0.6, 24 over the stones, under the bowl of 37 of its pots), and that cook fire often stands near the camp's big fire or a hall's fireplace; a fire spit stands over its camp fire. Ours is the same with the narrow Argonian stand over the same CookingStone01, at
  0.68 so that the stone lies between the stand's legs (the stand is iron alone, whatever its editor id says): `fires.cook_fire` lays the stand and the pot on one origin, the spot where the cook stands (the pot's
  furniture marker is its origin, facing the bowl 46 ahead, entered from behind), and the small flame on the stone
  under the bowl with its light and embers. A cook's work stop is the pot itself (`at.ref`), so she stands at its
  marker and stirs. A pot with nothing burning under its bowl is wrong everywhere: stood by a burner, an oven or a
  camp fire, or with no fire at all.
- **Aboard a ship nothing burns, so nothing cooks.** No ship of Skyrim's cooks below deck (the Katariah, the Dainty
  Sload and the Red Wave have no pot; the Strident Squall's crew cook ashore at a camp fire). No flame, burner, camp
  fire, pot or spit of ours is laid in a ship's or a barge's rooms. A ship's cook works as Skyrim's cooks work at a
  kitchen table: she stands behind her table with its food, ladle and pot as dressing, at a `BrowseIdleMarker` facing
  the table (its idles IdleExamine and IdleStudy; Bethesda's choice at the kitchen tables of the Blue Palace, Understone
  Keep and the Thalmor Embassy, where it stands among the food), her work stop on that marker. A brazier on an open
  deck, for warmth, is a standing lamp and is allowed there.
- **Under it.** Bare ground (`place-grounds`, Bare ground), never deck planks: a fire on a deck stands on a clay or stone
  hearth piece.

`draft check` fails, in the grounds and in every room, a flame with no hearth base within 64 units, a flame on
planks with no hearth piece under it, a pot of ours with no flame of its own within 20 units of its bowl, a fire spit of
ours with no fire within 60 units, any fire, pot or spit of ours in a room aboard a ship or barge (by the room's name or source), a flame of ours whose ember bed, by both meshes' real triangles, reaches
past its hearth's outline (more than 8.5 of its points in a hundred: the maker's own put at most 5 past, spark quads)
or floats more than 6 units over the hearth's triangles under it (the maker's lie within 4), a fire with nothing
under it (its base more than 24 units over the ground or a deck), a camp fire's light or embers with no flame
beside it, and a standing lamp (a brazier) with a foot on nothing, by its real triangles. A lamp's own flame is
tested by the lamp's feet, not as a fire. A kit's fire is tested by what lies under its bed, whatever model that is
part of: the bed within 6 units of the surface, and its rim held all round or hidden by the wall or rim it meets,
and nothing over it lower than its flame. A place's `cooks_owed.jsonl` lists the pots and fires its own agent
still owes to the Skyrim way: lay each again (`cook_fire` in
`tools/places/draft/fires.py`) and strike its row; the check names a row whose pot is laid right.
