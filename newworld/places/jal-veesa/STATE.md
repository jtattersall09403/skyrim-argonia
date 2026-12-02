# jal-veesa: state

A market town of the Sedge-Wardens round a sick Hist on its mound (record: `python3 -m tools.newworld.place_card jal-veesa`).
Source Seekhat Yol (King of the Murkmire), three Alten Meerhleel houses added at the south edge. Drafted; the owner
has an open autosave (12 ops: two tree removals, one tree moved and back, the bed roll; replay 0 conflicts). Never
touch his rows: 8787H3RP, XTZWPVX8 (removed trees), 02F244QX, 1C08XYCB (bed roll, answered).

## Quest states (states.jsonl)
- hist-sick (default), hist-healed (MN19 Use), hist-dead (MN19 Take/Give), on markers STATE.HEALED/DEAD/SICK.
- Living tree 7SWK and amber pool are HEALED-only; SICKHIST and SICKPOOL are SICK-only; the sap tap LOOK039PLACE
  stands in sick and healed (STATE.DEAD opposite).

## Pass 2026-11-30 (issue #108)
- Shrine: one, the sap tap LOOK039PLACE (`draft.shrine.ref`, written to stations.found by `draft stations`); the
  eight gland rows were matched by an old rule (fixed). The blessing is read from the record's words (waterbreathing,
  resist poison for an Argonian).
- Gives 9 (trader-spells) -> Jeshun-Tal, spell-trader, sells from his house ("Weir-Warden's House"; scrolls and a
  primer on his table; trader row in the stock source); 10 (communion) -> Weeltul; deed quest owed (nw-magic M30).
- Indoors (town): services in 3/3, day 61%, 0/10 rooms empty; every routine hand-set (routine_hand).
- Law chest: AltenBunkhouse, north wall (7962, -3478), front to the room.
- Overlaps: 14 pairs accepted after sections (rock footings, Seekhat Yol's own joins).
- Road: the world road's bed in town is two fragments (landing boardwalk, north pier); painted out as the town's
  verge (paint rows by agent); boardwalk and pier stand as carried (the move was reverted at the lead's ruling).

## Signs and banners (2026-12-01, #108 item 37)
- Market (Sells-Dry-Fish): reed-mat trade banner, general trader (SIGNMARKET*), `signhang flat --rod` on the
  lane-facing post north of the store's door, foot at ~1.1 m. Spells (Jeshun-Tal): disc `walldisc` (SIGNSPELLSDISC)
  north of his door, 1.6 m, facing the west walkway. Elders' hut: Mud Mother Grove's clawed hide banner (SIGNELDERS*)
  `flat --rod` west of the door, facing the bridge: the town is its elders' (no faction banner of theirs).
- Fish-smoker's stall (Mizeera, food and drink; #118): the lodge's disc (SIGNSTALL*) hung `disc` from Alten's mud-hut
  pole (SIGNSTALLPOST, scale 2, 30 into the ground) at the stall's NW corner, beam west, faces to the lane and market.
  The stall's own posts cannot carry it: the studio's mesh of marketstand01 has holes where the posts are.
- Not hung: bunkhouse, dockmaster, trainer (Skyrim's trainers hang none), the Toh-Reel-Ka (secret).
  Kept from the source: five bunting lines, the carpenter's Saxhleel tapestry, the store's plain blue cloth.
- Eaves are 2.5 to 2.8 m over the decks: no beam-hung blade sign fits; flat hangings by decision.
- Built plugin read back: the disc and the reed mat carry their own texture sets on the right shapes (drum, Banner1_Banner).
  Last: build + check jv-signs-build4 17/17 green, built check current; spacing 0 failing; replay 0 conflicts; probe 0.

## Pass 2026-12-02 (#118: doors, stall sign, arrival)
- Doors: all 12 outside doors seen from the walk at eye level (9 Seekhat thatch doors in their frames on their decks,
  3 Alten mud-hut doors on their porches against the wall, as Alten Meerhleel sets them); rooms probe 0; plugin rows
  match the files. The "160-485 from any building" was origin to origin. No door changed.
- Arrival: jal-veesa.ARRIVAL (XMarkerHeading, persistent) at the meeting of the two major roads north of the town,
  head of the landing boardwalk, facing 189 (into the town).
- SeekhatRitualMarker's 10 children (bloody human bones and blood decals, 70-100 over the ground): keep them hidden.

## Last checks
- draft check --no-build PASS; seat 0; spacing 0 failing; promises PASS; townplan holds.
- build + check jv-build5: 17/17 green, built check current.
- Next: build + check after the #118 pass (job jv-118-build).
