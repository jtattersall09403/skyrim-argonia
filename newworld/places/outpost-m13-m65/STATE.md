# Ashgate Landing (outpost-m13-m65): state

## What the place is
An Owing reed-cutters' camp on the river west of Loriasel: Military Camp Hjaalmarch (Imperial) laid wholesale at
turn 340, its tents round the cook's fire on a level floor cut into the bank; Baan Malur's stone hut and room
(the gang-master's); Black Marsh & Valenwood's Imperial ship as the work barge, its hold the opening quest's room,
moored in the pool with a Raven Rock jetty. The opening quest (MN01) starts in the barge's hold.

## The owner
His open autosave (243 ops, notes g2 to g16) holds 22 of 30 moved things at his spots in the committed files; the
rest replay over the draft (`python -m tools.places replay outpost-m13-m65`: 0 conflicts). Never move a row of his.
He moved the mess tent (g9), heaped the reed bundles by the small tent at the landing, and moved the two MN01
mudcrabs off the dock to the pool's far bank (g4). Save and finalise are his alone.

## Pass 2026-11-30 (owner #108: no hostiles in a friendly place)
- Crocodile moved to the river bank SW behind the camp's hill (-139300, 146150): 97 m, seen from no stop.
- Mudcrabs (owner's ruling: his rule governs his own placements; creatures need the distance, not sight): moved
  up the pool's north bank as answers to g4, crab 1 25 m to (-130164, 156527), 62 m from Kee-tul's bed; crab 2
  37 m to (-132446, 157236), 61 m from Xil-neeus's bed.
- Markers DQ0W.. and M8WB.. raised onto the ground (were 2.3 and 2.8 m under).
- World rock 6C9F4A was cleared for a false streets finding (mesh reader), then restored; ways clear with it.
- Promise p25 points at MN01's reworded trade line; stale BOARDINGPLANK/LOOK007 overlap acceptance removed.
- LOOK006/LOOK007 (hull and masts of one ship) stay accepted: one ship in two models.
- g9's five let-go clear rows: the rebuilt world places no plant within 400 units of them; nothing in the tent.
- draft.plan has its hostiles and indoors rows; outpost: eat and sleep indoors where the household has a building.

## Last verdicts
- spacing: 2 failing, both the sight test on the mudcrabs (switched off for creatures by a tool lane); no distance
  finding. promises --check PASS. draft plan PASS.
- build and check 2026-12-01 (signs pass): 17/17 green, built check current; probe --all 0. Built plugin read
  back: ArgoniaSignDiscTrader_OutpostM13M65 (STAT) swaps shape `drum` for its own TXST (argonia\signs\disc-trader.dds);
  two placed refs name it. Captures: out/places/signs/outpost-m13-m65/.
- build and check 2026-11-30 evening: 17/17 green. replay: 0 conflicts (g4: 5 ops kept as answered).
- draft people (fixed stage): 0 rows changed; all 15 routines held as agent answers to his notes (g13, n4).
- captures: ~/.argonia/scratch/places/outpost-m13-m65/ (dock from arrival, crabs, croc from each stop, barge).

## Signs and banners (2026-12-01, #108 item 37)
- Okeeh's mark: the general trader's woven disc (SIGNTRADER*: beam, two discs, ties, chime) hangs from a mooring
  piling of Baan Malur's docks (LOOK001PLACE, top 3.3 m) at the jetty's land end, south of the lane; beam top 2.9 m
  over the bank, facing north, so the faces look along the lane: seen head on coming down from the
  camp and from the jetty. The jetty's own posts stand under a metre.
- Removed: the barge hold's seven blue and yellow hall banners and their ten Skuldafn iron anchors (a Nordic hall's
  dressing in an Owing work barge's hold, the game's first room).
- Not needed: a faction banner (no faction holds the camp: an Owing gang under a gang-master; none of the nine fits),
  the hut (a home and strongbox, not a trade), the barge (no company owns it in the story), the tents (a work gang of
  many tribes), a Chainbreakers mark (they are not at Ashgate; a mark would add a tie).
- Closed: tree WK1K.. is the owner's (g16: he took it into the small tent's unit and moved it; delivered by
  agent-20261129T131943), so it stays; the units check now leaves a stroke answering his note alone. Light 7QB2..
  (g15) re-seated on its lantern by the seat stage (1.75 units). Draft check PASS, 17/17, seat 0, replay 0 conflicts.

## Decisions
- Worktree `out` must be a link to the main tree's out (a real one gave a wrong rock cloud and no bundles).
