# Decisions: the ground tool never sinks shore it has just worn down

## Decisions

1. **"Dry" is judged from the province's own ground.** A vertex that the province has dry never goes under, whichever run
   lowered it. A vertex that the province has under water and our rows raised still goes back under when it is a thin
   strip. `kit_banks.slivers` now asks for the province's heights, no longer for "was this changed by us".
2. **A strip of the province's own is worn to 48 units over the water, no lower.** Above 48 (`CREST`) ground one vertex wide
   with water on both sides counts as a crest, and a step or more below 48 it counts as worn low, so the tool stops at 48. It
   is still one vertex wide: the tool may neither raise the ground beside it nor sink it, so this is the best it can do. A kit
   height between the land's 8-unit steps ends up to 7 units lower. If wearing leaves a new strip low, the round starts again with that strip held at 48.
3. **The water stands at 0, and `kit_banks` had it at -14.** The small files give 0 for all ten places, and so does
   `WATER_LEVEL` in `tools/newworld/terrain_shape.py`. With -14 the tool read ground 8 units under the water as dry. It now stops if the land's water is not at 0.
4. **One rule, `kit_land.crossings`,** is used by the draft check and by every write (`kit_banks`, and `kit_land.record`
   for the other three tools). At a kit place it adds up all rows on a vertex: two rows can cross together where neither does
   alone. Elsewhere each row is judged alone, as before; no small land file of those places was here to try a combined rule on.
   A write is refused only if that write moves a vertex across the water. A vertex that had already crossed does not stop it.
5. **The exception in the draft check.** It came with commit b46bd2a (Tsonac, "a shard taken under the water is no fault").
   - `kit_banks` and `kit_land` rows are now excused only where they put back under water ground that was raised out of the
     province's own water, and only where those rows themselves make the crossing.
   - `kit_ends` rows are still excused where they raise water dry. The tool no longer needs it, but Gideon, Thorn and Fort
     Thornmoth stand on such rows (section 6), and a check that refused them would ask for those roads' ends to be taken away.
6. **The three other tools.** Each crossed the waterline, and each has a test that shows it and its cure.
   - `kit_land.lowered` took dry land under low paving to -8. It now stops at the water's height. Paving that lies under the
     water on dry ground keeps its land over it, and the run says so: the kit's own ground has to be dug there.
   - `kit_land --level` could raise water dry. It now leaves water alone.
   - `kit_spikes.lowered` took hidden ground behind a wall under the water. It now stops at the water's height, which costs
     nothing: where the near side is under water, a climb to that height never shows above it.
   - `kit_spikes.graded` raised water dry beside a very high step. It now brings the high side down instead.
   - `kit_ends` raised water dry. The land it raises now ends at the water's edge, and paving over water counts as a landing or a bridge.
7. **`kit_banks` also reports a strip of dry ground that its own rows wore low in an earlier run,** by cell and vertex, and
   exits 1. It cannot raise land, so those entries have to be taken out and the tool run again. A strip that the kit's rows or
   another ground tool lowered is not reported: taking bank rows out would not mend it.
8. **One run now does all the grading.** Main's tool graded a stubborn cliff a little more at each run. The new one repeats a round while
   it leaves fewer cliff squares, then stops, so a second run finds nothing to do. A cliff that does not give way is still reported.
9. **No version in `tools/output_versions.json` is raised.** The shared test never runs these tools; they are run by hand.

## What was run here

- On the made-up shore of the tests, main's tool sinks 63 dry vertices and the new one none. No crest and no low strip is left, and a
  second run changes nothing.
- `kit_banks`' ground steps on the real land of five places, from the small files. The kit's models are not in this clone,
  so the distance to a piece was taken from its position, not its shape. These counts show the behaviour; they are not what
  the build machine will print.

| Place, before its bank rows | Dry vertices sunk by main's tool | By the new tool | Crests before and after |
|---|---|---|---|
| Gideon | 73 | 0 | 36, 0 |
| Giovesse | 75 | 0 | 61, 0 |
| Tsonac | 8 | 0 | 29, 0 |
| Ysan | 1 | 0 | 2, 0 |
| Thorn | not run | 0 | 10, 0 |

- A second run changed nothing at any of the five places. In this trial some cliffs did not give way at Gideon, Giovesse and
  Thorn; the real shapes of the pieces decide that on the build machine.

