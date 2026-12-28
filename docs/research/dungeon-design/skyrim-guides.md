# What Bethesda and Skyrim's modders say of making a dungeon

Evidence for [the dungeon guide](../../design/dungeon-design.md), gathered from the web on 2026-12-28.

How to read: each topic has a rule in one sentence (our wording, drawn from the quotes), then verbatim quotes (lines
starting `>`, checked by script against the fetched text) with author and URL, then numbers a source states.
CK wiki and UESP pages were read
as raw wikitext through their `api.php`; the URL given is the readable page. Anything seen only as a search summary is
marked SNIPPET.

URL keys: CK = https://ck.uesp.net/wiki/ , U = https://en.uesp.net/wiki/ .
BG = Joel Burgess and Nate Purkeypile, "Skyrim's Modular Approach to Level Design" (GDC 2013),
https://www.gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design .
BI = Joel Burgess, GDC 2014 transcript, "The Iterative Level Design Process Used to Ship Fallout 3 and Skyrim",
http://blog.joelburgess.com/2014/07/gdc-2014-transcript-iterative-level.html .
The "Bethesda Tutorial" series on the CK wiki is Bethesda's own level design course (chapters 1 to 10).

## Already in the repo (do not restate; link)

- Kit grid, pivots, kit stress tests: `docs/research/new-art/buildings.md:236-250`; `docs/design/skyrim-asset-methods.md:125-135`;
  `docs/research/world/late-game-dangerous-places.md:215-235`; `.claude/skills/place-kit-rooms/SKILL.md`.
- Vanilla dungeon kit measures (128 module, opening sizes, seams, stacked pieces, shafts): `docs/research/modding-skills/AUDIT.md:933-935, 966-983`.
- Interior sizes per dungeon kind measured from Skyrim.esm (511 dungeons): `AUDIT.md:932`. Interior lighting, fog,
  acoustic space, music per kind: `AUDIT.md:907, 910-911, 1201`.
- Navmesh engine contract (one piece, portals, stacked floors, reach from the door, density): `AUDIT.md:747-749, 756-758, 829-831, 839-840, 946-948`.
- Room bounds and portals: only that they are engine markers (`AUDIT.md:909`) and that no toolkit covers them
  (`docs/research/modding-skills/README.md:125-127`). Topic 7 below fills this.
- Encounter zones and Location records: `AUDIT.md:1983, 2047`. Quest coupling of vanilla dungeons: `AUDIT.md:178`.
- A script named like a game trap or lever script replaces the game's: `AUDIT.md:416, 496`.
- Levers, plates, gates, lifts, water, hydraulics, physics, as measured in the game: `docs/research/skyrim/moving-things.md:49-210`.
- Dressing: `docs/research/new-art/interior-dressing.md:27-48`.
- Grep of those found no dungeon design guide and no layout, pacing or puzzle-design row.

## 1. Kits and grid

Rule: build from kits whose footprints are multiples of each other, snap large, and test each kit by looping and stacking it.

> Think of your kits as the architectural identity of the space, and allow other elements to establish the specific identity of any given space in which it’s used.
> players were quicker to react negatively to repeated detail elements, as opposed to broad architectural repetition.
> although the various sub-kits of one kit do not have to share the same footprint, those footprints should be multiples of each other.
> Level designers tend to build on a grid snap setting of one-half the size of the footprint.
> We usually stick to a minimum of two character widths.
> One of the big things to do is loop the kit back on itself, usually through various sub-kits.
(BG)

> The Nordic Ruin works well on a 128-unit grid.
> "Eyeballing" kit pieces will always leave gaps and seams.
(Bethesda, CK Bethesda_Tutorial_Layout_Part_1)

> then using transitions, such as the one we've just created, to join them.  This allows us to create much more natural-feeling spaces
> Verticality in a level makes encounters more interesting than fighting in a large, flat room
(Bethesda, CK Bethesda_Tutorial_Layout_Part_2; caves: build a plain shell larger than needed, then eat into it with free walls and pillars, off grid with a snap reference)

