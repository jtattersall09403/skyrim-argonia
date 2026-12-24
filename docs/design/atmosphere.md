# The new world's atmosphere: weather, light and low mist by region

How the new world's air is made: warm, steamy and tropical, different by region and by latitude, with low mist
drifting below eye level over the marsh and swamp water. Research and every measured number:
`docs/research/world/nw-02-walk5-atmosphere.md`. Code: `tools/newworld/atmosphere.py`, `tools/newworld/world/mist.py`,
`tools/ArgoniaPlugin/NewWorldAtmosphere.cs`, `tools/newworld/atmosphere_cs.py` (Community Shaders' height fog).
Sources: `newworld/sources/atmosphere/` and the identity sheets, `newworld/sources/identity/regions.json`.

## The model

- **An identity per region.** Each region's identity sheet (`newworld/sources/identity/regions.json`, the recipe
  `docs/design/identity.md`) sets its light (the day haze's mood colour, brightness, colour strength, night level),
  its sight (visibility as a fraction of Skyrim's fog distances, 0.3 to 1.2) and its weather mix, each cited to the
  region research. Neighbouring regions differ on at least three of six measured things (`identity.py check`).
- **A class per region as its family.** Each region keeps an atmosphere class (`regions.json`: peat swamp, green
  marsh and backwater, river corridor, lowland rainforest, highland, the east, south and west coasts, islands) for
  what the identity does not set: its source weather family, sun colour temperature, dawn and dusk and night hazes,
  ground colour, dawn mist, steam, volumetric share, the low mist and the height fog's strength. A sea region takes
  the class of the coast it washes. The latitude band (north, middle, south; measured from the region's province
  cells) shifts the sun's temperature.
- **A weather set per region, in three looks.** Six kinds: fair, cloudy, mist, rain, storm, steam (the air after
  rain). Each is our own copy of the vanilla weather of the same kind in the Bethesda regional set the class's family
  names (marsh: Hjaalmarch's MA; forest: the Rift's FF; upland: the Reach's RE; coast: CO), the load order's winner,
  coloured from the region kind's palette, with its own four image spaces. The set has four volumetric lightings
  shared by its non-rain kinds. Each set is written in looks A, B and C (records, item 7).
- **Weather only on the research regions.** A city's or town's music region (`ANW_RegionMus_*`, docs/design/music.md)
  carries sound data alone and no weather list, so the cell keeps its research region's weather. Bethesda's way,
  measured on Skyrim.esm (2026-11-30): of its 317 REGN, 53 carry weather; its town audio regions (AudioExtTundraCity,
  AudioExtReachCity, AudioExtSolitudeCity, AudioExtForestFallCity, AudioExtForestPineTownRegion) carry sound data alone.
  The read-back counts REGN per research region, a weather list on each, and no weather on the music regions.
- **One climate.** The worldspace's climate (one per worldspace in the engine) carries the tropical day and the
  default list: the set of a region of the default class and band (`classes.json` `climate`).

## Skyrim's range, measured

Measured over the non-snow `Skyrim*` weathers the load order's regions list (Skyrim.esm, Update.esm and Tropical
Skyrim.esp winners; `atmosphere.extremes`, written to the spec's `limits` at every build). Ours are held inside it.
The table is Skyrim's own; Tropical Skyrim widens some distances:

| measure | Skyrim's least | Skyrim's most | median |
|---|---|---|---|
| day fog far (units) | 15,000 (SkyrimOvercastRain) | 100,000 (SkyrimDA02Weather) | 60,000 |
| night fog far | 10,000 (SkyrimStormRain) | 100,000 | 40,000 |
| noon sunlight luminance (of 255) | 108 | 238 (SkyrimFogVT) | 178 |
| noon ambient luminance | 27 (SkyrimOvercastRainFF) | 238 (SkyrimCloudyVT_A) | 183 |
| night ambient luminance | 3 (SkyrimOvercastRain) | 126 (SkyrimClearVT_A) | 85 |
| noon far fog luminance | 30 | 194 (SkyrimCloudy_A) | 146 |
| image space saturation | 1.4 (SkyrimClear night) | 2.5 | 1.9 |

Our widest: Chixathe Mesa's clear air sees 1.2 of Skyrim's base distances (fair 96,000, cloudy 100,000 held at
Skyrim's most); Murkwood's and Ultherus's 0.3 (cloudy 30,000, mist and rain held at Skyrim's least, 15,000).

## The records

0. **The source is the load order's winner.** Each weather and image space is copied from the winner among
   Skyrim.esm, Update.esm and Tropical Skyrim.esp (`VANILLA`). The copy keeps the winner's cloud textures, timings,
   sounds and precipitation. Every colour is then set as item 1 says. Where the winner names no volumetric lighting
   for an hour, the latest version of the weather that names one gives it. The copies link nothing inside Tropical
   Skyrim, so the world file never masters it.
1. **Colours: one palette per region kind** (`tools/newworld/looks.py`). Every region kind has a palette: its real
   place's sky at dawn, noon, dusk and night (zenith and horizon), its rain sky, its sun's colour temperature, the
   bounce from its ground and leaves, how closed its canopy is and how clean its air is (references in
   `newworld/sources/atmosphere/references.json`). The latitude band moves it: the south is hazier and warmer, the
   north clearer and cooler. Every slot of every hour comes from that one palette (`looks.palette`):
   - sky upper, sky lower, horizon: the hour's zenith and horizon;
   - fog far: the horizon at 0.95 of its level; fog near: the horizon at 0.8 of it;
   - clouds, every layer: the sun over the horizon;
   - sunlight and effect lighting: the sun's black body for the hour, golder at dawn and dusk, the moon at night;
   - ambient: the sky between zenith and horizon, a quarter of the way to the sun;
   - directional ambient: the sides the ambient with a quarter of the bounce, from below (Z+) the bounce, from
     above (Z-) the zenith.
   A weather kind moves the sky toward the kind's rain sky (`OVERCAST`) and lets less sun through (`SUN_THROUGH`).
   Mist and steam become a pale, luminous veil of the horizon's own colour, never grey. Rain light is cool-neutral,
   so wet leaves stay deep green. A night keeps only part of a weather's darkening, so a rain night stays walkable.
   Night ambient is at least Skyrim's own median (85). The region's identity sets the light's brightness by day and
   its night level. Every luminance is held inside Skyrim's range for its slot and hour.
2. **Fog distances.** Start from Skyrim's base weathers of the same kind (`reference_fog`: Clear, Cloudy, Fog,
   OvercastRain, StormRain), multiply by the region's visibility, and hold inside Skyrim's range. Day near is 0.
   Steam's day far is the mist's times `steam_scale`. Fair weather keeps the long fog, so the sky stays in view; the
   low mist is the height fog's job (below).
3. **The dawn mist.** Fair and cloudy weathers get a dense night slot (near 0, far `night_mist.far`, power 0.4, max
   `night_mist.max`). The climate's sunrise window (05:00 to 11:00) lerps it to the day slot: thick at dawn, gone
   before noon. The sunset window (16:30 to 20:30, centred on the tropical sunset at about 18:30) brings it back.
4. **Image spaces: the look's grade.** Each copy takes the look's saturation, contrast, brightness, bloom scale and
   threshold and sun scale (`looks.grade`), with saturation and contrast eased in overcast and at night. Each value
   is held inside the range of the winners' own regional grades. The tint is the hour's sun over the horizon.
5. **Volumetric lighting.** Copy the class family's fair weather's volumetric lighting per hour. Set its custom
   colour to the default look's far fog, and its colour share and density from the class (`voli`). Every look
   shares the four.
6. **Region lists.** Each region lists its own six weathers in the default look (A), with its identity's chances
   (each at least 1, summing to 100). The list carries the Override flag and priority 50, as Bethesda's regional
   sets carry them (50 to 55), so the region's list replaces the climate's.
7. **Three looks and the Argonia Light power.** Every region's set is written three times, as three readings of
   Black Marsh: A Natural (the default), B Sombre (lower, closer, deeper warm shade) and C Luminous (brighter,
   softer, lifted shade, glowing haze). They differ only in `looks.LOOKS`: the levels, the warmth, the closeness and
   the grade. The lesser power "Argonia Light" (given at the start, like Argonia Travel) holds three form lists of
   the looks' weathers in one order (`ANW_LightLookA`, `B`, `C`). Its script, `papyrus/ANW_LightEffect.psc`, finds
   the current weather in a list and forces the next look's weather at the same index. B and C hold until the
   next cast; back on A, the region's own weathers run again. A notification names the look.
8. **Form ids are fixed** (`atmosphere.py`). A region's set is its identity `slot`; a slot is never renumbered,
   and a new region takes the next one. Look A: image spaces 0x80800 + slot x 24 + kind x 4 + hour, volumetric
   0x80A40 + slot x 4 + hour, weathers 0x80B00 + slot x 8 + kind (`REGION_BASE`). Look B: image spaces 0x80000 +,
   weathers 0x80240 +; look C: 0x80300 +, 0x80540 + (`LOOK_BASE`, the same formulas). The climate is 0x80600. The
   power's lists, effect, spell and giving quest are 0x80610 to 0x8061A (`LIGHT_IDS`). A weather's console id is
   the new world file's load index followed by its id (`fw <index>080BXX`).

## The low mist

Skyrim's own way (Morthal's): always-on `FXMistLow01` statics, no script.

- A jittered 25 m lattice; a site is kept with the chance density x 3.53 / 16, where 3.53 is Hjaalmarch's mist refs
  a hectare over its marsh water and the density is the region class's (`classes.json` `mist.density`, a multiple
  of Hjaalmarch's) times the site's weight, raised over still water and its 20 m banks to the water kind's floor
  (blackwater swamp 2.0, green marsh 1.8, pond 1.2; banks 0.8 of it), so those waters carry their mist in any region.
- Weights: still water and marsh or swamp habitats 1; banks of still water 0.8; mangrove 0.7, Hist grove 0.5,
  hummock 0.45; flowing water 0.25; the sea, bays and lakes 0, nor within three samples of a sea cell's water. A
  cell's water names its region's variant (`sea@topal-bay`, `pond@blackwood`): the stage and its read-back take the
  kind before the `@`, so every region's sea is the sea.
- Opacity: the class's full-opacity share (`mist.full_vis`, at least Hjaalmarch's 43 %) of `FXMistLow01Long` and
  `FXMistLow01` (57 : 43), the rest `FXMistLow01LongHalfVis` and `FXMistLow01HalfVis` (59 : 41).
