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
  road, a painted woven disc (scale 1.8, eye height) on each pole's road face LOOK140/141 (#118 item 4); stall disc SIGNSTALL* on post SIGNSTALLPOST. The woven disc's body falls in the game: never hang it alone.
- Owing (native law): work spot M0EXWP and mat F4P5E at the west wall of house08; return spot G00TQ.
- Windows: the Levy Bunkhouse inside on four walls; the elders' hut and the egg-tenders' quarters one each in the
  door wall, outside and inside (KotM house window 010642).
- Arrival jal-veesa.ARRIVAL at the roads' meeting north of town, facing 189. Approaches in approaches.json.

## Population cut (2026-12-04), landed
- 22 to 13 by the owner's ruling; gone with beds, stock, talk and scenes: Jaxeel-Ra, Ixheela, Hokaxu, Tsemeena,
  Sheeluxa, Taxhu-Neel, Okazhu, Tikaasi, Luxeela. No house left empty; SmithyHut is Walks-To-Stormhold's House.
- The guest mat and elders' hut are Vosh-Leera's (promise p07); the old-days talk went (no give needs it); rope
  directions go to Sells-Dry-Fish. Scenes: arrival and 13 town scenes (Riverwood: 22 in Skyrim.esm, 9 in its
  inn), every stayer in one or more; evening spots set so each scene's pair meets (fire, pool, east walk).
- Azhuuk-Ma indoors by day (5.2 outdoors of 5.9); Dazhul-Tei and Walks-To-Stormhold sleep 22 to 6 (R31);
  Vaxu-Teel's 17-19 round stands at the south way in (A7, Jaxeel-Ra's old post).
- Tool fix: voices native share capped by the check (test). items.json is main's; main merged (2c9645e05).
- Checks: draft check PASS (build), promises PASS, identities 2 old backstory-length notes, talk_check 0.
- Walk 3 retake (walks retake4, retake5, own bench, hash proved): F007 F008 F015 F024 seen; F005 not-a-fault
  (decided sick look). F010 not-a-fault (1415-1417): built LAND = studio ground along the line (<15 u);
  4W48AB's west posts (54-112 over the slope) taken by a mud bank levelled at 630. Draft check PASS, 20/20 green.

## Deploy walk 1 (2026-12-05, walk 2026-12-05-jal-veesa-deploy1, stills 1555-1704, film jal-veesa-1 23.4 MiB)
- Seen cured: F001 F002 F004 F006 F009 F011 F012 F016 F018 F020 F021 F027 F028 F030 F031.
- Reopened (cures owed, on the place files): F022 sand hump on the north walk's end; F023 black slats/rods;
  F025 the three Alten doors proud of their walls; F026 elders' banner dark and small; F029 no animal near;
  F035 door-out text 'Argonia' (world build: name the place's cells; location reads 1.00, map marker shown).
- New: F032 tripod in south road; F033 east way under the deck, no way up; F034 bench in the north walk's mouth;
  F036 Vaxu-Teel and Dazhul-Tei held all night in scene Town14 (0x8000BA). Item 15 otherwise staggered (in 18-01, out 7:30-9).
- Owner (2026-12-05): no new rows unless really broken; burn down the known ones.
- Next: cure the reopened and new rows narrowly (place-change), then a re-check of their stands.

## Earlier (walk 1, two landings: a01fe2f3f, 80480cce4) — all 21 walk-1 rows closed; ledger walk-faults.jsonl
- The "pink land patch" west of the north landing walk is no texture: it is the studio's stand-in box for the
  warden's CrossedArmsIdleMarker LOOK107PLACE (-85450, 174600); the game draws nothing there.
- Decisions: Foul pool right (default sick); mud bank, not longer posts; eggs in sap and in the west nest accepted;
  a ramp, not a flight, where a walk's end stands 70 over the ground (no Murkmire flight that short walks).
- #118 bench 2026-12-04 (stills 1251-1417, plugin 0d041495): 12 doors in walls or frames from 2-3 angles (item 22,
  no cure); both stall signs on their poles (25); elders' banner raised 35, tail 52 over the floor (4); no animal
  within 80 m of the arrival, Spike-Oxen 400 m north (8); night guard's torch with its heat card hidden: no plane
  from four sides at 22 and 02 (20; the A/B's coc crashed the game, so no before still).
