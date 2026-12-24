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
- A new kit hand-over is taken in by scratch `intake.sh`, then held, people, stock, accept, proms, spots.

**Per cent, 24 Dec 22:15** (the bar is 90): record and design 100; kit outside 80; cave and house 80; ground 85;
furnishing 85; people and days 90; stock 95; talk 95; quest 2's spots 90; doors 80; walking mesh 50; checks 40; on main 0.

**Left at 90.** The flower's chest and the old woman's chest found no free place; four small things of the first leaf.

**Next.** The kit's hand-over (the readers' faults cured, a walkable ramp, the broad leaf) taken in; draft check;
people_mesh; reach to every quest spot, the hole and the swim; stills, one reader sitting; `draft jail` last; land.
