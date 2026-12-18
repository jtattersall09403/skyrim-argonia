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

- One find per landmark, of one of six kinds, each a shape Skyrim's own records make: a hidden container (chest,
  strongbox, satchel, basket, Ayleid jar), a body (an Argonian skeleton with its gear, often a note that tells why),
  a camp (a hunter's or watcher's hide: tent, cold fire, bedroll, the kit left behind), a shrine (a Legion shrine of
  the Nine at an Imperial fort or ruin, Skyrim's own blessing activator, with an offering at its foot; an Ayleid or
  Velothi altar with offerings), a nest (a snake's or the Sarpa's, or a leviathan's bones, with what was dragged
  there) and a rare plant where the ground suits it (nirnroot by water, Hist amber on a Hist-fed top).
- Nineteen of the 52 are containers; no staging is used for more than a quarter of the finds (a cleft between
  boulders, a cairn, a hollow stump, a skeleton, a camp, a shrine, an altar, a nest, leviathan bones, a plant patch).
- The spot: the landmark's flank, or its top where the find is a lookout or a nest, on the side away from its
  nearest place, on ground gentle enough for the staging, seated as Skyrim's are (on the ground, never buried); the
  staging's boulders and shrubs are the cell's own.
- Worth near the top of the band's tier (`newworld/sources/stock/scale.json`: D2 T2 up to 250, D3 T3 up to 700, D4
  T4 up to 1600, gold in the tier's range), counting a named find at its own value. Named finds (a renamed
  enchanted weapon, ring, necklace or circlet of Skyrim's or King of the Murkmire's, a note with its own text) are
  records of ours. A lock only where the story gives one, at most the tier's.
- Nothing Nordic; no plain herbs; each find has a line a player could tell a friend.
- The Vel-Sapha tower's bare top (walk of 16 December) is also covered with plants as its neighbours are.

## The rewards

