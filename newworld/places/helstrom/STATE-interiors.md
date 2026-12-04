# Helstrom: the interiors lane (current truth, 2026-12-03 20:30)

- Lane: rooms 18 Stew Pot, 23 Carvers' Hall, 25 Balm House, 29 Root Talk House, 30 Sithis hut, 36 to 40, 42 Causeway
  Watch; the Gate's five (HR01, 02, 03, 06, 10), Mud Lane .8 .11 .12 .14 .17 .20, the cures; the five gate rooms
  (SGE1, SGW1, SGE2, ECN1, ECN2) and five new homes (SHUTDOOR05, 06, 10, 14, 19). Added rows RP<room>NNN.
- Households of the ten small homes: the lead's table (#118, 2026-12-03); SGW1 is Mulaxi-Re the fish-smoker's.

## Done
- 18 Stew Pot: door behind the arrival; rope lanterns over the five fire lights; a candle lantern beside the shell;
  five solid 03B backs behind one-board walls between lit rooms; campfire under the pot; runner over the floor slot.
- 23 Carvers' Hall, 25 Balm House: framed. 30 Sithis hut: serpent statue (3C904E) for the egg; plank door 093D0D.
- SGW1, the proven mud hut block: check 0 floaters, 0 lone; walk one island; leaks 3 roof-apex rays, roof solid.
- Tool fixed: `draft add` keeps a room added by hand while its outer door stands (test beside it).

## The mud hut block (copy recipe)
- Empty shell: the room's own header cell, every source piece removed (door kept, base 093D0D), the source's other
  doors too (SGW1's grotto trapdoor 056629). Shells (scratch mudblock.py SHELLS): Int03 0105DC 687x570, opening -Y
  at plane -250.5; Int01 0105DA 974x698, opening +Y at y 300 (kit measure misses it: ray probes found it);
  Int02 0105DB 1186x880, closed, door against the +Y wall at (130, 285) with no planks.
- Frame MudHutDoorway02 00AF44 at the opening; square plank panel 0158D7 behind the door.
- A household: 10 to 16 rows in local coords; the trade in view from the arrival; keep things 150 u off the
  leaning wall below 1 m; no furniture into furniture.
- Light: every light has its fixture in view (fire, lantern, candle). Windows (owner, 2026-12-03): a room has a
  window where its building shows one outside, as a lit pane (MudHutWindow01/02 amber panes, MurkmireHouseWindow,
  MurkmireHousePartionIntWall01/02Window); else its smoke hole, else fixture-lit dark. Never the sky.
- Outsides: the five gate rooms are ArgoniaMudDwelling (stonewall, shingle roof, one door): no window, no smoke hole,
  so fixture-lit dark.

## Faults open (tool lanes)
- Copied rooms keep the source's ShowSky/UseSkyLighting (sun in the Cipactli copies): lead's tool lane, rooms to
  default to no sky.
- Capture check too strict on furniture in a small room and on a side wall at the frame's edge in a narrow entry:
  lead's tool lane; until it lands such a red bar is not held against a still.
- The studio does not draw ArgonianLakeHouse.esl 000047 (oven); the look draws committed files.

## Next
- SGE1 (Int01, mat-keepers), SGE2 (Int02, hide), ECN2 (Int03 turned, snares), ECN1 (Alten kept, rafts); alike.
- The five new homes (dome: round hut; 14 Keeba Snail-Minder; 19 a larger shell); 29 and 30 cures; the Gate's
  five; 36 to 40; Mud Lane. Each: outside openings noted, windows matched.
- The houses the ten households leave lose a bed and belongings each.
- Report: SGW1 still named "Opaxi's House", SGE2 "Vexaa's House" (Helstrom agent's names).

## Decisions
- No more Cipactli huts; kept only where dressed (Sithis hut, HR03).
- 29's inner door 9B6CBWETV7ZYACEKGZNQ8TPD84 is a plain door until RPOUTROOTTALKHOUSE exists.
- Room names on HR01, 02, 03, 06, 10 are the Helstrom agent's.
- Facing by trade and framed: dado boards, rail on each seam, the trade above; reed over boards.
- The Watch keeps MudHutLDoor02 (only other, 089921, is an oval 1.9 x 3.2 m door).
