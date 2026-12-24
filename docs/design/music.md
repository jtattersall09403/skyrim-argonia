# Music: the Black Marsh soundtrack

The new world has its own music. It is one score: the same instruments, the same production and one short tune of
our own run through all of it. Each piece still has its own speed, key, lead instrument and mood. The score follows
the plan of a classic open-world score: one main theme, eight exploration pieces, seven battle pieces and three short
stings. Each piece takes one track of the Morrowind score as its reference **for feel**: how it sounds, how it flows
and the mood it sets (pace, pulse, metre, mode, texture, which instruments carry it, where the drums come in, its
shape over time, its dynamics).

Not allowed, ever: transcribing or reproducing a melody or chord sequence (not even described note by note); giving
any Morrowind audio to a generator or analysing an unowned copy (no cover, remix, continuation or style transfer);
naming Morrowind, its composer, a track title, a game or an artist in a generation prompt. The mapping piece ->
reference -> feel lives on this page and in `newworld/sources/music/pieces.json` (`reference`, `feel`); the prompts
are only the shared palette plus each piece's own brief (`style` + `axes`), and a unit test holds that line
(`tools/tests/test_newworld_music.py`).

## The shared palette (in every prompt, word for word)

- **Instruments:** low breathy reed pipes (never a high, floaty flute; the pieces made before 2026-12-07 were made
  with breathy cane reed flutes), plucked wooden tongue drum and thumb piano, hollow log drums, bone and
  wooden clackers, conch-shell horns, low bowed strings over a deep held drone, and a low wordless choir that hums
  and throat-sings. No words, no synths, no electric guitar, no drum kit.
- **Production:** warm, spacious, a humid reverb like a canopy at night, organic, cinematic.
- **The call (our motif):** four notes. Up a perfect fourth, down a half step, down a whole step, then hold. Every
  piece states it at least once, on its own lead instrument.
- **The lead (every piece made from 2026-12-07 on):** the high, floaty reed flute leads too many of our pieces; a new
  piece avoids it and names a different lead from the pieces round it (low reeds, the choir, conch, drums, bowed
  strings, thumb piano), in its own brief (owner, chat, 2026-12-07).
- **The anchor:** the owner's *Black Marsh Overture* (main-theme slot): 2 min 22 s; starts quiet and dark, builds
  over the first 40 s to full and bright, stays full to about 2 min 5 s, then eases off. The other pieces sit with it.

## Pieces, references and feel

The reference is one track of the game's soundtrack, its title and length checked against the soundtrack's public
track list (Steam store listing of the official soundtrack, 20 tracks). Its feel is written from public descriptions
only (sources below), in plain musical terms.

