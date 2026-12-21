# Measured fixed kit surfaces for native loose items

A workshop can build permanent desks, shelf/counter surfaces and other inert
STATs. It retains the exact placed fixture, walking clearance, support
polygon(s), support plane height, room transform and measured overhead.
The game can then use its existing native assets for the desired loose goods
without the planner guessing game-unit positions. This adapter covers one or more inert
horizontal counters and shelves in a single complete room batch, with explicitly selected native objects and bounded
polygon-relative positions. It calls the existing kit_bindings and
city-workshop finish_items/layout path; no second placement solver.

## Thorn fixture guard

The usable area of a shelf can change while all six exported mesh files
remain byte-identical. Comparing a copied handoff with the same stale record
in room.json and the room index cannot catch that error. Thorn requires
an independent guard from the measured workshop release. Preserve it
separately from any cached room. Never create a new guard from the cached
data during import.

Pass `--guard guard.json` on the command line or `guard=guard` on
`inspect`, `inspect_batch` and `stage`. Other cities retain their previous
interface. Supplying a guard opts those rooms into the same receipt checks.
The live Thorn staging path requires `additionalUseConfirmed` to be the
JSON boolean true on each guarded fixture. A trial can be inspected and
tested with synthetic goods. It cannot be staged by editing the handoff.
A confirmed placement needs a fresh measured export and a new guard.

The workshop writes schema 1 from the final reviewed room and stock receipts.
Use SHA-256 of the UTF-8 bytes of Python
`json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)`.
Hash each entire fixed fixture record, including the pose, instance id,
user, surfaces, world polygons, measurements and any null references.
The guard has three fields.

* `schema` is the integer 1.
* `readbackSHA256` covers the complete parsed native readback JSON.
* `fixtures` maps each `<room shell>/<fixture id>` to exactly `piece`,
  `revision`, `fixtureSHA256`, `near` and `mid`. The revision is the
  assembled room atlas hash. The final two values are the SHA-256 digests
  of the near and mid NIF files. Repeated stock instances share mesh rows
  and carry distinct fixture entries.

Both native rows identify `piece`, `room`, `roomRevision`, `atlas` and
`mesh`. The last two are the digests of city.json and the respective near
or mid binary stream. Each row gives `sha256`, `triangles` and
`collisionTriangles`. The near row retains collision and the measured top
fields. The mid geometry has no separate collision. Keep both cuts in the
readback even for one fixture. The staged surface.json records
`fixtureGuardSHA256` for later review. This is a consistency check. Release
selection and verification of the independent guard remain the caller's
responsibility.

### Offline measurement replay

Use the rebuilt room folder and the archived workshop sidecar. The original
unguarded comparison scripts require the historical game checkout at
`2d8c1e3c69cfefe363b5738b956d042b3c8a214f`. Keep that checkout separate.
Run the current guarded comparison from the integration checkout with
WORKSHOP pointing to the workshop, TRIAL pointing to the rebuilt shelf trial
and the workshop dependencies already on PYTHONPATH.

```sh
PHYSICAL="$WORKSHOP/cities/thorn/research/Physical"
PROOF="$PHYSICAL/stock-batches-20261221/furnishing/adapter"
OLD="$PHYSICAL/L1-01/Indoor/DresLedgerShelf/grain-20261221/adapter"
python -B "$PROOF/check.py" "$OLD"
python -B "$PROOF/guard.py" "$OLD"
PYTHONPATH="$PWD:$PYTHONPATH" python -B "$PROOF/guarded_replay.py" --rooms "$TRIAL/revised" --prior "$OLD"
```

The last check recompiles the two measured synthetic batches and verifies
their archived solved poses. It also exercises the old matched handoff and
room metadata against the independent current guard on each board. It
makes no game edits and does not rerun navigation.

## Inputs on the game asset machine

1. Stage the current kit release under ARGONIA_KIT, integrate its room and
   exact fixed STAT through ordinary kit intake. The layout walker needs
   both complete workshop atlas geometry and the game scene. No edits are
   made by this tool. Runtime activation and owner/lock/contents policies
   remain normal game-author rules.
