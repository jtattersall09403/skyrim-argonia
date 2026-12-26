# A place's streets and spaces

The outdoor half of "furnish and dress <place>" ([place-interiors](../SKILL.md), Furnish a place, step 7): the same plan, the same command, the same
sample at the end, the same rules for how a thing is set ([setting things](setting-things.md)). One list holds every street and space of a place, and one
run fills them. A space its builder handed over with its own `furnish.json` is placed from that
([from its builder's furniture](from-its-builders-furniture.md)); what stands in the city's own models is known to the run and never placed again.

**Light first**: every outdoor fitting already there is lit (`place-light`, The fittings already there).

**The spaces, planned.** The whole-place plan splits the outdoors into its streets and spaces (a square, a market, a court, a yard, a lane, a landing, a gate's mouth) and
asks of each what it is for, who uses it and when, what stands there for that (stalls, benches, a well, crates of a trade, a cart, a boat), and what frames it
(walls, trees, the seams of what is built). It gives a spot, left free, to each person and thing a quest stands there, to the law's labour with its bedroll and
to where it lets a person go (`place-law`), to a meal at midday and seats in the evening, and to each ride that leaves from it. A kit-built place's spaces and
their uses are the kit's (its zones, `spaces`, arrivals and reserves); its signs, doors and lights stay exactly as the kit built them. A place no kit built says its spaces in
`newworld/places/<place>/yards.json`, in the form of [spaces for dressing](../../../../docs/design/spaces-for-dressing.md), and is then dressed by the same list and run.

**Covered and open-sided spaces** (an arcade, an open-sided hall or room, a porch, a market stall under its awning) are a kind of space of their own, each with its own
row. Under the cover it is planned as a room: who uses it, its groups along the back wall and round the posts, its light, what hangs from the
beams. At each open side it is a street: the way past and the way in stay clear. Goods that rain spoils (bread, cloth, paper, salt, spices) are laid only under a
cover. A stall is one group with one holder: the counter on its pitch, that seller's own goods (`place-stock`, Goods on show), the seller's spot behind and the
buyer's before it. A stall the city built whole, taken in as one piece, is stocked by `python -m tools.places.placing stall <place>
<its ref> --person <seller> --at <where he stands, by the stall's axes> --write "<why>"`: its counter, steps and
shelves are found on its triangles and filled from that list; what stood there before goes with `--clears`.
A porch or vestibule before a door is dressed as its maker dresses that entrance, read from the maker's own uses of
it (every source bundle that places the piece): Black Marsh leaves its mud dwelling's entrance bare but for its
door and, in some, a light. Nothing stands on the way from the porch's mouth to the door.

## Placing

The list is `newworld/places/<place>/outdoors.json`; Gideon's is the model. No row holds a position. The command writes, places, measures and stocks (`ground`, `streets`, `view`), and stops where a
row is owed.

1. **A row for all of the ground that is short.** The run says all ground no row holds.
   - *What is short*: `python -m tools.places.placing bare <place>`. A place its builder dressed may pass as it stands and is then finished; in one part dressed only the
     spaces under the figure get a row.
   - *Which ground*: a space's row says its `zones` (the kit's, or the spaces of `yards.json`); a length of street its `street` and `between` (metres along it), as
     `python -m tools.places.placing stretches <place>` prints them with their area, zones, homes and trades.
   - *Its name* (`space`) is its own. A run takes up what an earlier run of that name placed, so it is never the name of a layout or a builder's space whose things
     are to stay; what the stock, the people or a promise speak of stays whatever its name. The run
     refuses a name another list of the place has.
   - *A road through open country* says `"country": true` with its `street` and `between`: the land that falls away from its kerb is planted by its growth's
     `trees` and `bank` (groups of plants to each 100 m2), never the road itself or a walk.
   - *No ground is bare by its use*: a ring, a stair and a back passage are dressed too. A street that climbs is floor on every broad tread, and the earth beside a
     great stair takes a `bank`. `"bare": true` is only for ground another place's list holds, and `of` says which place.
2. **`why`**, from [how Skyrim's streets are dressed](skyrims-streets.md) and its people: who uses it and what for, from the programme and the people. A stranger should be able to tell from the things alone which trade's street this is; two neighbouring rows that would read the same are written again.
3. **`defaults`**: the `palette` (the city's own pieces by word, `tools/places/placing/palettes_outdoors.json`), `"fronts": true` and the `growth`.
4. **`growth` fills the view.** Most of the dressing seen in a Skyrim street is plants: trees in courts and at a pavement's edge, creepers on blank walls and piers, ferns
   at a wall's foot. It is said for the whole place, and again in a row where a space differs:
   - `climb` (share of blank wall grown over), `foot` (share of wall foot planted), `trees` (to each 100 m2 of open ground) and `why` (whose neglect or care it is);
     ground where nothing climbs or grows says 0 and the reason;
   - its kinds are the region's own in the palette, in sizes that suit a street;
   - *where the run grows none*: on a road, a path or any walk, the way in from the road among them; across a window or a lamp; near a door (a tree twice as far off as a
     fern); under a roof; on a bed under water; on boards: a jetty, a deck and a ship are dressed with goods alone, and over water a fern grows in a stone quay's joints and a
     tree nowhere;
   - *what each grows from*: a tree in a paved court has a kerbed bed of earth, laid with it, and none stands in a country road's own stones; a creeper hangs from a ledge, an eave or its wall's end,
     never from blank wall. `python -m tools.places.placing rooted <place>` reads what grows already for all of it, and `--cure <ops.json>` writes the strokes;
   - a burial ground is planted at its graves, as four in five of Skyrim's are, with the `votive corner` set beside them.
5. **`sets` say who lives there**, by word (`sets_outdoors.json`). A set is one trade's or one person's working spot or heap: bathers' shoes and linen on
   a bench, the watch's fire buckets, a clerk's rolls beside his bread. Prefer what a trade leaves standing (a stall frame, a cart, goods stacked under an arcade)
   to pots, which are too small to fill a street. Where a space's people have no set of their own, write one there: the thing they work at, then two or three small
   things only they would have. A set in over a fifth of the spaces is told, and is replaced by particular ones. `"cargo@crate stack"` stands on the kit's
   pitch of that role. A stall says its `holder`, and its goods are what the traders' list says that person sells. A counter the kit built itself is
   said under `standing` (`{role: ref id}`), and goods are laid on it. In a small open court, goods go where people come in and work, not all into its one dark corner; a narrow pier
   is dressed along one side. Where a space has little wall, what stands against walls goes to its edge by itself.
6. **House fronts are not listed.** `fronts` finds each house whose door opens on the space and who lives there,
   and `fronts.json` gives what a trade leaves at its door; the other houses have one set or none, in Skyrim's share
   ([At a door](skyrims-streets.md)). A trade it does not know
   gets a row there, once, for every place. A shop's or a hall's front has the largest true thing of its trade (a rack of smoked fish, nets on their frame, a hide on its frame, a pot
   rack or kiln, a nest mound, a boat drawn up), since a pot, an egg basket or a jar does not say a trade from the street. A thing Skyrim builds of parts is laid whole (a log on its
   sawhorse, a hide on its frame): a cut log alone is a plank on the ground. It stands in front of the porch, where a walker on the approach sees all of it.
7. **Goods to Skyrim's number.** Where a row's sets and fronts leave a space short, the run draws from the place's common goods (`goods` in `defaults`: a set and its share, as `{"casks": 3, "wood store": 2}`; a row of another kind says its own) until as many things are set down to 100 m2 as in
   Skyrim's streets and yards, and as many that open. In a yard of few square metres those are `kept jars` or a cask: one of them opens however small it is. Casks, sacks and crates nearest the doors open: each has its owner and its stock row, written after the run.
8. **What the run keeps clear**: the cartway, stoops and stairs, a door's ground, the spot of anyone who works or stands there with their way to it, and what the kit keeps clear; it uses a pavement only
   where the way past stays open, and every space's ways are walked after it is filled. Goods set down where the land grows grass or reeds get a trodden
   patch under them in the same run, and the land under a kit's road or lane is bared of its grass (`draft bare <place> --only goods,paving`; a builder's own goods too, when the call is given alone). What leans (a shovel, a wheel off its cart) is tipped until its top meets the wall it leans on, and is taken up where there is none; what grows is read against the ground and the doors. Each seller is stood behind the stall as it was placed, facing whoever buys, in a ring of 48.
9. **What was left out** is in the space's `log.txt`, each with why. `python -m tools.places.placing streets <place> <space> --ground` draws what is underfoot, bright where a thing may stand. Cure by class: a set that fits
   nowhere gets a smaller piece or another way to stand, a kind of ground read wrongly is the tool's, and only what is true of this one space is its row's.
10. **The measure** (`view`, or `python -m tools.places.placing bare <place>` alone): a walker every few metres of every street and space, how much of what they see close by is dressing and
   how many looks have none (the world's own plants round it, a kit's living hedge and a works' heaps and hoist are dressing too, as Skyrim's are), against the middle of Skyrim's own five cities, streets and yards apart (`newworld/sources/life/skyrim_streets.json`). A space
   under it gets more growth or another trade's set. A space at it is finished. The lane check holds a changed row to the same.
11. **Its cost.** The run plants what shows and leaves out what does not: each plant is weighed by what walkers see of it against its triangles, and a space over Skyrim's dressed share loses the least worth first
   (`python -m tools.places.placing thrift`; the run calls it before it writes). So a palette takes broad plants of few triangles, and a held piece dear for a street (over 700 triangles, or of several materials) has its
   light kin in `newworld/sources/life/light_kin.json`, one row for every place. A thing taken or opened is drawn by itself, once for each of its materials: casks and crates away from the doors stay statics, and so does always a
   tool that leans (a loose shovel slides as its cell loads and ends inside the sill it leant by). What is joined, and the count the heaviest view is held to, are [place-kit-finish](../../place-kit-finish/SKILL.md)'s, section 4.

After the place is built, `python -m tools.places people_mesh <place>` proves that each person still reaches their spots. The outdoors' own checks are the seams and
the grass ([place-grounds](../../place-grounds/SKILL.md), Bare ground). What a place asks of its builder so that all this works is [spaces for dressing](../../../../docs/design/spaces-for-dressing.md). One thing alone outdoors (a story thing, a
sign, a plant at a seam) goes in by the hand's verbs (`place-look`, Placing a thing).
