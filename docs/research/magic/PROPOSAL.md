# Magic in Argonia: the proposal

## What changed in this pass (2026-11-29)

This pass answered your point that some mods were judged too quickly. Every mod in the table of section 3a, adopted or
rejected, was opened: its plugin was read for the real spell list (what each spell does, its school, tier, cost and
delivery), its DLLs were checked against our game by the stack's own check (`tools/stack_check.py`), its Nexus
description was quoted for permissions, and 27 more mods found by searching by function were read the same way. The
item-by-item evidence, with a verdict on each spell we would want or could take, is in
[candidates-item-by-item.md](candidates-item-by-item.md). The searches are in section 3c.

**What changes of what you were told:**

1. **CACO cannot be used on our game, so your fourth call changes (section 16).** Its three SKSE plugins (potion
   handling, magic extender and attack data) ship as 24 files, one set for each of eight game versions, from 1.5.97 to
   1.6.1179 and VR. All 24 fail the stack's check for 1.7.104; none lists it. CACO's own page says that without the
   matching plugins "potion-making and bombs" do not work. The first proposal said "adopt if the DLL loads"; it does not.
   Section 4 now adopts **Apothecary** (alchemy rebalance, plugin only, 13,275 endorsements) and **Harvest Overhaul
   Redone** (plant and creature yields, plugin only) instead. What this loses is stated in section 4: CACO's 100
   ingredients and 51 critters.
2. **The number of mods is seven, not six, and "about 150 spells" was too high.** Counting the spells we take by name:
   Magic Expanded 59, Odin 11, Apocalypse 9, Triumvirate 10, Elemental Destruction 19, so about 108 spells of theirs
   (Odin also improves Skyrim's own spells). Seven mods are added to Magic Expanded: Odin, Apocalypse, Triumvirate,
   Elemental Destruction Magic Redux, Fourth Era Spell-Crafting, Apothecary and Harvest Overhaul Redone.
3. **Spell Crafting for Skyrim has no port, fork or successor** (twelve name and description searches, section 5). Its
   plugin file `GrimyTools.dll` is the old query form that the loader refuses. Fourth Era Spell-Crafting stays your
   choice, and its plugin, the Dynamic Persistent Forms library it needs and the SKSE Menu Framework we already hold all
   pass the check. One new fact: by default the mod makes the enchanting teacher at the College of Winterhold hand out
   its book free; our patch turns that one dialogue off, so the Sisei-Xul's gift at Helstrom is the only way in.
4. **Natura's rejection reason was wrong.** The first proposal said its Scrambled Bugs requirement had only a 1.5.97
   build. It has an Anniversary Edition build and a 1.7.99-and-later patch (Scrambled Updates), and both pass the check.
   Natura is still not adopted, now for cost and overlap (section 3a); that is a different reason, not a new decision.
5. **Venomancy's rejection reason was wrong.** Its base game does not need the Creation Club content; only an optional
   add-on does. Its author's page says its permissions are open. It is still not adopted: 793 MB of assets, two perk
   frameworks, and our twelve summons are not the same creatures (section 3a).
6. **School and tier corrections.** Odin's Black Hand is Restoration, and Apocalypse's rot spells are Restoration
   (Leech Seed, Necroplague, Horrid Wilting, Decompose) and Alteration (Wither), not Destruction as sections 10 and 9
   first listed them. The Argonian poison and rot families therefore sit in Destruction and Restoration together.
7. **Spells added or ruled out by name.** Added: Odin's Thundering Grasp and Lightning Nova (the lightning line had no
   Expert step) and Elemental Destruction's Earthquake (a Master stone spell). Ruled out by name: Apocalypse's
   Milestones (five anchors would undo the one mark that passes the boats) and Odin's one-spell Mark and Recall.
8. **Magic Expanded's costs are uneven.** Nine of the 59 spells we take sit at Novice or Apprentice yet cost more than
   the 100 magicka a new character has (Command Creature 568, Command Lesser Creature 265, Drain Stamina 290, Bound
   Greatsword 168 and others). The patch plugin re-costs them with Mark and Recall (section 3b).
9. **No mod found makes the new Hist powers' learning moment, or summons our marsh creatures.** Nine groups of
   searches by function (section 3c) confirm the `learn_power` block and the twelve authored summons are still needed.

## Introduction

Rewritten whole on 29 November 2026 to your feedback in issue #108 ("Magic proposal feedback"). This is one proposal,
not a menu of options. It joins the two you leaned towards: **communion** is the native heart of it (each living Hist
gives a power for a deed done for its people), and the **deep marsh** breadth (Argonian destruction and conjuration,
enemies who cast, native sellers in every culture, spellmaking) comes almost entirely from other people's spell mods,
curated and placed by us. We author only what no mod has: summons of our own marsh creatures, three sludge spells and
the communion powers themselves.

The evidence sits beside this page: [candidates-item-by-item.md](candidates-item-by-item.md) (every candidate mod's
spells and effects, with a verdict on each item we would want), [stack-inventory.md](stack-inventory.md) (every spell the game holds today),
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
2. **Seven mods are added** to Magic Expanded, which we already hold: Odin, Apocalypse, Triumvirate, Elemental
   Destruction Magic Redux, Apothecary (alchemy, in place of CACO, which cannot load on our game) with Harvest
   Overhaul Redone (yields), and Fourth Era Spell-Crafting for spellmaking. We use a chosen part of each, about 108
   spells of theirs in all (59 from Magic Expanded); the rest are never sold, placed or given (section 3).
3. **Mark and Recall** come in at Morrowind's level: an Apprentice spell for about 40 magicka each, sold by foreign
   mages (section 6).
4. **Seventeen Hist trees** each give a power for one small quest of their own, each a different kind of deed, learnt
   with the shout-learning look and sound (section 8).
5. **We author 32 things only**: 12 summons of marsh creatures, 3 sludge spells and 17 communion powers, each designed
   the way Bethesda designs a spell (section 11).