2. Copy each used fixture's exact `fixedFurnishings` record from the workshop
   room.json or matching release handoff receipt. Keep `actualForm`, `ownerForm`, unknown references,
   original pose, polygons, clear-height and all measurements unchanged.
   Retain the native SSE export readback of this same atlas and mesh.
   For Thorn, also retain the independently archived workshop guard.json.
   Use a confirmed current placement. Earlier Riana and Ulvarys trials are
   measurement controls only.
3. Use the normal finish_items catalogue choices for each loose item. Select
   a genuine exact record for each desired object; e.g. BOOK, ALCH, MISC.
   `python -m tools.places.kit_bindings selected.json --out measured.json`
   pins the winning record/NIF, layout triangles and dimensions.
4. Independently select each already-imported fixed STAT from the actual
   catalogue, measure its choice by the same kit_bindings command, and form
   a small JSON object with `ref` equal to the actual placed scene reference
   id and `choice` equal to that measured selection. The tool verifies this
   static's BGS record type, byte-identical winning NIF, existing live kit
   ref, position, rotation and scale. Never fabricate a form or ref; the
   earlier handoff's null reference remains null. Record the actual binding
   separately here. An unresolved or missing fixture cannot stage edits.
5. Author each desired object relative to one exact surface polygon, using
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

Run the adapter with the corresponding local release files.

```sh
python -m tools.places.kit_surfaces request.json fixed-record.json \
    stock-readback.json measured.json measured-stat-ref.json \
    --guard guard.json --out temp/fixed-room-review
```

The support importer verifies current atlas/index/room revision, exact
fixture receipt, bearing under near/mid/collision, measured overhead and
plane, actual native readback hash, and its exact live reference. It checks
the rotated measured object footprint against a chosen finite face with
5 mm edge margin. It converts the local fractions to the existing
`on: room` / `near: check:...` / `d` / `height` relation and passes the
measured exact `support_z_m` plane. The solver derives
actual bearing from real triangles and judges its whole room for contacts,
overlaps and walking. The adapter checks every returned pose stays inside
the designated polygon, retains the chosen angle and seats 3 mm above the
actual recorded support plane within 2 mm. It publishes the standard
finish_items review and audit only if all pass, with a repeated native
choice, current geometry and scene check before publishing.

## Multiple supports in a single room

Author the entire room's intended loose goods together. Use `supports` in
place of the single `fixture`, `surface` and `things` fields. Each group
contains one exact fixture id and one of its named surfaces, plus nonempty item
list. An item ID is globally unique in the room. Asset choices are shared
across groups by alias; every declared alias is used and measured.

Illustrative request for synthetic room supports (all names and custody
are examples only, no actual native records):

```json
{
  "place": "thorn", "room": "HomeTrial", "scope": "Synthetic reading room",
  "assets": {"book": {"type": "BOOK", "use": "take", "words": ["book"]}},
  "supports": [
    {"fixture": "DresLedgerCounter-1", "surface": "writing-top", "things": [
      {"id": "ledger-book", "asset": "book", "owner": "REVIEW_CUSTODY",
       "why": "reading", "polygon": 0, "where": [0.25, 0.5]}
    ]},
    {"fixture": "DresReadingCounter-2", "surface": "writing-top", "things": [
      {"id": "reading-book", "asset": "book", "owner": "REVIEW_CUSTODY",
       "why": "reading", "polygon": 0, "where": [0.75, 0.5]}
    ]}
  ]
}
```

Supply a JSON object keyed by exactly those fixture IDs as the `handoff`
argument. Its values are the corresponding complete, unchanged
`fixedFurnishings` records. Supply another object keyed by the same IDs as
the `fixture_binding` argument. Its values are the `{ref, choice}` records
from step 4. Every imported native reference ID is unique, even when the
same stock model repeats. The loose bindings argument still maps asset
aliases to native choices. No extra, unresolved, duplicated or moved
support is allowed. Do not use example IDs as actual bindings.

The same command works for the whole-room request. The adapter reads both
room records and hashes the atlas streams once per initial gate and once
per final gate, compiles all groups into one ordinary room manifest and
calls the standard `finish_items.stage` exactly once. The room's geometry
solver considers all goods and walking together. Every solved item is
then matched to its own exact support polygon; a fit at the same height
on another counter cannot substitute for the authored fit. Native and live
scene checks, atlas revision and studio snapshot are repeated before the
complete stage is published. A fully unchanged room produces no new
staging directory. An allocated temporary output is removed on failure.

