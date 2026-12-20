# Soundscape research: findings, item by item (#108 row F7)

What the best Skyrim sound mods, real wetland soundscapes and real animal alarm calling do, each compared with what the
soundscape of row F1 built (docs/design/soundscape.md), with a verdict: **done** (ours already does it as well),
**change** (theirs is better, so ours was changed), **add** (missing, so it was added), **not for us** (with the reason).
Every change and add row is built in the same lane; the last column says where.

How the mods were read. The plugins we hold (Skyrim.esm, King of the Murkmire, Tropical Skyrim and its Birds add-on) were
read record by record: every sound descriptor (SNDR) the soundscape uses and every sound output model (SOPM) of
Skyrim.esm, with files, pitch variance, volume variance, static attenuation and output model (a scratch reader of the
plugin files; nothing copied). The mods we do not hold (Sounds of Skyrim, Audio Overhaul for Skyrim, Immersive Sounds
Compendium, Reverb and Ambiance Overhaul, Lucidity, Realistic Soundscapes Expanded, Ribbit Remix, Project Rainforest)
were read from their pages, documentation and reviews; Nexus description tabs refuse automated reading, and none of those
mods publishes its chance values or curves. Immersive Sounds Compendium and Lucidity change effect sounds (weapons,
spells, footsteps), not the outdoor ambience, so they give no row. "Nature of the Wild Lands" has no sound part that could
be found; the nearest is Sounds of Skyrim: The Wilds.

## 1. Sound mods and Bethesda's own records

