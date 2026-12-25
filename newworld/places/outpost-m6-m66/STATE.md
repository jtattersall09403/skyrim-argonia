# Hist-Deek Fen (outpost-m6-m66, was Teel-Fen Weir): state

**What it is.** Three wardens of Jal-Veesa beside a sick young Hist, with thirty-four life-size seed dolls that they
grew round it as a guard, a house of root shaped like an egg, the root room where the hands are pared, and a hollow
wooden crocodile 180 m west with three Unbound in it. Main quest 3 needs it. The whole design is in [design.md](design.md).

**How it is made.** Custom kit Root and Sap: kit repository, branch `build/teel-fen`, PR 13, `cities/teel-fen`.
Models `argonia-teelfen`, bases `kit_statics/teelfen.json`; the dead man is `tools/newart/posed` (`python -m
tools.newart.posed`), base in `kit_statics/bodies.json`. The camp carried from Huluxinoag is gone.

**What stands.** The kit outside and in; the held Hist with its sick and dead twins, pool, eggs; held things (`…PLACE`
rows); furnishing of six outdoor spaces; people with beds and days; stock, needs, programme; the quests' seven spots.

**Last verdicts** (25 December): the built check 27 of 27; the place check passes on main's files; `reach` says yes from the
road to the jar (239 m), the note, the sap-takers, the ground under the scar, Heem-Jasa, the spears, the last figure and
the root room. The way to the jar passes beside a figure at -81632,140896, where its mesh is 0.46 m wide, on open ground.
Next: the people's talk (the talk agent), then the owner's look in the studio.

**After a new kit push:** in the kit checkout merge its main and `python tools/export.py take teel-fen <commit>`, then
`kit_intake data, statics, refs`, `kit_ground --land`, `rooms`, `planes`; the held things and spots are read again from
its `spots.json`. The models are the export of b5a31c24, the kit at b1847659. Never run `kit_intake clear-ways` here: the
way down opens on bare earth, and that step moves the arrival onto the bank. The pool's bowl is two `by: "agent"` rows of
`land.jsonl` over the kit's patch; the pool, its eggs, nests and plants stand on it.

**Left at 90** (the lead, 24 December, after looking):
- The inner wall of the crocodile has a thin black slit high on its right side (picture t11).
- Some roots of the hand wall end in flat points between the others (t19).
- A vein of sap on the left wall of the root room stops short in view (t21).

**Left at 90** from the one reading by a reader with no brief (25 December): soft ground texture close to the eye, and
green patches of ground with a firm edge. The one mark that was plainly broken, the open edge of the sap pool, is cured.

**Decisions.**
- The dead man is one of the four who cut the tree, killed by Hulzeeth's spear: Argonians do not fall ill, so sickness
  could not have killed him.
- The bowl by the last figure is for wetting the wood; the hat, the scarf and the finds in the hands are gifts.
- No sign and no banner: three people, no trade that a passer-by looks for.
