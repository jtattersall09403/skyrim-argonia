# Helstrom: state (current truth)

- The Root-Folk's capital, BMV Helstrom carried whole. Built as a city to docs/design/places/helstrom-city.md (#118).
  Branch worktree-agent-a27dd905b93ea3da7. Rooms of mine prefixed HR; the interiors lane's (lane/helstrom-interiors) RP.

## Done (2026-12-03)
- Gate rooms carried (49dbbf32c): 1 Pilgrims' Rest (LilmothLodgingHouse), 2 Offering House (LilmothBakeryInt),
  3 Scale-Groomer's Hut (CIPHTBMHutInterior01), 6 Hide House (LilmothCarpenters), 10 Feather Exchange
  (LilmothPlantationStorehouse); source trades stripped (67f8cdc72); doors set as the city's doors stand (0e57790f4).

## Ways in (done, 2026-12-03): approach passes all four; by eye
- East: timber causeway (c850b6fec); threshold at the gate head (d79ee8ebe); tower 42 moved to the causeway, seated,
  in built mud and dressed (f3e9ed792, 3b14e453b, 2bdc26db3, 34a9ca50c): the mud TRIAL, lead judges from bench shots.
- Hist at 4.0 (f3e9ed792); south sightlines (1d0252f91), Hist Road totems (1b3288a9e); world road's last 100 m as
  path rows (South, Xanmeer). Round five owes: 1859b6389, 76690f9ab, 1d0252f91.
- Owner rule: no wall/floor/ceiling or building of one plain colour; no stone but the Xanmeer (domes: 30 bodies and
  44 entrances are Velothi/stronghold stone; mud swap recipe = own_bases MUD_*; others wait on the lead's verdict).
## Next (after the rebuild; merge main first)
- East plain work yards + lamp line (plan: ~/.argonia/scratch/helstrom-118/yards.txt), strip with tiles; then
  streets.md East Causeway text (written, uncommitted until yards land); people work rows for 36, 39.
- Xanmeer: canopy, stair braziers, marker at the first street's turn. Pale mounds at the square (dome houses?).
- Then the Gate dressing: dress 1, 2, 3, 6, 10; work markers (work_for, work_hours); signs; people rows; stock;
  Ishaxa Archery; locks; story-lane list; draft names, interiors check|alike, draft check. Each room's first view on
  arriving is the room (Stew Pot arrival 7678,-3660 facing west). Glazed facing of older rooms: a third hand.
- At hand-over: the last-100 m road check at the five small places (note for the lead).
- Time log over the guard's 1 MB: commit without it until the lead's command (log roll coming).

## Stone rooms to cure (lead, after the ways in, before more carrying)
- .11 re-carry (LilmothIronworksOverseerHouse, LilmothBrewmasterHouse or KeebaHouseSnailMinder); 01BlackRoseJail
  (the Tree-Minders' Hall + Urn Case) re-carried as a root cave (LilmothRoots or HuluxinoagRoots), pointers moved,
  room agent told; Council House arch stone piece out; .7 a new plan (LilmothCogworksBunkhouse or a home plan).
- The room agent re-planned 25 (LilmothApothecaryHouse) and 42 (LilmothIronworkersBarracksInt): take new rows.

## Rows owed from lane/helstrom-interiors (merge that branch, rows in the same commit; never `draft add` without them)
- 30 SithisHut: heretherebemonsterscurseofcipactli.cluster.shedet.-4.0/CIPHTBMHutInterior07; drop the 24 in its
  space spec; inner door 4FTGZN9CNQQD20VD0YVSB597XZ; arrival [-128,80,8]; public, no lock, no door name.
- 29 RootTalkHouse: kingofthemurkmire.keebahollowlocation/KeebaHouseElder; drop 01AAC5, 01AA8B, 0CC275, 01AA45;
  inner door 9B6CBWETV7ZYACEKGZNQ8TPD84 [7778.7,-3989.4,6491]; arrival [7731.7,-3886.7,6485.5]; Hixee-Ra seat
  RP29048 (13-19); elders' mats RP29045, RP29046; free mat RP29047; banner RP29113 (RP29050 gone).
- 23 CarversHall: kingofthemurkmire.lilmothlocation/LilmothYusikAndYeisWorkshop; drop 7682F6, 7682FB, 76831F,
  768302, 768307, 768310; inner door 7402K6GKX5X9P357P2VWT883NA [6867.1,-5216.8,5656.6]; arrival
  [6871.2,-5290.9,5648.7]; Fuleeka counter RP23051, lean RP23052; Oleeka-Tsun bench RP23053.
- 18 StewPot: kingofthemurkmire.lilmothlocation/LilmothTaverna; drop actors 01ACE9, 036065, 03606A, 01AC9C, 01ACCC,
  01ACCD, 01ACCE, 01ACCF, 01ACD2; inner door D3T2XK08A1YBXS93SHW26VPMC3 [7675.0,-3606.9,5835.1]; arrival
  [7677.8,-3659.7,5839.8]; Leeshaa stew pot RP18098; Oomee-Tal lean KotM:01AC29; Bakheel-Ne KotM:01AC3A; guests
  drinking marker 0360C6, wall lean A4C45A; a hearth (draft.hearths), open 7-24.

## Order after the Gate: Mud Lane (8, 11, 12, 14, 17, 20); Hist Square; RP quarters; whole city (hearths)
## Decisions
- LilmothBakeryInt and LilmothPlantationStorehouse share one shell, furnished apart (allowed, up to three).
- The Sisei-Xul banner stands for the assembly; the lodge is the moored ship; the outskirts camp stands outside.
- Dome mud: only alpha-free textures (alpha-tested shapes); drum desertcracked02, foot marshmud01.
