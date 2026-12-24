# How places are named in and round Black Marsh, people by people

Written 2026-12-24 for the owner's question (chat): "I'm also suspicious of the names being invented for some of the minor places
too, what is that grounded in? Anything? Sort it". It is evidence; the rules for naming a place are in
[places of wonder](../design/places-of-wonder.md), "Names". `python3 -m tools.newworld.place_names` reads the two tables of words
here (section 2, Ayleid, and section 4, Jel), so a word is added to a table only with its meaning and its source.

Sources: UESP's own text through its interface (page titles given, fetched 2026-12-24; a title is read at
https://en.uesp.net/wiki/<Title>), every page of its categories for places in Shadowfen, Murkmire and Blackwood, and its 1,351
pages of places in the lore.

## 0. What our own names were grounded in

1. **Nothing.** Of the 258 places on Project Tamriel's map, 109 have a name there and 106 of them have it still. The other 149
   are unlabelled on the map, or labelled only with a kind ("[Farm]"). All 149 have a name that we made, and none had a word of
   derivation beside it. 72 of them were renamed on 2026-12-24.
2. **The rule that writers were sent to was not there.** Two pages of the style guide pointed at a register of names that had been
   deleted. The old text cited no lore, described only what our own files then contained, and gave the heart of the province "the
   definite-article abstract noun, naming a condition rather than a thing - 'The Held Breath', 'The Staying Stone', 'The Lit Fen'".
   No lore has that pattern in Black Marsh.
3. **It shows.** 54 of the 151 names we made begin with "The", more than a third. Of the 130 places that The Elder Scrolls Online
   gives Shadowfen, Murkmire and Blackwood, four do: The Vile Pavilion, The Shattered Xanmeer, The Silent Halls and The Dread
   Cellar. Each of the four is a thing that a visitor sees.
4. **Some look like a language and are not.** "Teel" is no Jel word that anybody has written down. Kyrenos, Calyphe and Eurydike are
   Greek, and stand on ruins of the Kothringi, of whose language one word is known.
5. **Real names are mostly plain.** They say what a thing is, whose it is or what is done there, in English. Jel names are about one
   in eight, and belong to stone-nests, tribes and old or sacred places.
6. No lore states a rule of naming for any people. The patterns below are counted from the names that exist.

## 1. Jel

### 1.1 Compound patterns
Lore:Jel "Compound words": adjective+noun or noun+noun, some hyphenated, "unknown if there is any semantic difference". Word order is free: bok-xul "bowl of death" (head first), vakka-bok "bowl of the sun" (head last). No plurals, no tense attested.

| Pattern | Attested | Meaning stated by source |
|---|---|---|
| Xal-X (sacred X) | Xal Ithix, Xal Thak, Xal Irasotl, Xal Haj-Ei Shrine; Xal-uxith, Xal-thtithil, Xal-fek | Xal = sacred; Ithix, Thak, Irasotl not stated |
| X-Tzel (place) | Norg-Tzel, Hutan-Tzel, Oozt-Tzel, Tluthik-Tzel, Veeskhleel-Tzel | Norg-Tzel "Forbidden Place"; Oozt-Tzel "a cavernous place"; Tluthik-Tzel "Dawn-place" |
| Bok (bowl) | Bok-Xul, Vakka-Bok | "Bowl of Death", "Bowl of the Sun" |
| Xul- (death) | Xul-Thuxis, Xul-Axith, Xul-mota, Xul-vaat | Xul-Thuxis "Snake-Means-Death City" |
| X-Konu | Xinchei-Konu (calendar and its monument), Krona-Konu (= Rockgrove) | Konu not stated |
| X-Meht | Ixtaxh-thtithil-meht | "Exact-Egg-Cracker" |
| X-leel (people, tribes not places) | Wasseek-haleel, Tum-Taleel, Saxhleel, Veeskhleel, Lut-Eileel, Gee-Rusleel | Bright-Throats, Root-House, people of the Root, Ghost People, Sharp-Eyed People, Miredancers |
| action+thing | Tsona-shap, Ree-An-Wo, Ojel-Bak | "swimming frog", "Swallowed Grove"; Ojel-Bak not stated (ojel = outsider, bak = pit: our derivation) |
| other | Hei-Halai, Hissmir, Mazzatun, Xi-Tsei, Zuuk, Ten-Maur-Wolk | not stated (Zuuk is named for a Kothringi man; Ten-Maur-Wolk is Argonian-worn form of Dunmer "Tenmorvuk") |

### 1.2 Place names with stated meanings or stated double names
| Name | Also / meaning | Source |
|---|---|---|
| Bright-Throat Village | Seekhat Yol (Jel; meaning not stated). Lore:Jel spells Seekhat-Xol, Keshu's native village | Online:Bright-Throat Village |
| Dead-Water (tribe, village) | Naga-Kur, the Jel of the same | Online:Dead-Water Village, Lore:Naga-Kur |
| Swallowed Grove | Ree-An-Wo; "a place where dreams walk" | Online:Swallowed Grove |
| Xul-Thuxis | "Snake-Means-Death City" | its loading screen |
| Bok-Xul | "Bowl of Death" | Online:Bok-Xul |
| Vakka-Bok | "Bowl of the Sun" | Lore:Jel |
| Ixtaxh Xanmeer | Ixtaxh-Thitithil-Meht "Exact Egg-Cracker"; "nobody calls it that in common speech" | Online:Ixtaxh Xanmeer |
| Tsonashap (Mine, Shadowfen; ship, The Infernal City) | "Swimming Frog" | Online:Tsonashap Mine |
| Norg-Tzel | "Forbidden Place" | Lore:Norg-Tzel |
| Oliis Bay | Tikmak in ancient Jel (speculated, Lore:Jel); Oliis is the Imperial renaming | Lore:Oliis Bay |
| Rockgrove | Krona-Konu "to Argonians" | Lore:Rockgrove |
| Rockguard | Hutan-Tzel | Lore:Rockguard |
| Stormhold | Silyanorn (Barsaebic, "acorn", used as "library") | Lore:Stormhold |
| Gideon | built on Ayleid Twyllbek | Lore:Gideon |
| Solstice | Oztet-Ta "Sprouting Root" | Lore:Jel |
| Argonia | Kronka-thatith "everything-egg" (no Jel word for the homeland) | Lore:Black Marsh |
| Broken Tusk | the lair "the Argonians call Broken Tusk"; builders' name unknown | Online:Broken Tusk |
| Thorn | byname "Jewel of the East"; Lilmoth "Festering Jewel of Black Marsh" | Lore:Thorn, Lore:Lilmoth |
Loriasel, Hissmir, Xal Ithix, Xinchei-Konu, Alten Meerhleel, Alten Corimont, Lilmoth, Percolating Mire: no Jel meaning stated (Loriasel is Ayleid "Darkness Hall", Lore:Ayleid Ruins). "Tsonus": no occurrence in any fetched UESP page or story/lore. Root-Whisper: village named for its tribe; no Jel form found.

