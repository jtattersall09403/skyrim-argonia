# Highwater (outpost-m11-m63): state

**What it is.** Nine leaves of a giant lotus on tall stalks over a hollow that floods every season; the flood is down now.
Three wardens live in a dried flower on the first leaf. A boat on the third is a home for the player. The ninth slopes down
to the pool's end with a dead curtain of moss. The flood drains through a hole in the north bank into a cavern (space
`Cavern`), where Sinks-Slowly fishes from a floating house. Main quest 2's moss-cutter camps on the broad leaf behind it.

**How it is made.** Custom kit: branch `build/highwater`, `cities/highwater`; frame x*70-112000, y*70+166185, water at 0.
Its idea is held to docs/design/places-of-wonder.md: the lotus is Blackwood's own (UESP), the seasonal floods are the
lore's, and only the leaves' size is changed.

**Done.**
- Pieces, ground, `Cavern`, doors, lights and fires, the boat home, its pot, the shoot, frogs and slaughterfish.
- People: Dee-kai, Nur-daro, Zee-nassa and Sinks-Slowly, each with a bed, a whole day and their talk.
- Stock. The player's home chest is empty on purpose, because it is the player's own.
- The law: the native Owing (cleaning the night lines' catch at the gutting stone); its chest stands outside the flower.
- Main quest 2's six spots (the moss-cutter, his satchel, two crocodiles and two mudcrabs), the cutter's seat (HWCUTTERSEAT)
  and mat.
- Checks: the whole draft check passes, 42 spots of 42 are on the walking mesh, every leaf, the hole and the cavern's spots
  are reached, the record has no fault, promises pass, stock 0 breaks.
- Life: 8 idle markers and 5 point sounds. The built check is 27 of 27.

**Decisions.**
- No faction runs it, so it has no banner or sign (runner.json).
- The one inside is `Cavern`; the flower and the boat are open shelters outdoors.
- Jal-Veesa is signed off, so its communion deed stays: once the tree is healed, the wardens have tied living moss on the
  ninth leaf over the crocodiles, and that is where the deed is.
- The cutter's camp is statics beside one sitting marker, so nothing else draws him off his seat.
- The map marker is Settlement's: no tent stands here.
- The boat is the held Rennen boat as our own base `PLAIN_BOAT`: its carved side band takes the hull's own plain planks,
  because nothing we add is Nordic.
- The kit stands at 196cbeb1 (its export 85159746). After a new hand-over: `tools/export.py take highwater <commit>` in the kit,
  then on a copy of the models `kit_intake data`, `statics`, `kit_lights --windows --window higunder --sun --write` (the leaves
  shine from below by day only), the checks, `kit_intake swap`, land. `refs` and the rest only when the kit's refs changed.
- Its 38 kit pieces are drawn each alone: under fifty, the join is not asked for.
- The three wardens first stand beside their beds (`placed_at`), on the flower's floor.

**Left at 90 (building work only).** No free place for the flower's chest, the old woman's chest, the hole's rope and the
shelf-top goods. Sharp flat rubble, square mussels close to, moss with an even lower edge, a step where some ribs join, the
lake leaves' under side from close below, a string of fish with no peg, hung cloaks as plain cones, thin rags of dead leaf in
the hole's mouth, the flower's floor in shards.
