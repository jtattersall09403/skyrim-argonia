# Proving Ground (proving-ground): state

What: the block test's stations (#108), game cell (1,-115), Valley of Storms, ~590 m north of Stormhold, 369 m
from outpost-m1-m61; centre 7200,-469700. One hut whose room is the hall; people are the stations' keepers only.

Source: King of the Murkmire's Keeba Hollow, Teiba's Hut alone (take 700, offset 160, rot 180, pivot
-89640,-137990 -> anchor 7020,-468880); its room is space `hall`, named Proving Hall.

formids: space:hall, door:hall, door:hall-in, ref:hist-parent (LOOK013PLACE, formid_key).

Posts (posts.json holds every post as the quest form's `at`, for the stations):
- row 1: posts 1 to 10 at x 4800 + 400k, keepers y -469840 south of the walk (y -469700), things y -469550;
  banners LOOK001..010 (Incaendo 01..10) on SOMRPlatformPole poles at y ~-469992/-470018.
- row 2: posts 21 to 26 at x 5200 + 800(k-21), keepers y -470800 south of their walk (y -470660), things y
  -470510; banners LOOK037..047 odd (Incaendo 11..16), poles LOOK038..048 even. A walk joins the rows at x 5000.
  Laid 1,100 south of row 1, not north: the hut stands where posts 25 and 26 would, and the bandit's ground beyond.
- trigger ground 7200,-470800 (400 east of post 23, clear); brawl ground round post 24 (7600,-470800), 600 open:
  the place's mesh to the cell line at y -471040, the world's own mesh south of it.
- hall posts 15 to 17 (keeper + beside, ~155 apart, on the ground floor's mesh): 15 (7800,-3860)+(7680,-3760),
  16 (7620,-4380)+(7560,-4240), 17 (7320,-4400)+(7480,-4380).
Hist: young HistTree04 + dead twin on LOOK013 by post 9; states hist-living / hist-dead.
Checks (after the second row): draft check PASS; check 17/17; promises PASS; probe --mesh: rows on the main mesh.
## Block proof (2026-12-05)
- Walk by hand on a new game (walk_ready --new-game --proof, film per sitting); `proven --hand <st> [--shapes a,b] "..."`.
- Fade by Skyrim imods; a hostile keeps its template AI with aggro radius (HostileAI, approved).
- Re-walked on a2e420200cfd: pg08 13 15 16 20 35 36 proven; F010-F013 cured. F015 not a fault (ruling S).
- F016 cured in the builder (a new person: template factions less any foreign crime faction, the place's crime_faction or none; questcheck law check) and shown on 3d4e0aae0a27 (still 3774: crime gold
  0, no Eastmarch murder); seen waits for a still on the current places build. pg01 02 08 13 hand-walked on
  3d4e0aae0a27 (--fields NPC_.SNAM, NPC_.ACBS.template); `proven --rekey-by-diff` carried 11 stations (lead's
  decision 2026-12-06); pg03 walked (film pg03-3d4e): MN01-MN05 fully proven. pg08's stage 10 now also teaches a battlemage's
  pick (Flames, Oakflesh, Conjure Familiar, a skill raised before each; hasspell per spell on the builder's copies):
  plugin d1c38015d718: pg08 walked (film pg08-d1c3; all four spells held, Flames/Oakflesh as copies) and proven.
  F016 seen. Outposts: camp F019, Hist-Deek Fen F003 cured; Ashgate Dralin first out of the hold (owner). Core exchange
  first (f8eddbbdf). 7c1b: pg02, pg36 (lock seen), pg38 PASS. 5d10 (with a1c4's Argonia.esp): pg28 (wake, visitor;
  stage 10 by console: theft trigger F017 open) and pg08 (four spells, Never., attack) PASS; pg09 thief attacks, line
  not caught. a8ab: pg28 bedroll PlayerFaction-owned, pg09 thief by the lever, pg37 cage+door at 398, pg39/pg40
  Ask around (posts 42, 43). a3254a4e2d0c (main c12a2c6b4: openings move no stage): pg41 a place's own person leads
  (post 44 = Ashgate's way in; Naa-wulm 018174:ArgoniaNWPlaces.esp). Walked on a3254: pg28 36 09 39 40 PASS (stand-ins:
  console moveto/kill/gold; keepers 13/39 wander far); pg41 all but the far greet (builder gave existing people 500:
  fixed, GreetRadius, Existing flag; MN01 Dralin read 500 on main). pg42 (post 45, -26000,208600): report, jar
  hand-in, two choices (line.chain). On 7146: pg41 42 28 36 13 walked. Recorder: eye steps end RECORDED, never PASS.
  05e1d2588e04: pg37 walked (held; faults b,c to the quest lane); pg42's new chain FAILS (three lines after the report).
  Station 43 (post 46, MN05's alias order: holders first) PASS. Walked on 1e3a188dd7c2 and proven: pg42 (three ways),
  pg02 (empty-array VMAD carry), pg09 and pg36 (keepers hold), pg31 (raider on at arrival). pg37 FAIL: the captive
  unlocks her own cage in the crab fight (with her off the door stays locked; Expert no help); cured by a key nobody
  holds (044E78, blocks.md). pg24b: the deer wandered ~9,000 off; now switched on at arrival (zone.pg24b.post). Both
  cures in plugin dfcf6b793bcf (a074d1770): walk on the next update. Still tool: 0-byte stills were an unknown key
  name (hand.ps1 checks keys first; hand.sh fails with the log; 81c05a2c1). 12-07: held stay takes the caged
  prisoner's interrupts (8c29ff2d8); picked block, no station (owner: quest walk proves; 5a56bd661). pg37, pg24b
  proven on MN04's walk. Next on the machine: outposts' lists, arrest, settings page (HAND_PUT=1 first move).
