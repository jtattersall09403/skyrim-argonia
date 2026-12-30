# How Skyrim makes water, measured for the people who build our kits

Measured on 30 December 2026 from the files of Skyrim and its four official add-ons, and from the mods we depend on. It is
written for somebody who builds a kit and cannot open those files. A distance is in game units: 70 units are one metre, and a
person is about 128 units tall. "Not readable" means that no file answers the question; those questions are the trials at the
end of section D.

Start with the twelve recipes, then the rules in section D. The other sections are there to look things up in.

| Table beside this page | What it lists |
|---|---|
| `water-falls.jsonl` | twelve falls taken apart, every piece with its position from the top piece |
| `water-held.jsonl` | the 236 water pieces we already have, with sizes, the shape of lip and foot, facing, speed, colour and the scales used |
| `water-models.jsonl` | 240 of the game's models with every sheet, its movement and its particles |
| `water-placed.jsonl` | how high each piece stands over its water, how far falls overlap, and how they are scaled and tilted |
| `water-types.jsonl`, `water-planes.jsonl` | the 73 water types with their colours, and the water planes that mods add |
| `water-textures.jsonl` | 266 textures with their sizes and how many models share each |
| `water-history.jsonl`, `water-rulings.jsonl` | our own past water faults, and the rules in force |

The scripts are in `tools/water/`. A later study, `water-types.md`, covers the colours of open water, and `moving-things.md`
covers water that rises.

## The five things that matter most

1. **A fall is a group of pieces, never one model.** The middle group has 9 pieces and 34 separate draws. The falling sheet
   hides nothing by itself: rock, foam and spray hide its top and its foot.
2. **The falling sheets go far below the water.** A tall fall's foot is typically 340 units under the pool, and the pool's
   surface cuts it off. A basin under a held fall needs that depth, or a shorter piece.
3. **Water is only wet where its model says so.** The common water plane is wet for 1,024 units below its surface at scale 1.
   Eleven placed models, among them the horse trough and all of Whiterun's channels, have no wet volume at all.
4. **The speed we see is the model's stretch times the texture's speed.** Falls move at about 200 to 500 units a second. If a
   builder stretches a mesh without changing its texture layout, the water speeds up with it.
5. **Our game does not draw Skyrim's own falls.** The Black Marsh and Valenwood mod replaces 33 of the 240 models with
   its own copies. Six of those copies ask for a texture that nobody ships (section C).

---

## B1. Twelve falls as recipes

How to read a recipe. The top falling piece is the origin. Positions are (right, back, up) as that piece faces: a negative
second number is out in front of the fall, where the water lands, and a negative third number is down. "Turned 180" means the piece
faces back towards the fall. The full lists, with every tilt and every sound, are in `water-falls.jsonl`.

The falling pieces share one plan. Their origin is at the lip, they face their own -Y, and the water runs down.

### 1. The simplest tall fall: the Reach, one sheet into a river (5 pieces, 22 draws)

| Piece | Position | Scale | What it does |
|---|---|---|---|
| FXWaterfallThin4096x256 | 0, 0, 0; leant 3 degrees | 1.0 | the whole fall; its foot is 948 under the river |
| FXCreekFlatLong01 | 130, 1220, 145 | 1.0 | the stream that arrives at the lip, with its own bed |
| FXLargeSplashChurnWater | 7, -206, -3653 | 1.17 | the boil where it lands, 7 over the river |
| FXRapids | -122, -933, -3689; turned 180 | 1.48 | foam running away |
| FXrapidsBig01 | -254, -1864, -3699; turned 195 | 0.84 | broader foam further off |

Sounds: a stream at the lip, a medium splatter half way down, a large splatter at the foot and rapids 1,700 units downstream.
Behind the fall are two cliffs and one wet rock. No lights.

### 2. A small fall on a cliff: Dragon Bridge (4 pieces, 17 draws)

One FXWaterfallThin512x128 at scale 2.16, leant 3 to 5 degrees. A long small splash stands at its foot (-1, -122, -1006) at scale
1.47. Below it a creek piece with rocks (73, -99, -1110) is tipped 16 degrees and scaled 1.89, and a light mist blast
(92, 154, -1168) stands behind. There is one small-fall sound half way down and one tall-fall sound at the foot. One large rock
stands behind. This is the cheapest complete fall we found.

### 3. A small fall in a cave room: Bleak Falls Barrow, the word wall (4 pieces, 20 draws)

Two FXWaterfallThin512x128: one at the lip at scale 1.93, and one at (-158, -520, -262) that carries on down at scale 1.0, turned
211. A creek piece feeds the lip from (-443, 1604, 197) at scale 1.56, and a creek with its own water surface
(WaterCreekDeepInterior01) receives it at (-488, -1299, -254). The two falls overlap by more than half of the upper one's length.

### 4. Two falls side by side in tiers: Bard's Leap (33 pieces, 155 draws)