6. **You have already approved** filling the gaps in what the plan holds (#108). What is left for you is four calls at
   the end (section 16).

## 2. What is approved already, and what this adds

You approved filling the gaps in what the plan already holds (#108). That covers: each planned seller's actual sheet,
sellers for the cultures that have no magic, a Destruction seller, Master-level spells, the final fight's helps, and the
endings' strong and lost blessings. Everything the plan already names stays as it is, with its names: the Sisei-Xul's
Stoneflesh, Detect Dead, Waterbreathing, Circle of Protection, Poison Spray, Paralyze and Sun Fire; the Shadowscales'
Muffle, Night-Eye and Invisibility; the Lampbearers' Calm, Throw Noise and Clairvoyance; the Eelskins' Telekinesis; House
Cardruhn's necromancy; the 15 Hist blessings; the three ending powers.

New in this page, for you to pass: the seven mods; the curated sheets; Mark and Recall; the 32 authored records; the 17
communion deeds and their learning moment; enemies who cast; the ecology changes of section 7.

## 3. How we use other people's mods

**The method.** A chosen mod is a dependency the player downloads, like every mod in our stack. Our patch plugin, built
from Spriggit records like the rest of `plugin/`, then does four things: it puts the chosen tomes on our sellers' sheets
and in our loot; it changes a level or a cost where the lore or Morrowind asks for it; it makes our own powers and
spells that point at the mod's effects; and it leaves everything else alone, so an unchosen spell is simply never sold,
placed or given. The mods that slip their tomes into Skyrim's loot lists by a start-up quest have that quest put on
our vanilla-shutdown list (`mods/allowed-quests.json`, decision 0012), so their tomes never turn up: measured, these
are Odin's `ODN_PopulateLists_Script`, Apocalypse's `WB_PopulateLists_Quest`, Triumvirate's
`TVR_PopulateSpellBooks2_Quest` and Elemental Destruction's `ZZEDMStartQuest`. The other quests in those plugins (8 in
Odin, 24 in Apocalypse, 17 in Triumvirate) run the spells' own features, such as Apocalypse's Locate Object trackers,
and stay allowed for the spells we take. Nothing of theirs is
copied into our repository or our files, so decision 0003 is kept and no author's grant is needed: this is how every
patch on Nexus works.

**Permissions.** The Nexus API gives a mod's description but not its permissions tab, and the site refuses our fetch of
the page (HTTP 403). So the table gives what each description says, word for word where it says anything, and every row
ends "permissions panel: owner to read" in the evidence file. None of our uses needs more than "the player downloads
it", which every author allows by publishing. Only one route needs more: carrying a record out of a mod we do not
depend on (section 3d). Each adopted mod gets its row in `mods/dependencies.json` and its credit in
`mods/sourcing-register.json` when it is first laid.

**Our pinned game version** (1.7.104 with SKSE 2.3.1, decision 0002; `mods/README.md`). A mod of plugin and scripts only
runs on any version. A mod with an SKSE plugin (a DLL) must pass the stack's own DLL check for 1.7.104
(`tools/stack_check.py`, which reads each file's exports and flags). Of the seven chosen, only Fourth Era
Spell-Crafting has a DLL; it and the two libraries under it (Dynamic Persistent Forms, and the SKSE Menu Framework we
already hold) pass. The other chosen mods are plugin and scripts and need no check. The same check refused the DLLs of
CACO (all 24 files) and of Spell Crafting for Skyrim, and passed Scrambled Bugs and Scrambled Updates, Alchemy Plus and
Altar of Spellmaking (full table in the evidence file, section E). This is a reading of the files, not a game run.

**The soulslike collection.** Its mods change combat, stamina, dodging and animation; none of them edits a spell, a
magic effect or a tome (stack-inventory, section 1). It ships no overhaul of vanilla spells and no perk overhaul: its
only perks are combat ones (Rim Parry's 9, the sweep attacks' 2, TK Dodge's 5), and nothing else in our stack overhauls
perks (no Ordinator, Vokrii or Adamant). Odin, Apocalypse and Triumvirate are made for Skyrim's own perk trees, which is
what we run, so they neither fight a perk mod nor miss one. Odin changes vanilla spells' costs and behaviour, which is the
one wide change: it touches spells, not the collection's records.

### 3a. Every candidate looked at

Found through the Nexus API (`tooling/nexus_search.py` and the v2 query, the same key our tools use) by school, by feel
and job, by Magic category and by the big authors, then by function in this pass (section 3c). Endorsements are Nexus's
count on 29 November 2026. Every row below has its full spell and effect list, with a verdict on each item, in
[candidates-item-by-item.md](candidates-item-by-item.md). Where the plugin could be read, the counts are the plugin's own.
Permission words are quoted from the mod's description; the permissions panel cannot be read by us, so for every row
the owner can read it on the page (panel: owner to read).

| Mod (link) | What it has | Permissions (description) | Version and our game | Size | Verdict |
|---|---|---|---|---|---|
| [Magic Expanded](https://www.nexusmods.com/skyrimspecialedition/mods/133435) (held) | 152 spell records: poison line, absorb and drain, cures, water walking, swift swim, Mark, Recall, Regeneration, Command lines, bound armour, runes, Stormcell | none stated | plugin and scripts; v5.1; our row | 1 MB | **keep, 59 spells** |
| [Odin](https://www.nexusmods.com/skyrimspecialedition/mods/46000) (Enai Siaion) | improves 116 vanilla spells and adds 125 (199 records with their helpers): a lightning line from Lightning Grasp to Lightning Fury, a Restoration poison line (Spider Touch, Viperbolt, Black Hand, Poison Strikes, Toxic Cloud, Poison Nova), Waterbreathing, Resist Elements, Hush and Mute, a one-spell Mark and Recall | none stated | plugin and scripts; v3.2.0, Aug 2026 | 30 MB | **adopt, 11 new spells and its fixes** |
| [Apocalypse](https://www.nexusmods.com/skyrimspecialedition/mods/1090) (Enai Siaion) | 373 records: rot and decay in Restoration and Alteration (Wither, Leech Seed, Necroplague, Horrid Wilting, Decompose), Undermine, Bone Spirit, Ghostwalk, Locate Object, Milestones | none stated | plugin and scripts; v10.3.0, Aug 2026 | 52 MB | **adopt, 9 spells** |
| [Triumvirate](https://www.nexusmods.com/skyrimspecialedition/mods/39170) (Enai Siaion) | 185 records in five archetypes; the druid (Call Rattlesnakes, Parasitic Growth, Bramble Growth, Spirit of Thornbriar, Impenetrable Grove, Spirit of the Oak) and the shadow mage (Darkness, Reveal Secrets, Step Through Shadows, Possession) | none stated | plugin and scripts; v1.8.0, 2022 | 46 MB | **adopt, 10 spells** |
| [Elemental Destruction Magic Redux](https://www.nexusmods.com/skyrimspecialedition/mods/37211) | 55 records: water (Rapids to Tidal Wave), stone (Gravel to Earthquake), wind, three atronachs and three thralls | "I obtained permission to make this revised version of EDM from reaperix" | plugin, ESL; tomes slipped in by one start quest | 15 MB | **adopt, 19 spells (water, stone, atronachs)** |
| [Fourth Era Spell-Crafting](https://www.nexusmods.com/skyrimspecialedition/mods/157287) | spellmaking from known effects (and learnt potion effects), from a book; ESL; "does not edit any vanilla records" | none stated | SKSE plugin passes the check; needs Address Library, SKSE Menu Framework (held), Dynamic Persistent Forms | under 1 MB | **adopt** (section 5) |
| [Apothecary](https://www.nexusmods.com/skyrimspecialedition/mods/52130) (Simon Magus, DeltaRider, Oreo) | alchemy rebalance: normalised ingredient strengths, 310 potion and poison records, restore potions over 10 seconds, removes useless effects; no new ingredients | none stated | plugin only; v1.3.9, 2024 | small | **adopt** (section 4) |
| [Harvest Overhaul Redone](https://www.nexusmods.com/skyrimspecialedition/mods/2398) (Lyu) | believable yields from plants, and from creatures in its Plants and Creatures module | "ONLY available on the Nexus! If you find it anywhere else it was stolen" | plugin and scripts, FOMOD; v1.0.2, 2021 | 4 MB | **adopt** (section 4) |
| [Complete Alchemy and Cooking Overhaul](https://www.nexusmods.com/skyrimspecialedition/mods/19924) (kryptopyr) | 100 ingredients, 51 critters, harvest, poisons, bombs | "For permissions see the included Credits and Permissions file" | v3.0.1, 2026; all 24 SKSE plugin files refused for 1.7.104 | 658 MB | **dropped: cannot load** (section 4) |
| [Spell Crafting for Skyrim](https://www.nexusmods.com/skyrimspecialedition/mods/19697) | spellmaking at an altar from about 40 effects, learnt as cantrips | "Please do not upload this work to any other sites without my permission" | 2018; its `GrimyTools.dll` refused (old query form) | 4 MB | reject: cannot load; **no port or successor exists** (section 5) |
| [Altar of Spellmaking](https://www.nexusmods.com/skyrimspecialedition/mods/198525) (akisar), [Simple Obvious Spell-Crafting 2](https://www.nexusmods.com/skyrimspecialedition/mods/117332), [Spellshaping](https://www.nexusmods.com/skyrimspecialedition/mods/29522) | an altar that combines spells (Prisma UI; its author says the code is AI-written; DLL passes); a stronger-version crafter; a menu to retune any spell | none stated | v1.2.0 Nov 2026; v0.3 2024; v1.3.5 2020 | 10 MB; small | second choice for spellmaking is the altar; the others do not combine effects |
| [Druid Essentials](https://www.nexusmods.com/skyrim/mods/37665) (2011 game) | 75 records; 10 Alteration arts (Serpent Fang, Vine, Pollen and Petrify Infusions, Bark Armor, Absorbing Branch, Entangle Bash, Storm Bow), a house, armour | "Do not use parts of this mod in other mods or upload this mod to other sites" | 2011 game; last 2014 | 107 MB | reject: permission forbids using parts |
| [Natura](https://www.nexusmods.com/skyrimspecialedition/mods/77826) (Darenii) | 211 records: stone, water and wind lines of five tiers, a locust-swarm line, healing springs, plant spells, animal summons, 17 perks | none stated | needs Scrambled Bugs plus Scrambled Updates on 1.7.104 (both pass the check) | 97 MB | reject: three extra mods and a patch for lines EDM and Odin already hold; its locust line is the one thing with no equal (section 3c) |
| [Mysticism](https://www.nexusmods.com/skyrimspecialedition/mods/27839) (Simon Magus) | 451 records: a full overhaul in the Morrowind template, a five-tier Restoration poison school, Mark and Recall in Conjuration, the Master spell "Black Marsh" | none stated; "I do not recommend combining Mysticism with Odin and will not offer support" | plugin; v2.5.0 | 10 MB | reject: two overhauls of the same vanilla spells; Odin is the one |
| [Plague](https://www.nexusmods.com/skyrimspecialedition/mods/62807) | Wither, Contagion, Gangrene, Creeping Death | "Requirement: Mysticism" (its plugin lists Mysticism's as a master) | needs Mysticism | small | reject with Mysticism |
| [Venomancy](https://www.nexusmods.com/skyrimspecialedition/mods/146585) | 862 records, a large poison school with Giant Snake, Giant Centipede, Dread Leech and Voriplasm summons, two perk trees, bosses | "permissions for this mod are open" | plugin and scripts; needs Custom Skills Framework; only its Web Mother add-on needs the Creation Club | 793 MB | reject: size and perk frameworks; our summons are other creatures |
| [Arcanum](https://www.nexusmods.com/skyrimspecialedition/mods/23488) | 1,037 records, a game-sized ritual spell mod | none stated | v4.0.1, 2021; stations in Skyrim cities | 510 MB | reject: no marsh family |
| [Lost Grimoire](https://www.nexusmods.com/skyrimspecialedition/mods/4455) | 289 records, polymorphs, locust swarms, poison seeds, Will-o-Wisp, Pocket Dimension | none stated | needs Monster Race Crash Fix | 44 MB | reject: an extra DLL for spells the chosen mods cover |
| [Forgotten Magic Redone](https://www.nexusmods.com/skyrimspecialedition/mods/12711), [Shadow Spell Package](https://www.nexusmods.com/skyrimspecialedition/mods/13299), [Spell Research](https://www.nexusmods.com/skyrimspecialedition/mods/20983) | spells that level with use; shadow drains and curses; theses written in a journal | none stated | SKSE and SkyUI | 8, 17, 28 MB | reject: levelling spells, covered by Triumvirate, and the journal bureaucracy you ruled out |
| [Phenderix Magic Evolved](https://www.nexusmods.com/skyrimspecialedition/mods/172), [Phenderix Elements](https://www.nexusmods.com/skyrimspecialedition/mods/78034) | 335 and 72 records; magnetism, Skyrim city teleports, day-long Skyrim animal summons | none stated | plugin | 2, 15 MB | reject: themes foreign to the marsh |
| [Necrotic](https://www.nexusmods.com/skyrimspecialedition/mods/101898), [Bloodmoon](https://www.nexusmods.com/skyrimspecialedition/mods/84304), [Necrom](https://www.nexusmods.com/skyrimspecialedition/mods/86292) (Darenii) | necrotic summons and corpse spells; blood magic; Apocrypha tentacles | none stated | plugin; Scrambled Bugs helps their perks | 33, 20, 36 MB | reject: Cardruhn's necromancy is full; blood magic and Apocrypha have no home |
| [Summermyst](https://www.nexusmods.com/skyrimspecialedition/mods/6285) | 100 enchantments | none stated | plugin | 2 MB | not now: enchanting is outside this page |
| Mark and Recall mods: [Simple](https://www.nexusmods.com/skyrimspecialedition/mods/3736), [Translocate](https://www.nexusmods.com/skyrimspecialedition/mods/11467), [Alteration - Mark and Recall](https://www.nexusmods.com/skyrimspecialedition/mods/138974), [The Lost Art](https://www.nexusmods.com/skyrimspecialedition/mods/14285), [Fast Travel Menu](https://www.nexusmods.com/skyrimspecialedition/mods/22494), [Teleport Tomes](https://www.nexusmods.com/skyrimspecialedition/mods/43666), [Passage](https://www.nexusmods.com/skyrimspecialedition/mods/8881) | one-mark pairs at 100 to 360 magicka; named marks; menus of up to 1,000 places; Skyrim city teleports | Simple: "feel free to make translations, upload this to other sites, and generally share this"; others none stated | plugin; Translocate needs UIExtensions | small | reject: Magic Expanded's pair re-tiered does the job |
| Summons: [Summonable Spriggans](https://www.nexusmods.com/skyrimspecialedition/mods/12028), [Conjurable Mudcrabs](https://www.nexusmods.com/skyrimspecialedition/mods/59643), [Anna's Druid Conjuration](https://www.nexusmods.com/skyrimspecialedition/mods/1155), [Conjurer Expansion](https://www.nexusmods.com/skyrimspecialedition/mods/30567), [Calling of the Conjurer](https://www.nexusmods.com/skyrimspecialedition/mods/702), [Liam's](https://www.nexusmods.com/skyrimspecialedition/mods/29873) | summons of Skyrim's own beasts by the record method; 30 to 224 spells each | none stated | plugin only | small to 84 MB | not adopted; they prove the method our marsh summons use (section 10) |
| Spriggan spells: [Spriggan Destruction Spell Pack](https://www.nexusmods.com/skyrimspecialedition/mods/16477), [Summon Spriggan and Spriggan Spray](https://www.nexusmods.com/skyrimspecialedition/mods/30369), [Wrath of Nature](https://www.nexusmods.com/skyrimspecialedition/mods/26527) | spriggan swarm spells; druid transformations | "No custom resources here just an esp" (30369); "I DO their have permission to port" (26527) | plugin; Wrath needs Monster Race Crash Fix | small | reject: Skyrim spriggans and a Skyrim quest; Odin's Black Hand does the swarm |
| New this pass: [Poison Spells](https://www.nexusmods.com/skyrimspecialedition/mods/25497), [Abyssal Wind Magic](https://www.nexusmods.com/skyrimspecialedition/mods/96352), [Utility Magic Package](https://www.nexusmods.com/skyrimspecialedition/mods/28018), [Storm Calling Magic 2](https://www.nexusmods.com/skyrimspecialedition/mods/89643), [The Dark Path](https://www.nexusmods.com/skyrimspecialedition/mods/15880), [The Noiral Reborn](https://www.nexusmods.com/skyrimspecialedition/mods/16098), [Telekinetics](https://www.nexusmods.com/skyrimspecialedition/mods/29605) | a complete poison tier set; 12 poison and wind spells; Purge, Nostrum, Antidote and Panacea cures; 22 lightning spells; Mosquito Swarm and Plague; druid forms; fifteen telekinesis spells | Poison Spells: "You are free to release compatibility versions or bug fixes"; others none stated | plugin only | 4 to 83 MB | reject each: each duplicates a chosen line or is Nordic or Daedric (reasons per spell in the evidence file) |
| New this pass: [Midas Skyrim SE](https://www.nexusmods.com/skyrimspecialedition/mods/39388), [Necromage Conjuration](https://www.nexusmods.com/skyrimspecialedition/mods/18806), [Thunderchild](https://www.nexusmods.com/skyrimspecialedition/mods/1460), [Alchemy Plus](https://www.nexusmods.com/skyrimspecialedition/mods/80882), [IHarvest](https://www.nexusmods.com/skyrimspecialedition/mods/27789) | an upload without its author's permission; undead summons from Mihail's creatures; 29 shouts learnt by meditating at Kyne's statue; potion naming and rounding; a Harvest spell | Midas: the uploader "tried to contact the original author for his/her permission"; IHarvest: "WTFPL licensed"; others none stated | plugin; Alchemy Plus DLL passes | 1 to 211 MB | reject each (Midas for want of permission; IHarvest because it removes the walking our harvestables are for) |

### 3b. The chosen list, and why

Eight magic mods is a lot for a player to install and for us to keep working together, so the design says which parts
carry it. The **minimum set** is what this page cannot do without; the **extended set** adds whole features, each of
which can be left out without breaking anything else. Where two mods offer the same line of spells, the line is taken
from one only (the right-hand column), and the other's version is never sold.

| Mod | Set | Lines taken from it, and only from it | What we lose without it |
|---|---|---|---|
| Magic Expanded (held) | minimum | poison (Poison Spray, the Viperbolt line, Toxic Cloud, Poison Cloak, Poisonous Touch); drain and absorb; cures; Regeneration; swimming, hopping and water walking; Mark and Recall; Command Creature and Humanoid; Silence, Blind; Dispel; runes; bound armour | already in the plan's quests and in our stack |
| Odin | minimum | lightning beyond vanilla's (Lightning Grasp, Charged Storm, Thundering Grasp, Lightning Nova, Lightning Fury); Waterbreathing; Resist Elements; Hush and Mute; Black Hand (the insect swarm, a Restoration spell); Shocking Strikes; and the improved vanilla spells | the wamasu country's lightning line, the Agaceph's Hush, the tome of Waterbreathing the quests ask for, and better vanilla spells |
| Apocalypse | minimum | rot and decay (Wither, Leech Seed, Necroplague, Horrid Wilting, Decompose); Undermine; Bone Spirit; Ghostwalk; Locate Object | every rot and decay spell you asked for; no other mod we can hold has them |
| Elemental Destruction Magic Redux | minimum | water (Rapids to Tidal Wave) and stone (Gravel to Earthquake); its three atronachs for the foreign sellers | the water attacks you asked for, and the Stone-Sleepers' stone line |
| Triumvirate | extended | the druid's plants and snakes (Call Rattlesnakes, Parasitic Growth, Bramble Growth, Spirit of Thornbriar, Impenetrable Grove, Spirit of the Oak); the shadow mage's Darkness, Reveal Secrets, Step Through Shadows, Possession | the Hist forest's growing spells and the Shadowscales' two rank rewards; Teel-Fen's power falls back to EDM's Wall of Earth |
| Apothecary and Harvest Overhaul Redone | extended | alchemy balance and harvest yields (section 4) | the alchemy rebalance and the yields; nothing else rests on them |
| Fourth Era Spell-Crafting | extended | spellmaking (section 5) | spellmaking, unless we build our own plugin |

Odin's poison line (Spider Touch, Viperbolt, Viperblast, Poison Strikes, Toxic Cloud, Poison Nova), Odin's Rilm's Cure,
Selyn's Mist Slippers and one-spell Mark and Recall are left unused because Magic Expanded does those lines; Apocalypse's
lightning bolts, Reynos' Fins and Milestones are left unused because Odin or Magic Expanded does them. All four spell packs are plugin-and-script
mods, updated between 2022 and 2026; Enai Siaion makes his three as a set (Odin's page says Odin's Mark and Recall is a
lower level variant of Apocalypse's Milestones), and EDM Redux's description says it "should be compatible with
essentially every other" spell mod.

**Magic Expanded's costs.** Its spells carry fixed costs set in the Morrowind style, and nine of the 59 we take are at
Novice or Apprentice yet cost more than the 100 magicka a new character has: Command Lesser Creature 265, Command
Creature 568, Drain Stamina 290, Invigoration 145, Swift Swim 129, Resist Poison 126, Slowfall 107, Bound Warhammer 168
and Bound Greatsword 168. The patch plugin re-costs these (with Mark and Recall) so each costs what a vanilla spell of
that level costs; no other taken spell needs it.

### 3c. Searches by function, 29 November 2026

Nine groups, each by what a spell does rather than by name, all through the Nexus API; the queries and every result are
in the evidence file, section F. The result in short:

1. **Spellmaking under other names, and ports or successors of Spell Crafting for Skyrim** (12 queries): none exists;
   Fourth Era Spell-Crafting, the altar mod, Simple Obvious Spell-Crafting 2 and Spellshaping are the alternatives.
2. **Alchemy overhauls** (3 queries and a category sweep): Apothecary found and adopted; Alchemy Plus found (a naming
   and rounding mod, not a CACO replacement); CACO's DLLs refused.
3. **Harvest integrations** (2 queries): Harvest Overhaul Redone adopted; IHarvest judged not taken.
4. **Mark and Recall other than Magic Expanded** (4 queries and a sweep): ten mods and Odin's, Apocalypse's, Mysticism's
   and Phenderix's own pairs; none beats Magic Expanded's pair re-tiered.
5. **Summons of swamp and marsh creatures** (6 queries and a read of every summon spell found): the only marsh-type
   summons are Venomancy's Giant Snake, Giant Centipede, Dread Leech and Voriplasm, Conjurable Mudcrabs, Phenderix's
   Slaughterfish and Mudcrab, Lost Grimoire's Will-o-Wisp, Calling of the Conjurer's Mudcrab and Wisp, Triumvirate's
   Call Rattlesnakes. No mod summons a crocodile, kotu gava, wamasu, kagouti, hackwing or bog dog, so the twelve
   authored summons stand.
6. **Water, poison, plant, disease and bog magic** (12 queries and two category sweeps of 400 and 160 mods): nine new
   spell mods read; none replaces a chosen line.
7. **Word-wall and power-learning mods** (8 queries): Thunderchild's meditation at Kyne's statue is the nearest, and
   Nordic; no mod teaches a power by laying a hand on a tree.
8. **Argonian, Hist and Black Marsh magic** (7 queries): no spell mod is made for them; only Mysticism has a spell named
   Black Marsh.
9. **Lightning** (2 queries and the plugin reads): Odin's line is chosen; Storm Calling Magic 2 and Apocalypse's bolts
   judged and not needed.

### 3d. What taking an item from a mod we do not adopt would need

A single spell can be had in three ways: carry the whole mod as a dependency and have our patch plugin hide the rest;
write our own copy of the effect (nothing of theirs copied); or carry their record into our plugin, which needs the
author's permission. None is needed for what we chose. The items judged and left, with what each would cost:

| Item | From | What it would need |
|---|---|---|
| Locust swarm line (Locust Spray to Locust Invasion) | Natura | the whole mod (97 MB), Scrambled Bugs and Scrambled Updates, and a patch hiding about 190 spells; no permission words, so no copying |
| Giant Snake and Giant Centipede summons | Venomancy | whole mod 793 MB with Custom Skills Framework; the author's description says permissions are open, but the spells use his own copies of Mihail's creatures, not our records |
| Black Marsh, Venomfang, Miasma | Mysticism | the whole overhaul, which cannot sit beside Odin; so none |
| Wither, Contagion, Gangrene, Creeping Death | Plague | Mysticism too; so none |
| Poisonbite (a Novice poison) | Poison Spells | the mod (34 MB) and a patch; the description allows compatibility versions and bug fixes only; our Sludge fills the slot |
| Purge, Nostrum, Antidote, Panacea (graded cures) | Utility Magic Package | one small plugin and a patch; a re-tier of Magic Expanded's two cures does the same |
| Mosquito Swarm (a Novice insect swarm) | The Dark Path | one small plugin; Black Hand is chosen |
| Conjure Will-o-Wisp, Phantom Mudcrab | Lost Grimoire | the mod (44 MB) and Monster Race Crash Fix if any polymorph spell is ever left on; neither is wanted |
| Teslasphere, Mage's Fury, Lightning Flood, Tonitrus, Maelstrom | Storm Calling Magic 2 | one ESL; duplicates Odin's tiers |

So the answer to "does a rejected mod hold a few things better than what was chosen" is: two things came close and are
named here so the owner can overrule, the locust line (Natura) and the graded cures (Utility Magic Package). Neither beats
what we hold by enough to add a dependency.

## 4. Alchemy: Apothecary and Harvest Overhaul Redone (CACO cannot load)

**Why not CACO.** You named kryptopyr's Complete Alchemy and Cooking Overhaul, and the first proposal adopted it "if its
DLL loads on 1.7.104". Its main file was opened this pass. It carries three SKSE plugins (`DP_Extender` for potion
handling, `MagExtender` and `ExATKDataPlugin`), each built once per game version: Steam 1.5.97, 1.6.353, 1.6.640,
1.6.1130, 1.6.1170, GOG 1.6.658 and 1.6.1179, and VR 1.4.15, 24 files in all. The stack's own check refuses every one for
1.7.104: the 1.5.97 and VR files are the old query form, and each 1.6 file lists its own version and nothing else, with no
address-library flag. The mod's page says that without the matching plugin "potion-making and bombs" do not work.
Alchemy Plus (an SKSE plugin that does load) is recommended on CACO's page as a replacement for "some or all of CACO's
potion handling", but nothing in its text says it covers CACO's bombs and potion effects, so CACO plus Alchemy Plus is
not shown to work and is not proposed.

**What we adopt instead.**

- **Apothecary** (Simon Magus, DeltaRider and Oreo; plugin only, no SKSE plugin, 13,275 endorsements). It normalises
  every ingredient's strength so no ingredient is a trap or a prize, cuts the gold value of made and generic potions,
  rebalances generic potions to match made ones, and removes useless effects to make room for new ones. Restoring potions
  restore 30 a second for 10 seconds; Fortify Health, Magicka and Stamina give 100 for 300 seconds; the Resist potions give
  50 per cent for 60 seconds; Waterbreathing and Waterwalking last 60 seconds. It adds no ingredient. It holds 310 potion
  and poison records, 115 ingredient records, 120 leveled lists and one controller quest (`MAG_GeneralControllerQuest`),
  which stays allowed.
- **Harvest Overhaul Redone** (Lyu; plugin and scripts, FOMOD, 14,976 endorsements): plants give the amount that shows
  in the picture, with a chance of more; the "Plants and Creatures" module does the same for creatures. It needs the
  three DLC and USSEP, which the stack holds.

**What we do with them.**

1. **Our harvestables gain Harvest Overhaul Redone's yields at once**: every plant in
   `newworld/sources/ecology/harvestables.json` that is a vanilla flora record takes its amounts without any change of
   ours. Creatures from other mods keep their own tables.
2. **Ingredient strengths are Apothecary's**: the census tool (`tools/newworld/ecology/census.py`) reads the effect
   lists after the patch, so the harvestables and the traders' kits show the new numbers.
3. **Restoring potions act over 10 seconds**, which is what Apothecary's own tables give: health does not come back by
   itself here, so a potion is a heal over time, not an instant refill. No setting is needed.
4. **Black-Tongue Brews in Lilmoth** sells poisons and potions from our kits; there is no portable station (that was
   CACO's); the plan's alchemy tables (Aroxhu's by the Hist, and the shops') are the stations.
5. **No blood harvest from the dead.** Neither mod adds harvesting of blood or organs from people, so the Argonian
   concern in the first proposal (blood is sap and the soul) has nothing to switch off.
6. **Spellmaking meets alchemy**: Fourth Era Spell-Crafting lets a player learn a potion's effect while brewing and use it
   in a spell (section 5); Apothecary's normalised effect list is what that draws on.

**What this loses against the first proposal:** CACO's 100 new ingredients and 51 critters (moths, dragonflies, pond
fish). The ecology's empty critter kinds (the mist moth, torchbug, salt midge, gnat cloud) stay empty of mod records; the
spells do not depend on them.

## 5. Spellmaking

You asked for Morrowind's spellmaking, "unlocked in an Argonian lore friendly way" (13 November), and the plan holds it
for Phase 5 as a service at a Hist.

| | Spell Crafting for Skyrim (19697) | Our own plugin | Fourth Era Spell-Crafting (157287) |
|---|---|---|---|
| How it plays | an altar; you learn each effect by a "cantrip" spell, then combine about 40 effects (up to five in a spell), setting duration, delivery and area; 25 custom spells | as we design it | a book of spellmaking; combine the effects of spells you know and of potions you have learnt, set magnitude, duration and area, school and visuals; cost from Skyrim's own formula; forget spells |
| Runs on 1.7.104 | no: its `GrimyTools.dll` exports only the old query function, which the loader refuses | yes, built by us | yes by the stack's check (signature flag with the struct-safe flag set); so do the Dynamic Persistent Forms plugin and SKSE Menu Framework it needs; its page says it ran on 1.5.97 and 1.6.1170 |
| Our work | none possible | an SKSE plugin making spell records at runtime, its menu, its save handling: the largest single piece of magic work | gate the book behind a Hist service by our patch and one quest step; turn off its one dialogue at the College |
| Verdict | cannot be used; **no port, fork or successor exists** | only if neither mod loads | **adopt** |

**Looked for and not found.** Twelve name and description searches (section 3c) found no later build, fork or successor of
Spell Crafting for Skyrim (the 2018 mod is itself the Special Edition port of the 2011 one). Three mods do something near:
**Altar of Spellmaking** (Nexus 198525, v1.2.0, 12 November 2026) combines spells at an altar placed in a vanilla cave; its
plugin passes the check, it needs Prisma UI (not in our stack), it is less than three weeks old and its author says its code was
written by AI; it is the second choice, not the first. **Simple Obvious Spell-Crafting 2** makes a stronger version of a
spell you know and does not combine effects. **Spellshaping** retunes any spell in a menu. Neither is Morrowind's
spellmaking.

**The Argonian way in.** The book is never sold. A tree-minder of the Sisei-Xul gives it at Helstrom's Hist once the
player has done three communion deeds: having heard three trees, the player may shape what they have learnt. This sits
inside the ceiling: one `give_item` step in the Sisei-Xul's line. The mod's own offer (by default Sergius Turrianus at the
College of Winterhold hands the book out free, by one dialogue branch in its one quest) is turned off by our patch, so
the Helstrom gift is the only way in.

**Druid Essentials, for the record.** It is a mod of the 2011 game: using it would need its meshes converted, its plugin
re-saved for Special Edition and its scripts checked, all on the player's machine, since we may not ship a converted
file. Its plugin has 75 spell records, ten of them school spells (Serpent Fang, the Vine, Pollen and Petrify Infusions,
Bark Armor, Absorbing Branch, Entangle Bash, Storm Bow). Its author forbids using parts of it in other mods, and its
spells sit in a house and in places of Skyrim. Its best ideas are already in the chosen packs: tame animals (Magic
Expanded's Command Creature), vine grip and brambles (Triumvirate), water stride (Magic Expanded's Water Walking), a
geyser (EDM's Geyser), poisonous growth (Triumvirate's Bramble Growth).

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

**The other pairs, measured.** Odin has one combined spell (Expert, 900 magicka: place an anchor, or return to it).
Apocalypse's Milestones (Master, 1,400) places up to five anchors and teleports between them, which would undo the one
mark that must pass the boats, so it is never sold, placed or given. Mysticism has Mark (350) and Recall (360) in
Conjuration at Expert; Phenderix Magic Evolved has an Adept pair at 160; Alteration - Mark and Recall an Adept pair at 200
that also takes followers; Simple Mark and Recall a levelless pair at 100; Translocate Novice marks at 103 that you
name, with one mark per rank by default; The Lost Art Expert at 360 and 280; the Fast Travel Menu a menu of up to 1,000
named places. Each is dearer, more numerous or less Morrowind than the two records we hold, so none is adopted.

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

**What follows.** Cure Disease and Cure Poison are worth having and are sold widely; Magic Expanded's own are Expert
(500 magicka) and Adept (250), so the patch re-tiers both with its other re-costs (section 3b). Utility Magic Package has
a graded set (Purge at Apprentice, Nostrum at Adept, Antidote at Expert, Panacea at Master) with stamina and magicka
penalties on the cheap ones; it was weighed and not taken, since a re-tiered Cure Poison does the same without a new
dependency (section 3d). Resist Poison is worth having:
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
thing is one verb in the generic quest scripts. No mod found teaches a power by any object but a wall: Thunderchild's
shouts are learnt by meditating at Kyne's statue in High Hrothgar, which is Nordic, so the block stays ours (section 3c).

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
  - Aroxhu (the alchemists by the Hist): the native poison and rot, in Destruction and Restoration: Magic Expanded's
    Viperbolt line, Toxic Cloud and Poison Cloak; our Sludge line (Destruction); Odin's Black Hand, Apocalypse's Leech Seed
    and Horrid Wilting from Leaf-Hand (Restoration); Necroplague and Decompose at the top rank.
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
| **Destruction** | *Lightning, as the wamasu has it*: Sparks, Lightning Bolt, Chain Lightning, Thunderbolt, Lightning Storm (Skyrim); Lightning Grasp, Charged Storm, Thundering Grasp, Lightning Nova, Lightning Fury (Odin). *Poison*: Poison Spray, Viperbolt, Potent and Deadly Viperbolt, Toxic Cloud, Poison Cloak, Poisonous Touch (Magic Expanded). *Water*: Rapids, Waterball, Water Rune, Geyser, Rain Cloak, Torrent, Wall of Water, Tidal Wave (EDM). *Stone*: Gravel, Rock Blast, Earth Rune, Stalagmite, Rock Cloak, Boulder, Wall of Earth, Earthquake (EDM). *Sludge*: Sludge, Sludge Bolt, Mire *(ours)*. *Drain*: Drain Stamina, Drain Magicka (Magic Expanded). Insect swarm and rot are Restoration spells in their mods and sit in that row. | Fire and frost, Skyrim's as Odin improves them: Flames to Fire Storm, Frostbite to Blizzard |
| **Conjuration** | *Marsh creatures* *(ours)*: Conjure Mudcrab, Conjure Swamp Leech (Novice); Conjure Kotu Gava, Conjure Bog Dog (Apprentice); Conjure Crocodile, Conjure Giant Centipede, Conjure Hackwing (Adept); Conjure Wamasu, Conjure Giant Snake, Conjure Kagouti (Expert); Conjure Behemoth, Conjure Storm Wamasu (Master). *Snakes*: Call Rattlesnakes (Triumvirate). *The dead*, Cardruhn's and Neeja's: the plan's necromancy. | Familiar and the atronachs; EDM's Earth, Wind and Water Atronachs; bound weapons and armour (Skyrim, Magic Expanded); Dremora Lord |
| **Alteration** | Water Walking, Water Strider, Swift Swim (Magic Expanded); Waterbreathing (Odin); Wither and Undermine (Apocalypse); Impenetrable Grove (Triumvirate); Stoneflesh, Ironflesh, Ebonyflesh; Telekinesis; Detect Life and Detect Dead | Mark and Recall (Magic Expanded, re-tiered); Paralyze; Magelight; Tinur's Hoptoad and the Slowfall line (Magic Expanded); Locate Object (Apocalypse); Levitate (one placed reward) |
| **Illusion** | Muffle, Invisibility, Calm, Fear, Pacify, Throw Noise, Clairvoyance; Hush and Mute (Odin), the Agaceph's stillness; Darkness, Reveal Secrets, Step Through Shadows (Triumvirate), the Shadowscales' | Fury, Frenzy, Mayhem, Harmony, Courage; Command Humanoid (Magic Expanded) |
| **Restoration** | Healing, Fast Healing, Close Wounds; Regeneration, Rapid Regeneration (Magic Expanded); Cure Disease, Cure Poison (Magic Expanded); Absorb Health, Absorb Magicka, Absorb Stamina (Magic Expanded); *Insect swarm*: Black Hand (Odin); *Rot and decay*: Leech Seed, Necroplague, Horrid Wilting, Decompose (Apocalypse); *Plants*: Parasitic Growth, Spirit of Thornbriar, Bramble Growth, Spirit of the Oak (Triumvirate); Bone Spirit (Apocalypse, for Cardruhn's sellers); Turn Undead, Circle of Protection, Sun Fire (grave-singers) | Wards, Healing Hands, Guardian Circle; Dibella's priestess's healing at Gideon |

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
| Lilmoth (Althii) | Breton dock mage: Conjuration and Illusion to Adept (planned); Black-Tongue Brews, poisons and potions | Restoration | retired Shadowscales: Muffle, Invisibility | Pusbottom thieves: Muffle |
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
| Stack | seven dependency rows and credits (Odin, Apocalypse, Triumvirate, EDM Redux, Fourth Era Spell-Crafting with its library Dynamic Persistent Forms, Apothecary, Harvest Overhaul Redone); the DLLs of Fourth Era Spell-Crafting and DPF already pass the stack check, a game load is the owner check; a houseCARL sweep | one stack lane; downloads about 150 MB (CACO's 658 MB is gone) |
| Patch plugin | seller sheets for 25 sellers; loot placements; Mark and Recall re-tiered and nine other Magic Expanded spells re-costed; 3 sludge spells; 12 summons (36 records with their actor copies and tomes); 17 powers and 17 stronger copies; the tome-injecting quests on the shutdown list | about 150 records, one deliver lane |
| SPID file | spells for about 25 people groups | one small file |
| The blocks | two new: `learn_power` (one generic script verb) and a deed found at its site; plus five owed blocks you already approved (a yield, a spell cast as a test, a potion handed in, a message-box choice, and the first-theft pattern the found deed shares an engine with), each proven once by the block test | one block lane, and one owner check of each in game |
| Communion deeds | 17 minor quests through quest-write, review and paper playtest | the largest part: quest lanes, a few trees at a time as their places are drafted |
| Places | the scar activator and each deed's things placed by the place's story step | part of each place's draft |
| Alchemy integration | the census reads Apothecary's ingredient effects; harvestables take Harvest Overhaul Redone's yields; trader kits | a small ecology step (no critter bindings now) |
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
- `newworld/sources/ecology/`: Apothecary's ingredient effects (census) and Harvest Overhaul Redone's yields; traps in ruins when they are drafted.
- `docs/phases/`: spellmaking moves from Phase 5's own plugin to the gated mod.

## 16. Your calls

1. **Odin's changes to vanilla spells.** Odin makes Skyrim's own spells better and cheaper to learn well; it is the
   pack whose lightning line, Waterbreathing, Resist Elements, Hush and Mute we most need, and it cannot be taken without
   its rebalance. *I recommend yes.*
2. **Spellmaking by Fourth Era Spell-Crafting** rather than a plugin of our own, given at Helstrom after three
   communions. *I recommend yes*. Its plugin, the library under it and the menu framework pass the stack's check for our game; we fall
   back to our own plugin only if it fails to load when first played.
3. **Communion powers taken away by the "Take" and "Give" endings**, as the plan already does with blessings, so the
   ending's price is felt. *I recommend yes.*
4. **Alchemy by Apothecary and Harvest Overhaul Redone, instead of CACO.** This is a change from what you were told: CACO
   was named and the first page recommended it, but all 24 of its SKSE plugin files are refused for our game, and its
   own page says potion-making and bombs then fail (section 4). You lose CACO's ingredients and critters. *I recommend
   yes.*

Reply on the issue with a yes or a change to each; anything else on this page I will correct from your comments.
