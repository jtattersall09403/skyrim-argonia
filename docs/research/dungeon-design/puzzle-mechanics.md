# Skyrim puzzle mechanics: what exists, who owns it, how it is triggered (research for docs/design/dungeon-design.md)

Date 2026-12-29. Researcher: audit sub-agent. No tracked file edited.

## 0. Which live docs cover this, what I confirm, contradict, supersede; the one doc to edit
Live docs: docs/design/dungeon-design.md (the one to edit; no new file), docs/research/skyrim/moving-things.md (what moves, not repeated),
docs/research/dungeon-design/skyrim-guides.md, skyrim-dungeons-measured.md, docs/design/blocks.md (cast trigger 324-332), docs/design/quest-form.md,
docs/phases/nw-magic.md, newworld/sources/magic/{magic,distribution}.json, docs/research/mods/climb-anything.md, docs/research/skyrim/routines-and-locks.md.
Game data (Skyrim.esm, scripts) is NOT on this machine, so no record-level measurement was possible: engine behaviour below is quoted from UESP/CK wiki pages
(named), from source code read (PO3 v6.5.2, FreeClimb 8a48ffe) or marked "to be tried".

Confirmed: climb-anything.md section 1 (surface test) against FreeClimb source (re-read, section 4 below); guide section 6 trigger box >=128 (CK wiki "Bethesda Tutorial Traps and Prefabs": "128 is a good minimum thickness on all axes").
Contradicted / not accounted for in the present guide: see section 3 (twelve items).
Owner's note (2026-12-29): Skyrim's own puzzles are poor and are NOT the model (rotating pillars above all). Every vanilla puzzle below is cited only as ENGINE EVIDENCE of what a trigger can do.

## 1. Master table
State key: IG = in the game (stack row exists, behaviour from documentation/source), DOC = documented (wiki), TRY = to be tried (in game), PLG = needs our plugin/script.
"Hit detection" rows: a script learns of a hit only through the events named; CK wiki "OnHit - ObjectReference": "called when the object reference is hit by a weapon or projectile"; for non-actors akSource may be None for a projectile not fired by a weapon (spell projectile), akProjectile works for Activators; called several times per hit (one per associated magic effect).