| Piece | Position | Scale |
|---|---|---|
| FXWaterfallBodyTall02 | 0, 0, 0; leant 14 back | 1.11 |
| FXWaterfallBodyTall | -684, 43, -12; leant 15 | 1.18 |
| FXWaterfallBodyTall02 | -643, -330, -807; leant 10 | 1.03 |
| FXWaterfallBodyTall | -495, -562, -2803; leant 2 | 1.42 |
| three FXrapidsFallsLine01, turned about 180 | -99, 624, 204; -485, 674, 203; -952, 644, 196 | 1.0 |
| FXrapidsRocks01 | -211, 1039, 144 | 1.0 |
| skirts of spray | -748, -486, -740 and -522, -762, -2698; tipped 33 to 37 | 0.81, 1.0 |

Two wide falls start side by side, 684 apart, which is three quarters of a fall's width, so their edges cross. The second
tier begins 807 down, where the first falls are still running. Seventeen small splashes sit at scale 0.76 to 1.43 wherever a rock
breaks the sheet. White lines lie flat on the upper river, 620 to 670 units before the lip, and turn the calm river
into a fall. Ten sounds, placed from top to bottom.

### 5. Low, wide and sloping: Ivarstead (14 pieces, 53 draws)

Two FXWaterfallBodySlope at (0, 0, 0) and (569, -50, -70), scales 1.02 and 0.91, turned 5 degrees apart. The one on the
right begins 70 lower. Upstream (346 to 1,156 back) are two white lines at scales 1.35 and 1.58 and a wide foam sheet. Downstream are two white
lines at about -1,400 to -1,580, a skirt at (416, -782, -263) and rocks with foam at (308, -1225, -377). The lower river is a placed
plane, Water1024RiverFlowNE, at (252, -1423, -235), turned to run away from the fall. Eight sounds.

### 6. A very tall fall made of six sheets: Valtheim Towers (43 pieces, 175 draws)

FXWaterfallBodyTall02 at scale 1.93 is the core, with FXWaterfallBodyTall at (965, -166, 53) beside it. Two
FXWaterfallThin4096x256 lie in front at (588, -908, -491) and (508, -734, -552), turned 46 and 61 degrees; two sheets of FXWaterfallThinSpray2048
hang in front of the lower half at (473, -1214, -2802) and (-240, -1216, -2928), turned 62 and 306. Seven white lines and foam sheets lie on
the river above. Seventeen sounds, one about every 600 units of height. Wet rocks stand in and round it.

### 7. A fall through a built city: Markarth (31 pieces, 140 draws)

The top falls are ordinary: two FXWaterfallThin2048x128 (-3136, -484, 2200) and (-3046, -715, 2194), 250 apart. They land in a small
basin at 719. There, a FXWaterfallThinSheet and two thin 512 falls pour out of the basin's openings, and a tall body at (-2854,
-545, 672) carries it down. At the basin's surface are two ripple rings at scales 0.29 and 0.41 and two skirts at scale 0.25, each
4 units over the plane. Below, three models made for this city alone (MarkarthWaterfallCliff02, 03 and 04) follow the cut
rock, and one made for its channel (MarkarthWaterSystemStream) runs through it.

### 8. A cave fall that changes direction: Bleak Falls Barrow, the great cave (13 pieces, 63 draws)

A thin 4096 fall at the lip has a thin 2048 beside it at (-216, 19, 6), scale 1.3, turned 22. A spray sheet stands at (-410, -38, -2225),
turned 277, beside the lower half. A second fall begins 2,562 down on another ledge at (555, 1277, -2562), scale 2.7, and two
short falls step it down to the floor. Skirts are at scale 0.44 and 1.0. Two creek pieces and two WaterCreekDeepInterior01 carry the water off.
The light at the top is a sunlight lamp and its bounce, colours 235,250,254 and 182,247,252.

### 9. One fall in a grotto with one plane: Eldergleam Sanctuary (10 pieces, 30 draws)

FXWaterfallThin4096x256 at scale 1.04. The pool is one Water1024 at scale 3.2, centred 927 in front of the fall and 3,975 below the lip. The
fall goes 790 under it. A ripple ring at scale 1.22 lies on the pool at the same height, 198 in front of the lip. A long small splash
lies beside it at scale 1.91, and a mist blast is laid on its side. Three beams of wet mist at scale 2.25 cross the shaft of light.

### 10. Falls round a deep pool that a player drops into: Kagrenzel (20 pieces, 65 draws)

The main fall is a thin 4096 at scale 1.0. A second run beside it is five pieces: thin 2048 (1778, 290, -49), spray 2048 (1846, 327, -1643),
thin 2048 at 0.7 (1562, 581, -1790) and at 0.92 (1238, 493, -2696), each starting 150 to 1,600 units after the one above. The pool
is one Water1024DefaultIntWaistStill at scale 5.46. A churn at scale 1.39 is under the main fall, 5 over the plane. There are ripple rings at 0.95 and 1.37,
drip splashes at 2.17 and four low mists on the water. A blue lamp (121, 203, 234) lies near the surface. There are two pairs of a
near and a far fall sound.

### 11. A curtain of falls: Darkfall Passage (19 pieces, 44 draws)

Four FXWaterfallThin2048x512 at scale 1.63 stand in a row at x = 0, -609, -1191 and -1708, all at the same height and facing the same way.
They are 517 to 609 apart, and each is about 1,410 wide with its spread foot, so they cross. A fifth fall, turned 90, starts at the pool below. The pool
is Water1024Murky at scale 2.71. This is the pattern for a wall of water. Every one of the four sheets is the same model, so
the movement repeats; their sideways offsets differ only by the placing.

