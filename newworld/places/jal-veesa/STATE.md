# jal-veesa: state

A market town of the Sedge-Wardens round a sick Hist on its mound (record: `python3 -m tools.newworld.place_card jal-veesa`).
Source Seekhat Yol (King of the Murkmire), three Alten Meerhleel houses added at the south edge. Drafted; the owner
has an open autosave (12 ops: two tree removals, one tree moved and back, the bed roll; replay 0 conflicts). Never
touch his rows: 8787H3RP, XTZWPVX8 (removed trees), 02F244QX, 1C08XYCB (bed roll, answered).

## Quest states (states.jsonl)
- hist-sick (default), hist-healed (MN19 Use), hist-dead (MN19 Take/Give), on markers STATE.HEALED/DEAD/SICK.
- Living tree 7SWK and amber pool are HEALED-only; SICKHIST and SICKPOOL are SICK-only; the sap tap LOOK039PLACE
  stands in sick and healed (STATE.DEAD opposite).

## Standing (2026-11-30, #108)
- Shrine: the sap tap LOOK039PLACE; gives 9 -> Jeshun-Tal, 10 -> Weeltul; law chest in AltenBunkhouse; road bed in
  town painted as the verge, boardwalk and pier as carried.

## Signs and banners (2026-12-01, #108 item 37)
- Market (Sells-Dry-Fish): reed-mat trade banner, general trader (SIGNMARKET*), `signhang flat --rod` on the
  lane-facing post north of the store's door, foot at ~1.1 m. Spells (Jeshun-Tal): disc `walldisc` (SIGNSPELLSDISC)
  north of his door, 1.6 m, facing the west walkway. Elders' hut: Mud Mother Grove's clawed hide banner (SIGNELDERS*)
  `flat --rod` west of the door, facing the bridge: the town is its elders' (no faction banner of theirs).
- Fish-smoker's stall (Mizeera, food and drink; #118): the lodge's disc (SIGNSTALL*) hung `disc` from Alten's mud-hut
  pole (SIGNSTALLPOST, scale 2, 30 into the ground) at the stall's NW corner, beam west, faces to the lane and market.
  The stall's own posts cannot carry it: the studio's mesh of marketstand01 has holes where the posts are.
- Not hung: bunkhouse, dockmaster, trainer, the Toh-Reel-Ka (secret). Eaves too low for blade signs: flat hangings.

## Pass 2026-12-02 (#118: doors, stall sign, arrival)
- Doors: all 12 seen from the walk at eye level, in their frames. Arrival: jal-veesa.ARRIVAL (XMarkerHeading, persistent) at the meeting of the two major roads north of the town,
  head of the landing boardwalk, facing 189 (into the town).
- SeekhatRitualMarker's 11 blood children removed (lead's ruling). Way-in banner: the elders' hide banner (SIGNWAYIN*)
  east of the boardwalk head, facing the roads.

## Pass 2026-12-03 (after the integration: build, parity, life, hand work)
- Parity: 20 acceptances (walkway kit, trees, rocks, a plant, his removed tree); ZJKR (tree buried 4.7 m) deleted;
  3 seat-free rows left unaccepted for the mesh rule (bridge Y3N7 on its platform end, boats 6X0Q, MTYZ).
- Life by household: carriers' walkway fire (warm, seat), rope-makers' burner (seat, stand warm), smoker's fire
  (crouch, seat), the stall (browse, counter lean), benches on the market lane and at the boardwalk head, a look up
  the roads there, a prayer on the Hist's platform. Deck markers take an explicit z (`--above` is the terrain).
- Routines: Walks-To-Stormhold, Tsemeena, Luxeela, Mizeera stop at the market or the south weir in their hours.
- One thing per household: rope coils (Taxhu-Neel), mat stack and trap baskets (Kuxan-Deel's), mats (Sells-Dry-
  Fish's), boat planks (Dazhul-Tei). Tool: life counts a copied room's own source pieces (test added).
- R29: the elders' guest mat 1C08XYCB.. is ours, kept: the record promises a traveller's mat there (his note n2).
- Approaches (approaches.json): north way's mark the Hist, seen from 84 m out; its first street the north walk
  (path.add.northwalk, the source walk B9A3's run). South and east ways' mark the great swamp tree QVQ1. East
  threshold on Vaxu-Teel's patrol stop LOOK119 (15-17). Composed inside view: -87534,174403 on the bridge.
  Accepted (streets, approach rows): boardwalk widths (A3 ruling), inside views, east way's far mark = the town.

## Last checks (2026-12-03, level with the rebuilt world)
- lvl-refresh6: 19/19. Bedtimes 21:3, 22:6, 23:6, 0:6 (#118 item 15; the stage knows whole hours only). North
  road: flight LOOK001STEPS off the landing walk 0M1146's north end, path.add.northroad (dirt) over the road's last
  40 m to its foot, bench LOOK077 moved off it; road to threshold walks 2086 u (was 3601). Nothing open.