## What the lanes will see when this is merged

The draft check (`--only land`) will report the vertices of section 5. The ones lowered by `kit_banks` at Gideon, Giovesse, the
ruin m25-m85 and Tsonac were excused until now. No place file was changed and no owed list was written, because the brief
leaves the place files to their own lanes. The cure is to take the entry out of the row that made it, then run the ground tools again.

## 5. Vertices already written that cross the waterline

Made with `kit_land.crossings` from `tools/cloud_data/land`, 25 December 2026. Each entry is `row,column: from to`: from the ground
as the province and the kit's rows leave it, to the ground with all our rows. A vertex on the edge of two cells is listed in
both. No crossing: Ysan (its vertex 3,2 of cell 54,32 was already put right by hand), Thorn and Fort Thornmoth but for road
ends, and the outposts 29-m66, m11-m63 and m6-m66.

Gideon has 304 entries in all. Exactly 15 of them are on vertices that only `kit_spikes` rows touch; those may be the brief's
15. The row "the kit's natural bank" cuts the end of a harbour and may be meant; its lane decides.

### gideon: 304 entries, 282 vertices

The row "the kit's natural bank west of the reed houses" (178 entries, 169 vertices):

- cell -63,0: 15,17: 40 to -248; 15,18: 56 to -248; 15,19: 64 to -208; 15,20: 80 to -168; 15,21: 88 to -176; 15,22: 96 to -176; 15,23: 120 to -128; 15,24: 144 to -104; 15,25: 144 to -104; 16,17: 48 to -208; 16,18: 56 to -200; 16,19: 64 to -144; 16,20: 80 to -136; 16,21: 80 to -152; 16,22: 88 to -152; 16,23: 104 to -152; 16,24: 112 to -152; 16,25: 104 to -192; 17,17: 48 to -176; 17,18: 56 to -160; 17,19: 64 to -112; 17,20: 80 to -104; 17,21: 88 to -120; 17,22: 88 to -136; 17,23: 96 to -128; 17,24: 128 to -136; 17,25: 104 to -200; 18,17: 56 to -64; 18,18: 64 to -64; 18,19: 72 to -56; 18,20: 72 to -88; 18,21: 80 to -64; 18,22: 96 to -64; 18,23: 120 to -88; 18,24: 144 to -88; 19,17: 56 to -16; 19,18: 56 to -56; 19,19: 64 to -56; 19,20: 56 to -88; 19,21: 72 to -56; 19,22: 96 to -56; 19,23: 112 to -104; 19,24: 144 to -120; 20,17: 48 to -32; 20,18: 48 to -56; 20,19: 56 to -16; 20,20: 64 to -32; 20,21: 88 to -56; 20,22: 96 to -48; 20,23: 112 to -104; 20,24: 144 to -112; 21,21: 120 to -56; 21,22: 120 to -88; 21,23: 120 to -80; 21,24: 144 to -112; 22,22: 120 to -80; 22,23: 136 to -48; 22,24: 128 to -120; 23,22: 104 to -16; 23,23: 128 to -56; 23,24: 128 to -120; 23,25: 80 to -232; 24,22: 104 to -8; 24,23: 120 to -32; 24,24: 136 to -80; 24,25: 80 to -208; 25,22: 88 to -8; 25,23: 120 to -80; 25,24: 128 to -48; 25,25: 72 to -200; 26,24: 112 to -56; 26,25: 72 to -192; 27,23: 80 to -24; 27,24: 88 to -80; 27,25: 56 to -200; 28,23: 64 to -32; 28,24: 72 to -80; 28,25: 48 to -160; 29,23: 48 to -72; 29,24: 48 to -128; 29,25: 32 to -176; 30,22: 24 to -64; 30,23: 40 to -136; 30,24: 48 to -192; 30,25: 32 to -232; 31,21: 24 to -16; 31,22: 24 to -72; 31,23: 40 to -96; 31,24: 56 to -136; 31,25: 40 to -192; 32,20: 24 to -16; 32,21: 24 to -64; 32,22: 32 to -80; 32,23: 48 to -48; 32,24: 72 to -88; 32,25: 48 to -168
- cell -63,1: 0,20: 24 to -16; 0,21: 24 to -64; 0,22: 32 to -80; 0,23: 48 to -48; 0,24: 72 to -88; 0,25: 48 to -168; 1,20: 24 to -40; 1,21: 24 to -88; 1,22: 40 to -56; 1,23: 56 to -48; 1,24: 72 to -80; 1,25: 56 to -152; 2,21: 32 to -24; 2,22: 32 to -64; 2,23: 56 to -48; 2,24: 64 to -120; 2,25: 48 to -168; 3,21: 32 to -48; 3,22: 32 to -24; 3,23: 48 to -72; 3,24: 56 to -144; 3,25: 40 to -184; 4,21: 32 to -24; 4,22: 32 to -64; 4,23: 40 to -88; 4,24: 48 to -160; 4,25: 40 to -216; 5,21: 40 to -40; 5,22: 40 to -40; 5,23: 32 to -72; 5,24: 40 to -160; 5,25: 40 to -216; 6,21: 48 to -16; 6,22: 48 to -40; 6,23: 40 to -72; 6,24: 48 to -144; 6,25: 32 to -192; 7,21: 48 to -64; 7,22: 48 to -112; 7,23: 40 to -56; 7,24: 32 to -96; 7,25: 40 to -176; 7,26: 32 to -232; 7,27: 16 to -232; 7,28: 32 to -144; 7,29: 40 to -128; 7,30: 32 to -192; 7,31: 24 to -192; 7,32: 32 to -112; 8,21: 56 to -40; 8,22: 56 to -72; 8,23: 48 to -56; 8,24: 48 to -80; 8,25: 40 to -88; 8,26: 32 to -120; 8,27: 32 to -144; 8,28: 16 to -88; 8,29: 24 to -64; 8,30: 24 to -88; 8,31: 24 to -112; 8,32: 16 to -112; 9,22: 64 to -16; 9,23: 64 to -32; 9,24: 64 to -24; 9,25: 56 to -16; 9,26: 48 to -24; 9,27: 40 to -56; 9,28: 24 to -64; 9,29: 16 to -40; 9,30: 16 to -40; 9,31: 8 to -64; 9,32: 0 to -112; 10,26: 64 to -8; 10,27: 56 to -40; 10,28: 40 to -40; 10,29: 16 to -16
- cell -62,1: 7,0: 32 to -112; 7,1: 24 to -96; 7,2: 8 to -72; 8,0: 16 to -112; 8,1: 8 to -96; 9,0: 0 to -112

