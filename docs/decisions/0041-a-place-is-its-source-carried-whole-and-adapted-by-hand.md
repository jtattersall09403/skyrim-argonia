# 0041 Where the owner allows a source place, it is carried whole and adapted by hand

Date: 2026-11-21 (#80, #82); 2026-12-14 (owner, chat); 2026-12-23 (owner, #131). Status: accepted, as the exception.

Places are built custom from kits ([0043](0043-a-place-may-be-built-whole-by-the-owners-city-kit.md)). This method is
used only for a place the owner allows it for. For Nenria (the Ayleid ruin) and Urvyn Farm he allows either way, and
the lead decides when each is reached (owner, chat, 2026-12-23: "I'm open to them being custom built too if that
approach works well. When we get to them, make an informed decision for me"). Places already drafted by it
stand as they are and are changed narrowly.

## Context

Places were drafted by a stage pipeline: each house group of the source fitted to our ground on its own, every
piece re-seated, pieces dropped by rule, then streets, door arrivals and a walking mesh generated from nothing, and
agents mending the result. On 2026-11-21 two trials drafted places the other way: the source carried whole and
adapted by hand (issue #82).

- **Jal-Veesa**, against the pipeline's draft of the same place from the same source: the build's checks 13 of 17
  green against 12; street failures 55 against 241; people and patrol failures 10 against 41; door arrival failures
  1 against 4; stair and bridge end faults 5 against 14. About 5 hours against about 48; of 612 source pieces about
  580 kept as built.
- **Karsh-Naal Camp**, from a re-chosen source (King of the Murkmire's Ree-An-Wo in place of an orc stronghold): 17
  of 17 green, about 9 prunes and a dozen additions; the stronghold, judged first, was about a fifth usable.

The pipeline took apart a place that already worked and spent its effort putting back what it broke (fitted groups
pulled apart so bridges and stairs no longer met; streets and meshes rebuilt where the source's worked). The owner
saw the comparison, took the places over in the studio and ruled that a source is carried
whole (docs/owner-rulings.md, 2026-11-21), with one agent owning a place.

## Decision

1. The skill `place-source` settles first whether the owner allows a source for the place; then the source is found
   and judged by it: site and plan graded apart from buildings, each option
   a base plus donors, no two major cities on one base. Where most of any source would be thrown away, the place is
   designed and placed by hand from components of mods and vanilla: "lifting whole buildings with their door pairs,
   furnished interiors, etc. It would be placing things, treating them in the way their authors treated them, not
   literally creating new buildings" (owner, chat, 2026-12-14). Steps 2 to 6 hold for both.
2. The drafter decides how much of the source's ground to bring (all of it, a structure's own platform or terrace,
   or none); our water line never moves.
3. A tool lays the baseline: every source piece inside the footprint at one transform and height, the chosen
   ground, and what works in the source carried with it (rooms, each building's door exactly in its sitting as part of
   the building, door pairs, walks, patrols, furniture, lights,
   ownership, its own walking mesh: `draft wholesale`, `wholesale.navmesh: "source"`).
4. The drafter adapts it by hand, looking: fits it to our ground, relabels, prunes, moves and adds; people go on the
   source's own furniture; quest things where a player finds them. Rules only where a rule does well (sap pool,
   lights, stations, plant clearance), then looked at.
5. The checks run once at the end; a finding seen to be right as built is accepted with its reason.
6. One `place-drafter` agent owns a place and is continued, never replaced.

## Consequences

- `place-system` routes both ways a place is made; `place-source` owns the choice and this method's search.
- The pipeline's fitting, seating, piece-dropping and street-laying stages stay only for the four drafts made with
  them (Helstrom and three outposts) and go when the last is redrafted (docs/design/place-studio.md, Stages kept
  only for drafts awaiting redraft).
- Tool faults the carry exposes are mended in the tool, once, with a test.
