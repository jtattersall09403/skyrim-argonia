# New art (#108 E1): design checkpoint for the lead

State: the trawl has merged eastcoast, heartland and northeast (96 places, 411 rows: NEED 2, VIBE 5, ? 4), the
story (20 records), placement counts over the six drafted places, and Project Tamriel's pages. Northwest, southeast,
southwest, west and the culture and gear tables are still running; scores below may move when they land.

## Top 15 (need 0-10, cost 0-10; test; what creates the need)
1. Native lanterns: hanging, carried, post (b) need 9, cost 3: CandleLanternwithCandle01 405 uses, Solitude lightpost 34 (Nordic) in drafted places (need/drafting-frequency.md)
2. Native bedroll or reed sleeping mat (b) 8/2: vanilla fur Bedroll01F 27 uses in 5 of 6 places; PT "Shacks do not use regular beds" (pt-interiors.md); Nexus has none
3. Faction emblems on held banners, flags and signs (a) 8/1: Brethren at rainbreaker-keep and outlaw-camp-38-m77 (eastcoast.json), the Company, the Lampbearers, the Sisei-Xul (story.md)
4. The Eye of Argonia, its plinth and setting (c) 7/3: mn19.yaml thing.mn.eye-of-argonia and thing.mn19.eye-plinth: a scaled-up shop garnet today
5. Velothi bronze bell (a) 6/2: balormaak and velothi-ruin-23-m73 quests (northeast.json); no bell, gong or bell tower held (catalogue grep)
6. Argonian shop and trade signs (b) 6/2: Whiterun alchemy sign in Helstrom; every trader place needs one
7. The Root's chamber, great roots around the Eye (c) 6/7: mn18/mn19 the climax room; held root halls are tunnels
8. Gourds, baskets, tableware by class (b) 5/3: PT tableware rule; have-get-make row 8
9. Root-overgrown Xanmeer and ruin pieces (c) 5/5: the owner's example; ruins in every region (kit extends the mossy twins)
10. Poor-grade woven Argonian furniture (b) 4/4: PT "rich, middle-class, and poor ... should not be mixed"; KotM gives rustic only
11. Tribe signature weapons, the glaive first (a or b, tables pending) 4/4
12. Argonian room kit (b) 4/8: 13 shells repeat across about 500 homes
13. Root-grown building family (c) 4/8: kept as vibe only; see call 1
14. Light shell armour and more clothing (tables pending) 3/9
15. A drowned-ships figurehead monument (c) 2/3: yulca (eastcoast.json)

## Rewritten or dropped instead (records changed after the owner passes the proposal)
- Canoes, rafts, dugouts, ferries everywhere to King of the Murkmire's riverboats ALPABoat02/03/04 (as the owner said).
- Helstrom's root-hollow houses to its source's mud huts; its living-root hall to KotM's Hist root-hall kit.
- Vanilla CommonBed01 (108 in Helstrom) to KotM rustic and single beds: held, a swap row, no art.
- Toll bars and chains to a composed stockade barrier; kilns to mud ovens; ancestor tablets to urns; totems to doomstones.
- Dropped: diving bells, latrines, toll chains, metal rope, horns, the source's Nordic banners; the order's (Toh-Reel-Ka) and Shadowscales' signs (secret by story).

## The less-"AI" recipe (8 lines)
1. One reference per piece, drawn flat-lit, side-on, from a family sheet (one anchor piece per set), with our free-licence photo refs.
2. Generate, then delight: no baked shadow or highlight left in the colour texture (checked by a flat-lit render).
3. Re-mesh to a budget by the game's own range (prop 300-3,000, building 10,000-30,000), never so low it facets curves.
4. Silhouette first: reads at 30 m as one clear shape; rest areas between detailed areas; no noise everywhere.
5. Texel density matched to the game (Real-ESRGAN x4 as standard, densify for buildings): 400-512 px per metre.
6. Wear with a cause: edges, feet, hand-height, drip lines; moss and silt by our existing weathering records.
7. Palette and material response graded to measured Skyrim ranges (grade.py); matte, no plastic sheen.
8. Kit logic: a family shares trims, materials and a 64-unit grid; every piece is judged beside its vanilla neighbour.

## Upscaling so far
Real-ESRGAN x4 on Fal (about a cent) took the hut's 1,940 px texture to 7,760 px: about 450 px per metre against 238,
the low end of Skyrim's range, crisper bark and edges, no invented features; Recraft Crisp is softer. It cannot remove
baked light. Shown in the explorer with the gentler 30,000-triangle hut.

## Hardest open calls (my leaning)
1. Root-Folk buildings: rewrite all 19 forest-green places to held mud and reed huts (lean: yes, now), and make root-grown houses only later as vibe.
2. Lanterns: one native lantern family swapped in everywhere, drafted places included by a narrow swap (lean: yes, via swaps.json).
3. Emblems: five faction emblems only, not 18 culture emblems (lean: factions now, cultures later if the owner wants).
Blocker: the Fal account is out of credit; the whole glaive (about $1.20) waits for a top-up.
