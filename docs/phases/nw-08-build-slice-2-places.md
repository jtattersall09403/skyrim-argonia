# Build slice 2 places and quests

Build a second slice of places, in their entirety: those required for opening quests for a selection of our factions. Implement those opening quests for those factions, using the Skills. Deliver all dialogue for all people in the slice.

Include some between-place NPC encounters relevant to these places (research Morrowind and Skyrim NPC encounter types).

Do not rebuild LOD at this point.

## Magic in this phase (added by the lead)

- The slice's places get their magic as nw-06's do (M14, M16, M17, M23, M35), the scars and communion deeds at its trees (M28, M29), and in the faction openings it builds: the Sisei-Xul's rank sellers (M33), the Shadowscales' and Cardruhn's spells (M34). The rows are in [nw-magic](nw-magic.md).

## New art in this phase (added by the lead)

- The faction openings hang their factions' emblems (A6) and the traders their signs (A7); the tribes' made weapons, or their stand-ins, in the kits (A12); a first Xanmeer place drafted here stops at `place-plan` step 3 for the overgrown pieces' trial and the owner's check (A13); the room kit in every home (A15). The rows are in [nw-art](nw-art.md).

## Who lives in each place (owner, chat, 2026-12-07)

"I want this to be intentionally designed and delivered place by place when we get to each of them. Current places are fine so far. Across our province in total we should have all 10 races represented, in sensible proportions for each region and each place."

Each place of the slice has its record's `demographics` written by `place-research` before it is drafted (run
`python -m tools.places demographics suggest <place>`, then reason from the place's own facts), and its people are
cast to it by `place-people`, each on a source actor of the race and sex cast. Gideon, Archon, Thorn, Blackrose and
Blackrose Prison are where most of the province's outsiders live; the slice's interior places are mostly wholly
Argonian. `python -m tools.places demographics` reports the plan against the people cast.

## Order of the places (owner, chat, 2026-12-06)

"For the next slice of places, record in the plan that we want them to be done in the order you would get to them through the main quest following the directions (walking or fast travel or a combination), including if you were just passing through."