| region | band | landmark | kind, staging | the find | what a player would tell a friend |
|---|---|---|---|---|---|
| arnesian-jungle | D2 | tower by Tselan | body, skeleton | Guardian-Cutter's Longmace; Unsent Letter to Tselan | The tower west of Tselan has a dead mason on top, and the hammer he carved the guardians with. |
| arnesian-jungle | D2 | tower by Xuvagol | camp, camp | Canopy-Watcher's Bow; Elven Arrow x6 | Climb the tower east of Xuvagol: the hunters' hide on top still has a good bow in it. |
| arnesian-jungle | D2 | tower by Kharraluhl | container, cairn | Spell Tome: Fast Healing; Spell Tome: Ice Spike; 110 gold in Sealed Velothi Jar | On the high tower north-east of Kharraluhl there is a cairn with a sealed jar of a priest's spells at its foot. |
| arnesian-jungle | D3 | tower by Kharraluhl | shrine, altar | Improved Bonemold Helmet; Greater Soul Gem; Ruby | Above Kharraluhl an old Velothi altar still holds the watchmen's offerings: a bonemold helm and a filled soul gem. |
| arnesian-jungle | D3 | bank by Kharraluhl | container, stump | Boss's Axe of Sparks; Draught of the Berserker; 280 gold in Timber Boss's Satchel | Behind the logging camp near Kharraluhl, the boss hid his pay in a hollow stump on the bank. |
| arnesian-jungle | D2 | bank by Xuvagol | plant, plant | 4 x TreeFloraNirnroot01 | On the bank across from Xuvagol a patch of nirnroot grows; you hear it chime before you see it. |
| arnesian-jungle | D3 | bank by Thornway Watch | container, cleft | Toll-Taker's Chain; Ruby; 290 gold in Toll-Taker's Strongbox (Adept) | A toll-taker's strongbox is wedged between boulders on the bank above Thornway Watch. |
| arnesian-jungle | D4 | tower by Ovezza | body, skeleton | Masu Skin Plate Cuirass; Greater Soul Gem; Flawless Sapphire; Scratched Bark; 600 gold | On the tower by Ovezza lies a family that fled the plague, still in the Masu-skin armour they could not sell. |
| barsaebica | D3 | tower by Jal-Veesa | shrine, altar | Barsaebic Ceremonial Blade; Common Soul Gem | On the tall tower south-west of Jal-Veesa, an Ayleid altar still holds an elven sword nobody dared to lift. |
| barsaebica | D2 | tower by Vel-Sapha Stand | plant, plant | 3 x HistAmberDeposit01 | The top of the tower west of Vel-Sapha Stand has Hist amber seeping from the rock. |
| barsaebica | D2 | bank by Reed-Sill Weir | container, stump | Philter of Waterbreathing; Trap-Cutter's Knife; 110 gold in Weir-Warden's Basket | Behind Reed-Sill Weir, a warden keeps his diving kit in a hollow stump: waterbreathing and a good knife. |
| barsaebica | D2 | bank by Vel-Sapha Stand | nest, nest | Carved Amber Bee; 110 gold | There is a snake's nest on the bank behind Vel-Sapha Stand, and the snake liked shiny things. |
| chixathe-mesa | D4 | butte by Hanaxi Roost | nest, nest | Naga Blade; Greater Soul Gem; Sapphire; 650 gold | The Sarpa of Hanaxi Roost drop their prizes on the flat top of the butte by the roost: a Naga blade among them. |
| chixathe-mesa | D3 | butte by Nuxhal | camp, camp | Smoke-Watcher's Bow; Glass Arrow x20; Philter of Light Feet; 250 gold | The butte east of Nuxhal has a hunter's hide on top with the best view of the mesa, and his bone bow. |
| chixathe-mesa | D4 | butte by Ovezza | container, cairn | Improved Bonemold Shield; Ancestor's Healing Ring; Greater Soul Gem; Flawless Sapphire; 650 gold in Velothi Ancestor Coffer (Adept) | On the butte by Ovezza a cairn marks a Velothi grave coffer that the robbers missed. |
| chixathe-mesa | D4 | butte by Reeka-Veesa | body, skeleton | Reel-ka Cuirass; Reel-ka Boots; Warden's Orders; Elixir of Health; 600 gold | A Sedge-Warden died on the butte by Reeka-Veesa still wearing his Reel-ka armour; his orders are beside him. |
| chixathe-mesa | D4 | butte by Sahlpesh Cave | body, skeleton | Spell Tome: Chain Lightning; Spy-Mage's Circlet; Potion of Extreme Magicka; 600 gold in Dead Mage's Satchel | A mage fell from the butte above Sahlpesh Cave; his book of lightning is still in his satchel. |
| chixathe-mesa | D3 | butte by Virtluush | container, cleft | Signal-Keeper's Ring; Philter of Light Feet; Flawless Amethyst; 280 gold in Virtluush Signal Jar | The old signal jar of Virtluush is wedged in the rocks on the butte top; the last watchman's ring is in it. |
| chixathe-mesa | D3 | tower by Balormaak | container, stump | Spell Tome: Close Wounds; Plague-Year Remedy Necklace; 260 gold in Balormaak Healer's Jar | Above Balormaak a healer's jar is hidden in a dead tree's hollow, with a book of healing in it. |
| chixathe-mesa | D4 | knoll by Sahlpesh Cave | body, skeleton | Sarpa-Bane Sabre; Greater Soul Gem; Elixir of Health; 600 gold | Below the Sarpa roost a dead warden lies on the knoll with his sabre of shocks still at his side. |
| chixathe-mesa | D4 | tower by Fort Chalkmoth | shrine, shrine | a shrine's blessing (Stendarr); Flawless Sapphire; Greater Soul Gem; Legion Paymaster's Torc; 650 gold | The tower above Fort Chalkmoth has a Legion shrine of Stendarr; pray there, and the paymaster's offering is still at its foot. |
| chixathe-mesa | D4 | knoll by Fort Chalkmoth | container, cleft | Quarry Master's Chain; Blacksmith's Elixir; Flawless Sapphire; Ruby; 650 gold in Quarry Master's Strongbox (Expert) | The chalk-pit master's strongbox sits between boulders on the knoll above the cut. |
| chixathe-mesa | D3 | knoll by Kalaxo Cut | container, cairn | Spell Tome: Transmute Mineral Ore; Spell Tome: Steadfast Ward; Blacksmith's Philter; Ruby; 280 gold in Stone-Cutter's Chest (Apprentice) | A stone-cutter of Kalaxo Cut hid his books of alteration under a cairn on the knoll. |
| chixathe-mesa | D3 | bank by Nuxhal | camp, camp | Watcher's Quiet Ring; Philter of Light Feet; Philter of Waterbreathing; 260 gold | Across from Nuxhal, a smoke-watcher's camp on the bank: bedroll, cold fire and his ring of sneaking. |
| chixathe-mesa | D3 | bank by Reeka-Veesa | container, stump | Road-Warden's Burning Mace; Potion of Extreme Healing x2; 280 gold in Road-Warden's Cache | The Reeka-Veesa wardens keep a fire mace and healing in a hollow stump on the bank above the road. |
| chixathe-mesa | D4 | bank by Sahlpesh Cave | nest, bones | Masu Skin Ebony Cuirass; 600 gold | Inside the leviathan ribs on the bank by the Sarpa camp lies a Masu-skin ebony cuirass worth a fortune. |
| cape-percar | D2 | butte by Ashfall Cut | body, skeleton | Clerk's Ash-Proof Necklace; 120 gold in Burn-Year Payroll Box (Apprentice) | A mine clerk who fled the Great Burn lies on the butte by Ashfall Cut with the payroll box beside him. |
| cape-percar | D2 | butte by Acra-Tiin | camp, camp | Shoal-Diver's Necklace; 110 gold | The butte inland of Acra-Tiin has a fisher's lookout camp, with a necklace for breathing under water. |
| cape-percar | D3 | knoll by Old Goldseam | container, cleft | Ruby; Sapphire; 290 gold in Assayer's Box (Adept) | The Imperial assayer of Old Goldseam hid the best stones between boulders on the knoll. |
| cape-percar | D3 | knoll by Redbank Quarry | body, skeleton | Red-Seam Mace; Mason's Note; Ruby; 280 gold | On the knoll above Redbank Quarry a mason's bones lie by his longmace and a note about the red seam. |
| cape-percar | D2 | knoll by Ninth Shaft | container, cairn | Amethyst; Blacksmith's Draught; 120 gold in Ninth Shaft Pay Box (Novice) | The Ninth Shaft foreman buried the miners' pay under a cairn on the knoll before the mine closed. |
| cape-percar | D2 | bank by Xal-Tarek | container, cleft | Scroll of Fireball; Scroll of Flame Cloak; 110 gold in Mine-Burner's Cache | The mine-burners of Xal-Tarek keep fire scrolls between the rocks on the bank, for the day Soulrest's boats come. |
| valley-of-storms | D2 | tower by Fort Willowmoth | shrine, shrine | a shrine's blessing (Zenithar); Garnet; Amethyst; 120 gold | The tower by Fort Willowmoth has a Legion shrine of Zenithar, and the toll-keepers' offering at its foot. |
| valley-of-storms | D3 | tower by Calvian Waystation | body, skeleton | Courier's Light-Step Chain; Scroll of Invisibility; 290 gold in Courier's Dispatch Box (Adept) | A Legion courier who fled Calvian Waystation died on the tower; his invisibility scroll did not save him. |
| valley-of-storms | D3 | knoll by Tenmal Pits | container, cleft | Greater Soul Gem; Common Soul Gem; Flawless Amethyst; 280 gold in Crystal-Digger's Basket | A Tenmal digger keeps back the best Stormhold crystals in a basket between the rocks on the knoll. |
| valley-of-storms | D3 | bank by Sedgeweir | plant, plant | 5 x TreeFloraNirnroot01 | On the bank behind Sedgeweir there is nirnroot by the water, the only patch the wardens have never found. |
| valley-of-storms | D2 | bank by Proving Ground | body, skeleton | Improved Emperor's Guide to Black Marsh I; Traveller's Thirsting Sabre; 110 gold | North of Stormhold, by the proving ground, a lost traveller's bones lie with his guidebook to the marsh. |
| valley-of-storms | D2 | bank by Sedge-Kal Camp | container, stump | Saxhleel Amulet; Potion of Stamina; 110 gold in Reed-Cutter's Basket | A Sedge-Kal reed-cutter hides her amulet in a hollow stump on the bank across from the camp. |
| valley-of-storms | D3 | bank by Karsh-Naal Camp | container, cleft | Corrupted Amber; Common Soul Gem; Potent Stamina Poison; Ruby; 290 gold in Sap-Runner's Chest | A Naga sap-runner of Karsh-Naal hid his share of the Hist trade between rocks on the bank above the camp. |
| nha-enasa | D3 | tower by Nine Reeds Waystation | shrine, shrine | a shrine's blessing (Arkay); Signal-Keeper's Necklace; Scroll of Fireball; 280 gold | Above Nine Reeds Waystation stands a Legion shrine of Arkay with the signal-keeper's offering at its foot. |
| nha-enasa | D3 | tower by Mnemosa | shrine, cairn | Argonian Funerary Mask; Greater Soul Gem; Flawless Garnet; 280 gold | West of Mnemosa a Kothringi burial cairn on the tower holds a funeral mask and a filled soul gem. |
| nha-enasa | D3 | tower by Mnemosa | container, cleft | Silver-Skin Ward Ring; Chimes of Silver; Sapphire; 290 gold in Silver-Skin Offering Jar | East of Mnemosa, a sealed Kothringi offering jar in the rocks holds a ring against magic. |
| nha-enasa | D3 | tower by Dorianth | nest, bones | Swamp Leviathan Hide x2; Necklace of Alchemy; 280 gold | Beside Dorianth, a leviathan skeleton lies on the tower; the hide still on it is worth a fortune to a tanner. |
| blackwood | D3 | tower by Gul-Tej | body, skeleton | Smuggler's Light-Finger Chain; Philter of Light Feet; Ruby; Torn Tally; 290 gold | A Gul-Tej smuggler lies on the tower above the old Imperial ruin; her deft-hands necklace is still on her. |
| nushara-bayou | D3 | tower by Fort Swiftmoth | shrine, shrine | a shrine's blessing (Julianos); Quartermaster's Shield-Chain; Potion of Extreme Healing; Ruby; 290 gold in Quartermaster's Box (Adept) | The tower above Fort Swiftmoth has a Legion shrine of Julianos; the quartermaster's last box sits behind it. |
| nushara-bayou | D3 | tower by Xi-Inou | camp, camp | Elixir of Waterbreathing; Carved Amber Atronach; Ruby; 280 gold | Above Xi-Inou a Three Waters raftsman keeps a lookout camp, and the goods he keeps off the customs books. |
| okuwun-rahei | D3 | bank by Seth-Alaxh Roost | nest, nest | Amber Ring; Common Soul Gem; Flawless Garnet; 280 gold | The Seth-Alaxh Sarpa keep a nest on the bank by the roost, full of shiny things: an amber ring among them. |
| okuwun-rahei | D3 | tower by Anvadas | plant, plant | 3 x HistAmberDeposit01 | On the tower above Anvadas Hist amber seeps from the stones the Clay-Mound People leave offerings by. |
| okuwun-rahei | D3 | tower by Sethiral | container, stump | Drowned Hall Ring; Common Soul Gem; Potion of Extreme Magicka; 290 gold in Sethiral Hall Jar | Above Sethiral a jar from the drowned lower halls is hidden in a hollow stump: a ring of magicka in it. |
| hatandros-bight | D2 | tower by Kornakim | body, skeleton | Headland Watch Dagger; Watch Log; Garnet; 110 gold | Behind Kornakim a watchman's bones lie on the tower, with a dagger and the last thing he wrote. |
| hatandros-bight | D2 | bank by Ysan | container, cairn | Saxhleel Amulet; 110 gold in Stone-Carrier's Basket | A Ysan stone-carrier hid her amulet under a little cairn on the bank behind the landing. |
| althii-archipelago | D3 | tower by Fort Sallowmoth | shrine, shrine | a shrine's blessing (Kynareth); Officer's Blade-Chain; Potion of Extreme Healing; Ruby; 290 gold in Officer's Box (Adept) | The tower by Fort Sallowmoth has a Legion shrine of Kynareth; an officer's box is buried at its foot. |
