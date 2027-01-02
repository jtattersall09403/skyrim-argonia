# What a minor place may promise: engine facts (measured 2026-12-24)

For writers of place records. Verdicts: YES / NO / ONLY SO. UNMEASURED = not provable from files or documentation; follow the "so write" line, which does not depend on it.

Live docs: docs/design/province-silhouettes.md section 4 (water), docs/design/blocks.md.

Sources: "esm" = own reader over the owned skyrimse/Data and the MO2 mods; "exe" = static setting values read from SkyrimSE.exe's data section (check: fJumpFallHeightMin reads 600 in exe and esm). Load order = MO2 profile NewWorld + out/newworld/plugin/ArgoniaNewWorld.esm. Proven shapes = tools/questform/provingground/proven.json. 70 units = about 1 m.

## 1. Fighting in water

**1a. Player attacks, blocks, shoots, casts while swimming: ONLY SO (records allow it; never seen in our game).**
- Vanilla: NO. Race flag "No Combat In Water" is set on all playable races (esm RACE 013740-013749); CK wiki Race: "The Actor cannot attack or cast spells while swimming" (https://ck.uesp.net/wiki/Race, quoted through web search; direct fetch 403). Measured in game before the mod: "they swim and cannot swing" (docs/research/skyrim/lane-game-8.md:68).
- Our load order: underwater-combat's SinkOrSwim.esp clears that flag on every playable race (ArgonianRace 013740 flags 0x50a08143 against vanilla 0x50a08943); no later plugin overrides them. Its clip folders hold 1H, 2H, dagger, dual, shield, bow and magic-cast clips. Our rows: mods/dependencies.json underwater-combat ("the player and NPCs attack and cast while swimming"; without MCO the player's own attack clips play); docs/owner-rulings.md:206-209.
- Shouts, powers, scrolls, drinking potions while swimming: UNMEASURED.
- So write: "things in the water attack you, and you may fight back there", but never make a swimming hit, shot or cast the only way to anything; give every water fight a dry ledge or a way past.

**1b. Creatures attacking a swimming player: ONLY SO (only the races without the flag).** esm RACE flags, ArgoniaNewWorld.esm:
- Swim only, can attack in water (they cannot leave it): slaughterfish (vanilla 013203), crocodile (KotM CrocodileWater; HTBM saltwater), mud shark, ripper eel, sea drake, sharks, megalodon, leviathan spawn, anglerfish, goliath grouper, sabertooth salmon, tuna, blue whale. (Flag only: whether a harmless kind is aggressive is its own record.)
- Swim and walk, can attack in water: land dreugh (mihail, both colours), leeches, megalania, serpent (HTBM), swamp leviathan, kraken, mudcrab, spider crab, snails, gorgon, Jimasu.
- Cannot attack in water: wamasu (HTBM flag set; KotM wamasu cannot swim at all), KotM land crocodile (flag set), Naga race, ancient Argonian race (An-Xileel people, 26 bases), frog, lizard, jaguar, mud runner, giant centipede.
- There is no sea-form dreugh base in ArgoniaNewWorld.esm: only the land dreugh.
- Argonian, Dunmer and other playable-race people can fight in water (same override as the player).
- So write: "slaughterfish / crocodile / dreugh (land dreugh, which swims) / leeches in the water". Never "a wamasu that fights you as you swim". Never "a sea dreugh".

**1c. Creatures walking the bed of a flooded room: ONLY SO, unproven.** CK wiki Race: an actor without Swims "can't swim, but may still be able to pass over areas of deep water without swimming" (ck.uesp.net/wiki/Race); creature races with swim=0 (skeletons, KotM wamasu, voriplasm) are that case. Vanilla lays walking mesh on flooded beds (NchuandZel02 055215; BrokenOarGrotto01 0BA599). How one paths and attacks under water in our game: UNMEASURED.
- So write: "the dead lie on the floor below" or a swimmer guards it; do not promise a walker fighting you on the bed.

Also: Sink Or Swim, which Underwater Combat needs and brings, slows you by depth, and a full set of heavy armour sinks you to walk the bottom (dependencies.json sinkorswim-1.7.104). Read in its source, github.com/LXIV-CXXVIII/Sink-Or-Swim `src/main.cpp`, commit be15cdb: once 0.69 of the body is under water it gives the actor its sink spell (`SinkOrSwim.esp` 000D69). While that spell's effect is active it clears the actor's swimming state and sets gravity to 0.2, so they go down slowly and walk. When it isn't active they swim as usual. It runs for every actor, not just the player. Which pieces make the effect active is a condition in the plugin, and `mods/README.md` says four pieces of heavy armour. UNMEASURED: the 1.7.104 rebuild's own code, that condition in Underwater Combat's edited plugin, and the whole thing in our game.