| Slot | Reference (length) | Feel of the reference | Our piece (brief) |
|---|---|---|---|
| theme | Nerevar Rising (1:54) | stately, about 70 BPM; a lone simple line restated with more instruments each time, growing in volume and scope to a climax on full strings and brass; light and ethereal, not heavy | **owner's Overture** |
| explore-mist | Silt Sunrise (3:11) | slow, free pulse; opens like an orchestra tuning, scattered held tones gathering like a sunrise; a calm spacious middle; ends over busy string ostinati and brass-like interjections | 60 BPM, A minor; held tones gather, thumb-piano middle, churning string figures and conch at the end |
| explore-canopy | Over the Next Hill (3:04) | walking pace in 4; a dark low opening on held bass chords opens into a brighter, ambient field theme; woodwind over light plucked strings | 84 BPM, E dorian; dark bowed-bass opening, then cane-flute walking theme over plucked strings |
| explore-river | The Road Most Travelled (3:15) | flowing, about 76 BPM, a syncopated lilt in the tune; rich layered strings with a solo cello; long crescendos and decrescendos | 76 BPM, G mixolydian; solo cello over layered low strings, two broad arcs |
| explore-hist | Blessing of Vivec (3:16) | slow and austere; a jagged, unflowing solo cello lead; light and dark, major and minor, high and low held in balance | 56 BPM, C minor; humming choir and drone, the call sung softly (round-1 take kept: closest by the proxies) |
| explore-coast | Peaceful Waters (3:06) | slow to moderate, gently rocking; light flute texture, reflective; a warm swell in the middle, a quiet close | 72 BPM, F major, rocking 6/8; reed flute over soft strings, middle swell with log drum and choir |
| explore-highland | Caprice (3:28) | light and playful; a 3-against-4 cross-rhythm in string ostinati; a choir interlude; dissolves into woodwinds alone | 96 BPM, B dorian; plucked cross-rhythm ostinati, choir interlude, reed flutes alone at the end |
| explore-night | Darkened Depths (0:51) | brief, ominous underscore: low held tones, dark, quiet, unresolved | 54 BPM, almost no pulse, F sharp minor; low flute, drone, distant throat-singing; one slow swell |
| explore-rain | Shed Your Travails (3:13) | restful, about 66 BPM; strings and woodwinds in dialogue; an ethereal wordless female choir in the middle; ends on glistening high string tremolo and a fading flute | 66 BPM, D dorian; thumb-piano and flute dialogue, airy high choir, string tremolo and lone flute to close |
| battle-ambush | Ambush (2:33) | fast; a driving violin ostinato with syncopated accents; ABA with a calmer middle | 140 BPM, D minor; driving low strings, log drums, conch call; tense quiet middle, driving return |
| battle-hunt | Hunter's Pursuit (2:17) | fast, relentless; stacked open fourths and fifths in high brass over driving strings | 132 BPM, E minor; string ostinato and hand drums, conch in open fourths and fifths |
| battle-deep | Bright Spears Dark Blood (2:06) | fast, energetic; flowing violin lines over strong percussion; continuous motion | 126 BPM, C sharp minor; flowing string runs over giant drums, dark conch swells |
| battle-skirmish | Dance of Swords (2:13) | fast; rapid descending violin ostinato figures with syncopated counter-rhythms; booming drums against one or two soloists | 150 BPM, A minor; falling string figures, wooden counter-rhythms, reed flute and fiddle soloists |
| battle-war | Drumbeats of the Dunmer (2:03) | stripped back; minimalist repeating drum rhythms that want a resonant, forceful sound; few instruments above | 120 BPM, G minor; repeating war-drum patterns, massed wordless chant |
| battle-water | Stormclouds on the Battlefield (2:11) | sparse, repetitive rhythmic writing; dark, brooding, surging | 128 BPM, B minor; churning gourd and wood rhythm, swirling strings, surges |
| battle-last | Knight's Charge (2:05) | its opening seconds announce the fight; bold, driving, building tension | 136 BPM, F minor; bold opening hit, driving drums and strings, choir swells to a climax |
| music-levelup | the stock level-up music type, measured traits only | Skyrim's level-up music type (DOBJ LUMS -> MUSC 03B565 MUSSpecialSuccess): a soft, sustained, wide chord wash with no drums or beat, level for eight seconds, swelling gently to one peak two thirds through and gone by 19 s (measurements below) | round-5 take t8, 19 s cut from 4.5 s with a 6 s exponential fade from 13 s, at its own quieter level (`target_lufs` -19); alternatives: takes t11 and t10, and the owner-rejected Overture excerpt 1:59.6-2:18.6 |
| sting-levelup (approved by the owner, 2026-11-12) | the stock level-up sound, feel and shape only | what the player hears at a level-up (measured): the UI sound UILevelUp (SOUN 057B45 -> SNDR 057B44, UI_LevelUp.wav, 10.3 s file): about 4 s of body (peak at 2.8 s), then about 4 s of decay (-38 dB at 6.5 s, -47 dB by 8 s); the music type is the separate, longer layer (music-levelup) | round-4 take t5: from near silence a swell into one bright arrival at 2.6 s, cut at 7.1 s with a 4 s fade from 3.1 s. Every candidate must pass two measured tests: it starts at a phrase start (200 ms RMS at least 12 dB under the following second) and it rises (loudness and brightness climb, the peak 2.5-4.5 s in and 8 dB or more over the first 0.5 s). Alternatives in pieces.json `alternatives`: the Overture's opening 0:00.1-0:09.1 (its only passing moment) and take t6 |
| sting-death | Fate's Quickening (0:17) | a short jingle, falling and mournful | the call slowed on low flute over a fading drone (round-1 take kept) |
| sting-discovery | The Prophecy Fulfilled (1:11) | angelic choir and a high solo voice; a starry-eyed sense of wonder | thumb-piano and airy choir rising into the call; cut at its first 4.0 s, then faded out to the quietest point between 4.0 and 7.5 s (5.28 s; `fade_from_s`, `cut_s`) |

