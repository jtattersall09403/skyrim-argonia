# Engine extensions for dungeon and puzzle design (2026-12-29)

## Findings

1. Three things `docs/design/dungeon-design.md` section 4 rules out or leaves unsaid have a route through code that exists. **Weighing** (mass is readable from the physics body), **noise from thrown things**, and **pushing or lifting the player** (a function in a mod we already hold). None has been run by us.
2. **Carrying floors** stay the one large plugin job (`docs/research/skyrim/moving-things.md`).
3. Searches returned no mod for light beams and mirrors, raising natural water, grass fire spread, electricity through water, recorded ghosts or gusting wind.
4. Live docs: section 4 of `dungeon-design.md` (the one doc to edit), `moving-things.md` (platforms, water; confirmed, nothing here contradicts it) and `mods/dependencies.json`.
5. Evidence strength: "opened" means the file or page was read. "snippet" means only a search result summary was seen, because Nexus, UESP and the CK wiki answer 403. A snippet row is a lead, not a fact.

Our plugin base, as built: nine small plugins in `skse/` (`skse/CMakeLists.txt`, `skse/*/src/main.cpp`): event sinks, a few vtable wraps, one call hook (moving-things.md), Address Library ids only. None touches physics or the player's controller. Runtime pin 1.7.104 (decision 0002).

## 1. Mechanisms

Verdicts: depend / records (copy the method in records and scripts) / small plugin / large plugin / don't.

