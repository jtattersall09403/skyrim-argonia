# How we design dungeons

**Design every dungeon on the assumption that the player will die in it, a lot.** They go back to their last save or bed, or an earlier one, play the stretch again and get further before they die to the next thing. That's how the player learns the place, which is the game we're making, in every kind of dungeon in this guide. Dark Souls is built on it.

**How easily it kills them comes from its danger band.** A dungeon in calm country kills now and then, while one in the worst of the marsh kills all the time. Within its band, when you're choosing between a harder version and a gentler one, take the harder. Don't soften a trap, give an ambush away, leave out a danger or make a safe practice room because somebody might die.

**Puzzles are different.** They're fun and difficult in every band, the calmest included. Section 4 says what makes a good one.

This guide is for whoever designs one of the fifty to a hundred dungeons of Black Marsh. It covers five kinds of dungeon, each made in its own way. Beside it are
[the examples](dungeon-examples.md) (one worked through room by room for each kind) and the catalogues in
[the research folder](../research/dungeon-design/v2/), which this guide points to and doesn't repeat. The owner's own words are in
[the brief](../research/dungeon-design/v2/owner-brief.md). They win over anything here.

**This guide is the one list of what a dungeon has to be.** Skills and briefs point to it and never repeat it. What the owner asks for is written in here the day they ask.

## 1. What holds for all of them

### What's fixed, and what's yours to choose

**Fixed for everyone:** the rules just below, the measured facts, the checks in section 14, and what the owner has said each kind of dungeon is.

**Everything else is a matter of taste, so you decide it afresh for each dungeon.** Where an enemy comes from, which trap goes where, how the boss comes in, what shape the place has, where the quiet moments fall, how much story there is. The lists and tables in this guide are there to widen the choice. They aren't sequences to follow or sets to complete. Something
that isn't on them is as good as something that is. Where a number is given for how many or how long, it only records what other games or our own examples did, so a reason of your own beats it.

Choose from what this place is, who's in it and what the player has just been through. Then look at the dungeons already designed (section 13). If yours does the same thing in the same way as one of them, do it another way. If every agent who read a paragraph here would build the same room from it, the paragraph is wrong, so say so.

**What we ask is that everything is on purpose.** Most of the tests in this guide are questions to answer, each with more than one good answer. Can somebody sprint through this? Can they shoot it from the door? Is there anything to hide behind? Yes and no are both fine, as long as the answer is true and you meant it. A row of swinging blades that a brave player can run through when the gap comes is a good trap. A puzzle that was meant to take ten minutes, but that somebody can run through because nobody checked, is a mistake. Write down which it is.

### Before you start

A dungeon isn't designed once. It's reviewed and reworked round and round until it passes (section 15).

- **Read the place's record, whole.** It says what the place was, who's in it now, what the quests need from it and how its people treat a stranger. The design has to agree with it. Then find who else wants something from it: the rows for ties and for what places give (`place_tie`, `place_give`) and the quest that sends the player there often hold half of a good prize.
- **Find out what has already been decided about it.** The record shows what's left, but not what was taken out. Search for the place's id and name in the owner's rulings (`docs/owner-rulings.md`, `docs/rulings-index.jsonl`) and in the review rows (`newworld/proposals/issue-166/*.json`, `province.json` above all). Check everybody and everything that you add against those. What the owner has cut stays cut, unless something they've said since changes it.
- **The danger band is `danger_band_id` in that record.** It's how strong the place is inside. If the record calls the loot better than the band, that's a reason to go in. It doesn't make a second band.
- **Read what every other dungeon already does, before you have an idea.** `python3 tools/newworld/dungeon_cards.py read <place>` prints it: every puzzle with its answer, every trap, ambush, boss, opening, ending and best moment that we've used so far, in all of them. Read it whole. It's what makes yours the only one of its kind from the first idea, instead of being sent back later because it's too like another. Section 13 says how the cards work.
- **Write down your own idea before you open the worked examples.** The main idea, the way through and the ending, a page of it. The first three dungeons made with this guide each came out as the example of their kind again, with five to eight things the same, without their designers noticing. The examples show how much a design has to say. They aren't where ideas come from. Then make the table that compares yours with the example, job by job (section 13), while it's still cheap to change.
- **Settle three things early, because everything else is drawn round them:** the length, the shape of the building, and where somebody could climb. A wall that's meant to stop people nearly always has to lean out, by a third of a right angle or more (section 10), which changes the building.

### The rules

- **Deadliness comes from the danger band.** Each part of the province has one, from Settled through Wild, Dangerous and Deadly to Lethal, each step up being deadlier than the one below. What rises: how hard things hit, how strong and how many the enemies are, how many mistakes you can make before you die, and how closely one danger follows another. In Settled country a trap hurts and a bad fight kills. In Lethal country two mistakes do (sometimes only one).
  Judge every danger against the player who belongs in that band, never against a new one ("Who you're designing for", below). A new character should find the worst places impossible. They come back when they've trained, because that's the game. Nothing is ever set to the player's level. How hard a **puzzle** is to work out has nothing to do with the band.
- **There's a short way out at the end.** Nearly every dungeon has one, from where it finishes to the outside or to the front door. It's made to open only from the inside, so that it isn't the way in. Having beaten the place, the player shouldn't have to trudge back through it. Leave it out only for a good reason, which you write down. What it is depends on the place: a bar you lift, a bridge you lower, a ledge to drop from, a hole into the sea, a stair behind a false wall. If it's a drop, somebody could try to climb up it, so read "Ways that only work one way" in section 10.
- **Traps can always be spotted, but it's always hard.** Somebody patient who knows how to look could find nearly any trap before it goes off. Most people won't, the first time (section 8). In a dark place, judge that by the light of a torch in the player's hand. Remember that somebody without one is seeing nothing.
- **Ambushes and enemies owe the player no sign at all.** They know next time. Somewhere that looks safe can be the worst place in the building.
- **Healing is potions and beds.** A bed is a bonfire. Anyone who runs out loads an earlier save, or leaves, rests and buys more.
- **Whoever built it had a reason.** Every trap, gate and puzzle was made by the people who built the place or the people who live there now, to do a job for them. Write down what it was used for on an ordinary day. Write down too how they got past it themselves each morning. Ask it of the way through as well: everything on the top floor was carried up there somehow. The player has to be able to find the reason out, because one that only the designer knows is half a reason.
- **When something that runs is stopped, everything it was driving stops too.** Go through the place and say what each part does the moment after, and an hour after, and when it starts again if the player needs it later: the air, the current, the noise, the light, what the creatures eat. Follow water the whole way, with a height at each point, because it only runs downhill. Warm air goes the other way, leaving by the highest hole. Ask what an Argonian, who breathes it, could do in every setting, the cold and still ones too.
- **Keep everything simple, not only the puzzles.** The first five dungeons made with this guide were all overcomplicated. The owner saw it as soon as they walked round the maps. A room, a trap, a fight or a piece of backstory does one job that can be told in two or three plain sentences to somebody who has never heard of the place. If the telling needs a third condition, an exception or a person's history, take parts out until it doesn't. Ask of each thing: if I took this out, would the player miss it? If not, it goes. A room with one good thing in it is better than a room with four.
- **Every single thing makes sense, followed through.** Most of what looked odd in the first five came from a sentence that sounded right but that nobody had followed to the end. For each thing the player can do, say what happens next and check that it's true. Two examples from Ninth Shaft: "step over the string or cut it", when cutting a string that holds up a row of tin cups drops the cups and wakes everybody. Another is a smuggler who sells the right to dig through a barred gate, out of reach, in a place where everybody attacks on sight. The next mistake will look different, so follow everything through instead of only looking for strings and gates.
- **Every branch is followed to where it ends. The order has to work when somebody walks it.** "You fall off the stair" isn't the end of anything. "Branches, and the order of things", below, says what to write.
- **Everybody is there for the player.** The player sees a figure in the dark and asks: will they attack me, can I talk to them, what have they got, and do I care why they're here? Answer that for each person, in that order. If they attack on sight, they're a fight, so say what sort of fight it is and what beating them gets you. Their name and their reasons go in only if the player can find them out and they change something. **Most enemies don't need a name.** When somebody does, say who they are the first time and remind the reader in a few words every time after that, because places get read out of order: "Safiya, who leads the smugglers" rather than just "Safiya".
- **Say who everybody is: their race and whether they're a man or a woman.** Choose both on purpose, from who would be in this place. Read the place's record and the lore for who lives there, who passes through and who'd have a reason to come. Then use it the first time they're mentioned and wherever somebody could mix them up: "an Argonian woman with a lantern", "the old Dunmer man who feeds the goats", never just "a man". A gang, a garrison or a tribe is a mix that makes sense for it, with women as well as men in every sort of job. A beast or a body gets the same care: whose bones are they?
- **People in a hostile place attack on sight.** They don't bargain, warn, sell or chat. A boss with a reason to may say something first ("Finding out the story", below). Otherwise somebody can be talked to only if they aren't hostile at all, such as a prisoner, a stranded traveller or a person that a quest puts there. In that case the design says so and says why nobody has harmed them.
- **A puzzle is a simple idea that's hard to spot,** never a complicated one. The answer can be told in two sentences and one picture. Section 4 has the tests, which hold for every puzzle in every kind of dungeon.
- **A puzzle has to be solved.** There's no way round it. Very rarely there may be one, hidden, never hinted at and at least as hard: past a terrible fight, for example.
- **The player can always get back out.** From every room, at every moment and with the machinery set any way at all, there's a way back to the open air. It doesn't need the boss beaten, the next puzzle solved or a fight won that they've just found they can't win. It holds after a drop, a door that shuts behind them and a flooded passage, and for a climber who got in by a way nobody expected. It may be long, wet, dark and dangerous. Being lost, beaten or baffled is fine. **The one exception is a room that's locked on purpose for a fight,** such as a boss's or a miniboss's, as in Zelda. The door shuts behind them and opens when the fight is won. Somebody too weak for it dies and goes back to their last save.
- **Too weak means go away and get stronger.** The difficulty is fixed and the player trains up to meet it. They walk out, train somewhere else and come back. That's the only help they get. Nothing in a dungeon makes it easier for somebody who's struggling: a boss who stays hurt while they go and sleep, a safe room beside a fight so that they can wear it down in turns, an enemy who goes away after enough deaths, a gentler way round. Where a boss's room doesn't lock, whoever leaves the fight meets it again from the beginning, at full health.
- **Nothing breaks the lore.** That goes for the main idea first, then for everything else: every god, people, creature, object, pastime, tool, trade, food, drink and custom is one that our lore files or the Elder Scrolls games have. Call it what they call it. "Know what's true before you use it", below, says how to check.
- **Every living thing comes from Skyrim or from a mod,** bosses included, and so do the walking dead. We never make a new one ("Only what our game can do", below).
- **No puzzle depends on anything alive.** Enemies make a puzzle dungeon harder but never make it work (section 9, "Enemies in a puzzle dungeon").
- **No lists, tallies, rolls, ledgers or accounts.** They don't suit Black Marsh. Nobody in a dungeon keeps books, least of all a bandit. So they're never the prize, the clue, the trade or what somebody is busy with. A letter or a few lines on a wall, left by one person for another, is fine now and then.
- **Nobody is a slave or is bought or sold.** Slavery is over by 4E 201. What's abused is [the Owing](the-owing.md): somebody is made to work off a wrong that they never did, or a debt that keeps growing. Read that page before you put a captive in a dungeon.
- **People say what they mean.** If somebody would tell the player a thing, they tell it plainly. Don't break a warning off half way, or have somebody hold something back, only to make it mysterious.
- **Nobody forgets that they've met the player.** If a prisoner has talked to them, or a whole hall has seen them and lost them, say what both sides do next.
- **An ambush can be very simple.** Somebody round a corner or in a niche is enough. Where they come from is chosen each time (section 9).
- **The player can climb.** Any plain wall in the dungeon can be climbed as far as their stamina lasts, so every design has to allow for it. Some should use it. A drop, a pit or a ladder kicked down works one way only if it's tall enough or leans out. With potions somebody will still get up it now and then. That's allowed. The dungeon can still be finished when they do (section 10).
- **Different characters solve some things differently,** where that comes naturally. A fire spell and a torch both light the oil. If a room needs a spell, the scroll is in the dungeon, while the spell is on sale somewhere the player has been.
- **Cover is decided, everywhere.** For each area, decide whether there's anything to get behind, under or on top of, what it stops, whether it lasts, and what it's for. No cover at all is a good answer when you chose it. The room of a major boss has cover made for that fight (sections 9 and 10).
- **A room with a boss in it is built for that boss.** Its size, height, floor and cover are decided with the fight, before the rooms round it (section 9).
- **The last room is no more complicated than any other.** It's easy to put everything into it. It still has one idea, as few people as it needs, and two or three plain sentences that tell it. **Last fights get too full more often than anything else in a design.** So list every part of the fight: each attack, each thing in the room that can be used, each rule about when something works. Keep one thing that the enemy does to you, one thing in the room that you use and, if the fight has stages, one change for each stage. Take away everything else, one part at a time. If the fight is still good without a part, it stays out. A mend after a review is where most of the extra parts come from, so make the list again after every round.
- **Most dungeons end simply.** You beat the boss, or get to the last room, then you take the prize and leave. That's how Dark Souls levels and Zelda dungeons end. It's a good ending. Don't add a choice at the last moment, such as who gets the prize, what becomes of the creature or whom to side with. When a dungeon can end in more than one way, it's because of something the player did or decided earlier, usually in the quest that sent them. Most have only one end.
- **How long** depends partly on the danger band. Lengths are mixed across the province ("How long, and how lengths are spread", below).

### Branches, and the order of things

**A branch is anything that takes the player off the line you had in mind.** They fall, or they're knocked over an edge. They run away from the fight, wake everybody, take the other door, miss the key, kill the person they needed, or climb where nobody was meant to. They jump down on purpose, because they can see somewhere to go. In a game where people die and blunder this much, the branches are half the dungeon.

**To find them all, stand in each place and ask three things.** Where could I go from here, by falling, jumping, climbing, swimming or opening something? Who can see or hear me from here, on this floor or any other? What do they do about it? What could I do to anybody or anything that I can see from here? Big open spaces need this most, such as a walkway over a cavern, a balcony or a well, because the floors above and below are one place. If the answer is that nobody notices, or that it doesn't matter, say so and say why.

For each one, write the answers to these. Put the short version on the one page, right where the branch begins:

1. **Are they dead?** If it depends on their health, say how much it costs as well as who lives through it.
2. **Where are they now?** The room, the floor and what they're standing on.
3. **What's there with them?** Danger, something to find, or nothing at all.
4. **How do they go on?** Back to where they were, or onwards from there? Say by which door, stair or wall.
5. **What have they missed or skipped,** and does everything later still work without it?

*For instance:* in Ninth Shaft a man with a spear can drive you off the open side of a stair. The first page said that you fall. It stopped there. In full, you land on burnt beams at the bottom of the shaft and lose about 130 health. If you live, there's a dead sailor to search before you climb five metres to the landing that the stair was taking you to.

Then follow what comes after that in the same way, until each branch has joined the main way again, led out of the place or killed them. If you can't say where one goes, it isn't designed yet.

**Order.** Walk the whole dungeon from the first place to the last, in the order that the player would.

- **From each place to the next, name the way:** which door, stair, climb or swim, and which floor it comes out on. The player shouldn't have to pass a later place to reach the next one. If two come close together, the nearer one has the lower number.
- **Where the way splits,** finish one side before you start the other, saying which side is which. Where the player comes back to a room, that second visit is a place of its own.
- **Nothing is needed before it can be had.** Go through the keys, the facts, the names and the skills in the order they turn up. A locked door that's seen before its key is good, as long as you meant it.
- **The order does something.** A thing is met alone before it's met with something else. The rest comes before the hard part or after it, on purpose. A surprise isn't given away by the room before it.
- **The number on the map stands on the very spot where the thing happens,** on the right floor. One mark that was a metre out, over the edge of a walkway, put a place on the floor below and made the whole order look wrong.

### From one area to the next

**Nobody designs the joins, so that's where things go wrong.** The rooms on each side are fine, but between them somebody has to climb out of deep water, or arrives at a cliff with no stamina left. Take every door, stair, hole, pool and edge that leads from one place to another as a small place of its own and answer these:

1. **What are they doing? What do they have to do next?** Can one follow straight on from the other? Somebody who's swimming can't start to climb, so there have to be steps, a shore or a ledge where they can stand first. Somebody who's climbing hasn't got a weapon in their hands. Our mods let people fight while they swim, but [nobody has seen it yet](../research/skyrim/minor-place-promises.md), so never make a blow struck in the water the only way on. Give every fight in water a dry ledge.
2. **How do they arrive?** Out of breath, short of stamina, hurt, with their torch out, in the open. Is there somewhere to put that right before the next hard thing, or did you mean there not to be?
3. **What do they see first? Who sees them?** If they're noticed on the way through, what happens? Follow it as a branch (above). "Then they've seen you" isn't an answer. Do they shoot, come down after you, shut the door, or wait at the top? Can you go back? Does it ever calm down?
4. **Can they go back the way they came?** And if they do, what's different?

*For instance:* the flooded tunnel in Ninth Shaft comes up in a well that has to be climbed while two smugglers saw above it. The page said that you come up and climb. It didn't say how you get out of the water or what they do if they see you, while the ledge it promised wasn't in the design.

### Carrying on from the place before

**Each place starts as the one before it left things.** Read every two neighbours together before you follow each person, thing and noise through the whole dungeon by itself.

- **People go on with what they were doing.** If two men are sawing in one place, the next one says who they are and what's become of the saw.
- **Say a thing where the player first sees it,** and not where it's first useful. If a strongbox hangs in the water that they've just swum through, that's where it belongs on the page, with why they can't open it yet. Later on they come back to it, where the page says that it's the same one.
- **The same name for the same thing,** every time.
- **What they did still counts.** The door they broke is broken, the guard they killed isn't on his round and the alarm they set off is why everybody's awake.
- **What they carry, know and have used up comes with them.**

### Doing it the way you meant has to matter

**If the player is meant to do something in a certain way, something bad happens to somebody who doesn't.** Otherwise there's no point in working it out. In the first version of Ninth Shaft's well, you were meant to climb while two men were sawing and stay hidden while one of them looked down. If he saw you, nothing much happened, so the quickest thing was to ignore the saw and climb. Now he pushes a block of stone down the well.

So for everything that the player should time, notice, avoid, find or work out, **go through it once more as somebody who can't be bothered.** They walk straight on, run through, or let themselves be seen. What does it cost them? Then choose one of these on purpose:

1. **It goes badly.** They're killed, badly hurt, hunted by more than they can fight, or thrown back a good way. This is the usual answer. How badly depends on the danger band, but even in the easiest one they should wish that they'd done it properly. It follows from what they did, it comes quickly, and they can tell afterwards why it happened.
2. **It's another way through that you meant to be there.** Many places are better for having two or three: creep past, fight, or drop something on them. Each has its own price or asks for its own skill, so that none of them is plainly the easiest for everybody.
3. **It really doesn't matter.** Then don't pretend that it does. Take out the timing, the lookout or the warning, and leave the place simple.

Look out for these as well:

- **Being caught isn't always the end.** A few seconds to save yourself, or a harder way on afterwards, often makes a better story than dying at once. It has to be harder than doing it properly, though.
- **Cleverness isn't laziness.** Somebody who had to think or take a risk to find a way that you didn't think of has earned it. Somebody who only walked on hasn't.
- **A puzzle is different.** A wrong try at a puzzle mostly just doesn't work but shows them something (section 4). It needn't hurt.
- **A trap that's more trouble to avoid than to walk into** isn't a trap. Compare the two.

### Trying to break the order

**Somebody will try to do it in another order.** They come in and see a door across a gap, where they're meant to arrive in an hour's time. They know a jump spell, so they go there now. Before anybody else reads the design, go through the whole of it as somebody who wants to break it. In the review a fresh reader does the same (section 15).

**They may have any of these.** All of them are in our game or planned for it:

| What they use | Where to try it |
|---|---|
| **Climbing,** up and sideways, with potions | Every wall, pillar, statue and root (section 10) |
| **A jump spell.** There are three strengths. The weakest is cheap and learnt early | Every gap, pit, ledge and low wall. Nobody has measured how high or how far they go, so take it that anything kept apart only by distance gets crossed |
| **Levitate** | Every shaft, balcony and door high up. Every floor that you aren't meant to touch |
| **A spell that slows a fall** | Every drop that's meant to be too far |
| **Walking on water** | Every pool, moat and flooded room, and whatever stands just above the water once it has risen |
| **Breathing water, swimming faster, or being an Argonian** | Every flooded way, for as long as they like |
| **A spell that carries them to whoever they aim it at** | Anybody they can see across a gap, up on a ledge or behind bars |
| **Marking a spot and coming back to it from anywhere** | Mark the spot, change the machine, then come back. Do it out of a locked room as well |
| **A called-up creature, a companion or a dead body** | Every plate, pan, bowl and line that something's weight or touch sets off |
| **A bow, a spell or telekinesis, from far off** | Everything that reacts to a blow or can be picked up |
| **The powers in section 11,** and any that other dungeons give | Everything |
| **Nothing at all** | Drop down on purpose. Ride on what moves, or stand in its way. Slip through as it shuts. Pull the second lever first, or the same one twice. Kill somebody early. Leave in the middle and come back. Save and load |

**How to do it.** Stand at each numbered place, with the machine set every way that it can be. What's the furthest thing you can see from here, or could fall, swim or shout to? Try to get to it with each thing in the table. Do it again for every puzzle: what's the best way round it for somebody who has everything? For each way that works, answer these:

1. **Can the dungeon still be finished from there,** with the potion drunk and the spell worn off? This one is always yes. If it isn't, the design is broken.
2. **Which puzzles have they gone round?** A puzzle has to be solved, so the answer should be none. The climb in section 10 that takes potions and a great deal of trouble is let off.
3. **What have they missed or met too soon?** A key, a tablet, the boss, the one who explains it all. Does everything that comes later still happen?
4. **Is anything now the wrong way round?** They hold a key to a door that they've come in behind. Somebody tells them to go where they've been.

**What to do about it,** the best first:

- **Make getting there early gain them nothing.** What holds the player back should be something *shut*, which only the puzzle opens. A gap, a height or a pool only slows people down, so never let one be the lock. In Xal-Bok the far door on each floor of the well opens when the great serpent comes up against it. Whoever floats across without him finds it shut.
- **Shut the way.** A ceiling, bars right up to the roof, or the smooth stone that nobody can climb.
- **Let it stand.** It's a clever trick, it costs them something, it skips no puzzle and the dungeon can still be finished. Write it down so that nobody mends it later by mistake.
- **Never cheat.** No unseen walls, no spells that stop working in here, nobody who appears because they came the wrong way.

Each way that works goes in the plan as a link of the kind `"break"`. The plan checker then plays the dungeon with it open, in every order. Each puzzle in the plan also says what the best try at getting round it was and what came of it (section 14).

### Finding out the story

**If there's a story behind the place, a player who wants it can find it out.** They don't have to. Somebody who only came to fight can walk past all of it and still finish. But a story that only the designer knows isn't in the game.

**So write the story down as a short list of facts. Beside each one put how the player learns it** and in which room. Do it afresh for each dungeon, from who and what is really there:

| How they learn it | Good for | What to watch |
|---|---|---|
| **Somebody who isn't an enemy** | Nearly anything, since the player can ask. A prisoner, somebody hurt or lost, a ghost, one of the gang who wants to leave | They need a good reason to be there and still alive. The player may never meet them, or may kill them |
| **Something to read** | Names, dates, reasons, and what people thought. A letter, an order nailed to a door, a diary, words cut in a wall | Somebody had a reason both to write it and to leave it there. Keep it short. **Write it as the kind of thing it is.** A letter, a diary or an order sounds like the one person who wrote it. Words that a people cut in stone to record their history or a myth are a solemn record: what happened, in order, told of "the kings" or "nine warriors". Nobody says "I" in them, speaks to the reader or gives an opinion. Whichever it is, it stops at its last fact, with no clever or dramatic line added at the end. One or two good ones are better than ten |
| **What's lying there** | What happened and where: how the bodies lie, what's burnt, what's been taken, a picture on a wall | It has to be big enough to see. The journal can write down one or two small things ("Only count on what the player can really see"). It can't tell the whole story by itself. A room can show that these people were killed. It can't show who they were or why |
| **What enemies say to each other** | What they want and what they're afraid of | They have to be close enough to hear, while the player has to have kept hidden |
| **A boss who talks before the fight** | Who they are and why they won't let you leave | See below |
| **Somebody outside** | What people nearby believe about the place, which may be wrong | The player may come without having met them |

- **Where everybody attacks on sight, nobody will tell the player anything.** The story then needs something to read, or somebody who's an exception for a good reason.
- **Things to see and things to read go together.** The bodies make the player wonder, then the letter answers. Somebody who reads nothing should still have a rough idea that something happened here.
- **When a quest sends the player in to learn something, they find it and read it.** It's in words cut in stone, a scroll, a notebook or a letter, beside what there is to see. About five things hold everything that the quest needs. The quest moves on at the moment they read each one, so they have to find it. The way through leads to each, and nobody can lose one before they've read it. Anything else to read is there for flavour, and the quest never waits for it. Write the words in full with the design. They belong to whoever wrote them, for a reason of their own.
- **Put what matters most where the player goes anyway.** The rest can be off to one side, as a reward for looking.
- **Nothing important is learnt in only one place,** if that place can be missed or that person can be dead.
- **Don't tell all of it.** Something may stay unknown, if you meant it to and you know the answer.

