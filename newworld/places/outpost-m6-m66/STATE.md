# Teel-Fen Weir (outpost-m6-m66): state

**What it is.** A weir-wardens' camp of the Veesa-Teeleel round a young sick Hist at a creek head. Source: Huluxinoag
(King of the Murkmire), turned 80 degrees; tents from Ree-An-Wo. Main quest 3 (MN03) takes the player to the Unbound's
reed hide, about 180 m west over the rise.

**Signs and banners (2026-12-01, #108 item 37).** The carried source held none.
- Heem-Jasa's mark: the sap seller's and alchemist's woven disc (SIGNSAP*: beam, two discs, ties, chime) hangs from a
  pole of the walkways' own kit (LOOK020PLACE, scale 2) at the roadside where the road from Ushaan Camp arrives, beside
  the young Hist. The beam's top is 3.1 m up and faces 211 degrees, so the disc's faces look along the road. She works
  a few metres on.
- The wardens' banner: Mud Mother Grove's clawed hide banner (the Veesa-Teeleel's own, as at Jal-Veesa's elders'
  hut) on a rod (SIGNWARDENS*), on a second pole (LOOK021PLACE) at the west edge of the wardens' waterside platform,
  north of the plank from the camp. It faces west, toward the plank.
- Not needed: the reed hide (the Unbound are secret and have no banner), the weir and landing (they are work, not
  trade), the south-west family platform (a home), and trade banners and boards (foreign, or too public for a wary
  camp of five).
- `signhang` fix: a cloth hung `flat --rod` hangs from its rod, so a pole narrower than the cloth carries it (test).
- The lights stage added the cooking stand's and the Hist lantern's lights, which a newer draft-check rule asks for.

**Last checks.** draft check (fast) PASS; build + check 17/17 green, built check current; probe --all 0. Built plugin
read back: ArgoniaSignDiscSap_OutpostM6M66 (STAT 0304B8) swaps shape `drum` for TXST 0304B7 (argonia\signs\
disc-sap.dds); both disc refs (0304AF, 0304B0) name it. Captures: out/places/signs/outpost-m6-m66/.

**Pass 2026-12-02 (#118).** Vasha-Ree's bedroll TF24BEDROLL lay across the waterside tent's west side: moved
(+173, +44) to the tent's middle, its length along the tent (sections: clear of both slopes). The Owing bedroll
YTSF.. (place.json `owing.bed`, nobody's own bed) moved from the Hist's ring to the north tent LOOK002, under its
cloth on the deck (the lead's decision: the ring stays the minder's). The "bits of stair in the ground": 18KF.., a
source flight standing alone in the mud south of the camp with no deck within 3 m, deleted; the other six flights
each meet a deck or walkway (looked at). arrival.json: on the road from Ushaan Camp, facing the Hist and the sap
disc. Banner: the wardens' hide banner stands (no authored Veesa-Teeleel banner: a gap in our set).
Parity: TF89SPIGOT is a tap in the Hist's trunk (section), held by the tree: accept once the check lands.
Checks: probe --all 0 (2 accepted), draft check fast PASS; build after the integration lands.
People hand work (after the integration): warm-hands markers and seats by the fire TF26 and the pot TF29.

**Decisions.** The "other water to the west" is the pool beyond the rise. My jail-stage fix was withdrawn for the
Reed-Sill lane's (2431c5cfa).

**Pass 2026-12-03 (#118 living towns).** Heem-Jasa, the Hist-minder, works 8 to 20 at a kneel (LOOK022) on the
young Hist's west side, clear of the nests; Paa-shei brings her food at noon (12 to 13 at the kneel, a bowl of stew
beside it). The family fire TF26: a crouch, warm hands, three seats; Paa-shei's pause at the tanning rack on the
deck. Life R33 0 faults. The last built check had no parity finding (TF89 needs no acceptance).

## Walk 1 (2026-12-04): bare painted (28 rows), wardens' banner plumb (skinned banners hang at no tilt), cook stand on the burner with pot over the flame (F001); deck grass cured by bare (F002); sap pool green slab is art (F003, nw-art); F004 retake. Retake 672-685.

## Benches (2026-12-04)
- bench1 (plugin ca88f226, tree de3ebd0dc): F001, F002, F004 seen; F003, F005, F006 not-a-fault; F007 (the young Hist's root plate) cured by sinking the Hist 20 units, to be seen at the next bench; a mock turtle attacked in the country (the wildlife lane's).
- Next: draft check PASS; bench when the machine is free after Jal-Veesa and Karsh-Naal; land on the lead's word, drop from the owed list.
