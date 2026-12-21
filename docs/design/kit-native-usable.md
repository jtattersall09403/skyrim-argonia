# Native fixed-use kit reference audit

Reviewed against integration branch `08e41e8d6de9e3b7e5e3fb23394c0bf74ac54cca` on 21 December 2026.
The city workshop authors physical rooms, fixed sideboards and supports and
reserves for users. The game project supplies native usable objects. This
audit is an additional read-only gate **after** a normal kit finish-items
manifest, reviewed binding choices, geometry placement, studio commit, stock
source load and local shard/plugin build. It does not write placements,
stock, scripts, game records or deployment files.

## Existing project systems used

- `tools/places/kit_bindings.py`: current exact catalogue entry, winning
  native model/NIF, layout triangle and marker measurement validation.
- City workshop `tools/finish_items.py`: authored relation manifest and
  complete stage receipt. The normal `layout.check` supplies walking and
  real-triangle clash checks. `layout.ref_id` and `layout.ref_of` identify and
  pose each intended native room reference.
- Game `stock/plan.py` and `tools/ArgoniaPlaces/Build/Stock.cs`: the named
  authored reference receives a dedicated native CONT stock copy. Inventory
  comes from the normal stock source. The writer disables respawn and sets
  exact items; `Build/Write.cs` sets the placed REFR owner, persistence and
  lock/key. The auditor reads the plan and installed built base; the actual
  written REFR still needs independent readback.
- `stock/records.py`: native plugin reader; an opt-in `extra_sigs={"FURN"}`
  allows the audit to read the underlying FURN as well, leaving ordinary
  stock scans unchanged. Input plugin paths must be real installed files in
  winning order, including the locally built project plugin. The audit
  cross-checks donor signature, winning plugin and model with the reviewed
  catalogue entry. Unreadable assets or missing native records are refused.
- `use_space.py`: opt-in strict authored-front container and per-marker
  sit/sleep screens. The existing default tests and ordinary Gideon checks
  keep their earlier behavior. A bench's first clear marker can no longer
  hide a blocked *other required marker* in the strict audit. An open rear
  cannot substitute for the authored front of the required rigid lidded
  chest. The existing lid overhead volume is screened even when the donor
  name doesn't match the legacy chest heuristic.

## Input contract

Use the ordinary city manifest + `finish_items` output folder. Resolve
explicit native policies in a separate JSON object keyed by **every** native
CONT and FURN item ID in this single room. The other manifest items remain
part of the whole-room geometry recheck. For a rigid lidded CONT provide:

- `ownerForm`: exact plugin/local six-digit native FACT or NPC_ form key.
- `persistent`: explicitly `true` or `false`, matching planned placed-ref
  flags. This is distinct from a container's inventory reset policy.
- `contents`: map of exact reviewed existing native item keys to exact
  positive integer counts. An empty map deliberately means empty inventory.
- `lock`: explicitly null for *authorised unlocked*; otherwise a numeric
  level (0–255 as in the native plan) and `key` (null or exact native KEYM).
  The lock level must be resolved through existing `lock_level`/stock policy,
  and a generated stock key must open this reference. Unknown lock is a
  blocker, not null. Preserve the authored key holder in the stock source
  and separately inspect the built key placement/distribution.
- `reset`: `"never"` in this narrow non-respawning stock-copy audit.
- `front`: one of `"-y"`, `"+y"`, `"-x"`, `"+x"`, exactly as in the authored
  manifest and verified for the selected model. It must be a long side
  supported by the existing rigid chest screening method.
- `motion`: `"lid"` for the rigid lidded-chest scope. Drawers, other mechanisms
  and soft bags need separate precise clearance methods. The full animation
  sweep remains outstanding even for this lidded screen.

For a directly bound sit/sleep FURN provide `ownerForm`, `persistent` and
`markers` (nonempty list of distinct zero-based ordinals in the ordered
measured NIF furniture-marker list; indices are across all marker kinds).
The count must match the authored asset's `places` requirement. Each
specified marker must have the required kind, a clear screened entry, and
floor support; sleep checks include the mattress envelope. No default
acceptance for zero markers. Source and winning native base must resolve as
FURN; the current simple audit refuses scripted donor records and copied
FURN bases. Enabled-marker flags and actual motion are independently pending.
Crafting stations and specialised rooms with conditional activation, script,
public/unowned ownership, altered native furniture or multiple game states
need separate explicit policy and readback. Unresolved contracts fail.

## Run on the integration machine

Use the reviewed city manifest, existing complete `finish_items` review
folder, complete room name, the explicit native contract, local current
shard `plan.json` and a JSON array of absolute installed plugin paths in
winning order, including the built stock plugin. Set `ARGONIA_KIT` to the
current kit checkout as for the normal intake process. From the game root:

```sh
python -m tools.places.kit_usable "$MANIFEST" "$RUN" HomeThorn_Ulvarys \
  "$NATIVE_CONTRACT" out/places/shards/thorn/plan.json "$PLUGIN_ORDER_JSON" \
  --out "$FRESH_NATIVE_AUDIT"
```

The output is fresh, only created after all checks. The committed studio
must have no outstanding edit operations. The actual existing room solver
runs once with the original normal layout request in temporary scratch,
including every loose/native item, other room geometry and walking. It
must still be clear and emit zero changes. Each intended native ref must
match both the current committed room scene and plan pose using the same
pose transform (within .035 game units / .0001 rad), have its exact stable
identity, kind, owner and planned persistence. The referenced source record
and current bound geometry are resolved, active and measured. If the plan
or room differs or the selected assets/review were stale it refuses. The
committed place state and studio session are checked again before output.

For CONT the auditor additionally checks an exclusive, named stock copy,
its exact source donor, exact authored item counts, lock and key, and reads
the resulting native CONT base's actual model, display name, contents and
non-respawn flag from the local built plugin. It refuses any VMAD-bearing
source or output base for this simple mechanism scope. A complete review
still needs sounds, open/close state, native REFR and engine checks.
The audit reads live record files supplied in the plugin list; it does not
verify the whole machine's active plugin order independently. Supply the
exact installed build and actual current load order from the game pipeline.

## House Ulvarys pilot authority and unresolved facts

The quest document `story/design/quests/lines/chainbreakers-newworld.md`
(Act III, 11 The Counting-House, lines 433–446 and programme row 605 at
the pinned revision) requires the quay saltrice store's factor room,
two watchmen, an Expert night lock on the **door**, disclosures from the
letter chest, Llaros's sale of the Redclay Watch location, the roll at Julo,
the Vicecanon's refusal and **400 gold once from the separate strongbox**.
The city workshop `CONTAINERS.md`, `USABLE.md`, `items.json` and its existing
`check_container_stock.py` define the stable staged IDs
`LAYD6BD55A73FPLACE`, `LAY24F1288C8CPLACE`. The pilot's two manifest item IDs
are `letters` and `gold`, each with explicit `-y` front. The existing stock
handoff audit remains relevant for confirming the exact pilot's narrative
roles and inventory allocation; this new generic audit checks the native
fixture and geometry boundary.

No actual installed Skyrim/Black Marsh/mod plugin or built Thorn shard was
available in this execution environment. The two exact native donor keys,
House Ulvarys's sanctioned resolved faction/actor key, all approved BOOK
letter keys, the two **container** lock/key decisions and persistence flags
remain unresolved here. The game stock reader defines the verified base
gold key `Skyrim.esm:00000F`; the desired strongbox quantity is exactly 400.
The door's Expert rule does not specify either container's lock. This audit
requires the integrating agent to resolve those policies explicitly and
preserve the project authority. Never substitute invented native IDs.

Before accepting the installation, inspect the built REFR itself for exact
ownership, lock/key, flags and links, and capture the full relevant moving
part and actor sweep against final collision/navmesh in the intended use
states. Test each distinct mechanism including prompt, opening/closing,
retrieving the correct goods, menus/sound/animations, theft response,
repeat use, save/reload and cell reset. Beds, seats, cooking and crafting
also require the intended NPC schedule and player action checks. A passing
JSON audit explicitly leaves `nativeRefReadback`, `fullMotion`, `runtime`
and FURN `enabledMarkerFlags` open. No acceptance budget is awarded from
this tool alone.

## Test evidence

- `python -m unittest tools.tests.test_places_kit_usable tools.tests.test_places_kit_bindings`:
  10 tests passed. Native tests exercise synthetic raw plugin records via
  the existing `esm.Record` / `stock.Records` parser. They deliberately
  change ownership, count, stock copy, resolved key, target, script,
  respawn, name, winning donor override/model, persistence, pose, scene,
  required markers and walking. The record fixtures' FormKeys are invented
  for tests only.
- Strict front, lid volume and marker screens checked using the actual
  registered triangle geometry and original use-space routines. A two-seat
  bench with one blocked marker passes the legacy screen and fails strict
  required-marker review. A chest with a panel at its front passes the
  legacy open-side test, fails the authored-front screen; a shelf in its
  lid volume also fails. Alternate clear contexts pass.
- Existing `test_use_space.py` seven synthetic non-machine test functions
  all passed by direct invocation (pytest unavailable here; two real-game
  cases require installed models and were not run). No engine test occurred.

The evidence in this repository is the specific test and audit code plus
these recorded results. The live integration-machine invocation remains
outstanding.