### 12. A fast underground river: Darkfall Cave (9 pieces, 29 draws)

The upper river is DLC1Water2048x1024WaterFastFlow at (-85, 3808, 47), scale 3.59, turned to run to the lip. On it lie DLC1FXFasterFallsLine01
(46, 959, 62) and DLC1FXFasterRapids01 (-102, 1315, 59), each at scale 1.0. They move at 437 to 834 units a second against 66 to 262 for the ordinary ones.
The fall is a thin 2048x512, then a churn at 1.41, a fast rapids turned 90, and the lower river, a plane of the same type also turned 90.

### What the falls have in common

These counts come from 269 groups of touching pieces that contain a fall; 126 of them are indoors. "Has one" is the share of groups with at least one such piece.

| | Taller than 1,500 units (144 groups) | 600 to 1,500 (74) | Under 600 (51) |
|---|---|---|---|
| Water sounds near it: has one / middle count | 93% / 6 | 89% / 4 | 80% / 4 |
| Low mist | 57% | 55% | 51% |
| Ripple ring | 42% | 58% | 35% |
| Skirt of spray at the foot | 49% | 57% | 8% |
| Small splashes | 48% | 54% | 49% |
| Boil (churn) | 37% | 22% | 25% |
| White line above the lip | 28% | 50% | none |
| Lamp within 1,000 units: has one / middle count | 58% / 1 | 38% / 0 | 94% / 3 |

- **How big a group is.** The middle group has 9 pieces and 2 falls; 102 groups have one fall; one in ten has more than 28 pieces. Middle cost: 34 draws and
  6,600 triangles; one in ten costs more than 113 draws.
- **How the top is hidden.** The lip of a see-through sheet is at a half of full strength or less, mostly between 0.1 and 0.4, so its edge hardly shows.
  Rock stands in front of it, or a white line, a creek piece or a mist blast lies over it. Behind the lip the river's surface is
  about 27 to 43 units above the origin of the wide falls (middle figure), so the sheet starts under the water that feeds it.
- **How the foot is hidden.** The see-through sheets of a thin fall fade to nothing at the foot. The solid sheet and the foam of a tall body do not fade (they are still at 0.55 to full strength), so only the pool hides them. In both kinds the foot goes under the pool, and a ring, a churn or a skirt covers the line where it enters.

---

## B2. Each kind of water

The figures below are for the game's own model at scale 1. "Placed" is how many times it stands in the game and in how many
places. Speeds are over the surface, in units a second.

### Still water of a cell

A cell record gives one height and one water type. Out of doors that is the river or the sea (type DefaultWater for Tamriel).
Of 759 rooms, 238 are marked as having water. 175 rooms contain placed planes, and all 175 carry the mark as well. Of the 238,
35 have only the cell's own height, 73 have only planes, and 102 have both. In those rooms the cell's own height is
almost never at the visible planes: 4 planes of 527 lie on it. **So the visible water in most of Skyrim's rooms is a placed plane,
in a room that is also marked as having water.** What the game does with a plane in a room that lacks the mark is not readable: Skyrim never does it.

### Water planes with a type of their own

An activator record (ACTI) joins a flat model to a water type. The planes are Water1024 (1,024 square, 128 triangles, 1 draw,
858 placed in 163 places), Water2048, Water2048x1024, Water512, WaterPuddle01 (303 by 352) and WaterPuddleLong. Each has the water shader and
no texture of its own; the water type gives colour, waves and drift. Water1024 is scaled from 0.09 to 10, with a middle figure of 1.0.

| Plane | Wet volume below its surface at scale 1 |
|---|---|
| Water1024, Water2048x1024, Water512 | 1,024 deep |
| Water2048 | 2,048 deep |
| Water1024Anim (4,096 square) | 3,572 deep |
| WaterPuddle01, WaterPuddleLong | 221 and 205 deep |
| The TundraStream bends | 54 deep |
| Markarth's mill pond and Warrens | 779 deep |
| Kagrumez control ring | 351 deep |

The volume is a separate box in the file, on collision layer 11, "phantom" type. It scales with the plane. It is not the visible sheet.

**Planes may overlap at one height.** 236 pairs of planes cross at exactly the same height; in 227 of them both planes have the same
type. That is how Bethesda fills an odd shape with squares. 37 pairs lie less than 8 units apart. Two different types at one
height cross only 9 times, all kinds of creek and river. No plane is ever tilted.

### Flowing rivers

A river out of doors is the cell's own water with a flowing type. The type's record gives the drift: three noise layers,
each with a direction and a speed. In the special edition 613 cells of Tamriel also have a flow map, one picture a cell, listed in `water-types.md`.
A plane drifts by its type too: RiverWaterFlowNE (63 planes), CreekWaterFlowSW, DLC1WaterFastFlow. There is one record per compass
direction. 186 references carry a current of their own on the reference (XWCU), of which 59 are Water1024RiverFlowNE; the middle strength is 1.2. Tundra's streams are
modelled pieces: TundraStreamBend01 (1,829 by 1,709) and TundraStreamStraight01 (863 by 2,410) with water on top.