Level-up has two parts, as Skyrim's does: the UI sound UILevelUp (SNDR 057B44, our sting-levelup, 8 s) and the
level-up music type MUSC 03B565 (our music-levelup, 19 s, joined to the type for the new world only). The sting
plays when the HUD's LEVEL UP notice appears; the music type plays when the level-up menu (choose Health, Magicka or
Stamina) opens ([level-up audio](../research/skyrim/level-up-audio.md)).

### Skyrim's level-up music, measured

Read from the player's own `Skyrim - Sounds.bsa` in memory (decoded by ffmpeg, nothing written out, nothing given to a
model), 2026-11-12:

| track | length | LUFS | LRA | envelope | centroid | onsets/s | percussive share | pitched frames | side/mid |
|---|---|---|---|---|---|---|---|---|---|
| MUS_LevelUp_01 | 19.3 s | -13.0 | 11.9 LU | level ~10-15 dB under peak from 0.5 s, swell from 8.5 s, peak 13.0 s, -20 dB 2.5 s later, silent by 19 s | 1311 Hz | 0.57 | 0.12 | 66%, held (median step 0 semitones) | 0.90 |
| MUS_LevelUp_02 | 19.1 s | -14.3 | 10.5 LU | level ~8-13 dB under, steady climb from 8 s, peak 12.0 s, -20 dB in 3.0 s | 1200 Hz | 0.37 | 0.20 | 58%, held | 1.04 |
| MUS_LevelUp_03 | 18.7 s | -13.4 | 10.5 LU | level ~9-11 dB under, climb from 8.5 s, peak 12.0 s, -20 dB in 2.5 s | 1218 Hz | 0.53 | 0.11 | 58%, held | 0.92 |