The proposed order, from MN06 on: each place the main quest reaches or passes by the usual way of each leg (the
travel stops, the places reached on foot, the places in sight of the way, the quest's own places), made by
`python3 -m tools.questform.routes order` and remade by it when a quest's places or the travel network change:

1. Gideon (gideon), not drafted: MN06: a travel stop
2. Giovesse (giovesse), not drafted: MN06: passed near the end
3. Gideon South Watch (imperial-ruin-m25-m85), not drafted: MN06 stage 20: the quest's place
4. Helstrom (helstrom), drafted: MN06: a travel stop
5. Tsonac (tsonac), not drafted: MN07: a travel stop
6. Thorn (thorn), not drafted: MN07: a travel stop
7. Fort Thornmoth (fort-thornmoth), not drafted: MN07: passed on the way from Thorn
8. Bala Karag (bala-karag), not drafted: MN07: passed on the way from Thorn
9. Guxal (guxal), not drafted: MN07: passed on the way from Thorn
10. Coldbrine Mine (mine-28-m65), not drafted: MN07: passed on the way from Thorn
11. Marshgate Watch (outpost-29-m66), not drafted: MN07: passed on the way from Thorn
12. Wreck of the Pale Harvest (shipwreck-33-m67), not drafted: MN07: passed on the way from Marshgate Watch
13. Ysan (ysan), not drafted: MN07: passed on the way from Marshgate Watch
14. Kornakim (kornakim), not drafted: MN07: passed near the end
15. Wreck of the Brindle Gull (shipwreck-35-m71), not drafted: MN07: passed near the end
16. Korydon (korydon), not drafted: MN08: a travel stop
17. Blackrose (blackrose), not drafted: MN08: a travel stop
18. Blackrose Prison (blackrose-prison), not drafted: MN08: passed on the way from Blackrose
19. Sheh-Ara (abandoned-village-2-m104), not drafted: MN08: passed on the way from Blackrose
20. Bucalos (bucalos), not drafted: MN08: passed on the way from Blackrose
21. Toklea (toklea), not drafted: MN08: passed on the way from Blackrose
22. Mir-Xal (mir-xal), not drafted: MN08: a travel stop
23. Zul-Etha (abandoned-village-m4-m109), not drafted: MN08 stage 20: the quest's place
24. Natai (natai), not drafted: MN08: passed on the way from Zul-Etha
25. Lujei Ferry (lujei-ferry), not drafted: MN08: passed on the way from Zul-Etha
26. Lujei (lujei), not drafted: MN08: passed on the way from Zul-Etha
27. Eurydike (kothringi-ruin-m25-m80), not drafted: MN09: passed on the way from Gideon
28. Sarth-Hul Station (outpost-m23-m80), not drafted: MN09: passed on the way from Gideon
29. Hixinoag (hixinoag), not drafted: MN09: passed on the way from Gideon
30. Seafalls (seafalls), not drafted: MN10: a travel stop
31. Seafalls Lighthouse (seafalls-lighthouse), not drafted: MN10: passed on the way from Seafalls
32. Tidewatch Homestead (homestead-29-m88), not drafted: MN10: passed on the way from Seafalls
33. Saltmeadow Farm (farm-28-m89), not drafted: MN10: passed on the way from Seafalls
34. Brineflat Farm (farm-28-m87), not drafted: MN10: passed on the way from Seafalls
35. Redclay Watch (outpost-28-m86), not drafted: MN10: passed on the way from Seafalls
36. Renhu (renhu), not drafted: MN10: passed on the way from Seafalls
37. Vicrium (vicrium), not drafted: MN10: passed on the way from Seafalls
38. Archon (archon), not drafted: MN11: a travel stop
39. Arorha (arorha), not drafted: MN11: a travel stop
40. Hollow Tide Camp (outlaw-camp-36-m80), not drafted: MN11: passed near the end
41. Marque Landing (outlaw-camp-38-m77), not drafted: MN11: passed near the end
42. Rainbreaker Keep (rainbreaker-keep), not drafted: MN11: passed near the end
43. The Grey Tooth (peak-39-m79), not drafted: MN11 stage 10: the quest's place
44. Wreck of the Stormwidow (shipwreck-36-m82), not drafted: MN11 stage 20: the quest's place
45. Kaochalit (kaochalit), not drafted: MN12: passed on the way from Tsonac
46. Xanuc Diggings (mine-16-m69), not drafted: MN12: passed on the way from Tsonac
47. Chalkmoth Pit (mine-20-m70), not drafted: MN12: passed on the way from Tsonac
48. Noota Nara (noota-nara), not drafted: MN12: passed on the way from Tsonac
49. Fort Chalkmoth (fort-chalkmoth), not drafted: MN12: passed on the way from Tsonac
50. Inoja (inoja), not drafted: MN13: a travel stop
51. Lilmoth (lilmoth), not drafted: MN13: a travel stop
52. Bell Station (bell-station), not drafted: MN13: a travel stop
53. Dunhallow Plantation (estate-15-m110), not drafted: MN13: passed near the end
54. Ixa-Ruu Farm (farm-14-m112), not drafted: MN13: passed near the end
55. Seeku Farm (farm-15-m111), not drafted: MN13: passed near the end
56. Wattle-Pool Farm (farm-18-m110), not drafted: MN13: passed near the end
57. Brackwater Waystation (imperial-ruin-18-m112), not drafted: MN13: passed near the end
58. Kitsa Burrow (lilmothiit-ruin-14-m113), not drafted: MN13: passed near the end
59. Reknaa-iit Mound (lilmothiit-ruin-19-m110), not drafted: MN13: passed near the end
60. Teku-Sul Spire (sunken-ruin-23-m112), not drafted: MN13 stage 15: the quest's place
61. Soulrest (soulrest), not drafted: MN13: a travel stop
62. Jal-Veesa (jal-veesa), drafted: MN15: a travel stop
63. Urvyn Farm (farm-m6-m64), not drafted: MN15: passed near the end
64. Calvian Waystation (imperial-ruin-m7-m61), not drafted: MN15: passed near the end
65. Gemin (gemin), not drafted: MN15 stage 10: the quest's place
66. Aroxhu (aroxhu), not drafted: MN16: a travel stop
67. Hirecan (hirecan), not drafted: MN16: passed on the way from Aroxhu
68. Vorannuhl (velothi-ruin-23-m73), not drafted: MN16: passed on the way from Hirecan
69. Tazhul (outpost-22-m77), not drafted: MN16: passed on the way from Hirecan
70. Joxhi (joxhi), not drafted: MN16: passed on the way from Hirecan

## The slice, chosen (owner, chat, 2026-12-14, his choice for #125)

"Next set of slice places - this is my choice for issue 125:
One of the small Ayleid ruins mentioned on the issue, let's deliver it well and get the skills for ayleid ruins working well before we then apply to others of that place type.
Calvian way station - same - use as test case for developing imperial ruins skills as part of the skills network.
Gideon
Giovesse
Gideon South Watch
Urvyn farm - include but first plan consciously about how to make it actually useful/of interest to an early game player at that point in the main quest so it's not just a random pointless place. [...] Don't implement side quests yet though, can just leave hooks for them. [...]
For Helstrom to Thorn for quest 7:
- Add Helstrom to Tsonac rootworm route. So the route can be Helstrom to Tsonac to Thorn, and so we don't need to build Truowa and Uluo and Archon in this slice, and can do Tsonac and Thorn instead. [...]
- Tsonac needs careful analysis and measurement for what its source should be (vs creating from scratch)
- Fort Thornmoth source needs to be a small imperial fort from somewhere
- Lair of the Kraken source for Marshgate Watch. Either replace with something that makes more sense or just have the agent hand design it out of a few sensible pieces and dress appropriately, it sounds very small anyway
- Ysan source - is it from the BM&V mod? Most source places from there aren't very good. Should be a small stone and timber place. [...]
- Pale harvest - yes sounds good
[...] Let's make that selection be our next slice of places. Don't build them yet."

The slice is these twelve places, in the order of the list above ("Order of the places"):

1. One small Ayleid ruin, chosen by the source analysis (it is the first Ayleid ruin: delivered well, and the Ayleid ruin skills are made good on it before they are applied to other Ayleid ruins).
2. Calvian Waystation (imperial-ruin-m7-m61), the first Imperial ruin: its skills are made good on it before they are applied to other Imperial ruins.
3. Gideon (gideon).
4. Giovesse (giovesse), with its two sources (the hamlet and the ruined Imperial castle).
5. Gideon South Watch (imperial-ruin-m25-m85), which keeps its pinned source.
6. Urvyn Farm (farm-m6-m64). Before it is drafted, it is planned on purpose to be of use and interest to an early-game player at its point in the main quest. Its side quests are not built: it carries hooks for them.
7. Tsonac, on the Helstrom to Tsonac to Thorn rootworm route. Its source is settled by careful analysis and measurement, against making it from scratch.
8. Thorn (thorn).
9. Fort Thornmoth (fort-thornmoth), whose source is a small Imperial fort from somewhere.
10. Marshgate Watch (outpost-29-m66). The Lair of the Kraken source is replaced by something that makes more sense, or the place is hand-designed from a few sensible pieces and dressed to fit; it is very small.
11. Ysan (ysan), a small stone and timber place. Its source is checked first: if it comes from Black Marsh & Valenwood, whose places are mostly poor, a better small stone and timber source is looked for.
12. Wreck of the Pale Harvest (shipwreck-33-m67).

Truowa, Uluo and Archon leave this slice: the route runs Helstrom to Tsonac to Thorn, so they are not needed for quest 7 here. The other places of the list above stay where they are for later slices.

Nothing in this slice is built until he says. The source pins, the Helstrom to Tsonac rootworm route and the traders are set by their own lanes, not by this section.
