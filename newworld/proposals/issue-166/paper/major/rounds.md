# Bled Root: the rounds

## Loop 1, round 1: Can we build it? (the second reader, 2026-12-30)

**Not as it's drawn. Yes, once eight things are changed, and none of them touches the idea.** The heart of it, a floor of sap at four fixed heights that never moves with anybody on it, is sound, and Skyrim does nearly the same with water. Two faults are on the only way through: an arch that nobody can crouch under, and a chain that ends out of reach. A third takes away most of what the horn and the bungs are for: the spell that the "stuck to the ground" is copied from is reported to stop its target being hurt. No plugin of our own is needed.

**What I read, and what I couldn't.** I read the design whole, section 14 of the guide, *moving things* and *what plugins can add* whole. I read the parts of *what's in Skyrim*, *the mechanics* and *the blocks* that bear on this design, and not every line of those three. I also opened [low gaps, falls and climbing](../../../../../docs/research/skyrim/minor-place-promises.md), [puzzle mechanics](../../../../../docs/research/dungeon-design/puzzle-mechanics.md), [bosses](../../../../../docs/research/dungeon-design/v2/bosses.md) and [the plan for the next big session](../../../../../docs/phases/next-big-session.md). The game's own files and scripts aren't on this machine. UESP refused my read, so what I took from UESP, the Creation Kit's pages and the forums came to me as search summaries. Those are marked "summary", and they're leads to be tried, not facts. Line numbers with no file name are lines of `design.md`.

### What has to change