Lowered by `kit_spikes`, some with older rows that lowered land under paving (70 entries, 67 vertices):

- cell -62,-6: 16,10: 112 to -56
- cell -62,-5: 2,13: 64 to -16; 4,14: 72 to -8; 7,12: 112 to -24; 8,13: 112 to -24; 9,13: 112 to -72; 10,14: 112 to -56; 11,14: 104 to -96; 12,15: 112 to -72; 13,15: 104 to -112; 14,16: 112 to -104; 15,16: 104 to -136; 17,18: 112 to -112; 18,18: 104 to -144; 18,19: 112 to -72; 19,19: 104 to -120; 21,20: 56 to -176; 31,29: 104 to -56
- cell -62,-4: 1,30: 104 to -40; 2,30: 48 to -56; 4,31: 32 to -56; 5,32: 96 to -40
- cell -61,-4: 5,0: 96 to -40; 7,1: 96 to -16; 9,2: 16 to -16; 9,3: 88 to -48; 11,5: 56 to -8; 12,6: 32 to -8; 12,7: 104 to -24; 13,7: 8 to -48; 13,8: 104 to -56; 14,9: 88 to -96; 14,15: 40 to -8; 17,13: 104 to -56; 18,13: 8 to -96; 18,14: 104 to -80; 19,15: 88 to -104; 21,17: 72 to -72; 27,21: 96 to -8
- cell -61,-3: 15,24: 104 to -48
- cell -61,-2: 31,31: 0 to -96; 32,29: 168 to -80; 32,30: 168 to -64
- cell -61,-1: 0,29: 168 to -80; 0,30: 168 to -64; 4,20: 160 to -96; 4,21: 160 to -72; 13,13: 176 to -96; 14,13: 176 to -80; 26,15: 168 to -64; 27,15: 160 to -64; 28,15: 168 to -104; 29,15: 168 to -72
- cell -61,0: 1,13: 176 to -88; 2,13: 176 to -104; 4,15: 176 to -104; 12,20: 168 to -16
- cell -60,-3: 24,2: 96 to -8
- cell -60,-2: 11,18: 144 to -16; 13,21: 152 to -40; 13,22: 160 to -112; 13,24: 168 to -160; 13,27: 144 to -112; 13,28: 128 to -80; 25,25: 176 to -72; 29,3: 152 to -144
- cell -60,0: 24,5: 168 to -24; 26,13: 168 to -88; 26,14: 168 to -80; 27,14: 16 to -80

