# jal-veesa: state

A market town of the Sedge-Wardens round a sick Hist on its mound (record: `python3 -m tools.newworld.place_card jal-veesa`).
Source Seekhat Yol (King of the Murkmire), three Alten Meerhleel houses added at the south edge. Drafted; the owner
has an open autosave (12 ops: two tree removals, one tree moved and back, the bed roll; replay 0 conflicts). Never
touch his rows: 8787H3RP, XTZWPVX8 (removed trees), 02F244QX, 1C08XYCB (bed roll, answered).

## Quest states (states.jsonl)
- hist-sick (default), hist-healed (MN19 Use), hist-dead (MN19 Take/Give), on markers STATE.HEALED/DEAD/SICK.
- Living tree 7SWK and amber pool are HEALED-only; SICKHIST and SICKPOOL are SICK-only; the sap tap LOOK039PLACE
  stands in sick and healed (STATE.DEAD opposite).

## Pass 2026-11-30 (issue #108): one shrine, indoors, law chest, overlaps, new gives
Decisions:
- Shrine: the 8 "shrines" were glands+roots matched by run.SHRINE_EDID (fixed: living HistTree/Trunk only). The
  `stations` stage now writes found.shrine (shrine_carrier); `draft.shrine.ref` = LOOK039PLACE, the sap tap where
  Weeltul kneels: the one ref in both living states; the pool is a water activator the shrine swap would strip.
- New gives today: 9 trader-spells (the weir-warden) -> Jeshun-Tal (role spell-trader, sells from his house);
  10 communion -> Weeltul (resident give; the deed quest is nw-07 M30). communion is NOT_A_PLACE_SERVICE.
- Trader: AltenGeneralStore is named "Jetty Market" (draft.room_names), so record and map agree; check by eye.
- Indoors plan (town: services 70%, day 60%): trainer Keeshu-Ra in her house, spells in Jeshun-Tal's, elders,
  plaiters, rope-makers at home; outdoor workers home at midday; Vaxu-Teel leads the watch from the bunkhouse.
- Law chest: AltenBunkhouse (the levy's post).
Done: tool fixes (shrine rule, communion, spacing; blessing read from the record's words, Shrine.cs compiled);
`draft stations` -> found.shrine [LOOK039PLACE]; promises p33/p34 and p31 re-pointed (promises --check clean);
14 overlaps judged by sections and accepted (rock footings LOOK001-004 under 4W48's posts; the rest Seekhat Yol's
own joins, unmoved); 2 stale acceptances removed; routines by hand (agent-20261130T165739, routine_hand):
spacing = services in 3/3, day in 61%, 0/10 rooms empty; `draft people` gave Weeltul communion.
Next: chest in AltenBunkhouse + draft jail; road pieces (walkway05 0M114 on the south branch; docksends 5J47/AJ8S
on the high north pier over the main road); furnish Jeshun-Tal's spell counter, Keeshu-Ra's training room; build+check.