| # | MECHANISM | what the player does | build owns it | what triggers it technically | evidence | state | gotcha |
|---|---|---|---|---|---|---|---|
| 1 | Cast a specific spell at a target | casts Magelight/Firebolt/Fear etc. at a sigil | vanilla (Shalidor's Maze) | spell projectile hits an activator; script on it tests the spell/keyword | UESP Skyrim:Labyrinthian; CK OnHit-ObjectReference | DOC | Maze accepts scroll, staff or spell alike; four staves are supplied at the entrance, so no spell is required |
| 2 | School-keyed sigil | any targeted spell of the school | vanilla | school test on the hitting spell | UESP Labyrinthian (Alteration=Magelight, Destruction=Firebolt/any targeted, Illusion=targeted e.g. Fear, Restoration=targeted or Staff of Repulsion) | DOC | wiki notes Healing Hands may not work and Destruction may open the Restoration sigil: the test is loose; our own cast block (ARG_AliasCastEffects.psc, blocks.md:324-332) accepts a School or one Effect but only on a PERSON's alias |
| 3 | Specific spell chooses direction | Frostbite forward, Flames backward | vanilla (Mzulft Oculory) | magic effect applied to the lens object | UESP Revealing the Unseen | DOC | only Frostbite among frost spells works (Frost Breath once); with our spell set (distribution.json) the named spell may not be owned; spell tomes were supplied at the console |
| 4 | Ranged hit on tonal resonator | arrow or any ranged spell in order | vanilla (Fahlbtharz, Arkngthamz) | projectile/spell/shout hits resonator, in order | UESP Skyrim:Puzzles, Fahlbtharz, Arkngthamz | DOC | wrong order spawns automatons; UESP lists shock spells, Blizzard, Fire Storm, runes (indirect), Circle of Protection, powers as working |
| 5 | Shoot orb to lower bars | arrow or ranged spell at standing-stone orb | vanilla (Soul Cairn) | projectile hit on orb | UESP Soul Cairn: "Hitting the orbs with ranged spells or bow shots will lower the bars" | DOC | |
| 6 | Shout/force opens | Unrelenting Force on orb/globe | vanilla (Blackreach) | shout hit event | UESP Blackreach | DOC (NOT for us) | shouts are quarantined: decision 0012:22 "Dragons, shouts, word walls ... do not exist for the player" |
| 7 | Shout-gated speed gate | Whirlwind Sprint through closing portcullis | vanilla (Ustengrav, Dead Drop Falls) | shout | UESP Ustengrav, Dead Drop Falls | DOC (NOT for us) | our equivalent: dodge roll, sprint, Swift Swimmer is only water; a timed gate must be passable on foot |
| 8 | Telekinesis grabs key through bars | holds Telekinesis on item beyond a grate | vanilla (Mzulft master-locked room, Arkngthamz) | Alteration spell lifts a physics item | UESP Telekinesis (Adept Alteration, one item, drops/throws when magicka runs out); Mzulft | DOC / IG (spell in distribution.json) | our plan already uses it: story/design/quests/lines/thieves.md:178-180 (pearl box across water) |
| 9 | Telekinesis lifts item off weight plate | grabs the item on a plate | vanilla traps | plate sees weight removed | UESP Skyrim:Traps ("Telekinesis removes item safely") | DOC | |
| 10 | Thrown object hurts NPC | telekinetic throw | vanilla | physics impact | UESP Telekinesis (thrown objects hurt NPCs a little) | DOC | small damage; not a reliable kill |
| 11 | Detect Life reveals hidden creature | casts Detect Life/Dead | vanilla (Darkfall: outlines a sabre cat in the dark); Odin/Apocalypse; our power Drowned Sight (60 s, through water/mud/walls) | magic effect on the caster | UESP Darkfall; magic.json | IG | reveals only; cannot gate a door without a script on the effect |
| 12 | Light spell vs darkness | Magelight/Candlelight/torch | vanilla (Apocrypha darkness trap 1%/s damage when light level <=30%) | light level of the actor | UESP Apocrypha; CK Actor.GetLightLevel (value 0 to 150) | DOC | GetLightLevel is an Actor function; usable for "stand in light" tests |
| 13 | Muffle / Hide in the Reeds | silent movement | Magic Expanded Muffle; our power Hide in the Reeds (invisibility+muffle 30 s) | actor value / effect | UESP Sneak ("Muffle: A magical effect that reduces or eliminates noise"; Movement noise = (12 + armor weight/2) x 2 if running x Muffle) | IG | |
| 14 | Invisibility | not seen | vanilla/ours | removes sight detection; ends when the caster touches something, casts or uses a weapon (UESP Illusion) | UESP Illusion | IG | not a sound cure |
| 15 | Calm / Pacify | stops a fight | vanilla Illusion, Magic Expanded | effect on target; level-capped (Calm Apprentice target level 9, Pacify Expert 20, Harmony Master 25) | UESP Illusion table | IG | does not work on undead, Daedra, automatons without Master of the Mind; our power Still the Beasts = animals only |
| 16 | Fear / Frenzy / Fury | makes enemies flee or fight each other | vanilla Illusion; Magic Expanded | effect on target, level-capped (Fury 6, Fear 9, Frenzy 14, Rout 20) | UESP Illusion ("Frenzy ... cause groups of enemies to decimate each other") | IG | same exemptions; level caps are against NPC level, i.e. interacts with decision 0035 (nothing is levelled) |
| 17 | Turn Undead | repels undead | vanilla Restoration | keyword test (ActorTypeUndead) | docs/research/magic/how-magic-mods-are-built.md:55 | IG | fails on non-undead |
| 18 | Waterbreathing | breathes under water | Odin tome; Argonian racial; power Swift Swimmer; Lesser Swift Swim | ability/effect | UESP Skyrim:Argonian (constant waterbreathing ability, FormID 000aa01b); magic.json | IG | player may be any of ten races (owner-rulings.md:445): a dry way or a source of breath must exist for the others |
| 19 | Ethereal | passes black water | vanilla (Apocrypha) | effect | UESP Apocrypha | DOC (NOT in our spell set) | not in distribution.json |
| 20 | Paralysis | holds a guard still | Magic Expanded Paralysis Rune; power Breath of Spores | effect | magic.json | IG | |
| 21 | Bound weapon | summons weapon | Magic Expanded | effect | magic.json | IG | a hit with a bound weapon is a weapon hit; nothing special |
| 22 | Summon on plate | summon stands on a weight plate | vanilla traps ("a body, on the plate") | weight | UESP Skyrim:Traps | DOC | we have 12 summons + atronachs; no followers (B-no-companions) so the summon is the only second body |
| 23 | Soul gem in holder | places a filled gem | vanilla (Soul Cairn lightning attractor needs grand/greater gem), Welkynd stone trap (SAMagicTrapNoSoulgem) | gem in activator inventory | UESP Soul Cairn; skyrim-dungeons-measured.md | DOC | soul trap exists in Magic Expanded (Mass Soul Trap) |
| 24 | Transmute / Open Lock | - | not in distribution.json | - | magic.json (no entry) | not in game | lock puzzles stay on lockpicks/keys |
| 25 | Levitate | rises | Magistrate Levitate SE (one placed reward) | effect | magic.json tomes_found.levitate | IG, single reward | not buyable; cannot be a required answer |
| 26 | Elemental runes at range | arrow/spell/shout on a rune | vanilla | rune is hit remotely | UESP Skyrim:Traps ("elemental runes triggered from distance") | DOC | our runes (Magic Expanded Fire/Frost/Lightning/Poison Rune) are spells the player sets, so a placed rune is the quest-side block |
| 27 | Fire ignites oil/gas | fire spell, Fire Breath, dropped torch, fire arrow, shot hanging lantern | vanilla | fire effect/torch touches pool | UESP Traps (fire arrows from SE patch 1.6; flame atronach trail does NOT ignite; gas ignited by any flame incl. a readied flame spell and torch) | DOC | a follower with a torch can ignite and turn hostile (we have none) |
| 28 | Shoot a plate/target | arrow at archery-target pressure plate | vanilla (Dead Drop Falls) | arrow hits a plate | UESP Dead Drop Falls: "shooting the pressure plate with a bolt or arrow will lower the first half" | DOC | a hit holds only for a few seconds on some gates ("raise the gate for a few seconds") |
| 29 | Weight a plate then shoot | drops items/body on plates then shoots | vanilla (Dead Drop Falls) | weight + hit | UESP Dead Drop Falls | DOC | corpses are weight: UESP Traps |
| 30 | Pressure plate | walks on it | vanilla | actor stepping (not limited to player: "followers, NPCs, and sometimes creatures"; skyrim-guides.md) | UESP Traps; skyrim-guides.md | IG | plates cannot be disarmed (UESP) |
| 31 | Light Foot | passes plates | Sneak perk (vanilla) | perk | UESP Sneak ("Light Foot: walking and running does not affect detection" ... avoid pressure plates) | IG if perk tree is kept | defeats every plate-only puzzle; see section 3 |
| 32 | Tripwire / tension cable | breaks it | vanilla | activate, arrow or spell; cable disabled with lockpick | UESP Traps | DOC | one use |
| 33 | Hit event on any object | project script learns an arrow/spell hit | PO3 Papyrus Extender 6.5.2 (in our stack) | OnHitEx/OnProjectileHit/OnMagicHit/OnWeaponHit | repos/po3 Papyrus/Source/scripts/PO3_Events_Form.psc; src/Game/HookedEventHandler.cpp (hook queues for ANY collidee ref) | IG source; TRY on 1.7.104 | arrows hitting non-actors raise weaponHit; spell projectile hitting a non-actor: TRY |
| 34 | Magic-effect-apply on object | learns which spell landed | vanilla OnMagicEffectApply (CK) / PO3 OnMagicEffectApplyEx | MagicTarget::AddTarget; PO3 reads actor targets | CK Talk:OnMagicEffectApply ("fires 12+ times/second for duration effects"; use OnSpellCast or a state delay) | DOC | concentration spells repeat; use a Busy state (our ARG_AliasCastEffects does) |
| 35 | Cast detection from the player | knows a spell was cast | vanilla OnSpellCast | fires once for concentration; not for spells cast by Papyrus; can detect shouts | CK OnSpellCast | DOC | |
| 36 | Scroll, staff, enchanted weapon with same keyword | same result as spell | vanilla | all use the same MGEF/keyword path | UESP Labyrinthian (scroll, staff and spell all work for Magelight sigil) | PARTIAL: proven for Maze; for other families TRY | |
| 37 | Shield bash / power attack on object | bashes a barricade | - | OnHitEx has power/bash/block flags | po3 Papyrus/Source/scripts/PO3_Events_Form.psc (RegisterForHitEventEx flags) | PLG-light (script) | our parry = block + tap (docs/controls.md): the bash flag is TRY |
| 38 | Break a destructible | strikes/shoots/burns | vanilla | OnDestructionStageChanged | CK OnDestructionStageChanged; DamageObject (does not work on unloaded objects) | DOC | destructible state does NOT reset with the cell (CK Cell Reset) |
| 39 | Pull chain / lever | activates | vanilla | Activate | UESP Dead Drop Falls, Faldar's Tooth etc. | IG | 59% of 167 measured dungeons have a lever (skyrim-dungeons-measured.md) |
| 40 | Control cube/key item in pedestal | carries item to a pedestal | vanilla (Nchardak cube, Kagrumez gems) | item in activator container | UESP Nchardak, Kagrumez | DOC | a carried item the player can lose: see section 2 persistence |
| 41 | Barrier removed while holding item | carries item | vanilla xanmeermagicbarrierscript (barrier off while a Vakka stone is carried) | inventory check | skyrim-dungeons-measured.md | IG (data measured) | |
| 42 | Hit-the-root opens | strikes a root | vanilla histrootblockerscript | OnHit | skyrim-dungeons-measured.md | IG | |
| 43 | Lock levels | picks | vanilla | SetLockLevel 1/25/50/75/100, 255 Requires Key | CK SetLockLevel; UESP Lockpicking | IG | "any lock, even Master, can be opened at any skill given patience and picks" (UESP Lockpicking); only 255 is a hard gate |
| 44 | Key from NPC / corpse | steals/kills | vanilla | inventory | UESP Lockpicking; routines-and-locks.md | IG | our doors: tools/places/stock/doors.py W1 none ... W5 Expert; one key per room, in every holder's inventory |
| 45 | Telekinesis can reach a key through a window | - | row 8 | | | | |
| 46 | Noise to lure | Throw Noise (Magic Expanded Illusion) | Magic Expanded | CreateDetectionEvent (CK: "Creates a detection event at this object's location", sound 0 to 100) | CK CreateDetectionEvent; magic.json | IG / PLG for a placed one | vanilla shout Throw Voice is quarantined with shouts |
| 47 | Light/stealth detection | stays in shadow | vanilla | detection value formula | UESP Skyrim:Sneak (Detection Value = -15 + ... x (1 - dist/2500)^2; sound x0.3 without line of sight) | DOC | Actor.IsDetectedBy exists (CK) but has a poke note: ask every second |
| 48 | NPC lured onto a trap | stands them in range of a plate/spike wall | vanilla | NPC set off triggers | UESP Traps ("skull rams/spike walls/slicers can be turned on enemies lured in") | DOC | SPID "NPC Trap Safety" snippets exist but we have no such row |
| 49 | Creatures bound to water | slaughterfish | vanilla | AI | UESP Slaughterfish ("entering deep water forces you to sheathe"; they keep a distance in shallow water) | DOC | cannot be hit when deep; our Underwater Combat mod changes combat in water (owner-rulings.md:200-206) |
| 50 | Dodge roll with i-frames through a trap | dodges | TK Dodge RE + Dynamic Dodge + iFrame generator | iFrame event | mods/dependencies.json | IG | a dart/blade trap passes a rolling player only if the trap uses hit events, not collision: TRY |
| 51 | Parry / riposte | blocks and counters | Elden Parry, Rim Parry | block + attack tap | docs/controls.md | IG | humans and draugr only, third person only |
| 52 | Climb a wall | holds Entry chord at a wall | FreeClimb 0.5.0 | see section 4 | climb-anything.md; FreeClimb src | IG | refuses animated/MSTT/ACTI/FURN and swimming, sneaking, weapon drawn |
| 53 | Wall run | holds run modifier while climbing | FreeClimb | | README.md:36 | IG | 2x stamina |
| 54 | Leap catch | direction + Hop | FreeClimb | | README.md:37 | IG | 15 stamina; not during wall run |
| 55 | Swim, hold breath | enters deep water | Sink Or Swim, Underwater Combat; Argonian waterbreathing | engine swim state | owner-rulings.md:200-206 | IG | Sink Or Swim lets a player in a full heavy set walk the bottom |
| 56 | Carry a thing | picks up and moves a physical item | vanilla activation / Telekinesis; our ArgoniaCarry plugin | | docs/design/save-carry.md | IG | physics clutter carried onto plates counts as weight |
| 57 | Read to learn the answer | a book/note | vanilla/our books | quest `read` trigger (ARG_AliasEffects On=3) | blocks.md | IG | clue must survive save: held in the player's inventory |
| 58 | Observe (a carving, light through a window) | looks | - | no trigger needed | - | IG | the cheapest puzzle, no engine dependence |
| 59 | Order in which things are struck | sequence block | our quest form | | blocks.md (built, unproven) | DOC | |
| 60 | Persistent solved state | puzzle stays solved | our quest form: store in quest stage/global | scripts reset with the cell | CK "Cell Reset" | see section 2 | |

## 2. Findings by area (all sourced)
Spells and hit detection. Vanilla puzzles that read a spell do so through events on activators: Labyrinthian (rows 1-2), Oculory (3), resonators (4), Soul Cairn orbs (5). A script learns that an object was hit via OnHit (weapon or projectile), and for spell projectiles via PO3 OnMagicHit/OnProjectileHit (source read, behaviour on 1.7.104 TRY). OnMagicEffectApply is actor-oriented and repeats 12+ times/second. Our own `cast` trigger works on a person only (blocks.md:324-332; papyrus/ARG_AliasCastEffects.psc).
Weapons and plates: UESP "Skyrim:Traps" says triggers can be hit at a distance by an arrow or Magelight; a body on a plate holds it; plates cannot be disarmed; Light Foot bypasses them; tension cable disabled with a lockpick; oil/lantern/fire list in row 27.
Keys and locks: rows 43-44. The paper-playtest gate tools/playtest/game.py:57,1320 (`LOCK_SKILL = {"novice": 0, "apprentice": 15, "adept": 25, "expert": 50, "master": 75}`) treats a lock above the player's skill as unreachable; UESP says any lock opens at any skill (picks break faster: 2/1/0.75/0.5/0.25 s). Owner-rulings.md:839: a level-one player starts with a pick or two and locks must be easy enough.
NPC behaviour: rows 11-16, 46-49. Followers are forbidden (rulings-index B-no-companions), so every "follower on a plate" and "follower lights the gas" is out; summons remain.
Persistence (CK wiki "Cell Reset", UESP Respawning): cells reset on re-entry after 30 days cleared / 10 days not, or by script Reset() when the player re-enters; not when the Encounter Zone is marked Never Resets; reset: creatures, placed items, doors' state, container contents/locks, traps, script variables; NOT reset: enable state, destructibles, EZ levels, alias-held quest items. Authored containers of the marsh never respawn (landmark-rewards.md:60-62; nw-03-build-helstrom.md:105). So "stays solved" (guide section 4) must be a quest stage or global, not a script variable.
Our systems with file evidence: no followers; no shouts (0012:22); 17 communion powers on the shout key (magic.json); Odin/Magic Expanded/EDM/Apocalypse/Triumvirate spells (distribution.json: 249 spells; by school Alteration 33, Conjuration 48, Destruction 54, Illusion 33, Power 34, Restoration 47); no Levitate in distribution, Slow Time / Teleportation / Night-Eye / Open Lock absent although story/design/quests/spell-groups.md names some (stale); no bonfire, flask, or death-penalty mod row in mods/dependencies.json (death is Skyrim's own: TRY with a documentation source); souls-like combat stack (TK Dodge RE, NASC, DS Movement & Stamina Regen, Elden Parry, Rim Parry, Chocolate Poise, Precision); SKSE plugins ArgoniaCarry, CatchUp, DodgeBuffer, DoorNames, HandState, LocalMap, Naming, Recorder, SignNames.

## 3. Facts that most change the design, and contradictions with the present guide
1. No shouts for the player (0012:22): every vanilla shout-solved puzzle needs a spell/power/dodge equivalent. The guide does not say this.
2. No followers (B-no-companions): plates, gas and switches cannot rely on a companion; summons are the only second body.
3. Any lock opens at any skill (UESP Lockpicking); only Requires Key (255) is a hard gate. Our paper playtest (game.py:57,1320) contradicts this; the guide's "somebody who picks locks" answer is not skill-gated.
4. Shalidor's Maze is the model for spell-gated doors: school-keyed, scroll/staff/spell accepted, staves supplied, bypass available.
5. Single named spells (Oculory Frostbite/Flames) are fragile: our spell set differs from vanilla and spell-groups.md is stale against distribution.json; gate by school or effect keyword with a supplied item.
6. Object-hit detection needs PO3 events (in stack, source read); our cast block works only on persons, so a "hit the thing" block is new work.
7. Distance triggering is native: arrows, Magelight and spells set off plates, cables, runes (UESP Traps), so every plate puzzle has a ranged answer unless built against it.
8. Light Foot defeats every plate-only trap; bodies and corpses weigh plates down.
9. Cell reset restores doors, locks, containers, traps and script variables but not destructibles and enable state; solved state belongs in a quest stage.
10. Vanilla trap damage tables scale with player level (UESP Traps: elemental rune 45-120 etc.) which conflicts with decision 0035; use our own flat-damage hazards, to be measured.
11. Player may be any race: Argonian waterbreathing is racial; underwater routes need a dry alternative or a breath source (Waterbreathing via Odin, Swift Swimmer, Lesser Swift Swim).
12. FreeClimb: surface test is by collision layer only; it refuses animated things, swimming, sneaking, weapon drawn, mounted (section 4): climbing is a controllable access tool.
Contradictions in our own docs: spell-groups.md vs distribution.json; game.py LOCK_SKILL vs UESP; guide trap damage vs 0035.

## 4. FreeClimb as a puzzle and access tool (added at the coordinator's request)
Source: github.com/Eelta/FreeClimb at 8a48ffe (2026-10-10, the pinned 0.5.0); README.md, config/FreeClimb.ini, src/Core.h, src/Plugin.cpp; docs/research/mods/climb-anything.md.
- Stamina drain: [Stamina] Enabled=1, MovingPerSecond=10, HangingPerSecond=0, RequiredToGrab=12 (config/FreeClimb.ini:39-43); Core.h:87 `drain=10, hangDrain=0, startStamina=12, mantleCost=12`. Moving costs drain x dt, doubled when wall running (Core.h:990 `cfg.drain*(running?2:1)*dt`; README.md:44 "wall running costs twice as much"). Hanging still costs 0 (hangDrain=0).
- Discrete costs: mantle 12 (Core.h:1057,1072); manual leap catch 15 (hopCost, Core.h:1095,1099); wall-run obstacle jump or eave/recessed transfer 30 (Core.h:1123,1126,1212-1224); wall-run obstacle jump while climbing costs drain x (2 running) x dt (Core.h:800). Grab needs stamina >= 12 (Core.h:439, AttachFailure::stamina).
- At zero: not a fall. `staminaResting = stamina<=0 || (wasResting && stamina<max(1,startStamina))` (Core.h:637): the climber is held on the wall ("resting until stamina recovers", Core.h:638-642) and resumes only once stamina reaches 12. A low-stamina notification fires at <=20 ("FreeClimb: low stamina - rest on the wall to recover", Plugin.cpp:1348, setting LowStaminaNotifications=1).
- Regen while hanging: the mod only subtracts (ModActorValue kDamage, Plugin.cpp:1347) and contains no regen code (grep over src/ for regen/StaminaRate: none). Whether the game's regen runs while attached is engine behaviour, TO BE TRIED in the game; the notification text and README ("Release movement keys: rest against the wall", README.md:39) say rest recovers, rate unmeasured. Our DS Movement & Stamina Regen changes the regen rate (mods/dependencies.json).
- Equipment and encumbrance: no reference to armor, equipment, carry weight or encumbrance anywhere in src/ (grep: empty). Climb cost is the same in any gear. Sink Or Swim is a separate mod acting only in water. Our own weight rules would be a fork/plugin rule (climb-anything.md section 2: "Wet slip, burden stamina ... are Core.h/Plugin.cpp rules, also fork").
- From water: refused. Attach gate requires `!state->IsSwimming()` (Plugin.cpp:704, diagnostic "player swimming" Plugin.cpp:734). Wading in water that is not the swim state: TO BE TRIED (swimming state starts at deep water).
- Other gate refusals (Plugin.cpp:702-742): dead, kill move, mounted, weapon drawn, knocked, sitting/sleeping, sneaking (unless ClimbSneakEnabled), movement controls disabled, synced animation, SkyParkour, animation-driven movement, TDM target lock. (Weapon drawn is not in climb-anything.md: new.)
- Surfaces refused (climb-anything.md section 1, re-confirmed in Plugin.cpp:439-492): collision layers other than Static, Ground, Terrain (plus Trees/Clutter/Ward/Props when tree or STAT base and fixed); AnimStatic, Transparent, NonCollidable, Debris, Biped, Water, Trigger, doors; moving things; MSTT/ACTI/FURN; ActorZone triggers ignored. Face must be steeper than 45.6 degrees (MaxNormalZ=0.70, clamp 0.2-0.75), ~10 units wide, with probes at four heights; no height cap; reach 110, snap 60.
- Per-surface or per-area forbid: no ini key, keyword, region or cell setting exists (config/FreeClimb.ini lists every key; README.md has no such section). The only way is the surface's own collision: build the surface as AnimStatic (2) / Transparent (3) layer or a non-STAT base, or give it no collision, or slope it under 45.6 degrees (below which the player walks), or a lip/overhang beyond the 140-unit top-out; or add a rule in a fork (Plugin.cpp:484-492 is where `stable` is decided). Interior behaviour: layer-based, so no reason for a difference; TO BE TRIED in an interior.
- Defaults (config/FreeClimb.ini): Enabled=1, JumpToAttach=1, AutoMantle=1, ClimbSneakEnabled=0, WallRunEnabled=1, UpSpeed=100, DownSpeed=78, SideSpeed=82, WallRunSpeed=379.5, Reach=110, GrabMaxSnap=60, GroundJumpHeight=88, MaxNormalZ=0.70, Stamina as above. Controls: Entry W+A+D+Space, RunModifier Shift, Hop Space, pad Entry LB+Y, Hop Y, Drop B (our docs/controls.md maps them differently).
Design consequences: climbing is stamina-only and unmetered by gear, so its limiter is the height (10 stamina/s at speed 100 units/s = about 0.1 stamina per unit; the player's maximum stamina decides the height of a single hang-free climb, rest on the wall to extend); a climbing route can be made mandatory (cliff steeper than 45.6 degrees on Static layer) or forbidden (AnimStatic layer) per piece. All figures "per unit" are arithmetic from the defaults, not a measurement of play.

## 5. Mechanics that do not exist but a small script or plugin of ours could add (difficulty)
| mechanic | how | difficulty |
|---|---|---|
| "Hit the thing" block (arrow/spell/bash on an object advances a quest) | Papyrus on the object with PO3 OnHitEx/OnProjectileHit; or a new trigger in the quest form (ARG_Alias* On=10) | small Papyrus once PO3 events are tried on 1.7.104 |
| School/keyword-keyed sigil that accepts spell, scroll or staff | OnMagicHit + keyword test on the effect | small |
| Burn/light a brazier by any flame (spell, torch, fire arrow) | OnHit/OnMagicHit + flame keyword | small |
| Timed gate that stays open while a plate is held | plate + OnTriggerEnter/Leave (can arrive out of order, CK OnTriggerEnter) | small, needs a guard state |
| Light-level gate (stand in light) | Actor.GetLightLevel poll | small, polling cost |
| Sound-gate (be heard) | CreateDetectionEvent from a trigger | small |
| Weight-sensitive plate counting carried items | OnContainerChanged + weight sum | small |
| Floor that carries the player (moving platform) | ruled by P-moving-things-allowed-sparingly: needs our plugin | hard (plugin) |
| Climb-forbidden surface by area/keyword | fork FreeClimb at Plugin.cpp:484-492 or build with a non-climbable layer | small by data, medium by fork |
| Climb stamina scaled by carried weight | fork Core.h/Plugin.cpp | medium |
| Persistent solved state | quest stage/global written by the block | small |
| Shield-bash or power-attack on an object | OnHitEx flags; bash flag needs trial with Elden Parry | small to medium (TRY) |

## 6. Mark of claims checked
- "Labyrinthian fire/ice sealed doors": FALSE as stated; it is school-keyed sigils (UESP Labyrinthian).
- "Oculory fire and frost": VERIFIED (Frostbite forward, Flames backward; UESP Revealing the Unseen).
- "Bloodskal spell puzzle": FALSE as found (pull-chain hidden door).
- "Nightcaller telekinesis": FALSE as found (barrier removed by quest Dreamstride; grate by handle).
- "Hall of the Vigilant puzzle": FALSE (locked chests). "Azura's Star puzzle": FALSE.
- "Meridia beam": VERIFIED as beam and pedestals; no spell needed (UESP Kilkreath).

## Recommendations (evidence in section above)
1. Edit docs/design/dungeon-design.md only: add a "What our game gives a player" paragraph (no shouts, no followers, powers on the shout key, any lock at any skill) with 0012:22, B-no-companions, game.py:57.
2. Fix game.py LOCK_SKILL if the playtest is meant to model UESP lockpicking.
3. Refresh story/design/quests/spell-groups.md against distribution.json.
4. Try PO3 OnHitEx/OnProjectileHit on a placed activator on 1.7.104 before any block depends on it.
5. Try FreeClimb in an interior, from wading water, and the regen rate on a wall (the three TO BE TRIED points of section 4).
6. Measure vanilla trap records for level scaling before using any vanilla trap record (0035).

Covered: docs/design, docs/research/{skyrim,dungeon-design,mods,magic}, docs/decisions 0012/0035/0042, docs/rulings-index.jsonl, newworld/sources/magic, mods/dependencies.json, tools/playtest, UESP/CK wiki pages, PO3 v6.5.2 source, FreeClimb 8a48ffe source · Skipped: Skyrim.esm and vanilla scripts (not on this machine), Nexus mod pages (403), in-game trials (no game running).
