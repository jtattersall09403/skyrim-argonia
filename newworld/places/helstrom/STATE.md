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
- Work rows: raftwrights at the yard, trappers at the racks, Chaleeka and Meesha-Rul at the gate's mat stall, Opaxi
  at W1: hand-set days (routine_hand), work in their long day stop (b11397e12).
- After the rebuild (lead, bench in game 405/404): South Gate inside read as "a car park with street lamps". Made a
  street (b11397e12): yard paint gone; road mud track 000969 with marsh-grass 01008D verges; houses E1 (-75260,55550),
  W1 (-76720,55700), E2 (-75300,56500): own MUD_DWELLING A26 + MUD_DWELLING_ENTRANCE A27 (entrance at dwelling local
  (297,13)/unit, rot +3.083, 0.8301), shut doors; lamps at their doors. Tower: trims TIMBER A24, foot PLANKS A25.
## Checks
- Bench in game at 51ba0ad56: lead's inspector read (session scratchpad inspect-helstrom-ingame-1.md).
## Next (pause for the world's short pass; then:)
- South clutter: sg4.txt (without its two views); views from -76040,54800 face 2 and -76000,55300.
- East street: east_street.sh (verges, track, N1/N2 houses, Watch banner set, clutter); then the rods of the banner
  sets scaled 0.85 (LOOK7020000 and the new one: cloth wider than the 0.4 rod); views from -65700,74000 face 270.
- Tower: back-left log, reeds LOOK100 through the basket, lump on the annex roof, fish rack cord: by eye.
- Inspector read, then tell the lead both gates are ready for the bench.
- Doors: probe the four new doors (sills vs ground; the Watch door may sit ~50 low); RPOUTBALMHOUSE (a dwelling
  has no doorway: give it an entrance at local (297,13), as the city's small houses); RPOUTROOTTALKHOUSE (entrance QA2WNJT0 sunk ~130: raise building 29 or reseat).
  Then count the 22 rooms enterable against the probe and report to the lead.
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
