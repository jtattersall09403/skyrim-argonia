# Early-game places: how open-world RPGs order the first hours, and what a small place gives for when it is found

Research of 2026-12-14, widened 2026-12-20 for the owner's #131 item 46: a minor place is designed for what it gives
the player at the point they are likely to find it. A place in a low danger band near the early main quest places
plays a part in the early game; a place in a higher band, further away, is found later. This page is the evidence;
the recipe that applies it is `place-design`, "What a minor place gives the player".

## What we already held

Other research papers cover nearby ground, and this one does not repeat them:
- [places-feel-owned](skyrim/places-feel-owned.md): how Skyrim makes a place feel owned and lived in.
- [living-towns](skyrim/living-towns.md): daily routines and what makes a town feel alive.
- [new-world-place-gives](world/new-world-place-gives.md): what each of our places gives the player.
- [seller-stock-useful](seller-stock-useful.md): what a trader should stock to be useful.
- [stocking-yields](skyrim/stocking-yields.md): Skyrim's towns' yields per building, measured.
- [late-game-dangerous-places](late-game-dangerous-places.md): the far, deadly end of the same scale.
- [landmark-rewards](../design/landmark-rewards.md): what counts as a reward and each band's floor.

The bands and the player each is for are set in [danger](../design/danger.md), "The bands"; the figures here are repeated from it.
Our own fixed scale is the measure of worth everywhere below (`newworld/sources/stock/scale.json`, read 2026-12-20):
the danger band sets the tier, D0 and D1 to T1 (iron and steel, hide to leather, 5 to 40 gold), D2 to T2 (Imperial
and Orcish steel, 40 to 120 gold), D3 to T3 (Elven and Dwarven, scaled, 120 to 300), D4 to T4 (glass weapons, ebony
armour, 300 to 700), D5 to T5. Foes are fixed by band too (`danger_band.jsonl`: foe level 1 at D1, 10 at D2, 20 at
D3, 35 at D4, 50 at D5). Nothing is levelled to the player ([0035](../decisions/0035-nothing-is-levelled-against-the-player.md)).

## 1. How eight games order the early game

