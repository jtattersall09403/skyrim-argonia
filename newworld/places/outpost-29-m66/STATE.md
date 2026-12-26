# Marshgate Watch (outpost-29-m66): state

**What it is.** A hedge of mangroves on arched roots, 88 m long, planted by House Dres with iron bars between the roots
so that nobody could leave. The Thorn road goes through its one gap over a humped bridge. Four wardens sent by Fort
Thornmoth live in a reed house in the branches over the gap; a man could stand upright in the channel under the roots.
MN07's road passes here, House Cardruhn 2 and Bramman's Brethren 8 use it. The whole design is in [design.md](design.md).

**How it is made.** Custom kit: kit repository, branch `build/coldbrine-marshgate`, PR 17, `cities/marshgate`, one set of
scripts with Coldbrine Mine. Models `argonia-marshgate`, with sheets of `argonia-coldbrine`; bases
`kit_statics/marshgate.json`. The ground is one grid for both places: `kit_ground` reads Coldbrine's draft, the only one
with `heights.json` beside its `LAND.npz`.

**What stands.** The kit outside; held things (`...PLACE` rows: skiff, box, chains, pot, lantern, spears, weed, pack);
the Archwardens' banner on the outer west rail of the house; the furniture of the house and of the foot of the bar.

**After a new kit push:** `export.py take`, `kit_intake data, statics, refs`, `kit_ground --land`, `planes`, `clear-ways`,
`blocks --write`; the held spots are read again from its `spots.json` and `held.json`.

**Decisions.**
- Four wardens, one bed each, and the fifth mat for any traveller. The bar changes hands at noon and midnight.
- Foreign law with fines and no cell: the Archwardens hold their office from the Empire.
- One banner and no sign: nobody trades here.
- The crocodile and the snakes are at the lake end, 65 m and more from the wardens, each at one fixed level.
- The smuggler left only his pack: a crocodile takes a body into the water.

**Kit commit.** 4f749799. The kit's later commits change here only the hedge's closed faces, its cost and its far models, so it
is not taken again.

**Last check (26 December).** Whole draft check PASS, people 29 of 29 spots on the walking mesh, `life check` 0 faults, outdoor spaces 3 of 3 at
Skyrim's figure, the land under Coldbrine's stair cured. The hedge's top is even from afar, and there is no wet band at the water.
