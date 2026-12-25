# Highwater (outpost-m11-m63): state

**What it is.** Nine leaves of a giant lotus on tall stalks over a hollow that floods every season; the flood is down
now. Three wardens live in a dried flower on the first leaf. A boat on the third is a home for the player. The ninth
slopes down to the pool's end with a dead curtain of moss. The flood drains through a hole in the
north bank into a cavern (space `Cavern`), where Sinks-Slowly fishes from a floating house and
Main quest 2's moss-cutter camps on the broad leaf behind it, his satchel behind the stalk.
Kit-built: branch build/highwater, cities/highwater; frame x*70-112000, y*70+166185, water at 0.

**What stood here.** A camp of hide tents beside a fish weir (last at 67ef07b44), taken out whole by the owner's order
of 2026-12-24. The three wardens, their ids and quest 2's five row ids stay.

**Its idea** is held to docs/design/places-of-wonder.md: the lotus is Blackwood's own (UESP), the seasonal floods are
the lore's, and only the leaves' size is changed. Out for good: held breath, a lake that went in one night, a secret mother.

**Done.** The kit's pieces, ground, Cavern, doors, lights, fires; boat home, pot, shoot; people, beds and days; stock;
frogs and slaughterfish; spaces furnished by code (density: none under); talk; the record in the one form; main quest
2's three spots, the cutter's seat (HWCUTTERSEAT) and mat. Checks: record 0 faults, promises pass, stock 0 breaks.

**Decisions.**
- Custom from a kit, by his order; no faction runs it, no banner or sign (runner.json).
- The one inside is `Cavern`; the flower and the boat are open shelters outdoors.
- Jal-Veesa is signed off, so its communion deed stays: once the tree is healed, the wardens have tied living moss on
  the ninth leaf over the crocodiles, and that is where the deed is.
- The cutter's camp is statics beside one sitting marker, so nothing else draws him off his seat.
- A new kit hand-over: the kit's build, then `kit_intake data`, `statics`, `kit_lights --windows --window higunder --sun
  --write` (the leaves shine from below by day only), a build. The cave's leaves take a glow of .10 in the kit's build.
- The law is the native Owing: cleaning the night lines' catch at the gutting stone; its chest stands outside the flower.
- The map marker is Settlement's, not Camp's: no tent stands here now.

**Per cent, 25 Dec 12:00.** Ground, build and walking mesh, records, law: 100 (whole draft check PASS, every rule 0; the law
is the Owing: work, return, sleeping spot, chest). Outside 92; cave and house 90; furnishing 90: no further built work, by
his word of 25 December. People, talk, stock and quest 2's spots are stated by the people role.

**Checks, 25 Dec.** Reach: yes from the road to the shoot, each leaf's end, the hole, the basket line; in the cavern from
the door to the beach, the porch, the cutter's spot, seat and satchel. People: 42 spots of 42 on the mesh. View cost
inside the budget. Backs: outside 0.06 in 100, the cavern 0.04.

**Left at 90.** No free place for the flower's chest, the old woman's chest, the hole's rope and the shelf-top goods. The
kit's own list: sharp flat rubble, square mussels close to, moss with an even lower edge, a step where some ribs join. From
the one reader sitting: the lake leaves' under side reads as meat from close below; the string of fish has no peg; hung
cloaks are plain cones; thin rags of dead leaf in the hole's mouth; the flower's floor is laid in shards.

**The boat** is the held Rennen boat as our own base `PLAIN_BOAT`: its carved side band takes the hull's own plain planks,
because nothing we add is Nordic. The pack's ferries and rowing boats were looked at first and do not fit the reed bed.

**Next.** Nothing at this place; the lead's Atlas page and the play machine's update.