## 2. Breath and diving

**Breath: ONLY SO (short).** exe defaults fActorSwimBreathBase 10.0 s, Mult 0.5, Damage 0.2; Skyrim.esm overrides Mult 0.2 (097F49) and Damage 0.08 (097F48); no plugin in our load order changes them. CK wiki: Base = seconds, additive; Damage = fraction of health lost per second drowning (0.08 = about 12 s from full to dead). The exact total (how Mult adds to the 10 s) is UNMEASURED.
**Argonian: YES, unlimited.** RaceArgonianWaterbreathing 0AA01B (permanent ability) on RACE 013740. Others: potions 15-60 s (ALCH 03AC2E-03AC31), spell 60 s (05D175).
**Swim speed: ONLY SO.** NPC_Swimming_MT: forward 80 units/s walking, 370 running (1.1 and 5.3 m/s); neither Argonian nor Nord race overrides it. How much Sink Or Swim's depth slowdown takes off (it is in its DLL): UNMEASURED.
**Fair dive for a non-breather: 10 m (700 units) from air to air** on anything required: 8.8 s even at the walking 80 units/s, under the 10 s base; 1.9 s at 370.
- So write: "a short dive" (10 m or less) on any required way; longer flooded ways need air pockets every 10 m, or are optional "for one who breathes water". The open sea has no air pocket (section 4).

## 3. Low gaps and crawling

**Sneaking to pass a lower gap: NO.** Vanilla's character capsule does not change when you sneak; Dynamic Collision Adjustment exists to add that (https://www.nexusmods.com/skyrimspecialedition/mods/76783: adjusts the controller while sneaking and swimming so you fit under things; https://deepwiki.com/ersh1/DynamicCollisionAdjustment, read through web search). No such mod is in mods/dependencies.json or the NewWorld modlist.
- Capsule height: 116 units x race height (skeleton.nif, tools/places/reach.py:29-32): Wood Elf/Imperial 116, Argonian 117, Nord 119.5, Orc 121, High Elf 125. Width 41 (reach.py:25-28). NPC walking mesh: agent height 128 (tools/navmesh/params.py:10).
- So write: openings are at least 128 units (1.8 m) high for player and NPC alike. Never "crawl", "squeeze under", "only if you crouch". A low swim-under or a hatch (load door) is the substitute.

## 4. Quest and place blocks