Numbers (BG): character about 128 units (6 feet); AI slope limit usually 60 degrees, 30 to 45 preferred visually; 7 kits
made well over 400 dungeon cells; 8 level designers and 2 kit artists; about two and a half years.

## 2. From paper to greybox: passes

Rule: write one to three paragraphs on the one thing that makes this dungeon different and the story of the space, then
lay it out bare in the real kit, then gameplay, then completion, then polish, reviewing between passes.

> This takes the form of a short wiki entry, usually no more than 1-3 paragraphs.
> try to focus on one unique thing about this particular level that will make it stand out.
> Why it was built, for what purpose, and by whom?  What happened here in the past?
> A typical dungeon map is more likely to focus on loose connectivity and pacing, rather than determining fine spatial details.
> The core mission here is no surprise; we're focused on making as complete a layout as possible.
> Second pass is about gameplay.
> If you plan to include non-combat beats, particularly one-off content such as a puzzle or dialogue, it's something we want to stub in now
> no amount of theorizing can reliably substitute for reacting to something playable in-game.
> This doesn't mean that we'll actually complete every third pass with literally nothing missing
(BI, Joel Burgess)

Order (BI): pass 0 concept (no editor); pass 1 layout only (no encounters, navmesh, light, clutter, kitbash); pass 2
encounters, loot, navmesh, puzzle stubs, room bounds and portals; pass 3 nothing missing or broken; art beauty pass;
final polish. Feedback is collected and acted on by trend, not at once. A puzzle's parts are listed at pass 0.