The public description of a water type calls its linear velocity the direction that "actors/objects are pushed while interacting" with
it. How strongly a player is pushed is not readable. We promise no current to any place.

### Falling water

| Model | Width x depth x height | Triangles / draws | Placed / places | Speeds |
|---|---|---|---|---|
| fxwaterfallbodytall | 926 x 913 x 1,126 | 1,476 / 4 | 118 / 11 | 218, 350, 404 |
| fxwaterfallbodytall02 | 1,097 x 1,365 x 2,768 | 1,620 / 6 | 25 / 4 | 311 to 592 |
| fxwaterfallbodyslope | 878 x 1,477 x 717 | 964 / 5 | 98 / 8 | 296, 361, 472 |
| fxwaterfallthin4096x256 | 796 x 1,144 x 4,646 | 564 / 4 | 54 / 17 | 341 to 572 |
| fxwaterfallthin3096x256 | 654 x 937 x 3,033 | 464 / 4 | 29 / 12 | 228 to 511 |
| fxwaterfallthin2048x512 | 867 x 713 x 2,314 | 564 / 4 | 53 / 17 | 306 to 463 |
| fxwaterfallthin2048x128 | 398 x 571 x 2,322 | 564 / 4 | 118 / 40 | 235 to 386 |
| fxwaterfallthinspray2048 | 1,258 x 1,029 x 2,136 | 420 / 5 | 68 / 18 | 197 to 660 |
| fxwaterfallthin512x128 | 165 x 142 x 528 | 412 / 3 | 228 / 51 | 231, 236 |
| fxwaterfallthin512x64 | 110 x 141 x 527 | 254 / 2 | 10 / 3 | 227 |
| fxwaterfallthin256x128 | 146 x 133 x 308 | 332 / 3 | 17 / 5 | 261 |
| fxwaterfallthin128x128 | 137 x 123 x 178 | 292 / 3 | 38 / 11 | 111, 248 |
| fxwaterfallthinsheet | 665 x 94 x 912 | 320 / 4 | 7 / 6 | 133 to 369 |
| fxwaterfallthinleak | 41 x 118 x 236 | 80 / 2 | 32 / 9 | 165 |

There are two ways of making them.

- **The three "body" falls** have a solid inner sheet and foam drawn over it. The inner sheet uses the ordinary surface shader with
  fxwatertile01, a normal map, a sky reflection and a mask, and is not see-through. Over it lie one to three foam sheets (fxwhitewater01,
  fxfluidtile01) and a cloud of particles. They are STAT records, and have a solid convex hull that stops a player.
- **The thin falls** have no solid part: two crossed see-through sheets of fxfluidtile01, on the longer ones a third sheet that
  always turns to the camera (vaportile01), and a particle system. They are MSTT records. The 2,048 and longer ones have a hull at
  the lip; the short ones have none.

**How the movement is made.** A controller slides the texture along the sheet. It has two keys, 0 at the start and a negative whole number at the end (-1 on most, -2 and -4 on some), evenly
timed, looping. A whole number is a whole number of tiles, so the start and end match and the loop has no jump. That holds for 171 of 173
such tracks on falls, rapids and churns; the other two differ by 0.0002 of a tile or less. A second, slower controller moves the
texture sideways, and a third stretches it by a few hundredths, so the pattern does not look mechanical. On the falls a loop lasts 2.3 to 8.3
seconds down the sheet, and 7 to 67 across it.

**Particles.** The tall body gives off 30 a second that live 2.5 seconds, 102 at most, at a speed of 210. The thin 512 fall gives 36 a second for 2
seconds, 82 at most. The thin 4096 gives 15 a second, but each lives 11.7 seconds, because it falls the whole way. All are pulled down at
135 to 540, and each has a distance setting that thins it out far away.

**Far away.** Only the three body falls have a far model: 84, 58 and 70 triangles, 1 draw, ordinary shader, **no movement**. It is set on
their "_static" records. Thin falls, rapids, rings, splashes and planes have none, so beyond the loaded cells a thin fall has nothing standing for it in its record.

**Placed scale and tilt.** Of 902 placed falls, 78% are between 0.7 and 1.6 of their own size. The largest are 3.65 (body) and 4.81 (thin 512). Three quarters lean 8 degrees or less, and nine in ten 16 or less.

### Trickles, drips, seeps and wet walls

- **Drips**: fxdrips01 is particles alone: 15 a second, 1.8 seconds of life, additive, 1 draw. 654 placed in 119 places. Wider, denser and taller variants
  exist. fxslowdrip01 gives 2.4 a second.
- **Drip splash**: fxdripssplash01, 574 placed in 86 places, at a middle height of 3 over the water. Its rings are not slid: a controller sweeps a colour
  ramp from 1 to 0 in 1.667 seconds, and that makes the rings spread.
