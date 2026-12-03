# Helstrom: the interiors lane (current truth, 2026-12-03)

- Lane: my rooms 18 Stew Pot, 23 Carvers' Hall, 25 Balm House, 29 Root Talk House, 30 Sithis hut, 36, 37, 38, 39,
  40, 42 Causeway Watch; then the Gate's five (HR01, 02, 03, 06, 10), Mud Lane .8 .11 .12 .14 .17 .20, the cures.
  Branch lane/helstrom-interiors; added rows are RP<room>NNN. Doors, people, signs and exterior: the Helstrom agent.
- Plans: 18 LilmothTaverna; 23 LilmothYusikAndYeisWorkshop; 25 LilmothApothecaryHouse; 29 and 30 Cipactli huts;
  42 AltenDockmasterHouse (not the Ironworkers' barracks: that is the teal shiveringhouse shell's 7th use).

## Done
- 18 Stew Pot: hearth at the east end wall, the pot on its stand over its own small fire and logs, the oven's fire a
  plain small fire on the oven's own logs (the logs-with-haze effect drew a grey dome in the game); 60 plank panels
  over the glaze, broken by a food rack with fish, a net, a crockery shelf, feather baskets; wall things moved out of
  the facing; crate off the oven barrel, barrels scaled 0.8 and unmirrored, the lone chair out, a lantern under the
  shell, fish on the hall's rack. Back room (x 5652..6028) is sealed by the source: no way in.
- 23 carving in plain sight; 25 and 42 re-carried; 29 banner; 30 shrine group.
- Tools: build.py no longer caches a failed read as an absent cell (test); `interiors <place> surfaces` (stone and
  glaze share and glazed planes, also `--plan` before carrying; test); place-rooms and place-dressing say so.

## Checks
- Plan-only build: every room resolves to a cell; 11 problems, all the Helstrom agent's outer doors and names.
- Surfaces: glaze in 23 (22% teal), 25 (26% yellow), HR01 23, HR02 30, HR06 30, HR10 37, LevyPost 17, Council 29,
  Wardens 29, .4 17, .7 23, .9 20, .12 28, .16 27, .17 22; stone in .11 (25%) and the Council House (6%).

- 18 again (studio inspection, 2026-12-03 15:30): candles off the fowl plate, the leaning plank, a chime, rings
  left on the removed post, sack, barrel out of the side doorway; back room facing out; work spots RP18320/RP18321.
  Handed to the bench at HEAD. The inner door is a load door to helstrom.RPOUTSTEWPOT, which the Helstrom agent owes.
- 23 faced in blackwood plank walls; square panels by the alcove (its opening kept); two half-finished boards
  leaning on the east wall. Looks and the inspector's reading still owed.
- Loop per room (lead): studio views, checks, an inspector's reading, cures, then the bench. Facing by hand, wall
  by wall; a script only measures planes.

## Next
- Stew Pot: views from the bench's list, tiles, then tell the lead. Then 23 (carved boards and leaning panels),
  25 (reed and mat panels), each glazed room faced by its trade; then the Gate's five and on.

## Decisions
- Facing differs room by room by trade (lead, 2026-12-03); the Stew Pot keeps planks, broken where a cook-house would.
- The game's arrival lands at the doorway, facing a post: the outer door's to_pos is the Helstrom agent's; asked
  for (7678,-3720) facing 260.
