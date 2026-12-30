# Puzzles and physics traps: what Zelda, Half-Life 2, Dark Messiah and Arx do

**Overruled (owner, chat, 2026-12-30):** we design on the assumption that the player dies often, with or without a sign beforehand, and plays stretches again from a save. Any rule below that asks for warnings, safe first meetings, or cheap failure is what the sources say, and isn't ours. Three things are ours: how easily a place kills follows its danger band, a trap can always be spotted though it's very hard, and nearly every dungeon ends with a short one-way way out.

Evidence for [the dungeon guide](../../design/dungeon-design.md), gathered from the web on 2026-12-28. What our own game can do is
[moving things](../skyrim/moving-things.md)'s to say.

## What the writer needs first

1. Breath of the Wild makes puzzles from a few rules that hold everywhere, not from one-off contraptions.
2. A lesson comes first without danger, then harder, then twisted, then proved (Mario's four steps; Valve's training and testing).
3. Nintendo asked for three solutions for every shrine and dungeon. These are three ways of solving it, and none of them skips it: a shrine can't be finished unsolved.
4. The complaints are: too few puzzle ideas, too easy, the same shape for every temple (several jobs in any order), forced motion controls, and water layouts that confuse.
5. For long, interlocked dungeons Zelda's newer temples are a weak model (Den of Geek, below). The older water dungeons give the idea of one state that changes the whole building.

Live docs that already cover part of this: `docs/research/places-of-wonder.md` (Breath of the Wild as open-world place making; its Q18 is the three-solutions quote, confirmed here on the Famitsu page), `docs/design/places-of-wonder.md` (lines 193-198, what a place record may promise), `docs/research/skyrim/moving-things.md` (what Skyrim can move). This file adds puzzle and dungeon method. It judges nothing about Skyrim. Each "Machinery" line says what a game must do for that puzzle, to be checked against moving-things.md.

Marks: quotes are copied from the page fetched. "[snippet]" means only a search summary was seen.

## 1. Multiplicative gameplay and the chemistry engine (GDC 2017)

- Daniel New, reporting Fujibayashi, https://www.thumbsticks.com/gdc-17-breaking-conventions-breath-of-the-wild :
  "“It’s not a stretch to say that the objects that made up these puzzles were made specifically for those puzzles,” says Fujibayashi. “This, of course, allows us to fine-tune and polish the gameplay experience, but unfortunately it requires a lot of resource.”"
  "The intention was to make the game so that objects react to the player’s actions, and the objects themselves could also influence each other."
  "“In this simple setup there was only one rule: there’s a simple goal, can you reach it?”"
- Daniel New, reporting Dohta, https://www.thumbsticks.com/gdc-17-breath-of-the-wild-science-lies :
  "“Creating puzzles with solutions that reference the way the real world works can help players solve them instinctively,” says Dohta. “And so, we decided to develop a chemistry engine.”"
  "Elements can change the state of materials – for example, leaves on tree can burn and disappear."
  "Elements are able to change each other’s states – for example, fire disappears when in comes into contact with water"
  The same article announces three rules and prints two. GamesBeat's third (materials do not change each other's states) is [snippet] only.
- Marshall Honorof, https://www.tomsguide.com/uk/us/zelda-breath-wild-design,news-24586.html : "Fire, water, and ice are “elements” whereas trees, rocks, characters and weapons are “materials."
- Takizawa, via Daniel New, https://www.thumbsticks.com/gdc17-designing-zelda-breath-of-the-wild/ : "“One of our goals was to have the art intuitively suggest possible physics and chemistry gameplay based on the player’s own experiences in the real world.”"
- Example: in the 2D pitch prototype the player could shake trees with wind, roll logs into a river and light arrows through flames (Honorof, above).
- Rule: give materials a small set of states that change the same way everywhere, and make each material look like what it does.
- Machinery: every movable or burnable object carries a material tag; fire, water, ice, wind and electricity act on tags, not on named objects.

## 2. Rules that work the same everywhere

