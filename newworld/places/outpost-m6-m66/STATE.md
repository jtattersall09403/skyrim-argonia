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

**Decisions.** The "other water to the west" is the pool beyond the rise. My jail-stage fix was withdrawn for the
Reed-Sill lane's (2431c5cfa).