- **Leak**: fxwaterfallthinleak, from a crack or pipe; its foot is a middle 115 above the water, so this one is allowed to end in the air.
- **Wet walls**: there is no moving "wet wall" shader placed in the game. Bethesda uses rocks with a wet texture (rockl01wet to rockl05wet, rockpilem01wet, mountaintrim01wet)
  behind falls, and on Windhelm's prison walls (whprisonwall01 to 07) a water texture on part of the wall. norextwallbg1way01water runs
  water over a wall at 79 to 106 (17 placed).

### Rapids, foam and the place where a fall lands

| Model | Size | Speeds | Middle height over the water | Placed |
|---|---|---|---|---|
| fxrapidsringheavy (ripples outwards) | 1,449 x 1,106 | 122, 284, 297 | 0 | 258 |
| fxsplashlargechurn (boil, 4 particle systems) | 829 x 1,085 x 942 | 92, 213, 248 | 0 | 217 |
| fxrapidsfallsline01 (white line) | 359 x 1,129 | 66, 98, 262 | 8 | 264 |
| fxrapids, fxrapids02 | 526 x 858 | 64 to 175 | 2 and 0 | 131, 82 |
| fxrapidsbig01 | 1,707 x 2,828 | 212, 223 | 20 (the sheet itself 5) | 161 |
| fxrapidsrocks01 (with rocks) | 1,673 x 2,805 x 311 | 167, 210 | -138 (its rocks stand under water) | 128 |
| fxwaterfallskirtslope | 1,054 x 828 x 3,529 | 404 to 554 | -4 | 135 |
| fxwaterfallskirttallfront | 1,204 x 894 x 3,310 | 342 to 784 | -9 | 121 |
| fxwaterfallmistblast, mistblastlite | 732 to 738 wide | 747 to 920 | 99 and 308 | 124, 368 |
| fxcreekflatlong01 (creek with its bed) | 680 x 1,294 x 145 | 86 to 117 | any height, it has its own bed | 382 |
| dlcfxfasterrapids01, 02 | 1,405 x 2,293 | 479 to 904 | 14 | 10 |

The churn throws up 90, 60, 60 and 9 particles a second from its four systems. It includes a hidden thin sheet 966 units tall whose only visible effect is
to make the model's box bigger. Of 1,269 rings, rapids and churns, 20 are tilted more than 2 degrees.

### Fountains, spouts, channels, sluices, wells and cisterns

- **Jets**: fxwaterjet00 (66 x 140 x 1,008; 6 draws; 205 to 881; 380 particles a second in all), fxwaterjet_large01 (380 wide, 1,698 tall, 350 to 1,000), fxwaterjetlight (49 x 76 x 367). 2 to 4 of each are placed. They pour down from their origin.
- **Fountain splash**: fxsplashheavyfountain, 280 across, 9 placed.
- **Shrine basins**: wayshrinescoopmarker and wayshrinepourmarker.
- **Channels**: Whiterun's and Markarth's are single models cut to that city's stone, each placed once: wrmainroadplainsriver01, wrgreathouseplatform01river01,
  wrstairswater01river01, wrtreecirclewater01, markarthwatersystemstream. Each is a water sheet with, on most, one foam sheet over it that slides at 94 to 134.
  A channel is therefore **made for its city**, and Whiterun's have no wet volume.
- **Troughs and barrels**: horsetrough01 (48 placed) carries its water in the same model, at 1 of 3 draws, with no wet volume. largerainbarrelwater01 is a separate disc 240 across.
- **Sluices, wells and cisterns**: the game has no such model with moving water. A well or cistern in Skyrim is a plane in a shaft.

### Water that rises or drains

Three places do it, all indoors, by moving a plane with a script: Nchardak (dlc2dunnchardakwaterplane, Water1024 moved between set
heights), Hrothmund's Barrow (Water1024) and Irkngthand (Water1024Anim). `moving-things.md`, section 5, has the method and its two dangers: stop the movement when the
room unloads, and put the plane at its final height when it loads.

### Other liquids

| Liquid | How it is made | Colour (shallow, deep), opacity |
|---|---|---|
| Blood | plane Water1024 with DLC1BloodWater, 33 placed; barrels | 69,18,14 / 12,4,3; 100 |
| Lava | plane Water1024 with LavaSettings, 2 placed; the record itself does no harm (damage 0) | 255,255,128 / 255,134,13; 100 |
| Lava, thicker | dwespecialforgelava01, a sheet moving at 31 | in its texture |
| Hist sap | King of the Murkmire's DefaultHistSapWater | 162,82,2 / 141,60,5; 100 (ours must be below 100) |
| Ichor, green | King of the Murkmire's DefaultIchorWater | 37,126,64 / 0,64,0; 100 |
| Dwarven oil or goo | dweichorgoo01, a sheet moving at 26 with drips | in its texture |
| Mineral pools | mineralpoolbigwater01, slid at 4, with a wet volume | in its texture |
| Murky water | plane with MurkyWater, 34 placed | 26,19,19 / 9,9,6; 100 |
| Poison, oil | no water type in the game is named for either, and none of the types has a spell or damage set | |

So a liquid that hurts needs something beside the water to do the harm. What Skyrim uses beside its lava was not traced here.

### Underwater rooms

A flooded room in Skyrim is a room marked as having water, with its level given by the cell or by a plane. The water type has separate distances for its fog
under water (`fog_below` in `water-types.jsonl`). The wet volume of a plane has to reach the floor: 1,024 units times its scale. Bubbles and particles under water: fxirkngthand_underwatersplash01 (22 placed).

