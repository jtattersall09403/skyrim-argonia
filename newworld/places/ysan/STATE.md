# Ysan: state

- **What**: the Stone-Sleepers' landing, custom kit build (city kit `cities/ysan`, 458379d7;
  its checkout `~/argonia-wt/ysan-kit`, pushed to build/ysan and export/ysan). Design: `design.md`.
- **Done**: outside, land, head's room, drowned hall with both doors paired, all furnishing (kit rows posed by
  `tools.places.placing rooms`), seven people with beds and days, dreugh (foes.jsonl), eye, smugglers' chest, promises 16 of 16.
- **The giant** (24 m, headless, seated, facing east) and its head (turned -50 degrees, jaw to the jetty) are PR 10's own at 4bf7a23c;
  both of the kit's cold readers of the outside called it a stone colossus and its head. The store is under a reed awning in the hand.
- **Refurnishing a tent or the awning**: the kit's `draft/spaces.json` has `one_way_in` for every space with one front.
- **Per cent**: `docs/place-progress/ysan.json`, each item with its count.
- **25 Dec, second pass**: 27 seams dressed (chips, grass, fern) and every seam passes; haulway and yards painted; the shore before the giant is a
  beach; sand up to the head's jaw; seats face their tables; logs under the pot; a net in the store; a reed boat for Thorn along the
  jetty's south side; the drowned hall filled to Skyrim's flooded ruins (13% of floor, 39% of walls). Outdoor spaces measured over Skyrim's in amount.
- **The head's room**: kit export e88925db in since 26 Dec (cloths, kelp and cords hung in the mouth; nothing of ours touches them). Two faults open,
  both in the kit's `ARGYsaHead`: slits between the roof slabs of the way in (y43), and slivers of daylight at the open eye (y41; the eye itself is
  the way out, kit brief line 24). The outside is marked provisional in `place.json` by the lead's order of 26 Dec. The kit's session closes the
  slits; then that one model is taken in, `kit_intake` clears the mark, and the rooms figure is stated again.
- **Quest 7**: marker.mn07.ysan-jetty at the jetty's end, npc.mn07.ysan-diver by the cords, zone.mn07.ysan at the shore end; all in.
- **Walking mesh**: with the kit's three cured solids (b2235483) all 54 spots of the seven people are on the mesh the arrival reaches; the road reaches the jetty's shore end, its outer end, the palm and the lid; the hall is walked from its street door to under the hatch.
- **Idles and sounds**: 13 idle markers (Skyrim's measure for seven people is 11) and three point sounds: embers in the kiln, water at the jetty's steps and end.
- **Country** (25 Dec): no creature, critter or harvest plant of the world stands on its cells; the three road boulders on lowered ground stay sunk 36 units or more; no openpad row, since the bare circle's open country is the boats' water (680 of 684 samples).
- **Checks** (25 Dec): whole draft check PASS at 0; life, stock rules, needs, promises, talk all 0. People to records stand at 100; outside, rooms and furnishing at 90 by the stop rule.
- **Next**: the owner's studio look. Talk is written, linted and on main.
- **For quests not yet written**: Oleeta is the Chainbreakers' keeper; the buyer stands on the jetty from 15:00 to 18:00.
- **Decisions**: no signs, no guard; the shop's list has T1 goods at the place's band P1; the reward band is D2 T2.
