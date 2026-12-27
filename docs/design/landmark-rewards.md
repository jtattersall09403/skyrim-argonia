# Rewards at the marsh's landmarks

Every landmark the relief made interesting, with no place on it or attached to it, holds a hand-made reward that is
slightly hidden. Its worth is set by its cell's danger band and its kind by the region, the people near it and the
ground. The owner's words (#128 item 65 and chat, 2026-12-18): "give them all an interesting reward ... a wide variety
of genuinely useful hand-authored rewards, with their value linked to the danger of the cell they're in, and their
type/vibe derived from the region and cell's identity, culture and local geography ... Make them slightly
hidden/tucked away"; "NO REPEATS. Including the repeating shape"; "I'm fine with chests and containers being the
majority as long as there is still variety. And it is crucial that every reward is actually genuinely useful to the
player, and that my previous rulings about rewards all hold". He checks them himself in the game, so no walker card
is made.

## Which landmarks

- Every form of `newworld/sources/relief/forms.jsonl` (towers, buttes, banks, knolls) that stands in a province
  cell and whose ground is at least 40 m clear of every place's footprint: 52 finds.
- In the bands the relief left bare (no relief form stands in a D1 or D5 cell), a landmark is also a natural thing a
  traveller would notice and talk about, at least 40 m clear of every footprint: an islet, a river confluence, a
  falls, a lone great Hist, the greatest tree of a district, the highest ground of a district, or a ford. Each is a
  row with its own `spot` (x, y, radius in metres, what it is, why it stands out), read by `caches.landmarks()`; the
  stage refuses a spot find within 40 m of a footprint. Eight D1 and eight D5 finds stand at such spots.
- D5 finds are in Murkwood, where `docs/design/d5-places.md` puts Orestheia, Kyrenos and the lethal places. None
  repeats or contradicts what those places give.

## What counts as a reward

A reward is something that leaves the player better off for having found it, measured on the fixed scale
(`newworld/sources/stock/scale.json`):

- gear the player would wear or wield at that band: the band's tier of material (the scale's `power_weapon` and
  `power_armour`) or an enchanted piece;
- consumables: potions, poisons, scrolls, filled soul gems;
- gold and valuables (gems, jewellery, carvings a trader buys) within the tier's gold range and value cap;
- spell tomes and skill books (a skill book is a skill level, useful at any band);
- crafting materials in an amount worth smelting or tanning;
- a key or note whose row names, in `opens`, another find that is itself a reward.

A find's worth is the value of its goods plus its gold. It must reach its band's floor: 50 gold on the common tier (the
scale's `split.value_min`, a thing of real value) and above that the most the tier below may hold (`value_max`), so
D1 50, D2 80, D3 250, D4 700, D5 1600. A find that falls short passes only by a skill book or by what it opens.

A bed, a cooking pot, a forge, a tanning rack, a plant patch, a shrine's blessing, a vine trap, a skeleton or a camp
counts for nothing on its own. Each may stand at a find as how it is hidden or told, beside a reward that passes. A
herb patch is a reward only if the herbs are very rare and powerful. `python -m tools.newworld.caches variety` fails a
find under its floor (`useful_faults`), and the stage's `check` runs the same test.

## How Bethesda hides an unmarked reward (measured)

Skyrim.esm, Tamriel, references more than 1500 units from any map marker or door: 87 skill books, 1 spell tome,
13 notes of no value and 47 other books; 662 containers holding only levelled lists and 32 holding a unique item;
3 loose keys, each opening something far off; 115 loose ingredients and 149 nirnroots; 82 containers or books
within 3 m of a body; shrines, beds, cooking pots and forges used where they stand. Ours are fixed, never levelled
(decision 0035), so each is written by hand.

## The rules each find follows

- No repeats: no good, unique's source, plant, shrine, container name, gold amount, story idea, opening of a tell,
  set of kinds given, or staging (stage, container and props together) appears in two finds; no one staging is used
  for more than a quarter of the finds; gold is in no more than half. Chests and containers may be most of the finds.
- A container is one of the marsh's that never respawn (CONT DATA flag 0x02 clear, measured in King of the
  Murkmire.esp): the Murkmire strongbox, the Ayleid loot jar and the amber satchel. Its chest, basket and alchemy
  satchel respawn and are not used, so a fixed reward can never be farmed.
- Worth within the band's tier (its `value_max` for goods, its gold range for coin, counting a unique at its own
  value) and at or over the band's floor. A lock only where the story gives one, never harder than the tier's.
- A reward is an ordinary item unless the story needs a named one (owner-bar); a named find is a renamed copy of an
  existing record, made only where it is better than the band's ordinary gear. Nothing Nordic.
- Ties to real people and places are checked against `newworld/story/data/db/person.jsonl` and `place.jsonl`;
  no new named person is made.
- The spot: the landmark's flank, or its top for a lookout or a nest, on the side away from its nearest place,
  seated as Skyrim's are; the staging's boulders and shrubs are the cell's own. A spot find is not dressed.
- A row's references depend on that row alone: changing one find re-lays only that find's references (each form id
  is probed from its own key), and the change reaches the world file by the caches, esm, border and readback stages.

## The variety table

Rows by `reward` (how the find is told), staging, kind and region, by band; the last line counts what is actually
given.

