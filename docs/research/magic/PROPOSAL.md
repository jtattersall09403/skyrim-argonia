# Magic in Argonia: the proposal

Rewritten whole on 29 November 2026 to your feedback in issue #108 ("Magic proposal feedback"). This is one proposal,
not a menu of options. It joins the two you leaned towards: **communion** is the native heart of it (each living Hist
gives a power for a deed done for its people), and the **deep marsh** breadth (Argonian destruction and conjuration,
enemies who cast, native sellers in every culture, spellmaking) comes almost entirely from other people's spell mods,
curated and placed by us. We author only what no mod has: summons of our own marsh creatures, three sludge spells and
the communion powers themselves.

The evidence sits beside this page: [stack-inventory.md](stack-inventory.md) (every spell the game holds today),
[what-the-plan-already-says.md](what-the-plan-already-says.md) (every spell, seller and blessing our stories and
place records already promise), [how-magic-mods-are-built.md](how-magic-mods-are-built.md) (how spell mods work) and
[lore-of-marsh-magic.md](lore-of-marsh-magic.md) (the lore, culture by culture, rewritten to agree with this page).

**Words used below.** A *record* is one entry in the game's data. A *tome* is the book that teaches a spell. A *power*
is used from the shout button, here once a day. A *dependency* is a mod the player downloads and we build on. Our *patch
plugin* is a file of our own records that changes or uses another mod's records without copying them. *SPID* is
Spell Perk Item Distributor, already in our stack, which hands spells to kinds of people by a text file. *Hist*: the
great thinking trees. *Tree-minder*: the Argonian who tends a village's Hist. *Sisei-Xul*: our Argonian order of
healers, makers and grave-singers.

## 1. In short

1. **One magic, five schools**, with a native tradition and a foreign one side by side in every school. Argonians sell
   and teach lightning, poison, rot, water, stone, healing, cures, hush and stillness; Dunmer and Imperial mages sell the
   classic fire, frost, shock and atronachs.
2. **Six mods are added** to Magic Expanded, which we already hold: Odin, Apocalypse, Triumvirate, Elemental
   Destruction Magic Redux, the alchemy overhaul you named (CACO) and Fourth Era Spell-Crafting for spellmaking. We use
   a chosen part of each, about 150 spells in all; the rest are never sold, placed or given (section 3).
3. **Mark and Recall** come in at Morrowind's level: an Apprentice spell for about 40 magicka each, sold by foreign
   mages (section 6).
4. **Seventeen Hist trees** each give a power for one small quest of their own, each a different kind of deed, learnt
   with the shout-learning look and sound (section 8).
5. **We author 32 things only**: 12 summons of marsh creatures, 3 sludge spells and 17 communion powers, each designed
   the way Bethesda designs a spell (section 11).
