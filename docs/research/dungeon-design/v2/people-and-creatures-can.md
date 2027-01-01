# What people and creatures can do (research for the dungeon guide, 2027-01-01)

Research only; nothing in the repo was edited and nothing was tried in the game. The live doc this belongs in is
`docs/design/dungeon-design.md`: section 1 "Only what our game can do" (the NPC tables), section 9 (enemies in puzzles),
section 14 (the wall). No new file is proposed.

## Findings first

1. "A bandit with a board game under his arm" cannot be built. The character idle list holds no under-arm carry and no
   board, dice or card idle, and the furniture list holds no gaming table. What can be carried while walking: a basket, a
   flower basket, a pot, a drinks tray, a torch.
2. A wholly new creature is the riskiest thing a design can ask for. A held mod creature with a mismatched skeleton was
   seen by the owner sliding about as one solid mesh (`docs/phases/nw-03b-walk-2-feedback.md:24`).
3. An ordinary enemy is safe as "stands or walks a round until it notices you". It is not safe once it is fighting:
   nothing measured shows where it goes, how far it follows or when it is back.
4. The wall on rails is buildable from known parts, with the wall moved by our script in fixed steps. A chained enemy who
   both fights and stays on the chain is not shown by anything; he needs the plainer version.

How sure: **Done** (seen in our game), **Skyrim does it**, **Known parts** (records and script, never put together),
**Not known**, **Not found** (searched the lists below, none there; do not write it).