- Dohta, https://www.thumbsticks.com/gdc-17-breath-of-the-wild-science-lies : "“In our various experiments there was one thing that we noticed: if you unify your game world with a set of consistent physics rules, the player will come up with ideas all sorts of things they want to try,”"
- Fujibayashi, Ask the Developer, Nintendo, https://www.nintendo.com/sg/interview/totk/05.html : "We once had a place with stacks of crates that couldn't be moved, but we decided to make them movable because we knew our players would definitely be disappointed if they couldn't move them. Since then, for any objects we don't want players to move, our designers have put ropes around them or covered them with a cloth to symbolize that they can't be moved."
- Same page: "By the way, we've placed a lid on every single unbreakable jar. (Laughs)"
- Bryant Francis on Takayama, https://www.gamedeveloper.com/programming/how-nintendo-did-the-impossible-with-tears-of-the-kingdom-s-physics-system : "Everything in Tears of the Kingdom needed to be physics-driven. Gears. Gates. If it could move, it couldn't be rigid." Objects moved by animation had infinite mass and broke against physics ones.
- Example: a gate meant to open with a block on a switch can also be propped open with the block while the player stands on the switch (Ozzie Mejia, https://www.shacknews.com/article/139210/zelda-totk-gdc-2024-panel-recap ).
- Rule: whatever looks movable moves, and whatever does not move shows why.
- Machinery: one look-to-behaviour vocabulary (rope = fixed, crack = breakable) used in every dungeon of every culture.

## 3. Teach, test, combine, twist

- Koichi Hayashida (Nintendo), interviewed by Christian Nutt, https://www.gamedeveloper.com/design/the-structure-of-fun-learning-from-i-super-mario-3d-land-i-s-director :
  "First, you have to learn how to use that gameplay mechanic, and then the stage will offer you a slightly more complicated scenario in which you have to use it. And then the next step is something crazy happens that makes you think about it in a way you weren't expecting. And then you get to demonstrate, finally, what sort of mastery you've gained over it."
  "It's very similar to a narrative structure that you find in four-panel comics. Something that's talked a lot about in Japanese manga, for example, is a phrase, kishoutenketsu"
  "we would start with a very clear concept on a stage and it would be maintained through"
- Jay Stelly (Valve), slides, https://cdn.fastly.steamstatic.com/apps/valve/2006/GDC2006_PhysicalGameplayInHL2.pdf (text extracted from the PDF, spacing restored): "Game design can be reduced to training and testing". Tools for training: "By example / Clues then deduction / Cliche / Explicit test (assertion) / Sandbox / toy / experiment / Practice / Forced choices". Obstacles to training: "Combat / Peril / Basically anything that forces the player to make decisions". "Make it clear that it's ok to experiment or fail". "Having a skill or piece of knowledge interact with another increases the value of both". "Each piece of skill or knowledge must have value or get cut from your game".
- Game Developer report of the same talk, https://www.gamedeveloper.com/design/post-gdc-physical-gameplay-in-i-half-life-2-i- : "their testing showed that the learning rate diminished if the player was put under any type of pressure during training time or, even worse, exposed to any sort of peril or even combat situations." And of the first gravity gun areas: "enemies were relatively weak, and there were lots of items to encourage testing the gun's performance."
- Justin Reeve on Breath of the Wild, https://www.gamedeveloper.com/design/breath-of-the-wild-s-montessori-method : "Inviting players to experiment with different possibilities through harmless trial and error, these all typify the Montessori approach to learning. Players even get their lost hearts back at the end."
- Example: Owa Daim shrine, one tool (stop time on an object) used on a turning slab, then on a rolling boulder while climbing, then to launch a boulder out of the way (https://zelda.fandom.com/wiki/Owa_Daim_Shrine , wiki editors).
- Rule: each dungeon takes one mechanism, shows it, tests it, combines it with an older one or with danger, then turns it round once.
- Machinery: a room order; no special engine work.

## 4. More than one answer, and improvised answers

- Fujibayashi, Famitsu, April 2017, https://www.famitsu.com/news/201704/21130695.html : "“解法がひとつだけ”というのはやめようと思っていたので、ダンジョンや試練の祠を作るときに、プランナーに｢解法は絶対に3つ作ってね｣とお願いしました。ですので、祠のネタを決めるときに解法を聞いて、サッと3つ出てこないものはボツにしています。" My translation: we meant to stop having one solution, so we asked planners for three for every dungeon and shrine, and dropped ideas where three did not come quickly. Takizawa adds that making three sometimes produces a fourth by accident.
- Nintendo interview, denfaminicogamer English, https://news.denfaminicogamer.jp/english/170609b : "So it is okay that the player clears the stage by just climbing up the wall or the foot of the mountain." and "In order to make a “LOZ” puzzle, you need to control the Physics Engine, instead of letting it control things."
- Ask the Developer, https://www.nintendo.com/sg/interview/totk/05.html : "We'd rather our players surprise us by creating something we've never even thought of." and "Because once we define how we want players to play the game, it ends up becoming more and more linear."
- Example: Myahm Agana shrine (tilt a maze to roll a ball into a socket). The tray can be flipped and the ball rolled across its flat underside, or the whole thing skipped with bombs and shield surfing (https://zelda.fandom.com/wiki/Myahm_Agana_Shrine ). Mitch Vogel on finding this, https://www.nintendolife.com/news/2021/04/feature_breaking_shrines_was_maybe_the_coolest_thing_about_zelda_breath_of_the_wild : "It totally changed the way I approached Shrines from that point forward"
- Also Vogel: another shrine's last door opened by laying metal weapons as a wire, with no battery.
- Rule: fix the goal and its conditions (a weight here, a flame there), not the object that satisfies them.
- Machinery: triggers that test a physical condition (any mass, any fire, any conductor) instead of one keyed item; anything a quest needs has a floor under it so no improvised answer can skip its story state.

## 5. Physics puzzle families

| Family | Example and source | General rule | Machinery |
|---|---|---|---|
| Weights on plates | Yah Rin shrine, "A Weighty Decision": "a series of scales, which must be weighted down with metallic objects [...] in order to raise Link to higher points" (zelda.fandom.com/wiki/Yah_Rin_Shrine). Daka Tuss: a metal bowl is carried to press a switch under water (zelda.fandom.com/wiki/Daka_Tuss_Shrine) | The player sees the pan and finds his own weight | Plate that reads total mass on it; movable bodies; a moving partner pan |
| Floating things | Half-Life 2, Water Hazard: push barrels into the water and put one under the ramp, three times (portforward.com/games/walkthroughs/Half-Life-2/Chapter-4-Water-Hazard.htm: "Now grab the blue barrel and put it under this." "Repeat this two times more.") | Air under a thing lifts it | Buoyancy on loose objects; a hinged ramp they can push |
| Rolling balls | Ha Dahamar: ice pillars steer a rolling orb down a wall "similar to a pinball machine" into a socket (zelda.fandom.com/wiki/Ha_Dahamar_Shrine) | The player edits the slope, gravity does the rest | Rolling rigid body; placeable stops; socket trigger; ball respawn |
| Burning ropes and leaves | Shae Mo'sah: "When you burn the leaves, the stone barrel" falls; put it on the switch (thonky.com/zelda-breath-of-the-wild/shrine/shae-mosah). The rope-cut version is [snippet]. Naboris has a chest "suspended by a rope" that Link can detach | Fire or a cut releases something heavy | Burnable and cuttable holders; a body that becomes loose; fire spread |
| Wind | Wind Waker's Wind Temple: a tall shaft crossed with a leaf used as sail and fan (zelda.fandom.com/wiki/Wind_Temple). Lightning Temple: remove sandstone to free an updraft (Alana Hagues, nintendolife.com/guides/zelda-tears-of-the-kingdom-lightning-temple-walkthrough-all-puzzle-solutions) | Moving air carries the player or a load, and can be blocked or freed | Force volume; glide or lift for the player |
| Metal conducts | Dako Tah: "position the four metal cubes in the water so that they conduct the electric current from the green power sources to the switches" (zelda.fandom.com/wiki/Dako_Tah_Shrine) | The player closes a circuit with anything metal or wet | Connectivity test across touching conductors |
| Water up and down | Ocarina of Time Water Temple: a song at marked walls sets the level and opens parts of the building from a hub (zelda.fandom.com/wiki/Water_Temple). Lakebed: water is moved between rooms to drive wheels; a turning central stair redirects it (zelda.fandom.com/wiki/Lakebed_Temple). Great Bay: valves power water lifts, then the flow is reversed (zelda.fandom.com/wiki/Great_Bay_Temple) | One state of the whole building changes which rooms are open | Water surface that moves or per-room water; swimming; saved state; a map that shows the state |
| Counterweights and lifts | Keh Namut: an ice pillar under one end of a balanced slab raises it (zelda.fandom.com/wiki/Keh_Namut_Shrine). Lever and lift case in Valve's slides: "I want this plank to be stable enough to support the player, but only until he reaches this point" | Make one side heavier or prop it | Hinge or slider with mass; a floor that carries the player |
| Pendulum | Kamatukis: swing a pendulum to knock balls into holes; "If you fail and the ball rolls off, hit the obelisk to reset the ball and stop the pendulum from swinging." The writer calls it luck and trial and error (Sam Chandler, shacknews.com/article/136035/kamatukis-precise-strike-zelda-totk) | Timing and force; keep the tolerance wide | Constrained swinging body; repeatable physics; reset control |
| Mirrors and light | Lightning Temple: stand a mirror on a stone so the beam reaches the main chamber and opens a door (Hagues, above) | The player routes a visible line | Beam that bounces off movable mirrors; light-sensitive trigger |
| Stored force | Mirro Shaz: freeze an orb, strike it a set number of times, it flies to a socket; "The Shock Switch resets the Ancient Orb if the goal is missed." (zelda.fandom.com/wiki/Mirro_Shaz_Shrine) | A visible charge, then release | Impulse control on a body; reset |

## 6. Divine Beasts and temples: a building that is a machine

- Why they exist, Fujibayashi, Nintendo Power podcast, transcribed by Mike Scorpio, https://miketendo64.com/2017/12/23/interview-zelda-devs-on-shrines-and-divine-beasts/ : "we thought maybe for this game, we could incorporate a big dungeon and perhaps one that moves or one that incorporates a gravity movement system" and "something that could be seen from afar".
- Ruta: the player moves the trunk, which pours water, to reach five terminals (https://zelda.fandom.com/wiki/Divine_Beast_Vah_Ruta ). Rudania: tipping the whole beast from the map "will change the orientation of its interior and exterior and allow Link to reach areas he could not previously before." (.../Divine_Beast_Vah_Rudania). Naboris: three drums are turned to bring rooms and circuits into line (.../Divine_Beast_Vah_Naboris). Five terminals each, any order, then the control unit and boss.
- Fire Temple, Alana Hagues, https://www.nintendolife.com/guides/zelda-tears-of-the-kingdom-fire-temple-walkthrough-all-puzzle-solutions : "We've numbered the locks on each map in the order we completed them in. However, you can complete each of them in any order you want." Five locks, five storeys, minecart tracks between floors with switches that change the route.
- Water Temple: four faucets (Samuel Tolbert, https://inverse.com/gaming/zelda-tears-of-the-kingdom-water-temple-walkthrough-guide-faucet-mucktorok ), with higher jumps inside. Wind Temple: five locks on a flying ship (William Parks, gamerant.com). Lightning Temple: four batteries (Hagues).
- Regional variety, Ask the Developer, https://www.nintendo.com/sg/interview/totk/03.html : "We’ve made dungeons unique to their respective environments" and "The four Divine Beasts were the dungeons in the last game, and they shared similar designs. This time, the dungeons are huge and each carry their own regional look and feel".
- Matthew Byrd against, https://www.denofgeek.com/games/tears-of-the-kingdoms-dungeons-disappointment/ : "Each objective is typically found at the end of a path, and each of those paths is usually available to you at the start of the dungeon." and "those paths typically do not cross or interact with each other in meaningful ways. At times, it almost feels like you’re completing a series of Shrines rather than working your way through an elaborate structure."
- Rule: one great machine the player drives gives a dungeon its identity; free order of locks makes the wings separate unless the machine links them.
- Machinery: whole-structure rotation needs rooms, objects, water and actors to turn together; a substitute is a room that turns, or doors and floors that swap between states.

## 7. Older water dungeons and their faults

- Aonuma on Ocarina of Time, Game Informer, https://gameinformer.com/b/news/archive/2009/11/29/aonuma-apologizes-for-water-temple : "the heavy boots, that all the time you had to visit the inventory. I" (the page's quotation; the apology's full wording, "very sorry about that. I should have made it much easier to switch to the heavy boots", is [snippet] here).
- Aonuma, 2026, quoted by Jim Norman, https://nintendolife.com/news/2026/11/i-had-some-overdue-homework-ocarina-of-time-remake-features-more-water-temple-tweaks : "When I designed the Water Temple all those years ago, I wanted to create an experience where simply being underwater was fun." and "The sounds change, and it feels like you’re in a completely different space."
- The 3DS remake added a quick boots toggle and lines on the walls leading to the water switches; the newest version marks water levels on the map (zelda.fandom.com/wiki/Water_Temple). Great Bay is "infamous among some players for its confusing layout and water current-mechanics".
- Rule: a whole-building state needs a hub from which the state can be seen, cheap switching, and guide marks to each switch.
- Machinery: saved water or power state; wayfinding marks; no menu step to change how the player moves.

## 8. Shrine size and minutes

- Fujibayashi (Scorpio transcription, above): "so we thought perhaps one Shrine is maybe 10 minutes." and "perhaps making long, big dungeons, but that would take long, and players would dedicate their time too long in the dungeons"
- Count: planned about 116, shipped 120 (repo, `docs/research/places-of-wonder.md:50`).
- Aonuma, to Mike Diver, https://www.vice.com/en/article/a-conversation-with-zelda-veteran-and-breath-of-the-wild-producer-eiji-aonuma/ : the small shrines were added "to strike a balance, between this extremely large (over)world that you’re exploring, and these goals and objectives to explore within that."
- Example: Ha Dahamar is one idea, one reward chest, one monk.
- Rule: a side puzzle is one idea of about ten minutes; a main dungeon is several of them inside one machine.
- Machinery: none.

## 9. Korok seeds: small puzzles in the open

- Types (wiki editors, https://zeldawiki.wiki/wiki/Korok_Seed_Puzzle ): "there will be a gap where a Rock should be. Link must find the Rock nearby and place it where it belongs in the Pattern." "Link must dive into the water through the ring" "Link must move a Boulder from a hole in the ground onto a nearby stump" "place the correct Food" in trays at stone statues. Also lone rocks in odd places, pinwheels that raise balloons, timed races.
- Fujibayashi, via Ryan Meitzler, https://www.dualshockers.com/breath-of-the-wild-korok-seeds/ : "simply placing rocks somewhere isn't intriguing or challenging enough to be rewarding"
- Rule: a small oddity in the landscape that reads at a glance, solved in under a minute, with a small sure reward.
- Machinery: proximity or object-position triggers; hidden reward; one saved flag each. 900 of them drew a grind complaint [snippet, gamesradar].

## 10. Feedback, goal seen first, reset, cheap failure

- Goal first: "there’s a simple goal, can you reach it?" (Fujibayashi, section 1). Valve: give training by example before the test (section 3).
- Sound of success: Ask the Developer, https://www.nintendo.com/sg/interview/totk/02.html : "We intended to keep iconic sounds from the previous title, such as the sounds that play when you obtain an item or solve a puzzle."
- Stuck: "the music in the Shrines would slow down if players started to get stuck on a solution." (Mejia, Shacknews, above).
- Lost objects: reset switches (Mirro Shaz, Kamatukis, above).
- Cheap failure: section 3 (Montessori article; Stelly's slide "ok to experiment or fail").
- Valve's last slide: "Plan for failure cases and be sure to ask, \"is this failing as a result of desirable gameplay?\"" Listed failures: "Objects stuck in each other / Not settling / Valid for physics invalid for game design / Simulator explodes".
- Rule: show the goal before the means, confirm each step with sound and motion, and give every loseable object a reset.
- Machinery: camera or layout sight line to the goal; respawn point per key object; reset lever; a sound and a visible change per trigger.

## 11. Half-Life 2, Dark Messiah, Arx Fatalis

- Stelly's slides: "Differentiate the product by depth of gameplay integration, not incremental simulator features or quality". "Physics is reasonably intuitive, but doesn't \"just work\"". "I want to break this object on collision". Design limits for Half-Life 2 included that physics must work with core combat and extend core puzzles, with breakable objects for the crowbar.
- Rule: physics earns its cost when the same object is puzzle part, weapon and cover.
- Machinery: thrown-object damage, breakables, enemies using cover.
- Dark Messiah, Tom Cross, https://www.gamedeveloper.com/game-platforms/analysis-paradoxes-in-i-dark-messiah-of-might-magic-i- : "I can frost the ground near a ledge, fire, or wall of spikes (which are, unsurprisingly, everywhere in Dark Messiah) and kick enemies into and over the slick ground." and "Rope arrows turn every room and chasm into a playground"
- Chris Thursten, https://www.pcgamer.com/dark-messiah-of-might-and-magic-is-still-a-brilliant-murder-sim : "Don’t forget to cut ropes to activate environmental traps. These messages imply the experience of the playtester who aimlessly hacked and slashed from encounter to encounter, and the horrified developers who watched them ignore all of the systems"
- Rule: traps the player turns on enemies need a verb that pushes enemies into them and rooms built round it, or players ignore them.
- Machinery: knockback on a button; hazards that hurt enemies; cuttable trap releases.
- Arx Fatalis, Jeremy Peel, https://www.pcgamer.com/how-arkanes-passion-for-sims-overcame-all-the-odds : "Nothing was simply for show, but meticulously simulated". The page gives no puzzle method; no quote on its rope or lever puzzles was found.

## 12. What players and critics faulted

| Fault | Evidence | Rule against it |
|---|---|---|
| Few puzzle ideas repeated | Vogel: "Far too quickly I noticed the handful of shrine puzzles used and could blast through them." | Count the mechanisms per region and per dungeon |
| Temples all one shape | Byrd, section 6 | Wings must cross and change each other |
| Same look | Takizawa's own remark that the Divine Beasts "shared similar designs" (section 6). No separate article on shrines looking alike was found | Each culture's mechanisms look like that culture |
| Too easy | Byrd: "most of Tears of the Kingdom’s dungeons are painfully easy." Stuart Glover, https://gamingbolt.com/the-legend-of-zelda-tears-of-the-kingdom-10-things-fans-dislike-about-it : "Utilising items littered a stone’s throw away from a puzzle is also too easy for many." | Do not leave the answer lying beside the question |
| Bypassed | Rocket shields "can completely break many of the shrines" [snippet, backloggd user reviews] | Decide per puzzle whether a bypass is welcome |
| Motion control | Interviewer to Fujibayashi, https://gamerant.com/zelda-breath-of-the-wild-director-speed-run-future : "Some players are having negative reactions to the forced motion control puzzles."; "can't be turned off" is [snippet, AbleGamers] | No puzzle that needs a fine control scheme used nowhere else |
| Confusing water layout, item menu | Section 7 | Show the state; switch cheaply |

## Covered and skipped

Covered: Nintendo's Ask the Developer for Tears of the Kingdom (five chapters); Thumbsticks' three GDC 2017 reports; Tom's Guide, Engadget, Game Developer, Shacknews on GDC 2017 and 2024; Famitsu; denfaminicogamer; Valve's GDC 2006 slides; Zelda wikis; walkthroughs; reviews and critiques.

Skipped or not reached: the GDC and CEDEC videos themselves; Zelda Dungeon, GamesBeat, Kotaku, NPR, Zelda Universe (HTTP 403); Half-Life 2 developer commentary (the wiki page came back empty); Colantonio interviews in full; Twilight Princess Goron Mines and Majora's Stone Tower; Portal; articles on Ascend or Recall bypasses in particular; the Master Mode or DLC shrines.

## Recommendations

1. The guide should give each culture a small fixed set of mechanisms and one look for each, and give each dungeon one mechanism taught in four steps (sections 2 and 3).
2. Use one hub-visible state per main dungeon (water, power, weight), with wings that change each other, rather than free-order locks alone (sections 6 and 7; Byrd).
3. A main quest's dungeon may have moving parts that do not carry the player, and working one may be the only way on ([the guide](../../design/dungeon-design.md), section 6).
4. Prefer conditions over keys (any weight, any flame), with a floor under anything the story needs (section 4; CLAUDE.md on quest states).