Lowered by `kit_banks` (52 entries, 42 vertices):

- cell -63,-1: 28,24: 0 to -40; 29,24: 40 to -40; 29,31: 0 to -64; 29,32: 48 to -56; 30,32: 64 to -56; 31,31: 8 to -56; 31,32: 40 to -56; 32,31: 24 to -64; 32,32: 48 to -56
- cell -63,0: 0,31: 24 to -64; 0,32: 48 to -56; 1,31: 24 to -56; 1,32: 40 to -64; 2,31: 0 to -72; 13,19: 0 to -56; 14,18: 0 to -144
- cell -62,-6: 21,16: 8 to -48
- cell -62,-1: 29,0: 48 to -56; 29,1: 72 to -56; 30,0: 64 to -56; 30,1: 56 to -56; 31,0: 40 to -56; 31,1: 32 to -64; 32,0: 48 to -56; 32,1: 48 to -72
- cell -62,0: 0,0: 48 to -56; 0,1: 48 to -72; 1,0: 40 to -64; 1,1: 16 to -72; 12,5: 0 to -40
- cell -61,-4: 13,3: 0 to -40; 28,14: 0 to -56
- cell -61,-3: 16,19: 0 to -96
- cell -60,-2: 15,30: 32 to -96; 16,15: 0 to -40; 19,31: 0 to -72; 19,32: 8 to -40; 20,29: 8 to -72; 20,30: 0 to -64; 21,19: 40 to -72; 21,29: 24 to -72; 21,30: 8 to -72; 22,29: 40 to -72
- cell -60,1: 3,22: 8 to -40; 4,22: 16 to -40; 5,22: 24 to -40
- cell -59,-2: 15,15: 16 to -40; 16,9: 0 to -40; 19,0: 8 to -40; 25,6: 32 to -40; 25,7: 40 to -40
- cell -58,2: 7,14: 256 to -40

Older rows alone (the moat bank, the land under paving) (4 entries, 4 vertices):

- cell -61,-1: 8,16: 8 to -8
- cell -61,0: 11,18: 8 to -8; 12,19: 8 to -8
- cell -60,0: 24,1: 16 to -24


### giovesse: 89 entries, 79 vertices

Lowered by `kit_banks` (82 entries, 72 vertices):

- cell -59,1: 13,12: 392 to -40
- cell -58,-2: 21,20: 160 to -40; 22,20: 192 to -40; 26,32: 0 to -48; 30,10: 88 to -112; 31,9: 8 to -104; 31,10: 56 to -104; 32,10: 8 to -136; 32,11: 8 to -144
- cell -58,-1: 0,10: 8 to -136; 0,11: 8 to -144; 3,30: 64 to -96; 11,15: 96 to -160; 11,30: 64 to -88; 12,15: 240 to -152; 12,29: 144 to -104; 12,30: 64 to -88; 12,31: 40 to -88; 13,15: 384 to -128; 13,30: 120 to -88; 13,31: 48 to -88; 13,32: 56 to -72; 14,30: 152 to -112; 14,31: 80 to -88; 14,32: 8 to -72; 15,30: 160 to -128; 15,31: 88 to -120; 15,32: 16 to -72; 16,30: 208 to -144; 16,31: 136 to -128; 16,32: 88 to -72; 17,31: 200 to -136; 17,32: 128 to -120; 18,32: 152 to -144; 23,18: 936 to -40; 27,6: 0 to -72; 27,7: 112 to -80; 27,8: 200 to -80; 28,6: 0 to -72; 28,7: 136 to -80; 28,8: 192 to -80; 29,6: 8 to -72; 29,7: 144 to -80; 30,6: 16 to -80; 32,5: 16 to -72
- cell -58,0: 0,5: 16 to -72; 1,5: 88 to -40; 2,4: 56 to -40; 2,5: 200 to -40; 3,4: 24 to -40; 3,5: 216 to -40; 4,6: 336 to -40
- cell -57,-1: 13,0: 56 to -72; 14,0: 8 to -72; 15,0: 16 to -72; 16,0: 88 to -72; 16,1: 16 to -64; 16,2: 0 to -64; 17,0: 128 to -120; 17,1: 56 to -64; 18,0: 152 to -144; 18,1: 56 to -136; 19,1: 96 to -152; 19,2: 48 to -136; 20,2: 112 to -152; 20,3: 64 to -144; 21,4: 32 to -152; 22,7: 0 to -96; 23,7: 8 to -136; 25,10: 0 to -88; 32,12: 136 to -128
- cell -57,0: 0,12: 136 to -128
- cell -56,0: 3,22: 0 to -48; 6,28: 8 to -40; 6,29: 48 to -40; 6,30: 80 to -40; 7,29: 8 to -40; 8,12: 56 to -104; 19,21: 40 to -56; 19,22: 40 to -56; 20,22: 48 to -40; 21,22: 56 to -40

