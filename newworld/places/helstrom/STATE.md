# Helstrom: state (current truth)

- The Root-Folk's capital, BMV Helstrom carried whole. Built as a city to docs/design/places/helstrom-city.md (#118).
  Branch worktree-agent-a27dd905b93ea3da7. Rooms of mine prefixed HR; the interiors lane's (lane/helstrom-interiors) RP.
## Done (2026-12-03)
- Gate rooms carried: 1 Pilgrims' Rest, 2 Offering House, 3 Scale-Groomer's Hut, 6 Hide House, 10 Feather Exchange.
- Ways in: approach passes all four. East causeway, threshold at the gate head, tower 42 moved there in built mud
  (own_bases MUD_*: the TRIAL, the lead judges from bench shots). Hist Road totems; world road's last 100 m as paths.
- First views inside (51ba0ad56): East plain worked (raftwrights' yard, trappers' racks, drying lines, rowboat) under
  four lamps; South Gate yard painted bare, 3 plants + world tree 2363C2 cleared, the Pilgrims' Rest's reed-mat
  banner at the street, two lamps up the terrace (LOOK736..741). Lean-to off rock b08. Tower: banner, spear rack,
  tapestry down; props' tops onto the drum; ferns, reeds, poles, basket, jars at its foot.
- Building 25 (Balm House) dwelling raised 330 out of the west terrace that buried it (fddd36cd4).
- Outer doors (cee689309): RPOUTSTEWPOT, RPOUTCARVERSHALL, RPOUTSITHISHUT, RPOUTCAUSEWAYWATCH on their entrances by
  the city door frame (six_doors.py), replacing SHUTDOOR13/12/21/03. Lead told the positions for the room agent.
- Work rows (8089f2026): Hameel-Jo, Rilsa-Wen, Teexu-Ri at the raftwrights' yard; Wahzeel, Nuxeeka at the racks.
## Checks
- Last probe: 3 doors "no ground at door" (5JTQ HR03, CXXX HR01, JWD2), HammerTableMarker LOOK708/709 float 57.
- Inspector read 2: ~/.argonia/scratch/helstrom-118/inspect2.md (tower foot band black, lamps unlit in stills,
  South Gate specks, trunkless crowns over the Causeway road, mirrored banners at both gates).
## Next (after "rebuild done"; the lead paused looks)
- Doors: probe the four new doors (sills vs ground; the Watch door may sit ~50 low); RPOUTBALMHOUSE (find the
  dwelling's doorway by eye); RPOUTROOTTALKHOUSE (entrance QA2WNJT0 sunk ~130: raise building 29 or reseat).
  Then count the 22 rooms enterable against the probe and report to the lead.
- Fix the probe's three doors and the two hammer markers; strip both gates with lights; inspector read 3.
- Tower foot band: lighten (MUD_WET swap) or break further; trunkless crowns; South Gate specks (--no-grass proof).
- Tripod stands filled; dock goods and boats; straight earth banks by the causeway.
- Xanmeer: canopy, stair braziers, marker at the first street's turn. Pale mounds at the square (13, 5, 21, 19?).
- Gate dressing: 1, 2, 3, 6, 10; work markers; signs; people rows; stock; Ishaxa's Archery; locks; story list.
- At hand-over: the last-100 m road check at the five small places (note for the lead).
- Time log over the guard's 1 MB: commit without it until the lead's command.
## Stone rooms to cure (lead)
- .11 re-carry; 01BlackRoseJail as a root cave (pointers moved, room agent told); Council House arch stone piece
  out; .7 a new plan.
## Rows owed from lane/helstrom-interiors (merge that branch, never `draft add` without them)
- 30 SithisHut, 29 RootTalkHouse, 23 CarversHall, 18 StewPot rows as listed in its STATE-interiors.md; 25 and 42
  re-planned (LilmothApothecaryHouse, AltenDockmasterHouse). Its spaces carry door_from = my RPOUT ids.
## Decisions
- LilmothBakeryInt and LilmothPlantationStorehouse share one shell, furnished apart (allowed, up to three).
- The Sisei-Xul banner stands for the assembly; the lodge is the moored ship; the outskirts camp stands outside.
- Dome mud: only alpha-free textures (alpha-tested shapes); drum desertcracked02, foot marshmud01.
- Outer doors use the city door (Black Marsh 1DE5DF) at the frame measured over the working doors: entrance
  (-17,4)/unit dz -120, extentrance (-6,-10) dz -213 heading +4.683; the shut statics' origin differs by ~94.
- The place's true ground is the bundle with land.jsonl applied (stages.Standing lacks the carried terraces).