| | D1 | D2 | D3 | D4 | D5 | all |
|---|---|---|---|---|---|---|
| reward: blessing |  | 1 |  | 1 |  | 2 |
| reward: clue |  | 2 | 1 |  |  | 3 |
| reward: coin | 2 | 1 | 4 |  |  | 7 |
| reward: curio |  | 2 | 2 |  | 1 | 5 |
| reward: gear | 2 | 2 | 6 | 4 | 2 | 16 |
| reward: jewel |  | 2 | 5 | 1 |  | 8 |
| reward: lesson | 1 |  | 1 |  | 1 | 3 |
| reward: material |  |  | 4 |  | 1 | 5 |
| reward: provisions | 2 |  | 1 |  | 1 | 4 |
| reward: soul |  |  | 1 | 1 | 1 | 3 |
| reward: spell | 1 | 1 | 1 | 1 | 1 | 5 |
| reward: story |  | 3 | 1 | 1 |  | 5 |
| reward: trap |  | 1 |  |  |  | 1 |
| reward: use |  | 1 |  |  |  | 1 |
| stage: altar |  | 1 | 2 |  |  | 3 |
| stage: boat | 1 |  |  |  | 1 | 2 |
| stage: bones |  |  | 1 | 1 |  | 2 |
| stage: cairn | 1 | 2 | 4 | 2 |  | 9 |
| stage: camp |  | 2 | 3 |  | 1 | 6 |
| stage: cleft | 2 | 2 | 8 | 1 | 1 | 14 |
| stage: nest |  | 1 | 1 | 1 |  | 3 |
| stage: rack | 1 | 1 |  |  | 1 | 3 |
| stage: roots | 2 |  |  |  | 2 | 4 |
| stage: shrine |  | 1 |  | 1 |  | 2 |
| stage: skeleton |  | 5 | 2 | 3 | 1 | 11 |
| stage: statue |  |  |  |  | 1 | 1 |
| stage: stump |  | 1 | 5 |  |  | 6 |
| stage: wayshrine | 1 |  | 1 |  |  | 2 |
| kind: body |  | 5 | 3 | 3 | 1 | 12 |
| kind: camp | 1 | 3 | 4 |  | 3 | 11 |
| kind: container | 4 | 2 | 10 | 2 | 1 | 19 |
| kind: hist | 1 |  |  |  | 1 | 2 |
| kind: nest |  | 1 | 2 | 2 |  | 5 |
| kind: offering | 2 | 4 | 8 | 1 | 1 | 16 |
| kind: shrine |  | 1 |  | 1 |  | 2 |
| kind: wreck |  |  |  |  | 1 | 1 |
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

Kinds of thing given, by finds that give one: weapon 15, jewellery 15, coin 14, armour 12, potion 11, curio 10, note 8, soul-gem 8, spell-tome 7, food 7, skill-book 5, ore 5, gem 5, scroll 3, poison 2, hide 2, book 2, ingredient 2, ammo 1, blessing:ShrineofStendarr 1, blessing:ShrineOfZenithar 1, clothing 1, light 1

## The finds

