# Living towns: how a settlement is made to feel alive and to have its own character (owner, #118, 2026-12-02)

The owner asked for a study of how Bethesda makes its cities feel alive, of the principles other open-world fantasy
games and the Skyrim modders follow, "covering absolutely all aspects", critically weighed for our way of working
(a place is its source carried whole and adapted by hand, decision 0041). This study builds on two others and does
not repeat them:

- [people-in-places](people-in-places.md) (with rules R28 to R38 in [town-life](town-life.md)): how many people a
  place holds, beds, staggered days, package stacks, idle markers and seats, locks and open hours, signs, naming,
  and the count of Skyrim's two-person scenes.
- The approaches study (`approaches-and-ways-in.md`, lane `approaches`): ways in, thresholds, main streets,
  landmarks, sightlines and wayfinding.

Everything else is here: identity, the people as a society, what happens in a town, talk, things to do, services,
the made place, sound and light, law and the edge, change, small places, and what goes wrong. The method that
follows from it is [town-character](../../design/town-character.md).

Sources: Skyrim.esm measured by `python -m tools.places townstudy` (numbers in
`newworld/sources/life/skyrim_towns.json`, about 13 seconds); published talks, interviews, wiki pages and mod pages,
each with its link. The Creation Kit wiki and UESP refuse direct fetches, so they were read through the Wayback
Machine's copies of the same addresses; Nexus pages refused every fetch, so what is said of mods comes from search
summaries and the two developer sites that could be read. Each claim says which. The research notes behind this
page were kept in the lane's scratch folder and are summarised here in full.

## 1. Findings first

