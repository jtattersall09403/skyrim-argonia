# Helstrom: the interiors lane (current truth, 2026-12-03 19:30)

- Lane: my rooms 18 Stew Pot, 23 Carvers' Hall, 25 Balm House, 29 Root Talk House, 30 Sithis hut, 36 to 40,
  42 Causeway Watch; the Gate's five (HR01, 02, 03, 06, 10), Mud Lane .8 .11 .12 .14 .17 .20, the cures; the five
  gate rooms (SGE1, SGW1, SGE2, ECN1, ECN2) and five new homes (SHUTDOOR05, 06, 10, 14, 19). Added rows RP<room>NNN.
- Households of the ten small homes: the lead's table (#118, 2026-12-03); SGW1 is Mulaxi-Re the fish-smoker's.

## Done
- 18 Stew Pot: with the bench.
- 23 Carvers' Hall: framed (posts, rails, reed over boards, masks); barrel out of the arrival; a dyed rug before
  the counter and a feather basket on the post. Door view from (6850, -5310, 5649) facing 97 captures clean.
- 25 Balm House: framed; the rails lowered to a hand rail (1.1 m); the pottery off the wall.
- SGW1 the proven mud hut block (below): leaks 3 small (roof apex rays), walk one island over the floor reached,
  check 0 floaters, 0 lone, bleeders only the doorway's own frame and planks and one barrel 18 u in the mud wall.
- Tool fixed: `draft add` keeps a room added by hand while its outer door stands (test beside it).

## The mud hut block (copy recipe)
- Empty shell: the room's own header cell, every source piece removed (the door kept, id and pairing unchanged,
  base KotM 093D0D MudHutLDoor02); MudHut01Int03 (KotM 0105DC) laid so its one opening (-Y, centre x 3.75) meets
  the door, its floor at the door's z (-1.5); the frame MudHutDoorway02 (00AF44) at local (14.75, -205.5, +84)
  turned 180; a square plank panel (0158D7) closing the round opening behind the door.
- Script: scratch mudblock.py <space> <tag> <household.json> <src_ids.json>; prints world walk points.
- A household: 10 to 16 rows in local coords (fire or lantern with its light, the trade's tools and stock, bed,
  table, seat, shelf, mat); the mud wall leans in, so keep things 150 u off the wall line below 1 m.
- Copies may turn the shell 90/180 about its door only where the room's door lets it; alike passes by household.

## Next
- SGE1, SGE2, ECN1, ECN2 by the block; the five new homes (dome: round hut; 14 Keeba Snail-Minder; 19 a larger
  kit shell); 29 and 30 cures; the Gate's five; 36 to 40; Mud Lane; the rehousings as kit rooms.
- The houses the ten households leave lose a bed and belongings each.

## Decisions
- No more Cipactli huts (lead, 2026-12-03); kept only where dressed (Sithis hut, HR03).
- 29's inner door 9B6CBWETV7ZYACEKGZNQ8TPD84 is a plain door until RPOUTROOTTALKHOUSE exists.
- Room names on HR01, 02, 03, 06, 10 are the Helstrom agent's: keep them.
- Facing by trade and framed: dado boards, rail on each seam, the trade above; reed over boards.
- The hide banner (00GV_Banner01) hangs at a slant from its pole: not used as a stretched hide.