---

## C. What we already have

`water-held.jsonl` lists 236 pieces with width, depth, height, lip and foot, facing, speed, colour and the scales Bethesda used. This is what to choose from.

**Choosing a fall by its drop.** Measure from the lip to the water's surface, and add the depth of the pool.

| Drop to the surface | Piece at scale 1 | Lip to foot | Lip width, foot width |
|---|---|---|---|
| up to 160 | thin128x128 | 165 | 117, 133 |
| 160 to 290 | thin256x128 | 295 | 117, 145 |
| 290 to 510 | thin512x128, or thin512x64 for a trickle | 515 | 118, 165 |
| up to 780 | thinsheet, for a straight weir edge | 785 | 343, 466 |
| up to 570, on a slope | bodyslope | 570 | 284, 535 |
| 500 to 1,050, wide | bodytall | 1,050 | 534, 845 |
| up to 2,100 | thin2048x128 or thin2048x512 | 2,290 | 116, 374 or 492, 828 |
| up to 2,700, wide | bodytall02 | 2,692 | 604, 918 |
| up to 3,000 | thin3096x256 | 2,968 | 266, 644 |
| up to 4,600 | thin4096x256 | 4,582 | 232, 746 |

Widths are of the main sheet at its top and near its foot. All face -Y from an origin at the lip and move outwards as they fall: the thin 512
leaves by 72 units, the body tall by about 300, the slope by 740.

**Colour.** Fall sheets are white foam over see-through grey, and their shader flags ask for the light around them. The colour is in the model, not in a record.
A brown or green fall therefore needs a copy of the model with the sheet's colour changed. A plane takes its colour from its type, so any plane can be any liquid.

**From mods**: Project Aho has two water planes, SIRENROOT a 4,096 plane with reflections off, Wyrmstooth a shore wave (1,362 across, 105 triangles), King of the
Murkmire a goo drip and sap and ichor puddles, and Black Marsh and Valenwood a fountain (775 across, 21,738 triangles: too heavy), two wash barrels and a water barrel.
Community Shaders has one 2-triangle water sheet. No mod we have brings a fall that Skyrim lacks.

**What our own game draws.** Black Marsh and Valenwood lays its own copies over 33 of the game's 240 water models, among them bodytall, bodytall02, bodyslope, the rapids, the
churn and the skirts. Some differ: its bodytall has 4,169 triangles where the game's has 1,476, and its foam runs at 572 units a second where the game's runs at 350. Six
of its copies name a texture, `effects\water_mistloop`, that neither the game nor any mod of ours ships: fxsplashlargechurn, fxsplashlargechurnnorapids,
fxsplashlargechurnirkgnthand, fxwaterfallskirtslope, fxwaterfallskirtslopenomist and fxwaterfallbodyslope. The black water splash of November had the same cause. The
cure is the same too: put the game's own copies above that mod. The check that looks for this fault reads only two kinds of engine record, so it passes these.
Until it is cured, do not use those six.

---

## D. Rules for a kit builder

Each rule gives the measurement it rests on.

### Shape the stone to the water

1. **Pick the held fall first, then build the lip and basin to it.** The table in C gives the drop, the lip width and the foot width. Scale between 0.7 and 1.6; Bethesda goes beyond that for about one fall in five.
2. **The lip is as wide as the sheet's top, plus rock on both sides.** The falls' tops are 60 to 604 wide. The sheet's edges are visible unless stone, foam or a splash stands there.
3. **Put the origin of the fall 27 to 43 units under the surface of the water that feeds it** (the middle figures for the wide falls). For a chute with no water surface, put it at the lip's edge.
4. **Leave air behind and below the lip.** The sheet moves out as it falls: 72 units at 500 down (thin 512), about 300 at 1,000 down (body), 740 at 570 down (slope). Stone nearer than that cuts through it.
5. **The basin is deeper than the fall goes under it.** Middle depths of the foot under the water are 29 (thin128), 147 (thin512), 339 (thin2048x128), 342 (bodytall), 355 (slope), 618 (thin4096) and 724 (bodytall02). Where the basin must be shallow, choose or scale a fall so that its foot is just above the floor; never let it come out below the floor into a room beneath.
6. **Two falls in one run overlap.** The lower fall's lip is above the upper one's foot by a middle 235 (thin512), 509 (slope), 815 (bodytall), 1,566 (thin2048x128) and 2,371 (thin4096). Never end one where the next begins.
7. **Falls side by side cross.** Among 310 pairs of falls that start at one height within two widths of each other, the middle spacing is 0.52 of a width.
8. **A plane is flat, always, and may cross other planes of the same type at one height.** Do not cross two types at the same height: Bethesda does so in 9 of 236 cases.
9. **A cistern, well or tank of any shape** is a square plane larger than the shaft, with its edges inside the stone, or our round or cut sheet (`place-kit-interiors`). The walls must be thicker than the overhang.
10. **The wet volume must reach the floor.** Depth of water divided by 1,024 is the smallest scale of a Water1024. A pool 1,500 deep needs scale 1.5 or more, or Water2048.
11. **A channel is made to its stone.** Make the water sheet in the same run as the channel, from the same outline, ending inside its walls. If a player should wade in it, give it a wet volume. Whiterun's channels have none.
12. **A flooded room is marked as having water, and has a plane.** All 175 of Bethesda's rooms with planes have both.

