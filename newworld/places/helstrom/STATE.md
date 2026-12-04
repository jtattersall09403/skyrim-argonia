# Helstrom: state (current truth)

- The Root-Folk's capital, BMV Helstrom carried whole, built as a city to docs/design/places/helstrom-city.md (#118).
  Branch worktree-agent-a27dd905b93ea3da7. Rooms of mine prefixed HR; the interiors lane (lane/helstrom-interiors)
  owns every room file: never commit one (reset strays from HEAD); merge its branch before any `draft add`.
## Done (2026-12-03, walk two answered)
- Doors: small round arches carry the Cipactli hut door 029DC6 (hut frame (-131,2)*s, dz -122*s); the five gate and
  causeway homes (square doorways) and the big arches carry the Murkmire plank door 093D0D; no Nordic barrow door left
  but 1TS7A5V3 (the Market Cave's double arch). Door rows keep their ids (id_base).
- Arrivals: entering faces down the room (Offering, Feather Exchange, Council, Carvers' Hall 1.69, Stew Pot 4.712);
  leaving faces away from the door, for every room, by the build (pair_doors; test).
- Design doc: the shut houses and gate homes settled with households (helstrom-city.md, "The shut houses").
  Removed: SHUTDOOR01, 04, 18 (with 8CFQEX). Open sheds: boat house LOOK803 (awning 1.4, ALPABoat02, nets) at the
  NW water; fish-drying shed LOOK807 (racks, basket) at the SW water; Jeelixus, Taxeel-Wan, Hazeeka, Xeeko-Dul work
  there by day. Opaxi works at the Offering House.
- Reeds in game are the land's grass: every street and path is painted bare 2 m past its edge, every door yard and
  step, the sheds' floors (mud track 000969; verge 00096D in three six-texture quadrants). Studio grass now honours
  paint (paint_rule.paintLeadAt); build names a full quadrant's textures.
- Woven trade discs fall in game: WallHanging01.nif has a moving clutter body. A tool lane owns it; leave them hung.
## Checks
- build helstrom --plan: 0 problems (after the sheds). Scoped gate passed at the build fix.
## Next (lead's order)
- Sheds: commit; then the signs pass: every shop, hall and food seller its sign (not the disc) and one thing of
  its trade at the door; the Stew Pot the most welcoming door; windows: per building the openings shown from the
  street, add one where a dwelling front is blank, a table (building, wall, opening) for the room agent.
- Walk-two faults: the gate mouth frame (408), causeway house with no body (441) and the two same fronts, watch
  tower's way up, bend at 418, banners (slab with hole), item 8's smaller list; cell names (Wilderness): report only.
- The five homes 05, 06, 10, 14, 19: room blocks from the room agent, then homes and beds of the movers.
- Root-Talk House re-site; tower trim ring; orange ground up the South Gate road.
## Decisions
- The Sisei-Xul banner stands for the assembly; the lodge is the moored ship; the outskirts camp stands outside.
- Dome mud: alpha-free textures only; drum desertcracked02, foot marshmud01.
- The place's true ground is the bundle with land.jsonl applied.
- Households moved are grown brothers and sisters only (no partner, head or youngest), checked against people.md.