- Height: centre 0.9 to 1.4 m over the water or the ground under the ref (bilinear on the heightmap, as the game
  reads its LAND); below eye level; scale from the class; random yaw.
- At most 8 in a cell, and never more than the placer's 162 refs a cell leave after the cell's flora refs
  (`refs/flora`), so `world/mist.py` runs after the placer.

## The pipeline (stages of tools/newworld/rebuild.sh; the skill world-build)

`cells` (`world/cells.py`: water and regions) -> `mist` (`world/mist.py`: refs/mist, after the placer) ->
`atmosphere` (`atmosphere.py spec` reads the vanilla records through `ArgoniaPlugin atmos study`, writes
`atmosphere.json`; it waits on the database alone) -> `height-fog` (`atmosphere_cs.py write`: the height fog's files
into the `cs-height-fog` row; then `stack.py stage`) -> `esm` (`NewWorldAtmosphere.Build` makes every record from
`atmosphere.json`; the regions take their lists) -> `readback`. The database's `atmosphere_class` and
`region_atmosphere` come from the `db` stage (`build_db`, `atmosphere.load`).

## Proof off game

- `python -m tools.newworld.atmosphere check --plugin <dir>`: every record at its id with every field and every
  hour's image space and volumetric lighting link as the spec; every region's list, with the Override flag and
  priority at least 50; the climate's list, chances and four sun times; every two neighbouring regions distinct
  by colour as much as Bethesda's two closest regions (`measured.json`, from `atmosphere study`; adjacency from
  `newworld/sources/identity/adjacency.json`), or by a quarter in fair day fog distance, or by 20 points of weather
  mix (`neighbours_alike`); warm: noon sun at most 6,000 K with warmth at least +0.05. The family
  (`family_failures`, also run by `atmosphere.py spec`, which refuses to write a spec outside it), over every look,
  kind and hour: every weather and image space copies the load order's winner; every sky, fog, ambient and sun slot
  is set (none left as the source's, which split sky from light); the far fog is the horizon's hue and the near fog
  the far fog's; the ambient stays on the sky's hue; no green ambient past `GREEN_MAX`; no yellow far fog past
  `SMOG_MAX` by day or night (dawn and dusk are gold by right); the grade inside the winners' range.
- `python -m tools.newworld.identity check` and `table`: the identity sheets whole and the neighbour contrast table.
- `python -m tools.newworld.looks swatch --out <dir>`: one sheet per region kind (`looks-<kind>.png`), a row per look,
  a cell per hour and weather: the sky with sun and cloud, the land into the fog, a grey ball, and leaf, water,
  Argonian skin and thatch lit by that cell's light; the reference photograph's five colours and source below.
- `python -m tools.newworld.atmosphere swatch`: per region set, the fair weather's sky, horizon, fog near and far, ambient
  and sun at dawn, noon, dusk and night, beside Skyrim's base weathers and Tropical Skyrim's.
- `ArgoniaPlugin atmos sample <dir> <Data> <out.esm>` writes only the atmosphere's records through the writer's own
  `Build`, for a proof without the world.
- `tools/newworld/verify.py`: the same atmosphere rows on the built world, and the mist rows (at least 1.4 x
  Hjaalmarch's density over blackwater swamp and green marsh water, graded by class, opacity, every centre 0.5 to
  2.0 m over its surface, budget, none at sea).

## Community Shaders: the low height fog (NewWorld profile only)

Over the placed mist, Community Shaders' Exponential Height Fog draws a low, warm fog layer per weather, with light
shafts in it. Code: `tools/newworld/atmosphere_cs.py`. Everything below is laid in the NewWorld profile only; the
other profile keeps the community-shaders row's files.

1. **The add-on.** The `cs-height-fog` row (`mods/dependencies.json`, `profile: newworld`) is the feature's release
   asset built with the Community Shaders the stack lays (v1.9.1; its DLL requires the feature at 1-3-2, which this
   asset is). `pick: ["Shaders"]` lays its feature ini and shaders. Its light shader includes one file that only the
   Skylighting feature's asset ships, so the row `cs-skylighting-include` lays that file and nothing else of it:
   Skylighting itself has no feature ini here and is off. When Community Shaders moves, both rows move to the same
   release's assets (world-build, [changes.md](../../.claude/skills/world-build/changes.md), A shader mod).
2. **The two global overrides** sit at the community-shaders row's paths
   (`SKSE/Plugins/CommunityShaders/Overrides/Argonia_ExponentialHeightFog.json`, `..._VolumetricLighting.json`), so in
   the NewWorld profile the newworld row's copies win:
   - height fog on, replacing the vanilla fog (`disableVanillaFog`); no sky cubemap and no added colour;
   - a weather with no file of ours (another worldspace's weathers) has no vanilla fog in this profile, only these
     global values (`atmosphere_cs.global_fog`). The feature cannot draw a plain distance fog: as the falloff goes to
     0 the sky ray's integral grows without bound and the whole sky fogs. So the global fog is vanilla SkyrimClear's
     visibility (90 % at 80,000 units: density 0.0599) along a floor at sea level (height 0), with falloff 0.75, the
     least (in steps of 0.05) that leaves 0.8 of the sky at 15 degrees. It thins upward (half every 1,333 units):
     ground high above sea level in another worldspace gets little fog. The world map draws with Skyrim's one map
     weather (WorldMapWeather, Skyrim.esm 0A6858), whose camera sits far above any floor, so it has its own file
     (`0xA6858~Skyrim.esm.json`, `atmosphere_cs.map_settings`): a near-level thin green haze (0.52, 0.64, 0.46; Original Fog Color Amount 0, so it never whitens) that leaves
     0.85 of the ground seen at the highest camera (owner, #131: the map too hazy, its haze very white). The map's
     light and grade are overrides of the weather's day colours and image space (`newworld/sources/map/map_look.json`,
     `MapLook.cs`);
   - volumetric lighting on outdoors (`ExteriorEnabled`, medium quality). Community Shaders sets the engine's
     `bEnableVolumetricLighting` from it every time the player goes outdoors, so this switch is what lets our
     weathers' volumetric lighting records draw;
   - indoors the height fog is off: `SKSE/Plugins/CommunityShaders/SceneSettings/InteriorOnly/Argonia_ExponentialHeightFog.json`
     is `{"_feature": "ExponentialHeightFog", "enabled": 0}` (one setting a file). Community Shaders applies it on
     entering a cell whose sky mode is not full and restores the outdoor value on leaving; with `enabled` 0 the
     shaders take their vanilla fog branch, so each interior keeps its own cell fog.
3. **One file per weather of ours**, `SKSE/Plugins/CommunityShaders/Weathers/0x<local form id>~ArgoniaNewWorld.esm.json`
   (Community Shaders keys a weather by its local form id, hex upper case, and the plugin that defines it), holding
   `{"featureSettings": {"ExponentialHeightFog": {"__enabled": true, ...}}}` with the names the feature registers:
   - **What the fog can draw.** The feature's fog has no top. Its density is `Fog Density` at and below `Fog
     Height` and halves every 1000 / falloff units above it, at every hour. A camera at or below the floor sees the
     sky at elevation e through 2^(-density / (falloff sin e)) of fog. Its thinnest layer (falloff 2.0) halves
     every 500 units, about seven metres, so a camera at the floor stands inside it. The feature therefore cannot
     draw mist that stops below the eye. It draws the air's haze, which softens the distance and is denser in the
     hollows and over the water. The low drifting cloud below eye level is the placed mist (above).
   - **Fog Density**: `looks.fog_density`, a share of the cap that leaves 0.95 of the sky straight up and 0.82 at 15
     degrees from the floor (0.148). The share is set by the weather kind (fair 0.3, cloudy 0.4, mist 1.0, steam 0.9,
     rain and storm 0.6), the region kind (blackwater swamp and green marsh 1.0 down to highland and islands 0.4) and
     the look (A 0.9, B 1.0, C 0.8). Mist and steam thicken the air near the ground; they never paint the sky;
   - **Fog Height**: the region's floor. A weather is the only scope the feature reads (no cell, region or water
     height), and our weathers are per region. The floor is the region's low wet ground (the 75th percentile of the
     surface over its still and flowing water and marsh habitats, water at 0), lowered to the lowest wet ground
     within reach of every built place in the region (its radius and 150 m of ways in). It is then set to that wet
     ground + eye height (120) - 500, rounded down to 10 units. So over the wettest ground of the region, at every
     built place and its ways in, the fog at eye height is at most half its floor density, and thinner up any slope;
   - **Fog Height Falloff** 2.0, the feature's maximum;
   - **Directional Inscattering Multiplier**: the sun scattered forward in the fog (anisotropy 0.6, global): fair and
     steam 1.0, cloudy 0.8, mist 0.4, rain and storm 0.2;
   - **volumetricFogEnabled** in the sunlit kinds (fair, cloudy, steam), out to 20,000 units: the fog is lit and
     shadowed, so the sun falls through canopy gaps in shafts; **Volumetric Albedo** in every weather, the weather's
     day fog near colour scaled to a top channel of 1 (a key a weather lacks blends to the global value, white,
     through a transition);
   - **the veil guard**, also global but stated in each file: `disableVanillaFog` true, **Original Fog Color Amount**
     1 (the fog's colour is the weather's own fog colour at the hour), the added colour's and the cubemap tint's
     alphas 0. With the vanilla fog kept, Community Shaders' composite paints every sky pixel with the weather's far
     fog colour at its fog maximum: a flat veil with no clouds.
   The feature has no time of day: a weather's values hold at every hour; the dawn mist of the records' night fog
   slot shows in the fog's colour only.
4. **Generated, then staged.** `python -m tools.newworld.atmosphere_cs write` writes the row's `files` (the two
   overrides, the interior switch and one file per weather of every look, 432) into the manifest from `atmosphere.json` and the terrain; `stack.py stage`
   lays them like any row's files (a changed file re-stages the row alone).

Pipeline place: after `atmosphere.py spec` and the terrain, before `stack.py stage` and the deploy.

Proof (`python -m tools.newworld.atmosphere_cs check`, and the "height fog" rows of `tools/newworld/verify.py`), judged
against the built ESM read back (each `ANW_W_` weather's editor id and local form id): one file per weather of the
ESM at its form id, naming that weather, parsed back, each value inside the range the feature registers; every
block enabled; the veil guard and the albedo in every file; the interior switch; the sky through the fog from the floor (the shader's integral): at least 0.95 of the sky's own
colour at the zenith and 0.8 at 15 degrees in every weather of every look; the fog's half-density height at or under
eye height over every built place's wet ground (`fog_failures`, which also stops `atmosphere_cs write`); the peat swamp and green
marsh thicker than the highland, coasts and islands; mist and steam thicker than fair and cloudy; the manifest's
files equal the generator's; the add-on and the files laid in NewWorld by the row and in Argonia not at all; every
file of the row laid with the generated bytes (the profile record's sha256 and the staged file's); the two
overrides from this row in NewWorld and from community-shaders in Argonia; the staged add-on's version 1-3-2. In
game, `Documents\My Games\Skyrim Special Edition\SKSE\CommunityShaders.log` carries "Finished loading per-weather
settings. Total weathers: 144" when the game read the files, and no line "Shader compilation failed" (the start check
reads it).

If the sky looks veiled in game, the one switch is the Community Shaders menu's Exponential Height Fog, "Enable
Exponential Height Fog": off, the weathers' own fog returns as built.