| band | region | landmark | reward, staging | the find | worth / floor | what a player would tell a friend |
|---|---|---|---|---|---|---|
| D3 | althii-archipelago | on the tower beside Fort Halfwall, at a stone cairn | coin, cairn | ArmorSteelPlateHelmet; ArmorSteelPlateBoots; 240 gold, in Legionary's Strongbox (Adept lock) | 665 / 250 | One Legion soldier at Fort Halfwall did not sail home with the rest, but locked his steel plate and his pay in a strongbox under a cairn. |
| D2 | arnesian-jungle | on top of the tall jungle tower west of Tselan, by an Argonian skeleton | story, skeleton | Guardian-Cutter's Frost Hammer; Unsent Letter to Tselan | 230 / 80 | A carver cut the face into the tower west of Tselan, and his bones are still up there beside the frost hammer that he cut it with. |
| D2 | arnesian-jungle | on top of the tower a short walk east of Snakeskin Hollow, at a cold camp with a tent and a fire ring | gear, camp | Canopy-Watcher's Bow; ElvenArrow x6 | 250 / 80 | Climb the tower east of Snakeskin Hollow if you want a bow, because the hunters leave one in their hide for whoever watches next. |
| D2 | arnesian-jungle | on the high tower north-east of Kharraluhl, at a stone cairn | clue, cairn | SpellTomeFastHealing; Priest's Note Under the Cairn | 94 / 80 | Read the note under the cairn on Kharraluhl's high tower, where the priest left a healing spell and wrote down where the town's watchmen went. |
| D2 | arnesian-jungle | on the bank across from Snakeskin Hollow, wedged between boulders | gear, cleft | DamageHealth02; Paralyze01, in Hunters' Poison Satchel | 235 / 80 | Snakeskin Hollow's hunters store their poisons in a satchel up the bank across the water, well out of the way. |
| D3 | arnesian-jungle | on the tower beside Kharraluhl, at an old altar among rocks | gear, altar | DLC2ArmorBonemoldImprovedHelmet; SoulGemCommonFilled | 285 / 250 | Above Kharraluhl there is an old Velothi altar where the last watchmen laid down their bonemold helmets. |
| D3 | arnesian-jungle | on the bank behind the logging camp near Kharraluhl, in a hollow stump | coin, stump | Boss's Axe of Sparks; 213 gold, in Timber Boss's Strongbox (Apprentice lock) | 543 / 250 | Robbers never found the logging boss's wages because he locked them in a strongbox inside a hollow stump on the bank near Kharraluhl. |
| D3 | arnesian-jungle | on the bank across the track from Thornway Watch, wedged between boulders | gear, cleft | DLC2ArmorChitinLightCuirass; DLC2ArmorChitinLightBoots; FoodWineBottle02, in Watchman's Spare Kit (Apprentice lock) | 297 / 250 | One of the Thornway watchmen has hidden a strongbox in the rocks across the track, with a spare suit of chitin in it. |
| D4 | arnesian-jungle | on the tower beside Ovezza, by an Argonian skeleton | story, skeleton | AnWamasuPlateCuirass; AnWamasuHood; AnWamasuBoots; Scratched Bark; AnWamasuGloves01 | 703 / 700 | Up on the tower by Ovezza a family that ran from the plague are lying in a shelter, and their father's Masu-skin armour is still there. |
| D2 | barsaebica | on top of the tower beside the Ayleid ruin west of Tum-Deek, at an old altar among rocks | spell, altar | SpellTomeStoneflesh; SoulGemLesserFilled | 175 / 80 | The Barsaebic hunters leave a spell book and a full soul gem on the Ayleid altar on top of the tower west of Tum-Deek. |
| D2 | barsaebica | on the bank behind Risen Lotus, at a drying rack by a fire ring | coin, rack | RestoreHealth02; RestoreStamina02; 88 gold, in Smoke-Rack Takings Jar | 205 / 80 | Behind Risen Lotus the fish-smokers drop their takings in a jar by the drying rack, with a healing draught for burns. |
| D2 | barsaebica | on the bank behind Tum-Deek, in a nest of sticks and bones | curio, nest | AmberBee | 250 / 80 | There is a snake's nest on the bank behind Tum-Deek, and in it a carved amber bee the snake must have stolen. |
| D3 | barsaebica | on top of the tall tower south-west of Jal-Veesa, at an old altar among rocks | gear, altar | Barsaebic Ceremonial Blade | 550 / 250 | Azhuuk-Ma will not let anyone from Jal-Veesa touch the ceremonial blade on the Ayleid altar south-west of town, so it is still there. |
| D1 | blackwood | a lone Hist in the marsh west of White-Tooth Mound, among great roots | gear, roots | SaxhleelDagger; SoulGemPetty; ArgoniaFatSleeperRaw | 75 / 50 | Captives who escaped White-Tooth Mound left a stolen dagger, a soul gem and a fish at the first Hist that they came to. |
| D3 | blackwood | on the tower beside the Imperial ruin near Gul-Tej, by an Argonian skeleton | story, skeleton | Smuggler's Light-Finger Chain; Smuggler's Scrawl | 400 / 250 | Above the old Imperial ruin by Gul-Tej a smuggler sat by a broken boat waiting for another, and she is still waiting. |
| D1 | cape-percar | a great leaning tree at the water's edge west of Oeneas, bent nearly flat, at a stone cairn | coin, cairn | ingotSilver; 37 gold, in Lantern-Maker's Buried Jar | 87 / 50 | Under the leaning tree west of Oeneas a lantern-maker of long ago buried a jar with her silver and her savings. |
| D1 | cape-percar | an islet in the Banujha waters east of Tusk Bend, by a beached boat | gear, boat | ArmorLeatherBoots; HuntingBow; 26 gold, in Ferryman's Strongbox (Novice lock) | 101 / 50 | Under the boat washed up on the islet east of Tusk Bend there is a ferryman's strongbox with his fares still in it. |
| D2 | cape-percar | on the butte by Ashfall Cut, by an Argonian skeleton | jewel, skeleton | Ash-Proof Necklace | 200 / 80 | A body on the butte by Ashfall Cut still wears a necklace against fire, which is strange, because the fire got him anyway. |
| D2 | cape-percar | on top of the butte inland of Acra-Tiin, at a cold camp with a tent and a fire ring | jewel, camp | Shoal-Diver's Necklace; ArgoniaFatSleeperCooked | 248 / 80 | From the butte inland of Acra-Tiin the fishers watch for shoals, and an old diving necklace still hangs in their shelter. |
| D2 | cape-percar | on the knoll beside Ninth Shaft, by an Argonian skeleton | clue, skeleton | Ninth Shaft's Last Word; IngotIron x2; EnchSaxhleelSwordShock03 | 149 / 80 | The Imperial foreman of Ninth Shaft died on the knoll, but first he wrote that he had carried the miners' pay to the knoll above Red Chimney. |
| D2 | cape-percar | on the bank behind Kaal-Tzel, wedged between boulders | trap, cleft | FireballScroll; FlameCloakScroll | 200 / 80 | Those fire scrolls in the rocks at Kaal-Tzel are bait, because the mine-burners grew a vine trap round them for raiders. |
| D3 | cape-percar | on the knoll beside Old Goldseam, wedged between boulders | material, cleft | OreGold x3; IngotGold; 152 gold, in Panner's Strongbox (Adept lock) | 402 / 250 | Gold ore from Old Goldseam is still locked in a strongbox between the boulders on the knoll, where a panner hid it before the mine was burned. |
| D3 | cape-percar | on the knoll above Red Chimney, wedged between boulders | coin, cleft | GemRuby; 166 gold, in Ninth Shaft Pay Box (Novice lock) | 366 / 250 | Ninth Shaft's pay box is hidden in the rocks on the knoll above Red Chimney, exactly where its foreman wrote that he left it. |
| D3 | chixathe-mesa | on top of the butte east of Leaning Tree, at a cold camp with a tent and a fire ring | material, camp | CrocodilePelt; AnWamasuScales x2 | 420 / 250 | Hides dry on a rack in the hunter's hide on top of the butte east of Leaning Tree, crocodile and wamasu both. |
| D3 | chixathe-mesa | on the butte by Virtluush, wedged between boulders | jewel, cleft | Virtluush Guard's Ring; GemAmethystFlawless | 560 / 250 | When the Flu came to Virtluush its last guard pushed his ring into a crack on the butte top, and it is still there beside his bones. |
| D3 | chixathe-mesa | on the tower beside Balormaak, in a hollow stump | spell, stump | SpellTomeMagelight; SpellTomeTransmuteOreMineral | 287 / 250 | Balormaak's lamp-maker left two spell books under the dead tree above the town: one makes light, the other turns iron ore to silver. |
| D3 | chixathe-mesa | on the knoll beside Daystone Cut, at a stone cairn | material, cairn | IngotIMoonstone x2; IngotQuicksilver x2, in Stone-Cutter's Strongbox (Adept lock) | 270 / 250 | A Daystone Cut stone-cutter smelted moonstone in secret on the knoll, and his ingots are locked in a strongbox under the cairn. |
| D3 | chixathe-mesa | on the bank across from Leaning Tree, at a cold camp with a tent and a fire ring | lesson, camp | SkillMarksman3; BogBrew | 101 / 250 | The smoke-watcher's camp across from Leaning Tree has a book on archery in it, and a jug of bog brew. |
| D3 | chixathe-mesa | on the bank across from Sunken Grove, in a hollow stump | gear, stump | Road-Warden's Burning Mace; RestoreHealth03 | 507 / 250 | Should a Sunken Grove warden lose his weapon on the road, a burning mace waits for him in a hollow stump on the bank. |
| D4 | chixathe-mesa | on the flat top of the butte by Winged Rock, in a nest of sticks and bones | gear, nest | NagaSword01; NagaShield | 1420 / 700 | Winged Rock's Sarpa killed a Naga raider and staked his blade and shield on top of the butte by their camp. |
| D4 | chixathe-mesa | on the butte by Ovezza, at a stone cairn | jewel, cairn | DLC2ArmorBonemoldImprovedShield; Ancestor's Healing Ring; 433 gold, in Velothi Ancestor Jar | 1088 / 700 | Grave-robbers emptied every Velothi grave round Ovezza except the jar under the cairn on the butte. |
| D4 | chixathe-mesa | on the butte by Sunken Grove, by an Argonian skeleton | gear, skeleton | ArgonianWarriorCuirass; ArgonianWarriorBracers; FortifyHealth04 | 1105 / 700 | Alone on the butte by Sunken Grove a Sedge-Warden fought the Sarpa so the families could get down, and he is still in his Reel-ka armour. |
| D4 | chixathe-mesa | on the butte above Sawbeak Cliff, by an Argonian skeleton | spell, skeleton | SpellTomeChainLightning; Storm-Mage's Circlet | 1090 / 700 | Lightning strikes the butte above Sawbeak Cliff in every storm, which is why a mage went up there to study it, and why he died. |
| D4 | chixathe-mesa | on the knoll beside Sawbeak Cliff, at a stone cairn | soul, cairn | SoulGemGreaterFilled; SoulGemGrand; SpellTomeSoulTrap; SoulGemCommon | 700 / 700 | Below the Sarpa roost a shaman set two soul gems on the knoll, one full already and one waiting for a soul. |
| D4 | chixathe-mesa | on the tower beside Fort Chalkmoth, at a shrine of the Nine | blessing, shrine | Plague-Surgeon's Torc; Gold001 x512; blessing of Stendarr | 1152 / 700 | Pray at the Legion shrine of Stendarr on the tower above Fort Chalkmoth and you will see the sick left their coins there, and a surgeon his torc. |
| D4 | chixathe-mesa | on the knoll by the chalk pit near Fort Chalkmoth, wedged between boulders | gear, cleft | Chalk-Smith's Ebony Dagger; SkillSmithing4, in Smith's Strongbox (Expert lock) | 970 / 700 | Fort Chalkmoth's smith made one ebony dagger in his life and hid it in a strongbox between the boulders on the knoll above the chalk pit. |
| D4 | chixathe-mesa | on the bank by the Sarpa camp near Sawbeak Cliff, inside leviathan bones | gear, bones | AnWamasuEbonyCuirass | 1500 / 700 | Inside the leviathan ribs on the bank by the Sarpa camp lies the Masu-skin ebony cuirass of the hunter who sheltered there. |
| D1 | hatandros-bight | the ford where the road crosses the river east of Hirecan, wedged between boulders | lesson, cleft | SkillRestoration2, in Reader's Satchel | 55 / 50 | A satchel lies high in the rocks above the ford east of Hirecan, and the book in it is still dry. |
| D2 | hatandros-bight | on the tower beside Kornakim, by an Argonian skeleton | story, skeleton | Headland Watch Dagger; Last Watch on the Headland; Torch01 | 152 / 80 | Behind Kornakim a watchman's bones lie on the tower, and in his last words he wrote of a ship with black sails. |
| D2 | hatandros-bight | on the bank behind Ysan, at a stone cairn | curio, cairn | DollTurtle; SaxhleelBoneFlute | 125 / 80 | Under the little cairn on the bank at Ysan there is a carved turtle and a bone flute that somebody meant for a hatchling. |
| D1 | kotherra-mangroves | the highest ground of the Kotherra mangroves, a bare top west of Nacydes, at a drying rack by a fire ring | provisions, rack | FortifyHealth01, in Lookout's Dry Jar | 77 / 50 | The old lookout on the bare hilltop west of Nacydes still has a sealed draught of health in its jar, beside a bed you can sleep in. |
| D5 | murkwood | an islet in the black water north-west of Orestheia, with water on every side, by a beached boat | gear, boat | Last Knight of Orestheia's Blade; JewelryNecklaceSilver | 2660 / 1600 | North-west of Orestheia a Kothringi knight's boat ran aground on an islet, and the finest blade of the knights lies in it still. |
| D5 | murkwood | the point of land where two arms of the river braid meet, north of Julo, by an Argonian skeleton | soul, skeleton | KajinJatCrystal; SoulGemGrandFilled; Seeker's Last Reading | 2500 / 1600 | Where the two river arms meet north of Julo, a scholar from Stormhold sat down with a crystal and a full soul gem to find Murkwood, and found it. |
| D5 | murkwood | a lone great Hist standing apart in the marsh south-east of Ixu-Maan, among great roots | provisions, roots | HistSap x3; SapBloodElixir | 2300 / 1600 | Go to the lone Hist south-east of Ixu-Maan and look in its roots, where its sap pools and a lump of the sap-blood that the egg-tenders prize has set. |
| D5 | murkwood | the highest ground in the heart of Murkwood, a rise north of Leaning Stakes that stands above the canopy, at a cold camp with a tent and a fire ring | lesson, camp | SkillAlteration5; SkillIllusion4; Sky-Reader's Circlet | 1620 / 1600 | North of Leaning Stakes is the one rise in the heart of Murkwood that stands above the trees. A sky-reader camped up there, and his books and circlet are still in his camp. |
| D5 | murkwood | a stream's drop over a bank north of Julo, loud enough to cover a voice, wedged between boulders | spell, cleft | SpellTomeConjureSpectralWamasu; Circlet of the Loud Water; SaxhleelTribalRobesConjuration | 2090 / 1600 | By the falls north of Julo a conjurer learned to call up a ghost wamasu, and her book is still on the shelf that she wedged into the rocks. |
| D5 | murkwood | the greatest cypress of the marsh, between Helstrom and Bled Root, the tallest tree for a day round, among great roots | gear, roots | Blade the Tree-Minders Hid; SoulGemBlackFilled | 3150 / 1600 | Helstrom's tree-minders hid a blade that drinks souls in the roots of the great cypress on the way to Bled Root, so that nobody would carry it again. |
| D5 | murkwood | an islet in the water south of Medusa Fig, where nobody sets foot for fear of the medusas, at a drying rack by a fire ring | material, rack | JimasuVenom x2; deathBell x5; Nightshade x5; SkillAlchemy4 | 2915 / 1600 | Nobody goes near Medusa Fig for fear of the medusas, which is exactly why a poisoner dries her deathbell and Jimasu venom on the islet south of it. |
| D5 | murkwood | an islet where the river arms spread into the delta south-east of Thtithil-Gah, at the foot of a mossy bronze statue | curio, statue | VakkaStone; XanmeerNisswoCoin x30; GemEmeraldFlawless; 845 gold, in Egg-Tenders' Strongbox (Master lock) | 2715 / 1600 | When the egg-tenders fled Thtithil-Gah they rowed their station's vakka stone to an islet in the delta and locked it in a box by the old statue. |
| D3 | nha-enasa | on the tower beside Canebrake Waystation, at a stone cairn | gear, cairn | ArmorScaledHelmet; ArmorScaledBoots; ArmorScaledGauntlets, in Veteran's Cairn Jar | 315 / 250 | An old soldier of the Blackwater War buried his scaled armour in a jar under the cairn above Canebrake Waystation. |
| D3 | nha-enasa | on the tower west of Quarry of Faces, at a stone cairn | clue, cairn | Chime-Song for Two Sisters; JewelryRingSilver; SaxhleelAmulet05; RestoreMagicka03 | 345 / 250 | Under a Kothringi cairn west of Quarry of Faces there is a chime-song that tells you where the dead woman's sister is buried. |
| D3 | nha-enasa | on the tower east of Quarry of Faces, wedged between boulders | jewel, cleft | Silver-Skin Ward Ring; 141 gold, in Younger Sister's Jar | 391 / 250 | East of Quarry of Faces is the sealed jar the chime-song speaks of, with a ring against magic inside. |
| D3 | nha-enasa | on the tower beside Ring Cairn, inside leviathan bones | material, bones | SwampLeviathanHide x2; SwampLeviathanClaws x2 | 380 / 250 | The leviathan skeleton on the tower beside Ring Cairn still has hide and claws a tanner would pay well for. |
| D1 | nushara-bayou | a giant mangrove, the largest tree of the bayou, south-east of Truowa, among great roots | provisions, roots | KotuGavaNectar; SaltriceFlatbread x2 | 69 / 50 | Truowa's people leave nectar and flatbread in the roots of the giant mangrove for whoever walks out that far, and they say it is bad luck not to eat it. |
| D3 | nushara-bayou | on the tower beside Fort Swiftmoth, wedged between boulders | gear, cleft | ElvenBow; WaterBreathingScroll | 570 / 250 | A Legion archer who deserted from Fort Swiftmoth pushed his elven bow into the rocks on the tower, with a scroll for crossing deep water. |
| D3 | nushara-bayou | on the tower near Xi-Inou, at a cold camp with a tent and a fire ring | curio, camp | AmberAtronachDoll; Waterbreathing04; SaxhleelTunicShortOrange | 445 / 250 | Above Xi-Inou a Three Waters raftsman camps on the tower with an amber carving he will not let the harbour boatmen see. |
| D3 | okuwun-rahei | on the bank by Hackwing Nest, in a nest of sticks and bones | jewel, nest | AmberRing01; GemGarnetFlawless | 510 / 250 | A hackwing carries its kill to the nest on the bank by Hackwing Nest, so you will find an amber ring there. |
| D3 | okuwun-rahei | on the tower beside Andalas Manor, at a mossy Argonian wayshrine | curio, wayshrine | GhostToken; TeeLel; ArgoniaAyotlchinCooked | 260 / 250 | The Clay-Mound People leave offerings at the old wayshrine on the tower above Andalas Manor, so its ghosts stay down in the ruin. |
| D3 | okuwun-rahei | on the tower beside Ald Sethan, in a hollow stump | jewel, stump | Humming Hall Ring; RestoreMagicka04 | 458 / 250 | Somebody went down into Ald Sethan's lower halls for a ring and left it in a hollow stump above the ruin. |
| D1 | tulmek-washes | an islet in the great southern water off Three Caps's landing, where the plants grow on its slope | coin, cleft | Waterbreathing01; 30 gold, in Pearl-Diver's Satchel | 76 / 50 | Wade out to the islet off Three Caps's landing and look in the rocks, where a pearl-diver hides her satchel. |
| D1 | valley-of-storms | a great tig tree by the road in the Valley of Storms, east of Tumbled Xanmeer, at a mossy Argonian wayshrine | spell, wayshrine | SpellTomeOakflesh; RestoreMagicka01 | 64 / 50 | Travellers rest under the great tree by the road in the Valley of Storms, and one left a spell book on the old wayshrine for the next. |
| D2 | valley-of-storms | on the tower beside Fort Willowmoth, at a shrine of the Nine | blessing, shrine | GemGarnet; Gold001 x47; blessing of Zenithar | 147 / 80 | The soldiers of Fort Willowmoth prayed to Zenithar on the tower above the fort when their pay was late, and his shrine will still bless you. |
| D2 | valley-of-storms | on the bank north of Stormhold beside the proving ground's hut, by an Argonian skeleton | story, skeleton | KoTMBookImprovedEmperorsGuideToBlackMarsh01; Traveller's Thirsting Sabre | 245 / 80 | North of Stormhold lie the bones of a traveller who trusted a guidebook to the marsh. |
| D2 | valley-of-storms | on the bank across from Tall Sedge, in a hollow stump | use, stump | SwampStalkerHide; MilkofSnail; Leather01 | 195 / 80 | The reed-cutters of Tall Sedge tan hides on a rack beside a hollow stump on the bank, and they left a stalker hide on it you could work into leather. |
| D3 | valley-of-storms | on the tower beside Calvian Waystation, by an Argonian skeleton | jewel, skeleton | Courier's Light-Step Chain; InvisibilityScroll; ArmorImperialLightBoots | 665 / 250 | A Legion courier who ran from Calvian Waystation got as far as the tower and no further, his boots still on him. |
| D3 | valley-of-storms | on the knoll above Tenmal Pits, wedged between boulders | soul, cleft | SoulGemGreater; GemAmethyst; OreMalachite x2 | 280 / 250 | Instead of selling the best Stormhold crystal that he dug, a Tenmal digger pushed it into a crack in the rocks on the knoll. |
| D3 | valley-of-storms | on the bank behind Thatched Reach, in a hollow stump | provisions, stump | ResistShock50; Waterbreathing03; TOSAlchemistNote, in Horticulturist's Satchel | 307 / 250 | The weir-wardens chased an An-Xileel plant-gatherer off the bank behind Thatched Reach, and she left her satchel of draughts in the stump. |
| D3 | valley-of-storms | on the bank by Karsh-Naal Camp, wedged between boulders | coin, cleft | CorruptedAmber; 187 gold, in Uncounted Sap Jar | 307 / 250 | Hesseth counts every sap jar at Karsh-Naal Camp, but she never counted the one a runner hid in the rocks on the bank above the camp. |