Sources used for the lists (short names in the tables):
- IDLE = `docs/research/dungeon-design/v2/skyrim-measured-beasts.jsonl:282` (every idle event of the people's behaviour, 661).
- FURN = the 234 furniture and marker names in `story/data/sources/assets/registry-vanilla.jsonl` (record type FURN).
- PIP = `docs/research/skyrim/people-in-places.md` (marker counts :188-197). TL = `docs/research/skyrim/town-life.md`.

## 1. People outside a fight

### Doing something on the spot

| A person can be seen | Marker or idle | How sure |
|---|---|---|
| Sitting (chair, bench, throne, ledge, cross-legged) | chair/bench FURN, `SitLedgeMarker`, `SitCrossLeggedMarker` | Skyrim does it (PIP:190) |
| Asleep (bed, bedroll, ground, hay) | `CommonBed01`, `Bedroll01`, `BedrollGround`, `LayDownMarker` | Skyrim does it; we give people sleep packages (`tools/ArgoniaPlaces/Build/People.cs:303`) |
| Leaning (wall, rail, bar, counter, table) | `WallLeanMarker`, `RailLeanMarker`, `CounterBarLeanMarker`, `LeanTableMarker` | Skyrim does it (PIP:191-192) |
| Peeking round a corner | `WallCornerPeekL` | In FURN; who uses it not known |
| Sweeping | `SweepIdleMarker`, `idleLooseSweepingStart` | Skyrim does it (PIP:192) |
| Eating, drinking, reading, writing | IDLE `ChairEatingStart`, `IdleDrink`, `IdleBook_Read`, `IdleChairWrite` | Skyrim does it |
| Cooking, stirring | cooking pot and spit FURN, `IdleCraftingCookingPotAddIngredient` | Skyrim does it (PIP:195-196) |
| Smithing, sharpening, armour bench | forge, anvil, `CraftingBlacksmithSharpeningWheel`, workbench | Skyrim does it |
| Mining, chopping wood, farming, hoeing | pickaxe markers, `WoodChoppingBlock`, `IdleHoe` | Skyrim does it (PIP:193-197) |
| Tanning, alchemy, carpentry, hammering | tanning rack, alchemy bench, `HammerTableMarker`, `HammerWallMarker` | Skyrim does it |
| Warming hands | `WarmHandsIdleMarker` (also standing, crouched) | Skyrim does it (PIP:193) |
| Looking into the distance, browsing, studying | `LookFarMarker`, `BrowseIdleMarker`, `IdleStudy` | Skyrim does it |
| Praying, kneeling | `PrayerIdleMarker`, `BlessingKneelMarker`, `KneelingMarker` | Skyrim does it (PIP:193) |
| Playing flute, lute, drum | `IdleFluteStart`, `IdleLuteStart`, `IdleDrumStart` | Skyrim does it (PIP:194) |
| Searching a chest or table, picking a lock | `SearchChest`, `SearchTableStanding`, `IdleLockPick` | In the records |
| Pointing, waving, laughing, saluting, handing a thing over | `IdlePointClose`, `IdleWave`, `IdleLaugh`, `IdleSalute`, `IdleGive` | In the records; by script, not done by us |
| Wounded on the floor, cowering, surrendering, hands bound | `IdleWounded_01`, `IdleCowering`, `IdleSurrender`, `OffsetBoundStandingStart`, `ShackleWallMarker` | In the records |
| A child playing | `IdleChildPlayDirt`, `IdleChildPlayDoll` | Skyrim does it |

### Holding and carrying

| Thing | While walking? | How sure |
|---|---|---|
| Weapon, shield, bow (drawn or worn) | yes | Done (bow and dagger seen, `docs/design/blocks.md:84`) |
| Clothes and hat | yes | Done (`blocks.md:84`) |
| Torch | yes (`torchEquip` in IDLE) | Seen: night guards' torches (`docs/research/world/nw-118-lighting.md:191`). Each of our guards carries one (`.claude/skills/place-stock/SKILL.md:166`) |
| Basket, flower basket, pot, drinks tray | yes (`OffsetCarryBasketStart`, `OffsetFlowerBasketStart`, `OffsetCarryPotStart`, `OffsetCarryMQ201DrinkTray`) | Skyrim does it (package `CarryAndDropItem`, TL:14); not done by us |
| Bucket | fill and pour markers (`BucketCarryFillMarker`, `BucketCarryPourMarker`) | Skyrim does it; the walk between them is not read |
| Firewood, a log | sawmill and wood pile work (TL:40; `IdleWoodPickUpEnter`) | Skyrim does it at those stations; free walking not known |
| Lantern in the hand | | Not found. The held lanterns are clutter |
| Sack, crate, barrel, a body, anything under an arm or on the shoulder | | Not found (no such idle) |
| Something on the back other than weapons | | Only if a model is made as clothing; none of ours is |

### Moving

| Move | How sure |
|---|---|
| Walk, run, creep, swim | Skyrim does it (`SneakStart`, `SwimStart` in IDLE). They walk only where the walking mesh is (`docs/research/skyrim/npc-ai.md:77-89`) |
| Through doors, including locking and unlocking | Skyrim does it (package flags, PIP:199-203); we set unlock-on-arrival (`People.cs:282-293`) |
| Patrol with stops and a way to face at each | Skyrim does it (`docs/research/dungeon-design/v2/stealth.md:148`) |
| Jump as part of an AI routine | Not known (jump events exist; nothing shows a routine using them) |
| Ladders, ropes, climbing, crawling | Not found |

### Noticing

| They react to | How | How sure |
|---|---|---|
| Seeing and hearing the player | cone, distance, light, noise | Skyrim does it; distances not measured by us (`dungeon-design.md` section 7) |
| A made noise (bone alarm, a scripted noise) | `CreateDetectionEvent` | Skyrim does it (`stealth.md:150-152`); who comes: not known |
| Theft and assault in a lawful place | crime factions | Skyrim does it |
| An ally attacked | AI data "assistance" | Skyrim does it (`stealth.md:154`) |
| A body | | Not known (`stealth.md:156`) |
| A lamp put out, a door left open, a thing gone | | Not found. Only by a script of ours |

### Speaking

| What | How sure |
|---|---|
| Lines when the player talks to them; a greeting | Done (the quest form, `blocks.md:20`) |
| Walking up and speaking first | Known parts, built as a block (`blocks.md:32`) |
| A hello in passing; idle chatter | Skyrim does it (PIP:448-452) |
| A two-person scene | Skyrim does it (PIP:437); our block `play_scene` (`blocks.md:81`) |
| Calling others, combat shouts | Skyrim does it (`dungeon-design.md:183`) |
| A new line only some moment triggers (overheard, mid-action) | Known parts; needs a condition the game can see |

### Doing a thing to the world

| Act | How sure |
|---|---|
| Pull a lever as part of a job | Skyrim does it (the sawmill's lever, TL:40; `Lever_PlayerPush`, `IdlePullChain`). Our tools cannot yet link a lever to a gate (`docs/research/skyrim/moving-things.md:73-77`) |
| Open or lock a door | Skyrim does it (above) |
| Pick up and set down an item | Skyrim does it (`CarryAndDropItem`); not done by us |
| Use a station or seat | Skyrim does it |
| Push a block, turn a wheel, haul a rope, row a boat, fish, weave, mend a net, wash, play a board game or dice | Not found (PIP:465-486 for fishing, weaving, nets) |

### What a designer may write that they cannot do

| Written | Write instead |
|---|---|
| "a man with a board game under his arm" | a woman seated at a table with the board lying on it |
| "two men playing dice" | two men seated at a table, talking, dice on it |
| "carries a sack up the stairs" | carries a basket |
| "holds up a lantern" | holds a torch, or stands under a lamp |
| "climbs the ladder to the loft" | takes the stair |
| "turns the winch", "hauls the chain" | stands at it (lever pull at most) while the script moves the thing |
| "peers through the crack", "whispers in his ear" | stands facing it; says the line |

A board game or other object also needs its own lore check; that was outside this brief.

## 2. Creatures

| Change with no new art or animation | How | Done by us? |
|---|---|---|
| Size | record height, or scale on the placed one (`tools/ArgoniaPlaces/Build/Foes.cs:102`, `tools/ArgoniaPlugin/Heights.cs:23`). `SetScale` may leave collision unchanged ([bellcube](https://papyrus.bellcube.dev/skyrimse/script/objectreference/function/setscale/)) | People yes; creature resize not found |
| Health, level | offsets and fixed level (`Foes.cs:106`, `lane-1.15-creatures.md:116-118`) | Yes |
| How hard it hits | an ability on unarmed damage per band (`tools/newworld/ecology/toughness.py:1-19`) | Yes, placed; `docs/phases/nw-03b-walk.md:45` said not yet seen working |
| Poison or disease on a blow | spells (`lane-1.15-creatures.md:101-110`) | Yes (records) |
| Speed | record `SpeedMultiplier` (`Foes.cs:106` copies it) | Never changed. Whether feet then slide: not known |
| Skin | texture swap on a copy of the record | Not found for creatures; our dressing does it for furniture |
| Faction, aggression, confidence, helping | AI data and factions (`People.cs:375-399`) | Yes for people; creatures keep their author's (`.claude/skills/world-creatures/SKILL.md:93-99`), with a written override allowed |
| Where it waits | its placed spot and a package | Yes |
| What wakes it | Skyrim's `masterAmbushScript`: waits at aggression 0; wakes on touch, a blow, a fight, or an unseen box (`skyrim-measured.md` section 5). The burst is the animation of leaving a piece of furniture, so only bodies that have one | No. Our copier drops ambush packages (`Foes.cs`, "ambush" comment) |
| Sleeping or lying | only if its body has the idle; read its list in `skyrim-measured-beasts.jsonl` | No |

| Needs new art or animation | Risk |
|---|---|
| A new attack, a new move (climb, crawl, burrow, coil round, carry the player) | Not available. Take attacks from the measured lists |
| New mesh on an existing skeleton (a look-alike) | Art work; the mesh must share the skeleton's bones (`tools/newworld/ecology/anim_audit.py:8-9`). Not done by us |
| A wholly new creature (own skeleton and behaviour) | Very high. Our mesh writers write no animation (`moving-things.md:53`). Modders report new behaviour files cannot be made with official tools ([forum](https://forums.nexusmods.com/topic/702503-creatures-with-custom-skeletons-and-animations-to-skyrim), third party). Four held creatures already slid rigid for a skeleton mismatch (`docs/phases/nw-03b-walk-2.md:196`). Do not design one |

### Megalania as a big lizard

Measured: 2.3 x 8.2 x 2.1 m, strongest actor 290 health (`skyrim-measured.md:1254`); runs on the sabre cat's behaviour
(`skyrim-measured-beasts.jsonl:14`); bite and claw blows (`skyrim-measured.md:1330`); held, asset-only
(`mods/dependencies.json:4623`); bound as an ecology kind (`newworld/sources/ecology/bindings.json:936`).

| It should | State |
|---|---|
| Move without sliding rigid | Its graph is the vanilla sabre cat's. Not seen by us on a screen: not known |
| Lie down or sit | The graph has `idleSabreCatLieDownStart`, `idleSabreCatSitStart`, `GetUpBegin` (beasts jsonl:304). How an 8 m lizard body looks doing it: not known |
| Sleep | Lying down is there; a true sleep is not found |
| Wake when approached | Known parts (ambush script or a box that changes its aggression). Not tried |
| Walk to a fixed spot | Known parts (a travel package on the walking mesh). Not tried with a body this long |
| Crawl slowly | No crawl. It has the sabre cat's walk; its speed on this body is not measured |

Plainer version: it lies or stands on its spot and fights whoever comes near; nothing in the room rests on it walking
anywhere.

## 3. Ordinary AI as a puzzle piece

| Behaviour | What is known | Rest a puzzle on it? |
|---|---|---|
| Stands on its spot while nothing bothers it | Skyrim does it (posts, ambush waits) | Yes |
| Walks a patrol with fixed stops | Skyrim does it (`stealth.md:148`). Timing kept after a save, fight or wait: not known (`stealth.md:199, 406`) | Yes if the player watches and then moves; no exact seconds until timed |
| Walks to a marker when told | Skyrim does it (travel packages). Fails silently off the mesh (`npc-ai.md:77-89`). A barricade blocked pathing although the mesh was fine (third party, `docs/research/modding-skills/AUDIT.md:927`) | Only after a walk in that very room |
| Ignores the player and fights nearby | Bethesda's caged-captive settings: Unaggressive, helps nobody, Ignore Combat package (`blocks.md:102`). Without Ignore Combat a nearby fight moved the person off the spot (same line). Once hit: not known (`dungeon-design.md` section 14, "A creature that's meant to ignore the player") | Yes for a person who is never hit; no otherwise |
| Comes to a noise or bait | Events exist; who comes and how far: not known | No |
| Chases or keeps to a leash in combat | Not measured. No source found for a leash | No |
| Goes home after a fight or a search | Not known (`stealth.md:193`) | No |
| Stops being pushed about | `SetDontMove(true)` ([bellcube](https://papyrus.bellcube.dev/skyrimse/script/actor/function/setdontmove/)). Whether it still fights or walks: not known | No |
| Stands on a plate and holds it | To be tried (`enemies-in-puzzles.md` part E) | No |
| Dies | A `death` trigger moves a stage (`blocks.md:25`) | Yes: the safest enemy event there is |

Rule that follows: a puzzle may use where an enemy **is before it has noticed**, and that it **dies**. It may not use
where a fighting enemy goes. This agrees with the owner.

## 4. The wall on rails

### The build, most reliable form

1. **The wall.** One new kit piece of ours that fills the corridor, with moving collision (the animated-static kind that
   vanilla gates and bridges carry, `moving-things.md:87-94`). The rails are a still floor model. It travels between fixed
   stops about 2 m apart.
2. **How it moves.** A script of ours keeps one number, the stop it is at, and moves it one step at a time. Two ways, both
   in the game, to be tried side by side: (a) keyframes inside the model played by Bethesda's generic behaviour graph
   (`moving-things.md:195-198`, not yet built by us); (b) `TranslateTo` between markers
   (`dunPinewatch2stateMover.psc`, `moving-things.md:167`). Risk in (b): forum and wiki-talk reports say collision can
   stay behind or vanish while moving unless the model is a movable, keyframed body
   ([forum thread](https://forums.nexusmods.com/topic/9598113-moving-objects-via-script-translateto/page/4/),
   [CK talk](https://ck.uesp.net/wiki/Talk:TranslateTo_-_ObjectReference), both read as search summaries). The trial settles it.
3. **Speed.** At most 0.6 m a second, because the player creeps at 0.67 (`dungeon-design.md` section 7). A pause at each stop.
4. **The hauler.** On the far side of the wall from the player, so the wall itself stops him coming through and hides the
   player. He walks to the next stop's marker, then the script moves the wall up after him. Each stop puts them back in step,
   so no drift builds up. Pushing it back, the order is reversed. There is no pull or push animation (IDLE): he walks, the
   bar and chain do the telling.
5. **Keeping him there.** The wall behind him and a barred end ahead. No leash by AI is claimed.
6. **The chain.** A rigid draw bar with chain modelled on the wall piece, trailing on the floor, and shackle cuffs on him if a
   held cuff model fits (not checked). A chain that stays joined to a walking body: not found.
7. **The player pushing.** The wall is a thing to press use on ("Push"). One press moves it one stop away from the side he
   stands on. A continuous shove with the player walking is not available.
8. **Stopping it crushing anybody.** An unseen box ahead of each step; if anyone is in it, the wall waits. What a moving
   piece does to a body in its way is not known, so never rely on it.
9. **He dies halfway.** The step under way finishes, the wall stays at that stop, "Push" switches on. His body must not
   count in the box of step 8.
10. **A save or leaving.** The stop number is stored; on load the wall is put at it (as `default2StateActivator` does, and
    Nchardak's water stops on detach and snaps on attach, `moving-things.md:162-164`). The place never resets.
11. **Walking mesh.** It is fixed and does not know the wall (`moving-things.md:69-73`). So nobody on the far side needs to
    path past it, and no follower is relied on.

### Parts, proof, trial, plainer version

| Part | State | Trial | Plainer |
|---|---|---|---|
| A big piece moving between fixed places | Skyrim does it; not by us | both ways of step 2: collision while moving and after load | gates: the wall is a row of portcullises that lift in turn |
| Player creeping close behind it | Not known (no shove or stick seen) | creep, stand and walk against it while it moves | it moves only while he waits in a side niche, then he follows |
| It blocks the hauler's sight | A still wall does (`dungeon-design.md` section 7); a moving one: not known | stand behind it in the light | he has his back to it: he sees nothing behind 95 degrees each side |
| It blocks light and throws a moving shadow | Not known | one shadow lamp ahead of it | switched lit and dark floor pieces (guide section 14) |
| Hauler walking step by step | Known parts | 10 steps each way, save mid-step | nobody hauls: a chain runs into a slot, and he works a lever at the far end |
| Hauler who ignores the player | Captive settings (`blocks.md:102`) | hit him, shout near him | |
| Hauler who fights but stays chained | Not known | | he lets go and fights when he notices (`speaker_hostile`, `blocks.md:87`), the wall stops; or he never fights and is a wretch the player may spare or kill |
| "Push" prompt moving it a step | Known parts | press from both sides | a lever on the wall's face |
| Death stops the hauling | Done for a stage move on death (`blocks.md:25`); the wall part is new | kill him mid-step | |

Honest size: one new moving model, one script, and one trial room. It is the dungeon's one new thing.

## Recommendations

1. Put the two tables of section 1 (doing, carrying) and "What a designer may write" into `dungeon-design.md` section 1 beside
   the player's table, and make the reviewer check every verb against them (evidence: IDLE, FURN).
2. Add to section 9: "a puzzle may use where an enemy is before it notices, and that it dies" (evidence: section 3).
3. Add to section 14: "no new creature; a creature is taken from the measured lists, with what its body does" (evidence: section 2).
4. Trial first, in one room: the wall's two movers, a Megalania lying down and walking, an ignoring person who is hit.
5. For anybody in a design, give race and sex, as the owner asked; this is writing, not an engine limit.

Covered: docs/design/dungeon-design.md (sections 1, 7, 9, 10, 14), docs/design/blocks.md (block tables), docs/research/skyrim/
(moving-things whole; people-in-places, town-life, npc-ai, lane-1.15-creatures in part), docs/research/dungeon-design/
(engine-extensions whole; v2 skyrim-measured sections 5 to 8, beasts data, enemies, enemies-in-puzzles, stealth in part),
.claude/skills/place-npcs and world-creatures in part, tools/ArgoniaPlaces/Build (People, Foes), tools/newworld/ecology
(toughness, anim_audit headers), vanilla asset registry, web searches. The search by plan_find was its map only.
Skipped: game files and NIFs (not on this machine), vanilla Papyrus sources (not on this machine), Creation Kit wiki and
UESP pages (403), story lore, OpenMW, no in-game check.