### 1.3 Arena, The Infernal City, Lord of Souls
Arena:Black Marsh, 32 settlements, 31 of them English or European compounds: Archon, Blackrose, Gideon, Helstrom, Lilmoth, Soulrest, Stormhold, Thorn, Greenglade, Greenspring, Moonmarch, Riverwalk, Rockgrove, Rockpark, Seaspring, Tenmar Wall, Alten Corimont, Alten Markmont, Alten Meirhall, Branchgrove, Branchmont, Chasecreek, Chasepoint, Glenbridge, Longmont, Portdun Mont, Riverbridge, Rockguard, Rockpoint, Rockspring, Seafalls, Stonewastes. None is a Jel form (my reading; "Lilmoth" is the one with no transparent English sense). Murkwood is a quest dungeon.
Greg Keyes (Books:Greg Keyes Novels/Places): Lilmoth, Pusbottom (district, oldest and poorest), Old Imperial Quarter, Hereguard Plantation (Bretons), Ixtaxh-thtithil-meht, Yor-tiq (a spot by a levee where Glim dove for trogfish), Oliis Bay, The Tsonashap (ship), Coquina (eatery).

### 1.4 Counted proportions, ESO (classified by hand)
Counted: named outdoor/dungeon places; shops, houses, huts, maps, surveys, wayshrines, player houses, realms left out. Jel = untranslated Argonian; English = plain English; Mixed = a name word + English generic; Foreign = Ayleid/Imperial/other word alone.

| Zone | n | Jel | English | Mixed | Foreign |
|---|---|---|---|---|---|
| Shadowfen | 52 | 6 (12%) | 29 (56%) | 14 (27%) | 3 (6%) |
| Murkmire | 33 | 7 (21%) | 22 (67%) | 4 (12%) | 0 |
| Blackwood (both sides of the border) | 45 | 4 (9%) | 22 (49%) | 10 (22%) | 9 (20%) |
| Total | 130 | 17 (13%) | 73 (56%) | 28 (22%) | 12 (9%) |

