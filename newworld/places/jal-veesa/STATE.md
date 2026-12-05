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
  road (its two woven discs taken off, owner 2026-12-05: discs are trade signs only); stall disc SIGNSTALL* on post SIGNSTALLPOST. The woven disc's body falls in the game: never hang it alone.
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
- Cured (landed --place): stall trader Mizeera 8-18 at LOOK033; F022 steps LOOK148 sunk; F025 frames LOOK130/139/142;
  F026 banner rehung; F032 tripod gone; F033 flight LOOK146STEPS to the Stormhold road; F034 bench off the mouth.
- Closed: F023 not-a-fault (stand inside the market wall; stands added outside, -84503,168988@104); F035 not-a-fault
  (Riverwood does the same). Left: F029 (wildlife lane), F036 (scenes builder lane; facts sent).
- Deploy walk 2 (plugin 010f161fcd2b, f14344609; stills 1992-2027, film jal-veesa-2): seen F025 x3, F032, F033, F034,
  stall trader; F022 steps and gate discs not in it. Rows unclosed: deploy record names 8034429344a2. Steps walk zone added.
- F025 reopened (owner: doors outsized, raised): cause, plan add rows had no scale, adds.py rows() laid 1.0. Cured: source
  scales (houses 1.3, upper 1.05, lean-to 1.3, frames 0.95, doors 1.0); market house moved whole 110 local x, signs with it;
  dockmaster sunk 22 to its old floor; arrivals on porches; walks re-laid round houses; apron bench+basket W corner.
  doorfit at 1.3 all pass (sill ~0; mouth 186/192; headroom 174/150/175; window 1.25-1.35). Dock spur re-laid to the
  bunk walk (old line doubled it through the closed gap); bunk walk round its east side; porch starts reasoned; edge rocks.
  Lamps LOOK094 + 170-175 (units lantern.g-i) on the bunk walk. Landed 2026-12-05; lane check green.
  Next: filmed re-walk at the next deploy that holds it (F022 steps, F025 three doors, the sign) closes F025.
## Earlier (walk 1, two landings: a01fe2f3f, 80480cce4) — all 21 walk-1 rows closed; ledger walk-faults.jsonl
- Decisions: Foul pool right (default sick); mud bank, not longer posts; eggs in sap and in the west nest accepted;
  a ramp, not a flight, where a walk's end stands 70 over the ground (no Murkmire flight that short walks).
