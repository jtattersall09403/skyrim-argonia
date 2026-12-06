# Magic, delivered through the world build

The owner, issue #105, 2026-11-30:

"I accept the proposal, and yes to all your recommendations in section 16. To implement the plan, what from it (docs/research/magic/PROPOSAL.md) needs to be done now and what needs to be done at various later points? Go through that plan in very fine detail line by line so you understand every single action that needs to be taken. Make a new world phase plan doc for it in the same format as the others, with a link in it to the full proposal. Whatever can/should be done now, do it; for everything to be done later, put pointers in other plans wherever sensible. Look at our various agent skills and think about whether anything needs to go in them too (e.g. place drafting, people, services etc?). I basically don't want to have to remember to specifically ask for the plan to be delivered later on, I just want to progress through the world build and for this magic proposal to be delivered integrated throughout."

Section 16's four calls, all yes: Odin with its rebalance of vanilla spells; spellmaking by Fourth Era Spell-Crafting,
given at Helstrom after three communions (our own plugin only if it fails to load when first played); communion
powers taken away by the "Take" and "Give" endings; alchemy by Apothecary and Harvest Overhaul Redone instead of CACO.

Dropped, 2026-12-02 (#118, item 55): call 2, spellmaking, is dropped. There is no spell crafting in the game, no book of
spellmaking and no Fourth Era Spell-Crafting or Dynamic Persistent Forms; rows M6 and M13 are dropped and the book is
out of M33 and M38.

## Added by the lead

The full proposal: [research/magic/PROPOSAL.md](../research/magic/PROPOSAL.md), with its evidence beside it. Its
tables are data in [`newworld/sources/magic/magic.json`](../../newworld/sources/magic/magic.json): the mods and the
lines taken from each, the re-costs and Mark and Recall, the 32 authored spells, the 17 communion deeds, each
culture's sellers, teachers, casters and hostile casters, the sellers and trainers by place, the Sisei-Xul, the tomes
found, the quest spells, alchemy and the ecology's part. The place and quest skills read it, so a place drafted from
here on gets its magic without being told; this file says when each piece happens and where it is pointed to.

**When.** *now*: done in this phase's first lane. *stack*: the second commit series (branch `magic-stack`), landed
after the move of the world's origin (#111) because it makes the world's `db` stage and the stack stale. *patch*: the
magic patch plugin lane, one deliver lane after *stack* (records in `plugin/`, built to the ESP; no world rebuild).
A phase name (nw-06 to nw-12) means the work is met in that phase, by the row pointing here from its file.

**Status** is the last column: `done`, `owed` or `in <lane>`; it moves in the commit that does the work.

## The actions

| # | Proposal | Action | Needs first | When | Pointer | Status |
|---|---|---|---|---|---|---|
| M1 | §16 | The four calls recorded in owner-rulings | the owner's reply | now | docs/owner-rulings.md | done (254054aca) |
| M2 | §3a, §3b, §14 | Rows in `mods/dependencies.json` (group `magic`, after `magic-expanded`) and credits in `mods/sourcing-register.json`: Odin 46000/793864, Apocalypse 1090/793875, Elemental Destruction Magic Redux 37211/324214, Triumvirate 39170/237933, Apothecary 52130/447818, Harvest Overhaul Redone 2398/230540 (FOMOD: Plants and Creatures) | #111's move landed | stack | branch `magic-stack` | done (archives recorded, plugin names and picks from the archives) |
| M3 | §3, §4 | The tome-injecting start quests turned off in `tools/ArgoniaPlugin/shutdown.json` (`quests_sge_off`, which refuses an id it cannot find or that is not Start Game Enabled): `ODN_PopulateLists_Script`, `WB_PopulateLists_Quest`, `TVR_PopulateSpellBooks2_Quest`, `ZZEDMStartQuest`, each id confirmed from the staged plugin first; their feature quests and Apothecary's `MAG_GeneralControllerQuest` stay on; `mods/allowed-quests.json` regenerated from the staged load order | M5 | patch | magic.json `mods` | done (shutdown.json; read back: the four quests' Start Game Enabled off in Argonia.esp) |
| M4 | §3, §5 | `stack.py fetch --record` writes each new row's archive and sha256; `tools/stack_check.py` reads each SKSE DLL from the fetched archives (passed from the evidence copy) | M2 | stack | world-build skill, Stack changes | done; stack_check refuses any Address Library DLL built before its runtime family |
| M5 | §14 | Stage, push, houseCARL sweep (no missing master, no contested DLL) and the main-menu load with the six rows | M4 | stack | world-build skill | staged (rc=0, 2026-11-30); push and houseCARL with the deploy |
| M6 | §5, §16 call 2 | dropped (2026-12-02, #118): spell crafting is not in the game | - | - | - | dropped |
| M7 | §3b | Patch: Magic Expanded's nine re-costs (Command Lesser Creature, Command Creature, Drain Stamina, Invigoration, Swift Swim, Resist Poison, Slowfall, Bound Warhammer, Bound Greatsword) to the vanilla cost of their level and shape, measured from Skyrim.esm | M5 | patch | magic.json `recost` | done: measured, four out of range re-costed (Command Lesser Creature 53, Command Creature 99, Drain Stamina 51, Invigoration 103); Swift Swim, Resist Poison, Slowfall and the two bound weapons are within vanilla's range for their level and left (patch.json); read back |
| M8 | §6 | Patch: Magic Expanded's Mark and Recall to Alteration, Apprentice, 40 magicka each, one mark (Morrowind 18 of 40 to 90; ours 40 of 100); Odin's pair and Apocalypse's Milestones never sold, placed or given | M5 | patch | magic.json `recost.mark_and_recall` | done: read back 40 magicka, ManualCostCalc, AlterationApprentice25, effects at skill 25 |
| M9 | §7 | Patch: Cure Disease (Expert 500) and Cure Poison (Adept 250) re-tiered to Apprentice, sold widely | M5 | patch | magic.json `recost.retiered` | done: read back 88, Apprentice |
| M10 | §11 | Patch: Sludge, Sludge Bolt, Mire (Destruction) and Lesser Swift Swim (Alteration Novice, the Novice step of Magic Expanded's Swift Swim: 30 seconds, 103 magicka, the cost of Skyrim's Novice self-cast Alteration; owner, 2026-12-06, the opening's spells from the plan) with their tomes; costs as in magic.json | M5 | patch | magic.json `authored` | done: ARG_SpellSludge, ARG_SpellSludgeBolt, ARG_SpellMire, ARG_SpellLesserSwiftSwim with their tomes, each with effects of its own in Destruction (Novice, Apprentice, Adept) so it trains Destruction; questcheck reads back the school of every authored spell and summon |
| M11 | §10, §11 | Patch: twelve summons (actor copy marked summonable, a summon effect at 60 seconds, the spell; 36 records) and their tomes; each copy at its record's strength, never levelled. The creatures of asset-only mods (Here There Be Monsters, Curse of Cipactli, King of the Murkmire) are copied from the ecology stage's copies in our world file, not their plugins | M5 | patch | magic.json `authored` | done: twelve summons with their tomes (patch.json `summons`): each creature a copy in Argonia.esp of the world file's copy (ArgoniaNewWorld.esm is a master), summonable, at its fixed level; read back |
| M12 | §8, §11 | Patch: the 17 communion powers (greater powers, once a day) and 17 stronger copies for the "Use" ending, each from the effect named; Lilmoth's and Teel-Fen's fall back if Triumvirate is left out | M5 | patch | magic.json `communion` | done: seventeen powers with their stronger copies, read back. Breath of Spores is a paralysis centred on the player, 15 feet across, for 5 seconds (the proposal's 'every foe within 15 feet'; it holds whoever is in the area). Still the Beasts uses Kyne's Peace's own effects, so only animals are calmed, never people; a creature with no ActorTypeAnimal keyword is not calmed. Call Vipers calls one viper, since Skyrim keeps one summon without Twin Souls |
| M13 | §5 | dropped (2026-12-02, #118): spell crafting is not in the game | - | - | - | dropped |
| M14 | §12, §9 | Sellers' sheets: one vendor list per seller of magic.json `sellers` (about 25), filled from the place's trader list when its place is stocked; the Sisei-Xul's rank-gated sheets at Helstrom, Aroxhu and Tsonac | M7 to M11; the seller's place drafted | each place's draft | place-stock skill, Traders; nw-06, nw-08, nw-09, nw-11 | owed |
| M15 | §12, §7, §9 | Hostile casters: each casting people group's actors are records of their own carrying its spells (`newworld/sources/magic/magic.json` `hostile_spells`, keyed by the group), made by the ecology stage (`tools/newworld/ecology/place.py`, the world writer `NewWorld.cs`). SPID cannot tell the groups apart (they share faces and factions). Until M10 and M11 are built, Sludge, Sludge Bolt, Mire and Conjure Crocodile stand as Poison Spray and Viperbolt | M5 | the rebuild after #111's move (branch `magic-ecology`) | nw-03b (ecology) | built on `magic-ecology`; runs with the ecology stage |
| M16 | §12 | Friendly people cast: the culture's `people_cast` (healers Fast Healing, guards Lightning Bolt, grave-singers Turn Undead) on the actor bases of the trades named | M5 | each place's draft | place-routines skill, Actor bases; nw-06 to nw-11 | owed |
| M17 | §12 | Trainers the plan lacked (Jarecai's fire-keeper, the Hutan-Tzel totem-carver, Korydon's elder, Uluo's tree-minder) | M18 | each place's draft | place-people skill; nw-08, nw-11 | owed |
| M18 | §15 | Place records: the new sellers and trainers and the extended sheets of magic.json `sellers` and `trainers` as `gives` rows of the research records (Stormhold, Soulrest, Thorn, Gideon, Yulca, Hirecan, Archon, Helstrom, Aroxhu, Tsonac, Jal-Veesa, Uluo, Korydon, Jarecai, Blackrose, Seafalls) | none | stack (the `db` stage reads them) | branch `magic-stack` | owed |
| M19 | §15, §8 | Place records: a `communion` give kind, and one communion give at each of the 17 trees naming its power and deed | M18 | stack | branch `magic-stack` | owed |
| M20 | §12 | Tomes found: Velothi ruins the Adept tomes; Ayleid ruins of Barsaebica Bone Spirit, Mass Soul Trap, Thundering Grasp; Kothringi ruins Darkness, Reveal Secrets; Naga camps poison tomes; wrecks foreign tomes; the two Master summons at the Murkwood dream-wallow and the Valley of Storms nest; Masters never sold | M10, M11; the place drafted | each ruin's, camp's and wreck's draft | place-stock skill; nw-09, nw-11 | owed |
| M21 | §7 | Disease and poison traps (Skyrim's own records) in ruins and caves | the dungeon drafted | each dungeon's draft | place-stock skill; nw-09, nw-11 | owed |
| M22 | §4 | Alchemy in the ecology: the harvestables place vanilla FLOR records by reference, so they take Harvest Overhaul Redone's yields and Apothecary's ingredient effects from the load order with no change of ours (the census lists ingredients, not effects; the kits list goods, not numbers). Owed: the four FLOR and INGR records the harvest stage mints itself (`out/newworld/plugin/ecology/harvest/records.json`) take a yield in Harvest Overhaul Redone's pattern | M5 | patch | nw-03b (ecology) | owed |
| M23 | §4 | Lilmoth's Black-Tongue Brews sells poisons and potions from the kits; Aroxhu's dye-and-sap alchemy table beside the Hist and the shops' tables are the stations (no portable station) | the place drafted | Lilmoth's and Aroxhu's drafts | place-stock, place-dressing; nw-08, nw-09 | owed |
| M24 | §15 | `story/lore/topics/magic-practice.md`: the two traditions, the five schools, native conjuration as calling the marsh's creatures, communion | none | now | lore | done |
| M25 | §15, §10 | `story/design/quests/spell-groups.md` gains the new mods' spells (it lists what is in the game), the story explorer regenerated and republished | M2 | stack | branch `magic-stack` | owed |
| M26 | §8, §14 | Blocks `learn_power` (station 26), a quest found at its site (27), the spell test (25), the yield (24), the message-box choice (15): built; the owner's walk of their stations | the block-test walk | as the block-test walk is | owner-108-block-test-walk | done (built); walk owed |
| M27 | §14, §8 | The block "handing in a potion the player made" (`take_made_potion`, station 33: SKSE's own Papyrus, no plugin of ours), proven once by the block test before Aroxhu's deed | none | before Aroxhu's deed is built | docs/design/blocks.md | done (built); walk owed |
| M28 | §8 | Each tree's scar: the scar activator, the whisper trigger round the tree and the glow at the scar, placed by the place's story step at each of the 17 trees; no scar at Umpholo, the Hist-shoot shrines or Seafalls | the tree's place drafted | each tree's draft | place-story skill | owed |
| M29 | §8 | The communion deeds, one minor quest each, written through the quest skills (quest-write, review, paper playtest) when its tree's place is drafted, built at the next quest build: Helstrom, Vel-Sapha, Archon, Aroxhu, Blackrose, Jarecai, Korydon, Lilmoth, Noota Nara, Stormhold, Truowa, Tsonac, Uluo, Sarth-Hul, Marzai | the tree's place drafted; M12; M26; Aroxhu M27 | the phase that drafts each tree (nw-06 Helstrom; the rest nw-08, nw-09 or nw-11), built by nw-12 at the latest | quest-write skill; nw-06, nw-08, nw-09, nw-11, nw-12 | owed |
| M30 | §8, §13 | Teel-Fen Weir's communion at the end of MQ3, Jal-Veesa's deed (Weeltul, Sithis' beard at Reed-Sill Weir) once the main quest heals its tree | M12, M26 | the opening act | nw-07 | Teel-Fen's done (MN03's truth and comfort endings teach Wall of Trees by `learnPower`, the young tree's light; the give row says so); Jal-Veesa's owed |
| M31 | §8, §13, §16 call 3 | The endings: "Use" swaps every communion power for its stronger copy; "Take" and "Give" take every communion power (`forget_spell`), beside the blessings the plot already changes | M12 | the main quest's endings built | nw-10 | owed |
| M32 | §13 | The final fight's helps: the Toklea elder's tome chosen from the guardian's weakness (Lightning Fury for shock, Fire Storm for fire); the steward's storm scrolls are Stormcell; the paralysing scrolls are Paralysis Rune | M5 | the main quest's last quests written and built | nw-10 | owed |
| M33 | §5, §9, §13 | The Sisei-Xul's line: the rank sellers; the line's spells unchanged | M29 (three deeds) | the Sisei-Xul's quests written | nw-08 if its opening is in the slice, else nw-10 | owed |
| M34 | §13 | The Shadowscales' rank rewards gain Darkness and Step Through Shadows; House Cardruhn's sellers gain Bone Spirit; the Eelskins keep Telekinesis | M5 | those lines' quests written | nw-08, nw-10 | owed |
| M35 | §12, §9 | How people speak of magic: each speaker brief carries its culture's magic (what its people cast and sell, communion, the Sisei-Xul) so general dialogue names it as the people know it | none | each place's talk | talk-write skill; nw-06 to nw-11 | owed |
| M36 | §11 | Names and wording: the 32 authored names as written; mod spells keep their names; text-review on every player-visible string | M7 to M12 | patch | text-review skill | done: a reader pass over the 32 names and 15 tome names (two notes: Storm Skin and Swift Swimmer could read Skin of Lightning and Swift Swimming; both are the proposal's names, accepted by the owner, so they stand); the linter 0 hits; the tomes carry no description text |
| M37 | §14 | The patch plugin built with the quest build at the lead's end-of-batch build; no world rebuild | M7 to M12 | patch | quest-build skill | owed |
| M38 | §6, §8, §10, §5 | The owner's walk checks, each at a place that is built: Mark and Recall and one summon (Conjure Mudcrab) taken from the chest at the proving ground's post 35, read, Mark cast there and Recall cast from another built place (Helstrom, or an isle), cast for 40, one mark, the mudcrab summoned; a communion learnt at a scar (when its deed is built) | the deploy after *patch*; the deed for the last | that deploy | docs/phases/owner-108-block-test-walk.md (post 35) | station built (pg32); the last owed |
| M40 | all | The skills that meet magic name its data: place-plan, place-people, place-routines, place-stock, place-story, place-research, talk-write, quest-write, world-build | none | now | the skills | done |
| M41 | all | A row pointing here in each phase file whose work includes magic: nw-03b, nw-06, nw-07, nw-08, nw-09, nw-10, nw-11, nw-12 | none | now | those files | done |

## The lead's command list for the stack series (after #111's move)

On the build VM, the main tree level with origin, no rebuild running:

1. `tooling/lane_land.sh <worktree>` with the branch `magic-stack` (its commits: the six mod rows with their
   plugins in load order, credits and AI-clause evidence; the research records' magic gives and the `communion`
   give kind; spell-groups). Each row's `check` says its plugin file names are read from the archive at the first
   fetch: correct a name there if the fetch shows another.
2. `python3 infra/gpu-box/stack.py fetch --record` (writes the six new rows' archives and sha256; commit them).
3. `python3 tools/stack_check.py` over the two DLLs; `stack.py stage`; `stack.py push`; houseCARL on the play machine.
4. `tools/newworld/rebuild.sh plan`, then the rebuild straight after the origin's move: `db` and what reads
   `place_give` run, and `ecology` for M22 (no ground stage).
5. `python3 -m tools.newworld.story_explorer` and republish to its url (spell-groups changed).
6. Brief the patch lane (M7 to M12, M15, M36, M37) from this file.
