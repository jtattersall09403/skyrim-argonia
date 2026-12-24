# Calvian Waystation: the design

This page sets out what Calvian Waystation is to a player: how it is made, its part in a playthrough, what it holds
and gives. It was built on 24 December 2026 as the owner asked on 20 December 2026 (#131, item 44): "Calvian way
station: build custom using the imperial ruin kit from the Gideon city build kits." Its minor local quests are not
written until he asks for them. It is also the slice's first Imperial ruin (owner, #125, 2026-12-14): "use as test case
for developing imperial ruins skills as part of the skills network".

## What it is in our world

A Third Empire staging post on the old way north toward Morrowind, behind the rise north of Jal-Veesa, roofless and half sunk in mud:
a low stone wall and a standing gate arch in a field of reeds, and a plinth with a worn Imperial eagle. Built for the
Legion's couriers; empty since the Legion marched out at the secession, its metal stripped (the record's `overview`,
`history`, `economy` and `look` notes). The Empire's forty years of road-building in Black Marsh, and its failure, are
lore (quoted: `story/lore/black-marsh-province.md:100`; `story/lore/topics/history-timeline.md:68`). Scavengers sleep
in its corners as they pass.

## How it is made

Custom, from the owner's city kits, by his choice (place-source, section 0), taken in by `place-kit-intake`.

The composition is `cities/calvian/ruin.py` in the kit repository (branch `build/calvian`), the plinth `plinth.py` and
the three furnished corners `yard.py` beside it.

- **The yard** is 32 m by 26 m on the shelf west of the draw. Every piece stands on one buried street level, so the
  ground lies well up the walls: a low broken wall is what shows.
- **The gate arch** is the kit's round arch, 6.4 m wide, in the south wall. From the rise a player sees sky through it,
  and the eagle beyond. It is the landmark, and the silhouette is one arch between two stretches of broken wall.
- **The walls** are eleven broken lengths of the ruin family (`RuinTooth`, `RuinBreach`, `RuinGate`, `RuinFall`,
  `RuinRake`, `RuinScarp`). The west side is whole enough to sleep behind; the north-east corner has fallen into the draw.
- **The tower** is one `KeepStub` at the north-west corner, a broken shell open to the sky. Neither it nor the walls were
  designed for a door, so no room is owed.
- **The plinth** is a new piece. Tried first: the kit's `Plinth` and `DucalBase` and Skyrim's Imperial blocks, all solid,
  and the record puts a chest in a hollow. Its hollow opens north, away from the gate, with its slab lying in the mud beside it.
- **The eagle** is held: Black Marsh's stone bird statue (`Black Marsh North.esp:15190E`), its wings raised. No held set
  has an Imperial eagle; tried were Skyrim's hawk pieces (Nordic) and Valenwood's griffin. The still shows a worn stone
  eagle.
- **The ground** is lowered in the yard by local patches, one level pad each for the camp, the tower floor, the plinth and
  the lookout.
- **The old road** comes over the rise from the Jal-Veesa side, through the arch, past the plinth and out at the fallen
  corner. It is trodden mud.
- **No banner or sign**: the Legion stripped the post and scavengers hide whose a camp is.

## Its part in a playthrough

Measured 2026-12-20 from the records: danger band D4; strength D4 (its boss), reach D3 (from the rootworm stop at
Jal-Veesa), reward D4; hostile. Its middle is 270 m north of Jal-Veesa's (moved there 2026-12-20, below), 270 m
across the marsh on foot from the rootworm stop. No main quest sends the player there; quest 12 of the Chainbreakers'
line, The Catch-Captain, does.

Role: **early warning**. It stands just over the rise north of the first village in a deadly band: found in the first
hours by a player who wanders north, fought later. Its five foes are fixed at the band and so is its reward; nothing is
softened because it is near the start (0035).

**What the player gets, and what it costs.**

