# Helstrom: state (current truth)

- The Root-Folk's capital, BMV Helstrom carried whole, built as a city to docs/design/places/helstrom-city.md (#118).
  Worktree agent-a27dd905b93ea3da7 on branch lane/helstrom-2 (from origin/main c39dc9828). The room agent
  (a3b75953a33476be3, lane/helstrom-interiors-2) owns the room files; merge its commits, set its arrivals outside.
## Done since the 2026-12-04 landing (c39dc9828), on lane/helstrom-2, not yet landed
- Merged a20ba34b4, ba9968678, 3e1a23b9f: the eleven trade rooms, the Mud Lane homes, the books, the Weavers' mats.
- Arrivals: the eleven trade rooms; .8 faces 260; .14 at (7700,-3836,5818) faces 160.
- Ajum-Teel heads HR38 (bed KotM 198CEB), Zeexa-Num heads HR20 (bed RPHR20001); their skill books are owned stock
  (stock helstrom.json loose: HR20SNEAKBOOK 01B276, HR38ALCHEMYBOOK 01AFC6).
- room_names: the design's names for 35 rooms (place.json draft.room_names).
- Chimneys over HR17's and HR39's hearths (HR20 is the world's hollow tree: none).
- Stew Pot front: Cipactli plank door; inn board 00C3DD under the rod, along the rod; fire, Argonian pot on Spit01
  and bench on the north side; spur to Market Street.
- Draft check fast phase: 0 faults (c91fecbcd).
- Tool fixes (tests): look geom `editor_only` (an EditorMarker-only model neither floats nor is buried);
  draft geom `load_box` (a trigger-cube door has no wall to open along).
## Checks
- Last full build + check: at the landing, 19/19 green. No build since: the lead holds builds (out-per-tree fix).
## Next
- When the lead lifts the hold: build + check under job_guard, then place_land; tell the lead and the room agent.
- Signs pass: every trade readable at 20 m (flush); F050 sightlines (a local clear of the world's trees, Watch kept).
## Decisions
- Smokehouse doorstep: a plank step (MurkmirePlankWall01) over the shallows; the terrace is held under the waterline
  (the rule), since lifting the ground out of the water there would break it.
- The red lantern 2CTHZ is set down on the ground. Its bound light WZ2W stands under the ground by its source offset.
  A light that is not shadowed lights through the ground.
- The Sisei-Xul banner stands for the assembly; the lodge is the moored ship; the outskirts camp stands outside.
- The place's true ground is the bundle with land.jsonl applied.
- Households moved are grown brothers and sisters only (no partner, head or youngest), checked against people.md.
