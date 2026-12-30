# Puzzle-box dungeons, hard-but-fair puzzles, several solutions: research for the dungeon guide rewrite

**Overruled (owner, chat, 2026-12-30):** we design on the assumption that the player dies often, with or without a sign beforehand, and plays stretches again from a save. Any rule below that asks for warnings, safe first meetings, or cheap failure is what the sources say, and isn't ours. Three things are ours: how easily a place kills follows its danger band, a trap can always be spotted though it's very hard, and nearly every dungeon ends with a short one-way way out.

Date 2026-12-29. Scope: parts A to D of the brief. Not repeated: BOTW chemistry, 4-step teaching, three solutions, puzzle families, TOTK temples' fault (all in docs/research/dungeon-design/zelda-and-physics-puzzles.md).

## How sources are marked

- **FETCHED** = page opened this session. The fetch tool returns a model summary of the page, so a quoted phrase is as that summary gave it, not checked against raw HTML.
- **PDF** = file downloaded and read as text by me (Grant 2025 and Traynor 2024 slides).
- **SNIPPET** = search-result text only; page not opened.
- Several key primary sources (Boss Keys videos and their transcripts, zeldadungeon.net, Game Informer's link-between-worlds page, itch.io, BGG) returned HTTP 403, so Brown's own words are second-hand. See "Could not reach".

## What the repo already says (read first)

- docs/design/dungeon-design.md (4901 words) sections 3 (shape) and 4 (puzzles) cover: loops back to seen places, one landmark per level, wings changing each other, "Never stuck", 5-step teaching, two-or-three answers, "state plain from the middle", a part table of what Skyrim can do.
- docs/research/dungeon-design/dark-souls.md line 11 admits the Boss Keys Dark Souls video "was not watched". Nothing in the repo (grep: boss keys, jaquay, lock-and-key, three clue, cycle, obra, baba, eagle, sandship) covers the material below.
- **Confirmed**: loops, "never stuck", wings change each other, state visible from the middle (Water Temple, as Brown-derived sources below also say of hubs).
- **Missing, and what this report adds**: (1) a graph vocabulary (locks, keys, branching) with which to design and audit a dungeon; (2) a list of loop and level-connection techniques; (3) how to make a puzzle hard by insight rather than step count; (4) anti-guessing and hint rules; (5) how several build routes stay worth taking.
- **One doc to edit**: docs/design/dungeon-design.md. Add the graph to section 2 or 3 and the difficulty and routes rules to section 4. No new file.

---

## A. How a whole dungeon works as one puzzle

### A1. Mark Brown's graph language and what he concluded

| Claim | Source and status |
|---|---|
| Brown reduces each dungeon to a graph of rooms, keys (diamonds), locked doors (squares), boss doors; the diagram "display[s] both physical connections and the locks/keys", so backtracking shows | Boris the Brave, https://www.boristhebrave.com/2021/02/27/lock-and-key-dungeons , FETCHED |
| Definition: "A lock is something that stops further progress by the player, and a key something that enables that progress." Keys may be items, upgrades, passwords, event flags. A soft requirement "only encourages the player to proceed in a certain way" and can be bypassed | same page, FETCHED |
| Strong dungeons help the player "build a mental map through backtracking and branching paths" | Kotaku summary of Brown's last episode, https://kotaku.com/an-in-depth-look-at-breath-of-the-wilds-divine-beasts-1822234173 , FETCHED |
| Final episode: BOTW Divine Beasts remove small keys, "the series staple that breaks dungeons into a sequence of challenges"; they are "freeform but occasionally poor at showing the player what to do next"; few remember rooms in them, many remember the Forest Temple's main chamber | same Kotaku page, FETCHED |
| Link's Awakening set the boss-key / item-gates-the-boss formula; Key Cavern has nine keys for eight locks | search result, SNIPPET only |
| Twilight Princess: "almost all of the dungeons in Twilight princess use a central T-shaped design": hub, clear one side, win an item that opens the other, finish. Less open than the old games, but the plain structure leaves room "to introduce some more complex ideas into this simple mix later on", e.g. the Lakebed rotating staircase | Game Informer, https://gameinformer.com/b/news/archive/2017/01/21/latest-boss-keys-video-dives-into-the-intricate-simplicity-of-twilight-princess-39-dungeons.aspx , FETCHED |
| Link Between Worlds: tackling dungeons in any order "affected the designs of the dungeons themselves"; because a solution did not have to be reused across visits, dungeons were simpler | Game Informer, https://gameinformer.com/b/news/archive/2017/09/16/see-how-a-link-between-worlds-39-dungeons-broke-new-ground-in-this-video.aspx , FETCHED (paraphrase of Brown) |
| Majora's Mask: Stone Tower "encourages exploration of the space itself rather than a mad dash from point A to point B"; Great Bay is about learning how the water flows | Nerdist, https://nerdist.com/article/legend-of-zelda-majoras-mask-dungeons-deconstructed-in-boss-keys/ , FETCHED |
| Wind Waker reading of Brown: "Short and fat graphs have lots of branches and backtracking"; skinny graphs are linear. Good dungeons make players "find the path" rather than "follow the path". An item not used to solve any puzzle in its dungeon is a weakness; Tower of the Gods forces an order that "could have been non-linear" | Hyrule University blog (a fan, not Brown), https://hyruleuniversity.wordpress.com/2017/11/04/dungeon-design-in-the-wind-waker/ , FETCHED |
| Brown's Boss Keys is a series of public notes made while replaying every Zelda; graphs show branches off the critical path plus locks and keys | search summary, SNIPPET |

I did not obtain Brown's own definition of "find the path v follow the path"; the only statement is the fan blog above. Treat it as the fan's reading.

### A2. Dormans: mission graphs and cycles

- **Mission v space.** Dormans and Bakkes (IEEE TCIAIG vol 3 no 3, 2011) use the Forest Temple to show a level has a *space* and a *mission* that are independent but related; grammar rules turn a linear mission into locks and keys with branches. Source: https://research-portal.uu.nl/en/publications/generating-missions-and-spaces-for-adaptable-play-experiences/ and search summary, SNIPPET. A mission graph is "a dependency diagram that drops physical layout" and shows "where choices converge" (Boris the Brave, FETCHED).
- **Unexplored cycle model** (Game Developer, https://www.gamedeveloper.com/design/unexplored-s-secret-cyclic-dungeon-generation- , FETCHED). A level starts as one loop between start and goal. The two arcs are gameplay, not distance. Patterns on it, all quoted from the page:
  1. Risk and reward: "One could be longer with fewer enemies, while the other is shorter but with significantly more monsters."
  2. Direction: "you can only take one path in each direction, or both provide valid paths."
  3. Lock loop: "the player takes path A to the goal, only to discover a locked door", loops through B to find the key, returns by A.
  4. Nested: "a second lock and key cycle injected into one of the existing paths."
  5. Split path: "a new split path is added into another segment of the map."
  Lock and key facts on the same page: keys reusable or consumed; locks permanent, temporary, relockable by a switch, or one-way (collapsing bridge); a *non-conditional* lock needs no key but is harder (lava crossed with an immunity potion); **unsafe locks** may have no guaranteed solution and belong off the main path; "Most maps contain only a couple of embedded cycles."
- **Cycle types by name.** Boris the Brave says the game has 24 cycle types and names only three: ThreeLeverHub (goal behind three keys placed at random, a guardian at the door), Hub (easy loop, guarded exit), Lake (the loop is the shore of a large central lake, a freer roaming feel); the plain one is "two alternative routes [to] the goal, each with a different set of obstacles". Minor cycles are "short detours from the main cycle... often including more keys and obstacles". Cycles "only control the main flow". Cycles make one-way doors easy, which "cut[s] down on player backtracking". https://www.boristhebrave.com/2021/04/10/dungeon-generation-in-unexplored/ , FETCHED. The other 21 are **not published in anything I reached**; a 12-cycle tabletop adaptation exists (https://sersavictory.itch.io/cyclic-dungeon-generation, 403).

### A3. Jaquaying: the twelve techniques (The Alexandrian)

Source: https://thealexandrian.net/wordpress/13103/roleplaying-games/xandering-the-dungeon-part-2-xandering-techniques , FETCHED. Quotes are as returned.

| # | Technique | What it does |
|---|---|---|
| 1 | Multiple entrances | "an immediate strategic choice as they approach"; hidden ones add a loop across the surface |
| 2 | Loops | "the basic building blocks for non-linear dungeons" |
| 3 | Multiple level connections | "each additional connection you draw between levels creates new looping paths" |
| 4 | Discontinuous level connections | an elevator from level 1 to level 3 |
| 5 | Secret and unusual paths | collapsed tunnels, trap drops, submerged passages, not only hidden doors |
| 6 | Sub-levels | smaller or harder levels that are "boulevards of discovery or elaborate shortcuts" |
| 7 | Divided levels | a level that "cannot be completely traversed without going through the levels above or below it" |
| 8 | Nested dungeons | two complexes linked at chosen points |
| 9 | Minor elevation shifts | confound the assumption that stairs mean a new level |
| 10 | Midpoint entry | enter in the middle, so the first question is up or down |
| 11 | Non-Euclidean geometry | may move players between levels unnoticed |
| 12 | Extradimensional spaces | superimpose areas in one geographic space |

Page's aim: the dungeon is more complex than its map suggests, so players "read their surroundings and make real choices".

### A4. Room-by-room machines (what each does, what makes it good)

Wiki facts are from zeldawiki.wiki (FETCHED). "What makes it good" lines marked *mine* are my reading, not a source's.

| Dungeon | The machine | Why it works |
|---|---|---|
| **Eagle's Tower** (Link's Awakening) | Round, many floors, pits dropping to lower floors. Throw a heavy iron ball at four support pillars on floor 2 (switch blocks and obstacles make each pillar harder to reach); a short cutscene drops floor 4 onto floor 3, opening more rooms and the boss arena (https://zeldawiki.wiki/wiki/Eagle%27s_Tower). Brown: in all other Link's Awakening dungeons rooms are "littered with obstacles that you can't bypass"; this is the only multi-floor one and "makes really good use of this fact" (snippet only). | *Mine:* the whole building is the puzzle: the player's action changes the building's own shape, so earlier floors rebuild into new routes. |
| **Stone Tower Temple** (MM) | Light Arrows (found midway, after the Garo Master) flip the whole temple; "Each room flips on its own"; in the inverted half "most of the rooms will turn into large chasms due to the new position of the sky", so Deku Link (flight) becomes essential; Goron crosses lava, Zora swims, Hylian handles light (https://zeldawiki.wiki/wiki/Stone_Tower_Temple). | A single midpoint item doubles the dungeon. The same rooms are visited again as new problems. |
| **Great Bay Temple** (MM) | "numerous Water valves that are part of an extremely complex network of pipes"; valves power water elevators (yellow reaches most areas, red reaches the lever that inverts the flow, green reaches the boss); Ice Arrows freeze water and enemies into platforms (https://zeldawiki.wiki/wiki/Great_Bay_Temple). Page does not give the colour logic of the currents. | Brown's point: the player's task is learning how the water flows (Nerdist, FETCHED). |
| **Ancient Cistern** (Skyward Sword) | Upper floors a "serene, Water-themed Temple"; "lower level is an ominous abyssal underworld"; Whip works switches that raise and lower the central statue; a statue falls on the lower area after the Blessed Idol is taken (https://zeldawiki.wiki/wiki/Ancient_Cistern). Trivia on the page: based on The Spider's Thread, paradise above, hell below. | One vertical axis carries the story, the colour and the difficulty. |
| **Sandship** (SS) | Timeshift Stone in the centre mast; its field covers "the entire ship and the surrounding area"; Link alternates past and present to reach generators, free the crew in the brig, get the cabin key then the control-room key (https://zeldawiki.wiki/wiki/Sandship). The page does not list which rooms differ. | The dependency chain is a story (generators, crew, cabin, control room). |
| **Snowpeak Ruins** (TP) | Three-floor mansion, goal the bedroom on floor 3; ice blocks block routes, broken first with cannons, then the Ball and Chain; Yeta is ill and unintentionally misleads Link about the Bedroom Key, sending him for a pumpkin, then cheese, which Yeto turns into soup that heals; the map comes from talking to Yeta, not a chest (https://zeldawiki.wiki/wiki/Snowpeak_Ruins). | Hints and healing come from people, not chests; the dungeon is a home. |
| **Arbiter's Grounds** (TP) | The wiki page I reached was the BOTW place; the dungeon page 404'd. **Not covered.** | |
| **Lakebed Temple** (TP) | "mostly centered around the transport of water from its sources to dried rooms"; the central staircase "must be rotated in order to move streams of water from one side of the Dungeon to the other"; boss reached only by "fully raising the water level in the central room" (https://zeldawiki.wiki/wiki/Lakebed_Temple). | A simple T-hub with one rotating central object (Brown's T-shape note above). |
| **Forest Temple** (OoT) | Switches "twist entire hallways in an unnatural manner"; four Poe sisters steal the flames of four torches in the main room; each one found frees a route or item; Boss Key reached by an arrow into an Eye Switch in the Stone Tower (https://zeldawiki.wiki/wiki/Forest_Temple_(Ocarina_of_Time), first 100,000 characters only). | Main chamber is the memorable hub (Kotaku, above). |
| **Spirit Temple** (OoT) | Two wings, child west, adult east; first adult visit is blocked (hole too small, block too big); child gets Silver Gauntlets, which the adult needs; Master Quest: going through the first half backwards as an adult makes a chest with the small key appear (https://zeldawiki.wiki/wiki/Spirit_Temple_(Ocarina_of_Time)). | The dungeon is one place seen in two states; the return is the key. |
| **Swamp Palace** (ALttP / ALBW) | ALttP: a switch in the Light World's ruins drains outside water and floods the palace's first room. ALBW: rotating structures set each room's water level; the Big Key platform needs the water raised, the Blue Mail needs the south room lowered (https://zeldawiki.wiki/wiki/Swamp_Palace). | One room's level is another room's key. |
| **Sky Keep** (SS) | Eight rooms; terminals slide the building's rooms "much like a Sliding Puzzle", completed in nearly any order; six rooms echo earlier dungeons; "some terminal moves can be combined to skip the Earth Temple room" (https://zeldawiki.wiki/wiki/Sky_Keep). | The layout itself is the lock. A sequence-break is allowed and found. |
| **Hyrule Castle** (BOTW) | "can be accessed at any point after exiting the Great Plateau"; crowded with strong foes; Hylian Shield inside (https://zeldawiki.wiki/wiki/Hyrule_Castle, first 100,000 characters). Brown: Hyrule Castle covered in the last Boss Keys episode (Kotaku). Room logic not reached. | |

Cross-checks against the "state plain from the middle" rule: Eagle's Tower (cutscene), Swamp Palace (room levels), Lakebed (central staircase), Stone Tower (flip) all alter *the whole building*, and each has a single central object or event that reports state.

### A5. Metroidvania gating and soft-lock audit

- Upgrades are a key type that act on the character, "often favoured by Metroidvanias" (Boris the Brave, FETCHED).
- Dormans's "unsafe locks" (A2) are the audit term: a lock with no guaranteed solution is placed off the main path.
- Prey: lead designer Ricardo Bare says "don't just put a locked door with a key" and the team made sure "players will never be stuck in an area due to not having a specific power" (SNIPPET and Game Developer, FETCHED partially: https://gamedeveloper.com/design/designing-i-prey-i-s-sci-fi-space-station-to-be-like-a-mega-dungeon- ).
- No source reached gives a published soft-lock audit procedure. The graph itself is the audit: every lock reachable from a key that is reachable without that lock; mark one-way edges and check each far side.

### Rule we could use (A)

1. Draw every dungeon as Brown's graph before building it: rooms, keys, locks, one-way edges, branches. A skinny graph is a corridor; a short fat one is a puzzle box.
2. Build from one main loop; embed one or two lock cycles inside it; give every one-way door a loop that returns past it.
3. Each dungeon has one "building-changes" event (flip, flood, collapse, slide, two ages) at about its middle, after which old rooms ask new questions.
4. Apply Jaquays techniques 1 to 7 by checklist: two entrances, three loops, two level links, one discontinuous link, one secret route, one divided level.
5. Every key item is used inside its own dungeon at least three times.
6. Audit: any lock with no guaranteed key is off the main path.

---

## B. Shrines and trials as idea sources

Sources: Zelda Universe lists (FETCHED) https://zeldauniverse.net/features/breath-of-the-wild-best-shrine-designs/ and https://zeldauniverse.net/features/the-10-absolute-hardest-ancient-shrines-in-breath-of-the-wild/ ; Screen Rant https://screenrant.com/zelda-botw-hardest-shrines-puzzles-ranked-difficult/ ; Nerd Stash TOTK https://thenerdstash.com/top-10-hardest-tears-of-the-kingdom-shrines-ranked (all FETCHED). Rankings are fan opinion and disagree; the "trick" column is as those pages state it.

| Shrine (game) | Idea | Trick or insight | Transferable to Skyrim? |
|---|---|---|---|
| Shee Venath / Shee Vaneer (BOTW) | Two shrines, one puzzle | A constellation on the floor is solved by the arrangement set up in the *opposite* shrine | Yes: knowledge carried between two places, no tool needed |
| Keo Ruug (BOTW) | Rows of numbered circles toggled with spheres | Count the constellations on the far wall; place a sphere in the circle of that number on both sides | Yes: the answer is in the room, but as a count not a picture |
| Kiah Toza: Master the Orb (BOTW) | Guide an orb through a broken machine | Magnesis, Stasis and Cryonis combined; "everything is put to good use here" | Partly (needs physics we lack) |
| Takama Shiri: Dual Purpose (BOTW) | Electrified metal slabs | "Each new set of giant metal slabs is two puzzles in one": current must flow *and* you must stay safe | Yes: one object, two jobs |
| Rinu Honika: Block the Blaze (BOTW) | Flame jets lining a path | Two metal blocks as a buffer | Idea only |
| Etsu Korima: Path of Light (BOTW) | Dark, hazardous space | "any amount of damage he takes, no matter how minor, is deadly" | Yes: an unforgiving hazard rule |
| Hila Rao: Drifting (BOTW) | Flooded rooms with tulips | Touching one flower ruins the run | Yes |
| Sharo Lun: Blind Spots (BOTW) | Riding hanging blocks past hazards | Keep moving to the safe side | Partly |
| Labyrinth shrines Tu Ka'loh, Qaza Tokki, Dila Maag (BOTW) | Mazes with dead ends, malice pools, monsters | Shortcuts run along the upper walls; ground level holds chests | Yes: a maze with an upper layer |
| Ketoh Wawai: Shrouded Shrine / Typhlo Ruins (BOTW) | Pitch-dark forest and ruins | Follow the way bird statues' beaks point and light the torches to make landmarks; a Hinox wears the orb that raises the shrine (zeldawiki.wiki/wiki/Typhlo_Ruins, FETCHED) | Yes: darkness as navigation by remembered landmarks |
| Korgu Chideh: Stranded on Eventide (BOTW) | Stripped of all inventory, no saving, storms | Scavenge weapons, food, high ground; attack the Hinox from uphill and roll bombs downhill | Yes: a "proving ground" |
| Trial of the Sword (BOTW) | 54 floors in three sets; "stripped of all of his Weapons, Shields, Bows, Arrows, Armors, Materials and Foods"; runes allowed, champion abilities not; clear each floor; rest stops with a pot and fairies; fully reset if you leave (zeldawiki.wiki/wiki/Trial_of_the_Sword, FETCHED) | Endurance and theme change every five or so floors | Yes: stripped-gear trial with rest stops |
| Mayausiy (TOTK) | Block-pattern gimmick | "It isn't necessarily obvious that this is what you need to do": hours lost in the first room (Nerd Stash) | A warning, not a model: the insight was hidden, not deep |
| Riogok (TOTK) | Balance the force of turning cogs and motors with built contraptions | "serious engineering skills" | Needs build tools |
| Orochium (TOTK) | A labyrinth, then steering a ball | Layout is the difficulty | Maze + payload |
| Proving Grounds: Mayachideg, Zakusu, Sifumim (TOTK) | Lose gear; fight constructs with little | Patience; Zakusu is reached by snowboarding down a mountain | Yes |
| Mirro Shaz, Katosa Aug, Myahm Agana, Chaas Qeta (BOTW) | Mini golf with Stasis; mini golf with a mallet; tilt-maze with the gyroscope; Guardian Scout duel | Difficulty is control precision or combat timing, not insight | Counter-example: this is the "hard because fiddly" kind to avoid |

Note on rankings: Screen Rant ranks Mirro Shaz #1, TheGamer #10 (search result, SNIPPET): the hard ones that people agree on are the ones where something is taken away (gear, light, safety) or where a knowledge link spans two places.

### Rule we could use (B)

1. Every dungeon has at least one piece of knowledge that is *carried between two rooms or two places* (the Shee Venath pair).
2. One room per dungeon takes something away: light, gear, the way back. Give rest stops with a heal in a long gauntlet.
3. A hazard rule of "no hit allowed" belongs in a short optional room only.
4. A "hard" room that is hard by fiddly control (mini golf, tilt maze) is not hard by insight: leave it out.
5. Each object serves two jobs (Takama Shiri).

---

## C. Making puzzles hard without making them obscure

### C1. What each designer said

| Designer / source | Statement (FETCHED unless noted) | Technique |
|---|---|---|
| Jonathan Blow, IndieCade talk | Create a situation, examine its "truth", build from that; the no-self-crossing rule for The Witness came from "exploration, not from a top-down decision"; he tests mechanics against every object in the world so the rules stay consistent (https://gamedeveloper.com/design/indiecade-inside-jonathan-blow-s-puzzle-design-process) | Puzzles are consequences of a rule set, not tricks |
| Arvi Teikari, Baba Is You | "every level would at least try to incorporate some new interaction or feature of the game system"; "A very large part of the game's testing process has been eliminating alternative solutions that aren't interesting enough" (https://www.redbull.com/ng-en/baba-is-you-interview). Gamedeveloper: cut levels where "a showcased interaction could be bypassed" or whose solution was "overly specific and needing too many supporting rules"; levels "very easily become overwhelming as the number of initially-active rules increases"; he "reverse-engineered a level that required the use of that interaction" (https://www.gamedeveloper.com/design/designing-i-baba-is-you-i-s-delightfully-innovative-rule-writing-system). A solo designer goes blind to difficulty (search result, SNIPPET) | Two-rule interaction per level; test by forcing an interaction; kill boring bypasses; count active rules |
| Patrick Traynor, Patrick's Parabox (GDC 2024 slides, PDF) | "Enumerate mechanic pairs (Clone+Empty, Clone+Eat...)"; "Find an interaction and force it"; "Things almost happen moments"; "364 shipping puzzles, over 600 unused drafts"; "One heuristic of a good puzzle system: Number of puzzles you can make in it." Playtesting: video with narration, fresh non-expert players, batches of 1 or 2, "about 15 full-game video playtests", "Did not reach diminishing returns!"; "Small bumps -> big hurdles" | Pair-matrix of mechanics; discard 60 percent of drafts; playtest on video |
| Elyot Grant, Islands of Insight (GDC 2025 slides, PDF) | "Maximize the density of Eureka Moments" ("Sudden, pleasureful, fluent, confident feelings of understanding"); "Puzzles are tiring!... Variety is key: logic, observation, navigation, memory, music"; forward design: pick rules, "Put a clue in the grid", "Deduce everything you can", repeat to a unique solution, back up on contradiction; "One solution per puzzle, reachable with logic alone"; hint system: a human tester solves it and "We record the order in which the grid cells are filled in"; hint highlights the earliest step the player has not made, or the earliest mistake; "If a generator makes 50% great puzzles and 50% garbage, consider NOT improving it" (generate and curate); "Our human puzzle team outperformed the generators" | Design from the front (the order the solver meets the steps); recorded-solution hints |
| Elyot Grant, "30 puzzle design lessons" GDC 2021 | Page confirms the talk (https://gdcvault.com/play/1027306/30-Puzzle-Design-Lessons-From), but the 30 lessons were not reached (video behind login). A third-party summary attributes "Be cautious with red herrings" and "Create a deductive solution rather than one that's reliant on brute force" to Grant's lessons (https://library-sigma-mauve.vercel.app/details/game-design/puzzles/Puzzle-Design , FETCHED, secondary) | |
| Matthew Van Deventer, Taiji | "the best puzzles are the ones that have a strong idea at the core"; state it in one sentence; top-down rarely works; experimental is "mostly down to luck"; forwards is "the most powerful technique" but can give "paint by numbers"; "Just because you can fully specify every tile in the solution doesn't mean that you must" (https://taiji-game.com/2022/02/23/84-how-i-design-puzzles/) | One-sentence core idea test |
| Lucas Pope, Obra Dinn | Fates "validated only in sets of three" (Wikipedia via search, SNIPPET); Film Stories: this "blocks most trial-and-error" and each confirmation tells the player which unverified entries must be wrong; "a reasonable amount of blindly fishing for answers" remains (https://filmstories.co.uk/features/exploring-return-of-the-obra-dinns-rule-of-three/ , FETCHED). Earlier build validated in twos (TCRF, SNIPPET) | Confirm in batches; tell the player nothing per guess |
| Outer Wilds | Knowledge is the only reward; "it requires several pieces of knowledge to access"; clues "contain hints about how to find the Curiosity's other Clues"; death costs "virtually zero"; playtesters were uneasy without an assigned objective, so a curator question eases them in (https://rigdern.github.io/a/learning-about-learning/learning-design-insights-from-outer-wilds/) | Knowledge as the key; a clue points to its siblings |
| Tunic | Manual pages gated by a constructed script and found out of order; "A full-screen tutorial popup feels deeply invasive"; hint strength scaled to how critical a mechanic was; "People like to experiment"; final "golden path" puzzle: "if you know, you knew", only a light hint that it exists (Game Developer https://www.gamedeveloper.com/road-to-igf-2023/how-tunic-weaves-wondrous-unknowable-worlds-inspired-by-inscrutable-nes-manuals FETCHED; golden path via search, SNIPPET) | Grade hints by importance; leave the final secret optional |
| Alan Hazelden (A Good Snowman Is Hard to Build) | Prototype in PuzzleScript "before writing any game code, testing that the mechanics allowed for interesting puzzles"; many levels optional, a hard tail for returners (https://gamedeveloper.com/design/q-a-a-good-snowman-is-hard-to-build). Hazelden says designers push players toward frustration rather than boredom (search result, SNIPPET) | Mine the mechanic first; optional hard tail |
| Ron Gilbert via Gamedeveloper | "backwards puzzles": the solution is found before the puzzle, leaving a pile of items and no purpose; lock-and-key puzzles invite "trying every item in their inventory until they stumble upon the correct one"; "it's vital that the game educates the player when something they're trying is not working"; "Everything the player needs to solve a puzzle should be presented to them some way in the game" (https://www.gamedeveloper.com/design/a-study-into-puzzle-design) | Failed attempts must say why |
| Filfre (adventure games) | Good puzzles "reasonably soluble by any reasonably intelligent, careful player"; Hero's Quest: "Virtually every puzzle in the game admits of multiple approaches"; optional puzzles may push "the boundaries of fairness" for hardcore players; "thinking holistically instead of in terms of set-piece roadblocks"; choke points "should be used sparingly"; a fair puzzle "can be comfortably solved in stages" (https://www.filfre.net/?p=3696) | Put the unfair-hard puzzle only on optional ground |
| Jesse Schell's ten principles (secondary summary) | Includes "Give a sense of solvability", "Parallelism lets the player rest", "Hints extend interest", "Give the answer" (https://library-sigma-mauve.vercel.app/details/game-design/puzzles/Puzzle-Design , FETCHED, secondary) | |
| Riven/Myst | Rand Miller: puzzle games need "clever puzzles" and "an engaging world for those puzzles to live"; Myst's complaints were "that it was both too hard and too easy" (search results, SNIPPET). No room-level material reached | |
| Jim Crawford, Stephen Lavelle, Jon Ingold, La-Mulana | Nothing usable reached. Lavelle: PuzzleScript, and one blog that his puzzles are "filtered and curated over the course of dozens of playtests" (SNIPPET) | |

### C2. Techniques that raise difficulty by insight, not step count

Drawn only from the sources above; none says "step count is bad", so the ordering is my synthesis and marked so.

| Technique | Source for the mechanism |
|---|---|
| **Two rules meet** (one level, one new interaction) | Teikari; Traynor's mechanic-pair matrix |
| **Take something away** (light, gear, stat sight) | Shrines table: Typhlo, Eventide, Trial of the Sword |
| **Knowledge spread over space** (answer in another room or place) | Shee Venath; Outer Wilds clue web |
| **Count-not-picture clue** | Keo Ruug |
| **Two jobs for one object** | Takama Shiri |
| **State of the whole building changes** | Stone Tower, Sky Keep, Swamp Palace |
| **Many active rules at once** raise difficulty fast; limit them | Teikari ("overwhelming as the number of initially-active rules increases") |
| **Confirmation in sets, not per guess** | Obra Dinn |
| **Unique solution reachable by logic alone** | Grant (grid puzzles) |
| **Optional hard tail** | Hazelden, Filfre (Hero's Quest) |
| **Failed tries explain themselves** | Gilbert via Gamedeveloper |
| **More steps** | Game Developer "A study into puzzle design" (not Brown): multi-step puzzles are hard to tell apart from "doing something they think is right but it's not the solution": added steps hide feedback rather than adding insight |

Brute-force prevention that has a source: sets of three (Obra Dinn); a deductive solution (Grant, secondary); one solution reachable by logic (Grant). Skyrim has no hands-on hint button, so hint grading (Tunic scaling, Grant's earliest-step hint) must be built into level layout: the clue for step N is visible from step N-1.

Playtesting difficulty (sources): fresh non-expert players, video with narration, batches of 1 or 2, watch the entire video before changing anything, "Did not reach diminishing returns" after about 15 (Traynor); the solo designer goes blind to difficulty (Teikari, SNIPPET); a human solves it and the order is recorded (Grant). Elyot Grant's puzzle database includes "Difficulty rating" and "Testing, timing, and playback" (slides).

### Rule we could use (C)

1. Every puzzle room has a one-sentence core idea (Taiji) written in the sheet.
2. A dungeon's puzzles are built by pair-matrix: list the dungeon's mechanics, pick pairs, write one room per pair; keep 40 percent of drafts.
3. Harder means one more *rule interaction*, never more steps of the same kind.
4. Cap active rules in a room at three.
5. Answers carried between rooms by a count, a position or a colour, not a picture of the lock.
6. A failed attempt shows what it did (a stone that sinks half way, a lamp that flickers), so brute force teaches.
7. A final secret is optional, lightly hinted, and a reward not a gate.
8. Fresh playtesters on video, one or two at a time, watched whole before changes.

---

## D. Several solutions by build

| Source | What it says (FETCHED unless noted) | Lesson |
|---|---|---|
| Warren Spector, Deus Ex postmortem (https://www.gamedeveloper.com/design/postmortem-ion-storm-s-i-deus-ex-i-) | "there should always be more than one way to get past a game obstacle. Always." Harvey Smith: "Problems will have multiple solutions. Locations will be reachable in several ways." What went wrong: "Multiple solutions falling out of our simulation didn't happen as often as we'd hoped... We just didn't have a deep enough simulation"; workaround: designers planned separate routes, "a 'skill' path past problems, an 'action' path and a 'character interaction' path"; recommends "a rich but limited tool set that can be used in a variety of ways" over many one-off solutions; skills were designed so "Players would always know, with absolute certainty... whether they could succeed"; "the utter lack of tension in our skill and augmentation use" (Gabe Newell); fixed with "consumable resources and time passage, all tied to skill level" | Plan three routes by hand; make skill use cost something (time, consumables) |
| Harvey Smith, Dishonored (https://www.gamedeveloper.com/design/-i-dishonored-i-s-harvey-smith-player-choice-is-paramount-in-design) | Wants "multiple solutions, multiple stylistic approaches, and multiple moral compasses"; contrasts with gating abilities by level, which is easier; his way is "much more expensive and much harder, but it ensures it's fluid". Search summary: no "stealth corridor"; routes are blended into the environment; "never locking [players] out of interesting areas" (SNIPPET) | Routes live in the one space, not separate tracks |
| Ricardo Bare, Prey | "think of this as a living, dynamic world, where there are tons of solutions possible"; "don't create puzzles, create challenging environments"; players never stuck for lack of a power; shortcuts for those with rarer powers (Game Developer, FETCHED + SNIPPET) | Rarer skill buys a shortcut, not entry |
| Larian, BG3 | "n+1": at least 24 ways Shadowheart can hand the MacGuffin to a plot-ignoring player (SNIPPET); the article body was not reachable. Adam Smith: "Our ambition is certainly to make failure more interesting" (SNIPPET); programmer says the philosophy is to "fuel and reward player creativity" (SNIPPET) | Failure should open something |
| The Alexandrian: Three Clue Rule (https://thealexandrian.net/?p=7985) | "For any conclusion you want the PCs to make, include at least three clues"; "If the PCs have access to ANY three clues, they will reach at least ONE conclusion"; "That doesn't mean that they're guaranteed to find or correctly interpret every single clue" | Redundant clues for one conclusion; any three leads open one path |
| Jaquaying (A3) | Multiple entrances and loops give "a strategic choice"; secret routes "reward curiosity and exploration" | Routes by structure rather than by skill alone |
| Morrowind and Skyrim lockpicking | A GameRant piece (SNIPPET) says Morrowind had no door that could not be unlocked with high enough skill; Skyrim lock complaint: "Any kind of lock can, in theory, be unlocked by a very low-level character with enough lockpicks to spare" (SNIPPET, forum). Fan opinion only | Pure lock skill makes locks decorative |
| Looking Glass (SNIPPET) | System Shock's range was "more confusing than exciting"; Thief narrowed to stealth only | Too many routes can confuse; shape them |

Arx Fatalis, Daggerfall design statements, System Shock's own designers on this point: **not reached**.

### What follows from the evidence for our four questions

- **Stopping the lockpick trivialising the rest.** No source describes a measured fix. Spector's route: make skill use cost time or consumables (the Deus Ex revision). Brown/Dormans: a lock that is an *obstacle on a route* is one of several locks; the picked door must still lead to a room whose own problem remains (Jaquaying: more entrances, not more keys).
- **Routes of comparable worth.** Prey: the rare-power route is a shortcut. Dishonored: routes in one space and nobody is locked out. Source evidence for equal rewards was not found.
- **Avoiding must-have skills.** Prey (never stuck for lack of a power); Dormans "unsafe locks" off the main path; Three Clue Rule (≥3 leads to a conclusion).
- **Paying each build.** Deus Ex's three planned paths (skill, action, character interaction). No source gives a pay table.

### Rule we could use (D)

1. Every main-path obstacle has three planned routes by role: one for the puzzle-solver, one for the skilled build (lock, climb, swim, spell, speech), one for the fighter. The puzzle route is never the slowest or poorest.
2. A build's route never skips the room's *problem*; it re-poses it. A lock opens into the next hall, not the vault.
3. A rare skill buys a shortcut or a second loop; no skill is required to finish.
4. A skill route costs something that scales (time, picks, noise), so it has tension.
5. Use the Three Clue Rule: three separate clues for every answer; any three clues in the dungeon give at least one way on.
6. Never place a route that a plain fight cannot finish.

---

## The 15 most useful non-obvious lessons

See the return message; they are in this order: (1) cycles beat trees, with unsafe locks off the main path; (2) lock/key graph as audit and design tool; (3) one-way doors cut backtracking; (4) T-shaped hub plus one rotating object; (5) the midpoint item that re-poses the same rooms (Stone Tower); (6) the building changes itself (Eagle's Tower, Sky Keep); (7) carried knowledge between two places (Shee Venath); (8) taking something away makes a hard room, fiddly control does not; (9) Obra Dinn sets of three; (10) Baba: kill uninteresting bypasses and cap active rules; (11) Parabox: enumerate mechanic pairs, 600 unused drafts; (12) Grant: recorded-solution earliest-step hint; (13) Tunic: hint weight scaled to importance; (14) Spector: plan three routes by hand and make skills cost; (15) Prey: rare power buys shortcut, never entry.

## Recommendations

1. Edit docs/design/dungeon-design.md only. Add a "graph" step to section 2 (order of work) and a "harder by insight" list to section 4. Evidence: the doc has neither, grep found no Boss Keys, Jaquays, cycle or three-clue text anywhere in the repo.
2. Not taken up: three routes by role (puzzle, build, fight). That is how immersive sims work. The owner's rule is that a puzzle is essential and has no way round (2026-12-29).
3. Add a graph audit to the place check: every lock has a reachable key, every one-way edge has a far-side exit (the doc already says "Never stuck", so only the tool is missing).

## Could not reach

- Mark Brown's Boss Keys videos and any transcript (amara.org, zeldadungeon.net: HTTP 403 by WebFetch and curl). So "find the path v follow the path" has no primary source, and the series conclusions come from Kotaku, Game Informer and fan summaries.
- Dormans's complete list of Unexplored cycle types: only three named in Boris the Brave. The itch.io 12-cycle adaptation: 403.
- Elyot Grant's "30 puzzle design lessons": talk listing only; video and notes behind login or 403 (BGG).
- Arbiter's Grounds (dungeon) page: 404. Forest Temple page: last 46,000 characters not read. Hyrule Castle (BOTW) room logic not read.
- Patrick's Parabox article text (empty clipping): used the slides instead.
- Jim Crawford, Stephen Lavelle talks, Jon Ingold, La-Mulana, Arx Fatalis, Daggerfall design statements, System Shock designer statements, Larian's n+1 article body, Prey GDC talk: not reached.
- Deus Ex postmortem on lockpicking balance beyond the quotes shown.
