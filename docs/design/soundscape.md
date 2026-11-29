# Soundscape: the new world's natural sound

Each of the 24 regions has a layered natural soundscape that follows its ecology, its climate and the time of day, and
is set to sit under its music. When a predator is near and no fight has started, the animals around it give their
alarm calls, for observant players to hear. Records only, Bethesda's way (decision 0034); the audio is the load order's
own sound records, reused, and our own pieces made with Fal.

## How Skyrim does it (measured)

`python -m tools.newworld.sound study` (newworld/sources/identity/sound_measured.json) and `ArgoniaPlugin alarmstudy`:

- A region's ambience is its REGN sound data: a list of (sound descriptor, the weathers it plays in, a chance) at a
  priority (50 on Skyrim's exterior sets) with Override. Every period of the day sits in one list: each descriptor
  carries its own GetCurrentTime window (AMBrBirdsMarsh1Morning 4.5-8, 2Day 9-21, 3Night 21-5; crickets hour by hour).
  A bed is a chance-1 loop; one-shots take 0.03-0.1. Weather is the entry's flags (the drizzle loop only Cloudy, Rainy).
- Acoustic spaces belong to interiors and reverb areas; sound markers place waves, falls and rivers in the world.
- City music: Skyrim's walled cities are their own worldspaces (ZNAM MUSTownTest); a town inside Tamriel is a region
  laid over its cells with its own sound data (WeatherFalkreath, AudioExtTundraCity, AudioExtForestPineTownRegion).
- Cloaks: a constant ability holds a Cloak effect whose radius is its magnitude in feet; the cloak applies a spell to
  every actor in reach about once a second. Of 50 cloaks in Skyrim and the DLCs, the applied effects carry conditions
  on the actor hit (DLC2Whirlwind: GetRandomPercent), one plays an On Hit sound at the target (the Vampire Lord's
  Night Cloak, DLC1BatsDmg), and one applies a Script effect that is not hostile, flagged NoHitEvent and Painless
  (DLC1FalmerHealerHealCheck).

## Layers

`tools/newworld/soundscape.py design` writes newworld/sources/soundscape/regions.json from the ecology
(newworld/sources/ecology/regions/*.json) and each region's atmosphere class; the rules are in the tool, the output is
generated, never edited. A layer is one bed of newworld/sources/identity/sound_beds.json (the load order's
descriptors, expanded by `sound.py beds`) or one of our pieces (newworld/sources/soundscape/pieces.json), played in
some of the six periods: dawn 05-07, morning 07-11, day 11-16, evening 16-19, dusk 19-21, night 21-05.

| Layer | Rule |
|---|---|
| bed | swamp, marsh and river regions: wind in the reeds; rainforest: the jungle bed by day, the canopy wind at dawn, dusk and night; highland: upland wind; coast and islands: coast wind and the waves; open sea: the swell |
| rain | the drizzle loop in every region, by weather only (Cloudy, Rainy) |
| insects | day cicadas (the cypress cicadas in wet regions), the evening swell, night crickets; fly drone where the ecology has fleshflies, gnats or mosquitoes |
| frogs | the frog chorus dusk to dawn and the night frog bed where the ecology has frogs or the class is wet |
| birds | the dawn chorus, day birds and a flock lifting now and then where the ecology has birds or the class is wet; night birds over marsh; gulls on shores and at sea |
| far | a creature the ecology puts in the region, far off and rare: crocodile bellow, wamasu rumble, hackwing cry, kagouti or spike-ox bellow, bog-dog howl, megalania, alit, whale song, a sea drake surfacing |

`soundscape.py show <region>` prints a region by period. Worked, tulmek-washes (blackwater swamp: marsh-bird,
hist-frog, wamasu, crocodile, gnat-cloud): dawn: reed wind, frog chorus tailing off, the dawn chorus, a crocodile
bellow; morning and day: cicadas, day birds, a flock lifting, gnats over the water; evening: the cicada swell, a last
bellow; dusk: frogs rising, the wamasu far off; night: cypress crickets, frogs, night birds, the wamasu.

`soundscape.py spec` (the atmosphere stage) writes each region's list into atmosphere.json: a descriptor with its own
hours keeps them; one without gets our copy gated to the layer's window (one copy per contiguous window, ids kept in
sound_beds.json `copy_ids`, 0x80C00-0x80FFF); our pieces become descriptors shaped as Skyrim's marsh bird one-shot,
our file in place of its files (0x090200-0x09027F). A city's or town's music region carries its region's list, so the
soundscape goes on inside the footprint.

## Distinct from the region's music

The city and town pieces that play inside a footprint are held to the music's measured floor for distinct (at least
0.2 from every exploring piece of their region, docs/design/music.md "City and town music"), so a footprint always
sounds different from the country around it; the soundscape under both stays the region's.

## Levels, against the music

The music is built to -16 LUFS. Our beds are built to -30 LUFS (14 LU under), one-shots to -22 (6 LU under) at chances
0.005-0.05, far calls to -28 with 6 dB of static attenuation on the descriptor at 0.005-0.01, and alarm calls to -18
(2 LU under the music) so they are heard over the bed. The load order's descriptors keep their authors' levels.

## Alarm calls

Real alarm calling, mapped to our ecology: wetland birds (herons croak and lift off, reed birds tick, a kingfisher
rattles), canopy birds mob a hidden predator with scolding chatter and one loud screech, shore birds pipe and lift, a
goat snorts and small birds tick in dry scrub; at night a frog chorus breaks off with a startled squeak and splashes.
Voices by region class: blackwater swamp, green marsh and river corridor: wetland; rainforest: canopy; highland:
highland; coasts, islands and sea: coast; night (21-05): the night voice over every land region.

Records (tools/ArgoniaPlugin/NewWorldAlarm.cs, ids 0x090380-0x0903FF):

- `ANW_AlarmQuest`, start-game enabled, gives the player `ANW_AlarmCloakAbility` through its player alias (alias spells).
- The ability: one Cloak effect, radius 150 feet, while the player is in our world and out of combat.
- `ANW_AlarmCall`, the spell the cloak applies: per voice two effects, each gated on IsPlayerInRegion over the voice's
  regions, the voice's hours, the target having `ANW_AlarmPredator`, the target out of combat and alive, and no
  cooldown on it. The On Hit effect plays the voice's descriptor at the predator (global `ANW_AlarmCallScript` 0, the
  default); the script effect runs papyrus/ANW_AlarmCall.psc, which plays the voice's sound marker at the predator
  (the global at 1, the fallback if the On Hit sound does not play). A cooldown effect marks the predator for 40
  seconds, so one near the player calls once per 40 seconds, not every second.
- `ANW_AlarmPredator` is on every ecology actor whose kind is a hostile predator or giant (the spec's `predators`).

Run-time cost: one cloak scan a second around the player, as Flame Cloak; nothing levelled, nothing read of the player
but region, hours and combat. A voice whose piece is not made plays the load order's nearest call (a flock taking
flight; the gull at the coast); the night voice has no stand-in.

## Sources and licences

The load order's descriptors are referenced, never copied (decision 0003). Our pieces are ElevenLabs Sound Effects v3
through fal.ai ($0.002 a second; outputs belong to the requester, commercial use allowed), prompts naming real animals
and habitats only; credited in mods/sourcing-register.json (argonia-soundscape). They ship in the soundtrack's pack
(`soundtrack.py build`: sound/fx/argonia/amb/<id>.wav, mono, 44.1 kHz, at each piece's target loudness).
`python3 tools/newworld/fal_pending.py` makes any piece still `pending` from its brief (plan, take, pick).

## Listening

`python3 -m tools.newworld.soundscape_mix render` (through `~/.argonia/bin/heavy`) renders a 50-second preview per
region and period, a rain variant for tulmek-washes, murkwood, nushara-bayou and kotherra-mangroves, and one example
per alarm voice with the call entering at 25 seconds. It works from the same spec the records are built from:
- looping descriptors play throughout;
- one-shots are rolled once a second against their chances, each layer heard at least once;
- our pieces are set to their target loudness, the load order's sounds to their own level less their static
  attenuation;
- the weather is Pleasant, or Rainy for a rain variant.

Each mix is keyed by its entries, their files and our kept takes (`plan` lists the keys), so a changed region alone
renders again. The load order's files come from the game through `ArgoniaPlugin soundfiles` into
~/.argonia/cache/listen; the mixes, the Listen page and the music beside them go to ~/.argonia/listen.

Every mix holds Skyrim's or a mod's own sounds (no region is ours alone), so they are served only by the place
studio at /listen/ (owner-only), never published (decision 0003). The page plays any mix with a piece of the
region's music under it, at the levels it is built to. The music explorer links to it and carries our own sounds.

## In game

The rebuild's atmosphere stage writes the layered spec, the world file stage builds the records, `soundtrack.py build`
and `stack.py stage` put the files in place. The read-back's music section checks the alarm records; the atmosphere
section checks every region's list against the spec.