For a room containing two or more **distinct used stock pieces**, each
matching `stock-readback.json` `meshes` row must explicitly include `piece`
with the actual name in `atlas/city.json` (`layout` and `pieces`). This is
needed because different stock exports in the same room record the same
atlas/mesh hash. A native NIF digest, near/collision counts and measured
plane must match the correct row. Repeated instances of the same unchanged
stock piece use one readback row and separate exact native placements. The
legacy single-piece readbacks for other cities remain supported without a `piece` label.

The normal `finish_items` layout name is room-wide and rejects unexpected
removals. Do not accumulate successive partial fixture-specific stages in
the same room. This narrow module handles supported loose goods; mixed
free-floor items, automatic asset selection, item pose from text alone,
arbitrary shelf tilt, physics simulation, runtime ownership application
and container/furniture animation support are outside its current scope.
Conservative one-polygon bounding rectangles refuse goods extending across
board grooves, even when more detailed contact measurement might prove
safe. This protects the authored support and avoids a false pass.

## Several boards of one fixed shelf

A fixed shelf remains one inert STAT reference. Its room handoff uses a
`surfaces` array instead of the single `surface` object. Both keys together
are refused. Each board uses the existing surface object fields (unique
`id`, `signature`, `fixtureAnimation`, `movingParts`, `supportZ`,
`roomSupportZ`, `polygons`, `roomPolygons`, `clearHeightMetres` and
`overheadRayRanges`). Add a `topRayRanges` object keyed as follows:

```json
{
  "0": {"topSamples": 81, "maxTopDelta": 0.0001},
  "1": {"topSamples": 81, "maxTopDelta": 0.0001},
  "collision": {"topSamples": 81, "maxTopDelta": 0.0001}
}
```

These numbers illustrate the schema. Measure the actual assembled stock
at the current room pose. For each board measure the horizontal support
plane in near, mid and collision and the minimum clear distance above it
from that board to the next obstruction. Keep `clearHeightMetres` at or
below the shortest verified reach. The shared fixture's `measurements`
retain actual floor-bearing/access and mesh triangle counts; its
`assembled[mode].maxTopDelta` is the worst of all board deltas, and
`assembled[mode].topSamples` the aggregate sample count. A low headroom
board can host goods when the measured bounding volume plus 5 mm fits
the measured overhead; the old minimum .65 m remains for single-surface
legacy records. All selected board support deltas must be at most 1.5 mm.
The native near SSE readback row adds the per-board
`supportDeltasMetres` map keyed by all exact surface IDs of that fixture;
`maxSupportDeltaMetres` remains the worst measured native delta. The
readback and actual imported NIF digest are still shared across its boards.
No fake native readbacks are acceptable for a real shelf.

Thorn's example authoring scope uses:
- `ledger-low` at .34 m;
- `ledger-middle` at .86 m;
- `ledger-high` at 1.40 m.

Actual installed room registration, stock dimensions, available polygon(s)
and clear heights are always read from the measured fixture record. Add
one support group per selected (fixture, surface) pair to the ordinary
room request, as in the multiple-support example above. The same fixture
ID may appear in three groups with these three different surface IDs.
Item IDs stay globally unique. Supply the handoff and the reviewed fixed
STAT binding once, keyed by fixture ID. Validate one native binding before
the solve and again before publishing. The audit keys for a fixture used
by multiple support groups are `<fixture-id>:<surface-id>`; a fixture used
by one group retains its previous key.

The exact `support_z_m` relation is optional in the ordinary layout
solver and mandatory in this measured adapter. It names the room-local
support plane associated with the relative datum/height, and must agree
with it within 2 mm. The solver checks every legacy five-point bearing
sample against that exact plane to 1.5 mm in render and any available
collision stream, seats from the actual measured heights, and does the
existing whole-room triangle, overlap and route checks. The old
height-band search remains unchanged for requests without this constraint.
The workshop companion change in `tools/finish_items.py` passes the
existing authored `support_z_m` field to this solver instead of using it
only as a post-solve check. Both updates are needed for the exact target
constraint throughout the production pipeline; the post-solve polygon and
height audits remain.

## Tests

From this game branch:

