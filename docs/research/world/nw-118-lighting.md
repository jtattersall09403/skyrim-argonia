# Why the light felt wrong, and the light each region gets now (#118, items 53 and 24)

You said on 2 December that the light feels harsh and alien, and that the sky and the light often seem not to belong
together. You were right on both counts, and the cause can be measured. This document gives the history first, then
what was wrong, how games and Skyrim's weather mods get a warm, humid look, and the design each kind of region now
gets. The recipe is `docs/design/atmosphere.md` and the code is `tools/newworld/atmosphere.py`.

## 1. What was tried before, and why it did not hold

- **4 and 5 November, in the old Black Marsh & Valenwood world.** Two calls were put to you (issues #41 and #43): keep
  Tropical Skyrim's sky and colour grade, or make our own. Both times you answered "keep Tropical": the stills "look
  nice". In the same exchange you said you never want the "smoggy yellow" fog you had seen on a hillside in the rain.
  That fog was fixed by taking the rain's colours from Skyrim's grey rain.
- **10 to 12 November, in the new world (walk 5).** You asked for warm, steamy light that differs by region. That work
  built our own weather set for every region and did two things that went against your earlier rulings:
  1. It copied each weather and its colour grade from Skyrim.esm and Update.esm alone. Tropical Skyrim is in our load
     order and overrides exactly those records. It wins for every fair and cloudy weather we copy, half of the mist
     and steam weathers, and 120 of the 144 daytime colour grades. So we shipped Skyrim's own northern grade, not
     the one you chose.
  2. It repainted the fog and the ambient light in each region's "mood" colours at full strength: tan and olive haze,
     and a green "under the canopy" fill. It also repainted the sky only partly, so the sky and the light no longer
     matched each other.
  That work's checks measured warmth and how different neighbouring regions were. No check asked whether a weather's
  sky and its light agree, or whether we copy the record that actually wins in the game. So nothing failed.
- **Never the cause:** there is no ENB or ReShade in the load order. Community Shaders draws the low height fog, and
  its fog takes each weather's own fog colour. No weather mod overrides our records, and every region lists its own
  weathers.

## 2. What was wrong, measured

The numbers are noon averages over the 24 regions, from the built `atmosphere.json` against the winning records. A
colour is red, green, blue out of 255. "Green lean" is how far a colour tips to green; 0 is neutral.

| what | ours before | Tropical Skyrim | Skyrim |
|---|---|---|---|
| ambient light's green lean, fair weather | +0.13 (Althii: (194,226,198), mint) | +0.05 | +0.06 |
| far fog under a clear blue sky (Althii) | pale sage (184,200,171) | blue (51,134,225) | |
| near fog against far fog, fair weather (brightness) | 90 against 162: dark olive close to you | one hue | one hue |
| colour grade's saturation, noon | 2.0 | 1.53 | 2.07 |
| contrast, noon | 1.45 | 1.35 | 1.45 |
| brightness, noon | 1.22 | 1.10 | 1.22 |
| bloom strength, noon | 2.99 | 2.09 | 2.99 |
| sun strength in the grade, noon | 1.62 | 1.36 | 1.62 |

- **"Alien"** is the green ambient light: people and stone are lit mint-green from every side.
- **"Sky and light do not match"** is the haze. The far fog is the colour of the air at the horizon, and it was sage
  or tan under a blue sky. In the real world and in every good weather mod, the haze takes the sky's hue.
- **"Harsh"** is the colour grade: Skyrim's northern grade, with more contrast, saturation, bloom and sun than
  Tropical Skyrim's, which is the one you chose.

## 3. How games get a warm, humid look

- **The haze is the sky's colour.** Distance fades into the colour of the air you are looking through. Skyrim's
  weather authors match the far fog to the horizon colour so that land fades into sky with no seam (the
  [Step weather reference](https://stepmodifications.org/wiki/Project:Skyrim_Weather_Reference)). Cathedral Weathers,
  built on Obsidian Weathers, hides the edge of the world by blending the distant fog into the sky
  ([Cathedral Weathers](https://nexusmods.com/skyrimspecialedition/mods/24791)). Azurite does it with fog that matches
  the colour of the atmosphere ([Azurite](https://nexusmods.com/skyrimspecialedition/mods/42731)).
- **Humidity shows as distance and softness, not as tint.** Wet air shortens how far you see and lifts the shadows; it
  does not turn the light green or yellow. Hot humid places look hazy, pale at the horizon and low in contrast. The
  sun is soft rather than coloured.
- **A region's character comes mostly from its weather mix.** A swamp is often misty and rainy; a mesa is mostly clear.
  How often each weather comes round, how far you can see and how much cloud there is make the difference, more than
  repainting one weather.
- **Saturation by region, gently.** Lush regions read slightly richer and dry ones slightly paler, by small changes to
  the grade's saturation.

## 4. The design

**For every weather, at every hour, in every kind (fair, cloudy, mist, rain, storm, steam):**

1. **Copy the record that wins in the game.** The weathers and colour grades are copied from Skyrim, Update and
   Tropical Skyrim, last one winning. This brings back your 4 and 5 November ruling: Tropical Skyrim's sky, clouds
   and colour grade.
2. **Leave the sky alone.** The sky, the lower sky and the horizon colour, and the clouds, are the winning record's,
   untouched.
3. **The region's mood moves the fog and the ambient light only a little:** 35 % of the old strength. The far fog
   keeps the hue of the sky above it. The near fog takes the far fog's hue at its own brightness, so the haze is one
   colour from near to far.
4. **No green light and no yellow smog.** If a region's mood would make the ambient lean green past 0.10, or the
   fog lean yellow past 0.25, the mood is held back toward the winning colour until it does not. For scale, the old
   mint ambient leaned 0.14, the old tan haze 0.34, and the yellow smog you refused about 1.0.
5. **The colour grade is the winner's.** Only its saturation follows the region, and stays inside the range of the
   winning grades. The tint is no longer ours.
6. **The sun** keeps the warm colour temperature of the region's latitude, as before.

**What makes the regions differ** (the weather mix and visibility come from each region's identity sheet, unchanged):

| region kind | weather mix (what comes round) | how far you see | cloud and rain | mood on fog and light | why that is enough |
|---|---|---|---|---|---|
| blackwater peat swamp (Murkwood, Ultherus) | mostly mist (30) and rain (40), little fair (3) | 0.3 of Skyrim's: fair 45,000 units | grey overcast most of the time | brown-grey haze, slight | mist and rain three days in four, and a short sight, make it close and wet whatever the colour |
| green marsh and backwater | fair and cloudy most days, mist at dawn | middling | broken cloud, showers | pale green-gold haze, slight | open and bright, with dawn mist on the water |
| river corridor and rainforest | cloudy, afternoon storms | short to middling | heavy cloud, storms | warm grey-green, slight | cloud and storms, plus the low height fog in the hollows |
| highland and mesa (Chixathe) | half fair (50), few mist (5) | 1.2 of Skyrim's: fair 180,000 | clear, high cloud | barely any | long views and clear air read as dry and high |
| coasts and isles (Althii) | fair and rain at sea | long: fair 112,500 | sea showers | blue-grey, slight | blue sky and blue sea haze, with sea rain |

**Before and after, the fair weather at noon and at dusk** (red, green, blue out of 255; before means as built
until now):

| region | sky at noon | far fog at noon | ambient at noon | sun at noon | far fog at dusk | ambient at dusk |
|---|---|---|---|---|---|---|
| Murkwood, before | (42,80,94) | (91,123,88) olive | (73,111,66) green | (117,106,98) | (50,44,32) | (67,62,47) |
| Murkwood, after | (0,30,100) | (50,105,177) blue haze | (153,180,182) | (117,106,97) | (72,74,73) | (92,92,96) |
| Chixathe Mesa, before | (50,102,139) | (191,196,189) | (222,228,227) | (236,228,220) | (105,88,78) | (178,157,147) |
| Chixathe Mesa, after | (0,38,138) | (101,145,221) | (186,200,201) | (208,201,193) | (117,113,115) | (147,138,138) |
| Althii Archipelago, before | (31,91,123) | (184,200,171) sage | (194,226,198) mint | (188,176,165) | (117,97,75) | (193,167,146) |
| Althii Archipelago, after | (20,68,116) | (85,143,194) | (169,205,209) | (178,166,156) | (109,107,106) | (171,151,157) |

In the rain the sky stays grey and the fog grey-green, as Skyrim's own rain (Murkwood's rain: far fog (55,74,65)
before, (81,115,115) after).

## 5. The check that holds it

`atmosphere.py` refuses to write a spec, and the read-back's "the family" row fails, if any weather or colour grade:
copies a record that is not the load order's winner; has a sky colour that is not its source's; moves its far fog or
ambient more than the mood allows; has near and far fog of different hues; leans greener than its source by more
than 0.03 (and past 0.10); has a fog leaning yellower than its source by more than 0.03 (and past 0.25); or has a
colour grade outside the winning grades' range, or a tint of ours. It checks all four hours and all six kinds. Every
one of the failures above would have tripped it: the old spec fails it 3,366 times, and the new one not at all.

Neighbouring regions must still differ, as Bethesda's do. They now count as different if they differ by Bethesda's
smallest colour difference, or by a quarter in how far you see, or by 20 points of weather mix. Every pair of
neighbours passes. The closest in colour, Aphon Isle and Topal Bay, see 1.6 times as far as each other and differ by
22 points of weather.

## 6. The glowing sand at Jal-Veesa (item 24)

The sand-coloured ground round the three houses and the fire is the ground we call clay verge: the dry flat where
the source's lagoon lay, and the town's lanes. Its land texture record drew Tropical Skyrim's FieldGrass01, which is
rippled desert sand, brightness 94 out of 255 with very little texture. It is the brightest flat ground we paint;
Skyrim's own version of that texture is 45, and our other tracks and verges are 70 to 87. In sun it crosses the
bloom threshold and glows. Shine is not the cause: its shine setting is the same as every other ground's.

The fix changes only what that land texture draws, not the painted ground: it now draws Tropical Lands' packed dry
earth (CTQ_Dirt_Ground_02, brightness 72, with its own normal map, no grass). The same ground is the verge of the
roads through the uplands, the coasts and the red clay mounds, where it now reads as dry earth instead of desert sand.

The light cutting out from some camera angles is not a weather fault. Weather light does not change with where the
camera points. The bloom and the eye's adjustment do, and a broken model's bad pixels upset both. It is the same
fault as the person who throws charcoal-grey planes, and the people lane is fixing it.