| what | where | worth | how it is got |
| --- | --- | --- | --- |
| the Legion courier's chest: 700 gold, a flawless sapphire, a flawless ruby, three greater soul gems, the courier's sword | the hollow of the plinth | about 1,900 gold in all, the full reward of a D4 place (T4) | the leader's key, or an Expert lock |
| the leader's chitin sword and armour | on him | T3, about 700 gold | by killing him |
| the leader's own box: 140 gold, a silver ring, two healing potions | the tower corner | T3 | an Apprentice lock |
| the iron they have pulled out of the walls | the sack by the fire | a few bars for a smith | taken |

The soul gems are the piece a player of that level can use at once; the gold and the two stones pay for
training. The chest is worth more than any one foe carries, and the whole is worth the fight with five.

**Three ways to it.** Through the arch, in sight of the lookout's crossbow. Up the draw on the north-east side, where the
wall has fallen and one man watches: the hollow opens on that side, so a thief can pick the lock without passing the
fire. Or by day against by night: the night watch sleeps by day, and the cook, the lookout and the leader sleep by night.

**What it warns of.** Jal-Veesa's talk of the scavengers and the sight of a crossbow by the arch tell a new player to
turn back; the eagle seen through the arch tells them what to come back for.

Not a second copy: Nenria, its neighbour to the south, is an Ayleid ruin of the dead; Calvian is a ruin held by the
living, a fight against people.

## Its people

Nobody lives here. Five scavengers are camped in it, all hostile, so nobody talks:
- Sevran Uvenas, a Dunmer dealer in scrap from Stormhold, in the tower corner. He opened the plinth at night, locked the
  chest again and told the others it was empty. He carries the key.
- The cook, by the fire in the south-west corner, and the night watch, who sleeps while the cook works.
- The lookout, with a crossbow, at the last piece of the east wall. Hers is the bed nearest the gate.
- The guide, an Argonian, above the draw. He has no bed.

## Ties

- The Chainbreakers' line, quest 12, The Catch-Captain (`story/design/quests/lines/chainbreakers-newworld.md`):
  Ah-Kesh camps here with hired scavengers, his strongbox (Expert lock) in the plinth's hollow, holding the key to the
  cellar at Julo. The boss and the chest of the record are his when the quest runs; the build gives the spots.
- The landmark find `cache.fit.imperial-ruin-m7-m61` (`newworld/sources/caches.jsonl`): a Legion courier who fled the
  waystation lies dead on the tower beside it; its spot is set again by the caches stage at the next world run.

No tie is invented here. Hooks, for minor local quests not written until the owner asks: the hoard
a Legion courier hid in the plinth; a scavenger who wants a witness (the record's `hooks`).

## Where it stands

Moved 2026-12-20 from the map's mark, which stood 91 m from Jal-Veesa's centre and 59 m from its nearest placed
object, to 270 m north of the centre (world -85627, 194888; cell -11, 23), behind the rise that hides it from the
village. Measured: seen from none of Jal-Veesa's 185 placed objects at eye height (a line over the world's heights to a
point 4 m above its ground); the site check clean but for the world's walking mesh, which this part of the province
lacks and which the kit build brings; 3% of its footprint steeper than 25 degrees; 249 m from the nearest road, so the
way is across the marsh. The owner agreed the move (#131, 2026-12-20: "Calvian way station: agree with the move."), from his rule that hostiles
are never placed in or right beside a friendly place (`no-hostiles-in-friendly-places`). What gave way: the record's "on the northern
road" (no road runs north of Jal-Veesa), now "behind the rise north of Jal-Veesa", in the record and the Chainbreakers'
line.

## Designed and not yet built

- The stripped body on the slope before the arch.
- The courier's sealed dispatch in the chest (it is a readable, and belongs to the quest that uses it).
- The warning at Jal-Veesa (a line for `talk-write`).
- Ah-Kesh and his strongbox, when quest 12 is built: his fire is the cook's fire, his bed the tower's, his strongbox the
  plinth's chest, and a sneaking player comes up the draw to the plinth's open side.