| # | Technique | Who does it, and the numbers | Ours before | Verdict | Built |
|---|---|---|---|---|---|
| M1 | Region sound data carries the outdoor ambience: (descriptor, weathers, chance) entries at a priority | Skyrim.esm (60 regions, priority 50, 0 to 59 entries); every region mod; SoS The Wilds, Realistic Soundscapes Expanded (RSE) ([UESP REGN](https://en.uesp.net/wiki/Skyrim_Mod:Mod_File_Format/REGN)) | soundscape.py `spec`: one list per region, Override | done | - |
| M2 | Beds are 2D stereo loops; one-shot animal calls are positional mono with a short reach | measured: wind, rain and cricket beds on SOMStereo (no distance); marsh birds SOMMono02000 (full to 150 units, silent at 2,000); the flock SOMMono06000 (400 to 6,000) | the load order's beds kept as they are; near one-shots on their own models | done | - |
| M3 | A distant animal call has its own far output model | Skyrim.esm SOMMono08000WolfHowlDistant (full to 1,000 units, fading to 8,000 on a flatter curve) for far howls; SOMMono06000ElkAggroWarningDistant | our far calls (crocodile, wamasu, hackwing, whale and others) sat on the marsh bird's 2,000-unit model, so a "far" call was placed within 28 m | change | far pieces on SOMMono08000WolfHowlDistant (`output` in pieces.json, read by NewWorldAtmosphere) |
| M4 | Volume variance on one-shots, so a repeated call is never the same level | measured: marsh birds 9 to 16 dB, coast gusts 10 dB, cicada swell 6 dB | our pieces copied the bird's 16 dB; alarm descriptors 0 dB (the flock's) | change | far pieces 6 dB, alarm calls 3 dB (an alarm must stay over the bed) |
| M5 | Pitch variance on one-shots | measured: waves 10 %, gusts 5 %, flock 3 %; the Morroblivion creature-sound guide 5 to 8 % ([guide](https://morroblivion.com/forums/music-and-sound/creature-sfx-implementation-guide)) | ours 0 % | change | far pieces 6 %, alarm calls 4 % |
| M6 | Many files per descriptor and many descriptors per layer against repetition | SoS Complete 460+ descriptors, The Wilds 115 ([review](https://www.skyrimodding.com/sounds-of-skyrim-complete-le/)); RSE about 500; Ribbit Remix 26 frog sounds ([Nexus 115739](https://nexusmods.com/skyrimspecialedition/mods/115739)); Skyrim's marsh day birds 4 files; King of the Murkmire 7 frog descriptors | our layers reuse the load order's (up to 21 descriptors a layer); each piece of ours is one file | done for the layers; our single files varied by M4 and M5 | - |
| M7 | Time of day by a GetCurrentTime window on each descriptor, not by a region switch | Skyrim.esm: 171 of 231 region descriptors carry a window; SoS The Wilds plays "according to weather, time of day and region" | a descriptor with its own window kept it, whatever periods our layer named, so our periods were partly cosmetic | change | `retime` layers: our copy with the layer's window, so the periods designed are the periods heard (R2 to R4) |
| M8 | Weather by the entry's flags | Skyrim's cicada beds Pleasant and Cloudy only; drizzle Cloudy and Rainy | each bed's own flags; the cypress cicadas and all birds played on in rain | change | `weather` on a layer narrows its flags (R7, R8) |
| M9 | Sparse ambience where the land is quiet | RSE: Hjaalmarch "sparse, a few insects and frogs" ([PCGamesN](https://www.pcgamesn.com/the-elder-scrolls-v-skyrim/mod-ambient-sounds)); Skyrim one-shot chances 0.01 to 0.1 | our one-shots 0.005 to 0.05; highland and open sea carry fewer layers | done | - |
| M10 | Sound markers for local sources (waves, falls, rivers, frogs at a pond) | Skyrim's waves are markers; Ribbit Remix 22 frog markers near water | the waves are the sea-swell bed; no markers | not for us | markers are placed things and belong to each place's dressing by hand (place-interiors), not to the region generator |
| M11 | One winner per region record | NAT.ENB's notes on weather and sound mods clashing ([Nexus 58449](https://www.nexusmods.com/skyrimspecialedition/mods/58449)) | our regions are our own records in our own worldspace; no mod edits them | done | - |
| M12 | Sound Record Distributor to add sounds without editing regions | RSE, a bird mod ([Nexus 77829](https://www.nexusmods.com/skyrimspecialedition/mods/77829)) | we write the region records | not for us | we own the regions, and a record comes before a plugin (CLAUDE.md) |
| M13 | Outdoor reverb, reverb send by distance | Audio Overhaul for Skyrim ([Nexus 12466](https://www.nexusmods.com/skyrimspecialedition/mods/12466)) | none outdoors, as Skyrim | not for us | it rewrites the output models of every sound in the game: a whole-game mix is a stack choice, not the soundscape's |
| M14 | Acoustic spaces and reverb per interior type | Reverb and Ambiance Overhaul ([Nexus 701](https://www.nexusmods.com/skyrimspecialedition/mods/701)) | interiors are carried rooms with their sources' acoustic spaces | done | - |
| M15 | Ambience quieter indoors, outside weather heard through walls | RAO's ambience slider; Audio Overhaul 2 interior rain and wind | carried rooms keep their sources' spaces | not for us | interiors are the places' (place-rooms), not the regions' |
| M16 | Wildlife silent in combat | SoS The Wilds: "All animals become silent if you are in combat" ([Nexus 10886](https://www.nexusmods.com/skyrim/mods/10886?tab=docs)) | none | not for us | in combat the combat music covers the bed; the silence that matters is before the fight, built as A5 |
| M17 | Small animals scatter as the player comes | SoS The Wilds | a flock lifting now and then by day | done | - |
| M18 | Predators' own idle sounds trimmed | mods 107878 and 6545 on Nexus | the ecology's actors keep their own sounds | not for us | the warning is the other animals' (A1); muting the predator adds nothing |
| M19 | Loudness against the music | Audio Overhaul lists mixing; no mod publishes a figure | music -16 LUFS, beds -30, one-shots -22, far -28, alarm -18, measured per piece | done | the new pieces measured to the same levels |
| M20 | Jungle ambience in place of temperate wind | Project Rainforest ([wccftech](https://wccftech.com/skyrim-legendary-edition-project-rainforest/)); Tropical Skyrim's AMBrJungleAmbience (stereo loop, SOMStereoRad07000, 10 dB attenuation) | rainforest: the jungle bed by day, wind at dawn, dusk and night | done | - |
| M21 | Bird creatures in the world | Tropical Skyrim -- Birds (Birds of Skyrim; one seagull descriptor, 0 dB attenuation, no variance) ([Nexus 33017](https://www.nexusmods.com/skyrim/mods/33017?tab=docs)) | its seagull at the coast | done | - |
| M22 | A sound built of layers | Bethesda: a shout of 5 or 6 layers, recordings re-pitched ([Sounds of Skyrim](https://elderscrolls.bethesda.net/en-US/news/sounds-of-skyrim)) | each region 8 to 20 layers over six periods | done | - |

## 2. Real soundscapes through the day

| # | What happens in the wild | Source | Ours before | Verdict | Built |
|---|---|---|---|---|---|
| R1 | Insects open the dawn: tropical cicadas start at civil twilight (sun 3.8 degrees below the horizon), the crescendo built in about 60 seconds, before the birds | [Cambridge, 2024](https://www.cam.ac.uk/research/news/cicadas-sing-in-perfect-sync-with-pre-dawn-light) | dawn: the frog tail and the bird chorus, no insects | add | the cicada swell also at dawn (`dusk-insects` retimed to dawn) |
| R2 | The dawn chorus peaks near sunrise (about 06:30 in rainforest monitoring), then declines | [rainforest acoustic monitoring](https://doaj.org/article/c2ba154ced3242e296f2bb65241dcd13); [dawn chorus](https://en.wikipedia.org/wiki/Dawn_chorus_(birds)) | dawn birds ran 4.5 to 10 on their own windows | change | dawn birds retimed: full at dawn, half in the morning |
| R3 | Dawn is louder than dusk in rainforest birds | [NPR on the Western Ghats study, 2025](https://www.npr.org/2025/06/20/nx-s1-5436078/why-birds-sing-dawn-chorus-research-study) | no dusk chorus of birds | add | a dusk chorus: the dawn birds at dusk at 0.4 of their chance |
| R4 | A midday lull in birds after the morning peak | the monitoring study above | day birds ran 9 to 21 at one chance | change | day birds retimed: morning and evening full, day (11 to 16) at 0.4 |
| R5 | The heat of the day is the cicadas' | [PMC 11591625](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11591625/); [PubMed 11913815](https://pubmed.ncbi.nlm.nih.gov/11913815/) | cicadas morning and day | done | - |
| R6 | Crickets by night, faster when warm, silent below about 13 C | [NOAA, Dolbear's law](https://www.noaa.gov/office-of-education/explainers/can-crickets-tell-temperature-answer-is-in-their-chirp) | night crickets in every land region; a warm climate all year | done | - |
| R7 | Heavy rain silences birds (activity and richness fall with rainfall) | [Vokurkova et al. 2018](https://www.wildlifeacoustics.com/uploads/backgrounds/Vokurkova-et-al.-2018_seasonality_of_vocal_activity_of_a_bird_community_in_an_afrotropical_lowland_rain_forest.pdf) | birds and cypress cicadas played on in rain | change | birds and day insects `weather: Pleasant, Cloudy` |
| R8 | Rain sets the frogs off: rain in the last 24 to 72 hours is the best predictor, an explosive chorus runs 24 to 70 hours | [Ulloa et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6639928) | frogs only from dusk to dawn | add | where there are frogs, the chorus also by day in rain (`weather: Rainy`), at half chance |
| R9 | Frogs are nocturnal; sunset is the main cue for their nightly start | [coastal wetlands, Brazil](https://agris.fao.org/search/es/records/65df09f2b766d82b18ffe70f) | frog chorus dusk to dawn | done | - |
| R10 | Insects, frogs and birds keep to their own bands and hours | [Hunt et al. 2024](https://www.frontiersin.org/journals/ecology-and-evolution/articles/10.3389/fevo.2024.1399455/pdf); [biophony](https://en.wikipedia.org/wiki/Biophony) | layers by group, periods split | done | - |
| R11 | Coasts and mangrove flats crackle with snapping shrimp, louder by day and at low tide | [PMC7470342](https://pmc.ncbi.nlm.nih.gov/articles/PMC7470342); [Lillis and Mooney 2018](https://www2.whoi.edu/site/amooney/wp-content/uploads/sites/31/2018/06/Lillis_Mooney_2018_CR.pdf) | none | add | piece `mudflat-crackle` (Fal) by day where the ecology has mudskippers: hatandros-bight, kotherra-mangroves |
| R12 | Fish choruses at night in estuaries (50 to 1,200 Hz) | PMC7470342 | none | not for us | heard under water, not above it |
| R13 | Night birds over marsh | Skyrim's marsh night birds; dawn chorus page | night birds over marsh at night | done | - |
| R14 | After rain the drips go on | the load order's drip | the drip one-shot in every weather | done | - |

Mapped to the 24 regions (newworld/sources/ecology/regions): every land region takes R1 to R4 and R7; R8 goes to every
region where the ecology has frogs (hist-frog, dragon-frog, death-hopper) or the class is wet; R11 only to the two
regions with mudskippers. The four open-sea regions keep the swell, gulls and their far creatures.

## 3. Alarm calls

| # | How animals really warn | Source | Ours before | Verdict | Built |
|---|---|---|---|---|---|
| A1 | Against a perched or ground predator small birds mob: harsh, broadband, repeated calls, easy to locate, joined by other species | [Magrath et al. 2015](https://ro.uow.edu.au/smhpapers/2748); [Templeton et al. 2005](https://www.washington.edu/news/2005/06/23/chickadees-alarm-calls-carry-information-about-size-threat-of-predator/) | the mobbing voices (wetland, canopy, coast, highland) at the predator | done | - |
| A2 | Against a predator in the air: the "seet", high (8 to 11 kHz), narrow, hard to locate, then freezing | [Magrath et al. 2015](https://ro.uow.edu.au/smhpapers/2748) (fairy-wren aerial call 9.1 kHz); [All About Birds](https://www.allaboutbirds.org/news/?p=22780) | a hackwing overhead got the same mobbing as a crocodile | add | keyword `ANW_AlarmPredatorAir` on the flying predator (hackwing); voice `aerial` (piece `alarm-aerial`, Fal) by day over the land regions; the mobbing voices skip it |
| A3 | Predator-specific calls: vervets' leopard, eagle and snake calls; squirrels "kuk" at ground threats, "moan" at aerial ones, ground bouts about 3 times as many calls in the first minute | [Seyfarth et al. 1980](https://pubmed.ncbi.nlm.nih.gov/7433999/); [McRae 2020](https://www.animalbehaviorandcognition.org/uploads/journals/27/AB_C_2020_Vol7(2)_McRae.pdf) | one call per habitat | change | two kinds, ground (mobbing) and air (seet, then hush), as A2; finer classes would not be told apart by a player |
| A4 | Alarms cascade between species: over 50 species answer a chickadee's alarm; a wave crosses a hillside at over 100 miles an hour; one second of seet froze a nuthatch for half an hour | [Audubon](https://audubon.org/news/a-wave-bird-alarm-calls-can-travel-100-miles-hour); [All About Birds](https://www.allaboutbirds.org/news/?p=22780); [nuthatches, 2020](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6985140/) | one call per predator every 40 s while it stays | done | - |
| A5 | Sudden silence near a predator: the choruses stop around it and resume minutes later; frogs pause together at a sudden disturbance and resume when it is quiet | the sources of A4; frog chorus pauses ([Ryan lab, 2025](https://sites.utexas.edu/the-ryan-lab/files/2025/07/2025IntCompBiol-somje-larter.pdf)) | insects and frogs went on under the alarm | add | `hush`: the frog and insect layers are our copies gated on the global `ANW_AlarmHush` at 0; the alarm's hush effect on the predator holds it for 45 s (papyrus/ANW_AlarmHush.psc: no record condition on the player can see a predator near) |
| A6 | Herons and waders flush with a croak; shorebirds pipe and lift | [Magrath et al. 2015](https://ro.uow.edu.au/smhpapers/2748) | the wetland and coast voices | done | - |
| A7 | Frogs stop and dive, plopping into the water | the frog pauses of A5 | the night voice: a squeak and splashes | done | - |
| A8 | The mobbing comes from where the predator is | A1 (made to be located) | On Hit at the predator, positional (SOMMono06000, 400 to 6,000 units) | done | - |
| A9 | The aerial call is hard to locate | A2 | - | add | the aerial descriptor on SOMStereoRad10000 (spread wide, not a point) |
| A10 | Reach: a mobbing bout is heard 100 m and more | All About Birds | cloak 150 ft (46 m); call reach 6,000 units (85 m) | done | - |
| A11 | At night roosting birds rarely call; the frogs' silence is the night's warning | Seyfarth; Magrath | night voice of frogs, and now the hush | done | - |
| A12 | Dry scrub: goats snort, ground birds give harsh alarms [recall] | general field guides | highland voice | done | - |

## Counts by verdict

| Table | done | change | add | not for us |
|---|---|---|---|---|
| Sound mods (22) | 11 | 5 | 0 | 6 |
| Real soundscapes (14) | 6 | 3 | 4 | 1 |
| Alarm calls (12) | 8 | 1 | 3 | 0 |
| All (48) | 25 | 9 | 7 | 7 |

The row marked [recall] is general natural history, not a fetched page; every other figure is from the linked page or
from the measured records.
