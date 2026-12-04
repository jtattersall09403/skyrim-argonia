# jal-veesa: state

A market town of the Sedge-Wardens round a sick Hist on its mound (record: `python3 -m tools.newworld.place_card jal-veesa`).
Source Seekhat Yol (King of the Murkmire), three Alten Meerhleel houses added at the south edge (jetty market,
Levy Bunkhouse, Dockmaster's House). Never touch the owner's rows: 8787H3RP, XTZWPVX8 (removed trees), 02F244QX,
1C08XYCB (the elders' guest mat, ours, kept: the record promises a traveller's mat there).

## Quest states (states.jsonl)
- hist-sick (default, 4E 201), hist-healed (MN19 Use), hist-dead (MN19 Take/Give), on markers STATE.HEALED/DEAD/SICK.
- Living tree and amber pool sap.7SWK are HEALED-only; SICKHIST and the foul pool SICKPOOL are SICK-only; both pools
  at -87818,174006,498 scale 2 in a dish dug level at 476 (radius 480). Sap tap LOOK039 (scale 3.5) in sick and healed.

## Standing
- Shrine: the sap tap; gives 9 -> Jeshun-Tal, 10 -> Weeltul; law chest in AltenBunkhouse.
- Signs: market reed-mat banner SIGNMARKET*; spells disc SIGNSPELLSDISC; elders' hide banner SIGNELDERS* (upright on
  its rod, scale 0.75) on the elders' hut's south wall; way in: a bunting gate LOOK136 on two poles across the north
  road; stall disc SIGNSTALL* on post SIGNSTALLPOST. The woven disc's body falls in the game: never hang it alone.
- Owing (native law): work spot M0EXWP and mat F4P5E at the west wall of house08; return spot G00TQ.
- Windows: the Levy Bunkhouse inside on four walls; the elders' hut and the egg-tenders' quarters one each in the
  door wall, outside and inside (KotM house window 010642).
- Arrival jal-veesa.ARRIVAL at the roads' meeting north of town, facing 189. Approaches in approaches.json.

## Walk 1 (2026-12-03/04, lane/jalveesa-walk1, worktree /home/ubuntu/wt-jalveesa-walk1): ledger walk-faults.jsonl
- All 21 rows closed: 16 cured, 5 not-a-fault (F003, F013, F014, F017, F019), each with its note or why.
- Tool fixes on the branch: adds.away (outside landings face away from the door); classify ivy is wall-fixed;
  falls counts a copied room's carried pieces as support. Each with its test.
- draft check (fast phase) after the fixes: reds left that are not walk 1's (main's since 2026-12-03): R34 shop hours
  (Jeshun-Tal, Keeshu-Ra, Sells-Dry-Fish), R32 four wanderers at CAK78, R29 bedroll in the elders' hut, and the
  north road path path.add.n (-87122,176720 to -85300,175715) touching no other path.
- Waiting on the lead: the bare stage (grass through decks and pool); landing (main red).
- For a tool lane: a nest whose record is a plant kind holds nothing for the probe; no per-room light override in
  the build (the elders' hut's hard shadows); the woven disc needs a still copy to hang alone.
- Decisions: Foul pool right (default sick); mud bank, not longer posts; eggs in sap and in the west nest accepted.
