# Measured fixed kit surfaces for native loose items

A workshop can build permanent desks, shelf/counter surfaces and other inert
STATs. It retains the exact placed fixture, walking clearance, support
polygon(s), support plane height, room transform and measured overhead.
The game can then use its existing native assets for the desired loose goods
without the planner guessing game-unit positions. This adapter covers an inert
horizontal counter, with explicitly selected native objects and bounded
polygon-relative positions. It calls the existing kit_bindings and
city-workshop finish_items/layout path; no second placement solver.

## Inputs on the game asset machine

1. Stage the current kit release under ARGONIA_KIT, integrate its room and
   exact fixed STAT through ordinary kit intake. The layout walker needs
   both complete workshop atlas geometry and the game scene. No edits are
   made by this tool. Runtime activation and owner/lock/contents policies
   remain normal game-author rules.
2. Copy one exact `fixedFurnishings` record from the workshop room.json or
   the matching handoff receipt (Riana/Ulvarys in the workshop's L1-01
   fixed-counter review). Keep `actualForm`, `ownerForm`, unknown references,
   original pose, polygons, clear-height and all measurements unchanged.
   Retain the native SSE export readback of this same atlas and mesh.
3. Use the normal finish_items catalogue choices for each loose item. Select
   a genuine exact record for each desired object; e.g. BOOK, ALCH, MISC.
   `python -m tools.places.kit_bindings selected.json --out measured.json`
   pins the winning record/NIF, layout triangles and dimensions.
4. Independently select the already-imported fixed STAT from the actual
   catalogue, measure its choice by the same kit_bindings command, and form
   a small JSON object with `ref` equal to the actual placed scene reference
   id and `choice` equal to that measured selection. The tool verifies this
   static's BGS record type, byte-identical winning NIF, existing live kit
   ref, position, rotation and scale. Never fabricate a form or ref; the
   earlier handoff's null reference remains null. Record the actual binding
   separately here. An unresolved or missing fixture cannot stage edits.
5. Author desired objects relative to one exact surface polygon, using
   the actual handoff's room and fixture names. Fractions range 0..1 in the
   authored four-corner local polygon, and turn_own is in degrees relative
   to the fixture's rotation. Name purpose and custody explicitly.

Illustrative request structure; the trial name, asset and custody below are
examples for shape checks and do not select any game base:

```json
{
  "place": "thorn",
  "scope": "Riana reading desk",
  "room": "HomeThorn_Riana",
  "fixture": "DresReadingCounter-1",
  "surface": "writing-top",
  "assets": {
    "book": {"type": "BOOK", "use": "take", "words": ["book"]}
  },
  "things": [
    {"id": "reading-book", "asset": "book", "owner": "REVIEW_CUSTODY",
     "why": "read at the fixed desk", "polygon": 1,
     "where": [0.25, 0.5], "turn_own": 0}
  ]
}
```

Then use the actual local files:

```sh
python -m tools.places.kit_surfaces request.json fixed-record.json \
    stock-readback.json measured.json measured-stat-ref.json \
    --out temp/fixed-room-review
```

The support importer verifies current atlas/index/room revision, exact
fixture receipt, bearing under near/mid/collision, measured overhead and
plane, actual native readback hash, and its exact live reference. It checks
the rotated measured object footprint against a chosen finite face with
5 mm edge margin. It converts the local fractions to the existing
`on: room` / `near: check:...` / `d` / `height` relation. The solver derives
actual bearing from real triangles and judges its whole room for contacts,
overlaps and walking. The adapter checks every returned pose stays inside
the designated polygon, retains the chosen angle and seats 3 mm above the
actual recorded support plane within 2 mm. It publishes the standard
finish_items review and audit only if all pass, with a repeated native
choice, current geometry and scene check before publishing.

This narrow CLI is only for a single inert horizontal fixture and its
entire loose-item batch within a room. The normal finish_items layout name
is room-wide and the standard staging path rejects unexpected removals.
Do not apply repeated fixture-specific batches into the same room. For
multi-fixture/furniture rooms the next integration increment is a complete
room manifest combining the compiled relations and retaining each fixture's
post-solve checks. There is no automatic asset selection, item pose from
text alone, arbitrary shelf tilt, physics simulation, runtime ownership
application, or container/furniture animation support in this module.
Conservative one-polygon bounding rectangles refuse goods extending across
board grooves, even when more detailed contact measurement might prove
safe. This protects the authored support and avoids a false pass.

## Tests

From this game branch:

```sh
python -m unittest tools.tests.test_places_kit_surfaces tools.tests.test_places_kit_bindings
```

Tests include rotated room-frame conversion, exact reference/pose checking,
unresolved-record preservation, invalid polygon, changed atlas/index/native
measurement, invalid floor, oversized rotated footprint and wrong solved
support. Existing binding verification remains unchanged.

The workshop investigation additionally ran the unmodified game layout_kit
solver at the existing integration branch tip against actual measured
Riana and Ulvarys counter trials, with synthetic .20 × .12 × .045 m book
boxes. This exercises actual built desk triangles and room walking, but
native goods and runtime use still need the asset machine. See the pinned
city-workshop receipt for the real room solve results. No main branch or
runtime deployment is involved.

### Evidence and exact provenance, 21 December 2026

[Proof receipt](kit-surfaces-proof.json) records actual solve outputs against
the measured workshop Riana and Ulvarys rooms. Parent game integration
branch tip was `2589308339187aa43bcaa71a7ccac192957b0e7f`; the game main was
read at `ba5dc3afb28ac248a4a1ccd096787cce285bf86b`.

- Riana: two separated synthetic books passed on the first solve including
  plan drawing, no contacts, pairs or blocked users, all nine stations.
- Riana: an intentionally overlapping pair at the same polygon fractions
  resulted in TAKEN for the second and an incomplete whole-room verdict.
  No complete batch would be published.
- Riana: substituting an adjacent polygon's centre into the otherwise-valid
  result at the exact same Z was independently refused by the adapter.
- Ulvarys: two separated synthetic books on the rotated upper floor counter
  passed all 15 stations and support checks. The initial plan-enabled process
  exited -9 after writing the successful solve JSON, before plan generation
  completed; resource pressure is suspected. A subsequent no-plan geometry
  proof passed, with native staging still refused on any solver nonzero exit.
  Full plan generation and end-to-end staging on the game's asset machine
  remain required.

`sourceAtlas` in a fixed furniture record is explicitly the *pre-addition
room's* `atlas/city.json` SHA256, as recorded by the workshop counter trial.
It is retained as provenance. Both actual source hashes were independently
matched to the frozen measured baseline room atlas. The assembled room's
different revision (the ordered SHA256 of final city.json, city0.bin and
city1.bin), the current exact room/index record, and near readback's exact
final atlas/mesh hashes constitute the current proof. We do not misinterpret
the baseline atlas hash as the final assembled atlas revision. Native
readback SHA256 must agree with the imported STAT's current winning NIF.

Eleven unit tests passed, including the real stage wrapper's early refusal
of stale atlas, moved or wrong native STAT, mismatched NIF digest, existing
output and nonexistent output parent. Its asset-machine collaborators were
mocked in these refusal tests; the native choice measurement module's own
six tests also ran. No positive asset-machine native staging/runtime claim.
