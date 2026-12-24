# 0006: Black Marsh immersion: nothing we add is Nordic

**Status:** decided 2026-10-27; amended 2026-11-10, 2026-11-20 (#80), 2026-12-08, 2026-12-09
and 2026-12-23 (owner). Owner:
"It will be very immersion breaking for there to be Nordic design elements sneaking into our Black Marsh game."
On 2026-12-08: "use the doors that ship with the building (or that the building is designed for), in the place where
its maker put it! The 'no Nordic rule' I ALREADY relaxed ages ago to allow for things like this."

## Decision

1. A carried building, room or source place keeps the pieces its maker gave it, in the place its maker put them,
   Nordic or not; nothing of it is removed, refused or swapped for being Nordic. A borrowed interior may look Nordic;
   Skyrim's Nordic towns may serve as layout sources. Its doors are as their buildings were designed (owner,
   2026-12-09: "Never swap them out, for Nordic reasons or otherwise"; docs/owner-rulings.md, Doors as their buildings
   were designed).
2. Doors and hatches are never chosen or swapped for their culture (owner, 2026-12-08: "doors and hatches I am always
   fine with being Nordic"). Nothing else we ourselves add or author carries a Nordic element: no Nord names, places, gods, idioms or music in our
   records, lines, journal entries or items; no Nordic piece, model or kit chosen from elsewhere for a place, a room
   or a quest. Skyrim's own story signs (a Doomstone, a word wall, a shrine of Talos) never stand.
3. A loose Nordic piece in a carried place (a fur bed, a lamp, a banner) has no blanket ban: keep what is nearly fine,
   use the Tropical Skyrim version where there is one, take an easy swap where one suits the household, and never
   replace anything laboriously.
4. The soulslike collection xyf1u3 and every source mod come in whole, Nordic-themed parts included (owner,
   2026-11-06: "I want the full mod stack from that collection in, even if there are some nordic themed elements").
   Skyrim's own voiced barks stay (owner, 2026-10-31, #22), filtered of lines naming Skyrim places, people or events
   where our plugin can condition them out.
5. The vanilla systems that would carry Skyrim's story into Black Marsh are shut down
   ([0012](0012-vanilla-skyrim-is-quarantined.md)).
6. New art and new kits are ours to make and iterate freely (owner, #131, 2026-12-23: "give opus complete freedom to
   develop and iterate new kits as needed"), nothing Nordic in them (point 2), each asset made the way Skyrim makes
   high quality, high performance assets (`docs/design/skyrim-asset-methods.md`, which also says when a piece is worth
   making and when the held one is used). Music is made with Fal (owner,
   2026-11-17). The designs he orders (map markers, the main menu, the interface's styling) stay sheets and mock-ups
   until he approves them. The font is Pelagiad.
7. Black Marsh's walking dead are never draugr (the lead for the owner, 2026-12-24, on his "Sort out the question about
   undead and draugr and whether they're too Nordic or not"). The draugr's body has Nordic harness, belt and kilt modelled
   into it (`draugrmale.nif` and `draugrmale02.nif`: shapes ArmorWaist01, ArmorChest00, texture `draugr\Armor.dds`), 287
   of Skyrim.esm's 309 armed draugr carry Ancient Nord or draugr arms, and no lore source of ours has draugr here. Skyrim's
   bare skeleton (`draugrskeleton.nif`: bones and nothing else) is not Nordic; its template's arms are, so it is
   given its own. Who the dead are decides the body, in [ecology](../design/ecology.md) "The walking dead".

## Consequences

- Our text goes through the `text-review` skill, whose linter carries the Nordic-tell list.
- The Nordic reading of a place is judged by the owner, not by a reader's taste.