Older rows alone (the moat bank, the land under paving) (4 entries, 4 vertices):

- cell -58,-2: 31,8: 0 to -8
- cell -58,0: 5,7: 0 to -80
- cell -57,0: 3,9: 24 to -232
- cell -56,0: 13,15: 0 to -8

Lowered by `kit_spikes`, some with older rows that lowered land under paving (3 entries, 3 vertices):

- cell -57,-1: 19,7: 80 to -32
- cell -56,0: 1,11: 184 to -88; 2,10: 184 to -88


### imperial-ruin-m25-m85: 6 entries, 5 vertices

Lowered by `kit_banks` (5 entries, 4 vertices):

- cell -57,-4: 22,1: 248 to -144
- cell -57,-3: 30,14: 56 to -88; 32,18: 0 to -40
- cell -57,-2: 0,18: 0 to -40; 26,0: 0 to -48

Lowered by `kit_spikes`, some with older rows that lowered land under paving (1 entries, 1 vertices):

- cell -57,-3: 25,12: 88 to -56


### tsonac: 2 entries, 1 vertices

Lowered by `kit_banks` (2 entries, 1 vertices):

- cell 29,36: 27,32: 24 to -8
- cell 30,36: 27,0: 24 to -8


## 6. Water raised dry at road ends

Written by `kit_ends` before it stopped at the water. The check still passes these (decision 5).

### fort-thornmoth: 57 entries, 57 vertices

- cell 48,41: 2,32: -8 to 176; 3,30: -8 to 192; 3,31: -16 to 176; 3,32: -24 to 160; 4,29: -16 to 184; 4,30: -24 to 160; 4,31: -32 to 144; 4,32: -32 to 128; 5,28: -8 to 184; 5,29: -24 to 168; 5,30: -32 to 136; 5,31: -40 to 104; 5,32: -48 to 88; 6,27: -8 to 184; 6,28: -24 to 152; 6,29: -32 to 136; 6,30: -40 to 120; 6,31: -48 to 88; 6,32: -56 to 56; 7,26: -8 to 184; 7,27: -24 to 168; 7,28: -32 to 128; 7,29: -40 to 96; 7,30: -48 to 88; 7,31: -56 to 72; 7,32: -64 to 32; 8,25: -8 to 168; 8,26: -24 to 144; 8,27: -32 to 128; 8,28: -40 to 120; 8,29: -48 to 80; 8,30: -56 to 48; 8,31: -64 to 32; 8,32: -72 to 16; 9,25: -16 to 152; 9,26: -32 to 112; 9,27: -40 to 96; 9,28: -48 to 80; 9,29: -56 to 64; 9,30: -64 to 32; 9,31: -72 to 0; 10,25: -16 to 112; 10,26: -32 to 96; 10,27: -40 to 64; 10,28: -56 to 48; 10,29: -64 to 32; 10,30: -72 to 16; 11,25: -16 to 80; 11,26: -32 to 64; 11,27: -40 to 48; 11,28: -56 to 16; 12,25: -16 to 40; 12,26: -32 to 24; 12,27: -40 to 16; 12,28: -56 to 0; 13,24: -8 to 24; 13,25: -24 to 8

