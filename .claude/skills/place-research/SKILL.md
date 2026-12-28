---
name: place-research
description: Research places and regions of the new world (Project Tamriel's Black Marsh, newworld/) as they stand in 4E 201 and write their records for the database, each with who lives there by race. Use for a batch of places or regions, whenever a place is added or its research redone.
---

# Research places and regions of the new world

A place has one record, in one form, whatever its size: [place-record](../../../docs/design/place-record.md) says what each
section tells the reader, its limit in words and where each fact is stored. The fields, the grounding sources and the tiers are in
`newworld/sources/research/FORMAT.md`. Read both first. The record is the first step of the work on a place: the order is in
the skill `place-system`. The owner reads it on the Atlas, a minor place in about a minute, so it is short, says each thing once
and leaves out what no player would meet.

A place that the owner has signed off is not written again (`newworld/places/rulings.jsonl`, `kept-destinations`: the main quest's
destinations and the factions' chief places). Its name, summary, sections, lore and gives stay word for word until the owner takes it off
that list. A main quest destination is reauthored as a proposal shown beside the place as it stands, with where each quest need is met;
it leaves the list in the commit that writes its approved record.

## Batch

One researcher per batch of about 30 places, grouped by neighbouring regions, each writing only its own two files:
`places/<batch>.json` and `regions/<batch>.json`. List the batch from the database (`db.open("newworld")`,
`place.region_id` in the batch's regions); read the neighbours outside it for context only.

## For each place

1. Look its name up on UESP (FORMAT.md's API recipe) and in the lore dossiers; a canon page is cited, no page is
   said in `lore` as what the place is reasoned from.
2. Look at its spot on the map (`newworld/sources/maps/PT3-map-Black_Marsh.png`, 40 px a cell; cell (x, y) spans
   px left = 1640 + 40x, top = -1920 - 40(y + 1)): the river or coast, the roads, the neighbours.
3. Read how it is made before writing a word ([place-source](../place-source/SKILL.md), section 0). Custom from kits:
   what the kits build and can be given (`newworld/places/kits.jsonl`, `docs/design/kits-audit.md`), so the record describes
   what a kit can make, with an outline that no other place has. How it is made is the `made` part of the record
   (`docs/design/province-silhouettes.md`: its fields, what each people builds, what a place in the water can promise, how a
   design is changed). A source place the owner allows: what it and its alternates hold
   (`python3 -m tools.newworld.place_card --mined <place>`: buildings, each interior by what it is, doors, water, containers)
   and their rough layout, so the record describes what they can become.
4. Read its culture (`research/cultures.json`), its region and its kind (`key.json`), and reason from all of them
   to what it is in 4E 201: who holds it, how many live there, what they live on, what they believe, how it looks,
   what threatens it, what a player finds there. No place is invented from nothing: where canon is silent, the
   place follows by extrapolation from the lore, its kind, its culture, its region and its neighbours on the map.
   A neighbouring province may be drawn on with the reason (a wreck out of Morrowind, Cyrodiil, Elsweyr or
   Valenwood). Every extrapolation agrees with the one story and timeline in `story/lore/extrapolation/`.
   Who built it and who lives there now decide its form: read their rows, the region's row and the kind of place in
   `newworld/sources/styles/identities.json`, then change one thing for this site. That table is the one word on what a people's places share
   and what they never have: the look common to the Imperial parts of Gideon, Blackrose and Soulrest, which peoples float their towns, what the Kothringi were besides
   sailors (their boats belong in a record only where boats use the water). Places of one people still differ from each other.
   How it builds is read through `python -m tools.places style <place>`: from its `made` and its look, else its kind's, its
   culture's or its region's row in `newworld/sources/styles/building_styles.jsonl`. A new
   culture, region or ruin kind gets its row, grounded as LORE (file and line), OWNER (his words) or EXTRAPOLATED
   (what it rests on: the region's look, its local materials, its neighbours), with the held mods that carry it.
   Who has a hand in it is its `influences` (FORMAT.md, Influences), one row
   per body, each with its source; `held_by` is written only for a place that nobody governs. Read for them the lore's who-holds-what
   (`story/lore/extrapolation/argonia-4e201-state.md` §1, §2.5, §10.2: the Xeech-Leel's seat, its working offices,
   the Archwardens' forts and tolls, each city's government), the province plan's seats and branches
   (`story/design/quests/lines/province-plan.md`) and every line's page that puts a hall here. The body that
   decides day to day `governs` (`none` where nobody does); the body whose banner the place carries is `state` (the
   ruling party at its seat, the Archwardens at a fort they garrison); `guards` where the watch is someone else's
   people; a faction's seat, branch or hall is a `hall` row naming its spaces once the place is drafted; a body
   present without running anything is `presence`. A camp, an outpost, a ruin or a wreck needs its `governs` row
   alone.
   What the Xeech-Leel and the Toh-Reel-Ka are at the place (`the_state`) is written by its drafter when the
   place is drafted (place-rule, The state here).
5. Write the record as a sheet, one JSON file of the place's changed fields: `python3 -m tools.newworld.place_sheets check <file>`
   says what is wrong with it, `page` draws it as the Atlas shows it, and `apply` puts it into the records. It is right when:
   - **Each section says its own thing and no other's.** The summary opens on the one thing. `look` says what is seen, heard and
     smelt, and does not repeat the summary. `under` says what is below and within. `people` has their belief and the custom a
     stranger gets wrong. `history` says who built it and
     why it stands in this form. No section tells what is happening there now, and none hints at a quarrel, a loss or a mystery: local stories
     are authored later, as quests. The reason to go there is the marked give, never a second sentence about it. A fact that has a
     field of its own (the population, the danger band, the travel stops, the ties, the kits) is not told again in prose.
   - **It is inside the limits** of place-record: cut the fact that a player would not miss, never the verb.
   - **It obeys the writing rules** (the "Writing" section of `story/design/owner-bar.md` and
     `story/design/text/style-core.md`, read whole first), written so from the first draft: a town, hall, fort or source
     never does a person's act (its elders, merchants or wardens do); keep and hold are only for storing and gripping ("believe",
     "still bears its name", "look after the shrine"); no one, someone and "rather than" are not used; a clause on a noun has
     its joining word ("a tree that cats climb") or, better, a form of its own: the doer leads ("Cats climb that tree"), the
     fact stands on the noun ("a sleeping Hist"), or two facts take two sentences. The form varies from place to place.
   - **It can be delivered** (FORMAT.md, Deliverable in Skyrim): every structure is one that its kits build or its source has;
     it agrees with the `siting` and the ground; a water word names water within a few hundred metres. A Hist pool is always a
     pool of Hist sap. A beast that lives only in water is said in water ([world-creatures](../world-creatures/SKILL.md)). What moves is
     said as places-of-wonder rule 10 says, and a dungeon's puzzles as [dungeon-design](../../../docs/design/dungeon-design.md), section 9, says: one plain sentence.
   - **It is about this place alone.** No sentence is shared with another place with only the names changed.
   - **Its sources are its `lore`**, each with what of the place rests on it. A claim about a people, a custom, a creature or the wider
     world that no source or record bears out is taken out.
   - **Its estimates bind nobody.** The people and the radius come from what Skyrim puts in a place of the same kind
     (`tools/places/populations.py`, RULES); no time is spent on them and the prose leaves them out. The place as built sets
     both (`place-design`, The cast; `place-check`). Settle the kind with care, since the design does rest on it: a place the
     lore makes a port or a city of note is a small city, not a town.
   - **What it is built from** is `made.kits`. Only an allowed source has `made.source_note`, a first-idea plan that agrees with that
     source (rank 0 of the place card): what it gives (layout, which interior serves as what), what is dropped or replaced
     and with which pieces, ending "Still to add: ...". Where the source gives little it says "from the pool" and which pieces
     make the rest. A better source is taken by `python -m tools.places sources-match --pin`, never argued in the note.

   The character notes (`idea`, `arrival`) are not research: `place-plan` writes them when the place is drafted. A minor place is written by "A minor place is a discovery" below. Importance: 5 shapes the
   province, 4 major, 3 regional, 2 local, 1 local colour.
6. Design who lives there, by race: the record's `demographics` (FORMAT.md, Demographics; the method is
   `story/design/world/92-demographics.md`). Start from `python -m tools.places demographics suggest <place>`: its
   region's shares of the ten races (`newworld/sources/demographics/regions.json`, each share with why and the lore
   it rests on) scaled by the place's kind. Then reason from the place's own facts, as its region's reasoning does:
   who rules it and whom they admit, its trade, its port, road or border, its history (a Dunmer house, a prison's
   heirs, a fort's quartermaster, a tribe's closed camp), and set the counts, summing to the population. The shares are the
   approximate target the place's cast is designed near; the counts are replaced by the cast as built. Write the
   `reasoning` (how its people differ from its region's, and why) and, for every race but the Argonians, `why`: who
   they are and why they live here, in words the place's `people` note agrees with. The counts are the population, which is
   then not written. A race appears wherever the
   place gives it a reason and nowhere for a count; a small place of the region's own people is wholly Argonian. A
   region whose people the research changes has its row in `regions.json` changed by the same reasoning, every share
   with why and cites, the ten summing to one.
7. Carry Argonian life in what Black Marsh's own lore uses: the Hist, eggs, trade by water, raiding, ruins,
   beasts, kin, memory kept in speech and carving. Black Marsh is not a place of ledgers, rolls, registers,
   tallies and counts, and no place's life or play turns on them; a document appears only where it is natural (an
   outsider's papers).
8. Settle what the place lives by (`economy`) before its gives. It is made of things a player would buy, learn, have made or use, it differs from
   what its neighbours and the other places of its people live by (read theirs first), and the lore bears it out. A toll, plain fish or
   chimes may be there but are never what a place lives by. Everything the note says a player can get there is then a give, a seller or a trainer, and
   no give stands apart from it without a reason. When either changes, read the place whole: the same goods, terms and seller in both, the seller of a
   dropped trade out, what quests need left in, the basics (food, a bed, a smith, healing) near enough in the region, and the region's own
   `economy` note and goods (`newworld/sources/stock/regions.json`) still true. `python -m tools.newworld.economy_gives` fails a place whose two disagree.
   List what the place gives the player as `gives` (FORMAT.md, Gives): hard gameplay, never local colour, from
   the whole range Skyrim's places give, several kinds and several of a kind where the place has them. A drafted place's
   people and stock point at a give by its place in this list, so where the list of one is written anew, the same commit sets
   `seq` in its `people.jsonl` and `give_seq` and the `place_give:` cites in its `newworld/sources/stock/places/` file to
   the new order; `python3 -m tools.newworld.build_db` refuses a record its people do not follow. A fight
   always names its reward. A note or a give promises only what Skyrim's own systems deliver (FORMAT.md,
   Deliverable in Skyrim). A seller's give (a `trader-*` kind) names the goods the player buys there, of the kinds
   the game sells and the player uses (arms and armour, arrows, potions and ingredients, tomes and scrolls, soul
   gems, tools, ingots and hides, clothes, cooked food and drink at an inn), fitted to who sells them and from
   where (place-stock, Traders' lists); a general trader names at least two such goods beyond food and plain
   wares. Plain stuff that the place also makes (stone, lime, pots, reed) is never the shelf.
   `python3 -m tools.newworld.seller_lint` fails a row that names none. The gives fit the place: a hostile or abandoned place offers no service (no trader,
   bed, trainer or blessing; a fence, or one whose detail says whom its people deal with, may be there); a place holds one loot store, and a further store only as the reward of its
   own fight; a trade or an inn needs people to run it; an ore vein needs a mine, quarry, pit or seam the record
   names.
9. Give a settlement no hostile occupants and no other place (a village, a camp, a ruin) folded inside it: its
   extent contains only its own people and buildings. A friendly settlement gives no fight against people, inside
   or near it: the raiders at its landing, the robbers on its road and the beast in the cellar under it are named in
   its `dangers` note, and a quest that needs the fight brings it. A wary settlement's fight inside lives in a
   dungeon-like interior of it: a cellar, a sewer, a vault, a drowned under-layer, as Riften keeps its thieves in
   the Ratway. A wary settlement's fight just outside it is an encounter near it: the combat give
   names `setting: nearby`, the `spot` in the record's own words, and a `bearing_deg` and `distance_m` from the
   place's centre that put it beyond its footprint (the footprint plus about 80 m, toward the water, road, pass or
   neighbour the spot names), and its reward give is marked `nearby` too. A separate village or ruin near a
   settlement is its own place record, or nothing. A settlement's own fight names where it lives (`setting`:
   `interior`, or `provoked` for its own people who fight only when provoked); wildlife in its waters is a
   creature fight and needs none. An outpost or camp
   whose people attack on sight is a hostile place, not a settlement with foes.
   What fights the player anywhere is first living people or a beast, a rarer one where the place earns it. The dead of those who used to
   live there (undead, ghosts, a haunted household, a crew, bodies on show) are for few places in the province: one where the lore gives the cause,
   or that a main quest is about. Read the dangers and gives of the places round it, whole, before giving it any.
10. Set the danger as fixed geography (`docs/design/danger.md`). A place has four danger facts: its ground, its
   disposition, the strength inside and its reward band. You write one field, `danger_band_id`, the strength of
   what lives inside: for a lived place, the band of the country round it (people of lethal land are formidable),
   never calmer because the place is settled; for a ruin, camp or lair, at least that band and one worse for a
   boss or foes in a dungeon, cave or wreck; a city or town D0, the safe band. `build_db` derives the ground, the disposition,
   the way in, the reward band and each nearby encounter's band (at least the ground where it stands, one worse
   for a boss) from the record and the ground, each with its reason
   (`python3 -m tools.newworld.place_danger show <place>`). A loot give's detail says where and what kind of store
   it is, never its tier: the tier is the reward band's.