**A boss can talk first.** It works in our game: a man walked up to the player and spoke, the player chose an answer, after which he attacked ([the blocks we've built](blocks.md), `speaks_first` and `speaker_hostile`). It suits somebody with a reason to talk, who's proud or curious, or wants something from the player. It doesn't suit a beast, or a gang that kills whoever walks in. Four rules go with it:

1. **It's short,** two or three lines with one answer from the player, because they'll hear it again each time they die.
2. **It never lets them off the fight** (section 9, "A boss can't be skipped"). Every answer ends in it.
3. **Say what happens if they shoot first,** or creep up behind. The boss fights without saying anything.
4. **So whatever the boss would have told them can be found somewhere else too,** on the body or in the room behind.

*For instance:* everybody in Ninth Shaft attacks on sight. Pictures scratched on a wall show giant birds, men with crossbows and miners walking away. A notebook on a dead guard says why they shot the birds. A collector's letter shows what the smugglers do with the bones now.

### The main idea mustn't be stupid

There's no better word for it. An idea can keep every rule in this guide and still be silly. The one that led to this rule was a temple where splashing water on a grey wall turned it into a coloured picture. It had a reason, a history and nine puzzles, and the owner saw at once that it was stupid. Nobody who'd worked on it had said so.

**So say the idea in one sentence and ask the owner's question of it.** Could this plausibly be in an Elder Scrolls game made by Bethesda, or a Dark Souls or Elden Ring game made by FromSoftware, set in Black Marsh in 4E 201? Ask it three times:

1. **Style.** Does it look and feel like something from those games, in this province at this time?
2. **Structure.** Is it the sort of thing that they build a whole dungeon on?
3. **Quality.** Is it as good as what they'd have put in?

Answer by naming the dungeon or the level of theirs that it could stand beside, and why. If you can't name one, or you'd be surprised to meet it in any of those games, throw it away.

It's the sentence that the whole dungeon rests on. "You raise the water, the barge floats up, and now you can reach the door" is a good one: a player can see it, and they're already wondering what else floats. If a player would say "what?" or "why would it do that?", don't explain it better. Find another. Signs of a bad one:

- It needs a second sentence to say why such a thing would be there at all.
- It's magic that does one odd thing, found nowhere else in the Elder Scrolls, and it's there only so that there can be a puzzle.
- What the player does looks daft on the screen, or nothing much happens when they do it.
- It's clever to read about but there's nothing to play with.

**When a dungeon is asked for with a theme, begin with the plain meaning of it.** "Water levels" means water going up and down, with everything that follows: things that float rise and sink, somewhere you could walk is now a swim, a ledge comes within reach and a door goes under. Get everything you can out of that before you look for anything stranger.

**It's judged before anything else is designed.** Once the idea is a few sentences long, a fresh agent reads only those, answers the owner's question and says whether our game can do it and whether it breaks the lore. A whole dungeon should never be built on an idea that nobody has looked at. A small puzzle dungeon or a major one goes through more than that, which comes next.

### The main idea of a puzzle dungeon

**In a small puzzle dungeon or a major one, the main idea is made the way a good puzzle is.** The owner has played four puzzles in 3D and liked them very much: the long floor over a cellar of pillars, the slope with a stair hidden under it, the stone guard that moves when nobody's looking, and the four rooms on one chain. All four can be played from the Atlas, and section 4 tells the first two. Play them before you think of an idea. This is what they share:

- One plain thing does something that you can see. A slab holds or tips. A stone rises. A statue moves. A chain drags a stone along.
- After a minute you're sure that you know what it's for. You're right, but only about half of it.
- The other half was in front of you the whole time.
- Nothing alive has to play its part.
- You could tell a friend the whole of it in two sentences.

So look for **one big, plain thing in the building, with one simple rule** that the player has understood within the first few rooms. What makes the dungeon hard is how much follows from that rule. It's never hard because there are more rules. Hold the idea to the tests in section 4, "A simple idea that's hard to spot", read for a whole building:

| The test for a puzzle | The same test for a main idea |
|---|---|
| One thing to realise | One rule for the whole building, in one sentence without an "and". Each puzzle inside has something of its own to realise, which follows from that rule |
| Two sentences and one picture | They tell what the thing does and what the player finally does with it |
| Few parts | One great thing with two or three settings. Take each part out in your head. If the dungeon still stands, that part was clutter |
| It hides in plain sight | The player sees the great thing early, then uses it all the way through. What else it can do was in view every time |
| The wrong idea is a good one | Say what nearly everybody takes it for at the start. They should be right for a while, so that nobody has been lied to. Then comes a room where that isn't enough |
| Failing shows them something | Each section shows one more thing that follows from the rule. By the last, they can see the rest for themselves |
| Once it's seen, it's quick | Any change takes a few seconds, close to where it's needed. Nobody trudges about to try an idea |
| Nobody needs pen and paper | One look tells them how the building is set |
| Something turns their head towards it | The way through keeps bringing them back past it, each time from a new side |
| Nobody gets round it | No climb, jump, spell or potion does the great thing's job ("Trying to break the order", below) |

*One that fails:* four wings, each with a machine of its own, that each give a piece for the door in the middle. That's four small ideas with a corridor between them. There's nothing about the building to realise.

Keeping it clear when there are thirty rooms is a job of its own (section 6, "Keeping a big one clear").

**How to find it.** The first idea is hardly ever the best one.

1. **Write at least five,** each in a few sentences. They're different only if the player would do different things in them. The same idea in other clothes doesn't count.
2. **Research each of them.** Take what the player would do in it, then find where games like ours have built a level on that: 3D games with exploring and fighting, Zelda, Dark Souls and Skyrim first. Go through the rooms of at least three such levels, as "Research what you're using", below, describes. What did they do with it, and in what order? What did players love, and what did they hate? What has nobody done with it? [The study of water](../../newworld/proposals/issue-169/paper/xalbok/water-research.md) that was made for Xal-Bok shows how much to find out.
3. **Refine them.** Change them, join two, throw some out. Then write each one that's left in no more than ten sentences. They say what the great thing is, its rule, what nearly everybody will think first, what each section would show, and what the last puzzle asks. Beside them go the place in Skyrim or our mods that already does it (or, for a major dungeon, does each of its parts: section 14), and the lines of lore that it rests on.
4. **Three fresh agents choose, each alone.** They read those sentences and nothing else of the design, with sections 1 and 4 of this guide. For each idea they answer the three questions that throw one out: could it be in a game by Bethesda or FromSoftware set here, can our game do it, and does it agree with the lore? Then they put the ones that are left in order, going by the tests in the table above and quoting the test for each thing they hold against one. **The idea that most of them put first is the one you design.** If each of them picks a different one, choose among those three and write down why. If none is left, go back to the start.
5. **Look at it again when the design is finished.** Extra parts creep in with every mend. Put what's on the page through the table once more.

### Only what our game can do

**Write only what our game can really do. Anything you can't show it doing, treat as impossible. Leave it out.** Our game is Skyrim's engine with our mods rather than a tabletop game. The rule covers everything in a design: what enemies do, what the player is allowed to do, how things move, what the room does, and every answer to a puzzle. It covers every stage too, from the first idea to what gets built.

For each event, answer three questions:

1. **What would somebody holding a controller press? What would they see on the screen?**
2. **What makes it happen?** Name the animation, the piece, the script or the mod, then say where you found that it does this. "It seems likely" isn't an answer. Look it up.
3. **Would it look right in an Elder Scrolls game,** or does it only work as a sentence in a story?

If you can't answer all three, change it to something plainer that the game does, or take it out. Something new can be made for a place that depends on it, but then it goes in the table of "Can we build it?" (section 14), with how sure we are and a plainer version. It's never just written in as if it worked.

**Never write that the player can do something unless it's been made to work.** One sentence such as "they can pull the pole out of his hands" is a promise. The builder will look for a way to keep it when there isn't one. The examples that led to this rule were a hand coming up through a gap in the stairs, a boathook closing round an ankle, and a man swinging himself up through a hole. They're only examples. The next mistake will look different, so ask the questions of everything instead of just looking for hooks and ankles.

**What a fight is made of.** An attack hits, or it's dodged, blocked or parried. A hit takes health. It may also stagger. That's all it does. Nobody is hit in the left ankle, has their shield pulled down, or is held.

| Who | What they can do in a fight |
|---|---|
| **The player** | Move, sprint, jump, roll or step back, block, parry at the right moment, bash, strike, strike heavily, stab from behind, shoot, cast, drink, change weapon, climb a wall, and get behind something |
| **People** | Strike, strike heavily, sweep a weapon round so that it hits everybody in reach, strike several times in a row, block, bash, shoot, cast, drink a potion, draw another weapon, shout a line, call the others, run away, come closer or keep off |
| **Creatures** | Only the attacks that their body has. [Section 7 of what we've measured](../research/dungeon-design/v2/skyrim-measured.md) lists them for the 81 kinds big enough to be a boss. For the others, [the catalogue](../research/dungeon-design/v2/enemies.md) names the body, so its attacks have to be read from the mod before a fight rests on them |

- **Take each attack from those lists,** writing its name beside it. If it isn't there, it needs an animation or a script of its own, so it goes in the table of "Can we build it?" (section 14) with a plainer version. Don't rest a fight on one.
- **What makes fights different is who, with what, in which order, how fast, with whom and where.** A man with a long weapon on a narrow stair with a drop beside it is a good fight, even though all he does is thrust, sweep and bash.
- **The player reads an attack from the whole body:** the arm goes back, the weapon goes up, the creature crouches. Don't write a sign so small that nobody would see it from three metres away.
- **Being pushed over an edge** needs a script we haven't tried yet. Use it only where the place depends on it. Then put it in the table.

**How people and creatures get about.** They walk, run, use stairs and doors, swim if they're that sort, and fly if they're that sort. For an ambush, they wait where they are, out of sight, until something wakes them. They don't climb through holes, swing on ropes, drop from beams or crawl through gaps, unless their own body has that movement and you've found it.

**What people can be seen doing.** This is the whole list too. It comes from [every movement that Skyrim's people have](../research/dungeon-design/v2/people-and-creatures-can.md), with the name of each.

| | What it covers |
|---|---|
| **Keeping still** | Stand, sit on a chair, a bench, a ledge or the ground, lie, sleep, lean on a wall, a rail or a table, kneel, pray |
| **Working at something** | Sweep, cook, stir, hammer, sharpen, smith, tan, mix potions, mine, chop wood, hoe, search a chest or a table, pick a lock. There has to be a place made for it where they do it |
| **Passing the time** | Eat, drink, read, write, warm their hands, look into the distance, play a flute, a lute or a drum, talk to somebody |
| **Carrying as they walk** | A torch, a basket, a pot or a tray of drinks, as well as weapons, shields and clothes. A bucket, but only between a place to fill it and a place to pour it out |
| **Getting about** | Walk, run, creep, swim, use stairs, open doors and lock them, walk a round with stops, facing a set way at each |
| **Noticing** | See and hear the player, and hear a noise that our script makes. They don't notice a body, a lamp that's gone out, an open door or a missing thing unless a script of ours makes them |
| **Speaking** | A line as you pass, a talk between two of them, a shout in a fight, walking up to you to say something |
| **Handling things** | Pull a lever that's part of their job, pick a thing up and put it down |
| **When beaten** | Cower, give up, lie wounded, stand with their hands tied |

They have no movement for carrying a thing under an arm, on a shoulder or on their back, for a lantern in the hand, or for hauling, pushing, turning a winch, rowing, fishing, weaving, mending, washing, climbing a ladder or playing a game. **Say it with something that they do have.** Two women sit at a table, talking, with a game laid out on a mat between them. Somebody walks about with a torch rather than a lantern. A woman stands at the winch while our script turns it. If a place depends on a movement that isn't here, it has to be made, so it goes in the table of "Can we build it?" (section 14).

**Every living thing in a dungeon comes from Skyrim or from a mod, doing what it already does.** That covers people, animals, monsters, the walking dead, minibosses and bosses. It can be from a mod that we have or from one that you go and find. We never make a new one, because a creature with a body of its own needs its own skeleton, movements and behaviour. Some that came ready made slid about like statues when we put them in, because one part of that was wrong. We're making fifty to a hundred dungeons, so that can't be risked in any of them. **A big model moved about by a script is a machine. Never pass one off as something alive.**

**If nothing that we have suits the place, look for a mod.** Search Nexus for the creature. Check that it's for Skyrim Special Edition, that its page lets us depend on it, that it isn't built on another company's models, and what people say about its faults. Then it goes in `mods/dependencies.json` and the credits like any other mod (the skill [mod-stack](../../.claude/skills/mod-stack/SKILL.md)). Nothing in the design rests on it until somebody has opened the mod and read which attacks and movements its body really has. If you don't find one, choose another creature.

| To an existing creature | What we can do |
|---|---|
| **Easy, needing no new art** | Change its name, health, level, how hard it hits, and whether its blows carry poison or disease. Say whose side it's on, how readily it attacks, where it waits and the round that it walks. Put it in a room that makes it different, which does more than all the rest |
| **Possible but not tried by us** | Make it bigger or smaller, faster or slower. Give it another skin that Skyrim or a mod already has for it. Give somebody other weapons, armour or spells part of the way through a fight, or have them break off and come back. Have it lie asleep until something wakes it, if its body has that movement. Each goes in the table of "Can we build it?" with a plainer version |
| **Leave it out** | A new attack, a new way of moving (crawling, burrowing, climbing, coiling round something, swallowing or carrying the player), or a new creature |

For each creature in the design write one row: whose body it is, which mod it's from, every movement and attack that the design asks of it with its name in [what we've measured](../research/dungeon-design/v2/skyrim-measured.md), what's changed, and what the fight or the room is like if none of the untried changes works. *For instance:* the sun lizards of the Sunstone Spire are the Megalania, a lizard eight metres long from a mod that we have. It moves like a sabre cat and has that cat's ways of lying down and getting up. We haven't seen it do either, so no puzzle there may rest on it lying down.

**What the player can do to the world.** This is the whole list. **Every answer, every way past a trap and every piece of advice is made of these actions and nothing else.**

| Action | What it covers |
|---|---|
| **Move** | Walk, run, sprint, creep, jump, swim, drop off an edge |
| **Climb** | Go up a wall or a ledge with the climbing mod, as far as stamina lasts. It works on the wall itself. Footholds, handholds, ropes and rungs do nothing unless they've been made to work |
| **Look** | Turn the view, up and down too. Nobody leans, peers through a crack or puts an ear to a wall |
| **Use** | Press the one button on the one thing they're pointing at: open, pull, push, take, read, talk, sit, sleep, light, put something in its place. One press does one thing that was made for it |
| **Hit, shoot or cast** | At a creature, or at a thing that was made to react to it |
| **Carry** | Pick up a loose thing and put it down. What it then sets off has to be made |
| **Use what they own** | Drink, eat, change weapon or clothes, hold a torch or put it away, wait |

**Test every sentence that says what the player does.** Underline its verb and find it in the table. "Use the toe-holds", "feel along the rail with your hand", "lean on the ball" and "wedge the door" aren't there, however sensible they sound, because there's nothing to press. Say it with an action that is there (jump over the stone, climb the wall, press use on the ball), or change the design. The question is never what a person standing there could do. It's what this player can press and what we've made happen when they do.

**Say exactly what you mean and how the game would know.** A game can't tell whether somebody has been quiet. It can tell that a string was touched. So wherever something in the dungeon depends on what the player did, or on how things stand, replace the loose word with the exact event and say what notices it.

| Loose | Exact | What notices it |
|---|---|---|
| "If you've been noisy, he's waiting for you" | If the string of cups rang, or the slab fell. A fight in the bunk room doesn't count | Each of those two turns on one switch, which decides where he's standing |
| "If you get too close" | Within a metre and a half of the heap | An unseen box round it |
| "Swim slowly" | No faster than walking pace, without jumping in | A script that measures how far they've moved |
| "He comes back after a while" | Twenty-five seconds later | His routine |
| "If they know you're here" | If anybody has seen you and lived | A switch that's turned on by the alarm |

Do the same for *early, late, safe, hurt, careful, soon, nearly, usually* and *may*. For each, also say **what doesn't count** and what happens when only part of it is true. When you look for what notices it, you'll often find that nothing does. Then change the event to one that the game can see, preferring the plainest: a thing touched, a door opened, a person dead, a box walked into. If the condition needs a list, it's too complicated, so cut it down.

Anything beyond the table works only if you've made it work, so **write down each clever thing you want to allow, with what makes it work,** then leave out the ones that nothing does.

**Something happens the moment the player does anything that works.** They pull a chain and it rattles, a stone starts to grind or a door begins to lift, straight away, where they can see it or hear it. That holds even when the whole thing takes a minute, when a second step is still missing or when it's gone wrong. A switch that does nothing for two seconds is taken for a broken game, which is what the owner thought of a puzzle that worked. If the player pressed it and it can't work yet, that has a sound of its own too: a clunk, a chain that goes tight and drops back.

**Only count on what the player can really see.** They look from a few steps away, in poor light, at bodies and things made from ready-made models. Nobody will see a sign painted on the back of a dead woman's hand, a bite in a leg, a torn nail, a ring on a finger or how a face looks. Smells, cold, damp and taste don't exist at all. So for everything that the design wants somebody to notice, stand three metres off in the light of that room and ask whether it's there on the screen. If it isn't, choose one of these:

| What it's for | How they get it |
|---|---|
| **The answer to a puzzle, or the sign of a trap** | **Make it big enough to see, or change it.** A trap's sign is faint because of its colour, the light on it or where it is, and never because it's tiny. The journal doesn't give these away, or there's nothing left to work out |
| **Which key fits which door,** or what a thing is | **Its name on the screen.** When the player points at it, the name says it: "Key with a Knife on It", "Door with a Carved Knife" |
| **A small thing that tells part of the story** | **The journal writes it down as they come up beside it,** as if they'd looked closely: "Their sign, a cut rope, is painted on the back of her hand." |
| **Anything else small** | Leave it out, or show it with something big: a trail of blood across a floor in place of a bite, a broken door in place of a broken lock |

Rules for the journal:

- **An unseen box on the floor sets it off,** close round the body or the thing. Nobody presses anything. Our box is 17 metres wide today, so a small one has to be made first.
- **It says what they see and never what it means.** It's one to three sentences, in the player's own words, about things that could be seen from there. It doesn't mention what they haven't reached yet.
- **It needs a quest to belong to.** That's the quest that sends them. A dungeon with no quest gets a small one of its own, and only if its story is worth it.
- **The entries come in the order that the player meets the things,** so put them on the way that everybody takes. Whoever misses one hasn't lost anything that they need.
- **Use it for one or two things in a dungeon.** If there are more, the place is telling its story in things that nobody can see.
- **The page says which it is.** It gives the journal's words as the journal's, and never as something that the player sees for themselves.

**What the world can do.** Things open, shut, turn, slide, rise, fall, light up, go out, appear and disappear, between places that you've fixed. Swinging blades, darts, spikes, fire, falling stones and rolling ones are all traps the game has. Water moves between fixed heights.

### When the camera shakes

**Some things should be felt as well as seen and heard.** A slab drops, a lake pours into a hall or something enormous takes a step, and the picture shakes. The owner wants it used with sense: **look at each case, ask what would be right for this thing in this place, do that, and keep it reasonably consistent with the rest of the game.**

**This section is only a guide, unlike the rest of section 1.** Whoever designs a dungeon or builds it decides case by case what shakes, how and how much. They can add a shake that nobody asked for, change one or leave one out, without asking. The lists below are to help them think.

Where it usually fits:

- **Something heavy lands or slams shut:** a slab, a great gate, a falling roof. One jolt that dies away.
- **Something big clunks into place:** a bolt as thick as a leg, a stone seating itself. One small, short knock.
- **Something heavy drags,** above all stone on stone. A low tremble while it moves, with a knock when it stops.
- **A lot of water comes in, rises or runs out.** A faint tremble that builds and dies away. A basin filling doesn't shake anything.
- **A really big monster.** Its footsteps, its landing after a leap, a slam on the ground, a charge that ends in a wall, a roar, its fall when it dies. Steps are faint, so that the slam stands out, and they get stronger as it comes nearer. Before the fight they can tell the player that something large is on its way.
- **The building seems to be coming down.** Jolts that come unevenly, with quiet between them, along with dust, falling grit, groaning stone and swinging lamps. Each can be a little stronger than the last. If the player has to run or fight through it, the strong ones come where a shaken view won't cost them a jump.

What to weigh up:

- **How heavy is it, how near is the player and how long does it last?** A long shake is a weak one. Strong ones are short and rare, or they stop meaning anything.
- **What does it tell the player?** A tremble under their feet can say that the lever did something two rooms away. It goes with a sound or something they can see, because some people play with the shake turned off. So it's never the only clue or the only warning.
- **Does it get in the way?** Think about somebody who's aiming, jumping, climbing or picking out a faint sign. Everyday doors, chests, levers and ordinary enemies don't shake the picture.
- **Would it give something away?** If it would show that a wall is hollow or that a trap is about to go off, decide whether you want that.

**The designer writes down the moments that matter,** in a short list in the full design: what shakes, roughly how, and why. **The builder settles the rest in the room,** starting from [the shared table](blocks.md#camera-shake), so that two slabs of the same weight feel alike in two dungeons.

### Know what's true before you use it

**Nothing in a dungeon may break the lore, least of all its main idea.** So before an idea rests on a creature, a people, a god, a thing or a custom, find out what our world says about it. Quote that in the design. A whole major dungeon was designed round a rootworm that killed people. Rootworms are harmless and carry travellers about, as our own ecology page says. It was thrown away. Nobody had looked.

1. **Look it up first,** before you have fallen in love with the idea, in the files listed below and then in the Elder Scrolls itself ([UESP](https://en.uesp.net/wiki/Lore:Main_Page)). Write the line down with where it's from.
2. **If the idea goes against it, drop the idea.** Don't explain it away. "This one has gone wild" is an excuse, which could be made for anything.
3. **If nothing is said about it, say so** and keep what you add small, likely and in keeping.
4. **Be just as careful with what things are called.** Each name or title says something about the world. Xal-Bok's great carved serpent was called a god on every page until the owner asked whether Argonians had ever had a serpent god. They hadn't, so it's a serpent. Call something a god, a king, a temple, a curse or a prophecy only when the lore gives these people one. If you aren't sure, use the plain word for what it is.
5. **Go through the finished page noun by noun.** For each thing that somebody holds, eats, plays, wears, sells or works at, ask whether this world has it. Most things that don't belong get in because they're ordinary to us.

| To find out | Read |
|---|---|
| What a creature is like, where it lives and whether it attacks anybody | [Our ecology](../../story/design/world/74-ecology.md), which has a row for each, then [what Tamriel says of it](../../story/lore/topics/fauna-hazards.md) |
| Which bodies we have for it | [The bodies we use](ecology.md) and [the catalogue](../research/dungeon-design/v2/enemies.md) |
| What Argonians build, make, eat, drink, wear and play | [Material culture](../../story/lore/topics/material-culture.md), then a search of [the loose facts](../../story/lore/topics/loading-facts.md) |
| What people own, in a room | [What's in a room](room-goods.md) |
| Which materials and trades there are | `material.jsonl` and `trade_kit.jsonl` in `newworld/story/data/db/` |
| Who lives in a place or a region, by race | `place_race.jsonl`, `place_demographics.jsonl` and `region_race.jsonl` in the same folder |
| The tribes, and the peoples who've gone | [Tribes](../../story/lore/tribes.md) and [lost peoples](../../story/lore/topics/lost-peoples.md) |

*For instance:* a bandit in Fort Blackdoor carried a board game. Argonians do have them, called Shells and Stones and Nine-Shells, so a game on a reed mat is right while a chessboard isn't. Dice aren't in our lore at all. Nobody had checked either.

### The player can come at any time, with anything

It's an open world. **We don't know when somebody will get here, what they've done already or what's in their pack.** They may have finished half the quests in the province, or walked straight here from the first boat. The only order that we control is the order of the quests inside one line, only for somebody who's following it.

So go through the design, the opening above all, to find every sentence that takes something for granted:

- **"You need six pieces of iron."** They may have twenty. Then the quest takes those, so the mine has to be worth going into for something else.
- **"You have no pickaxe."** They may have one. A tool that the place needs is lying somewhere in it, for whoever hasn't, while somebody who brought their own just gets there sooner. If a lock or a rock is meant to hold them until later, check that nothing sold in the province opens it.
- **"You have no weapon in this room."** They have every weapon, spell and scroll that they walked in with, and nobody can take those away from them. So say what happens when they shoot the thing, burn it, freeze it, or call up a creature to fight for them. If one of those gets round the puzzle, change the puzzle. The rooms that the owner tries out in 3D are held to this as well.
- **"The door opens again."** The player can only know that if they can see it. A gate, a slab or a bridge that changes must look plainly different in its two states from where the player stands when it changes, above all from the lever. It's seen moving, and something of it still shows when it's open, such as the foot of a gate under the top of the doorway. What lies beyond an open door is lit enough to tell it from a shut one. This holds in the game and in the rooms that the owner tries out in 3D.
- **"The captain up the coast told you."** Only if this quest, or an earlier one in the same line, makes them talk to the captain. Otherwise nobody has told them anything, so what they need to know has to be in the place itself or be something they can do without.
- **"You've heard the noise all week."** Nobody has. The dungeon can say only what somebody would know who has just walked up to it.
- **Powers, spells, animals that fly, creatures they've called up, a stolen key, a thief who can open any lock.** For each thing that stops people, say what they'd need to get past it early and whether that's fine. A lock that stands for a puzzle needs its own key and can't be picked.

**Then write down what each of these people finds,** a line or two each: somebody who has never heard of the quest, somebody in the middle of it, somebody who has finished it, and somebody who came in, left halfway and came back in a month. How you deal with it depends on the place, so there's no usual answer:

| What you can do | When it suits |
|---|---|
| It's open and complete, with a quest that accepts whatever they've already done or taken | Most places |
| It's open, but the quest's own person or thing arrives only with the quest | The place is good without it |
| It's a different place before the quest: other people in it, or nobody, or an ordinary use | What it was before is worth seeing |
| Part of it is shut, for a reason they can see, until the quest opens it | One room matters to the story, while the rest doesn't |
| All of it is sealed until the quest opens it | **Every main quest dungeon, always.** It would be wrong for most other places, because a locked door with no reason is the dullest thing in an open world |

**Every main quest dungeon is sealed until the main quest sends the player there.** A main quest dungeon is any dungeon that the main quest goes into. The design says how it's sealed, under these rules:

- **Nobody gets in early, by any way at all.** The lock can't be picked and no key for it exists in the world. Every other way in is shut as well: a back door, a hole in the roof, a drain, a window that somebody could climb or levitate to. Try to break in when you try to break the order.
- **They can see why it's shut.** It's a slab with nothing to take hold of, a fallen roof, a flooded stair, a gate that needs a thing nobody has found yet. It's never a plain door that says it's locked.
- **It opens at the moment that somebody sends them,** rather than when they arrive. Something has changed there when they come, and they can see what: somebody else has forced the door, the water has gone down, the person who sent them gave them the key. From then on it stays open for good.
- **Only the dungeon is sealed.** The outside is there to be looked at from the start, along with the country round it. If people live or work in the same place, their part is open as usual and the seal is on the door between.
- **Nothing outside the main quest needs it open.** No small quest, trader or promised prize depends on getting inside before then.
- **Nobody talks as if it were open.** What people say about it before the quest is true of a place that nobody can get into.

*For instance:* the front door of Xal-Bok is one great slab with nothing to take hold of. Once the player has been sent there, three strangers have got to it first and forced it with iron bars.

### How long, and how lengths are spread

**Two things set the size of a dungeon: its danger band and, when a line of quests sends the player there, how far along that line it comes.** They nearly always agree, because a quest goes where the danger is right ("When a quest sends the player there", below). If they don't, the quest sets the size and the band sets how deadly it is.

| Danger band | Where it comes in the main quest | Where it comes in a faction's line | A short one | A long one | A major dungeon |
|---|---|---|---|---|---|
| **Settled (D1)** | The first fifth | The first quests | 5 to 10 rooms | 12 to 20 rooms | 18 to 24 rooms, 7 to 9 puzzles |
| **Wild (D2)** | The second fifth | The first half | 5 to 12 rooms | 15 to 24 rooms | 20 to 26 rooms, 8 to 10 puzzles |
| **Dangerous (D3)** | The middle | The middle | 8 to 12 rooms | 18 to 28 rooms | 24 to 30 rooms, 9 to 12 puzzles |
| **Deadly (D4)** | The fourth fifth | The second half | 10 to 14 rooms | 20 to 30 rooms | 26 to 34 rooms, 10 to 13 puzzles |
| **Lethal (D5)** | The last fifth | The last quests | None, except a small puzzle dungeon that's deadly enough to belong there | 22 to 32 rooms | 28 to 38 rooms, 11 to 14 puzzles |

Short and long are for plain places, Dark Souls levels and stealth dungeons, which have no puzzles to count. **A small puzzle dungeon is the same size in every band:** 7 to 11 rooms and six to eight puzzles. A wreck may be a single hull (section 3).

**Where the numbers come from.** [We counted other games](../research/dungeon-design/v2/lengths.md). In Ocarina of Time the dungeons for the child have 12 to 17 rooms and the ones for the grown-up have 23 to 29. Zelda's temples from the middle of each game onwards have 8 to 14 puzzles, which is about one for every two rooms. After the middle, the best ones don't get much bigger. They get harder, because more follows from the same rule. Sen's Fortress has 26 spaces. People complain about long dungeons when they have to walk back through them, or when the rooms are alike, but hardly ever about the number of rooms. Nobody has timed any of ours yet, so the sizes get put right when we have.

**How often each length comes up:**

| Danger band | Length |
|---|---|
| Lethal (D5) | Always long, apart from a small puzzle dungeon |
| Deadly (D4) and Dangerous (D3) | Usually long. A minor place may be short |
| Wild (D2) and Settled (D1) | A real mix of short and long |

**For a quest:**

- **The main quest's dungeons are long,** at every stage. Somebody doing the main quest shouldn't meet two majors in a row, nor one before they've learnt how the game's dungeons work.
- **A faction's line has one dungeon that it's remembered for,** usually in its second half. That one is long or major. The others can be any size that suits them, the first one near the small end.
- **A small quest** goes to whatever is there. It never sets the size.
- **The last dungeon of a line needn't be the biggest.** Zelda's last ones have four to eight puzzles. They use what the player already knows, with harder fights. All it owes is the best ending.

**For the whole province:**

- **There are long dungeons from the first hours of the game to the last.** Low danger never means short. If everything near the starting towns took ten minutes, the early game would be dull.
- **Short ones are minor places,** such as a den, a wreck or a small tomb, though they still have something in them worth the walk.
- **Lengths differ within a band as well.** Two long dungeons in the same band shouldn't both be 22 rooms and an hour. One is a day's expedition, the next half that.
- **They differ from one neighbour to the next.** Somebody who walks across a region meets a short one, a long one and something in between, in no pattern they could guess. Before you settle a length, look in the cards (section 13) at the others in this region and in this band, then choose what's missing.
- **The band is about danger first.** What it mainly sets is how deadly a place is and how tough its enemies are. A small puzzle dungeon in Lethal country is as deadly as that country should be: wrong answers that kill, terrible things living in it, or both.
- **Length is made of things to do.** Never reach it with corridors, or by using a room twice. When you're near the top of a range and one puzzle is weaker than the others, take it out.

**The numbers aren't targets to fill.** A dungeon may be outside its range for a reason of its own, which the card gives (`size`, which the card checker reads).

### Areas that differ from each other

**A long dungeon is made of different places.** Thirty rooms that are all roughly the same box with the furniture moved are one room, thirty times. Decide the differences on purpose, before you draw any room.

- **Break it into parts, giving each part a character of its own:** its shape, its height, how you move through it, its light, what's underfoot, what you hear and what you do there. The player should know which part they're in without a map.
- **Then vary the rooms within a part.** Write a table with a row for each room and a column each for size, height, shape, way through, light, surroundings and what's done there. Read down the columns. Where several rows running say the same, redraw one. Straight passages are all one shape, however different the traps in them are. Mines, tombs and sewers fall into this first.
- **It all has to be somewhere this place would really have.** A fort has a cellar, a yard, a chapel, a roof. Differences that come from what each room was for are easy to believe.
- **Change how the player moves and where they're trying to get to, before you change how a room looks.** Up, down, across, round the outside, over a room they've already been through, back the same way after something has changed. That's where most of the variety in the best dungeons comes from. The Undead Burg has no special rule at all but stays fresh because each stretch is another kind of space: a lane, a roof, a room watched from above, a bridge.
- **A strange look or a clever rule doesn't do it by itself.** The Tomb of the Giants has its darkness and the Demon Ruins have lava that turns to rock, yet people still find them all the same, because the spaces and the enemies in them are.
- **Decide how the parts join.** The Forest Temple keeps bringing you back to one hall. The Undead Burg folds round until its far end opens beside its beginning. Broken Oar Grotto is one great cave seen from many heights. The drowned city of New Londo is walked again after the water has gone. Each gives something and risks something.
- **Think about whether it changes character part of the way through.** The way up becomes the way down, a hunter is caught and has to escape, cramped rooms open on to daylight, a friendly house turns nasty. Not every dungeon needs it.
- **There's no formula for it.** [The study of variety inside dungeons](../research/dungeon-design/v2/variety-within.md) goes through about thirty of them area by area, and lists kinds of space, ways to join them and ways a place can turn into another. Read several whole before you choose, the ones that break the pattern too, rather than going by a summary, this one included. The rooms are in more detail in [Zelda's dungeons](../research/dungeon-design/v2/zelda-dungeons.md), Dark Souls [first half](../research/dungeon-design/v2/ds1-levels-a.md) and [second half](../research/dungeon-design/v2/ds1-levels-b.md), and [Skyrim and Morrowind](../research/dungeon-design/v2/skyrim-morrowind.md).

### Research what you're using

**Whatever your dungeon works with, study it yourself before you design with it.** That goes for a puzzle mechanic, a kind of trap, sneaking, a boss's trick or anything else. The lists in this guide are only a beginning.

1. **Find where it's been done well.** Look first in Zelda, Dark Souls and Skyrim. Think of a harder Zelda, closer to Dark Souls, as well as a Skyrim that's closer to Dark Souls too. Go beyond the famous example: there's a great deal of variety in those games. Start with our own studies, then search the web, using another game where it adds something.
2. **Go through real rooms one at a time.** Write down what each asked the player to do, what the mechanic was joined with, and what made that room different from the last. The study of variety has [ten questions to ask](../research/dungeon-design/v2/variety-within.md#how-a-designer-researches-a-mechanic-of-their-own), besides thirteen mechanics already gone through this way.
3. **Find out what players disliked** and why.
4. **Look for how many different jobs it can do.** The best mechanics change job from room to room. In Sen's Fortress the boulder is a danger, then a clock, then the thing that fills a pit, then a tool you aim. Weak ones only get longer or come in greater numbers.
5. **Write down more variants than you need,** twice as many at least. Keep the ones that make the player think or plan in a new way. Drop those that only look different.
6. **Test each one that's left.** Does it make sense said aloud? Is every word of that true of the rooms as they're drawn? Would this place have it? Can our game do it? For the last, quote a source or try it.
7. **Put the list in the design,** with where each came from and which you dropped. The next designer to use that mechanic starts from yours.

### Who you're designing for

**Never assume the player has 100 health and 100 stamina.** That's a level 1 character in the first minutes of the game. How somebody builds their character matters as well as their level, so there are three players to design for in each danger band. Plenty of people mix them and fall in between.

<!-- bands:start (python3 -m tools.newworld.bands write) -->

| Danger band | Level | Health first, no magic | Stamina first, no magic | Mage |
|---|---|---|---|---|
| Settled (D1) | About 5 | 128 health, 112 stamina, climbs 14 m | 116 health, 124 stamina, climbs 16 m | 112 health, 104 stamina, climbs 13 m |
| Wild (D2) | About 15 | 198 health, 142 stamina, climbs 19 m | 156 health, 184 stamina, climbs 25 m | 142 health, 114 stamina, climbs 15 m |
| Dangerous (D3) | About 25 | 268 health, 172 stamina, climbs 23 m | 196 health, 244 stamina, climbs 33 m | 172 health, 124 stamina, climbs 16 m |
| Deadly (D4) | About 35 | 338 health, 202 stamina, climbs 27 m | 236 health, 304 stamina, climbs 42 m | 202 health, 134 stamina, climbs 17 m |
| Lethal (D5) | About 50 | 443 health, 247 stamina, climbs 34 m | 296 health, 394 stamina, climbs 55 m | 247 health, 149 stamina, climbs 20 m |

The highest climb, from one ledge to the next, that everybody may have to make:

| Danger band | Metres | What a mage has to add, by potion or spell |
|---|---|---|
| Settled (D1) | 14 | 6 stamina |
| Wild (D2) | 18 | 24 stamina |
| Dangerous (D3) | 22 | 42 stamina |
| Deadly (D4) | 27 | 67 stamina |
| Lethal (D5) | 33 | 94 stamina |

How high a wall, a pit or a shaft has to be to work one way, in one climb with nowhere to stand on it. Beside it is how much stamina each player would have to add to get up it anyway:

| Danger band | Metres | Health first, no magic | Stamina first, no magic | Mage |
|---|---|---|---|---|
| Settled (D1) | 17 | 19 stamina | 7 stamina | 27 stamina |
| Wild (D2) | 26 | 52 stamina | 10 stamina | 80 stamina |
| Dangerous (D3) | 35 | 85 stamina | 13 stamina | 133 stamina |
| Deadly (D4) | 43 | 111 stamina | 9 stamina | 179 stamina |
| Lethal (D5) | 56 | 157 stamina | 10 stamina | 255 stamina |

How many hits kill each of them (health first / stamina first / mage):

| Danger band | An ordinary enemy's good hit | A boss's heavy blow | A trap takes |
|---|---|---|---|
| Settled (D1) | 9 / 8 / 7 | 5 / 4 / 4 | about 23 health |
| Wild (D2) | 8 / 6 / 5 | 4 / 3 / 3 | about 47 health |
| Dangerous (D3) | 7 / 5 / 3 | 5 / 3 / 2 | about 88 health |
| Deadly (D4) | 6 / 4 / 2 | 3 / 2 / 1 | about 142 health |
| Lethal (D5) | 5 / 3 / 2 | 3 / 2 / 1 | about 237 health |

What one good blow of each player does, an ordinary one and then a heavy one:

| Danger band | Health first, no magic: a swing of the sword, then a power attack | Stamina first, no magic: a fully drawn arrow, then the first arrow, from hiding | Mage: a fire spell, then the same spell from both hands |
|---|---|---|---|
| Settled (D1) | 9, then 19 | 20, then 40 | 25, then 55 |
| Wild (D2) | 15, then 31 | 34, then 69 | 31, then 69 |
| Dangerous (D3) | 29, then 58 | 67, then 133 | 60, then 132 |
| Deadly (D4) | 45, then 91 | 98, then 197 | 90, then 198 |
| Lethal (D5) | 69, then 138 | 141, then 282 | 90, then 198 |

How much health to give each kind of enemy, how many good ordinary blows that is (health first / stamina first / mage), and how long it takes:

| Danger band | An ordinary enemy | A strong one, a miniboss | A lesser boss | Each stage of a major boss | A major boss of 3 stages, in all |
|---|---|---|---|---|---|
| Settled (D1) | 45 health, 5 / 3 / 2 blows, 5 to 15 seconds | 130 health, 15 / 7 / 6 blows, 30 to 60 seconds | 240 health, 27 / 12 / 10 blows, 1 to 2 minutes | 185 health, 21 / 10 / 8 blows, 1 to 2 minutes | 555 health, 3 to 5 minutes |
| Wild (D2) | 75 health, 5 / 3 / 3 blows, 10 to 15 seconds | 230 health, 16 / 7 / 8 blows, 40 to 65 seconds | 430 health, 29 / 13 / 14 blows, 1.5 to 2.5 minutes | 330 health, 22 / 10 / 11 blows, 1.5 to 2 minutes | 990 health, 4 to 5.5 minutes |
| Dangerous (D3) | 170 health, 6 / 3 / 3 blows, 10 to 20 seconds | 460 health, 16 / 7 / 8 blows, 40 to 65 seconds | 870 health, 30 / 13 / 15 blows, 1.5 to 2.5 minutes | 690 health, 24 / 11 / 12 blows, 1.5 to 2 minutes | 2070 health, 4 to 6 minutes |
| Deadly (D4) | 270 health, 6 / 3 / 3 blows, 10 to 20 seconds | 770 health, 18 / 8 / 9 blows, 45 to 70 seconds | 1450 health, 33 / 15 / 17 blows, 2 to 3 minutes | 1150 health, 26 / 12 / 13 blows, 1.5 to 2 minutes | 3450 health, 4.5 to 6.5 minutes |
| Lethal (D5) | 410 health, 6 / 3 / 5 blows, 10 to 20 seconds | 1200 health, 18 / 9 / 14 blows, 55 to 70 seconds | 2300 health, 34 / 17 / 26 blows, 2.5 to 3 minutes | 1900 health, 28 / 14 / 22 blows, 2 to 2.5 minutes | 5700 health, 5.5 to 7.5 minutes |

<!-- bands:end -->

The levels come from cutting a normal Skyrim playthrough into fifths. They're estimates. [The page on danger](danger.md) says where they come from. It's also the one place where the bands are defined. This table is copied from it.

- **A Lethal dungeon kills a level 1 player at the first touch,** while it's still a proper challenge for somebody at the end of the game.
- **Blows are counted after armour.** A player at level 50 in good armour loses perhaps half of what the enemy's record says, so the record has to say about twice as much. The page on danger has both figures.
- **Set each danger by the middle one, stamina first, before you look at the other two.** A warrior can take a hit or two more. A mage in robes takes nearly as many at the start of the game and about half as many from Dangerous country on. From Deadly country on, a boss's heavy blow kills them outright. That's all right, because a mage has distance, protective spells, healing and helpers. So give them somewhere to use those: a boss room with cover, or a way to be seen from far off.
- **Give enemies the health in the last table,** so that a fight lasts as long as it should. It's counted after armour, like the blows. If an enemy's armour turns a third of a blow, put a third less health on its record. The blows are only the ones that land, whereas the times have the walking round, the dodging and the waiting in them.
- **An ordinary enemy is quick and dangerous.** A major boss is long. In every band a stage lasts a minute or more for somebody who makes no mistakes, while a first-time player will spend far longer on it, over many tries.
- **A mage runs out of magicka long before a boss runs out of health.** Leave them a way to get it back, such as potions, somewhere to wait, or something in the room that does the hurting.
- **All these are where to start.** One enemy may hit far harder than the rest. A crushing ceiling kills anybody. A boss may have twice the health, or half of it with four stages. Go over the figures for danger more often than under. None of the lengths of fights has been timed in the game yet.

### When a quest sends the player there

Some dungeons are only places in the world. Others are where the main quest, a faction's quest or somebody's small errand sends the player. The main quest is going to be rewritten to send them to more. **Two stories then meet in one place, each with its own job.** The dungeon's story is what happened here and who's in it now. The quest's story is why you came, as well as what it means for everything outside.

**Find out first which sort it is.** The place's record and the quests that name it say so.

| Who sends the player | What the quest usually needs from the place | How far it shapes the dungeon |
|---|---|---|
| **Nobody** | Nothing | Not at all. It can have a lot of story, or a line of it |
| **A small quest** | One thing: something to fetch, somebody to find or kill, something to learn | Hardly. Put the thing where this place would have it, usually at the end |
| **A faction's line** | The same, often with somebody who comes back later, or something that shows what the faction is like | Some. Who's in there, what they want and what's found should belong to that line |
| **The main quest** | A turn in the big story: somebody met, something learnt or something won that everything after it depends on | A great deal. The main idea, the boss and the best moment should be part of that turn |

**How to go about it:**

1. **Agree a short list of needs before the design begins.** Whoever writes the quest writes down who or what has to be here, what the player must know when they arrive, what they must have or know when they leave, what may differ because of something they did earlier, and what mustn't happen or be given away yet. Half a page is enough. It doesn't say what the rooms are. The list is kept in the quest's record and nowhere else.
2. **The designer decides the rest** but may ask for the list to change. While the main quest is being rewritten, this goes both ways: a very good dungeon is a reason to change what the quest does there. Settle it before the rooms are drawn. Then put it right in the quest, the place's record and the design together.
3. **Make the quest's moment the dungeon's moment.** The thing you came for is what the boss holds, or what the machine was built to guard, or who the boss is. If the quest's part could be taken out and put in another dungeon with nothing else changed, it hasn't been fitted in yet. For a small errand that's all right.
4. **Somebody may go in before they've been sent, or never be sent at all.** If the main quest sends them, they find it sealed until then. For any other quest, decide what they find from the table in "The player can come at any time, with anything" above, along with what's there if they come back after they've beaten it. **Say which quest it is and where it comes in its line.** What happened earlier in the same line is all that you may take as known. Anything the player has to know that comes from outside the line is said in the quest, or found in the place.
5. **It's still a good dungeon for somebody who doesn't care about the quest.** They'll skip the talk. The place, the fights and the puzzles have to be worth it by themselves.
6. **Don't stop the player to tell the story.** Say it at the door, in the quiet places and at the end. Somebody who comes along with the player, or a voice, is one way, though in most dungeons nobody does. A boss may say a few words first ("Finding out the story", above), but never a long speech.
7. **Choices belong to the quest.** If the story branches, it branches because of what the player did before, or in talk afterwards with the people it matters to. What they chose earlier may show here: who's waiting, which side is in the hall, who helps in the last fight. The dungeon doesn't add a choice of its own (section 1).
8. **Nothing the main quest needs can be missed or lost for good.** Its puzzles can be as hard as any, though they have to be solved. But whatever the story depends on can't be sold, destroyed, killed by accident or left behind in a place that has shut. That goes for facts as well. A fact that the quest makes no sense without isn't kept only in a side room, in a note that can be walked past, or in the mouth of one person who can be killed.
9. **The quest goes where the danger is right.** Nothing is set to the player's level, so an early part of the main quest sends them to a dungeon in an easy band, while a late one sends them to a hard band. If the two don't fit, change where the quest goes rather than how dangerous the country is.
10. **Say on the page where each need is met.** Every need has the number of the place where the player gets it, how it reaches them (seen, said, read or done) and how somebody could miss it. It comes before the place where the quest uses it. The list stays with the quest and the numbers stay with the page, so neither is written twice, and [one command](paper-playtest.md#a-dungeon-in-the-quest) puts them side by side and says what doesn't fit.

## 2. The five kinds

| | Made of | Length | What kills a first-time player (and very roughly how often) | Worked example |
|---|---|---|---|---|
| **Plain places** | People and beasts, traps, levers, a good shape and a story | 10 to 40 minutes, 5 to 30 rooms | People round corners and traps they didn't see. A few times | [The Pitch Cut](dungeon-examples.md#1-a-plain-dungeon-the-pitch-cut) |
| **Small puzzle dungeons** | One or two mechanics that grow harder in every room | 30 to 60 minutes, 7 to 11 rooms, six to eight puzzles | The puzzle itself and whoever is in it. 5 to 10 times | [The House of Sliding Stones](dungeon-examples.md#2-a-small-puzzle-dungeon-the-house-of-sliding-stones), [The Moulting House](dungeon-examples.md#3-a-small-puzzle-dungeon-on-a-communion-power-the-moulting-house) |
| **Dark Souls levels** | A long route, written step by step, learnt by dying | 1 to 2 hours, as many areas as its band asks (section 1) | Everything. About 15 times | [The Tolling Tower](dungeon-examples.md#4-a-dark-souls-level-the-tolling-tower) |
| **Major dungeons** | A building that is itself a puzzle, with keys, a found item and bosses | 2 to 4 hours, 18 to 38 rooms, 7 to 14 puzzles, by its band | Fights, traps and wrong ideas. About 20 times | [The Root Cistern](dungeon-examples.md#5-a-major-dungeon-the-root-cistern) |
| **Stealth dungeons** | Guards, light and noise, arranged so that a sequence of moves gets you to the end | An hour or more, a long one for its band (section 1), in several levels or parts | Being seen, followed by what happens next. 5 to 10 times | [The Cliff of Doors](dungeon-examples.md#6-a-stealth-dungeon-the-cliff-of-doors) |

Most of the province's dungeons are plain places, which should be as good as the rest. The others are rarer, so each can be a thing people talk about.

## 3. Plain places

Wrecks, caves, mines, dens, forts, smugglers' holes and old tombs. There are no pillar puzzles. The player explores, fights, springs things and finds things. Skyrim and Morrowind are the models. These are the dungeons players spend most time in.

**A plain place has no trick of its own.** Don't invent a mechanic for it, a rule to learn or a strange habit for its creatures. Don't build it round one clever idea. It's a mine, a cave or a fort that you'd believe in, which is good because of its shape, its fights, its traps, its finds and what happened there. Levers, bridges, lifts, carts and gates are welcome as parts of the place. If the sentence that describes it sounds like a joke or a game show, begin again.

### How big

We measured Skyrim's own. A small cave has about seven rooms and five passages, a mine five and five, a vampire lair twenty, a Nordic ruin about 27, and a Dwemer ruin 64. Of 73
caves, nine have one or two rooms. **So one or two rooms is for wrecks, with hardly any exceptions.** Make a small den five to eight rooms, an ordinary mine or cave eight to fifteen, and an old tomb or a fort fifteen to thirty. A wreck can be one hull.

### What to work out, in order

**1. What the place is.** It can simply be what it looks like: a wolves' den, a working mine, a fort full of bandits. Many are better for having been something else first: a mine that broke into a tomb, a cottage with a smugglers' hall under it, a lighthouse whose
family went down to the cellar. Several of Skyrim's best small dungeons have this. Pinewatch is a house on top of a bandit hall. Redwater Den is a drug den on top of the spring
that poisons it. In Frostflow Lighthouse you read a family's end as you go down through it.

**2. Its shape.** Draw it before anything else. These have worked before, with one of each to go and look at. Mix them, or draw another:

| Shape | What it does for the player | Look at |
|---|---|---|
| A ring that ends above where you came in | You drop down beside the door and see how it fitted together. The drop is too high to climb on the way in, or leans out | Swindler's Den, Shimmermist Cave |
| One great room crossed at several heights | Every level shows you the ones you've been on and the ones you haven't | Embershard Mine, Ustengrav |
| Down a shaft and out at the bottom | Each floor is a decision to go on | Urshilaku Burial Caverns in Morrowind |
| In at the foot of a hill and out at the top | You come out in daylight, somewhere new | Volskygge |
| A house over something bigger | The first room misleads you about the size of what's under it | Pinewatch |
| A hub and two or three wings | You choose, while the door in the middle waits | Angarvunde, Valthume |
| A raid walked backwards | You follow the damage to whoever did it | Liar's Retreat |
| The place that falls on you | The way in is gone, so the whole dungeon is the way out. Somebody too weak for it still needs another way, however bad | Kagrenzel, Darkfall Cave |
| A building with many doors | The front, the roof, the drain or the cellar; each makes it a different place | Fort Greymoor |

**3. Often, a change on the way,** wherever it suits. New stone underfoot, new enemies, water where it was dry, darkness, or a drop. A small den may not need one. In a long place, if the last room could be swapped with the first and nobody would notice, it does.

**4. What each room is for.** Write down what the player *does* in it. No two rooms in a row have the same answer, although "fights two bandits" can be the answer once. A quiet room is an answer as well. Here are some to
set you going. The best is often one that only this place could have.

- Sneak past or surprise people who are doing something: eating, quarrelling, burying someone, gambling, asleep.
- Come in above a room, then choose who to shoot, what to drop, or whether to go down at all.
- Start a fire you can control. Oil, a hanging lamp, gas, a powder store.
- Fight where the floor is against you: knee water, a plank bridge, a slope, a rope walk with an archer at the end.
- Get past something too strong for you that's asleep, chained or eating.
- Find the lever that moves the thing you saw earlier: a bridge, a grating, a lift, a sluice.
- Go down in the water for something you can see, with a breath that's just long enough.
- Set two groups on each other. The smugglers and what came up through their floor. The guards and their own dog.
- Talk. Someone is caged, trapped, hiding, dying, or guarding a door for a wage. They want something. They may be lying.
- Search a room where something happened, with nobody in it. Then hear the door.
- Be chased.
- Climb to something that catches the light.
- Take the prize off its stand, then deal with what that does.

**5. The people.** Bandits aren't "bandits". They have a reason to be here and something they want. That could be a trade, a quarrel, a debt, a plan for tomorrow, somebody they're afraid of. It shows in how the place is laid out and in what you overhear. It's the same for beasts: something is nesting, or it's starving, or it was let loose.

**6. The story,** as much or as little as the place wants. Some have a lot to piece together, while others are a good fight in a good cave with a line about who lived there. Section 1, "Finding out the story", says how the player gets hold of it. Where there's more to tell, one good way is for each find to change what the last one meant. In the Pitch Cut: a dead man lying the wrong way; four names scratched on a wall, three of them crossed out; three bodies pointing at a gate; the man who shut it.

**7. Traps.** As many as whoever lives here would have, hard to see and different from each other (section 8). Some places are full of them and a few have none.

**8. What it builds to.** Often a strong opponent, in a room made for them: a boss, the beast, a hard pair. It can also be an escape or a discovery. It needn't be in the last room. Then it's over: no decision to make about the prize or the people (section 1).

**9. The prize, the ore and the way out.** The prize belongs to the story and is worth the walk: a named weapon, a spell, a key to somewhere, a person rescued, a lot of money that is
somebody's. Then the short way out (section 1). In 13 of the 26 Skyrim dungeons we measured, the way out was less than half as long as the way in. Find one that this place would really have.

**10. Something you could miss,** in most of them: a room, a cave, a ledge, a better weapon. Nothing points to it.

### By type

- **Mines** have ore in them, the ore of their region, in veins the player can work (section 12). They also have a reason for stopping: a flood, a fire, a strike, something they dug into. The working parts are the
  fun: carts, hoists, props you can knock out, pumps, powder.
- **Wrecks** can be one hull. The interest is that it's lying wrong. A deck is a wall and a door is a hatch. Half is drowned, while what the ship was carrying matters more than who's in it now. 
- **Caves** are lived in by something that uses them. There's a way it comes and goes, a place it eats, a place it sleeps. The player who works that out can choose where to meet it.
- **Forts and hideouts** are buildings. They have a kitchen, a latrine, stores, somewhere warm, and somewhere the leader sleeps. Think about how else you could get in.
- **Old tombs** without puzzles are about what's still in them and who came to rob them. You find each of the robbers where their luck ran out.
- **Dens and lairs** may be short, but there's still one thing to discover in them beyond the owner.

### Twelve to begin from

None is assigned to a place. There are thirty more in [the catalogue](../research/dungeon-design/v2/skyrim-morrowind.md), section 6.

1. A ferry house where the ferryman's family rob the passengers. Under the boards are the boats of everyone they robbed, tied up in a row, one of them with someone still in it.
2. A leech farm that has lost its keeper. The tanks have been overflowing downhill for a month, during which the leeches have been growing. He's in the last tank, on a chain, alive.
3. A clay mine where two families each hold one end and have done for a generation. Each will pay you to go through and finish the other.
4. A wreck on its side, held up by the trees that grew through it. The crew never left. They nailed new floors to the walls, so their grandchildren think everybody lives like this.
5. A bandit fort with its own hangman's drop in the hall. The captain uses it on his own men. The lever is on the balcony, which has another door.
6. A salt cave with bodies hung up in it, dried. They're the honoured dead of a village. Somebody has started adding new ones.
7. A smugglers' tunnel under a customs post, with a customs man at each end who thinks he's the only one being paid.
8. A crocodile's larder. You end up in it if you fall into the pool. Otherwise you have to find the way in. It isn't the only thing that eats there.
9. An alchemist's cave where the gardens have been left to themselves. Every room is a plant that does something to you. Every one is worth money.
10. A sinkhole village. The houses went down whole in one night. Lamps are still lit in some of them.
11. A hunting lodge of rich outsiders, with trophies, cages, and a hedge maze. The trophies at the end of the hall aren't animals.
12. A quarry where the workers found a face in the rock, dug round it, stopped work and never left.

## 4. Small puzzle dungeons

A place that looks like a ruin and works like a box. It has one mechanic (or two that change each other) and six to eight puzzles that each make it harder. Breath of the Wild's shrines are built like this. Ours are harder. There's no practice room, nor does it ever turn out that the rule was something else.

Tears of the Kingdom has 152 shrines. Seventy-nine are puzzles, 51 give a reward for having found the way there, 15 take away your gear and make you fight with what's in the room, and 7 teach a move. We make the first sort, with now and then the third: a fight where the room itself is the weapon, though you keep your own things.

### How many puzzles

**A puzzle is a place where the player has to work something out before they can go on.** If somebody can reach the end without solving it, it isn't counted. A fight, a trap, a walk and a room with the same answer as an earlier one aren't puzzles, however good they are. Count by that rule. The first designs made with this guide had four each and the owner found them thin.

| | Puzzles | Small ones (seen in half a minute) | Middling ones (a few minutes) | Big ones (what people talk about) |
|---|---|---|---|---|
| **Small puzzle dungeon** | 6 to 8 | 1 or 2 | 4 or 5 | 1, at the end |
| **One section of a major dungeon** | 2 to 5 | 1 or 2 | 1 to 3 | None or 1 |
| **A whole major dungeon** | 7 to 14, by its band (section 1, "How long") | 2 to 4 | 4 to 8 | 1 or 2 |

These come from [counting them in walkthroughs](../research/dungeon-design/v2/puzzle-count.md): eight Zelda temples have 8 to 14 each and two chapters of Portal 2 have 10 and 13. With fewer, the mechanic is shown, used twice and dropped. With more, it runs out of new things to realise and the rooms fill up with parts instead. **If you can't find enough different ideas, the mechanic is too small.** Choose another, or join a second one to it. Never make up the number with a room that's only longer. The design lists its puzzles in a table with the size of each and the one thing that the player has to realise.

### How to make one

1. **Choose the mechanic,** from section 10 or one of your own. Say in one line what everything here does. "Darts fly down the lane while anything stands on the plate. Stones stop darts."
2. **Find the idea for the last room before you begin.** It's one thing that the player has to realise, which passes all the tests in "A simple idea that's hard to spot", just below. Then write down the plan that a sensible person would try first. If it simply works, the room isn't hard. If it fails, they should be able to see why. Seeing why should then bring them nearer to the idea. Let a program play the room at random as well: if it gets out one time in three, the puzzle solves itself. In a small room with only two or three choices, a guess is allowed to be right that often as long as a wrong one costs the player their life or a real fight. **Then play it like somebody who isn't thinking:** press whatever can be pressed and walk to whatever opens. If that gets them out, it isn't a puzzle yet, however surprising the answer is. The usual cause is that the room has one thing to press and one place to go. Three puzzles in one dungeon have failed this, though all three had passed every other test. **Check that nobody can have the answer before they've met the question.** If the key to the fourth puzzle can be picked up during the first, the fourth never happens. **The rooms in the middle have to pass all of this too,** or most of the dungeon is easy and only its end is hard. Only the first room, which teaches, is let off, as is an easy one that you put in on purpose for a rest.
3. **Then make the others.** Each has an idea of its own about the same mechanic, with one thing changing at a time. A later room is harder because its idea is harder to see, rather than because there's more in it. What can change: further, moving, two of them, one too few, someone fighting you, the piece has a second job, the order matters.
4. **Let the first room show the rule without explaining it.** In a dangerous band that will often kill them.
5. **Never let two rooms have the same answer.** Three plates with three weights is one room. To check, write for each room the one thing the player has to realise. If two of those sentences say the same, it's one room, even if the layout, the route and the settings are all different. Do the same with the sentence underneath them (the plan checker fails three that come down to one thing, such as diving): "the thing that kills you is the thing that you need" is a fine idea once, but not three times in one dungeon. It's easiest to fall into this when everything turns on one rule, because every room ends up sending the same thing somewhere. A major dungeon built on one big thing (section 6) has to come back to it. That's fine as long as each room makes the player realise something new about it, something that the rooms before didn't teach them. Make sure too that nothing before the puzzle, such as a smaller room that works in the same way, has given its idea away.
6. **Decide whether it has enemies at all.** Some of these dungeons have none, on purpose, and the machine is the only danger. If yours has them, each is chosen and placed for how it makes that room harder, while the puzzle works without it. Section 9, "Enemies in a puzzle dungeon", is how.
7. **A wrong try costs time or a life, never the puzzle.** Everything can be put back. That holds when everybody in the room is dead too, because our puzzle dungeons never reset and the dead stay dead. So the machine still works, by the player's own hand.
8. **Decide what pulls the player on.** Seeing the prize from the door is one way. A sound, a question or a shut door is another. Decide too where the short way out comes up.
9. **It needn't be a row of rooms.** It can be one great space crossed three times, or seen from every side with the prize in view from the start, as long as each crossing asks something new and is crossed in a new way (section 1, "Areas that differ from each other", is for small dungeons too). A plain row, each room a little harder than the last, soon gets dull.
10. **Keep the handling simple.** Pull, stand, push along a track, light, shoot, carry to a place. Loose objects that must be balanced or turned by hand are for another engine.

### A simple idea that's hard to spot

**A good hard puzzle usually has a simple idea that's difficult to spot. A bad one is just complicated.** In a good one the player looks at a few plain things and is sure they know how it works, but is wrong about one of them. When they see it they laugh or swear, after which the rest takes a minute. In a complicated one they never see anything. They work through settings, keep a list in their head and are glad when it's over.

So a puzzle is hard because of **what the player hasn't noticed or has wrongly taken for granted**. It's never hard because of how many parts, rules, settings or steps it has. Every puzzle has to pass these:

1. **One thing to realise.** Finish this sentence: "The player has to realise that…" If it needs an "and", there are two puzzles in the room, so take one out.
2. **Two sentences and one picture.** The whole answer can be told to a friend in two sentences and shown in one picture. If it takes a paragraph, don't trim the paragraph. Throw the puzzle away and find a better idea.
3. **Few parts.** Three or four things that matter, all in sight together if you can. Each does one thing and does the same thing every time. Take each part out in your head. If the puzzle still stands, that part was clutter.
4. **It hides in plain sight.** What the player needs is in front of them from the start. They've looked at it and thought that it was something else, or that it didn't matter, or that it couldn't be used that way. It isn't written in a note or kept back until later.
5. **The wrong idea is a good one.** Say what nearly everybody will think first and why it's sensible. A puzzle with no tempting wrong idea is only a task. Then ask what a player does who hasn't thought at all. If the first thing that they'd do anyway is the answer, such as stepping into the one dark patch on a bright floor when it comes to their feet, there's nothing to realise.
6. **Failing shows them something.** Each wrong try makes it a little clearer which thing they were wrong about.
7. **Once it's seen, it's quick.** From the moment they understand to the door opening takes about a minute. The hard part is over. Something that's difficult to carry out is fine when that's what the room is for. Then the idea is an easy one.
8. **Nobody needs pen and paper.** There's nothing to count, copy down or remember from another room.
9. **Something turns their head towards it.** Somebody observant is led to look the right way but never told what to see ("Drawing the eye", just below).
10. **Climbing doesn't get round it.** Go along, up and over every wall, pillar and statue in the room, sideways too (section 10, "When a wall would skip a puzzle"). **Nor does being quick.** If a gap opens for a second as something goes past, somebody will dash through it, so make sure that gets them nowhere. **Nor does doing nothing.** Try standing still. Try waiting by the door. Try pulling the lever and walking away. If one of those works, the danger and the idea can both be ignored. **Nor does any spell** (section 1, "Trying to break the order").
11. **It works with nobody else in the building.** Nothing that lives or walks is part of it (section 9, "Enemies in a puzzle dungeon").

*An example that passes and that the owner has played and liked.* A long floor of stone slabs lies between the player and the door. Most of the slabs tip and drop them into a cellar full of pillars. They climb the stairs and try again, only for the worn strip down the middle, which looks like the path, to drop them straight away. The player has to realise that the cellar they keep falling into is where they can see which slabs hold. One pillar stands under each slab, but only some of them reach the ceiling. Every failure puts them in front of the answer, where all they have to do is look up.

*Another that the owner has played and liked.* A tomb has a green door that the player can see below them, through bars in the floor. A lever lifts a long stone out of the floor, which makes a slope up to a gallery. So they go up and find a chest that somebody has already emptied. The player has to realise that the stone that took them up is also the lid of the stair down. It's open at the back, under the gallery, where lamplight falls on the floor there as it rises.

*And a third.* A short passage has a gate at each end, both on one chain, so that when one is up the other is down. The chain hangs outside. Nothing moves until ten seconds after it's pulled. Everybody pulls it, stands back to see what happens and finds one gate or the other always shut. The player has to realise that they should be between the gates when they move and let themselves be shut in.

*One that fails.* Three bowls each turn two of four gates, by one step or two. The order is carved upstairs. Nothing in it is hidden. There's only a lot of it.

**A hard dungeon isn't a complicated one either.** When the rooms are put together, the player still has one mechanic in their head, which they know better in every room.

### Drawing the eye

**A clue in plain sight still has to be looked at.** If it's above their head, behind them or in the dark, most people never turn that way. Then it isn't hard, it's only missed. So for every puzzle, think of one quiet thing that draws an observant player's eyes in the direction of the clue.

- **It points the way, never at the answer.** It makes them look up. It doesn't light the one pillar that matters.
- **It's subtle.** Somebody in a hurry doesn't notice it, so nobody feels that the game has told them something. If a first-time player would say "ah, that's a hint", make it quieter.
- **It belongs there.** The lamp, the draught or the statue has a reason of its own to be in that room.
- **It works from where they really stand:** where they land, where they come in, where they stop to think. Stand there on the plan, look the way they'd be looking, and check that it's in view.

It can be nearly anything, though it shouldn't be the same thing every time:

| What draws the eye | For instance |
|---|---|
| Light | The lamps hang high, so the tops of the pillars are bright and the floor is dim. Or a patch of floor is lit that was dark a moment ago |
| Something moving | Dust sifting down, a drip, a moth, a rag that stirs in a draught |
| Lines | Ribs, cracks, a carved band or a row of steps that all lead the same way |
| Somebody else looking | A statue, a skeleton or a stone bench that faces it |
| How they arrive | They come up a stair facing it, or through a door that opens towards it |
| One thing that's different | The only clean stone, the only bent bar, the only quiet place in a noisy room |
| A sound | From that direction. Never a sound alone, because some people play without it |

*For instance:* in the puzzle of the long floor, the cellar's lamps hang just under the ceiling and dust drifts down past them, so people look up. Which pillars reach the ceiling is still theirs to notice.

### Different ways to hide it

**There's more than one way to be hard,** and a dungeon full of puzzles that hide the same way is as dull as an easy one. Choose on purpose, differently from room to room. These have all worked:

- **The first good plan fails late.**
- **You can see all of it but still don't know.** Put the parts in one view, so the player argues with it instead of walking about.
- **There's one piece too few.** Two doors and one weight. Something has to be used twice, or something else has to be a weight.
- **The obvious order is wrong,** though it's obvious why as soon as it fails.
- **What you need is also what's in your way.**
- **It was never the thing you thought it was.** The bridge is a door lying down. The statue is a weight.
- **A rule you made up yourself.** Nobody said that you had to put it back, or that the door had to stay open.
- **The danger is the tool.** The dart that kills you breaks the wall. The crusher is the lift.
- **You have to leave something behind** and choose what.
- **The answer was in an earlier room,** but you walked past it.

### Making a puzzle deadlier

**The same simple puzzle can go into a safe place or a deadly one.** What changes is what a wrong step costs, while the idea stays as it is. In a more dangerous band (section 1), look for a danger that grows out of the puzzle itself. **The best place for it is wherever the puzzle has just made the player look or go.** A puzzle that misleads them is already steering their attention, so the danger can wait on the side they've stopped watching, or at the end of the wrong idea.

Decide it case by case. Plenty of puzzles need nothing added, above all in the easier bands. These are only examples. You'll think of others:

| The puzzle | What it makes them do | The danger that fits |
|---|---|---|
| The long floor | Look up at the tops of the pillars while they walk about in the cellar | Plates in the cellar's floor that set off darts |
| The gallery | Go up the slope and search the stone chest, which was never the way | The chest is trapped |
| The stone guard | Run for the gate before it falls | The gate kills whoever is under it |
| Something worth having, wedged under a weight | Stand in front of it and pull | The weight comes the way they're standing |

- **It belongs to the place.** Whoever built the tomb would trap the chest. A dart that's there only because the band asked for one is the wrong dart.
- **It punishes the wrong idea, or not paying attention. It never punishes seeing the answer.** Somebody who has worked it out and is careful gets through.
- **It can be spotted beforehand, like any trap** (section 8), by something very faint. The player who looks up and then looks down again has a chance.
- **It doesn't hide the clue, or keep people from it.** They have to live long enough, often enough, to see what the puzzle is showing them. If the clue is in the cellar, somebody careful can walk round the whole cellar.
- **It doesn't add anything to work out.** One danger is usually enough. Put the puzzle through its tests again afterwards: it's still one idea, still told in two sentences. If the danger needs a rule of its own, leave it out.

### The other sort: a small dungeon made of traps

Some of these have no puzzle to work out. They are a run of traps and ambushes that you learn by dying, like a short Sen's Fortress. They belong in the more dangerous bands. The same method works. There's one kind of danger, which changes in every room. The end answers it in some way:
you reach the thing that makes it, or turn it on somebody, or outrun it. In Elden Ring's Auriza Hero's Grave a chariot runs you down on a slope. You learn the niches. Later there are more of them, one niche with somebody in it. Near the end you find a way to make them smash into each other. That's a whole dungeon.

## 5. Dark Souls levels

The player goes through a place that has been arranged against them, dies, and goes through again knowing more. What they learn is where, when, who first, and what not to touch. It's a puzzle made of a building and the people in it.

### How to make one

1. **One rule that changes how you move or fight in here,** in a sentence. The dead get up at every bell. You can't see the floor. You have to be cursed to hurt them. A few good levels have none, so every stretch then has to be a different kind of space.
2. **Usually, a change that the player makes and can see.** The bell falls. The water drains. The bridge turns. It makes a place they know into a different one. When it comes is up to you. There can be more than one.
3. **Draw the route as a line that crosses itself.** Short ways back open from the far side. A barred door, a lift that's called from the top and a lowered bridge do that at any height. A ladder to kick down, a pit or a shaft does it only if the wall beside it is too high to climb or leans out. Section 10 has the heights.
4. **Write it as a list of moments,** 25 to 50 of them, in order, with distances. Each says what's there, what kills you, and what somebody who knows does about it. The table in the Tolling Tower is the form.
5. **Shape the deaths.** Some come one on top of another, while others come just when the player has relaxed. A quiet stretch is worth more when they've learnt not to trust it. Where they fall is part of the character of the level, so don't use the same rhythm as another one.
6. **Think about hiding a bed.** People remember Sen's Fortress for the one over the edge of the balcony.
7. **Then go through your list and try to kill the player on purpose,** as hard as the danger band allows. For each moment, ask what they'll do the first time. That's where the danger goes.
8. **Play the last fight again with everything they could be carrying:** the prizes from earlier rooms, whatever can be thrown, a full bag of the thing that distracts. A prize may change how the second half is played. It mustn't switch the level off. The same goes for what the game already sells or teaches: if a level rests on hearing, sight or the dark, say what happens to somebody who brings a spell, a potion or a shout against it.
9. **Give them a short way out** from the last fight, separate from the short ways back that open during the level.

### What the player learns by dying

There are 27 kinds in Dark Souls, with the rooms, in [the catalogue](../research/dungeon-design/v2/ds1-levels-a.md), section 15. A level uses many of them, choosing a different selection from the last one. The right-hand column is one example each, not the way to do it:

| What you learn | In Dark Souls | In our game |
|---|---|---|
| Who is behind the door | The first houses of the Undead Burg | Someone in the corner by the hinge, every time you come in fast |
| Look up | Slimes over the passage in the Depths | A person on a beam over the only light |
| Don't trust it twice | The swordsman at the head of the stairs, who comes earlier on the next visit | Niches on both sides of a passage. The man was on your right going up; now he's in the one opposite when you come back |
| Kill that one first | The Channeler in the Parish chapel | A raiser, a drummer, a healer, someone with a horn |
| When to go | The blades over the bridges in Sen's Fortress | Weights that swing on each toll |
| Wait | Sen's pit, which fills with boulders until you can walk across | Keep still behind the pillar and the patrol opens the gate for you |
| Leave it alone | The egg carriers in Quelaag's Domain | The sick man in the corner, who screams if he's touched |
| The price of the prize | The dragon in the Valley of Drakes | A good shield at the end of a ledge that an archer watches |
| Where the floor isn't | Blighttown's planks | Boards over the shaft; the nailed ones hold |
| Falling isn't always death | Sen's tar pit, the Depths holes | You land somewhere worse, with something in it. The way back is a long one, or a climb |
| Turn it on them | The boulders, once you reach the machine | Let the cage down on the people below |
| You're supposed to run | The Asylum Demon, the first time | Something you can't hurt yet, with a gate you can reach |
| Where the safe place is | The balcony bonfire in Sen's | Over the edge, or behind the cupboard |

**After a death the player should know what killed them.** That's all it owes them. It needn't have been possible to see it coming or to survive it the first time. It has to be something they can beat now that they know.

### The levels, by name, and what each is for

[All of them are walked room by room](../research/dungeon-design/v2/ds1-levels-a.md) in [two parts](../research/dungeon-design/v2/ds1-levels-b.md). Read two before designing one.

| Level | What it's about | Its best moment | What we can take |
|---|---|---|---|
| Undead Asylum | Being somewhere you can't win yet | You drop on the demon that chased you off | The boss you flee and come back to from above |
| Firelink Shrine | A quiet place with three roads out, two of them too hard for you | Working out which is yours | Let the player walk the wrong way and find out |
| Undead Burg | A town street by street, with someone round each corner | The dragon burns the bridge | Ambush as the ordinary way people fight. A bridge that isn't safe |
| Undead Parish | A church held by an army | The Channeler dancing behind the crowd | Kill order. A lift that brings you home |
| Lower Burg | Doors | The doors open behind you | A street where the houses are the danger |
| Depths | Things overhead and holes underfoot | The dragon in the drain | Slimes, holes to a worse floor, a curse you carry out with you |
| Blighttown | Height, darkness and poison | Coming off the last ladder into a poison swamp under a city | A whole village on stilts, with snipers who stay dead when you find them |
| Quelaag's Domain | Not hitting people | The egg carriers bowing | A room where the sick are harmless until you hurt them |
| Darkroot Garden and Basin | The scenery is alive | The trees stand up | Plants, moss and logs that aren't |
| Valley of the Drakes | Things you shouldn't fight yet, on a narrow path | Running past a dragon for a sword | A short, deadly road between two places, with a prize on it |
| Sen's Fortress | A building that's a trap and the machine that runs it | You find who throws the boulders | Traps on their masters. Steer the thing that was killing you |
| Anor Londo | A palace approached by its roofs | Two archers and a ledge | The outside of the building is the level |
| Painted World | You can't leave | The wheel skeletons in the cellar | A place entered by accident, with its own way out |
| Duke's Archives | You lose and wake in a cell | The siren and what it lets out | Being captured once. A prison you escape from the inside |
| Crystal Cave | A floor you can't see | Dropping something to find it | Paths under black water, marked by what floats |
| Catacombs | The dead get up until you find who raises them | Knocking the raiser off his perch | Look for the cause |
| Great Hollow and Ash Lake | Climbing down inside a tree, then a beach with nothing on it | Coming out into all that space | After the tightest place, the emptiest. Found only by people who doubted a wall |
| Tomb of the Giants | Dark | The eyes | You carry a lantern or a shield, never both |
| New Londo Ruins | A drowned town with two states | Draining it to find what was under the water | The lever that everything has been leading to |
| Demon Ruins, Lost Izalith | Lava, as well as too many of the same thing | | A warning. The lava cools and makes new ground, but that doesn't help, because the spaces are alike and the same enemies stand in rows |
| The Abyss, the Kiln | Almost nothing except one fight | Stepping off into the dark | An arena can be the whole level, if the way to it was long |
| Sanctuary Garden | One beast in a pool, before you've seen anything else | It's on you in a minute | A boss as the front door |
| Royal Wood, Oolacile Township | A town where everybody changed | Someone is calling from inside a wall | Neighbours become monsters. Casters above and behind |
| Chasm of the Abyss | The dark is crowded | The light that turns out to be a friend | One gentle thing in the worst place |

## 6. Major dungeons

There should be fewer than ten. Each is one of the best things in the game. It is remembered by one image. It has the puzzles of a Zelda temple, the danger of Dark Souls. It's harder than any Zelda. Some lean
to thinking and some to fighting; each says which.

### What it's made of

- **One idea about the building,** which is also its main puzzle. Section 1, "The main idea of a puzzle dungeon", says how to find it. The Water Temple is a tower whose water you set at three heights. The Forest Temple is a house whose corridors twist. Stone Tower turns upside down. If you can't say it in a line, look for another.
- **Two or three mechanics that change each other.** Water and roots that swell when wet. First one alone, then the other, then both in one room, then both during a fight.
- **Often, a place in the middle that you keep coming back to,** where you can see what you've changed and how far there is to go.
- **Nearly always a found item** that opens rooms you've already seen (below). Halfway is usual, though earlier or later can be better.
- **Keys,** as many as the building needs. Zelda's dungeons have anything from none to eight small ones, usually with one for the boss.
- **Usually a miniboss,** or two. They may guard the found item, or use it on you, or be somewhere you didn't expect a fight at all.
- **A boss who fights in several stages,** in a room made for it, wanting everything the dungeon has taught (section 9).
- **Traps, ambushes and hard ordinary fights** the whole way. It's a dangerous place that happens to be a puzzle, with enemies chosen for each room so that the puzzles, the traps, the fights and the layout make one thing (section 9, "Enemies in a puzzle dungeon").

### An order that works

Most of the Zelda dungeons in [the catalogue](../research/dungeon-design/v2/zelda-dungeons.md) do most of this. It's a good order to start from. Some of the best temples break it, so move, double or drop any part when the building gives you a reason.

1. A way in that's hard already.
2. The middle place. Most of its doors are shut for reasons you can see.
3. The first wing: the first mechanic, a small key.
4. The second wing, opened by it: the second mechanic, or the first in reverse.
5. The miniboss, then the found item. The room won't let you out until you've used it.
6. Back through the middle, which looks different now. Three or four things you passed can be opened.
7. The last wing, where both mechanics and the found item are in the same rooms, with somebody trying to stop you.
8. The boss's key, at the end of the hardest puzzle.
9. A door you've been looking at since the start.
10. The boss, the prize, and a short way out that opens only from this end.

### The keys, traced through two dungeons

**The Forest Temple** (Ocarina of Time, 23 rooms) has five small keys and a boss key. Key 1 is up a tree outside. Key 2 comes from two skeletons just off the hall. Then you drain a well, where key 3 is at the bottom. Those three let you through the west side to a corridor that's twisted on its
side, with a chest stuck on what is now a wall. You can't reach it. You fight your way past to the **bow**. Shooting a painting gets you key 4. Then you go back to the corridor, shoot the eye over the
door, which makes it untwist. The chest is on the floor with the boss key inside. *What to copy: the most important chest in the building was in plain sight, forty minutes before you could open it. Then the thing you found turned the room round.*

**The Earth Temple** (The Wind Waker, 21 rooms) has three small keys and a boss key. You have a partner who can throw a beam of light with her harp. For half the dungeon, one beam does everything: it turns slimes to stone, makes
ghosts solid and clears fog. Then you're separated, after which you win a **mirror shield** by yourself. From there on you have two beams. Every old problem comes back needing both: one person lights the other, who lights the wall. *What to
copy: the found item doubled something you already had, so nothing you'd learnt was wasted.*

**So, for keys.** A key is a reward and a choice of door. It's always won by doing something, never lying about. No door is locked until the player has seen it. Any small key fits any small door, so the order is theirs. That means **the plan checker has to prove that no order leaves
them stuck** (section 14). A key can be other things: a stone hand for a bowl, a name to say.

### The found item

- It answers something the player has **already tried and failed at**, usually more than one such thing.
- It has **several later uses, in different ways.** Four or more is a good sign. The crank in the Root Cistern opens a gate, drains a well, wets a root from above, and stops a boss.
- The uses grow. At a distance, against the clock, with the dungeon's other mechanic, in a fight: which of those and in what order comes from the item.
- **It's good in a fight as well** and stays good after the dungeon.
- It must do more than open things. If it only opens things that have its picture on them, choose another. The best also change the dungeon's main machine, or have a use somewhere that nothing points out.
- It can be a thing, a spell with its scrolls, a power (section 11), or knowledge.

There are 28 worked out in [the catalogue](../research/dungeon-design/v2/mechanics.md), part 3. The strongest: a crank that fits every wheel; an ember lantern that melts set sap and shows what the dark hides, at the cost of your shield hand; a diver's weighted belt; a cord that burns at an even
speed, for doing two things at once; a second handle that lets every lever be pushed as well as pulled; a mask that the statues know.

### Keeping a big one clear

**One idea that runs a small building doesn't run a big one just by being repeated.** The house on one chain, the fourth 3D puzzle, moves a stone in every room. It works because there are four rooms and you can remember them all. With twenty, nobody could say what a pull of the chain had done. The building gets bigger. What the player has to hold in their head doesn't.

**Divide it into sections.** A major dungeon is three to five of them. The rooms in a section share something, the sections are plainly different from one another, while one bigger thing ties them all together.

| | What it is | How much of it |
|---|---|---|
| **Inside a section** | One shared thing that runs through its rooms: a machine, a danger, a kind of ground, or the people who hold it. It's used a new way in each room until the section ends with a test of it | Five to ten rooms, with two to five puzzles in them (section 4, "How many puzzles"). A good deal bigger than the fourth 3D puzzle, which the owner finished quickly and with only one death. About 20 to 40 minutes for somebody who doesn't know it |
| **Between sections** | A few plain links. What you do in one changes another, or what you learn or carry out of one is needed in another | Two or three for the whole building |
| **Over the whole place** | One big thing that every section belongs to: what the building was for, as well as one change that the player makes to all of it | One |

The numbers are where to start from. We'll correct them when we've played some.

**How Dark Souls does it.** We went through walkthroughs of three of its largest levels ([Sen's Fortress](https://darksouls.wikidot.com/sen-s-fortress), [the Duke's Archives](https://darksouls.wikidot.com/the-duke-s-archives) and [Anor Londo](https://darksouls.wikidot.com/anor-londo)), each of which falls into five to seven sections.

- **Sen's Fortress** has a hall with a blade bridge, a mud pit below it, boulder ramps, a machine room, a climb over narrower blade bridges, and a roof in the open air. What ties it together is that the whole building is one machine for killing visitors. You meet the boulders on the ramps long before you find the room that sends them. In that room you turn the machine yourself, where the same boulders fill a pit and break open a wall in places you've already been. On the roof you find the giant who loads them. **The player meets what a machine does first, then reaches the machine, then uses it on the earlier sections.** That's a very good link and we should copy it often.
- **Its blade bridges come back three times, adding something each time.** First somebody throws lightning at you while you cross. Then there are more blades. Then the bridge is narrow and the blades swing in pairs. Other dangers come between, so it never feels like the same room again.
- **The Duke's Archives** has a library, then a prison that you wake up in after a boss you can't beat, then the library again from the other side. The way out of the prison is a problem of its own, with its own keys and its own alarm. Then you turn a staircase, which opens a way back to where you first came in.
- **In each of them a late section folds back to an early one.** A cage at the top of Sen's Fortress rides down to the first bridge. The building feels like one place, so somebody who dies doesn't walk it all again.

**Making the sections**

- **Each can be told apart at a glance and named by the player:** the mud, the ramps, the roof. Change the light, the height, the ground and what attacks you.
- **Each finishes something.** When a section is solved, something settles for good: a gate that stays up, a short cut, a stone that's wedged. The player can stop thinking about it.
- **Each can be as deadly as the band asks.** A long section has room for traps, ambushes and a fight between its puzzles, so dying in it several times is right. Being short and being killed once is the sign that it's too small or too kind.
- **They don't all have the same shape.** One may be a puzzle from end to end, one a climb under fire, one a hunt, one a quiet place with a single hard question in it. A player who has done two shouldn't be able to say how the third will go.
- **Use the shared thing in a new way rather than more of it.** The stone was a wall, but now it's a bridge, then a lid, then a hammer. A room where it's a wall again adds things to remember and nothing to think about.

**Tying them together.** Choose one or two of these, then make sure that the player can see it happen:

- What a machine did to you in one section, you do with it from another.
- One big change, such as the water going down, opens something in every section, each of which has a part that was in plain sight but out of reach.
- Each section gives you a part of the answer to the last one: a piece, or better, something that you've learnt to do.
- You go through one section twice, finding it changed the second time, or you come at it from above.
- Something that you meet in every section but can't deal with until the end.

**Keeping the big puzzle in the player's head**

- **Choose a rule that can be worked out, never a list that has to be learnt.** "The water is as high as this mark, everywhere" is a rule: somebody can walk into a room they've never seen and know what the water will do there. "This lever opens that gate and shuts those two" is a list, which is too long after four or five. The chain can be made into a rule as well, if every stone in the building always slides the same way, towards the river or away from it.
- **Two or three settings for the whole building,** each with a name that a player would use, such as high water and low water. If two machines have three settings each, that's nine buildings to understand. Let the second one work in one section only.
- **A change matters in a few rooms at a time.** It may move something in all of them, but at any moment only about three or four should matter to what the player is trying to do.
- **One look says how everything stands.** From the middle place they can see the setting as well as what it has done to each section. In every other room something shows it too: a wet line on the wall, which way the chain hangs, a sound.
- **Somebody who comes back a week later can pick it up again** by standing in the middle and looking round.

**Test it like this.** Say each section in one sentence, then the tie between them in another. If two of the sentences could be swapped, the sections aren't different enough. If the whole-building setting is used, write a table with every room down the side and every setting along the top, noting what's different in each square. Then mark, for each step of the way through, the squares that the player has to be thinking about. If there are more than about four, cut something. After each section, ask a fresh reader to say from memory how the building stands and what would happen in three of the rooms if it were changed. If they can't, it isn't clear enough. That's a different thing from being hard: they should always know what the machine does, even while stuck on how to use it.

### What goes wrong

- **Walking.** The Water Temple is hated for changing the water a few steps at a time. Any change must be possible within half a minute's walk of where it's needed and done in five seconds.
- **A last puzzle that's only long.** The hardest puzzle in a major dungeon has to pass the same tests as a small puzzle dungeon (section 4). It's one simple idea, the hardest in the building to spot. It isn't everything so far in one room.
- **A machine that breaks its own rule.** Go through every state it can be in and every room it touches, writing what happens there by itself, the first time included. If hot water melts sap, it melts all the sap it reaches.
- **Not knowing what you changed.** You see it from where you stand, or you hear it and can look.
- **Wings that don't touch.** Four errands and a door isn't a dungeon. What you do in one wing has to matter in another.
- **Three hours of thinking and one fight,** or the reverse.

## 7. Stealth dungeons

Forsaken Fortress in The Wind Waker is the model, with one large change: **you keep your weapons.** Guards, light and noise are arranged over a run of areas so that a sequence of moves, made at the right moments, gets you to the end unseen. Working out the sequence is the
puzzle. If you're caught you aren't put in a cell. They come for you, so you fight your way out or load your save. Somebody in heavy armour can also walk in at the front and kill everyone.

**The puzzle is only this: where everybody is, where they look, and when to move.** It's made of where the guards, the beasts, the traps, the light and the noisy floors have been put, over a whole run of areas and floors, up to the prize in the last room. There's no machinery to work out, no mechanic, no found item that opens the rest, and nothing that has to be set or solved before the way goes on. A locked door may have its key on somebody's belt, but that's as far as it goes. So nothing here stops a fighter: killing everybody is a full way through. The rule that a puzzle can't be got round is for the other kinds.

[Fourteen levels from other games are taken apart here](../research/dungeon-design/v2/stealth.md), with what each adds. The best model for the chain is the castle courtyards in Ocarina of Time: five small gardens, each of which you can describe in a sentence and changes one thing. Dishonored is the
best model for letting both kinds of player in.

### How big, and how it builds

**It's a full dungeon.** It's always a long one for its band (section 1), with rooms and outdoor spaces in several levels or several distinct parts, with a real distance between where you get in and the prize. Five rooms in a row is one stretch of a stealth dungeon.

Three things are true of every one of them:

1. **It gets harder.** The first rooms let you learn how these people behave. Each stretch asks more than the last, with an easier room here and there to breathe in, until the last ones use everything you've met.
2. **The problem keeps changing.** No two rooms ask for the same thing. If you could describe two of them in the same sentence, one goes. Test it as you'd test a puzzle: write down what the player has to realise in each room, then compare the sentences.
3. **New things come in along the way that change how sneaking works.** Each one arrives alone, in a room where it's plain what it does. Later it's mixed with the earlier ones. A big dungeon wants a good many of them.

**Which things those are is for you to find,** by the method in section 1, "Research what you're using". A good one changes where the player stands, when they move or who they deal with first. Somebody could also guess what it does before they try it. A bad one is scenery, or a different noise to avoid. "Things that change sneaking", below, is where to begin rather than where to stop.

**How it does all this is for you to decide, place by place.** A fort might be climbed from the cellar to the roof. A camp spreads outwards round a fire, a ship is crossed from end to end, a temple goes down, a town house is worked round from the garden, and a cave has no floors at all. None of these is the rule. Look at the cards of the other stealth dungeons and do it another way.

The rooms differ as places too, not only as problems (section 1, "Areas that differ from each other"). Before you draw anything, make a table with a row for each room: what the problem is, what's new in it, which earlier things it's mixed with, how hard it is, where you're safe, and what happens there if you're seen. Read down each column. If one stays the same for three rows, change something.

### How a guard sees and hears

**What the game gives every guard.** These come from two outside projects that have read the game's program ([OpenSky](https://github.com/jjgroenendijk/opensky) and [ByroRedux](https://github.com/matiaszanolli/ByroRedux/blob/main/docs/engine/sneak-detection.md)), from UESP, and from our own readings of the game's settings. We haven't tried any of it in the game yet.

- **The cone is 190 degrees wide,** 95 to each side of where the body faces. It's very wide: a guard sees everything in front of him and straight out to both sides. Outside it he sees nothing at all. It's one setting for the whole game.
- **He can see about 36 metres** indoors and about twice that outside, though less well the further off you are. He needs a clear line to you, so a wall or a pillar hides you completely.
- **He hears in every direction.** Creeping makes a little noise, running makes twice as much, while weight on you adds to it. Standing still makes none. Through a wall he hears about a third as well.
- **Light counts but shadows don't.** The game adds up the lamps that reach you without looking for what's in the way. So "dark" means too far from any lamp, never "behind something that throws a shadow".
- **Being noticed isn't being caught.** A guard takes a moment to be sure of you (longer when you're far off).

**What we can change for one guard.**

| What we want | How | How sure |
|---|---|---|
| A sharper or duller guard | His own Sneak skill, on his record. It moves his sight and his hearing together | Two outside accounts agree. To be measured |
| One with poor eyes who hears well | Part blindness on that guard. It weakens his sight but leaves his hearing | The same |
| Where he looks and for how long | The stops on his round, each with a way to face and a time | The game does it everywhere |
| **His own cone, his own distance and his own hearing** | A small plugin of ours. Mods already step in at the exact point where the game works out what one guard notices about one person ([Stealth Fixes](https://github.com/Zzyxz/Stealth-Fixes) does), with everything we'd need to change passing through there | It looks possible, though nobody has built ours. Making a cone narrower or a distance shorter is the easy part. Making them larger than the game's has to be tried first |

**So design each guard's sight and hearing on purpose, in two versions.** The first uses only what the game already has, which every room works with. The second says what the plugin would add. Write four things beside each guard: how wide he sees, how far in the light, how far in the dark, and how far off he hears somebody creeping. Give him a reason that the player can see or guess. A man with a hood sees only what's ahead, an old one is half blind and hears everything, a lookout sees a long way but hears nothing over the wind. The player has to be able to learn it by watching, so don't make two people who look alike behave differently. Nobody's sight changes with the player's level.

**These are the distances to plan with in the first version,** worked out from OpenSky's account for a new sneaker in light clothes, indoors:

| The player is | A guard with Sneak 15 | A guard with Sneak 30 |
|---|---|---|
| Still, in front of him, in the dark | not noticed | 4 metres |
| Creeping, in front of him, in the dark | 9 | 11 |
| Still, in front of him, in the light | 13 | 14 |
| Creeping, in front of him, in the light | 16 | 17 |
| Creeping behind him | 1 | 4 to 5 |
| Creeping behind a wall | not noticed | not noticed |

**The first thing to do in the game is to measure them:** one guard of each kind, in the light, in the dark, from behind and through a wall, then just inside and just outside the edge of the cone, then how long they take to be sure of you at three distances. Nothing with seconds in it is built before that.

**What follows for the design.**

- **Something solid and a guard's back** do nearly all the work. To be behind somebody you have to be well behind them, because the cone reaches past their shoulders.
- **Darkness is for waiting in.** It hides somebody who keeps still but hardly helps anybody who's moving. Make it a problem of place and time. A carried lamp turns a dark corner that was safe into one that isn't. The way past lies through the one bright doorway. Putting out a light buys a safe corner but brings somebody to see why.
- **The bone chimes** already in the game call everyone who hears them.
- **You creep slowly:** 0.67 metres a second, when a guard walks at 1.14. So put somewhere to hide every 6 to 15 metres.

### How to make one

1. **Say who guards what and from whom.** People face the danger they expect. What's behind them is the way in.
2. **Put the prize in the last room,** with a sight of it, or of whoever owns it, from an earlier one.
3. **Write a sentence for each room**: "cross behind the bales while he's at the forge". If it needs two sentences, it's two areas.
4. **Draw it in metres,** with the walls, what you can hide behind, the lamps and how far they reach, and every guard's path and stops.
5. **Give every guard a timetable.** Anybody who looks out of a window or over an edge is watching what's below as well, so put them in the sums for that place. Where they walk, how many seconds they stop, which way they face, and *why* they stop there. A person who stops to warm their hands can be learnt. A person who stops for no reason looks like a machine.
6. **Mark the places where you're safe for as long as you like.** At least every other hiding place has to be one, or nobody has time to look and think.
7. **Work out every crossing,** second by second, with the program. Early on, give the player 15 seconds or more to set off in. In the middle give 6 to 10, at the end 3 to 6. Anything under 3 is luck. Real people aren't exact, so work it all out again with every guard up to three seconds early or late. If a crossing then has no gap at all, give it somewhere to stop halfway. Then read those seconds down the whole list, in the order the player meets the rooms, to make sure that they really do get tighter. A tight room near the start and a slack floor near the end is the commonest fault.
8. **Keep the waiting short.** A guard's whole round takes under a minute if it can. Give the player something to watch or listen to meanwhile.
9. **Put surprises in.** Careful players shouldn't be able to relax. Somebody steps out of a room that you took to be empty, a sleeper is awake, a trap stands where nobody's on guard, a resting place turns out not to be one. Leave some rooms truly quiet as well, so that they never know which it is (sections 8 and 9).
10. **Then read every room again as a fight.** Where would four people come from? Where would you stand?
11. **Say what happens when the prize is missed.** Its owner finds it gone, or never does. Either is fine, if it's decided.

### How it gets harder

Every room changes at least one thing. What you can change: how much there is to hide behind, how many people, how regular they are, whether they can be waited out, what the floor does, how much light there is, whether there's a way overhead or underwater, and what happens if you're heard. The Cliff of Doors goes from big cover to side rooms, to a noisy floor with nobody on it, to a man who won't move.
That's one road through them, in a short example of eight rooms. A real one is two or three times as long, so it needs more kinds of problem than that. Take a different road, putting the quiet places where this building would have them.

### Things that change sneaking

These come from going through Zelda, Dark Souls and Skyrim room by room. [The study](../research/dungeon-design/v2/stealth-changes.md) has 33 of them, with how each gets harder, what was left out and why, and six runs of rooms made from them, each of a different shape. They aren't a set to complete. Most dungeons should have some that aren't here.

**Who's watching**

| Thing | What the player has to do | Where it's been done |
|---|---|---|
| A light worked by one man you could reach | Slip under the beam each time, or go out of your way to kill him and end it for the rest of the dungeon | Forsaken Fortress |
| Somebody walking a ring, with you inside it | Keep moving at their pace, just behind, with nowhere to stop | The castle courtyards in Ocarina of Time |
| Two rounds of different lengths | Watch until both are away at once to learn how long that lasts | The castle courtyards |
| Somebody working, who stops for a reason | Read the person rather than the clock: where will the vat or the fire take them next? | Thief |
| Two who can see each other | Find the moment when both look away, or the order to kill them in. With three, only one order works | |
| One pair of eyes down a long straight gallery | Cross from side to side at the gaps without ever walking along it | Dark Souls III, Irithyll |
| Somebody who won't die of one cut | Go past, or deal first with everybody who'd hear | Our answer to stabbing a building empty |
| An archer above the ground you need | Work round to him first, or run from cover to cover | Anor Londo |
| Somebody you hear before you see | Choose where to hide before they come round the corner | Tower of Latria in Demon's Souls |
| One hunter whose round goes through several rooms | Keep track of them while you're busy with something else. One in a dungeon is enough | Temple of the Ocean King in Phantom Hourglass |

**What being seen or heard sets off**

| Thing | What the player has to do | Where it's been done |
|---|---|---|
| Somebody who runs for the gong | Catch them before they get there. Being seen isn't the end yet | The horn in the Duke's Archives |
| Somebody whose calling keeps bringing the dead | Get to them first, however far in they are | The bell ringers in Bloodborne |
| A singer who keeps the creatures quiet | Walk among them while she sings without frightening her into stopping | Shrine of Amana in Dark Souls II |
| Taking the prize wakes the place | Plan the way out on the way in. There's still a short way out | Skyrim's tombs, the Silent Realms in Skyward Sword |

**Eyes, ears and ground**

| Thing | What the player has to do | Where it's been done |
|---|---|---|
| A hunter who can't see | Forget the light, mind the floor, and stand still right in front of it. Put it among people who can see, so that one room asks both | Skyrim's Falmer |
| A gaze that hurts | Spend your health crossing it, from one hiding place to the next | Irithyll's jailers |
| A noisy floor with quiet stones in it | Take the short loud way or the long quiet one, with somebody above who makes you hurry | Thief, the Temple of the Ocean King |
| A great noise that comes and goes | Cross the loud ground on the beat, while a mill or the sea covers you | |
| A trap on the way nobody guards | Look hard just where you meant to hurry | Skyrim |
| Their own trap | See what they all step round, then go round it as well, or catch one of them on it | Sen's Fortress |

**Where you stand**

| Thing | What the player has to do | Where it's been done |
|---|---|---|
| A way across above their heads | Read the whole room from up there. A fall lands you in the middle of it | Yiga hideout, Gerudo Fortress |
| A drop you can't climb back up | Learn the room below from what you can see of it, then commit | |
| Ground they can't follow you on to | Be seen, run from refuge to refuge, and wait for them to give up | The gloom hands in Tears of the Kingdom |
| Something moving to walk behind | Go where it goes. Be ready for when it stops in the open | |
| Sleepers all round you | Go slowly. Decide whether to start killing | Skyrim |

**Leave these out:**

- a dog that smells you, birds that fly up, or somebody who only *may* call out, because the player can't plan round them;
- a bright doorway behind you, because the game counts the light that falls on you but nothing behind you;
- rain, which the player can't count on, as well as the changing of the guard, which is mostly waiting;
- a crowd to walk among, or clothes to pass as one of them.

**In most areas, give the player a reason why killing them quietly one at a time is a risk:** two who watch each other, one who takes more than one cut, a runner. Now and then, let somebody clear a room that way, because it's fun. It can still be done anywhere: killing everybody is still a full way through. But players find Skyrim's sneaking dull when a hidden archer empties every room from the same corner.

**Most of these have still to be tried in our game.** The study says which and in what order. The ones to try first are a hunter who can't see, a moving light, somebody running for a gong, and a floor that makes a noise. If one doesn't work, choose another before you build the room round it.

### When it goes wrong

- **Being seen is dangerous.** They attack at once. A fight in the wrong place will usually kill somebody who came to sneak. Then the player tries the sequence again from their save.
- **Who comes, how many and from where depends on who they are.** Trained soldiers close the doors and send for help. Smugglers grab the goods and run. A rival crew stays where it is and listens. One coward hides. Decide it for this place, letting a player who has watched them be able to guess.
- **Afterwards they settle again,** in whatever way suits them. The dead stay dead.
- **The player can always get back out,** as in section 1. That doesn't mean the way out is easy.

### For a fighter

Everyone at once is too much. Any one area is a hard, good fight. The rooms give a fighter something to use as well: ground worth holding, somebody worth killing first, something to break or push. Think about what killing everyone brings that sneaking doesn't. Expect a fighter to die more often than somebody sneaking but to finish sooner.

### For different characters

The route has to work for somebody with little skill, light clothes and no spells. Skills and spells that quiet your footsteps count here too, so don't let the whole place rest on noise. Skill then buys comfort: you can hurry, or skip a wait. Invisibility, silence, a thrown voice or a good arrow can get you past an area, never past the whole place. Skipping one area is a reward for having thought of it.

## 8. Traps

[Every trap and trigger in Skyrim and Morrowind](../research/dungeon-design/v2/skyrim-morrowind.md) is in the catalogue, sections 1 and 2, with what sets it off and how it's beaten. All of them can be used. What changes is that ours are **hard to see**.

**It must be possible to spot a trap before it goes off, but very hard to.** That goes for nearly all of them. Decide for each trap what there is to notice, then write it down. Then make it as faint as you can while it's still really there. Some of the ways:

- A mark so slight that you'd only see it if you were looking: a dark wire in poor light, a plate that sits a little too high, one clean flagstone. It still has to be there on the screen from three metres (section 1, "Only count on what the player can really see").
- A clue somewhere else: a stain on the far wall, a drawing two rooms back, a dead man in the wrong place, something overheard.
- Something that shows itself only to people who wait. Blades that swing once in a while across an empty passage can be seen by anyone who stands still for a few seconds before crossing.
- A sound, a hanging cloth that stirs or a patch of oil that stops making sense when you think about it.

If most players would notice it at a walk, it's too easy to see. If nobody could, however carefully they looked, give it something. This is about traps. People waiting in ambush need nothing.

**How to hide one**

- Put it where people aren't looking. The top step. Just inside a door, when there's something to look at in the room. Under the only loot. Round a corner you take while running away.
- Cover it with what belongs there: leaves, silt, knee-deep water, a rug, a body, straw, shadow after a bright doorway.
- The trigger can be hidden, or what it sets off, or both, as long as something faint gives one of them away.
- The best signs are ones that most people only understand afterwards. A clean patch. A groove in the wall. A dead rat. A stain at chest height. Steps worn on one side only, by people who knew.
- **Change the tripwire most.** Skyrim's is nearly twice as pale as the floor behind it besides hanging 27 centimetres up. Ours should be harder to see: by its colour, its height, the light on it, or what's in front of it. Skyrim's stone plate is already almost the colour of its floor, so people find it by its raised square edge. Ours needs
  that edge hidden somehow: broken, flush, or covered. Skyrim's metal plate and bear trap are seen at a glance, so cover those or don't use them ([measured](../research/dungeon-design/v2/skyrim-measured.md), section 3).
- **Fill the way.** In Skyrim you can nearly always walk round a plate: it covers 1.3 metres of a passage 2.4 metres wide. Make some that go from wall to wall, so that they have to be jumped.
- The first time it's a surprise. The second time it's your own fault.

**How to make them different.** Each of these asks the player for something else. The traps are examples. There are many more in the catalogue.

| The player's answer | Traps that ask it |
|---|---|
| Stop | Darts that fire ahead of you, where you'd be if you kept running |
| Keep running | Falling rock, a gate, a floor that's going |
| Don't touch it | A lever by a door, a chest with no dust on it, a purse on a wire |
| Look behind you | Blades or darts from over the door you came in by |
| Let them go first | A plate in a guardroom doorway, gas and a man with a torch |
| Set it off yourself | A ram, an oil lamp, a crossbow you can turn round and load |
| Get on it | A rising floor or a swinging blade that reaches a ledge |
| Wait | Vents that blow in turn, a stone that rolls past every twenty seconds |
| Do it in another order | A chest that bars the door you haven't been through yet |

**Two at once.** This is where they become good. For instance: a tripwire at the end of a stair that an archer makes you run down. Darts along a plank bridge. A pit just past the thing you jumped. A rope that drops you a floor, into the room where the dogs are. Oil on the floor and the one person who isn't
afraid of fire. A bell that wakes the room you just crept through.

**What Skyrim's own traps do** ([measured](../research/dungeon-design/v2/skyrim-measured.md), section 1) and what we change:

- **They hurt anybody.** Any creature or dropped object sets off most of them. So people and beasts can be led into them. A thrown pot can test a plate.
- **Many are weak.** One dart does 1 to 3 damage and poisons you for a few seconds. Spears take 10 to 26, small rocks 10 to 25, a battering ram 50 to 175, and spiked walls 75 to 275. Where a design says that darts kill you in a few steps, those are darts of our own with their own figure.
- **Their damage goes up with a level.** Ours doesn't. Each trap gets one figure, from the danger band of the place it's in (section 1). Most of Skyrim's would hardly be felt past Wild country.
- **Somebody with the Light Foot perk never sets off a pressure plate.** That's fine for an ordinary trap, because they earned it. A plate that's part of a puzzle is made so that it feels everyone.
- **Tripwires, hanging lamps and falling rocks work once.** Plates, blades, darts, spears and rams are ready again as soon as nobody's on the plate.

**Things that burn, drown, freeze or poison** aren't blows, so the figures for blows don't fit them. Anything that kills after so many seconds is safe ground until then: work out how far somebody can sprint across it in that time. Then decide whether you want them to. Decide four things: how long before it hurts, how much it takes each second, when it kills outright, and how long you need out of it to recover. Keep the harm even, so that the player can learn it. Somebody may be able to drink potions faster than slow harm can hurt them, so slow harm that has to be deadly needs a point where it simply kills. Then add up what a perfect run costs from the door to the way out and set it beside the health of the three players.

**Water isn't a lock.** Many players will be Argonians, who breathe it. A flooded passage can hide the way, slow people down or have something living in it. It can't be what keeps them out.

**Traps the people use.** Whoever lives with a trap knows about it. They might step round it, run for its lever, wait on the far side of it, or have forgotten one. Watching them can tell you this, which lets you turn it on them.

## 9. Enemies, minibosses and bosses

### Ordinary enemies

[64 creatures and peoples](../research/dungeon-design/v2/enemies.md) are in the catalogue, with what each does, where it hides, and what it's good with. It ends with twenty ways to open a fight. A dungeon has a small cast that belongs together, with something in it that you don't meet next door.

- **Put people together who need each other.** A shield in front and a caster on the stairs. Someone who runs at you and someone who waits for you to step back. One alone, who runs for help.
- **Use the ground.** The same two spearmen are a different fight on a stair, in water, behind a table and in the dark.
- **Not everyone has seen you.** Some are asleep, eating, facing away, on the other side of a grille.
- **Some things are far too strong** for a player who has just met them. They find that out by dying.
- **Mix the sizes.** One long, hard fight is often worth more than six short ones.

### Enemies in a puzzle dungeon

**This is for small puzzle dungeons and major ones.** It has two halves. The puzzles never need the enemies. The enemies are still chosen for the puzzles.

**1. No puzzle depends on anything that lives or walks.** A puzzle is made of stone, water, light, weight, machinery and what the player does. No person, beast, slime, called-up creature or walking dead is ever part of how it works. So nobody has to come, follow, stand on a spot, be led somewhere, eat something, break a wall, be chained to a machine or be killed before it can be solved. The place where somebody stood isn't the clue, nor is a body a weight or a key. Somebody who's free to move never does the same thing twice. Puzzles that lean on them soon get too complicated.

**The test is to empty the building.** Take out everybody, alive or dead. Every puzzle should still work, still have the same answer and still be as hard to see.

These aren't puzzles, so they're all right: a door that opens when the boss is beaten, a key on the boss's body, a room that locks for its fight. In a stealth dungeon the guards are what it's about (section 7), though any machine or lock in it keeps to this rule.

**2. Every enemy is there to make that room harder in an interesting way.** A puzzle dungeon with enemies scattered through it feels like two games laid over each other. In a good one the layout, the puzzles, the traps and who's there were all thought of together. Sen's Fortress does it as well as anything:

- You run up a slope, timing yourself between boulders. Somebody at the top throws lightning down it. The boulders would roll without them. They're there because you can't stop on that slope to deal with them.
- You cross a narrow bridge between swinging blades. A snake-man with a sword and shield comes to meet you on it. The blades swing the same with nobody there. But now you have to fight in the one place where you can't step back or to the side.

In both, the trap asks you for one thing and the enemy makes that very thing hard to give. **So ask what this room makes the player do. Then ask who, standing where, would make that hardest.**

| What the room has them doing | Who makes it harder, for instance |
|---|---|
| Waiting for the right moment | Somebody who shoots at the only place to wait |
| Running | Somebody who steps out at the end of it, or hounds behind |
| Standing still to think or to look up | Something that comes quietly from the side they aren't looking at |
| Going where there's no room | A shield that fills the way, or a long weapon that reaches all of it |
| Climbing or swimming, with empty hands | An archer opposite. Something that lives in the water |
| Carrying a light, or going without one | Something that's drawn to it, or that can't be seen without it |
| Standing in one spot to work the machine | Somebody who can see that spot and no other |
| Trying the obvious answer, or doing what worked last time | Whoever lives at the end of that idea |

These are only to start you off. Dark Souls and Zelda do it in dozens of ways, which [we went through room by room](../research/dungeon-design/v2/enemies-in-puzzles.md). Parts of that study show enemies that work a puzzle. Leave those.

**How to do it**

1. **For each room, write down what the player's doing,** where they stand, which way they look, and what they can't do just then.
2. **Choose the kind of enemy and its exact spot for that.** Do it while you design the room and never afterwards.
3. **Take it out again.** If the room is just as hard without it, it's filler, so move it, change it or leave it out. Then move it two metres. If that makes no difference either, you haven't found its spot yet.
4. **Read the whole dungeon through for its enemies alone.** They should be a small cast that belongs here and builds up. **The same kind comes back in a new spot, where it's a different problem,** with one thing changed each time. By the end the player meets two that they know, together, in a room that they thought they understood.
5. **Set how deadly it is by the band.** In Settled country one weak enemy on the blade bridge is plenty. In Lethal country it's two strong ones. Get there with how hard one blow lands and what a wrong step costs, because longer health bars and more people only make it slower.

**How many.** Fewer than you'd think. Sen's Fortress has about 35 in 26 spaces and the Forest Temple about 32 in 28. That's usually one to three in a room, of one or two kinds. Five or more at once while somebody's trying to think is only noise. A whole major dungeon has about 5 to 12 ordinary kinds. A small one has two or three, or none.

**Nobody at all is a decision too.** About six rooms in Sen's Fortress are empty. Leave a room empty when the machine is the opponent, when the thinking takes a lot of moves, or when they need to breathe. A whole small puzzle dungeon may be empty. Write down that you meant it.

**Dark Souls danger, with room to think.** In each puzzle room choose one of these:

- *Nobody.* The danger is the floor, the drop or the machine.
- *Fight first, then think.* Whoever's there can be killed and stays dead while they work it out.
- *Think in safety, then do it under fire.* They can stand and look from the doorway for as long as they like. Crossing is the deadly part.

What players hate is somebody who keeps coming back while they're aiming or pushing something. They also hate being knocked off a climb that they then have to do again with the same archer there.

**Only count on what an enemy is sure to do.** Before they've noticed the player, they stand, sit or walk a round that you can watch. After that they may chase, step back, get stuck behind a pillar or wander off looking. Nobody has shown us how far they follow, or when they go back to their place. So the room has to be good wherever the fight ends up.

**Write it down.** In the design each enemy has a row: where it is, what the room has the player doing, how this enemy makes that harder, what's lost if it's taken out, what in the room answers it, and what happens if it's killed early, led away or never woken. An enemy whose row can't be filled in goes. Each puzzle has a line that says it works with the building empty.

### The dead, and ambushes

**The dead belong here.** They're at the heart of what Argonia is and of its lore, so use them wherever they suit the place. Give each kind its own reason to walk and its own people: the drowned and the badly buried, the old temples' priests and guards, the Kothringi after the Knahaten Flu, a wraith in a Velothi house. [The walking dead](ecology.md) says which body each people has and what the lore gives as the cause. Two things to keep to:

- **Never a draugr,** or its body, because it's Nordic.
- **Make each lot of dead its own.** Look at the dungeons already designed. The dead of one shouldn't rise, fight or look like the dead of the next. An Argonian thinks that raising and binding the dead is slavery, so when somebody does it, that matters to the people nearby.

**Ambushes.** Decide each one on its own. Skyrim hardly ever does it with people. Half of its ambushes are draugr, nearly all in wall niches, while no bandit indoors bursts out of a hiding place ([measured](../research/dungeon-design/v2/skyrim-measured.md), section 5). So people who hide will be one of the things that makes ours feel different.

What there is to decide, with some of the answers:

- **From where?** In front, behind, the side, above, below, out of the water, through a wall or a window, from across a gap, from among people you took for friends or for dead.
- **With what?** A blade, a bow or a spell from somewhere you can't reach yet, a dog, a bell, a trap they set off, a door shut behind you.
- **What sets it off?** Where you are, what you touch or take, a noise, a fight already going on, the light going out, turning back, waiting too long.
- **Who and how many?** That comes from who lives here and what they're like. A patient hunter, a frightened cook and three drunk guards don't do it the same way.

Use plenty of them. An ambush that nobody could have seen coming is a good ambush, because next time they'll know.

There's no order to put them in and no set to get through. Look at how the other dungeons do it, on their cards. Then choose what those didn't do and what this room suggests.

*How it's built.* The person waits without starting a fight. An unseen box wakes them when the player walks into it. A sneaking player sets the box off too. A thing taken, a lever or a blow can wake them as well.

There are no machines or golems in Black Marsh. The nearest is the miregaunt, a walking heap of bog and masonry.

### Bosses

**Every boss and miniboss is a person, or a creature that Skyrim or a mod already has** (section 1, "Only what our game can do"). Begin by looking through what there is, then design the fight round it. Never think of a monster first and hope to find it.

A long dungeon has a boss. A major dungeon has a miniboss as well. It may have three. A plain place may have one, or a strong opponent.

**People make good bosses. We have what we need for them.** A boss who is a person is a hard, high-level fighter in the best armour in the building, with a good weapon and spells, potions or scrolls. Our combat already gives them blocks, stagger and parries. What makes one different from another is
who they are, what they carry, who's with them, and the room. Of the 119 bosses our places already plan, more than half are people.

**Dark Souls' bosses are the models,** all of them except the Bed of Chaos. [Each one is in the catalogue](../research/dungeon-design/v2/bosses.md) with its arena, its attacks, and what it asks of you. These are the kinds, with one idea for each to show what's meant:

| Kind of fight | In Dark Souls | What we might do with it |
|---|---|---|
| A duel | Artorias, Gwyn | A knight-captain, a pit champion, a Naga with a glass spear who strikes when you drink |
| Two who aren't alike | Ornstein and Smough | A huge man with a hammer and a woman with a bow. Whoever is left takes up the other's weapon |
| One and then another | Bell Gargoyles, Four Kings | A brother comes down the stairs at half health |
| A great beast | Sif, Kalameet, the Gaping Dragon | A crocodile in a flooded court. A haj mota that charges but turns slowly |
| On an edge | Taurus Demon, Iron Golem | A captain on an open gallery whose bash sends you staggering back |
| Better from above | Asylum Demon | Something in a pit that you can drop a load of stone on |
| Can't be hurt until you've broken something | Seath | A necromancer kept up by three bound servants, or by a fire you have to put out |
| Which is the real one | Pinwheel | A priestess whose copies throw no shadow |
| Get to them | Gwyndolin | A mage across the boiling pans, with three pieces of cover |
| Get past it. This one is a danger on the way and never a boss | The Hellkite on the bridge (not one of the 26) | A serpent far too big for the room, which you have to get past |
| Too big to fight whole | Ceaseless Discharge and the Hydra in the Basin (not one of the 26) | A kraken in a sea cave, where only the front of it can reach the rock that you stand on |
| A crowd in a small space | Capra Demon | A kennel master in his own yard, with one flight of steps |
| Somebody whose servants never stop coming | Nito | A grave-keeper. Stay close to them, away from the rest |
| It's out of reach until it lands | Moonlight Butterfly | A great hackwing over a broken bridge |
| All ranges at once | Sanctuary Guardian | A swamp leviathan with a tail that reaches behind it |
| The first one again, much stronger | Stray Demon, Demon Firesage | The thing you heard walking under the floor in the first room |
| Something you found earlier saves you | Manus | A charm from the second wing that turns the worst of his spells |
| It rots or burns the ground | Quelaag, Centipede Demon | A wamasu in shallow water. Stand on the stones |

**How to design one**

1. **Who are they? Why are they here?** One line. The best ones are sad or frightening before they move.
2. **What makes this fight different?** Say it in one line as well. It may be something to work out ("get her to charge into the bell"), or simply how they fight, how hard they press you, or where you are. Many of the best are plain duels.
3. **The room.** Decide the size from the boss. A duel often wants a circle 20 to 28 metres across. A beast needs at least four times its own length one way and three the other, with a ceiling half as high again as it
   can reach. A crocodile 8 metres long fights in a court 34 metres across. The largest monsters (a 39-metre serpent, a 26-metre kraken) don't come indoors: they have a flooded hall, a sea cave or the open sky, where they may show only a part of themselves. Then choose the cover, the floor and the light, by "Using the room" below.
   **Then run straight at them.** Measure the way on the plan's squares, by program. Count the seconds from where the player comes in to where the boss stands. Then say what happens in those seconds. It's the first thing that most fighters try. If reaching the boss quickly spoils the fight you had in mind, put something in the way. If you meant it as a brave way to win a stage, leave it. **Then don't run at all.** In each stage, stand as far off as the room allows with a bow or a spell, keep still, and say what the boss does about it, in metres and seconds: how long the room is, how far each attack reaches, how fast they come, and how many arrows that is. **Most of the time the answer is that they run at you and hit you,** or walk into cover. That's all it needs. Don't invent a trick for it. The test is there for a boss who's held in one place, can't see, can't cross something or shoots from a perch, because then nothing comes. A stage that has no answer to that is over for two of the three builds before it begins, so it has to be something you wanted. **If a stage ends when somebody else dies, do both tests on them as well,** with each build's best blow: a first arrow from hiding, a spell from both hands. Then look for the corner that the boss can't shoot into, because that's where people will take the helper. Then try the fight from the doorway. Say what's under, behind and on top of anything the boss stands on, as well as what happens there once they've left it.
4. **How they come in.** Seen from far off, heard for an hour, already sitting there, taken for somebody else, or out of nowhere. Which of those fits who they are?
5. **Five to seven attacks,** every one from the lists of what that body can do (section 1, "Only what our game can do"). For each, what it looks like, what to do, and what you get for doing it. They should ask for different things from the player: patience, nerve, moving in, getting away, not drinking just now. Build the set from the body and the weapon, so that no two bosses have the same one.
6. **When you get to hit back.** After which attacks and for how long. More than one good opening. Then take their health from the table in section 1 and count: how many blows does each opening give? So how many openings does the fight need? Count an opening in seconds: how long it lasts, less the time to run in, divided by how often a blow lands ([danger](danger.md)).
7. **How the player knows that this is it** (below).
8. **Whether it changes,** and when. The boss of a major dungeon always does, in several stages (below). Elsewhere many good fights do and some don't. It could be set off by their health, by the time, by where you are or by something you did. If it changes, it isn't only faster: the floor, the light, a second person, a new weapon, the thing they were hiding.
9. **How the dungeon comes into it.** In a major dungeon, what you've learnt matters here. Elsewhere it may.
10. **How a clever player makes it easier,** where it comes naturally: a pool drained, a pillar brought down on them, their food poisoned beforehand. They still have to be beaten. Go through the boss's attacks one at a time, saying what each does to somebody who's halfway through the trick. A trick that the table of attacks says would get them killed isn't an answer.
11. **What they leave.** Something that was theirs.

**Letting the player know that this is it**

By the time they go in, the player should know that this is the boss. Zelda has its great locked door and Dark Souls has its wall of fog. We copy neither. Ours has four parts. The first is the same everywhere, so that people learn it, while the rest is made for the place:

1. **It goes quiet.** Every dungeon has its own small noises, such as frogs, dripping, wind or somebody hammering. At the last doorway before a boss they stop. What's left is whatever the boss makes: breathing, a saw, a chain, a voice. Keep this for bosses, never using it as a trick.
2. **The last way in doesn't look like any other in the building.** It's the biggest door, or the only lit one, or the one that's been nailed up, or a well with a lamp at the top. It belongs to whoever made it.
3. **They've met the boss already, without the boss.** They've seen what it did to somebody, heard it through a wall, read its name or been warned by somebody who's afraid of it. If they can look into the room before they're in it, better still.
4. **There's somewhere to get ready,** just before and out of its reach, where they can drink something, look at what they're carrying and turn back.

It's never writing on the screen. A miniboss needs none of this. Now and then a boss should come as a surprise, such as the thing in the first room that wasn't dead after all. That's worth doing once in a long while, on purpose, with the reason written down.

*For instance:* at the bottom of Ninth Shaft's well the frogs can't be heard for the first time since the surface. There's a saw, a square of lamplight a long way up, and a man on the steps who tells you who's up there. You heard the saw through a gate at the start.

**Using the room**

**The room of every major boss has cover designed for that one fight,** and working out how to use it is a large part of working out the fight. If you want to leave it out, write down why. For smaller bosses and strong opponents, decide as you would anywhere (section 10). Nothing at all is a good answer there too.

This goes further than Dark Souls did. [Six of its 26 boss rooms](../research/dungeon-design/v2/cover.md) have real cover, seven more have height or a ledge to use, and the rest are bare. But the ones with something in them show how different it can be:

| Fight | What's in the room | What becomes of it |
|---|---|---|
| Ornstein and Smough | Big pillars that stop lightning and a charge, keep the two of them apart, and give you time to drink | Both of them knock the pillars down. The stumps still stop some attacks, while others go over them |
| Gwyn | Stone pillars that stop his leaps | They last, so he walks round |
| Gwyndolin | Pillars down a long corridor. You run from one to the next | They last, but he moves further back each time you get there |
| Asylum Demon, Taurus Demon | A ledge or a tower to drop on him from | He jumps up after you, or breaks it |
| Father Gascoigne, in Bloodborne | Gravestones that his axe sticks in and his gun can't shoot through | He goes straight through them once he turns into a beast |
| Waterblight Ganon, in Breath of the Wild | Nothing, until you raise blocks of ice from the water | His spear hits the ice, which is your opening |
| Mytha, in Dark Souls 2 | A pool of poison that heals her | You can drain it before the fight, if you've understood the windmill outside |

**How to design it:**

- **Start from the attacks.** For each one, what in the room could answer it? Some of the boss's attacks should be much easier for somebody who uses the room well.
- **The boss has an answer too.** They break it, go round it, reach over it, set fire to it, or wait on the far side of it. There's nowhere that somebody can stand for the whole fight and shoot. Check every ledge and corner for that.
- **Decide how long it lasts.** For ever, for one blow each, until the second stage, until the tide. If it gets used up, the player should be able to waste it.
- **It changes with the stages.** What saved you in the first is gone in the second, or is in the way, or is being used against you.
- **Something for each sort of player.** Somewhere for a mage to cast from for a few seconds, somewhere a warrior can fight with their back safe, something for an archer to climb.
- **The player works it out for themselves.** Nobody tells them. The boss's own attacks can show them: the spear that sticks in the post, the tail that stops at the stone.
- **Not the same as the last one.** Different in kind, in how long it lasts and in what it's for. Read the other dungeons' cards (section 13).

Breaking a pillar in the middle of a fight is something Skyrim's files allow (a few of its own places do it). We haven't tried it. It's in [the plan for the next big session](../phases/next-big-session.md); if it fails, the boss's room is changed.

**Minibosses** are one good idea each. A strong ordinary enemy in a bad place counts: Havel, at the bottom of a narrow stair. Three attacks and a room are enough. Section 1 has their health.

**Hits land where the body is.** Our combat uses Precision, a mod in which a bite hurts you only if the jaws reach you. Every creature we choose as a boss has to work that way for its bites, claws and tail, the hydra included. Some already do. The rest is work for [the next big session](../phases/next-big-session.md). A boss can still have attacks that cover an area, such as breath, a stamp or a wave, where that's how the attack was designed.

**A boss can't be skipped.** Nobody creeps past them, talks them out of it, pays them off or runs through to the prize. The way on, the prize, the short way out and whatever a quest pays all wait until the boss is beaten. The room may lock while the fight is on. If it doesn't, somebody can give up and leave by the way they came, or by a drain or a drop that they find, but they leave with nothing and the boss is back at full health when they return. A door near the boss may also open early if all it does is save somebody the long walk back after they've died. The boss is still there and so is everything worth having. A key that the boss carries is put on their body as they die, because a thief could take it from them before that. The room is built so that this makes sense. Being clever still counts, but it goes into the fight: what the player found, learnt or did on the way can make the boss weaker, start the fight better or turn the room against them. Somebody who can be bargained with isn't the boss. In a stealth dungeon the last room is won by sneaking, as the owner asked, so whoever sits there is its hardest guard.

### Bosses in stages

**The boss of a major dungeon is a fight in several stages,** and so are the biggest fights of the main quest. Two to four is usual. Beating one stage begins the next, each of which asks the player to fight in a new way. In Dark Souls, Ornstein and Smough begin again when one of them falls. In Dark Souls 3, Sister Friede is beaten but gets up, twice.

What can change between one stage and the next. Choose what fits who they are:

- **Who or what it is.** One creature dies and another that we have comes in: the rider, then the animal. The mage, then the thing that they were raising.
- **How they fight.** They drop the shield and take the hammer in both hands. They begin to cast. They stop keeping their distance. They break off, and come back from another side.
- **The ground.** The floor gives way and you both fall. The water comes in. The roof goes, letting the rain in. You follow them into another room.
- **Who's there.** The rider dies and the beast goes on alone. The second brother comes down. The dead king's court stands up.
- **What you have to do.** First get to them, then outlast them, then hunt them.

What makes the stages good:

- **Each one is a fight in itself,** with its own attacks, its own openings and its own health (section 1 has a figure for each band). The stages needn't be equal. A boss who only gets faster hasn't changed.
- **The change is a moment.** It's seen and heard, taking a few seconds in which nobody can hurt anybody. With something huge it's often felt too (section 1, "When the camera shakes").
- **The last isn't always the hardest.** It can be short and savage, or sad.
- **The player isn't told how many there are.**
- **Nobody can be left stuck.** Whatever moves in the room works again after a save is loaded in any stage. Nor can one enormous blow leave the boss alive with nothing to do.

**How it's built.** Nobody makes a new creature for a stage. There are three ways:

1. **The boss already has stages,** because its mod gave it them. Then the room and the dungeon are designed round it. That's how the hydra at the end of our main quest works: four stages of 2,750, 2,000, 1,250 and 500 health, with three severed heads at each.
2. **Another creature or person that we have comes in** as the last one dies, with a body, a weapon and attacks of its own.
3. **The same one fights differently.** At half health or a quarter it's given other weapons, spells or attacks that its body already has, or it breaks off and comes back. Often it's enough to change the room instead: the water rises, the floor goes, the lamps go out. The wamasu in Xal-Bok is one animal with the same attacks for three stages, on a floor that gets wetter.

All three have to be tried in the game first, which is in [the plan for the next big session](../phases/next-big-session.md). For each stage, the design says which of the three it is and names the record.

**From mods.** The mods with real stages are few. [They're listed in the catalogue](../research/dungeon-design/v2/bosses.md), section 3.4. The hydra's is the best one that we can use. The clearest other example, Herald of Death, says that it uses another company's work, so we can copy its idea of three forms and nothing else. The pages for Vigilant and Unslaad, which are famous for their bosses, don't say how those fights are made. We haven't opened the mods either. Look again when you need one, because new ones come out.

**Five to start you off,** for major dungeons and the main quest. None is fixed to a place. Every body in them is one that we have, though each attack still has to be read from its record before a fight rests on it.

| Boss | Country | The stages | How the room is used |
|---|---|---|---|
| **A drowned king,** a big man in the best armour in the building | Swamp, old halls | He holds the top of the steps with a long weapon. He comes down among his court, who get up as he passes. The hall floods to the knee and he drops the long weapon for a sword in each hand | The side walls of the steps, out of his reach. Then the pillars, though his court comes round both sides. In the flood, the long stone tables |
| **A Naga war-chief and their beast** | River country | The two of them together. Whichever you kill first, the other goes on: a wild animal with nobody to call it off, or a duel with a glass spear | A landing full of mooring posts, which the beast can't get between |
| **The stone giant,** Cabrakan, 14 metres tall | Dry mesa, quarries, the oldest Xanmeers | It walks while you run and bring pillars down on it. The floor gives way and you meet it again below, in the dark | The pillars hide you. They're also what hurts it, so each one that you use up is one less to hide behind. Below, the cover is whatever fell down with you |
| **The one who raises the dead** | Any tomb or tower | A mage behind bodyguards. The mage dies, but what they were raising gets up anyway | Coffins stop the bolts, but that's where the dead get up from |
| **The great crab,** Karkinos, 20 metres across, and its young | Reefs and tide flats | You meet it at low tide. When it falls, its young come out from under it, small, quick and many. The tide comes in on all of you | Rocks that stand above the water for a while, and then don't |

The [Root Cistern](dungeon-examples.md#5-a-major-dungeon-the-root-cistern) has one worked out in full.

### Creatures to use

We already have 81 creatures that are big or tough enough for a boss. [They're all measured](../research/dungeon-design/v2/skyrim-measured.md), in section 7: how big, how much health, every attack and what it does.

**Black Marsh isn't all marsh.** It has open sea, reefs and rocky islands, mangrove, jungle, dry mesas and ridges, grassland in the north-east, and caves and ruins under all of them. So choose for the country the dungeon is in. The last column is only our idea of the fights they'd suit.

| Country | Regions | Creatures that would fit there | Fights they'd suit |
|---|---|---|---|
| **Swamp, fen and lake** | Murkwood, Ultherus, Banujha, Tulmek, Lake Ulaish, Barsaebica | Swamp Leviathan (20 m long), Swamp Stalker (13 m), Wamasu (10 m), River Troll, Voriplasm, giant leeches and snails | Knock-downs and bleeding, lightning in shallow water, slime that clings |
| **Rivers and mangrove** | Kotherra, Nushara, Nha Enasa, Okuwun Rahei | Cipactli, a giant crocodile (47 m long), crocodiles (up to 9 m), Swamp Jelly, Lamia Queen | Something under the surface, a flooded court, an ambush at a ford |
| **Open sea, reefs and coast** | Padomaic Ocean, Sea of Mists, Topal Bay, Benthic Yobesh, Althii | Kraken (26 m), Karkinos (20 m across), Megalodon (22 m), King Spider Crab (10 m tall), Dreugh Broodmother, Alpha Dreugh, Big Caesar the anglerfish (11 m), Sea Drake (12 m) | Fights on decks, under water, in tidal caves |
| **Jungle and deep forest** | Arnesian Jungle, Murkwood, Blackwood | Pale Giant Centipede (12 m upright), the giant snake, Kukulkan (39 m), the great hackwing (25 m wings), Imga Brute, Deepclaw Denmaster (a great cat), Histgaunt | Venom, coils, leaps out of the trees |
| **Mesa, ridge and cliff** | Chixathe Mesa, Aunike Ridge, the hills of Cape Percar | Griffin (14 m), Cliff Racers, Cabrakan (14 m tall), Megalania (8 m), Siligonder (8 m) | Height, wind and edges, falling stone |
| **Grassland and salt flats** | Hatandros Bight, the Thorn end of the Arnesian country, Valley of Storms | Spike-Ox (7 m), Therium (6 m), Wild Centaurs, Great Mock Turtle (6 m) | Charges, herds, open ground with nowhere to hide |
| **Bare rock and small islands** | Skeith Isle, Aphon Isle | Cliff Racers, Karkinos and its young, Alpha Dreugh | Wind, spray, narrow landings |
| **Caves, mines and ruins** | Everywhere | Kwama Warrior, Vespar (flies), Drider, Malsato the Hungry (6 m tall), wraiths, and people | Dark, tight places, things in the roof |

Here There Be Monsters also has frost giants and an ice lord. Leave those out, because nothing in Black Marsh would have made them. [Twenty-five bosses from these and from people](../research/dungeon-design/v2/bosses.md) are sketched in the catalogue, section 5.

Three things to know before using one:

- **They all move like a creature the player knows.** The kraken moves like a frostbite spider, the Leviathan like a slaughterfish. So what makes the fight new has to come from the room, its size, its spells and whoever fights beside it.
- **Some big ones can hardly reach you.** The Leviathan is 19 metres long, but its record gives it a reach of 0.9 metres and a blow of 5. Set the reach and the blow for each boss.
- **Many get stronger as the player does.** Ours never do, so give each a fixed level from its danger band.

The hydra isn't measured yet, because its plugin has to be downloaded again first. Mods built on another company's models are left out.

## 10. Cover, climbing and mechanics

### Cover

Cover is anything in a room that changes what can reach you: something to get behind, on top of, under or inside. It decides how a fight goes as much as who's in it. **Think about it for the whole dungeon at once,** and then for each area. It doesn't have to be everywhere. What matters is that somebody decided.

**For the whole dungeon.** Go through it from the door to the end and say where a player has something to hide behind and where they haven't. Is there a reason for the change? A place can start full of cover and lose it. It can teach the player to trust one kind of shelter before putting somebody behind it. If every room has four pillars, nobody has decided anything.

**For each area, answer these:**

- **Is there any?** If there isn't, what does that do to the player? Is it what you want?
- **What is it, in this place?** It belongs to the people who built or use the room. A bandit's cover is tables, carts and barrels. A tomb's is coffins and niches. A cave's is roots, boulders and water.
- **What does it stop? What gets past?** Arrows, a charge, a sweep, fire, a look. A rail stops a rush and no arrows. A curtain stops a look and nothing else. A pillar stops a bolt, whereas a spear comes round it.
- **How long does it last?** For ever, for one blow, until somebody sets fire to it, until the tide comes in.
- **Who else uses it?** The archer behind the cart, the man waiting on the other side of the pillar, the snake that lives in the barrel.
- **What does it cost to use?** You can't see. You can be cornered. It's on the wrong side of the room. It's where the trap is.

**Kinds of it,** to widen the choice:

| Kind | For instance |
|---|---|
| It stays | A stone pillar, a coffin, a boulder, a bend in the passage |
| It breaks | A wattle screen that takes two blows, a rotten pew, a pillar that a big enough beast can knock down |
| It burns | Barrels of pitch. They stop arrows, until one of the arrows is alight |
| It moves | A stone on a track, a cart you push, a lift, a beast walking between you and the archer |
| It comes and goes | Water that rises over it, a gate that lifts, a cloud across the moon |
| Height | A ledge to get out of reach and to jump down from with a blade. A stair where only one can come at you |
| Depth | Under the water, down a hatch, in the ditch, under the table |
| Somebody else | A shield-bearer you keep between yourself and the bowman |
| You make it | A table you turn over, a door you shut, a body, a wall of ice |
| It lies | The niche with somebody in it. The pillar that's the trigger. The one safe corner, which is where everybody goes |

**Where it's left out on purpose.** A bridge with an archer at the end. An empty floor in front of something huge. The last ten metres to the door. Those work best straight after somewhere with plenty.

Stealth dungeons are made of cover (section 7 has more about it). There, what matters is being seen. Here it's being hit.


### Climbing

Climbing is one of the player's ordinary abilities in our game, everywhere and from the start. It works as in Breath of the Wild: stamina decides how far you get. It's worth using on purpose in some dungeons but gets in the way in others. Don't put a climb in every one.

**How far they get in one go** depends on their build more than anything (section 1 has every figure). By the end of the game an archer or a thief who put stamina first can climb about 55 metres, a warrior who put health first about 34, and a mage about 20. At the start they all manage about 14. These are worked out from the mod's own figures and haven't been tried in the game.

- **Don't make a climb easy so that everybody can do it bare-handed.** People have ways to go higher. Working out that they need one is part of the climb. A stamina potion can be drunk on the wall. The mods we play with have two spells that raise stamina for a minute, by 35 and by 70, which is about 5 and 10 metres more. Clothes, food and blessings can do it too.
- **So a climb that everybody has to make** can be as high as the warrior of that danger band gets with nothing: 14 metres in Settled country, rising to 33 in Lethal (the table in section 1). A mage needs a potion or one of the spells to do it, while in Lethal country it has to be a strong potion, because neither spell is enough there. Then make it harder with whatever is on the wall (below).
- **It can be higher still,** if the dungeon holds what's needed: a cache of potions, a scroll, a ledge that has to be found.
- **Nobody can be left at the bottom for good.** If somebody drops into a place and can't climb out without a potion they haven't got, there has to be another way out, or the way to go on has to be there.
- **A higher one that leads to something extra** can be as high as you like. Put something good up there: a way round a guard, a chest that shines from below, a hole into the room above, a place to drop on somebody from.
- **A wall is the same height for everyone.** A new player who can't get up it comes back later.

**How it works** (some of it is [still to be made](../phases/next-big-session.md), though we design as if it were):

- Stamina goes while they move, while holding still costs nothing. None comes back until they stand on something. At nothing they fall, getting hurt as the game's own falls hurt. Worked out from the game's own settings, before any armour, skill or power that softens a fall, that's nothing up to about 8.6 metres, then 28 for 10 metres, 100 for 12, 200 for 14, 310 for 16, 435 for 18 and 575 for 20. Falling into deep enough water does no harm. Set these beside the health of the three players in section 1.
- They can leap sideways or upwards for a piece of their stamina, pull themselves over an edge, and drink a potion while they hang. A spell that adds stamina has to be cast before they start, because their hands are full.
- They can't climb with a weapon drawn, while creeping, or straight out of deep water. So whoever climbs arrives with nothing in their hands.
- They can climb anything solid that stays still and is steeper than about 45 degrees: stone, timber, roots, a tree, a wrecked hull. They can't climb anything that moves, such as a lift, a gate or a boss.

**When a climb has to be done in time,** because somebody looks down it, water comes up it or rocks come down it, work the time out from how fast people climb and never guess it. They go up about one and a half metres a second, using about 10 stamina a second and 12 more to take hold.

- **Give them somewhere to rest,** out of sight or out of reach, wherever the whole climb is more than the weakest of the three players can do. From each place to rest to the next has to be within that player's stamina, with a little over.
- **The safe time is the climb between two places to rest plus a bit more:** about two seconds to notice that it has started, then one or two in a hard place, or several in an easy one.
- **Don't hurry the rest.** Nobody has measured how fast stamina comes back on a ledge, so let them stay there as long as they like.
- **Look at what's under them.** If they're seen and let go, do they land in water or on stone?

**What to do with it.** These are examples:

| Use | For instance |
|---|---|
| A second way past something | Up the outside of the tower, instead of through the guardroom |
| Seeing first and reaching later | A door 25 metres up, then further on a ledge that breaks the climb in two |
| A climb with something wrong with it | An archer opposite. Water coming up below. Rocks that somebody drops at intervals. A bell that shakes the wall |
| Choosing the line | Two ways up: one short, with a leap in it; one long, with a ledge halfway |
| Part of a puzzle | Swell the root and climb it. Lower the water and there's a wall. Park the stone where it makes a step |
| Bait | Something bright on a ledge, with something living behind it |
| A way down | A shaft you climb down in stretches, because the fall would kill you |
| In a fight | Somewhere to get out of the beast's reach, for as long as your stamina lasts |

**When a wall would skip a puzzle.** People climb sideways as well as up, going along a wall between eight and nine tenths as far as they'd go up one. A floor that you mustn't step on is no puzzle at all if somebody can hang on the wall beside it and go round. So for every puzzle, trap and gap, trace what a climber could do: up each wall, along it from one end to the other, across the pillars and statues, and over the top. Write one line that says where that gets them. If it gets them past, choose a cure:

| Cure | When it suits |
|---|---|
| **Climbing gains them nothing** | The best one, because nothing has to be closed. The way on is under something heavy, or behind something that only the puzzle moves. They can climb wherever they like and still have to solve it |
| **Stone that can't be climbed** | A band of smooth, shiny, dark stone along the wall. The mod only climbs what the game marks as fixed scenery, so a piece of our own that's marked as moving scenery is refused. That's read in [its source](../research/dungeon-design/puzzle-mechanics.md) (section 4), though it still has to be tried in the game. It always looks the same, everywhere in the province, so that people learn it once. Never make ordinary stone refuse them |
| **A shape that can't be climbed** | A ceiling or a wide ledge over it, or a wall that leans out over the climber by a third of a right angle or more. The mod can follow a small overhang, so a slight lean isn't enough. It stops people going along only if the whole length leans |
| **Too far to go in one go** | Only to slow people down. Anywhere on the way that they can stand gives the stamina back. A potion also beats any length. Never let a puzzle rest on it |

Look at everything else in the room too. A statue that stands between two floors, or a pillar beside the thing they can't reach, is a wall like any other.

### Ways that only work one way

A ladder you kick down, a pit you drop into, a shaft, a slope you slide down, a ledge over the front door. Dark Souls is full of them. They're good here as well. But our player can climb the wall beside the ladder, so each of these needs one of two things:

- **A shape that can't be climbed.** This is the usual answer. The wall leans out, there's a lip over the top, or it comes up through a hole in a roof. This works at any height. Hardly any room is as tall as the other answer needs. Choose what this place would have: a mine shaft dug wider at the bottom, a tower with its upper floor sticking out, the undercut bank of a river.
- **Or height.** Too far for the band's best climber, the stamina-first one, with nothing drunk. Section 1 has the height for each band, beside what each player would have to add. It has to be one climb, with nowhere on it to stand and get stamina back. Count whatever has to be got over at the top as part of the height.

A door barred from the far side, a bridge or a lift has no wall to climb, unless there's another way up beside it. Look for one.

**Think about what's at the top of a climb.** One that takes nearly everything somebody has leaves them with no breath and nothing in their hands. If a fight starts there, give them a ledge, some cover or a noise to arrive under, or decide that they'll die of it and learn.

Think about the way down too. Nobody should have to jump off anything as high as the first kind, so give them water, a slope, a rope or a ladder.

**Somebody will still get up a tall one,** with potions, with spells, or by coming back stronger. They've paid for it in time and money, so they've earned it. So:

- Don't punish it. No unseen wall, no guard who appears because they cheated, no door that stays shut because they came the wrong way.
- They may meet the boss first, or find the prize before the story that explains it. That's fine.
- **What isn't fine is a dungeon that can no longer be finished.** Wherever they come out, they can go on or get back, without another climb, because the potion has been drunk.

**How to check it.** List every upright thing, not only the walls: pillars, ropes, chains, statues, trees. In a boss's room, ask of each whether somebody could hang on it for the whole fight. Then take every tall wall, pit and shaft that's meant to work one way, pretending each one has been climbed, at every point in the dungeon. For each, ask:

1. Can they get from there to the end, or out, with an empty bottle?
2. Is anything they need now behind them, on the far side of something that opens only once?
3. If they kill the boss, take the prize or meet the person here first, does everything that was waiting for something earlier still happen?
4. If they pull this lever before that one, does either stop working?

The plan checker does the first two and the last by itself. Write each of those walls as a link of the kind `"climb"`, from the bottom to the top. It then plays the whole dungeon again with every one of them open, in every order. It fails if a climber can get anywhere that the end can't be reached from. For the third, write the boss's death, or the meeting, as an act, then make the way on depend on it. A wall that anybody in the band can climb isn't one of these. Write it as an ordinary way.

### The mechanics

[53 mechanics](../research/dungeon-design/v2/mechanics.md) are written out in the catalogue, each with how it works, how it gets harder, and what it needs. The ones marked as resting on something alive aren't for puzzles (section 9). Nineteen need nothing new, 33 need a short script, and one may need more.

| Family | What's in it |
|---|---|
| Water | Raising and draining a hall, sharing a fixed amount between rooms, water that drives a wheel, things that float up, trapped air, walking on the bottom |
| Fire | Burning a way, carrying a flame, oil that runs, fuses, fire that follows the draught |
| Weight | Plates and pans, bowls filled with water, two loads on one rope, stones on tracks, letting a heavy thing go, props and falling roofs |
| Growing things | Roots that grow or die, plants that strike, sap that sets hard and melts, roots that let go when you hit them |
| Light | Lamps that hold something off, a beam turned by mirrors, the hour outside, things that show in one light only |
| Sound | Tunes for a door, noise that wakes and calls, something that keeps time |
| Air, gas, heat and cold | Marsh gas, vents, bad air that lies low, hot stone, freezing a pool |
| Machinery | Rooms and bridges that turn, a lever that does two things, gates tied to each other, hoists |
| The dead | Blood for a door, seeing a place as it was |
| People | Being taken for somebody else |

**What the mods we have already give us** ([measured](../research/dungeon-design/v2/skyrim-measured.md), section 6):

- **King of the Murkmire** has Argonian versions of a dart port, a plate, a pedestal, levers, a turning pillar, a large gate and a folding bridge, all working on the game's own scripts. It also has a barrier that lets through whoever carries a certain stone and shuts again behind them.
- **It and Curse of Cipactli** have vines and Hist roots that lash whoever comes near. They suit Black Marsh as they are, though they hit very hard (100 to 350), so give them a figure of their own.
- **Sirenroot** has water that rises and lifts the player, water on a timer, blocks that slide into steps, and a lever whose handle breaks off.
- **Wyrmstooth** has a room that floods, a lake that drains, and lightning that strikes one of a set of points at random.

They show that these things can be done in our game. Whether one of them suits a dungeon is still decided for that dungeon.

**Two go together when one changes the other.** That makes a puzzle only if the player still has just one thing to realise (section 4). Side by side in a room, they're only two puzzles. Five of the strongest pairs, of [the 28 that are worked out with rooms](../research/dungeon-design/v2/mechanics.md):

| Pair | What happens between them |
|---|---|
| Water height and living roots | A wet root swells and a dry one shrinks. The water that lifts one door shuts another |
| Running water and lightning | The stream that turns the wheel also carries the charge, so each door you open makes somewhere else deadly |
| Stone tracks and darts | Your shelter stands on the plate that fires the darts |
| Air doors and burning seams | Air decides where fire can burn; gas decides what it does there |
| Turning rooms and running oil | Each turn of the room sends the fire somewhere else |

Pairs to avoid: anything matched by colour, darkness with exact jumps, long swims with fights, loose blocks on scales, and anything where the player leaves the room while it fills.

**Cause and effect are always in sight.** You pull it and you see what moved. If it's far away, something in this room moves as well: a chain, a shaft of light, the water at your feet.

**No smoke.** Smoke is never part of a puzzle, a trap, a fight or a way past anybody: not moved, not let in, not hidden in, not used to drive people out. It may rise from a chimney.

## 11. Communion powers, an option

You touch an old living root and learn something from it. The power is yours for good, on the shout button, and ready again after a few seconds, never once a day. It opens the dungeon where you learnt it, but it's
**just as useful everywhere else**: in a fight on the road, in a river, sneaking into a camp. A dungeon that needs one teaches it just inside the entrance, so everybody has it in time. A power can also be the found item halfway through a major dungeon.

| Power | What it does | In a dungeon | Out in the world |
|---|---|---|---|
| **Shed Skin** | You step out of your own skin and leave it standing | It holds down a plate, draws the darts, gets bitten instead of you | Enemies go for it while you run, hide or get behind them |
| **Marsh Voice** | You throw your voice so that a frog croaks where you're looking | Whoever's guarding the place goes to see, so you get a moment to work | Draw a guard off a door, or a crocodile off the bank |
| **Wake the Root** | A root comes up where you're looking | It becomes a ladder, a bridge or a bar across a door, where an old root grows in the wall | It knocks somebody off balance |
| **Sink and Rise** | You're as heavy as stone, or as light as a bladder | Walk along the bottom, stand against a current, press a plate, or float up a flooded shaft | Walk across under a river to what's lying there. Can't be knocked down |
| **Carry the Lightning** | You draw off a charge and hold it for ten seconds | Take it from a pool and give it to a bronze door, with water in between | Take a wamasu's or a mage's lightning and give it back |
| **Hold the Water** | Water near you stops moving and bears your weight | Climb a waterfall, or keep a filling room from filling | Cross a lake. Hold whatever's swimming at you |
| **Sap Memory** | For half a minute you see what happened here | Where they stepped, which lever they pulled, what the bricked-up door led to | Where the dead fell and what they hid. Tracks |

**For it.** They belong to Black Marsh and to nobody else, a fighter gets as much from them as a mage, and learning one feels like finding a new spell and a new key together. Most of them make puzzles that a lever can't. Marsh Voice is only for getting past people, because no puzzle rests on anything alive. The [Moulting House](dungeon-examples.md#3-a-small-puzzle-dungeon-on-a-communion-power-the-moulting-house) is built on the first.
**Against it.** Each is a new piece of script with its own look and sound, which has to be seen working before a dungeon relies on it. Shed Skin and Marsh Voice would be tried first. And once you own one, it works in every dungeon after that, so each new dungeon is checked against all of them. Something
that would let you walk past a puzzle has to be part of the puzzle.
**Suggestion.** Both. Four or five powers over the whole province, each with a small dungeon of its own and then a part in a bigger one. Everywhere else has found items.

**The old roots are not any city's Hist,** and take no side in the war, so no ending of the main quest takes these powers away. The seventeen communion powers already in the game are used once a day. The best of
those could be changed to work the same way, weaker and always ready.

## 12. Ore, and everything else that gear is made from

**Every mine has ore in it. Every material that any gear in our game needs can be got somewhere in the province.** Where it's found makes sense: the kind of ground, who has worked it, and what the region's own people make.

**In a mine.** Ours have at least four, of the ore that belongs to that region, one of them richer and harder to reach. Veins are where people were digging: at the face, by the carts. There's a pickaxe. In a flooded or burnt mine there's
still ore, because that's why anyone goes back. Quarries give stone, clay, flint and salt. Tombs and Ayleid ruins give worked metal and old ingots.

**Where each comes from.** Our place records name most of these already. The rest are proposals that fit the ground, marked with a star, to be checked against the lore when the list is made.

| Material | Where | Why there |
|---|---|---|
| Bog iron | Banujha Basin, the wet edges of Barsaebica (Fort Rustmoth), and small amounts in most swamp | Iron comes up in the red water. The Mine-Burners smelt their own |
| Iron and the steel made from it | Cape Percar (Ashfall Cut, Blackdrift), Arnesian Jungle* | The Empire's burnt iron pits. Old Dres mines in the north-east* |
| Gold | Cape Percar (Old Goldseam and the deep level of Ninth Shaft*) | Gold was what Soulrest sent to the Empire |
| Copper and its alloys (corundum in the game) | Aunike Ridge (Nacydes) | The green stain down the cliff, where miners took out a sheet of ore |
| Tin and old bronze | Tulmek Washes (Khariton) | Still in the bottoms of the Kothringi ships as ballast |
| Silver | Nha Enasa*, Arnesian Jungle* | Kothringi country and the hills behind Thorn |
| Moonstone and malachite | Barsaebica and Nha Enasa, in Ayleid ruins; a vein or two under them* | The Ayleids built and worked here |
| Orichalcum | Chixathe Mesa*, Blackwood* | The highest and hardest rock in the province and the border hills |
| Quicksilver | Skeith Isle*, Valley of Storms* | Old dark rock and ground full of strange minerals |
| Ebony | Skeith Isle*, the deepest part of one mine on the mesa* | Volcanic rock. Very little of it. It's hard to reach |
| Obsidian and volcanic glass | Skeith Isle* and old Xanmeers everywhere | The old Argonians' blades |
| Flint, chalk and lime | Chixathe Mesa (Jawbone Kiln, Undercut Hill) | Flint lies in chalk |
| Gems and Stormhold crystal | Valley of Storms (Tenmal Pits) | They've been dug there for two centuries |
| Salt, ochre and alum | Hatandros Bight (Coldbrine Mine, which has a little iron too), Okuwun Rahei (Vicrium) | For hides, dyes and food |
| Hist amber | Murkwood, Ultherus Swamp* | It comes from old sap |
| Shell, pearl and coral | Althii Archipelago, Topal Bay, Nushara Bayou | The coast |
| Chitin, scales, tusk, hide and bone | Everywhere, by what lives there | Most Argonian gear is made of these |

**What's missing now.** Only one mine in our records, Coldbrine, says what can be dug from it: iron and salt. Silver, quicksilver, orichalcum and gold ore have no source at all. Ebony, moonstone and malachite come only from salvage. So the list of materials has to be made from the game's own recipes, given to mines and regions, and
checked by a program: every material in every recipe has a source, while nothing common is only on the far side of the most dangerous country. Ordinary metal is near the towns where you start. The best is deep, far and guarded.

## 13. Making each one worth remembering, and none of them alike

**Before drawing anything, answer these in a line each.** If one of them has no answer, the dungeon isn't ready.

1. What will somebody tell a friend about it?
2. What's the best moment? Which room is it in?
3. What does it look like from the door? How is it lit? What's the one colour or shape that's only here?
4. What does it sound like? And where does the sound stop?
5. Who's in it? What do they want?
6. What's the prize? Would you walk back for it?
7. In a puzzle dungeon, a major one or a Dark Souls level: what does the player do here that they don't do in any other? A plain place or a stealth dungeon doesn't need an answer. There, ask what makes it a place worth an evening. Question 1 doesn't ask a plain place for a trick either. A good story, a good fight or a good view will do.

**It belongs to Argonia.** The main idea rests on something true of this province: its peoples, the Hist and its sap, roots, tides, xanmeers, Ayleid and Kothringi ruins, its beasts. Quote the lore it stands on, and say which part is The Elder Scrolls' own, which is from our records and which is new.

**Its found item is ours.** It's a thing the people of that place would have made and used. Learn from Zelda what an item does for a dungeon, but never bring the item itself: if a player would call it "the hookshot", think again.

Then say the sentence of question 1 aloud, to somebody who hasn't read the design. If they'd laugh, or say that it couldn't work like that, the idea is wrong, however well the rest fits together. A thing that flies weighs nothing on the floor below it. Water runs down. People don't live in what they're most afraid of. Everybody who lives there eats and drinks something, which comes from somewhere. **Follow everything big that moves,** a beast, a flood or a falling weight, as carefully as you'd follow the player: its way, how wide that is, and how many seconds it takes. Say where water comes from, where it goes, and what stops it running out at the bottom. And anything big in a room got there somehow, so it has to fit through every door, shaft and passage on the way.

**Compare it with the worked examples as well,** one job at a time: who shoots first and from where, who's found alive, what changes the last fight, how the player gets behind the boss, how it ends. Compare what people and things do and where they are, not the mood: a man on a rock over the beasts, who's owed money and settles it in the last fight, is the same man whether he's afraid or cheerful. Compare the sound of the place, the daring short cut and the last scene as well. What this guide asks of every dungeon, such as a short way out, doesn't count. Start from every row of the example and look for that job anywhere in the new dungeon, because the likeness is often in another room. One thing in common is chance. Three or more means you've built the example again. Keep the table in a file of its own, `comparison.md`, so that a reviewer can make theirs before seeing yours. Make it before the building is drawn, because most of the likenesses turn out to be walls. Make it again after any big change.

**Each dungeon has a card, and together the cards are the list for the whole province.** A card says in short lines what the dungeon is and everything it uses: what the player mostly does, the main idea, each puzzle and trick with its answer, the traps and what gives each away, the ambushes, the enemies and what each is there for, how each boss's fight works, who can be talked to, the story and how it's found out, how it opens, what changes, the best moment, how it ends, the prize, the shape, the light, the sound and what moves. They're in `newworld/sources/dungeons/`.

**The designer uses the cards four times:**

1. **Before having an idea,** they read all of them (section 1, "Before you start"). Whoever asks for a dungeon puts that in the order.
2. **As soon as the idea is settled, and before anything is drawn,** they start a card of their own with `python3 tools/newworld/dungeon_cards.py start <place> <kind>`. They fill in what they have, then commit it and push it. Somebody designing another dungeon at the same time then knows that the idea is taken. They read the cards again first, in case one has come in.
3. **While designing,** they look through the cards again for every puzzle, trap, ambush and boss as they come up with it. What somebody has used is the place to start from, if only to go the other way.
4. **Before the first review,** they fill in the whole card. It says in a line each how this dungeon differs from the three that are most like it. They run `python3 tools/newworld/dungeon_cards.py check <place>`. From then on the card is changed together with the design.

**These hold for a new dungeon against all the cards:**

- No mechanic is the main one twice, unless the second is a different size and does something new with it. A pair is never used twice.
- No boss fight of the same kind in two neighbouring places.
- No two major bosses whose rooms are used in the same way. If one has pillars that get knocked down, the next has something else.
- No two neighbours of the same kind, shape and light, nor any two of the same length.
- Lengths in each band and each region follow section 1.
- No habit. If the last three all open with an ambush at the door, or the short way out is always a lever and a gate, this one does it differently.
- No trick twice. A second foreman who locked his men in isn't a surprise.

**What counts as the same.** We're making fifty to a hundred dungeons, so ordinary parts come back in many of them: a key that the boss carries, a guard whose back is turned, a pillar to stand behind, a wire across a floor, a long climb. Nobody minds meeting those again. What can't come back is what the player has to find out. Ask whether somebody who has done the other dungeon would know what to do here as soon as they saw it. They would if they have to realise the same thing, or if a trap gives itself away by the same sign and is beaten in the same way. Then it's the same trick and one of the two changes, however different it looks. The main idea, the best moment, the way a boss is beaten and the way a dungeon ends are each used once, whatever they're made of.

*For instance:* two dungeons had a tall climb with an easy side that kills you, a sign of it lying at the foot, and a second side to climb instead. In one it was a plant in the wall, in the other a white crust that breaks. They look nothing alike, but whoever has done one has done both, so one of them changed. Both also had a boss who carries a key. That stayed.

**When two are the same, the one it means most to keeps it.** The other doesn't get a near copy. It gets something that comes out of its own idea, which is nearly always better than what it lost.

**Rewards.** The main prize is at the end. Put plenty of the other things worth having off the main path, with some along the way in a long dungeon: a weapon with a name, a spell, ore, a map to somewhere, a merchant who moves to town, a short way back. A thing that changes how you play is always good. So is a sword that's simply better than yours.

## 14. What has to be written, and how it's checked

**The owner reads one page,** however long the full design is. It says what the place is, what happens to you there, what's special about it, how you find out its story, how it ends and what you get. With it goes a map of every floor that can be looked round. Floors are numbered from the one you come in on and listed by their true height, the highest at the top; the map always shows which is above which and where each stair comes out. **If something big moves, such as a serpent, a cage or the water, the map shows it where it is at the numbered place that's open,** with a small picture of the building from the side, and the list moves any floor that goes up or down with it. **Every numbered place tells the reader what to do to get to the next number:** what to take, pull, open or kill, then which way to walk. Saying where you are and what you can see isn't enough. In a puzzle it waits with the answer. **Anything that looks impossible has its reason where the reader first meets it,** such as how daylight comes down through a bowl that's full of water. For each puzzle, the page says how it works and shows what it does to the room: the water before and after, the wall where it was and where it goes, which door is shut. In a stealth dungeon the guards walk their rounds on the map, with the times, the hiding places and what they can see. The maps are drawn by hand, in ink and wash, all of it works on a phone as well as on a computer, and every word keeps [the owner's writing rules](../../story/design/owner-bar.md) ("Writing").

Nothing is built until all of this is there, in the form the examples use.

1. **The seven answers** from section 13, with the dungeon's kind, danger band and length. With them go the research (section 1: what you looked at, the variants, where each came from, and what you dropped), the ideas that it was chosen from with what each reader said of them, the table of rooms, the table that compares it with the worked example of its kind, job by job (section 13), and, where anything runs, a table of its height at every point and in every setting, beside the section through the building. Put what the player sees of each puzzle in one place and the answers in another, so that a reader can try them without being told. Go through what they see line by line: would somebody standing there have noticed this, or have you told them that it matters? **The labels on the map and the names of the places count as well.** A label names what somebody standing there can see, never what happens there later, such as "The worm breaks through here".
2. **The plan,** drawn to scale, every level, with doors, heights, enemies, traps, levers, prizes, and everything somebody could get behind, under or on top of. In a room where cover matters, check on the plan what it really hides from where the boss stands and whether you can simply walk round it. If there's more than one level, draw a section through the whole building as well, with the height of each floor and how thick it is, and the line of the ground and the water outside. No daylight comes in below that line. Check that every room fits under the one above it and that each stair and shaft is as long as you say. It says which walls are meant to work one way, how high each is or how it leans, and where somebody comes out who climbs it anyway.
3. **The room script,** in the order a player meets it. For each room: its size and height; what you see from the door; who and what is there, what they're doing and, in a puzzle or major dungeon, each enemy's row (section 9); what happens and what sets it off; what there is to notice about each trap; what cover there is and what it's for, or why there's none; how a first-time player could die there, or why this room is a rest; what somebody who knows does; what you find. With distances and seconds wherever something moves. Then a short list of what shakes the camera, if anything does (section 1, "When the camera shakes").
4. **The short way out,** or the reason there isn't one.
5. **Every puzzle's idea,** as "The player has to realise that…", then its answer in no more than two sentences and one picture, followed by the two most likely wrong tries and what they show the player. Add what quietly draws their eye towards the clue and from where they see it, as well as how far climbing gets them.
6. **If a quest sends the player here,** the numbered place where each of its needs is met, marked on the page's own places (section 1, "When a quest sends the player there"). **Each boss and miniboss** as in section 9, with the table of attacks, their health, and how many openings that makes. For the boss of a major dungeon, also what in the room answers each attack, together with what's left of it in each stage.
7. **The branches, the order and the joins** (section 1): every branch with its five answers, the way from each numbered place to the next with its four answers, and each person and thing followed from where it's first seen to the end. **The story as a list of facts,** each with how and where the player learns it.
8. **What to build it from,** as the table described in "Can we build it?" just below.

### Can we build it?

Start from "Only what our game can do" in section 1, which says what a fight, a person and a room can do at all. A design we can't build is worth nothing, however good it is to read. So decide this while you design. Never leave it for the builder to find out.

**Write a table of everything the dungeon needs that isn't an ordinary room, door, chest, light or person standing still.** That covers each mechanic, moving part, odd surface, trap, creature, boss stage, special attack, found item and new model. For each one, say:

- **what the player sees and does,** in a line;
- **how it's done in the game,** step by step, naming the piece, record or script, then where Skyrim or a mod we have already does it;
- **how sure we are,** from the table below, with the file that says so;
- **what new things have to be made for it:** models, animations, scripts, sounds;
- **the plainer version** that keeps the idea if this one fails.

| How sure | What it means | What may rest on it |
|---|---|---|
| **We've done it** | We have seen it work in our own game | Anything |
| **Skyrim does it** | Skyrim or a mod we have does this very thing. We've read how | Anything, once we've tried it ourselves |
| **Made of known parts** | Every part is known, but nobody has put them together like this, or it needs a small script or a new model that moves | In most plain dungeons, none. In the others, one or two, each with its plainer version, but **never the main idea**. That has to come from one of the two rows above. Something that does several jobs, such as one light, counts once. In a large major dungeon each section may add one. Everything else uses its plainer version from the start |
| **Needs our own plugin** | The engine has to be taught something new | Only if several dungeons would use it and the owner agrees, as they have for moving floors and lifts. Otherwise use the plainer version |
| **Nobody knows how** | We looked but found no way | Nothing. Change the design |

**The main idea is something that Skyrim, its expansions or a mod we have already does.** Name the place where a player can go and see it: water that rises to numbered heights in Nchardak, for example, or lifts the player to the next floor in Sirenroot. It has to be the thing itself, not parts that might add up to it.

**A major dungeon has a little more room.** Its main idea may also be something that nobody has done whole, when all four of these are true. The list of things done whole is too short for major dungeons otherwise. A small puzzle dungeon keeps to the rule above.

- It's made of parts that Skyrim, its expansions or a mod we have already does, each with the place named. None of them is a guess.
- There are two or three such parts, and only the way they're joined is new.
- It has a plainer version, and the dungeon is still worth playing with that.
- The join is the first thing that's tried in the game, on a test piece, before anything else of the dungeon is built.

For either kind, what you build round it can be as new as you like: where it happens, what it's joined to, what the player has to realise. If everything else new in the dungeon fell back to its plainer version, it should still be worth playing. [What there is to choose from](../../newworld/proposals/issue-169/main-ideas-we-have.md) has been counted: eleven things done whole, two of them big enough for a major dungeon, with a longer list of parts.

Look it up before you say how sure you are. The places to look are [how things move](../research/skyrim/moving-things.md), [what plugins can add](../research/dungeon-design/engine-extensions.md), [what's in Skyrim and our mods](../research/dungeon-design/v2/skyrim-measured.md), the marks in [the mechanics](../research/dungeon-design/v2/mechanics.md), and [the blocks we've built](blocks.md). If they don't answer it, do the research. "It should be possible" isn't an answer.

**What usually goes wrong,** from those studies:

- **A floor that moves while the player stands on it.** The owner expects us to have moving floors and lifts in time, so **a design may use them.** We haven't got them yet: a boat, a raft, a sliding platform and a turning bridge all need a plugin of our own, while nobody has tried riding the floor that rises in Skyrim. So each one goes in the table with its plainer version. If the puzzle works just as well when the floor moves while the player watches from somewhere firm, do that, because it costs far less.
- **People and beasts walking on anything that moves.** We found no case of it. Where they can walk is fixed when the room is built, so anything that opens, shuts, floods or falls has to say what they do about it.
- **Water** in a room can be moved between fixed heights (Skyrim does it). A current that carries the player isn't known to work. Rivers, lakes and the sea never change height.
- **Real physics.** Never let a puzzle depend on where a loose thing comes to rest, what it weighs, how it balances or how liquid flows. Give it a few fixed states, showing it moving from one to the next.
- **A lever that works something in its own room.** Skyrim does it everywhere, but our own tools can't write it yet. Nearly every dungeon needs it, so it gets built and tried before any of them. Count on it and list it.
- **Light that has to come from one place.** If one lamp, sun or window is meant to light several rooms or floors, draw it in the section and draw the lines from it past every edge. Two designs have had one light that couldn't have reached the rooms it was needed in.
- **Shadows that the player has to read.** At most four lamps that throw shadows can be in view at once. We found nothing that shows whether a lamp's shadows follow when a script moves it, or whether a player sees their own shadow in first person. Until it's been tried, design it with lit and dark pieces of floor that are switched or slid by our own script. Let the same pieces decide who's in the light.
- **Beams of light** are switched on and off. They don't really bounce, nor can the game tell reliably how bright a spot is.
- **A new creature.** Don't make one, for a boss or for anything else. "Only what our game can do" in section 1 says what can be changed about those we have. **Any new kind of enemy has to work in every dungeon that uses it, without faults,** which is why all of them come from Skyrim and from mods.
- **A big thing moved by a script,** such as a wall on rails. The game moves big pieces between fixed places. Nobody has shown us what happens to somebody in its way, whether it stays solid as it moves, or whether it blocks sight and light while it does. So it moves slower than the player creeps, waits if anybody's in front of it, and is tried in a room of its own first.
- **Somebody on a chain.** We found no way to join a chain to a person who walks. Model it on the machine. Let walls and bars keep them where they belong.
- **A creature or boss doing something it has no animation for.** Choose from [the ones we've measured](../research/dungeon-design/v2/skyrim-measured.md), giving it only what its body can do. A change of stage is easiest when the next stage is a different body.
- **Water that has nowhere to go.** The whole province has one water level. Look up how high the place stands above it (the world's data has the height). Nothing lower than that can drain to a river or the sea, so say where it really goes. In the plan, give the water boxes of its own and check that no floor is in its way.
- **A creature that's meant to ignore the player.** Nobody has tried whether it goes back to fighting once it's hit. If a fight needs it to keep doing something else, that gets tried first.
- **Getting out of water.** The climbing mod doesn't start while somebody is swimming, so every pool that they can fall into has steps, a ramp or a shore.
- **Holding their breath and heavy armour.** Breath lasts about ten seconds before it starts to hurt, though Argonians don't need it. Nobody has measured how far a swimmer gets in that time, so don't write that a tunnel is too long for one breath until somebody has swum it. Say too what happens if it turns out not to be. One of our mods makes a full suit of heavy armour sink, so that whoever wears it walks along the bottom. A way through water has to work for them too: steps up from the bed, air that they can reach, or a line that says they have to take it off. [What a small place can promise](../research/skyrim/minor-place-promises.md) has both.
- **Creatures that hunt by sound.** The game does have hearing, but by the sum that we have for it, creeping isn't much quieter than walking. If a level rests on exact distances for each noise, that needs a script of our own. Nobody has tried one yet.
- **What a save or a long absence does.** Write down how each creature, machine and trap stands when somebody loads a save in that room. A place also puts itself back after some days away, when some things go back while others don't, so a dungeon with a machine in it is marked never to reset.
- **A frozen creature.** One of the ways to stop a creature moving also lets the player walk straight through it. If it's meant to block the way, say so, so that it gets tried first.
- **A creature too big for the room.** Look up how tall it is as well as how long, then check the lowest ceiling on its way. If the player has to get past it, check its width against the narrowest part of the room too.
- **Low gaps and short falls.** Nobody gets shorter by creeping, so nothing the player has to go through may be lower than 1.8 metres, the place where they climb out of water too. A fall starts to hurt at about 8.6 metres (section 10 has the figures), so a shorter one needs something at the bottom that does the harm. Both are in [our list of what a small place can promise](../research/skyrim/minor-place-promises.md).
- **A copied spell or trap that does more than you wanted.** Read everything the original does before you borrow it. Something that freezes a boss may also stop it being hurt.
- **Seeing outside from inside.** An indoor place can't show the country outside it. A window, a ledge or a roof walk shows a painted sky or a view that we make for it. Try an indoor place under open sky before a dungeon rests on it.
- **Anything that goes through a loading door.** Nobody can be seen, heard, talked to or shot through one. Two rooms that have to know about each other belong in the same indoor place.
- **Somebody sitting down** faces the way the chair does. A guard who has to look about does it on his feet.
- **Saving, loading and leaving halfway through.** Everything that moves has to come back the way it was left.
- **Too much at once:** how many people fight in one room, how many lights reach one spot, how much is in view across a big hall.

**Count everything that has to be made:** how many new models, moving models and scripts, and which other dungeons could use them. Designers have counted two or three times too low so far, so go through the room script line by line. Then bring it down, by using pieces we already have. We're making fifty to a hundred of these. Most plain dungeons, stealth dungeons and Dark Souls levels should need nothing that hasn't been done before. A small puzzle dungeon or a major one can usually afford one new thing, as long as the main idea works without it. When there are two equally good ideas, take the one we already know how to build.

**This is no reason to be timid.** A few fixed states and one good moving part can make a wonderful puzzle. Nearly all of the 53 mechanics in our catalogue need no change to the engine.

**Then, in this order:**

1. **The plan checker,** `tools/newworld/dungeon_plan.py`. It plays the dungeon in every possible order. It fails if the end can't be reached, if anybody can be stuck, if somebody too weak for a fight can't get back out (name the boss and everybody else who has to be beaten under `fights`, and any room that locks for its fight under `locked`), or if a step of a puzzle can be left out. Give it every room's place, floor and ceiling as well (`boxes`), so that it fails if two of them run into each other or have less than half a metre between them, or if there's more than one level and you haven't given it any. Give it every piece of water with the heights that it can stand at and its ways out (`waters`), and every creature with the attacks that you've given it, by their names on its record (`creatures`). It fails for water that somebody can't get out of or can't stand up at the edge of, for an attack that the creature hasn't got and for a body that doesn't fit where it `hides`. Give it every puzzle with the light its clue is in, what fails first, what stops somebody who walks at everything and presses it, and the room or act where its question is first met (`puzzles`), and every lock (`locks`). Say for each puzzle what it needs that lives or walks (`alive`, which has to be empty) and what the best try at getting round it was (`broken`). It fails for a puzzle that can be left out or answered by somebody who's never met its question, one that needs anything alive, a clue in the dark and a plain lock that lets somebody round a puzzle. **Write every spell or trick that gets somebody where they weren't meant to be as a link of the kind `"break"`** (section 1, "Trying to break the order"). It plays the dungeon with them open and fails if somebody can be stuck or can leave a puzzle out. It also lists the rooms that the quickest way to the end never enters. **A door that opens from one side only is one-way until somebody has opened it.** After that it's open from both sides, for good. So write a bolt, a bar or a ladder let down as a thing with two states. Then see whether the puzzles still have to be done once it's open. Only a fall is one-way for ever. **The plan's "no" needs a reason as much as its "yes".** Wherever it refuses a crossing that looks possible, write down what the player would see stopping them. The checker believes what it's told, so a way round the hardest puzzle that you left out will never be found by it. **It doesn't know how long anything takes, either.** For every machine that moves, sprint from each spot where somebody could be standing when they start it to see whether they're across before it gets there. **Then decide whether you want that.** Running through when there's a gap can be exactly the fun of a trap, as it is under the blades in Sen's Fortress. But if a puzzle is meant to be solved, running mustn't solve it, so make sure that it can't. In both cases write down that you meant it. **Write every fall and every push off an edge as a way down,** and look at that list: a fall may cost the player something, but it mustn't be a short cut past half the dungeon. The same goes for a front door. In a stealth dungeon, prove that somebody who sneaks can't take the fighter's short way in. Then it plays it again for somebody who climbs what was built to be too high, failing if they can be stuck (section 10). It draws the plan as well. **If a puzzle depends on distance, sight, light or time, prove that first,** on the squares of the plan with a small program of its own. Then write the plan checker's links from the result. The plan checker believes what it's told, so write each link from what the machinery does, never from the answer you had in mind. Say too what happens if each creature dies. Put anything hidden, asleep or set in the plan as well, so that you can ask whether it was set off before anybody was there to see it.
2. **The surprises.** For each one, write what sets it off, where the creature is then, and where the player has to be standing. Check on the plan that all three can be true at once. If light, sight or sound passes between floors, work it out with the heights in, never one floor at a time.
3. **The times.** Every timed move is worked out from the plan at the speed of whatever the player is doing at that moment: creeping is 0.67 metres a second, a walk 1.1, a run 5.3, a sprint 7.1, and going up a wall about 1.5. Nobody has measured swimming yet, so leave plenty of time for it. The safe time is worked out from the way, never the other way about. If it's changed, or the way is, work it out again. How much there is to spare is in section 7 for a guard's round and section 10 for a climb.
4. **The review** in section 15, until the design passes. Nothing below happens before that.
5. **Built and walked in the game** by an agent. They pull every lever, spring every trap, and run every timed stretch. Agents don't fight by hand, so they pass fights by console and check instead that everyone stands, wakes, reaches and attacks as designed.
6. **The numbers are kept in one place for each dungeon:** damage, health, how many, how long the pause is. Changing one is changing a number.
7. **The owner plays the first of each kind,** and the first of each kind of boss. How a fight feels is theirs to judge. What they say changes the numbers and this guide.

**To be tried in the game first,** because many designs rest on them: a lever tied to the gate it moves by our own place builder; a stone or a wall that moves on a track, a step at a time, with the player creeping behind it, somebody walking in front of it, a lamp shining on it and a save made halfway; water that rises in a room with people in it; a floor that gives way; a pillar that breaks in the middle of a fight, with people and beasts still finding their way round what's left; a big lizard lying down, getting up and walking to a place; someone rising out of water; a boss who changes at half health; and Shed Skin, if the powers are wanted. For stealth dungeons: how far off guards notice you, how long they search, whether they keep to their timetable after a save, and a floor that makes a noise.

## 15. The loop: review it, and go round again

**Nobody gets a dungeon right the first time.** Each one is reviewed and reworked before anything is built. The review asks whether the design is good, whether it keeps the rules and whether we can build it. It doesn't settle whether it's fun, because that's for the owner to say. A dungeon leaves the loop when it passes, never because it has been round enough times.

### How it goes

1. **Research, the idea, then the design.** The designer reads the place's record, reads the cards of all the other dungeons (section 13) and does the research (section 1, "Research what you're using"). Then the idea is chosen. **For a small puzzle dungeon or a major one** that's the five steps in section 1, "The main idea of a puzzle dungeon": at least five ideas, research into how games like ours do each, a refined version of those that are left, and three fresh agents who choose between them by the owner's own tests. **For the other kinds,** the designer writes two or three ideas and one fresh agent reads only those. They put them in order and answer three questions about each. Could it plausibly be in a game by Bethesda or FromSoftware set here, in style, structure and quality? Can our game do it? Does it agree with the lore? This is the one place where a reviewer is asked for a plain opinion. A no to any of the three throws the idea out. Only then does the designer write everything in section 14, with a card of its own. The plan checker and the times must be clean before anybody else is asked to read it. **The page, the map and the 3D rooms aren't started yet.**
2. **A fresh agent asks whether we can build it, from the paper alone.** It reads the design and the plan file, before any page, map or 3D room is made, and takes "Can we build it?" row by row as step 4 does. Two lists come first, because they've sunk whole designs. What does each attack, trick and moving thing rest on, by the name of its record or script? Where could somebody be standing, swimming or hanging when each thing moves, and how do they get out? The designer mends it on paper until every row is a yes, a yes after a trial, or a plainer version that's still worth playing. Only then are the page, the map and the 3D rooms made.
3. **A fresh agent reviews it.** It hasn't seen the dungeon before and isn't told what the designer was thinking. It gets the design, this guide, [the owner's words](../research/dungeon-design/v2/owner-brief.md), the place's record and the other dungeons' cards. It answers four things:
   - **Is it true to our world?** Anything that breaks the lore fails the design, the main idea and what things are called included. It opens our own pages on every creature, people, god and custom that the design rests on (section 1, "Know what's true before you use it"), rather than trusting what the design quotes. Then it goes through the page noun by noun.
   - **Is any rule broken?** It goes through the guide's rules and the owner's words one at a time, for this kind of dungeon, quoting the line of the design that breaks each.
   - **Does it do what this kind of dungeon is for?** A stealth dungeon that's really a row of switches fails, however clever the switches are.
   - **Is it good?** It gives a mark out of 10 for each thing in the table below, as far as a design on the page can show it, with the reason and what would make it a 10. **A mark comes off only for something that this guide or the owner asks for and the design doesn't do.** The reviewer quotes that line. What they'd have liked better, or would have done themselves, never costs a mark and isn't a fault.
4. **A second fresh agent reads it only for whether we can build it.** It takes the table from section 14, "Can we build it?", then tries to prove each row wrong. It opens the files that the row names and looks in the room script for things the designer left out of the table. It also reads every event, attack, trick and answer in the design and the room script against the three questions in "Only what our game can do" (section 1), above all each line that says what the player, a person or a creature does. It takes every verb to the tables there. It checks that every living thing, the bosses included, is from Skyrim or a mod, with its row. **It empties the building in its head** and goes through every puzzle again, because none may need anything that lives or walks (section 9). Anything that nothing makes happen is a fault, however small it is. For each row it says yes, yes after a trial, only in the plainer version, or no.
5. **A third fresh agent walks through it, one place at a time, as the owner does.** It opens the one page and its map and goes from the first numbered place to the last. It reads the words and looks at the pictures of the map, but it isn't given the full design until it has finished. It looks for things that don't make sense and for broken rules, never judging taste. **When it has finished it goes round once more, trying to break the order** with everything a player could have (section 1, "Trying to break the order"). The owner found faults this way within minutes that every earlier review had missed, because those had read the design as a document. The skill [dungeon-walkthrough](../../.claude/skills/dungeon-walkthrough/SKILL.md) says how it's done.
6. **The designer reworks it.** Every fault is either put right or answered with a reason. The reviewer may be wrong, so a reason that points to the guide or the owner's words is a good answer. New research is often the right cure, above all when the fault is "dull", "seen before" or "all the same".
7. **Other fresh agents review it.** The first reads the design cold and marks it first. Only then is it shown the last round's faults, to check that they've gone. If anything that has to be built has changed, that's read again too. The walk through the map is done again after every round of changes, because a mended fault often breaks something next to it.

**It passes** when every row in the table below is a 10 and everything it needs can be built. A 10 means that the reviewer went through what this guide and the owner ask for in that row and found nothing missing. It doesn't mean that nobody could imagine anything better. So no rule is broken, the walk through the map finds nothing that doesn't make sense, and the small faults are mended as well as the serious ones. **A row may stay under a 10 only when nothing can be done about it on paper,** such as a thing that has to be tried in the game first. The design then says which row, which line isn't met yet and why. Whether it can be built is a yes or a no, so a high mark for anything else doesn't make up for a no. A dungeon may pass with something still to be tried in the game, as long as its plainer version is designed as well and would be nearly as good. That trial then comes before anything else is built. After a round that only mended small faults, the next readers read what was changed and what it touches, rather than the whole dungeon again.

**A design is finished only when its page opens from the Atlas.** The owner looks there for every dungeon that has been designed. The page opens from the dungeon's own place and from the list of designed dungeons, with its maps, its steps, its answers hidden until they're asked for, its pictures and its 3D rooms. So when a dungeon passes, whoever ran the last round does three things:

1. They set `state` to `reviewed` in its card. Once it has been built in the game, that becomes `built`. The page says which.
2. They make sure that the card's `page` names the page's files: `map`, `words`, and `rooms` if there are any (`tools/newworld/design_pages/dungeon_pages.py`). A new dungeon's files go in `newworld/sources/dungeons/<place id>/`.
3. They open it from the Atlas as the skill [owner-pages](../../.claude/skills/owner-pages/SKILL.md) says, then commit it. The Atlas is then owed, and the lead publishes it.

`python3 tools/newworld/dungeon_cards.py check` fails for a design that has passed and has no page to open. Any later change to the page makes the Atlas owed again.

### When a quest goes into it

**The quest and its dungeon are read together, in one round.** A quest dungeon can be excellent and still leave the player not knowing why they came. So the readers above and the quest's own readers all take the same version of both:

1. **The story outline comes first,** with the list of needs. Then the dungeon's idea and its plan. The quest's record and the dungeon's page are written together after that, each changing the other.
2. **The joint round.** The four readings above are done: the review, whether we can build it, the walk through the map and, where there are puzzles in 3D, those as well. In the same round [a fresh reader reviews the quest](../../.claude/skills/quest-review/SKILL.md) with the page beside it, and [a fresh player plays the whole quest on paper](../../.claude/skills/quest-playtest/SKILL.md), going through the dungeon's numbered places in order. They see what the page says is there, without the answers, and they only find a side room if they look for it. They say what they make of each place, then they're told how it goes and let through. It tests what they understood. It never tests whether they could solve it, win or find the way, because the other readings do that.
3. **Nothing is changed until every reading is in.** Then each fault goes to whichever side is cheaper to change, the quest or the dungeon, as long as the main quest isn't harmed.
4. **Neither is finished until one round passes both.** A change to either that touches a need, or what a numbered place shows, sends both round again for that part.
5. **The words people say are written last.** They may not change anything that has passed.

### What the design is marked on

| | What a 10 means |
|---|---|
| **The idea** | It can be said in one sentence, it makes sense, it could be in a game by Bethesda or FromSoftware set here (section 1), and it belongs to Argonia and to this place. What our lore says about the creature, people or thing that it rests on is quoted, and agrees with it. In a small puzzle dungeon or a major one it passes the table in "The main idea of a puzzle dungeon" (section 1), with the research and the three readers' choice written down |
| **Pull** | You always want to see what's next, so you go looking without being told to |
| **The areas** | They differ in shape, height, light and how you move. You could draw the place from memory |
| **The challenge** | The thing this kind of dungeon is about, below, is hard and it keeps changing |
| **Enemies and bosses** | Every living thing comes from Skyrim or a mod, bosses too, with its row filled in (section 1). Every puzzle works with the building empty (section 9). The fights are good and they differ. You can work out what each asks of you, while the rooms suit them. In a puzzle or major dungeon, each is chosen and placed for what its room has the player doing, and makes that harder in an interesting way. Together with the puzzles, the traps and the layout they make one thing, as deadly as the band asks |
| **Traps and surprises** | They catch you, they differ, and afterwards you can see what you missed |
| **Making sense** | When you die, get stuck or get past something, you can say why. Nothing contradicts itself. Somebody who climbs, jumps, floats or does things in the wrong order skips no puzzle and can always finish |
| **Pace and length** | No stretch drags, it changes when it should, and its rooms and puzzles are within the numbers for its band and its place in the quest line, or the card says why not (section 1, "How long") |
| **The story and the people** | Everybody has a race and is a man or a woman, chosen from who would be here and said on the page. Everything they have, eat, play and do is something this world has. There's as much story as this place wants. It works. If you wanted to know what happened here, you could find out |
| **The reward and the end** | The last part was worth getting to, as was the prize. It ends cleanly. The way out is short unless there's a good reason |
| **Being remembered** | You'd tell a friend about it. It isn't like any other dungeon we have, by their cards and by what section 13 counts as the same |

What "the challenge" is, for each kind:

- **Plain:** the fights, the traps and finding your way about.
- **Small puzzle:** the puzzles, enough of them (section 4, "How many puzzles"). Each idea is simple and hard to spot, your first good plan failed, and the answer was better than you expected. A complicated puzzle gets no more than a 5, however clever it is.
- **Dark Souls:** learning the level by dying in it, then getting through a stretch that used to kill you.
- **Major:** the whole building as a puzzle, enough puzzles in every section, the found item, and a boss in stages.
- **Stealth:** reading where everybody is and when to move, over many rooms, with new things that change it.

### What a review can't tell you

Whether it's fun, how a fight feels in the hand, how fast it is, how often a player dies, whether a jump or a climb works, how it looks, and how it runs. **Nobody marks a dungeon down for those here. Nobody tests how often a player dies.** They're settled in the game, by the agent who walks it and by the owner.

### Keeping the loop honest

- **Always a fresh agent,** for every review. Somebody who has seen it before knows too much.
- **A mark needs evidence.** "9, very atmospheric" is worth nothing. A 10 names the line, the room or the turn that earned it. Anything less quotes what the guide or the owner asks for and says where the design doesn't do it.
- **Never ask for a pass.** The reader is asked what's wrong but isn't told what the last one gave.
- **Never go easy on the player.** No reviewer asks for a way to make a fight or a trap easier, and no designer offers one. If a reviewer asks what happens to somebody who's too weak, the answer is that they die and load their save, or get out and come back when they're stronger.
- **Don't smooth it down.** A complaint that it's hard, that it killed them without a warning or that they were lost isn't a fault by itself. This guide wants those. It's a fault if they couldn't say why, or didn't want to try again.
- **When the same mark stays low for two rounds, stop polishing.** The idea underneath is probably wrong. Do new research, then change the part itself.
- **Research whenever you need it.** Any step can stop for it.
- **Write down each round** at the end of the design: who read it, the marks, the faults, what was changed, and what was left and why.
- **A fault that isn't only this dungeon's goes into the guide.** If two designers make the same mistake, the guide let them. The same goes for everything the owner says about a dungeon.

When a dungeon has passed it's built, walked in the game and played, as section 14 says.