## Where to stand, for the owner's check

Each line: the nearest place, the direction and distance from it, what the landmark looks like, then the console lines that put you beside it (`cow` to the cell, then `player.setpos` to the find).

### althii-archipelago

- D3, coin: 150 m north-east of Fort Halfwall, on the tower beside Fort Halfwall, at a stone cairn. `cow ArgoniaBlackMarsh 21 -49` then `player.setpos x 89616`, `player.setpos y -200409`, `player.setpos z 1633`.

### arnesian-jungle

- D2, story: 380 m north-east of Tselan, on top of the tall jungle tower west of Tselan, by an Argonian skeleton. `cow ArgoniaBlackMarsh 25 43` then `player.setpos x 103584`, `player.setpos y 178026`, `player.setpos z 3397`.
- D2, gear: 400 m north-west of Snakeskin Hollow, on top of the tower a short walk east of Snakeskin Hollow, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh 11 44` then `player.setpos x 46430`, `player.setpos y 182191`, `player.setpos z 3021`.
- D2, clue: 570 m north-west of Kharraluhl, on the high tower north-east of Kharraluhl, at a stone cairn. `cow ArgoniaBlackMarsh 38 51` then `player.setpos x 156185`, `player.setpos y 211356`, `player.setpos z 3200`.
- D2, gear: 200 m north of Snakeskin Hollow, on the bank across from Snakeskin Hollow, wedged between boulders. `cow ArgoniaBlackMarsh 16 44` then `player.setpos x 68786`, `player.setpos y 181114`, `player.setpos z 1457`.
- D3, gear: 170 m west of Kharraluhl, on the tower beside Kharraluhl, at an old altar among rocks. `cow ArgoniaBlackMarsh 40 42` then `player.setpos x 164768`, `player.setpos y 174634`, `player.setpos z 2321`.
- D3, coin: 300 m west of Kharraluhl, on the bank behind the logging camp near Kharraluhl, in a hollow stump. `cow ArgoniaBlackMarsh 38 44` then `player.setpos x 156704`, `player.setpos y 183015`, `player.setpos z 1238`.
- D3, gear: 140 m north-west of Thornway Watch, on the bank across the track from Thornway Watch, wedged between boulders. `cow ArgoniaBlackMarsh 37 40` then `player.setpos x 153355`, `player.setpos y 166630`, `player.setpos z 1751`.
- D4, story: 180 m west of Ovezza, on the tower beside Ovezza, by an Argonian skeleton. `cow ArgoniaBlackMarsh 37 33` then `player.setpos x 154176`, `player.setpos y 137615`, `player.setpos z 2250`.

### barsaebica

- D2, spell: 270 m west of Tum-Deek, on top of the tower beside the Ayleid ruin west of Tum-Deek, at an old altar among rocks. `cow ArgoniaBlackMarsh -44 30` then `player.setpos x -178068`, `player.setpos y 124290`, `player.setpos z 2841`.
- D2, coin: 210 m north of Risen Lotus, on the bank behind Risen Lotus, at a drying rack by a fire ring. `cow ArgoniaBlackMarsh -30 44` then `player.setpos x -120433`, `player.setpos y 181914`, `player.setpos z 1153`.
- D2, curio: 210 m north-west of Tum-Deek, on the bank behind Tum-Deek, in a nest of sticks and bones. `cow ArgoniaBlackMarsh -43 32` then `player.setpos x -173056`, `player.setpos y 134300`, `player.setpos z 1337`.
- D3, gear: 230 m north-west of Calvian Waystation, on top of the tall tower south-west of Jal-Veesa, at an old altar among rocks. `cow ArgoniaBlackMarsh -24 47` then `player.setpos x -95831`, `player.setpos y 195284`, `player.setpos z 3010`.

### blackwood

- D1, gear: 180 m west of White-Tooth Mound, a lone Hist in the marsh west of White-Tooth Mound, among great roots. `cow ArgoniaBlackMarsh -25 7` then `player.setpos x -99650`, `player.setpos y 30933`, `player.setpos z 563`.
- D3, story: 220 m north-east of Hide Masts, on the tower beside the Imperial ruin near Gul-Tej, by an Argonian skeleton. `cow ArgoniaBlackMarsh -45 15` then `player.setpos x -181542`, `player.setpos y 63225`, `player.setpos z 2057`.

### cape-percar

- D1, gear: 270 m east of Tusk Bend, an islet in the Banujha waters east of Tusk Bend, by a beached boat. `cow ArgoniaBlackMarsh -29 -26` then `player.setpos x -114867`, `player.setpos y -102691`, `player.setpos z 42`.
- D1, coin: 140 m west of Oeneas, a great leaning tree at the water's edge west of Oeneas, bent nearly flat, at a stone cairn. `cow ArgoniaBlackMarsh -28 -17` then `player.setpos x -114256`, `player.setpos y -67362`, `player.setpos z 236`.
- D2, jewel: 290 m south of Creel Ford, on the butte by Ashfall Cut, by an Argonian skeleton. `cow ArgoniaBlackMarsh -51 -34` then `player.setpos x -205934`, `player.setpos y -137516`, `player.setpos z 4134`.
- D2, jewel: 270 m west of Ninth Shaft, on top of the butte inland of Acra-Tiin, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh -47 -56` then `player.setpos x -189805`, `player.setpos y -229165`, `player.setpos z 3012`.
- D2, clue: 160 m north of Ninth Shaft, on the knoll beside Ninth Shaft, by an Argonian skeleton. `cow ArgoniaBlackMarsh -41 -55` then `player.setpos x -167492`, `player.setpos y -221399`, `player.setpos z 1222`.
- D2, trap: 150 m north-east of Kaal-Tzel, on the bank behind Kaal-Tzel, wedged between boulders. `cow ArgoniaBlackMarsh -35 -56` then `player.setpos x -143122`, `player.setpos y -225330`, `player.setpos z 1248`.
- D3, material: 160 m south of Old Goldseam, on the knoll beside Old Goldseam, wedged between boulders. `cow ArgoniaBlackMarsh -32 -50` then `player.setpos x -127468`, `player.setpos y -201161`, `player.setpos z 534`.
- D3, coin: 220 m east of Red Chimney, on the knoll above Red Chimney, wedged between boulders. `cow ArgoniaBlackMarsh -40 -53` then `player.setpos x -161518`, `player.setpos y -213340`, `player.setpos z 2912`.

