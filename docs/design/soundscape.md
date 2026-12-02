# Soundscape: the new world's natural sound

Each of the 24 regions has a layered natural soundscape that follows its ecology, its climate and the time of day, and
is set to sit under its music. When a predator is near and no fight has started, the animals around it give their
alarm calls, and the frogs and insects near it fall quiet, for observant players to hear. Records first, Bethesda's way
(decision 0034); the audio is the load order's own sound records, reused, and our own pieces made with Fal. The research
behind it, item by item against the best sound mods, real wetland soundscapes and real alarm calling, is
docs/research/soundscape/FINDINGS.md.

## How Skyrim does it (measured)

`python -m tools.newworld.sound study` (newworld/sources/identity/sound_measured.json), `ArgoniaPlugin alarmstudy` and
the descriptors and output models of Skyrim.esm, King of the Murkmire and Tropical Skyrim read record by record:

- A region's ambience is its REGN sound data: a list of (sound descriptor, the weathers it plays in, a chance) at a
  priority (50 on Skyrim's exterior sets) with Override. Every period of the day sits in one list: each descriptor
  carries its own GetCurrentTime window (171 of the 231 region descriptors). A bed is a chance-1 loop; one-shots take
  0.01-0.1. Weather is the entry's flags (the cicada beds Pleasant and Cloudy only; the drizzle Cloudy and Rainy).
- Beds are 2D stereo (SOMStereo, no distance). Near animal one-shots are positional mono (marsh birds SOMMono02000: full
  to 150 units, silent at 2,000; a flock lifting SOMMono06000). A distant animal call has its own far model
  (SOMMono08000WolfHowlDistant: full to 1,000 units, fading to 8,000).
- One-shots vary: volume variance 6-16 dB (marsh birds 9-16, gusts 10), pitch variance 3-10 % (flock 3, gusts 5,
  waves 10), several files a descriptor (marsh day birds 4).
- An ambient descriptor can be gated on a global (AMBrCivilWarCatapultsDistant: GetGlobalValue).
- Acoustic spaces belong to interiors; sound markers place waves, falls and rivers in the world.
- City music: a town inside Tamriel is a region laid over its cells with its own sound data.
- Cloaks: a constant ability holds a Cloak effect whose radius is its magnitude in feet; the cloak applies a spell to
  every actor in reach about once a second, whose effects carry conditions on the actor hit and may play an On Hit sound
  at it (the Vampire Lord's Night Cloak) or run a script effect that is not hostile (DLC1FalmerHealerHealCheck).

## Layers

`tools/newworld/soundscape.py design` writes newworld/sources/soundscape/regions.json from the ecology
(newworld/sources/ecology/regions/*.json) and each region's atmosphere class; the rules are in the tool, the output is
generated, never edited. A layer is one bed of newworld/sources/identity/sound_beds.json (the load order's
descriptors) or one of our pieces (newworld/sources/soundscape/pieces.json), played in some of the six periods: dawn
05-07, morning 07-11, day 11-16, evening 16-19, dusk 19-21, night 21-05. A layer may also carry:

- `retime`: its descriptors take the layer's window in place of their own, so the periods designed are the periods heard;
- `weather`: its weathers narrowed (`Pleasant, Cloudy` for what falls quiet in rain, `Rainy` for what rain sets off);
- `chance_scale`: its chances scaled (a thinner chorus);
- `take`: only the bed's first descriptors (a smaller set where a region's list would pass 64 entries);
- `hush`: it falls quiet near a predator (see "Alarm calls").

| Layer | Rule |
|---|---|
| bed | swamp, marsh and river regions: wind in the reeds; rainforest: the jungle bed by day, the canopy wind at dawn, dusk and night; highland: upland wind; coast and islands: coast wind and the waves; open sea: the swell |
| rain | the drizzle loop in every region, by weather only (Cloudy, Rainy) |
| insects | the cicadas open the dawn at twilight, before the birds; day cicadas (the cypress cicadas in wet regions) in the morning and the heat of the day, quiet in rain; the evening swell; night crickets; fly drone where the ecology has fleshflies, gnats or mosquitoes. All hushed by an alarm |
| frogs | where the ecology has frogs or the class is wet: the chorus from dusk to dawn and the night frog bed; by day in rain a smaller chorus at half chance (rain sets a chorus off). All hushed by an alarm |
| birds | the dawn chorus at full chance at dawn, half in the morning, and a weaker dusk chorus (0.4); day birds full in the morning and evening and 0.4 in the midday lull; a flock lifting now and then; all quiet in rain; night birds over marsh; gulls on shores and at sea |
| shore | the snapping shrimp and mudskippers of the mud flats by day, where the ecology has mudskippers (hatandros-bight, kotherra-mangroves) |
| far | a creature the ecology puts in the region, far off and rare: crocodile bellow, wamasu rumble, hackwing cry, kagouti or spike-ox bellow, bog-dog howl, megalania, alit, whale song, a sea drake surfacing |

`soundscape.py show <region>` prints a region by period. Worked, tulmek-washes (blackwater swamp: marsh-bird,
hist-frog, wamasu, crocodile, gnat-cloud): dawn: reed wind, the cicadas starting, the frog chorus tailing off, the dawn
chorus at its height, a crocodile bellow; morning: cicadas, the dawn chorus thinning, day birds, a flock lifting; day:
cicadas, gnats, a few birds in the lull; evening: the cicada swell, day birds again, a last bellow; dusk: the swell
ending, frogs rising, a short dusk chorus, the wamasu far off; night: cypress crickets, frogs, night birds, the wamasu.
In rain the birds and day cicadas stop and the frogs call by day.

`soundscape.py spec` (the atmosphere stage) writes each region's list into atmosphere.json. A descriptor that keeps its
own hours is listed as it is; any other is our copy (sound_beds.json `copy_ids`, 0x80C00-0x80FFF, never renumbered),
either with the layer's window or with its own hours and the hush gate. Our pieces become descriptors shaped as
Skyrim's marsh bird one-shot, our file in place of its files, with their own pitch and volume variance and, for far
calls, the distant output model (0x090200-0x09027F). A region's list stays within 64 entries. A city's or town's music
region carries its region's list, so the soundscape goes on inside the footprint.

## Distinct from the region's music

The city and town pieces that play inside a footprint are held to the music's measured floor for distinct (at least
0.2 from every exploring piece of their region, docs/design/music.md "City and town music"), so a footprint always
sounds different from the country around it; the soundscape under both stays the region's.

## Levels, against the music

Every background sits under its music by Skyrim's own gap for its kind of land, measured by
`python3 -m tools.newworld.music.gap skyrim` (newworld/sources/music/skyrim_gap.json) on Skyrim's regions in fair
weather at 13:00, with each region's exploring music and the engine's sound categories (music -10.0 dB, region sound
-1.8 dB; music.md "Loudness"):

| Kind (Skyrim's region) | Music heard | Bed (loops together) | Bed gap | Loudest call's gap |
|---|---|---|---|---|
| marsh (WeatherTundraMarsh) | -31.7 | -43.3 | 11.6 | 5.8 |
| pine forest (WeatherPineForest) | -31.7 | -50.3 | 18.6 | 6.7 |
| autumn forest (WeatherFallForest) | -31.7 | -51.9 | 20.2 | 8.0 |
| tundra (WeatherTundra) | -31.7 | -46.0 | 14.3 | -0.3 |
| coast (WeatherCoast, inland of the waves) | -31.7 | -44.6 | 12.9 | 9.8 |
| coast, on the beach beside a wave marker | -31.7 | -34.3 | 2.6 | |
| mountain (WeatherMountains) | -31.7 | -45.6 | 13.9 | 2.6 |
| town (AudioExtTundraCity, town music) | -34.5 | -46.0 | 11.5 | -0.2 |

Our classes take a kind: blackwater swamp, green marsh, river corridor and rainforest the marsh (a jungle is the
nearest wet and living land Skyrim has), the coasts and islands the coast, the highland the mountain; a city's or a
town's mix the town. The rule, a check of the music tools (`python3 -m tools.newworld.music.gap check`): every mix's
bed gap is at least Skyrim's for its kind less 2 LU, and its loudest call's gap at least Skyrim's less 2 LU (a fight's
calls are left to the fight). The levels are set at the cause, as Bethesda sets them: a load order's descriptor we play
quieter is our copy of it with static attenuation added (`newworld/sources/soundscape/levels.json`), and our pieces
carry their own static attenuation (pieces.json `attenuation_db`). `python3 -m tools.newworld.music.gap solve` finds
the least change that brings every mix inside the rule: while a mix fails, its loudest failing layer is set 0.5 dB
quieter everywhere it plays, Skyrim's own wind bed of the kind last.

Our beds are built to -30 LUFS, near one-shots to -22 and far calls to -28, alarm calls to -18 so they are heard over
the bed; their static attenuation then sets where they sit. Our one-shots carry 3-6 dB of volume variance and 4-6 % of
pitch variance.

## Shore waves

Skyrim plays the sea's waves from sound markers on the shore, never from a region (`ArgoniaPlugin wavestudy`): 74
`AMBWaterCoastWavesLP` markers along Tamriel's sea coasts, on the water's surface at the waterline, a median 6,065
units (87 m) apart, on SOMStereoRad04000 (full to 150 units, silent at 4,000 units, 57 m); and 33
`AMBWaterCoastWavesDistantLP` markers a median 12,537 units apart, on SOMMono10000LinearCoastWaves (quiet at the
marker, loudest half way out, silent at 12,383 units, 177 m): the far sea heard from up the beach. Ours are placed the
same way by `tools/newworld/world/shore_sound.py` (run by the rebuild's `mist` stage): on every waterline sample
beside sea water (ocean, shallow coast, bay) of the fixed base, one marker of each kind to a square of its spacing.
The coast and island regions and the open sea carry the coast's wind as their bed, as Skyrim's WeatherCoast does.

## Alarm calls

Real alarm calling, mapped to our ecology. A predator on the ground or perched is mobbed: harsh, broadband, repeated
calls that point at it. Wetland birds: herons croak and lift off, reed birds tick, a kingfisher rattles; canopy birds
scold a hidden predator with one loud screech; shore birds pipe and lift; a goat snorts and small birds tick in dry
scrub; at night a frog chorus breaks off with a startled squeak and splashes. A predator in the air (the hackwing) gets
the thin high "seet" instead, hard to place. Either way the frogs and insects near it go quiet.

Voices: blackwater swamp, green marsh and river corridor: wetland; rainforest: canopy; highland: highland; coasts,
islands and sea: coast; night (21-05): the night voice over every land region; aerial: by day over every land region.

Records (tools/ArgoniaPlugin/NewWorldAlarm.cs, ids 0x090380-0x0903FF):

- `ANW_AlarmQuest`, start-game enabled, gives the player `ANW_AlarmCloakAbility` through its player alias.
- The ability: one Cloak effect, radius 150 feet, while the player is in our world and out of combat.
- `ANW_AlarmCall`, the spell the cloak applies: per voice two effects, each gated on IsPlayerInRegion over the voice's
  regions, the voice's hours, the target having `ANW_AlarmPredator`, the target out of combat and alive, no cooldown on
  it, and for a day voice whether the target has `ANW_AlarmPredatorAir` (the aerial voice only for one, the mobbing
  voices never). The On Hit effect plays the voice's descriptor at the predator (global `ANW_AlarmCallScript` 0, the
  default); the script effect runs papyrus/ANW_AlarmCall.psc to play it (the global at 1, the fallback). The mobbing
  descriptors are positional (SOMMono06000, heard to 6,000 units); the aerial one is spread wide (SOMStereoRad10000).
  A cooldown effect marks the predator for 40 seconds, so one near the player calls once per 40 seconds.
- The hush: `ANW_AlarmHushEffect` in the same spell, on the same predator, lasts 45 seconds and runs the generic
  papyrus/ANW_GlobalForDuration.psc, which raises the global `ANW_AlarmHush` by one at its start and lowers it at its
  end. Every frog and insect layer is our copy with the condition `ANW_AlarmHush` = 0, Skyrim's own way of gating an
  ambient sound on a global. The hushed loops are set to the slow envelope, so they fade out when the gate shuts and
  fade back in when it opens; the hushed one-shots stop being drawn and come back one by one at their chances, so the
  chorus returns gradually. No record can raise a global, and no condition on the player can see a predator near, so
  this one effect is a script; without the compiled script the calls still play and nothing hushes.
- `ANW_AlarmPredator` is on every ecology actor whose kind is a hostile predator or giant (the spec's `predators`);
  `ANW_AlarmPredatorAir` also on those that hunt from the air (`air_predators`: the hackwing).

Run-time cost: one cloak scan a second around the player, as Flame Cloak; nothing levelled, nothing read of the player
but region, hours and combat. A voice whose piece is not made plays the load order's nearest call (a flock taking
flight; the gull at the coast); the night and aerial voices have no stand-in.

## What the research changed

Set against Bethesda's records, the sound mods and the natural history (docs/research/soundscape/FINDINGS.md: 48 rows,
25 already done, 9 changed, 7 added, 7 not for us):

- the periods are heard as designed (retimed copies): the cicadas open the dawn, the dawn chorus peaks at dawn and
  thins through the morning, a midday lull in the birds, a weaker dusk chorus;
- rain silences the birds and day cicadas and sets the frogs calling by day;
- far calls sound far (Bethesda's distant output model), and our one-shots vary in pitch and level;
- a predator in the air gets the seet, not the mobbing, and every alarm hushes the frogs and insects near it;
- the mangrove and coastal mud flats crackle with snapping shrimp.

## Sources and licences

The load order's descriptors are referenced, never copied (decision 0003). Our pieces are ElevenLabs Sound Effects v3
through fal.ai ($0.002 a second; outputs belong to the requester, commercial use allowed), prompts naming real animals
and habitats only; credited in mods/sourcing-register.json (argonia-soundscape). They ship in the soundtrack's pack
(`soundtrack.py build`: sound/fx/argonia/amb/<id>.wav, mono, 44.1 kHz, at each piece's target loudness).
`python3 tools/newworld/fal_pending.py` makes any piece still `pending` from its brief (plan, take, pick).

## Listening

`python3 -m tools.newworld.soundscape_mix render` (through `~/.argonia/bin/heavy`) renders a 50-second preview per
region and period, a rain variant for tulmek-washes, murkwood, nushara-bayou and kotherra-mangroves, and one example
per alarm voice with the call entering at 25 seconds and the hushed layers fading out over 4 seconds after it. It works
from the same layers the records are built from:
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

The rebuild's atmosphere stage writes the layered spec, the world file stage builds the records, the Papyrus compile
builds ANW_GlobalForDuration and ANW_AlarmCall, and `soundtrack.py build` and `stack.py stage` put the files in place.
The read-back's music section checks the alarm records (the air predators, the hush effect and the hushed copies); the
atmosphere section checks every region's list against the spec. `ArgoniaPlugin atmos sample <plugin dir> <Data>
<dir>/ArgoniaNewWorld.esm` builds the atmosphere and alarm records alone, off the game, without the world (about 650 MB,
11 seconds), and `tools/newworld/soundscape_readback.py <esm> <atmosphere.json>` reads them back against the spec.

A cell plays a soundscape only when its region list names a region with sound data. Every cell inside a worldspace's
border does: the mainland's by the region map, an isle's by the isle's copies of its mainland cell's regions, the cells
that moved to the isle and the scenery copies of mainland cells round it alike (`NewWorldWorldspaces.IsleRegions`).
The read-back's music section fails on any cell inside a border with none. The region's sounds play by the current
weather's kind, and a scripted move sets no weather of the region it lands in, so every scripted arrival makes one
active (`Weather.FindWeather(0).SetActive(False, False)`): a new game's start (music.md, "In game") and each jump of
the Argonia Travel power (`ANW_TravelPage`, after `Debug.CenterOnCell`). Skyrim's own scripted travel goes through
`Game.FastTravel` (CarriageSystemScript), the engine's fast travel, which updates the weather itself.
`tools/tests/test_newworld_music.py` fails on a scripted arrival without the step.