### Morrowind: Seyda Neen to Balmora
The player steps off a prison ship into a small swamp port. The census office there is the character creation, done
as a walk through rooms. The first orders are plain: report to Caius Cosades in Balmora. The silt strider at the
port takes you there, so the first service sits where the first need is. Seyda Neen also holds a small hook: the
dead tax collector Processus Vitellius, a murder to solve on the spot. A lighthouse and a strider standing in the
water mark the port from a distance. Creatures' stats are fixed and many caves and ruins have fixed-level
inhabitants, so a dangerous place near the start stays dangerous until the player is ready. Sources:
[UESP: Seyda Neen](https://en.uesp.net/wiki/Morrowind:Seyda_Neen),
[UESP: Silt Strider](https://en.uesp.net/wiki/Morrowind:Silt_Strider),
[UESP: Report to Caius Cosades](https://en.uesp.net/wiki/Morrowind:Report_to_Caius_Cosades),
[UESP: Morrowind, Oblivion and Skyrim compared](https://app.uesp.net/wiki/Skyrim:Skyrim_for_Oblivion_Players),
[Steam discussion on fixed-level dungeons](https://steamcommunity.com/app/22320/discussions/0/1692669912390179257).

### Skyrim: Riverwood and the road to Whiterun
After Helgen, the main quest sends the player to Riverwood and then on to Whiterun to ask the Jarl for help. Riverwood's
inn and the farms round Whiterun are measured from the records in section 3. Sources:
[UESP: Before the Storm](https://en.uesp.net/wiki/Skyrim:Before_the_Storm),
[UESP: Riverwood](https://en.uesp.net/wiki/Skyrim:Riverwood).

### Oblivion: out of the sewers
The tutorial dungeon ends at a grate. The player steps out to a wide view of Lake Rumare and the Imperial City, and
is given an open choice. The first sight is the reward for leaving the tutorial, and the city's tower stays a
landmark for the whole game. Source: [UESP: Tutorial](https://en.uesp.net/wiki/Oblivion:Tutorial).

### Gothic
The player is thrown into the Colony and beaten on arrival. Then one man, Diego, explains the rules and points the
player to the Old Camp. The first hours are a struggle to survive, with no map markers. Each camp is a set of people
with work to give. Foes are placed by hand: weak ones near the camps, strong ones further off, and the player learns
the map's danger by meeting it. (The later games, Gothic 3 and Elex 2, added scaling, and players count that as a
loss.) Danger, not markers, steers where the player goes. Sources:
[PC Gamer on the remake](https://pcgamer.com/games/rpg/despite-gothic-remakes-glow-up-its-still-the-scrappy-eurojank-rpg-it-always-was-and-thats-fine-with-me/),
[PCGamesN field notes](https://www.pcgamesn.com/field-notes-from-gothic-1-remakes-uncompromising-world),
[Gothic Wiki](https://gothic.fandom.com/wiki/Gothic_1?oldid=7936),
[Obsidian forum on campaign difficulty](https://forums.obsidian.net/topic/94848-campaign-difficulty-progression/page/2/),
[RPG Codex on Gothic 3's scaling](https://rpgcodex.net/forums/posts/7705384/) (players' accounts, not the makers').

### Fallout: New Vegas, Goodsprings to Primm
In Goodsprings the player learns to fight and gets a first choice of sides. The road south to Primm is safe; the road
north meets cazadores and the deathclaws of Quarry Junction. Josh Sawyer says these were not walls: Black Mountain and
Quarry Junction are hard early places for a player willing to push through, and he put deathclaws and cazadores early
so that a player "can't just slide all over the map and not feel the heat". Scaling was kept narrow so the wasteland
is not the same everywhere, and a player who can survive may go straight to the end. He also wants skill checks
front-loaded, so the opening rewards the skills a player chose. Sources:
[Fallout Wiki: Quarry Junction](https://breezewiki.discard.no/fallout/wiki/Quarry_Junction),
[TechRadar: Sawyer on the theory](https://www.techradar.com/gaming/consoles-pc/fallout-new-vegas-director-debunks-popular-fan-theory-over-a-decade-later),
[PC Gamer: deathclaws as a warning](https://www.pcgamer.com/games/rpg/josh-sawyer-says-fallout-new-vegas-has-deathclaws-in-cazador-as-a-warning-to-fallout-3-players-expecting-another-easy-ride-you-cant-just-slide-all-over-the-map-and-not-feel-the-heat),
[In Game News: why New Vegas narrowed scaling](https://ingamenews.com/pc-gaming/josh-sawyer-reveals-why-fallout-new-vegas-ditched-fallout-3-level-scaling/),
[GamesRadar: the opening and skill choices](https://www.gamesradar.com/games/fallout/fallout-new-vegas-director-josh-sawyer-explains-why-the-rpgs-opening-is-a-perfect-example-of-respecting-the-players-skill-choices).

### Elden Ring: Limgrave
Limgrave is open from the first step. Stormveil Castle can be seen from the start and draws the player toward it.
Margit stands at its gate as a wall that sends most players away to explore and grow stronger first. Each small place
gives one thing, and the kinds are sorted by risk: caves and tunnels are easier and give smaller loot (Limgrave Tunnels
gives smithing stones and golden runes), catacombs are harder and give spirit ashes and the glovewort that upgrades
them. The open-world map pays risk in things that make the player stronger. Sources:
[Escapist: Stormveil as the true tutorial](https://www.escapistmagazine.com/elden-ring-stormveil-castle-game-design-tutorial-anatomy/),
[Game Developer: ignoring 20 years of open-world design](https://www.gamedeveloper.com/blogs/how-elden-ring-succeeds-by-ignoring-20-years-of-open-world-design),
[PC Gamer: the open world took more effort](https://pcgamer.com/elden-rings-open-world-took-a-lot-more-effort-than-previous-souls-games),
[PC Gamer: Elden Ring's dungeons](https://pcgamer.com/elden-ring-dungeons-locations-guide),
[Superjump: crafting rewarding moments](https://www.superjumpmagazine.com/crafting-rewarding-moments-with-elden-ring/).

### The Witcher 3: White Orchard
White Orchard is a small region that teaches the whole game before the big map opens. Its main quest passes through
the inn, a monster hunt and the notice board, so the player meets each kind of work on the main line. Level designer
Miles Tost called it an introduction to the gameplay and to how the world works. Sources:
[Engadget: the first three hours](https://www.engadget.com/2015/01/26/on-track-with-the-first-three-hours-of-the-witcher-3-wild-hunt/),
[Wccftech: level design answers](https://wccftech.com/the-witcher-3-dev-answers-questions-level-design/),
[GamesRadar: world building and quest design](https://gamesradar.com/witcher-3s-world-building-and-quest-design-explained-cd-projekt-red-2).

### Breath of the Wild: the Great Plateau
The plateau is closed by cliffs until the player has the paraglider, so it works as a walled tutorial that still feels
open. Four shrines in sight give four abilities. Nintendo's CEDEC 2017 talk says the player is moved round the map by
luring them toward many kinds of landmark (shrines, stables, enemy camps), and that a point of interest is put at the
tip of a triangle hill, where the eye goes. Producer Eiji Aonuma said they talked about "how dense to make this big
world" and left some emptiness on purpose. Sources:
[Nintendo's CEDEC 2017 talk, translated](https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399),
[GMTK: How Nintendo solved Zelda's open-world problem](https://gmtk.substack.com/p/how-nintendo-solved-zeldas-open-world),
[My Nintendo News: Aonuma on emptiness](https://mynintendonews.com/2016/06/16/aonuma-says-that-its-ok-if-theres-a-pocket-of-emptiness-in-zelda-breath-of-the-wild/),
[Nintendo Life: triangles](https://www.nintendolife.com/news/2017/10/zelda_breath_of_the_wilds_ingenious_design_is_all_about_triangles_apparently),
[Game Developer: gravity to go forward](https://gamedeveloper.com/design/breath-of-the-wild-open-world-analysis-gravity-to-go-forward) (an analysis, not the makers').

### Curiosity, said by the makers
Todd Howard: a world should pique the player's curiosity and reward it in any way it can. Recent GDC talks (Sucker
Punch on Ghost of Yotei's "meaningful reasons to wander", a former Rockstar designer against "icon soup") argue for
few markers and places found by sight. Sources:
[Game Developer: curiosity is key, says Todd Howard](https://gamedeveloper.com/design/in-open-world-game-design-curiosity-is-key-says-bethesda-s-todd-howard),
[GDC: Meaningful Reasons to Wander](https://schedule.gdconf.com/session/meaningful-reasons-to-wander-creating-open-world-engagement-in-ghost-of-ytei/914335),
[Final Boss: icon soup](https://finalboss.io/players-dont-explore-anymore-ex-rockstar-devs-gdc).

## 2. What they share

- **One golden path, with detours you can see from it.** Each game gives one clear next place (Balmora, Whiterun,
  Stormveil). Every side place sits in view of that path or one step off it.
- **A danger steers the player.** Quarry Junction, Margit and the Colony's beasts send the player another way without
  a marker. The danger is fixed, so it is also a promise: come back stronger and it pays.
- **A service sits where the first need is.** Seyda Neen has a strider, Riverwood a smith and trader, White Orchard an
  inn and a notice board.
- **A place teaches by asking for one act.** A shrine teaches one ability, a hunt teaches the witcher senses.
- **Rewards come in kinds:** a tool or ability, gear, money, a person or faction to join, and knowledge the player acts
  on (a map, a rumour, a recipe, the way to the next place pointed out). A view alone is scenery, not a reward.
- **A landmark is seen before it is reached:** the Imperial City tower, Stormveil, the plateau's towers.

## 3. Measured: Skyrim's roadside farms and the Sleeping Giant Inn

Measured 2026-12-14 from Skyrim.esm (read whole through `tools/argonia_world/esm.py`, the reader described in
[skyrim-tooling](skyrim/skyrim-tooling.md)). Ids are Skyrim.esm form ids. A cell's owner (XOWN) covers every reference
in it that has no owner of its own. Crops are TREE references in each farm's exterior cells.

| Place | People (NPC_, class, job factions) | Beds | Crops and gatherables | Containers | Work and quests | Service |
|---|---|---|---|---|---|---|
| Pelagia Farm (cell 0x161EE, owner Nimriel; PelagiaFarmFaction 0x10DE9C) | Nimriel 0x2C926 Farmer; Gloth (ref 0x2C929) Farmer; Severio Pelagia 0x2C925 Farmer, lives in Whiterun, in FavorJobsGatherWheatFaction 0xA8006 | 2, owned through the cell (0xD593E, 0xD593D) | 2 ChickenNest (0x106C20); no crop plants in its exterior cell | 5 food barrels, 1 cupboard, 1 dresser, 3 sacks inside; 7 food barrels outside | Severio's wheat sale (below) | Cooking spit 0xA890D; no trader |
| Loreius Farm (cell 0x161F4; TownLoreiusFarmFaction 0x284B8) | Vantus Loreius 0x1A6B1 Citizen, JobFarmerFaction; Curwe 0x1A6B3 Farmer; both in FavorExcludedFaction; dead copies 0x7F429 and 0x7F42A placed too | 1 double bed, faction-owned (0xE5D72) | 16 leek, 14 potato, 9 cabbage, 6 wheat, lavender, cotton, mountain flower; 2 corundum veins (0x10E5BD, 0x10E5BC) | 1 food barrel, wardrobe, personal chest 0x4DE7F, coin purse 0xE5D68 | Quest DialogueLoreiusFarm 0x43D23 and two outside scenes 0x43D34, 0x43D36 | Cooking pot 0x10D3F6; no trader |
| Katla's Farm (cell 0x161F7; SolitudeKatlasFarmFaction 0x1020A2) | Katla 0x13290 Farmer, in FavorJobsGatherWheatFaction and SolitudeStablesFaction; Snilling 0x132A6 Farmer; Knud 0x13294 Child | 1 double bed owned through the cell (0xDD954); 1 bed owned by Madesi (0xDD953) | 14 leek, 14 potato, 3 wheat, 2 cabbage; 2 ChickenNest; 20 potatoes and 10 cabbages inside | 4 food barrels, 2 cupboards, 5 sacks, knapsack 0xDE213, personal chest 0x98B7E inside; 10 barrels, 1 ingredient barrel, 12 sacks outside | Katla's wheat sale; Dark Brotherhood target spot 0x9DCD3; the stables' horse | Cooking pot 0x10D3EB |
| Chillfurrow Farm (cell 0x16204, owner Wilmuth; 0x10DE9D) | Wilmuth 0x9CCD9, class CombatMageElemental | 1 bed owned by Wilmuth (0xA89E7) | 10 cabbage, 7 wheat, mountain flower, cotton; 1 ChickenNest; iron vein 0x10D722 | Wardrobe, cupboard, dresser, 2 end tables, 9 sacks, personal chest 0xD5A3E, 2 coin purses | One-Handed skill book SkillOneHanded1 in the house | Cooking spit 0x10D3EA |
| Hlaalu Farm (cell 0x161FC, owner Adisla; 0x105A5B) | Adisla 0x1411E Farmer; Belyn Hlaalu 0x14138 Farmer, lives in Windhelm, in FavorJobsGatherWheatFaction | 1, owned through the cell (0x2A7B0) | 3 wheat, 2 slaughterfish egg nests, 1 barnacle cluster; inside 6 eggs, 3 garlic, troll fat, hanging herbs | Food barrel, 2 cupboards, dresser, end table, personal chest 0x2A8DD, TreasBanditChest 0x2AA2C | Belyn's wheat sale | Cooking pot 0x10D3E0; sharpening wheel, tanning rack, chopping block nearby |
| Sleeping Giant Inn, Riverwood (cell 0x133C6, RiverwoodSleepingGiantInnFaction 0x35D44) | Orgnar 0x13479 VendorFood, in JobInnkeeperFaction, JobMerchantFaction, JobRentRoomFaction; Delphine 0x13478 Blade; Embry (ref 0x3550C) | 2 inn-owned beds for rent (0x5EDA7, 0x539DB); Delphine's bed 0x93BDC | Hanging game and herbs | Merchant chest 0x78C0F; chests and an alchemy bench in Delphine's hidden room | MQ106 dragon burial map 0xFF228, Delphine's secret door 0x93BCD | Food trader, room to rent, alchemy and enchanting tabletops |

**Selling a farm's crop.** Skyrim has one line for it: topic FavorJobsGatherWheatBranchTopic (0xA7FDF), "I have wheat to
sell.", in quest FavorJobsGatherWheat (0xA8007), heard by the members of FavorJobsGatherWheatFaction (0xA8006). The same
pattern serves mines (FavorJobsMineOre 0xA800A) and woodcutters (FavorJobsChopWood 0xBF20F): a sale for work done by
hand.

**What this shows.** A Skyrim farm is not a shop: none of its people is in JobMerchantFaction. It gives food, a cooking
pot, crops to pick and one sale for handwork. Every farm bed has an owner. Each farm carries one small thing of its own
(a skill book, a bandit chest, an ore vein, a talk-and-scene quest). The inn by the first road gathers the services a
new player needs: food, a room, a bench and the main quest's next person.

## 4. What a minor place gives, by when it is found

The question of #131 item 46, answered from sections 1 to 3. "When it is found" is read from two measures the records
already hold: the place's danger band (the record's `danger_band_id` and its derived strength, reach and reward bands in
`place_danger.jsonl`) and its distance from the early main quest places (the places main quests 1 to 6 send the player
to: Ashgate Landing, Risen Lotus, Jal-Veesa, Teel-Fen, Karsh-Naal Camp, Helstrom, Gideon and its South Watch).

### Four roles

| Band | Near the early main quest places | Far from them |
|---|---|---|
| D0 to D2 | **The early help.** Found in the first hours. Gives what a new player lacks that hour: a bed that is theirs to use, food, a sale for handwork, a first upgrade of one step (iron to steel, a first potion), a person who points on and shows the way to the next goal. One teaching fight at most, at the band's foes. | **The waypost.** Found on a journey. Gives the road's needs: a bed, a cook, a trader of road goods, news of the next stretch. |
| D3 to D5 | **The early warning.** Seen or heard of in the first hours (a light at night, a story at the inn, a tower on the skyline) and entered later. Its danger is plain from outside before a player is hurt (the dead at the arch, a warning from a warden), and its reward is its band's in full, so the return pays. A safe edge (a mound top, a view, a find at the door) gives a first visit something. | **The later goal.** Found deep in a playthrough. Its band's foes and reward, a boss and its chest, a thing that changes how the player plays. |

### What each give looks like, from the games
- **A first safe bed.** Seyda Neen, Riverwood's inn, a Skyrim farm's owned bed. Near the start it is the first thing a
  small inhabited place offers, and it must be plainly the player's to use.
- **A first trader.** Riverwood's trader, Orgnar's food. A small place sells only what it makes or cooks; a farm is not
  a shop (section 3).
- **A first tool or weapon tier.** The step from T1 to T2 (iron to steel or Imperial). New Vegas and Elden Ring give
  it from the first optional places, not from the safe road; at D1 it is a T1 piece, at D2 a T2 piece (scale.json).
- **A first teaching fight.** One small fight in sight of help: Goodsprings' geckos, a Limgrave tunnel. Our D1 and D2
  foes (level 1 and 10). A first quest never sends a new character into a hard ruin (ruling E-hardness-ladder).
- **A hook further on.** A rumour, a note, a person who names a place by name and direction. It is what turns an early
  warning place into a goal.
- **A reason to return.** A sale that keeps paying, a person whose story moves on, a place too strong now (Quarry
  Junction, Margit) whose reward is fixed and waits.

### How reward and danger scale with distance
- The games that keep their world fixed (Morrowind, Gothic, New Vegas within its narrow band, Elden Ring) put weak foes
  near the start and strong ones further off, but they also put a few strong places near the start on purpose, as a
  warning and a promise. No source states a rule of reward by distance; the rule is reward by danger, and danger
  mostly, not always, rises with distance.
- Reward follows danger, not distance: a place's worth is its reward band's tier and floor ([landmark-rewards](../design/landmark-rewards.md):
  D1 50, D2 80, D3 250, D4 700, D5 1600 gold of value at least), wherever it stands.
- A hard place near the start keeps its full band (New Vegas's deathclaws, Morrowind's fixed ruins); nothing near the
  start is softened to fit a new player, and nothing far off is raised to match a strong one (0035).

### How often a player should find something
- No maker gives a number we could measure ("every few minutes" is a saying with no source). Nintendo's answer is a
  variety of landmarks put where the eye goes, with some emptiness on purpose; Rockstar's critics argue for fewer
  markers and more found by sight.
- What we can apply: each stretch of the golden path has one place in view or one step off it (section 2), and two
  neighbouring places never give the same thing (checklist 12).

## 5. Checklist for a small place

The designer applies this to each small place, at the point of the main quest when a player first reaches it.

1. **Where is the player?** The main quest's stage on arrival, from the place's band and its distance from the early
   main quest places (section 4). What they carry, lack and have just learnt.
2. **Its role.** Early help, waypost, early warning or later goal (section 4).
3. **One give they need right then.** A bed that is theirs to use, food, a cure, a tool, a bench, a sale for handwork,
   a route. One sharp give beats a heap of loose things.
4. **A service where the need first comes.** If the next stretch of road needs a bed, a repair or a ride, the last
   place before it offers it.
5. **A skilled act, not a chore.** Any work is done with the hands and a skill: reap, mine, hunt, mend, heal, sail. No
   counting, ledgers or forms.
6. **A person who points on.** Someone names the next place, person or danger, by name and direction.
7. **The way shown.** Where the place stands high, someone there shows the player the next place a quest sends them
   to, in plain sight, so they can pick it out; a view with no such job is scenery and is not a give.
8. **A hook.** One small thing to wonder about: a locked chest, a fresh grave, a quarrel, a book, a vein in the rock.
9. **A reason to come back.** A sale that keeps paying, a person whose story moves on, a reward waiting behind a
   danger.
10. **It teaches one thing.** If the player has just learnt a skill or met a danger, this place lets them use it once,
    safely.
11. **Nothing levelled to the player.** Stock, foes and rewards are fixed by band (0035).
12. **Not a second copy.** Its give and its hook differ from the places on either side of it on the road.
13. **Owned like a home.** Beds, chests and food belong to the people who live there; what the player may take is
    plain from its owner.

## 6. Applied

Each minor place's answer lives in its own design (`newworld/places/<place>/design.md`, "Its part in a playthrough"):
Urvyn Farm (early help), Nenria (early warning), Calvian Waystation (early warning).