### 1.5 Which places carry English names, and given by whom
- Forms: tribe villages "<Tribe> Village" (Bright-Throat, Root-Whisper, Dead-Water); natural features and sacred natural sites (Swallowed Grove, Singing Grotto, Echoing Hollow, Glade of Chimes, Path of the Lily, Weeping Wamasu Falls, Percolating Mire); temples/ruins (Teeth of Sithis, Tomb of Many Spears, Cradle of Shadows); camps after owner or look (Toad-Tongue War Camp, Camp Silken Snare); working sites (Deep Swamp Forge, Hatching Pools, Egg-Tenders' Quarters).
- The English is the game's Tamrielic rendering of an Argonian name where the source says so (Bright-Throat = Wasseek-haleel; Dead-Water = Naga-Kur; Swallowed Grove = Ree-An-Wo). Personal names work the same way (Lore:Argonian Names: Haj-Ei = Hides-His-Eyes).
- Named by Imperials: Oliis Bay (stated), Blackrose Prison (after the older city, stated), White Rose Prison and the forts (Imperial works). Named by others: Telvanni Acquisition Camp, pirate ships.
- For most English names no namer is stated.

## 2. Other peoples

### Imperial (Colovian, Nibenese)
- Forts: "Fort <Word>", 48 "Fort" pages in Category:Oblivion-Places-Forts, e.g. Fort Alessia, Ash, Aurus, Blueblood, Caractacus, Chalman, Cuptor, Entius, Facian, Sejanus, Vlastarus, Wariel, Rayles; also "Fort <English>" (Black Boot, Coldcorn, Gold-Throat, Grief, Homestead, Wooden Hand). Person or virtue names and plain English both.
- Blackwood/Black Marsh: Fort Blueblood, Fort Redmane (built against Anequina's hunt-barons), Borderwatch, Fort Swampmoth (Lore:Fort Swampmoth, Third Empire), White Rose Prison, Blackrose Prison, Arx Corinium (Latin "arx").
- Morrowind Legion posts follow "-moth": Moonmoth, Buckmoth, Hawkmoth, Firemoth (Morrowind:Places), so Swampmoth fits it.
- Estates and houses by family: Salvitto Estate, Castle Giovesse, "<Name>'s House". Town named for a man: Ione (Keyes).
- No meaning of any Colovian/Nibenese fort name is stated beyond the above.

### Dunmer
- Family tombs: "<Family> Ancestral Tomb" (Morrowind:Ancestral Tombs: Alas, Andalas, Andrethi, Dralas ...).
- Egg mines: "<Ashlander-style word or hyphen pair> Egg Mine", 32 in Morrowind:Mines (Abebaal, Shulk, Sur, Ahanibi-Malmus, Panabanit-Nimawia). Ore mines: "<word> Mine" / "<word> Cavern(s)".
- Caves: the bare word, no "cave" (Addamasartus, Ilunibi, Nammu; Morrowind:Caves). Grottos: "<word> Grotto".
- Daedric ruins and strongholds: one long word (Ashurnibibi, Assurnabitashpi; strongholds Andasreth, Berandas, Hlormaren, Rotheran). Velothi towers: bare word or Ald (Ald Redaynia, Arvs-Drelen).
- Camps: "<Tribe> Camp" (Ahemmusa, Urshilaku) and "<name> Camp" (Aidanat, Salit, Yakaridan); Morrowind:Camps.
- Shipwrecks: "<adjective> Shipwreck" (Abandoned, Derelict, Lonely, Lonesome, Forgotten, Shunned, Strange, Remote); UESP search intitle:Shipwreck.
- Plantations/manors by family: Dren Plantation, Arano Plantation, Indarys Manor. Telvanni towers "Tel <X>".
- Words (Lore:Dark Elvish): Ald old; Bal stone (Bal Fell "City of Stone"); Tel tower; Molag fire; Dun- dark, cursed; Foyada "fire river".
- In Black Marsh: Ten-Maur-Wolk (from Tenmorvuk, Boethiah worshippers), Onkobra Kwama Mine, Telvanni Acquisition Camp; Gandranen is Ayleid, not Dunmer (the old register filed it as Velothi/House).
- Oblivion (Cyrodiil) mines are "<adjective> Mine" (Abandoned, Flooded, Forsaken ...; 24 listed in Oblivion:Mines, Belletor's Folly an exception): a game convention for Imperial heartland mines.

### ESO forms for the same kinds
Mine "<Jel or Dunmer word> Mine"; cave "<English or Jel> Cave/Cavern/Grotto/Hollow"; ruin "<Ayleid name> Ruins" or bare Jel; camp "<owner>'s Camp" / "<descriptor> Camp"; tomb "Tomb of Many Spears", "Deep Graves"; wreck: none named as wreck in the three zones (ships carry ship names: Captain Bones' Ship, The Blasted Breton, The Clenched Jaws, Shaveskin's Lament, Calamity); xanmeer "<Jel> Xanmeer"; "The Shattered Xanmeer".

### Ayleid / Barsaebic (Ayleidoon)
Barsaebic = Black Marsh Ayleids (Lore:Barsaebic Ayleids). Compounds: adjective+noun or noun+noun, NounNoun = "Noun2 of Noun1" (Ceysel "Hall of Shadow"); plural -i/-is; possessive -e (Lore:Ayleidoon).
| Element | Meaning | | Element | Meaning |
|---|---|---|---|---|
| sel | hall | | nen | water |
| twyll | well | | varla | star |
| malada | high fane | | welkynd | sky child |
| lor | dark | | cey | shadow |
| silya | begin, dawn | | sorn | sunset, west |
| fal | cold, north | | eld | old |
| bis | new | | vanua | deep |
| vea | sea | | tor | hill |
| tar | wood(s) | | mora | wood; daedra |
| lye | tree | | norn | possibly root/plant |
| mala | high, affection | | al | glorious, high, great |
| molag | fire | | anda | long, stone |
| bal | stone | | abas(el) | forbidden (hall) |
| aran | king | | arpen(a) | noble |
| nagaia | death | | edesel | hall of the end |
| wendesel | journey's hall | | telepe | silver voice (probably) |
Black Marsh / Blackwood Ayleid sites (Lore:Ayleid Ruins): Blackwood - Plateau of the Traveler, Sariellen's Sword, Twyllbek (Gideon), Vunalk, Xeemhok's Lagoon; also Arpenia ("the nobility"), Telepe, Veyond ("(?) Gray"), Welke. Shadowfen - Gandranen ("Gift of Water"), Loriasel ("Darkness Hall"), Relleis Lor ("Dark River", at Murkwater), Nen Ria ("Water (?)"), Varakun (Shrine of the Black Maw), Silyanorn ("acorn"/"library"), Sul (under Zuuk). Murkmire - Vakka-Bok (listed there, though the name is Jel). Also Sundercliff's Varsa Baalim (Morrowind side). Argonians and later settlers rename over them: Zuuk on Sul, Stormhold on Silyanorn, Gideon on Twyllbek.

### Kothringi
No vocabulary documented beyond one word, "betrux" = open (Lore:Kothringi). Places: Stillrise Village, its Odious Chapel, Zuuk (after the knight Zuuk), Gideon's folklore. All but Zuuk are English. (Noota Nara is an Argonian village, not Kothringi; Argonian name, no meaning stated: Lore:Noota Nara.)

### Lilmothiit
No language or vocabulary documented (Lore:Lilmothiit). They founded Lilmoth and Blackrose and left ruins on the southern coast; no naming pattern.

### Barsaebic, Dwemer, Khajiit, pirates
- Barsaebic: see Ayleid; "silyanorn = library" is the one stated local usage.
- Dwemer: no Lore place page with province Black Marsh mentions Dwemer or Dwarven (all 1,351 read by title and text); treat as none.
- Khajiit: no Khajiiti-language place name documented in Black Marsh; "Moonmarch" is an English Arena town name. The settlement-register's "Khajiit-founded" reading (`story/lore/extrapolation/settlement-register.md:133`) is our extrapolation, not canon. Ri'Saad-style names: none found.
- Pirates: Alten Corimont (run by Captain One-Eye; "mostly run by Argonian pirates"); "Alten" meaning not stated (heads two port names).

## 3. Gaps
No Jel word for: water (Kur is still water), river, tree (other than Hist), house-site beyond tum/uxith/tzel, ruin, wreck, mine, cave (Oozt-Tzel is "a cavernous place"), tomb, camp, island, village, red, black (only "kota" in a Shuxaltsei gloss, proper name of the Great Serpent), white, big beyond kaj/krona. No Kothringi or Lilmothiit lexicon. No stated meaning for Hissmir, Xal Ithix, Xinchei-Konu, Alten, Lilmoth, Seekhat Yol. No canon statement of who coins English place names. ESO items not fetched: names that exist only as NPC dialogue mentions (no place page).

## 4. Jel lexicon (UESP Lore:Jel, parsed whole: Dictionary and Proper nouns; source = the work Lore:Jel cites)
| word | meaning | source |
|---|---|---|
| Adzi-Kostleel | (The name of an Argonian tribe) | book Children of the Root |
| Ajum | A woven tray with a netted lid, used e.g. for serving food | book A Culinary Adventure |
| Alcupwo | The resonating hum made when Argonian snouts meet in intimacy and share the rhythm of their hearts | ESO/MW Melandir |
| Alten | (meaning not stated) | ESO/MW Alten_Corimont |
| Aojee-sakka | An exquisite soup. Lethal if eaten in the wrong manner | book A Culinary Adventure |
| Atak | The Great Root. The first thing to ever exist according to the oral tradition of the Adzi-Kostleel tribe. | book Children of the Root |
| Atakota | The evercoiling clinging of the Great Serpent and the Great Root according to the oral tradition of the Adzi-Kostleel tribe | book Children of the Root |
| Bak | Pit | ESO/MW Keshu the Black Fin |
| Bak-deelith | War-sophists | ESO/MW Bak-Deelith Xankapa |
| Beek-ojel | Literally friend-outsider or non-Jel speaking friend | book The Sharper Tongue: A Jel Primer |
| Beeko | Friend. Sometimes may be used sarcastically | book The Sharper Tongue: A Jel Primer |
| Bijum | (meaning not stated) | ESO/MW Famia Mercius |
| Bok | Bowl | book The Sharper Tongue: A Jel Primer |
| Bok-Xul | Bowl of Death | ESO/MW Bolu |
| Buseek | (meaning not stated) | ESO/MW Jekka-Wass Vozei |
| Chukka | (meaning not stated) | Lore:Jel (uncited) |
| Chukka-Sei | A trial of maturation; "Naming Day | Lore:Jel (uncited) |
| Chukka-sei | A trial of maturation, upon completion of which, Argonians are considered to have come of age | book The Seasons of Argonia |
| Daril | Literally seeing everything in ecstasy; a name for a drug | Keyes, Greg. The Infernal City. Del Rey  |
| Deek | Young, sapling | book The Seasons of Argonia |
| Deek-beeko | Literally sapling-friend. Friend of youth, child-friend. | book The Sharper Tongue: A Jel Primer |
| Deek-nujei | Younger sister | ESO/MW Dimik-ei |
| Deelith | One who passes wisdom to another | book The Sharper Tongue: A Jel Primer |
| Delaw | (meaning not stated) | ESO/MW Jekka-Wass Vozei |
| Depassa | A tree that gives a sort of very strong-hardening gum | book From Wrothgar to Lilmoth: A Smith's Tale, Vol 2 |
| Dimik | Vivid | ESO/MW Xukas |
| Dooka | Mature, adult | book The Seasons of Argonia |
| Eenu | (meaning not stated) | ESO/MW Jaxsik-Orrn |
| Eki-Xaht | A tribe from Blackwood. | ESO/MW Treasures E |
| Fanik | Fated | book The Humble Fanik Goc |
| Fek | Plant | ESO/MW Waku-Mat |
| Gah | Basket (see Thtithil-gah - "egg basket") | Lore:Jel (uncited) |
| Gee | (meaning not stated) | Lore:Jel (uncited) |
| Gee-Rusleel | The Miredancers. A tribe of Murkmire | book Tribes of Murkmire |
| Geel | (meaning not stated) | Lore:Jel (uncited) |
| Gloor | The pervasive will/desire/need of the Hist to engender multiple inevitabilities. | Loremasters Archive: Murkmire Q&A |
| Goc | Mud; sand (Tide-Born dialect) | book The Humble Fanik Goc |
| Greel | Enemy (used mostly for hostile creatures or outsiders) | book The Sharper Tongue: A Jel Primer, ESO/MW Shuxaltsei |
| Gulvo | (meaning not stated) | ESO/MW Kassandra |
| Gulweet | (meaning not stated) | ESO/MW Beehuna |
| Ha | Throat | book Tribes of Murkmire, ESO/MW Famia Mercius |
| Haj | Hidden, or hides | book The Sharper Tongue: A Jel Primer |
| Haj mota | Hidden hunter | Lore:Jel (uncited) |
| Haj-Ei | Translates into Hides-His-Eyes. An Argonian name | ESO/MW Haj-Ei |
| Hatsei | Tail (specifically the base of the tail?) see "Teeba-Hatsei | Lore:Jel (uncited) |
| Hee-Tepsleel | [translation unknown]; A tribe that raises crops for the Black-Tongue tribe's alchemical brews. | book Tribes of Murkmire |
| Hej | Vaporous (see hejsetha thtithik, hejsetha thtitleel, and hej xajhuthi kroni) | Kynes Challenge: A Hunters Companion |
| Hej xajhuthi kroni | Literally vaporous, dangerous crones: translated less directly as "beware of witchlights | Kynes Challenge: A Hunters Companion |
| Hejsetha | Vaporous, floating (see "Hejsetha thtithik" and "Hejsetha thtitleel") | Kynes Challenge: A Hunters Companion |
| Hejsetha thtithik | Literally vaporous, floating egg hatcher; wispmother | Kynes Challenge: A Hunters Companion |
| Hejsetha thtitleel | Literally vaporous floating sphere; wisp | Kynes Challenge: A Hunters Companion |
| Hewei | Odd | ESO/MW Jaxsik-Orrn |
| Hist-Deek | Hist Sapling. Fourth month of the Argonian calendar | book The Seasons of Argonia |
| Hist-Dooka | Mature Hist. Fifth month of the Argonian calendar | book The Seasons of Argonia |
| Hist-Tsoko | Elderly Hist. Sixth month of the Argonian calendar | book The Seasons of Argonia |
| Hoto | (meaning not stated) | ESO/MW Jaxsik-Orrn |
| Huptal | (meaning not stated) | ESO/MW Famia Mercius |
| Ithix | (meaning not stated) | ESO/MW Xal Ithix |
| Itz-Teyeesh | A name for Sithis (Tide-Born dialect) | Lore:Jel (uncited) |
| Iuheeez | Wing folding. A manner in which butterfly wings are prepared into edible presentations | book A Culinary Adventure |
| Ixtaxh | Possible "precise" (see Ixtaxh-thtithil-meht – "exact-Egg-Cracker") | Keyes, Greg. The Infernal City. Del Rey , ESO/MW Famia Mercius |
| Ixtaxh-thtithil-meht | Exact-Egg-Cracker. The name of a great stepped pyramid in Lilmoth | Keyes, Greg. The Infernal City. Del Rey , ESO/MW Famia Mercius |
| Iyorth | (meaning not stated) | Keyes, Greg. The Infernal City. Del Rey  |
| Jeke | Sting (see Kaj-jeke thota – "Ample stinging insect") | Kynes Challenge: A Hunters Companion |
| Jekka | (meaning not stated) | Lore:Jel (uncited) |
| Jekka-wass | Profession of the keeper of the Xinchei-Konu | ESO/MW Jekka-Wass Vozei, book The Seasons of Argonia |
| Jekka-wats | Plural of Jekka-wass | book Captive's Journal |
| Jel | (meaning not stated) | Lore:Jel (uncited) |
| Jum | Weave (see ajum – a woven basket, and tumjum – allegorical house weaving ) | Loremasters Archive: Murkmire Q&A |
| Ka | Apprentice | book The Black Fin: Foreign Adventures, Part 1 |
| Ka-deelith | War-teacher. A title for the one responsible for training warriors | ESO/MW Beel-Ranu |
| Kaal | War captain. A revered title, especially in more violent tribes | ESO/MW Xukas, book The Sharper Tongue: A Jel Primer |
| Kaj | Ample; giant (see Kaj-jeke thota – "Ample stinging insect") | Kynes Challenge: A Hunters Companion |
| Kaj-jeke thota | Ample stinging insect Referring to a Giant Wasp | Kynes Challenge: A Hunters Companion |
| Kaj-kujei | Older brother | ESO/MW Dimik-ei |
| Kajthux | Ample serpent. Referring to a Giant Snake | Kynes Challenge: A Hunters Companion |
| Kaju | Dream-beast or sacred-beast | ESO/MW Jaxsik-Orrn |
| Kalli | Type of boat | book The Amber Egg and Cerulean Sea |
| Kaoc | A type of vulgar interjection | Keyes, Greg. The Infernal City. Del Rey , book Crafting Motif 9: Argonian Style |
| Kat | Dance | Lore:Jel (uncited) |
| Keshu | Literally stands apart | book Keshu: From Egg to Adolescence |
| Ki | Doll | Lore:Jel (uncited) |
| Kota | The name of the Great Serpent challenging the first Great Root accordingly to the oral tradition of the Adzi-Kostleel tribe. | book Children of the Root |
| Kota-Vimleel | Literally Black-Tongues. Denotes Black-Tongue tribe of Murkmire | book Tribes of Murkmire |
| Krona | Big, colossal. Typically used in jest or exaggeration | book The Sharper Tongue: A Jel Primer |
| Krona-kaal | A particularly skilled or famous war chief in the Dead-Water tribe | ESO/MW Jaxsik-Orrn |
| Kronka-thatith | Everything-Egg. Roughly refers to all land occupied by the Argonian tribes when used with the gesture meaning "wide-swamp. | Loremasters Archive: Murkmire Q&A |
| Kronkassa | (meaning not stated) | ESO/MW Shuxaltsei |
| Ku | To bring about or allow | book Ku-Vastei: The Needed Change |
| Ku-vastei | A catalyst of change. Can be a person, a thing, or an occurrence but can be interpreted as "that which causes the necessary path for change to occur" "A ku-vastei is what sets things into motion again. | book Ku-Vastei: The Needed Change, ESO/MW Choixth |
| Kuhup | Mouth (see kuhupwo - "mouth-talk") | ESO/MW Xukas |
| Kuhupwo | Mouth-talk. The rare phenomenon of a Hist tree speaking directly through speech | ESO/MW Xukas |
| Kujei | Brother | ESO/MW Dimik-ei |
| Kur | Still-water | Lore:Jel (uncited) |
| Kuuda | Idiot. | ESO/MW Ajim-Jaa, ESO/MW Nurhei |
| Leel | Tribe/people; often used to denote a group or a tribe. Sometimes -hleel. (see Kota-Vimleel, Tum-Taleel, Wasseek-Haleel, Saxhleel, Veeskhleel) | Lore:Jel (uncited) |
| Lukiul | Assimilated. Used to signify an Argonian who has adapted to a non-Argonian culture | Keyes, Greg. The Infernal City. Del Rey , book The Sharper Tongue: A Jel Primer |
| Lut-Eileel | Sharp-Eyed People, a tribe from Murkmire | ESO/MW Nuxul |
| Mahleel | Human | ESO/MW Guhcin, ESO/MW Bar-Goh |
| Malgai | (meaning not stated) | ESO/MW Dradeiva |
| Masu | Big-mouthed reptile (see rormasu and wamasu) | Kynes Challenge: A Hunters Companion |
| Maxeem-urto | A type of river clam | ESO/MW Xukas |
| Meht | Possibly cracker (see Ixtaxh-thtithil-meht – "exact-Egg-Cracker") | Keyes, Greg. The Infernal City. Del Rey , ESO/MW Famia Mercius |
| Mihuit | Feathered | book Argonians of Western Solstice |
| Mihuitleel | Feathered people, a tribe from Solstice | book Argonians of Western Solstice |
| Mota | Hunt or hunter | ESO/MW Bolu |
| Naga-Kur | The Dead-Water tribe of Murkmire | book Tribes of Murkmire, ESO/MW Bolu |
| Nagahssee | Snake roll | book A Culinary Adventure |
| Naheesh | Tribal elder. Typically a position of wisdom, although not necessarily one of power | book The Sharper Tongue: A Jel Primer |
| Nalduku | (meaning not stated) | ESO/MW Overheard Dialogue |
| Nalpa | Literally rotten; bad (refers to something or someone of generally low quality) | book The Sharper Tongue: A Jel Primer |
| Nassa | Probably leader (see Raj-nassa – "elder leader") | Lore:Jel (uncited) |
| Neiweet | (meaning not stated) | ESO/MW Weegam |
| Niss | Potentially "nothing | ESO/MW Ajim-Jaa |
| Nisswo | Nothing-speaker. Used to refer to priests of Sithis | ESO/MW Ajim-Jaa, ESO/MW Nisswo Uaxal |
| Norg | Forbidden. Not used often as most forbidden things are not spoken of | book The Sharper Tongue: A Jel Primer |
| Norg-Tzel | Literally forbidden place. A secluded island in southeastern Black Marsh | ESO/MW Norg-Tzel |
| Norg-vos | Warning stone | ESO/MW Xukas |
| Nujei | Sister | ESO/MW Dimik-ei |
| Nushmeeko | Lizard | book The Seasons of Argonia |
| O- | Negation prefix | Lore:Jel (uncited) |
| Oj | 2nd person pronoun | ESO/MW Shuxaltsei |
| Ojei | Possibly roughly meaning No-Eyes, referring to the fact that they are blind: | ESO/MW Ojei |
| Ojel | Literally, not of Argonian tongue or non-speaker of Jel, marking somebody not of the tribe, an outsider. Sometimes used as an insult | ESO/MW Xukas, book The Sharper Tongue: A Jel Primer |
| Oozt-Tzel | A cavernous place; the name of a Stone-Nest settlement on Solstice | ESO/MW Lector Volonaro |
| Otumi-Naat | A Jel name said to be not without poetry to those familiar with the Jel tongue. | ESO/MW Dreams-in-Scenes |
| Oztet-Ta | Sprouting Root; an Argonian name for Solstice | book The Amber Egg and Cerulean Sea, ESO/MW Stone-Shaper Tozka |
| Pahnjee | Fumer, a rack of oily, spoiled meat to keep bog-blights at bay | ESO/MW Jaxsik-Orrn |
| Pimaxi | Potentially "seek | book Drakeeh the Unchained's Journal, Page 17 |
| Raj | Elder | book Keshu: From Egg to Adolescence |
| Raj-beeko | Literally elder friend. Or more likely, old friend (restores from: "raj" meaning "elder" and "beeko" meaning "friend"). Being used in conjunction. : | book The Sharper Tongue: A Jel Primer |
| Raj-deelith | Literally elder teacher | book Keshu: From Egg to Adolescence |
| Raj-kaal | Literally elder war captain, a war chief, a high military rank | ESO/MW Jaxsik-Orrn |
| Raj-nassa | Literally elder leader | book Keshu: The Rites of Maturity |
| Rajpu | Garbage | book From Wrothgar to Lilmoth: A Smith's Tale, Vol 3 |
| Ree-An-Wo | Swallowed Grove | ESO/MW Swallowed Grove |
| Reel-ka | Warrior | book The Sharper Tongue: A Jel Primer |
| Reelsh | (meaning not stated) | ESO/MW Jekka-Wass Vozei |
| Ror | To peek above the water (see rormasu - "big-mouthed reptile that blinks above the water") | Kynes Challenge: A Hunters Companion |
| Rormasu | Literally "big-mouthed reptile that blinks above the water": used to refer crocodiles | Kynes Challenge: A Hunters Companion |
| Ruheeva | Seemingly a greeting used for strangers | ESO/MW Meewulm, ESO/MW Aliskeeh |
| -Sa | 1st person verbal suffix. | ESO/MW Shuxaltsei |
| Sakka | (meaning not stated) | Lore:Jel (uncited) |
| Saxhleel | Literally people of the Root. Referring to the Argonians, as well as eleventh month of the Argonian calendar | Keyes, Greg. The Infernal City. Del Rey , book The Sharper Tongue: A Jel Primer |
| Seekhat-Xol | native village of Keshu the Black Fin | book Keshu: From Egg to Adolescence |
| Sei | Possibly rite or ritual (see Vastei-Sei - "Ritual of Change", or chukka-sei - Argonian rites of maturity). | Lore:Jel (uncited) |
| Seizo | An exclamation, not necessarily of negative connotation | ESO/MW Xukas |
| Setha | Floating (see hejsetha thtithik and hejsetha thtitleel) | Kynes Challenge: A Hunters Companion |
| Shaja | Semi-humanoid | book The Seasons of Argonia |
| Shaja-Nushmeeko | Literally Semi-humanoid lizard. Tenth month of the Argonian calendar | book The Seasons of Argonia |
| Shap | Frog (see tsonashap - swimming frog) | Keyes, Greg. The Infernal City. Del Rey  |
| Sharith | (meaning not stated) | Kynes Challenge: A Hunters Companion |
| Shunatei | Literally translated as 'Regretful Stomach', it refers to the concept of being pained by focusing too much on what has come to pass, and worrying too much about the future. | ESO/MW Talen-Jush |
| Shuulmtul | (meaning not stated) | ESO/MW Farewell Note |
| Shuxalt | Eat | ESO/MW Contraband V |
| Sisei | Sprout; the third month of the Argonian calendar | book The Seasons of Argonia |
| Ssaa | (meaning not stated) | ESO/MW Xijai-Teel |
| Su-Zahleel | (meaning not stated) | Lore:Jel (uncited) |
| Taeed | Potentially "darkness" or "dark | book Drakeeh the Unchained's Journal, Page 17 |
| Tar-sakka | (meaning not stated) | ESO/MW Jekka-Wass Vozei |
| Tchee | (meaning not stated) | ESO/MW Shuxaltsei |
| Teeba | Ball | book Teeba-Hatsei |
| Teeba-enoo | Another popular Argonian sport | ESO/MW Famia Mercius |
| Teeba-hatsei | Hip and tail ball". A popular Argonian sport | book Teeba-Hatsei |
| Tepi-vos | Little stone | ESO/MW Xica-Ilan |
| Theilul | Rum made from distilled sugarcane | Keyes, Greg. The Infernal City. Del Rey  |
| Thota | Insect (see Kaj-jeke thota – "Ample stinging insect") | Kynes Challenge: A Hunters Companion |
| Thtachalxan | Literally Drykillers. Used to refer to Lilmoth's only non-Argonian guard unit in 4E 8. | Keyes, Greg. The Infernal City. Del Rey  |
| Thtal | (meaning not stated) | Keyes, Greg. The Infernal City. Del Rey  |
| Thtithatei | Egg-stomach | Loremasters Archive: Murkmire Q&A |
| Thtithik | To hatch an egg (see hejsetha thtithik – "vaporous, floating egg hatcher") | Kynes Challenge: A Hunters Companion |
| Thtithil | Egg | book The Sharper Tongue: A Jel Primer |
| Thtithil-gah | Egg basket; Seventh month of the Argonian calendar | book The Seasons of Argonia |
| Thtithleel | Sphere (see Hejsetha thtitleel – "vaporous floating sphere") | Kynes Challenge: A Hunters Companion |
| Thux | See "thuxis | Lore:Jel (uncited) |
| Thuxis | Snake; also refers to one who is deceptive | Kynes Challenge: A Hunters Companion, book The Sharper Tongue: A Jel Primer |
| Tikmak | Speculated to be Jel name for Oliis Bay | book Crafting Motif 136: Voskrona Guardian Style |
| Tluthik-Tzel | Dawn-place (translation was considered imperfect) | ESO/MW Stone-Shaper Tozka |
| Toh | Secret | ESO/MW Jee-Lar |
| Topee-rajta | Loosely meaning older than dirt | ESO/MW Xukas |
| Toteik | Great (used sparingly for only particularly exceptional things) | book The Sharper Tongue: A Jel Primer |
| Tsojei | A word used to refer to Argonian weapons described as a cross between a sword or club. | Lore:Jel (uncited) |
| Tsoko | Elderly, elder | book The Seasons of Argonia |
| Tsona | Swim | book The Sharper Tongue: A Jel Primer |
| Tsona-Geeva | (meaning not stated) | book Eshraf's Journal |
| Tsonashap | Literally "swimming frog | Keyes, Greg. The Infernal City. Del Rey  |
| Tsono-Xuhil | The name of Mazzatun's Hist. | book Na-Kesh's Journal, ESO/MW Tree-Minder Na-Kesh  |
| Tum | House | book Tribes of Murkmire, Loremasters Archive: Murkmire Q&A |
| Tum-Taleel | Literally "Root-House People. Denoting the Root-House tribe in Murkmire | book Tribes of Murkmire |
| Tumjum | House-weaving. Usually allegorical. | Loremasters Archive: Murkmire Q&A |
| Tusik | An Argonian weapon, similar to a [https://en.wikipedia.org/wiki/Macuahuitl Macuahuitl] | book From Wrothgar to Lilmoth: A Smith's Tale, Vol 2 |
| Tutan-wei | (meaning not stated) | ESO/MW Famia Mercius |
| Tzel | Place. Possibly also marking area or territory (see Norg-Tzel and Veeskhleel-Tzel) | ESO/MW Norg-Tzel, book Tribes of Murkmire |
| Tzilnech | An insult, offensive or contemptible person | ESO/MW Nuxul, ESO/MW Mirri Elendis |
| U | Copula (is/are/be, etc.) | Lore:Jel (uncited) |
| Uvas | Becoming | Lore:Jel (uncited) |
| Uvastuxith | Nest-becoming. A term for a procreational partnership | Loremasters Archive: Murkmire Q&A |
| Ux | A sacred mating practices of Argonians | ESO/MW Ux-Deelith Mezatil |
| Ux-deelith | A tribe member leading the practice of ux, a sacred mating ritual | ESO/MW Something About Stibbons |
| Uxith | Nest, home, bed. These three concepts are one and the same to the Saxhleel | book Crafting Motif 9: Argonian Style, book The Sharper Tongue: A Jel Primer |
| Uxith-beeko | Literally nest-friend. More directly a sexual partner | ESO/MW Tloxalith |
| Vaat | Stake (see Xul-vaat - "grave-stake") | ESO/MW Jaxsik-Orrn |
| Vahat | Unclean, or taboo | ESO/MW Jaxsik-Orrn, ESO/MW Shuxaltsei |
| Vakka | Sun, as well as first month of the Argonian calendar | book The Sharper Tongue: A Jel Primer |
| Vakka-Bok | Bowl of the Sun. An ancient Argonian ruin in northern Murkmire. | ESO/MW Famia Mercius |
| Vakka-Shuxalt | Sun-Eater. name of devotees to the vampire Shuxaltsei. | ESO/MW Contraband V |
| Vastei | Change or transition | book Ku-Vastei: The Needed Change, book The Sharper Tongue: A Jel Primer |
| Vastei-Sei | Ritual of Change | ESO/MW Jekka-Wass Vozei |
| Veesk | Ghost (taken from Veeskhleel') | Lore:Jel (uncited) |
| Veeskhleel | Literally, the Ghost People. Denoting Ghost-People tribe of Murkmire | book Tribes of Murkmire |
| Vexu-vit | Persnickety. Somebody who is fussy or particular | ESO/MW Xukas |
| Vim | Tongue (taken from "Vimleel") | Lore:Jel (uncited) |
| Voh-vastei | Apprentice | ESO/MW Iskenaaz |
| Vos | Stone | ESO/MW Xukas, ESO/MW Jaxsik-Orrn |
| Voskrona | Stone-Secret | book The Secret Stone Guardians |
| Voss | (meaning not stated) | ESO/MW Shuxaltsei |
| Vossa-satl | An organ/bagpipe-like instrument popular in Murkmire, played with live frogs of various species. | book On Playing the Frogs |
| Wamasu | Roughly translated as big-mouthed reptile of blood lightning | Kynes Challenge: A Hunters Companion |
| Wasseek | Bright | book Tribes of Murkmire, ESO/MW Famia Mercius |
| Wasseek-Haleel | Bright-Throats | book Tribes of Murkmire, ESO/MW Famia Mercius |
| Waxhuthi | A type of vulgar interjection, when used in context it seems to mean "dammit | Keyes, Greg. The Infernal City. Del Rey , ESO/MW Shuxaltsei |
| Wazeithi | (meaning not stated) | ESO/MW Famia Mercius |
| Wo | Speak; swallow (see kuhupwo - "mouth-talk", nisswo - "nothing speaker", and Ree-An-Wo - "Swallowed Grove | ESO/MW Xukas, ESO/MW Ajim-Jaa, ESO/MW Swallowed Grove |
| Wuju-ka | (meaning not stated) | ESO/MW Dradeiva |
| Wuthilul | Translates into Mere-Glim. An Argonian name | Keyes, Greg. The Infernal City. Del Rey  |
| Wutulm | Legend, used to describe a person | ESO/MW Jaxsik-Orrn |
| Wuxa | (meaning not stated) | ESO/MW Jekka-Wass Vozei |
| Xajhuthi | Dangerous | Kynes Challenge: A Hunters Companion |
| Xal | Sacred | book EGT, book The Sharper Tongue: A Jel Primer |
| Xal Ithix | Sacred [unknown]. a settlement in Shadowfen, named after the nearby ruins. | ESO/MW Xal Ithix |
| Xal-fek | Sacred plant. Fourteen plants considered sacred to the Black-Tongue tribe | ESO/MW Waku-Mat |
| Xal-Krona | Sacred colossal, also called Argonian Behemoth. | book The Sharper Tongue: A Jel Primer, ESO/MW Dust-On-Scales |
| Xal-thtithil | Sacred egg | ESO/MW Kassandra |
| Xal-toh | Sacred secret | ESO/MW Jee-Lar, book The Journal of Margus Derius |
| Xal-uxith | Sacred nest. Where Argonian eggs are tended to | book Keshu: From Egg to Adolescence |
| Xal-vastei | Sacred change. Created at Xinchei-Konu monument | book The Sharper Tongue: A Jel Primer |
| Xanmeer | Large pyramidal structure made of stone (“hard-nest”) | Lore:Jel (uncited) |
| Xeech | Nut or seed; the second month of the Argonian calendar | book The Sharper Tongue: A Jel Primer, book The Seasons of Argonia |
| Xeech'ki | Seed doll. A wood figurine typically carved by members of Bright-Throat Tribe, depicting local animals or tiny Argonians | book Tribes of Murkmire |
| Xhu | Yes | Keyes, Greg. The Infernal City. Del Rey  |
| Xhuth | A type of vulgar interjection (also spelled "xuth") | Keyes, Greg. The Infernal City. Del Rey , ESO/MW Ajim-Jaa, ESO/MW Ukatsei |
| Xilso | center, central) | ESO/MW Seekxilts |
| Xinchei-Konu | An ancient Argonian calendar. Also refers to the monument constructed for it | ESO/MW Jekka-Wass Vozei |
| Xiniss | An Argonian village in Black Marsh | book Teeba-Hatsei |
| Xit-Xaht | An Argonian tribe which resides in the Ruins of Mazzatun | ESO/MW Xit-Xaht |
| Xochipalli | Presumably the name of a poisonous plant found in Murkmire | ESO/MW Empty Nest |
| Xouch | Bee | ESO/MW Letters from the War: Mead! |
| Xoxoctic | Presumably the name of a poisonous plant found in Murkmire | ESO/MW Empty Nest |
| Xul | Death or pertaining to death | book The Sharper Tongue: A Jel Primer |
| Xul-Axith | Death-[unknown]. An ancient city made of black stone found in Black Marsh | book Lost Tales of the Famed Explorer |
| Xul-mota | Death-hunt. A challenging hunt for a dangerous beast | ESO/MW Bolu |
| Xul-Thuxis | Snake-Means-Death City. Literally death snake, an ancient Argonian city in northern Murkmire | ESO/MW Xul-Thuxis |
| Xul-vaat | Grave-stake. A stake pierced through a dead Argonian, telling a story of their life | ESO/MW Jaxsik-Orrn, ESO/MW Grave-Singer Ki-At |
| Xulneihavu | (meaning not stated) | ESO/MW Shuxaltsei, ESO/MW Contraband V |
| Xulomaht | Deceased; the twelfth month of the Argonian calendar | book The Seasons of Argonia |
| Xulunaht | Possibly killing, massacre (from xul) | book Meet the Character - Bastian Hallix, ESO/MW Shuxaltsei |
| Zaht | (meaning not stated) | book The Fruit and the Stone |

Covered: UESP Lore/Online/Arena/Morrowind/Oblivion pages named above; story/lore, story/design/text, quests/86. Skipped: ESO dialogue text, the two novels themselves (UESP summaries only), Imperial Library (UESP API sufficed), Project Tamriel map names.
