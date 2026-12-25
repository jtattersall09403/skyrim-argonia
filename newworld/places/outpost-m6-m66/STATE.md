# Hist-Deek Fen (outpost-m6-m66): state

**What it is.** Three wardens of Jal-Veesa beside a sick young Hist, with thirty-four life-size seed dolls that they grew
round it as a guard, a house of root shaped like an egg, the root room where the seeds are reared, and a hollow wooden
crocodile 180 m west with three Unbound in it. Main quest 3 needs it. The whole design is in [design.md](design.md).

**How it is made.** Custom kit Root and Sap: kit repository, branch `build/teel-fen`, PR 13, `cities/teel-fen`. Models
`argonia-teelfen`, bases `kit_statics/teelfen.json`. The dead man is posed by `python -m tools.newart.posed`, base in
`kit_statics/bodies.json`.

**Done.**
- Outside and in: the kit, the held Hist with its sick, healed and dead forms, its pool and eggs, the held things, six
  outdoor spaces furnished. The built check is 27 of 27.
- People: Heem-Jasa, Hulzeeth and Paa-shei, each with a bed, a whole day and their talk; the arrival scene is written.
- Services: the communion, Heem-Jasa's trade and her alchemy training, each matched to her hours.
- Stock, and the law (the Owing, with its work spot, mat, return and chest).
- Main quest 3's seven spots, all reached on foot. The way to the jar passes beside a figure at
  -81632,140896 on open ground, where the walking mesh is 0.46 m wide.
- The record, with its `idea`, `conflict` and `arrival` notes; every promise passes.

**Owed, on the build machine:** idle markers for the three, at least three point sounds, the tables made again from the
record. The place is on the owner's list of signed-off places, so `place_record check` reports the three added notes; no
word that stood in the record is changed.

**After a new kit push:** in the kit checkout merge its main and `python tools/export.py take teel-fen <commit>`, then
`kit_intake data, statics, refs`, `kit_ground --land`, `rooms`, `planes`; the held things and spots are read again from its
`spots.json`. Never run `kit_intake clear-ways` here: the way down opens on bare earth, and that step moves the arrival
onto the bank. The pool's bowl is two `by: "agent"` rows of `land.jsonl` over the kit's patch.

**Left at 90 (building work only).** A thin black slit high in the crocodile's inner wall, some flat root points in the wall
of hands, a vein of sap that stops short in the root room, soft ground texture close to the eye, green patches with a firm
edge.

**Decisions.**
- The dead man is one of the four who cut the tree, killed by Hulzeeth's spear: Argonians do not fall ill, so sickness
  could not have killed him.
- The bowl by the last figure is for wetting the wood; the hat, the scarf and the finds in the hands are gifts.
- No sign and no banner: three people, no trade that a passer-by looks for.
