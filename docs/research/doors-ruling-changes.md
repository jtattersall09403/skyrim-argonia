# Doors: one rule, and what changed to say it

The owner's final word on doors (chat, 2026-12-09) is now the one rule: index row `A-doors-as-designed`,
docs/owner-rulings.md "Doors as their buildings were designed", and `doors-as-designed` in
newworld/places/rulings.jsonl. A building is either never designed for a door, or it keeps the door it was designed
with, exactly in its sitting, as part of the building. The door moves, seats and sinks with the building and is never
swapped or refitted apart from it.

Three points his words leave open were decided by the lead and recorded as the lead's, his to overturn:
(i) a closed shell takes the door its maker hangs on that model elsewhere, or is swapped or left out; (ii) an
opening no source building owns follows its kit's or source's pairing; (iii) a leaf re-pointed to another room is
still the same door.

The door agent rewrites place-doors' recipe and the door checks. The rulings lane changed the files below.

| File (line in the new text) | What changed |
|---|---|
| docs/rulings-index.jsonl (A-doors-as-designed, after A-nordic) | New row; folded in and deleted: A-doors-ship-with-their-buildings, A-doors-by-hand-with-instruments, A-door-findings-bar |
| docs/rulings-index.jsonl (A-nordic) | Doors taken out of parts 1 and 2: "a door or hatch we add may be Nordic where that is easiest" deleted; doors and hatches are never chosen or swapped for their culture |
| docs/rulings-index.jsonl (A-seat-by-sinking) | A building seats and sinks whole with its door |
| docs/rulings-index.jsonl (A-bmv-last-source) | A carried building's own sitting comes first; the order is for reading a maker's other placements |
| docs/owner-rulings.md 266-272 (Nordic, part 1) | Door sentences (maker's door, Market cave, links) moved to the doors entry |
| docs/owner-rulings.md 273-275 (Nordic, part 2) | "A door or hatch we add may be Nordic where that is easiest" rewritten: doors and hatches are never chosen or swapped for their culture |
| docs/owner-rulings.md (old 1878) | Deleted: "A building keeps the doors that ship with it; one door skill, one door check", including "a leaf ... swapped only for one made for the same frame shape" and "an added door is fitted to its opening from both meshes' triangles" |
| docs/owner-rulings.md (old 1879) | Deleted: "Doors are set by hand; the measuring verbs are instruments" (door fit and seating by measure) |
| docs/owner-rulings.md 1892 (the bar for work before the walk) | The named door classes (depth, width, proud, overlap) are faults only where a door departs from its maker's sitting |
| docs/owner-rulings.md (old 1915) | Deleted: "Doors as on a known-good one of the same model" (folded into the doors entry) |
| docs/owner-rulings.md (end) | New entry: "Doors as their buildings were designed", with his words of 7, 8 and 9 December |
| newworld/places/rulings.jsonl | Rows deleted: doors-ship-with-their-buildings, doors-by-hand-with-instruments, door-findings-bar, door-as-known-good-of-same-model; row `nordic` rewritten; row `doors-as-designed` added |
| CLAUDE.md 25 (Never, Nordic) | "a door or hatch we add may be Nordic" deleted; the doors rule added in his words |
| docs/decisions/0006 3, 10-16 | Part 1: doors follow the doors rule; part 2: doors and hatches never chosen or swapped for culture; status amended 2026-12-09 |
| docs/decisions/0041 32-33 | The baseline carries each building's door exactly in its sitting as part of the building |
| docs/design/what-your-change-is-tested-on.md 71, 86-89 | A door is judged only where it departs from its maker's sitting; a sill sunk as its source sinks it stands |
| .claude/skills/place-system 25-31, 70 | The doors paragraph and step 5a rewritten to the rule |
| .claude/skills/place-adapt 32-34, 139 | "a door or hatch we add may be Nordic" deleted; the scaled unit's door goes with it, not "fitted" |
| .claude/skills/place-rooms 127-128, 176 | A rehoused room's doors are seated at the maker's sitting; "each leaf fitted to its opening" deleted |
| .claude/skills/place-kit-rooms 132-133 | A kit room's inner door is set as the kit's cells pair it, not "fitted" |
| .claude/skills/place-site 107, 112-113 | A sill sunk as its source sinks it stands; a door is never moved apart from its building |
| .claude/skills/place-check 151-153 | The door classes are faults only where a door departs from its maker's sitting |
| .claude/skills/place-look 153-155 | `restoredoor` puts back the maker's leaf at its sitting; `seatdoor` and `fitleaf` serve only openings no source building owns |
| .claude/skills/place-plan 121 | Doors are no longer in the easy-swap table |
| memory: cure-and-prevent-in-one-order | The door classes exception rewritten to the maker's sitting |

Not reconciled here, for the owner or another lane:

- newworld/places/helstrom/rulings.jsonl `no-stone-but-the-xanmeer` bans built stone for doors outdoors. A building
  whose designed door is stone would break it if it were carried into Helstrom. None is known; the door agent's audit
  will show it if one exists.
- docs/walk-rows-belonging-2026-12-09.md rows F068, F076 and outpost-m13-m65 F019 call door fit "the owner's door
  classes that are work". Those rows are judged again under the new rule by the door agent's audit.
- place-doors' own recipe (fit tables, `fitleaf`, "Swapping a leaf") is the door agent's to rewrite.