### gideon: 220 entries, 212 vertices

- cell -62,-7: 29,17: -56 to 0; 30,15: -64 to 8; 30,16: -64 to 24; 30,17: -56 to 40; 30,18: -48 to 32; 30,19: -32 to 32; 30,20: -24 to 32; 30,21: -16 to 32; 31,15: -64 to 24; 31,16: -64 to 64; 31,17: -56 to 72; 31,18: -48 to 64; 31,19: -40 to 64; 31,20: -24 to 64; 31,21: -16 to 64; 32,14: -80 to 8; 32,15: -64 to 40; 32,16: -72 to 72; 32,17: -64 to 112; 32,18: -56 to 104; 32,19: -40 to 104; 32,20: -32 to 104; 32,21: -16 to 104
- cell -62,-6: 0,14: -80 to 8; 0,15: -64 to 40; 0,16: -72 to 72; 0,17: -64 to 112; 0,18: -56 to 104; 0,19: -40 to 104; 0,20: -32 to 104; 0,21: -16 to 104; 1,14: -80 to 24; 1,15: -72 to 64; 1,16: -72 to 72; 1,17: -64 to 104; 1,18: -56 to 104; 1,19: -48 to 104; 1,20: -32 to 104; 1,21: -24 to 104; 1,22: -16 to 104; 2,13: -88 to 8; 2,14: -88 to 40; 2,15: -80 to 72; 2,16: -80 to 112; 2,18: -64 to 104; 2,19: -56 to 104; 2,20: -40 to 104; 2,21: -32 to 104; 2,22: -32 to 104; 2,23: -16 to 64; 3,13: -96 to 24; 3,14: -104 to 56; 3,15: -104 to 72; 3,16: -96 to 104; 3,17: -80 to 104; 3,18: -72 to 104; 3,19: -64 to 104; 3,20: -48 to 104; 3,21: -40 to 104; 3,22: -32 to 112; 3,23: -32 to 72; 4,12: -88 to 0; 4,13: -120 to 40; 4,14: -128 to 72; 4,15: -128 to 112; 4,16: -80 to 104; 4,17: -80 to 104; 4,18: -80 to 104; 4,19: -72 to 104; 4,20: -56 to 104; 4,22: -56 to 72; 4,23: -48 to 56; 4,24: -24 to 24; 5,12: -104 to 16; 5,13: -136 to 48; 5,14: -120 to 64; 5,15: -80 to 104; 5,16: -80 to 104; 5,17: -88 to 104; 5,18: -88 to 104; 5,19: -80 to 104; 5,20: -64 to 104; 5,21: -64 to 112; 5,22: -80 to 72; 5,23: -48 to 40; 5,24: -24 to 8; 6,11: -80 to 0; 6,12: -120 to 32; 6,13: -152 to 64; 6,14: -152 to 104; 6,15: -80 to 104; 6,16: -80 to 104; 6,17: -88 to 104; 6,18: -88 to 104; 6,19: -80 to 104; 6,20: -80 to 104; 6,21: -120 to 72; 6,22: -80 to 56; 6,23: -56 to 24; 7,10: -56 to 8; 7,11: -96 to 24; 7,12: -136 to 48; 7,13: -136 to 64; 7,15: -80 to 104; 7,16: -80 to 104; 7,17: -88 to 104; 7,18: -88 to 104; 7,20: -104 to 112; 7,21: -128 to 72; 7,22: -104 to 40; 7,23: -56 to 8; 8,10: -80 to 24; 8,11: -120 to 64; 8,12: -128 to 72; 8,13: -152 to 104; 8,14: -80 to 104; 8,15: -72 to 104; 8,16: -72 to 104; 8,17: -80 to 104; 8,18: -88 to 104; 8,19: -88 to 104; 8,20: -136 to 72; 8,21: -112 to 56; 8,22: -80 to 24; 9,9: -80 to 8; 9,10: -104 to 40; 9,11: -152 to 72; 9,12: -96 to 112; 9,14: -80 to 104; 9,15: -72 to 104; 9,16: -72 to 104; 9,17: -80 to 104; 9,19: -120 to 112; 9,20: -136 to 72; 9,21: -104 to 40; 9,22: -72 to 8; 10,9: -104 to 24; 10,10: -120 to 56; 10,11: -144 to 72; 10,12: -152 to 104; 10,13: -64 to 104; 10,14: -80 to 104; 10,15: -80 to 104; 10,16: -80 to 104; 10,17: -80 to 104; 10,18: -104 to 112; 10,19: -152 to 72; 10,20: -120 to 64; 10,21: -88 to 24; 11,8: -88 to 0; 11,9: -128 to 40; 11,10: -168 to 72; 11,11: -176 to 112; 11,12: -24 to 104; 11,13: -56 to 104; 11,14: -80 to 104; 11,15: -80 to 104; 11,16: -80 to 104; 11,17: -80 to 104; 11,18: -152 to 72; 11,19: -128 to 56; 11,20: -104 to 24; 11,21: -80 to 8; 12,7: -88 to 8; 12,8: -112 to 24; 12,9: -128 to 48; 12,10: -120 to 64; 12,12: -24 to 104; 12,13: -48 to 104; 12,14: -80 to 104; 12,15: -80 to 104; 12,16: -72 to 104; 12,17: -128 to 112; 12,18: -176 to 72; 12,19: -120 to 40; 12,20: -96 to 8; 13,7: -128 to 24; 13,8: -152 to 64; 13,9: -168 to 72; 13,10: -168 to 104; 13,11: -64 to 104; 13,12: -16 to 104; 13,13: -40 to 104; 13,14: -72 to 104; 13,15: -80 to 104; 13,16: -72 to 104; 13,17: -168 to 72; 13,18: -144 to 56; 13,19: -128 to 24; 14,7: -160 to 40; 14,8: -232 to 72; 14,9: -136 to 112; 14,13: -32 to 104; 14,14: -56 to 104; 14,16: -120 to 112; 14,17: -176 to 72; 14,18: -152 to 40; 14,19: -128 to 8; 15,7: -184 to 32; 15,8: -216 to 64; 15,9: -216 to 104; 15,13: -24 to 104; 15,14: -48 to 104; 15,15: -80 to 104; 15,16: -168 to 72; 15,17: -144 to 64; 15,18: -120 to 24; 16,8: -136 to 48; 16,15: -168 to 112; 16,16: -168 to 72; 16,17: -104 to 40; 16,18: -80 to 8; 17,8: -264 to 16; 17,14: -112 to 64; 17,15: -200 to 72; 17,16: -136 to 64; 17,17: -96 to 24; 18,15: -144 to 40; 18,16: -96 to 24; 18,17: -80 to 8

