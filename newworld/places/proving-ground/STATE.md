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
- Fix batch landed (plugin 754d8a6b4c7b, all 39 forms incl. pg35): pg13 witness window to 10 (station data); the
  recorder reads a failed ending (kFailed); pg08 crab 5,000 beyond the bandit (it came down and killed him), spell
  asked by our copy 80005F; pg15 Keeper 15; pg20 arrival box 900 east of post 23 (it held the talker) + arrival_faults
  check; walk_ready --proof takes the new game to the proving ground.
- Fade holds black by Skyrim's imods (ARG_Effects, approved); a hostile person keeps its template's AI with the aggro
  radius on (builder HostileAI, approved; questcheck HostileRings fails a ringless one). Green plugin a2e420200cfd.
- Re-walked on a2e420200cfd (film pg-rewalk-a2e4, stills 3262-3609): pg08 pg13 pg15 pg16 pg20 pg35 pg36 proven
  (118). F010-F013 seen cured; F014 not a fault (the walker's D key after the lock closed). Recorder cures: done read
  by the game's GetStageDone (pg13 90, pg15 20, pg33 20, pg34 20 read not done before), play clock still under menus.
- F015 not a fault (ruling S). F016 cured in the builder (a new person: template factions less any foreign crime
  faction, the place's crime_faction or none; questcheck law check) and shown on 3d4e0aae0a27 (still 3774: crime gold
  0, no Eastmarch murder); seen waits for a still on the current places build. pg01 02 08 13 hand-walked on
  3d4e0aae0a27 (--fields NPC_.SNAM, NPC_.ACBS.template); `proven --rekey-by-diff` carried 11 stations (lead's
  decision 2026-12-06); pg03 walked (film pg03-3d4e): MN01-MN05 fully proven. pg08's stage 10 now also teaches a battlemage's
  pick (Flames, Oakflesh, Conjure Familiar, a skill raised before each; hasspell per spell on the builder's copies):
  plugin d1c38015d718: pg08 walked (film pg08-d1c3; all four spells held, Flames/Oakflesh as copies) and proven.
  F016 seen. Outposts: camp F019, Teel-Fen F003 cured; Ashgate Dralin first out of the hold (owner). Core exchange
  first (f8eddbbdf). 7c1b: pg02, pg36 (lock seen), pg38 PASS. 5d10 (with a1c4's Argonia.esp): pg28 (wake, visitor;
  stage 10 by console: theft trigger F017 open) and pg08 (four spells, Never., attack) PASS; pg09 thief attacks, line
  not caught. a8ab: pg28 bedroll PlayerFaction-owned, pg09 thief by the lever, pg37 cage+door at 398, pg39/pg40
  Ask around (posts 42, 43). a3254a4e2d0c (main c12a2c6b4: openings move no stage): pg41 a place's own person leads
  (post 44 = Ashgate's way in; Naa-wulm 018174:ArgoniaNWPlaces.esp, no MN cast, work post 1,630 W; a Flawless
  Amethyst no other station places; pg-test loads ArgoniaScenes.esp so CoreHolds hold his place talk). Rekey ignores
  ids only renumbered by master order. To walk: pg28 41 36 (witnesses), 03 05 06 09 15 35 37 38 39 40, places list,
  settings check (cde65469d). Keeper 13 sandboxes through the hall door.
