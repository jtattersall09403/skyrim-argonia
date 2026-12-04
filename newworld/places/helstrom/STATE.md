# Helstrom: state (current truth)

- The Root-Folk's capital, BMV Helstrom carried whole, built as a city to docs/design/places/helstrom-city.md (#118).
  Worktree agent-a27dd905b93ea3da7 on branch lane/helstrom-2. Rooms are this lane's too while the room agent is idle.
## On main (landed 2026-12-04)
- Signs: woven discs at nine shop doors, the Stew Pot's board on its post; trade things at the trades' doors.
- Every stone dome, dwelling and entrance in our built mud. The owner's population cut (105 people).
- Our own bases now cut the walking mesh (build.py place_collide; a tool fault in every place). The faults it
  showed were fixed: the bend stall group off its path, the Pottery urns off the street, the lookout clear of the
  dome, Taleeka-Ma's beds (a spare out, three moved), a lantern's light hung back, Chuxee's spot off a brazier.
- Walk rows: F006, F018, F024, F050 cured (the Hist in sight 8 m past the Watch's arch; the accepted row says so);
  F039 as built by the door names (re-read at the bench); F044 the Stew Pot's door out the same bamboo door as
  outside; F049 and F003 not faults.
- bench-118.sh: the first true bench's stills, item by item of #118, two or three stands for anything with depth.
## Checks
- Last landing: 20/20 built checks green, land gate green, land_ready ready.
- Bench 2026-12-04: 29 stills of signs and banners (1485-1513); the game crashed by the market cave (a person's
  body in the engine's physics, on a bench with no walking mesh); the film fetched empty. No row opened (none
  seen from two angles); the walk record was refused (the stills' world is older than this tree).
## Next
- After the deploy: one driver session runs `python3 -m tools.ingame.faults retakes helstrom` (237 calls, every row
  to judge and every #118 item, each from 2+ stands; the glare rows at the hour they were seen); a cold inspector
  reads the stills; cures come from its rows. Room rows' second stands were planned without the studio (closed
  for the world build): a stand that lands in a wall is refused by the hand plugin; retake it from the first.
- Open in the game: F007 F010 F013 F014 F015 F019 F020 F021 F022 F031 F047 F048.
## Decisions
- A sign is judged as a walker meets it: view first, place second, size last (Skyrim's own scale).
- A sign post: upright by the building, arm out toward the street, the face seen along the street (owner, every place).
- Workplaces and halls carry the largest true thing of their trade at the door; one try each, else the held sign.
- A view fault is cured by moving what exists (a stall from the unworked square), never a new building.
- Sight corridors are thinned, not cleared: only the trees in the line go, low growth stays.
- The place's true ground is the bundle with land.jsonl applied.
- End the time log pass before every landing: the landing's own build logs to it while a pass is open.
- A bed's centre must sit within reach of the room's walked floor on the door's island (the people check).
- A look call with negative coordinates puts its options first and its positionals after `--`.