```sh
python -m unittest tools.tests.test_places_kit_surface_batch tools.tests.test_places_kit_surfaces tools.tests.test_places_kit_bindings tools.tests.test_places_kit_shelf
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


### Whole-room increment proof, 21 December 2026

[Batch proof receipt](kit-surface-batch-proof.json) records the unmodified
game layout kernel tested from integration tip
`7d69476bf83b9baa94d09755b14da89fb28b57f5`. Main was only read at
`ba5dc3afb28ac248a4a1ccd096787cce285bf86b`.

- Current multi-support compiler and checker replayed the previously
  recorded actual Riana and Ulvarys counter solves, rehashed their current
  atlases and independently confirmed the exact existing handoffs.
- A minimal synthetic room with two real triangle-mesh counters and four
  synthetic book boxes produced one merged manifest and one actual solver
  pass; all four placed, no contacts, no pairs, no blocked users, all three
  stations reached, and a plan image generated. An authored overlapping
  fourth item returned `TAKEN` on the second counter. The whole-room
  adapter refused the batch. This tests the existing kernel, no installed
  native Skyrim goods are involved.
- All 16 targeted unit tests passed. They include repeated stock instances,
  distinct native piece labels, exact fixture/asset coverage, malformed and
  empty requests, invalid/stale/moved native support, same-height
  destination swapping, global item coverage, changed room/scene during
  solve, no-op refusal and exactly one staged solver call per room. The
  stage wrapper's game-machine collaborators remain mocked in these tests.

Positive asset-machine native staging, interactive bindings and engine
checks remain outstanding. The earlier actual Ulvarys plan-enabled failure
(exit -9 after solve JSON) remains recorded; no diagnosis or repair of that
resource-sensitive operation is claimed. The two-support synthetic plan
was generated successfully.

### Multi-board increment proof, 21 December 2026

Parent game branch tip: `9218c7124a0d0a8172a1e8f0b17beaf00940c833`.
The changed baseline source files were matched to fetched Git blobs before
editing. [Shelf proof](kit-shelf-proof.json) retains exact synthetic room
atlas digests, measured synthetic slot polygons, triangle shapes, results,
and real older-counter checks. The fixture exercises .34, .86 and 1.40 m
board heights using separate actual render triangle streams and collision
hulls, with a lathed closed jar profile and a book. Both synthetic shelf
widths (1.60 m and 1.32 m) and different room-frame turns are exercised in
adapter tests. No installed Skyrim goods or native NIF is claimed.

The actual solver integration test is opt-in to the measured workshop
environment:

```sh
ARGONIA_KIT=/path/to/city-workshop RECAST=/path/to/pinned/recast python -m unittest tools.tests.test_places_kit_shelf.ShelfGeometry
```

- All three same-horizontal-position goods seated at .343, .863 and
  1.403 m in one whole-room solve. All walking stations were reached.
- On adding a free board .13 m above the middle surface, the ordinary
  unconstrained height band put the book at .993 m. The exact relation
  kept it seated at .863 m, with unobstructed space. The exact post-solve
  adapter refuses the legacy wrong-board output.
- Missing middle render and missing middle collision each produced
  `WRONG_SUPPORT`. A solid overhanging obstruction penetrated by the
  jar produced `CUTS_ROOM`. The extra overlapping book produced `TAKEN`.
  Each whole-room batch was refused. These deliberately changed actual
  triangle variants exercise the solver gate; a stale real atlas is
  refused earlier by the adapter itself.
- Seven actual-triangle scenarios passed their acceptance assertions. The
  14 adapter/batch methods pass including one native reference for three
  surface groups, one whole-room stage call, before/after native checks,
  short-board height refusal, wrong-board output, stale/missing native
  and board measurements and reversed use direction. The workshop
  companion passes all 11 finish-items tests, including the field bridge.
- Riana: the measured actual room was solved using the new exact support
  relation. Two synthetic book positions matched the earlier result and all
  nine stations remained reachable. Ulvarys: both old book locations'
  actual render and collision planes passed the new exact bearing
  primitive directly. A full repeated Ulvarys kernel process terminated
  without a solve result during shared memory pressure; its prior walking
  proof remains a separate receipt, and the new complete replay is open.

Actual shelf stock readback, current final room fit, native asset-machine
stage, authoritative custody binding, and in-game runtime remain outstanding.
The synthetic witness uses exact triangle geometry with synthetic fixture
measurements and deliberately unresolved native references.