| Wanted | Verdict | Block and status | So write |
|---|---|---|---|
| Activator that plays a sound | ONLY SO | A held activator with its own activation sound (ACTI VNAM; 49 in Skyrim.esm have a sound, e.g. dunValthumeOrganJar 08EC29) placed by record. Quest row op 58 PlaySound plays once, at the player, not from the thing: not in the proven set | "the thing sounds when touched" only for a thing that has a held sound; a chosen note or tune per thing = new block owed (vanilla: DLC01dunDBChime 008483:Dawnguard) |
| Things pressed in a set order open a door | ONLY SO | `sequence` block + unlock_door (blocks.md:28, 298-308). Built, UNPROVEN (MN15 is its proof; no shape in proven.json; unlock_door is pg06). Needs a quest record. Strikes make no note of their own | "strike/pull them in the order X told you; a wrong one resets and wakes something out of sight". Levers/bars held: NorPullBar01 098668, GenPullChain01 026858 (Nordic models: swap) |
| Sluices that raise or drain water | ONLY SO | Vanilla: DLC2dunNchardakWaterPlane.psc, in one closed room. New block owed, walked once ([moving things](moving-things.md), section 5) | "the hall drains by a man's height when the gate is lifted", inside only; never a lake, river or sea |
| Drum beaten, the seated dead stand | NO as written (new block owed) | No linked-ref/activate-parent/actor script is written by our place layer; the quest form refuses switching anything on in the same cell as the thing used (tools/questform/rules.py:1108-1117, `away`). Vanilla: masterAmbushScript.psc on an actor in furniture, woken by a linked trigger (ACTI XAPR: 2,792 activator refs carry activate parents) | "something stirs in the far hall" (switch_on out of sight, proven switch_on pg08/pg09), or dead that are already up and waiting; "walk in and they rise around you" uses the arrive trigger (switch_on on arrival is allowed; arrive marker pg20) and they appear, not stand up |
| Egg's light goes out and a creature appears | ONLY SO | Not on the take itself (same `away` rule). On walking into a zone: arrive (pg20) + switch_on creature (pg08) proven; switching a light off is engine-normal (370 LIGH refs in Skyrim.esm carry an enable parent) but not a proven shape | "as you come near, the glow is gone and something is there". Not "as you lift the egg" |
| Lights on/off when the player enters | ONLY SO | arrive + switch_on/off of a light; proven switch shapes are activator (off), person and creature (on) only | May write it; it is a new shape to walk once |
| Sound that stops when the player enters | ONLY SO | Same, on a sound marker (22 SOUN refs in Skyrim.esm have an enable parent); not a proven shape | May write it; new shape to walk once |
| Whisper louder as you near | YES (by record) | Looped sound marker: QSTWordWallWhisper2DLP 021704, output model full within 150 units, silent past 2100 (30 m) | "a whisper that grows as you near" |
| Worn item with a constant effect | ONLY SO | Place a held enchanted item, or template_item (our renamed copy keeps the template's enchantment, QuestForm.cs:800-835). A chosen new enchantment = new block owed | Name an effect vanilla already puts on that kind of item |
| Worn item with a daily power | NO (new block owed) | Vanilla does it only by script (Ring of Hircine). teach_spell (proven pg08) of a load-order power or a power of ours does a once-a-day power | "it teaches you a power", not "the ring holds a power" |
| Unique spell tome | ONLY SO | A held tome placed by record works; a tome of our own spell exists only as authored in Argonia.esp (ARG_SpellTomeLesserSwiftSwim 900062); template_item strips a book's spell (QuestForm.cs:831) | "a tome of <existing spell>"; a new spell is magic-lane work owed |
| Weapon with fire damage | YES | Held record, e.g. DA09Dawnbreaker 04E4EE, or any "of Embers/Scorching" weapon; template_item keeps it | "a blade that burns" |
| Vision: screen effect, teleport elsewhere and back | NO (new block owed) | fade is proven (pg15); no quest row moves the player (only ARG_QF_MQ101 and FastTravel). Vanilla: DA16 Waking Nightmare (DA16QuestScript DreamISMD, DA16DreamwarpTriggerScript Game.GetPlayer().MoveTo) | Vision told by fade to black and messages (fade + show_message, proven), no travel |
| Illusion wall walked through | ONLY SO | A mesh with no collision is walked through (74 of 312 BM&V rock meshes have none, docs/research/mods/climb-anything.md:60-62); the placer is told never to pick them, so it is a new block owed (a deliberate no-collision piece). NPCs have no mesh through it | "a curtain of roots/reeds/falling water hides the way" (nothing solid there) |
| Chest opened under water | YES | Skyrim.esm places them: PurewaterRun01 0C9AA1, 0C9AA2 (96 containers under water in vanilla, underwater note section 5) | "a chest on the bottom" |
| Door used under water | ONLY SO | Auto-load door on a flooded floor exists (FortNeugrad02 025094); activated doors with water to the waist exist. A door activated while swimming: UNMEASURED (section 4 "tried before it is built") | Door above water or waist deep; or a hole you swim into within one cell |
| Read text on a stone or note | YES | Note/book: trigger use:read:book proven (pg05). Stone: activator + use + show_message, both proven (pg09, pg01). A plain note needs no block | "a carved stone you can read" |
| Fast travel by rootworm | ONLY SO | Travel service built (tools/places/build.py:2990: a root-tender's line, fade, FastTravel); not yet seen in game. A Hist at both ends and a tender (travel-network.md:24); the worm does not come up through a sap pool (owner-rulings.md:288) | "a root-tender here calls the worm", only where the place record gives rootworm-stop |

## 5. Climbing and falling

**FreeClimb: ONLY SO** (author's source, as read in docs/research/mods/climb-anything.md:17-35, and our FreeClimb.ini). No in-game log of a climb in our world exists: UNMEASURED in game.
- Climbs: fixed collision of layer Static, Ground, Terrain, Trees (and fixed STAT clutter/props); faces steeper than 45.6 degrees; at least about 10 units wide and not jagged; no height cap, stamina 10 per second moving (0 hanging), 12 to grab, up 100 units/s: 100 stamina climbs about 1,000 units (14 m) without a rest.
- Refuses: anything animated-static, transparent-layer (small gates, fences), moving or clutter MSTT/ACTI/FURN, meshes with no collision; never while swimming, sneaking or mounted. Bars and spikes fail its support test, so a rung ladder is not to be relied on. NPCs never climb (player mod).
- Ladders: no ladder mod is in the NewWorld profile (EVGAnimatedTraversal is not loaded). The working "ladder" is the hatch pair FarmBTrapdoor01/02 0E9E07/8, a load door (blocks.md "A room below a hatch").
- Stairs: walkable up to 45 degrees (CK walkable angle, tools/navmesh/params.py:9); steeper needs climbing. Rope bridges: a fixed piece with collision and walking mesh is just floor; it does not sway.
- Falling: damage starts above 600 units (8.6 m), ((h-600)x0.1)^1.45 (GMST fJumpFall* measured; UESP Skyrim:Damage). Into moderately deep water: no damage (https://en.uesp.net/wiki/Skyrim:Damage). The least depth: UNMEASURED.
- So write: climbs are rock, trunk, root or wall faces, optional or with a second walking way for anything required; "leap down into deep water" only into a pool deeper than a person is tall by half again (200+ units, 3 m), and give it a walk-out ramp or steps (FreeClimb cannot start from swimming).

## 6. What may move in a static place

**YES** for these held looping pieces (esm record; NIF read from the BSA for its controllers):

| Moving | Record |
|---|---|
| Falling water | MSTT 02BCC8 FXWaterfallThin2048x128; 105CC2 FXWaterfallThin2048x512 |
| Chimney smoke | MSTT 0B09ED FXSmokeChimney02 |
| Flames and embers, with sound | MSTT 04318B FXfireWithEmbersLogs01 |
| Water wheel | MSTT 0F3E42 FarmLumbermill01WaterWheel01 (mist MSTT 0B09EE FXMistMillWheel01) |
| Windmill sails | ACTI 0D2656 FarmhouseWindMill; MSTT 0FC611 FarmhouseWindMillFan |
| Cloth banners and pennants | MSTT 10E15C ArkayBanner01; 0DEE46 CityBannerWhiterun01Inside; 01ECE8 WHoldflag05red (heraldry is Nordic: our texture swap needed) |
| Circling birds | MSTT 0EF93F FXTG09NocturnalBirds (made for one quest's look; place as tried once) |
| Hanging sign on a hinge | MSTT 096270 SignWRBanneredMare01 (physics hinge; whether wind alone moves it UNMEASURED) |
| Moored rowboat bobbing | MSTT 089D2B ShipRowBoatAnim010000 |

**NO**: no swaying-lantern movable static was found in Skyrim.esm; bridges, winches, bells, lifts, gates, rising water and any new animated piece of ours are not held looping pieces: what each can do and what is owed is in [moving things](moving-things.md).
- So write: water falls, smoke, fire, a turning wheel or sail, cloth that stirs, glowing things that stand still. Lanterns "hang and glow", not "swing".

## 7. People

- **Sit, sleep, work in interiors reached only through waist-deep water: ONLY SO.** Vanilla has waist-deep arrivals with people beyond (RiftenJail02 46 units, FortSnowhawk02 41) and walking mesh under water; no vanilla bed, chair or shop stands in water deeper than the waist (section 4). Our flooded interiors are not built yet, so NPCs wading them is unproven in our build. So write: they live and work on dry floors or decks, and wade to get there; nobody works swimming.
- **NPCs on ladders: NO** (walking mesh stops at 45 degrees; they use load doors, hatch doors among them). Climbing: NO. So write: every resident's way is floor, ramp, stair (45 degrees or less) or a door/hatch.
- **NPCs on rope bridges: YES** where the bridge is a fixed piece with walking mesh, at least 41 units wide, 128 clear above.
- **Talking through a hatch: NO** through a closed load hatch (the other side is another cell). **ONLY SO** through bars or a grate in the same cell: a held person who speaks first on nearness within 260 units (blocks.md:32, ref.held pg37); the player does not aim at them through collision. So write: "a voice from behind the grate calls to you", not "you question them through the hatch".
