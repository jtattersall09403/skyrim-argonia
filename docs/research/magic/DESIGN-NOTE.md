# Magic design note (B1 checkpoint, 2026-11-29)

**Shape: both.** Communion is the native heart (one deed quest and one once-a-day power per living Hist, 17 trees); the
"deep marsh" breadth comes from curated mods, not authored spells. Only summons, three sludge spells and the 17 powers are authored.

**Method.** Each chosen mod is a player-downloaded dependency; our patch plugin puts the chosen tomes on our sellers and
in our loot, re-tiers a few, and simply never distributes the rest. Their tome-injecting quests go on the vanilla-shutdown list
(`mods/allowed-quests.json`). Nothing of theirs is copied, so no grant is needed. Hostile casters by SPID (in the stack).

**Adopt.** Magic Expanded (held: poison line, absorb, cures, water walking, Mark/Recall, Regeneration) · Odin 46000
(lightning line, Restoration poison line, Rilm's Cure, Corrosion, Waterbreathing; it also rebalances vanilla spells) ·
Apocalypse 1090 (rot and decay: Leech Seed, Necroplague, Horrid Wilting, Decompose, Wither; Lightning Strike, Reynos' Fins) ·
Triumvirate 39170 (druid and shadow mage: Call Rattlesnakes, Bramble Growth, Impenetrable Grove, Draining Touch/Shroud, Darkness) ·
Elemental Destruction Magic Redux 37211 (water and earth lines, plugin-only, ESL) · CACO 19924 (alchemy; its DLL must load on 1.7.104) ·
Fourth Era Spell-Crafting 157287 (spellmaking engine, modern SKSE, uses SKSE Menu Framework we hold; measure on 1.7.104).
**Reject.** Spell Crafting for Skyrim 19697 (2018 GrimyTools DLL, will not load on 1.7.104) · Natura 77826 (needs Scrambled
Bugs, whose only build is 1.5.97) · Druid Essentials LE 37665 ("do not use parts", world edits, mesh port) · Mysticism 27839
(second vanilla overhaul beside Odin) · Spell Research (theses and journals: the ledger vibe) · Arcanum, Venomancy (huge, Skyrim locations, CC needs) · Lost Grimoire (crash-fix DLL).

**Mark and Recall.** Morrowind: 18 magicka each (UESP). Magic Expanded's records (Expert, 500 and 250) re-tiered by our
patch to Apprentice Alteration, 40 magicka each, one mark; sold by the Dunmer mages (Stormhold, Thorn) and Soulrest's Imperial mage.

**Destruction (Argonian):** lightning (vanilla + Odin + Apocalypse, taught in the Valley of Storms), poison (ME + Odin, Sisei-Xul
at Aroxhu), rot/decay (Apocalypse), water (EDM), stone (EDM earth, Tsonac), drain (ME, Triumvirate), sludge (3 authored: Sludge,
Sludge Bolt, Mire = ME poison damage + Apocalypse Wither slow). Classic fire/frost/shock and atronachs sold by Dunmer and Imperial mages.
**Conjuration (Argonian):** 12 authored "Conjure X" summons of bound marsh creatures (record method: our NPC_ copy flagged
summonable + Summon Creature MGEF, as Summonable Spriggans and Conjurable Mudcrabs do): Novice mudcrab, swamp leech; Apprentice
kotu gava, bog dog; Adept crocodile, giant centipede, hackwing; Expert wamasu, giant snake, kagouti; Master spiny behemoth, storm wamasu
(tomes found, not sold); costs as vanilla summons of the level (107/150/214/322/358 stored).

**Communion pattern.** Blessing (8 h) to anyone not hostile there; communion once, after the tree's own deed. Learning moment = new
block `learn_power`: vanilla word-wall whisper and glow sounds (QSTWordWallWhisper2DLPSD, QSTWordWallGlowLPSD), the Greybeards'
word-giving streams (EFSH GreybeardPlayerPowerAbsorbFXS, ARTO FXGreybeardAbsorbObject), LearnWordImod, UIShoutLearnSingle, then
teach_spell. The word-wall streams themselves live in the Nordic glyph meshes, so the Greybeards' version is used.
- *Stormhold:* eggs stolen from the square's sap pool are in the outlaws' Silyanorn tunnels (place hook); fetch them by fight or
  sneak, return them to the pool; the minder takes you to the scar. Power "Storm's Answer": lightning cloak 10/s, resist shock 50%, 60 s (Odin effect).
- *Jal-Veesa* (after MQ heals the tree): Weeltul needs Sithis' beard from Reed-Sill Weir, where it hangs over the crocodile's
  shallows (both place records); bring it, the root warms. Power "Weir Ward": 60 s, poison and disease cannot take hold, magic on you dispelled.
Umpholo (lukiul) and Hist-shoot shrines get no communion. Use ending strengthens powers; Take/Give removes them.

**Ecology.** 20 bound kinds carry a disease on hit (19 of 24 regions), 11 a poison attack (17 regions); no traps or plants yet. Cures
and Resist Poison worth having; Resist Disease weak, kept only as blessings and one tome.

**Hardest calls (my leaning).** 1. Odin's rebalance of vanilla spells comes with it: accept (yes). 2. Spellmaking by Fourth Era
Spell-Crafting, not our own plugin (yes, gated to a Hist service). 3. Communion powers lost on the Take and Give endings (yes, as the plan does for blessings).
