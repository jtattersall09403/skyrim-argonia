# jal-veesa: state

A market town of the Sedge-Wardens round a sick Hist on its mound (record: `python3 -m tools.newworld.place_card jal-veesa`).
Source Seekhat Yol (King of the Murkmire), three Alten Meerhleel houses added at the south edge (jetty market,
Levy Bunkhouse, Dockmaster's House). Never touch the owner's rows: 8787H3RP, XTZWPVX8 (removed trees), 02F244QX,
1C08XYCB (the elders' guest mat, ours, kept: the record promises a traveller's mat there).

## Quest states (states.jsonl)
- hist-sick (default, 4E 201), hist-healed (MN19 Use), hist-dead (MN19 Take/Give), on markers STATE.HEALED/DEAD/SICK.
- Living tree and amber pool sap.7SWK are HEALED-only; SICKHIST and the foul pool SICKPOOL are SICK-only; both pools
  at -87818,174006,498 scale 2 in a dish dug level at 476 (walk 1). Sap tap LOOK039 (scale 3.5) in sick and healed.

## Standing
- Shrine: the sap tap; gives 9 -> Jeshun-Tal, 10 -> Weeltul; law chest in AltenBunkhouse.
- Signs: market reed-mat banner SIGNMARKET*; spells disc SIGNSPELLSDISC; elders' hide banner SIGNELDERS* west of the
  elders' door; way-in banner SIGNWAYIN* east of the boardwalk head; stall disc SIGNSTALL* on post SIGNSTALLPOST.
- Arrival jal-veesa.ARRIVAL at the roads' meeting north of town, facing 189. Approaches in approaches.json.
- Life by household, routines, one thing per household: as of the 2026-12-03 integration pass (git log).

## Walk 1 (2026-12-03/04, lane/jalveesa-walk1, worktree /home/ubuntu/wt-jalveesa-walk1): ledger walk-faults.jsonl
- Done (committed on the branch): fires on decks (burners, one smoke at the smoker's fire, fish on the racks);
  sap pool (sheen darker, dish dug to full size, nests on the bank, eggs in sap accepted); spigot scale 3.5;
  bunkhouse bunks and chests; doors (names, landings 110 in facing the room, outside facing the lane, market ramp;
  adds.away fix + test); mud bank under the north walkway; deck ferns (12) gone; erut K3YK off the rope bridge.
- Ledger: 12 cured, 2 not-a-fault (F013 porch doors, F014 door cross-bar); open F003, F009, F016-F020.
- Next: group 8 signs (falls check, banners plumb, way-in banner, elders' banner, stall goods, bedroll), 9 other
  culture, 10 mud paint, 11 windows, 12 scroll in the Fishers' hut; then land when the lead says (main red).
- Waiting on the lead: the bare stage (grass through decks and pool); landing.
- Decisions: Foul pool right (default sick); mud bank, not longer posts; eggs held in sap accepted (3 rows).
