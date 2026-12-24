# Highwater (outpost-m11-m63): state

**What it is.** Nine leaves of a giant lotus on tall stalks over a hollow that floods every season; the flood is down
now. Three wardens live in a dried flower on the first leaf. A boat on the third is a home for the player. The ninth
slopes down to the pool's end with its curtain of Sithis' beard (main quest 2). The flood drains through a hole in the
north bank into a cavern (space `Cavern`), where Sinks-Slowly fishes from a floating house.
Kit-built: branch build/highwater, cities/highwater; frame x*70-112000, y*70+166185, water at 0.

**What stood here.** A camp of hide tents beside a fish weir (last at 67ef07b44), taken out whole by the owner's order
of 2026-12-24. The three wardens, their ids and quest 2's five row ids stay.

**Its idea** is held to docs/design/places-of-wonder.md: the lotus is Blackwood's own (UESP), the seasonal floods are
the lore's, and only the leaves' size is changed. Out for good: held breath, a lake that went in one night, a secret mother.

**Done.** Kit 74a02b80 taken in (pieces, ground, Cavern, doors, lights, fires); boat home, moss, pot, shoot; people,
beds and days; stock; frogs and blind slaughterfish (foes.jsonl); every space furnished by code; talk, scene, MN01 and
MN02 words by their owner (ad6072d2f627321f0). Promises: nothing unsaid.

**Decisions.**
- Custom from a kit, by his order; no faction runs it, no banner or sign (runner.json).
- The one inside is `Cavern`; the flower and the boat are open shelters outdoors.
- Nothing lands before the place stands whole enough for quest 2 (ninth leaf, pool's end, moss, beds).
- 74a02b80 is not the finished look (lead, 24 Dec): the kit is being remodelled; the next hand-over is taken in by
  `kit_intake changed`, then the furnishing is run again for the spaces whose pieces moved, then people.py's beds.

**Left at 90.** The flower's chest and the old woman's chest found no free place; four small things of the first leaf.

**Next.** Draft check; build; people_mesh; reach to every quest spot, the hole and the swim; the new kit hand-over;
stills, one reader sitting; `draft jail` last; promises to built; land.
