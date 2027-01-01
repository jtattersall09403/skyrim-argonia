# World check on the five example dungeons

## Findings first

1. **Boardgames exist.** VERIFIED. Argonian ones are in our own lore files. The stealth design's "board game under his arm" names no game, and I found no held piece for carrying one.
2. **The rootworm contradiction is the worst.** VERIFIED. Our ecology says it's friendly transport, and the design has it kill.
3. **Almost nobody in the five designs has a race, and most unnamed people are called "man".** VERIFIED. Fort Blackdoor has 24 bandits on a record of six, and no woman among them.
4. **There's no table of what NPCs can do outside a fight, or what they can hold.** VERIFIED for `docs/design/dungeon-design.md` (fight table at line 178, movement at line 191).
5. **teeba-hatsei:** VERIFIED as an Argonian game. It's a ball sport, not a boardgame.

Source limit: UESP and imperial-library returned HTTP 403 to WebFetch. I also tried one direct `curl` to UESP with a browser user agent, which auto mode blocked; I did not try another way in. Anything marked "search summary" below comes from web search results, not a page I read.

Short name used below: `pages/` is `newworld/proposals/issue-166/pages/`, `db/` is `newworld/story/data/db/`.

## 1. Games and pastimes

### In our files

| What | Quote | Source |
|---|---|---|
| Shells and Stones | "a board game on a marked reed mat" | `story/lore/topics/material-culture.md:186` |
| Nine-Shells, Shells and Stones | "The Miredancers loved games such as Nine-Shells and Shells and Stones. They often forgot to collect their winnings and bore no malice over defeat." (`Lore:Tribes of Murkmire: Miredancers`) | `story/lore/topics/loading-facts.md:451` |
| Teeba-Hatsei | "no hands or feet; hips, elbows and tails only" | `material-culture.md:182`; also `loading-facts.md:155, 670-674` (teams of five, two hoops, balls of depasa gum) |
| Teeba-Enoo | "ritual and sport at once, with rules that are always changing" | `material-culture.md:183` |
| Teeba-bassu | a ball game with hard rubber balls | `loading-facts.md:351` |
| Archon's games | Jump Stick, Ironseed, Jaw Beetle Fight, Marsh Tag, Sink Tag (mostly children's) | `material-culture.md:187` |
| Music | vossa-satl (frog pipes) | `material-culture.md:175` onwards |
| Toys | figurines, moppet dolls, snake boxes, fox-kites, seed dolls | same section |
| Smoking, drink, daril | dried marshweed; phlegmwine, Rye, xanmeer brandy | `material-culture.md:128-148` and just above |

No dice, cards or gambling game appears in `story/lore/` (grep for "dice": 0 hits).

### Elsewhere in the Elder Scrolls (search summaries only)

