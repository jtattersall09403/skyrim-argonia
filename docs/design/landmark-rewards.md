# Rewards on the relief's landmarks

The owner's ask (#128, item 65, 2026-12-18): every landmark the new relief made interesting, with no place on or
attached to it, gets a hand-made reward, slightly hidden, its worth set by the cell's danger band and its kind by
the region, the people near it and the ground.

## Which landmarks

Every form of `newworld/sources/relief/forms.jsonl` (towers, buttes, banks, knolls) that stands in a province cell
(not a margin cell) and whose own ground is at least 40 m clear of every place's footprint: 52 of the 143. Left out:
the 82 forms in margin or picture-edge cells (scenery past Black Marsh, 16 of them marked "backdrop past the map's
edge") and 2 knolls whose ground meets their mine (Xanuc Diggings, Ashiit Den). The rows are
`newworld/sources/caches.jsonl`, one per landmark, read by the `caches` stage of the world's rebuild.

## How Skyrim hides an unmarked reward (measured, Skyrim.esm, Tamriel)

Of 1810 container references, 655 lie more than 21 m from any map marker or door; 285 of those are real loot
containers (not barrels, sacks or hives). Their kinds: bandit and Forsworn chests, knapsacks, satchels, small urns,
strongboxes. 24% are locked (Apprentice and Adept the most, Expert and Master rare). They sit on the ground (median
6 cm above it, the lowest tenth 21 cm sunk), with a rock or other static a median 1.3 m away; a third lie beside a
skeleton or body, an eighth beside a bedroll and fire. 98% of their contents are levelled lists; ours are fixed
(decision 0035: nothing is levelled), so each is authored instead.

## The rule we follow

- One container per landmark, on the landmark's flank or top on the side away from the nearest place, on ground no
  steeper than 30 degrees, seated as Skyrim's are (on the ground, never buried), with two of the cell's own rocks
  beside it at about Skyrim's 1.3 m and one of the cell's own shrubs in front: tucked away, findable by a player who
  climbs the landmark.
- The container is a marsh one from King of the Murkmire (a Xanmeer chest, a Murkmire chest, a strongbox, an
  alchemy satchel, a basket, an Ayleid jar), chosen for who left it; nothing Nordic.
- Worth by the scale of `newworld/sources/stock/scale.json`: the cell's band gives the tier (D2 T2, D3 T3, D4 T4),
  the goods stay within the tier's `value_max` and the gold within its range. A lock only where the story gives
  one (a strongbox, a paymaster's chest), at most the tier's lock.
- No herbs: the goods are gear, enchanted jewellery, soul gems, scrolls, spell tomes, potions, gems, amber carvings
  and books, each from the story of who hid it.

## The rewards

| region | cell | band | landmark (nearest place) | container | contents |
|---|---|---|---|---|---|
| arnesian-jungle | 25,43 | D2 | tower (Tselan) | Stone-Sleeper's Cache | 60 gold; The Secret Stone Guardians, Lesser Soul Gem, Blacksmith's Draught |
| arnesian-jungle | 11,44 | D2 | tower (Xuvagol) | Root-Folk Hunter's Satchel | 45 gold; Saxhleel Bone Shortsword, Elven Arrow x10, Draught of Light Feet |
| arnesian-jungle | 38,51 | D2 | tower (Kharraluhl) | Sealed Velothi Jar | 80 gold; Scroll of Fireball, Amethyst |
| arnesian-jungle | 40,42 | D3 | tower (Kharraluhl) | Kharraluhl Reliquary Jar | 160 gold; Improved Bonemold Helmet, Common Soul Gem, Draught of Resist Magic, Ruby |
| arnesian-jungle | 38,44 | D3 | bank (Kharraluhl) | Timber Boss's Chest (Apprentice) | 220 gold; Saxhleel Axe of Ice, Draught of the Berserker, Flawless Amethyst |
| arnesian-jungle | 17,44 | D2 | bank (Xuvagol) | Feather-Trapper's Basket | 50 gold; Saxhleel Amulet, Draught of Light Feet |
| arnesian-jungle | 37,40 | D3 | bank (Thornway Watch) | Toll-Taker's Strongbox (Adept) | 280 gold; Necklace of Major Haggling, Philter of Haggling, Ruby |
| arnesian-jungle | 37,33 | D4 | tower (Ovezza) | Ovezza Plague-Year Hoard (Expert) | 520 gold; Masu Skin Plate Cuirass, Greater Soul Gem, Flawless Sapphire |
| barsaebica | -24,47 | D3 | tower (Jal-Veesa) | Ayleid Welkynd Jar | 200 gold; Elven Sword, Common Soul Gem, Potion of Extreme Magicka |
| barsaebica | -44,30 | D2 | tower (Vel-Sapha Stand) | Barsaebic Grave Jar | 90 gold; Elven Helmet, Lesser Soul Gem |
| barsaebica | -30,44 | D2 | bank (Reed-Sill Weir) | Weir-Warden's Basket | 60 gold; Draught of Waterbreathing, Saxhleel Dagger, Shell |
| barsaebica | -42,32 | D2 | bank (Vel-Sapha Stand) | Egg-Tender's Basket | 55 gold; Carved Amber Bee |
| chixathe-mesa | 19,23 | D4 | butte (Hanaxi Roost) | Sarpa Kill-Hoard | 450 gold; Naga Blade, Greater Soul Gem, Sapphire |
| chixathe-mesa | 11,34 | D3 | butte (Nuxhal) | Mesa Hunter's Satchel | 150 gold; Saxhleel Bone Bow, Elven Arrow x20, Philter of Light Feet |
| chixathe-mesa | 38,30 | D4 | butte (Ovezza) | Velothi Ancestor Coffer (Adept) | 380 gold; Improved Bonemold Shield, Ring of Major Restoration, Greater Soul Gem, Flawless Sapphire |
| chixathe-mesa | 2,29 | D4 | butte (Reeka-Veesa) | Sedge-Warden's Strongbox (Adept) | 400 gold; Reel-ka Cuirass, Philter of the Warrior, Ruby |
| chixathe-mesa | 12,26 | D4 | butte (Sahlpesh Cave) | Dead Climber's Satchel | 380 gold; Spell Tome: Chain Lightning, Necklace of Major Magicka, Potion of Extreme Magicka |
| chixathe-mesa | 45,19 | D3 | butte (Virtluush) | Virtluush Signal Jar | 160 gold; Ring of Major Sneaking, Philter of Light Feet, Flawless Amethyst |
| chixathe-mesa | 48,22 | D3 | tower (Balormaak) | Balormaak Temple Jar | 200 gold; Spell Tome: Close Wounds, Necklace of Remedy |
| chixathe-mesa | 14,22 | D4 | knoll (Sahlpesh Cave) | Sarpa Larder Leavings | 420 gold; Saxhleel Sabre of Shocks, Greater Soul Gem, Elixir of Health |
| chixathe-mesa | 26,22 | D4 | tower (Fort Chalkmoth) | Archwarden Paymaster's Box (Expert) | 650 gold; Necklace of the Major Knight, Flawless Sapphire, Elixir of Health, Greater Soul Gem |
| chixathe-mesa | 29,28 | D4 | knoll (Fort Chalkmoth) | Quarry Master's Strongbox (Adept) | 380 gold; Necklace of Major Smithing, Blacksmith's Elixir, Ruby |
| chixathe-mesa | 44,32 | D3 | knoll (Kalaxo Cut) | Kalaxo Cutter's Chest (Apprentice) | 180 gold; Spell Tome: Transmute Mineral Ore, Blacksmith's Philter, Amethyst |
| chixathe-mesa | 8,38 | D3 | bank (Nuxhal) | Smoke-Watcher's Satchel | 150 gold; Ring of Major Sneaking, Philter of Light Feet, Philter of Waterbreathing |
| chixathe-mesa | 9,30 | D3 | bank (Reeka-Veesa) | Road-Warden's Cache | 160 gold; Saxhleel Mace of Scorching, Potion of Extreme Healing x2 |
| chixathe-mesa | 16,21 | D4 | bank (Sahlpesh Cave) | Sarpa Trophy Pile | 520 gold; Masu Skin Ebony Cuirass |
| cape-percar | -51,-34 | D2 | butte (Ashfall Cut) | Burn-Year Strongbox (Apprentice) | 110 gold; Potion of Resist Fire, Garnet |
| cape-percar | -47,-56 | D2 | butte (Acra-Tiin) | Fisher's Hidden Basket | 70 gold; Shell x2, Draught of Waterbreathing, Saxhleel Fishing Knife |
| cape-percar | -32,-49 | D3 | knoll (Old Goldseam) | Concession Assayer's Box (Adept) | 300 gold; Ruby, Flawless Garnet, Blacksmith's Philter, Common Soul Gem |
| cape-percar | -40,-52 | D3 | knoll (Redbank Quarry) | Red-Stone Mason's Chest | 160 gold; Necklace of Smithing, Saxhleel Longmace, Garnet |
| cape-percar | -42,-55 | D2 | knoll (Ninth Shaft) | Ninth Shaft Pay Box (Novice) | 90 gold; Garnet, Potion of Stamina x2 |
| cape-percar | -35,-56 | D2 | bank (Xal-Tarek) | Mine-Burner's Cache | 70 gold; Scroll of Fireball, Scroll of Flame Cloak |
| valley-of-storms | -4,45 | D2 | tower (Fort Willowmoth) | Willowmoth Toll Reserve (Apprentice) | 110 gold; Ring of Remedy, Garnet |
| valley-of-storms | -20,48 | D3 | tower (Calvian Waystation) | Legion Courier's Box (Adept) | 280 gold; Necklace of the Major Squire, Scroll of Invisibility, Ruby |
| valley-of-storms | 5,40 | D3 | knoll (Tenmal Pits) | Crystal-Digger's Basket | 220 gold; Common Soul Gem, Lesser Soul Gem x2, Flawless Amethyst |
| valley-of-storms | -3,34 | D3 | bank (Sedgeweir) | Trap-Warden's Basket | 140 gold; Philter of Waterbreathing, Crocodile Hide, Saxhleel Dagger |
| valley-of-storms | -3,48 | D2 | bank (Proving Ground) | Lost Traveller's Satchel | 50 gold; Potion of Extreme Healing, Improved Emperor's Guide to Black Marsh I, Potion of Stamina |
| valley-of-storms | -13,51 | D2 | bank (Sedge-Kal Camp) | Reed-Cutter's Basket | 60 gold; Saxhleel Amulet, Potion of Stamina |
| valley-of-storms | -10,32 | D3 | bank (Karsh-Naal Camp) | Naga Sap-Thief's Chest | 260 gold; Corrupted Amber, Common Soul Gem, Potent Stamina Poison, Ruby |
| nha-enasa | -43,4 | D3 | tower (Nine Reeds Waystation) | Signal-Keeper's Box (Adept) | 260 gold; Necklace of Major Magicka, Scroll of Fireball x2, Ruby |
| nha-enasa | -47,-5 | D3 | tower (Mnemosa) | Kothringi Chime Jar | 250 gold; Argonian Funerary Mask, Common Soul Gem, Potion of Extreme Healing, Flawless Garnet |
| nha-enasa | -50,-4 | D3 | tower (Mnemosa) | Silver-Skin Offering Jar | 250 gold; Ring of Dwindling Magic, Chimes of Silver, Sapphire |
| nha-enasa | -49,7 | D3 | tower (Dorianth) | Leviathan Hall Jar | 230 gold; Swamp Leviathan Hide, Common Soul Gem, Necklace of Alchemy |
| blackwood | -45,15 | D3 | tower (Gul-Tej) | Gideon Smuggler's Box (Adept) | 300 gold; Necklace of Major Deft Hands, Philter of Light Feet, Ruby |
| nushara-bayou | 34,-19 | D3 | tower (Fort Swiftmoth) | Legion Quartermaster's Box (Adept) | 280 gold; Necklace of Major Blocking, Potion of Extreme Healing, Ruby |
| nushara-bayou | 36,-32 | D3 | tower (Xi-Inou) | Raftsman's Basket | 200 gold; Elixir of Waterbreathing, Carved Amber Atronach, Amethyst |
| okuwun-rahei | 31,5 | D3 | bank (Seth-Alaxh Roost) | Sarpa Nest Hoard | 270 gold; Amber Ring, Common Soul Gem, Potion of Extreme Healing |
| okuwun-rahei | 37,-4 | D3 | tower (Anvadas) | Clay-Mound Offering Jar | 220 gold; Carved Amber Spriggan, Spell Tome: Heal Other, Garnet |
| okuwun-rahei | 44,3 | D3 | tower (Sethiral) | Sethiral Hall Jar | 240 gold; Ring of Recharging, Common Soul Gem, Potion of Extreme Magicka |
| hatandros-bight | 59,25 | D2 | tower (Kornakim) | Watch-Hold Signal Jar | 90 gold; Ring of Sneaking, Garnet |
| hatandros-bight | 52,29 | D2 | bank (Ysan) | Stone-Carrier's Basket | 60 gold; Saxhleel Amulet |
| althii-archipelago | 21,-49 | D3 | tower (Fort Sallowmoth) | Sallowmoth Officer's Box (Adept) | 280 gold; Necklace of Major Wielding, Potion of Extreme Healing, Ruby |