### Layers that must not fight

13. See-through sheets that lie on each other are given a fixed order. In the falls, the solid inner sheet is separate and the foam sheets are children of one node, a BSOrderedNode, in drawing order. 79 of 126 moving sheets on falls, rapids and churns are ordered so.
14. **Foam on water stands clear of it**: ripple ring 0, white line 6 to 12, big rapids 5, fast rapids 14. Each has a soft edge of 50 units, so it fades where it nears another surface.
15. **Never tilt foam, rings or churns.** Only 20 of 1,269 are tilted more than 2 degrees. Where the water slopes, use the slope body or a creek piece.
16. **Do not lay two foam sheets at one height with the same texture.** Give them different speeds and sizes, as fxrapidsringheavy does (122, 284, 297).
17. How a see-through sheet and a water plane sort against each other in the game is not readable. Trial 3.

### Making a new model of moving water

First check C. If nothing fits, copy these settings exactly.

| Part of the file | Value |
|---|---|
| Root | BSFadeNode with BSXFlags. 513 for sheets alone (animated, lit from outside); 643 when it also has collision |
| Falling sheet | BSTriShape with BSEffectShaderProperty and NiAlphaProperty |
| Alpha flags | 4333 (ordinary see-through); 4109 for drops and glints that only add light |
| Shader flags 1 | ZBuffer_Test, Vertex_Alpha, External_Emittance, Soft_Effect, Use_Falloff, and Greyscale_To_PaletteColor and Alpha when a colour ramp is used |
| Shader flags 2 | Vertex_Colors, Effect_Lighting, Double_Sided. Never ZBuffer_Write (285 of 299 moving effect sheets lack it) |
| Textures | `effects\fxfluidtile01` with ramp `effects\gradients\gradwhitewater` for falls; `effects\fxwhitewater01` for foam. All 512 square and shared with 22 to 33 other models, so they cost no new memory |
| Soft edge | 5 foam on a solid sheet, 10 crossing streams, 32 to 40 thin falls, 50 on water, 75 to 100 mist |
| Movement | BSEffectShaderPropertyFloatController on the V offset: NiFloatInterpolator, two quadratic keys (type 2), 0 at time 0 and -1 (or another whole number, -2 or -4) at the end, with both keys' slopes equal to that end value, which makes it run evenly; flags 72; frequency 1. The controlled variable is 8 for V offset, 6 for U offset, 7 for U scale. A second on the U offset, a whole tile in 33 seconds (67 on a sheet that faces the camera). A third on the U scale, 0.99 to 1.05 and back in about 8 seconds |
| Texture layout | V grows down the fall. U wraps a whole number of tiles, or the sheet's sides fade out |
| Corner alpha, see-through falls | 0 to 0.4 at the lip, 0.2 to 0.6 in the middle, 0 to 0.1 at the foot. Foam on a solid sheet: 0.4 to 0.7 at the lip, up to 0.9 lower down |
| Solid inner sheet, for a wide fall | BSLightingShaderProperty, environment type, textures fxwatertile01, fxwatertile02_n, cubemap testsky_e, mask fxwatertileflat_emask; the same controllers in the lighting kind |
| Order | sheets under one BSOrderedNode |
| Collision | none on small falls. A wide fall: one convex shape, static layer, at the lip |
| Record | MSTT, or STAT with a far model for a wide fall seen from another cell |

**Choosing the time of one loop.** Loop seconds = length in units of one texture tile down the sheet, divided by the wanted speed. The wanted speeds, from Bethesda's sheets:

| Water | Units a second |
|---|---|
| Still pool with a skin | 4 to 16 |
| Creek in a bed | 86 to 117 |
| Ripples outwards | 90 to 300 |
| White line, rapids | 66 to 262 |
| Fast underground river | 437 to 900 |
| Falls | 206 to 499 (eight in ten), middle 319 |
| Spray in front of a fall | 328 to 660 |
| Skirts at the foot | 342 to 784 |

A tile is a middle 723 units long down a sheet; eight in ten are between 276 and 2,195.

**Cost.** A small fall: 254 to 412 triangles, 2 to 3 draws. A tall thin one: 464 to 564 triangles, 4 draws. A wide body: 964 to 1,620 triangles, 4 to 6 draws. See-through layers in front of each other: 2 to 4 sheets and the particles.
A whole fall with its foam: 34 draws in the middle case, and no more than 113 in nine cases of ten. Set the fall and its surroundings for a small settlement at 60 draws or fewer, below the upper quarter (62).

**Particles.** Copy a system from the nearest held piece rather than writing one. Give it a distance setting; every one of Bethesda's we read has one.

### Swimming in and out

- The file gives the wet volume, never the height a swimmer can climb out over. Until trial 1 is done, build a slope or steps from every pool, with the last step at most 32 units under the water, which is the rule our stairs already follow, and a wading depth of 64 units at most where people walk.
- Give every pool that a player can fall into one such way out, and one on each side when a wall divides it.
- How deep a pool must be for a long jump into it to be safe is not readable, and belongs with trial 2.