### thorn: 33 entries, 31 vertices

- cell 48,40: 28,30: -88 to 232; 29,29: -88 to 176; 29,30: -88 to 216; 30,28: -72 to 128; 30,29: -72 to 168; 30,30: -88 to 176; 30,31: -48 to 192; 31,28: -88 to 96; 31,29: -88 to 128; 31,30: -88 to 144; 32,28: -8 to 56; 32,29: -88 to 96
- cell 49,40: 32,5: -8 to 48; 32,6: -8 to 16
- cell 49,41: 0,5: -8 to 48; 0,6: -8 to 16; 1,2: -8 to 104; 1,3: -16 to 88; 1,4: -16 to 72; 1,5: -24 to 40; 1,6: -24 to 0; 2,0: -8 to 64; 2,1: -16 to 80; 2,2: -24 to 64; 2,3: -24 to 48; 2,4: -32 to 40; 2,5: -32 to 24; 3,0: -24 to 32; 3,1: -32 to 48; 3,2: -32 to 32; 3,3: -40 to 16; 3,4: -40 to 0; 4,1: -40 to 8

## At the merge, on the build machine (2026-12-25)

- With the kit's real shapes: `kit_banks ysan --write` lowered 3 vertices, a second run none, and the land check passed. That trial was
  not kept. It names what the lanes have to take out: 5 vertices at Gideon, 2 at Ysan, 1 at Tsonac.
- The vertices of section 5 are now in `waterline_owed.jsonl` of Gideon, Giovesse, Tsonac and the ruin m25-m85, a row to a cell. They are
  said and not failed. A vertex on no row fails, and a row whose vertices are all cured fails until it is deleted.
- `draft check <place> --only land` asks the same rule in a second.
