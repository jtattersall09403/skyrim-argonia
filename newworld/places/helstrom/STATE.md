# Helstrom: state (current truth)

- The Root-Folk's capital, BMV Helstrom carried whole, built as a city to docs/design/places/helstrom-city.md (#118).
  Worktree agent-a27dd905b93ea3da7 on branch lane/helstrom-2, which also carries the quest lane's lane/neshdeeka-tally.
## This lane (2026-12-05): the Xanmeer as the city's seat
- Hall: the speaker's mat and the hearing marks, the courier's mat inside the north door, four totems, four banners
  on poles by the throne, two fires flanking the walk from the stone door (axis to the throne clear), the throne a
  still static of ours (ArgoniaOwn.esp:00C3E3). Lamp Walk: offering stand (its bowl XANOFFERBOWLA a second shrine),
  two seats, records shelf with four lore books and The Buying Game. Name Room and Runners' Room furnished.
- Runners' Room door named, Adept lock, its key on Raxeela-Hut and Nesh-Deeka; Name Room door named. The Lamp Walk has
  no door of its own to name.
- Outside: the elders' clawed hide banner over the stone door, a lamp post each side.
- People: the nine routines of the plan; Hixee-Ra trains Speech (give 21), Meeja-Tsoi's stand trades (give 22).
- Owner's additions (p192-p198): bowl shrine, Owing paid to Raxeela-Hut, records shelf, built; the first-entry
  hearing owed to the scenes tool; no lizard fits; Runners' chest A and Nesh-Deeka's spare mat await MN05's give_ownership.
- Quest lane: door.mn.tally-room rows, markers XANTALLYNESH and XANTALLYOFFICER, promise rows p102, p103, p161-p174.
- Door frames: the six hand-added mud-dome doors (council house front and back, Kuzuul-Se's house, two house copies,
  the causeway watch) have the source's frame MudHutDoorway02B at its offset, each named its entrance's carrier.
- Inspector (stills 0003-0008): fixed the Runners' Room officer's mark (stood in the back desk; quest spot moved with
  it), the ledger on the table, the paper lantern on the floor (now a lit candle bowl), Meeja-Tsoi's mark off the
  table. Left: elders drawn in their benches (they sit in game); banners, textures and the mirrored hall are the
  source's; the offering bowls stand empty.
- Tools: named inner doors and hand-locked doors' keys (stock plan, Stock.cs, records reads DOOR); a second shrine's
  editor ids; look --hour; look op refuses an unknown op kind; each with tests.
## Checks
- Full draft check PASS (before the frames); promises PASS; talk_check 0. Fast check after the frames: see last run.
## Next
- Land. The three talk files' directions to Nesh-Deeka are rewritten by the talk step at the owner's finalise.
## Decisions
- The hall's fire is a pair off the axis, as a seat of power is seen from the door and the speaker's mat.
- A sign is judged as a walker meets it: view first, place second, size last (Skyrim's own scale).
- A sign post: upright by the building, arm out toward the street, the face seen along the street (owner, every place).
- A view fault is cured by moving what exists, never a new building.
- The place's true ground is the bundle with land.jsonl applied.
- End the time log pass before every landing: the landing's own build logs to it while a pass is open.
- A look call with negative coordinates puts its options first and its positionals after `--`.

## Hand checks owed at the next walk

- Nesh-Deeka's topics told two ways (the block in docs/design/blocks.md): in the Runners' Room ask "The Runners' Room" (the cover answer); `help ARG_F_faction_toh_reel_ka_contact 4`, `player.addfac <id> 0`, ask again (neither answer); `help ARG_F_faction_toh_reel_ka 4`, `player.addfac <id> 0`, ask again (the order's answer only); `player.removefac` both, ask again (the cover answer).
- Ah-Meesei's own kit (MN05, at the Boatmen's Lodge): woven clothes and a bamboo hat, an Argonian hunting bow and bone dagger; no Dark Brotherhood armour.
