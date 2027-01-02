# Bosses and minibosses for the dungeon guide

**Sizes and attacks:** the measured ones are in [skyrim-measured](skyrim-measured.md), section 7, and stand where they differ from the figures here, which came from mod pages.

**Overruled (owner, chat, 2026-12-30):** we design on the assumption that the player dies often, with or without a sign beforehand, and plays stretches again from a save. Any rule below that asks for warnings, safe first meetings, or cheap failure is what the sources say, and isn't ours. Three things are ours: how easily a place kills follows its danger band, a trap can always be spotted though it's very hard, and nearly every dungeon ends with a short one-way way out.

**Settled since this was written (owner, chat, 2026-12-30):** the combat we have is fine for boss people, who are hard, high-level people with good gear or spells, so what is said below of a gap there is not acted on. All 26 bosses of Dark Souls 1 are good models except the Bed of Chaos, whatever the rankings quoted below say.

## Findings first

1. **Dark Souls 1 has 26 bosses** (Ornstein and Smough as one). 7 of them are people in shape (Pinwheel, Ornstein and Smough, Priscilla, Gwyndolin, Four Kings, Artorias, Gwyn). 6 of those are near player size; the Four Kings are not. Quelaag (woman on a spider) and Manus (a primeval human turned monster) are half cases. Sizes are from memory [M].
2. **The best liked are duels with people or person-like foes**: Artorias, Ornstein and Smough, Sif, Priscilla, Gwyn, plus Manus and Kalameet. The worst liked are a platforming gimmick (Bed of Chaos), a cramped room with dogs (Capra), reused demons (Stray, Firesage) and huge lava creatures with awkward arenas (Ceaseless, Centipede).
3. **We already plan 119 place bosses** (`newworld/story/data/db/place_give.jsonl`, `combat-boss` rows; about 64 are people by a keyword count), and the main quest's last boss is Skinwalker21's hydra (`newworld/story/quests/main/mn18.yaml`). This is "as planned": `give_delivery.jsonl` shows the rows read so far as "nothing delivers it yet".
4. **We hold most of the marsh monsters already** (Here There Be Monsters: Sign of Cipactli, King of the Murkmire, Skinwalker21, Mihail).
5. **We do not hold a boss moveset system.** Our attacks run on SkySA (the collection). MCO, BFCO, SCAR, Combat Pathing Revolution and Valhalla Combat are not rows in `mods/dependencies.json`. People as bosses is the main gap.
6. **Permissions on Nexus pages were not read for any mod**: nexusmods.com returns HTTP 403 to automated reading. Mod data below comes from Nexus's public API (description, requirements, date, endorsements, main file size). The owner's ruling of 2026-11-12 covers the creature mods we already held then; it does not cover a new one.

Live docs on this topic: `docs/design/dungeon-design.md` section 6 "The boss", `docs/research/dungeon-design/souls-as-puzzle.md` section 5, `docs/research/mods/creature-mod-search.md`, `mods/dependencies.json`. One conflict: souls-as-puzzle says an environmental answer is "never the only one"; dungeon-design says a boss "may have to be used" and be essential. The later design text should win. The writer's new guide replaces the "The boss" section; this file is its source.