### Trials in the game

Each is one stand, a minute or less. None has been done.

| | Stand on | Look for | Over |
|---|---|---|---|
| 1 | The edge of a plane pool with stone rims 0, 16, 32, 48, 64 and 96 above the water | from which rims a swimmer can get out | 60 seconds |
| 2 | A Water1024 at scale 1 in a pit 2,000 deep | whether swimming stops at 1,024 down | 30 seconds |
| 3 | A room with a thin fall going into a Water1024, then a ring on it | whether the fall shows through the water, and whether the ring flickers, from both sides and from under water | 20 seconds a view |
| 4 | A room without the water mark with a plane in it | whether the plane is wet and drawn | 15 seconds |
| 5 | One copy of our new fall beside a held fall of the same size | speed and seam, whether the loop jumps | two loops |
| 6 | The place where a thin fall is seen from another cell | what is seen beyond the loaded cells | 10 seconds |
| 7 | Water1024RiverFlowNE under a standing player | whether anything is pushed | 20 seconds |
| 8 | Our plane with a wet volume, moved 200 units by the Nchardak script | swimming while it moves, then after a save and load | 90 seconds |

---

## E. Checking movement without the game

A picture at one moment proves nothing about moving water. Do these from the file, then draw a few moments.

**Compute first**

1. **The loop closes.** For each controller on an offset, last key minus first key must be a whole number, to within 0.001. Every fall, rapids and churn passes at 0.0002.
2. **The sheet has no seam.** Where the sheet wraps, the two edges' U must differ by a whole number at each height, or both edges must have alpha 0.
3. **It flows the right way.** The pattern moves over the surface by minus the offset per second, divided by the texture's scale, along growing V. Check that this points down, or downstream, for each sheet.
4. **The speed is right everywhere.** Take, for each triangle, units per whole V tile, and multiply by tiles per second. The speeds of one sheet should stay inside the range in D; look at the slowest and fastest triangle. A big spread means the texture layout is stretched.
5. **Sheets that touch agree.** At a joint, the directions and speeds should agree. No figure for how far they may differ was measured; start from 20 degrees and a quarter of the speed, and change it when a trial says so.
6. **Two crossed sheets do not look like one.** Bethesda gives the two sheets of a thin fall the same loop (2.633 seconds down, 33.3 across) and makes them differ by their texture layout, so their speeds are 231 and 236. Compare the layouts: two sheets with the same layout as well as the same loop would move as a copy.
7. **No bright bar at the ends.** On a see-through fall, corner alpha is at most 0.4 at the lip and 0.1 at the foot.
8. **It is cheap.** Triangles, draws and textures against D. Every texture it names must exist in the game's own files, checked by name.

**Then draw frames.** With T the loop time of the main sheet:

| Seconds | Why |
|---|---|
| 0 and T | must be the same picture; a difference is a jump |
| T - 0.05 and T + 0.05 | the moment a jump shows |
| 0, 0.1, 0.2 | the pattern should have moved by speed x 0.1 in the right direction: about 32 units a frame at the middle fall speed |
| T/4, T/2, 3T/4 | nothing freezes or swims backwards |
| 6.7 and 13.3 | the particle systems repeat every 3.3, 6.7 or 13.3 seconds |

The drawing code must slide the texture as rule 3 says and must follow all the keys, not only the first and last. Particles, soft edges and the light of a room are not needed to judge movement.

---

## A. Our own water faults

`water-history.jsonl` has 63 faults with cause, cure and what now stops each. `water-rulings.jsonl` has the 45 rules in force. The shapes that came back, and what a kit builder does about each:

| Shape of the fault | Cause as measured | What to do |
|---|---|---|
| Black or dark splash in all water | a mod's splash model named a texture nobody ships | check every texture name (E, rule 8); six more such models are in section C |
| Colours that never matched | water types copied from Skyrim.esm, though Update.esm and Tropical Skyrim replace them | copy the last plugin that has it |
| Every kind of water looked the same, or drifted one way | only the current was turned, not the three noise layers | turn all three with the current |
| A flat plate, not a pool | fully opaque and still, or lying above its bowl | opacity below 100, slow movement, a dug bowl, the surface below the rim |
| Rapids lying on dry ground | an effect left behind, or foam where no water is | no foam, spray or mist without water under it |
| Water edges as saw teeth or cliffs | single rows of the 128-unit ground grid | a sloping bank |
| A room meant to be flooded, dry | the room's own file did not say it had water | rule 12 |
| Basin dry, or with a ragged edge | the only puddle model has an uneven rim | a round or cut sheet |
| Flicker between far land and water | ground within 32 units of the plane | keep land well above or below it |
| Things under water by mistake | the furnishing never asked for the water's height | give the height in the room's file |

Two of our own pages disagree about rooms. One says a flooded room uses the cell's water; the other says it is a placed plane at any height. Bethesda does both, and most often the plane (section B2). So a room takes the cell's own water when one level fills it, and a plane for anything else, and is marked as having water in either case.
