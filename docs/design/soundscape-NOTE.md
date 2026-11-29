# Soundscape and place music: design checkpoint (#108 F1, F3, F4; lane note, deleted when soundscape.md lands)

**Skyrim, measured (Skyrim.esm, musicprobe and sound study).** Region ambience is REGN sound data (RDSA): a list of
(SNDR, weather flags, chance) at a priority (50) with Override; each SNDR carries its own GetCurrentTime window
(AMBrBirdsMarsh1Morning 4.5-8, 2Day 9-21, 3Night 21-5; crickets hour by hour), beds are chance-1 loops, one-shots
0.03-0.1. City music: the walled cities are their own worldspaces with ZNAM MUSTownTest; towns inside Tamriel are
regions laid over their cells with their own sound data (WeatherFalkreath, AudioExtTundraCity,
AudioExtForestPineTownRegion). Ours is one world, so: one REGN per city/town, Override at priority 60 (> 50), music
= the place's MUSC, carrying a copy of its region's ambient list, added to every cell its footprint circle touches.

**As built today.** Each region has two beds from the identity sheets (day, night), drawn from Skyrim, Tropical
Skyrim (+Birds) and King of the Murkmire descriptors (tools/newworld/sound.py, sound_beds.json); nothing of ours.

**Layer model.** Per region: bed (wind/water), rain (Rainy/Cloudy flags only), insects, frogs, birds, large
creature (distant), each layer = beds of load-order SNDRs (reuse) or our own generated files, gated to periods
dawn 5-7, morning 7-11, day 11-16, evening 16-19, dusk 19-21, night 21-5 (our time-gated SNDR copies, the existing
copy mechanism generalised), chance sets balance. Worked, tulmek-washes (marsh-bird, hist-frog, wamasu, crocodile,
gnat-cloud, bog-blight): bed reed-wind all day; dawn marsh-birds morning + frog chorus tail; morning/day cicadas +
marsh-birds, gnat drone; evening cicada swell 2Day; dusk frog chorus rises + KotM crickets; night frog-chorus,
marsh crickets, owls (Marsh3Night); large: crocodile bellow day/evening, wamasu rumble under storm weather.

**Alarm calls: records only.** A start-game-enabled quest's PlayerRef alias gives an ability; the ability holds one
Cloak effect per region (condition GetInCurrentLocation(region location), player not in combat), radius ~45 m;
the cloak applies a dummy effect (no script) to actors with keyword ANW_AlarmPredator (added by the ecology builder
to hostile predator/giant kinds), conditions target not in combat, not dead; that effect's OnHit sound is the
region's alarm SNDR (GetRandomPercent < 10 so not every second). Cost: one cloak scan a second, as Flame Cloak.
Voices: wetland (bird flush AMBBirdTreeFlyAwaySD + heron/kingfisher alarms), canopy (scolding mob chatter),
coast (gull/shorebird alarms), highland (goat snort, bird ticks), night (frogs plop and fall silent).

**Music hierarchy.** game = shared palette + four-note call (pieces.json `style`, word for word); region = its
atmosphere class's colour from its exploring pieces; own = the place's brief from its record and culture.
Worked, Helstrom (murkwood, rainforest class: cane flute over plucked strings, dorian): processional massed log
drums and full humming choir, the call as anthem, 64 BPM D dorian, a shadowed passage for its alleys.

**Sources, licences.** Load-order SNDRs (records only, players own the files); Fal outputs ours (fal terms,
commercial use); no third-party recordings. **Fal:** Lyria $0.10/track, ElevenLabs SFX v3 $0.002/s. Plan ~$4
music + ~$5 sound. **Spent so far $0.90: the fal account ran out of credit** after 9 takes (Helstrom, Thorn,
Tsonac, Archon x2; Aroxhu x1). Remaining 13 city/town tracks and all generated sound need a top-up.

**Hard calls (leaning).** 1. Fal out of credit: build all records/tools now, mark unmade pieces `pending` so the
pack still builds, generate on top-up (leaning: owner issue to top up fal now). 2. Town tracks only for the 7
regions that have towns, not all 24 (leaning: 7; a track no town plays is waste). 3. Whether a cloak's OnHit
sound plays reliably per application (leaning: build it, add the owner check; fallback a 10-line generic Papyrus
on the applied effect calling Sound.Play).
