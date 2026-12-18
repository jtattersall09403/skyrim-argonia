# Rewards at the marsh's landmarks

The owner's ask (#128, item 65, 2026-12-18): every landmark the relief made interesting, with no place on or
attached to it, gets a hand-made reward, slightly hidden. Its worth is set by the cell's danger band, and its kind
by the region, the people near it and the ground. His order of the same day: "Find at least a few D5 and D1
'landmarks' to add finds too (you can expand the definition of 'landmark'). NO REPEATS. Including the repeating
shape. I specifically asked for a wide variety." He checks them himself in the game, so no walker card is made.

## Which landmarks

- Every form of `newworld/sources/relief/forms.jsonl` (towers, buttes, banks, knolls) that stands in a province
  cell and whose ground is at least 40 m clear of every place's footprint: 52 finds.
- The widened rule, for the bands the relief left bare (no relief form stands in a D1 or D5 cell): a landmark is
  also a natural thing a traveller would notice and talk about, at least 40 m clear of every footprint. That means
  an islet, a river confluence, a falls, a lone great Hist, the greatest tree of a district, the highest ground of
  a district, or a ford. Each is a row with its own `spot` (x, y, radius in metres, what it is, why it stands out),
  read by `caches.landmarks()`; the stage refuses a spot find that falls within 40 m of a footprint. Eight D1 and
  eight D5 finds stand at such spots.
- D5 finds are in Murkwood, where `docs/design/d5-places.md` puts Orestheia, Kyrenos and the lethal places. None
  repeats or contradicts what those places give, and each is the best thing of its kind in the game. D1 finds are
  small, useful gifts of the land or of someone long gone, near the roads.

## How Bethesda hides an unmarked reward (measured)

Skyrim.esm, Tamriel, references more than 1500 units from any map marker or door: 87 skill books, 1 spell tome,
13 notes of no value and 47 other books; 662 containers holding only levelled lists and 32 holding a unique item;
3 loose keys, each opening something far off; 115 loose ingredients and 149 nirnroots; 82 containers or books
within 3 m of a body; shrines, beds, cooking pots and forges used where they stand. Ours are fixed, never levelled
(decision 0035), so each is written by hand.

## The rule we follow

- No repeats. No good, unique source, plant, shrine, container name, gold amount, idea, opening of a tell, set of
  kinds given, or staging (stage, container and props together) appears in two finds. Gold is in fewer than half,
  and a box of any kind is at most one find in six. `python -m tools.newworld.caches variety` fails on any of these
  and prints the variety table below; `check` runs it as part of the stage's check.
- A container is one of the marsh's that never respawn (CONT DATA flag 0x02 clear, measured in King of the
  Murkmire.esp): the Murkmire strongbox, the Ayleid loot jar and the amber satchel. Its chest, basket and alchemy
  satchel respawn and are not used, so a fixed reward can never be farmed and a traveller's store stays put.
- The reward varies in kind. Each kind and the record that makes it:

| kind | the record that makes it |
|---|---|
| gear, jewel, spell, lesson, soul, material, curio, provisions, wear | the goods themselves (WEAP, ARMO, BOOK, SCRL, SLGM, MISC, INGR, ALCH, a renamed copy of ours for a unique) |
| blessing | Skyrim's shrine activator of the god (TempleBlessingScript), set at the find |
| clue, chain | a note of ours (BOOK, its own text) pointing to a find at another landmark; three chains |
| use | a working station set at the find: Murkmire's cooking pot, tanning rack or smelter, with the rare stuff it uses |
| rest | a bed of Murkmire's (ALPARusticBed01) with a jar that never respawns, a store a traveller can use for good |
| trap | Murkmire's vine trap (ACTI, its own trap script) round the bait that is the reward |
| harvest | a patch of a plant that grows nowhere near (FLOR), picked where it stands |
| story | a scene of bones and props telling what happened, with a small true reward |
| coin | gold loose or in a box, never the same amount twice |