Brightness sits at 1100-1600 Hz through the body and falls to 100-400 Hz only in the tail. For comparison, Skyrim's
exploration tracks measure -23.1 (day 01), -23.6 (day 02) and -21.7 (night 01) LUFS; their loudest 3 s reach -14.6
to -18.4 against -8.0 to -10.0 for the level-up tracks. So the level-up music is about 9 LU louder than Skyrim's
normal music, not quieter, and about 8 LU louder than our slots (built to -21.7 LUFS, Skyrim's exploration level).

In plain words: a soft, slow, sustained and very wide chord wash with no drums, no beat and no tune to follow, sitting
level for eight seconds, swelling gently to one peak two thirds through (12-13 s), then falling away in under three
seconds and gone by 19 s. It is ambient in character but not quiet in level: played louder than the exploration
music, so it reads as a calm, full affirmation rather than an event.

Ours (round 5, 12 takes at $0.10, one declined by the model's content checker) was briefed from these traits only.
Lyria writes about a minute whatever the brief says, so each take is cut to 19 s at the start whose envelope best
matches Skyrim's mean over 0-13.5 s, with a 6 s exponential fade from 13 s shaped like Skyrim's tail. A take passes
when that cut is within 5 dB mean of Skyrim's envelope, peaks at 10.5-14 s, has at most 1.5 onsets a second, a
centroid of 810-1680 Hz and a percussive share of at most 0.25. Three passed: t8 (kept: shape 2.8 dB, 0.63 onsets/s,
971 Hz, percussive 0.02, side/mid 0.79), t11 (3.0 dB, 1.32, 937 Hz) and t10 (4.6 dB, 1.11, 899 Hz). Ours are
darker (about 900-970 Hz against 1250) and have less percussive energy than Skyrim's; every Lyria take was darker.
The slot is built to -26 LUFS (`target_lufs`): Skyrim's ratio would put it at -7 LUFS, louder still, so the
owner's ear (the excerpt at our music's level was too loud) sets it 3 LU under our music; `check` measures it against its own target.

### Sources for the feel

- Steam store page of the official soundtrack (track titles and lengths):
  store.steampowered.com/app/451410/The_Elder_Scrolls_III_Morrowind_Soundtrack/
- VGMO (Video Game Music Online), review of the Special Edition soundtrack: vgmonline.net/elderscrolls3/
- RPGFan, music review of the Special Edition soundtrack:
  rpgfan.com/music-review/the-elder-scrolls-iii-morrowind-special-edition-soundtrack/
- Kotaku, "Morrowind Really Did Have The Best Elder Scrolls Music, Didn't It" (the score's pizzicato strings and
  English-horn melodies, lighter and more playful than its successor; Silt Sunrise as an orchestra tuning, a rising,
  churning sun)

UESP's music page and the Discogs listings sit behind a bot check; they were not read.

## How it was made

Model: Google Lyria 3.5 through fal.ai (`google/lyria-3.5`), $0.10 a generation, 44.1 kHz stereo, up to about three
minutes; fal's terms give the requester the outputs for commercial use. Each prompt is the piece's `axes` plus the
shared `style`, with timed sections (`[0:00-0:50] ...`) for the shape over time. Request ids and result files are
kept in `newworld/sources/music/manifest.json` (take `t1` is round 1; `t2`..`t4` round 2), so nothing is paid twice.

Round 2 made two or three new takes of each of the 18 pieces (38 generations, $3.80; round 1 was $1.90) and kept the
best take of each by computable proxies against its brief: length, pulse (onset autocorrelation; it reads battle
pieces at half time), loudness by tenth of the piece against the reference's shape, spectral centroid (brightness)
and onset density. Each piece's kept take and its numbers are in `pieces.json` (`kept`, `measured`). 16 pieces took a
new take; explore-hist and sting-death kept round 1's. The round-1 takes stay in the bucket under `nw/music/round1/`.

Stings: the model writes about a minute even when asked for 15 s, so each sting is briefed as a clear opening gesture
of about 10 s, and the cut is a phrase end picked by onset analysis in the 8-12 s window (the quietest half second
with the fewest note onsets; `cut_s` in `pieces.json`), then a 2 s fade.

## City and town music

Every city (place kind `city`, 11) has its own piece, and every region with towns (7) one town piece shared by its
towns; villages and smaller places keep the exploring music. Each piece is written in three layers, so it is heard as
part of the same game, then of its region, then as its own place (pieces.json `hierarchy`):

- **the game:** the shared palette and the call, word for word (`style`);
- **the region:** its atmosphere class's colour, taken from that class's exploring pieces (dark swamp: held tones over
  the drone, humming choir, thumb piano, minor; green marsh: thumb piano and flute trading phrases, dorian; river
  valleys: solo cello over layered low strings, mixolydian; rainforest: cane flute over plucked strings, a walking
  pulse; coast: reed flute in a rocking 6/8 with conch answers; islands: rocking 6/8 flute and plucked cross-rhythms),
  word for word in the prompt;
- **its own:** a brief from the place record, its culture and its story role (`brief`), with its own tempo, key,
  lead and mood, distinct from the region's exploring pieces and from the other places.

Worked, Helstrom (murkwood, rainforest): the capital in the heart of the Hist forest no invader has taken; a slow
processional of massed log drums and the full humming choir, the call stated broadly as the city's anthem, a shadowed
passage for its alleys; 64 BPM, D dorian.

A city takes two takes and a town one. **Distinct** is a measured floor: a place piece must lie at least 0.2 from every
exploring piece of its region by `music/measure.py` (0.4 of the pitch-class profile's distance, 0.2 each of pulse,
brightness and onset density apart; 0 is the same piece, about 0.6 unrelated). `tools/newworld/fal_pending.py pick`
keeps a take over the floor first, then the one whose pulse is nearest the brief's (or its half or double), then the
furthest; a piece with no take over the floor is briefed again to push its own lead, pulse or mode and made again. Each kept take's measures and its distance to the nearest
exploring piece are in pieces.json `measured`. Takes: s3 nw/music/round6/; kept: ours/<slot>.mp3.

## Hall music

Skyrim gives a jarl's hall music of its own (measured: [hall music](../research/skyrim/hall-music.md)). Its walled
cities play the town type (MUSTownTest) outdoors and in every house and shop, and the hall type (MUSCastle, priority
47, two tracks, no day or night) on the hall's own interior cells. Against the town's tracks the hall's are half as long,
an octave darker (more than half their power under 150 Hz), busier and twice as percussive, steadier (half the
loudness range), always minor, tonally kin, and 2.5 LU louder. Those numbers are kept in
`newworld/sources/music/hall_relation.json`.

Ours does the same from each place's own piece: a seat of rule in a place with its own music (a city, a town) gets
two hall pieces (`hall-<place>-1`, `-2`, role `hall music`, `town_piece` its place's piece, `target_lufs` that piece's
level plus the gap), briefed from `python3 -m tools.newworld.music.hall target <town piece>` and picked by
`hall.py fit` (`fal_pending.py pick`: the take with fewest failing traits, then the nearest). The recipe is the skill
`hall-music`; a place owes it from its draft (newworld/sources/art/at-draft.json, row `hall-music`, carried into
its promise list). Worked, Helstrom: its piece measures B flat major, 437 Hz, 1.84 onsets a second; the Xanmeer's
two pieces are briefed in G minor at 64 BPM, nearly all below middle C, massed low log drums and bone clackers with
the low choir carrying the call and a deep conch answering, steady, about 1 min 40 s, built at -19.3 LUFS. Tsonac's
Xanmeer (the elders over old foundations, the Hist asleep): a slow three-beat rock at 72 BPM, one piece led by very deep
humming voices, one by struck stone slabs. Thorn's council house, hearing chamber and palace (a Dunmer-ruled port): a
tense 103 BPM in D minor with a flattened second, one piece led by massed skin drums, one by low strings.

## Tavern music

Skyrim's inns set a tavern type on their rooms (MUSTavern in the villages' inns, MUSTavernB in the walled cities':
priority 55, no fade; measured: [tavern music](../research/skyrim/hall-music.md#4-tavern-music)). Against the
town's tracks a tavern's are two thirds as long, steady (a third of the loudness range), two thirds as bright, as
busy, 1.7 times as percussive, 2.6 LU quieter, and nearly mono: a few players in the corner of the room, starting
and stopping like a tune played. The numbers are in `newworld/sources/music/tavern_relation.json`.

Ours: a place's lodges, inns and eating houses (`"music": "tavern"` in their `space.json`) play its tavern pieces
(`tavern-<place>-1..3`, role `tavern music`), made by the same exercise as hall music (`hall.py target --kind
tavern`, `fit --kind tavern`), each with a `production` that replaces the score's spacious reverb with a close, dry
small room (`fal_pending.py style`). The band is built from what the lore gives Argonians: the Kothringi sinew
bow-harp, log drums and chimes, the vossa-satl (frog pipes), songs carried by voices, the thumb piano and rattles; no
flute. Each piece names a different lead. A city's lodges have pieces of their own; a town's or village's share their
region's. Worked, Helstrom (the Boatmen's Lodge, the Stew Pot, the Pilgrims' Rest): a bow-harp dance in 6/8, a
frog-pipe sway over a thumb-piano figure, and a late-night song of humming voices, about 2 min 5 s each, at -24.3 LUFS.
Tsonac (the Quay House): thumb pianos in 3, a masons' work song over clicked stones, a bow-harp air with chimes. Thorn
(the dock tavern): a low lute's off-beat dance, a buzzing low reed in 7, a boatmen's stamping song in 6/8.
A place owes it from its draft by the at-draft row `tavern-music` (newworld/sources/music/tavern_sweep.tsv: every
place whose record lets a room for the night, or sells food and drink in a city or town).

## The slots, and how the owner swaps in his own file

Every role is a **slot**: one fixed file, `music/argonia/<slot>.wav`. The game's music records point at slots, never
at pieces, so swapping a file needs no record change.

To put your own music in a slot:

1. Name the file after the slot, for example `explore-mist.mp3`. A slot with an `excerpt` in pieces.json is cut
   from the file of its `of` slot at its times: change them there to choose another cut. Accepted: `.wav`, `.mp3`, `.flac`, `.m4a`.
2. Upload it to `s3://argonia-private-050977237313/nw/music/owner/`.
3. Run `python3 tools/newworld/music/soundtrack.py build` on the build machine, then `stack.py stage` on the play
   machine.

The tool converts every slot to 44.1 kHz 16-bit stereo WAV at the same loudness (-21.7 LUFS integrated, peaks under
-1.5 dB; a slot's own `target_lufs` sets a deliberately quieter one), cuts stings at their `cut_s` with the fade out from their `fade_from_s` (else the last 2 s), cuts an `excerpt` slot from the file in its `of` slot at its `start_s`-`end_s` with its fades, and uses your file in place of ours. Our piece stays in the bucket (`ours/`)
as the alternative: delete your file and build again to go back. `soundtrack.py check` lists each slot and whether
it holds our piece or your file, and measures every slot of the built pack: a slot more than 3 LU off its target (-21.7 LUFS or its
`target_lufs`) or peaking less than 6 dB over that target fails, and `build` ships nothing while any slot fails. The tools use the system ffmpeg
(`/usr/bin/ffmpeg`; `FFMPEG` names another). The theme slot holds the owner's Overture now. To hear an alternative of a slot, copy one of its `alternatives` in pieces.json into the slot and build again.

Loudness: -21.7 LUFS, Skyrim's own exploration level: its exploring day tracks together (their power mean; each -20.0 to -23.6 LUFS, measured by `python3 -m tools.newworld.music.gap skyrim`; its level-up tracks -13.0 to -14.3, above). The engine then plays music through its music category, 0.7 x the menu slider's default 0.5 x the master 0.9 (Skyrim.esm SNCT), against 0.9 x 0.9 for the region sounds: music sits about 8 dB lower against the soundscape than the files alone say. How far the music then sits over each region's background is Skyrim's gap for that kind of land (soundscape.md "Levels, against the music"). Format: the engine plays `.wav` music
tracks; WAV is shipped (about 500 MB). A move to `.xwm` would be a conversion step at deploy on the play machine.

## In game (Bethesda's way, decision 0034)

Measured on Skyrim.esm (2026-11-12): a region names its exploration music type in its sound data (REGN RDMO, for
example the fall forest region -> MUSExploreForestPine); a separate world names a fallback type on the worldspace
(Solstheim's ZNAM); an exploration type cycles single tracks with 30 s silent spacers between them; day tracks carry
`GetCurrentTime >= 6 AND <= 20`, night tracks `>= 22 OR <= 5`; combat, death and level-up are default-object types
(MUSCombat, MUSSpecialDeath, MUSSpecialSuccess) and discovery the four MUSDiscovery types, none of which can be set
per world.

Measured on Skyrim.esm and Update.esm (2026-12-03, ArgoniaPlugin `musicstudy`): no town region carries music
(AudioExtForestPineTownRegion, AudioExtTundraCity, WeatherWhiterun: sound data only, no RDMO), no LCTN names a town type,
and Riverwood, Rorikstead and Ivarstead set no music of their own, so they play the hold's exploring music outdoors.
Town music outdoors is a walled city's own world (WhiterunWorld, SolitudeWorld and the rest: ZNAM MUSTownTest, priority
48, fade 6 s). Where an exterior cell of Tamriel must hold a type, the cell sets it itself (XCMO: FalkreathExterior01
and 4,-13 MUSExploreForestPine, 14,-11 MUSExploreSnow).

Ours (`tools/ArgoniaPlugin/NewWorldMusic.cs`, data `newworld/sources/music/records.json`, ids in the idspace row
`music`):

- one MUST per slot, file `Data\Music\argonia\<slot>.wav`;
- one exploration type per atmosphere class (a copy of Skyrim's marsh type): the class's day pieces (06:00-20:00),
  then explore-night and explore-hist (20:00-06:00), each followed by Skyrim's silent spacer;
- each of the 24 regions names its class's type and, like every region of Skyrim.esm with music (28 of them, each
  with 1 to 4 areas of 4 to 127 points; 11162 Tamriel cells rely on their regions, 24 set music themselves), has an
  area drawn on the cells that list it (`RegionAreas.cs`: one rectangle per run of neighbouring cells along a row, about
  1500 areas and 73 KB for the province); the worldspace names blackwater-swamp's as the fallback;
- each city and town plays its piece outdoors as Skyrim's exterior cells hold a type: every cell drawn for it sets the
  place's type itself (CELL XCMO), since a region's music does not win over the world's in our world; it also has a
  region of its own (`ANW_RegionMus_<place>`, 0x0901C0 + k) added to the cells drawn
  for it in `music/place_cells.json` (`python -m tools.places music-cells`: a drafted place's cells hold each way's
  threshold and the town inside them, from its `approaches.json`, and every cell that holds one of its own buildings
  or doors; so the piece starts within one cell of the threshold, as Skyrim's changes at a city's gate, plays
  wherever the place's buildings stand, and the approach check A8 holds the outline's start there), else every cell its footprint circle touches, its sound data Override at priority 60 over the region's 50 and carrying the region's ambient list,
  its music a type of the place's one track (`ANW_MUSPlace_<slot>`) that plays day and night; a piece still `pending`
  is left out until made. The place's type sits at priority 48 with a 6 s fade, one step over the land's exploring
  types (49), as Skyrim's MUSTownTest: a lower number wins, so the place's piece takes over as the player walks in
  instead of waiting out the land's track and its spacer. The read-back's `music` rows check that every cell of every city and town sets its type, and
  that priority;
- each place with made hall pieces has a hall type `ANW_MUSHall_<place>` (0x0901E2 + h, to 0x0901F0, h the place's
  order among the places with hall pieces in pieces.json), a copy of Skyrim's MUSCastle (priority 47, cycling, no
  fade, no spacer) holding its hall pieces, which play at every hour; and each with made tavern pieces a tavern type
  `ANW_MUSTavern_<place>` (0x0901F1 + t, to 0x0901FF), a copy of Skyrim's MUSTavernB (priority 55, cycling, no fade);
- every room of a place (the place build, `Write.RoomMusic`) plays the place's own type (its music region's, else the
  land's), never its source cell's type: those carry Skyrim's tracks or King of the Murkmire's copy of them. A room
  copied from a dungeon cell (Skyrim's MUSDungeon, MUSDungeonCave, MUSDungeonFort, MUSDungeonIce or MUSDread) plays
  `ANW_MUSDungeon` (records.json `dungeon`: explore-night and explore-hist, Skyrim's MUSDungeon as the template). A
  room whose use differs from its source cell's says it in its `space.json` (`"music": "tavern"` for a lodge, inn or eating house,
  which plays the place's tavern type once its tavern pieces are made; `"music": "hall"` for a seat of rule,
  as Helstrom's Xanmeer, which plays the place's hall type once its hall pieces are made and the place's own type
  until then; `"music": "place"` for a temple copied from a dungeon; `"music": "dungeon"` for a dark room copied from
  a house). A traders' holding cell has none, as Skyrim's. `python3 -m tools.places.room_music` and the place check
  fail on any room of ours on another type or none, and the place check on a hall whose hall pieces are made but
  which does not play its hall type;
- a new game opens on the theme: `ANW_MUSStart` (records.json `start`, Skyrim's MUSSpecialIntro as the template:
  priority 1, plays one selection) is added by `ANW_TravelGive` when character creation closes and taken off after the
  piece, as MQ101's first stage adds MUSSpecialIntro; the same step makes a pleasant weather of the player's region
  active, as MQ101 forces its opening weather, so the region's sounds (which play by the weather's kind) start at once.
  It runs wherever the start marker stands;
- the main menu plays the Overture: the game's own setting `sMainMenuMusic` ([General], default
  `\Data\Music\Special\MUS_MainTheme.xwm`, read from SkyrimSE.exe) names the laid theme slot
  `\Data\Music\argonia\theme.wav`, set in Skyrim.ini by `infra/gpu-box/stack.ps1`; no game file is replaced;
- the battle pieces join MUSCombat (battle-last and battle-deep also MUSCombatBoss), the death sting joins
  MUSSpecialDeath and the discovery sting the four MUSDiscovery types; each of our tracks (these, and every room type's:
  dungeon, hall, tavern, start) is held to the new world, outdoors or in a room: `GetInWorldspace(new world) == 1` OR
  (`IsInInterior == 1` AND `GetQuestRunning(ANW_TravelGive) == 1`), written as the two OR groups the condition list
  allows. GetInWorldspace never holds in an interior cell (owner, #128: Skyrim's combat music in the Karsh-Naal long
  house and Skyrim's level-up music on the opening barge, both rooms, while ours played outdoors), so a room is told by
  IsInInterior and our game by the world file's start-enabled quest, which never stops. Every Skyrim track in those
  types gets the negation put first, so Skyrim's music is not heard in the new world or its rooms and is unchanged in
  Skyrim's world. The read-back's interior rows judge it for a room. A music track has no subject, so these conditions run on the
  player reference (PlayerRef 000014), as every actor condition on a track of Skyrim.esm, Dawnguard and Dragonborn
  does (MUSCombat01-06: ActorTypeDragon on PlayerRef); run on the subject they never hold and the type is silent.
  The read-back's `music` rows judge it from the written file. No plugin of the NewWorld profile overrides these records, so
  Skyrim.esm's are the load order's winners and the templates;
- level-up, in Skyrim's two parts: the UI sound UILevelUp (SNDR 057B44; Skyrim.esm is the load order's winner),
  heard when the level-up notice appears, plays the short slot sting-levelup from
  `Data\Sound\fx\argonia\sting-levelup.wav` (the pack carries that copy beside its music file); the level-up music type
  (MUSSpecialSuccess), heard when the level-up menu opens, plays the longer slot music-levelup, Skyrim's tracks kept out;
- Skyrim's other stings, measured from Skyrim.esm and its sounds archive (owner, #128 item 54): the music types
  MUSReward and MUSDungeonCleared (MUS_Reward_01-04, 9-12 s, peak in the first second, a slow fall) play sting-reward,
  MUSStinger (MUS_Stinger_01-04, 7-11 s, loudest at once, a fall) sting-danger and MUSSpecialWordOfPower (27 s)
  sting-learn, each joined as the default types above (records.json `stings`); the interface's musical sounds
  (records.json `ui_sounds`) play our slot's copy under `Data\Sound\fx\argonia` as UILevelUp does: UIStartNewGame
  (UI_StartNewGame, 5.7 s, loudest at once) sting-newgame; UIQuestNew, UIQuestUpdate and UIQuestComplete (one file,
  4.8 s) sting-quest; UIObjectiveNew (2.9 s, quiet) sting-objective; UISkillIncrease and UISkillNewShoutLearned (5 s)
  sting-skill; UISpellLearned, UIShoutLearnSingle and UIShoutLearnAll (5.6 s) sting-learn.

| Class (regions) | Day exploration |
|---|---|
| blackwater-swamp (banujha-basin, ultherus-swamp, tulmek-washes, blackwood) | mist, hist, rain |
| green-marsh (okuwun-rahei, nushara-bayou, lake-ulaish, barsaebica) | rain, canopy, mist |
| river-corridor (nha-enasa, valley-of-storms) | river, canopy |
| rainforest (murkwood, arnesian-jungle) | canopy, hist, river |
| highland (chixathe-mesa, aunike-ridge) | highland, river |
| coast-east, coast-south, coast-west (hatandros-bight, padomaic-ocean, benthic-yobesh, cape-percar, sea-of-mists, kotherra-mangroves, topal-bay) | coast, river, mist |
| island (althii-archipelago, aphon-isle, skeith-isle) | coast, highland |

`tools/newworld/assets_audit.py` resolves a MUST's `Data\Music\...` path under `music\` (not `sound\`), so the
readback gate checks every track file against the staged pack.
