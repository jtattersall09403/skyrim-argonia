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
- Follow-up (2026-12-04): stock table regenerated (guards wear 00ADB1); three keepers in their shops 8 to 20
  (R34, R32); R29 accepted by a `life` row of draft.accepted_checks; the north road's 44-degree platform stair
  (no walking mesh on it) replaced by a graded mud ramp onto the landing walk's north end, path path.add.northramp
  joins the network; the elders' hut door is "Vosh-Leera's House" again (main quest MN02 to MN04 names it).
- First landing on main (a01fe2f3f): the ramp and the follow-up above, 19/19 green.
- Second landing, committed and rebased, waiting on the lead's word (landings go one at a time): 54 bare rows;
  embers LOOK111 on the flame; brazier 5V57 with flame and light +20 x; pot CAK78 off the seat; a cook stand
  (King of the Murkmire 1AD604) with its light; SeekhatEldersHut "light" directional [40,36,30] fade 0.2 (the
  studio draws no cell light, judged by numbers only). Build check 19/19 green.
- Banners rehung (signhang rehang, skinned: plumb, no swing): market banner at its rod, 11 clear of its post. The
  elders' rod sat inside the thatch, so a plumb cloth crossed the roof: rod and ties moved under the eave's lip
  (y 173481, z 1268), set moved 90 west off the window onto plain wall, banner 0.7 so it clears the porch deck
  (25 clear). Draft check fast phase PASS.
- The "pink land patch" west of the north landing walk is no texture: it is the studio's stand-in box for the
  warden's CrossedArmsIdleMarker LOOK107PLACE (-85450, 174600); the game draws nothing there.
- Next: land on the lead's word; drop the branch's Atlas commit if main moved, rebuild, republish, mark, land.
- For the lead: out/newworld/map is shared across trees and every build rehashes all pages, so Atlas publishes race.
- Decisions: Foul pool right (default sick); mud bank, not longer posts; eggs in sap and in the west nest accepted;
  a ramp, not a flight, where a walk's end stands 70 over the ground (no Murkmire flight that short walks).
