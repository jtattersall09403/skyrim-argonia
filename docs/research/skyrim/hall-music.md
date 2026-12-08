# Hall music in Skyrim, measured

Read from the owned Skyrim.esm, Update.esm and the three DLC masters with `ArgoniaPlugin musicstudy` (each interior
cell's music type, its location and that location's parent) and `ArgoniaPlugin soundcal` (each music type's
priority, flags, fade and tracks), 2026-12-07. The audio was read from the owned `Skyrim - Sounds.bsa`; nothing from it
is in the repository.

## 1. Do halls have music of their own?

Yes, in the five walled cities and in Winterhold. A jarl's hall or palace sets its own music type on its interior cell:
`MUSCastle` (Skyrim.esm 06D542). Every other room of the same city (houses, shops, the temple, the guard house) sets
the town's type, `MUSTownTest` (02C3CA), the same type the city's own walled world plays outdoors. Inns set a third
type, `MUSTavern` or `MUSTavernB`.

It is one hall type for every city, not one per city: `MUSCastle` holds two tracks, `MUS_Castle_Imperial_01` and
`MUS_Castle_Stormcloaks`, with no conditions on either, so every hall plays both in turn whoever holds it.

How it works: an interior cell names a music type (the cell's XCMO field). Entering the cell starts that type. The
types' priorities only decide which wins while two are asked for at once (a lower number wins): the hall type is 47,
one under the town's 48 and the land's exploring types (49), and the inns' types sit at 55. Fade-in is 0 s for the
hall and the inns (the hall's track starts as the door loads) and 6 s for the town. No location (LCTN) names any of
these types: in all of Skyrim only eight locations name a music type, all of them dungeons or farms.

| City | Hall (interior cell) | Hall's type | City outdoors (its world) | Houses, shops, temple | Inn |
|---|---|---|---|---|---|
| Whiterun | Dragonsreach, its jarl's quarters and its cellar; also Jorrvaskr | MUSCastle | MUSTownTest | MUSTownTest (16 rooms) | MUSTavernB |
| Solitude | the Blue Palace (and the Thalmor's rooms in it), Castle Dour and its towers | MUSCastle | MUSTownTest | MUSTownTest (16) | MUSTavernB |
| Windhelm | the Palace of the Kings and its upper floors | MUSCastle | MUSTownTest | MUSTownTest (16) | MUSTavernB |
| Riften | Mistveil Keep and the jarl's chambers (its barracks: MUSTownTest) | MUSCastle | MUSTownTest | MUSTownTest (18) | MUSTavernB |
| Markarth | Understone Keep | MUSDungeonFort (a dungeon type: the Dwemer ruin it is) | MUSTownTest | MUSTownTest (13) | MUSTavernB |
| Winterhold | the Jarl's Longhouse | MUSCastle | the land's exploring music | the land's (exploring mountain) | MUSTavern |
| Falkreath | the Jarl's Longhouse | MUSExploreForestPine | the land's | MUSExploreForestPine (9) | MUSTavern |
| Morthal | Highmoon Hall | MUSExploreMountain | the land's | MUSExploreMountain (8) | MUSTavern |
| Dawnstar | the White Hall | MUSExploreMountain | the land's | MUSExploreMountain (10) | MUSTavern |

Outside the cities the hall type is given to a few other seats of a power: Jorrvaskr (the Companions' mead hall), High
Hrothgar, Fort Dawnguard's hall, the Katariah, and Riften's jail. The smaller holds' longhouses (Falkreath, Morthal,
Dawnstar, the orc strongholds) play the same music as every house round them.

So the rule Skyrim follows: **a seat of rule inside a city with its own town music gets the hall type**; where the
town itself has no music of its own, its hall has none either (Winterhold is the one exception).

The town type `MUSTownTest` holds 11 tracks: four town day tracks and one exploring day track (06:00-20:00), and four
exploring night tracks and two night palettes (20:00-06:00). The hall type has no day or night: its two tracks play at
every hour.

## 2. How a hall's music stands to its town's

Every walled city plays the same two types, so the pairs are the two hall tracks against the four town day tracks
(the town type's other tracks are exploring tracks shared with the land). Each was decoded from the player's own
archive into the private folder and measured by `tools/newworld/music/traits.py`; the relationship is kept as numbers
in `newworld/sources/music/hall_relation.json` (`python3 -m tools.newworld.music.hall relation`).

| Track | Type | Length (s) | LUFS | Loudness range (LU) | Key found | Brightness (Hz) | Onsets a second | Percussive share | Power under 150 Hz | Power over 600 Hz | Width (side/mid) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MUS_Castle_Imperial_01 | hall | 138.3 | -22.1 | 5.2 | G minor | 204 | 2.38 | 0.132 | 0.695 | 0.085 | 0.759 |
| MUS_Castle_Stormcloaks | hall | 140.9 | -23.0 | 8.1 | D minor | 197 | 2.18 | 0.189 | 0.56 | 0.041 | 0.491 |
| MUS_Town_Day_01 | town | 226.1 | -24.8 | 11.8 | G minor | 523 | 1.5 | 0.092 | 0.074 | 0.263 | 0.649 |
| MUS_Town_Day_02 | town | 304.0 | -25.4 | 16.3 | F major | 524 | 2.02 | 0.097 | 0.088 | 0.257 | 0.62 |
| MUS_Town_Day_03 | town | 244.8 | -25.1 | 12.5 | E major | 414 | 1.89 | 0.074 | 0.128 | 0.176 | 0.586 |
| MUS_Town_Day_04 | town | 281.0 | -24.7 | 12.8 | Ab minor | 585 | 1.04 | 0.089 | 0.168 | 0.332 | 0.686 |

Tonal kinship (`measure.py --near`, 0 the same piece, about 0.6 unrelated): the Imperial hall track lies 0.29 from
town day 01 and 02 and 0.70 and 0.81 from 03 and 04; the Stormcloak track 0.32, 0.34, 0.68 and 0.81. The two hall
tracks lie 0.26 from each other.

Loudness by tenth of the piece: both hall tracks hold within 4 dB from the first tenth to the ninth and climb a
little towards the end (-25 to -21 dB), then fade. The town tracks rise and fall in waves of 8 to 12 dB through the
piece (town day 02: -37, -26, -25, -33, -26, -36, -31, -24, -27, -43). Every track, hall or town, starts quietly
(15 to 30 dB under its middle) and fades out to near silence; none is looped. Each type cycles its tracks end to end;
the hall type has no silent spacer between them and no hour conditions.

The pulse the tool finds (an onset autocorrelation) gave 78 and 103 for the halls and 72 to 96 for the towns; it
is not reliable enough to state a tempo change, so none is claimed.

What is measured and what is inferred: every number above is measured. No one listened to the tracks for this work.
What follows about instruments is inferred from the spectra, not heard: well over half of each hall track's power
lies under 150 Hz, and its percussive part is about twice the towns', which is the signature of low drums and held
low strings or brass; the towns' power sits in the 150-600 Hz band with a quarter of it above 600 Hz, the register of
melody instruments. The owner judges how they sound.

**The relationship, in plain words.** A hall's music keeps its town's tonal world: it is in a minor key that the
town's own minor tracks share (Imperial and town day 01 are both measured in G minor), and it is as wide in the
stereo field. What changes is all register, weight and motion. Against the town's tracks (their mean), the hall's:

- are about half as long (0.53 times: 2 min 20 s against 4 min 24 s);
- sit much lower: brightness is 0.39 times the town's, more than an octave darker; 56 to 70 per cent of the power is
  under 150 Hz against 7 to 17 per cent; the share above 600 Hz is a quarter of the town's;
- are busier and more percussive: 1.4 times the note onsets, 1.8 times the percussive share;
- are steadier: half the loudness range (6.7 LU against 13.4), a level held and slowly built rather than waves;
- are always minor (the towns are half major, half minor);
- play 2.5 LU louder.

## 3. Helstrom's music, and the puzzle

Helstrom plays its own city piece, `city-helstrom` (Lyria 3.5, round 6, take t1): outdoors on every cell drawn for
the city and in every room of the city, the Xanmeer included (its rooms set `music: place`, Helstrom's type). It was
measured the same way from the kept file (before the soundtrack tool brings it to the game's level, -21.7 LUFS), with
its region's exploring pieces beside it.

| Piece | Length (s) | Loudness range (LU) | Key found | Brightness (Hz) | Onsets a second | Percussive share | Power under 150 Hz | Power over 600 Hz |
|---|---|---|---|---|---|---|---|---|
| city-helstrom | 180.7 | 7.8 | B flat major | 437 | 1.84 | 0.176 | 0.292 | 0.252 |
| explore-canopy | 176.3 | 8.0 | F major | 268 | 1.75 | 0.165 | 0.481 | 0.159 |
| explore-hist | 175.1 | 10.0 | B flat major | 313 | 1.54 | 0.147 | 0.338 | 0.131 |
| explore-river | 176.5 | 8.1 | B flat major | 512 | 2.23 | 0.106 | 0.297 | 0.286 |

**The puzzle.** Skyrim's hall music is to its city's music as **the Xanmeer's music is to Helstrom's: Helstrom's
own piece taken down about an octave into its relative minor (G minor), with the drums brought forward and held at a
steady level, in tracks half as long**. By the numbers (`python3 -m tools.newworld.music.hall target`): about 96 s a
track, a loudness range near 3.9 LU, brightness near 171 Hz, about 2.6 onsets a second, a percussive share near
0.32, no more than 6 per cent of the power above 600 Hz, at least 56 per cent under 150 Hz, minor, tonally kin to
Helstrom's piece (distance 0.2 to 0.45), built 2.5 LU over the city's level (-19.3 LUFS against -21.7).

**The brief.** The Xanmeer is the old stone hall of the priest-kings at the head of the West Road, where the assembly
of elders sits below the empty throne, among braziers and carved posts, open from 8 to 20 (newworld/places/helstrom/
design.md, "The Xanmeer"). It is a seat of talk, not of force: the music is weighty and ceremonial, not martial. As
Skyrim's hall type holds two tracks, the Xanmeer's holds two pieces, `hall-helstrom-1` and `hall-helstrom-2`, each
made from the same brief (newworld/sources/music/pieces.json): the shared palette and the four-note call; 64 BPM, the
city's processional pulse, with busy low drumming inside it; G minor; nearly everything below middle C, no high
flute, no bright plucked tones; massed low log drums and bone clackers in a steady pattern; the low throat-singing
choir carrying the call slowly, a deep conch answering; low bowed strings and the drone beneath; a level that only
grows a little; the rainforest kept only in a soft seed rattle; about 1 min 40 s, ending on the call's last note over
the drone.

**Made.** Fourteen takes over three rounds (Lyria 3.5, $1.40): the choir-led brief; a brief led by the conch and
bowed strings, which came out brighter and failed six and seven of the measures; and the choir-led brief with
Helstrom's key stated outright (the notes of B flat major centred on G) and an even level asked for. Each track's
take is kept by `hall.py fit` against Helstrom's piece (factor off target, 1 on it):

| Piece | Take (round) | Length | Loudness range | Brightness | Onsets | Percussive | High register | Bass share | Mode | Tonal distance | Misses |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hall-helstrom-1 | t6 (3) | 1.11 | 0.70 | 1.06 | 0.75 | 0.51 | 0.94 | 0.73 | minor | 0.417 | percussive: 0.51 of the target (about 0.16 against 0.32) |
| hall-helstrom-2 | t1 (1) | 1.01 | 1.29 | 1.19 | 0.96 | 0.83 | 1.27 | 0.68 | minor | 0.563 | tonal distance: 0.563 against at most 0.45 |

Both sit on the hall relationship in length, register and mode. The first track's key now matches (0.42), but its
drums are half as present as the halls'; every take that came nearer in key lost drums (round 3: 0.49 and 0.58 of the
target). The second track stopped after three rounds on tonal distance: its takes measured 0.563, 0.549 and 0.605
from Helstrom's piece, against Skyrim's halls' 0.29 to 0.34 from their town's minor tracks; stating the key in the
brief did not bring it nearer.

## 4. Tavern music

The owner, chat, 2026-12-07: "Sounds like we should have tavern music too! Analyse skyrim's (the actual file) and
design our own equivalent. Think about what an Argonian culture would have for it's tavern-equivalent music."

**As recorded.** An inn sets a tavern type on its interior cell, as a hall sets the hall type. There are two:

- `MUSTavern` (0622AB: priority 55, cycling, no fade), tracks MUS_Tavern_01 and 02, in the inns of the towns and
  villages with no music of their own: the Sleeping Giant (Riverwood), Dead Man's Drink (Falkreath), the Windpeak
  (Dawnstar), Moorside (Morthal), the Frozen Hearth (Winterhold), the Frostfruit (Rorikstead), Vilemyr (Ivarstead),
  Four Shields (Dragon Bridge), Old Hroldan, Nightgate and the Lost Man's Reprieve;
- `MUSTavernB` (017035: the same settings), tracks MUS_Tavern_03, 04 and 05, in the walled cities' inns (the Bannered
  Mare and the Drunken Huntsman, the Winking Skeever, Candlehearth Hall, the New Gnisis Cornerclub, the Bee and Barb,
  the Silver-Blood Inn) and the Retching Netch on Solstheim.

Priority 55 is the weakest of the room types (the hall's is 47, the town's 48): a tavern's music gives way to any
other type asked for at once. A third type, `MUSTavernSILENCE` (10486D, priority 54, ducking the playing track by
60 dB, three 30 s silences), is named by no cell or location; what adds it was not traced.

**Measured** (`python3 -m tools.newworld.music.hall relation --kind tavern`; numbers in
`newworld/sources/music/tavern_relation.json`):

| Track | Length (s) | LUFS | Loudness range (LU) | Key found | Brightness (Hz) | Onsets a second | Percussive share | Power under 150 Hz | Width (side/mid) |
|---|---|---|---|---|---|---|---|---|---|
| MUS_Tavern_01 (village inns) | 181.1 | -30.0 | 3.0 | B flat major | 369 | 1.77 | 0.092 | 0.105 | 0.175 |
| MUS_Tavern_02 (village inns) | 148.1 | -29.6 | 4.7 | C major | 556 | 2.28 | 0.098 | 0.16 | 0.284 |
| MUS_Tavern_03 (city inns) | 201.3 | -27.2 | 5.7 | A minor | 242 | 1.61 | 0.276 | 0.34 | 0.162 |
| MUS_Tavern_04 (city inns) | 192.9 | -25.6 | 6.8 | G minor | 288 | 0.96 | 0.085 | 0.623 | 0.171 |
| MUS_Tavern_05 (city inns) | 190.3 | -25.4 | 3.6 | A minor | 299 | 1.73 | 0.196 | 0.422 | 0.197 |
| town day tracks, mean | 264.0 | -25.0 | 13.4 | half major, half minor | 512 | 1.61 | 0.088 | 0.115 | 0.635 |

Every tavern track opens on about two seconds of silence and then starts at once, and ends 31 to 52 dB under its
middle, where the town tracks fade in from near silence and fade out to 49 to 80 dB under. The onset pulse the tool
finds is weak in the village pair (0.31 and 0.35 against the towns' 0.79 to 0.94), so a tempo is not stated. Tonal
distance from the town tracks: 0.27 to 0.56 to the nearest, unrelated (0.68 to 0.76) to the furthest.

**In plain words.** Against the town's music, a tavern's is about two thirds as long, steady (a third of the loudness
range: it neither swells nor drops), two thirds as bright, as busy in notes, about 1.7 times as percussive, and 2.6 LU
quieter. Above all it is narrow: a third of the town's stereo width, close to mono, the sound of a few players in one
corner of the room rather than an orchestra around the listener, and it starts and stops like a tune played, not a
score faded in. The village inns' pair is in major keys and lighter; the city inns' three are minor, darker and
heavier in the bass. No one listened to the tracks for this: that the tavern tracks sound like a small band in the
room is read from their width, their steadiness and their clean starts and ends, not heard.

**Ours.** The records give no house band, bard or lodge song (searched: the lore, the world database, every place's
design and people), so the band is built from what the lore gives Argonians and Black Marsh:

- the sinew bow-harp, the hollow-log drum and chimes of the Kothringi, whose music was "central" and played at feasts
  for Argonians (story/lore/topics/lost-peoples.md:21-30); chimes of bone, stone and metal on the eaves and on
  Bright-Throat headgear (material-culture.md:234; loading-facts.md:421);
- the vossa-satl, frog pipes: a valved wooden clam-shell from jaw-harp to pipe-organ size, a luxury of the well-off
  (material-culture.md:176-182; loading-facts.md:864);
- songs: the grave-singer's final song, the egg-tender's lullaby, the elders who carry the tribes' songs
  (material-culture.md:232; loading-facts.md:146, 645);
- the thumb piano, rattles and humming voices of our own score's palette; no flute (the owner, above).

Helstrom's three lodges (the Boatmen's Lodge, `01Ship`; the Stew Pot, `StewPot`; the Pilgrims' Rest,
`HR01PilgrimsRest`) play three pieces, as Skyrim's city inns play three: one led by the bow-harp (a 6/8 dance), one by
the frog pipes (a slow, humorous sway over a thumb-piano figure), one by low humming voices in call and answer (a
late-night song); each close and dry, near mono, steady, about 2 min 5 s, built at -24.3 LUFS (Helstrom's level less
the gap). A city's lodges take pieces made from the city's piece; a town's or village's lodges share their region's
pieces made from the region's town piece, as the town pieces are shared.

**Made.** Seventeen takes over three rounds (Lyria 3.5; one declined by the model's content checker), kept by
`hall.py fit --kind tavern` against Helstrom's piece (factor off target, 1 on it):

| Piece | Lead | Take (round) | Length | Loudness range | Brightness | Onsets | Percussive | Width | Tonal distance | Misses |
|---|---|---|---|---|---|---|---|---|---|---|
| tavern-helstrom-1 | bow-harp | t2 (1) | 0.99 | 0.93 | 1.10 | 1.20 | 0.71 | 0.71 | 0.389 | none |
| tavern-helstrom-2 | frog pipes | t3 (2) | 1.02 | 1.36 | 1.27 | 1.26 | 0.71 | 0.59 | 0.508 | width: 0.59 of the target (0.047 against 0.08, narrower than the least 0.053); tonal distance 0.508 against at most 0.45 |
| tavern-helstrom-3 | voices | t4 (2) | 0.96 | 1.47 | 0.84 | 0.90 | 1.00 | 0.74 | 0.480 | tonal distance: 0.480 against at most 0.45 |

The bow-harp dance passes every measure. The frog-pipe piece, briefed for more hand percussion and a narrow band,
came out with its percussion on target but a little narrower than Skyrim's taverns, and its key further from
Helstrom's than theirs from their town's; the third round, in Helstrom's key, swung more and lost percussion. The
late-night song misses only the key; its third-round take in Helstrom's key swung more and lost
percussion (the other take of that round was declined by the content checker). Each track stopped after three rounds.
