# The wreck of the Pale Harvest: state

- Skyrim's Katariah carried whole (owner, 2026-12-24), laid over 46 degrees; design.md says why and gives the measurements.
- Nobody lives here: people.jsonl is empty and there are no factions. The dead crew, the captain and the four slaughterfish are quest 7's.
- Relay the hull: `draft heel` turns the 20 source pieces as one; rows with layout "wreck-dress" (breaches, crates, boards, fallen
  mast, nets, weed, gulls, shore cords) are posed from the hull and the bed and must be posed again after it.
- Seaweed that broke the surface round her is in clear.jsonl; the rest of the bay's is a world fault.
- Quest 7's spots: quests.jsonl, twelve rows. Quests 6, 8 and 11 only speak of her.
- Interior: Katariah01, whole. The place record (rewritten 2026-12-24) is a dead crew growing her cargo: the lower hold is a field, rows whose
  why starts "the field: ", five rows of sack banks with white saltrice (own_bases WHITE_RICE_PLANT, crop WHITE_RICE) in shin-deep water
  (space.json water), Zenithar's shrine at the first row's head. Planks and weed: rows "wreckage: ". Crew-2 and the mate walk the rows.
- Record sentences this ship made false were rewritten at their sources (eastcoast.json, place_designs.jsonl, place_checks.jsonl); then build_db.
- Checks, 2026-12-24: doors, ways, seat, rooms, lights, signs, life, serves, stock, promises, kits, links all 0; the place builds; `reach` yes to every
  spot (design.md). Landed e2c3073e4.
- Stock: every give has its delivery. The white saltrice (give 4) is 48 plants to pick in Katariah01, 22 of them in the rows.
- Ground: no road comes to her and her bed is not changed; a player swims from the low island, where her arrival stands.
- Records, 95: her record is a signed main quest destination, so two sentences wait on the lead (`eastcoast.json`): the `under`
  note's "with his back to the door" (quests.jsonl faces the captain to the cabin door, his back to the strongbox), and give 3's "the best
  pieces of a Gideon dealer's stock" (quest 7 puts 150 gold and one piece, the keystone, in the strongbox). After either:
  `python3 -m tools.newworld.refresh`, then `python3 -m tools.places promises shipwreck-33-m67 --gather --new` and `--fill`.
- Building, left at 90: floors inside stand level; bare sand round the hull; the burst side is in shade from every stand.
