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

Checks (last, after the second row): draft check fast phase PASS; build; check 17/17 green, built check current;
promises PASS (46); probe --mesh: row 2, trigger and brawl ground on the main mesh.
Looked: from the arrival and the second walk's west end (two rows of one ground), from above (canopy cut).

## Walk 1 and benches (2026-12-04): every row seen or not-a-fault on plugin b244b10f; doors named; wildlife 3/3.

## Block proof (2026-12-05)
- Walk by hand on a new game (walk_ready --new-game --proof, film per sitting); `proven --hand <st> [--shapes a,b] "..."`.
- Older plugins (e28251179a6d, 0fca567cdc5f) walked and superseded; their proofs carried or re-walked since.
- Walked on 0fca567cdc5f (film pgproof-0fca, stills 2764-3037): PASS and recorded pg11 pg05 pg09 pg03 pg04 pg06 pg36 (106 proven).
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
  F016 seen. Outposts walked: Ashgate, Teel-Fen, Reed-Sill rows seen; camp F014-16, F018 seen; F019 cured (river
  bottom's rock grass in shallows: paint); Teel-Fen F003 cured (foul sap water record). Next slot: F017 with tdetect,
  camp and Ashgate talk by walk-up and E, F019/F003 seen after the next places deploy.
