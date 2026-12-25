# Build remaining major quest places

Build all of the remaining places that are necessary for the main quest and faction quests, using all the skills and lessons learned so far, in their entirety including NPCs placed & routines set if they are intended to have them, and their backstories and general dialogue implemented (but quests not implemented yet).

Include some between-place NPC encounters relevant to these places (research Morrowind and Skyrim NPC encounter types).
## Owed by the isles' worldspaces (docs/design/worldspaces.md)

- **Isle places in the layer plugin.** `tools/places/build.py` refuses a place on an isle by name. To build one, its
  bundle (`tools/places/extract.py`, whose `WORLD_EDID` names the mainland alone) is extracted from the isle's
  worldspace, and every exterior position and cell the layer writes goes through `worldspaces.to_world` (cells named
  by the isle WRLD's own cell ids). Then the refusal is lifted. The places this unlocks are Bramman's Watch,
  Kelp-Mouth Cave, the Loose Stair and the Sallow Anne on Aphon, and Hollow Tide Camp, Marque Landing, the Grey
  Tooth (main quest 11), Rainbreaker Keep, the Stormwidow and the Resolute Crest on Skeith.
- **The usable boats.** At both ends of each crossing (Olvani and Bramman's Watch; Arorha's quay and the beach below
  Hollow Tide Camp), the moored boat is an activator carrying the operator's generic crossing script
  (`papyrus/TIF_ARG_BoatTravel.psc`'s move to the far end's arrival marker, with followers), for the same fare, always
  offered. It is one new block in docs/design/blocks.md, proven once. The read-back gains the row "each crossing end
  has its usable boat linked to the far end's arrival marker".
- **The quest compiler** already names an isle's worldspace for an exterior spot (`worldspaces.exterior`). The
  quest-marker rule across a crossing is in docs/design/quests-on-a-world.md.

## Magic in this phase (added by the lead)

- Each place's magic as in nw-06 (M14, M16, M17, M35); the tomes found in its ruins, camps and wrecks, and Skyrim's disease and poison traps in its dungeons (M20, M21); the scars and deeds at its trees (M28, M29). The rows are in [nw-magic](nw-magic.md).

## New art in this phase (added by the lead)

- Teku-Sul Spire's draft makes the Root's chamber and the Eye of Argonia with its plinth, and returns the owner's checks (A9, A14) to the lead to post on #94, with the overgrown Xanmeer trial if no earlier Xanmeer has had it (A13): `place-plan` step 3 lists them from the record; the banners of Rainbreaker Keep, Bramman's Watch, Marque Landing and Blackrose Prison (A6); signs and the room kit as in nw-08 (A7, A15). The rows are in [nw-art](nw-art.md).

What the main quest waits on, place by place: [quests 8 to 19](mq8-to-end-handover.md), not current work (owner, 2026-12-25: up to the end of main quest 7); quest 7: [its own page](mq7-to-thorn-handover.md).