6. **You have already approved** filling the gaps in what the plan holds (#108). What is left for you is four calls at
   the end (section 14).

## 2. What is approved already, and what this adds

You approved filling the gaps in what the plan already holds (#108). That covers: each planned seller's actual sheet,
sellers for the cultures that have no magic, a Destruction seller, Master-level spells, the final fight's helps, and the
endings' strong and lost blessings. Everything the plan already names stays as it is, with its names: the Sisei-Xul's
Stoneflesh, Detect Dead, Waterbreathing, Circle of Protection, Poison Spray, Paralyze and Sun Fire; the Shadowscales'
Muffle, Night-Eye and Invisibility; the Lampbearers' Calm, Throw Noise and Clairvoyance; the Eelskins' Telekinesis; House
Cardruhn's necromancy; the 15 Hist blessings; the three ending powers.

New in this page, for you to pass: the six mods; the curated sheets; Mark and Recall; the 32 authored records; the 17
communion deeds and their learning moment; enemies who cast; the ecology changes of section 7.

## 3. How we use other people's mods

**The method.** A chosen mod is a dependency the player downloads, like every mod in our stack. Our patch plugin, built
from Spriggit records like the rest of `plugin/`, then does four things: it puts the chosen tomes on our sellers' sheets
and in our loot; it changes a level or a cost where the lore or Morrowind asks for it; it makes our own powers and
spells that point at the mod's effects; and it leaves everything else alone, so an unchosen spell is simply never sold,
placed or given. The few mods that slip their tomes into Skyrim's loot lists by a start-up quest have that quest put on
our vanilla-shutdown list (`mods/allowed-quests.json`, decision 0012), so their tomes never turn up. Nothing of theirs is
copied into our repository or our files, so decision 0003 is kept and no author's grant is needed: this is how every
patch on Nexus works.

**Permissions.** The Nexus API gives a mod's description but not its permissions tab, and the site refuses our fetch of
the page (HTTP 403). So the table gives what each description says, word for word where it says anything. None of our
uses needs more than "the player downloads it", which every author allows by publishing. Each adopted mod gets its row
in `mods/dependencies.json` and its credit in `mods/sourcing-register.json` when it is first laid.

**Our pinned game version** (1.7.104 with SKSE 2.3.1, decision 0002; `mods/README.md`). A mod of plugin and scripts only
runs on any version. A mod with an SKSE plugin (a DLL) must be shown to load on 1.7.104 from its own log before we
adopt it; three of the chosen six have one (CACO, Fourth Era Spell-Crafting and the library it needs).

**The soulslike collection.** Its mods change combat, stamina, dodging and animation; none of them edits a spell, a
magic effect or a tome (stack-inventory, section 1). It ships no overhaul of vanilla spells and no perk overhaul: its
only perks are combat ones (Rim Parry's 9, the sweep attacks' 2, TK Dodge's 5), and nothing else in our stack overhauls
perks (no Ordinator, Vokrii or Adamant). Odin, Apocalypse and Triumvirate are made for Skyrim's own perk trees, which is
what we run, so they neither fight a perk mod nor miss one. Odin changes vanilla spells' costs and behaviour, which is the
one wide change: it touches spells, not the collection's records.

### 3a. Every candidate looked at

Searched through the Nexus API (`tooling/nexus_search.py`, the same key our tools use) by school, by feel and job
(lightning, poison, rot, decay, water, mud, swamp, disease, drain, absorb, plants, nature, spriggans, spirits, ancestors,
shadow, summons, creatures, healing, Mark and Recall, spellmaking), by Magic category, and by the big authors. Endorsements
are Nexus's count on 29 November 2026.

| Mod (link) | What it has | Permissions (description) | Version and our game | Size | Verdict |
|---|---|---|---|---|---|
| [Magic Expanded](https://www.nexusmods.com/skyrimspecialedition/mods/133435) (held) | 139 Morrowind and Oblivion spells: poison line, absorb, cures, water walking, swift swim, Mark, Recall, Regeneration, Corrode Armour, Stormcell | none stated | plugin and scripts; loads on 1.7.104 (our row) | 1 MB | **keep, about 60 of its spells** |
| [Odin](https://www.nexusmods.com/skyrimspecialedition/mods/46000) (Enai Siaion) | improves vanilla spells; 45 Destruction spells incl. a full lightning line (Lightning Bolt, Lightning Grasp, Lightning Rune, Charged Storm, Lightning Fury); a Restoration poison line (Spider Touch, Viperbolt, Black Hand, Poison Strikes, Accelerated Decay); Rilm's Cure; Corrosion; Waterbreathing; Selyn's Mist Slippers; Hush, Mute | none stated | plugin and scripts; v3.2.0, Aug 2026 | 30 MB | **adopt** |
| [Apocalypse](https://www.nexusmods.com/skyrimspecialedition/mods/1090) (Enai Siaion) | 175 spells; rot and decay (Leech Seed, Necroplague, Horrid Wilting, Decompose, Poisoned Chalice, Wither), Undermine, Lightning Strike, Electrosphere, Reynos' Fins, Ghostwalk, Locate Object, Bone Spirit | none stated | plugin and scripts; v10.3.0, Aug 2026 | 52 MB | **adopt** |
| [Triumvirate](https://www.nexusmods.com/skyrimspecialedition/mods/39170) (Enai Siaion) | 75 spells in five archetypes; druid (Call Rattlesnakes, Parasitic Growth, Bramble Growth, Spirit of Thornbriar, Impenetrable Grove, Spirit of the Oak) and shadow mage (Draining Touch, Draining Shroud, Darkness, Reveal Secrets, Step Through Shadows) | none stated | plugin and scripts; v1.8.0, 2022 | 46 MB | **adopt, druid and shadow parts** |
| [Elemental Destruction Magic Redux](https://www.nexusmods.com/skyrimspecialedition/mods/37211) | water line (Rapids, Waterball, Water Rune, Geyser, Rain Cloak, Torrent, Wall of Water, Tidal Wave), earth line (Gravel, Rock Blast, Earth Rune, Stalagmite, Rock Cloak, Boulder, Wall of Earth) | "I obtained permission to make this revised version of EDM from reaperix" | plugin, ESL; tomes slipped in by a one-time script | 15 MB | **adopt, water and earth** |
| [Complete Alchemy and Cooking Overhaul](https://www.nexusmods.com/skyrimspecialedition/mods/19924) (kryptopyr) | alchemy rebalance, over 100 ingredients, 51 critters, harvest fixes, poisons and bombs, portable stations (section 4) | "For permissions see the included Credits and Permissions file" | SKSE DLL; v3.0.1, July 2026; "new game required"; its DLL must be shown loading on 1.7.104 | 658 MB | **adopt, if the DLL loads** |
| [Fourth Era Spell-Crafting](https://www.nexusmods.com/skyrimspecialedition/mods/157287) | spellmaking from known effects, from a book; ESL; "does not edit any vanilla records" | none stated | SKSE DLL; needs Address Library, SKSE Menu Framework (held), Dynamic Persistent Forms; "worked on both 1.5.97 and 1.6" | under 1 MB | **adopt, if it loads** (section 5) |
| [Spell Crafting for Skyrim](https://www.nexusmods.com/skyrimspecialedition/mods/19697) | spellmaking at an altar from about 40 effects, learnt as cantrips | "Please do not upload this work to any other sites without my permission" | SKSE "GrimyTools" DLL; last file Sept 2018 | 4 MB | reject: its 2018 DLL predates our game version (section 5) |
| [Druid Essentials](https://www.nexusmods.com/skyrim/mods/37665) (Skyrim 2011) | 25 Alteration "arts": Tame Animals, Vine Grip, Geyser Fission, Poison Corridor, Treant Branch, Bark Armor, Water Stride, Wooden Decoy, Serpent Fang, Storm Bow; armour, staves, a house | "Do not use parts of this mod in other mods or upload this mod to other sites" | 2011 game; last updated 2014 | 89 to 107 MB | reject (section 5) |
| [Natura](https://www.nexusmods.com/skyrimspecialedition/mods/77826) (Darenii) | stone, water, wind, bug-swarm and healing lines; animal summons; "Aspect" powers | none stated | needs Scrambled Bugs, whose only main file is for 1.5.97 | 97 MB | reject: will not work as made on 1.7.104 |
| [Mysticism](https://www.nexusmods.com/skyrimspecialedition/mods/27839) | a second overhaul of vanilla magic, with Mark and Recall | none stated | plugin; v2.5.0 | 10 MB | reject: two overhauls of the same vanilla spells conflict; Odin is the one |
| [Necrotic](https://www.nexusmods.com/skyrimspecialedition/mods/101898), [Bloodmoon](https://www.nexusmods.com/skyrimspecialedition/mods/84304) (Darenii) | necrotic summons and corpse spells; blood magic | none stated | need Scrambled Bugs for some effects | 33, 20 MB | reject: Cardruhn's necromancy is already full; blood magic has no home here |
| [Plague](https://www.nexusmods.com/skyrimspecialedition/mods/62807) | four poison spells | "Requirement: Mysticism" | needs Mysticism | small | reject with Mysticism |
| [Venomancy](https://www.nexusmods.com/skyrimspecialedition/mods/146585) | a large poison school, perks, bosses | none stated | "Requires The Contest CC"; spells sold at the College | 793 MB | reject: size, a Creation Club need, Skyrim bosses |
| [Arcanum](https://www.nexusmods.com/skyrimspecialedition/mods/23488) | large ritual spell pack incl. Necrotic Ooze, Bile Blight | none stated | v4.0.1, 2021; "some locations may conflict" | 510 MB | reject: size and Skyrim locations for two spells |
| [Lost Grimoire](https://www.nexusmods.com/skyrimspecialedition/mods/4455) | 115 spells incl. polymorphs | none stated | needs Monster Race Crash Fix DLL | 44 MB | reject: an extra DLL for spells the chosen four cover |
| [Forgotten Magic Redone](https://www.nexusmods.com/skyrimspecialedition/mods/12711) | spells that level with use | none stated | SKSE, SkyUI | 8 MB | reject: spells levelling with use cut across fixed levels |
| [Shadow Spell Package](https://www.nexusmods.com/skyrimspecialedition/mods/13299) | shadow drains and fears | none stated | SKSE; Dawnguard and Dragonborn | 17 MB | reject: Triumvirate's shadow mage covers it |
| [Spell Research](https://www.nexusmods.com/skyrimspecialedition/mods/20983) | spells discovered by writing theses in a journal | none stated | SKSE, SkyUI | 28 MB | reject: papers and journals are the bureaucracy you ruled out |
| [Phenderix Magic Evolved](https://www.nexusmods.com/skyrimspecialedition/mods/172) | 170 spells, magnetism and elements | none stated | plugin | 2 MB | reject: themes foreign to the marsh |
| [Summermyst](https://www.nexusmods.com/skyrimspecialedition/mods/6285) | 100 enchantments | none stated | plugin | 2 MB | not now: enchanting is outside this page |
| [Simple Mark and Recall](https://www.nexusmods.com/skyrimspecialedition/mods/3736) | Mark and Recall "just like in Morrowind" | "feel free to make translations, upload this to other sites, and generally share this" | plugin, 2017 | under 1 MB | reject: Magic Expanded already holds both |
| [Translocate](https://www.nexusmods.com/skyrimspecialedition/mods/11467), [Alteration - Mark and Recall](https://www.nexusmods.com/skyrimspecialedition/mods/138974) | named marks; Adept runes | none stated | UIExtensions; plugin | small | reject, same reason |
| [Summonable Spriggans](https://www.nexusmods.com/skyrimspecialedition/mods/12028), [Conjurable Mudcrabs](https://www.nexusmods.com/skyrimspecialedition/mods/59643), [Anna's Druid Conjuration](https://www.nexusmods.com/skyrimspecialedition/mods/1155), [Conjurer Expansion](https://www.nexusmods.com/skyrimspecialedition/mods/30567) | summons of Skyrim's own beasts by the record method | none stated | plugin only | small | not adopted; they prove the method our marsh summons use (section 10) |
| [Spriggan Destruction Spell Pack](https://www.nexusmods.com/skyrimspecialedition/mods/16477), [Summon Spriggan and Spriggan Spray](https://www.nexusmods.com/skyrimspecialedition/mods/30369) | spriggan bug-swarm spells | "No custom resources here just an esp" (30369) | plugin | small | reject: named for Skyrim's spriggans; Odin's Black Hand does the swarm |
| [Wrath of Nature](https://www.nexusmods.com/skyrimspecialedition/mods/26527) | druid transformations, a quest | port with permission | needs Monster Race Crash Fix | 6 MB | reject: a Skyrim quest and transformations |
| [Altar of Spellmaking](https://www.nexusmods.com/skyrimspecialedition/mods/198525) | Oblivion's altar | none stated | needs Prisma UI; v1.2.0, Nov 2026 | 10 MB | second choice for spellmaking; too new to rely on |

### 3b. The chosen list, and why

Seven magic mods is a lot for a player to install and for us to keep working together, so the design says which parts
carry it. The **minimum set** is what this page cannot do without; the **extended set** adds whole features, each of
which can be left out without breaking anything else. Where two mods offer the same line of spells, the line is taken
from one only (the right-hand column), and the other's version is never sold.

| Mod | Set | Lines taken from it, and only from it | What we lose without it |
|---|---|---|---|
| Magic Expanded (held) | minimum | poison (Poison Spray, the Viperbolt line, Toxic Cloud, Poison Cloak, Poisonous Touch); drain and absorb; cures; Regeneration; swimming and water walking; Mark and Recall; Command Creature; Silence, Blind | already in the plan's quests and in our stack |
| Odin | minimum | lightning beyond vanilla's five (Lightning Grasp, Lightning Rune, Charged Storm, Lightning Fury); Waterbreathing; Resist Elements; Hush and Mute; Black Hand (the insect swarm); Shocking Strikes; and the improved vanilla spells | the wamasu country's lightning line, the Agaceph's Hush, the tome of Waterbreathing the quests ask for, and better vanilla spells |
| Apocalypse | minimum | rot and decay (Wither, Leech Seed, Necroplague, Horrid Wilting, Decompose); Undermine; Bone Spirit; Ghostwalk; Locate Object | every rot and decay spell you asked for; no other mod has them |
| Elemental Destruction Magic Redux | minimum | water (Rapids to Tidal Wave) and stone (Gravel to Wall of Earth); its three atronachs for the foreign sellers | the water attacks you asked for, and the Stone-Sleepers' stone line |
| Triumvirate | extended | the druid's plants and snakes (Call Rattlesnakes, Parasitic Growth, Bramble Growth, Spirit of Thornbriar, Impenetrable Grove, Spirit of the Oak); the shadow mage's Darkness, Reveal Secrets, Step Through Shadows | the Hist forest's growing spells and the Shadowscales' two rank rewards; Teel-Fen's power falls back to EDM's Wall of Earth |
| CACO | extended | alchemy (section 4) | the alchemy overhaul and its critters; nothing else rests on it |
| Fourth Era Spell-Crafting | extended | spellmaking (section 5) | spellmaking, unless we build our own plugin |

So Apocalypse's lightning, Odin's poison line, Odin's Rilm's Cure, Apocalypse's Reynos' Fins and Odin's Selyn's Mist
Slippers are left unused: Odin, Magic Expanded and Magic Expanded do those lines. All four spell packs are plugin-and-script
mods, updated between 2022 and 2026; Enai Siaion makes his three as a set, and EDM Redux's description says it "should
be compatible with essentially every other" spell mod.

## 4. Alchemy: CACO

**What it is.** kryptopyr's Complete Alchemy and Cooking Overhaul (v3.0.1, July 2026) rebalances every alchemy effect so
rare effects come from rare ingredients, adds over 100 ingredients, 51 critters (21 moths and butterflies, 11
dragonflies, 19 pond fish), harvest amounts that match what is picked, fixes to harvestable plants (the respawn bug),
potions named strongest to weakest, poisons and alchemical bombs, portable alchemy stations, and a setting for how long
restoring potions and damaging poisons last (1, 5 or 10 seconds). It needs SKSE and a DLL, and a new game.

**What we do with it.** Adopt it, once its DLL is shown loading on 1.7.104. Then:

1. **Our harvestables gain its yields and effects at once**: every plant in `newworld/sources/ecology/harvestables.json`
   that is a vanilla flora record takes CACO's numbers without any change of ours.
2. **Its new ingredients join our marsh** where they belong: the census tool (`tools/newworld/ecology/census.py`) lists
   its ingredient, flora and critter records; we bind the marsh-fitting ones (pond fish, swamp fungi, insects) into the
   harvestables, the region flora rows and the traders' kits, and leave the northern ones out.
3. **Its critters fill empty kinds**: our ecology has critter kinds with no record yet (the mist moth, the torchbug, the
   salt midge, the gnat cloud and others in `bindings.json`); its moths, dragonflies and pond fish are bound to them where
   one looks right, judged by eye as the ecology recipe asks.
4. **Its settings suit our soulslike rule**: health does not come back by itself here, so restoring potions are set to
   act over 5 seconds; set once in its settings file.
5. **One setting is turned off**: CACO lets a player harvest blood from dead people. To an Argonian, blood is sap and
   the soul; harvesting it from the Argonian dead would be the Cardruhns' crime done by the player for a potion. Its
   blood harvest from people is switched off; blood from beasts stays.
6. **Its portable station** suits the Black-Tongue alchemists and is sold by Black-Tongue Brews in Lilmoth.
7. **Ingredients sold by our traders** keep our kits; CACO's renamed potions simply appear under its names.

**If its DLL does not load on 1.7.104**, the rest of this page stands without it, and we wait for its update.

## 5. Spellmaking

You asked for Morrowind's spellmaking, "unlocked in an Argonian lore friendly way" (13 November), and the plan holds it
for Phase 5 as a service at a Hist.

| | Spell Crafting for Skyrim (19697) | Our own plugin | Fourth Era Spell-Crafting (157287) |
|---|---|---|---|
| How it plays | an altar; you learn each effect by a "cantrip" spell, then combine about 40 effects, setting duration, delivery and area | as we design it | a book of spellmaking; combine effects of spells you know, set magnitude, duration and area; cost from Skyrim's own formula |
| Runs on 1.7.104 | no: its DLL is from 2018, before our game version | yes, built by us | to be shown; its author says it runs on 1.5.97 and 1.6, and it is built on SKSE Menu Framework, which we already run |
| Our work | none possible | an SKSE plugin making spell records at runtime, its menu, its save handling: the largest single piece of magic work | gate the book behind a Hist service by our patch and one quest step |
| Verdict | cannot be used | only if neither mod loads | **adopt** |

**The Argonian way in.** The book is never sold. A tree-minder of the Sisei-Xul gives it at Helstrom's Hist once the
player has done three communion deeds: having heard three trees, the player may shape what they have learnt. This sits
inside the ceiling: one `give_item` step in the Sisei-Xul's line.

**Druid Essentials, for the record.** It is a mod of the 2011 game: using it would need its meshes converted, its
plugin re-saved for Special Edition and its scripts checked, all on the player's machine, since we may not ship a
converted file. Its author also forbids using parts of it in other mods, and its spells sit in a house and in places of
Skyrim. Its best ideas are already in the chosen packs: tame animals (Magic Expanded's Command Creature), vine grip and
brambles (Triumvirate), water stride (Magic Expanded's Water Walking), a geyser (EDM's Geyser), poisonous growth
(Triumvirate's Bramble Growth).

## 6. Mark and Recall

**Morrowind's numbers.** Mark and Recall are Mysticism spells costing 18 magicka each, sold by the Mages Guild
(UESP's Morrowind spell list: Mark from Farena Arelas and Sirilonwe, Recall from Eraamion at Caldera). One mark at a
time; Recall returns you to it from anywhere.

**Skyrim's equivalent.** The fair comparison is the share of a new character's magicka:

| | Morrowind | Ours |
|---|---|---|
| Magicka of a new character | about 40 to 90 (Intelligence times the race's and sign's multiplier) | 100 |
| Mark | 18: a fifth to a half of it | 40: two fifths of it |
| Recall | 18 | 40 |
| Level | no levels; cast reliably by a mage from the start | Apprentice Alteration (skill 25) |

Magic Expanded's own Mark (500 magicka) and Recall (250) are Expert spells, far dearer than Morrowind's.

**The method.** Our patch changes Magic Expanded's own two records: Alteration, Apprentice, 40 magicka each, one mark.
No new spell and no new script. Sold by the foreign mages, as Morrowind's guild sold them: the Dunmer mages of
Stormhold and Thorn and the Imperial-descended mage of Soulrest; a scroll of each is sold by the same three. It passes
by the boats and the rootworm, as it did the silt striders, and that is the point of it.

## 7. Disease and poison in our ecology

Counted from our data on 29 November, by reading which bound creature records carry a disease or a poison on their
attacks (`newworld/sources/ecology/bindings.json` against the plugins' race and spell records).

- **Disease is common.** 20 of our creature kinds give a disease on a hit: 15 hostile (crocodile, wamasu, storm
  wamasu, kotu gava, hackwing, alit, stalker cat, tree viper, red wolf, spiny behemoth, voriplasm, lamia, the lamia
  queen, giant mosquito, swamp leviathan) and 5 that fight when pressed (spitting lizard, marsh rat, kagouti, spike-ox,
  rootworm). Crocodiles and hackwings live in 12 of the 24 regions, kotu gava in 8. 19 of the 24 regions hold at least
  one. The lore's own diseases are already real records here: swamp rot (wamasu, voriplasm), sloughskin and bone break
  fever (kotu gava), Hist fever (behemoth), yellow tick (leviathan, kagouti).
- **Poison is common too.** 11 kinds have a poisoned bite or spit: kotu gava (8 regions), giant centipede, dreugh,
  spitting lizard (3 each), giant spider, tree viper, rootworm (2 each), and the miregaunt, marsh giant and grove
  guardian through their insect swarms. 17 of the 24 regions hold at least one.
- **Traps and plants: none yet.** None of the eight drafted places holds a poison or disease trap (their dungeons are
  not drafted), and no harvestable harms by touch.
- **Hostile people: none yet.** No bound people group casts poison today; section 9 adds them.

**What follows.** Cure Disease and Cure Poison are worth having and are sold widely. Resist Poison is worth having:
with no natural healing, poison damage over time hurts more here than in Skyrim. Resist Disease is weak in any Skyrim
game, because diseases are mild and cures are cheap: it stays as the three planned blessings and one tome (Magic
Expanded's Disease Immunity), and no seller pushes it. Two ecology additions are proposed: ruins and caves take Skyrim's
own disease and poison traps when they are drafted (the trap records exist), and the Naga, the Unbound and the Hist-root
zealots cast poison and rot (section 9). An Argonian player has Skyrim's 50 per cent disease resistance; every power
in section 8 still does something for them.

## 8. Communion

### What "trusted" means in play

- **The blessing** is the plan's eight-hour effect at a tree's sap pool. A tree's people give it to any visitor they
  are not at odds with: activate the pool, as at a Skyrim shrine, unless you are wanted there or have attacked its
  people. That is all "trusted" ever meant, and it now says so plainly.
- **Communion** is the lasting power, given once. It is earned by a deed for that tree's people: one small side quest
  that the tree-minder gives, like seeking out a word wall in Skyrim, without dragon souls. When it is done, the minder
  tells the player to lay a hand on the scar, and the tree gives its power.
- **Who can commune.** Any player, of any race: the Hissmir trials show a Hist speaking to non-Argonians, and communion
  is a hand on the bark, not sap drunk (sap is a bloodlust drug to other races). People who cannot hear a Hist give no
  communion: Umpholo's lukiul river folk keep their blessing but have no tree that speaks to them, and the Hist-shoot
  shrines of Sedgeweir, Sedge-Kal, Surkina, Tenmal and Loriasel are cuttings that do not speak. Seafalls lies beyond any
  Hist's reach.
- **The endings** treat communion as the plan treats blessings: using the Eye gives every power its stronger form;
  taking it or giving it away takes every communion power from the player.

### The learning moment

A new block, `learn_power`, proven once by the block test like every block. When the deed is done the minder says to go
to the scar, and the marker shows it. A trigger round the tree plays Skyrim's word-wall whisper
(`QSTWordWallWhisper2DLPSD`) as the player comes near, and the glow loop (`QSTWordWallGlowLPSD`) at the scar. When the
player activates the scar (an activator of ours placed on the tree by the place's story step), our generic script:

1. casts at the player a spell of ours whose effect carries the Greybeards' word-giving look: the streams of light that
   flow into the player when the Greybeards teach a word (`GreybeardPlayerPowerAbsorbFXS`, effect shader, and
   `FXGreybeardAbsorbObject`, art object, both Skyrim.esm);
2. applies the word-learning screen effect (`LearnWordImod`, image space modifier, Skyrim.esm);
3. plays the word-learnt sound (`UIShoutLearnSingle`);
4. teaches the power (`teach_spell`) and shows its name.

Plainly: the streams you see at a word wall are part of the wall's own mesh, which carries the glowing Nordic word,
so the wall's version cannot be put on a Hist. The Greybeards' word-giving effect is the same look with no wall: light
streaming into the player, the same screen effect and the same sound. Could a small hidden copy of the wall's mesh,
buried in the bark, give the true wall streams? Its streams start from the glowing word, so the word would show or the
streams would come out of nowhere, and a cut-down copy of Bethesda's mesh would be a game file we may not ship
(decision 0003). My judgement: no; the Greybeards' effect is the right one. Every record named is vanilla; the only new
thing is one verb in the generic quest scripts.

### Each tree, its deed and its power

Every deed is a minor quest written in the quest form's own words (a minder's lines, objectives with an area marker,
`take`, `use` and `death` triggers, and results such as `open_recipe`, `unlock_door` and `switch_on`), plus where named
one of the ceiling additions you approved in November, which are owed blocks: approved, not yet built, each proven once
before its first use (`docs/design/blocks.md`, "Blocks owed"). Two blocks are new, and only two: `learn_power`, and
**a deed found at its site** (a quest that starts when the player picks up a thing or kills a creature there, the same
engine shape as the approved "first theft starts a quest", but for any thing). Each grows from what that tree and its people need, as the place record
already says, and uses what stands there. Four can be **found without being sent**, as a word wall is: the quest starts
when the player picks up or uses the thing at the site (the approved "a first theft that starts a quest" pattern), and
the journal then points to the tree. Each power is a once-a-day greater power on the shout button, a different effect
from every other, below the Eye's Gaze, and worth its slot.

| Tree (place, region, people) | What the player does | Blocks | The power | Made from |
|---|---|---|---|---|
| **Helstrom** (Murkwood; the Root-Folk; the capital; Taleeka-Ma) | **Raid**: Veeskhleel, the Ghost People who steal eggs to hatch under their own tree, have taken a clutch from the egg-pool. Find their camp in the forest, take the eggs by force or unseen, lay them in the pool | lines, take, use, learn_power | **Breath of Spores**: every foe within 15 feet held still for 5 seconds | Skyrim's paralysis, the spriggan swarm's look |
| **Vel-Sapha Stand** (Barsaebica; Root-Folk sap-tappers; a young tree far from the others) | **Hunt or drive off**: a giant snake in the reeds west of the stand takes the egg-tenders' catch (the record). Track it through the reeds and kill it; Calm or Paralyze let a weak fighter strike first | lines, death, learn_power | **Call Vipers**: two tree vipers fight for you for 60 seconds | a summon of the tree viper record we hold |
| **Archon** (Nushara Bayou; the harbour folk, who swim the harbour as a road) | **Dive**: the harbour families' votive basket went down with a lighter in the harbour mouth among the slaughterfish. Dive and bring it up | lines, take, learn_power | **Swift Swimmer**: swim twice as fast and breathe water for 2 minutes | Magic Expanded's Swift Swim, Odin's Waterbreathing |
| **Aroxhu** (Okuwun-Rahei; the Clay-Mound People; eggs laid in warm clay pits at the roots) | **Brew**: the clay-pit eggs are sickening. The minder asks for a cure brewed by the player at the dye-and-sap alchemy table beside the Hist (the record) from three named marsh ingredients | lines, handing in a potion the player made (owed), learn_power | **Shelter of the Mound**: fire, frost, shock and poison do half harm for 60 seconds | Odin's Resist Elements |
| **Blackrose** (Tulmek Washes; its Hist lies drowned in the lake) | **Found**: on the leaning minder's platform at drowned Sheh-Ara lies its egg-stone, on which every hatchling was named (the Sheh-Ara record). Picking it up starts the deed; carry it out past the crocodiles and lay it at the drowned tree's roots | found at its site, use, learn_power | **Drowned Sight**: see the living through water, mud and walls for 60 seconds | Skyrim's Detect Life |
| **Jarecai** (Banujha Basin; the Mine-Burners; burning is a rite) | **Trial**: the elders let a stranger take a young warrior's trial at the burned mine (the record). Fight the trial's champion in the mine-mouth until he yields | lines, a fight that ends in a yield (owed), learn_power | **Ring of Fire**: a ring of flame round you for 30 seconds burns whoever crosses it | Skyrim's Wall of Flames effect |
| **Korydon** (Ultherus Swamp; the Chime-Keepers in an old Kothringi town) | **Found, then lay the dead**: a cracked Kothringi chime lies in the bead cairn under the oldest footings (the record). Taking it starts the deed: the Kothringi dead rise; put them down, then hang the chime at the Hist-shrine | found at its site, death, use, learn_power | **Still the Beasts**: for 60 seconds beasts within 30 feet will not attack you | Skyrim's Calm on creatures |
| **Lilmoth** (Althii; the feared third Hist; two minders who never act alone) | **Proved, then dive**: the two minders will not let a stranger near until both have seen the stranger heal: cast a healing spell on the hurt minder before the other. Then dive past the sea-drakes to Xhon-Mehl the Fisher's sunken shrine for its offering bowl | lines, a spell cast in front of a person as a test (owed), take, learn_power | **Bind the Dying**: for 30 seconds, a foe (up to level 40) dealt a killing blow does not die but turns and fights for you in a frenzy, then falls. The mad tree before this one bent people to its will | Triumvirate's Possession (without Triumvirate: Magic Expanded's Command Humanoid) |
| **Noota Nara** (Chixathe Mesa; the village that killed a dragon with spears heated in its fire) | **Forge**: the spear-smith's apprentice can make dragonfire spear-tips again with fire salts (the record). Take the salts from the Sarpa roost on the mesa edge, then forge the first tip at the village forge | take, open_recipe (in the form), lines, learn_power | **Burning Strikes**: for 60 seconds your weapon burns for 15 more fire damage | Odin's Shocking Strikes pattern, with fire |
| **Stormhold** (Valley of Storms; Argonians and Dunmer; the Hist in the square's sap pool) | **Find the thief**: a clutch was taken from the sap pool and each quarter blames the other (the record). Follow the signs to the outlaws' hideout in the Silyanorn tunnels; the eggs are there, and so is the Dunmer boy who sold them. Bring the eggs back; hand him to the Vicecanons or let him go | lines, take, a choice on a message box (owed), learn_power | **Storm Skin**: for 60 seconds lightning strikes whoever is near you for 10 a second | Skyrim's Lightning Cloak effect |
| **Truowa** (Lake Ulaish; the lake harbour) | **Break out**: Fort Gysilla's garrison holds the boat carrying Truowa's eggs (the record). Talk the commander round, steal the key to the boat shed, or fight | lines, take, unlock_door, learn_power | **Healing Sap**: health returns 10 points a second for 30 seconds | Magic Expanded's Regeneration |
| **Tsonac** (Arnesian Jungle; the Stone-Sleepers; their Hist is asleep) | **Delve and mend**: the tree's dreams turned bad when a mason cut too deep under the mound (the record). Go down through the cut, put down what woke in the old foundations, and set back the cut stone | lines, death, use, switch_on, learn_power | **Stone Skin**: Ebonyflesh's armour for 60 seconds | Skyrim's Ebonyflesh |
| **Uluo** (Althii; the Three Waters Tribe; raft-masters speak to the pool before a journey) | **Found**: a drifting raft in the back channel holds an old raft-master's speaking-cord. Taking it starts the deed: his smugglers' cove lies upstream; bring the cord, and what became of him, to the pool | found at its site, lines, learn_power | **Walk the Water**: walk on water and move a third faster for 2 minutes | Magic Expanded's Water Walking, Skyrim's speed effect |
| **Teel-Fen Weir** (Barsaebica; the Sedge-Wardens; Heem-Jasa) | **The main quest**: the grey paste cleared from the young tree's scar (MQ3); its communion is given once its sap runs | the main quest's own stages, learn_power | **Wall of Trees**: trees rise where you point and block the way for 30 seconds | Triumvirate's Impenetrable Grove |
| **Jal-Veesa** (Valley of Storms; the Sedge-Wardens; Weeltul) | **Steal from a beast**: once the main quest has healed the tree, Weeltul needs Sithis' beard, the minders' moss, which hangs on Reed-Sill Weir over the shallows the crocodile lies in (both records). Take it from under the crocodile's nose, or kill it | lines, take, learn_power | **Cleanse**: for 60 seconds no poison or disease takes hold, and the magic on you is dispelled | Skyrim's resist poison and disease, Magic Expanded's Dispel |
| **Sarth-Hul Station** (Nha Enasa; Root-Folk keepers of a sapling cut from Helstrom's trees) | **Rescue**: a hunter is lost in the reeds (the record), hurt, among crocodiles and snakes. Find him; heal him or give him a potion, and he walks home | lines, give_item, learn_power | **Hide in the Reeds**: unseen and silent for 30 seconds, broken by any act | Skyrim's Invisibility and Muffle |
| **Marzai** (Lake Ulaish; the mound's small tree; its minder keeps three camps' eggs) | **Found, a hunt at the water's edge**: a lantern where no boat should be (the record) is a wisp drawing egg-carriers into deep water. Killing it starts and ends the deed; the minder then calls the player to the tree | found at its site, lines, learn_power | **Blinding Light**: foes within 30 feet are blinded for 10 seconds | Magic Expanded's Mass Blind |

The kinds of deed are raid, hunt, dive, brew, found-and-carry, trial, lay-the-dead, proof, forge, find-the-thief,
break-out, delve, found-and-return, main quest, theft from a beast, rescue and a hunt by the water. No two powers share an
effect: only one calls a helper. Seven are for a fight, five for getting about or
unseen, three for staying alive, and two for shaping a fight.

**What each deed names, and whether we hold it.** "As built" is a record we hold and already place; "as planned" is a
place or ecology record that promises it.

| Tree | Creatures and things | Held or planned | Why a player keeps this power on the slot |
|---|---|---|---|
| Helstrom | Veeskhleel; eggs | Veeskhleel as built (Murkwood's bound people group); eggs as built (the place's egg pool) | surrounded by three or more: five seconds to heal, flee or kill |
| Vel-Sapha | giant snake | as built (HTBM serpent; giant snakes in 17 regions) | the one power that adds bodies to a fight: for a stealth or archer build that needs a wall of teeth |
| Archon | slaughterfish; votive basket | slaughterfish as built (Skyrim); the basket as planned (a quest thing placed by the place's story step) | every wreck and drowned ruin, and the long dive of the main quest |
| Aroxhu | dye-and-sap alchemy table; marsh ingredients | as planned (Aroxhu's place record gives the table) | a fight with a fire, frost or storm caster, or a poisoner beast |
| Blackrose | egg-stone at Sheh-Ara; crocodiles | egg-stone as planned (Sheh-Ara's record); crocodiles as built | scouting a ruin or a camp before going in, and finding what hides in water |
| Jarecai | the trial's champion | as built (Mine-Burner tribesmen, the basin's bound group) | holding a doorway or a bridge: nothing crosses unburnt |
| Korydon | Kothringi dead; the cracked chime | the dead as built (the Kothringi ruin undead group's records); the chime as planned (Korydon's record) | crossing beast country: crocodiles and wamasu let you pass |
| Lilmoth | sea-drakes; the Fisher's bowl; the sunken shrine | sea-drakes as built (HTBM, in the Althii region); shrine and bowl as planned (Lilmoth's record) | a fight against many: the first to fall fights the rest |
| Noota Nara | Sarpa raiders; fire salts; the forge | Sarpa as built (Chixathe's bound group); fire salts as built (Skyrim ingredient, placed by the deed); forge as planned | a long melee fight against anything weak to fire |
| Stormhold | outlaws; the Dunmer boy; eggs; Silyanorn tunnels | outlaws as built (border bandits); the tunnels as planned (Stormhold's record); the boy is one new person | being swarmed in melee: everything close burns |
| Truowa | Fort Gysilla's garrison; boat shed key | garrison as built (the forts' bound people); the shed as planned at the drafted fort | the emergency heal in a game with no natural healing |
| Tsonac | what woke under the mound | restless dead as built (bound Argonian skeletons); the cut as planned (Tsonac's record) | standing toe to toe with a heavy hitter when you wear light armour |
| Uluo | smugglers; the raft; the cord | smugglers as built (Nushara's bound group); raft and cord as planned | crossing open water and outrunning a pursuer |
| Teel-Fen Weir | the main quest's things | as built in MQ3 | cutting a fight in half, or blocking a chase |
| Jal-Veesa | the crocodile; Sithis' beard | crocodile as built; the moss as planned (Reed-Sill Weir's record) | the Ayleid sick ground, and any fight with a poisoner or a curse-caster |
| Sarth-Hul | the lost hunter; crocodiles, snakes | the hunter is one new person; beasts as built | getting past a guard or out of a fight gone wrong |
| Marzai | the wisp | as built (Skyrim's wisp record, placed by the deed) | breaking off from a group: blinded foes cannot follow |

**Names checked** against your complaint: every power and authored spell has a plain name of the kinds Skyrim uses
("Breath of Spores" like Breath of Arkay, "Stone Skin", "Walk the Water", "Conjure Wamasu", "Sludge Bolt"). None is a
made-up compound of two nouns.

## 9. The Argonian order of magic: the Sisei-Xul

The plan calls the Sisei-Xul the province's one native order of magic: the tree-minders have always taught their
pupils, and its mother hall is the tree-minders' hall at Helstrom.

- **What its members know.** Marsh medicine, poisons and their cures, grave-singing and the laying of the dead, the
  Stone-Sleepers' flesh-of-stone spells, and how a tree is heard. Its minders are the people who give communion.
- **What it teaches** (the plan's spells, unchanged): Stoneflesh, Detect Dead, Waterbreathing, Circle of Protection,
  Poison Spray, Paralyze and Sun Fire through its quests; Cure Disease and Cure Poison at rank; Turn Undead's claws.
- **What it sells**, by rank, as Skyrim's College opens its sellers as you rise:
  - Helstrom (Taleeka-Ma, the hall): Restoration and Alteration to Adept at joining; to Expert from Grave-Singer
    (Magic Expanded's Regeneration and Rapid Regeneration, Apocalypse's Ghostwalk).
  - Aroxhu (the alchemists by the Hist): the native Destruction of poison and rot: Magic Expanded's Viperbolt line,
    Toxic Cloud and Poison Cloak; Odin's Black Hand; our Sludge line; Apocalypse's Leech Seed and
    Horrid Wilting from Leaf-Hand; Necroplague and Decompose at the top rank.
  - Tsonac (Akeeta-Sul's pupil): stone: Stoneflesh, Ironflesh, Ebonyflesh, and EDM's Gravel, Rock Blast, Stalagmite and
    Boulder for the Stone-Sleepers who build in stone.
- **What it guards.** The grave-stakes of every village; the bound urn in the mother hall (its secret, quest 8); the
  sap, against the Unbound; and the book of spellmaking, given only to a player who has heard three trees (section 5).
- **What it wants.** The dead left in the mud, House Cardruhn broken, the sap kept from thieves, and more hands, which
  is why it takes in a stranger at all.
- **Its people in the world.** Grave-singers cast Turn Undead and Circle of Protection against bog blights; its
  alchemists throw poison in a fight; its healers cast Fast Healing on the hurt.

## 10. The schools

Each school has its native families (Argonian, sold and taught by Argonians) and its foreign ones (Dunmer, Imperial,
Breton). A spell keeps its mod's name. Spells marked *(ours)* are the authored ones of section 11.

| School | Native families | Foreign families |
|---|---|---|
| **Destruction** | *Lightning, as the wamasu has it*: Sparks, Lightning Bolt, Chain Lightning, Thunderbolt, Lightning Storm (Skyrim); Lightning Grasp, Lightning Rune, Charged Storm, Lightning Fury (Odin). *Poison*: Poison Spray, Viperbolt, Potent and Deadly Viperbolt, Toxic Cloud, Poison Cloak, Poisonous Touch (Magic Expanded). *Insect swarm*: Black Hand (Odin). *Rot and decay*: Wither, Leech Seed, Necroplague, Horrid Wilting, Decompose (Apocalypse). *Water*: Rapids, Waterball, Water Rune, Geyser, Rain Cloak, Torrent, Wall of Water, Tidal Wave (EDM). *Stone*: Gravel, Rock Blast, Earth Rune, Stalagmite, Rock Cloak, Boulder, Wall of Earth (EDM). *Sludge*: Sludge, Sludge Bolt, Mire *(ours)*. *Drain and absorb*: Absorb Health, Absorb Stamina, Absorb Magicka (Magic Expanded). | Fire and frost, Skyrim's as Odin improves them: Flames to Fire Storm, Frostbite to Blizzard |
| **Conjuration** | *Marsh creatures* *(ours)*: Conjure Mudcrab, Conjure Swamp Leech (Novice); Conjure Kotu Gava, Conjure Bog Dog (Apprentice); Conjure Crocodile, Conjure Giant Centipede, Conjure Hackwing (Adept); Conjure Wamasu, Conjure Giant Snake, Conjure Kagouti (Expert); Conjure Behemoth, Conjure Storm Wamasu (Master). *Plants and snakes*: Call Rattlesnakes, Parasitic Growth, Bramble Growth, Spirit of Thornbriar (Triumvirate). *The dead*, Cardruhn's and Neeja's: the plan's necromancy, Bone Spirit (Apocalypse). | Familiar and the atronachs; EDM's Earth, Wind and Water Atronachs; bound weapons and armour (Skyrim, Magic Expanded); Dremora Lord |
| **Alteration** | Water Walking, Water Strider, Swift Swim (Magic Expanded); Waterbreathing (Odin); Undermine (Apocalypse); Impenetrable Grove (Triumvirate); Stoneflesh, Ironflesh, Ebonyflesh; Telekinesis; Detect Life and Detect Dead | Mark and Recall (Magic Expanded, re-tiered); Paralyze; Magelight; Tinur's Hoptoad and the Slowfall line (Magic Expanded); Locate Object (Apocalypse); Levitate (one placed reward) |
| **Illusion** | Muffle, Invisibility, Calm, Fear, Pacify, Throw Noise, Clairvoyance; Hush and Mute (Odin), the Agaceph's stillness; Darkness, Reveal Secrets, Step Through Shadows (Triumvirate), the Shadowscales' | Fury, Frenzy, Mayhem, Harmony, Courage; Command Humanoid (Magic Expanded) |
| **Restoration** | Healing, Fast Healing, Close Wounds; Regeneration, Rapid Regeneration (Magic Expanded); Cure Disease, Cure Poison (Magic Expanded); Spirit of the Oak (Triumvirate); Turn Undead, Circle of Protection, Sun Fire (grave-singers) | Wards, Healing Hands, Guardian Circle; Dibella's priestess's healing at Gideon |

**Summons of our creatures: the method.** A summon in Skyrim is three records: a copy of the creature's actor record
marked summonable, a magic effect of the "summon creature" kind pointing at it (cast on a target location, 60 seconds),
and the spell with its level. Summonable Spriggans, Conjurable Mudcrabs, Anna's Druid Conjuration and Conjurer Expansion
all do exactly this for Skyrim's beasts, which proves it. Ours copy the creature records we already place (bound in
`bindings.json`): the mudcrab (Skyrim), the swamp leech and the giant leech (Blackwood), the kotu gava, the bog dog,
the giant centipede and the kagouti (the Mihail creature mods), the crocodile, the hackwing, the giant snake, the wamasu,
the storm wamasu and the spiny behemoth (Here There Be Monsters). The lore grounds it: a Hist "summons" miregaunts and
marsh giants to guard and avenge, and made the behemoth through its sap. Calling what the marsh holds is the Argonian
conjuration; opening Oblivion is the foreigners'. The behemoth is too large for most rooms and is meant for the open
marsh; the spell says so.

## 11. Names, effects, and the spells we author

**Names.** A spell keeps the name its mod gives it wherever that name makes sense in the marsh, which is nearly always;
the spells the quests teach keep theirs. Only the 32 things we author are named, and they are named as Bethesda names:
a plain verb phrase or a plain thing ("Conjure Wamasu", "Sludge Bolt", "Breath of Spores"), never a compound of two
nouns made up to sound native.

**Removed from the first lore page**, as you asked: telekinesis on rafts, "muffle plus lock", Riddle-Bind, the spell
that needs two casters, Call the Wind (sailable boats are dropped), and every invented name (Mound-Warm, Glass-Bead
Ease, Cargo Ease, Courthouse Seal, Scribe's Fire, Herb-Tea Remedy and the rest). Their jobs are done by the existing
spells under their own names: a lock is Magic Expanded's and Skyrim's lock spells, fire is Firebolt, a herbal cure is
Cure Disease. The lore page now holds no spell list of its own.

**The authored spells**, designed as Bethesda designs a spell. Costs are those of the Skyrim spell of the same level and
shape, measured from Skyrim.esm; summons last 60 seconds as Skyrim's do.

| Spell | School, level | Cost | Effect | Delivery | Who uses it | When a player wants it |
|---|---|---|---|---|---|---|
| Sludge | Destruction, Novice | 14 a second | 6 poison damage a second; the target slowed by a fifth while held | concentration, aimed | Naga raiders; a starting poisoner | the first marsh spell: slows a charging beast |
| Sludge Bolt | Destruction, Apprentice | 45 | 25 poison damage and slowed by a third for 5 seconds | fire and forget, aimed | Naga-Kur patrols; Aroxhu's alchemists sell it | stops an archer or a runner |
| Mire | Destruction, Adept | 90 | 40 poison damage in 15 feet, all slowed by 40 per cent for 8 seconds | fire and forget, area | Hist-root zealots; the Unbound | a crowd at a doorway |
| Conjure Mudcrab, Conjure Swamp Leech | Conjuration, Novice | 107 | a mudcrab (Skyrim.esm EncMudcrabMedium) or a swamp leech (BirbWalker21_Leeches.esp BW21_EncLeechSmall0) fights for you | target location | Naka-Desh river folk; children of hunting families | the first summon, a cheap distraction |
| Conjure Kotu Gava, Conjure Bog Dog | Conjuration, Apprentice | 150 | a kotu gava (King of the Murkmire KotuGava01; poison spit) or a bog dog (mihailnixcreatures.esp mihailnixhound_NPC) | target location | Hutan-Tzel hunters | a ranged harrier, a fast biter |
| Conjure Crocodile, Conjure Giant Centipede, Conjure Hackwing | Conjuration, Adept | 214 | a crocodile (Curse of Cipactli CIPHTBMCrocodile), a giant centipede (CIPHTBMCentipede; poison) or a hackwing (CIPHTBMHackwing; flies) | target location | Naga-Kur; sold at Hirecan and Yulca | a strong fighter in water, a poisoner, a flyer against archers |
| Conjure Wamasu, Conjure Giant Snake, Conjure Kagouti | Conjuration, Expert | 322 | a wamasu (CIPHTBMWamasu; lightning cloak), a giant snake (CIPHTBMSerpent) or a kagouti (mihailkagouti.esp mihailkagouti) | target location | Naga-Kur shamans; tomes found in the Valley of Storms and Murkwood | the hard fight |
| Conjure Behemoth, Conjure Storm Wamasu | Conjuration, Master | 358 | a spiny behemoth (CIPHTBMBehemoth); a storm wamasu (CIPHTBMWamasuAlpha) | target location | none sell them: tomes found, one at a Naga-Kur dream-wallow in Murkwood, one at a storm-wamasu nest in the Valley of Storms | the boss fight in the open marsh |

Each summoned creature is our copy of the record named, fixed at the strength of that record and never levelled to
the player (decision 0035): a Novice mudcrab is always a mudcrab. The 17 communion powers are in section 8; each is a greater power (once a day, no magicka), with a stronger copy for
the "Use" ending. Their magnitudes are those of the spells their effects come from.

## 12. Woven into the province

Who sells, who teaches, who casts, by culture. Places and people are the plan's; a row marked **new** is a gap the plan
shows and you approved filling.

| Culture (region) | Sells | Teaches | Their people cast | Hostiles there cast |
|---|---|---|---|---|
| Root-Folk (Murkwood) | Helstrom: Taleeka-Ma, Restoration and Alteration (section 9) | Okan-Zeel, Restoration; Wujeel, Alchemy | healers Fast Healing; grave-singers Turn Undead | Veeskhleel: Invisibility, Calm; Hist-root zealots: Mire, Horrid Wilting; Naga-Kur: Sludge Bolt, Conjure Crocodile |
| Hutan-Tzel (Blackwood) | **new**: the naheesh's totem-carver, Conjuration to Adept (the marsh creatures) and Fear | Conjuration to Journeyman | hunters Conjure Bog Dog | Sul-Xan raiders: Conjure Familiar, Soul Trap, Necroplague; Lut-Eileel: Poison Spray |
| Sedge-Wardens (Valley of Storms, Barsaebica) | **new**: Jal-Veesa's weir-warden, Water and Cure spells to Apprentice | Heem-Jasa, Alchemy | wardens Water Walking | Fenlord undead (Ayleid): frost spells, Wizard Rend (Odin) |
| Stormhold (Valley of Storms) | Dunmer mage: Alteration and Illusion to Adept (planned), **plus** Destruction and Conjuration to Expert (classic, and the lightning line), Mark and Recall | Alteration | guards Lightning Bolt | crystal-seekers: Lightning Bolt, Stormcell; border bandits: Flames |
| Agaceph (Okuwun-Rahei, Chixathe) | Hirecan: Illusion to Expert (planned), Hush and Mute; Icalca: Illusion to Apprentice | Illusion to Expert | Paralyze, Calm, Fear on intruders (plan) | Sarpa raiders: none (beasts) |
| Clay-Mound People (Okuwun-Rahei) | Aroxhu: the Sisei-Xul's poison and rot | Alchemy | spear-bearers Poison Spray | Paatru, Sarpa: none |
| Spray-Folk (Seafalls) | potions only (plan); **new**: Waterbreathing and Swift Swim scrolls | none | none: beyond any Hist | smugglers: scrolls only |
| Archon harbour folk (Nushara Bayou) | hedge-mage: Restoration and Alteration to Adept (planned), with the water spells | Restoration | pilots Water Walking | dock thieves: Muffle |
| Three Waters Tribe (Uluo) | tree-minder's herb stall (plan); **new**: Muffle, Invisibility and Swift Swim to Apprentice | Illusion to Apprentice | raft-masters Water Walking | channel smugglers: Muffle, Fury scrolls |
| Chime-Keepers (Korydon) | **new**: the chime-smiths' elder, Illusion to Adept (Muffle, Calm, Throw Noise, Darkness) | Illusion | watch Calm on beasts | Kothringi ruin undead: Silence (Magic Expanded) |
| Naka-Desh (Nha Enasa, Kotherra) | **new**: a river-station elder, Conjure Mudcrab, Conjure Swamp Leech, Water spells to Apprentice | none | gar-fishers summon leeches | tribeless Naga highwaymen: Poison Spray, Viperbolt |
| Gideon (Kotherra, Blackwood) | Dibellan priestess: Restoration and Illusion to Adept (planned); **new**: the Topal Bay Company's mage, classic Destruction and Conjuration to Adept | Restoration | Imperial guards Fast Healing | frontier raiders: Firebolt |
| Mine-Burners (Banujha) | **new**: Jarecai's fire-keeper, Fire Rune, Firebolt, Fireball: fire is their rite | Destruction to Journeyman | warriors Firebolt | deserters: Firebolt, Fast Healing |
| Soulrest (Cape Percar, Topal Bay) | Imperial mage: Alteration and Restoration to Adept (planned), **plus** Destruction and Conjuration to Expert, Mark and Recall | Alteration | city watch Fast Healing | pirates: scrolls (the Brethren do not teach) |
| Lilmoth (Althii) | Breton dock mage: Conjuration and Illusion to Adept (planned); Black-Tongue Brews, poisons and CACO's portable station | Restoration | retired Shadowscales: Muffle, Invisibility | Pusbottom thieves: Muffle |
| Blackrose (Tulmek) | **new**: a boardwalk hedge-witch, Illusion and Restoration to Apprentice, Detect Life | none | ferrymen Waterbreathing | Blackguards' heirs: Fury, Frenzy |
| Stone-Sleepers (Tsonac) | Akeeta-Sul's pupil: Alteration to Expert, stone (section 9) | Alteration | masons Stoneflesh | Dunmer slavers: Firebolt, Paralyze, Conjure Familiar |
| Warden Marches (the forts) | quartermasters: Healing and Ward scrolls | none | garrison mages Fast Healing, Lightning Bolt | the Rose's outlaws: Flames |

**Thorn** (House Cardruhn's town): its Dunmer enchanter keeps the planned Illusion and Alteration, and adds classic
Destruction to Adept and Mark and Recall; Cardruhn's necromancy stays in its line. **Yulca** (Alten Corimont) keeps
its hedge-mage and adds the Adept marsh summons.

**How hostiles get their spells.** SPID hands the spells above to each bound people group by its faction, from one text
file of ours; creatures already cast their own (the wamasu's lightning, the lamia's cloak, the kotu gava's spit).

**Tomes found, not sold.** Masters are never sold, as in Skyrim. Velothi ruins keep the planned Adept tomes; Ayleid
ruins of Barsaebica hold the old light and soul spells (Apocalypse's Bone Spirit, Magic Expanded's Mass Soul Trap) and
an Expert lightning tome; Kothringi ruins hold Illusion (Triumvirate's Darkness, Reveal Secrets); Naga camps hold poison
tomes; wrecks hold foreign tomes; the two Master summons lie where section 11 says.

## 13. The story and quests that touch it

- **The main quest.** Teel-Fen Weir's and Jal-Veesa's communions follow their healing (MQ2, MQ3). The final fight's
  helps get their spells: the Toklea elder's tome "that burns the guardian far worse than anything else" is chosen
  at writing from what the guardian's record is weakest to (Odin's Lightning Fury if shock, Fire Storm if fire); the steward's
  storm scrolls are Stormcell; the paralysing scrolls are Magic Expanded's Paralysis Rune. The endings change every
  communion power as section 8 says.
- **The Sisei-Xul's line** gives the book of spellmaking (section 5) and opens its rank sellers (section 9).
- **House Cardruhn's line**: unchanged; Bone Spirit joins its sellers' sheet at Thorn.
- **The Shadowscales** add Triumvirate's Darkness and Step Through Shadows as rank rewards beside Muffle, Night-Eye and
  Invisibility.
- **The Eelskins**: Telekinesis stays (lifting the pearl box across water, not a raft).
- **17 communion deeds**: new minor quests, written through the quest skills, one per tree (section 8).

## 14. What it costs to build

Agent effort is given as work, not as hours, which I cannot estimate reliably.

| Piece | What | Size |
|---|---|---|
| Stack | six dependency rows and credits; CACO and Fourth Era Spell-Crafting shown loading on 1.7.104; a houseCARL sweep | one stack lane; downloads about 800 MB |
| Patch plugin | seller sheets for 25 sellers; loot placements; Mark and Recall re-tiered; 3 sludge spells; 12 summons (36 records with their actor copies and tomes); 17 powers and 17 stronger copies; the tome-injecting quests on the shutdown list | about 150 records, one deliver lane |
| SPID file | spells for about 25 people groups | one small file |
| The blocks | two new: `learn_power` (one generic script verb) and a deed found at its site; plus five owed blocks you already approved (a yield, a spell cast as a test, a potion handed in, a message-box choice, and the first-theft pattern the found deed shares an engine with), each proven once by the block test | one block lane, and one owner check of each in game |
| Communion deeds | 17 minor quests through quest-write, review and paper playtest | the largest part: quest lanes, a few trees at a time as their places are drafted |
| Places | the scar activator and each deed's things placed by the place's story step | part of each place's draft |
| CACO's integration | census, harvestable and critter bindings, trader kits | one ecology lane |
| Spellmaking | the book gated in the Sisei-Xul's line | one quest step |
| The rebuild and deploy | plugin rebuild; no world rebuild | at the lead's end-of-batch build |

## 15. Keeping one world: what changes once you pass this

Changed now: "Call the Wind" and the sailable-boat leftovers are taken out of
`story/lore/topics/wind-turning-kynareth.md`, `story/lore/topics/lost-peoples.md` and `story/lore/README.md`;
the lore page beside this one is rewritten to agree.

To change once you pass it:

- `story/lore/topics/magic-practice.md`: the two traditions, the five schools and native conjuration as calling the
  marsh's creatures.
- Place records (`newworld/story/data/db/place_give.jsonl` and `person.jsonl`): the new sellers of section 12, the
  extended sheets at Stormhold, Soulrest, Thorn, Gideon and Yulca, and a communion give at each of the 17 trees.
- `story/design/quests/lines/main-plot.md`: the final fight's helps mapped (section 13); communion after MQ2 and MQ3.
- `story/design/quests/lines/sisei-xul.md`: the book of spellmaking; the rank sellers.
- `story/design/quests/lines/shadowscales.md`: the two Triumvirate rank rewards.
- `docs/design/blocks.md` and `docs/design/quest-form.md`: the `learn_power` block, once proven.
- `newworld/sources/ecology/`: CACO's critters and ingredients; traps in ruins when they are drafted.
- `docs/phases/`: spellmaking moves from Phase 5's own plugin to the gated mod.

## 16. Your calls

1. **Odin's changes to vanilla spells.** Odin makes Skyrim's own spells better and cheaper to learn well; it is the
   pack whose lightning and poison lines we most need, and it cannot be taken without its rebalance. *I recommend yes.*
2. **Spellmaking by Fourth Era Spell-Crafting** rather than a plugin of our own, given at Helstrom after three
   communions. *I recommend yes*, falling back to our own plugin only if it will not load on our game version.
3. **Communion powers taken away by the "Take" and "Give" endings**, as the plan already does with blessings, so the
   ending's price is felt. *I recommend yes.*
4. **CACO adopted**, with its blood harvest from people switched off. *I recommend yes*, if its DLL loads on 1.7.104.

Reply on the issue with a yes or a change to each; anything else on this page I will correct from your comments.