| Mechanism | Who, source | How | Runtime, faults, licence | For us |
|---|---|---|---|---|
| Platform, lift, raft carrying the player | RowRim, boat mods: moving-things.md section 3 | SKSE sets a keyframed Havok floor's velocity each frame; standing still needs a hold | GPL. None run by us | large plugin |
| Grab and throw objects | [po3 Grab And Throw](https://github.com/powerof3/GrabAndThrow), opened | SKSE hooks. `src/GrabThrowHandler.cpp` reads `motion.GetMass()`, sends a detection event where the thing lands, scaled by mass, and damages destructibles | README names 1.5.97 and "AE (1.6.1170+)". GPL | depend, after a load trial on 1.7.104 |
| Grab, drag, throw people | [DragAndDrop](https://github.com/Gerkinfeltser/DragAndDrop), opened | Havok mouse spring on ragdolls | Tested 1.6.1170. README: 1.7.104 "still need tester reports". Alpha; hostiles off by default. MIT | don't yet |
| Knowing what he holds, without polling | [po3 Papyrus Extender](https://github.com/powerof3/PapyrusExtenderSSE) `PO3_Events_Alias.psc`, opened; [TESGrabReleaseEvent](https://github.com/CharmedBaryon/CommonLibSSE-NG) header, opened | `OnObjectGrab`, `OnObjectRelease` on an alias; the same event natively | We hold 6.5.2, loads on 1.7.104 (dependencies.json). HEAD read, not the installed copy. MIT | depend (held) |
| Weight plate that truly weighs | No mod found. Method in Grab And Throw above | Trigger box, sum the Havok mass of loose things in it | Havok settling on a plate is untried | small plugin |
| Noise, lure | Vanilla [CreateDetectionEvent](https://ck.uesp.net/wiki/CreateDetectionEvent_-_ObjectReference), snippet; [Throw Stone](https://www.nexusmods.com/skyrimspecialedition/mods/63448), snippet | An object calls it with an owner and a loudness, and actors may come to look | Which actors answer is for the trial | records |
| Stop or freeze time | po3 `FreezeActor` (`PO3_SKSEFunctions.psc`, opened); [hotkey slow-time mod](https://www.nexusmods.com/skyrimspecialedition/mods/189936), snippet | Freezes a named actor; or the game's slow-time effect | Snippet: that mod has no 1.7 support; older ones guard against stuck time stop | depend (po3) for one foe or creature; don't stop the world |
| Freeze water into ice to walk on | [Frostwalker](https://www.nexusmods.com/skyrimspecialedition/mods/184628), snippet | SKSE; frost magic spawns floes as game hazards that melt; no Papyrus | Version support and licence not shown in the snippet | records for set freeze points; else depend after reading its page |
| Water up and down | Vanilla Nchardak, moving-things.md section 5 | Scripted water plane | Interiors only | records |
| Wind, updraft, current | po3 `SetLinearVelocity(Actor,x,y,z)`, `SetLocalGravityActor`, opened | Papyrus sets the actor's velocity or gravity | Effect on the player, and needed call rate, untried | records plus held po3; small plugin if Papyrus stutters |
| Water that drags the heavy down | [Sink Or Swim](https://github.com/LXIV-CXXVIII/Sink-Or-Swim) `src/main.cpp`, opened | Hooks submerge level; sets controller gravity and velocity | Old version-specific hook. MIT. Dependencies.json already speaks of its slowdown | depend (held) |
| Gliding, slow fall | [Skyrim's Paraglider](https://github.com/LXIV-CXXVIII/Skyrims-Paraglider) `src/main.cpp`, opened | Per actor update, eases fall velocity toward a set speed, resets fall height, animation events | Original checks runtime; AE builds are forks ([snippet](https://nexusmods.com/skyrimspecialedition/mods/71123)). MIT. Needs behaviour and animations | records/po3 slow fall first; depend only if a glider is wanted |
| Grappling hook, swinging | [Pull-hook update](https://www.nexusmods.com/skyrimspecialedition/mods/97253), snippet; [VR hook](https://github.com/GabeAlvess/GrapplingHookVR), opened | Fire and be pulled to the point | No swinging or zip line found. VR one is no use | don't yet: it opens every gap in every place |
| Ladders, ledges, crawls | [EVG Animated Traversal](https://www.nexusmods.com/skyrimspecialedition/mods/63232), snippet | Placed markers trigger animations | Snippet: to 1.6.1170; NPC use unclear | don't: FreeClimb covers climbing |
| Climbing, stamina | [FreeClimb](https://github.com/Eelta/FreeClimb), opened; held | SKSE; optional stamina drain, wall running at twice the rate | Lists 1.7.104. Refuses animated things (minor-place-promises.md:71). GPL | depend (held) |
| Fire: oil, gas, webs, vines | Vanilla (dungeon-design section 4); [torch bashing](https://www.nexusmods.com/skyrimspecialedition/mods/80807), snippet | Records; torch bash lights oil and gas | Snippet: [fire spells can miss oil](https://www.nexusmods.com/skyrimspecialedition/mods/13226?tab=posts) | records |
| Fire spreading over vines or grass | No SE mod found ([Fire and Ice Overhaul](https://www.nexusmods.com/skyrim/mods/43241) is LE, snippet) | Chain of placed burnables lighting neighbours | Composed, untried | records |
| Electricity through water | None found; a [forum request](https://forums.nexusmods.com/topic/1072477-water-conducts-electricity), snippet | Trigger volume in the pool; a shock hit on it hurts all inside | Composed, untried | records |
| Breakable walls and things | [Destructible Objects](https://ck.uesp.net/wiki/Destructible_Objects) records, snippet; [Destructible Skyrim](https://www.dsogaming.com/mods/this-skyrim-special-edition-mod-adds-destructible-objects-to-the-game/), snippet; Grab And Throw, opened | Destruction data on a base object; script or plugin reads the stage | Snippet: telling a projectile impact apart needs a DLL | records (our own piece); no overhaul mod |
| Knocking foes off ledges, into walls | [NPC impact damage](https://www.nexusmods.com/skyrimspecialedition/mods/179433), snippet; po3 `OnActorFallLongDistance`, opened | SKSE damages airborne actors by speed on hitting wall or ground | Licence unseen. A [player ledge guard](https://www.nexusmods.com/skyrimspecialedition/mods/182824) (snippet) would work against ledge design | depend, after reading the page |
| Foes hurt by traps | Vanilla traps (dungeon-design section 4) | Records | None | records |
| Portals | [Two-portal](https://www.nexusmods.com/skyrimspecialedition/mods/20235), [portal pairs](https://www.nexusmods.com/skyrimspecialedition/mods/104212), snippets | Teleport between pairs | No see-through mod found | records: fixed paired doorways only |
| Shrinking | `SetScale`; [camera reports](https://forums.nexusmods.com/topic/801235-setscale-camera-correction), snippet | Scale the player | Camera does not follow cleanly (user reports) | don't |
| Gravity | po3 `SetLocalGravity`, `SetLocalGravityActor`, opened | Changes world or actor gravity | World form affects every loose thing | depend (held), actor form only, one room |
| Sensing light | Vanilla [GetLightLevel](https://ck.uesp.net/wiki/GetLightLevel_-_Actor), snippet | Actors only, 0 to 150 | Snippet: users report it poorly matches what is seen | don't use; use lit/unlit state of the lamps |
| Beams and mirrors | None found. po3 has light colour, radius and type functions | Switched lights and beam meshes | Faked only | records |
| Recorded ghost, shadow companion | None found ([clone mod](https://www.nexusmods.com/skyrimspecialedition/mods/16809), snippet, records no movement) | Would record poses and replay on an actor | Animation replay is the hard part | large plugin: don't |
| Camera pan to the goal | [FreeCameraFramework](https://github.com/staalo18/FreeCameraFramework), README opened; description from GitHub search | SKSE records and plays camera paths | Needs po3 Tweaks (held). Licence unclear | depend, after a trial |
| Physics load | [Multithreaded Physics NG](https://github.com/ProxyNew/MultithreadedPhysicsNG), opened | Turns on Havok's worker threads | Lists 1.7.104. Author: 2,160 falling objects, 37-39 to 111-122 fps. GPL | only if a room needs heaps of loose things |

## 2. The extensions most worth having, ranked by puzzle value per effort

Every one needs one trial in a walk session the owner asks for.

1. **Noise lure.** Turns "beasts go there" into one call, with no change to their day. Trial: lever rings a bell, a hostile creature comes, one of a friendly kind does not.
2. **Throwing with noise and breakage (po3 Grab And Throw).** One dependency gives distraction, striking a far target and knocking things down. Trial: load on 1.7.104; a jar thrown draws a foe and breaks a breakable; a quest item cannot be lost.
3. **Grab and release events (held).** A puzzle can know he is carrying the stone without polling. Trial: the event fires for our own placed object, and after save and load.
4. **Our own breakable wall, floor and vine.** A build route through or a way opened by force, all in records. Trial: one destructible piece of ours, its collision before and after.
5. **Updraft and slow fall through po3 velocity and gravity (held).** Shafts, long drops and a current in an air room with no new dependency. Trial: player in a column for ten seconds, third and first person, no jitter, no fall damage, save inside it.
6. **Freeze points on water.** A frost user gets a second way across, which fits "two answers at least". Trial: one scripted ice slab on a frost hit (records), stood on; Frostwalker only if free freezing is wanted.
7. **Weight plate (small plugin).** Lets the player solve with anything heavy, which invites several answers. Trial: ten mixed objects dropped on one plate, twice reloaded, same total each time.
8. **Knock-off and wall-impact damage.** Makes where a foe stands the puzzle. Trial: the mod loads; a shout or power attack off a ledge kills; followers are safe.
9. **Camera pan to the goal.** "He sees the goal first" and hears-and-sees answers. Trial: a three-second path, controls returned, combat interrupting it.
10. **ArgoniaMover, carrying floors (large).** High value, high cost; the order of trials is already in moving-things.md (T3a, T3c, then T10).

## 3. Puzzle mods: what made them good

- **The Forgotten City.** Praise: "The retention of items and knowledge after rewinding time serves as the crux for many of The Forgotten City's puzzles"; complaint: "Occasionally frustrating lack of guidance", and navigation "not always intuitive" ([review](https://www.theouterhaven.net/2021/09/the-forgotten-city-review/), opened; it reviews the standalone remake). A bow that turns solid matter to gold is reported in the original ([snippet](https://wccftech.com/review/the-forgotten-city-unforgettable/)). Lesson: knowledge can be the key; give the player somewhere to look when stuck.
- **Dafydd1's puzzle mods** (The Dark and The Light). The maker's own account ([Bethesda.net](https://bethesda.net/en-US/news/monthly-modder-dafydd1), opened): reuse the game's verbs but fence them (a grille lets telekinesis work and stops the bottles being taken), a reset button, hints on plaques and notes; a spike trap that would not damage reliably and a tilt ball maze were cut. Lesson: fence every free verb, give every loose piece a reset.
- **The Wheels of Lull.** Described as built round puzzle and problem solving in five large dungeons ([UESP](https://en.uesp.net/wiki/Skyrim_Mod:The_Wheels_of_Lull), snippet). [Steam comments](https://steamcommunity.com/sharedfiles/filedetails/comments/419751868), opened: "I hate obstacle courses... They're not" minor; one player stuck on the Rod of Ohm; a fall through the ground. Its carts and tram move themselves by script and boarding is a teleport (moving-things.md). Lesson: jumping courses divide players.
- **Sirenroot** (held, assets only). "climb, dive, solve puzzles, and sprint under timers", water mechanics central ([PCGamesN](https://www.pcgamesn.com/the-elder-scrolls-v-skyrim/mod-tomb-raider-dragon-age), opened); diving, water control and shortcuts ([snippet](https://www.gfinityesports.com/article/skyrim-mod-quest-ayleid-dungeon-sirenroot)). It moves stones and water by `TranslateToRef` (moving-things.md), so its whole method is open to us.
- **Project AHO** (held, assets only). Praised overall; one complaint of "running back n forth" ([snippet](https://nexusmods.com/skyrimspecialedition/mods/15996?tab=posts)). Its flying sphere is disable, move and camera shake, its lifts load doors (moving-things.md).
- **A common complaint** in comments seen by snippet: a hard puzzle with no clue in the world ([example](https://www.nexusmods.com/skyrim/mods/58672?tab=posts)).
- **Vigilant, Glenmoril, Unslaad, Darkend, Beyond Reach, Clockwork:** the searches returned praise for story, quests and combat and no puzzle-specific mechanism or verdict. **Moon and Star, Grey Cowl:** nothing puzzle-specific returned.

## 4. Out of reach, or not worth reaching

- Real reflected light beams: nothing found; fake with switched lights.
- Natural water (sea, lake, river) changing height: no mod found; rooms only.
- People walking or fighting on a moving floor: no case found (moving-things.md).
- Recorded ghosts that replay the player: nothing found.
- See-through portals: none found.
- Stopping the whole world while the player alone acts, reliably: the slow-time mods seen (snippets) need guards against stuck time.
- Shrinking the player: camera faults reported.
- Swinging on ropes and zip lines: nothing found for Skyrim SE.
- "Cannot" here means "no example found by these searches", not proven impossible.

## Recommendations

- Edit `dungeon-design.md` section 4 only after trials: add noise, throwing and held-object events as "once first"; keep "Not to be designed" for beams and natural water; move "current that pushes" and "true weights" to "once first" only when trials 5 and 7 pass. Evidence: the rows above.
- Keep the main-quest rule unchanged (nothing on the only way waits for a plugin or trial).
- Before adding Grab And Throw, check its Nexus permissions and add rows to `mods/dependencies.json` and `mods/sourcing-register.json` (CLAUDE.md).
- Run trials 1, 3 and 5 first: they need nothing new installed.
- Trial telekinesis and grabbing against every carried-stone puzzle: a free verb can skip it (Dafydd1's grille).

Covered: docs/design/dungeon-design.md (sections 4, 6, 7), docs/research/skyrim/moving-things.md, decisions 0002 and 0015, mods/dependencies.json, skse/ (tree, CMakeLists, main.cpp headers), GitHub READMEs and source named above, web searches per mechanism.
Skipped: Nexus, UESP and CK wiki pages themselves (403); installed mod files and vanilla scripts (not on this machine); Reddit threads; Morrowind, Oblivion and OpenMW; no in-game check; decision 0015's licence effects beyond one word.