> Layouting Phase (having a closed layout without holes and getting stuck)
> plan the encounters and patrols and ambushes (like traps and puzzles and collectibles) already at conception stage or layouting stage
(Beyond Skyrim Arcane University, https://wiki.beyondskyrim.org/wiki/Arcane_University:Level_Design )

## 3. Layout and flow: loops, the way out, back doors

Rule: end beside the start or open a one-way shortcut behind the player (barred door or portcullis), and imply more
dungeon than is built.

> We often like to create loops in our levels so that a player doesn't have to backtrack the whole way out or to open up new paths once you been through in a specific direction. Sometimes we will use a portcullis for this, but Barred Doors are another method that works well.
(Bethesda, CK Additional_Prefabs; a prefab "Barred Door" opens from one side only, in cell WarehousePrefabs)

This is Bethesda's own statement of the loop rule.

> it's usually wise to provide a lever on either side of a portcullis, just in case the player somehow becomes trapped on the wrong side of it.
(Bethesda, CK Bethesda_Tutorial_Traps_and_Prefabs)

> Spark the player’s interest and imagination by a non-linear approach that implies that “this dungeon was actually bigger but this way is blocked”
(Arcane University, Level_Design)

> I wanted to avoid having dungeons that were straight A to B affairs with a couple of small side rooms, or which had branching paths but one was right and one went to an optional area.
(Josh Whittington, modder, https://www.jaydubz.com/skyrim-dungeons )

Criticism, linearity:
> They are also completely linear. And often long.
(Michał Moroz, https://michalmoroz.com/writing/on-games-and-skyrim/ ; the text wraps across lines in the page)
> a choice between a door on the left or a door on the right – or whether you take the left or right branch in a corridor – is a lousy choice. Without some kind of knowledge about the difference between the two (or more) choices, it’s really no choice at all.
(Jay Barnson, "Lousy Choices and Linear Dungeons", http://rampantgames.com/blog/?p=3813 )
> it’s more common to find straightforward dungeon routes with minimal paths that branch off from the main one
(Game Rant, Anna C., https://gamerant.com/the-elder-scrolls-6-dungeons-oblivions-similar-skyrim-different/ )

The other side (commenters on the same Barnson post):
> once you get to the end of the dungeon there is almost always a “back door” that takes you to the entrance so you don’t have to backtrack to get out of the dungeon.
> A dramatic vista or other set piece often only works from a specific angle of approach.

Unintended back doors (exits reachable where they should not be) were a Skyrim production bug fixed dungeon by dungeon
(GDC 2012 summary, https://www.gamebanshee.com/news/107193-qhow-bethesda-made-skyrimq-gdc-2012-talk-summary.html ).

## 4. Vistas and the hero room

Rule: give each dungeon one set piece seen from a chosen approach, built after the standard pieces work.

No Bethesda source read states a vista or "hero room" rule. What is stated:
> A dramatic vista or other set piece often only works from a specific angle of approach.
(commenter, rampantgames post above)
> The hero piece is only used a few times, your normal piece is used hundreds if not thousands of times.
(BG, on kit art order)
> try to focus on one unique thing about this particular level that will make it stand out.
(BI)

## 5. Pacing, room count, length

Rule: pace with encounters of mixed strength, traps and non-combat beats; no source gives a room count or a length, so
take sizes from our own Skyrim.esm measure (`AUDIT.md:932`).

> The main objective when tackling a second pass is typically focused on setting up enemy encounters.  We'd like to get a sense of pacing.  How many enemies, of what type, in what numbers, how often?
(BI)
> Traps are a useful pacing device, even when they are easily noticed and avoided.
(Bethesda, CK Bethesda_Tutorial_Traps_and_Prefabs)
> Mining ore is easy to place and can vary your dungeon pacing.
(Bethesda, CK Additional_Prefabs)
> I always prefer shorter experiences that leave you content rather than those that drone on and on and outstay their welcome.
(Whittington)
> Vanilla dungeons are a good guide for how big you should let a cell get before splitting it off into another.
(Arcane University)

## 6. First room and arrivals

Rule: nothing attacks on load; the player chooses when to engage.

> Try to avoid placing enemies where they will attack the player as soon as he loads in.  Bethesda calls this the "Sandwich Rule."
(Bethesda, CK Bethesda_Tutorial_Encounters)

## 7. Room bounds, portals, sight lines (optimisation)

Rule: break long sight lines in the layout (a stair, a bend), then one room marker per space, portals only where one
space sees another, edges snapped exactly at the narrowest point.

> It doesn't matter if there is a door or a wall blocking the way, whatever is in that line will render.
> We can fix this by adding a staircase to the large hallway section leading into the cave.
> It's a good rule of thumb to avoid situations where the line-of-sight will penetrate more than 3-5 portals.
> Strive to line Rooms up at the most narrow possible points, such as doorways.
> Perfectly aligned room edges are important, or you can end up with very small overlapping areas and/or gaps in which the game will not render correctly.
> Each reference can only belong to a single Room Marker - by default, the one in which its pivot point is contained.
(Bethesda, CK Bethesda_Tutorial_Optimization; also: multiple rooms can be joined; a reference seen from two rooms goes in the "NONE" multibound)

Numbers: 3 to 5 portals in a sight line; a piece lit by at most two lights (this page); framerate above 30 (dated).

## 8. Encounters

Rule: half the actors easy, one very hard at most, give idlers something to do (patrols), stage ambushes so every
approach works, and set arenas with height.

> It's a good rule of thumb to set about 50% of your leveled actors to "easy", and not throw too many non-easy actors into any single encounter.  It's also generally advised to place only one "very hard" list per dungeon.
(Bethesda, CK Bethesda_Tutorial_Encounters; our decision 0035 forbids levelling to the player, so take the mix, not the scaling)
> Strive to make the staging of your ambush work for as many player circumstances as possible.
> Very large triggers can be slightly more expensive to process.  In general, however, err on the side of too large.
> 128 is a good minimum thickness on all axes.
> Chokepoints are useful for triggers you want to be sure get hit.
(Bethesda, CK Bethesda_Tutorial_Traps_and_Prefabs)
> You may want to only see soldiers in military bases, and zombies in crypts, for example.  Resist this.
(BG: the kit is not the inhabitant)

## 9. Lighting that leads

Rule: light from visible sources, strongest on the way on, the lever and the prize; few shadow casters.

> Your goal is to provide enough illumination for the player to navigate and clearly make out critical elements such as levers, NPCs or loot.
> serve as a design tool for guiding players and creating emotional impact.
> Shadows generate additional polygons and only '''four''' can be visible at any given time
(Bethesda, CK Bethesda_Tutorial_Lights_and_FX; lighting template and image space per cell and per room marker)
> Lights should be used to guide the player, and highlight important things of note.
> Only four light can hit the same object
(Arcane University)

Numbers: 4 visible shadow casters; 4 lights per shape (AU) against the tutorial's advice of 2 (topic 7).

## 10. Clutter that tells the story

Rule: give every room a purpose before dressing it; dress for that purpose; interactive things look like they act.

> It's helpful to give every room a purpose or story when creating it.
> It is also obvious to the player when the room has a reason for existing.
> To maintain the proper look of a piece, you should only scale between 0.5 and 1.5.
> If one skeleton in an area can be searched, all should be searchable.
> Locking critical-path doors (''those that prevent forward progress through a space/quest'') is usually a bad idea unless you're providing a key somewhere.
(Bethesda, CK Bethesda_Tutorial_Clutter)
> Make your dungeons matter. Make them congruent with and complementary to the world and lore you've put so much heart into designing.
(GamesBeat essay, https://gamesbeat.com/olde-skyrim/ )
> Environmental storytelling is a huge part of level design
(Whittington)

## 11. Navmesh

Rule: generate, then clean by hand or by tool: one connected piece, fat triangles, under havok clutter, around
statics, stairs and door triangles checked, drop-downs added last.

> Focus on a clean, simple navmesh.
> You never need to navmesh around a Havok object, the navmesh takes care of it during run-time.
> Strive to create "fat" triangles - as close to equilateral as possible.
(Bethesda, CK Bethesda_Tutorial_Navmesh)
> Note that finalizing a Navmesh will remove any dropdowns from the Navmesh, so you will need to recreate them.
> The AI will not evaluate the jump distance or other obstacles, so they may take damage or become stuck after the fall
(CK Category:Navmesh; also water triangles go on the bed of deep water, and Preferred triangles steer actors)

## 12. Traps

Rule: a trap has a visible or audible tell, a trigger the player can avoid or use, clearance for its motion, a way past
and, where it re-fires, a way to stop it; many can be turned on enemies.

> Try to think of clever ways to use traps in conjunction with the environment, characters and other traps.
> try to keep such objects visually obvious.  Searching for a lever in a dark corner is no fun.
(Bethesda, CK Bethesda_Tutorial_Traps_and_Prefabs; prefabs sit in cells warehouseTraps and warehouseAmbushes; copy trap and trigger together so links survive; activate parents join them)
> What we are going to do is set the TrapLinker as the activate parent of the Spear Trap, and then set the Pressure Plates as activate parents for the Trap linker.
> you will see the long green marker that is built into each spear. This is an indicator of how far back the spear will go
(CK Advanced_Traps_Tutorial; a random delay of up to 1 second staggers a bank of spears)
> A noticeable clacking sound can be heard when the plate is triggered.
> A snapping sound is heard when the wire breaks.
> Trigger activation is not limited to player characters; [[Skyrim:Followers|followers]], [[Skyrim:NPCs|NPCs]], and sometimes [[Skyrim:Creatures|creatures]] can interact with a trigger device.
> Use caution with followers, as it can be difficult to get them to successfully follow you around the trigger.
(UESP editors, U:Skyrim:Traps)

Triggers listed there: button, handle, lever, pressure plate, pull chain, tension cable, tripwire, valve,
weight-sensitive plate. Traps: battering ram, bear trap, bone chimes, claw, ceiling spikes, chaurus cocoon, crossbow
mount, dart, Dwarven scuttle, Dwemer ballista, spider egg, falling boulders, Falmer pod, gargoyle, rotten planks,
skull ram, slicer, spear, spike pit, spike wall, spinning blades, steam piston, swinging blades, swinging mace, trap
door, rune, flame spout, flamethrower, flammable gas, oil and lanterns, poison gas, spellcaster, and natural hazards.

NPC avoidance: vanilla gives no rule in the pages read beyond the above; SNIPPET: mods "SPID NPC Trap Safety"
(https://www.nexusmods.com/skyrimspecialedition/mods/55321 , gives NPCs the Light Foot perk; page answered 403) and the
Workshop "Follower Trap Safety" (edits TrapTriggerBase). What vanilla followers do at each trap needs a game
measure before we claim it.

## 13. Puzzles

Rule: a puzzle's rule is learnt from the room, its answer takes a step of thought (not a picture behind the answer), a
wrong try costs something and resets, and the state stays solved.

> Most puzzles require you to find the correct arrangement of totem symbols
> The correct sequence of symbols can be seen on each dragon claw when viewed in your inventory.
> pillars have three faces, each carved with an animal
> It is usually easy to deduce which symbols must be showing on the pillars to complete the puzzle
> Pay attention to other pillars in the area; in some puzzles, rotating one pillar will cause the others to rotate as well.
> When the incorrect solution is entered, the puzzle will reset, allowing you to try again.
> You must push each brazier so that the purple flame is carried along the track and forms a circuit.
> You must use the [[SR:Whirlwind Sprint|Whirlwind Sprint]] [[SR:Shouts|shout]] to move quickly enough to pass under the portcullis before it closes.
(UESP editors, U:Skyrim:Puzzles: claw door, glowing stones (timed), kinetic resonators (order), sliding braziers (track), pillars)
> The lever closest to a closed door may activate a trap instead of opening the door as expected
(U:Skyrim:Traps)

Dragonborn's Dwemer set, the richest vanilla model for water, power and rooms that change:
> activate one of the control pedestals using a control cube to lower the water level.
> retrieve the first control cube from the control pedestal at the east end of the room, which again raises the water level to greater than its original depth
> activate all four boiler control pedestals on the central platform. Doing so will lower a bridge
(U:Skyrim:Nchardak: a few cubes moved between pedestals trade one water level or power for another)
> Copy the pattern, and gates will trap you while the room around you undergoes some changes.
> there will be shallow water over most of the room, with several raised platforms above the surface.  The water is electrified
(U:Skyrim:The_Kagrumez_Gauntlet: resonance gems set a pattern, the same room is rebuilt for each test)
> The valve lowers the bridge in front of you leading to the water level of the chamber. Pulling the lever will rotate the nearby tower and extend a bridge to it.
> if the resonators are hit incorrectly, the boiler will be overcharged, venting out steam and spawning hostile Dwarven automatons.
(U:Skyrim:Fahlbtharz: twenty steam meters, shoot resonators 1, 2 and 5; ride pistons and spinning gears)

No CK wiki page on building the pillar or claw puzzle was found (page names tried: DefaultPuzzlePillarScript; wiki
search "puzzle pillar" returned nothing). The pillar scripts are to be read from the game's records and scripts.

## 14. Common faults (criticism)

Rule: vary puzzle, enemy and route between dungeons; never hand the answer over beside the lock.

> most of the dungeons in Skyrim are basically the same.
> perhaps instead of two types of dungeons for all 186 of them, we could get ten types of dungeons for 100 of them
(Stephanie DeCleene, TheGamer, https://www.thegamer.com/skyrim-dungeons-need-variety/ )
> The so called "puzzles" and traps are just distractors from
(Moroz; sentence continues on the next line: "breezing through the dungeon. These are not going to make the game more tactical or introduce interesting choices.")
> Skyrim’s dungeons can be really same-y.
(Whittington)
> players rightfully called Oblivion dungeons out as being “cookie-cutter”.
(BG, on copied room "warehouses")

SNIPPET only (search summary, page not fetched): a reviewer at scathingaccuracy.com calls the animal pillar puzzle the
same puzzle in every dungeon, with the answer on a picture behind the pillars.

## Not obtained

Burgess's slides (SlideShare gave no text); Nexus forum guide
https://forums.nexusmods.com/topic/6715342-tips-on-creating-a-skyrim-adventure-dungeon/ (403); no Reddit or AFKMods
guide on dungeon layout came up in search; no Bethesda number for length or room count.