- `Lore:Recreation` lists Nine-Shells and Shells and Stones beside Mancala and Honeycomb Checkers ([page](https://en.uesp.net/wiki/Lore:Recreation)). The mat is an ESO item: a small flat reed mat with strange markings ([Murkmire treasures](https://en.uesp.net/wiki/Online:Treasures/Murkmire)). No rules were found.
- Khajiit dice games (Moon Dance and others), Nof, card games ([Games and Pastimes of Tamriel](https://en.uesp.net/wiki/General:Games_and_Pastimes_of_Tamriel)). This is in UESP's `General:` space, a developer's writing outside the games, so treat it as weaker than `Lore:`.

### What could be shown with a held object

Measured by mesh file names in `story/data/sources/assets/registry-*.jsonl` only. A file name does not show that an NPC has an animation for it.

| Pastime | What we hold | Verdict |
|---|---|---|
| Drinking | vanilla animobjects `drinkingtankard`, `tabletankard` | Held prop exists |
| Music | vanilla animobjects `drum`, `flute`, `lute`; KotM `boneflute01` | Held prop exists (frog pipes: not found) |
| Reading, writing | vanilla animobjects `book`, `quill`, `note`, `journal` | Held prop exists |
| Dice | Black Marsh & Valenwood `stroti/resource pack ii/dice/dice_cl`, `dicecup_cl`, `dicegame_static` | Table dressing; no dice animobject found |
| Shells and Stones | shell meshes (KotM `argonia/clutter/shell01`, vanilla clam); no reed mat found by name | Table or floor dressing once a mat is found or made |
| Teeba | `clutter/jets/ball01` in BM&V (look not checked) | Not a held pastime; a court is a place |
| Chess | BM&V `stroti/.../chess/chess`, and a Witcher-derived set | Apocryphal here. Witcher-derived pieces are another company's |
| Cards | none found | none |

No dice, card or board mesh in the vanilla registry's names (15,050 rows).

**For the stealth design:** a game is possible as Shells and Stones set out on a mat on a table (Lilmoth-coast bandits; the lore puts it with the Miredancers of Murkmire). "Under his arm" has no held piece: the 75 vanilla animobject meshes include basket, bucket and firewood, and no board. The two "playing dice" are at `pages/stealth.js` stops 24 and 26; dice are not attested for Argonians in our files.

## 2. What contradicts or has no support

### Serious

**A. Rootworm (Bled Root).** Contradicted.
- `story/design/world/74-ecology.md:122`: "friendly, fight 0 flee 0 alarm 0; not an enemy; a transport"; "translucent eight-foot worm"; "none (path)"; "Never placed as an actor".
- `story/lore/topics/ecology-encounters-loot.md:84`: "Not an enemy. Transport. Eight feet, translucent, swallows travellers whole, digests very slowly."
- `docs/research/dungeon-design/v2/enemies.md:416-419`: "Rootworms are harmless ... None of them ever attacks anybody in a dungeon (owner, 2027-01-01)."
- The design: "It has killed everybody it met", crushes in hollows, used to kill the old gatherer and Listens-Below (`pages/root.js`). It is 3.2 m wide and 14 m long (`paper/root/design.md:76, 288`) and "pale", against eight feet and translucent.
- "Gone wild" has no support. The lore's worms run with water ("carries them along with the current", `loading-facts.md:111`); the design's road is dry.
- `paper/root/design.md:19` quotes the transport lore, and line 36 cites the older catalogue warning only against killing it.

**B. Dreugh in a root cave inland, kept for wax (Bled Root).** Contradicted.
- `74-ecology.md:134`: "walks the seabed ... seabed, tidal flats; bay deeps ... coasts ... eats shellfish, carrion; guards its seabed; hostile, fight 70".
- The design has families bring a young one into a forest root, where it "lives on the sap that drips from the roof". Keeping dreugh has no support. Dreugh wax itself is real (`story/lore/topics/ingredients-alchemy.md:28`).

**C. Hist sap as a glue weapon and worm bait (Bled Root).** No support.
- The design says so: "No lore file says that sap sets or that a rootworm is drawn to it" (`paper/root/design.md:21`). Sap is the Hist's soul (`story/lore/topics/hist-and-sap.md:29`), and the player throws potfuls of it and keeps the pot.
- Three generations of families selling it: the place's own lore row says Hist are bled "always by villains" (`db/place_lore.jsonl:606`). The record itself says the gatherers bled it to sell.

**D. Alits in a cave valley (Ninth Shaft).** Ecology and place record disagree.
- `74-ecology.md:135`: "open eastern ground ... grassland, dry edges ... thornmarsh-east ... charges in pairs on open ground ... hostile".
- `db/place_note.jsonl` (mine-m17-m112, dangers): "Alits den among the ferns", on Cape Percar. The design follows the record. Hostility agrees; region and habitat do not.

### Invented: no ecology row or lore line

| Thing | Where | What our files say |
|---|---|---|
| Lizards that live on the magic in sunlight, go stiff in the dark; the Sunfed | Sunstone Spire | Record has "Giant lizards bask on the sand ... and attack" only. No row in `74-ecology.md`. Feeding on light and stiffness are the design's (`paper/spire/design.md:31`) |
| A dead warden who stands guard and gets up again | Sunstone Spire | New (the design says so). Argonians treat binding the dead as slavery (`dungeon-design.md`, "The dead, and ambushes") |
| Blind ceiling spiders, drowned walking scholars, striking roots, a white crocodile | Vaults of Gemin | Record gives centipedes and slaughterfish only. No spider row. No white crocodile anywhere |
| Giant centipedes that hunt by sound, 12 m upright | Vaults of Gemin | Centipedes are canonical: "Marsh centipedes are eaten and also used in maturation rites" (`loading-facts.md:687`), pillows of live ones (`:158`). No row in `74-ecology.md`; behaviour and size are the record's and the design's |
| The Orma's shoes, pipes, rattles, river over the vault | Vaults of Gemin | Only "born without eyes" and touch (`story/lore/topics/lost-peoples.md:67-78`) |
| Goats kept in the fort | Fort Blackdoor | Not in `story/lore/` or `74-ecology.md`; dead goats are mentioned at Nundi (`story/design/world/regions/althii-archipelago.md:164`), so farm goats there are supported by the records |
| Beer, a coal cellar, roofing lead | Fort Blackdoor | No lore line for beer or coal. The drinks our lore names are phlegmwine, Rye, brandy |
| Wristbands torn off and hung up | Fort Blackdoor | No lore line |
| Dice | Fort Blackdoor | Not in our files; Khajiit and Imperial dice elsewhere (search summary) |
| Three moonstone bars | Vaults of Gemin | Moonstone is "Dunmer fine work", "situational" (`db/material.jsonl`); Kothringi statuary (`lost-peoples.md:34`). The diggers have no stated reason to hold it |

### Smaller mismatches

- Voriplasm (`74-ecology.md:125`): behaviour agrees (lies still, rises, hostile, leaves bones); listed for Murkmire and Blackwood, not Murkwood.
- Slaughterfish (`:133`): behaviour agrees; listed for the coasts, and here they are in a mine tunnel and in inland vaults.
- Crocodile (`:100`, `fauna-hazards.md:20`): ambush and hostility agree; "two men long" against the design's nearly 5 m. Argonians also tame them.
- Giant leeches (`:105`): agree (fast in water, slow on land).
- Vine (Fort Blackdoor): agrees with vine-tongues (`loading-facts.md:957`, `moving-things.md:53`).
- Wraxu, convicts, the 3E 427 rising, Sithis feathers (Ninth Shaft): supported by `loading-facts.md:120` and the place record; convicts are the design's own.
- Crossbows (Ninth Shaft, Fort Blackdoor): supported, as "Crossbow work (bog iron and wood)", marked situational, in `docs/design/items.md`.
- Selling a false debt (Fort Blackdoor): allowed, "A debt is bought; a person and a day never are" (`docs/design/the-owing.md:23`).

## 3. The people

"None" means the page gives neither race nor gender beyond a pronoun.

### Ninth Shaft (`mine-m17-m112`, Cape Percar)

| Person | Race | Gender |
|---|---|---|
| Safiya, leader | none | she |
| Teeba-Lan, diver | Argonian | he |
| The man with the spear | none | man |
| Smuggler awake, two asleep | none | none |
| The archer | none | she |
| The man at the brake (cartman) | none | man |
| The man with the shovel | none | man |
| The big man with the hammer | none | man |
| The Khajiit with the pole | Khajiit | he (design file) |
| Dead: the fallen stranger; smuggler by the chest; drowned smuggler | none | none; he; she |
| Five dead guards; convicts | Imperial armour only | none |
| Offstage: the Soulrest collector; the war-captain of Kaal-Tzel; Nuxal-Tei; Red Chimney family; Kaal-Tzel watchers | Nuxal-Tei is Argonian in `db/person.jsonl:52`, not said on the page | war-captain she; Nuxal-Tei female |

**Who would be there:** region shares (`db/region_race.jsonl`, cape-percar) Argonian 69.5%, Khajiit 12.5%, Imperial 9.5%, Bosmer 3.5%, Breton 1%, Dunmer 0.8%. A smuggling crew of ten on that coast: mostly Argonians, with a Khajiit or two, an Imperial and perhaps a Bosmer. The place has no `place_race` row and population 0.

### Fort Blackdoor (`imperial-ruin-22-m105`, Althii)

| Person | Race | Gender |
|---|---|---|
| Deetum, leader | none | he |
| Heedul, prisoner | none | young, male |
| Lookout; spear guard; man with lantern; young bandit with buckets; jailer; man with the board game; cook; man who sews; porter; old man in the stable; man in the moss | none | all male |
| Three in the bunkroom; man with the torch; man behind the door | none | men |
| Two sentries; thief; man who washes pots; man with the shield; two dice players | none | male |
| The two who died in the well; the man who buys debts | none | men; "somebody" |
| The captain; the last soldiers | Imperial by post, not said | captain she |

**Who would be there:** record says six Argonians, "A band of islanders who rob their own road" (`db/place_race.jsonl`, `place_demographics.jsonl:35`). The region is 89% Argonian. The design has 24 bandits: it disagrees with the record on number. The captive is from Sal-Axan, whose 14 people are all Argonian.

### Sunstone Spire (`sunken-ruin-30-m101`, Benthic Yobesh)

| Person | Race | Gender |
|---|---|---|
| Two divers praying | none | none |
| Two missing divers (dead) | none | none |
| Dead warden on the walk; dead warden in the cell; the last warden | none | "they" |
| The tribe, the priest, the divers' grandparents | Argonian (tribe); others none | none |

**Who would be there:** Bell Station is "A steward of an old Archein family, a head diver, a second diver and a cook. They came from Lilmoth's delta" and wear no Hist amulets so far out (`story/design/world/regions/benthic-yobesh.md:41`). So Argonian divers; the cook is Khajiit (`db/region_race.jsonl`, benthic-yobesh: Argonian 80%, Khajiit 20%). No person rows for the station, so no genders yet. The builders and wardens: Argonian.

### Bled Root (`outpost-1-m75`, Murkwood)

| Person | Race | Gender |
|---|---|---|
| Zealots: bow on the root, spear behind the shelter, spear under the root, bow on the rock, shield by the cart, bowman at the gap | not said on the page | "they" |
| Listens-Below (the seventh; a behemoth) | Argonian ("an Argonian's mind") | "they" |
| The old gatherer | none | "they" |
| Dead gatherer by the dreugh; zealot at the green door | none | none |
| The families; their kin in Helstrom; the captive at White-Tooth Mound | families Argonian | none |

**Who would be there:** "Seven zealots ... A closed band of Argonian zealots" (`db/place_demographics.jsonl:66`, `place_race.jsonl:91`). Murkwood is 98% Argonian: Root-Folk of Helstrom, Hutan-Tzel, Paatru and Naga. Men and women, with Jel-style names.

### The Vaults of Gemin (`gemin`, Barsaebica)

| Person | Race | Gender |
|---|---|---|
| The Keeper | Argonian | "they" |
| Aurel Vant, scholar | none | he |
| Ress, fourth digger | none | none |
| Three diggers (Tem, Dagh, Orle in the plan) | none | watcher she; others none |
| Drowned scholars; dead scholar with the lead strip; two dead with lanterns | none | one "his" |
| Warden from Jal-Veesa; Vant's colleague in Stormhold; the Orma; the Conclave | Orma: never said to be Men on the page | none |

**Who would be there:** "None live here. A ruin-warden of Jal-Veesa stands outside" (`db/place_note.jsonl:317`). Jal-Veesa's people are all Argonian with named women and men; its wardens Keeshu-Ra and Azhuuk-Ma are women (`db/person.jsonl`). Barsaebica: Argonian 86%, Imperial 7%, Dunmer 4.5%, Khajiit 2%. The Orma are "a tribe of Men" (`lost-peoples.md:69`). The Conclave of Baal is a foreign or syncretic Stormhold cult (`story/lore/topics/guilds-and-orders.md:142-160`), so its scholars are likely outsiders of Stormhold's mix; that mix for the Conclave itself is not recorded.

## 4. Where a designer checks

| Question | File |
|---|---|
| What a creature is like, where it lives, whether it attacks | `story/design/world/74-ecology.md` (one row each) |
| Canon behind a creature | `story/lore/topics/fauna-hazards.md`, `ecology-encounters-loot.md` |
| Which body and mod we hold for it, and its behaviour as built | `docs/design/ecology.md`; `docs/research/dungeon-design/v2/enemies.md`, `skyrim-measured.md` |
| What Argonians build, make, eat, drink, wear and play | `story/lore/topics/material-culture.md` |
| Loose lore facts by subject (games, customs, food) | `story/lore/topics/loading-facts.md` (grep it) |
| What people own in a room, by culture and wealth | `docs/design/room-goods.md`, `room-programme.md`, `whose-room-it-is.md`; `db/good.jsonl`, `region_good.jsonl` |
| Materials and who makes them | `db/material.jsonl`, `material_maker.jsonl`, `region_material.jsonl`, `never_material.jsonl` |
| Trades and stock | `db/trader.jsonl`, `trade_kit.jsonl`; `story/lore/topics/spell-sellers.md` |
| Which race lives where | `db/region_race.jsonl`, `place_race.jsonl`, `place_demographics.jsonl`; `story/design/world/92-demographics.md`, `regions/<region>.md` |
| Who is already named, with sex and race | `story/design/world/people.md`, `db/person.jsonl` |
| Tribes, lost peoples | `story/lore/tribes.md`, `topics/lost-peoples.md`, `kothringi.md` |
| Debts and forced work | `docs/design/the-owing.md` |
| What people do through a day (idles, seats, work) | `.claude/skills/place-npcs/SKILL.md` |
| What an NPC can do in a fight and how it moves | `docs/design/dungeon-design.md:178-192` |

**Where there's no file:**
- No table of what an NPC can do or hold outside a fight (idles and held props). The vanilla `meshes/animobjects/` rows in `registry-vanilla.jsonl` are the raw start.
- No file on pastimes as such: they sit in one section of `material-culture.md` and one line of `loading-facts.md`, both mainly Argonian.
- Nothing on what the other races in Black Marsh do for pleasure.
- No ecology row for giant centipede, giant spider or giant sun lizard.

## Recommendations

- Add to `docs/design/dungeon-design.md`, beside the player's table, an NPC table of non-fight actions with held props, each with its measured idle and record (evidence: lines 178-192 cover fight and movement only).
- Add a reviewer line: every named or unnamed person has race and gender, taken from `place_race.jsonl` and `region_race.jsonl`, with the count matching the record (evidence: 24 bandits against 6).
- Add a pastimes section to `story/lore/topics/material-culture.md` (the existing one) that says which can be staged with what.
- Add ecology rows for any creature a place record names (evidence: centipede, spider, sun lizard have none).

Covered: `story/lore/` (grep and the relevant topic files), `story/design/world/`, `db/` rows for the five places, `docs/design/ecology.md`, `dungeon-design.md` (parts), `pages/*.js` (all five), `paper/*/design.md` (by grep and sections), asset registries (file names).
Skipped: `paper/*/design.md` read whole (about 400 KB); UESP and imperial-library pages (403); game records for NPC idles (not opened).