11. Travel is the network's (`docs/design/travel-network.md`, which holds how a network is authored). A place
   promises travel only as a stop of it: a `boat-stop`, `coach-stop` or `rootworm-stop` give whose detail says who
   serves it and where (raft-masters at the city landing), with the stop and its routes in
   `newworld/sources/travel/network.json`; a stop only where the ground carries the mode (navigable water, a major
   road, a Hist) and the place's trade or lore runs it. No place promises map fast travel. A place that is no stop
   promises no travel; the network says how one reaches it, or why it is remote.
12. Magic is given as the province's magic table says (`newworld/sources/magic/magic.json`): a `trader-spells` or
   `trainer` give for each seller and trainer its `sellers` and `trainers` rows name for the place, whose detail
   names the schools and the highest tier (a trainer's is Journeyman or Adept, Expert or Master, the only levels the
   game's trainers have: 50, 75, 90); a `communion` give at a tree its `communion` rows name; nothing of magic
   the table does not hold. A new seller or tree is a row of that table first.
13. Tier every note and give each `lore` row honestly: canon only where a source states it.

## A minor place is a discovery

A minor place is every place but a city or a town. Each is a find of its own, wonderful first as a thing to see and walk through,
and grounded in Black Marsh's lore. What makes one is [places of wonder](../../../docs/design/places-of-wonder.md): ten rules, the
rules for names, places that pass and fail, and the test. Before the first place of a batch read it whole, then
[its research](../../../docs/research/places-of-wonder.md), whose Part 3 is the lore to draw from and the hard facts. FORMAT.md says which
field each answer below is written in. The order is:

1. **What the place must carry.** Read when a player finds it and its role (place-design, "What a minor place gives the
   player"), the records and designs of its neighbours, and its people's and region's lore. Where the main quest comes here
   (the `placements` rows of `newworld/story/quests/main/` anchored at the place, and the line pages in
   `story/design/quests/lines/`), list what it needs of the place: the people, rooms, things and ways in, and what has to be
   true there at each stage. The design is built to deliver that list, and `quest_needs` says each thing on it.
2. **The one thing.** Start from the ground and from whose place it is: the tribe's or people's own row in `story/lore/tribes.md` or
   its topic file, the region's page, and what the water, the beasts and the plants do there. Pick one documented thing, open its
   source, and write the sentence of rule 2: the lore has X; here, because of Y, it is X with one thing changed. The change makes a
   form that a kit builds. Take the form from places-of-wonder, "The forms": the region's row in its share says which places are
   the cliff, the sinkhole, the hollow trunk, the canopy and the rest, and the form's row says what the ground must have. Stone in
   living hands and a settlement half in the water each have their section there. Where nothing comes, go back to the lore for another X; never add a marvel to an ordinary place.
3. **Above and below.** The kind says only how much stands above the ground, and changes where the design wants another. What
   lies under is designed for this place, of whatever size the idea asks for, and is a different sort of space from what shows.
4. **The outline, from the ground up.** The one thing gives the place its largest mass above the ground, and that mass is like no
   other place's. A place met at a rim or inside has its rim, and what stands there to bring a player to it, for its outline. An outline or a picture already made for it is a start, changed freely: the design leads
   ([province-silhouettes](../../../docs/design/province-silhouettes.md), "Changing a design").
5. **What people do there, and the sound, light or smell**, each a consequence of the form (rule 9). Write who or
   what made the place and where a player finds that out (rule 4).
6. **What it is**, in two to seven plain words that say the one thing, never the kind alone. The Atlas shows it in place of
   the kind, on the map, in the lists and in the search.
7. **The name.** A name on Project Tamriel's map or in the lore stays. For any other, settle who gave it and when, build it from that
   people's attested words ([how places are named](../../../docs/research/place-names.md)) and write `name_from` as you choose it.
   At most six places of ours end in one type word (Post, Camp, Farm, Station).
8. **The summary**, two to four short sentences that open on the thing itself, never on "X is a ...", and leave one plain fact
   open. Read its neighbours' summaries before and after: no two take the same shape.
9. **The give to go there for.** Mark one give `"sharp": true`: a thing to carry away that belongs to this place alone, a service
   or knowledge acted on, fit for its role and unlike the marked give of the places next to it. Its detail says what it is and
   by whom or from where, never "boss chest" and never a view. Its kind is one of the `kinds` of `give_kinds.json`, never
   `follower` (the game has no companions).
10. **The test.** Put the eleven questions of places-of-wonder to the record, then have a fresh reader do the same with no word of
    yours. A record that fails one is designed again from step 2. Authoring has no 90 per cent stop: it is finished when every
    answer is right and every sentence can be built.

A change to one part is carried through all of them: sections, `made`, gives, dangers, travel, quests that send a player there
([consistency](../../../docs/design/consistency.md)).

`python3 -m tools.newworld.discovery check --base origin/main` fails a changed place whose `what`, look, summary, type or
marked give repeats another's; `python3 -m tools.newworld.discovery measure` counts how alike the minor places are.
`python3 -m tools.newworld.place_names check --base origin/main` fails a name with no derivation or with a word that nobody has
attested. Every promise is worded as [what the engine does](../../../docs/research/skyrim/minor-place-promises.md) allows.

## Finish

1. Save after every few places; on a restart continue from what the file holds.
2. Build (`python3 -m tools.newworld.refresh`: the tables, each place's wealth and the story digest, seconds for one
   changed record; commit what it says changed with the record) and check: no note text appears twice across all research files,
   nor the same sentence with only names swapped; the build runs with no place left unresearched;
   `python3 -m tools.newworld.place_record check --base origin/main` (the one form, every fact stored once),
   `python3 -m tools.newworld.place_danger check`, `python3 -m tools.newworld.travel check`,
   `python3 -m tools.newworld.place_designs check` (every place designed, no two outlines alike),
   `python3 -m tools.newworld.stylesdb check` (every place resolves to a building style, every town-like look
   agrees with its style, no other source file stores a style's columns) and
   `python3 -m tools.newworld.record_check` (the consistency checker's place rules: water words and siting against the
   ground, Hist pools as sap, and the gives against the disposition: no fight against people at a friendly lived
   place, no service at a hostile or abandoned one, a second loot store only as a fight's reward, a trade only
   with people, an ore vein only with a mine) show 0 problems. `python3 -m pytest -q tools/tests/test_places_demographics.py` passes: every region's
   ten shares sum to one with their reasons, and every place's `demographics` has a reason for each race but the Argonians. A water fault is fixed in the record's words, never by moving the place.
3. Text review (the `text-review` skill): cheap `reader` agents, never the writer, read every sentence of the new
   or changed prose (`python3 -m tools.newworld.prose_lint --dump FILE` lists the fields) against the writing rules, and mark every claim
   about a people, a custom, a creature or the world that the record's `lore` does not carry;
   the writer finds its source or takes it out, and rewrites each flagged field whole, facts unchanged; then `python3 -m tools.newworld.prose_lint --base
   origin/main` reads 0 hard hits (the lane check runs it too).
4. The Atlas is where the owner reads these records. Build it in your worktree (`python -m tools.newworld.map_page`) and read
   some changed places' pages as he would: what changed shows at a glance. The landing records the page as owed, and it is published
   from there (`owner-pages`).

## Change a record narrowly

A record that is already built on (a drafted or stocked place) is edited fact by fact: change the one field, note
or give, with the reason in the commit, and rebuild. A promise the place's builders cannot deliver is dropped or
changed only here, case by case, as the owner rules, never to avoid the work. After a change, the skills that
read the fact apply it by their own narrow step (`place-change`, `place-people`, `place-stock`).

## Hooks of who runs it

The place's `the_state` entries carry the Xeech-Leel's and the Toh-Reel-Ka's hooks there
(place-rule, The state here). Where the design's call shows hooks (place-rule, Who runs it), a few of the place's
hooks come from the people of the bodies that run it: an errand an officer cannot be seen to run, a warden's trouble
at the hall, a rival body's scheme against it, a critic's grievance. They are written now, for when the place's minor
quests are written: one or two sentences each among the hooks of the `the_state` entries, naming the office and the hall, never a
quest, a stage or a new tie to the main quest. Nothing is built for them now; `quest-write` takes a minor quest's
premise from them later (A new premise). A place whose stories the owner has parked keeps its hooks as parked drafts,
never a promise.
