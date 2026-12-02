# The new world's light: what you asked for, why it missed, and three looks to compare (#118, items 53 and 24)

On 2 December you said the light feels harsh and alien, and that the sky and the light often seem not to belong
together. You also said Tropical Skyrim's light is a cheerful beach-holiday look, while ours should be Black Marsh:
humid, heavy and ancient, sometimes sombre, drawn from real places such as Borneo and southern India, and different
from region to region. This document records everything you have said about light, sky, fog and colour; why each
earlier attempt missed; how the look is made now; and the three looks you can switch between in the game. The recipe
is `docs/design/atmosphere.md`. The code is `tools/newworld/looks.py` (the palettes) and `tools/newworld/atmosphere.py`
(the records).

## 1. What you have said, by date

| date, where | your words | what you disliked | what you wanted |
|---|---|---|---|
| 2 Nov, #37 | "Weird lighting and can't see the sky. Overdone fog? Too much of the bad kind (blocking the sky, making the light weird), not enough of the good kind (cool low lying below eye level drifting volumetric misty clouds)" | fog hiding the sky | a visible sky; low mist below eye level |
| 3 Nov, #37 | the sky hidden by a flat grey fog with a yellow-olive cast | flat grey fog, olive cast | |
| 4 Nov, #41 | "Keep tropical for now, I will see how it feels when I walk it"; "the fog in the sky is a horrible yellow. I don't want that smoggy yellow ever" | yellow smog | to judge on a walk |
| 5 Nov, #43 | "A keep tropical… They look nice"; the "yellow smoggy fog on the hillside in the rain" | yellow fog in rain | |
| 10 Nov, walk 5 | "the light and atmosphere feels too 'cold' and grey. I want our province to feel like a warm atmospheric steamy tropical region, like somewhere in Borneo or southern India mostly", varying by region and by latitude, with more low volumetric mist | cold and grey (this was Tropical Skyrim's light) | warm, steamy, regional, by latitude; low mist |
| 24 Nov, #94 | the light may look different off the game | | |
| 2 Dec, #118 item 53 | the light is harsh and alien; the sky and the light do not match | harsh, alien, mismatched | sky and light that agree |
| 2 Dec, in session | Tropical Skyrim "is much more like a kind of cheerful beachy rainforest tropical holiday vibe. We are going for Black Marsh… research on real world places… Borneo and southern India… there is variety of regions and climate and ecology and water, it's not all literally black and marshy everywhere!" | the beach-holiday look; returning to an earlier look you had already overruled | Black Marsh's mood, from real places, varied by region |

You have said nothing yet about night, rain colour (beyond no yellow) or saturation. Those are set below from the
real places, and you can judge them with the three looks.

## 2. Why each attempt missed

- **Early November, Tropical Skyrim's light kept.** It was the right call to try. On the walk of 10 November you found
  it cold and grey, and on 2 December you named why: it is a cheerful beach light, not Black Marsh.
- **10 to 12 November, our own regional colours.** That work repainted the fog and the ambient light in each region's
  "mood" colour: tan and olive haze, and a green fill. It left the sky as the source's, so sky and light no longer
  agreed. It also copied Skyrim's northern colour grade instead of the record that wins in the game. Measured at
  noon, averaged over the regions:

  | what | that work | Tropical Skyrim | Skyrim |
  |---|---|---|---|
  | ambient light's green lean, fair weather | +0.13 (Althii (194,226,198), mint) | +0.05 | +0.06 |
  | far fog under a clear blue sky (Althii) | sage (184,200,171) | blue (51,134,225) | |
  | near fog against far fog (brightness) | 90 against 162: dark olive close to you | one hue | one hue |
  | grade: saturation, contrast, brightness | 2.0, 1.45, 1.22 | 1.53, 1.35, 1.10 | 2.07, 1.45, 1.22 |
  | grade: bloom, sun strength | 2.99, 1.62 | 2.09, 1.36 | 2.99, 1.62 |

  "Alien" was the green ambient light: people and stone lit mint from every side. "Sky and light do not match" was
  the sage or tan haze under a blue sky. "Harsh" was Skyrim's northern grade. The research behind that work also
  described peat haze as "amber to olive". Humid haze is in fact near-white; it looks warm only where the sun lights it.
- **2 December, a return to Tropical Skyrim's light.** You turned it down: you had already overruled it.
- **Never the cause:** there is no ENB or ReShade. Community Shaders draws the low height fog in each weather's own
  fog colour, and no weather mod overrides our records.

## 3. How real humid places, and good weather mods, look

- **Humid haze is white, lit warm.** Water droplets scatter every colour alike, so wet air is cream to white. It is
  gold only where the sun strikes it, and pink or peach at a low sun. It never turns olive or yellow; yellow haze is
  smoke or smog.
- **Warmth comes from the sun, the bounce and the grade**: a sun of 5,300 to 5,900 K through haze, green-gold light
  thrown up from leaves and water into the shade, and a gentle grade.
- **The haze takes the sky's colour.** Skyrim's weather authors match the far fog to the horizon so land fades into
  sky with no seam ([Step weather reference](https://stepmodifications.org/wiki/Project:Skyrim_Weather_Reference);
  [Cathedral Weathers](https://nexusmods.com/skyrimspecialedition/mods/24791);
  [Azurite](https://nexusmods.com/skyrimspecialedition/mods/42731)).
- **Mist sits low.** Valley and river fog lies in the hollows and over water at dawn and burns off by mid-morning;
  the sky above stays clear. In the game the low mist is the height fog, not a long flat fog.
- **Places differ by how close and how clean the air is.** A peat-swamp forest is close and dim, with green-gold
  shafts and tea-dark water. Open paddy and backwater is bright and wide under a milky sky. A big river has a wide
  sky, towering afternoon cloud and bronze water. Closed rainforest is deep shade, steam and brilliant gaps. The
  highland is clear, cooler and bluer, with cloud below at dawn. Coasts have salt haze and monsoon squalls. The
  islands have the cleanest air. Further south it is hotter and hazier; further north, clearer.

**The real places each region kind is drawn from** (five colours picked from each photograph are printed on its sheet):

| region kind | the real place | photograph (Wikimedia Commons) |
|---|---|---|
| blackwater swamp | Sebangau and Belait peat-swamp forest, Borneo | [Peat Forest Swamp](https://commons.wikimedia.org/wiki/File:Peat_Forest_Swamp_(10712654875).jpg) |
| green marsh and backwater | Kuttanad backwaters, Kerala | [Kerala Backwaters Kuttanad Paddy fields](https://commons.wikimedia.org/wiki/File:Kerala_Backwaters_Kuttanad_Paddy_fields.JPG) |
| river corridor | the Kinabatangan, Sabah | [Kinabatangan River at Sukau](https://commons.wikimedia.org/wiki/File:Sukau_Sabah_Malaysia_Kinabatangan-River-at-Sukau-01.jpg) |
| rainforest | Danum Valley, Sabah | [Dipterocarp Forest at Danum Valley](https://commons.wikimedia.org/wiki/File:Dipterocarp_Forest_at_Danum_Valley_(13997742647).jpg) |
| highland | Munnar, Western Ghats | [Munnar tea gardens](https://commons.wikimedia.org/wiki/File:Munnar_tea_gardens.jpg) |
| east coast | Sundarbans waterways | [Tourist Boat in Sundarbans 03](https://commons.wikimedia.org/wiki/File:Tourist_Boat_in_Sundarbans,_West_Bengal,_India_03.jpg) |
| south coast | the Sundarbans' mud and mangrove (and the Mahakam delta) | [Sundarbans 02](https://commons.wikimedia.org/wiki/File:Sundarbans_02.jpg) |
| west coast | mangrove channels | [Mangrove Vegetation of Sundarban 05](https://commons.wikimedia.org/wiki/File:Mangrove_Vegetation_of_Sundarban,_West_Bengal,_India_05.jpg) |
| islands | Mataking Island, Sabah | [Mataking Island Sabah](https://commons.wikimedia.org/wiki/File:Mataking_Island_Sabah.jpg) |
| dawn and dusk | Danum Valley sunrise; Kuttanad sunset | [Sunrise in Danum Valley](https://commons.wikimedia.org/wiki/File:Sunrise_in_Danum_Valley,_Borneo.jpg), [Kuttanad sunset](https://commons.wikimedia.org/wiki/File:Kuttanad_sunset.jpg) |

## 4. How the light is made now

Each region kind has one palette, taken from its real place by the hour: the sky at dawn, noon, dusk and night, its
rain sky, the sun's colour, the bounce from its ground and leaves, and how closed its canopy and how clean its air
are. Every colour of every weather comes from that palette. The far fog is the horizon, so land fades into sky. The
near fog is the same haze, dimmer. The clouds are lit by the sun. The ambient light is the sky's own colour, warmed a
little by the sun. The light from below is the ground's green-gold bounce. Sky and light therefore agree by
construction, in every weather and at every hour.

- **By day:** a warm soft sun, cream-white haze, blue to teal between the clouds, gold where the sun strikes.
- **Dawn and dusk:** short and vivid. Pink, peach and gold through mist at dawn; violet to indigo with a coral
  horizon at dusk. Each kind has its own.
- **Night:** blue-teal and readable, with the ambient light at Skyrim's own night level or above. A rain night is
  dimmer but you can still find a path without a torch.
- **Rain:** dim and wet, never slate and never yellow. The rain light is cool enough that leaves stay a deep green.
- **Mist and steam:** a pale, luminous veil of the horizon's own colour, with the dawn's pink-gold coming through.
- **Fog:** long in fair weather, so the sky stays in view. The low mist over water and in the swamps at dawn is the
  height fog and the mist placed over still water.

### The three looks

Every region's weathers are built three times. You switch between them in the game with the lesser power **Argonia
Light** (next to Argonia Travel). Each cast moves the region you stand in to the next look (A, then B, then C, then
back to A) and a message names the look now on. B and C stay until you cast again; back on A, the region's own
weathers run as normal.

- **A, Natural (the default):** the real place on an ordinary day. A warm soft sun through humid air, cream-white
  haze, blue between the clouds, rich wet greens, shadows that stay readable.
- **B, Sombre:** a peat forest under cloud. Lower, heavier light, deeper warm shade, a golder and weaker sun, colour
  rich but dark; old and close.
- **C, Luminous:** steam lit from inside. A glowing cream sky, bright soft light from everywhere, low contrast, the
  haze shining gold where the sun strikes.

The sheets in `docs/research/world/nw-118-looks/` show each region kind in all three looks. Each cell is one hour and
weather. It shows the sky with its sun and a cloud, the land fading into the fog, and a grey ball lit by that light.
Below them are leaf, water, Argonian skin and thatch in the same light. Under each sheet are the five colours of the
real place's photograph.

## 5. The check that holds it

`atmosphere.py` refuses to write the weathers, and the read-back fails, if any weather or colour grade in any look,
kind or hour:

- copies a record that is not the one that wins in the game;
- leaves a sky, fog, ambient or sun colour as the source's (the way sky and light came apart in November);
- has a far fog that is not the horizon's hue, or a near fog of another hue (the dark olive near fog);
- has an ambient light off the sky's hue, or leaning green past 0.08 (the mint, "alien" light);
- has a far fog leaning yellow past 0.25 by day or at night (the smog you refused; dawn and dusk are allowed gold);
- has a grade outside the range of the game's own regional grades (the harsh grade).

All 432 weathers and 1,728 grades pass. Neighbouring regions still differ, as Bethesda's do: by colour, by how far
you see, or by their weather mix. Every pair passes.

## 6. The glowing sand at Jal-Veesa (item 24)

The sand-coloured ground round the three houses and the fire is the ground we call clay verge: the dry flat where
the source's lagoon lay, and the town's lanes. Its land texture record drew Tropical Skyrim's FieldGrass01, which is
rippled desert sand, brightness 94 out of 255 with very little texture. It is the brightest flat ground we paint;
Skyrim's own version of that texture is 45, and our other tracks and verges are 70 to 87. In sun it crosses the
bloom threshold and glows. Shine is not the cause: its shine setting is the same as every other ground's.

The fix changes only what that land texture draws, not the painted ground. It now draws Tropical Lands' packed dry
earth (CTQ_Dirt_Ground_02, brightness 72, with its own normal map, no grass). The same ground is the verge of the
roads through the uplands, the coasts and the red clay mounds, where it now reads as dry earth instead of desert sand.

The light cutting out from some camera angles is not a weather fault. Weather light does not change with where the
camera points. The bloom and the eye's adjustment do, and a broken model's bad pixels upset both. It is the same
fault as the person who throws charcoal-grey planes, and the people lane is fixing it.