1. **The arch out of the pit, room 3. No.** It's "as high as your waist" (359), you go "out crouched" (305), and it's the only way on. The player's body doesn't get shorter when they crouch, and we hold no mod that changes it. Our own rule is that every opening is at least 1.8 metres high (`minor-place-promises.md`, 38 to 42). *Cure:* make the arch two metres high. The pit is four deep, so a sheet on the bottom can still be shown lying across the way, if the way on starts with a drop or a sill below the sheet.
2. **The third chain ends in the middle of the well. No, as written.** The chain with no rag has been cut, and its end is on the pillar (369). It's pulled there once (375). After that the design needs it pulled from the landing: to send the sheet down molten (464), for the two floors (474), and for the secret (500). When the sheet is molten nobody can stand at the pillar. `plan.py` simply lets it work from the landing after the first pull, and nothing in the design says how. *Cure:* the first pull frees it, and the whole chain swings back to the landing. That's one chain switched off and another switched on. The player has to see it happen.
3. **Holding somebody by the feet, as a copy of Ash Shell. No, by that road.** UESP says that whoever is in the ash "cannot attack or be attacked in any way" until it wears off (summary of [Skyrim:Ash Shell](https://en.uesp.net/wiki/Skyrim:Ash_Shell)), and a mod exists to let them be hurt. So the horn, the three bungs, the First Tap and the Old Drinker's opening would all give no blows at all, and those are about half of stage two (600). The design did say that this had to be looked at (751). *Cure:* use the plainer version from the start. It's a slow so strong that they can't take a step, with a shell of sap round the feet as decoration. They can still turn and swing, which is right for somebody stuck by the shins. It still needs a trial, on a person and on the giant.
4. **The secret boat can't hang where it's drawn. No, as drawn.** The ledge ends ten metres from the middle of the well, measured on the plan. The wall leans in from 11 metres at a ring to under 8 at the neck five metres above it (77). A straight line 8.5 metres long, dropped from that ledge, goes through solid wood at about 17 metres and again at about 11. The boat at 9.5 would be inside the wall. The ninth cup's mouth is also about four metres along from the ledge, not "a stride away" (500). *Cure:* a beam that sticks out four metres from the ledge, with the ring at its end, and the cup's mouth moved round to be under it. The vine from the landing has the same trouble, and the same beam cures it.
5. **The boat that has been moved can't be trusted to hold anybody. Only in the plainer version.** Forum posts and the talk page of `TranslateTo` report that a plain still object moved by a script leaves its solid part behind, unless its model is made as a movable one with the right settings (summary of [this thread](https://forums.nexusmods.com/topic/12221238-le-moving-objects-collisions-translateto-other-methods) and [this page](https://ck.uesp.net/wiki/Talk:TranslateTo_-_ObjectReference)). The design's own plainer version has no such risk: a second boat, already hanging, is switched on as the orange passes. Take that one and drop trial 5.
6. **The Old Drinker can be lost with the great key in it.** It's 4.8 metres long, in a strip three metres wide, beside a trough it can't walk in. It has a lunge, and it leaves by a stair. Nothing says what happens if a lunge, a blow or a corner puts it into the trough, alive or dead. If it's under the sap, the key is too, and the dungeon can't be finished. *Cure:* give the trough a solid floor only a hand below the surface, which its body lies on, and have its death put the key on the south strip whatever becomes of the body.
7. **The pillar can be climbed.** It's upright, it's 28 metres high, and it isn't in the table of closed walls (288 to 295) or in the checker's links. Lethal country's climbers get further than that. From the sheet at the first ring somebody can climb 14 metres to the caught chain. In the last fight they can go up out of the giant's reach, and in stage three the roof is open above them, so "there's nowhere else" (617) isn't true. *Cure:* the climbing mod refuses anything whose solid part is marked as animated or see-through (`puzzle-mechanics.md`, 116). Mark the pillar and the glazed walls that way when they're made. It costs nothing, and it's surer than the lean, which at three metres in over five up is 31 degrees and only just more than a third of a right angle.
8. **Six metres of fall does no harm.** Room 6 says 80 (393, 651). The game's own fall damage begins above 8.6 metres (`minor-place-promises.md`, 74). *Cure:* a box at the bottom that takes 80, or a pit ten metres deep.

### The well and the sap

| What | Verdict | Why |
|---|---|---|
| The orange sheet moves between four heights while the player watches from the landing | **Yes after a trial** | Nchardak and Sirenroot move water this way (`moving-things.md`, 161 to 164; `skyrim-measured.md`, the table of set-ups by script). Nobody is on it. The disc is 21 metres across on the plan and the necks are under 16, so its edge passes through the wood. Nobody sees that as long as the walls behind are solid. It also pokes about a metre into the high doorway as it passes 15 metres, so that door has to be set further back |
| Water under it, in a round well | **Yes after a trial** | The game's sheet of water that moves is a square 14.6 metres across. Ours would be round and 22, and our own round sheets have never been moved (`moving-things.md`, 172 to 174). It isn't in the bill. Moved water has been reported to disagree with where you swim (167), which matters little here because nobody gets into it |
| **What it looks like:** a clear sheet over water, over a clear floor, with a face under that, seen through a pane | **Yes after a trial**, and it's the one I'd worry about most | Forum posts on these games say that water, or the nearest see-through thing, can hide the see-through things behind it (summary, [one of them](https://forums.nexusmods.com/topic/941369-new-vegas-textures-turn-transparent-into-the-water), about New Vegas). The whole well is see-through things behind one another, and its best moment is looking down through them. It isn't among the design's trials. *Plainer:* water that's black and solid to the eye, and never more than one clear thing in front of another |
| It clouds and turns orange "from the wall inward" over three seconds, and sets the same way (75) | **Only in the plainer version** | That's a surface that changes by itself, so it's an animated model. None of our tools writes one yet (`moving-things.md`, 53 to 55). A plain fade over the whole disc, or three rings of it switched one after another, keeps the idea |
| The orange light that travels with it | **Only in the plainer version** | Not in the table. Lights are switched on and off, so have a set at each ring. Keep to the few that can reach one spot |
| It becomes a floor, and stops being one | **Yes after a trial** | Switching one thing for another is ordinary. The floor must be solid before anybody can reach it |
| It kills, at rest and while it moves | **Yes after a trial** | Dawnguard's lava box does this harm (`skyrim-measured.md`, 324). What isn't sure is a box switched on round somebody who's already in it: the Creation Kit's page only says that the "entered" message "may" be sent again (summary). So the script should ask where the player is each half second, at rest too |
| The three chains and the sheet as the plan has them, state by state | **Yes** | They're only numbers |
| Saving while it moves | **Yes after a trial** | Nchardak's script stops when you leave and puts the water in its place when you come back (`moving-things.md`, 163 to 165). The plainer version, that a chain "can't be saved during", is possible with a call that switches saving off, but if that ever stuck, the player couldn't save again. I'd leave it out |
| Coming back after some weeks | **Has to be decided** | A place resets after 10 days, or 30 once cleared. Creatures, doors, locks and what a script remembers go back to the start. Things that have been switched on or off don't (`puzzle-mechanics.md`, 88 and 100). So the well would think it's at the beginning with its old floor still up. Mark the dungeon as one that never resets, and keep the numbers in a quest |
| The pit and the trough | **Yes after a trial**, with the first | Same parts. For the arch, see change 1 |
| The windows on the landings | **Yes** | Ordinary holes into the same room |
| Sun through the tap holes | **Yes**, with a choice | It's an inside, so it's noon in there at midnight unless a small script reads the hour (`mechanics.md`, number 28). Not mentioned |

**People walking where things have changed.** The design is right that nobody needs to walk on the sheet. Leeches that chase the player from the loft will stop at the ledge, and can be shot from the sheet in safety. That's harmless, but it isn't written down. We have no companions in our game (ruling `B-no-companions`), so everything about a follower can go. Summoned creatures stay.

### Creatures

| What | Verdict | Why |
|---|---|---|
| Leeches of 2.7 and 4.8 metres, with a draining bite, a slash either way and a staggering lunge | **Yes** | All four sizes and those attacks are measured (`skyrim-measured.md`, 1260, 1332, 1458). Their reach of 1.1 metres is short for the big one, so set it |
| Shells that crack | **Yes after a trial** | Skyrim does it with creatures in ice (`skyrim-measured.md`, 496 and 726 to 733). Ours needs still poses made from the leech, in each size used |
| A leech in a box six metres square, that comes to the doorway | **Yes after a trial** | Not measured anywhere: how such a long body turns and gets through a door two metres wide |
| The Old Drinker going round the trough, and up the stair after an archer | **Yes after a trial** | Same reason, and worse: 4.8 metres of leech at a corner three or four wide. *Plainer:* it stays on its strip, and the stair's door is shut while it lives. See change 6 |
| Voriplasm that fire hurts twice as much | **Yes, but not as it comes** | Every voriplasm we hold carries the flame atronach's abilities (`skyrim-measured-beasts.jsonl`), which points the other way. Those have to come off our copy. The large one is 3.3 by 4.7 metres, in a hollow and a pit six across, so use a smaller one (there's one of 1.7 by 2.3) |
| Voriplasm falling off a roof | **Only in the plainer version**, unless it's tried | Spiders drop from ceilings with a movement of their own, from a waiting place made for it (`skyrim-measured.md`, 875 and 889). This has none |
| The rootworm that "lowers its blind head" over you, clear as glass, with a light beating in it (415, 634) | **Only in the plainer version** | It has the chaurus's movements, and none in the list is a bow or a swallow (`skyrim-measured-beasts.jsonl`). There's a feeding one, which might lower the head and could be looked at. The bill says "new: nothing", and that's wrong: a clear skin and a beating light are both new. It can stand there, and the screen goes dark when you touch it |
| Zealots who won't follow you inside | **Yes after a trial** | Not in the table. I found no source for how to stop somebody in a fight from coming through a door after you. *Plainer:* let them come |

### Counts-the-Cups

| What | Verdict | Why |
|---|---|---|
| Knife in one hand, horn in the other | **Yes after a trial** | The design calls the horn a spell in the left hand and also "a staff's model in that hand" (770). It can't be both. A spell leaves the hand empty, and a staff can't be "taken from them" as a spell is. A forum thread has a fighter with blade and spell who never cast at all until their style of fighting was changed (summary) |
| Turning away, going behind a post and drinking (542) | **Only in the plainer version** | Nobody has shown a person choosing a post to drink behind. They'd drink where they stand, and the three-blow opening goes. Script a kneel instead, if the opening is wanted |
| You're slowed and "can't roll" (539) | **Yes after a trial** | The slow is ordinary. The roll belongs to a mod of ours, and nothing says how the horn would stop it |
| The pot goes over, and the floor burns for ten seconds | **Yes** | A thing that's struck, and a patch of harm |
| A hand put flat on the floor at the end | **Only in the plainer version** | People can kneel. After a death the body simply falls |

### Listens-Below

| What | Verdict | Why |
|---|---|---|
| The body and its blows | **Yes** | Every attack named is in the measured list (`skyrim-measured.md`, 1229 and 1311). Take off the vampire's drain, the weakness to fire and the rest of what that race carries, or the giant suffers from its own floor. Give it a fixed level |
| The reach of 3.5 metres | **Yes after a trial** | Precision decides what a blow touches, by where the arm really goes, so the figure in the record only says when it starts to swing (`next-big-session.md`, section 2) |
| Three actors, one after another | **Yes after a trial** | Nothing of the kind has been seen working in our game (`next-big-session.md`, section 3). One great blow can go straight past "the last tenth", so the giant also has to be unable to die in the first two stages, and the script must take "down" as well as "a tenth" |
| Down on their hands, and the howl | **Yes** | The werewolf's body has going down hurt, a howl and staggers among its movements (`skyrim-measured-beasts.jsonl`, the row for that behaviour) |
| Side of the head against the pillar at the start and the end, "shake their head", bending to the sap (577, 583, 596, 615) | **No** | There's no such movement, and the design's own table says "new movements: none" and that they fall as the body falls (785). Have them stand with their back to you at the start, and fall by the pillar if that's where they are. A stagger does for the shake |
| The spit | **Yes after a trial** | Made of known parts. *Plainer:* let the howl hurt those near. The table's "8 metres" for that has no source |
| The sap leaping up for six metres | **Yes after a trial** | A burst set off with the howl. It needs a splash made, which isn't in the bill |
| The hard floor turning into a molten one, with nothing moving | **Yes after a trial** | It's the best piece of building in the design. The same doubt as above about boxes switched on round somebody |
| Going from rib to rib | **Yes after a trial** | Measured edge to edge on the plan, the gaps are 3 to 3.2 metres on four sides and 11 across the north. I found no figure of ours for how far a player jumps |
| Kettles that break when the giant runs into them | **Yes after a trial** | The way it's done is sensible, because the giant never has to find a way round. It's number 4 in the next session's work |
| Slabs that stop a swipe and are gone (608) | **Yes after a trial**, and the design contradicts itself | "One rule" says that things break only when walked or run into (573). A swipe isn't that. Whether a slab stops an arm at all isn't known. *Plainer:* cover for the spit only |
| The roof coming in | **Yes after a trial** | It's switched while nobody can be hurt. Four things fall to four fixed spots |
| Saving in each stage, and in each change | **Yes after a trial** | The hardest saving in the dungeon: which actor, how much health, the floor, three kettles, three bungs, four slabs, the Tap and what's left of a timer |

### The horn, the traps and the rest

| What | Verdict | Why |
|---|---|---|
| The horn as a staff that waits six seconds | **Yes after a trial** | Known parts |
| Six targets struck by that spell and nothing else | **Yes after a trial** | Resonators answer to any blow, arrow or spell (`skyrim-measured.md`, 480). Telling one spell from the rest is new work for us (`puzzle-mechanics.md`, point 6 of its section 3). *Plainer:* use the thing with the horn in your hand, which is certain |
| Log on a cord; beam over the key | **Yes** | Skyrim's mace on a chain and its tripwires (326) |
| Two logs, two seconds apart, every five seconds | **Yes after a trial** | How long the blade's swing takes isn't measured anywhere, and keeping two in step after a load is "to be tried" (`mechanics.md`, 304). The whole crossing rests on a second to spare |
| The drum | **Only in the plainer version**, until we've made one thing that turns | No turning piece of ours has been made (`moving-things.md`, 53 to 55, trial T1) |
| The shutter that falls in one second | **Yes after a trial** | The gate is Skyrim's. How fast it falls isn't measured |
| The jet, the spout, the bursting pipes | **Yes** | Dawnguard's steam box (343). That one does very little harm, so the figure has to be ours |
| The slide, the vine, the bunk hole, the basin, the false floor | **Yes** | A dark screen, or one thing switched for another. For the fall, see change 8 |
| The gate, the doors that refuse, the windows, the keys | **Yes** | Ordinary |

**Our own tools can't do the simplest part yet.** Nearly everything here is a chain that changes something in the same room. Our quest form refuses exactly that (`tools/questform/rules.py`, 1084), and *moving things* says that our place builder writes no link from a lever to what it works (lines 73 to 77). The design's bill doesn't mention it. It's one job, every dungeon with a lever needs it, and it comes before all the trials below.

### How many fight, and how much is in view

Six fight outdoors, three at the bottom of the well, three in the hall if both young ones come, and one boss. All of that is ordinary. The well is one large room with one pillar, and the road can't be seen from it. It's light work, apart from the layers of see-through things. The cup store has thousands of cups, so they have to be made as whole stacks, as the bill says.

### The bill, counted again

| | The design says | I count |
|---|---|---|
| Models for the place itself | About 20 | About 20 |
| Models that are switched or moved | 12 | About 25, because the design's own tables also ask for a round sheet of water, a freed chain, leech poses in at least two sizes, cracked shells, the giant's still pose, a cracked floor, a cord, a pot, broken pieces of kettle, slab and skin, splashes, and a clear rootworm |
| Models that move by themselves | 1 | 1 for the drum, and 1 more if the sap really clouds from the wall inward. None in the plainer version |
| Movements for creatures | None | None, once the poses above are dropped |
| Scripts | 5 | About 10. The other five are the doors that ask the well's numbers, the fall and the timed harm, Counts-the-Cups' pot, the Old Drinker's key and young, and the ways that darken the screen |
| Things to hold | 3 | 3 |
| Creatures | None new | None new, but about eight records of our own: two leeches, a voriplasm, a worm, a person, and the giant three times |
| Plugins | None | None |
| Work on our own tools | Not mentioned | The lever and what it works |

**What another dungeon could use:** the lever and its links (nearly all of them), the well (any hall whose water or floor changes height), cover that breaks, the change from one stage to the next, being held by the feet, the targets, and creatures that break out of something. The clear disc, the giant's three stages and the boat are for this place only. The guide allows one or two things "made of known parts" in a dungeon. The design marks about nine that way. Taking the plainer version of the boat, the drum, the horn's targets, the falling voriplasm and the slabs leaves four: the well, holding somebody, the breaking kettles and the boss's stages.

### To be tried first, in this order

1. A lever tied to something in the same room by our own builder. Nothing here can be tried without it.
2. One disc and one round sheet of water at four heights. **Look at it as well as moving it:** from above, from below, through a pane, with the water clear and with it black. Save in the middle. *If it looks wrong, use black water and one clear thing at a time.*
3. A floor of harm switched on and off under somebody who's standing on it, with a jump from rib to rib.
4. Holding a person and the giant by a slow, and hurting them while they're held.
5. The change from one stage to the next, with an enormous blow, and with a save in the middle.
6. The giant running through a kettle, and its swipe at a slab.
7. The Old Drinker, alive, going round a trough three metres from the wall, and up a stair.
8. A leech switched on in a cracked shell, and the two logs still in step after a load.

**Can it be built? No as it stands, and yes when the eight changes are made.** Trial 2 decides whether it will be as beautiful as it's meant to be, and trial 4 decides what the horn is worth. Each of them has a plainer version that would still be a good dungeon.

## Loop 1, round 1: is the design good? (a fresh reader, 2026-12-30)

**It doesn't pass.** The idea is excellent, the people are the best thing in it, and the last boss belongs to the place. But the sap breaks its own rules in three places that matter, the pillar in the well can be climbed and nobody has allowed for it, and the puzzle that's called the hardest is two pulls of a chain. All of it can be cured without losing the idea.

I read the design, the guide, the owner's words, the place's record and the list. I ran the plan checker (no fault, 35,561 states). I also played the well's three chains with a small program of my own, using the links in `plan.json`, and measured the ribs, the windows and the rooms on `maps.txt`. This is the first round, so there are no earlier faults to check.

### Rules broken

1. **It has to make sense, and everything big is followed all the way (section 13). Serious.** Rule 3 of the sap says that "it melts only where hot water touches it". Three things break it (fault 1). The daylight is in places that are far under the river (fault 3).
2. **Every design has to allow for climbing (sections 1 and 10). Serious.** "The walls that only work one way" leaves out the pillar in the middle of the well. Section 5 says that a climber was "let up every wall that's meant to stop them". `plan.py` has two climbs in it, the bulge and the slide. The walls between the rings and the lip of the ninth cup are in the design's own table and not in the plan.
3. **The found item "must do more than open things. If it only opens things that have its picture on them, choose another" (section 6). Serious.** The horn "does something in exactly these places, and nowhere else", and "the six places all have the same thing to notice, a ring of old brown drips". That's its picture. Holding somebody's feet is the one use that the player chooses for themselves.
4. **A puzzle whose answer has fewer than three steps isn't hard yet, and one that random play solves one time in three "solves itself" (section 4). Serious here,** because room 16 is headed "the hardest puzzle". Its answer is "Drain the well. Then red once." Pulling chains at random from where the player stands gets there within ten pulls 49 times in 100. That rule was written for small puzzle dungeons, but a major one shouldn't fall below it.
5. **Every gate and puzzle did a job on an ordinary day, and its makers got past it each morning (section 1). Serious.** The design never says what the gatherers moved the great sheet *for*, or why anybody would put a workroom behind a door that can be reached only by standing on it.
6. **"Traps, ambushes and hard ordinary fights the whole way", and a last wing "with somebody trying to stop you" (section 6). Moderate.** From the closet to the last boss, the only things that fight are the Old Drinker and its two young. Rooms 13, 14, 15, 17, 18 and 19 have nobody in them.
7. **Any change is "done in five seconds" (section 6, "What goes wrong"). Moderate.** The chains take 8, 4 and 7. Setting the sheet at the second ring is seven pulls and about 51 seconds of standing still.
8. **Within the band, take the harder (section 1). Moderate.** A trap in Lethal country takes about 237. The false floor takes 80, the logs 165, the First Tap 60, and the breach's fall "does no harm".
9. **Leave a mage a way to get magicka back in a long fight (section 1), and give each sort of player something in the boss's room (section 9). Moderate.** The word magicka isn't in the design. The mage needs 66 good blows for the last boss.
10. **Half of what's worth having is off the main path (section 13). Moderate.** Only the ninth cup is, apart from a jar of flakes.
11. **A beast's ceiling is half as high again as it can reach (section 9). Small.** The boss's roof is the sheet "at whichever ring you left it". At the first ring that's five and a half metres, over somebody nearly four metres tall with both arms up.
12. **Blows are counted after armour (section 1). Small.** The design doesn't say whether its figures are before or after. It also says that three or four hits of 100 "kill anybody", and a warrior with 443 health takes five.

**Rules I checked and found kept.**

- *Length.* Long, as Lethal country asks, and 27 areas is in the range.
- *Nobody shut in.* It holds on the plan's links, and the levers outside the den and inside the spring house are well thought out. It has to be run again with the pillar in.
- *A short way out,* and it's a wonderful one.
- *Traps can be spotted, and it's hard.* Every one has something faint, and it's written down. Ambushes owe nothing.
- *Bosses can't be skipped,* all three, and each has a reason that makes sense in the story.
- *A boss in stages,* with health from the table, openings counted, and cover that changes.
- *The dead.* The owner now wants them used where they suit. The design looked again and gives three good reasons for keeping the leeches. I agree with it.
- *What the owner cut.* I searched too, and nothing about this place was cut.
- *Water isn't a lock,* a bed, no smoke, no draugr, healing by potions, research with a list of what was dropped, and the table of rooms: all there.
- *The record.* Everything in it is used. One thing needs saying plainly: the record has the root die of being bled, and here the hot spring "is what killed it". Let the spring be the last of it.

### Does it do what this kind is for?

**Yes, in its first half, and only partly after that.** The building really is the puzzle. One floor is a lid, a bridge, a roof and a danger, and what you do in the well decides what you can do at the bottom of the road. After the great key the well is never a puzzle again. The horn's rooms are each one shot at one marked spot, and the last fight brings in a new tool instead of the one you've mastered.

### Marks

| | Mark | What shows it | What would make it a 10 |
|---|---|---|---|
| The idea | 8 | "Hot, it melts and floats up on water, and cold, it sets hard, and then it's your floor." It can be said in a breath, and it could only be here | A sap that never breaks that sentence, and a reason why the gatherers moved it |
| Pull | 8 | The view from the landing (4): a ledge opposite, a cut chain in the middle of nothing, dark shapes in the glass, and one "far too big" under them | Something in the second half as strong as that. After the horn, you mostly go back to things you've been shown |
| The areas | 8 | The well, the maze of cups, the gold stretch where nothing happens, the open breach, the split hall. You could draw it from memory | Light that could really be there. A road that has changed when you walk it again |
| The challenge | 6 | Emptying the water from under your own feet (4) and going under your own floor (11) are as good as anything in Zelda. The two floors (16) is the right idea and far too short. Five horn rooms ask for the same act | A last puzzle where the sheet, the water, the horn and somebody hostile are all needed at once, and the first good plan fails late |
| Enemies and bosses | 7 | Listens-Below, whose floor you've been changing for two hours. Counts-the-Cups and the pot, which isn't simply better to break | Another kind of enemy, and an Old Drinker that isn't the same leech at a larger size. A third stage that isn't the first one, slower |
| Traps and surprises | 7 | "It isn't water." The key with a gut line where a nail would be. What falls out of the sheet, which you did yourself | More of them after the horn, and harm that fits the band |
| Making sense | 5 | The four numbers are clear, and "if you can see through it, you can walk on it" is a perfect rule. Then the old floor, the plug and the trough don't obey it | Faults 1, 2, 3 and 8 cured |
| Pace and length | 6 | Bright, closed, bright, open, deep: the first way down is beautifully judged | No third walk down the same road, and no 51 seconds at the chains. Something hostile between the Old Drinker and the end |
| The story and the people | 9 | "They said, how do you know when anybody is?" The shoes in pairs, the hands round the spike, 4,106 cups and you're the next. Three people who can't let go, and a word for it that's Argonia's own | Say how Listens-Below came to be under a floor that was already there (fault 8) |
| The reward and the end | 8 | The horn, the Tap that they ask you to pull out, the last sap-skin as a choice, and being swallowed | Two or three good things off the main path, and the horn mattering more in the last fight |
| Being remembered | 9 | "I stood on it, and pulled the water out from underneath." Nothing else on the list is like it | Nothing. Protect it |

### Faults, worst first

1. **The sap doesn't obey its own rule.** The whole dungeon asks the player to reason from it, so every exception teaches them that reasoning doesn't work.
   - *The Old Drinker gets out too early.* The trough is "heated from the well's first ring", and the surprise is set off by "hot water at the first ring". But the very first red pull, in room 4, brings hot water to the first ring, and the next two take it past. So the trough melts long before the player sees it, and more than once. "The first time, the trough is hard. Something is in there" can't happen. The plan has the same test (hot, and water at ring 1, 2 or 3), so the checker can't see it.
   - *The old floor of the well is sap,* with Listens-Below two metres down in it, and hot water comes in on top of it at every red pull. It should melt the first time.
   - *The plug to the hollow in the north is "clear sap", at the bottom of the well.* It's under hot water at every red pull too. It should be gone before anybody gets down there, and the way out would be open.
   - *The trough is at +9.5 and the first ring is at +6.* Water that stops at +6 doesn't reach it, unless the trough is more than three and a half metres deep. Its depth isn't given.

   *Cure: a small change for the last three, and a new part for the first.* The floor and the plug could be another sap that looks different, black and old, which the player has seen hot water fail to melt. The design nearly has it already, in the leeches' shells. For the trough, the pipe needs a way to be shut until the player opens it, and that could be a good use for the horn or for the hall itself.

2. **The pillar can be climbed.** It's dead wood, upright and still, 5 metres thick, from the floor of the well to the roof. Every player at this level can climb 20 metres, and most can climb 33.
   - *The caught chain.* It hangs on a spur "twenty metres up". The vine lets you down on to the sheet at any ring. From there you climb the pillar to the chain, before the bridge has been made. The best lesson in the dungeon, standing on the floor as it's emptied, can be missed.
   - *The last fight.* Holding still on a wall costs nothing. So somebody can hang five metres up, out of reach of the hands and over the molten floor, for as long as they like. In the third stage, with the roof gone, they can go on up to the spur, stand on it, and perhaps shoot from there. The design says of places to stand and shoot that "there's nowhere else".

   *Cure: a small change, but decide it on purpose.* Either shape the pillar so that it leans out all the way up, like the walls, or let it be climbed and give Listens-Below an answer. The second is more interesting: they shake it, or it's hot. Then put it in the plan and run the checker again.

3. **The light can't get there.** The river "runs past the bank twenty-nine metres above the well's floor", and the mouth is at +30. So the well's roof, at +28, is underground, and so is everything below it. The part of the root that stands in the open is 17 metres long. Going by the maps, with the road and the tapping room laid end to end, the well is some 70 metres further in. But the design has "daylight through hundreds of tap holes" in that roof, "full sun" in the tapping room, "slots of light" in the cup store, daylight behind both walls of the glass stretch, about 20 metres below the river, and a cavern "green with daylight" lower still. The light is what everybody will remember, so it must be true.
   *Cure: a change to the plan.* Put the well under the part of the root that's in the open, and make that part bigger, or set the whole root in the face of a river cliff so that one side of it is in the air all the way down. The second would also explain the breach. The record has a river bank and an undercut root, so check how high the ground really is there.

4. **The hardest puzzle is the easiest.** When you stand in front of the hard trough, two pulls solve it. The room before it has a drawing with the pipe leaving "at the *first* ring", "and nothing joined to the other two", and a book that says to keep "both floors right". That's the answer, one room early. The puzzle before it, bringing the sheet down to the second ring, takes seven pulls and is much harder: at random it takes about 64. So the difficulty goes down just where it should peak.
   *Cure: a new part, and fresh research.* Look at the last rooms of the Water Temple, the Ancient Cistern and Stone Tower, for how they make one last use of the great machine need everything at once. It should have three or more steps that depend on each other, a sensible plan that fails at the end, and something the horn has to hold while the sheet is moving. Take the pipe out of the drawing, or put the drawing after the puzzle.

5. **The horn is a key with five locks.** A pipe, an axle, a pair of steps, a wheel and a spring: each has the ring of drips, and each asks you to stand within eight metres and squeeze. Only the steps also need the sheet. The designer says so honestly in section 15: the better question is what each room would be like without it.
   *Cure: a new part.* Fewer places, and some without the drips. Let some of its uses change the *well*: hold a flap open so that water comes in where it shouldn't, stop one duct so that the water rises only so far, stick something to the sheet so that it travels with it, as the boat does. Those are fixed states like the others. Then some of its answers would be a choice instead of a match.

6. **One kind of enemy, and an empty second half.** The leech has three attacks. You meet it in rooms 3, 5, 11 and 7, and then again as a miniboss with the same three attacks and more health, helped by two more. The zealots never come in. The voriplasm are single surprises. After the Old Drinker nothing fights you until Listens-Below.
   *Cure: a new part, and fresh research into who else would be here.* The leeches are right and should stay. Who else would want the sap, or has been let out of it? Something that the player melts out of the sheet by choice would suit the idea. So would somebody who changes the well while you're in it: Counts-the-Cups, for one, has a reason to. Give the Old Drinker one attack that only it has, made from the trough. The attacks have to come from what its body can do.

7. **The road is walked down three times, and the slide leaves you at the wrong end of it.** You take the great key at the hall, slide to the first landing at +6, and find hot water in the well. So you go all the way up to the chains, pull one, and come all the way back over the breach. By then nothing on the road is new. It's the fault that people hate in the Water Temple, and the design names it as the one it has answered.
   *Cure: a small change.* A way to let the water out from the first landing, which opens only from the slide. Or change the road between the second walk and the third, so that it's worth walking.

8. **What the machine was for, and how Listens-Below got under it.** Nobody says why the gatherers floated a floor of sap up and down a well. And the order of things doesn't work. Listens-Below came down to pull out the spike and lay down on the floor. So the sheet was up and the well was empty. Now the sheet is on the bottom, with three leeches, the kettles and a boat in it, and the person is under a second, older floor. Who brought it down? When did the zealots cut the chain, and did they know that their leader was below?
   *Cure: a small change, and a chance.* The zealots, or Counts-the-Cups, may have lowered it on top of them. That would be a terrible thing to find out, and it fits everybody in the story.

9. **The last fight, which is nearly right.**
   - *The bungs come from nowhere.* They're worth half of stage two, and they aren't mentioned in room 11, where you'd see them for the first time. The player has spent two hours learning that cold water sets the floor. Let them see these, and perhaps use one, before the fight.
   - *The third stage is too like the first.* Swipe, both hands and spit are in all three, and so is the answer "forward". Slabs are kettles again: good once, then gone. The slower giant and the Tap are moving, but the player isn't asked for a new way to fight.
   - *The ends of the line of ribs.* By the map the gaps are 3 to 3.5 metres and the northern one is 11, so the outer two ribs have one neighbour each. When the sap leaps up and they're standing between you and it, there's no second rib to go to. Decide that that's meant, and that somebody can learn it.

   *Cure: a small change for the first and last, and a new part for the third stage.*

10. **The two broken steps can't be seen from where the design says.** The table of the horn's uses says "Yes, from the second landing's window". That window is at the north, "a hand wide and three metres deep". Through a slit like that you see about two degrees to either side, and straight ahead is the pillar. The high doorway is 18 degrees off to the south-west. The player meets the steps for the first time with the horn in their hand, and the rule that they've been passed before is lost. *Cure: a small change.* Move the window, or splay it.

11. **Rewards and risks on the side.** There's one secret in 27 areas, and it's a very good one. Corking the spring also shuts it for good, and nothing says so. *Cure: a new part.* Two or three more: a named thing in the river below the breach, something high on the pillar if it's to be climbed, something that can be got only with the sheet at the *first* ring, which nothing uses now.

12. **The best moment has 18 metres of dark water in it.** "You look down through it, and everything that used to be in it is lying at the bottom." The first time you cross, the well is full, and section 13 calls that water black. You'd see it all once the drain has run, on the way back. *Cure: a small change.* Move the moment to there, where it's even better.

13. **Small ones.** An archer can stand in the split in the root and shoot at zealots who have sworn not to come in; say what they do about it. The horn holds a "very big" creature for 3 seconds in one place, and the Old Drinker, nearly five metres long, for 4 in another. The rooms have other numbers in `plan.json` than in the design, which makes the plan hard to check. Section 7 says that the hot water was "behind" the loft's north wall, and the well is to its west.

### What to keep

- The sentence, and "if you can see through it, you can walk on it".
- Room 3, a whole small dungeon with a fight in a box that you built.
- Emptying the well while you stand on the sheet, and the single crack from end to end.
- Going under your own floor to find what fell out of it, with the face underneath.
- The gold stretch where nothing happens.
- Counts-the-Cups, whole. The tally book. The shoes.
- The boat that stops when the sheet doesn't. It's the best puzzle in the dungeon, and it should be the model for the hardest one.
- The moment when the spring stops, and you hear your own feet.
- Listens-Below asking you to pull it out, and still having to be fought.
- The worm.

### For the guide

- **State a mechanic's rule once, and then look for every place where the world breaks it.** The designer checked what the player does with the sap, and not what the sap does by itself to everything it touches. A line in section 14: for each state of the machine, go through every room it touches and write what happens there, the first time as well as the last.
- **The checker proves that a thing can be done, and not that a surprise is still there when you arrive.** Whatever is hidden, asleep or set should be a value in the plan, so that it can be asked whether it was sprung before anybody saw it.
- **"List every wall" should say "every upright thing".** Pillars, ropes, chains, statues and trees were forgotten here, because they weren't meant to stop anybody. In a boss's room ask of each: can somebody hang on it for the whole fight?
- **Draw the ground outside on the section.** Two lines, the surface and the water, across every plan that goes down. Then daylight that can't be there shows at once.
- **The tests for a hard puzzle are only in the chapter on small ones.** The major dungeon's last puzzle should have to pass them too.
- **The test of a found item can be passed by counting.** "Four uses in three ways" let through five shots at five marks. Add: at least two of them change the dungeon's main machine, and at least one is somewhere that nothing marks.

## Loop 1, round 1: what the designer did about each fault (2026-12-30)

The design is the third version now. Room numbers are the same in `design.md` and `plan.json`: 14 is the cutters' gate, 15 the cell, 16 the hall, 17 the slide, 18 the spring house with the spring in it, 20 the hollow, and 21 to 23 the secrets.

### What the reader of "Can we build it?" asked for

| | Asked | Done |
|---|---|---|
| 1 | The arch in room 3 | Two metres high, with a sill below the sheet, so that the sheet still lies across it |
| 2 | The caught chain | It hangs a stride from the pillar, in reach from the sheet at the top. The first pull frees it, and it swings back to the landing: one model off, one on, and the player sees it |
| 3 | Holding | Not Ash Shell. A slow so strong that nobody can take a step, and a shell for show. In the trials, fourth |
| 4 | The boat and the vine in a leaning wall | There's a slot now, straight, six metres wide and two deep, worn by the boats. It's in the maps |
| 5 | Standing in a boat that has been moved | You never do. There are boats that have never moved, at each place it can be, and one is switched on |
| 6 | The Old Drinker lost with the key in it | It can't die in the sap, and the key appears on the south strip whatever becomes of the body |
| 7 | The pillar | Closed: skirts from three metres up, each wider than the last, and marked so that the climbing mod won't take hold. It's in the plan as a climb all the same |
| 8 | Six metres of fall | The harm is a bed of points at the bottom, 237 |

**The rest.** *Done as the reader says:* the round sheet of water is in the bill; plain fades; a set of lights at each ring; the script asks where the player is; saving is never forbidden; the place never resets; day and night by a small script; nothing about followers; leeches stop at the ledge, and it's said; their reach is set for each size; the flame abilities come off the voriplasm, and it's the small one; the worm stands and doesn't bow; Counts-the-Cups' horn is a spell, and they kneel where they stand; no hand on the floor, no head on the pillar, no shake; the drain and the weakness to fire come off the giant; it can't die in the first two stages; "down" counts as well as "a tenth"; Precision decides the reach; slabs and kettles stop a spit and never a hand; the splash is in the bill; the plainer drum is the first choice; no gate whose fall has to be timed; the lever is the first job. *What it looks like* is the second trial, and I've taken most of the clear things out from behind one another: the windows show colour and no shapes, and the giant under the floor is an outline right under its surface. *The jump from rib to rib* is still unmeasured, and says so. *The bill* is the reader's own count, with what's new added: about 24 models of the place, 32 switched, none that move by themselves, 12 scripts, 10 records, no plugins.

### What the reader of the design asked for

| | Fault | Done |
|---|---|---|
| 1 | The sap breaks its rule | **Cured by a new part.** Boiled sap is dark red and hot water never melts it. The old floor, the plug, the rinds and all the caulking are boiled. The trough's pipe has a tap that's shut until the player opens it, and it leaves the well at the second ring, above the trough. Section 2 has a table of everything that hot water touches in every state. The plug is opened by what runs out of Listens-Below |
| 2 | The pillar | Closed, as above. Section 5 has every upright thing, and section 9 asks of each whether somebody could hang on it. All the walls are in the plan now, and somebody who climbs can always finish |
| 3 | The daylight | The well is a hollow knot whose roof stands up out of the marsh. All the light below ground comes down it, or down a hole in the marsh where part of the river falls in. The ground and the river are drawn on the section |
| 4 | The hardest puzzle | **New.** The hall wants hot water at the ring where your floor is. The boat has to be left at one ring while the sheet's at another. It's eight moves from the hall, and there's no shorter way. The first good plan fails at the last step. Random play from the hall: none in 60 moves, 0.2% in 120. The one before it: 0.4% in 30, 5% in 60, 21% in 120. The cell no longer gives it away. The research is in section 4 |
| 5 | The horn is a key | One law: it sticks for good to old red sap, which is all over the root, and for ten seconds to anything else. Seven kinds of use. Two change the well. One is on no mark at all. It's used in all three boss fights in different ways |
| 6 | One kind of enemy | Two sap-crabs, which want one heavy blow where a leech wants a flank. Two zealots who come down and take the chains. An Old Drinker that goes into the trough and comes out on the other side |
| 7 | The road three times | Down once, up once. The slide ends beside the round door, with a chain that empties the well |
| 8 | What it was for | A work floor, in section 2. Every door on to nothing is a gate of it. Counts-the-Cups poured the red floor over Listens-Below as they slept, let the sheet down on top and cut the chain. It's in the scorch marks, a cup in the den, and what they say as they die |
| 9 | The last fight | The bungs are seen and can be pulled in room 11. The outer ribs are meant, and it says so. The third stage is new: blind, it goes to noises, and you have to be quiet |
| 10 | The broken steps | Gone. The broken hooks for the boat are in plain sight from the cutters' gate, which you can look through from the start |
| 11 | Side rewards | The cutters' cupboard, with the sheet at the first ring. The river's bed. The ninth cup. The wheel has "for good" cut into it |
| 12 | The best moment | Moved to the drain, when the light goes down and you see the bottom |
| 13 | Small ones | The archer in the split gets one shot. Very big ones are held for 3 seconds, everywhere. The numbers are the same. The hot duct goes up behind the loft |

**The other rules.** *Harm in the band:* false floor 237, logs 237, the First Tap 100, and two leeches in the water under the breach. *Change in five seconds:* each pull is 2 to 4 seconds. *A mage:* cups of raw sap give magicka for health, in the den, the cell, the hall and the last room. *The roof over the boss:* twelve metres or more, or already down. *Armour:* it's said. *The record:* bleeding killed the root, and the spring was the last of it.

**The checker.** No room touches another that isn't joined to it. Every fall is a link. The quickest way never goes into the side hollow, the wormhole, the river or the two secrets, and that's what they're for. It finds no fault in 485,768 states, climbing included, and none of the acts it calls needed can be left out.

**What I didn't do.** The road doesn't change between the two times you walk it, apart from what's in it and what the young worm has done. The playable version is still the first draft, and follows when this has passed.