1. **A town is one idea, and every layer says it.** Markarth is an ancient Dwemer city, half of it owned by the
   Silver-Blood family, hostile to outsiders, with the Forsworn in its mines; Riften is a toll at the gate, a rotting
   canal and the Black-Briars; Whiterun's three tiers are its politics, the market at the bottom and the jarl at the
   top (UESP town pages, read:
   [Markarth](https://en.uesp.net/wiki/Skyrim:Markarth), [Riften](https://en.uesp.net/wiki/Skyrim:Riften),
   [Whiterun](https://en.uesp.net/wiki/Skyrim:Whiterun)). The player can say what each town is in a sentence,
   because the gate, the ruler, the shops, the guards' lines and the rumours all repeat the same thing. Our places
   have a record and notes but no written idea that each layer answers to, so each layer was made on its own.
2. **Skyrim greets the player with a moment.** Measured: `WindhelmIntroScene`, `ExecutionSceneLeadIn` (Solitude),
   `MS01IntroWorldScene` (the murder in Markarth's market), `DialogueRiftenGateGuards` (the toll at Riften's gate),
   `DialogueMarkarthIntroBlacksmithScene` and `...ArnleifandSonsScene`, `DialogueWhiterunHeimskrPreachScene` (the
   street preacher). Every hold capital has one; the moment states the town's conflict before the player has chosen
   a line. Ours have none.
3. **Skyrim's people know each other.** Skyrim.esm holds 642 relationship records (Ally 248, Friend 143, Confidant 88,
   Acquaintance 65, Rival 48, Lover 41, Foe 8, Enemy 1). Within one settlement they number 0.21 to 1.37 a person
   (Whiterun 51 for 105 people, Riften 52 for 118, Solitude 102 for 107, Falkreath 41 for 30, Riverwood 20 for 25,
   Ivarstead 8 for 39), and the friendly or hostile ties that are not kin number 0.10 to 0.42 a person. Ours hold kin
   alone: Helstrom 40 ties for 110 people with one that is not kin, Jal-Veesa 13 for 22 with none.
4. **Talk carries a town's character more cheaply than anything else**, and Morrowind, our quest ceiling, did it
   in text: every person answers a topic for their town, "latest rumors" and "little secret", one fact a line
   (Tamriel Rebuilt's checklist, read through the archive:
   [forum post 301468](https://tamriel-rebuilt.org/old_forum/viewtopic.php?p=301468); Project Tamriel's
   [NPC guidelines](https://wiki.project-tamriel.com/wiki/NPC_guidelines)). Our talk has the place, work, self and
   directions topics but nothing for gossip about each other, the ruler or the town's quarrel, and no place has its
   lines written yet: they are written when the owner finalises a place (talk-write).
5. **Few, known people beat crowds.** "By making the cities in Starfield so big and then overstuffing them with
   hundreds of nameless NPCs ... bloat erodes all of the personality", against Skyrim, where walking into a town one
   recognises "about 90% of the characters" ([PC Gamer](https://pcgamer.com/starfields-biggest-issues-cant-be-solved-with-patches-mods-or-expansions), read).
   Tamriel Rebuilt allows "no more than one or two per claim [who] should really stick out" (NPC guidelines, read).
   Ashgate Landing's fifteen look-alike cutters are the opposite.
6. **The best-loved "alive" mods are records, not scripts.** Immersive Citizens is about 574 package decision trees
   and four set-up scripts ([developer site](http://ai4egames.com/skyrim/ic/), read); Dawn of Skyrim is described as
   free of scripts ([Nexus 9074](https://nexusmods.com/skyrimspecialedition/mods/9074), summary). What they add:
   meals, job tasks, free time, more conversations, going indoors in rain. That fits a mod built from data.
7. **Every Skyrim interior has its own sound space and music.** Measured: in every city and town, every interior cell
   carries an acoustic space and a music type (Whiterun 30 of 30, Riften 33 of 33, Morthal 9 of 10). Cities place 13
   to 72 sound markers in their cells, towns 3 to 54; the kinds most placed are water (rapids, falls, boats lapping at
   a dock, a water wheel, drains), the tavern's own bed outside and in (`AMBTavernExteriorLP`,
   `AMBTavernInteriorA2DLP`), embers (`FXFireEmbers02LP`), windmills and the low rumbles of Markarth's Dwemer stone
   (`sound_bases` in the measures). A forge, a market and a crowd are heard from the furniture in use and the people,
   not from markers. Our six places place none.
8. **Skyrim's towns are full of things to read and do.** Books placed in cities' cells: 282 to 808; towns 1 to 46.
   Quests that start in a town: Skyrim has 79 "Freeform" town quests and 32 "Favor" quests (Riften 22 freeform
   alone, Markarth 8, Whiterun 5, Falkreath and Ivarstead 4 each), 61 world-interaction (`WI`) quests that make
   townsfolk react (to a dead body, a spell, nakedness, a crime, a room rented, a skill raised), and 827 `Dialogue<Place>`
   quests. Ours place 2 to 8 note or book pieces a place, run their quests through the one quest form, and have no
   reactions.
9. **Freedom breaks a town; deliberate behaviour makes it.** Oblivion's free Radiant AI killed quest people in
   testing (Pagliarulo: "the AI is so goddamned smart and determined it screws up our quests",
   [GamesBeat](https://gamesbeat.com/dimming-the-radiant-ai-in-oblivion/), read), and the tamed version shipped as
   "listless husks [that] parrot the same awkward conversations" (same page). Skyrim chose packages and scenes the
   designers place.
10. **What the player does must show.** Bruce Nesmith on Radiant Story: "the world sees you"; a killed person's
    relative comes for the player ([PC Gamer](https://www.pcgamer.com/games/the-elder-scrolls/skyrims-version-of-radiant-ai-was-developed-from-a-drawing-todd-howard-made-on-a-napkin/), read).
    Elden Ring's Roundtable Hold empties as the story moves on (Game Rant, summary). Ours already show quest states of
    a place (a sick or dead Hist, `states.jsonl`); people and talk do not yet change with them.

## 2. Identity

**What Bethesda does (measured and read).** Each hold capital has a jarl and court (Skyrim's `JobJarlFaction`,
`JobStewardFaction`, `JobHousecarlFaction`, `JobCourtWizardFaction`: two or three of each in every city), a conflict
whose two sides live in the town (Gray-Manes and Battle-Borns in Whiterun, Silver-Bloods and Forsworn in Markarth,
Black-Briars and the Guild in Riften, Ulfric's Nords and the Grey Quarter in Windhelm), and a secret under it (the
Ratway and the Guild's cistern, Cidhna Mine, the Blood on the Ice killer). The arrival scene tells the conflict
(finding 2). The architecture is the town's class line: Whiterun's tiers, Markarth's stone, Riften's two levels of
canal, Windhelm's Grey Quarter.

**What others do.** Morrowind's Balmora is districts with a class each: High Town, the Commercial District, Labour
Town, the fort; the Blades' spymaster lives in "a small, nondescript house" ([UESP Balmora](https://en.uesp.net/wiki/Morrowind:Balmora), archived, read).
Cities of the North gives each of Skyrim's four minor towns its own building kit, so each looks unlike the others
([Nexus 34168](https://www.nexusmods.com/skyrimspecialedition/mods/34168), summary). Smith and Worch's rule for
environmental storytelling: "Every anonymous environmental storytelling moment wastes the opportunity to say
something about the game", and "it has to be possible to miss some things to make finding them meaningful"
([Nieman Storyboard on their GDC 2010 talk](https://niemanstoryboard.org/2011/01/14/harvey-smith-on-environmental-storytelling-and-embedding-narrative/), read).

**Why it works.** A player cannot keep a town of eighty facts in mind, but he can keep one idea, and every
later fact either confirms it or surprises him against it. A town made layer by layer, without an idea, reads as a
set of parts.

**For us.** Our records already hold the material: Helstrom's notes say the danger is social, the levy answers to no
outsider and the assembly's politics run deep; Jal-Veesa's Hist is sick and its elders refuse Stormhold's courts.
What is missing is the sentence each layer is made against, written before the layers. That is the method's
`idea` note, with the `conflict` and `arrival` notes beside it in the place record.

## 3. The people as a society

**Measured.** Skyrim's job factions in a city: 13 to 22 merchants, 1 to 4 smiths, 2 to 3 apothecaries, a court wizard,
2 to 4 innkeepers, 1 to 9 bards, 1 to 3 beggars (`FavorsBeggarsFaction`), a fence, a priest or two, and 2 to 9
trainers. Towns carry an inn, one to four traders, and a works crowd: Dawnstar 7 miners, Riverwood 4 lumberjacks,
Rorikstead and Ivarstead 3 to 4 farmers. Ties: finding 3. Rivals exist in most towns (Falkreath 13, Solitude 11,
Markarth 4, Whiterun 2) but not all (Riften none).

**What others do.** Gothic's people "actually do stuff. The blacksmith actually makes swords, the carpenter makes
furniture" ([PC Games retrospective](https://www.pcgames.de/Gothic-2-Spiel-4360/Specials/retro-rueckschau-rollenspiel-piranha-bytes-khorinis-minental-xardas-1408146/4/), summary).
The Witcher 3's designers: "If a village only has eight houses, people will want to see if the people truly exist
in the world" ([PC Gamer](https://www.pcgamer.com/games/the-witcher/witcher-3-designer-says-it-wasnt-easy-to-convince-players-its-npc-simulation-wasnt-just-fakery-people-nowadays-are-interested-in-those-kinds-of-details-and-it-really-came-to-haunt-us/), read).
Kingdom Come: Deliverance 2's people "eat their breakfast with others, leave for their particular work, perhaps shop
a bit, chill down in the evening in a pub" ([Wccftech](https://wccftech.com/kingdom-come-deliverance-2-dev-talks-about-dynamic-npc-routines-and-emergent-storytelling-for-side-quests/), read).

**For us.** A society is households, a rich and a poor end, trades that fit the place's economy note, and ties
across households: who is friends with whom, who owes whom, who is the other's rival. Ties are data in our people
sources (`relations`); they reach the talk briefs today (`talk_place.py`, "relations"), so a person can speak of a
friend or a rival in their own lines. The outsiders (Helstrom's handful "each there on a naheesh's word", Jal-Veesa's
Stormhold buyers, Ashgate's Dunmer gang-master) are the place's tension made into people.

## 4. What happens: schedules, scenes, arrivals, the night town

**Measured (people-in-places, section 11, and here).** 777 scenes sit in `Dialogue<Place>` quests, nearly all of two
people, about five beats each; a city has 47 to 70 scenes, a town 14 to 26. The arrival scenes are listed in finding
2. The `WI` quests (61) are reactions: `WIDeadBody01`, `WICastMagic01..04`, `WICommentNaked`, `WICommentSneaking`,
`WIAssault01`, `WIRentRoomWalkTo`, `WITavern` and `WITavernServerPatronSceneA`, `WIGamesTag` and
`WIGamesHideAndSeek` (children), `WICrowd`, `WIMourning...`. Festivals are rare and quest-bound: King Olaf's festival
(`MS05KingOlafsFestival`).

**How Bethesda builds them (Creation Kit wiki, archived, read).** A scene is phases of package, dialogue and timer
actions; "Interruptible" scenes give way so that "important scenes [do not] have to wait for less important scenes
(such as random conversations)" ([Scene](https://ck.uesp.net/wiki/Scene)). Radiant Story fills a scene's roles by
alias, so "any actor can step into the role": entering an inn (a change-location event on `LocTypeInn`) fills the
Innkeeper and Servant roles and, once the player sits, plays the innkeeper calling the servant; "each innkeeper
welcomes the player in a unique way ... but all use the same quest and scene"
([Radiant Story](https://ck.uesp.net/wiki/Category:Radiant_Story), [Story Manager](https://ck.uesp.net/wiki/Story_Manager)).

**What others do.** Red Dead Redemption 2's townsfolk remark on the weather and scold the player the next visit after
a gunfight ([PC Gamer](https://pcgamer.com/red-dead-redemption-2-npcs-lead-interesting-lives), read); a critic finds
the same towns "staged" because people "only exist in relation to me"
([Kotaku](https://kotaku.com/red-dead-redemption-2s-puppet-like-npcs-make-its-world-1830081078), read).

**Why it works.** A moment seen on arrival makes the player a witness, and a scene between two townsfolk shows
that they have lives that do not wait for him. The interruptible template is cheap: one quest, many towns.

**For us.** The arrival moment is the device with the most life for its cost, and both its forms are in hand:
(a) a placement and a routine: two people of the place stand where the player arrives, at set hours, whose talk
carries their quarrel; (b) a two-person scene read as subtitles: the quest form's `arrive` trigger, `scene` lines and
`play_scene`, unvoiced lines timed by Fuz Ro D-oh (a required mod of the stack), shown at walking distance once the
game's general subtitles are on (the play machine now sets them). Both are taken; the form is in
[town-character](../../design/town-character.md).

## 5. Talk

**Measured.** Skyrim's townsfolk greet by faction, trade and mood (hellos and the `WI` comments), and gossip through
the scenes. 23 rumour topics in Skyrim's `DialogueGeneric` with 51 responses (people-in-places).

**Morrowind and its heirs.** Every person can say something about their town ("Town names": "Every normal NPC in the
town will be able to tell you about the town they live in"), about the local area, a "latest rumors" line of local
gossip and a "little secret" of their own opinion; each entry "gives the player a specific piece of information
pertaining to the topic, and no more than that" (Tamriel Rebuilt forum, archived, read). Project Tamriel asks that
topics give "an overview of the local area: its landmarks, its people, its politics, its overarching plotlines"
(NPC guidelines, read).

**For us.** We are unvoiced, as Morrowind was, so reading carries talk. The cheap additions: a topic of local news,
in which a person tells one thing about a neighbour, the ruler or the town's quarrel, each item held by one person
(the echo window already holds facts to one teller), and greetings that carry the person's mood and trade. The
player's race matters: in Black Marsh an Argonian player is a stranger of another tribe and an outsider is a
suspect (Helstrom admits outsiders "on sufferance"; Jal-Veesa is "courteous to Dunmer without trusting them"), so a
greeting can differ by race with the GetIsRace condition the talk builder can add later. Rumours that start quests
stay the quest's (talk-write rule 6).

## 6. Things to do

**Measured.** Finding 8. Riften, the town built as the Thieves Guild's home, carries 22 freeform quests; the favours
(`FavorJobsChopWood`, `...MineOre`, `...GatherWheat`, `...Beggars`, `...Drunks`) are small jobs every town can give.
Houses to buy and thanedom are each city's (`LocTypePlayerHouse`, one a city).

**For us.** Quests are the one quest form's and are planned per line. What a town can add cheaply is the job: work at
the town's own trade for coin (cut reed at Ashgate, gut the catch at the weirs, carry jars at Karsh-Naal), which
Skyrim does with a few generic favour quests and a work furniture marker. It is a new block for us (a generic "work
for coin at this station" favour); it is costed in the design doc.

## 7. Economy and services

**Measured.** Services by size, from job factions and child locations (`skyrim_towns.json`): every city has an inn,
general traders, smiths, apothecaries, a temple and trainers; every town of twenty people or more has an inn and a
trader; the mining and farming hamlets (Karthwasten, Shor's Stone) may have neither. Where they sit and their hours:
town-life section 7 (75% of a city's services indoors) and people-in-places R32 and R34.

**For us.** Our records give services by `place_give`. Helstrom and Jal-Veesa already carry what their size needs.
What the study adds is the local reason in the stock: each trader sells what the place makes (Jal-Veesa's mats, rope
and dried fish, Ashgate's dried fish and lamp oil), which place-stock already does by its fixed scale and the place's
goods.

## 8. The made place beyond layout

**What Bethesda does.** Joel Burgess: "players were quicker to react negatively to repeated detail elements" than to
broad repetition, and "the worlds of our games are their own main characters"
([Game Developer](https://www.gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design), read). Skyrim
furnishes every house for its household (the measured counts of beds, seats and markers per person are in R33).

**For us.** Every house's dressing says who lives there: their trade's tools, their wealth, a thing of their story.
Our room-goods design (`docs/design/room-goods.md`) furnishes by culture and wealth; what it lacks is the one thing
per household that is theirs alone, read from their people row (a net half-mended for the net-mender, a clutch
basket for the minder). Rooms already must differ (place-rooms: "no two rooms near copies").

## 9. Sense: sound, music, light

**Measured.** Finding 7. Lights placed in cells: cities 329 to 598, towns 23 to 105.

**For us, as built.** Each region has its natural sound bed (`docs/design/soundscape.md`); each city its own music and
each region with towns one town piece (`docs/design/music.md`, "City and town music"); the lighting is designed by
region (`docs/research/world/nw-118-lighting.md`, branch). What is missing is the point sound: water at the landing and the weir, the
inn's bed heard from its door, embers at a fire, which Skyrim places as sound markers (vanilla `SOUN` records, no
art; the kinds in finding 7). The forge and the market are heard when their people work, which is the people lane's
stations and hours. They are placed refs, so they are the place agents' hand work (place-interiors), and a count checks
them. The owner heard "really creepy music" in houses: the room music is the sound lane's.

## 10. Law, danger and the edge

**What Bethesda does.** Guards are generic and speak the town's line; Riften's guards shake the player down at the
gate; crime opens a way in (jail inside the walls) (UESP Riften, read). Our law is built (`docs/design/law.md`: a
jail or the native Owing), as is danger round a place (`docs/design/danger.md`) and benign wildlife (ecology, item 8).

**For us.** A guard's greeting says the town's character (Helstrom's levy answers to no outsider); that is talk.

## 11. Change over time

**Cheap in the engine:** enable parents (a quest state shows or hides things: built, `states.jsonl`), quest stages
on greetings and talk (the talk builder gates by reference; a stage condition is the quest's), relationship ranks
(GetRelationshipRank: built for greetings), faction changes, and packages with conditions. Bethesda uses them for
the after-quest world: Whiterun's Gray-Manes and Battle-Borns speak differently after the war, Markarth's court
changes hands.

**For us.** A place's quests already set its states; the quest record names what each changes in people and talk, and
place-story builds it (a person who leaves, a stall that closes, a line that changes).

## 12. Small places: villages, camps, docks and weirs

**Measured.** Skyrim's hamlets: Karthwasten 12 people with 6 ties, Stonehills 10 with 9, Kynesgrove 12 with 7, Angas
Mill 8 with 5. Each has one memorable thing: Kynesgrove's dragon mound, Karthwasten's quarrel over the mine,
Stonehills' jarl-less miners.

**For us.** A place of five to eight people needs one memorable thing and one small quarrel between two of its people,
told in their lines. The weirs and camps hold that already in their records (the robbed traps at Reed-Sill, the
caged sap-drawer at Karsh-Naal, the closed scar at Teel-Fen); the record's `idea` note makes it the place's idea.

## 13. What goes wrong

- **Identical people, one voice, one spot** (#118, Ashgate): a crowd without lives, the fault Starfield is blamed for
  and that people-in-places mends by count, faces and markers.
- **Synchronised routines** (#118, Reed-Sill): fixed by staggered days (R31).
- **Everything locked, shops shut by day** (#118, Helstrom): R32 and R34.
- **No sound, no events, "nothing happening"** (#118): sections 4 and 9 here.
- **Oblivion's chatter**: generic exchanges repeated across towns; with text lines held to one teller and one place
  this is avoided by our echo window.
- **Crowd mods**: complaints are crowding, clutter in walkways, navmesh breakage and load-order fragility; Immersive
  Citizens itself warns that town mods that change layouts make people stall
  ([developer site](http://ai4egames.com/skyrim/ic/), read). Our places carry their own walking mesh and markers, so
  the fault cannot come from another mod, but it can come from our own hand changes (place-streets).
- **Performance**: Dragon's Dogma 2's towns slowed because people "thought too much"
  ([PC Gamer](https://pcgamer.com/games/rpg/galaxy-brained-npcs-thinking-too-much-were-the-source-of-dragon-dogma-2s-performance-woes-in-towns-say-devs), summary).
  Packages and scenes cost little; scripts on many people cost much.

## 14. Rank: what changes the first ten minutes, for us

Ranked by what the owner felt on his walk (#118: identical people, nothing audible, nothing happening, nothing to do),
at Helstrom and at a camp of eight, and by cost. Several are other lanes' tonight; they are listed because they come
first, and this lane's own are marked.

| Rank | Device | What the player feels | Who, and state tonight |
|---|---|---|---|
| 1 | People who look and sound different: faces, dress, voice types | Not a crowd of clones | people lane (faces, dress, voices) |
| 2 | People at work at their own stations, on staggered days | Something is happening | people lane (R31 to R33: markers, stacks) |
| 3 | Open doors and shops by day, signs on every service | Something to do, and where | people lane (R32, R34, R35) |
| 4 | Talk for everyone, readable at walking distance | People who say things of their own | this lane: general subtitles on (play machine ini); Teel-Fen Weir's talk written tonight; talk ahead of finalise wherever a place's people are settled |
| 5 | Sound on arrival: the town's music, the region's bed, point sounds | The place is heard before it is seen | sound lane (music not firing, #118); point sounds hand work (this lane's list) |
| 6 | The arrival moment: two of the place's people placed at the way in, quarrelling in their talk | The town's conflict in the first minute | this lane: an `arrival` note in each of the six records; stops are hand work |
| 7 | Ties and local news, one teller an item | People who know and judge each other | this lane: done as data (ties in five places, news on 24 people of five places; Ashgate's with its recast) |
| 8 | Few, known people: a camp of eight, guards as "Guard" | Faces to remember | people lane (Ashgate to eight, R36) |
| 9 | Benign wildlife and critters round the place | The wild meets the town | ecology lane (landed, #118 item 8) |
| 10 | Arrival and town scenes read as subtitles | People with lives seen from the street | this lane: the form decided (no new block); written per place by the quest skills |

Below the ten: one thing per household in its rooms (hand work), change after quests in talk, work for coin (new
block), notes and books (new block), going indoors in rain, greetings by the player's race.

**Out of reach and why.** Voiced chatter: we have few Argonian voices and our lines are unvoiced text; Skyrim's
own voiced barks play only on vanilla voice types. Free needs-driven AI (Oblivion's Radiant AI): it breaks quests
and costs performance. New idle animations: no art (the held markers suffice). AI conversation mods (Mantella and
kin): an outside service, not shippable.

## 15. What applies to our way of working (decision 0041)

A source place comes with its own character: its building style, its clutter, its layout's centre. The method reads
it first: what the source's maker built the place around (King of the Murkmire's villages round a Hist, Skyrim's
camps round a fire), keeps what says our idea, re-voices what is the source's own (its banners, its names, its
shrine), and adds what our record says the source lacks. The record's `source` note holds that
reading, so the place agent keeps what works and the record decides the rest.
