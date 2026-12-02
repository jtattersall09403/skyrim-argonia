# The candidate mods, item by item (evidence for the magic proposal)

Written 29 November 2026 for [PROPOSAL.md](PROPOSAL.md), section 3. Every mod the proposal adopts, drops or rejects is
here with what is actually inside it, what each spell does, and a verdict on the items we would want or could take. How
it was measured, so it can be repeated:

- **Spells and effects** come from the mod's own plugin: the main file was fetched through the Nexus API with our key
  (the same fetch path as `infra/gpu-box/stack.py`), its plugin read with a small throwaway reader (spell cost, delivery,
  school and tier from the spell's own half-cost perk, effects and magnitudes), and the download deleted. Nothing is in
  the repository but this text. Effects drawn from Skyrim's own records show only when the mod names them, so a spell
  built wholly on vanilla effects shows "no named effect". School and tier come from the spell's perk and can be one tier
  off for a few spells; the tier in the mod's description is the truth where they differ.
- **DLL verdicts** come from `tools/stack_check.py`'s own judgement (`analyse_dll` and `judge`, runtime 1.7.104 under
  SKSE 2.3.1), the check the stack already uses; "loads" means the file passes that check, which is a reading of the file
  and not a game run.
- **Permission words** are quoted from each mod's description on Nexus. The Nexus API does not give the permissions panel
  and the site refuses our fetch, so every row ends with "permissions panel: owner to read". "None stated" means the
  description says nothing about permissions.
- Costs for concentration spells are per second. Magnitudes are as the plugin holds them (damage, percent or points).
- The names used for the games are Nexus's: `skyrimspecialedition` (SE) and `skyrim` (the 2011 game, LE).

## A. Held or adopted


### Magic Expanded (held)