- Left out, because each needs a new block: a creature that follows or guards (the stage places no actors), a
  key (no key record or lock link in the stage), a map marker revealed (only a quest's marker can do it), and a
  unique drink (renamed copies are made of weapons, armour, books and misc items only).
- Ties to real people and places are checked against `newworld/story/data/db/person.jsonl` and `place.jsonl`;
  no new named person is made.
- The spot: the landmark's flank, or its top for a lookout or a nest, on the side away from its nearest place,
  seated as Skyrim's are; the staging's boulders and shrubs are the cell's own. A spot find is not dressed.
- Worth near the top of the band's tier (`newworld/sources/stock/scale.json`), counting a unique at its own value;
  loose gold is held to the tier's gold range as a container's is. A lock only where the story gives one.
- A row's references depend on that row alone: changing one find re-lays only that find's references (each form id
  is probed from its own key).

## The variety table

| | D1 | D2 | D3 | D4 | D5 | all |
|---|---|---|---|---|---|---|
| reward: blessing |  | 1 |  | 1 |  | 2 |
| reward: clue |  | 2 | 1 |  |  | 3 |
| reward: coin |  |  | 3 |  |  | 3 |
| reward: curio | 1 | 2 | 4 |  | 1 | 8 |
| reward: gear | 1 | 1 | 4 | 4 | 2 | 12 |
| reward: harvest | 1 | 2 | 1 |  |  | 4 |
| reward: jewel |  | 2 | 5 | 1 |  | 8 |
| reward: lesson | 1 |  | 1 |  | 1 | 3 |
| reward: material |  |  | 3 |  | 1 | 4 |
| reward: provisions | 1 |  |  |  | 1 | 2 |
| reward: rest | 1 |  | 1 |  |  | 2 |
| reward: soul |  |  | 1 | 1 | 1 | 3 |
| reward: spell | 1 |  | 1 | 1 | 1 | 4 |
| reward: story |  | 3 | 1 | 1 |  | 5 |
| reward: trap |  | 1 |  |  |  | 1 |
| reward: use |  | 2 | 1 |  |  | 3 |
| reward: wear | 1 |  |  |  |  | 1 |
| stage: altar |  |  | 2 |  |  | 2 |
| stage: boat | 1 |  |  |  | 1 | 2 |
| stage: bones |  |  | 1 | 1 |  | 2 |
| stage: cairn | 1 | 2 | 4 | 2 |  | 9 |
| stage: camp |  | 2 | 3 |  | 1 | 6 |
| stage: cleft | 1 | 1 | 8 | 1 | 1 | 12 |
| stage: nest |  | 1 | 1 | 1 |  | 3 |
| stage: plant | 1 | 2 |  |  |  | 3 |
| stage: rack | 1 | 1 |  |  | 1 | 3 |
| stage: roots | 2 |  |  |  | 2 | 4 |
| stage: shrine |  | 1 |  | 1 |  | 2 |
| stage: skeleton |  | 5 | 2 | 3 | 1 | 11 |
| stage: statue |  |  |  |  | 1 | 1 |
| stage: stump |  | 1 | 5 |  |  | 6 |
| stage: wayshrine | 1 |  | 1 |  |  | 2 |
| kind: body |  | 5 | 3 | 3 | 1 | 12 |
| kind: camp | 1 | 4 | 7 |  | 3 | 15 |
| kind: container | 1 |  | 5 | 2 | 1 | 9 |
| kind: hist | 1 |  |  |  | 1 | 2 |
| kind: nest |  | 1 | 2 | 2 |  | 5 |
| kind: offering | 3 | 3 | 10 | 1 | 1 | 18 |
| kind: plant | 1 | 2 |  |  |  | 3 |
| kind: shrine |  | 1 |  | 1 |  | 2 |
| kind: wreck | 1 |  |  |  | 1 | 2 |
| region: althii-archipelago |  |  | 1 |  |  | 1 |
| region: arnesian-jungle |  | 4 | 3 | 1 |  | 8 |
| region: barsaebica |  | 3 | 1 |  |  | 4 |
| region: blackwood | 1 |  | 1 |  |  | 2 |
| region: cape-percar | 2 | 4 | 2 |  |  | 8 |
| region: chixathe-mesa |  |  | 6 | 8 |  | 14 |
| region: hatandros-bight | 1 | 2 |  |  |  | 3 |
| region: kotherra-mangroves | 1 |  |  |  |  | 1 |
| region: murkwood |  |  |  |  | 8 | 8 |
| region: nha-enasa |  |  | 4 |  |  | 4 |
| region: nushara-bayou | 1 |  | 2 |  |  | 3 |
| region: okuwun-rahei |  |  | 3 |  |  | 3 |
| region: tulmek-washes | 1 |  |  |  |  | 1 |
| region: valley-of-storms | 1 | 3 | 4 |  |  | 8 |

Kinds of thing given, by finds that give one: jewellery 15, weapon 13, curio 12, armour 9, coin 9, food 9, note 8, soul-gem 6, spell-tome 5, ingredient 5, potion 5, skill-book 5, gem 5, ore 4, book 3, hide 2, scroll 2, clothing 2, ammo 1, plant:TreeFloraNirnroot01 1, plant:HistAmberDeposit01 1, blessing:ShrineofStendarr 1, blessing:ShrineOfZenithar 1, light 1, poison 1, plant:DLC2PearlOysterLarge01 1

## The finds

| band | region | landmark | reward, kind, staging | the find | what a player would tell a friend |
|---|---|---|---|---|---|
| D3 | althii-archipelago | on the tower beside Fort Sallowmoth, at a stone cairn | gear, offering, cairn | Imperial Armor; Imperial Helmet; Imperial Shield | One Legion soldier at Fort Sallowmoth did not sail home with the rest, but left his armour by a cairn on the tower and walked into the marsh. |
| D2 | arnesian-jungle | on top of the tall jungle tower west of Tselan, by an Argonian skeleto | story, body, skeleton | Guardian-Cutter's Frost Hammer; Unsent Letter to Tselan | A carver cut the face into the tower west of Tselan, and his bones are still up there beside the frost hammer that he cut it with. |
| D2 | arnesian-jungle | on top of the tower a short walk east of Xuvagol, at a cold camp with  | gear, camp, camp | Canopy-Watcher's Bow; Elven Arrow x6 | Climb the tower east of Xuvagol if you want a bow, because the hunters leave one in their hide for whoever watches next. |
| D2 | arnesian-jungle | on the high tower north-east of Kharraluhl, at a stone cairn | clue, offering, cairn | Spell Tome: Fast Healing; Priest's Note Under the Cairn | Read the note under the cairn on Kharraluhl's high tower, where the priest left a healing spell and wrote down where the town's watchmen went. |
| D2 | arnesian-jungle | on the bank across from Xuvagol, where the plants grow on its slope, w | harvest, plant, plant | TreeFloraNirnroot01 x4 | Listen on the bank across from Xuvagol, and the chiming that you hear will be nirnroot. |
| D3 | arnesian-jungle | on the tower beside Kharraluhl, at an old altar among rocks | gear, offering, altar | Improved Bonemold Helmet; Lesser Soul Gem | Above Kharraluhl there is an old Velothi altar where the last watchmen laid down their bonemold helmets. |
| D3 | arnesian-jungle | on the bank behind the logging camp near Kharraluhl, in a hollow stump | coin, container, stump | Boss's Axe of Sparks; 213 gold, in Timber Boss's Strongbox (Apprentice lock) | Robbers never found the logging boss's wages because he locked them in a strongbox inside a hollow stump on the bank near Kharraluhl. |
| D3 | arnesian-jungle | on the bank across the track from Thornway Watch, wedged between bould | rest, camp, cleft | Wine | Between the boulders above Thornway Watch one of the soldiers has a bedroll where he sleeps through his watch, and anyone may sleep there. |
| D4 | arnesian-jungle | on the tower beside Ovezza, by an Argonian skeleton | story, body, skeleton | Masu Skin Plate Cuirass; Masu Skin Hood; Masu Skin Boots; Scratched Bark | Up on the tower by Ovezza a family that ran from the plague are lying in a shelter, and their father's Masu-skin armour is still there. |
| D2 | barsaebica | on top of the tower beside the Ayleid ruin west of Vel-Sapha Stand, wh | harvest, plant, plant | HistAmberDeposit01 x3 | Hist amber seeps out of the rock on top of the tower west of Vel-Sapha Stand. |
| D2 | barsaebica | on the bank behind Reed-Sill Weir, at a drying rack by a fire ring | use, camp, rack | Fat Sleeper x3; Thick-Scaled Mullet x2 | Dee-kai guts the catch at Reed-Sill Weir's landing and carries the spare fish up to a cooking pot behind the weir, where anyone hungry may cook them. |
| D2 | barsaebica | on the bank behind Vel-Sapha Stand, in a nest of sticks and bones | curio, nest, nest | Carved Amber Bee | There is a snake's nest on the bank behind Vel-Sapha Stand, and in it a carved amber bee the snake must have stolen. |
| D3 | barsaebica | on top of the tall tower south-west of Jal-Veesa, at an old altar amon | gear, offering, altar | Barsaebic Ceremonial Blade | Azhuuk-Ma will not let anyone from Jal-Veesa touch the ceremonial blade on the Ayleid altar south-west of town, so it is still there. |
| D1 | blackwood | a lone Hist in the marsh west of Salt-Tooth Camp, among great roots | gear, hist, roots | Saxhleel Bone Dagger; Theilul | Captives who escaped Salt-Tooth Camp left a bone dagger and a flask of Theilul at the first Hist that they came to. |
| D3 | blackwood | on the tower beside the Imperial ruin near Gul-Tej, by an Argonian ske | story, body, skeleton | Smuggler's Light-Finger Chain; Smuggler's Scrawl | Above the old Imperial ruin by Gul-Tej a smuggler sat by a broken boat waiting for another, and she is still waiting. |
| D1 | cape-percar | an islet in the Banujha waters east of Jal-Resh Post, by a beached boa | wear, wreck, boat | Chef's Hat; Saxhleel Fishing Knife | Under the boat washed up on the islet east of Jal-Resh Post there is a Naga cook's tall hat, and it fits. |
| D1 | cape-percar | a great leaning tree at the water's edge west of Oeneas, bent nearly f | curio, offering, cairn | Fish Token x9; Silver Ingot | Under the leaning tree west of Oeneas a lantern-maker of long ago buried the old tokens that she meant to melt for her tin lanterns. |
| D2 | cape-percar | on the butte by Ashfall Cut, by an Argonian skeleton | jewel, body, skeleton | Ash-Proof Necklace | A body on the butte by Ashfall Cut still wears a necklace against fire, which is strange, because the fire got him anyway. |
| D2 | cape-percar | on top of the butte inland of Acra-Tiin, at a cold camp with a tent an | jewel, camp, camp | Shoal-Diver's Necklace; Fried Fat Sleeper | From the butte inland of Acra-Tiin the fishers watch for shoals, and an old diving necklace still hangs in their shelter. |
| D2 | cape-percar | on the knoll beside Ninth Shaft, by an Argonian skeleton | clue, body, skeleton | Ninth Shaft's Last Word; Iron Ingot x2 | The Imperial foreman of Ninth Shaft died on the knoll, but first he wrote that he had carried the miners' pay to the knoll above Redbank Quarry. |
| D2 | cape-percar | on the bank behind Xal-Tarek, wedged between boulders | trap, offering, cleft | Scroll of Fireball; Scroll of Flame Cloak | Those fire scrolls in the rocks at Xal-Tarek are bait, because the mine-burners grew a vine trap round them for raiders. |
| D3 | cape-percar | on the knoll beside Old Goldseam, wedged between boulders | material, container, cleft | Gold Ore x3; Gold Ingot; 152 gold, in Panner's Strongbox (Adept lock) | Gold ore from Old Goldseam is still locked in a strongbox between the boulders on the knoll, where a panner hid it before the mine was burned. |
| D3 | cape-percar | on the knoll above Redbank Quarry, wedged between boulders | coin, container, cleft | Ruby; 166 gold, in Ninth Shaft Pay Box (Novice lock) | Ninth Shaft's pay box is hidden in the rocks on the knoll above Redbank Quarry, exactly where its foreman wrote that he left it. |
| D3 | chixathe-mesa | on top of the butte east of Nuxhal, at a cold camp with a tent and a f | material, camp, camp | Crocodile Hide; Masu Scales x2 | Hides dry on a rack in the hunter's hide on top of the butte east of Nuxhal, crocodile and wamasu both. |
| D3 | chixathe-mesa | on the butte by Virtluush, wedged between boulders | jewel, body, cleft | Virtluush Guard's Ring; Flawless Amethyst | When the Sarpa took Virtluush its last guard pushed his ring into a crack on the butte top, and it is still there beside his bones. |
| D3 | chixathe-mesa | on the tower beside Balormaak, in a hollow stump | spell, camp, stump | Spell Tome: Magelight; Spell Tome: Candlelight | Balormaak's lamp-maker was tired of buying oil, so she learned to make light by magic at a bench under the dead tree above the town, and both her books are still there. |
| D3 | chixathe-mesa | on the knoll beside Kalaxo Cut, at a stone cairn | use, camp, cairn | Moonstone Ore x3; Quicksilver Ore x2 | One of the Kalaxo Cut stone-cutters found moonstone and quicksilver in the knoll, built a smelter beside it and told nobody. |
| D3 | chixathe-mesa | on the bank across from Nuxhal, at a cold camp with a tent and a fire  | lesson, camp, camp | Vernaccus and Bourlor; Bog Brew | The smoke-watcher's camp across from Nuxhal has a book on archery in it, and a jug of bog brew. |
| D3 | chixathe-mesa | on the bank across from Reeka-Veesa, in a hollow stump | gear, offering, stump | Road-Warden's Burning Mace; Potion of Plentiful Healing | Should a Reeka-Veesa warden lose his weapon on the road, a burning mace waits for him in a hollow stump on the bank. |
| D4 | chixathe-mesa | on the flat top of the butte by Hanaxi Roost, in a nest of sticks and  | gear, nest, nest | Naga Blade; Naga Spiked Shield | Hanaxi Roost's Sarpa killed a Naga raider and staked his blade and shield on top of the butte by their camp. |
| D4 | chixathe-mesa | on the butte by Ovezza, at a stone cairn | jewel, container, cairn | Improved Bonemold Shield; Ancestor's Healing Ring; 433 gold, in Velothi Ancestor Jar | Grave-robbers emptied every Velothi grave round Ovezza except the jar under the cairn on the butte. |
| D4 | chixathe-mesa | on the butte by Reeka-Veesa, by an Argonian skeleton | gear, body, skeleton | Reel-ka Cuirass; Reel-ka Bracers; Philter of Health | Alone on the butte by Reeka-Veesa a Sedge-Warden fought the Sarpa so the families could get down, and he is still in his Reel-ka armour. |
| D4 | chixathe-mesa | on the butte above Sahlpesh Cave, by an Argonian skeleton | spell, body, skeleton | Spell Tome: Chain Lightning; Storm-Mage's Circlet | Lightning strikes the butte above Sahlpesh Cave in every storm, which is why a mage went up there to study it, and why he died. |
| D4 | chixathe-mesa | on the knoll beside Sahlpesh Cave, at a stone cairn | soul, offering, cairn | Greater Soul Gem; Grand Soul Gem | Below the Sarpa roost a shaman set two soul gems on the knoll, one full already and one waiting for a soul. |
| D4 | chixathe-mesa | on the tower beside Fort Chalkmoth, at a shrine of the Nine | blessing, shrine, shrine | Plague-Surgeon's Torc; Gold x512; blessing of Stendarr | Pray at the Legion shrine of Stendarr on the tower above Fort Chalkmoth and you will see the sick left their coins there, and a surgeon his torc. |
| D4 | chixathe-mesa | on the knoll by the chalk pit near Fort Chalkmoth, wedged between boul | gear, container, cleft | Chalk-Smith's Ebony Dagger; Cherim's Heart, in Smith's Strongbox (Expert lock) | Fort Chalkmoth's smith made one ebony dagger in his life and hid it in a strongbox between the boulders on the knoll above the chalk pit. |
| D4 | chixathe-mesa | on the bank by the Sarpa camp near Sahlpesh Cave, inside leviathan bon | gear, nest, bones | Masu Skin Ebony Cuirass | Inside the leviathan ribs on the bank by the Sarpa camp lies the Masu-skin ebony cuirass of the hunter who sheltered there. |
| D1 | hatandros-bight | the ford where the road crosses the river east of Hirecan, wedged betw | lesson, container, cleft | Racial Phylogeny, in Reader's Satchel | A satchel lies high in the rocks above the ford east of Hirecan, and the book in it is still dry. |
| D2 | hatandros-bight | on the tower beside Kornakim, by an Argonian skeleton | story, body, skeleton | Headland Watch Dagger; Last Watch on the Headland; Torch | Behind Kornakim a watchman's bones lie on the tower, and in his last words he wrote of a ship with black sails. |
| D2 | hatandros-bight | on the bank behind Ysan, at a stone cairn | curio, offering, cairn | Turtle Xeech'ki; Bone Flute | Under the little cairn on the bank at Ysan there is a carved turtle and a bone flute that somebody meant for a hatchling. |
| D1 | kotherra-mangroves | the highest ground of the Kotherra mangroves, a bare top west of Nacyd | rest, camp, rack | Hist Sap Shiner, in Lookout's Dry Jar | The people who built the lookout on the bare hilltop west of Nacydes are long gone. Its bed is sound, and whatever you put in its jar stays there for good. |
| D5 | murkwood | the point of land where two arms of the river braid meet, north of Jul | soul, body, skeleton | Kajin-Jat Crystal; Grand Soul Gem; Seeker's Last Reading | Where the two river arms meet north of Julo, a scholar from Stormhold sat down with a crystal and a full soul gem to find Murkwood, and found it. |
| D5 | murkwood | the greatest cypress of the marsh, between Helstrom and Tseli-Oon, the | gear, offering, roots | Blade the Tree-Minders Hid; Black Soul Gem | Helstrom's tree-minders hid a blade that drinks souls in the roots of the great cypress on the way to Tseli-Oon, so that nobody would carry it again. |
| D5 | murkwood | a stream's drop over a bank north of Julo, loud enough to cover a voic | spell, camp, cleft | Spell Tome: Conjure Spectral Wamasu; Circlet of the Loud Water; Saxhleel Tribal Robes of Magicka | By the falls north of Julo a conjurer learned to call up a ghost wamasu, and her book is still on the shelf that she wedged into the rocks. |
| D5 | murkwood | the highest ground in the heart of Murkwood, a rise north of Vesh-Anee | lesson, camp, camp | The Lunar Lorkhan; Before the Ages of Man; Sky-Reader's Circlet | North of Vesh-Aneel is the one rise in the heart of Murkwood that stands above the trees. A sky-reader camped up there, and his books and circlet are still in his camp. |
| D5 | murkwood | a lone great Hist standing apart in the marsh south-east of Ixu-Maan,  | provisions, hist, roots | Hist Sap x3; Sap-Blood Elixir | Go to the lone Hist south-east of Ixu-Maan and look in its roots, where its sap pools and a lump of the sap-blood that the egg-tenders prize has set. |
| D5 | murkwood | an islet where the river arms spread into the delta south-east of Gaxu | curio, container, statue | Vakka Stone; Nisswo Coin x30; Flawless Emerald; 845 gold, in Egg-Tenders' Strongbox (Master lock) | When the egg-tenders fled Gaxu-Reet they rowed their station's vakka stone to an islet in the delta and locked it in a box by the old statue. |
| D5 | murkwood | an islet in the water south of Hokal-Ush, where nobody sets foot for f | material, camp, rack | Jimasu Venom x2; Deathbell x5; Nightshade x5; De Rerum Dirennis | Nobody goes near Hokal-Ush for fear of the medusas, which is exactly why a poisoner dries her deathbell and Jimasu venom on the islet south of it. |
| D5 | murkwood | an islet in the black water north-west of Orestheia, with water on eve | gear, wreck, boat | Last Knight of Orestheia's Blade; Silver Necklace | North-west of Orestheia a Kothringi knight's boat ran aground on an islet, and the finest blade of the knights lies in it still. |
| D3 | nha-enasa | on the tower beside Nine Reeds Waystation, at a stone cairn | curio, offering, cairn | The Blackwater War Volume I; The Blackwater War Volume II; The Blackwater War Volume III; The Blackwater War Volume IV | Every volume of The Blackwater War is stacked on the cairn above Nine Reeds Waystation, all four of them. |
| D3 | nha-enasa | on the tower west of Mnemosa, at a stone cairn | clue, offering, cairn | Chime-Song for Two Sisters; Silver Ring; Saxhleel Amulet | Under a Kothringi cairn west of Mnemosa there is a chime-song that tells you where the dead woman's sister is buried. |
| D3 | nha-enasa | on the tower beside Dorianth, inside leviathan bones | material, nest, bones | Swamp Leviathan Hide x2; Swamp Beast Claws x2 | The leviathan skeleton on the tower beside Dorianth still has hide and claws a tanner would pay well for. |
| D3 | nha-enasa | on the tower east of Mnemosa, wedged between boulders | jewel, container, cleft | Silver-Skin Ward Ring; 141 gold, in Younger Sister's Jar | East of Mnemosa is the sealed jar the chime-song speaks of, with a ring against magic inside. |
| D1 | nushara-bayou | a giant mangrove, the largest tree of the bayou, south-east of Truowa, | provisions, offering, roots | Kotu Gava Nectar; Saltrice Flatbreads x2 | Truowa's people leave nectar and flatbread in the roots of the giant mangrove for whoever walks out that far, and they say it is bad luck not to eat it. |
| D3 | nushara-bayou | on the tower beside Fort Swiftmoth, wedged between boulders | curio, offering, cleft | Spriggan Xeech'ki; Jeel-Sa | Aroxhu children who stay at Fort Swiftmoth play on the tower above it, and they leave toys in the rocks for the next ones. |
| D3 | nushara-bayou | on the tower near Xi-Inou, at a cold camp with a tent and a fire ring | curio, camp, camp | Carved Amber Atronach; Elixir of Waterbreathing; Orange Tunic | Above Xi-Inou a Three Waters raftsman camps on the tower with an amber carving he will not let the harbour boatmen see. |
| D3 | okuwun-rahei | on the bank by Seth-Alaxh Roost, in a nest of sticks and bones | jewel, nest, nest | Amber Ring; Flawless Garnet | Whatever shines goes into the Sarpa nest on the bank by Seth-Alaxh Roost, so you will find an amber ring there. |
| D3 | okuwun-rahei | on the tower beside Anvadas, at a mossy Argonian wayshrine | curio, offering, wayshrine | Ghost Token; Tee-Lel; Fried Ayotlchin | The Clay-Mound People leave offerings at the old wayshrine on the tower above Anvadas, so its ghosts stay down in the ruin. |
| D3 | okuwun-rahei | on the tower beside Sethiral, in a hollow stump | jewel, offering, stump | Drowned Hall Ring; Potion of Vigorous Magicka | Somebody dived into Sethiral's flooded lower halls for a ring and left it in a hollow stump above the ruin. |
| D1 | tulmek-washes | an islet in the great southern water off Orji-Hael's landing, where th | harvest, plant, plant | DLC2PearlOysterLarge01 x4 | Wade out to the islet off Orji-Hael's landing and you can open oysters there for pearls. |
| D1 | valley-of-storms | a great tig tree by the road in the Valley of Storms, east of the Naga | spell, offering, wayshrine | Spell Tome: Oakflesh | Travellers rest under the great tree by the road in the Valley of Storms, and one left a spell book on the old wayshrine for the next. |
| D2 | valley-of-storms | on the tower beside Fort Willowmoth, at a shrine of the Nine | blessing, shrine, shrine | Garnet; Gold x47; blessing of Zenithar | The soldiers of Fort Willowmoth prayed to Zenithar on the tower above the fort when their pay was late, and his shrine will still bless you. |
| D2 | valley-of-storms | on the bank north of Stormhold beside the proving ground's hut, by an  | story, body, skeleton | Improved Emperor's Guide to Black Marsh I; Traveller's Thirsting Sabre | North of Stormhold lie the bones of a traveller who trusted a guidebook to the marsh. |
| D2 | valley-of-storms | on the bank across from Sedge-Kal Camp, in a hollow stump | use, camp, stump | Swamp Stalker Hide; Milk of Snail; Leather | The reed-cutters of Sedge-Kal Camp tan hides on a rack beside a hollow stump on the bank, and they left a stalker hide on it you could work into leather. |
| D3 | valley-of-storms | on the tower beside Calvian Waystation, by an Argonian skeleton | jewel, body, skeleton | Courier's Light-Step Chain; Scroll of Invisibility; Imperial Light Boots | A Legion courier who ran from Calvian Waystation got as far as the tower and no further, his boots still on him. |
| D3 | valley-of-storms | on the knoll above Tenmal Pits, wedged between boulders | soul, offering, cleft | Greater Soul Gem; Amethyst | Instead of selling the best Stormhold crystal that he dug, a Tenmal digger pushed it into a crack in the rocks on the knoll. |
| D3 | valley-of-storms | on the bank behind Sedgeweir, in a hollow stump | harvest, camp, stump | Fanik Goc Bark x3; Snail Mucus x2; An-Xileel Horticulturist's Note | The weir-wardens chased an An-Xileel plant-gatherer off the bank behind Sedgeweir, and her bark and snail mucus are still on the stump where she worked. |
| D3 | valley-of-storms | on the bank by Karsh-Naal Camp, wedged between boulders | coin, container, cleft | Corrupted Amber; 187 gold, in Uncounted Sap Jar | Hesseth counts every sap jar at Karsh-Naal Camp, but she never counted the one a runner hid in the rocks on the bank above the camp. |

## Where to stand, for the owner's check

Each line: the nearest place, the direction and distance from it, what the landmark looks like, then the console lines that put you beside it (`cow` to the cell, then `player.setpos` to the find).

### althii-archipelago

- D3, gear: 150 m north-east of Fort Sallowmoth, on the tower beside Fort Sallowmoth, at a stone cairn. `cow ArgoniaBlackMarsh 21 -49` then `player.setpos x 89681`, `player.setpos y -200533`, `player.setpos z 1779`.

### arnesian-jungle

- D2, story: 380 m north-east of Tselan, on top of the tall jungle tower west of Tselan, by an Argonian skeleton. `cow ArgoniaBlackMarsh 25 43` then `player.setpos x 103584`, `player.setpos y 178026`, `player.setpos z 3557`.
- D2, gear: 400 m north-west of Xuvagol, on top of the tower a short walk east of Xuvagol, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh 11 44` then `player.setpos x 46430`, `player.setpos y 182191`, `player.setpos z 3181`.
- D2, clue: 570 m north-west of Kharraluhl, on the high tower north-east of Kharraluhl, at a stone cairn. `cow ArgoniaBlackMarsh 38 51` then `player.setpos x 156185`, `player.setpos y 211356`, `player.setpos z 3360`.
- D2, harvest: 210 m north of Xuvagol, on the bank across from Xuvagol, where the plants grow on its slope, where the plants grow on its slope, where the plants grow on its slope, where the plants grow on its slope, where the plants grow on its slope, where the plants grow on its slope. `cow ArgoniaBlackMarsh 16 44` then `player.setpos x 69012`, `player.setpos y 181571`, `player.setpos z 1506`.
- D3, gear: 170 m west of Kharraluhl, on the tower beside Kharraluhl, at an old altar among rocks. `cow ArgoniaBlackMarsh 40 42` then `player.setpos x 164768`, `player.setpos y 174634`, `player.setpos z 2481`.
- D3, coin: 300 m west of Kharraluhl, on the bank behind the logging camp near Kharraluhl, in a hollow stump. `cow ArgoniaBlackMarsh 38 44` then `player.setpos x 156704`, `player.setpos y 183015`, `player.setpos z 1398`.
- D3, rest: 140 m north-west of Thornway Watch, on the bank across the track from Thornway Watch, wedged between boulders. `cow ArgoniaBlackMarsh 37 40` then `player.setpos x 153340`, `player.setpos y 166627`, `player.setpos z 1928`.
- D4, story: 180 m west of Ovezza, on the tower beside Ovezza, by an Argonian skeleton. `cow ArgoniaBlackMarsh 37 33` then `player.setpos x 154176`, `player.setpos y 137615`, `player.setpos z 2410`.

### barsaebica

- D2, harvest: 270 m west of Vel-Sapha Stand, on top of the tower beside the Ayleid ruin west of Vel-Sapha Stand, where the plants grow on its slope, where the plants grow on its slope, where the plants grow on its slope, where the plants grow on its slope, where the plants grow on its slope, where the plants grow on its slope. `cow ArgoniaBlackMarsh -44 30` then `player.setpos x -177954`, `player.setpos y 124306`, `player.setpos z 3008`.
- D2, use: 210 m north of Reed-Sill Weir, on the bank behind Reed-Sill Weir, at a drying rack by a fire ring. `cow ArgoniaBlackMarsh -30 44` then `player.setpos x -120380`, `player.setpos y 182012`, `player.setpos z 1316`.
- D2, curio: 210 m north-west of Vel-Sapha Stand, on the bank behind Vel-Sapha Stand, in a nest of sticks and bones. `cow ArgoniaBlackMarsh -43 32` then `player.setpos x -173056`, `player.setpos y 134300`, `player.setpos z 1497`.
- D3, gear: 230 m north-west of Calvian Waystation, on top of the tall tower south-west of Jal-Veesa, at an old altar among rocks. `cow ArgoniaBlackMarsh -24 47` then `player.setpos x -95831`, `player.setpos y 195284`, `player.setpos z 3170`.

### blackwood

- D1, gear: 180 m west of Salt-Tooth Camp, a lone Hist in the marsh west of Salt-Tooth Camp, among great roots. `cow ArgoniaBlackMarsh -25 7` then `player.setpos x -99650`, `player.setpos y 30933`, `player.setpos z 723`.
- D3, story: 220 m north-east of Nahk-Zeel Station, on the tower beside the Imperial ruin near Gul-Tej, by an Argonian skeleton. `cow ArgoniaBlackMarsh -45 15` then `player.setpos x -181542`, `player.setpos y 63225`, `player.setpos z 2217`.

### cape-percar

- D1, wear: 280 m east of Jal-Resh Post, an islet in the Banujha waters east of Jal-Resh Post, by a beached boat. `cow ArgoniaBlackMarsh -28 -26` then `player.setpos x -114608`, `player.setpos y -102712`, `player.setpos z 227`.
- D1, curio: 140 m west of Oeneas, a great leaning tree at the water's edge west of Oeneas, bent nearly flat, at a stone cairn. `cow ArgoniaBlackMarsh -28 -17` then `player.setpos x -114260`, `player.setpos y -67235`, `player.setpos z 405`.
- D2, jewel: 290 m south of Reek-Anu, on the butte by Ashfall Cut, by an Argonian skeleton. `cow ArgoniaBlackMarsh -51 -34` then `player.setpos x -205934`, `player.setpos y -137516`, `player.setpos z 4294`.
- D2, jewel: 270 m west of Ninth Shaft, on top of the butte inland of Acra-Tiin, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh -47 -56` then `player.setpos x -189805`, `player.setpos y -229165`, `player.setpos z 3172`.
- D2, clue: 160 m north of Ninth Shaft, on the knoll beside Ninth Shaft, by an Argonian skeleton. `cow ArgoniaBlackMarsh -41 -55` then `player.setpos x -167492`, `player.setpos y -221399`, `player.setpos z 1382`.
- D2, trap: 150 m north-east of Xal-Tarek, on the bank behind Xal-Tarek, wedged between boulders. `cow ArgoniaBlackMarsh -35 -56` then `player.setpos x -143122`, `player.setpos y -225330`, `player.setpos z 1408`.
- D3, material: 160 m south of Old Goldseam, on the knoll beside Old Goldseam, wedged between boulders. `cow ArgoniaBlackMarsh -32 -50` then `player.setpos x -127468`, `player.setpos y -201161`, `player.setpos z 694`.
- D3, coin: 220 m east of Redbank Quarry, on the knoll above Redbank Quarry, wedged between boulders. `cow ArgoniaBlackMarsh -40 -53` then `player.setpos x -161518`, `player.setpos y -213340`, `player.setpos z 3072`.

### chixathe-mesa

- D3, material: 390 m south-east of Nuxhal, on top of the butte east of Nuxhal, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh 11 34` then `player.setpos x 45812`, `player.setpos y 140377`, `player.setpos z 2614`.
- D3, jewel: 260 m north-east of Joxhi, on the butte by Virtluush, wedged between boulders. `cow ArgoniaBlackMarsh 44 19` then `player.setpos x 183613`, `player.setpos y 80769`, `player.setpos z 2247`.
- D3, spell: 150 m south-east of Balormaak, on the tower beside Balormaak, in a hollow stump. `cow ArgoniaBlackMarsh 47 22` then `player.setpos x 196036`, `player.setpos y 91410`, `player.setpos z 2124`.
- D3, use: 150 m north-east of Kalaxo Cut, on the knoll beside Kalaxo Cut, at a stone cairn. `cow ArgoniaBlackMarsh 45 32` then `player.setpos x 184718`, `player.setpos y 133750`, `player.setpos z 1240`.
- D3, lesson: 220 m north-east of Nuxhal, on the bank across from Nuxhal, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh 8 38` then `player.setpos x 34059`, `player.setpos y 159138`, `player.setpos z 1558`.
- D3, gear: 210 m north-east of Reeka-Veesa, on the bank across from Reeka-Veesa, in a hollow stump. `cow ArgoniaBlackMarsh 9 30` then `player.setpos x 38697`, `player.setpos y 126463`, `player.setpos z 4710`.
- D4, gear: 220 m south-east of Hanaxi Roost, on the flat top of the butte by Hanaxi Roost, in a nest of sticks and bones. `cow ArgoniaBlackMarsh 19 23` then `player.setpos x 80065`, `player.setpos y 95624`, `player.setpos z 2027`.
- D4, jewel: 280 m east of Kaochalit, on the butte by Ovezza, at a stone cairn. `cow ArgoniaBlackMarsh 37 30` then `player.setpos x 154512`, `player.setpos y 124065`, `player.setpos z 2462`.
- D4, gear: 250 m west of Reeka-Veesa, on the butte by Reeka-Veesa, by an Argonian skeleton. `cow ArgoniaBlackMarsh 2 29` then `player.setpos x 10317`, `player.setpos y 120670`, `player.setpos z 1861`.
- D4, spell: 260 m west of Sahlpesh Cave, on the butte above Sahlpesh Cave, by an Argonian skeleton. `cow ArgoniaBlackMarsh 11 26` then `player.setpos x 47013`, `player.setpos y 108847`, `player.setpos z 1373`.
- D4, soul: 160 m south-west of Sahlpesh Cave, on the knoll beside Sahlpesh Cave, at a stone cairn. `cow ArgoniaBlackMarsh 14 22` then `player.setpos x 58557`, `player.setpos y 92746`, `player.setpos z 1079`.
- D4, blessing: 180 m south-west of Fort Chalkmoth, on the tower beside Fort Chalkmoth, at a shrine of the Nine. `cow ArgoniaBlackMarsh 26 22` then `player.setpos x 109865`, `player.setpos y 93480`, `player.setpos z 2710`.
- D4, gear: 230 m east of Xanuc Diggings, on the knoll by the chalk pit near Fort Chalkmoth, wedged between boulders. `cow ArgoniaBlackMarsh 28 28` then `player.setpos x 117343`, `player.setpos y 117717`, `player.setpos z 698`.
- D4, gear: 250 m south of Sahlpesh Cave, on the bank by the Sarpa camp near Sahlpesh Cave, inside leviathan bones. `cow ArgoniaBlackMarsh 16 20` then `player.setpos x 67841`, `player.setpos y 85732`, `player.setpos z 1203`.

### hatandros-bight

- D1, lesson: 210 m east of Hirecan, the ford where the road crosses the river east of Hirecan, wedged between boulders. `cow ArgoniaBlackMarsh 24 18` then `player.setpos x 98968`, `player.setpos y 76723`, `player.setpos z 240`.
- D2, story: 220 m south of Wreck of the Brindle Gull, on the tower beside Kornakim, by an Argonian skeleton. `cow ArgoniaBlackMarsh 59 25` then `player.setpos x 243066`, `player.setpos y 105411`, `player.setpos z 2349`.
- D2, curio: 270 m south-west of Ysan, on the bank behind Ysan, at a stone cairn. `cow ArgoniaBlackMarsh 51 29` then `player.setpos x 212521`, `player.setpos y 119775`, `player.setpos z 1198`.

### kotherra-mangroves

- D1, rest: 200 m west of Nacydes, the highest ground of the Kotherra mangroves, a bare top west of Nacydes, at a drying rack by a fire ring. `cow ArgoniaBlackMarsh -27 -4` then `player.setpos x -106652`, `player.setpos y -14939`, `player.setpos z 3846`.

### murkwood

- D5, soul: 180 m north of Julo, the point of land where two arms of the river braid meet, north of Julo, by an Argonian skeleton. `cow ArgoniaBlackMarsh 2 4` then `player.setpos x 9810`, `player.setpos y 17178`, `player.setpos z 304`.
- D5, gear: 290 m south-west of Tseli-Oon, the greatest cypress of the marsh, between Helstrom and Tseli-Oon, the tallest tree for a day round, among great roots. `cow ArgoniaBlackMarsh -7 12` then `player.setpos x -28363`, `player.setpos y 51846`, `player.setpos z 416`.
- D5, spell: 350 m north of Julo, a stream's drop over a bank north of Julo, loud enough to cover a voice, wedged between boulders. `cow ArgoniaBlackMarsh 2 7` then `player.setpos x 9011`, `player.setpos y 29043`, `player.setpos z 462`.
- D5, lesson: 220 m north of Vesh-Aneel, the highest ground in the heart of Murkwood, a rise north of Vesh-Aneel that stands above the canopy, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh -13 4` then `player.setpos x -52813`, `player.setpos y 19589`, `player.setpos z 534`.
- D5, provisions: 140 m south-east of Ixu-Maan, a lone great Hist standing apart in the marsh south-east of Ixu-Maan, among great roots. `cow ArgoniaBlackMarsh -9 7` then `player.setpos x -35254`, `player.setpos y 31412`, `player.setpos z 363`.
- D5, curio: 120 m south-east of Gaxu-Reet, an islet where the river arms spread into the delta south-east of Gaxu-Reet, at the foot of a mossy bronze statue. `cow ArgoniaBlackMarsh -4 2` then `player.setpos x -15585`, `player.setpos y 11974`, `player.setpos z 224`.
- D5, material: 230 m south of Hokal-Ush, an islet in the water south of Hokal-Ush, where nobody sets foot for fear of the medusas, at a drying rack by a fire ring. `cow ArgoniaBlackMarsh 5 8` then `player.setpos x 23713`, `player.setpos y 36616`, `player.setpos z 266`.
- D5, gear: 190 m east of Vesh-Aneel, an islet in the black water north-west of Orestheia, with water on every side, by a beached boat. `cow ArgoniaBlackMarsh -10 1` then `player.setpos x -40255`, `player.setpos y 5425`, `player.setpos z 207`.

### nha-enasa

- D3, curio: 190 m north-east of Nine Reeds Waystation, on the tower beside Nine Reeds Waystation, at a stone cairn. `cow ArgoniaBlackMarsh -42 4` then `player.setpos x -171983`, `player.setpos y 20418`, `player.setpos z 1038`.
- D3, clue: 300 m south-east of Mnemosa, on the tower west of Mnemosa, at a stone cairn. `cow ArgoniaBlackMarsh -47 -5` then `player.setpos x -189753`, `player.setpos y -20451`, `player.setpos z 2266`.
- D3, material: 230 m south-west of Dorianth, on the tower beside Dorianth, inside leviathan bones. `cow ArgoniaBlackMarsh -49 7` then `player.setpos x -197358`, `player.setpos y 29668`, `player.setpos z 2368`.
- D3, jewel: 180 m south of Mnemosa, on the tower east of Mnemosa, wedged between boulders. `cow ArgoniaBlackMarsh -50 -5` then `player.setpos x -202229`, `player.setpos y -16629`, `player.setpos z 2332`.

### nushara-bayou

- D1, provisions: 380 m west of Siluo, a giant mangrove, the largest tree of the bayou, south-east of Truowa, among great roots. `cow ArgoniaBlackMarsh 22 -18` then `player.setpos x 93003`, `player.setpos y -69983`, `player.setpos z 374`.
- D3, curio: 170 m north-east of Fort Swiftmoth, on the tower beside Fort Swiftmoth, wedged between boulders. `cow ArgoniaBlackMarsh 34 -19` then `player.setpos x 141187`, `player.setpos y -75548`, `player.setpos z 2297`.
- D3, curio: 220 m west of Xi-Inou, on the tower near Xi-Inou, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh 36 -32` then `player.setpos x 151467`, `player.setpos y -127610`, `player.setpos z 2396`.

### okuwun-rahei

- D3, jewel: 200 m south of Seth-Alaxh Roost, on the bank by Seth-Alaxh Roost, in a nest of sticks and bones. `cow ArgoniaBlackMarsh 31 5` then `player.setpos x 130120`, `player.setpos y 21331`, `player.setpos z 1219`.
- D3, curio: 210 m west of Xibcan, on the tower beside Anvadas, at a mossy Argonian wayshrine. `cow ArgoniaBlackMarsh 37 -4` then `player.setpos x 153056`, `player.setpos y -15305`, `player.setpos z 2323`.
- D3, jewel: 310 m west of Sethiral, on the tower beside Sethiral, in a hollow stump. `cow ArgoniaBlackMarsh 44 3` then `player.setpos x 180255`, `player.setpos y 15474`, `player.setpos z 2367`.

### tulmek-washes

- D1, harvest: 100 m north of Orji-Hael, an islet in the great southern water off Orji-Hael's landing, where the plants grow on its slope. `cow ArgoniaBlackMarsh -3 -24` then `player.setpos x -10965`, `player.setpos y -94929`, `player.setpos z 213`.

### valley-of-storms

- D1, spell: 340 m east of Dry-Fang Camp, a great tig tree by the road in the Valley of Storms, east of the Naga's Dry-Fang Camp, at a mossy Argonian wayshrine. `cow ArgoniaBlackMarsh -5 23` then `player.setpos x -19253`, `player.setpos y 96870`, `player.setpos z 319`.
- D2, blessing: 230 m north-east of Fort Willowmoth, on the tower beside Fort Willowmoth, at a shrine of the Nine. `cow ArgoniaBlackMarsh -4 45` then `player.setpos x -15558`, `player.setpos y 186416`, `player.setpos z 2809`.
- D2, story: 270 m south-east of Proving Ground, on the bank north of Stormhold beside the proving ground's hut, by an Argonian skeleton. `cow ArgoniaBlackMarsh -3 48` then `player.setpos x -10700`, `player.setpos y 198760`, `player.setpos z 1651`.
- D2, use: 270 m north of Sedge-Kal Camp, on the bank across from Sedge-Kal Camp, in a hollow stump. `cow ArgoniaBlackMarsh -13 52` then `player.setpos x -51092`, `player.setpos y 213899`, `player.setpos z 1027`.
- D3, jewel: 240 m north of Calvian Waystation, on the tower beside Calvian Waystation, by an Argonian skeleton. `cow ArgoniaBlackMarsh -20 48` then `player.setpos x -80786`, `player.setpos y 198570`, `player.setpos z 2565`.
- D3, soul: 140 m north-east of Tenmal Pits, on the knoll above Tenmal Pits, wedged between boulders. `cow ArgoniaBlackMarsh 5 40` then `player.setpos x 21305`, `player.setpos y 164421`, `player.setpos z 2022`.
- D3, harvest: 210 m north-east of Sedgeweir, on the bank behind Sedgeweir, in a hollow stump. `cow ArgoniaBlackMarsh -3 34` then `player.setpos x -10046`, `player.setpos y 142437`, `player.setpos z 1418`.
- D3, coin: 140 m north-east of Karsh-Naal Camp, on the bank by Karsh-Naal Camp, wedged between boulders. `cow ArgoniaBlackMarsh -10 32` then `player.setpos x -37701`, `player.setpos y 135052`, `player.setpos z 2183`.
