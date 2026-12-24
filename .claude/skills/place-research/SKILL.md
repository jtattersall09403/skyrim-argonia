---
name: place-research
description: Research places and regions of the new world (Project Tamriel's Black Marsh, newworld/) as they stand in 4E 201 and write their records for the database, each with who lives there by race. Use for a batch of places or regions, whenever a place is added or its research redone.
---

# Research places and regions of the new world

The records are JSON under `newworld/sources/research/` and are built into the database by
`python3 -m tools.newworld.refresh` (each record fills the row its `id` names). The exact record formats, the
grounding sources and the tiers are in `newworld/sources/research/FORMAT.md`; read it first. The record is the
first step of the work on a place: the order is in the skill `place-system`.

## Batch

One researcher per batch of about 30 places, grouped by neighbouring regions, each writing only its own two files:
`places/<batch>.json` and `regions/<batch>.json`. List the batch from the database (`db.open("newworld")`,
`place.region_id` in the batch's regions); read the neighbours outside it for context only.

## For each place

1. Look its name up on UESP (FORMAT.md's API recipe) and in the lore dossiers; a canon page is cited, no page is
   cited as a finding in the overview's sources.
2. Look at its spot on the map (`newworld/sources/maps/PT3-map-Black_Marsh.png`, 40 px a cell; cell (x, y) spans
   px left = 1640 + 40x, top = -1920 - 40(y + 1)): the river or coast, the roads, the neighbours.
3. Read how it is made before writing a word ([place-source](../place-source/SKILL.md), section 0). Custom from kits:
   what the kits build and can be given (`newworld/places/kits.jsonl`, `docs/design/kits-audit.md`), so the record
   describes what a kit can make and an outline no other place has. The place's design is its row of
   `newworld/sources/styles/place_designs.jsonl` (`docs/design/province-silhouettes.md`: its fields, what each people
   builds, what a place in the water can promise, how a design is changed): how it is built, its look and what it is
   built from are written there and nowhere in the record. A source place the owner allows: what it and its
   alternates hold (`python3 -m tools.newworld.place_card --mined <place>`: buildings, each interior by what it is,
   doors, water, containers) and their rough layout, so the record describes what they can become.
4. Read its culture (`research/cultures.json`), its region and its kind (`key.json`), and reason from all of them
   to what it is in 4E 201: who holds it, how many live there, what they live on, what they believe, how it looks,
   what threatens it, what a player finds there. No place is invented from nothing: where canon is silent, the
   place follows by extrapolation from the lore, its kind, its culture, its region and its neighbours on the map.
   A neighbouring province may be drawn on with the reason (a wreck out of Morrowind, Cyrodiil, Elsweyr or
   Valenwood). Every extrapolation agrees with the one story and timeline in `story/lore/extrapolation/`.
   How it builds is read through `python -m tools.places style <place>`: from its design, else its kind's, its
   culture's or its region's row in `newworld/sources/styles/building_styles.jsonl`. The notes of the record say what is
   true of the place (its people, trade, dangers, what is under it) and agree with the design. A new
   culture, region or ruin kind gets its row, grounded as LORE (file and line), OWNER (his words) or EXTRAPOLATED
   (what it rests on: the region's look, its local materials, its neighbours), with the held mods that carry it.
   Who holds it is written twice over: `held_by` in plain words, and `influences` (FORMAT.md, Influences), one row
   per body with a hand in the place, each with its source. Read for them the lore's who-holds-what
   (`story/lore/extrapolation/argonia-4e201-state.md` §1, §2.5, §10.2: the Xeech-Leel's seat, its working offices,
   the Archwardens' forts and tolls, each city's government), the province plan's seats and branches
   (`story/design/quests/lines/province-plan.md`) and every line's page that puts a hall here. The body that
   decides day to day `governs` (`none` where nobody does); the body whose banner the place carries is `state` (the
   ruling party at its seat, the Archwardens at a fort they garrison); `guards` where the watch is someone else's
   people; a faction's seat, branch or hall is a `hall` row naming its spaces once the place is drafted; a body
   present without running anything is `presence`. A camp, an outpost, a ruin or a wreck needs its `governs` row
   alone. What the Xeech-Leel and the Toh-Reel-Ka are at the place (`the_state`) is written by its drafter when the
   place is drafted (place-design, The state here).
5. Write the record: every field, every aspect FORMAT.md requires (`look` and `source` only for a place without a design), and its terrain
   needs. Every sentence is written to the writing rules (the "Writing" section of `story/design/owner-bar.md` and
   `story/design/text/style-core.md`, read whole first) and passes the linter before it is saved: a town, hall, fort,
   source or place by name never does a person's act or is the doer of a passive (its elders, merchants or wardens
   do; a source place has pieces, it does not give or lend them); keep and hold only literally ("believe", not "hold
   to be"; "still bears its name", not "kept its name"); no one, someone and "rather than" are not used. The place's character notes (`idea`, `conflict`, `arrival`) are not research: `place-plan` writes them when
   the place is drafted, because the conflict and the arrival name its people. Every sentence of the summary, notes and gives passes the deliverability test (FORMAT.md, Deliverable in
   Skyrim): Skyrim and our mods can show or do it with at most a small addition (a thing placed, a person, a lock);
   every structure it names is one its kit builds, or is in the sources or named in the `source` note as added, from which mod's pieces; it
   agrees with the record's `siting` and with the ground: a water word (river, creek, lake, sea, docks, boats,
   fishing) names water the ground has within a few hundred metres of the place, and the `siting` names the water
   nearest it. A Hist pool is always a pool of Hist sap, never of water. The population and the
   footprint radius are early estimates that bind nobody: the place as designed and built sets both, and the record is
   then rewritten to it (`place-design`, The cast; `place-check`). Estimate the people from what Skyrim puts in a
   place of the same kind (`tools/places/populations.py`, RULES), spend no time on either figure, and leave both out
   of the prose. Settle the kind with care, since the design does rest on it: a place the lore makes a port or a city
   of note is a small city, not a town. A source holds a structure when its placed pieces or interiors show it, not
   when its style tags suggest it, and the `source` note says so as a plain sentence naming the source and the
   evidence ("Bonestrewn Grove, from King of the Murkmire, has cypress walkways on posts and two hide tents"),
   never a command or an id. A summary, note or give never butts a noun against a noun with the joining word left out, with any verb ("the temple people pray at", "built around a Hist its people say is asleep": lint B25): choose the form the sentence needs and vary it from place to place: the doer leads ("Cats climb that tree"); the fact on the noun ("a sleeping Hist", "sacred ground"); who says it leads ("According to the people who live there, the Hist around which the town is built is asleep"); a passive where the doer does not matter ("ground that is left untouched"); two sentences for two facts; who says it as the verb ("Each crew swears by its ship's figurehead"); a full relative with "that", "which", "where" or "through which", sparingly. "That" every time is one way, not the way. The `source` note is a first-idea build plan. For a place custom from kits it says "built custom from the
   <kit> kit", what the kit makes there and what is made new for it. For an allowed source it agrees with that source
   (rank 0 of the place card): it names that source and what it gives (layout, which interior serves as what),
   what is dropped, what is replaced with which pieces (a Nordic piece where an easy swap exists), and ends "Still to add: ...". When
   the allocated source gives little, the note says the place is built "from the pool", what the source still
   gives, and which pieces of the pool make the rest. It never says the source does not fit or that another
   source fits better; a better source is taken by `python -m tools.places sources-match --pin` (its `JUDGED`
   table) or its pieces are named as pool pieces. A source may serve several places; each is adapted
   differently, and the note says how this place differs from the others built from the same source. Sharing
   a source is never counted against it; each place on it is adapted to feel its own (place-plan, "Choose the
   source by looking"), and the cheapest change that makes a place fit is made first. Check: `pytest tools/tests/test_newworld_source_note.py`. Each note is about this
   place alone, drawn from what is particular to it; no sentence is shared with another place, with only the
   names changed. The overview adds what the summary does not. A place that is not a city or a town is written by "A
   minor place is a discovery" below: its name, what it is, its summary and the give to go there for. Importance: 5 shapes the province, 4 major, 3 regional, 2 local, 1 local colour.
6. Design who lives there, by race: the record's `demographics` (FORMAT.md, Demographics; the method is
   `story/design/world/92-demographics.md`). Start from `python -m tools.places demographics suggest <place>`: its
   region's shares of the ten races (`newworld/sources/demographics/regions.json`, each share with why and the lore
   it rests on) scaled by the place's kind. Then reason from the place's own facts, as its region's reasoning does:
   who rules it and whom they admit, its trade, its port, road or border, its history (a Dunmer house, a prison's
   heirs, a fort's quartermaster, a tribe's closed camp), and set the counts, summing to the population. The shares are the
   approximate target the place's cast is designed near; the counts are replaced by the cast as built. Write the
   `reasoning` (how its people differ from its region's, and why) and, for every race but the Argonians, `why`: who
   they are and why they live here, in words the place's `people` note agrees with. A race appears wherever the
   place gives it a reason and nowhere for a count; a small place of the region's own people is wholly Argonian. A
   region whose people the research changes has its row in `regions.json` changed by the same reasoning, every share
   with why and cites, the ten summing to one.
7. Carry Argonian life in what Black Marsh's own lore uses: the Hist, eggs, trade by water, raiding, ruins,
   beasts, kin, memory kept in speech and carving. Black Marsh is not a place of ledgers, rolls, registers,
   tallies and counts, and no place's life or play turns on them; a document appears only where it is natural (an
   outsider's papers).
8. List what the place gives the player as `gives` (FORMAT.md, Gives): hard gameplay, never local colour, from
   the whole range Skyrim's places give, several kinds and several of a kind where the place has them. A drafted place's
   people and stock point at a give by its place in this list, so where the list of one is written anew, the same commit sets
   `seq` in its `people.jsonl` and `give_seq` and the `place_give:` cites in its `newworld/sources/stock/places/` file to
   the new order; `python3 -m tools.newworld.build_db` refuses a record its people do not follow. A fight
   always names its reward. A note or a give promises only what Skyrim's own systems deliver (FORMAT.md,
   Deliverable in Skyrim). A seller's give (a `trader-*` kind) names the goods the player buys there, of the kinds
   the game sells and the player uses (arms and armour, arrows, potions and ingredients, tomes and scrolls, soul
   gems, tools, ingots and hides, clothes, cooked food and drink at an inn), fitted to who sells them and from
   where (place-stock, Traders' lists); a general trader names at least two such goods beyond food and plain
   wares. What the place makes and ships (stone, lime, pots, reed) is said as its own trade beside them, never as
   the shelf; a trade that yields only such goods gives its seller a useful line that fits them.
   `python3 -m tools.newworld.seller_lint` fails a row that names none. The gives fit the place: a hostile or abandoned place offers no service (no trader,
   bed, trainer, blessing or fence); a place holds one loot store, and a further store only as the reward of its
   own fight; a trade or an inn needs people to run it; an ore vein needs a mine, quarry, pit or seam the record
   names.
9. Give a settlement no hostile occupants and no other place (a village, a camp, a ruin) folded inside it: its
   extent contains only its own people and buildings. A friendly settlement gives no fight against people, inside
   or near it: the raiders at its landing, the robbers on its road and the haunted cellar under it are named in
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
   names the schools and the highest tier; a `communion` give at a tree its `communion` rows name; nothing of magic
   the table does not hold. A new seller or tree is a row of that table first.
13. Tier and source every note honestly: canon only where a source states it.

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
   true there at each stage. The design is built to deliver that list, and the record says each thing on it.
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
5. **What is happening now, what people do there, and the sound, light or smell**, each a consequence of the form (rule 9). Write who or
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

A change to one part is carried through all of them: record, design row, gives, dangers, travel, quests that send a player there
([consistency](../../../docs/design/consistency.md)).

`python3 -m tools.newworld.discovery check --base origin/main` fails a changed place whose summary, name, type or
marked give repeats another's; `python3 -m tools.newworld.discovery tricks` lists each place's
five tricks (mass, odd thing, what is under, what the player does, what is taken) and any two that are alike, and is read
before the one thing is settled; `python3 -m tools.newworld.discovery measure` counts how alike the minor places are.
`python3 -m tools.newworld.place_names check --base origin/main` fails a name with no derivation or with a word that nobody has
attested. Every promise is worded as [what the engine does](../../../docs/research/skyrim/minor-place-promises.md) allows.

## Finish

1. Save after every few places; on a restart continue from what the file holds.
2. Build (`python3 -m tools.newworld.refresh`: the tables, each place's wealth and the story digest, seconds for one
   changed record; commit what it says changed with the record) and check: no note text appears twice across all research files,
   nor the same sentence with only names swapped; the build runs with no place left unresearched;
   `python3 -m tools.newworld.place_danger check`, `python3 -m tools.newworld.travel check`,
   `python3 -m tools.newworld.place_designs check` (every place designed, no two outlines alike),
   `python3 -m tools.newworld.stylesdb check` (every place resolves to a building style, every town-like look
   agrees with its style, no other source file stores a style's columns) and
   `python3 -m tools.newworld.record_check` (the consistency checker's place rules: water words and siting against the
   ground, Hist pools as sap, and the gives against the disposition: no fight against people at a friendly lived
   place, no service at a hostile or abandoned one, a second loot store only as a fight's reward, a trade only
   with people, an ore vein only with a mine) show 0 problems. `python3 -m pytest -q tools/tests/test_places_demographics.py` passes: every region's
   ten shares sum to one with their reasons, and every place's `demographics` sums to its population with a reason for
   each race but the Argonians. A water fault is fixed in the record's words, never by moving the place.
3. Text review (the `text-review` skill): cheap `reader` agents, never the writer, read every sentence of the new
   or changed prose (`python3 -m tools.newworld.prose_lint --dump FILE` lists the fields) against the writing rules;
   the writer rewrites each flagged field whole, facts unchanged; then `python3 -m tools.newworld.prose_lint --base
   origin/main` reads 0 hard hits (the lane check runs it too).
4. The Atlas is where the owner reads these records. Build it in your worktree (`python -m tools.newworld.map_page`) and read
   some changed places' pages as he would: what changed shows at a glance. The landing records the page as owed, and the lead
   publishes it at the next tick (`world-build`, section 7, step 2).

## Change a record narrowly

A record that is already built on (a drafted or stocked place) is edited fact by fact: change the one field, note
or give, with the reason in the commit, and rebuild. A promise the place's builders cannot deliver is dropped or
changed only here, case by case, as the owner rules, never to avoid the work. After a change, the skills that
read the fact apply it by their own narrow step (`place-change`, `place-people`, `place-stock`).