[Nexus SE 133435](https://www.nexusmods.com/skyrimspecialedition/mods/133435), Destructor36, v5.1 (11 Aug 2026), 46 endorsements, main file 788301 (1 MB). Plugin and scripts; SKSE required; our row already holds it. Description permission words: none stated. Permissions panel: owner to read.

- **Poison Spray** (Destruction Apprentice, 27 magicka a second, aimed concentration; Poison Spray(10 3s)): TAKE: the native Apprentice poison stream; Poison Spray is also in the plan's Sisei-Xul list.
- **Viperbolt** (Destruction Apprentice, 98 magicka, aimed fire and forget; Viperbolt(15)): TAKE: the Apprentice poison bolt of the native line.
- **Potent Viperbolt** (Destruction Adept, 249 magicka, aimed fire and forget; Potent Viperbolt(35)): TAKE: Adept step of the same line.
- **Deadly Viperbolt** (Destruction Expert, 451 magicka, aimed fire and forget; Deadly Viperbolt(60)): TAKE: Expert step; the poison line has no Expert elsewhere in the chosen mods.
- **Toxic Cloud** (Destruction Master, 151 magicka, aimed fire and forget; Toxic Cloud(10 30ft 10s)): TAKE: the line's Master (150 magicka for a 30 foot cloud, 10 a second for 10 seconds); sold or found as the Master poison.
- **Poison Cloak** (Destruction Adept, 316 magicka, self fire and forget; Poison Cloak(10 60s)): TAKE: Adept self-cloak of the poison line.
- **Poisonous Touch** (Destruction Adept, 89 magicka, target fire and forget; Perk Impact Stagger(0.3); Poisonous Touch(10 6s)): TAKE: Adept hit-and-poison touch.
- **Absorb Health** (Restoration Expert, 148 magicka a second, aimed concentration; Absorb Health(15 1s); Absorb Health(1)): TAKE: native drain and absorb line, Expert.
- **Absorb Magicka** (Restoration Adept, 135 magicka a second, aimed concentration; Absorb Magicka(20 1s); Absorb Magicka(1)): TAKE: Adept.
- **Absorb Stamina** (Restoration Apprentice, 87 magicka a second, aimed concentration; Absorb Stamina(25 1s); Absorb Stamina(1)): TAKE: Apprentice.
- **Drain Magicka** (Destruction Adept, 363 magicka, aimed fire and forget; Drain Magicka(250 30s)): TAKE: Adept.
- **Drain Stamina** (Destruction Apprentice, 290 magicka, aimed fire and forget; Drain Stamina(250 30s)): TAKE: Apprentice.
- **Cure Disease** (Restoration Expert, 500 magicka, self fire and forget; Cure Disease): TAKE: Expert in the mod; our patch re-tiers it where the plan sells cures at rank.
- **Cure Poison** (Restoration Adept, 250 magicka, self fire and forget; Cure Poison): TAKE: Adept in the mod; poison is in 11 of our creature kinds, so this is the cure players will want first.
- **Disease Immunity** (Restoration Adept, 501 magicka, self fire and forget; Resist Disease(100 300s)): TAKE: the one Resist Disease tome (section 7 of the proposal).
- **Regeneration** (Restoration Adept, 218 magicka, self fire and forget; Fortify Healing Rate(25 300s)): TAKE: Adept; source of the Truowa power's pattern.
- **Rapid Regeneration** (Restoration Master, 467 magicka, self fire and forget; Fortify Healing Rate(50 300s)): TAKE: Master.
- **Invigoration** (Restoration Novice, 145 magicka, self fire and forget; Fortify Stamina Rate(25 300s)): TAKE: Novice stamina regeneration.
- **Rapid Invigoration** (Restoration Adept, 311 magicka, self fire and forget; Fortify Stamina Rate(50 300s)): TAKE: Adept.
- **Swift Swim** (Alteration Apprentice, 129 magicka, self fire and forget; Swift Swim(60s)): TAKE: Apprentice swimming speed; the Archon power's pattern.
- **Water Walking** (Alteration Adept, 143 magicka, self fire and forget; Water Walking(60s)): TAKE: Adept; the Uluo power's pattern.
- **Water Strider** (Alteration Adept, 287 magicka, target fire and forget; Water Walking(60s)): TAKE: Adept, cast on another.
- **Tinur's Hoptoad** (Alteration Apprentice, 39 magicka, self fire and forget; Jump(100 10s)): TAKE: Apprentice jump.
- **Greater Hoptoad** (Alteration Adept, 112 magicka, self fire and forget; Jump(200 10s)): TAKE: Adept.
- **Superior Hoptoad** (Alteration Expert, 284 magicka, self fire and forget; Jump(320 10s)): TAKE: Expert.
- **Slowfall** (Alteration Apprentice, 107 magicka, self fire and forget; Slowfall(0.5 20s)): TAKE: Apprentice.
- **Greater Slowfall** (Alteration Expert, 214 magicka, self fire and forget; Slowfall(0.9 20s)): TAKE: Expert.
- **Mark** (Alteration Expert, 500 magicka, self fire and forget; Mark): TAKE: re-tiered to Apprentice, 40 magicka (section 6): ME's own is Expert, 500.
- **Recall** (Alteration Expert, 250 magicka, self fire and forget; Recall): TAKE: same, 40 magicka (ME's is Expert, 250).
- **Command Lesser Creature** (Illusion Novice, 265 magicka, target fire and forget; Command Creature(50 60s)): TAKE: Novice.
- **Command Creature** (Illusion Apprentice, 568 magicka, target fire and forget; Command Creature(100 60s)): TAKE: Apprentice.
- **Command Greater Creature** (Illusion Adept, 888 magicka, target fire and forget; Command Creature(150 60s)): TAKE: Adept.
- **Command Lesser Humanoid** (Illusion Adept, 398 magicka, target fire and forget; Command Humanoid(50 60s)): TAKE: Adept.
- **Command Humanoid** (Illusion Expert, 853 magicka, target fire and forget; Command Humanoid(100 60s)): TAKE: Expert; fallback for the Lilmoth power when Triumvirate is absent.
- **Command Greater Humanoid** (Conjuration Master, 1332 magicka, target fire and forget; Command Humanoid(150 60s)): TAKE: Master (a Conjuration spell in the mod).
- **Silence** (Illusion Expert, 281 magicka, aimed fire and forget; Silence(1000 20s)): TAKE: Expert; the Kothringi ruin undead cast it.
- **Blind** (Illusion Apprentice, 56 magicka, target fire and forget; Blind(100 60s)): TAKE: Apprentice.
- **Mass Blind** (Illusion Expert, 568 magicka, aimed fire and forget; Blind(100 60ft 60s)): TAKE: Expert; the Marzai power's pattern.
- **Throw Noise** (Illusion Apprentice, 75 magicka, location fire and forget; Throw Noise(1ft)): TAKE: Apprentice; the Lampbearers' spell in the plan.
- **Calm Rune** (Illusion Adept, 271 magicka, location fire and forget; Calm Rune(20 30s)): TAKE: Adept rune.
- **Fear Rune** (Illusion Adept, 316 magicka, location fire and forget; Fear Rune(20 30s)): TAKE: Adept rune.
- **Paralysis Rune** (Alteration Adept, 337 magicka, location fire and forget; Paralysis Rune(20 10s)): TAKE: Adept; the final fight's paralysing scrolls.
- **Dispel** (Restoration Expert, 554 magicka, self fire and forget; Dispel(100)): TAKE: Expert; the Jal-Veesa power's pattern.
- **Dispel Other** (Restoration Expert, 554 magicka, aimed fire and forget; Dispel Other(100)): TAKE: Expert.
- **Mass Dispel** (Restoration Master, 1109 magicka, self fire and forget; Mass Dispel(100 40ft)): TAKE: Master.
- **Mass Soul Trap** (Conjuration Expert, 172 magicka, aimed fire and forget; Soul Trap(30ft 60s)): TAKE: Expert; held in Ayleid ruin tomes.
- **Resist Poison** (Alteration Apprentice, 126 magicka, self fire and forget; Resist Poison(25 60s)): TAKE: Apprentice; poison hurts more here (no natural healing).
- **Greater Resist Poison** (Alteration Expert, 270 magicka, self fire and forget; Resist Poison(50 60s)): TAKE: Expert.
- **Stormcell** (Destruction Master, 1668 magicka, self fire and forget; Storm Call Effect 2(10 60s); Stormcell(120 60s)): TAKE: Master weather spell; the steward's storm scrolls.
- **Bound Mace** (Conjuration Novice, 92 magicka, self fire and forget; Bound Mace(120s); Mystic Mace(120s)): TAKE: Novice bound weapon (foreign Conjuration).
- **Bound War Axe** (Conjuration Novice, 92 magicka, self fire and forget; Bound War Axe(120s); Mystic War Axe(120s)): TAKE: Novice.
- **Bound Warhammer** (Conjuration Apprentice, 168 magicka, self fire and forget; Bound Warhammer(120s); Mystic Warhammer(120s)): TAKE: Apprentice.
- **Bound Greatsword** (Conjuration Apprentice, 168 magicka, self fire and forget; Bound Greatsword(120s); Mystic Greatsword(120s)): TAKE: Apprentice.
- **Bound Cuirass** (Conjuration Adept, 152 magicka, self fire and forget; Bound Cuirass(120s); Mystic Cuirass(120s)): TAKE: Adept.
- **Bound Helmet** (Conjuration Adept, 122 magicka, self fire and forget; Bound Helmet(120s); Mystic Helmet(120s)): TAKE: Adept.
- **Bound Gauntlets** (Conjuration Adept, 92 magicka, self fire and forget; Bound Gauntlets(120s); Mystic Gauntlets(120s)): TAKE: Adept.
- **Bound Boots** (Conjuration Adept, 92 magicka, self fire and forget; Bound Boots(120s); Mystic Boots(120s)): TAKE: Adept.
- **Bound Shield** (Conjuration Adept, 206 magicka, self fire and forget; Bound Shield(120s); Mystic Shield(120s)): TAKE: Adept.
- **Bound Armor** (Conjuration Expert, 558 magicka, self fire and forget; Bound Cuirass(120s); Mystic Cuirass(120s); Bound Helmet(120s)): TAKE: Expert full set.
- **Teleportation** (Alteration Adept, 125 magicka, location fire and forget; Teleportation): NOT TAKEN: a short-range blink; Morrowind has no blink and Mark and Recall must pass the boats.
- **Resurrection** (Restoration Master, 1200 magicka, target fire and forget; Resurrect Animation(100 6s); Resurrection): NOT TAKEN: a Master revive; no story use, and returning a dead person bypasses the Hist's own rules.

Not taken as families: the Weakness lines (Fire, Frost, Shock, Poison, Magic and their Dire and Mass forms), the Resist Fire, Frost, Shock and Magic lines (Odin's Resist Elements does one spell for all four), Fortify Health, Magicka and Stamina, the carry-weight lines (Ease Burden, Pack Mule, Beast of Burden), the time lines (Slow Time, Grip Time, the Clock spells), Telekinetic Grip, the Force lines, Twister, Whirlwind and Cyclone, the touch lines (Fire Bite to Stormhand), Spelldrinker and Reflect Damage, Corrode and Disintegrate, Disarm, Burden, Command Undead (Cardruhn's necromancy is already full), Blind and Night-Eye variants, Phantom Form and Etherialize, Sanctuary, Analyze, Whiteout and Conflagration (weather, Nordic in feel). A count of the taken list: 59 spells, which is the proposal's "about 60".

Every other spell by name (79 named spells; 12 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Speed Clock, Slow Clock
  - Alteration Apprentice: Ease Burden, Slow Time, Resist Fire, Resist Frost, Resist Shock
  - Alteration Adept: Frost Shield, Flame Shield, Disarm, Resist Magic, Burden, Shock Shield, Greater Slow Time
  - Alteration Expert: Grip Time, Cyclone, Greater Resist Fire, Greater Resist Shock, Pack Mule, Greater Resist Frost, Mass Burden, Greater Teleportation, Superior Slow Time
  - Alteration Master: Beast of Burden, Greater Resist Magic, Superior Teleportation, Greater Speed Clock, Greater Slow Clock, Telekinetic Grip
  - Conjuration Apprentice: Conjure Ghost
  - Destruction Apprentice: Weakness to Fire, Weakness to Frost, Weakness to Poison, Weakness to Shock, Twister, Entropic Bolt, Fire Bite, Cold Touch, Shock, Slight Force
  - Destruction Adept: Weakness to Magic, Whirlwind, Corrode Armor, Force
  - Destruction Expert: Dire Weakness to Fire, Dire Weakness to Frost, Dire Weakness to Poison, Dire Weakness to Shock, Disintegrate Weapon, Disintegrate Armor, Withering Bolt, Powerful Force, Scorching Blow, Arctic Blow, Stormhand, Mass Weakness to Fire, Mass Weakness to Frost, Mass Weakness to Shock
  - Destruction Master: Dire Weakness to Magic, Whiteout, Conflagration
  - Illusion Novice: Void Gazer
  - Illusion Apprentice: Night-Eye, Command Lesser Undead
  - Illusion Adept: Enduring Night-Eye, Phantom Form, Command Undead
  - Illusion Expert: Sanctuary, Command Greater Undead
  - Restoration Novice: Analyze
  - Restoration Apprentice: Fortify Stamina
  - Restoration Adept: Fortify Health, Greater Fortify Stamina
  - Restoration Expert: Spelldrinker, Reflect Damage, Greater Fortify Health, Fortify Magicka
  - Restoration Master: Greater Fortify Magicka, Greater Spelldrinker

### Odin - Skyrim Magic Overhaul

[Nexus SE 46000](https://www.nexusmods.com/skyrimspecialedition/mods/46000), Enai Siaion, v3.2.0 (23 Aug 2026), 31,297 endorsements, main file 793864 (30 MB). Plugin and scripts, no DLL. 315 spell records (199 new). One plugin quest, `ODN_PopulateLists_Script`, puts the new tomes in lists 90 seconds after load; eight other quests run features (`ODN_MarkAndRecall_Quest`, `ODN_Milestones_Quest`, `ODN_DamageLock_Quest` and the like). Odin also improves the vanilla spells (costs, damage, area, scrolls, staves): that is the one wide change. The author's FAQ says it replaces the overlap with Apocalypse (Odin's Mark and Recall is a lower level variant of Apocalypse's Milestones), and that Mysticism and Odin should not be combined. Description permission words: none stated. Permissions panel: owner to read.

- **Lightning Grasp** (Destruction Apprentice, 17 magicka a second, aimed concentration; Lightning Grasp(15 3ft 1s)): TAKE: Apprentice hand of forked lightning, 15 shock a second; the native lightning line.
- **Charged Storm** (Destruction Adept, 99 magicka a second, aimed concentration; Charged Storm(35 5ft 1s)): TAKE: Adept, 35 a second in a 5 foot spread.
- **Thundering Grasp** (Destruction Expert, 147 magicka a second, aimed concentration; Thundering Grasp(50 5ft 1s)): TAKE (added this pass): Expert, 50 a second; fills the line's Expert step.
- **Lightning Nova** (Destruction Expert, 317 magicka, self fire and forget; Lightning Nova(50 30ft); Lightning Nova Disintegrate(200 30ft 1s)): TAKE (added this pass): Expert ring of 50 shock in 30 feet; for the Stormhold and Valley of Storms crowds.
- **Lightning Fury** (Destruction Master, 182 magicka a second, aimed concentration; Lightning Fury(125 25ft 1s)): TAKE: Master, 125 a second; found as the Expert-and-above lightning tome.
- **Shocking Strikes** (Destruction Adept, 183 magicka, self fire and forget; Shocking Strikes(15 60s); Shocking Strikes(40)): TAKE as pattern: for 60 seconds power attacks inflict a lightning burst; the Noota Nara power copies the shape with fire.
- **Black Hand** (Restoration Adept, 62 magicka a second, aimed concentration; Black Hand(25 1s)): TAKE, with its school corrected: it is a Restoration spell in Odin (Adept, 25 poison a second wind), not Destruction as the first proposal listed it.
- **Waterbreathing** (Alteration Adept, 222 magicka, self fire and forget; no named effect): TAKE: Adept; planned for the Sisei-Xul and asked for by quests.
- **Resist Elements** (Alteration Adept, 268 magicka, self fire and forget; Resist Elements(35 60s); Fire Shield(35 60s); Frost Shield(35 60s)): TAKE: Adept, 35 per cent against fire, frost, shock and poison for 60 seconds; the Aroxhu power's pattern.
- **Hush** (Illusion Apprentice, 57 magicka, aimed fire and forget; Hush(75); Stunted Magicka(1000 10s)): TAKE: Apprentice, silences the target's magic; the Agaceph's.
- **Mute** (Illusion Adept, 123 magicka, aimed fire and forget; Mute(150 15ft); Stunted Magicka(1000 15ft 15s)): TAKE: Adept area silence; the Agaceph's.
- **Spider Touch** (Restoration Novice, 23 magicka, target fire and forget; Spider Touch(2 10s)): NOT TAKEN: Novice Restoration poison touch (2 a second for 10 seconds); our Sludge fills Novice.
- **Viperbolt** (Restoration Apprentice, 78 magicka, aimed fire and forget; Viperbolt(2 20s)): NOT TAKEN: duplicate of Magic Expanded's Viperbolt by name; one source only (ME's, which is Destruction).
- **Viperblast** (Restoration Adept, 172 magicka, aimed fire and forget; Viperblast(4 15ft 20s)): NOT TAKEN: Adept poison burst (4 a second for 20 seconds, area); ME's Potent Viperbolt covers the tier.
- **Toxic Cloud** (Restoration Expert, 408 magicka, aimed fire and forget; Toxic Cloud(6 30s)): NOT TAKEN: duplicate of ME's Toxic Cloud.
- **Poison Nova** (Restoration Master, 1152 magicka, self fire and forget; Poison Nova(15 40ft 30s)): NOT TAKEN: Master ring of poison, 15 a second for 30 seconds in 40 feet; ME's Toxic Cloud already holds the poison Master.
- **Accelerated Decay** (Conjuration Expert, 428 magicka, target fire and forget; Accelerated Decay(20s)): NOT TAKEN: destroys a corpse with poison, 10 per cent of its health a second; a good rot effect, but Apocalypse's Necroplague and Decompose hold that ground.
- **Mark and Recall** (Alteration Expert, 900 magicka, self fire and forget; Mark and Recall): NOT TAKEN: Odin's single spell (Expert, 900) places an anchor or returns to it; Morrowind's pair is the shape we want, and ME's pair is what the patch re-tiers.
- **Selyn's Mist Slippers** (Alteration Expert, 215 magicka, self fire and forget; Selyn's Mist Slippers(60s); Alteration Casting Glow Visuals): NOT TAKEN: Expert water walking, 60 seconds; ME's Water Walking is Adept.
- **Conjure Gloom Wraith** (Conjuration Adept, 251 magicka, location fire and forget; Conjure Gloom Wraith(60s)): NOT TAKEN: ghosts are the foreigners' and Cardruhn's; the plan's necromancy is full.
- **Corrosion** (Alteration Adept, 203 magicka, aimed fire and forget; Disintegrate(125 30s)): NOT TAKEN: Adept armor-breaker; ME's Corrode Armor does the job, unused.

Improved vanilla spells (the whole change, kept): Flames to Fire Storm, Frostbite to Blizzard, Sparks to Lightning Storm, Chain Lightning, the Healing line, Wards (cheaper, regenerating, no armor bonus), the atronachs, Reanimate, Circle of Protection, Turn Undead, Paralyze, Muffle, Calm, Fear, Fury, Frenzy, Pacify, Courage, Rally, Magelight and Candlelight, with scrolls and staves that now carry the same effects. These are the vanilla spells the foreign sellers sell and the ones the plan names (Detect Dead, Circle of Protection, Muffle, Invisibility and the rest).

Every other spell by name (204 named spells; 75 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Candlelight, Feet of Notorgo
  - Alteration Apprentice: Magelight, Loot, Latch Crack, Gonar's Greed, Alter Body, Slowfall, Ease Burden, Haste Mount, Ondusi's Opening
  - Alteration Adept: Equilibrium, Transmute, Ash Shell, Buried Storage, Early Warning, Barricade, Web, Vulnerability, Enfeeble, Orc Strength, Orc Hit, Force Bolt, Haste, Lighten Load, Ondusi's Unhinging, Detect Life
  - Alteration Expert: Paralyze, Ash Rune, Ocato's Spell Trigger, Dazzling Flash, Dazzling Burst, Wyress' Curse, Dire Corrosion, Ekash's Locksplitter, Dire Vulnerability, Leaguestep, Greater Haste, Daynar's Relief, Detect Dead
  - Alteration Master: Mass Paralysis, Create Object, Mass Haste, Mass Weakness to Elements, Legacy Milestones, Dragonhide
  - Conjuration Novice: Conjure Familiar, Reanimate Lesser Corpse, Bound War Axe, Bound Mace
  - Conjuration Apprentice: Reanimate Corpse, Flaming Familiar, Conjure Boneman, Conjure Clannfear, Bound Greatsword, Bound Warhammer, Entropic Life, Exhume Wolf, Conjure Flame Atronach
  - Conjuration Adept: Banish Daedra, Reanimate Greater Corpse, Conjure Mistman, Conjure Ash Spawn, Conjure Seeker, Conjure Daedroth, Conjure Sanctified Wraith, Entropic Armor, Soul Harvest, Conjure Frost Atronach, Conjure Feline Familiar
  - Conjuration Expert: Expel Daedra, Command Daedra, Dread Zombie, Conjure Dremora Lord, Conjure Wrathman, Conjure Clannroths, Soul Shroud, Conjure Dread Shade, Conjure Houndmaster, Conjure Ursine Familiar, Entropic Power, Conjure Storm Atronach
  - Conjuration Master: Flame Thrall, Frost Thrall, Storm Thrall, Dead Thrall, Daedric Thrall
  - Destruction Novice: Ghost Touch
  - Destruction Apprentice: Arctic Blast, Taldam's Scorcher
  - Destruction Adept: Chain Lightning, Ice Shards, Stormhand, Flame Darts, Immolate, Winter's Grasp, Blazing Hit, Freezing Hit, Shocking Hit, Blazing Strikes, Freezing Strikes, Firehand, Frosthand, Fireball
  - Destruction Expert: Wall of Flames, Wall of Frost, Wall of Storms, Wildfire, Ice Nova, Blast Wave, Firebloom, Frostbloom, Shockbloom, Arctic Frost
  - Destruction Master: Oblivion Storm, Fire Storm, Blizzard, Lightning Storm, Flame Tempest, Black Winter
  - Illusion Novice: Courage, Fury, Crying Eye, Clairvoyance
  - Illusion Apprentice: Calm, Fear, Muffle, Simulacrum, Command, Tevral's Sensor
  - Illusion Adept: Rally, Frenzy, Frenzy Rune, Soothe, Panic, Subjugate, Captivate, Discordant Wail, Mindfire, Fear Rune, Calming Rune, Command Rune, Greater Simulacrum, Expose Weakness
  - Illusion Expert: Pacify, Rout, Rage, Bravery, Dominate, Shadow Legion, Wizard Rend, Dirge, Cloak Other, Purge Magic, Expose Spirit
  - Illusion Master: Mayhem, Harmony, Call to Arms, Hysteria, Elevram's Sty, Shadow Weave, Shadow Weave Invisibility, Propaganda, Death Howl
  - Restoration Novice: Silence of the Grave, Healing, Lesser Ward
  - Restoration Apprentice: Fast Healing, Healing Hands, Blood Gift, Troll's Blood, Shield of Daybreak, Steadfast Ward
  - Restoration Adept: Balyna's Balm, Stendarr's Aura, Vampire's Bane, Blood Transfer, Poison Rune, Destroy Living, Rilm's Cure, Poison Hit, Hallowed Hit, Hallowed Strikes, Poison Strikes, Heal Other, Sunhand, Greater Ward, Solar Rune
  - Restoration Expert: Circle of Protection, Grand Healing, Circle of Ash, Enervate, Radiate Energies, Grand Ward, Sun Storm, Energy Leech, Strength Leech, Shield of Sanctuary, Circle of Quiet, Radiant Beam
  - Restoration Master: Bane of the Undead, Mara's Embrace, Purifying Dawn, Splendor

### Apocalypse - Magic of Skyrim

[Nexus SE 1090](https://www.nexusmods.com/skyrimspecialedition/mods/1090), Enai Siaion, v10.3.0 (23 Aug 2026), 158,695 endorsements, main file 793875 (52 MB). Plugin and scripts, no DLL. 373 spell records. Description: it does not change vanilla magic; it adds 175 new spells. One injection quest, `WB_PopulateLists_Quest`; 24 more quests run features (`WB_LocateObject_*`, `WB_Milestones_Quest`, `WB_Entomb_Quest`, `WB_DefyDeath_Quest`). Master tomes in the mod need the College's ritual quests; ours are placed by the patch instead. Description permission words: none stated. Permissions panel: owner to read.

- **Wither** (Alteration Apprentice, 62 magicka, aimed fire and forget; Wither(5 20s)): TAKE: Alteration Apprentice (it is Alteration, not Destruction), slows and weakens a target 5 per cent a second to 50 per cent for 20 seconds; the rot line's first step.
- **Leech Seed** (Restoration Apprentice, 58 magicka, aimed fire and forget; Leech Seed(5 10s); Leech Seed - Health(5 10s); Leech Seed - Stamina(5 10s)): TAKE: Restoration Apprentice, a poison spore that drains 5 health a second once the caster is hurt.
- **Necroplague** (Restoration Apprentice, 103 magicka, aimed fire and forget; Necroplague(9 30s)): TAKE: Restoration Apprentice, a spreading virus from a corpse, 9 disease a second for 30 seconds.
- **Horrid Wilting** (Restoration Adept, 130 magicka, aimed fire and forget; Horrid Wilting(12 20ft 10s)): TAKE: Restoration Adept, 12 disease a second for 10 seconds.
- **Decompose** (Restoration Expert, 311 magicka, aimed fire and forget; Decompose(10 60s)): TAKE: Restoration Expert, a curse that lets allies within 10 feet absorb 15 health a second.
- **Undermine** (Alteration Adept, 167 magicka, aimed fire and forget; Undermine(30s)): TAKE: Alteration Adept, the target stumbles and loses 30 stamina for 30 seconds; Stone-Sleepers' earth feel.
- **Bone Spirit** (Restoration Novice, 50 magicka, aimed fire and forget; Bone Spirit(50 40s)): TAKE: Restoration Novice, a spirit that explodes for 50 on undead; Cardruhn's sellers.
- **Ghostwalk** (Illusion Expert, 450 magicka, self fire and forget; Ghostwalk(10s)): TAKE: Illusion Expert, invisible for 10 seconds then back to the cast point; Helstrom's Expert sheet.
- **Locate Object** (Alteration Adept, 214 magicka, self fire and forget; Locate Object(20s)): TAKE: Alteration Adept, lights up ore, gold, containers, doors, keys, soul gems, writings, potions or equipment for 20 seconds.
- **Milestones** (Alteration Master, 1400 magicka, location fire and forget; Milestones(5ft)): NOT TAKEN (checked this pass): Master, up to five anchors and teleport between them. It multiplies the one-mark design that must pass the boats and the rootworm.
- **Reynos' Fins** (Alteration Apprentice, 113 magicka, self fire and forget; Reynos' Fins(100 60s); Reynos' Fins - Invisible(100 60s); Alteration Glow Visuals): NOT TAKEN: Apprentice, swim 100 per cent faster for 60 seconds; ME's Swift Swim does the job.
- **Healing Blossom** (Restoration Expert, 361 magicka, self fire and forget; Healing Bud(10s); Healing Blossom(30 20s); Healing Blossom - Stamina(30 20s)): NOT TAKEN: Expert heal-over-time after a delay; Truowa's Healing Sap is made from ME's Regeneration.
- **Poisoned Chalice** (Restoration Expert, 251 magicka, aimed fire and forget; Poisoned Chalice(30s)): NOT TAKEN: Expert, steals the target's healing for 30 seconds; no home in the plan.
- **Serpent's Scale** (Restoration Expert, 393 magicka, self fire and forget; Serpent's Scale(10 15s)): NOT TAKEN: Expert, thorns of disease while you take 10 a second; hard to explain to a player.
- **Welloc's Instant Forest** (Alteration Expert, 60 magicka a second, location concentration; Welloc's Instant Forest(3ft)): NOT TAKEN: Expert row of trees where you point; Triumvirate's Impenetrable Grove already is the tree wall.
- **Tree Rings** (Restoration Expert, 329 magicka, self fire and forget; Tree Rings(15 30s); Tree Rings - Layer 02(15 27s); Tree Rings - Layer 03(15 24s)): NOT TAKEN: Expert, ten layers of plant skin; Stone Skin is the power slot.
- **Hidden Cobra** (Illusion Master, 689 magicka, target fire and forget; Hidden Cobra(1 60s)): NOT TAKEN: Master curse that drops a target to 1 health after leaving combat; a Nordic-style assassin spell.

Not taken as families: the Dremora, Xivilai, Daedric, lich, totem and mentor summons (Conjuration Apprentice to Master: Dremora Churl, Pit Fighter, Champion, Honor Guard, Assassin, Lord of Bindings, Xivilai, Kyrkrim, Weeping Daedra, Craftlord, Battlemage, Nether Lich, Bear and Cat Totem, Herne's Spirit Wolfpack, Conjure Lich), the battlemage and elemental bolts (Frozen Orb, Flamestrike, Volcano, Hailstone, Static Dome, Howling Blast, Forbidden Sun, Lightning Strike, Shock Nova, Electrosphere and the rest; Odin carries the lightning), the Illusion tricks (Evil Twin, Mimic's Cloak, Mirror Entity, Spectral Warband, Mind Control and others), the blood and light spells (Blood Boil, Infinite Light, Breath of Arkay, Meridia's Wrath, Starstorm), and the utility spells (Milestones, Control Weather, Fabricate Object, Deep Storage, Door to Anywhere). None matches a marsh culture.

Every other spell by name (198 named spells; 98 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Longstride, Alarm, Prepare for Adventure
  - Alteration Apprentice: Perilous Path, Wither - Proc, Ocato's Recital, Drop Zone, Raise Wall
  - Alteration Adept: Spell Twine, Strength of Earth, Tharn's Prison, Overshield, Medora's Memory
  - Alteration Expert: Entomb, Grace of Water, Fabricate Object, Deep Storage, Tumble Magnet, Detonate Lock, Knowledge is Power, Silmane's Spell Sentinel
  - Alteration Master: Battletide, Talons of Nirn, Control Weather, Sotha's Maelstrom - Proc, Sotha's Maelstrom, Thundering Hooves, Thrumming Stone, Acceleration Rune, Malviser's Gauntlet, Wind Running, Hethoth's Grimoire
  - Conjuration Novice: Azure Reconstruction, Consuming Power, Bag of Rats
  - Conjuration Apprentice: Atronach Mark, Conjure Deadeye Captain, Conjure Bound Churl, Soul Cloak, Conjure Cat Totem, Conjure Dremora Churl, Power of the Master
  - Conjuration Adept: Corpse Explosion, Conjure Xivilai Sorcerer, Summoning Rune, Conjure Dremora Pit Fighter, Conjure Lich, Lich Servant, Daedric Crescent, Gank
  - Conjuration Expert: Conjure Spirit Wolfpack, Conjure Dremora Mentor, Conjure Xivilai Lord, Conjure Dremora Champion, Conjure Herne, Oathbound Guardian, Conjure Dremora Honor Guard, Monarch Mark, Six Demon Bag, Conjure Avenging Wraith
  - Conjuration Master: Conjure Bear Totem, Conjure Dremora Assassin, Conjure Battlemage, Conjure Weeping Daedra, Banish Living, Conjure Kyrkrim, Conjure Craftlord, Conjure Lord of Bindings, Conjure Nether Lich, Necrowitch
  - Destruction Novice: Hailstone, Blaze, Tears of Blood, Technobolt, Crackle, Doomfire, Rend Asunder, Elemental Sparks, Elemental Frostbite, Disease Bolt, Shriveling Blast, Avenging Blast
  - Destruction Apprentice: Thundercrack, Enter the Dungeon, Ember Bolt, Inferno, Dragon's Teeth, Rift Bolt, Creeping Cold, Fracture
  - Destruction Adept: Incendiary Flow, Battlemage Plasma Flux, Battlemage Forked Lightning, Battlemage Vortex Storm, Battlemage Frozen Cores, Battlemage Diamond Dust, Battlemage Burning Hands, Battlemage Barrage, Frost Nova, Electrosphere, Scattershock, Multivortex, Ice Shiv, Bolide
  - Destruction Expert: Bombardment, Battlemage Molten Impact, Battlemage Winter's Wrath, Shattering Crystal - Resonance, Shattering Crystal, Shock Nova, Lightning Strike, Ravaging Storm, Hot Potato, Ice Prism, Scorching Hands, Sleet Storm
  - Destruction Master: Frozen Orb - Ice Bolt, Cyclonic Rift, Twister, Twister - Bear Cage, Flamestrike - Meteor, Flamestrike, Forbidden Sun, Volcano, Volcano - Lava Bomb, Static Dome, Howling Blast, Fingers of the Mountain - Lightning Strike, Elemental Flames, Fingers of the Mountain, Frozen Orb, Apocalypse
  - Illusion Novice: Pale Shadow, Dispel Magic, Silvery Barbs
  - Illusion Apprentice: Illusory Flames, Mind Vision, Backlash, Thoughtsteal, Shared Trauma, Curse of the Silent
  - Illusion Adept: Shadowbond, Illusory Pyre, Evil Twin, Figment of Pain, Compelling Whispers, Blood for Blood, Sleeping Dogs
  - Illusion Expert: Enslave the Weak, Seidstone, Mind Control, Vanish, Cobra Bite, Empathic Agony, Mimic's Cloak, Execute Slave, Hrormir's Misdirection, Fold Into Ether
  - Illusion Master: Scream of Pain, Mirror Entity, Last Word, Wyrd, Spectral Warband, Pull From Eternity, Harrowing Dirge, Shroudwalk, Shroudwalk Invisibility, Magicka Void
  - Restoration Novice: Bone Spirit - Ashes to Ashes, Circle of Strength, Wild Healing, Atrophy
  - Restoration Apprentice: Lamb of Mara, Slay Living, Xivilai Ward, Welling Blood
  - Restoration Adept: Finger of Death, Circle of the Moons, Ruin, Sealed Resolve, Channel Energies, Dust in the Clockwork
  - Restoration Expert: Blood Boil, Nature's Balance, Willpower, Resurgence
  - Restoration Master: Infinite Light, King's Heart, Meridia's Wrath, Breath of Arkay, Life's Finale, Transcendence, Starstorm, Worm Shroud, Mystic Wind, Dust To Dust, Circle of Death, Bloodseeker

### Triumvirate - Mage Archetypes

[Nexus SE 39170](https://www.nexusmods.com/skyrimspecialedition/mods/39170), Enai Siaion, v1.8.0 (5 Apr 2022), 19,203 endorsements, main file 237933 (46 MB). Plugin and scripts, no DLL; needs Dawnguard, Hearthfires and Dragonborn. 185 spell records in five archetypes (druid, shadow mage, warlock, cleric, shaman). One injection quest `TVR_PopulateSpellBooks2_Quest` and 17 feature quests (resource tracking, mark of ley lines, the runes). Wildshape is known to crash with some camera mods. Description permission words: none stated. Permissions panel: owner to read.

- **Call Rattlesnakes** (Conjuration Apprentice, 11 magicka a second, self concentration; Call Rattlesnakes(1s); Call of the Snake - Invisible(1s); Call of the Snake - Invisible 2C(1s)): TAKE: Conjuration Apprentice, concentrate to summon two rattlesnakes whose bites do 2 poison a second; the plant-and-snake family.
- **Parasitic Growth** (Restoration Apprentice, 62 magicka, aimed fire and forget; Bleed Damage(1 15s); Poison Damage(1 15s); Goodberry(16s)): TAKE: Restoration Apprentice, growth deals 1 bleed and poison for 15 seconds, sprouting a Goodberry on death.
- **Spirit of Thornbriar** (Restoration Adept, 143 magicka, self fire and forget; Spirit: Thornbriar(1 60s); Spirit of Thornbriar(30 60s)): TAKE: Restoration Adept, retaliation of 1 bleed and poison for 8 seconds whenever you or an ally is struck in melee, 60 seconds.
- **Bramble Growth** (Restoration Expert, 266 magicka, touch fire and forget; Bleed Damage(10 3s); Poison Damage(10 3s); Goodberry(3s)): TAKE: Restoration Expert, 10 bleed and poison for 15 seconds.
- **Spirit of the Oak** (Restoration Novice, 87 magicka, self fire and forget; Spirit: Oak(20 60s); Spirit of the Oak(30 60s)): TAKE: Restoration Novice, 20 health to you and allies for 60 seconds.
- **Impenetrable Grove** (Alteration Expert, 55 magicka a second, aimed concentration; Sproink!(30s)): TAKE: Alteration Expert, a wall of trees for 30 seconds; the Teel-Fen power copies it.
- **Darkness** (Illusion Apprentice, 66 magicka, aimed fire and forget; Darkness(30s)): TAKE: Illusion Apprentice, a 10 foot source of darkness for 60 seconds; Kothringi and Shadowscale sheets.
- **Reveal Secrets** (Illusion Adept, 143 magicka, self fire and forget; Reveal Secrets(60s)): TAKE: Illusion Adept, lights containers, doors and keys within 75 feet for 60 seconds.
- **Step Through Shadows** (Alteration Apprentice, 63 magicka, aimed fire and forget; Step Through Shadows Back; Step Through Shadows Right; Step Through Shadows Front): TAKE: Alteration Apprentice, dash up to 150 feet to a target; a Shadowscale rank reward.
- **Possession** (Illusion Expert, 290 magicka, aimed fire and forget; Unchained(40 30s); Possession(40 30s); Unchained Damage Health Regen(1000 30s)): TAKE as source: Illusion Expert, a target up to level 40 refuses to die for 30 seconds and fights for you; the Lilmoth power points at it (Magic Expanded's Command Humanoid when Triumvirate is absent).
- **Draining Touch** (Destruction Novice, 42 magicka, aimed fire and forget; Absorb Health(2 10s); Absorb Magicka(2 10s); Strife(30s)): NOT TAKEN: Destruction Novice, absorbs 2 health and magicka a second for 10 seconds; Magic Expanded's Absorb lines already hold drain.
- **Draining Shroud** (Destruction Expert, 361 magicka, self fire and forget; Draining Shroud(10 60s)): NOT TAKEN: Destruction Expert, 10 a second from nearby enemies for 60 seconds; same reason.
- **Create Water Totem** (Conjuration Novice, 63 magicka, location fire and forget; Totem: Water(5 60s)): NOT TAKEN: Conjuration Novice, a 60 second totem healing 5 health and magicka a second and curing disease; 300 points of healing at Novice is too strong where health never returns by itself.
- **Create Tree Totem** (Conjuration Apprentice, 90 magicka, location fire and forget; Totem: Tree(10 60s)): NOT TAKEN: Apprentice poison totem, 10 a second; the poison families already supply this.
- **Wildshape** (Alteration Adept, 147 magicka, self fire and forget; Wildshape(60s); Morph Effect(500 60s)): NOT TAKEN: Alteration Adept, a deer form while sprinting out of combat; known camera-mod crash.
- **Druidcraft** (Alteration Novice, 40 magicka, target fire and forget; Druidcraft): NOT TAKEN: Novice, a corpse becomes a plant; turns the dead into a plant; the Sisei-Xul guard the dead (proposal section 9).
- **Cloudkill** (Destruction Expert, 323 magicka, location fire and forget; Cloudkill(50 12ft 1s); Prey(12ft 1s)): NOT TAKEN: Expert poison blast and cloud; a Nordic-feeling warlock spell beside the poison line.

Not taken as families: the cleric's sun and holy spells (Holy Fire, Sunstorm, Spirit Fire, Aura of Might and the rest), the warlock's curses and demons (Frailty, Life Tap, Decrepify, Conjure Magister and the Oathbreaker), the shaman's spirit summons (Wind, Snow, Ice, Dirt, Stone, Gravel, Grass, Wood, Ash and Metal Spirits; Sun Fylgja; Hound of Hircine), and the shadow mage's higher steps (Shadow Dance, Pull Through Shadows, Nightfall, Exodus). Possession is the only illusion we reach for.

Every other spell by name (90 named spells; 59 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Eye of the All-Maker, Shadow Stride
  - Alteration Apprentice: Force of Nature, Control Flames, Stave of Ferocity
  - Alteration Adept: Shadow Dance, Shadow Dancing, Fissure
  - Alteration Expert: Dirt Spirit, Stone Spirit, Snow Spirit, Ice Spirit, Pull Through Shadows, Gravel Spirit, Grass Spirit, Sand Spirit, Wood Spirit, Ash Spirit, Metal Spirit, Stave of Binding
  - Alteration Master: Sacred Hearth, Chase the Horizon, Night Gate, Bloodlust
  - Conjuration Novice: Call Raven, Conjure Gremlin
  - Conjuration Apprentice: Conjure Temple Grim
  - Conjuration Adept: Summon Wind Fylgja, Call Gray Wolf, Conjure Ravagor
  - Conjuration Expert: Create Earth Totem, Call Snow Leopard, Conjure Magister
  - Conjuration Master: Summon Sun Fylgja, Conjure Leviathan, Call Hound of Hircine
  - Destruction Novice: Eldritch Blast, Solar Ray
  - Destruction Apprentice: Tree Toxins, Azra's Wrath, Balefire, Winter's Howl, Holy Fire, Fimbulwinter, Crystalize
  - Destruction Adept: Nightblade, Witch Bolt, Consecrated Ground
  - Destruction Expert: Sunstorm, Sun Flare, Holy Shock
  - Destruction Master: Draining Mist, Dark Star, Hurl Into Oblivion, Supernova, Storm of Vengeance
  - Illusion Novice: Gather Shadows, Weaken
  - Illusion Apprentice: Exile, Suggestion, Chastise, Frailty
  - Illusion Adept: Spirit Guardian, Iron Maiden
  - Illusion Expert: Traitorous Shadow, Obedience, Life Tap
  - Illusion Master: Nightfall, Exodus, Decrepify
  - Restoration Novice: Visions of Opportunity, Vision of Opportunity, Aid, Visions of Healing
  - Restoration Apprentice: Spirit Fire, Aura of Might, Might Release, Holy Burst
  - Restoration Adept: Aura of Vigor, Vigor Release, Vision of Healing, Thornbriar Barbs
  - Restoration Expert: Grand Healing, Aura of Thorns, Thorns Release, Thorns, Spirit Storm
  - Restoration Master: Spirit of the Sun, Shield of Awe, Mass Immortality

### Elemental Destruction Magic Redux

[Nexus SE 37211](https://www.nexusmods.com/skyrimspecialedition/mods/37211), reaperix (revised by another author), v1.2.0 (15 Oct 2022), 2,819 endorsements, main file 324214 (15 MB). Plugin only, ESL; 55 spell records; one start quest `ZZEDMStartQuest` slips the tomes in. Description permission words: "I obtained permission to make this revised version of EDM from reaperix." Permissions panel: owner to read.

- **Rapids** (Destruction Novice, 15 magicka a second, aimed concentration; Rapids(8 1s); Rapids(8 1s); Regen Damage(100 4s)): TAKE: Destruction Novice water spray.
- **Waterball** (Destruction Apprentice, 37 magicka, aimed fire and forget; Waterball(25); Waterball(25); Regen Damage(100 6s)): TAKE: Apprentice.
- **Water Rune** (Destruction Apprentice, 205 magicka, location fire and forget; Water Rune(50 1s); Water Rune(50 1s); Regen Damage(100 6s)): TAKE: Apprentice rune.
- **Geyser** (Destruction Adept, 121 magicka, aimed fire and forget; Geyser(40 15ft); Geyser(40 15ft); Regen Damage(100 15ft 8s)): TAKE: Adept.
- **Rain Cloak** (Destruction Adept, 280 magicka, self fire and forget; Rain Cloak(10 60s)): TAKE: Adept.
- **Torrent** (Destruction Expert, 275 magicka, aimed fire and forget; Torrent(60); Torrent(60); Regen Damage(100 10s)): TAKE: Expert.
- **Wall of Water** (Destruction Expert, 108 magicka a second, aimed concentration; Water Barrier(8 1s); Rapids(8 1s); Regen Damage(100 4s)): TAKE: Expert.
- **Tidal Wave** (Destruction Master, 1411 magicka, aimed fire and forget; Tidal Wave(90 20ft); Tidal Wave(90 20ft); Regen Damage(100 20ft 10s)): TAKE: Master.
- **Gravel** (Destruction Novice, 15 magicka a second, aimed concentration; Gravel(8 1s); Gravel(8 1s); Regen Damage(100 4s)): TAKE: Novice stone spray.
- **Rock Blast** (Destruction Apprentice, 44 magicka, aimed fire and forget; Rock Blast(25); Rock Blast(25); Regen Damage(100 6s)): TAKE: Apprentice.
- **Earth Rune** (Destruction Apprentice, 264 magicka, location fire and forget; Earth Rune(50 1s); Earth Rune(50 1s); Regen Damage(100 6s)): TAKE: Apprentice rune.
- **Stalagmite** (Destruction Adept, 138 magicka, aimed fire and forget; Stalagmite(40 10ft); Stalagmite(40 10ft); Regen Damage(100 10ft 8s)): TAKE: Adept.
- **Rock Cloak** (Destruction Adept, 302 magicka, self fire and forget; Rock Cloak(10 60s)): TAKE: Adept.
- **Boulder** (Destruction Expert, 311 magicka, aimed fire and forget; Boulder(60); Boulder(60); Regen Damage(100 10s)): TAKE: Expert.
- **Wall of Earth** (Destruction Expert, 128 magicka a second, aimed concentration; Earth Barrier(8 1s); Gravel(8 1s); Regen Damage(100 4s)): TAKE: Expert.
- **Earthquake** (Destruction Master, 1538 magicka, self fire and forget; Earthquake(10 40ft 20s)): TAKE (added this pass): Master stone spell the first proposal left out; a found tome beside Tidal Wave.
- **Conjure Earth Atronach** (Conjuration Apprentice, 156 magicka, location fire and forget; Conjure Earth Atronach(60s); Conjure Potent Earth Atronach(60s)): TAKE: Conjuration Apprentice, for the foreign sellers.
- **Conjure Wind Atronach** (Conjuration Adept, 196 magicka, location fire and forget; Conjure Wind Atronach(60s); Conjure Potent Wind Atronach(60s)): TAKE: Adept.
- **Conjure Water Atronach** (Conjuration Expert, 294 magicka, location fire and forget; Conjure Water Atronach(60s); Conjure Potent Water Atronach(60s)): TAKE: Expert.
- **Gust** (Destruction Novice, 21 magicka a second, aimed concentration; Gust(8 1s); Gust(8 1s); Wind Force): NOT TAKEN: Novice wind spray; wind has no native Argonian school here, lightning is the sky's.
- **Cyclone** (Destruction Master, 2355 magicka, aimed fire and forget; Cyclone(70 15ft); Cyclone(70 15ft); Wind Force(15ft)): NOT TAKEN: Master wind; same reason.
- **Earth Thrall** (Conjuration Master, 1000 magicka, location fire and forget; Conjure Earth Thrall(86313600s); Conjure Potent Earth Thrall(86313600s)): NOT TAKEN: Master permanent atronach; a permanent bound creature runs against the marsh's rule that called summons last 60 seconds (proposal section 10).

Wind line not taken (Gust, Zephyr, Wind Rune, Whirlwind Cloak, Tornado, Wall of Wind, Tempest, Cyclone) and the three Master thralls (Earth, Wind, Water). Everything else is listed above.

Every other spell by name (8 named spells; 25 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Master: Wind Thrall, Water Thrall
  - Destruction Apprentice: Zephyr, Wind Rune
  - Destruction Adept: Tornado, Whirlwind Cloak
  - Destruction Expert: Wall of Wind, Tempest

### Fourth Era Spell-Crafting (dropped, 2026-12-02: spell crafting is not in the game)

[Nexus SE 157287](https://www.nexusmods.com/skyrimspecialedition/mods/157287), Ezmeralda, v1.0 (14 Dec 2025), 546 endorsements, main file 690661 (under 1 MB) and an ESP-form file 697831 (v1.1.0). Needs SKSE, Address Library, SSE Engine Fixes, SKSE Menu Framework (held) and Dynamic Persistent Forms. The plugin has one quest (the dialogue that hands out the book) and 21 spell records that are only empty delivery shells; the work is done by its DLL. DLL `EM03SpellCrafting.dll`: loads under `stack_check` (signature flag with the struct-safe flag set). DPF 2.21 (Nexus 116001, file 494598) `DynamicPersistentForms.dll`: loads. `SKSEMenuFramework.dll` (row held): loads. Description permission words: none stated; its credits name SkyrimThiago's DPF and SKSE Menu Framework and wSkeever's magicka formula. Permissions panel: owner to read.

- **Tome of Spell Making (the book)**: TAKE: one book gives the whole feature; mix the effects of spells you know (and potion effects you have learnt by brewing), set magnitude, area and duration, school and visuals, with cost from Skyrim's own formula; forget spells you no longer need. By default the mod makes Sergius Turrianus at the College of Winterhold hand it out free by dialogue: our patch turns that one dialogue off and the Sisei-Xul gives the book at Helstrom after three communions instead.
- **Alchemical effects as craft effects**: TAKE: effects learnt while brewing can be added to custom spells; this pairs with the alchemy overhaul chosen in section 4 of the proposal.

The 21 spell records are the base shells (ten empty delivery shells and ten hostile test shells for aimed, self, touch, location and actor, concentration and fire and forget). No per-spell verdict is needed.

### Apothecary - An Alchemy Overhaul (new adoption this pass)

[Nexus SE 52130](https://www.nexusmods.com/skyrimspecialedition/mods/52130), Simon Magus, DeltaRider and Oreo, v1.3.9 (7 May 2024; patches to 1.4.1), 13,275 endorsements, main file 447818. Plugin only, no DLL; masters Skyrim, Update, Dawnguard, Hearthfires, Dragonborn. Holds 310 potion and poison records, 115 ingredients (effect lists), 120 leveled lists, 5 perks and 8 spells; one controller quest, `MAG_GeneralControllerQuest`. Description: it normalises every ingredient's magnitudes, cuts gold values, rebalances generic potions to match made ones, and removes useless effects to make room for new ones "without adding new ingredients". It does not require the author's other mods. Description permission words: none stated. Permissions panel: owner to read.

- **Potions: Restore Health, Magicka, Stamina**: TAKE: restore 30 a second for 10 seconds; with no natural healing here the 10 second span is the one we want (the setting the first proposal asked CACO for).
- **Potions: Fortify and Resist lines**: TAKE: Fortify Health, Magicka and Stamina by 100 for 300 seconds; Resist Fire, Frost, Shock, Poison by 50 per cent for 60 seconds; Waterbreathing and Waterwalking for 60 seconds; the potions of the marsh traders keep our kits but take these numbers.
- **Poisons**: TAKE: poisons for each Illusion archetype and several Alteration ones, written for Mysticism's spells; these poisons are written for Mysticism's archetypes; whether they have a use without Mysticism's spells was not measured, and Apothecary's own page says it does not require Mysticism.

This mod rebalances only what exists. It adds no ingredient and no critter, so the first proposal's plan to bind CACO's moths, dragonflies and pond fish into our empty critter kinds does not happen here (those kinds stay for the ecology lane's own sources).

### Harvest Overhaul Redone (new adoption this pass)

[Nexus SE 2398](https://www.nexusmods.com/skyrimspecialedition/mods/2398), Lyu, v1.0.2 (25 Sep 2021), 14,976 endorsements, main file 230540 (4 MB, an FOMOD of plugins). Plugin and scripts, no DLL; needs the three DLC and USSEP (held). Choose the "Plants and Creatures" module. Description: a rewrite of Omletter's Harvest Overhaul with no code copied; plants give the amount the picture shows and more on a chance; the Hunter's Discipline perk applies to creature harvest. Description permission words: "As of now Harvest Overhaul Redone is ONLY available on the Nexus! If you find it anywhere else it was stolen." (modgames.net excepted.) Permissions panel: owner to read.

- **Plant yields**: TAKE: every harvestable of ours that is a vanilla flora record takes the larger, believable yields; this is what the first proposal wanted from CACO's harvest numbers.
- **Creature harvest**: TAKE: amounts match the creature's size for vanilla creatures; creatures from other mods keep their own tables.

## B. Dropped from the first proposal

### Complete Alchemy and Cooking Overhaul (CACO), dropped this pass

[Nexus SE 19924](https://www.nexusmods.com/skyrimspecialedition/mods/19924), kryptopyr, v3.0.1 (18 Jul 2026), 30,297 endorsements, main file 778286 (658 MB) and hotfix 778300. Description permission words: "For permissions see the included Credits and Permissions file." Permissions panel: owner to read. Its page says it needs SKSE and that "this mod uses SKSE extensions that need to be updated whenever a new update for Skyrim is released... Running this mod without the correct DLLs for your version of Skyrim will result in certain features, such as potion-making and bombs, not functioning correctly."

**What was found by reading its main file.** It carries 24 DLLs: three plugins (`MagExtender.dll`, `DP_Extender.dll`, `ExATKDataPlugin.dll`) built once for each of eight game versions (Steam 1.5.97, 1.6.353, 1.6.640, 1.6.1130, 1.6.1170, GOG 1.6.658, 1.6.1179, and VR 1.4.15). `tools/stack_check.py` judges all 24 "refused" for 1.7.104: the 1.5.97 and VR files export only the old query function, which the loader refuses on newer games, and each 1.6.x file lists exactly its own version and carries no address-library flag. None lists 1.7.104. So the potion and bomb handling cannot load on our pinned game, whatever the plugin does.

**Alchemy Plus** ([Nexus SE 80882](https://www.nexusmods.com/skyrimspecialedition/mods/80882), Parapets, v1.2.1, 28 Aug 2026, 2,590 endorsements, file 796441; its DLL loads) is recommended on CACO's page as a replacement of "some or all of CACO's potion handling" by a DLL. It names and dresses made potions from leveled lists and rounds magnitudes; nothing in its text says it also covers CACO's bombs and potion effects, so CACO plus Alchemy Plus is not shown to work and is not proposed.

**Items.** Not item-listed (CACO adds ingredients, critters and recipes, not spells): over 100 new ingredients, 51 critters (21 moths and butterflies, 11 dragonflies, 19 pond fish), harvest amounts, poultices, bombs, a crucible. Verdict on each: **NOT TAKEN**, because the features that matter rest on the refused DLLs. The first proposal's seven uses (yields on our harvestables, marsh ingredients, critters for empty kinds, 5-second restoring potions, blood harvest off, portable station, trader kits) are replaced in section 4 by Apothecary and Harvest Overhaul Redone.

## C. Rejected in the first proposal, looked at again

### Spell Crafting for Skyrim (Nexus 19697) (dropped, 2026-12-02: spell crafting is not in the game)

[Nexus SE 19697](https://www.nexusmods.com/skyrimspecialedition/mods/19697), TaiChiKid and Piotrmil (a port of the 2011 mod), v2.0 (1 Sep 2018), 1,333 endorsements, main file 64748 (4 MB). SKSE 1.7.3 and SkyUI needed. The plugin holds 1,298 spell records (cantrips and the pre-built delivery shells the DLL fills in). Its DLL `SKSE/Plugins/GrimyTools.dll` exports only the old `SKSEPlugin_Query`: `stack_check` judges it **refused** ("Query plugins are refused on AE runtimes"), so on 1.7.104 the altar does not work. Description permission words: "Please do not upload this work to any other sites without my permission" and "Piotrmil for allowing me to port and maintain this mod". Permissions panel: owner to read.

- **Combine up to five effects into one spell, 25 custom spells at a time**: The feature: an Altar of Spells (placed in the College of Winterhold's Hall of Attainment) lets you pick effects whose cantrip you have mastered and set duration, target type, magnitude and level cap. Verdict: NOT TAKEN; it cannot load.
- **Cantrips (one per effect, bought from Melrin Ambrosius or learnt by using the vanilla spell)**: NOT TAKEN: tied to the altar.
- **New effects: Absorption, Damage Attribute, Weakness, Slow, Detect Life and Undead without drain, Resistance, Fortification, Cure Disease, Magic Ward, Weapons Ward, Summon Gargoyle, Ethereal**: NOT TAKEN: ME and Odin hold most of these as ready spells.
- **The destruction, illusion, conjuration and restoration effect lists (about 40: Absorb, Damage, Fire, Frost, Shock, Weakness, Cloaks, Runes, Walls; Calm, Courage, Fear, Fury, Invisibility, Muffle, Frenzy Rune; Familiar, Atronach, Dremora Lord, Dragon Priest, Skeleton, Draugr and others)**: Fourth Era Spell-Crafting mixes the effects of any spell the player knows, so it covers a larger set (modded spells too) than this fixed list.

**Successors, ports and forks searched (29 November 2026).** Name searches for spellmaking, spell making, spell maker, spell crafting, spellcrafting, spell creation, spellforge, custom spell, altar of spellmaking, Oblivion spellmaking; description searches for "spellmaking", "GrimyTools", "Spell Crafting for Skyrim" and "Oblivion spellmaking" (Nexus Special Edition, endorsements 5 or more). The mod is itself the SE port of the 2011 mod; no later build, fork or successor of it exists. The functional successors found are: Fourth Era Spell-Crafting (adopted), Altar of Spellmaking (Nexus 198525, Nov 2026, a different mod), Simple Obvious Spell-Crafting 2 (117332) and Spellshaping (29522), judged below.

### Altar of Spellmaking (Nexus 198525) (dropped, 2026-12-02: spell crafting is not in the game)

[Nexus SE 198525](https://www.nexusmods.com/skyrimspecialedition/mods/198525), akisar, v1.2.0 (12 Nov 2026), 15 endorsements, main file 837077 (10 MB); an Order of Aetherius patch (file 836459). Needs SKSE64, Address Library and Prisma UI. ESL. `AOS_Skyrim.dll`: loads under `stack_check`. It holds no spell records of its own (0 SPEL): the altar, its menu and the combining are the DLL and a Prisma page. The author states: "The code itself was purely generated by AI, while the media, artwork, and UI were made by me." It sets an altar in the Moss Mother Cavern of vanilla Skyrim. Description permission words: none stated. Permissions panel: owner to read.

- **The altar**: Adjust magnitude, duration and area; combine multiple spells into one; cannot go below default values; a Deconstruct option removes a custom spell. NOT TAKEN: it is four weeks old, written with AI code, depends on Prisma UI (not in our stack), and a vanilla-world altar is not a Hist service.
- **Persistent Favorites conflict**: The author says it can brick a save with that mod.

### Simple Obvious Spell-Crafting 2 (Nexus 117332) and Spellshaping (Nexus 29522) (dropped, 2026-12-02: spell crafting is not in the game)

[SOSC2](https://www.nexusmods.com/skyrimspecialedition/mods/117332) (wankingSkeever, v0.3, Apr 2024, 377 endorsements, file 494151): scripts and an ESL; needs PapyrusUtil, powerofthree's Papyrus Extender and DPF. Description: create stronger or weaker versions of spells you know, with a custom name, magnitude and duration; forget and relearn spells. [Spellshaping](https://www.nexusmods.com/skyrimspecialedition/mods/29522) (OlvynChuru, v1.3.5, May 2020, 264 endorsements, file 139632): an MCM that changes the magnitude, area, duration, magicka cost, casting time and hands of any existing spell, enchantment, shout or power. Permission words: none stated in either. Permissions panel: owner to read.

- **SOSC2: craft a stronger version of a spell you know**: NOT TAKEN: it tunes one spell; it does not combine effects, so it is not Morrowind's spellmaking.
- **Spellshaping: change any spell's numbers in a menu**: NOT TAKEN as a feature for the player; it is the same job as our patch plugin's changes, done by hand in the game.

### Druid Essentials (Skyrim 2011, Nexus 37665)

[Nexus LE 37665](https://www.nexusmods.com/skyrim/mods/37665), ZeroEternalz, Arcane51388 and Maymay1588, v1.5 (12 Jan 2014), 6,755 endorsements, file 1000091067 (107 MB). A 2011-game mod: plugin written for the old game, meshes to convert. Plugin: 75 spell records, 10 with a school level. Description permission words: "Do not use parts of this mod in other mods or upload this mod to other sites." Permissions panel: owner to read.

- **Serpent Fang (Tracker Art, Alteration Novice)**: NOT TAKEN: the author forbids using parts of it.
- **Vine Infusion, Pollen Infusion, Petrify Infusion (Treant Art, Alteration Apprentice)**: NOT TAKEN: same; Triumvirate's Parasitic Growth and Bramble Growth are the plant spells.
- **Bark Armor (Treant Art, Adept), Frozen Branch, Absorbing Branch**: NOT TAKEN: same; Stone Skin and Oakflesh cover bark.
- **Entangle Bash (Expert)**: NOT TAKEN: same.
- **Storm Bow (Tracker Art, Master)**: NOT TAKEN: same.
- **Tame Animals, Vine Grip, Geyser Fission, Poison Corridor, Water Stride, Wooden Decoy, Teleport Home (listed on its page)**: NOT TAKEN: same; the closest chosen spells are Magic Expanded's Command Creature, Triumvirate's Impenetrable Grove, EDM's Geyser, Magic Expanded's Water Walking.

Every other spell by name (12 named spells; 62 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Tracker Art - Serpent Fang
  - Alteration Apprentice: Treant Art - Vine Infusion, Treant Art - Pollen Infusion, Treant Art - Petrify Infusion
  - Alteration Adept: Treant Art - Bark Armor, Dryad Art - Frozen Branch, Treant Art - Absorbing Branch
  - Alteration Expert: Druid Boot Perk, Entangle Bash
  - Alteration Master: Tracker Art - Storm Bow
  - Conjuration Adept: Bound Bow
  - Destruction Apprentice: Lightning Rune

### Natura (Nexus 77826)

[Nexus SE 77826](https://www.nexusmods.com/skyrimspecialedition/mods/77826), Darenii, v4.0.5 (8 Mar 2024), 9,789 endorsements, main file 432959 (97 MB). Plugin (ESPFE), 211 spell records, 17 perks, 119 leveled lists; masters only the game and its DLC. Its page asks for Scrambled Bugs with the perk entry point "Apply Multiple Spells" enabled, Comprehensive Attack Speed Patch (SKSE) and Container Item Distributor. **Corrected this pass:** the first proposal said Scrambled Bugs has only a 1.5.97 main file. It has a main file "Anniversary Edition (1.6.629.0 and later)" (v21, file 368378; its DLL loads under `stack_check`) and Scrambled Updates ([Nexus 189511](https://www.nexusmods.com/skyrimspecialedition/mods/189511), doodlum, v1.2.0, 27 Sep 2026, file 811209; its DLL loads) is a "Runtime 1.7.99+ SKSE patch" for it. So Natura can be made to run on 1.7.104 with three small additions; the verdict below rests on cost and overlap, no longer on the version. Description permission words: none stated. Permissions panel: owner to read.

- **Stone Spray, Stone Throw, Stone Touch, Stone Rune, Stone Shattering, Stone Cloak, Stone Fall, Stone Grasp, Stone Crack, Stone Burst, Stone Hail, Wall of Stones (and Hand, Fist)**: NOT TAKEN: a bleeding-damage stone line in five tiers; EDM's stone line (Gravel to Earthquake) already covers the school with one small plugin.
- **Water Spray, Water Bolt, Water Rune, Water Touch, Water Ball, Water Cloak, Water Hand, Water Wave, Water Grasp, Water Lance, Wall of Water, Water Vortex, Water Palm, Water Surge, Water Geyser**: NOT TAKEN: the same, for water, with a magicka-and-stamina regeneration block; EDM's water line covers it.
- **Locust Spray, Locust Outbreak, Locust Swarm, Locust Cloak, Locust Bite, Deadly Locust Spray, Locust Infestation, Locust Grasp, Greater Locust Rune, Wall of Locusts, Locust Plague, Locust Invasion, Locust Release, Locust Sting (Restoration)**: JUDGED, NOT TAKEN: the one family here that has no equal in the chosen mods: an insect-swarm line from Novice to Master. Odin's Black Hand is the single swarm we take; adding this line would need Natura, three DLL mods and a patch hiding the other 190 spells.
- **Healing Spring, Fountain of Life, Rejuvenate, Life Pulse, Phoenix Rebirth, Revitalizing Growth, Life Renewal, Life Invigoration, Spring of Life, Rejuvenating Touch, Vitalisation, Bloom, Vigor, Endurance, Oak Heart**: NOT TAKEN: nature healing over time; Magic Expanded's Regeneration line and Triumvirate's Spirit of the Oak cover the need.
- **Root, Tree Bark, Thorns, Vines, Ancient Tree Bark, Spikes, Entanglement**: NOT TAKEN: plant Alteration; Triumvirate's Impenetrable Grove and Bramble Growth cover it.
- **Call Mudcrab, Call Nature Spirit, Call Spriggan, Call Chaurus, Call Stone, Water and Wind Atronach and Monarch (and others)**: NOT TAKEN: animals and spriggans of Skyrim; our marsh summons use our own creatures.
- **Wind Current ... Wind Storm (wind line)**: NOT TAKEN: wind has no native school here.

Every other spell by name (125 named spells; 79 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Root
  - Alteration Apprentice: Tree Bark
  - Alteration Adept: Thorns, Vines
  - Alteration Expert: Ancient Tree Bark
  - Alteration Master: Spikes, Entanglement
  - Conjuration Novice: Call Nature Spirit, Call Frostbite Spider, Call Mudcrab, Call Wolf, Call Deer
  - Conjuration Apprentice: Call Spriggan, Call Albino Spider, Call Dire Wolf, Call Water Atronach
  - Conjuration Adept: Call Spriggan Matron, Call Chaurus, Call Sabre Cat, Call Stone Atronach
  - Conjuration Expert: Call Burnt Spriggan, Call Chaurus Reaper, Call Bear, Call Frostbitten Spriggan, Call Electrocuted Spriggan, Call Wind Atronach
  - Conjuration Master: Call Spriggan Earth Mother, Call Chaurus Hunter, Call Vale Sabre Cat, Call Vale Deer, Call Stone Monarch, Call Water Monarch, Call Wind Monarch
  - Destruction Novice: Stone Spray, Water Spray, Wind Current
  - Destruction Apprentice: Stone Throw, Water Bolt, Wind Gust, Stone Touch, Water Touch, Wind Touch, Stone Rune, Water Rune, Wind Rune
  - Destruction Adept: Stone Shattering, Stone Cloak, Water Ball, Water Cloak, Wind Swirl, Wind Cloak, Stone Hand, Water Hand, Wind Push, Greater Stone Spray, Greater Wind Current, Greater Water Spray
  - Destruction Expert: Stone Fall, Water Wave, Wind Blade, Stone Grasp, Water Grasp, Wind Grasp, Greater Stone Rune, Greater Water Rune, Greater Wind Rune, Wall of Stones, Wall of Water, Wall of Wind, Water Lance, Wind Squall
  - Destruction Master: Stone Crack, Water Vortex, Wind Gale, Stone Fist, Water Palm, Wind Blow, Wind Turbulence, Stone Burst, Wind Storm, Water Surge, Stone Hail, Water Geyser
  - Illusion Novice: Elusive
  - Illusion Apprentice: Swift Chase, Savagery
  - Illusion Adept: Avoidance
  - Illusion Expert: Wild Hunt, Ferality
  - Illusion Master: Wildness, Nightshade
  - Restoration Novice: Life Pulse, Earth Shield Heal, Healing Spring, Phoenix Rebirth, Locust Spray
  - Restoration Apprentice: Oak Heart, Spring of Life, Locust Outbreak, Rejuvenating Touch, Vitalisation, Locust Touch, Locust Rune
  - Restoration Adept: Bloom, Vigor, Endurance, Fountain of Life, Locust Swarm, Locust Cloak, Locust Bite, Deadly Locust Spray
  - Restoration Expert: Revitalizing Growth, Life Renewal, Locust Infestation, Locust Grasp, Greater Locust Rune, Wall of Locusts
  - Restoration Master: Strength, Rejuvenate, Earth Shield, Life Invigoration, Locust Release, Locust Sting, Locust Plague, Locust Invasion

The remaining Natura spells: the Illusion beast-sense spells (Elusive, Swift Chase, Savagery, Avoidance, Wild Hunt, Ferality, Wildness, Nightshade) and the aspect powers, none matched to a marsh culture.

### Mysticism - A Magic Overhaul (Nexus 27839)

[Nexus SE 27839](https://www.nexusmods.com/skyrimspecialedition/mods/27839), Simon Magus, v2.5.0 (9 Aug 2026), 30,128 endorsements, main file 787777 (10 MB, with four small module plugins). Plugin only, no DLL; 451 spell records; it edits spell leveled lists, the spell vendors of the College and Festus Krex's merchant chest. Its page says: "I do not recommend combining Mysticism with Odin and will not offer support for users who try to do this." Description permission words: none stated. Permissions panel: owner to read.

- **Mark**: JUDGED, NOT TAKEN: Conjuration Expert, 350 magicka. Morrowind placed Mark and Recall in Mysticism; ours are Alteration and re-tiered, so no gain.
- **Recall**: JUDGED, NOT TAKEN: Conjuration Expert, 360 magicka.
- **Poisonous Touch, Poison Spray (Restoration Novice); Poisonbolt, Venomous Touch (Apprentice); Poison Cloud, Poison Cloak, Deadly Poison Spray (Adept); Viperbolt, Viper's Grasp, Deadly Poison Rune, Wall of Poison (Expert)**: JUDGED, NOT TAKEN: a complete poison school in five tiers, all in Restoration as Morrowind had it; Magic Expanded's line already does this.
- **Venomfang (Master, 15 poison a second to melee range for 10 seconds), Miasma (Master concentration, 40 a second), Death Cloud (Master, 12 a second in a large area)**: JUDGED, NOT TAKEN: Master poison spells.
- **Black Marsh (Restoration Master: up to 15 damage a second for 10 seconds in a massive area, nearby targets take extra damage over time)**: NOT TAKEN: a spell called Black Marsh in the Black Marsh game would be named wrongly by the foreign sellers; and it cannot be taken alone (the mod overhauls the vanilla lists and cannot run beside Odin).
- **Mutagen (Restoration Expert, 4 health a second for 120 seconds)**: NOT TAKEN: ME's Regeneration.
- **Sea Stride (Alteration Adept, walk on water 120 seconds), Swift Swim (Apprentice), Windwalker, Windrunner**: NOT TAKEN: Magic Expanded's Water Walking and Swift Swim.
- **Conjure Ancestral Guardian, Wizard, Assassin (Conjuration Adept to Master)**: NOT TAKEN: Dunmer ancestors; the Argonian rule is that no marsh summon is a person's dead.

The rest is the TES-template overhaul of vanilla: variants of Fire, Frost and Shock (Greater, Touch, Rune, Grasp, Vampiric lines), the three Expert-vendor changes, Dremora, skeleton, spectral and Wrathman summons, wards and shells, Light and Sun lines. Not taken.


Every other spell by name (309 named spells; 108 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Candlelight, Oakflesh, Waterbreathing, Open Novice Lock
  - Alteration Apprentice: Detect Life, Magelight, Stoneflesh, Windwalker, Feather, Corrode Armor, Dispel, Open Apprentice Lock, Burden, Disintegrate Weapon, Swift Swim
  - Alteration Adept: Ash Paralysis Spell, Telekinesis, Detect Dead, Ironflesh, Equilibrium, Transmute Ore, Whirlwind Cloak, Ash Form, Sea Stride, Fire Shell, Shock Shell, Frost Shell, Poison Shell, Weakness to Fire, Weakness to Shock, Weakness to Frost, Weakness to Poison, Stoneskin, Slowfall, Open Adept Lock, Destroy Construct
  - Alteration Expert: Ebonyflesh, Ash Rune, Windrunner, Ash Cloud, Pack Mule, Steelskin, Armoreater, Open Expert Lock, Oppression, Swordbreaker, Burden Rune, Detect All
  - Alteration Master: Symmetry, Dragonhide, Grand Telekinesis, Grand Weakness to Fire, Grand Weakness to Frost, Grand Weakness to Poison, Grand Weakness to Shock, Flame Shield, Lightning Shield, Ice Shield, Venom Shield, Dwemerbane, The Unwelcome Guest, Cinder Storm
  - Conjuration Novice: Soul Trap, Conjure Spectral Wolf, Raise Zombie, Bound Dagger, Conjure Skeleton, Dismiss
  - Conjuration Apprentice: Conjure Flame Atronach, Bound Sword, Bound Battleaxe, Bound Bow, Reanimate Corpse, Conjure Skeleton Archer, Conjure Spectral Dire Wolf, Soul Harvest Cloak, Bound Shield, Bound Greatsword, Bound War Axe, Bound Warhammer, Bound Mace, Conjure Death Hound
  - Conjuration Adept: Conjure Frost Atronach, Banish Daedra, Revenant, Conjure Flaming Familiar, Conjure Boneman, Conjure Ash Spawn, Conjure Seeker, Conjure Skeleton Mage, Conjure Dremora Warrior, Conjure Spectral Sabre Cat, Conjure Spectral Steed, Conjure Ancestral Guardian, Conjure Dwarven Spider, Soul Harvest, Daedric Cure, Conjure Gargoyle
  - Conjuration Expert: Dread Zombie, Conjure Storm Atronach, Summon Arniel's Shade, Command Daedra, Conjure Mistman, Conjure Arvak, Conjure Skeleton Warrior, Conjure Dremora Warlock, Conjure Spectral Bear, Conjure Ancestral Wizard, Mark, Recall, Shalidor's Beacon, Planar Anchor, Translimination, Conjure Ash Guardian, Conjure Volkihar Hound
  - Conjuration Master: Expel Daedra, Conjure Flame Monarch, Conjure Frost Monarch, Conjure Storm Monarch, Dead Thrall, Conjure Dremora Lord, Conjure Wrathman, Conjure Dremora Hunter, Conjure Dremora Sorcerer, Conjure Wrathman Marksman, Conjure Wrathman Warlock, Conjure Skeleton Champion, Conjure Spectral Manbeast, Conjure Ancestral Assassin, Conjure High Seeker, Conjure Ash Husk, Oblivion's Embrace, Conjure Gargoyle Brute
  - Destruction Novice: Flames, Frostbite, Sparks, Burning Touch, Chilling Touch, Shocking Touch
  - Destruction Apprentice: Firebolt, Ice Spike, Lightning Bolt, Fire Rune, Frost Rune, Lightning Rune
  - Destruction Adept: Fireball, Flame Cloak, Frost Cloak, Lightning Cloak, Ice Storm, Chain Lightning, Vampiric Touch, Vampiric Bolt, Greater Flames, Greater Sparks, Greater Frostbite, Drain Stamina, Drain Life, Drain Magicka, Flame Touch, Icy Touch, Static Touch
  - Destruction Expert: Wall of Flames, Wall of Frost, Wall of Storms, Icy Spear, Incinerate, Thunderbolt, Fiery Grasp, Thundering Grasp, Freezing Grasp, Greater Fire Rune, Vampiric Rune, Vampiric Grasp, Greater Lightning Rune, Greater Frost Rune, Vampiric Blast
  - Destruction Master: Fire Storm, Blizzard, Lightning Storm, Blood Lance, Immolate, Finger of the Mountain, Leech Stamina, Throat of the World, Stormblast, Leech Magicka, Leech Life, Scion's Embrace, Siphon Spirit, Sap Essence, Flame Tempest, Hoarfrost, Scorch, Flash Freeze, Electrocute, Touch of Death
  - Illusion Novice: Clairvoyance, Courage, Calm, Frenzy
  - Illusion Apprentice: Fear, Muffle, Night Eye, Soothe, Silence, Fury
  - Illusion Adept: Rally, Pacify, Rage, Paralyze, Shroud, Command, Chameleon, Hush, Panic
  - Illusion Expert: Mute, Invisibility, Terror, Frenzy Rune, Immobilize, Control, Paralyze Rune, Calm Rune, Silence Rune, Command Rune, Fear Rune, Wrath, Hypnotize, Fade
  - Illusion Master: Mayhem, Harmony, Call to Arms, Hysteria, Debilitation, Ghostwalk, Sanctuary, Quietude, Domination, Vanish
  - Restoration Novice: Healing, Lesser Ward, Turn Lesser Undead, Sunlight Touch, Poisonous Touch, Sunbeam, Poison Spray
  - Restoration Apprentice: Heal Other, Steadfast Ward, Fast Healing, Turn Undead, Healing Hands, Turn  Undead, Sun Fire, Poison Rune, Poisonbolt, Regeneration, Close Wounds, Sunlight Rune, Venomous Touch
  - Restoration Adept: Circle of Life, Greater Ward, Turn Greater Undead, Greater Healing, Stendarr's Aura, Vampire's Bane, Poison Cloud, Poison Cloak, Attunement, Close Greater Wounds, Circle of Wisdom, Radiant Sunbeam, Deadly Poison Spray, Rapid Regeneration, Radiant Touch, Circle Dispel, Circle of Strength
  - Restoration Expert: Circle of Protection, Repel Undead, Breath of Life, Grand Healing, Grand Ward, Viperbolt, Viper's Grasp, Deadly Poison Rune, Searing Grasp, Reflective Light, Mutagen, Cure Disease, Wall of Poison, Radiant Sunlight Rune, Wall of Sunlight
  - Restoration Master: Font of Life, Bane of the Undead, Death Cloud, Solar Flare, Charged Nova, Augur of Aetherius, Black Marsh, Spelldrinker, Stendarr's Mercy, Venomfang, Eclipse, Daybreak, Mara's Embrace, Miasma, Arkay's Light, Font of Strength, Font of Wisdom

### Venomancy (Nexus 146585)

[Nexus SE 146585](https://www.nexusmods.com/skyrimspecialedition/mods/146585), Surge101ex, v1.5 (19 Jul 2025), 259 endorsements, two main files that differ only in the perk tree (Destruction 648550, Restoration 648553; 793 MB each, nearly all assets). Plugin 1.5 MB, 862 spell records, 159 with a school level; masters only the game and its DLC (**corrected this pass:** the first proposal said the mod "requires The Contest CC"; only the optional Web Mother add-on does). It needs Custom Skills Framework for its two perk trees and uses SkyPatcher to hand spells to NPCs; its Conjure creatures are built from Mihail's Giant Centipedes, Giant Snakes, Arachas, Gelatinous Cubes and Voriplasms, Vicn's creature pack and Skinwalker21's Giant Leeches (all credited in its page). Bosses with unique loot stand in the vanilla world. Description permission words: "permissions for this mod are open"; it thanks "all these wonderful mod authors for having open permissions on their assets". Permissions panel: owner to read.

- **Conjure Giant Snake (Conjuration Expert)**: JUDGED, NOT TAKEN: 60 seconds; its venomous bite staggers and may paralyze for 10 seconds. The pattern for our Conjure Giant Snake; our creature is Here There Be Monsters' serpent, so our record is ours.
- **Conjure Giant Centipede (Expert)**: JUDGED, NOT TAKEN: spits corrosive venom (armor down 100 for 15 seconds); a design cue for ours.
- **Conjure Dread Leech (Expert)**: JUDGED, NOT TAKEN: absorbs health, magicka and stamina and leaks slime pools; a design cue for the swamp leech.
- **Conjure Voriplasm (Expert), Conjure Snakes (Adept, three snakes), Conjure Scorpion (Expert), Conjure Gelatinous Cube (Expert)**: NOT TAKEN: the voriplasm is in our ecology as a hostile only; the rest are not marsh.
- **Poison Haze, Plague Swarm (Destruction Novice)**: NOT TAKEN: ours is Sludge.
- **Poison Sting, Venom Rune, Plague Strike, Malignant Strike (Apprentice); Poison Cloak, Poison Burst, Malodorous Toxin, Acidbolt, Wall of Tendrils (Adept); Poison Gas, Wall of Poison, Neurotoxin, Tendril Bind (Expert); Malodorous Miasma, Plague Outbreak, Poison Deluge (Master)**: NOT TAKEN: the largest poison school on Nexus, but 100-odd spells with a perk tree and a perk-framework mod, for a line Magic Expanded and Odin already carry.
- **Detoxification (Restoration Adept), Antivenom (Expert), Putrid Remedy (Expert), Poison Ward (Expert), Mass Rehabilitation (Master)**: JUDGED, NOT TAKEN: cure and ward spells for poison; Magic Expanded's Cure Poison and Resist Poison cover the need.
- **Staff of Pestilence and poison-enchanted gear dropped by Falmer and Forsworn**: NOT TAKEN: Skyrim bosses and Skyrim gear.

Every other spell by name (159 named spells; 655 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Apprentice: Vile Transformation
  - Alteration Adept: Dire Enfeeblement, Poisonflesh, Insidious Transformation
  - Alteration Expert: Poison Mist, Mutant Mushroom, Enhanced Virulence, Atrocious Transformation, Debilitating Affliction
  - Alteration Master: Viidost's Blessing, Rotflesh, Rampant Mutation
  - Conjuration Apprentice: Conjure Poison Spirit, Conjure Plague Spirit, Conjure Poison Spider Familiar, Bound Poison Dagger, Conjure Venom Hopper, Conjure Mushroom Helper, Conjure Male Arachas Youngling, Conjure Female Arachas Youngling, Conjure Arachas Youngling
  - Conjuration Adept: Conjure Poison Husk, Conjure Noxious Skeleton Warrior, Conjure Noxious Skeleton Archer, Conjure Poison Hound Familiar, Conjure Poison Wraith, Conjure Noxious Skeleton Sorcerer, Conjure Shroom Spider, Conjure Toxic Jellyfish, Bound Poison Sword, Conjure Shroom Beetle, Bound Poison Battleaxe, Conjure Snakes, Conjure Malignant Spriggan, Conjure Exploding Poison Spider, Conjure Jumping Poison Spider, Conjure Cloaked Poison Spider, Conjure Noxious Skeleton, Conjure Arachas Sporespreader, Conjure Arachas Sporecarrier, Conjure Arachas Breeder
  - Conjuration Expert: Conjure Noxious Skeleton Arbalist, Conjure Withering Skeleton Abomination, Conjure Withering Skeleton Horror, Conjure Dread Leech, Conjure Repugnant Grummite Hunter, Conjure Repugnant Grummite Magus, Conjure Poison Atronach, Conjure Blight Army, Conjure Scorpion, Envenomed Corpse, Envenomed Revive, Circle of Blight, Conjure Voriplasm, Bound Acid War Axe, Bound Acid Scythe, Conjure Plague Atronach, Conjure Acid Atronach, Conjure Poison Worm Familiar, Bound Poison Bow, Conjure Noxious Skeleton Giant, Conjure Repugnant Grummite Rager, Conjure Thri-Kreen Warrior, Conjure Poisonous Shalk, Conjure Blight Guard, Conjure Blight Deadeye, Conjure Blight Executioner, Conjure Rot Priest, Conjure Giant Snake, Conjure Vile Apostle, Conjure Spider Daedra, Conjure Malignant Gnarl, Conjure Mushroom Guardian, Conjure Noxious Skeleton Shaman, Conjure Gelatinous Cube, Conjure Giant Centipede, Conjure Noxious Skeleton Juggernaut, Conjure Odious Sentinel, Poison Emission, Conjure Armored Arachas, Conjure Venomous Arachas, Conjure Arachas Elite
  - Conjuration Master: Conjure Withering Skeleton Pariah, Conjure Poison Dragon Priest Familiar, Spider Storm, Bound Acid Armor, Withering Skull Barrage, Conjure Odious Titan, Poison Thrall, Conjure Afflicted Scourge, Staff of Pestilence, Plague Thrall, Conjure Chaurus Praetorian, Conjure Blight Lich, Conjure Noxious Skeleton Dragon, Conjure Chaurus Ravager, Conjure Arachas Behemoth, Conjure Arachas Broodqueen, Conjure Arachas Overlord, Conjure Malignant Treant, Acid Thrall, Conjure Noxious Skeleton Lord
  - Destruction Novice: Poison Haze, Plague Swarm
  - Destruction Apprentice: Poison Sting, Venom Rune, Plague Strike, Malignant Strike
  - Destruction Adept: Malodorous Toxin, Malodorous Ooze, Plague Cloak, Poison Cloak, Acidbolt, Poison Burst, Bile Spray, Wall of Tendrils, Plague Burst, Parasitic Infection, Poison Lightning, Poison Lightning Shockwave, Malignant Mute, Engulf, Spreading Poison
  - Destruction Expert: Malodorous Cloud, Malodorous Malady, Malodorous Geyser, Toxic Gale, Acid Spill, Poison Smog, Tendril Snare, Intoxicating Mushrooms, Poison Missile, Wall of Poison, Tendril Bind, Tendril Effigy, Neurotoxin, Tendril Surge, Plague Torrent, Virulent Venom Rune, Poison Gas, Vile Venom Wave, Poison Lightning Slow, Venom Wave
  - Destruction Master: Malodorous Miasma, Acid Discharge, Poison Discharge, Plague Discharge, Plague Outbreak, Poison Deluge, Acid Rain, Tendril Eruption
  - Restoration Adept: Detoxification
  - Restoration Expert: Putrid Remedy, Poison Ward, Antivenom, Toxic Presence, Foul Presence
  - Restoration Master: Mega Mushroom, Mass Rehabilitation

### Arcanum - A New Age of Magic (Nexus 23488)

[Nexus SE 23488](https://www.nexusmods.com/skyrimspecialedition/mods/23488), Kosorsomesaykosm, v4.0.1 (10 Jan 2021), 17,148 endorsements, main file 178698 (510 MB; plugin 2.4 MB) and a small NPC spell list. 1,037 spell records, 411 with a school level. Stations stand in Skyrim cities (Winterhold, Whiterun and others) and some spells come only from mini-quests and custom dungeons. Description permission words: none stated. Permissions panel: owner to read.

- **Necrotic Ooze (Conjuration Adept), Vile Vapors and Putrid Fire (Destruction Novice)**: JUDGED, NOT TAKEN: the only swamp-sounding items; Necrotic Ooze is a spawn spell for a ritual conjurer, not a marsh effect.
- **Rapturous Trance, Harsh Lesson, Whispers of the Muse (Illusion Novice)**: NOT TAKEN: bureaucratic or Nordic in feel.
- **Everything else (storms, orbs, comets, bound weapons, holy and paladin spells, thieves' tricks)**: NOT TAKEN: Arcanum is a game-sized spell mod with its own ritual quests; none of its families belongs to a marsh culture.

Every other spell by name (412 named spells; 321 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Oakflesh
  - Alteration Apprentice: Galvanic Blast
  - Alteration Expert: Paralyze
  - Conjuration Novice: Oblivion Rift, Ritualist's Circle, Conjure Putrid Imp, Conjure Riekling Tribesire, Bound Tomahawk, Bile Blight, Gruesome Haruspicy, Morbid Obsession, Ritual Placer
  - Conjuration Apprentice: Self-Summon Flame, Conjure Death's Shadow, Vigor Mortis, Pyrrhic Revival, Conjure Sorrowblade, Betrayal of Flesh, Daedric Resonance, Verdict End Spell, Conjure Dremora, Bound Ceremonial Dagger, Altar's Reap, Essence Extraction, Unholy Strength, Conjure Skeleton, Conjure Dremora Lord, Conjure Clannfear, Death's Favor
  - Conjuration Adept: Conjure Mindwrack Spider, Conjure Soulforge Sculptor, Necrotic Ooze, Crystallize Soul, Bound Crescent, Bound Dagon's Crescent, Dark Bargain
  - Conjuration Expert: Kynreeve Swordstorm, Atronach Binding, Burning Edge, Smouldering Edge, Searing Edge, Infernal Edge, Frozen Maul, Glacial Maul, Iceberg Maul, Winter's Maul, Storm Bow, Roil Bow, Tempest Bow, Typhoon Bow, Brumal Blade, Incandescent Bow, Kazanami, Alpha's Howl, Conjure Howlpack Alpha, Conjure Lord of the Pit, Fires of Undeath, Chorus of Woe, Song of the Damned, Postmortem Pulse
  - Conjuration Master: Tempest of the Souldrake, Binding Tempest, Binding Blade, Bound Francisca, Unleash Archon, Unleash Incandescent Archon, Fire Atronach Consumed, Frost Atronach Consumed, Storm Atronach Consumed, Unleash Brumal Archon, Unleash Aurora Archon, Bound Greataxe, Bound Demonblade, Aberrent Opus, Army of Darkness
  - Destruction Novice: Vile Vapors, Frostbite, Putrid Fire, Icy Vortex, Flames, Magus Dart, Rimedrop, Induced Charge, Cauterize, Frost Veil Speed, Frost Veil, Blazing Soul, Voltaic Overload, Opal Buff, Electrolyze
  - Destruction Apprentice: Solar Blaze, Glacial Pillar, Caster's Sigil, Combustion, Lightning Bolt, Mending Warmth, Frigor Outdated, Crippling Chill, Unstable Current, Embermage's Fireblast, Lightning Tether, Pyroblast, Pyroblast Trigger, Hydroblast Trigger, Frostpiercer, Hydroblast, Freeze
  - Destruction Adept: Static Orb, Magus Barrage, Simbi's Smite, Invocation: Scorching Shroud, Flaming Wain, ColdSnapSelf, Gelid Gale, Chain Lightning, Overload, Corona, Icy Cannonade, Distortion Flux, Searing Heal, Radiant Helix, Thunderbolt, Magicka Flare, Twinbolt, Whiteout, Fireball, Storm Charge, Tempest Grav Cloak, Inferno Jet, Blaze of Glory, Eldritch Blast, Frozen Ward
  - Destruction Expert: Resounding Thunder, Bursting Flames, Chaos Fireball, Gelid Rime Gale, Icicle Fall, Icy Spear, Royal Flare, Treasonous Thunder, Ball Lightning, Winter's Wrath, Incinerate, Crystalline Spear, Punishing Fire, Tri-Attack, Glacial Ray, Tri-Attack Omega, Hakon's Hailstorm, Chaos Eruption, Thunderbreak, Thunderaze, Frigid Gyre, Banefire, Eyes of Kyne, Crimson Bolt, Winds of Winter, Rite of Flame, Searing Light
  - Destruction Master: FrostStorm, Electrolysis, Fire Storm, Boiling Earth, Sol Invictus, Arkh Dinok, Trance of the Dovahzofaas, DreadWyrm Charge, DreadWyrm Overflow, Trance of the Dreadwyrm, Soul of Winter, Glorious Invocation, Chaos Meteor, Extinction Weather, Invocation: Lingering Frisson, Rime Blossom, Twisting Tempest Self, Invocation: Fusion Flare, Hoshimachi's Comet, Piblokto Trigger, Comet, Invocation: Extractive Magicka Pulse, Invocation: Stormlord's Celerity, Comet Barrage, Ion Storm, Storm Try 3, Obliteration, Invocation: Star of Extinction, Invocation: Conjure Magma Golem, Telelightning Warp, Invocation: Vingthor's Shackles, Tri-Disaster, Molten Explosion, Invocation: Winter's Embrace, Invocation: Polyphonic Roar, Atomize, Splinter Blast Target Effect, Sol Illicitus, GSqueeze, Aurora Veil, Chaos Tempest, Frozen Maelstrom, Twisting Tempest, Ire of Jhunal, Familiar's Bolt, Jhunal's Thunder, Worldfire, Vault of the Valkynaz, Valkynaz Attribution, Valkynaz Tempest, Valkynaz Barrage, Conjure Oblivion Gate, Fission Cascade Self, Chaos Storm
  - Illusion Novice: Primal Taunt, Grisly Spectacle, Fury, Fervid Visions, Rapturous Trance, Harsh Lesson, Attrition, Cleansing Meditation, Autumn's Veil, Ponder, Bull Rush, Whispers of the Muse, Summer's Veil, Enraptured, Bring to Light, Hysterical Blindness
  - Illusion Apprentice: Spell Pierce, Scapegoat, Spectral Arrow, Mental Vapors, Clash of Wills, Damping Matrix, Ignite Memories, Psychosomatic Manifestation, Memory Drain, Shroud of Shadow, Deep Analysis, Arrow Rain, Mind Twisted, Spellshot Repeater, Counterbalance, Panache, Infiltration Charm
  - Illusion Adept: Countermand, Countersquall, Spiteful Mirage, Mind's Dilation, Sparkshot Repeater, Delusive Smokescreen, Mind Twist, Curse of Anguish, Psychic Intrusion, Wavering Mortality, Curse of Despair, Blood Curdle, Pursuant Affinity Cloak, Flash Step, Flash Step Invisibility, Stupefy, Unbroken Focus, Focus, Conqueror's Spirit, Miragetest, Heroism, Intrepid Heroism
  - Illusion Expert: Relentless Precision, Twin Reflections, Blazing Volley, Frozen Volley, Hymn of Anguish, Hymn of Despair, Rogue's Reward, Thief's Gambit, Spotter's Strix, Hive Mind, Thought Reflected, Thought Reflection, Overwhelming Insight, Fool's Wisdom, Expropriate, Expropriate Cooldown, Cryptic Command, Mesmeric Orb
  - Illusion Master: Declaration of Naught, Mora's Corruption, Tendrils of Agony, Scapegoated, Spark of the Master, Enter the Infinite, Boreal Volley, Thundershot Barrage, Mystic Marksmanship, Arrowstorm, Infernal Volley, Memento Mori, Force of Will, Ceaseless Torment, Collective Defiance, Vow of Silence, Signet of Ruin, Eldritch Corruption, Leaden Resolve, Ageless Insight, Resplendent Surge, Mystic Paradox, Brain Power, Brainstorm, Paladin's Boon, Shroud of Unsummoning, Willbender, Enlightened Verse, Pain Magnification, Mind's Desire
  - Restoration Novice: Funerary Rite, Divine Pardon, Unbreakable Formation, Vital Surge, False Promise End, False Promise, Vital Burst, Atonement, Immolating Glare, Psalms of Retribution, Light of Day, Alabaster Light
  - Restoration Apprentice: Timely Reinforcements Target, Alabaster Accord, Lightning Spear, Pitched to Force, Fast Healing, Eldrich Reconstitution, Transfusion, Solemn Penance, Penance, Detention Sphere Self, Embermage's Exertion, Avenging Blaze, Consecrated Blade, Abrogate, Redeemer's Shield, Torrid Therapy, Solar Overheat, Divine Heal, Timely Reinforcements, Eldritch Reconstruction, Celestial Purge
  - Restoration Adept: Resplendence, Resplendent Light, Overwhelming Odds, Anima Burst, Rest the Dead, Mortify, Hallowed Sanctuary, Anima Blast, Battlefield Suture, Gnosis, Malpractice, Righteous Authority, Heal Other, Detention Sphere, Wrath of the Gods, Rainbow Bond, Rainbow Connection
  - Restoration Expert: Heroic Intervention, Paragon of Justice, Binding Hieromancy, Great Lightning Spear, Daybreak Coronet, Benediction, Essence Entanglement, Tangled Fate, Aedric Wind, Brand of Condemnation, Metastasize, Luminous Edict, Sacred Fire, Retribution, Auroran Sacred Fire, Vindicate, Warstorm Ward
  - Restoration Master: Heroic Intervention Target, Second Chance, Sutra of Perseverance, Anastasis, Exalted Ordinance, Exalted Blade, Supreme Verdict, Sunlight Spear, Sword of the Vow, Decree of Detention, Avowed Sword, Reckoning, Deific Mercy, Martyrdom, Exalted Armament, Scourge of Thras, Pandemic, Will of the Conqueror Projectile, Draconic Install, Will of the Conqueror, Border of Life, Covenant of Light, Sacrament of Divinity, Revelation of the Divines, Fission Cascade, Meridia's Savage Sun, Requiem, Cleric's Vow Heal, Martyr's Light

### Lost Grimoire SSE (Nexus 4455)

[Nexus SE 4455](https://www.nexusmods.com/skyrimspecialedition/mods/4455), Steelfeathers, v1.8 (7 Aug 2026), 9,489 endorsements, main file 786482 (44 MB). Plugin 289 spells (134 with a school level); distributed to vendors including Master ritual spells. Needs SKSE and Monster Race Crash Fix ("required to fix a crash when using the Polymorph spells"). Description permission words: none stated. Permissions panel: owner to read.

- **Conjure Will-o-Wisp (Conjuration Novice)**: JUDGED, NOT TAKEN: a wisp familiar; Marzai's wisp is a creature we place, not a spell.
- **Phantom Mudcrab (Illusion Apprentice)**: NOT TAKEN: an illusory mudcrab; our Conjure Mudcrab is a real summon.
- **Poison Seed, Poison Seed Explosion, Black Swarm (Restoration Novice); Poison Bolt, Venom Cloak (Expert, Adept); Toxic Cloud, Toxic Cloud Damage (Master); Horrid Affliction (Expert)**: JUDGED, NOT TAKEN: another small poison line, with Black Swarm an insect swarm at Novice; the chosen poison lines already cover each tier.
- **Cleanse (Restoration Adept)**: NOT TAKEN: a cure spell; ME's Cure Poison and Cure Disease.
- **Wild Growth (Restoration Apprentice), Webbed, Scaled, Chitinous and Dread Cocoon**: NOT TAKEN: plant and cocoon defence spells; Triumvirate's Spirit of Thornbriar fills it.
- **Polymorph: Fox, Bristleback, Wolf, Horse, Frostbite Spider, Sabrecat, Chaurus Hunter, Snow Bear**: NOT TAKEN: needs Monster Race Crash Fix and transforms into Skyrim animals.
- **Teleportation, Dimensional Door, Pocket Dimension, Store and Retrieve Corpse, Bound Chest**: NOT TAKEN: travel and storage that cut across the boats.

Every other spell by name (134 named spells; 129 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Unlock, Energize, Extract Ore
  - Alteration Apprentice: Featherlight, Bestow Gift, Polymorph: Fox, Transmogrify, Force Wave, Switcheroo
  - Alteration Adept: Polymorph: Bristleback, Teleportation, Magic Barrier, Night Vision, Blasting Rune, Polymorph: Wolf
  - Alteration Expert: Polymorph: Horse, Polymorph: Frostbite Spider, Greater Telekinesis, Concussive Blast, Dimensional Door, Polymorph: Sabrecat, Create Workbench Timer, Create Workbench
  - Alteration Master: Polymorph: Chaurus Hunter, Pocket Dimension, Earthquake, Polymorph: Snow Bear
  - Conjuration Novice: Unsummon Unbound Atronach, Unbound Atronach, Conjure Will-o-Wisp, Bound Woodcutter's Axe, Conjure Direwolf Familiar
  - Conjuration Apprentice: Detonate Minion, Bound Shield, Conjure Sabrecat Familiar, Bound Pickaxe
  - Conjuration Adept: Conjure Bear Familiar, Store Corpse, Retrieve Corpse, Conjure Horse Familiar, Bound Staff, Conjure Dremora Berserker
  - Conjuration Expert: Bound Chest, Conjure Troll Familiar, Conjure Dremora Sorceress, Supercharge Minion
  - Conjuration Master: Bound Crown, Conjure Mammoth Familiar, Conjure Winged Twilight, Faithful Horse Familiar, Conjure Lurker, Faithful Familiar, Faithful Direwolf Familiar, Faithful Sabre Cat Familiar, Faithful Bear Familiar, Faithful Troll Familiar
  - Destruction Novice: Flare, Zap, Icicle
  - Destruction Apprentice: Icicle Seed, Icy Veil, Salamander Scales, Electric Field, Crackling Static, Burn Down
  - Destruction Adept: Lightning Bolt, Firebomb, Cold Snap, Electrocute, Create Fire-Brand, Create Ice-Breaker, Cold Snap TEST, Create Storm-Talon
  - Destruction Expert: Overcharge Explosion, Overcharge, Hellfire, Frostburst Crystal
  - Destruction Master: Dragon Fire, Howling Gale, Thunder Blast, Flameheart, Storm Rift, Arctic Fortress
  - Illusion Novice: Disorient, Phantom Rabbit, Astral Projection, Silver Tongue
  - Illusion Apprentice: Spectral Shroud, Phantom Mudcrab, Psychic Pain, Alluring Whispers, Soothing Aura
  - Illusion Adept: Exhaust, Silence, Ensnare, Terrifying Aura, Phantom Treasure, Phantom Treasure Calm
  - Illusion Expert: Enraging Aura, Phantom Doppelganger, Phantom Decoy, Psychic Scream
  - Illusion Master: Enthrall, Trickster, Glamour
  - Restoration Novice: Ray of Light, Poison Seed, Poison Seed Explosion, Black Swarm
  - Restoration Apprentice: Sunburst Rune, Arcanic Healing, Wild Growth, Divine Benediction
  - Restoration Adept: Webbed Cocoon, Scaled Cocoon, Heal Arcane, Split Lifeforce, Cleanse, Venom Cloak, Divine Aegis
  - Restoration Expert: Sun Damage, Wall of Light, Exchange Lifeforce, Horrid Affliction, Poison Bolt, Divine Guardian, Chitinous Cocoon
  - Restoration Master: Dread Cocoon, Rite of the Old Gods, Resurrection, Sun Shard Damage, Sun Shard, Toxic Cloud Damage, Toxic Cloud

### Forgotten Magic Redone SE (Nexus 12711)

[Nexus SE 12711](https://www.nexusmods.com/skyrimspecialedition/mods/12711), 3jiou and Sward66, v1.65SE (30 May 2022), 10,892 endorsements, main file 35591 (8 MB, no DLL). Needs SKSE64 and SkyUI. 244 spell records, 46 with a level. Spells gain experience with each cast and their power and cost change. Description permission words: none stated; credits. Permissions panel: owner to read.

- **Poison Swarm, Blight Curse, Necrosis, Seed of Life, Wild Mushrooms**: JUDGED, NOT TAKEN: the nature spells (Destruction Adept swarm, Apprentice curse, Conjuration Adept mushrooms); a spell that grows with use breaks the fixed-level rule (a spell's strength never follows the player, decision 0035).
- **Everything else**: NOT TAKEN: spells that level with use.

Every other spell by name (46 named spells; 197 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Apprentice: Deathly Pall, Earthbound Weapon, Frost Armor
  - Alteration Adept: Nether Rift, Storm Armor, Veil of Nature, Stormgate, Divine Armor
  - Alteration Expert: Glacial Fortress, Dehydration
  - Conjuration Apprentice: Hammer of Justice, Summon Deathguard
  - Conjuration Adept: Summon Ancient Lich, Wild Mushrooms, Arcane Weapon, Blessed Weapon, Revenant
  - Conjuration Expert: Wolf Pack
  - Destruction Apprentice: Stormstrike, Blight Curse, Ice Lance, Fire Blast
  - Destruction Adept: Lightning Strike, Necrosis, Seed of Life, Phoenix Strike, Meteor Shower, Conflagrate, Poison Swarm, Frost Bomb, Electric Charge, Salamander Touch
  - Destruction Expert: Void Bolt, Skyfall, Winter Woe
  - Illusion Novice: Furious Curse
  - Illusion Apprentice: Cursed Rune, Panic Curse, Doppelganger
  - Illusion Adept: Discord, Phantom Shroud, Spectral Missiles
  - Illusion Expert: Snowblind
  - Restoration Apprentice: Divine Light, Healing Touch
  - Restoration Adept: Holy Bolt

### Shadow Spell Package (Nexus 13299)

[Nexus SE 13299](https://www.nexusmods.com/skyrimspecialedition/mods/13299), Teneb Kel, v5.02SE (5 Feb 2018), 4,610 endorsements, main file 45335 (17 MB). SKSE required ("REQUIRES SKSE TO WORK PROPERLY"; scripts only); Dawnguard and Dragonborn; its Master power needs Dawnguard. Plugin 64 spells, 23 with a level; upgrades replace the old spell in the book. Description permission words: none stated. Permissions panel: owner to read.

- **Curse of Exhaustion, Curse of Fragility, Curse of Decay, Withering Aura (Alteration)**: NOT TAKEN: curse family; Magic Expanded's Weakness and Burden lines and Odin's Vulnerability are the curses.
- **Shadowbolt, Life Tap, Drain Soul, Choke, Shadow Rend (Destruction)**: NOT TAKEN: drain-and-damage; ME's Absorb and Drain lines.
- **Shadowform, Mind Blast, Mind Control, Invisibility (Illusion)**: NOT TAKEN: Triumvirate's Possession, Darkness and Step Through Shadows cover the shadow mage.

Every other spell by name (23 named spells; 23 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Apprentice: Curse of Exhaustion
  - Alteration Adept: Curse of Fragility, Shadowform
  - Alteration Expert: Curse of Decay
  - Alteration Master: Withering Aura, Dark Sun
  - Conjuration Apprentice: Conjure Shadow Atronach
  - Conjuration Adept: Conjure Darkness
  - Conjuration Master: Conjure Umbra' Keth
  - Destruction Novice: Sear, Drain Soul
  - Destruction Apprentice: Life Tap, Shadowbolt, Hex Rune
  - Destruction Adept: Crushing Darkness
  - Destruction Expert: Creeping Terror, Consuming Shadows, Choke (Damage), Choke
  - Destruction Master: Shadow Rend
  - Illusion Adept: Mind Blast
  - Illusion Master: Mind Control, Invisibility

### Spell Research (Nexus 20983)

[Nexus SE 20983](https://www.nexusmods.com/skyrimspecialedition/mods/20983), IronDusk33, v2.2.3 (24 Oct 2023), 5,864 endorsements, main file 436588 (28 MB, no DLL). SKSE and SkyUI. Plugin 85 spell records (28 effects): these are the framework's import and "mental exhaustion" shells; the discovered spells are built at play. You find archetypes, write theses with quill, ink and paper at a desk and compose a spell; the page offers imports of Forgotten Magic Redone, Druid Essentials, Magic Evolved and others. Description permission words: none stated. Permissions panel: owner to read.

- **Archetype discovery, theses, spell composing**: NOT TAKEN: the research journal, quill and paper are the bureaucracy the owner ruled out (issue #108) and the effort is not Morrowind's.
- **Spell import list (Druid Essentials, Tentapalooza, Useful Alteration, Epic Restoration, Forgotten Magic Redone and others)**: NOT TAKEN: not needed: spellmaking is dropped (owner, 2026-12-02).

### Phenderix Magic Evolved (Nexus 172)

[Nexus SE 172](https://www.nexusmods.com/skyrimspecialedition/mods/172), phenderix, v4.2.1 (9 Mar 2022), 9,821 endorsements, main file 268965 (2 MB; plus artifact packs). Plugin 335 spell records, 267 with a level. Description permission words: none stated. Permissions panel: owner to read.

- **Mark and Recall (Alteration Adept, 160 magicka each), Teleport to 16 Skyrim cities, Targeted Blink, Vertical Teleport**: NOT TAKEN: city teleports are Nordic and cut across the boats; its Mark and Recall are Adept.
- **Conjure Slaughterfish (Conjuration Apprentice, 75 magicka), Conjure Dire Mudcrab (Adept, 130), Conjure Netch, Conjure Chaurus and Chaurus Hunter**: JUDGED, NOT TAKEN: copies of Skyrim's creatures that last a whole day (86,400 seconds); ours last 60 seconds and are marsh copies. The slaughterfish and mudcrab are the same two creatures as ours
- **Geyser (Destruction Master, 300 magicka), Toxic Cloud (Master, 260), Poison Spit, Seep, Hydro Touch, Liquid Orb**: JUDGED, NOT TAKEN: water and poison spells; EDM and Magic Expanded hold both.
- **Magnetism (coin, blade, spear), the Chakra Gates, Killing Curse, Death Eater, Dragon breath and dragon summons**: NOT TAKEN: themes foreign to the marsh.

Every other spell by name (267 named spells; 46 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Apprentice: Magnetism - Coin Projectile (Charged), Coin, Magnetism - Coin Projectile
  - Alteration Adept: Blade, Magnetism - Blade Projectile, Teleport Markarth, Teleport Riften, Teleport Solitude, Teleport Windhelm, Pull, Mark, Recall, Targeted Blink, Vertical Teleport, Teleport Skyrim City, Teleport Dawnstar, Teleport Morthal, Teleport Falkreath, Teleport Winterhold, Manipulate - Add/Remove Spell (Target), Teleport Ivarstead, Teleport Karthwestern, Teleport Riverwood, Teleport Rorikstead, Teleport Shor's Stone, Teleport Dragon Bridge, Magnetism - Blade Projectile (Charged), Death Eater Death Explosion, Slow Time
  - Alteration Expert: Teleport Whiterun, Unlock, Lock
  - Alteration Master: Magnetism - Spear Projectile, Spear, Stop Time, Magnetism - Spear Projectile (Charged)
  - Conjuration Apprentice: Conjure Chaurus Spirit, Conjure Draugr Archer, Conjure Draugr Warrior, Conjure Ghost Warrior, Conjure Rabbit, Conjure Dog, Conjure Snow Fox, Conjure Cow, Conjure Goat, Conjure Deer, Conjure Chicken, Conjure Spriggan, Conjure Wolf Spirit, Conjure Frostbite Spider, Conjure Red Wolf, Conjure Ice Wolf, Conjure Wolf, Conjure Horker, Conjure Orange Fox, Conjure Elk, Conjure White Stag, Conjure Skeleton Warrior, Conjure Skeleton Archer, Conjure Slaughterfish, Conjure Dire Skeever, Conjure Chaurus, Conjure Ghost Maiden, Conjure Husky, Conjure Glowing Deer, Conjure Frozen Chaurus, Conjure Ash Hopper, Conjure Riekling Warrior, Conjure Riekling Ranger, Conjure Forest Assortment, Conjure Farm Assortment, Conjure Wolf Assortment, Conjure Skeleton Assortment, Conjure Ghost Archer, Conjure Ghost Assortment, Conjure Draugr Assortment, Conjure Chaurus Assortment, Conjure Riekling Assortment, Conjure Spriggan Assortment, Dispel Summon
  - Conjuration Adept: Conjure Black Sabre Cat, Conjure Dire Deathhound, Conjure Dire Mudcrab, Heroic Arrow, Conjure Horse (Grey), Conjure Horse (Brown), Conjure Brown Sabre Cat, Conjure Skeleton Frost Mage, Conjure Spirit Sabre Cat, Conjure White Sabre Cat, Conjure Skeleton Fire Mage, Conjure Skeleton Shock Mage, Conjure Chaurus Hunter, Conjure Bristleback, Conjure Riekling Chief, Conjure Jumping Fire Spider, Conjure Jumping Frost Spider, Conjure Jumping Shock Spider, Conjure Skeleton ShockMage, Conjure Horse (Black and White), Conjure Horse (Palomino), Conjure Horse Assortment, Conjure Sabre Cat Assortment, Conjure Jumping Oil Spider, Conjure Jumping Spider Assortment
  - Conjuration Expert: Conjure Frost Troll, Conjure Werewolf, Conjure Brown Bear, Conjure Draugr Lord, Conjure Dwarven Sphere, Heroic Arrow Repeater, Conjure Mammoth, Conjure Centurion, Conjure Troll, Conjure Spriggan Matron, Conjure Snow Bear, Conjure Black Bear, Conjure Bear Spirit, Conjure Troll Spirit, Ballista Arrow, Conjure Burnt Spriggan, Conjure Netch, Conjure Ash Immolator, Conjure Bear Assortment, Conjure Troll Assortment
  - Conjuration Master: Conjure Spirit Giant, Conjure Gargoyle Brute, Conjure Reaper, Conjure Lake Frost Dragon, Conjure Dragon Priest, Conjure Fire Dragon, Conjure Frost Dragon, Conjure Ancient Fire Dragon, Conjure Giant, Conjure Skeleton Fire Dragon, Conjure Spirit Fire Dragon, Ballista Arrow Repeater, Conjure Armored Frost Troll, Conjure Prime Evil, Conjure Frost Giant, Conjure Serpentine Fire Dragon, Conjure Serpentine Frost Dragon, Conjure Spider Queen, Conjure Lurker, Conjure Dragon Assortment, Conjure Ancient Frost Dragon, Conjure Lake Fire Dragon, Conjure Skeleton Frost Dragon, Conjure Spirit Frost Dragon, Alphatize Summon, Conjure Giant Assortment, Conjure Werebear
  - Destruction Apprentice: Sand Strike, Blow, Hydro Touch, Seep, Bug Beam, Lightning Channel, Fire Channel, Frost Channel
  - Destruction Adept: Slasher, Cyclone Ball, Gust, Poison Spit, Fire Enchantment, Frost Enchantment, Lightning Enchantment, Skeletal Volley, Liquid Orb, Transfusion, Boulder, Bomb, Bomb - Small Explosive Actual Explosion, Blood Cloak, Sanguine Offering, Firebolt Repeater, Icicle Repeater
  - Destruction Expert: Avalanche, Immobilizing Gas, Firespark Cloak, Frostfire Cloak, Frostspark Cloak, Earthquake, Concentrated Stream, Ring of Ruin, Hemorrhage, Flying Bird Bomb, Lightning Strike, Bomb - Medium Explosive Actual Explosion, Firespark, Frostfire, Frostspark, Elemental Enchantment, Spider Bite, Force Strike, Boulder (Greater), Fireball Repeater, Ice Storm Repeater, Entombment, Frost Dragon Blast, Fire Dragon Blast
  - Destruction Master: Frost Dragon Breath, Fire Destroyer Prime Evil, Eradication, Geyser, Rapid Squalls, Toxic Cloud, Discharge, Sand Burial, Blazebolt, Force Blast, Sand Storm, Gale, Bomb - Large Explosive Actual Explosion, Charged K Beam, Blaze of Wrath, Prime Evil Fire Blast, Elemental Concussive Strike, Ravager, Frost Concussive Strike, Fire Concussive Strike, Lightning Concussive Strike, Frost Walk, Trinergy Cloak, Fire Dragon Breath
  - Illusion Apprentice: Mind Ripper, Killing Curse (Lesser)
  - Illusion Adept: Corrupted Flames, Corrupted Cloak
  - Illusion Expert: Transmogrify, Tentacle, Corrupted Fireball
  - Illusion Master: Cruciating Curse, Commanding Curse, Black Death, Killing Curse
  - Restoration Apprentice: Scorching Ring, Restore Stamina Self, Unlock Chakra Gate 1, Unlock Chakra Gate 2, Restore Stamina Target, Restore Magicka Target, Restore Health Target, Unlock Chakra Gate
  - Restoration Adept: Excaliblade Spell, Resistance Field, Fortify Creativity, Fortify Magic, Fortify Strength, Fortify Dexterity, Cleansing Light, Shield, Unlock Chakra Gate 3, Unlock Chakra Gate 4, Unlock Chakra Gate 5, Unlock Chakra Gate 6
  - Restoration Expert: Purifying Flames, Cure Disease
  - Restoration Master: Resurrection, Resistance Barrier, Healing Blast, Overshield, Embrace, Unlock Chakra Gate 7, Unlock Chakra Gate 8, Sunray, Divine Concussive Strike

### Phenderix Elements (Nexus 78034)

[Nexus SE 78034](https://www.nexusmods.com/skyrimspecialedition/mods/78034), phenderix, v1.3.4 (11 Mar 2026), 1,205 endorsements, main file 730388 (15 MB). Plugin 72 spell records with patches for EDM Redux, Hemomancy and Magic Evolved. Description permission words: none stated. Permissions panel: owner to read.

- **Conjure Mudcrab, Conjure Slaughterfish, Conjure Spider (Novice), Conjure Chaurus and Reaper**: JUDGED, NOT TAKEN: elemental-form (Earth, Water, Fire, Lightning, Darkness, Blood, Divine Summon) and animal summons that serve a transformation; not our summons.
- **Sandstorm, Homing Egg, Purifying Flames, Water Speed Ability**: NOT TAKEN.

Every other spell by name (23 named spells; 37 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Expert: Sandstorm
  - Conjuration Novice: Blood Summon, Earth Summon, Divine Summon, <Summon>, Water Summon, Fire Summon, Darkness Summon, Conjure Spider, Conjure Slaughterfish, Conjure Divine Paladin, Conjure Dremora Warrior, Conjure Mudcrab, Lightning Summon, Conjure Wind Horse
  - Conjuration Apprentice: Conjure Chaurus, Conjure Chaurus Reaper
  - Destruction Novice: Dispel Forms, Water Speed Ability
  - Destruction Adept: Slasher
  - Restoration Apprentice: Transfusion
  - Restoration Adept: Homing Egg, Purifying Flames

### Summermyst - Enchantments of Skyrim (Nexus 6285)

[Nexus SE 6285](https://www.nexusmods.com/skyrimspecialedition/mods/6285), Enai Siaion, v4.2.0 (27 Aug 2026), 53,577 endorsements, main file 796022 (2 MB). Plugin; over 100 enchantments plus 61 spell-type records for item effects. Its Mark and Recall is an equipped item ("equip to place a mark, unequip to teleport back"). Description permission words: none stated. Permissions panel: owner to read.

- **Enchantments (Waterbreathing, Muffle, Fortify and Resist lines, Mark and Recall as worn items, Area Dispel, Calm, Fury, Fear and others)**: NOT TAKEN now: enchanting is outside the magic proposal; the mod is a ready choice if enchanting is taken up.

### Simple Mark and Recall (Nexus 3736)

[Nexus SE 3736](https://www.nexusmods.com/skyrimspecialedition/mods/3736), Utopium (hosted by The Care Taker), v1.3 (3 Jan 2017), 586 endorsements, main file 16723 (under 1 MB). Plugin only. Description permission words: "You can feel free to make translations, upload this to other sites, and generally share this with anyone you like without asking for permission so long as you don't try and make any money from this mod." Permissions panel: owner to read.

- **Mark**: JUDGED, NOT TAKEN: 100 magicka, no school level (a power-style spell); equally one mark. Our patch re-tiers Magic Expanded's pair instead (section 6); no reason to hold a third pair.
- **Recall**: JUDGED, NOT TAKEN: 100 magicka, no level.

Every other spell by name (0 named spells; 2 helper records such as cloak triggers, abilities and NPC copies not listed):



### Translocate - Mark and Recall Spells (Nexus 11467)

[Nexus SE 11467](https://www.nexusmods.com/skyrimspecialedition/mods/11467), dolandemort, v2.1.0 (17 Jul 2021), 766 endorsements, main file 214994. Plugin plus UIExtensions (an SKSE plugin; 1.0.0 is the last version without it). Named marks; by default one mark per Alteration rank, configurable to ten a rank. Description permission words: none stated. Permissions panel: owner to read.

- **Mark and Recall (Alteration Novice, 103 magicka each)**: JUDGED, NOT TAKEN: the one mark per rank and named marks go beyond Morrowind; the settings can be set to one mark, but it needs UIExtensions' DLL and we already hold the pair.

Every other spell by name (2 named spells; 0 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Recall, Mark

### Alteration - Mark and Recall (Nexus 138974)

[Nexus SE 138974](https://www.nexusmods.com/skyrimspecialedition/mods/138974), Tirol21, v1.04 (18 Jan 2025), 79 endorsements, main file 584926. Plugin only; one marker in the CTest cell. Adept spells, a teleport effect, follower support, vendor tomes and scrolls. Description permission words: none stated. Permissions panel: owner to read.

- **Mark (Alteration Adept, 200 magicka) and Recall (Adept, 200)**: JUDGED, NOT TAKEN: closest to our target tier; it also teleports followers, which the proposal does not want. Magic Expanded's records re-tiered do the job.

Every other spell by name (3 named spells; 0 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Visual Effect of Recall
  - Alteration Adept: Mark, Recall

### Mark and Recall Fast Travel Menu (Nexus 22494)

[Nexus SE 22494](https://www.nexusmods.com/skyrimspecialedition/mods/22494), Dylbill, v1.8 (12 Mar 2020), 345 endorsements, file 128218. Plugin; two lesser powers: mark and name a place, then travel to it by menu; up to 1,000 places in 10 groups; waypoints. Description permission words: none stated. Permissions panel: owner to read.

- **CFT Mark Location, CFT Fast Travel (lesser powers)**: NOT TAKEN: free fast travel to a menu of a thousand places is the opposite of the boats.

Every other spell by name (0 named spells; 3 helper records such as cloak triggers, abilities and NPC copies not listed):



### Teleport Tomes and Scrolls and Spells of Passage (Nexus 43666 and 8881)

[Teleport Tomes](https://www.nexusmods.com/skyrimspecialedition/mods/43666) (Flawedspirit, v2.1.1, Nov 2023, 250 endorsements, file 439492; city, faction and home teleports, plugin only) and [Scrolls and Spells of Passage](https://www.nexusmods.com/skyrimspecialedition/mods/8881) (Arindel, 2017, 426 endorsements; teleport scrolls and spells to cities, with a Morrowind-version file; plugin only). Permission words: none stated in either. Permissions panel: owner to read.

- **Teleport to Whiterun, Solitude, Riften and the other cities and holds**: NOT TAKEN: Skyrim cities; and the point of Mark and Recall at Morrowind's level is that it does not replace the boats.
- **The Morrowind version of Passage (towns of Morrowind)**: NOT TAKEN: no such places in this world.

Every other spell by name (10 named spells; 0 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Expert: Teleport to Dawnstar, Teleport to Falkreath, Teleport to Winterhold, Teleport to Raven Rock, Teleport to Markarth, Teleport to Morthal, Teleport to Riften, Teleport to Solitude, Teleport to Whiterun, Teleport to Windhelm

### Conjurable Mudcrabs (Nexus 59643)

[Nexus SE 59643](https://www.nexusmods.com/skyrimspecialedition/mods/59643), Soupmayo, v1.0.0 (7 Dec 2021), 25 endorsements, file 247158. Plugin only; four new spells with the tomes placed around Skyrim and a boss mudcrab to fight. Description permission words: none stated. Permissions panel: owner to read.

- **Conjure Mudcrab (Novice, 30 magicka)**: NOT TAKEN: shows the summon method in four records; our Conjure Mudcrab copies the vanilla mudcrab at Skyrim's cost shape.
- **Conjure Greater Mudcrab (Apprentice, 70), King Mudcrab (Adept, 125), Spectral Mudcrab (Expert, 140)**: NOT TAKEN: new larger mudcrab creatures we would have to place and render.

Every other spell by name (5 named spells; 0 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Novice: Conjure Mudcrab
  - Conjuration Apprentice: xzc, Conjure Greater Mudcrab
  - Conjuration Adept: Conjure King Mudcrab
  - Conjuration Expert: Conjure Spectral Mudcrab

### Summonable Spriggans (Nexus 12028)

[Nexus SE 12028](https://www.nexusmods.com/skyrimspecialedition/mods/12028), Myania, v1.2 (12 Sep 2017), 596 endorsements, file 33697 and a French file. Plugin only; scrolls and tomes for the four spriggans; adds its tomes to the vendor lists. Description permission words: none stated. Permissions panel: owner to read.

- **Conjure Spriggan (Novice), Spriggan Matron (Apprentice), Burnt Spriggan (Adept), Spriggan Earth Mother (Expert)**: NOT TAKEN: Skyrim's spriggans; Argonia's summons are its own creatures.

Every other spell by name (4 named spells; 0 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Novice: Conjure Spriggan
  - Conjuration Apprentice: Conjure Spriggan Matron
  - Conjuration Adept: Conjure Burnt Spriggan
  - Conjuration Expert: Conjure Spriggan Earth Mother

### Summon Spriggan and Spriggan Spray Spells (Nexus 30369)

[Nexus SE 30369](https://www.nexusmods.com/skyrimspecialedition/mods/30369), Dracula420, v1.0 (15 Nov 2019), 163 endorsements, file 113408. Plugin only. Description permission words: "No custom resources here just an esp." Permissions panel: owner to read.

- **Spriggan Spray (Destruction Apprentice), Strong Spriggan Spray (Expert)**: JUDGED, NOT TAKEN: a swarm spray from the spriggan's attack; Odin's Black Hand is the swarm.
- **Conjure Spriggan, Burnt Spriggan, Matron, Earth Mother (Conjuration Apprentice to Expert)**: NOT TAKEN: Skyrim's spriggans.

Every other spell by name (6 named spells; 0 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Apprentice: Conjure Burnt Spriggan, Conjure Spriggan
  - Conjuration Adept: Conjure Spriggan Matron
  - Conjuration Expert: Conjure Spriggan Earth Mother
  - Destruction Apprentice: Spriggan Spray
  - Destruction Expert: Strong Spriggan Spray

### Spriggan Destruction Spell Pack SE (Nexus 16477)

[Nexus SE 16477](https://www.nexusmods.com/skyrimspecialedition/mods/16477), TreyVio, v1.98.4 (26 Feb 2022), 208 endorsements, file 266798 (3 MB). Plugin; needs Dawnguard and Hearthfires. Description permission words: none stated. Permissions panel: owner to read.

- **Swarm (Destruction Novice), Matron Swarm (Adept), Brood (Apprentice), Earthmother Swarm (Master)**: JUDGED, NOT TAKEN: insect-style swarm spells from the spriggan; Odin's Black Hand covers it.
- **Radiance, Radiant Sun Fire, Radiant Vampire's Bane, zTVHealing**: NOT TAKEN: sun spells.

Every other spell by name (8 named spells; 0 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Destruction Novice: Swarm, Radiance
  - Destruction Apprentice: Brood
  - Destruction Adept: Matron Swarm
  - Destruction Master: Earthmother Swarm
  - Restoration Novice: zTVHealing
  - Restoration Apprentice: Radiant Sun Fire
  - Restoration Adept: Radiant Vampire's Bane

### Anna's Druid Conjuration (Nexus 1155)

[Nexus SE 1155](https://www.nexusmods.com/skyrimspecialedition/mods/1155), Anduniel, v1.0 (13 Jan 2023), 840 endorsements, file 2474. Plugin only; 29 spells. Description permission words: none stated. Permissions panel: owner to read.

- **Conjure Elk, Fox, Deer, Wolf, Skeever, Hare (Novice); Spriggan, Cave Bear, Frostbite Spider, Ice Wolf, Troll, Bear, Painted Cow, Wisp Shade (Apprentice); Snow Bear, Sabre Cat, Frost Troll, Hagraven, Spriggan Matron (Adept); Ice Wraith, White Stag, Wispmother, Snowy Sabre Cat (Expert); Frost Dragon, Fire Dragon (Master)**: NOT TAKEN: Skyrim's forest animals; the proof of method is already in Conjurable Mudcrabs.

Every other spell by name (28 named spells; 1 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Novice: Conjure Elk, female, Conjure Elk, male, Conjure Fox, Arctic, Conjure Deer, Conjure Fox, Conjure Wolf, Red, Conjure Skeever, Conjure Wolf, Black, Conjure Hare
  - Conjuration Apprentice: Conjure Spriggan, Conjure Cave Bear, Conjure Frostbite Spider, Conjure Ice Wolf, Conjure Troll, Conjure Bear, Conjure Painted Cow, Conjure Wisp Shade
  - Conjuration Adept: Conjure Snow Bear, Conjure Sabre Cat, Conjure Frost Troll, Conjure Hagraven, Conjure Spriggan Matron
  - Conjuration Expert: Conjure Ice Wraith, Conjure White Stag, Conjure Wispmother, Conjure Snowy Sabre Cat
  - Conjuration Master: Conjure Frost Dragon, Conjure Fire Dragon

### Conjurer Expansion (Nexus 30567)

[Nexus SE 30567](https://www.nexusmods.com/skyrimspecialedition/mods/30567), ChillsEmporium, v2.0 (11 Mar 2026), 11 endorsements, file 730414. Plugin; 30 spell records; its pets are permanent (86,313,600 seconds) and need washing and brushing to keep bonuses. It also edits Flames, Firebolt, Fireball, Fire Rune, Fire Storm and Conjure Familiar. Description permission words: none stated; credits. Permissions panel: owner to read.

- **Conjure Mud Crab (Novice, 75), Medium Mud Crab (Novice, 130)**: NOT TAKEN: permanent pets; our summons last 60 seconds.
- **Conjure Wolf, Dog, Skeever, Horker, Bristleback, Ash Hopper, Death Hound, Bear, Sabre Cat, Dwarven Spider, Mammoth**: NOT TAKEN: Skyrim's animals.

Every other spell by name (24 named spells; 6 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Novice: Conjure Medium Mud Crab, Conjure Wolf, Conjure Familiar, Conjure Dog, Conjure Mud Crab, Conjure Horker, Conjure Skeever
  - Conjuration Apprentice: Conjure Husky Amrored, Conjure Ash Hopper, Conjure Bristleback, Conjure Death Hound
  - Conjuration Adept: Conjure Bear, ConjureSabre Cat, Conjure Dwarven Spider
  - Conjuration Expert: Conjure Dwarven Sphere, Conjure Snow Bear, Conjure Snowy Sabre Cat, Conjure Vale Sabre Cat
  - Conjuration Master: Conjure Mammoth
  - Destruction Novice: Flames
  - Destruction Apprentice: Firebolt, Fire Rune
  - Destruction Adept: Fireball
  - Destruction Master: Fire Storm

### Wrath of Nature (SSE Port, Nexus 26527)

[Nexus SE 26527](https://www.nexusmods.com/skyrimspecialedition/mods/26527), ArtemusTeam107 (port of Bluarchon's mod), Final (12 Jun 2019), 938 endorsements, file 95674 (6 MB). Plugin; Monster Race Crash Fix required. Description permission words: "Note: I DO have permission to port, and I've included a screenshot of said permission". Permissions panel: owner to read.

- **Aspect of Nature, Aspect of Earth, Aspect of Fire, Aspect of Frost (four transformation lesser powers), Regrowth, Nature's Call, Spriggan Spray**: NOT TAKEN: Skyrim-animal transformations (tiger, bear, wolf), a quest and a crash-fix dependency.

Every other spell by name (0 named spells; 33 helper records such as cloak triggers, abilities and NPC copies not listed):



### Necrotic (Nexus 101898)

[Nexus SE 101898](https://www.nexusmods.com/skyrimspecialedition/mods/101898), Darenii, v1.0.3 (18 Feb 2024), 8,100 endorsements, main file 472099 (33 MB). Plugin 100 spell records, 50 with a level; its patch is for Adamant. Description permission words: none stated. Permissions panel: owner to read.

- **Corpse Explosion (Conjuration Novice, 78 magicka)**: NOT TAKEN: a corpse blast, in Cardruhn's necromancy territory which the plan already fills.
- **Necrotic Flames (Destruction Novice), Greater Necrotic Flames (Adept), Necrotic Combustion (Expert)**: NOT TAKEN: a necrotic fire line.
- **Conjure Necrotic Spirit Hound (Novice, 106 magicka) and the skeleton, spirit, wraith and banshee summons; Necrotic Sword, Mace, Bow and the other bound weapons; Inject Shards; Corpse Sacrifice**: NOT TAKEN: undead-raising is the Cardruhns' crime; the Argonians raise nothing (owner-bar).

Every other spell by name (50 named spells; 28 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Novice: Conjure Necrotic Spirit Hound, Conjure Necrotic Skeleton, Necrotic Shard Collection, Inject Vile Shard, Necrotic Dagger, Reanimate Necrotic Spirit, Petty Corpse Sacrifice, Corpse Explosion, Necrotic Spirit
  - Conjuration Apprentice: Conjure Necrotic Skeleton Soldier, Conjure Necrotic Spirit Archer, Inject Heinous Shard, Necrotic Mace, Necrotic Shield, Necrotic Sword, Necrotic War Axe, Reanimate Necrotic Spirit Warrior, Lesser Corpse Sacrifice, Necrotic Spirit Warrior
  - Conjuration Adept: Conjure Necrotic Spirit Spellsword, Conjure Necrotic Skeleton Berserker, Necrotic Shard Harvest, Conjure Necrotic Mare, Inject Wicked Shard, Necrotic Corpse Explosion, Necrotic Battleaxe, Necrotic Bow, Necrotic Greatsword, Necrotic Warhammer, Reanimate Necrotic Spirit Guardian, Common Corpse Sacrifice, Vile Corpse Explosion, Necrotic Spirit Guardian
  - Conjuration Expert: Conjure Necrotic Skeleton Wraith, Conjure Necrotic Spirit Soldier, Inject Unhallowed Shard, Reanimate Necrotic Spirit Champion, Greater Corpse Sacrifice, Necrotic Spirit Champion
  - Conjuration Master: Conjure Necrotic Spirit Deathlord, Conjure Necrotic Skeleton Priest, Inject Corrupted Shard, Reanimate Necrotic Spirit Commander, Grand Corpse Sacrifice, Devastating Corpse Explosion, Conjure Necrotic Banshee, Necrotic Spirit Commander
  - Destruction Novice: Necrotic Flames
  - Destruction Adept: Greater Necrotic Flames
  - Destruction Expert: Necrotic Combustion

### Bloodmoon (Nexus 84304)

[Nexus SE 84304](https://www.nexusmods.com/skyrimspecialedition/mods/84304), Darenii, v2.0.6 (18 Feb 2024), 9,867 endorsements, main file 472110 (20 MB). Plugin 40 spell records. Description permission words: none stated. Permissions panel: owner to read.

- **Blood Spray, Blood Bolt, Blood Rune, Blood Touch, Blood Aura, Blood Tear, Blood Splash, Blood Pressure, Blood Pool Rune, Blood Javelin, Blood Grasp, Wall of Blood, Blood Vortex, Blood Tether, Blood Palm, Blood Discharge, Blood Deprivation; Conjure Blood Anomaly and Blood Pool Anomaly**: NOT TAKEN: blood magic; to an Argonian blood is sap and the soul, and no marsh culture here uses it as a weapon.

### Plague - Poison Spells Mysticism Addon (Nexus 62807)

[Nexus SE 62807](https://www.nexusmods.com/skyrimspecialedition/mods/62807), Darenii, v1.4 (7 Aug 2022), 653 endorsements, files 276146 (follower-friendly) and 305294 (Adamant version; 0 MB each). The plugin lists Mysticism's plugin as a master. Description permission words: none stated; "Requirement: Mysticism - A Magic Overhaul". Permissions panel: owner to read.

- **Wither (Restoration Apprentice, 78 magicka), Contagion (Adept, 193; spreads in 15 feet over 30 seconds), Gangrene (Expert, 412), Creeping Death (Master, 651)**: JUDGED, NOT TAKEN: the only complete rot-and-disease line besides Apocalypse's; it needs the whole of Mysticism, which cannot sit beside Odin. Apocalypse's Wither, Leech Seed, Necroplague, Horrid Wilting and Decompose are the line we take.

## D. New candidates found by this pass's searches

### Necrom (Nexus 86292)

[Nexus SE 86292](https://www.nexusmods.com/skyrimspecialedition/mods/86292), Darenii, v2.0.6 (18 Feb 2024), 9,146 endorsements, main file 472107 (36 MB). Plugin 34 spell records; an Apocrypha-themed "poison" pack of Restoration spells (tentacles and eyes). Description permission words: none stated. Permissions panel: owner to read.

- **Eldritch Tentacles, Bolt, Rune, Touch, Aura, Splash, Shred, Grasp, Orb, Tentacle Rune, Wall of Tentacles, Injection, Disruption, Eye, Flash**: NOT TAKEN: Hermaeus Mora's Apocrypha, not the marsh.

### Abyssal Wind Magic (Nexus 96352)

[Nexus SE 96352](https://www.nexusmods.com/skyrimspecialedition/mods/96352), Kittytail, v1.5 (12 Sep 2026), 3,139 endorsements, main file 804203 (4 MB). Plugin (ESL), 38 spell records, 12 poison and wind spells for "your dark mage/assassin type character". No DLL. Description permission words: none stated. Permissions panel: owner to read.

- **Corrosive Torrent**: JUDGED, NOT TAKEN: Destruction Apprentice, 108 magicka, armor-corroding poison blast; Odin's Corrosion and ME's poison bolts fill it.
- **Noxious Stings**: JUDGED, NOT TAKEN: Adept, 139; a volley of poison needles.
- **Corrosive Aura, Bladed Poison Bolt, Potent Corrosive Torrent, Wind Eruption, Gale Fans, Dancing Blades, Thrasher Trident, Dark Judgement, Annihilation**: NOT TAKEN: wind-blade and dark-judgement themes.

Every other spell by name (17 named spells; 19 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Adept: Wind Eruption
  - Conjuration Adept: Summon Starlets
  - Destruction Novice: Thrasher Crushing Weight, Thrasher Crushing Weight II, Thrasher Trident, Darklight Spear
  - Destruction Apprentice: Concentrated Air Blades, Corrosive Torrent
  - Destruction Adept: Gale Fans, Dancing Blades, Noxious Stings, Corrosive Aura
  - Destruction Expert: Bladed Poison Bolt, Twister, Potent Corrosive Torrent
  - Destruction Master: Dark Judgement, Annihilation

### Poison Spells (Nexus 25497)

[Nexus SE 25497](https://www.nexusmods.com/skyrimspecialedition/mods/25497), Jay093, v0.4 (10 May 2019), 594 endorsements, main file 91621 (34 MB; a NoPerks file 91623). Plugin 93 records, 12 school spells; poison as an element beside fire, frost and shock. Description permission words: "You are free to release compatibility versions or bug fixes. ... You are free to upload your screenshots/videos." Permissions panel: owner to read.

- **Poisonbite (Destruction Novice)**: JUDGED, NOT TAKEN: the Novice poison slot that Sludge fills with a slowing, swamp effect.
- **Poisonbolt (Apprentice), Poison Cloak and Poison Cloud (Adept), Wall of Poison and Intoxicate (Expert), Poison Blast (Master)**: JUDGED, NOT TAKEN: a complete poison tier set; Magic Expanded's line is lighter on dependencies (this one adds a perk file).
- **Conjure Poisoning Familiar, Skeleton Alchemist, Poison Atronach, Poison Thrall**: NOT TAKEN: Daedra and the dead.

### The Noiral Reborn - A Ranger and Druid Themed Mod (Nexus 16098)

[Nexus SE 16098](https://www.nexusmods.com/skyrimspecialedition/mods/16098), Wyldsong, v3.2 (26 Apr 2018), 525 endorsements, main file 52567 (83 MB). Plugin 51 spell records. It brings its own quest, camp and artifacts and credits resource authors (Vicn, Kelretu). Description permission words: none stated; credits. Permissions panel: owner to read.

- **Primal Frost, Primal Flame, Primal Static, Primal Skin, Primal Summoner (Alteration Adept); Primal Escape and four animal and titan transformations (Master)**: NOT TAKEN: Skyrim animals and a Nordic ranger order.
- **Conjure Spriggan Childe, Storm Mistress, Elder Spriggan, Gnarl Shaman, Primal Avatar, Primal Bear, Cat, Dragon**: NOT TAKEN: spriggans and Nordic beasts.

### The Dark Path - New Warlock Spells (Nexus 15880)

[Nexus SE 15880](https://www.nexusmods.com/skyrimspecialedition/mods/15880), Ramonfg95, v1.1a (20 Mar 2018), 915 endorsements, main file 48882. Plugin only, 11 spell records. Description permission words: none stated. Permissions panel: owner to read.

- **Mosquito Swarm**: JUDGED, NOT TAKEN: Conjuration Novice, 58 magicka, aimed, 5 swarm damage a second for 5 seconds with a 3 absorb; the one swamp-insect spell at Novice found, but Odin's Black Hand is our swarm and ours is Sludge at Novice.
- **Plague**: JUDGED, NOT TAKEN: Conjuration Adept, 148 magicka, 8 disease damage over 10 seconds; Apocalypse's Necroplague does this better.
- **Soul Leak, Conjure Dark Hound, Dark Warrior, Reaper, Dark Mage, Void Lord, Death Wish**: NOT TAKEN: Daedra and shadow.

### Mysticism - The Lost Art (Nexus 14285)

[Nexus SE 14285](https://www.nexusmods.com/skyrimspecialedition/mods/14285), bluedanieru, v1.3.2.1 (28 Dec 2017), 386 endorsements, file 42139. Plugin only, 20 spell records; it restores some of Morrowind's Mysticism; a hidden mini-quest gives the book. Description permission words: none stated. Permissions panel: owner to read.

- **Mark (Alteration Expert, 360 magicka) and Recall (Expert, 280)**: NOT TAKEN: Morrowind's pair again; Expert and dearer than ours.
- **Detect Key, Detect Enchantment, Soul Scry, Transmute Soul Gem**: NOT TAKEN: no home in the plan.
- **Dispel (Restoration Apprentice), Nullify (Expert), Absorb Health, Magicka and Stamina**: NOT TAKEN: ME's lines.
- **Divine Intervention, Ancestral Intervention, Soulfire**: NOT TAKEN: Morrowind's temple-teleport powers; Almsivi's gods are not ours.

### Utility Magic Package (Nexus 28018)

[Nexus SE 28018](https://www.nexusmods.com/skyrimspecialedition/mods/28018), FriarChris, v0.5.1 (8 Jan 2023), 48 endorsements, file 347858 (rar). Plugin only, 43 spell records; patches for Ordinator and Andromeda. Description permission words: none stated; it is balanced "especially for those using survival and deadly disease mods". Permissions panel: owner to read.

- **Purge**: JUDGED, NOT TAKEN: Restoration Apprentice, 110 magicka, cures poison but drains stamina for a long time; ME's Cure Poison re-tiered by our patch does the same with no extra dependency.
- **Nostrum**: JUDGED, NOT TAKEN: Adept cure of disease at the cost of magicka regeneration.
- **Antidote**: JUDGED, NOT TAKEN: Expert, 158, neutralises any poison with no penalty.
- **Panacea**: JUDGED, NOT TAKEN: Master cure of all mundane disease.
- **Waterwalking (Alteration Expert, 30 seconds), Mute, Dampen, Stifle, Evanescence, Vanishing Trick, Shadowdash, Intuition**: NOT TAKEN: ME and Odin hold the water walking and silence spells.

Every other spell by name (38 named spells; 4 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Candlelight
  - Alteration Apprentice: Apprentice's Torch, Gaslight, Darkness, Adept's Lamp, Glintskin, Emberflesh, Chillflesh, Staticflesh
  - Alteration Adept: Starlight, Magelight, Shimmerskin, Night Eye
  - Alteration Expert: Moonlight, Mirrorskin, Extrasensory Perception, Rimeflesh, Blazeflesh, Stormflesh, Waterwalking
  - Alteration Master: Voidskin, Tempestflesh
  - Conjuration Apprentice: Bound Torch
  - Conjuration Expert: Substitution
  - Illusion Novice: Stifle
  - Illusion Apprentice: Intuition, Muffle, Vanishing Trick, Target Acquisition
  - Illusion Adept: Shadowdash, Dampen
  - Illusion Expert: Mute
  - Illusion Master: Evanescence
  - Restoration Apprentice: Purge
  - Restoration Adept: Nostrum
  - Restoration Expert: Antidote, Stendarr's Vigilance
  - Restoration Master: Panacea

### Storm Calling Magic 2 (Nexus 89643)

[Nexus SE 89643](https://www.nexusmods.com/skyrimspecialedition/mods/89643), Kittytail, v1.6 (12 Sep 2026), 4,108 endorsements, main file 804200 (4 MB). Plugin (ESL), 22 spell records; no DLL. Description permission words: none stated. Permissions panel: owner to read.

- **Teslasphere**: JUDGED, NOT TAKEN: Destruction Adept, 245 magicka, a slow shock orb; Odin's Charged Storm and Thundering Grasp fill the tier.
- **Mage's Fury (Expert, 369), Lightning Flood (Expert, 372), Tonitrus (Expert, 421: 90 shock in 25 feet)**: JUDGED, NOT TAKEN: Expert lightning; Odin's Thundering Grasp and Lightning Nova are chosen.
- **Streak (Expert, 280: a bolt dash), Maelstrom (Master, 1,000), Stormbloom, Conjure Gloomstorm Atronach**: JUDGED, NOT TAKEN: Odin's Lightning Fury holds the Master; a second dependency for a second Master adds nothing.

### Calling of the Conjurer (Nexus 702) and Liam's Conjuration Spells (Nexus 29873)

[Calling of the Conjurer](https://www.nexusmods.com/skyrimspecialedition/mods/702) (Eddie The Eagle, v2.1.1, 17 May 2020, 1,730 endorsements, file 140447, 84 MB; plugin 224 spell records) and [Liam's Conjuration Spells](https://www.nexusmods.com/skyrimspecialedition/mods/29873) (Liam, 24 Oct 2019, 401 endorsements, file 111298; plugin 95 records). Both plugin only. Permission words: none stated in either. Permissions panel: owner to read.

- **Conjure Mudcrab (Apprentice), Conjure Wisp (Adept), Conjure Wisp Mother (Master), Conjure Netch Calf, Netch Bull, Netch Betty (Calling)**: JUDGED, NOT TAKEN: the nearest marsh items (the wisp and mudcrab); both are Skyrim creature records; ours are marsh copies.
- **Conjure Spirit Mudcrab (Novice), Spirit Death Hound, Fire Serpent and Frost Serpent (Adept), Netch Bull, Dragons, Draugr (Liam's)**: NOT TAKEN: Skyrim's and Daedric creatures.
- **The remaining 200-odd summons (soldiers, guards, Dwemer, vampires, armies, dragons, the Dragonborn's dead heroes)**: NOT TAKEN: Nordic or Imperial.

Every other spell by name (215 named spells; 7 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Novice: Conjure Meridia, Conjure Fox, Conjure Arctic Fox, Conjure Rabbit, Conjure Goat, Conjure Vale Deer
  - Conjuration Apprentice: Conjure Stormcloak Officer Toy, Conjure Stormcloak Soldier Toy, Conjure Thalmor Wizard Toy, Conjure Thalmor Soldier Toy, Conjure Imperial Soldier Toy, Conjure Imperial Officer Toy, Conjure Chicken, Conjure Skeever, Conjure Mudcrab, Conjure Horker, Conjure Dog, Conjure Dwarven Spider Worker, Conjure Husky, Conjure Ash Hopper, Conjure Albino Spider, Conjure Bristleback, Conjure Netch Calf, Conjure Oil Spider, Conjure Riekling Scout, Conjure Skeleton Archer, Conjure Skeleton Guardian, Conjure Skeleton Warrior, Conjure Wolf, Conjure Ice Wolf, Conjure Bandit Thug, Conjure Forsworn Ravager, Conjure Falmer Shadowmaster, Conjure Ash Spawn Mage, Conjure Ash Spawn Immolator, Conjure Cow, Conjure Painted Cow, Conjure White Stag
  - Conjuration Adept: Conjure Imperial Soldier, Conjure Draugr Wight, Conjure Penitus Oculatus Agent, Conjure Reaver Plunderer, Conjure Wisp, Conjure Whispering Spirit, Conjure Hallowed Death, Conjure Vampire Mistwalker, Conjure Battleaxe, Conjure Swords, Conjure Horse, Conjure Spider, Conjure Spectral Hound, Conjure Magic Anomaly, Conjure Stormcloak Soldier, Conjure Winterhold Guard, Conjure Windhelm Guard, Conjure Whiterun Guard, Conjure Solitude Guard, Conjure Riften Guard, Conjure Morthal Guard, Conjure Markarth Guard, Conjure Falkreath Guard, Conjure Dawnstar Guard, Conjure Chaurus, Conjure Executioner, Conjure Dwarven Spider, Conjure Dwarven Sphere, Conjure Bow, Conjure Death Hound, Conjure Armored Husky, Conjure Chaurus Hunter, Conjure Netch Bull, Conjure Riekling Courser, Conjure Riekling Warrior, Conjure Riekling Hunter, Conjure Redoran Guard, Conjure Flame Cloaked Spider, Conjure Frost Cloaked Spider, Conjure Poisonous Cloaked Spider, Conjure Shock Cloaked Spider, Conjure Lurker Sentinel, Conjure Alpha Wolf, Conjure Bandit Highwayman, Conjure Forsworn Warlord, Conjure Falmer Warmonger, Conjure Headless Horseman, Conjure Exploding Chicken
  - Conjuration Expert: Conjure Imperial Officer, Conjure Assasin, Conjure Burnt Spriggan, Conjure Draugr Deathlord Archer, Conjure Draugr Deathlord Warrior, Conjure Draugr Scourge, Conjure Mammoth, Conjure Spectral Dragon, Conjure Thief, Conjure Bear, Conjure Snow Bear, Conjure Large Spider, Conjure Shade, Conjure Hagraven, Conjure Troll, Conjure Sabre Cat, Conjure Snow Sabre Cat, Conjure Spriggan, Conjure Stormcloak Officer, Conjure Ice Wraith, Conjure Nightingale, Conjure Dwarven Centurion Guardian, Conjure Dwarven Spider Guardian, Conjure Dwarven Sphere Guardian, Conjure Dwarven Centurion, Conjure Dwarven Sphere Master, Conjure Gargoyle, Conjure Armored Troll, Conjure Armored Frost Troll, Conjure Vale Sabre Cat, Conjure Vampire Hunter, Conjure Netch Betty, Conjure Dwarven Ballista, Conjure Dwarven Ballista Guardian, Conjure Riekling Charger, Conjure Werebear, Conjure Lurker Vanguard, Conjure Jumping Flame Spider, Conjure Jumping Frost Spider, Conjure Jumping Poison Spider, Conjure Jumping Shock Spider, Conjure Alea The Huntress, Conjure Vilkas, Conjure Farkas, Conjure Skjor, Conjure Chock Mage, Conjure Fire Mage, Conjure Ice Mage, Conjure Forsworn Briarheart, Conjure Bandit Marauder, Conjure Frozen Falmer, Conjure Karliah, Conjure Spirit Mammoth, Conjure Spirit Bear, Conjure Spirit Sabre Cat
  - Conjuration Master: Conjure Ahzidal, Conjure Dukaan, Conjure Krosis, Conjure Morokei, Conjure Rahgot, Conjure Zakriisos, Conjure General Tullius, Conjure Draugr Death Overlord, Conjure The Ebony Warrior, Conjure Ysgramor, Conjure Felldir the Old, Conjure Gormlaith Golden-Hilt, Conjure Hakon One-Eye, Conjure Olaf One-Eye, Conjure Jurgen Windcaller, Conjure Tsun, Conjure Master Vampire, Conjure Dragon Priest Army, Conjure Dwarven Army, Conjure Stormcloak Army, Conjure Imperial Army, Conjure Spider Army, Conjure Dawnguard Army, Conjure Pets, Conjure Guard Army, Conjure Vampire Army, Conjure Hero Army, Conjure Undead Army, Conjure Miraak, Conjure Serana, Conjure Thalmor Soldier, Conjure Thalmor Wizard, Conjure Dremora, Conjure Dremora Archer, Conjure Dremora Mage, Conjure Giant Spider, Conjure Giant, Conjure Wisp Mother, Conjure Werewolf, Conjure Ulfric Stormcloak, Conjure High King Torygg, Conjure Conjurer, Conjure Greybeard, Conjure Dwarven Centurion Master, Conjure Keeper Two-Handed, Conjure Keeper Guardian, Conjure Keeper Archer, Conjure Vampire Lord Serana, Conjure Spriggan Earth Mother, Conjure Arch-Curate Vyrthur, Conjure Reaper, Conjure Forge Master, Conjure Frost Giant, Conjure Isran, Conjure Valerica, Conjure Lord Harkon, Conjure Neloth, Conjure Mind Control Spider, Conjure Karstaag, Conjure Lurker Vindicator, Conjure Riekling Chief, Conjure Dwarven Ballista Master, Conjure Kodlak Whitemane, Conjure Companions Army, Conjure Archer, Conjure Guardian, Conjure Alchemist, Conjure Alternatist, Conjure Bandit Army, Conjure Forsworn Army, Conjure Falmer Army, Conjure Mage Army, Conjure Riekling Army, Mass Reanimation

### Liam's Conjuration Spells, full name list

Plugin of [Liam's Conjuration Spells](https://www.nexusmods.com/skyrimspecialedition/mods/29873) (95 records).


No marsh creature beyond a spirit mudcrab, and none of the marsh families.

Every other spell by name (91 named spells; 4 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Conjuration Novice: Conjure Spirit Archer, Conjure Draugr, Conjure Boar, Conjure Spirit Warrior, Conjure Spirit Mage, Conjure Spirit Mudcrab, Conjure Spirit Horse, Conjure War Elk, Conjure Armored Skeleton, Conjure War Dog, Conjure Spirit Death Hound, Conjure Frostbite Spider, Conjure Ash Hopper, Conjure Weak Vampire, Conjure Spectral Warhound
  - Conjuration Apprentice: Conjure Spriggan, Conjure Spirit Troll, Conjure Skeleton Necromancer, Conjure Frost Wolf, Conjure Armored Troll, Conjure Black Bear, Conjure Dwarven Spider, Conjure Chaurus, Conjure Cave Bear, Conjure Fire Wyrm, Conjure Lake Dragon, Conjure Ice Wraith, Conjure Falmer Shaman, Conjure Sabre Cat, Conjure Gargoyle, Conjure Corrupted Archer, Conjure Corrupted Warrior, Conjure Dragon, Conjure Restless Draugr, Conjure Soul Keeper Archer, Conjure Soul Keeper 2H, Conjure Werewolf Brute, Conjure Blooded Vampire, Conjure Reaper
  - Conjuration Adept: Conjure Spriggan Matron, Conjure Spirit Greybeard, Conjure Spirit Boar, Conjure Riekling Warrior, Conjure Mounted Riekling, Conjure Master Vampire, Conjure Dwarven Spider Guardian, Conjure Dwarven Sphere Guardian, Conjure Hagraven, Conjure Dremora Warrior, Conjure Dremora Archer, Conjure Draugr Wite, Conjure Chaurus Reaper, Conjure Blood Dragon, Conjure Fire Serpent, Conjure Frost Serpent, Conjure Dremora Mage, Conjure Elemental Ice Mage, Conjure Elemental Fire Mage, Conjure Elemental Shock Mage, Conjure Frost Sabre Cat
  - Conjuration Expert: Conjure Spirit Werewolf, Conjure Falmer Champion, Conjure Necromancy Priest, Conjure Whispmother, Conjure Werebear, Conjure Burnt Spriggan, Conjure Lurker Guardian, Conjure Seeker Aspirant, Conjure Dwarven Centurion Master, Conjure Dwarven Ballista Master, Conjure Chaurus Hunter, Conjure Frozen Chaurus, Conjure Spirit Dragon, Conjure Frost Dragon, Conjure Fire Dragon, Conjure Vampire Lord, Conjure Giant, Conjure Netch Bull, Conjure Draugr Deathlord, Conjure Flame Guardian, Conjure Frost Guardian
  - Conjuration Master: Conjure Spirit Chaurus, Conjure Undead Dragon, Conjure Draugr Death Overlord, Conjure Ancient Dragon, Conjure Spriggan Earth Mother, Conjure Spirit Giant, Conjure Frost Bear, Conjure Shadow, Conjure Dragon Priest, Conjure Gargoyle Guardian

### Necromage Conjuration Spells (Nexus 18806)

[Nexus SE 18806](https://www.nexusmods.com/skyrimspecialedition/mods/18806), RohZima, v1.5 (1 Jul 2024), 365 endorsements, main file 516630 (211 MB, with Mihail's undead and flesh-atronach creatures and sounds). Plugin 244 records, 62 with a level. Description permission words: none stated. Permissions panel: owner to read.

- **Waterwalking (Alteration Adept)**: NOT TAKEN: Magic Expanded's Water Walking.
- **The undead, bone, flesh and blue-fire summons and the blue fire spells**: NOT TAKEN: the dead, raised or bound, are the Cardruhns' crime and not the Argonians' to raise (owner-bar).

Every other spell by name (62 named spells; 139 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Adept: Waterwalking
  - Conjuration Novice: Conjure Shade Warrior, Conjure Ghost, Conjure Zombie Headless Retard, Conjure Zombie Retard
  - Conjuration Apprentice: Conjure Spectral Sabre Cat, Conjure Skeleton Warrior, Conjure Blue Flame Atronach, Conjure Boneling Mage, Conjure Boneling, Conjure Boneling Shocker, Conjure Ancient Ghost, Conjure Zombie Deranged Headless, Conjure Zombie Deranged, Conjure Zombie Dread Headless, Conjure Zombie Dread
  - Conjuration Adept: Conjure Storm Spirit Cat, Conjure Wraith of Gloom, Conjure Wraith of Dread, Conjure Wraith, Conjure Spectral Pervert
  - Conjuration Expert: Conjure Mystic Vampire Cat, Conjure Grim Shade, Conjure Flesh Atronach, Conjure Mangled Flesh Atronach, Conjure Torn Flesh Atronach, Conjure Stitched Flesh Atronach, Conjure Flesh Keeper, Conjure Sewn Flesh Keeper, Conjure Mended Flesh Keeper, Conjure Bone Colossus, Conjure Fire Embed Bone Colossus, Conjure Lightning Embed Bone Colossus, Conjure Bone Colossus Shocker, Conjure Bonemaster Defiler, Conjure Bonemaster Molester, Conjure Flesh keeper, Conjure Gravelord, Conjure Rotten Mournful Maiden, Conjure Rotten Plague Maiden, Conjure Bone Colossus Flamer, Conjure Rotten Nightwraith Maiden, Conjure Rotten Noonwraith Maiden, Conjure Boneyard Keeper
  - Conjuration Master: Azure Flame Thrall, Conjure Blue Fire Embed Bone Colossus, Conjure Nemesis
  - Destruction Novice: Blue Flames, Flames, Frostbite
  - Destruction Apprentice: Blue Firebolt, Blue Fire Rune
  - Destruction Adept: Flame Cloak, Blue Fireball, Sapphire Inferno, Blue Flame Cloak, Fireball
  - Destruction Expert: Azure Flare, Sapphire Blaze, Blue Purgatory
  - Destruction Master: Blue Fire Storm
  - Restoration Expert: Grand Ward

### Midas Skyrim SE FIXED (Nexus 39388)

[Nexus SE 39388](https://www.nexusmods.com/skyrimspecialedition/mods/39388), raziel23x (a conversion of Xilver's Midas Magic), v1.0.4 (14 Aug 2020), 457 endorsements, main file 155541 (1 MB). Plugin 70 spells. Description permission words: "I have tried to contact the original author for his/her permission to publish it here, but it seems the person is no longer active here, if however he\\she does contact me, and ask me to remove the file, I will do so." It also says one spell, Midas Force Burst, "can not be used in your game, it will cause a CTD". Permissions panel: owner to read.

- **Midas Bug Swarm (Destruction Novice), Midas Poison Spray, Midas Poison Cloak**: NOT TAKEN: the upload has no permission from its author, so we do not build on it.
- **Midas Conjure Wispmother, Conjure Spriggan, Summon Swarm**: NOT TAKEN: same.

Every other spell by name (63 named spells; 7 helper records such as cloak triggers, abilities and NPC copies not listed):

  - Alteration Novice: Midas Open Novice Lock, Midas Shapeshift Wolf
  - Alteration Apprentice: Midas Force Pull, Midas Open Apprentice Lock, Midas Haste, Midas Feather, Midas Force Push
  - Alteration Adept: Midas Entangle, Midas Transmute Lockpick, Midas Open Adept Lock, Midas Greater Feather
  - Alteration Expert: Midas Paralysis Rune, Midas Gravity Well, Midas Open Expert Lock, Midas Grand Feather, Midas Force Blast, Midas Force Burst
  - Alteration Master: Midas Open Master Lock, Midas Polymorph Hare, Midas Force Cloak
  - Conjuration Novice: Midas Summon Tardis, Midas Summon Luggage
  - Conjuration Apprentice: Midas Summon Swarm, Midas Bound Dagger, Midas Soul Syphon, Midas Summon Shade Warrior, Midas Summon Shade Archer, Midas Spider Horde, Midas Bound Pickaxe
  - Conjuration Adept: Midas Conjure Dragonling, Midas Conjure Wispmother, Midas Summon Shade Lich, Midas Conjure Spriggan
  - Conjuration Master: Midas Mass Reanimate
  - Destruction Novice: Midas Intense Flames, Midas Steam Spray, Midas Plasma Shards, Midas Test2 Spell, Midas Poison Spray, Midas Heat Beam, Midas Frost Beam, Midas Bug Swarm
  - Destruction Apprentice: Midas Elemental Bolt, Midas Poison Cloak Poison
  - Destruction Adept: Midas Meteor, Midas Greater Heat Beam, Midas Greater Frost Beam, Midas Magma Ball, Midas Poison Cloak, Midas Eldritch Chain, Midas Eldritch Spray
  - Destruction Expert: Midas Avalanche, Midas Infernal Blast
  - Destruction Master: Midas Meteor Storm, Midas Blaze of Magnus
  - Illusion Apprentice: Midas Nighteye, Midas Imagine Sabrecat
  - Illusion Master: Midas Imagine Dragon
  - Restoration Novice: Midas Holy Ray, Midas Absorb Health
  - Restoration Adept: Midas Greater Holy Ray, Midas Cure Disease
  - Restoration Master: Midas Resurrect

### Advanced Alteration - Telekinetics (Nexus 29605)

[Nexus SE 29605](https://www.nexusmods.com/skyrimspecialedition/mods/29605), paleoparrot (port of Ryuujin's), v2.2 (12 Mar 2020), 296 endorsements, file 128240. Plugin; 38 spell records, many marked UNFINISHED. Description permission words: none stated. Permissions panel: owner to read.

- **Telekinetic Throw, Slam, Irresistible Pull, Malign Levitation, Levitation Rune, Kinetic Barrier**: NOT TAKEN: the plan keeps Telekinesis as the Eelskins' single spell (lifting the pearl box); fifteen telekinesis spells would be spell clutter.

### IHarvest (Nexus 27789)

[Nexus SE 27789](https://www.nexusmods.com/skyrimspecialedition/mods/27789), IDontEvenKnow, v1.2.6 (27 Mar 2024), 4,125 endorsements, main file 484521 (2 MB). Plugin (ESP and ESL), no DLL; one spell, "Harvest" (Alteration Apprentice, concentration), and a staff; the tomes are hand-placed in vanilla Skyrim. Description permission words: "The mod is WTFPL licensed." Permissions panel: owner to read.

- **Harvest**: JUDGED, NOT TAKEN: sends magical critters to pick every harvestable flora and tree nearby, including ours. It removes the walking and looking that make our harvestables worth placing, so no seller or loot holds it.

### Waterwalking and Running Spell Tomes (Nexus 6261), Underwater Blast Spell (Nexus 27087), Weather Control (Nexus 22485)

[6261](https://www.nexusmods.com/skyrimspecialedition/mods/6261) (CaptainRC, 2019, 406 endorsements, plugin only), [27087](https://www.nexusmods.com/skyrimspecialedition/mods/27087) (JeramyWillow, 2019, 282 endorsements; one spell), [22485](https://www.nexusmods.com/skyrimspecialedition/mods/22485) (polingc, 2019, 720 endorsements; weather spells and shouts, plugin only). Permission words: none stated in any. Permissions panel: owner to read.

- **Waterwalking (Alteration Adept, 222 magicka), Fleet of Foot (Apprentice), Kiss of Kynareth (Adept)**: NOT TAKEN: ME holds water walking and Swift Swim.
- **Underwater Blast (one spell)**: NOT TAKEN: no home in the plan.
- **Cloudy, Rainy, Snowy and Clear Skies (powers)**: NOT TAKEN: the marsh weather is the world's; a power that chooses it is not asked for.

### Thunderchild - Epic Shouts and Immersion (Nexus 1460)

[Nexus SE 1460](https://www.nexusmods.com/skyrimspecialedition/mods/1460), Enai Siaion, v4.11SSE (3 Dec 2017), 29,631 endorsements, main file 40320 (41 MB). Plugin; 286 spell records. It adds 29 shouts, each learnt by meditating before the statue of Kyne in a High Hrothgar library (a new word's meaning learnt from a word you hold), and an "Empowered" form of each. Description permission words: none stated. Permissions panel: owner to read.

- **Lifestream (STAMINA VALOR INSPIRE: a healing shout), Lightning Shield (STORM FLESH STATUE: shock nearby enemies, retaliate or become invulnerable), Animal Allegiance (an animal-calming shout), Aura Whisper, Kyne's Peace**: JUDGED, NOT TAKEN: their effects are close to our Healing Sap, Storm Skin and Still the Beasts powers, and its Empowered forms are the shape of our "Use ending" stronger copies; but a shout learnt at Kyne's statue after Greybeard rites is the wrong way in, and our powers are single greater powers, not shouts.
- **The other shouts (Annihilate, Armageddon, Iceborn, Riftwalk, Shattersphere, Shor's Wrath and the rest)**: NOT TAKEN: Nordic.

No mod found gives a power by laying a hand on a tree or any non-wall object. The `learn_power` block therefore stays ours.


## E. Held items the new work depends on (DLL checks)

| File | Nexus | Verdict from `tools/stack_check.py` (runtime 1.7.104) |
|---|---|---|
| `EM03SpellCrafting.dll` (Fourth Era Spell-Crafting 1.0.1) | SE 157287, file 690661 | loads |
| `DynamicPersistentForms.dll` (DPF 2.21) | SE 116001, file 494598 | loads |
| `DPF.dll` (DPF REthinked 1.0.0a, an alternative) | SE 183427, file 825346 | loads |
| `SKSEMenuFramework.dll` (held) | SE 120352, file 806684 | loads |
| `AOS_Skyrim.dll` (Altar of Spellmaking 1.2.0) | SE 198525, file 837077 | loads |
| `AlchemyPlus.dll` (Alchemy Plus 1.2.1) | SE 80882, file 796441 | loads |
| `ScrambledBugs.dll` (v21, AE build) | SE 43532, file 368378 | loads |
| `ScrambledUpdates.dll` (1.2.0) | SE 189511, file 811209 | loads |
| `GrimyTools.dll` (Spell Crafting for Skyrim 2.0) | SE 19697, file 64748 | refused: Query plugin |
| `MagExtender.dll`, `DP_Extender.dll`, `ExATKDataPlugin.dll` in 8 version folders (CACO 3.0.1) | SE 19924, file 778286 | refused: all 24 files |

The checks read each file's exports and flags; none ran the game. "Loads" is as strong as the stack's own check for its other DLLs.

## F. Searches by function, 29 November 2026

All through the Nexus API (GraphQL `mods` query on the Special Edition game, most endorsed first; name matches and description matches), then confirmed through the v1 API for files and descriptions. A search that returned nothing useful is recorded too.

| # | Function | Queries (name unless marked "description") | Result |
|---|---|---|---|
| 1 | Spellmaking and spell crafting under other names, ports and successors of Spell Crafting for Skyrim | spellmaking, spell making, spell maker, spell crafting, spellcrafting, spell creation, spellforge, custom spell; description: spellmaking, GrimyTools, Spell Crafting for Skyrim, Oblivion spellmaking | No port, fork or successor of Spell Crafting for Skyrim exists (it is itself the SE port). Functional alternatives: Fourth Era Spell-Crafting 157287 (adopted, DLL loads), Altar of Spellmaking 198525 (loads, AI-written, Nov 2026), Simple Obvious Spell-Crafting 2 117332, Spellshaping 29522, Spellforge 46482 (spell acquisition, not making). Spell Crafting's DLL is refused. |
| 2 | Alchemy overhauls | alchemy, ingredient, potion; category sweep | CACO 19924 (DLLs refused), **Apothecary 52130** (plugin only, adopted), Alchemy Plus 80882 (loads, a naming and rounding mod), Alchemy Potions and Food Adjustments 5877, Alchemy Recipe Expansion 85139, Seasonal Alchemy 63969, The Dragonborn's Bestiary alchemy addon 135010. |
| 3 | Harvesting integrations | harvest, ingredient | **Harvest Overhaul Redone 2398** (plugin only, adopted), Better Harvesting 522, IHarvest 27789 (a Harvest spell; judged not taken), Smart Harvest NG 37091 (auto-loot; not magic). |
| 4 | Mark and Recall other than Magic Expanded | mark and recall, recall, teleport, milestone; category sweep | Odin's Mark and Recall (Expert, one spell, 900), Apocalypse's Milestones (Master, five anchors), Mysticism's pair (Conjuration Expert), Phenderix Magic Evolved (Adept, 160 each), Translocate 11467, Alteration - Mark and Recall 138974, Simple Mark and Recall 3736, Mysticism - The Lost Art 14285, Mark and Recall Fast Travel Menu 22494, Teleport Tomes 43666, Scrolls and Spells of Passage 8881. None fits better than Magic Expanded's pair re-tiered. |
| 5 | Summons of swamp and marsh creatures | conjur, summon, swamp, marsh, bog, mud; plugin read of every summon spell found | Marsh-type summons exist only as: Venomancy (Giant Snake, Giant Centipede, Dread Leech, Voriplasm, Scorpion), Conjurable Mudcrabs, Phenderix (Slaughterfish, Mudcrab), Lost Grimoire (Will-o-Wisp), Calling of the Conjurer (Mudcrab, Wisp, Wisp Mother), Triumvirate (Call Rattlesnakes). No mod summons a crocodile, kotu gava, wamasu, kagouti, hackwing or bog dog. Our twelve authored summons stand. |
| 6 | Water, poison, plant, disease and bog magic | poison, venom, disease, plague, decay, druid, nature, shaman, spore, lightning, storm, water; category sweeps of Magic - Spells & Enchantments (400 mods at 250 endorsements or more) and Magic - Gameplay (160 at 200 or more) | Found and read this pass: Necrom, Abyssal Wind Magic, Poison Spells (Jay093), The Noiral Reborn, The Dark Path, Utility Magic Package (cures), Storm Calling Magic 2 (lightning), Necromage Conjuration, Mysticism - The Lost Art, Midas Skyrim, Calling of the Conjurer, Liam's Conjuration Spells, Waterwalking tomes, Weather Control. None replaces a chosen line; items worth knowing are named in their sections. |
| 7 | Word-wall and power-learning effects | word wall, word of power, shout, dragon soul, racial power, greater power, lesser power; description: word wall | Thunderchild 1460 (shouts learnt by meditating at Kyne's statue), Rotmulaag 3854 (meditate with Paarthurnax), Edmond's Shout, Stormcrown and Forceful Tongue (shout overhauls), Dragon Souls to Perk Points and its kind. None teaches a power by a hand on a tree: the `learn_power` block stays ours. |
| 8 | Argonian, Hist and Black Marsh magic | description: Argonian spells, Hist tree spell, Black Marsh spells, swamp spells, poison magic; name: argonian, hist | No spell mod is made for Argonians or the Hist. Only Mysticism has a spell named Black Marsh (a Master poison). Wintersun 22506 (religion and blessings) and Enemy (R)Evolution of Skyrim 37228 (hands spells to enemies by SPID, relevant to "enemies who cast") were noted. |
| 9 | Lightning | lightning, storm; plugin read | Odin's line (Lightning Grasp to Lightning Fury), Storm Calling Magic 2, Apocalypse's Lightning Strike, Shock Nova, Electrosphere, Static Dome, Natura's wind line, Arcanum's lightning set. Odin's remains the chosen one. |