### chixathe-mesa

- D3, material: 390 m south-east of Leaning Tree, on top of the butte east of Leaning Tree, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh 11 34` then `player.setpos x 45812`, `player.setpos y 140377`, `player.setpos z 2454`.
- D3, jewel: 260 m north-east of Joxhi, on the butte by Virtluush, wedged between boulders. `cow ArgoniaBlackMarsh 44 19` then `player.setpos x 183613`, `player.setpos y 80769`, `player.setpos z 2087`.
- D3, spell: 150 m south-east of Balormaak, on the tower beside Balormaak, in a hollow stump. `cow ArgoniaBlackMarsh 47 22` then `player.setpos x 196036`, `player.setpos y 91410`, `player.setpos z 1964`.
- D3, material: 150 m north-east of Daystone Cut, on the knoll beside Daystone Cut, at a stone cairn. `cow ArgoniaBlackMarsh 45 32` then `player.setpos x 184590`, `player.setpos y 133829`, `player.setpos z 1074`.
- D3, lesson: 220 m north-east of Leaning Tree, on the bank across from Leaning Tree, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh 8 38` then `player.setpos x 34059`, `player.setpos y 159138`, `player.setpos z 1398`.
- D3, gear: 210 m north-east of Sunken Grove, on the bank across from Sunken Grove, in a hollow stump. `cow ArgoniaBlackMarsh 9 30` then `player.setpos x 38697`, `player.setpos y 126463`, `player.setpos z 4550`.
- D4, gear: 220 m south-east of Winged Rock, on the flat top of the butte by Winged Rock, in a nest of sticks and bones. `cow ArgoniaBlackMarsh 19 23` then `player.setpos x 80065`, `player.setpos y 95624`, `player.setpos z 1867`.
- D4, jewel: 280 m east of Kaochalit, on the butte by Ovezza, at a stone cairn. `cow ArgoniaBlackMarsh 37 30` then `player.setpos x 154512`, `player.setpos y 124065`, `player.setpos z 2302`.
- D4, gear: 250 m west of Sunken Grove, on the butte by Sunken Grove, by an Argonian skeleton. `cow ArgoniaBlackMarsh 2 29` then `player.setpos x 10317`, `player.setpos y 120670`, `player.setpos z 1701`.
- D4, spell: 260 m west of Sawbeak Cliff, on the butte above Sawbeak Cliff, by an Argonian skeleton. `cow ArgoniaBlackMarsh 11 26` then `player.setpos x 47013`, `player.setpos y 108847`, `player.setpos z 1213`.
- D4, soul: 160 m south-west of Sawbeak Cliff, on the knoll beside Sawbeak Cliff, at a stone cairn. `cow ArgoniaBlackMarsh 14 22` then `player.setpos x 58557`, `player.setpos y 92746`, `player.setpos z 919`.
- D4, blessing: 260 m south-west of Fort Chalkmoth, on the tower beside Fort Chalkmoth, at a shrine of the Nine. `cow ArgoniaBlackMarsh 26 20` then `player.setpos x 109877`, `player.setpos y 86015`, `player.setpos z 646`.
- D4, gear: 230 m east of Undercut Hill, on the knoll by the chalk pit near Fort Chalkmoth, wedged between boulders. `cow ArgoniaBlackMarsh 28 28` then `player.setpos x 117343`, `player.setpos y 117717`, `player.setpos z 538`.
- D4, gear: 250 m south of Sawbeak Cliff, on the bank by the Sarpa camp near Sawbeak Cliff, inside leviathan bones. `cow ArgoniaBlackMarsh 16 20` then `player.setpos x 67841`, `player.setpos y 85732`, `player.setpos z 1043`.