Marks: [W] read on darksouls.wikidot.com (the boss's own page unless said); [M] memory, not checked; [R] read in this repo.

## 1. Dark Souls 1 bosses, all 26

List and required or optional: [W] https://darksouls.wikidot.com/bosses. Each boss page is https://darksouls.wikidot.com/ plus its name.
"Players" gives the rank in one 29-entry fan ranking (1 is best; it also ranks some minibosses and repeats) [NK: https://nkleiterreviews.wordpress.com/2021/01/01/ranking-the-dark-souls-1-bosses/], and others where read [WC: https://www.windowscentral.com/top-10-best-and-worst-dark-souls-bosses, series-wide] [WT: https://whatculture.com/gaming/ranking-every-dark-souls-boss-from-worst-to-best, series-wide, worst nine]. These are opinions, not surveys.

### Required

| Boss | What, size [M] | Arena | Attacks, tells and openings | Phases | Tests | Room answer and optional trick | Players |
|---|---|---|---|---|---|---|---|
| Asylum Demon | demon, giant | courtyard with pillars | hammer swings, slow "driver", butt slam. Safe spot behind him; circle [W] | none | run away, then use height | first meeting can be fled by a side gate; return by the upper door and plunge onto him; black firebombs win the first meeting [W] | NK 14 |
| Bell Gargoyles | two winged statues, large | sloped church roof | halberd combo, thrust, shield bash, flying smash, tail swipe, fire breath. Second joins when the first is under 60% [W] | second foe | footing near an edge; kill one before two | cut tail for the axe and to remove tail attack; summon help [W] | NK 19 |
| Quelaag | witch on a lava spider, giant | web-filled cave | lava stream (she pushes the spider's head down), side stomp (legs rear back), pounce, roar; punish after stomps [W] | none | reading a body with two heads | fighting close at her side [NK]; summon Mildred [W, search] | NK 16 |
| Iron Golem | iron giant | small tower top over a drop | axe sweeps, grab and throw, stomp, energy wave at range. Unarmed side draws the grab, which leaves a long opening [W] | none | footing, baiting, patience | leg damage staggers then topples him; topple at the edge to kill; kill the firebomb giant first; summon Tarkus [W] | NK 11: "meant to be cheesed" |
| Ornstein and Smough | two knights, one large and fast, one huge and slow | pillared hall | spear lunge and bolts; hammer charge, butt slam. Pillars block and split them [W] | the survivor absorbs the other and is healed to full; which one you kill first picks phase two [W] | splitting a pair, choosing order | pillars; summon Solaire [W] | NK 5; WC 6th best in series |
| Gravelord Nito | skeleton god, giant | dark tomb, drop in | slam, sweep, miasma burst (curls and glows), grab, sword from under your feet; up close most attacks miss [W] | none | managing adds, staying close | divine weapons on skeletons; adds die with him [W] | NK 7 |
| Bed of Chaos | tree-like being, huge | collapsing floor over pits | arm sweeps, fire pillars with a ground circle first [W] | two weak points, then a drop to the core; progress kept after death [W] | platforming | break two roots, stand on the root path; quit and reload trick [W] | NK 27; WT 26th of 26 ("insultingly bad"); WC 1st worst. Miyazaki calls it his greatest regret (Design Works, fan translation: https://soulslore.wikidot.com/das1-design-works) |
| Four Kings | four ghost kings, very large | the Abyss, flat black void | slow swings, spin into grab or blast (back away when he spins), homing orbs; hugging him cuts damage [W] | a new king on a timer, shared health bar [W] | damage race | the price of entry is a ring and a drained city; no room answer [W] | NK 18 |
| Pinwheel | masked necromancer, about person size | library-like crypt | fireballs, flamethrower, clones that any hit dispels [W] | none | find and burst the real one | burst him down; summon Leeroy [W] | NK 21 ("Two hits"); WT 22nd; WC worst list |
| Seath | scaleless dragon, huge | crystal cave | crystal breath (curse), three tails, nova (back off) [W] | first meeting cannot be won and is meant to kill you; he regenerates [W] | learn he is protected, then break the source | break the crystal that keeps him alive [M]; cut a tail for the Moonlight Greatsword [W] | NK 13 |
| Sif | giant wolf with a greatsword | flower meadow with a grave | two circle slashes, leap back then charge, three-hit combo; roll through and under [W] | limps at low health [W] | rolling in close | no tail cut [M]; the sorrow is the point [NK] | NK 4 |
| Gwyn | old king, a tall man | ash plain, pillars | leap slash, lunge when you drink, combos, grab, kick then grab [W] | none | everything learnt; nerve | **parry** kills him in about 15 ripostes [W] | NK 6: "monumentally fair" |

### Optional

| Boss | What, size [M] | Arena | Attacks, tells and openings | Phases | Tests | Room answer and optional trick | Players |
|---|---|---|---|---|---|---|---|
| Taurus Demon | horned demon, giant | narrow bridge with broken parapets | greataxe swings with uneven wind-ups, leaping pound [W] | none | ledges | climb the tower ladder and **plunge** on him; he can be baited off the edge [W] | NK 23 |
| Capra Demon | goat-headed demon with two dogs, large | tiny walled yard with stairs | double machetes, jump (crouch first) [W] | none | crowd control at once | run up the stairs, jump off; firebombs over the wall from outside [W] | NK 28; WT 18th |
| Gaping Dragon | dragon that is mostly mouth, huge | wide cistern | crawl charge, grab, acid pool, tail, flying smash [W] | none | spacing; the reveal | **tail cut** gives an axe; kill the Channeler above first [W] | NK 10: great reveal, dull fight |
| Ceaseless Discharge | lava giant | shelf beside a lava lake | tentacle slams that stay down (the opening), fire cone at range; turns darker when close [W] | none | stay close | cut an arm on the ledge until he **falls to his death** [W] | NK 29; WT 19th; WC worst list |
| Demon Firesage | the Asylum body on fire | ruined hall | swings, leap, magic blasts [W] | none | old lesson again | behind him is safe [W] | NK 22; WT 24th (reuse) |
| Centipede Demon | demon with centipede limbs, huge | island in lava | long arm, jump, grab [W] | cut limbs [M] | footing | fight on the side ledge; legs; arm cut gives the ring that lets you cross lava [W] | NK 24; WT 23rd |
| Moonlight Butterfly | crystal butterfly, large | long stone bridge | bolt volleys, beam; lands and can be hit only then; glows before a burst [W] | extra bomb under 50% [W] | patience, dodging shots | summon Beatrice [W] | NK 15; WT 21st (long waits for melee) |
| Stray Demon | the Asylum body, stronger | pit under the first arena, you fall in | swings that explode [W] | none | old lesson, harder | it is **heard walking underfoot at the start of the game** [W] | NK 26; WT 25th |
| Gwyndolin | moon god in robes, person | a corridor that seems endless | arrow chains, homing bolts, heavy orb; he teleports back [W] | none | cover and advance | pillars; corner him at the far end [W] | NK 9 |
| Priscilla | half-dragon woman | snowy tower top | scythe (bleed), breath; turns invisible, footprints in snow [W] | invisible until staggered [W] | observation | not hostile unless you strike; **tail cut** gives her dagger [W] | NK 3 |
| Sanctuary Guardian | winged lion with a scorpion tail, large | shallow pool | lightning (spreads in water), tail, pounce, shockwave [W] | flies [W] | many ranges | **tail cut**; it returns as two smaller ones [W] | NK 12: middling |
| Artorias | corrupted knight, about twice a person | open round arena | somersault slams, lunge, leap, sludge; long wind-ups [W] | every fifth of health he charges a power-up that hits can interrupt [W] | pure duel reading | no room answer [W] | NK 1; WC 5th best in series |
| Manus | primeval human turned abyss giant | pillared cave | huge arm sweeps, six-hit combo, three dark magics [W] | magic under 60% [W] | stamina and nerve | the Silver Pendant (found earlier) repels the magic; summon Sif, saved earlier [W] | NK 2 |
| Kalameet | black dragon | canyon | breaths (sits up or draws head back), dive, telekinesis that doubles damage taken [W] | none | circling, reading a beast | a side step first (Gough shoots it down); **tail cut** gives a greatsword [W] | NK 8; WC 7th best in series |

On the "cleric beast weakness": that boss is from Bloodborne, not Dark Souls [M]. The same idea in DS1 is a hidden stagger: Golem's legs, Priscilla's poise, Artorias's interrupted power-up [W].

Readability analysis of Artorias (long wind-ups, weak tracking, the dragged sword tells both the swing and the story): https://parryeverything.com/2021/09/03/boss-breakdown-artorias-the-abysswalker/

### Minibosses and hunters

| Foe | What | What makes it a miniboss | Answer |
|---|---|---|---|
| Black Knights | tall armoured people, placed alone, do not come back [W] | guard a prize in a tight spot | parry, backstab, lure off a fall [W] |
| Havel | a mad bishop in stone armour, locked in a tower by a key [W] | far above his area | backstab, parry, lure up stairs and jump down [W] |
| Titanite (Prowling) Demons | one-legged demons with a catch pole [W]; seen again in five places | can all be run past [W] | blind spot on the left side; plunge from above [W] |
| Channelers | robed casters [W] | buff and shoot from a perch | hunt them first [W] |
| Sen's three giants | gatekeeper, boulder thrower, firebomb thrower [W] | run the fortress's traps | find and kill each; boulder giant returns [W] |
| Hydra (two) | water serpent with many heads [W] | long-range water shots, bites up close; the second flies across the lake [W] | close in from the shallows; cut heads [M] |
| Hellkite Dragon | red drake holding a bridge [W] | a moving fire trap before it is a fight | sprint under, shortcut below, arrows on the tail for a sword [W] |
| Undead Dragons | rotting dragons [W] | still until you come for the loot [W] | fight or leave |
| Armored Tusk | armoured boar [W] | charge | soft rear (covered on later ones) [W] |
| Butchers | two cleaver cooks [W] | grab | backstab [M] |
| Giant Undead Rat | [W] | dangerous head on | safer approaches by a hidden drop [W] |
| Golden Crystal Golem | [W] | holds a captive friend | kill to free [W] |
| Mimics | a chest that bites and grabs [W] | punishes greed | strike chests first [M] |
| Mushroom parents | giant fungus with one huge punch [W] | hits far above expectation | never trade [M] |
| Prince Ricard | a hollow prince with a rapier [W] | duel on a narrow ledge | keep him above you [W] |
| Stone knights, Darkwraiths, demon statues, wall huggers | [W for Darkwraiths and statues; M for the rest] | strong regulars placed as gates | route or burst |
| Invaders | Kirk (three places), Maneater Mildred (Blighttown), Jeremiah (Painted World), Chester (Oolacile) [search summary; pages not read: https://darksouls.wiki.fextralife.com/Invaders] | a person who hunts you inside your level, only while you are human | duel them using the level |

## 2. What makes them good or bad, and a type list

Good, from the sources:
- Readable: long wind-ups, little luck, a set of moves that can be learnt (WC; parryeverything).
- The attacks have weak enough tracking that a timed dodge wins (parryeverything).
- A boss is not just a bigger regular enemy, and its arena matches it (Bycer, https://gamedeveloper.com/design/the-impact-of-dark-souls-on-boss-design).
- A pair works when the two differ (slow and heavy with fast and far), with cover that splits them (WC; [W] pillars).
- A story reason changes how it feels: Sif, Priscilla, Artorias (NK; WC).
- Knowledge won earlier pays off: Sif and the Pendant against Manus, the heard Stray Demon [W].

Bad, from the sources:
- The boss turns the combat into platforming, with deaths you cannot foresee (Bed of Chaos: WT; WC).
- The room is too small for the camera and the foe (Capra: NK, WT).
- Reused body with a new skin (Stray, Firesage: NK, WT).
- Too little health to show its trick (Pinwheel: NK, WT).
- Long waiting for an opening (Butterfly: WT).
- Visual glare and lava footing (Centipede: NK, WT).
- Note the owner's rule: dying and learning is wanted. A surprise that kills once is fine; a death the player still cannot read after learning it is the fault.

**Boss types we can use**

| Type | DS1 model | Core problem | Build cost for us [judgement] |
|---|---|---|---|
| Duel | Artorias, Gwyn | read and punish one person or person-like foe | needs a good moveset |
| Unequal pair | Ornstein and Smough | split, choose order; survivor grows | two actors plus one swap |
| Relay | Bell Gargoyles, Four Kings | second arrives at a health mark or on a timer | cheap: enable actors |
| Beast reading | Kalameet, Sif, Gaping | positions, tail, spacing | cheap: creature mods |
| Edge arena | Taurus, Golem | footing; push it off | room work only |
| Height answer | Asylum, Taurus | plunge or shoot from above | plunge attack is not in our stack as far as the repo's rows show |
| Source to break | Seath, Bed of Chaos | unkillable until something in the room is broken or pulled | lever or object plus a switch; our blocks |
| Hidden or false | Priscilla, Pinwheel | find the real one | effects and copies |
| Casters' corridor | Gwyndolin | advance from cover | cheap |
| Holder of the way | Hellkite, Sen's giants | a trap with health; passed or killed | placement |
| Body as hazard | Hydra, Ceaseless | a giant worked from shore or ledge | creature mods; arena |
| Hunter | invaders, Havel | a person loose in the level | a package and a moveset |

## 3. Nexus creatures and bosses (Skyrim SE)

Source for every row: Nexus API `api.nexusmods.com/v2/graphql`, read 2026-12-30 (UTC). Link pattern: https://www.nexusmods.com/skyrimspecialedition/mods/ID. MB is the main file. "Held" means a row in `mods/dependencies.json`. Permissions: **panel unread on every row**; the description's words are noted where it has any. Requirements: none listed unless said. In-game height is given only where measured in the repo [R: `newworld/sources/ecology/bodies.json`, longest side in metres; a person is about 1.8].

Skeleton and attacks: the pages mostly do not say. "Own set" below means the page claims its own models and animations or new attacks; "not said" means just that. Proof needs the mod's records and behaviour files read.

### 3.1 Skinwalker21 (all his creature mods)

| Mod | ID | MB | Updated | End. | Own skeleton or attacks (page) | Licence words on page | Use |
|---|---|---|---|---|---|---|---|
| Hydra (held) | 63082 | 105 | 2022-02 | 599 | boss phases, detaching heads; its race stands 4.5 people high [R mn18] | sounds and some textures CC BY | main quest end (planned) |
| Megalania (held, 8.2 m) | 109174 | 64 | 2024-01 | 258 | not said | sound credits CC BY | fort cellar, den |
| Marsh Leviathans (spinosaurus, baryonyx) | 86261 | 262 | 2023-03 | 315 | grab in water, tail strike, flurry | "CC BY 3.0" | flooded temple |
| Plesiosaurs (with a lake boss) | 105929 | 125 | 2023-12 | 303 | long reach; one named boss | model CC BY 4.0 | deep lake, wreck |
| Tyrannosaurids | 78136 | 156 | 2022-11 | 742 | roar, blockable gorge | "CC BY 3.0" | wrong for a marsh |
| Raptors | 96954 | 120 | 2023-09 | 446 | own models and animations | credits only | pack ambush |
| Carnotaurus | 142130 | 127 | 2025-02 | 148 | charge that cannot be blocked; page changes vanilla boar recoil events | CC BY 3.0 | unlikely |
| Giant Gastropods | 98488 | 44 | 2023-09 | 441 | own models and animations; slime, shell turns arrows | credits only | blocker |
| Giant Leeches (held, 4.8 m largest) | 104589 | 14 | 2023-11 | 394 | own models and animations | none | leech hollow boss (planned) |
| Alit | 66175 | 24 | 2022-04 | 813 | not said | sounds CC BY 3.0 | regular |
| Shroom Beetles (held) | 69828 | 41 | 2022-06 | 1099 | not said | none read | regular |
| Woolly Thunderhorns | 53315 | 35 | 2021-12 | 464 | not said | none read | no |
| Shalks | 67041 | 6 | 2022-04 | 670 | not said | none read | no |
| Megalodon (held) | 59005 | 9 | 2021-11 | 654 | not said | none read | wreck waters |
| Dire Wolves | 168019 | 45 | 2025-12 | 278 | not said | credits only | no |
| Blue Whales port (held) | 47619 | 16 | 2021-03 | 393 | not said | none | not a boss |
| Held small kinds | otters 49518, spider crabs 49521 (king crab 13.9 m), groupers 49523, tuna 58749, salmon 60270 | | | | | | king crab is a boss (planned) |

Others in his list, not marsh bosses: Behemoths 49076, Ankylosaurids 50909, Ceratopsids 55737, Arsinoitherium 32591, Kiwi 31611, Dimorphodon 56754, Oviraptors 49524, Doedicurus 54730, Anteaters 49525, Meganeura 103584, Megapiranha 105066, Sloth 113200, Moschops 148705, Trilobites 97734, Vvardvarks 64571.

### 3.2 Held collections with bosses already inside

| Mod | ID | MB | Updated | End. | What | Note |
|---|---|---|---|---|---|---|
| Here There Be Monsters (held) | 35929 | 299 | 2024-12 | 1052 | nine sea monsters: serpent, leviathan, kraken (23 m), giant crab | page states no terms [R] |
| Sign of Cipactli (held) | 35933 | 1501 | 2021-06 | 431 | crocodile god Cipactli, Naga bandits, wamasu alpha (7 m), haj mota (8.3 m), miregaunt, hist gaunt (4.6 m), serpent (39.8 m), rootworm (8.9 m) | requires 35929; no terms stated [R] |
| King of the Murkmire (held) | 190459 | 684 | 2026-10 | 744 | wamasu (10.5 m), swamp leviathan (20 m), bull crocodile (7.8 m), giant centipede (to 14.9 m), Naga-Kur | author asks that addons use no AI; used on the owner's rulings [R] |

### 3.3 Other authors

Mihail Monsters and Animals pages read carry no permission terms in the description; several credit CD Projekt Red or Konami for original models, which is another game's asset (flag before taking those). Author shown as Mihail.

| Mod | ID | MB | Updated | End. | Own skeleton or attacks (page) | Use |
|---|---|---|---|---|---|---|
| Wamasu | 158860 | 18 | 2025-09 | 179 | own animations; custom skeleton built on Megalania's | storm den |
| Argonian Behemoths (appear from level 28: that gate must be removed) | 202022 | 77 | 2026-12 | 35 | own animations; fast, toxic spit | Hist-wrecked guardian |
| Giant Snakes (with broodmother) | 36548 | 42 | 2024-06 | 704 | six variants | snake halls |
| Giant Centipedes | 26192 | 31 | 2024-06 | 798 | rises from ground, circles; CDPR models | mine, vault |
| Dreughs (held) | 139898 | 245 | 2025-01 | 412 | own set | wrecks (planned) |
| Water Hags | 29652 | 156 | 2022-05 | 2350 | six kinds, lairs, disease; a remade model | marsh witch |
| Sea Witches | 137506 | 57 | 2024-12 | 845 | own set | wreck hoard |
| Old Gods of the Hunt | 27520 | 102 | 2022-05 | 4965 | summons beasts, roots, crows; CDPR model | root-god |
| Bone Colossus | 24521 | 203 | 2022-05 | 3630 | 11 creatures; CDPR bone textures | catacomb |
| Bone Tyrants | 45582 | 355 | 2024-07 | 369 | multi-form necromancer; Konami props | undead lord |
| Herald of Death | 124353 | 392 | 2024-07 | 474 | three-phase vampire necromancer boss | undead lord; also adds player powers |
| Iron Golem | 29228 | 61 | 2025-02 | 1047 | own | unlikely (iron) |
| Crystal Golems | 24591 | 85 | 2021-12 | 2748 | own | Ayleid guardian |
| Aegis of the Sigil | 64193 | 39 | 2022-02 | 1121 | six-armed armour | Daedric vault |
| Ash Guardian Expansion | 89326 | 143 | 2023-04 | 948 | golem and Omen of Cinders | Velothi ruin |
| Gravelords | 27365 | 33 | 2022-06 | 3241 | own animations | Kothringi ossuary |
| Daedroths (crocodile-headed) | 24523 | 252 | 2025-01 | 1201 | own, up to titan | crocodile cult |
| Ogrim | 27243 | 40 | 2024-02 | 2359 | own | vault brute |
| Vile Guardians | 120996 | 91 | 2024-06 | 357 | a pair, own | twin fight |
| Wraiths and Spectres | 81538 | 245 | 2022-12 | 1204 | 13 kinds, some on vampire lord animations | tomb lords |
| Chest Mimics / Mimics and Oozes | 27711 / 92656 | 31 / 38 | 2022-09 / 2023-06 | 2593 / 840 | own rig | traps |
| Bog Goblins | 190659 | 113 | 2026-09 | 84 | own | warband |
| Grummites | 46526 | 213 | 2022-10 | 1154 | own | frog-folk |
| Dwarven Colossus | 27354 | 224 | 2022-04 | 4087 | own | no dwemer in the marsh |

| Mod | ID | Author | MB | Updated | End. | What, and own set | Requirements and terms | Use |
|---|---|---|---|---|---|---|---|---|
| LamiaEnemies (held) | 50880 | m150 | 10 | 2021-10 | 246 | lamia and queen (2.3 m) | page allows use of resources in TES5 [R] | vault door |
| Gorgons and Medusa (held) | 100485 | ELAF | 55 | 2023-09 | 42 | medusa (3.2 m) | none stated | ledge boss |
| Bogmort | 22447 | opusGlass | 34 | 2021-12 | 3892 | skeleton-cored mud monsters; spew and splash | none listed | bog ambush |
| Flesh Colossus | 55719 | 4thUnknown's list ("Necromancer Meat Processing Plant vstitched") | 22 | 2021-09 | 1829 | colossus; not said | none listed | necromancer pit |
| Vicn Creature Pack | 6069 | Vicn | 65 | 2016-12 | 699 | troll, skeleton and giant bosses on vanilla bases | "Do not send me permission request. Read Permissions and credits" (unread) | resource |
| VIGILANT | 11849 | Vicn | 1109 | 2026-07 | 36432 | quest mod, many human and demon bosses | needs SkyUI, Fuz Ro D-oh, PapyrusUtil, SKSE | study, not carry |
| Unslaad | 11789 | Vicn | 1169 | 2026-07 | 9783 | quest mod, same | SkyUI, Fuz Ro D-oh | study |
| Ultimate Boss Fight Mod | 50593 | LordMala | 1538 | 2023-03 | 729 | renames and phases vanilla dungeon bosses, levels them (against our rule) | USSEP, Revenge of the Enemies 2969 | technique only |
| Vanilla Plus Bosses | 172135 | soupmayo | 29 | 2026-09 | 361 | 29 placed human bosses on vanilla and Creation Club gear | Anniversary content | technique only |
| Lord Yorma | 91586 | vkukko123 | 23 | 2026-01 | 249 | one person boss, custom AI and attacks, voiced; uses others' assets by permission | none listed | technique |
| Skyrim Boss Overhaul | 152237 | Magink | not read | | | vanilla bosses made humanoid with abilities | strip of a Requiem mod | technique |

Looked for and not found as an SE actor mod: an Ayleid or Barsaebic guardian by that name, a Kothringi boss beyond Cipactli's own, a plant boss beyond Mihail's Old Gods, Dryads (118895) and the spriggan retextures (PsBoss 101971, 133127).

### 3.4 Bosses in several stages

Read 2026-12-30, from mod pages through the Nexus API and from search summaries. **No permission panel was read and no mod was opened.** N:id is the page number.

| Mod | Stages, as its page says | How | For us |
|---|---|---|---|
| Hydra (Skinwalker21), N:63082, held | "New mechanics that include boss phases". Four actors of 2,750, 2,000, 1,250 and 500 health and severed heads of 300, read from its records for main quest 18 (`newworld/story/quests/main/mn18.yaml`) | a new actor for each stage | the one staged boss we hold; its plugin has to be downloaded again |
| Herald of Death (Mihail), N:124353 | three: a vampire necromancer, then a bigger armoured melee form that calls minions, then a fast ghostly one | three separate people, each brought in by the defeat of the last | its page credits Konami's work: copy the idea of three forms, nothing else |
| World Eater Beater (Trainwiz and others), N:60778 | five, with the arena changing each time: meteors, inside the dragon, broken islands, riding it | scripts | the best model of an arena that changes. Not read further |
| Ultimate Boss Fight Mod, N:50593 | some bosses have a second form | not said | levels its bosses to the player, against our rule |
| Keeper of the Dragonstone, N:131819 | an earthquake shout below half health | an ability that waits for a health level | the smallest kind of change |
| Vyrthur Boss Fight Overhaul, N:167866 | none new: a bigger arena and better fighting | arena and combat edit | how a wider room helps |
| Vigilant 1.8.2, N:11849, and Unslaad 3.0.6, N:11789 | opened and read on 2027-01-02, below | scripts of their own on each boss | study only |

Left out because their titles or pages name another company's work: Malenia (N:87167), Nameless King (N:112190), Wolf Knight Artorias (N:168567).

**How Vigilant and Unslaad make their bosses** (their scripts and plugins, read 2027-01-02; study only, nothing of theirs is used):

- **Most of Vigilant's bosses are one actor with a script that runs while it fights.** Every two seconds the script adds to a chance for each special attack, more for the ones that suit how far off the player is, and plays an attack when one comes up. It does nothing while the boss staggers, falls or is in a kill move.
- **Health sets how strong the special attack is.** 19 or more of the scripts read the boss's health as a share of the whole, and several have a bigger version of the same spell at 90, 75, 50 and 25 per cent. So the fight climbs in steps with no change that the player has to be shown.
- **A change that's seen is made once, behind a flag.** Molag Bal below half: a shader plays for 1.6 seconds, his armour is changed in the middle of it, and his attacks stop until it's over. The question is asked on every hit, as "below half and not done yet".
- **A new power at a share of health** is a spell given to the boss, asked for first ("does it have it already?"). Unslaad's dragon can't fly any more once it's below its mark, in this way.
- **A second body in place of the first:** Unslaad's Ysgramor. The first is never killed. It goes down and can't get up again, and that's what begins the change. For eight seconds the storm is drawn into it, with a light shake of the camera and the first music ending. Then, in one moment, the screen flashes, an explosion goes off where it kneels, the second is moved to that spot and switched on, and the first is switched off. The second starts the fight itself.
- **When one of two helpers falls first,** each asks about the other, and the stage goes on when both are down. Neither waits in a loop.
- **The fight is a quest of its own,** which switches the boss on before the player can see it, starts and stops the music, closes the room, and switches everything off again at the end.
- **Left open in theirs:** the health is asked about only on a hit, so a boss that's poisoned or burnt past a mark doesn't change until somebody strikes it. Nothing stops one enormous blow from killing a one-bodied boss before its change.

**Ways to build one.**

| Way | Good for | What goes wrong |
|---|---|---|
| A new actor brought in as the last one dies | a new body, weapon, set of attacks; records only | the swap shows unless something covers it |
| An ability or attack that waits for a health level ([condition](https://ck.uesp.net/wiki/GetActorValuePercent)) | one new attack at half health | reports of the condition being set on the wrong actor and never firing |
| The boss can't die until the last stage, and kneels at the end of each ([event](https://ck.uesp.net/wiki/Actor_Script)) | one enormous blow can't skip a stage | it must be made mortal again for the last, or never dies |
| A script that watches health on each hit ([event](https://ck.uesp.net/wiki/OnHit_-_ObjectReference)) | anything else | it runs several times a hit, so it needs a guard; test for "at or below", never "equal" |
| Helpers let out stage by stage | pressure without new moves | a loop that waits for a helper to die can wait for ever. A mod exists to mend this in Folgunthur (N:84595) |
| The room changes | the strongest feeling of a new stage | a save loaded in the middle has to find the room right |

Skyrim's own staged fights have known faults of the same kind: Miraak's can stick, and a mod mends it (N:123327).

## 4. People as bosses

### What the engine stack we hold gives [R: `mods/dependencies.json`]

| Need | Held | How it serves a boss |
|---|---|---|
| Lock-on, boss bar | True Directional Movement, TrueHUD | a duel reads like one |
| Poise and stagger | Chocolate Poise, Modern Stagger Lock | a boss can be hard to interrupt, then break |
| Hit accuracy | Precision | the sword hits where drawn |
| Parry and riposte | Elden Parry, Elden Counter, Rim Parry, Block Overhaul | Gwyn's parry answer |
| Player dodge | TK Dodge RE, DMC dodge, IFrame Generator, our dodge buffer | |
| Attack animations | SkySA with Elder Souls, Animated Armoury | commitment; NPCs' share not measured here |
| Swap moves by condition | Open Animation Replacer (constant condition checks, per its page), Payload Interpreter, Behaviour Data Injector, Pandora, AMR | phase two can look different |
| Water fights | Underwater Combat | written for MCO; we do not run MCO [R owner-rulings] |

Phases are already designed once: mn18 makes each hydra phase a separate actor switched on as the one before dies, with no script of the mod's [R `newworld/story/quests/main/mn18.yaml`]. The same form does relays, pairs and a survivor that grows.

### On Nexus, not held

| Mod | ID | What it adds | Requirements |
|---|---|---|---|
| SCAR | 72014 (AE support 77285) | NPC combo AI by range and angle, "Elden Ring / Dark Souls Boss combos"; page names MCO, SkySA and ABR movesets | Address Library, Nemesis, Combat Pathing Revolution, SKSE |
| Combat Pathing Revolution | 86950 | how an NPC circles, backs off, closes | SKSE |
| BFCO | 117052 | attack framework with NPC combos | AMR, OAR, Payload Interpreter, XPMSSE, others |
| MCO (ADXP) | framework itself not found on SE Nexus; movesets such as 72220 need it | the framework most movesets target | |
| Diverse NPC Movesets | 141893 | many NPC movesets | SCAR, OAR, others |
| Valhalla Combat | 64741 | stun and execution meter, NPC exhaustion | TrueHUD; overlaps Poise and Elden Parry we hold |
| Precision Creatures | 74887 | accurate creature hits (useful for tail and limb play) | Precision, creature behaviour patch |
| New Creature Animation series (TongDing) | 83317 giant, 83105 lurker, 84026 troll, others | new attacks for vanilla creatures | AMR, OAR, Nemesis creature patch |
| Wait Your Turn | 65091 | groups attack in turns (works against ambush design) | SPID |

Cheapest first step [judgement]: SCAR with Combat Pathing Revolution, since SCAR's page names SkySA. Whether it works with our SkySA rows is not measured and needs a trial before any design leans on it. Dodging, combo AI, a tail that comes off and a plunge attack are not shown by any held row; the guide should not promise them.

Creation Kit records (Combat Style) set how often an actor blocks, attacks or dodges, but the CK wiki refused the fetch (403), so no field list is quoted here.

## 5. Shortlist: 25 candidates

"Planned" means the foe is already a `combat-boss` row in `place_give.jsonl` [R]; the fight is new here and is a proposal. Any water, shock, fire, collapse or limb rule in a fight is something we would have to build and prove in the game; none is claimed to work today. Numbers 1 to 13 are people.

| # | Boss (type) | Source | The fight |
|---|---|---|---|
| 1 | Naga raj-kaal in his hall, Blackrose (duel) | planned; Naga actors in 35933, 190459 | A glass-spear duelist who keeps range and lunges when you drink. Pillars break the lunge, and his guards join at half health unless you dropped their gate first. |
| 2 | The Fenlord, undead king, Gandranen (duel, two forms) | planned; vanilla draugr gear or 45582 | He fights from the throne with slow reaching blows, then rises and runs. Wet floor carries shock both ways, so a mage must pick where to stand. |
| 3 | The Drowned Captain (holder of the way) | planned (shipwreck-33) | A cutlass fight in a tilted cabin where the floor's slope drags you to the breach. Cutting the lantern line drops it on him. |
| 4 | Velothi priestess of Mephala (hidden and false) | planned (kaochalit) | She fights from the dark with copies that fade at a touch, under a well. Only the real one casts a shadow from the lamp you lit on the way down. |
| 5 | The fire-boiler (casters' corridor) | planned (percar-scar) | An outlaw mage firing across boiling pans while you advance from cover to cover. Opening a sluice floods his pan and cuts his walk. |
| 6 | The pit champion (pure duel) | planned (tribal-camp) | Sand, one foe, no tricks, a parry rewards you. He changes weapon at half health and the new one reverses the timing. |
| 7 | Captain One-Eye (ledge duel) | planned (aphon-belvedere) | A fight on a high gallery with open sides. He kicks, and can be kicked. |
| 8 | Cardruhn necromancer (source to break) | planned (ovezza) | He cannot be hurt while his three dead servants stand bound to braziers. Douse or drag, then duel a frail man. |
| 9 | The wraith lord and the living smugglers' boss (unequal pair) | planned (two bosses of velothi-ruin-28) | Both in one vault at night, the boss with heavy slow blows, the wraith passing through walls. Kill the man first and the wraith takes his body. |
| 10 | The leader of the relic-hunters (hunter) | planned (several ruins) | A person who stalks you through the level with a bow, falls back twice, and uses its traps. You end it where you learnt the traps. |
| 11 | The seer on her platform (relay) | planned (tribal-camp) | Her warriors come in turn while she casts from above. Cut the platform's ties to bring her down. |
| 12 | Knight-captain's wraith in the kings' vault (duel) | planned (orestheia) | A shielded knight who parries lazy attacks. Feint, then punish the long counter. |
| 13 | The egg-mother's keeper and the egg-mother (rider and beast, the Quelaag shape) | new; Cipactli's Naga and behemoth [R] | A Naga drives a behemoth from its back and on foot once it falls. Killing the keeper first leaves the beast wild and faster. |
| 14 | The hydra at the Root (body as hazard) | planned; 63082 [R mn18] | Four phases in a black pool with venom around it, severed heads hunting. The ledge above is safe from bodies, not from breath. |
| 15 | Cipactli (beast reading) | held 35933 | The crocodile god in a flooded court, with rolls and tail. Raise or drain the water to strip its cover. |
| 16 | Storm wamasu (body as hazard) | held 35933 (7 m) | Lightning runs through shallow water. Stand on stones, and draw its charge into the drain posts to leave it weak. |
| 17 | Haj mota nesting pair (pair) | planned; held 35933 (8.3 m) | Shells turn blows from the front. Bait one's charge into the other and strike the belly. |
| 18 | Miregaunt under the slab (hidden) | planned; held 35933 | It lies still as a mound among other mounds. Its breath in the water gives it away, and fire opens it. |
| 19 | The great serpent (holder of the way) | planned "living serpent", feathered serpent; held 35933 (39.8 m) | Its coils are the arena's walls and they move. Strike the head only when it commits to a bite. |
| 20 | Bull crocodile of the wallow (avoidable beast) | planned; held (to 7.8 m) | It may be crept past. Wake it and the fight is in knee water with one dry mound. |
| 21 | The great leech at the headman's stake (edge arena) | planned; held 104589 | It drags you toward the bottom of the hollow. Salt or fire stacked on the rim can be kicked down onto it. |
| 22 | The dreugh brood-mother (beast in a hold) | planned; held 139898 | A tight flooded hold, young joining from the eggs. Smash eggs early or fight a crowd late. |
| 23 | The oldest medusa (casters' corridor) | planned; held 100485 | Arrows across a pool and a gaze up close. Broken pillars are the only cover, and they can be broken further. |
| 24 | The kraken in the sea-cave (limbs as targets) | planned; held 35929 (23 m) | Arms sweep the ledges and stay down after a slam, which is when you cut. It falls back into the deep when enough arms are lost. |
| 25 | (taken out: rootworms are harmless and carry travellers; owner, 2027-01-01) | | |

Spare people already planned: the outlaw mage, Hasha-Jeen, the war-captain who is only fought if attacked (a Priscilla shape), the dead teacher in the orange coat.

## Recommendations

- Trial SCAR and Combat Pathing Revolution on one bandit before any boss is designed around combos (evidence: SCAR's page names SkySA; section 4).
- Read the records and behaviour files of the held monsters for their real attack lists; no page gives them, and the guide needs tells and openings (evidence: section 3, "not said").
- Ask the owner before taking any mod built on CD Projekt Red or Konami models (evidence: the pages of 26192, 27520, 24521, 45582, 124353).
- Argonian Behemoths gate on player level 28; copy the record without the gate if taken (evidence: its page; decision 0035).
- A tail that drops a weapon is loved and cheap to imitate as a damage counter only if hit location can be read; measure that with Precision before promising it.

Covered: `docs/research/dungeon-design/` (boss parts), `docs/design/dungeon-design.md` (boss part), `mods/dependencies.json`, `mods/sourcing-register.json` (creature rows), `docs/research/mods/`, `newworld/sources/ecology/`, `place_give.jsonl`, `mn18.yaml`, darksouls.wikidot.com boss and miniboss pages, three rankings and two essays, Nexus API searches and about 80 mod descriptions.
Skipped: Nexus permission panels, comments and videos (403 or not reachable); mod files and records (no download ordered); the Creation Kit wiki (403); Dark Souls 2 and 3 bosses; YouTube analysis.
