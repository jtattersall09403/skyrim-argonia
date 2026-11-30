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
- Tables refreshed (give_delivery, trader); story explorer and Atlas want republishing (lead).

## Last checks
- draft check --no-build PASS; seat 0; spacing 0 failing; promises PASS; townplan holds.
- build + check jv-build3: 15/17 (promises, stock: stale tables, now refreshed); jv-build4 running.