### hatandros-bight

- D1, lesson: 210 m east of Hirecan, the ford where the road crosses the river east of Hirecan, wedged between boulders. `cow ArgoniaBlackMarsh 24 18` then `player.setpos x 98968`, `player.setpos y 76723`, `player.setpos z 80`.
- D2, story: 220 m south of the Brindle Gull, on the tower beside Kornakim, by an Argonian skeleton. `cow ArgoniaBlackMarsh 59 25` then `player.setpos x 243066`, `player.setpos y 105411`, `player.setpos z 2189`.
- D2, curio: 270 m south-west of Ysan, on the bank behind Ysan, at a stone cairn. `cow ArgoniaBlackMarsh 51 29` then `player.setpos x 212521`, `player.setpos y 119775`, `player.setpos z 1038`.

### kotherra-mangroves

- D1, provisions: 200 m west of Nacydes, the highest ground of the Kotherra mangroves, a bare top west of Nacydes, at a drying rack by a fire ring. `cow ArgoniaBlackMarsh -27 -4` then `player.setpos x -106652`, `player.setpos y -14939`, `player.setpos z 3686`.

### murkwood

- D5, soul: 180 m north of Julo, the point of land where two arms of the river braid meet, north of Julo, by an Argonian skeleton. `cow ArgoniaBlackMarsh 2 4` then `player.setpos x 9810`, `player.setpos y 17178`, `player.setpos z 144`.
- D5, gear: 290 m south-west of Bled Root, the greatest cypress of the marsh, between Helstrom and Bled Root, the tallest tree for a day round, among great roots. `cow ArgoniaBlackMarsh -7 12` then `player.setpos x -28363`, `player.setpos y 51846`, `player.setpos z 256`.
- D5, spell: 350 m north of Julo, a stream's drop over a bank north of Julo, loud enough to cover a voice, wedged between boulders. `cow ArgoniaBlackMarsh 2 7` then `player.setpos x 9011`, `player.setpos y 29043`, `player.setpos z 302`.
- D5, lesson: 220 m north of Leaning Stakes, the highest ground in the heart of Murkwood, a rise north of Leaning Stakes that stands above the canopy, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh -13 4` then `player.setpos x -52813`, `player.setpos y 19589`, `player.setpos z 374`.
- D5, provisions: 140 m south-east of Ixu-Maan, a lone great Hist standing apart in the marsh south-east of Ixu-Maan, among great roots. `cow ArgoniaBlackMarsh -9 7` then `player.setpos x -35254`, `player.setpos y 31412`, `player.setpos z 203`.
- D5, curio: 120 m south-east of Thtithil-Gah, an islet where the river arms spread into the delta south-east of Thtithil-Gah, at the foot of a mossy bronze statue. `cow ArgoniaBlackMarsh -4 2` then `player.setpos x -15585`, `player.setpos y 11974`, `player.setpos z 64`.
- D5, material: 230 m south of Medusa Fig, an islet in the water south of Medusa Fig, where nobody sets foot for fear of the medusas, at a drying rack by a fire ring. `cow ArgoniaBlackMarsh 5 8` then `player.setpos x 23713`, `player.setpos y 36616`, `player.setpos z 106`.
- D5, gear: 190 m east of Leaning Stakes, an islet in the black water north-west of Orestheia, with water on every side, by a beached boat. `cow ArgoniaBlackMarsh -10 1` then `player.setpos x -40255`, `player.setpos y 5425`, `player.setpos z 47`.

### nha-enasa

- D3, gear: 190 m north-east of Canebrake Waystation, on the tower beside Canebrake Waystation, at a stone cairn. `cow ArgoniaBlackMarsh -43 4` then `player.setpos x -172138`, `player.setpos y 20423`, `player.setpos z 893`.
- D3, clue: 300 m south-east of Quarry of Faces, on the tower west of Quarry of Faces, at a stone cairn. `cow ArgoniaBlackMarsh -47 -5` then `player.setpos x -189753`, `player.setpos y -20451`, `player.setpos z 2106`.
- D3, material: 230 m south-west of Ring Cairn, on the tower beside Ring Cairn, inside leviathan bones. `cow ArgoniaBlackMarsh -49 7` then `player.setpos x -197358`, `player.setpos y 29668`, `player.setpos z 2208`.
- D3, jewel: 180 m south of Quarry of Faces, on the tower east of Quarry of Faces, wedged between boulders. `cow ArgoniaBlackMarsh -50 -5` then `player.setpos x -202229`, `player.setpos y -16629`, `player.setpos z 2172`.

### nushara-bayou

- D1, provisions: 380 m west of Siluo, a giant mangrove, the largest tree of the bayou, south-east of Truowa, among great roots. `cow ArgoniaBlackMarsh 22 -18` then `player.setpos x 93003`, `player.setpos y -69983`, `player.setpos z 214`.
- D3, gear: 170 m north-east of Fort Swiftmoth, on the tower beside Fort Swiftmoth, wedged between boulders. `cow ArgoniaBlackMarsh 34 -19` then `player.setpos x 141187`, `player.setpos y -75548`, `player.setpos z 2137`.
- D3, curio: 220 m west of Xi-Inou, on the tower near Xi-Inou, at a cold camp with a tent and a fire ring. `cow ArgoniaBlackMarsh 36 -32` then `player.setpos x 151467`, `player.setpos y -127610`, `player.setpos z 2236`.

### okuwun-rahei

- D3, jewel: 200 m south of Hackwing Nest, on the bank by Hackwing Nest, in a nest of sticks and bones. `cow ArgoniaBlackMarsh 31 5` then `player.setpos x 130120`, `player.setpos y 21331`, `player.setpos z 1059`.
- D3, curio: 210 m west of Xibcan, on the tower beside Andalas Manor, at a mossy Argonian wayshrine. `cow ArgoniaBlackMarsh 37 -4` then `player.setpos x 153056`, `player.setpos y -15305`, `player.setpos z 2163`.
- D3, jewel: 310 m west of Ald Sethan, on the tower beside Ald Sethan, in a hollow stump. `cow ArgoniaBlackMarsh 44 3` then `player.setpos x 180255`, `player.setpos y 15474`, `player.setpos z 2207`.

### tulmek-washes

- D1, coin: 90 m north of Three Caps, an islet in the great southern water off Three Caps's landing, where the plants grow on its slope. `cow ArgoniaBlackMarsh -3 -24` then `player.setpos x -10866`, `player.setpos y -95019`, `player.setpos z 51`.

### valley-of-storms

- D1, spell: 340 m east of Tumbled Xanmeer, a great tig tree by the road in the Valley of Storms, east of Tumbled Xanmeer, at a mossy Argonian wayshrine. `cow ArgoniaBlackMarsh -5 23` then `player.setpos x -19253`, `player.setpos y 96870`, `player.setpos z 159`.
- D2, blessing: 230 m north-east of Fort Willowmoth, on the tower beside Fort Willowmoth, at a shrine of the Nine. `cow ArgoniaBlackMarsh -4 45` then `player.setpos x -15483`, `player.setpos y 186465`, `player.setpos z 2640`.
- D2, story: 270 m south-east of Proving Ground, on the bank north of Stormhold beside the proving ground's hut, by an Argonian skeleton. `cow ArgoniaBlackMarsh -3 48` then `player.setpos x -10700`, `player.setpos y 198760`, `player.setpos z 1491`.
- D2, use: 270 m north of Tall Sedge, on the bank across from Tall Sedge, in a hollow stump. `cow ArgoniaBlackMarsh -13 52` then `player.setpos x -51092`, `player.setpos y 213899`, `player.setpos z 867`.
- D3, jewel: 240 m north of Calvian Waystation, on the tower beside Calvian Waystation, by an Argonian skeleton. `cow ArgoniaBlackMarsh -20 48` then `player.setpos x -80786`, `player.setpos y 198570`, `player.setpos z 2405`.
- D3, soul: 140 m north-east of Tenmal Pits, on the knoll above Tenmal Pits, wedged between boulders. `cow ArgoniaBlackMarsh 5 40` then `player.setpos x 21305`, `player.setpos y 164421`, `player.setpos z 1862`.
- D3, provisions: 210 m north-east of Thatched Reach, on the bank behind Thatched Reach, in a hollow stump. `cow ArgoniaBlackMarsh -3 34` then `player.setpos x -10187`, `player.setpos y 142427`, `player.setpos z 1280`.
- D3, coin: 140 m north-east of Karsh-Naal Camp, on the bank by Karsh-Naal Camp, wedged between boulders. `cow ArgoniaBlackMarsh -10 32` then `player.setpos x -37701`, `player.setpos y 135052`, `player.setpos z 2023`.
