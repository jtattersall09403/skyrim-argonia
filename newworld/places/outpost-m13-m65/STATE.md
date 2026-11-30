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
- Mudcrabs kept at his spots (lead's ruling): accepted in draft.accepted_checks (spacing) with the reason "the
  owner's own placement (his note g4, autosave ops 55 to 59)". Crab 1: 37 m from Kee-tul's bed; crab 2: 26 m from
  Okee-teel's bed; open pool water between, nothing else.
- Markers DQ0W.. and M8WB.. raised onto the ground (were 2.3 and 2.8 m under).
- World rock ArgoniaNewWorld.esm:6C9F4A (rockl01, its mesh reaching the camp path at the jetty foot) cleared.
- Promise p25 points at MN01's reworded trade line; stale BOARDINGPLANK/LOOK007 overlap acceptance removed.
- LOOK006/LOOK007 (hull and masts of one ship) stay accepted: one ship in two models.
- g9's five let-go clear rows: the rebuilt world places no plant within 400 units of them; nothing in the tent.
- draft.plan has its hostiles and indoors rows; outpost: eat and sleep indoors where the household has a building.

## Last verdicts
- spacing: 0 failing (two mudcrab rows accepted as the owner's). promises --check PASS. draft plan PASS.
- build and check 2026-11-30: 17/17 green (before: streets, overlap, promises red). replay: 0 conflicts.
- draft people (684927e45): 0 rows changed, 5 hand rows kept (n4 answers). Lead may ask a narrow rerun.
- captures: ~/.argonia/scratch/places/outpost-m13-m65/ (dock from arrival, crabs, croc from each stop, barge).

## Decisions
- Worktree `out` must be a link to the main tree's out (a real one gave a wrong rock cloud and no bundles).
