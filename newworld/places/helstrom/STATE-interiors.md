# Helstrom: the interiors lane (current truth, 2026-12-04 00:30)

- Lane: rooms 18, 23, 25, 29, 30, 36 to 40, 42; the Gate's five (HR01, 02, 03, 06, 10); the trade rooms HR08, 11,
  12, 14, 17, 20, 36 to 40 (the design's table); Mud Lane .8 .11 .12 .14 .17; the gate homes SGE1, SGW1, SGE2, ECN1,
  ECN2; five new homes. Added rows RP<room>NNN. ".20" is struck (no room of the design names it).
- Branch lane/helstrom-interiors pushed at bdb830a61+; the Helstrom agent lands it with its own.

## Done
- Gate homes and new homes dressed; the Gate's five dressed (HR01 lodging, HR02 offerings, HR03 scale-groomer,
  HR06 tannery, HR10 fletching bench). 29 Root Talk House: beds for mats, a tribe's mark by the hearth.
- Nolu-Jeel's house (.7) moved to the unused LilmothCogworksBunkhouse (HR01 keeps LilmothLodgingHouse).
- Cures: SGE2 hide pile off the walk (generated mesh had split); Balm House rail out of the wardrobe; Carvers' masks
  on shelf and bench; Stew Pot sack a KotM basket; container scales 1.0; native baskets KotM 08EADC.
- Overlap acceptances sent to the Helstrom agent (it owns place.json's accepted list).
- Tool fixed: draft check falls: a copied room's source pieces bear, a floor under its own roof bears (tests).

## Recipe
- Scratch lay.py (spec: remove, move, add with ahead/at, face, lean, scale, kind; lights for lanterns, fires,
  burners); unpaint.py (partitions to plain, House0* shells to Beige 864E2E); canon.py (studio's canonical text,
  run before commit or draft check fails); sl.sh settle+views; chk.sh interiors check.
- Arrival rule (lead): two clear steps ahead; nothing taller than a stool within 100; the trade lit at the centre of
  the first view; bed to a side. Arrival spots are the Helstrom agent's (exterior refs): send spot and facing.
  At most 20 minutes on one arrival; else a lit sign of the trade on the wall faced, and a note for the walk.
- No scaled pots; container scale 1.0; a generated room mesh splits at gaps under ~80 u.

## Arrivals noted for the walk
- HR10 (requested 6930,-5250 facing 78); Balm House (log rail and mortar at arm's length); Root Talk House (the
  hearth is centred but dark at the far wall).

## Faults open (tool lanes)
- Look `at` aims up in split-level rooms and some mud huts; floater check missed a hanging-pot base on a floor;
  settle: a basket bears nothing, a flat feather bundle read as a hanging; stale "draws committed" warning.
- Copied rooms keep the source's sky lighting; capture check strict in narrow entries.

## Trade rooms done (arrival to send: spot, facing)
- HR08 (9037,-6047,5840) 36; HR12 (4865,-7014,5839) 293; HR14 (7742,-3959,5728) 245; HR17 (8388,-3436,6871) 16;
  HR20 (-115,31,4) 140; HR36 (7192,-3932,5728) 146; HR37 (6935,-5290,5657) 95 (a post at the right edge: walk).

## Next
- The trade rooms: HR38, 39, 40, 11 (unpaint, arrival, trade at the centre, settle).
- Mud Lane .8 .11 .12 .14 .17. Then draft check --no-build; send the Helstrom agent the room faults.

## Decisions
- No more Cipactli huts; kept only where dressed (Sithis hut, HR03, HR20, HR39 as the design has them).
- Room names are the Helstrom agent's. Facing by trade: dado boards, rail on each seam, the trade above.
