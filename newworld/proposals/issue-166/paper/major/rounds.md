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

## Loop 1, round 2: is the design good? (a fresh reader, 2026-12-30)

**It doesn't pass.** The rework is a large step up, and the hardest puzzle is now a very good idea. But the player can walk round it through a hatch that they unbolt themselves. The water can't reach the first puzzle at all. And seven of this dungeon's main jobs are done the same way in the guide's own example, the Root Cistern.

**How I read it.** I wrote my marks down before I opened this file. I wasn't cold on the puzzles, though: I read the design in one go, and its answers stand right under its questions. So what I say below about a first plan is what I'd try from the view that the design gives, worked out afterwards, and not a fair trial. Somebody who gets only the views should still do that. I couldn't run the plan checker here, because this machine lacks one of its parts. I ran my own search over the links and acts in `plan.py` instead. As they're written, it agrees that the end can be reached and that the boat has to be stuck to the wall.

### How far a first plan gets

| Puzzle | What I'd try first | How far it gets |
|---|---|---|
| The pit (3) | Red, to see what it does. Then grey, then the third chain | It's solved in the first three pulls. It teaches, so that's allowed, but the three chains used in the order they're described are the answer |
| The bridge (4) | Red until the sheet is level with me, then grey | All the way. It's room 3 again, taller |
| The round door (11) | Nothing. It's already open | It solves itself, because the caught chain has left the sheet up and the well empty |
| The sheet to the second ring (14) | Bring the water to the second ring, turn it cold, and swim across | The design never says what happens (fault 4) |
| The hall (16) | Sheet at the top, hot water at the second ring | To the gate, and it fails there for a reason I can see. That's just what the guide asks for. Then I'd go down the hatch, and it works (fault 1) |
| The spring's wheel (18) | Turn it, let go, use the horn | It fails once, and the cure is plain |
| The ninth cup (21) | Leave the boat somewhere with the sheet. No ring is level with the hole | It fails, and tying the boat is a lovely answer |
| The cutters' cupboard (22) | The sheet at the first ring | All the way |

### Is it the worked example again?

I made this table before looking for the designer's. There isn't one: the design names the Root Cistern once, in the bill.

| Job | The Root Cistern | Bled Root | The same? |
|---|---|---|---|
| The building | A well 22 metres across with three rings, water set at fixed heights, and a way winding down round it | A well 22 metres across with three rings, a floor set at fixed heights by water, and a road winding down round it | **Yes.** What the water carries is new |
| What you see on arriving | Sixteen metres down, through clear water, the face where you're going | Eighteen metres down, through clear sap, the shapes and the key | **Yes** |
| What holds back the first half | The well can be filled and lowered but not emptied, because the drain has no handle | The floor can be raised but the well can't be emptied, because the drain's chain is cut | **Yes** |
| The miniboss and the found item | A gate drops behind you. The Keeper uses the crank on you. You take it, and it lets you out | A gate drops behind you. Counts-the-Cups uses the horn on you. You take it, and it lets you out | **Yes,** step by step |
| The great key | On the far side of a second, harder guardian, in a room half under water | Inside a second, harder guardian, in a room half under sap | **Nearly** |
| The hardest lock | Two things at the bottom want the well full and empty at once. Something you left filled earlier does one of them | The hall wants the ring hot and your floor there at once. Something you left earlier does one of them | **Yes, the same kind of problem.** The answer is different, and better |
| The last boss | A huge creature on the floor of the waterworks, in three stages with the floor changed between them. The player changes it too, from sockets in the wall. Raised stones to stand on. What it charges into breaks, once each | A huge creature on the floor of the well, in three stages with the floor changed between them. The player changes it too, from bungs in the wall. Raised ribs to stand on. What it charges into breaks, once each | **Yes.** The third stage, by ear, is new |
| Small creatures | Leeches, and a crab at the bottom | Leeches, and two crabs by the spring | Partly |
| The small keys | Three that fit any door | Three, each with its own lock | No |
| The way out | A hoist to a false wall | A worm | No |

**Six are the same and one is nearly so.** The guide says that three or more means "you've built the example again". This is a serious fault. The sap, the boat, the people and the end are its own, so the cure is to give some of these jobs to something else, and not to start again.

### Following what runs

Heights are above the bottom of the well.

| What | Its way | Where it goes wrong |
|---|---|---|
| **Hot water** | From the spring at 0. Its own pressure "lifts it to the top ring and no further", which is +18. It rises in the well to +6, +12 or +18 | **The pit in room 3 is at +20, and its brim is at +24.** It can't be filled from this spring. The loft's floor is at +18, so the duct behind its wall has no hot water above the player's feet |
| **Water and sap in the pit** | From +20 to +24, with the way on through an open arch two metres high, at +20 | **Nothing shuts the arch.** By `maps.txt` the floor beyond it falls from +20 to +18, to the top landing. "The water stands in it" can't be true. Boiling water and sap would run down to the chains |
| **Water in the well at the top ring, +18** | Held by the round door and the gates, which open towards the well | **The cell's doorway is at +13, and no door is drawn or named there.** Each time the sheet goes to the top, five metres of boiling water, with sap on it, stand against an open doorway. It would fill the cell with its book and coat, go up the rungs to the landing, and go down the stair to the hall at +9.5. That's in the third pull at the great well, and in the answer to the hardest puzzle |
| **The hall's pipe** | Leaves the well at +12, and runs to a trough whose rim is at +9.5 | Once the tap's open and its handle has broken off, nothing stops it. At the second ring the water has two and a half metres of fall, and at the top ring eight and a half. The trough runs over and the hall fills. No way out for it is given |
| **The ninth cup** | "A sealed closet that simply fills" | It has a shaft with rungs up to the landing's hatch, so it isn't sealed. At the top ring the water stands just under the hatch |
| **Molten gold sap, when you drain** | Goes down with the water, and sets on the bottom | The throat is as wide as a bucket. Say why the sap doesn't follow the water down it |
| **Cold river water from the bungs** | Over the floor and down the throat to -9 | So the throat is open. In stage two the floor is molten, ankle deep, over that same open throat |
| **The river that turns the drum** | In at the second landing | It isn't said where the water goes next. The leech comes in by its old channel |

**Now stop each one.**

- *The spring, with the lid down.* The red chain dies, and the design says so. The trough goes hard, with whatever is still in it. The heat goes under the red floor, and that's good. Then "the spring has found another way out", and nobody says where. It should be somewhere that the player can see on the way home.
- *The drum.* The river still arrives. Nothing is said about where it goes.
- *The jet.* The pressure stays in the pipe. That's all right.
- *The well, emptied by the third chain.* The trough sets, and all the doors are free. That's right.
- *The cold river.* It's never stopped, and nothing needs it to be.
- *The heat in the last fight.* The floor goes hard in stage three because the heat has gone. Minutes later the gold that runs out of Listens-Below is still "as hot as the spring", and melts the plug. By rule 6 only the spring can do that, "where it comes out of the rock".

### Rules broken

1. **A puzzle has to be solved, and there's no way round it (section 1). Serious.** Line 535: "Rungs go up to a hatch in the landing, bolted on this side." See fault 1.
2. **Compare it with the worked example, and three things in common is too many (sections 13 and 14). Serious.** The table that section 14 asks for isn't there, and mine has six or seven.
3. **Water runs down; say where it comes from, where it goes and how high (section 13). Serious.** Line 103 against the heights in line 177, and line 412.
4. **Write each link from what the machinery does, "never from the answer you had in mind" (section 14). Serious.** `plan.py` has `["15", "4", {}, "oneway"]` and the same from room 21. Nothing in the design makes the hatch one way once it's unbolted. So "none of the acts it calls needed can be left out" (line 624) isn't true of the place as described.
5. **Water isn't a lock, because many players breathe it (section 8). Moderate.** Swimming in the well isn't mentioned anywhere. See fault 4.
6. **The rooms in the middle have to be hard as well (section 4). Moderate.** See fault 6.
7. **Every trap's makers got past it, and could get to it (section 1). Moderate.** The zealots made the false floor in room 6 and the logs in room 10. Both are behind door 1. Its key hangs in the loft, under the gatherers' own trap, across a bridge that isn't there until you make it.
8. **What's said in one place is true in the others (section 14). Small.** Section 1 says two to two and a half hours. Section 12 guesses an hour and a half to two, and a major dungeon is two to four. The doorway across the slot is "six metres off", and on the map it's seven or eight from the gate.

**Checked, one at a time, and kept:** the band's figures for blows, traps and health; a short way out; traps that can be spotted and are hard to spot; ambushes that owe nothing; potions and a bed; climbing, with every upright thing listed; cover decided for the whole place; the boss's room; bosses who can't be skipped; the boss in stages; an item of our own that does more than open things; "within five seconds"; the keys, whose separate locks have a good reason; no smoke, no draugr, nothing levelled; the dead considered; the record used whole; nothing used that the owner cut. *Nobody shut in* holds on the links as they're written. The plan has no link for somebody who falls into cold water under a high sheet, so that has to be added.

### Does it do what this kind is for?

**Yes in what it sets out to do, and no as it stands.** The building really is the puzzle, the found item changes the machine, and the boss is a use of both. But the puzzle that all of it builds up to can be missed by going back the way you came.

### Marks

| | Mark | What shows it | What would make it a 10 |
|---|---|---|---|
| The idea | 8 | "Hot water melts it and floats it up, cold water sets it hard, and then it's your floor." It could only be here | A building that isn't the Root Cistern's well, or a reason in this place for everything they share |
| Pull | 8 | The landing (4): a door across the drop, a chain caught in the middle of nothing, dark shapes in the glass. Then a boat and a hole that no floor reaches | Something new that you want, between the breach and the cutters' gate |
| The areas | 9 | The maze of cups, the bright stretch where nothing happens, the open breach, the hall split by its trough. The table in section 6 really does differ down its columns | A road that has changed when you walk back up it |
| The challenge | 6 | The two floors and a boat (16) would be a 9 by itself, and the ninth cup is its equal. But the hatch undoes the first, the round door opens itself, and there's no puzzle from the bridge to the gate | Faults 1, 4 and 6 cured |
| Enemies and bosses | 8 | The Old Drinker, whose trough is its road. Crabs that want one heavy blow. A third stage that you win by being quiet | Fewer leeches: thirteen of them, in six places |
| Traps and surprises | 8 | "No gleam" on the water that isn't water. The gut line where there'd be a nail. The rattle of the links when somebody else is at your chains | A surprise in the second half made by the well itself |
| Making sense | 5 | "If you can see through it, you can walk on it" is perfect, and red and gold sap is a fine cure. But the first machine you meet has a hole in its side, and stands above its own water supply | Every row of the table of what runs put right |
| Pace and length | 7 | The road is walked down once. The slide with a chain at its foot is a very good cure. The rest in the bright stretch is well placed | A thinking room between the breach and the return, and one honest figure for the length |
| The story and the people | 9 | "They were asleep. They didn't feel it." You hear it from the one who did it, and find out later who it was. The scorch marks. Cup 4,031 | How the zealots got in to lay their traps, and why the sleeper's eyes are open |
| The reward and the end | 9 | The horn, the Tap that you're asked to pull, the last skin as a choice, forty heartbeats in the dark | Say what the horn does in two real places outside |
| Being remembered | 7 | Standing on the floor while the water goes out from under it. But somebody who's played the other well will say so | Its own building |

### Faults, worst first

1. **The hatch walks round the hardest puzzle, and the one before it.** The first time in the cell you unbolt the hatch and climb out by it. The answer in section 8 has the player do just that. From then on there's a ladder from the chains to the cell. So set the sheet at the top, drain, pull red twice, and go down the rungs. The hall's hot, and you never needed the boat or the gate. This is the "good plan that fails at the very end", with a ladder five metres from the chains.
   - *It's worse than that.* The cell can be reached almost at the start: red twice and grey once, then down the vine and across the sheet. Unbolt the hatch then, and the cutters' gate never has to be opened at all.
   - *And the ninth cup comes up by the same hatch.*
   - I let the hatch stay open in the designer's own plan and searched it. The end is reached without sticking the boat, and without opening the cutters' gate.

   *Cure: a small change, but it needs care.* The way up from the cell has to be one that can't be used downwards, or has to be shut by the same hot water that the puzzle needs. The second is better, because it follows the rule of the place. Somebody who has opened the tap still needs a way out of the cell with cold water in the well. Give the ninth cup a way out of its own. Then write the hatch in the plan as a thing with two states.

2. **It's the Root Cistern again in six or seven jobs.** *Cure: new parts, and fresh research into how other great dungeons are put together that aren't a round shaft with rings.* The easiest three to change are how the horn is won, what's visible from the first landing, and what the player works from the wall in the last fight. The hardest is the shaft. A root isn't a well, and it needn't be round, or have rings, or have a road winding round it. What must stay is a floor that you set at different heights.

3. **The water can't do what the first room says, and it floods rooms that it mustn't.** The pit is above the spring's reach and has an open arch in it. The cell has no door. The hall has no overflow. *Cure: a small change for each, and then the table of what runs goes into the design.* The pit could have its own small spring, or stand lower. Its arch needs a door that opens into the pit, like the others. The cell needs a gate against the well that you can open from the boat and from the sheet.

4. **Cold water under a high sheet is a state that nobody thought about.** With the sheet at the top and cold water at the second ring, the gate opens, and the doorway is a short swim away with its sill a metre above the water. That takes three pulls, or four, and the design's answer takes seven. It's the first thing that a player who's an Argonian will try. The hole of the ninth cup is two and a half metres under that same water, and the cutters' cupboard is level with cold water at the first ring. So both secrets can be swum to once the gates are open, with no boat and no floor.
   *Cure: decide it.* Either the water in the well is never still enough to swim in, for a reason the player can see, or something in it kills, or let them swim and build the puzzles to allow for it. Then say how somebody gets out who falls in, because our climbing doesn't start from water. The rope at the cutters' gate may be enough if it reaches.

5. **The horn's one law is broken in two places that matter.** "New red sap sticks for good to old red sap." The floor of the boss's room is old red sap, so a gob there should stay and hold for the whole of stage one, and not for ten seconds. The crabs are crusted with old red sap, so one squeeze should glue a crab for good. A player who has learnt the law will try both. *Cure: a small change.* Let it work on the crabs, once, as a reward for thinking. Give the floor a reason, such as a skin of ash, or let the gob stay and have the giant tear it up.

6. **The middle has things to do and nothing to work out.** From the bridge to the cutters' gate you pass the loft, the road, the store, the breach, the bottom of the well, the den, the pipe, the drum and the closet. They're good rooms, but each asks for a fight, a jump or one squeeze of the horn. The round door is listed as something to realise, and it has opened by itself. *Cure: a new part.* One puzzle there that uses the sheet at the first ring, which only a secret uses now. The low gate is already in the right place. And let the player reach the round door with the well in the wrong state.

7. **Too many leeches.** One in the pit, two in the loft, three at the bottom, two in the store, two in the river, and three in the hall. The places differ, and their three attacks don't. *Cure: a small change.* Take them out of the loft or the store, and let something that sank out of the sheet, or somebody with a reason, be there.

8. **Small ones.** How the zealots got past door 1. The two lengths. The heat that melts the plug. Where the spring goes at the end. The gap across the slot. Counts-the-Cups lives behind a door whose key is at the bottom of the well, and a jet that kills: say how they get to the river for their fish.

### Have the last round's faults gone?

| | Fault | Now |
|---|---|---|
| 1 | The sap breaks its rule | Gone for the floor, the plug and the trough. The horn's law and the plug's heat are new cracks in it |
| 2 | The pillar | Gone |
| 3 | The daylight | Gone, and it's better than before |
| 4 | The hardest puzzle is the easiest | Cured on paper, and undone by the hatch |
| 5 | The horn is a key | Mostly gone. The boat and the lid change the machine |
| 6 | One kind of enemy, an empty second half | The second half is cured. There are still too many leeches |
| 7 | The road three times | Gone |
| 8 | What it was for, and who was under it | Gone, and it's now the best of the story |
| 9 | The last fight | Gone |
| 10 | The broken steps | Gone |
| 11 | Rewards on the side | Gone. Two of the three secrets can be swum to |
| 12 | The best moment | Gone |
| 13 | Small ones | Gone |

The challenge was given 6 last time and making sense 5, and I'd given them the same before I read that. The guide says to stop polishing when that happens. I don't think that the idea underneath is wrong: the two floors and the boat prove it. What's wrong is that the water has never been followed on the section, and that the plan was told what the answer is.

### What to keep

- Two floors and a boat, exactly as it is, and the table of what a sensible person tries.
- The ninth cup's line, going tight with a crack.
- The drain, pulled from the floor you're standing on.
- Red sap and gold, and everything that's hung on it.
- Counts-the-Cups, the scorch marks, and what they say at the end.
- The Old Drinker that uses its trough as a road.
- The slide with a chain at its foot.
- The third stage by ear, with the kettles ringing.
- The bright stretch, the shoes, "for good" on the wheel, and the worm.

### For the guide

- **A one-way door is a claim about the first time only.** A bolt, a bar or a ladder let down is open for good afterwards, in both directions. Section 14 should say: write every such way as a thing with two states, and never as a link that only goes one way. Then ask whether the last puzzle still needs doing once every short way is open. The checker could refuse a one-way link that isn't a fall, unless a reason is written beside it.
- **Any design with water needs a row for cold, still water.** Ask what somebody who breathes it does in every state of the machine, and not only whether water blocks the way.
- **The table of what runs should be asked for in section 14,** with a height at each point, beside the section through the building. This design has careful heights for every room and never set the water beside them.
- **The comparison with the worked example has to be done before the building is drawn.** By now most of the seven likenesses are walls.
- **A reviewer can't try the puzzles cold when the answers are printed under them.** Ask designers to put what the player sees in one file and the answers in another.

## Loop 1, round 2: Can we build it? (the second reader, 2026-12-30)

**Yes. The dungeon can be built, sap and all, with no plugin of our own.** Seven of the eight faults from round 1 are really gone, and the eighth, the pillar, has been given a cure that can't be built as it's written. Eight new faults have to be put right on paper, and they're listed below. One trial decides how good the sap looks. The bill is bigger than the design says.

I read the design, `plan.py`, `maps.py` and our notes on how Skyrim moves things. I haven't tried anything in the game. Numbers in brackets are lines of `design.md`. *Moving* is `docs/research/skyrim/moving-things.md`, *measured* is `docs/research/dungeon-design/v2/skyrim-measured.md`, *promises* is `docs/research/skyrim/minor-place-promises.md`, and *beasts* is `docs/research/dungeon-design/v2/skyrim-measured-beasts.jsonl`.

### The owner's question: should you worry that the wax and sap can't be built?

**No. You don't need to worry about whether it can be built. The thing to worry about is how it looks, and one trial early on settles that.**

Nothing in it is a real liquid. It's a handful of fixed pictures: a clear floor at each of four heights, and an orange disc and a sheet of water that slide between those heights. A script switches one off and the next one on. Skyrim's Nchardak moves its water in the same way (*moving*, 161 to 164). If the trial goes badly, the plainer version at the end of this part keeps every puzzle.

| Step | What you'd see and feel | What could look wrong, and the cure | Verdict |
|---|---|---|---|
| **1. It lies there, hard** | A disc of clear gold with dark things in it. It's a floor like any other | The sheet is half a metre thick (97), and it's supposed to hold kettles 1.6 metres across and leeches about 0.7 metres high. They'd stick out of it. Make the lowest sheet two metres thick, or let them stick out on purpose | **Yes** |
| **2. It melts** | Over two seconds the clear disc clouds, turns orange and glows. The light in the well turns orange with it | For two seconds there are two see-through discs at the same height, and they may flicker or hide each other. The design cites nothing for this fade, though it says "Skyrim does it" (858) | **Yes after a trial:** one disc fading into the other |
| **3. It rises** | The orange disc climbs past you with water under it | It has to climb 6 metres in 4 seconds (87), which is 105 of the game's units a second. If the melting comes first there are only 2 seconds left, and that's 210. The moving water we've read in other places goes at 40 to 70 (*measured*, 1129 and 1140). The lights will also jump from ring to ring, because they're switched and don't travel. Overlap them, and let the surge of water cover the jump | **Yes after a trial** of the speed |
| **4. It sets** | The glow goes out, it's clear, and it's a floor | The floor has to be there before anybody can step on it, and the design has that right (859) | **Yes** |
| **5. You stand on it while the water goes** | A roar. The light under you sinks. A crack runs across the disc, and it holds | This is the best moment in the dungeon, and it's the safest one to build, because **your floor doesn't move and isn't swapped.** Two things have to be written down. The crack must be a thin picture laid over the floor, with nothing solid in it, and never a second, cracked floor put in the first one's place. The water must stop below the underside of the sheet, or you may be swimming while you stand on it | **Yes after a trial** |
| **6. The drain** | The water, or the molten sheet, goes down 18 metres | In 3 seconds (89) that's 420 units a second, six times the fastest we've read. It would look dropped and not drained. Give it 6 to 8 seconds from the top ring | **Yes, slower** |
| **7. You look down through it** | The kettles, the key, three dark shapes, and the giant's outline in a red floor | In these games the nearest see-through thing can hide the ones behind it (summary of a search, [one thread](https://forums.nexusmods.com/topic/497202-alpha-priorites), which I haven't opened). With the water gone and the red floor solid to the eye, there's only one clear thing in the way, so this view should work. The leeches "moving a little" (428) can't be still models. Leave them still | **Yes after a trial.** Do this one first |
| **8. You step on it while it's molten** | You should sink to the shins, burn, and be dead in 2.6 seconds | **Nothing in the design holds you up.** The orange disc has no floor in it (857), so you'd drop straight through into the water and look up at the sap from below. Put an unseen floor a hand's breadth under the surface at each ring while it rests there. While it's moving, a fall into it should be a dark screen and death | **Yes, once that's written in, and after a trial** |
| **9. You load a save made halfway** | Everything is already where it was going | The way Nchardak does it is right: it stops when you leave and jumps to its place when you return (*moving*, 163). A quest keeps the numbers (863) | **Yes after a trial** |

**What the plainer version is.** The water is black and solid to the eye. There's never more than one clear thing in front of another. The disc doesn't travel: it fades out at one ring and in at the next, behind a surge and a cloud of steam. You lose the pleasure of watching a floor climb the well. You keep the bridge, the two floors, the boat, the ninth cup and the drain under your feet, and it would still be a good dungeon.

### Have round 1's faults gone?

| | Fault | Now |
|---|---|---|
| 1 | The arch out of the pit was too low | **Gone.** It's two metres high. But it has no door, and that's a new fault (1 below) |
| 2 | The caught chain swung by itself | **Gone.** One model goes off and another comes on (864) |
| 3 | Held people couldn't be hurt | **Gone.** It's a slow now, and not a copy of Ash Shell. It still needs its trial: an attack that carries the body forward, a roll and a jump could all break it |
| 4 | The boat and the vine went through the leaning walls | **Gone.** The slot is straight, 6 metres wide and 2 deep, and the boat fits |
| 5 | The player stood on a boat while it was moved | **Gone.** Boats that never move are switched on and off. The count is wrong, though: its own list makes eight and it says seven (869). `plan.py` also has a ninth state, a boat knocked loose and lying under the sheet, and that has no model |
| 6 | The Old Drinker could die in the sap with the key | **Gone** |
| 7 | You could climb the pillar | **Only on paper.** See fault 2 below |
| 8 | A fall of six metres did no harm | **Gone.** Spikes at the bottom do it |

### New faults, in what's changed

1. **The openings that have no door.** With the pit full, 4 metres of water and sap stand against the arch (412), and there's nothing in it. It would run down to the top landing. The other reader found the same thing at the cell's doorway, at +13 with the water at +18, and I agree. *Cure:* a door in each, opening towards the water, like the rest.
2. **The pillar's skirts would fill the well.** One every metre and a half, "each half a metre wider than the last" (339), is about 16 skirts between 3 metres and the roof. The widest would stick out 8 metres on each side, and the necks of the well are under 16 metres across. *Cure:* every skirt sticks out half a metre from the stem, and all are the same. Then every disc has the same hole in it, too.
3. **You may never get out of the lower river (10 and 23).** The way back is up old taps on the wall (475), out of deep water. The climbing mod never starts while somebody is swimming (*promises*, section 5), and neither the text nor the map gives a shore. A player who falls in would be shut in for ever, and that's the one thing that isn't allowed. *Cure:* a shelf of rock at the foot of the taps, with a slope up to it out of the water.
4. **Nothing holds you up in molten sap.** That's step 8 above.
5. **What boiling water does to somebody is never said.** The hall puzzle needs 6 metres of it to be a wall. The coat, the ring and the flakes all make heat hurt less, so somebody could swim it. *Cure:* say that it kills as fast as the sap does, whatever you're wearing, and that the test leaves out anybody standing in the boat, whose keel touches it.
6. **The test for harm hits people who are standing safely.** It asks whether you're "in the well and within a metre and a half above" the sheet (861). The landing, the ledge and the gates are level with it, so its edge has to be drawn to leave them out.
7. **The spear zealot can take the floor from under you.** They pull red while you're in the well (432). If you're on the sheet, your floor melts, and that breaks the design's own promise that you never stand on anything while it changes. *Cure:* give it an order in time. The links rattle, the disc clouds for two seconds and is still a floor, and only then does it go. The design should also say that no chain works while a change is running. I couldn't find that anywhere.
8. **In stage three it can't strike the kettle as described.** We can only start three of this body's blows by order: the plain left, and the power swipe with either hand (*beasts*, `werewolfbeast`). The blow with both hands isn't one of them. *Cure:* use a power swipe on the kettle and on empty spots.

**Small ones.** The sheet left at the first ring is already in four pieces before the fight (673), and yet stage three drops four slabs from it: say which. The two late zealots are switched on "at the top of the road" (889), and that sends them past room 3's pit, which the player may have left full. Put them on the landing. "Nine red places" (900) has eight in its list. "No models that move by themselves" isn't true either: see the bill.

### Everything else that moves, listens or fights oddly

| What | Verdict | Why, and what the trial is |
|---|---|---|
| A chain that works something in its own room | **Yes after a trial** | Our tools write no such link yet (*moving*, 73 to 77). Everything waits for it |
| A leech bursting out of its rind | **Yes after a trial** | Dawnguard has creatures frozen in ice (*measured*, 496). Try one of ours in the pit's 6 by 6 metres |
| The leeches in the river | **Yes after a trial** | "As quick as you are" in water (475) hasn't been measured |
| The Old Drinker's dive | **Yes after a trial** | It has no movement for diving or heaving itself out. You'd see a lunge, a splash, nothing, a splash, and then it's there. Its health has to come across. *Plainer:* bubbles where the hump would be |
| The sap-crabs | **Yes. The crust only after a trial** | A blow that counts for a third is a new script. The lunge's record has no stagger of its own (*measured*, 1273), so it has to be added. *Plainer:* a lot of armour. I found no source for them starting sunk in the ground |
| Counts-the-Cups casting, and drinking | **Yes after a trial** | The design says so itself (893) |
| The gob lying on the floor | **Yes after a trial** | It copies a rune, and we've only read about runes. *Plainer:* it catches whoever it hits |
| The horn on red places | **Yes** in the plainer version, by using the place with the horn in hand. The shot is a trial | |
| Swinging logs, the drum, the log on a cord | **Yes after a trial** | Skyrim's own traps (*measured*, 326, 342 and 344) with new shapes on them. We've never put a new shape on a moving model. Whether two stay in step after a load is unknown |
| The kettles and slabs breaking when it walks through | **Yes after a trial** | A box a little bigger than each one |
| The three stages | **Yes after a trial** | It's already in the plan for the next big session. The hardest save is in the middle of a change |
| The floor that turns orange in the last fight | **Yes after a trial** | The real floor never changes and an orange skin fades in over it. That's sound |
| Rib to rib, 3 to 3.2 metres | **Yes after a trial** | Nobody has measured the jump |
| It goes to noises, blind | **Yes after a trial, and the least certain thing here** | Our notes say to send it to a set place and not to trust its hearing (`mechanics.md`, 296). The plainer version is a good fight |
| A zealot pulling a chain by order | **Yes after a trial** | *Plainer:* they only fight |
| The worm, slides, ropes, vine, bungs, lid, gutters | **Yes** | Switches and dark screens |
| How many fight at once, and how much is in view | **Yes** | Four at most, and one simple room. The only cost I'd watch is see-through things in front of one another, and that's step 7 |

"Four things made of known parts" (845) is fairer as nine: the well, holding, breaking things, the stages, the dive, going to noises, the lying gob, the crust, and people working the machine. The guide allows one or two in a dungeon. Four of the nine can go to their plainer version without hurting anything: the dive's hump, the lying gob, the crust, and the zealot who pulls the chain.

### The bill, counted again, room by room

These are my counts from the text, so take them as good to about one in ten.

| | The design | My count | What makes the difference |
|---|---|---|---|
| New models that are the place itself | 24 | **about 36** with sharing, 43 without | Bank 3. Upper road 4. Tapping room and pit 2. The well and its landing 9. Loft 3. The hole under the road 1. Cup stacks 2. Closet 1. Glass wall 1. The breach 1. Ribs and red floor 2. Den 1. Pipes 1. Gates and doors 3. Hall and trough 2. The slide 1. The basin 1. The chimney 1. Ninth cup and cupboard 2. Taps 1. A red patch 1. One round pot at several sizes, and one ring used three times, save about seven |
| New models that are switched or moved | 32 | **about 50** | The design's own list already comes to about 36. Missing from it: the pit's water, the vine, the log and beam before and after, the still drum, the bung, the hand of water on the floor, the hump, the lying gob, the shell round somebody's feet, the pipe before and after it's mended, the wheel, the kettles' rims, the tipped pot, the loose boat and the crack |
| New shapes on Skyrim's moving models | none | **3** | The swinging log, the drum and the log on a cord |
| New scripts | 12 | **about 18** | Missing: day and night, the pot and the kneel, the bungs' timer, the lid and its countdown, the Tap held for three seconds, and things that are switched when you come near |
| Records of creatures | 10 | **12** | The zealot with a spear and the one with a bow. If the worm is a still model, it's 11 |
| New things to hold or wear | 6 | **6, and about 7 small ones** | The coat, the last skin, a cup of raw sap and four keys |
| Work on our tools | 1 | **1** | The lever |
| Plugins | none | **none** | |

**What could be cut without hurting it:**

- The hump in the trough. Bubbles do it.
- The gold running along the floor. The plug just fades.
- Day and night in the well.
- The crabs' crust. Armour does it.
- The gob that lies on the floor. A straight hit still holds.
- The ring of splashes in the last fight.
- The worm's second pose.
- A different log for each log trap. One log serves all three.
- Separate pieces for slabs, kettles and the sheet. One heap of broken sap and one of bronze serve them all.

That brings it to **about 35 switched models and 13 scripts**. If more has to go, take the cupboard at the first ring and the chest in the river. **Never cut** the well, the drain under your feet or the boat left at a ring.

**What another dungeon could use:** the lever, the well (the Root Cistern and any drowned hall), things that break when they're walked into, the stages of a boss, holding somebody still, going to noises, and creatures that burst out of something.

### What to try first, in this order

1. A chain that works something in its own room.
2. **One disc and one round sheet of water at four heights.** *Look:* from above, from below and through a pane, with clear water and with black. *Move:* at 70, 105 and 210 units a second, and a drain at 6 to 8 seconds. *Stand:* on the hard sheet with water just under it, and in the molten one on the unseen floor. *Save* halfway. If only one trial is ever done, it should be this.
3. Harm that's switched on under somebody, and the jump between two ribs.
4. Holding a person and the giant while they attack, roll and jump.
5. The change of stage, with one enormous blow and a save in the middle.
6. The giant through a kettle, then sent blind to a noise and made to swing at an empty spot.
7. The Old Drinker's dive.
8. The small ones: a leech out of its rind, two logs in step after a load, a leech swimming, and a log's shape on a moving trap.

## What I did about round 2 (the designer, 2026-12-30)

It's a new building. The design is [design.md](design.md), what the player sees is [views.md](views.md), and the answers are [answers.md](answers.md). **`major.js` is still the first draft.** The version for playing follows when this has passed.

### The first reader's faults

| | Fault | What I did | Where |
|---|---|---|---|
| 1 | The hatch walks round the hardest puzzle | There's no hatch, and no way into the hall except over the Split. Every bolt, bar, gate and panel is a thing with two states in the plan. The only one-way links are falls, the chute, and two ways in during the last fight, each with its reason. I looked for ways round with everything open, with climbing and with swimming. None saves a puzzle | `answers.md`, "Ways round"; `model.py` |
| 2 | It's the Root Cistern again | The table came first this time. The building is a pitch pocket: a long bent cleft with a slope for a floor. No rings, no round shaft, no road winding round it. One job is the same (the hardest lock, which you said to keep), and one is half the same (a boss in stages) | Sections 2 and 3 |
| 3 | The water can't reach, and it floods | A table of heights for every setting, one of everything that runs, with where it comes from, how high it gets, where it goes and what happens when it stops. The spring could reach 19 and is asked for 17. Every opening below 18 has a door that opens towards the water. Nothing pours into the hall: a closed pipe heats the trough. The pit is gone. The plug's hole is a hand higher than the floor, so the sap doesn't follow the water. The spring ends up in the lower river, and you see it on your way home | Section 4 |
| 4 | Cold still water | Decided: you may swim. Each setting is in a table, with what you can reach and how you get out. The hall can't be reached, one secret is *for* swimmers, and there's always a slope or a ramp | Section 4 |
| 5 | The horn's law is broken in two places | It holds everywhere now. A crab that's crusted with red is glued for good, which is a reward for thinking. On the red floor of the last fight it would hold for good too, and Listens-Below tears up the floor with it | Sections 6 (17) and 7 |
| 6 | Nothing to work out in the middle | The night gate. It's open only while the sheet's at its lowest and hard, and then it's *under* the sheet. Its best wrong answer gets to the last door. The round door doesn't open itself: it has a bar, and water behind it | `answers.md`, 3 |
| 7 | Too many leeches | One, and it's the second miniboss. Wasps, blind fish, and people are where the others were | Section 6 |
| 8 | How the zealots got past door 1 | It stood open when they came, and the floor was low. Section 1 has what happened, in order | Section 1 |
| | Two lengths | One: about two and a half hours | Sections 1 and 11 |
| | The heat that melts the plug | Nothing melts it. The worm breaks it from behind | Section 7 |
| | The gap over the slot | Measured on the squares: seven metres, and a boat of six and a half | `maps.txt` |
| | How Counts-the-Cups gets their fish | A door to the river, barred on their side. It's your short way afterwards | Sections 1 and 6 |
| | Why the sleeper's eyes are open | They weren't asleep. They were listening | Section 6 (11) |

**The marks under 9, and what you said would make each a 10.**

| | Was | What you asked for | What's there now |
|---|---|---|---|
| The idea | 8 | Its own building | A split between two rings of the wood. The sheet's a floor, a roof and a lid |
| Pull | 8 | Something new to want between the breach and the gate | Lamplight and somebody counting behind bars, seen from above from the start. A light behind the wall that gets quicker each time |
| The areas (9) | | A road that has changed when you walk back | The bright stretch and the store, each time |
| The challenge | 6 | Faults 1, 4 and 6 | Above. At random, the hardest is got in 0.05% of 30 moves and 1.5% of 120. The night gate in 0% and 1.2% |
| Enemies and bosses | 8 | Fewer leeches | One. Counts-the-Cups gives themself away by counting. The last fight has a slope and a shore |
| Traps and surprises | 8 | A surprise in the second half made by the well itself | The nest: your own hot water hatches it. And the drum, which somebody hears you stop |
| Making sense | 5 | The table of what runs | Two tables, and three cuts through the building |
| Pace and length | 7 | A thinking room, and one length | The bar room and the night gate. One figure |
| The story (9) | | How the zealots got in, and the eyes | Both |
| The reward (9) | | Two real places for the horn | Delta Ferry and Hixinoag, to be agreed |
| Being remembered | 7 | Its own building | Walking down underneath the floor that you've just stood on |

### The second reader's faults

| | Fault | What I did |
|---|---|---|
| 1 | Openings with no door | Every one has a door that opens towards the water |
| 2 | The pillar | Gone |
| 3 | The lower river | A shelf of rock with a slope, a stair, and pegs |
| 4 | Nothing holds you up in molten sap | An unseen floor a hand under the surface while it rests, and 2.6 seconds. If you fall in while it's moving, a dark screen |
| 5 | Boiling water | It kills as fast as the sap, whatever you're wearing. The boat's out of it |
| 6 | The harm reaches people who are safe | The landing, the ramp and the doorsteps are left out of the zone |
| 7 | A zealot takes your floor away | Nobody but you touches a chain. And no chain works while something's moving |
| 8 | Blows that can't be ordered | The last stage uses the power swipe and the backhand, never both hands. *The backhand comes when you're behind it, as in its record* |
| Small | Slabs or a sheet; the two late zealots; the count of red places; moving models | The whole sheet comes down as heaps. They're switched on in the store. Red places are listed job by job. Three are counted as moving |
| | The sheet's half a metre | It's a metre, and the husks and kettles stick out of its underside, on purpose, where you'll see them |
| | The crack; the water under your feet; the drain's speed; the boats | A thin picture; it stops below the underside; eight seconds; five, all one model |

**The bill.** 30 models that are the place, 30 that are switched or moved (3 of them on Skyrim's moving models), 12 scripts, 11 creatures, no plugin. All nine of your cuts are in, and so are the two that you kept in reserve. They're counted line by line in section 12, with what goes next if more has to.

**What I'm least sure of.** How the edge of the sheet looks where it slides along a slope. It's in the first trial of the sheet. Next, a person who attacks in a set order. Both have a plainer version.

## Loop 1, round 3: is the design good? (a fresh reader, 2026-12-30)

**It doesn't pass.** The new building is much the best version so far, and most of round 2's faults have gone. But the hardest puzzle has a shorter answer that the design's own words allow. Two of the last boss's three stages can be won from far off without being touched. The answer to the other stage needs the player to get past somebody who fills the cleft. And nobody can get into the dry cupboard. Three of the eleven marks are under 8 because of these and the water, and the cures are mostly small.

**How I read it.** I read `views.md` alone and wrote a plan for each puzzle. Then I opened `answers.md`, and then the guide, the owner's words, the record and the design. I left out section 2 of the design. I wrote my marks and my own comparison before I opened section 2 or this file. One thing wasn't quite cold: the design's sections 12 to 14 say a little about what round 2 asked for. I ran the plan checker (no fault, 31,416 states). I also ran the solver in `model.py` on a copy, with one link added at a time.

### How far my first plans got, from the views alone

| Puzzle | What I'd have tried first | How far it got | What it cost, and was being wrong fun? |
|---|---|---|---|
| 1. First sight | Walk out on the sheet, try the key and the ring, come back, pull red | As the design expects | Nothing. A good opening |
| 2a. The key | Melt it, set it at the top, walk to the ring, pull it, come down underneath | **All the way.** I saw that letting it down would bury the key | Nothing. The wrong answer (seeing the key through your new floor) would have been fun, and I'd have liked to fall for it |
| 2b. The low door | Fetch the sheet from 18, bring it down to 6 | **All the way** | Nothing |
| 3. The night gate | Sheet hard at 6, pull the ring from on top, the low door, the road, the round door | **All the way,** the ring included. "A second door that opens towards you" told me that the water had to go | Nothing. The best wrong answer is a very good one, and the views give it away |
| 4. The hall | Steam at 11, and walk over on the floating boat. If it tips, stick the boat at 12 first, then red, then black, and walk over | **I don't know, and the design doesn't say.** Neither try is in `answers.md`. See fault 1 | |
| 5. The ninth cup | 18 less eight and a half is nine and a half, so tie the boat and take the sheet to 6 | **All the way** | Nothing. A lovely answer. Giving the line's length makes it a sum |
| 6. The dry cupboard | A high sheet, cold water under it, swim up into the trapped air | Into the shaft. I'd written down, "climbing doesn't start in water: how do I get out?" There's no answer (fault 4) | |
| 7. The lid | Turn, let go, use the horn on the axle | It fails once, and the reason is plain | One turn of the wheel. Yes, it was fun |

So a careful reader of the views gets five of the seven at the first go. A reader argues longer than a player does, and everything is laid out on one page here, so this is harsher than play would be. But the guide wants the first good plan to fail late, and for me it only did so once.

### Is it the worked example again?

This is my own table, made from every row of the Root Cistern before I saw the designer's.

| Job in the Root Cistern | Where I found it here | The same? |
|---|---|---|
| One tall space in the middle, with a liquid set at three fixed heights and a drain that empties it, and doors at each height | The Split: 6, 12 and 18, and the plug | **Yes** |
| The hardest lock: one place needs two settings that can't both be had, and something left behind answers one of them | The hall and the boat | **Yes.** Every reader has said to keep it |
| You arrive at the top and look down through something clear, 16 metres, to where you're going | You arrive at 18, and the red floor is below, with a face in it that you see from the sheet | I wrote "yes" when I was cold. **Half,** now that I've read the designer's reasons: you look across first, and what you want hangs above |
| The boss: a huge creature in three stages, and the floor turns to liquid between two of them | Listens-Below | Half. The guide asks for the stages |
| Changing the water wakes what was asleep in the mud | The husks, the nest, the Old Drinker | Half |
| On the emptied bottom, a crab gets up from among the bones | The first walk on the red floor, and the wasps | Half |
| Three low stones that stop her tail | Three fins that stop a chase and a spit | A small likeness |
| A lever inside, so that nobody's shut in | The plug's second handle | A small likeness |
| The item and how it's won, the keys, both minibosses, how the player fights, the way out, the sound, the light, the people | | No |

**Two are the same, and four are half the same.** That's under the guide's three, so I don't count it as a serious fault. It's close, though. The designer's table leaves out the plainest likeness of all: it compares "how the machine is read", and never says that both are a liquid at three heights with a drain. That row should go in. The slope, the walk underneath and the people make it feel like another place.

### Following what runs

| What | Where it goes wrong |
|---|---|
| **The hot spring** (at -2, and could reach 19) | The red chain opens its pipe, and it rises to 17. That works. The black chain "lets the water back by the pipe it came by" (line 127). A spring that can push up to 19 won't take water back from 17. It would go on filling. It needs another way out |
| **The same spring, in its own room** | It comes up in an open basin, in a room whose floor is at 0. Nothing says what stops a spring that could reach 19 from filling that room, whenever the red chain is shut |
| **The spring, once the lid is shut** | It goes "into the lower river" at -9 (line 156). The end says that the river outside is warm and has mist on it, and "that's where the spring has gone" (line 447). That river stands at 28. Water that could reach 19 and went to -9 can't warm it |
| **The lower river** | "On, underground", from -9. The guide says to say where water below the province's level really goes. It doesn't |
| **Molten sap** | "It never goes down the plug" (line 159). Then the floor of stage two is "the gold that was lying in the plug's throat" (line 399). Both can't be true. The sheet over your head is where all the sap is |
| **The dry cupboard's air** | Its light is "one crack" (line 207). A crack in the roof would let the air out, and it would fill |
| The cold water, the trough's closed pipe, the drum's water, the plug | Followed, and they work. *Stop the drum:* the water runs past. *Empty the Split:* the trough sets, and the doors are free |

**Hatches, bolts and gates, left open for good.** I went through the low door, the round door, the river door, the wide gate, the bronze door, the lid's chute and the ninth cup's panel. None of them saves a puzzle once it's open. The hatch of round 2 is gone.

### Rules broken

1. **A puzzle has to be solved, with no way round it (section 1). Serious.** Line 528, "Somebody on the boat stands above both", and the views, "one end by the wide gate's ramp and the other by the hall's doorstep, wherever the sheet is". See fault 1.
2. **"In each stage, stand as far off as the room allows with a bow or a spell... There's nowhere that somebody can stand for the whole fight and shoot" (section 9). Serious.** Lines 411 and 439, and stage three's table. See fault 2.
3. **Anything big has to fit where it goes, and the boss's room is built for the boss (sections 9 and 13). Serious.** Line 397 against the squares in `maps.txt`. See fault 3.
4. **Getting out of water: "every pool that they can fall into has steps, a ramp or a shore" (section 14). Serious for the room, though it's a secret.** `answers.md`, "Swim down the wall, into the shaft and up". See fault 4.
5. **Follow water the whole way, with a height at each point (section 1). Moderate.** The table above.
6. **Write each link from what the machinery does, "never from the answer you had in mind" (section 14). Moderate.** `model.py` refuses the boat whenever the sheet is molten at 12, and gives no reason. It also gives, as the reason for a one-way link at the slope's foot in the last fight, "a drop of three metres... the red floor there has gone". Stages one and two are fought up and down that very place.
7. **What's said in one place is true in the others (section 14). Small.** The Split is "about six wide" in the views, "seven" in the seven answers, "5 to 10" in the table, and four or five on the squares.

**Checked one at a time, and kept:** the danger band and its figures; the length; the short way out; traps that can be spotted and are hard to; ambushes; beds and potions; who made each trap and how they got past; nobody shut in (the checker, with climbs); cover decided everywhere; a stage-by-stage boss with cover in the first stage, a tool in the last, and a reason for bareness in the second; bosses who can't be skipped; an item of our own with more than four uses, two of which change the machine; changes near enough and quick enough to the chains; no smoke (it's steam, and it hides nothing that matters); no draugr; nothing levelled; no copied item; the record used whole, with its seven zealots, three voriplasm, chest, skin and snares; nothing in the owner's rulings or the review rows that says otherwise.

### Does it do what this kind is for?

**Yes, nearly.** The building is one machine, you think about it from the first landing to the last fight, and the item changes it. What stops a plain yes is that the puzzle everything builds up to may take two pulls, and that the boss's best ideas can be stood back from.

### Every boss, run at and shot at

| Who | Run straight at them | Stand far off and shoot |
|---|---|---|
| Counts-the-Cups | Fine. Two cuts, a thrust and the five | **No answer.** "If you leave they don't follow. They go back to one." So shoot from the passage, or from the river door. Nine arrows, about 15 seconds |
| The Old Drinker | Fine. It bites and drinks | Answered. It goes under and comes out beside you, and if you leave it heals |
| Listens-Below, stage one | About two seconds from the bronze door. They turn at eight metres, and nothing is spoilt | Answered. They run at you, and up on the slope you've nowhere to go. *But* before they turn "you have as long as you like". Say that an arrow turns them as well |
| Stage two | Punished, as it should be: 22 a second at half speed | **No answer.** The slope is about 37 metres long. The spit goes 12, and the wave comes 6 metres in. With your sheet at 18 or already down, you can stand 30 metres up it (about 25 with the sheet at 12). They come out for you, and three seconds later their own floor holds them for four and a half. The design gives no speed for them. At a player's run that's 16 metres, so they never arrive. "They come up for you, and that's the answer" is what the archer wanted |
| Stage three | Good. They hear you run, and swing | **No answer.** They *walk* to the noise. The knot and the slope are over 50 metres from end to end. An archer needs 14 arrows, and that's 24 seconds. At the design's own walk of 1.1 metres a second they've come 26 metres. Then you run past, and do it again |

### Marks

| | Mark | What shows it | What would make it a 10 |
|---|---|---|---|
| The idea | 9 | "Then it's your floor. Or your roof." One sentence, true, and only here. A pitch pocket between two rings of the wood is a fine place for it | The spring's water making sense from end to end |
| Pull | 8 | A key in a ceiling, lamplight and counting behind bars, a boat in glass, a light behind a wall that beats quicker each time | Something in the closet or the breach that you'd want for itself. From the store to the hall you're mostly fetching a key |
| The areas | 8 | The slope against the level sheet; the maze of cups; the breach; the tapping room full of sun. The table in section 5 differs down every column | The low road is walked three times, and on the third walk only the beat of a light has changed. Give the third walk something to do |
| The challenge | 6 | The night gate and its best wrong answer are excellent. The ninth cup is lovely. But the hall may be two pulls long, and five of the seven fell to my first plan | Fault 1 cured, and less said in the views about the inner door and the length of the line |
| Enemies and bosses | 6 | Somebody who counts, a leech whose trough is its road, a boss caught by your own rule about sap. The best set of ideas yet. But three of the five fights have no answer to a bow, and the slope trick doesn't fit in the cleft | Faults 2 and 3 cured |
| Traps and surprises | 8 | The nest that your own hot water hatches. The quiet after the drum. The skin that doesn't clatter | One more surprise in the hall or the spring house that isn't a creature |
| Making sense | 6 | "If you can see through it, you can walk on it" holds everywhere. The spring, the river, the plug's gold and the cupboard don't | The table of what runs put right |
| Pace and length | 8 | The rests at 3 and 9, and the silence after the lid. The two and a half hours add up | A shorter third walk of the low road |
| The story and the people | 9 | The key's in the ceiling because somebody put it there, for a reason that breaks your heart. The scorch marks, the shoes, cup 4,031 | Counts-the-Cups saying one thing that sends you to look into the red floor before the end |
| The reward and the end | 8 | The horn, the skin as a choice, forty heartbeats in the dark | The last two stages being fights for all three builds |
| Being remembered | 8 | Standing on the floor while the light sinks away under it, and then walking underneath | A hardest puzzle that people tell each other about because it beat them |

### Faults, worst first

1. **The hall has a shorter answer that nobody has ruled out.** Stick the boat at 12. *Red:* boiling water and the sheet go to the top, and the boat stays. *Black:* boiling water stands at 11, and the sheet comes back to 12, molten, round the boat. The trough is hot, and the boat reaches from the ramp to the doorstep. Walk over it. There's no cold, no ring and no second floor. I let that one crossing be open in a copy of the model. The answer drops from 18 moves to 13, and from ten pulls to seven, only two of them after the sticking. **It may be worse than that.** With the boat loose, *red, red, red, black* brings the same boiling water to 11 with the boat floating at 12, and "wherever the sheet is" its ends touch both sides. That takes 7 moves and no horn at all. The build table's own line says that somebody on the boat is safe from both.
   *Cure: a small change, but it has to be a true one that the player can see.* A loose boat could tip and throw you, and the views should show it rocking when it floats. For the boat that's stuck, the sheet has to bury it or burn it: for example, it's stuck low, and the molten sap comes in over its side. Then put both tries in `answers.md`. They'd be the best wrong answers in the dungeon.
2. **Stages two and three are beaten by standing far off, and so is Counts-the-Cups.** *Cure: small changes, but design each one.* In stage two, something has to reach the upper slope, or make it a bad place to stay. The ceiling is already "cracking for some time", so its pieces could fall wherever somebody stands still. In stage three, let them *run* at a bowstring, or throw what they tore up at it. In the den, they could shut the inner door, or go back to full health as the leech does.
3. **Stage one's answer doesn't fit in the cleft.** The way to win is to go up the slope, "let them follow, and go past". The body is 4.2 metres wide by the measured list. On the squares, the cleft above the knot is four or five metres wide. There's no room to pass, and it may not fit up there at all. *Cure: a small change to the plan.* Make the first 20 metres of the slope at least ten metres wide, and narrow it above that. It would look better as well, and it would keep the giant off the top.
4. **Nobody can get into the dry cupboard.** The water stops a metre up the shaft, at about seven and a half metres. The room's floor is at 13. The shaft is "too smooth to climb", and climbing never starts from water. So you float in the dark with the prize five metres above you. *Cure: small.* Put the ledge just above the waterline, with a slope up to it, or give the children a ladder that starts under the water. Take away the crack of light.
5. **The spring and the rivers don't obey their heights.** See the table. *Cure: small.* Give the black chain a drain of its own to the lower river. Give the basin an overflow that you can see. Bring the spring out somewhere lower than 19 that you pass on the way home. Say where the lower river comes out. Take stage two's gold from the sheet.
6. **The plan says that the slope's foot has fallen away in the last fight, and the text fights over it.** *Cure: small.* If it's there only to keep a climber out, give another reason.
7. **Small ones.** The four widths of the Split. An arrow before they turn round. The row that's missing from the comparison.

### Have the last round's faults gone?

| | Fault | Now |
|---|---|---|
| 1 | The hatch walks round the hardest puzzle | The hatch has gone. **Another way round has come in,** by the boat itself (fault 1) |
| 2 | It's the Root Cistern again | Gone, though it's close. Two whole likenesses, and one of them isn't in the designer's table |
| 3 | The water can't reach, and it floods | Mostly gone. Every opening has a door, and nothing pours into the hall. The spring's way back and its way out are still wrong |
| 4 | Cold, still water | Gone. Every setting is decided, and there's a shore or a ramp each time. Only the cupboard's far end is missing |
| 5 | The horn's law | Gone. Gluing a crab for good is a real reward |
| 6 | Nothing to work out in the middle | Gone. The night gate is the best thing that's been added |
| 7 | Too many leeches | Gone |
| 8 | The small ones | Gone, except where the spring goes |

**The challenge was given 6 in both earlier rounds, and it's 6 again.** The guide says to stop polishing then. I don't think that the idea is wrong. In the last two rounds the hardest puzzle has been undone by one thing that its designer hadn't tried, and not by being dull. What needs to change is the check: every place where a link is refused in `model.py` should have a reason beside it that a player could see.

### What to keep

- The slope against the level sheet, and that you always know how high it is.
- The key in the ceiling, and the ring that you can only pull while you stand on a hard floor.
- The night gate, with its bar that lifts and its door that won't move.
- The boat that you leave behind, and the line that goes tight with a crack.
- Somebody who counts. The kettles. Sap that sets on the boss's own legs.
- The nest, and the quiet after the drum.
- Counts-the-Cups, the whole story of who poured it, and the worm in the wall.

### For the guide

- **A checker's "no" needs a reason as much as its "yes".** Section 14 says to write each link from what the machinery does. It should also say: *wherever the plan refuses a crossing that looks possible, write what the player would see stop them.* This is the second round running in which the hardest puzzle has had a way round, and this time the checker was told "no" and believed it.
- **"Where could somebody stand and shoot?" should be answered in metres and seconds,** for each stage: how long the room is, how far each attack reaches, how fast the boss comes, and how many arrows that is. This design has a paragraph on it, and the paragraph is wrong.
- **Measure the boss against the narrowest part of the room that its best trick needs,** its width as well as its height.
- **A spring has one height, and it works both ways.** If it can push water up to a place, that water won't run back down the same pipe.
- **The designer's view for the cold reader gives away more than they think.** Read each line of it and ask, "Would somebody standing there have noticed this, or have I told them that it matters?"

## Loop 1, round 3: Can we build it? (the second reader, 2026-12-30)

**Not as it's drawn. Yes, once nine things are put right on paper, and it still needs no plugin of our own.** The new building suits the sap better than the well did, and the sheet itself works in a sloping split. What goes wrong is round its edges: the doors it lies against, the boat, the water's own shape, and a few heights. Three of last round's faults are only half gone.

I read `design.md`, `answers.md`, `views.md`, `model.py`, `plan.py` and the maps. I measured the squares with a small program of my own. The plan checker passes (31,416 states), and `plan.py` makes the same files again. I've tried nothing in the game. Numbers in brackets are lines of `design.md`. *Moving* is `docs/research/skyrim/moving-things.md`, *measured* is `docs/research/dungeon-design/v2/skyrim-measured.md`, *promises* is `docs/research/skyrim/minor-place-promises.md`, and *beasts* is `docs/research/dungeon-design/v2/skyrim-measured-beasts.jsonl`.

### Does the sap still work in a sloping split?

**Yes. One shape does for all the heights.** In `plan.py` the Split has the same outline at every height, because its walls go straight up (`split(x)` never asks for a height). Only the slope cuts the sheet shorter as it goes down, and the part that's cut off is inside the wood. I looked for any room that shares a square with that outline, and there's none, so the hidden end never comes out in a stair or a lobby.

| Question | Answer | Verdict |
|---|---|---|
| **How many shapes?** | One outline, made into five models: the clear sheet, the first clear sheet with its things, the orange sheet, the black water, and an unseen floor that holds you up in molten sap. The design has the first four and forgets to count the fifth. The water also has to be in pieces (fault 3) | **Yes** |
| **Where it meets the walls** | The lip of red drips stands out half a metre at each height (150), and that hides the join. It only works if the walls between 5 and 18 metres are plumb, to well under half a metre. A wall that bulges like real wood would show a gap, or cut into the sheet. *Write that down for whoever models it.* Above 19 metres the walls can do what they like | **Yes** |
| **Where it meets the slope** | A flat thing goes into a slope of 28 degrees and makes a hard, straight line about six metres long. Since the sheet's a metre thick, its underside meets the wood 1.9 metres before its top does, so you'd see a clear wedge. *Cure:* one strip of old red drips, laid across the slope at each resting height. While the sheet moves the line is bare, and steam has to follow it | **Yes after a trial** |
| **At the top height** | The slope flattens out at exactly 18 metres for the last two metres (x 60 and 61), and the sheet's top is at 18 too. Two surfaces at one height flicker. *Cure:* end the sheet where the slope ends, or set it a finger lower | **Yes** |
| **Under it** | The water's top (5, 11, 17) is exactly the sheet's underside. Line 529 says that it stops below, but the table of heights (141 to 146) doesn't. *Cure:* take a hand off the water | **Yes** |
| **At the bottom** | It lies half a metre deep on the red floor. That's where it breaks: see faults 1 and 2 | **Not as drawn** |
| **Looking down through it** | On arriving you look through the clear sheet at a clear red floor with somebody under it. That's two see-through things in line, and line 529 promises never more than one. *Cure:* the red floor is solid to the eye, with the outline painted in it. The clear one is switched on when you're down there | **Yes after a trial** |
| **How fast** | Six metres in six seconds is 70 units a second, and Wyrmstooth's flooding room does that (*measured*, 1140). When the sheet has to melt first, two of the six seconds are gone, and it's 105. The drain is about 150. Both speeds are in trial 2 | **Yes after a trial** |
| **Saving halfway** | As Nchardak does it (*moving*, section 5) | **Yes after a trial** |

### Have round 2's faults gone?

| | Fault | Now |
|---|---|---|
| 1 | Openings with no door | **Gone,** but the new doors can't all open (faults 1 and 5 below) |
| 2 | The pillar's skirts | **Gone** with the pillar |
| 3 | No way out of the lower river | **Half gone.** There's a shelf with a slope to it. The way up from there is still pegs, or a door that's barred on the far side (fault 6) |
| 4 | Nothing holds you up in molten sap | **Gone.** The floor's in the design. It isn't in the bill |
| 5 | What boiling water does | **Gone** |
| 6 | The harm hits people who are safe | **Gone on paper.** The Split bends, so the zone is several boxes and not one |
| 7 | A zealot takes your floor away | **Gone** |
| 8 | Blows that can't be ordered | **Half gone.** The blow with both hands has left the last stage. The backhand is wrong in a new way (fault 8) |
| Small | The sheet's thickness, the crack, the drain's speed, the zealots, the red places | **Gone.** The boats are five, as it says, but the one at the bottom is inside the slope (fault 2) |
| Round 1, no. 4 | The boat goes through the walls | **It's back** (fault 2) |

### New faults, worst first

1. **Somebody can be shut in for ever.** Every door at the bottom opens *into* the Split (148). When the sheet's at its lowest, half a metre of hard sap lies against them, and a door can't swing into that. The plan says that it can (`model.py`, line 82). I took those two ways out of the plan and played it again: 16 states are then shut in, all of them in the spring house (17), after the chute. *Cure:* raise the sills of the bronze door and the round door to just above the sheet's top, half a metre and a bit, with a step down to the red floor.
2. **The boat doesn't fit.** It's 6.5 metres long, and it lies across the Split at x 29 to 31, where the Split is 5.9 metres wide, and 4.9 between the lips. The seven metres in the last reply are from doorway to doorway, and those doorways are only there at 12. At 18 and at 6 both its ends are in the wood. When the sheet's at the bottom the boat is at half a metre, and the slope there is at 2.4, so it's under the ground. *Cure:* cut a straight slot in both walls, three metres wide and half a metre deep, from the slope up to 19 metres, with no lips in it, so that the boat's ends ride in it. Then the gap stays seven metres, and the outline still doesn't change with height. The sills at 12 have to stand out, so that nobody climbs up the slot. For the bottom, let the boat lie tilted on the slope where it is, and lift off again when the sheet comes by.
3. **One sheet of water can't have this shape.** Our own tool for shaped water needs an outline that can be seen whole from one point, and stops if it can't (`tools/newart/still.py`, 475 to 482). I tried points all over this one, and none sees it all. The part that makes you swim is a plain box in the model (`still.py`, 497). One box round the whole bend would also cover the lobby, the ninth cup and part of the boat shed, and people standing in there would be swimming. *Cure:* three sheets of water that move together, one for the knot and two for the cleft, each with a box that stays inside the walls. **Yes after a trial.**
4. **Four heights are wrong.**
   - *The lower river has nowhere to go.* The river outside is at 28, and that's the water level of the whole province. The lower river's at -9, which is 37 metres below it, and the design says only "on, underground" (161). The guide says that has to be answered. The spring goes there too, and yet at the end the river outside is warm (447). Water at -9 can't get up to 28, and neither can a spring that reaches 19. *Cure:* say what takes it, and let the player see the mist somewhere low instead.
   - *Water won't go back down the spring's pipe.* The spring pushes up to 19, so water at 17 doesn't run back into it when you pull black (127) or grey. *Cure:* an overflow of its own to the lower river. Nothing changes for the player.
   - *The dry cupboard can't be reached.* The stain, and so the water, stops a metre up the shaft, at about 7.5 metres (`views.md`, part 6). The cupboard's floor is at 13. That's five and a half metres of smooth shaft, straight out of the water, and climbing never starts while you're swimming (*promises*, 71). The shaft is outside the Split's outline as well, so it has no water in it at all. *Cure:* put the cupboard's floor at 8 with a ramp down into the water, and give the shaft a small sheet of water of its own.
   - *The lower river has no depth.* Its water and its bed are both at -9. The drop to it is thirteen and a half metres, which costs 170 health if the water doesn't break it, and our notes ask for three metres of water at least (*promises*, 74 and 75). *Cure:* put the bed at -12 or lower. The shaft that the fall comes down, from 28 to 11, isn't in the plan either.
5. **The lobby's door is in the way of the sheet at 12.** The door goes from 9 to 11.5 metres, and the sheet's underside is at 11, so the leaf hits it. Just inside there are 1.7 metres between the slope and the sheet, and nobody gets through less than 1.8. *Cure:* put the lobby at 8, move its door two metres west, and make its stair two metres longer.
6. **Pegs aren't a way out.** The climbing mod can't be relied on for rungs (*promises*, 71), and pegs are the only way out of the hole under the road (262), and out of the lower river until the den's bar is lifted. The rope up to the boat (`answers.md`, part 5) is the same thing again. *Cure:* rough walls that lean back, which it does climb, or a place that you use, with a dark screen. Sirenroot slides the player along a fixed line, too (*measured*, 1127).
7. **The last fight's room is two different rooms.** The text has them running up and down the slope and on over the red floor (394). The plan has a drop of three metres between the two, and no way back up (`model.py`, line 81). They can't cross that, and where a creature can walk is fixed when the room is built. *Cure:* the floor cracks and sinks by a hand, and there's no trench. Then the slope belongs in the plan as part of the fight, with the lobby's door shut.
   There's also a place to stand and shoot, though the design says that there isn't (439). They're 3.8 metres tall at rest. Under a sheet at 12 or at 18 there are nearly four metres of slope at the top where you fit and they don't, and they reach 2.1. *Cure:* they spit at anybody who stands there. And a sheet at 6 doesn't come down because of "the heat" (384): by the design's own third rule only hot water melts it. *Cure:* the wheel won't turn until the sheet's at 12 or higher.
8. **The backhand is for people in front.** The last stage uses it on whoever is behind them (429), and the last reply says that its record has it so. It doesn't: it's at 0 degrees, straight ahead, with an arc of 50 (*beasts*, `ArgonianBehemothRace`). It isn't one of the three blows that can be started by order, either (*measured*, 1445). *Cure:* set the angle to 180 on our own copy, as the giant's blow to the back is, and try it. *Plainer:* they turn round and use a power swipe.
9. **The chute is a shaft.** It's two metres by one and ten high, from a floor at 12 to a floor at 0. That fall costs 100 health, and the text says nothing of it (324). *Cure:* a dark screen, or a real slide with room for it in the plan.

**Small ones.** The doorways of the loft, the hall, the lobby and the bar room stop one or two squares short of the Split on the maps. Say what hot water does to wasps that are still alive in the knot. Say where a companion waits, since only you can walk on the sheet. The chains need a model of our own, because Skyrim's pull chain is Nordic.

### Everything else that moves, listens or fights oddly

| What | Verdict | Why, and what the trial is |
|---|---|---|
| A chain that works something in its own room | **Yes after a trial** | Our tools still refuse it (`tools/questform/rules.py`, 1108 to 1117). Everything waits for it |
| The night gate and its arm | **Yes** | Two settings, and the numbers decide |
| Wasps | **Yes after a trial** | A chaurus hunter in a cocoon is Skyrim's own (*measured*, 890 and 917), and *Cipactli* has the body with the dive. It's 1.1 metres long as it stands, so it's made two and a half times bigger. Try it on the lobby stair, two metres wide and three high |
| Counts-the-Cups | **Yes after a trial** | Quick cuts and several heavy blows can be started by order for people (*measured*, 1425). Whether they still throw in blows of their own is the trial |
| The Old Drinker | **Yes.** The dive after a trial | 4.8 by 1.6 metres, in a strip of three. The trough can be about a metre deep, no more, because its pipe is at 10.5 |
| The crabs, and glueing one | **Yes after a trial** | |
| The horn on a red place | **Yes** by using the place. The shot is a trial | |
| The slope that they can't stop on, and the sap that sets on their legs | **Yes after a trial** | Boxes, a stagger and the horn's own hold |
| One stage changed for the next | **Yes after a trial** | |
| Going to noises, blind | **Yes after a trial, and still the least certain** | It doesn't trust a creature's hearing, and that's right (`mechanics.md`, 296) |
| Logs, cord and drum | **Yes after a trial** | A new shape on a moving model |
| The ceiling, the wall, the worm, the lid, the nest, the voriplasm | **Yes** | Switches |
| How many fight, and how much is in view | **Yes** | Four at most. The Split is one simple room, 62 metres long |

"Known parts" (554) is six things and not four: add the person who attacks in order, and the dive. Both have a plainer version that's good enough.

### The bill, counted again, room by room

| | The design | My count | What makes the difference |
|---|---|---|---|
| New models that are the place | 30 | **37** | Its list does add up to 30. Missing: the taps (1), the clear wall of the bright stretch (1), a small square room for the closet, the book room and the bar room (1), pipes (1), a wooden door and the bronze one (2), and the strip of red drips along the shore (1) |
| New models that are switched or moved | 30 | **40, or 36** | Its list adds up to 30 too. Missing: the unseen floor in the molten sap (1), two more pieces of water (2), the cupboard's water (1), the nest with a hole in it (1), the hall's lid and chain (1), a pull chain and a bronze ring (2), the First Tap standing in the floor (1), the boat's hanging rope (1). It's 36 if the hall's lid is the spring's, the Tap is the dagger made bigger, the hole in the nest is a dark patch, and the rope is a held one |
| Of those, on Skyrim's moving models | 3 | **4** | The pull chain |
| New scripts | 12 | **14** | Missing: holding on for a time (the wheel and the Tap), and going up a rope or a wall by using it |
| Records of creatures | 11 | **10** | The worm's a still thing |
| Things to hold or wear | 5, and 5 small | **the same** | |
| Work on our tools | 1 | **1** | |
| Plugins | 0 | **0** | |

That's fair, and it's far closer than last time (24 and 32, against 36 and 50). **What another dungeon could use:** the chain, a sheet and water at fixed heights, holding somebody, the stages, going to noises, going up by using a place, and the wasps.

### What to try first, in this order

1. A chain that works something in its own room.
2. **The sheet over a slope,** with its water in three pieces. *Look* at the line where it meets the slope, with and without the strip of drips, and down through it at the red floor. *Move* it at 70, 105 and 150 units a second. *Stand* on it, and in it. *Swim* at each end of the water, and stand in the lobby next to it. *Save* halfway. If only one trial is ever done, it should be this.
3. Holding a person, a crab and the giant.
4. One stage changed for the next. Then the giant on the slope, and the backhand to the back.
5. The giant, blind, sent to a noise.
6. A person who attacks in order.
7. The dive, a wasp on a narrow stair, and a log's shape on a moving trap.

**The plainer version** is still the one from round 2, and it's nearly as good: the sheet fades out at one height and in at the next behind steam, so nobody ever sees its edge slide along the slope.


## What I did about round 3 (the designer, 2026-12-30)

The building, the story, the night gate and the ninth cup are kept. `design.md`, `views.md`, `answers.md`, `plan.json`, `maps.txt` and `plan.svg` are new for round 4, and `heights.py` is a new file. `major.js` and `major.play.txt` are still the first draft, and follow once this passes.

### Is it good?

| Fault | What I did |
|---|---|
| 1. Two short answers to the hall | **One fact shuts both.** The boat's now a flat raft on a rail, and it floats with its deck a hand under whatever carries it. Loose or stuck, molten sap that's round it is also over it. The shortest answer is 16 moves. Every crossing that's refused is in a list, with what the player sees, and the program lets each through in turn. The results are in `answers.md`: the raft walked on when it's awash would make it 5 or 11, a jump over the gap 12, and a trough that sets slowly 4 |
| 2. Standing far off beats three fights | Each boss has an answer in metres and seconds (section 7). Counts-the-Cups shuts the door on an archer in two seconds and starts again with full health. Stage one reaches anybody in six seconds, and spits where it doesn't fit. In stage two the gold gives them back 40 health a second for as long as they stand in it, so twelve spits against you. In stage three they're with you ten seconds after the first arrow, and shooting from the wide part and stepping aside is a real way to win |
| 3. Stage one's trick doesn't fit the cleft | The Split is eleven metres wide for the first eighteen of the slope. That's three metres and more beside a body of 4.2. What each blow does to somebody halfway past is written down |
| 4. Nobody can get into the dry cupboard | It's gone. Its knife hangs behind the drum |
| 5. The spring and the rivers | The spring stands at 0 and only heats a coil. All the water that rises comes from the marsh at 28, and all of it goes to the lower river at -9, which goes down to the hot rock and comes up in the marsh as warm pools. You wake in one. The molten sap can't go down the plug, because its rim is a hand high. Stage two's gold is your own sheet, which falls and melts |
| 6. The drop at the slope's foot | It's out of the model. The knot and the slope are one room in the last fight |
| 7. The small things | One width everywhere. An arrow turns them round. The missing row is in the table, and it says "yes, the same" |

### The marks

- **The pull:** the Small Share is in sight behind the drum from the first visit.
- **Areas, and the pace:** a right answer walks the low road twice. The walk back with the horn has the snare in the place where nothing happens, the drum, the closet and the two in the store.
- **Challenge:** four puzzles where there were seven. The night gate now needs nine acts: the first good plan fails at the last door, and the next one finds no ring to pull. The hall has four good plans that fail, each one step later than the last, and each where you can see why. `views.md` no longer says how long the line is, which patches are red, where the raft's collar could be stuck, or what a stain means. *I can't say that it beats a reader until one has tried.*
- **Traps:** the loop of chain in the hall, and the snare by the shoes. Neither's a creature.
- **Story:** Counts-the-Cups says "Go and look, when you go out. Down by the spike."
- **Likeness:** two the same, and I've let four halves stand.

### Can we build it?

| Fault | What I did |
|---|---|
| 1. Sap blocks the doors at the bottom | Their sills are at 0.6, and the sheet's top is at 0.5 at its lowest |
| 2. The boat doesn't fit | Five metres, on a rail, where the ramp and the pier are 5.5 apart and the Split is eleven wide |
| 3. The sheet and the water can't be one piece | Three pieces each. The water's in the plan, and nothing's in its way |
| 4. Four heights that couldn't be | One table, from one file. The river's bed is at -13, and its fall is in the plan |
| 5. The lobby | At 8, with a longer stair. The water shuts its door at 11 |
| 6. Pegs aren't a way out | A slope of rock out of the river that you walk up. The ropes and the chute are "use it, and the screen's dark" |
| 7. The last room | One room. The floor cracks and sinks a hand, and the doors swing shut and open from outside. Where they don't fit, they spit |
| 8. The backhand | It isn't used. They turn, and use a power swipe |
| 9. The chute | You sit down, it's dark, and you're there |
| The small ones | The water lies a hand below the sheet. The walls are plumb, and it's written down. Drips lie across the slope at each height. The red floor's changed for a clear one when you're down there. Several boxes for the heat. Every doorway reaches the Split. Hot water kills the wasps that you left. The pull chain is ours. *There are no companions in our game,* so nobody has to wait anywhere |

**The bill:** 35 fixed models, 35 switched, 13 scripts and 10 creatures, from 37, 40, 14 and 10.

**Still open.** "Made of known parts" is six things, and the guide allows two. Each has a plainer version. Nobody has measured whether a player can jump 5.5 metres, and if they can, the gap gets longer. How long a blow takes is still a guess.

## Loop 1, round 4: is the design good? (a fresh reader, 2026-12-30)

**It doesn't pass.** The night gate is now a very good puzzle, and most of round 3's faults have gone. But the hall can still be walked round, by running, and on the design's own times it can be done from the first save. The whole of the last boss can be shot from the spring house, where they don't fit. And one arrow into a kettle seems to win the last stage. Three marks are under 8. The cures are small.

**How I read it, and one thing I did wrong.** I read `views.md` alone and wrote a plan for each puzzle. Then I opened `answers.md`, the guide, the owner's words, the record and the design. **I printed the first half of `design.md` in one go, and the designer's comparison table (section 2) was in it, before I'd made my own.** So my table below isn't independent, and nobody should count it as a second opinion that agrees. That section also mentions what round 3's reader counted, and `list.md` describes the bosses. My marks were written before I opened this file or sections 13 to 15 of the design. I ran the plan checker on `plan.json` (no fault, 42,701 states) and everything else on copies.

### How far my first plans got, from the views alone

| Puzzle | What I wrote down | How far it got | What it cost, and was being wrong fun? |
|---|---|---|---|
| 1 and 2a. The key | Three reds, grey, walk out, the ring, and come down underneath | **All the way** | Nothing. I never met the wrong answer |
| 2b. The low door | Melt it again at the top, two blacks, grey | **All the way** | Nothing |
| 3. The night gate | Sheet hard at 6 with the arm held in it, empty the water by the chain that hangs from the lower ring, low door, road, round door | **It fails at the chain,** which ends nearly five metres over my head. I had seen that the water must go, and I hadn't thought of the raft | Only a look upward, for me. Somebody who forgets the water pays a hundred and fifty metres each way. **Yes, it was fun,** and the answer was better than I expected |
| 4. The hall, first | Lay it at 12, see the cold trough, go back, pull red, and run | I wrote "it melts under me". `answers.md` says the same. **By the design's own numbers it works** (fault 1) | |
| 4. The hall, second | Stick the raft at 12, take the sheet down to 6, pull red once, and race the water over the raft | `answers.md` doesn't have it. **It works too, just** (fault 1) | |
| 5. The lid | Hold the wheel, and gum the axle with the other hand | **All the way** | Nothing. It's rightly called a beat and not a puzzle |

I never found the designed answer to the hall. When I read it I liked it: every wrong plan in the table is one step short, and you can see which step.

**What the views told me that a player wouldn't have known:**

- Part 4 says "You need the trough hot, and you need to be standing in the hall". That's most of the thought, handed over. It also gives the pipe's height and where it runs, and "there's no room for a run at it".
- Part 2's table says that the sheet "goes where the water goes, a metre deep on top of it", and "ends in a shore on the slope". A player would see that, but only after several pulls.
- Part 3 says "that opens towards you" of the inner door. Round 3 said that this gives away the water, and it still does.
- *The other way about:* part 4 says that the horn only holds on old red crust, and never says that the rail has a red ring at each height. A player in the raft shed sees it (section 6, room 14). Add it, or the cold reader is worse off than the player.

### Is it the worked example again?

From every row of the Root Cistern, looked for anywhere in the building. It isn't independent, as I said above.

| Job in the Root Cistern | Where it is here | The same? |
|---|---|---|
| One tall space, a liquid at three set heights, a drain, doors at each height | The Split | **Yes** |
| The last lock: two things that can't both be had, and something you left answers one | The hall and the raft | **Yes** |
| You arrive high up and look over the liquid to where you're going | The landing | Half. You look across, and you can walk on it |
| The item is on a miniboss, and beating them gives it to you | Counts-the-Cups | Half. The crank is used on you, and the horn is refused |
| The item jams something that would spring back: the crank under the falling door | The horn on the lid's axle | Half. *This one isn't in the designer's table* |
| Something gets up on the emptied floor | The husks | Half |
| What you did with the machine wakes sleepers | The nest, the Old Drinker | Half |
| A second guardian in a half-wet room before the last way on | The Old Drinker | Half |
| The boss: huge, three stages, and the floor turns liquid and back | Listens-Below | Half. The guide asks for the stages |
| The shape, how it's read, the keys, the timed run, the breaking stones, the sockets worked in the fight, the way out, the people, the last scene | | No |

**Two whole and seven halves.** It's under three, so it isn't a serious fault. There's no room left, though: the next change mustn't add another.

### Following what runs

I followed the marsh water, the cold pipe, the spring, the trough's loop, the drum's water, the plug, the lower river and the molten sap, with the heights. **They all run downhill now, and each has somewhere to go.** When the spring's shut, red does nothing and the trough can't be heated again, and nothing needs either. When the drum's stopped the water goes past. When the Split is emptied the arm drops, the trough sets, and the bottom doors are free.

**One figure is wrong, and it matters.** `answers.md` says that from the chains to the pier takes fourteen seconds. The table of times gives fourteen for the *low door*, 70 metres off. On the plan's squares the pier is **35 metres from the red chain: 6.6 seconds at a run and 4.9 at a sprint.**

**Bolts and doors left open for good.** The round door, the river door, the panel, the wide gate and the low door save nobody a puzzle. **The bronze door does harm:** see fault 2.

### Ways round that I looked for

I added each to a copy of the model. As it stands: 20 moves for the night gate, 16 for the hall and 74 for the whole way.

| Way | Does it work? | The hall, and the whole way | What it leaves out |
|---|---|---|---|
| **Sheet hard at 12, the ring, red once (water at 5), red again, and run over the sheet** | **Yes.** "It melts only where hot water touches it. With air between them, nothing happens." The water needs six seconds to climb from 5 to 11, and till then the sheet is a floor. A sprint takes 4.9 | 9, and 51 | The drum, the scrapers' key, the wide gate, sticking the raft |
| **The same, from the very first save** | **Yes.** Ten moves from the landing, with no horn and no key | 10 | The same |
| **Run through the molten sap from the ramp to the pier** | **Yes.** "An unseen floor holds you... 2.6 seconds later you're dead... Get off sooner and it stops." The gap is 5.5 metres: one second at a run, and two even at half speed | 5, and 63 | Sticking the raft |
| **The same from the slope's shore** | **Yes, at a sprint.** Fourteen metres in 2.0 seconds. No gate key either. Four pulls and a dash | | As in the first row |
| **Raft stuck at 12, sheet molten at 6, red once, and race it over the raft** | **Just.** 38 metres is 5.4 seconds, and the sap closes over the deck at 5.8 | 11, and 69 | Nothing |
| Night gate: be in the passage behind it when the water drops | No. It's about a hundred metres from the ring, and the plug takes eight seconds | | |
| Night gate: open the round door before the flood | No. The water shuts it | | |
| Night gate: reach the hanging chain from the pier, the ramp or the slope | No. It's too far each time | | |
| Night gate: use the seconds before molten sap kills | No. It's thirty metres to the low door, and the bars are down | | |

**I found no way round the night gate.**

### Rules broken

1. **"A puzzle has to be solved. There's no way round it" (section 1). Serious.** Section 4: "Get off sooner and it stops", and rule 3 with the six seconds of a step. Fault 1.
2. **"There's nowhere that somebody can stand for the whole fight and shoot" (section 9). Serious.** Section 7: "each opens from the outside for somebody who's been outside", and `model.py`, `["17", "K", {"bronze": 1, "w": 0}]`, which is open both ways while they're awake. Fault 2.
3. **"When you get to hit back... and for how long" (section 9). Serious.** Section 7, stage three: "It rings again whenever it's hit, and *they* can't tell", beside "Open for 4.5 s". Fault 3.
4. **"Every timed move is worked out from the plan" (section 14). Moderate.** The fourteen seconds.
5. **"Made of known parts: one or two in a dungeon" (section 14).** The design counts six, and says so. That's for the other reader.

**Checked one at a time, and kept:** the band and its figures, the length, the short way out, traps that can be spotted, ambushes, who made each trap, nobody shut in, one-way walls, cover decided everywhere, the major boss's own cover, bosses who can't be skipped, stages that differ, an item of our own that changes the machine, keys, no smoke, no draugr, nothing levelled, the record used whole, and the list of other dungeons.

### Does it do what this kind is for?

**Nearly.** The whole building is one machine, the item changes it, and the last fight uses its laws. It isn't a plain yes while the puzzle that everything builds up to can be outrun.

### Every boss, run at and shot at

| Who | Run straight at them | Stand far off and shoot |
|---|---|---|
| Counts-the-Cups, 1,200 | 7 metres, 1.5 seconds. Nothing's spoilt | Answered. They cross 16 metres in three seconds, so two arrows (282 from hiding, then 141) or two or three double spells (198). From outside, the door shuts and they heal |
| The Old Drinker, 1,200 | Fine | Answered. One shot for each dive. From the book room it counts as leaving, and it heals. *Say so for the doorway* |
| Listens-Below, stage one, 1,900 | 9 metres, 1.7 seconds. **The slope isn't needed.** On the flat a warrior gets seven blows for each round of the four attacks, so four rounds win it | On the slope: answered, six seconds and three arrows. The high nook: answered, since two patches don't fit in it. **From the spring house: no answer.** 37 of its squares see the middle of the knot, from 9 to 19 metres. The doorway is three metres wide and three high, and they're 4.2 and 3.8. Step into line, shoot, step out. Fourteen arrows, 24 seconds |
| Stage two, 1,900 | Well answered. 22 a second, half speed, and they heal faster than you hurt them | **From the spring house: no answer.** Its sill is above the sap. An archer gains about 40 a second, so 48 seconds behind a door post. **From the top of the slope: weak.** There are 34 metres of slope to walk up and down between spits that you see coming. And on the squares the south corner at x 55 can't be seen from anywhere in the knot, one step from squares that see half of it. A mage with double spells gains 112 a second, which is 17 seconds, if the magicka lasts for thirteen of them |
| Stage three, 1,900 | Good. Running is what kills you | From the far end: answered, ten seconds and about five arrows. **From the spring house:** they run to the bowstring and stop at the wall. **With a kettle: no answer** (fault 3) |

**Blows from hiding aren't decided.** In stage three, creeping isn't heard at all. The guide gives a first arrow from hiding 282, so if every arrow at somebody blind counts as that, the stage is seven arrows and not fourteen. The design has to say what a blow from hiding does to them, a dagger's above all.

### Marks

| | Mark | What shows it | What would make it a 10 |
|---|---|---|---|
| The idea | 9 | "Then it's your floor. Or your roof." A pitch pocket between two rings of the wood, and a machine that a plumber made from the same law | Its own law holding in the hall |
| Pull | 8 | The key in the ceiling, lamplight and counting behind bars, the knife behind the blades, a light that beats quicker each time | A sight of the hall's sleeper from the Split, before you can reach it |
| The areas | 8 | The level sheet against the slope, the maze of cups, the breach, the tapping room full of sun. The columns of section 5 differ all the way down | The closet, the bar room, the book room and the shed are four small square rooms from one bay |
| The challenge | 7 | The night gate beat me at its last step but one, and the answer was better than mine. The hall's table of near misses is as good, but two or three of its "no"s aren't true | Fault 1 cured |
| Enemies and bosses | 7 | Counting to five; a leech whose trough is its road; the shore that sets on their legs; the ear | Faults 2 and 3, and a reason to need the slope in stage one |
| Traps and surprises | 8 | The shoes that have been moved. The nest that you hatch yourself. The loop of chain and the worn boards | Something in the spring house that isn't a creature |
| Making sense | 7 | Every height comes from one file, and the water finally goes somewhere. But molten sap both kills and lets you jog through it, and a kettle rings for four seconds and for ever | Faults 1, 3 and 4 |
| Pace and length | 8 | The quiet stretch that turns on you, and the silence after the lid. The third walk of the road earns its place now | Less to read in the last fight: three stages have fourteen rows |
| The story and the people | 9 | Why the key's in the ceiling. "Down by the spike. You'll want to hold a light to it." The numbered cups | Nothing that paper can show |
| The reward and the end | 8 | The last skin as a choice, forty heartbeats, the warm pool that you passed on the first day | A last stage that can't be won with one arrow |
| Being remembered | 9 | The light sinking away under your feet, and then walking underneath | A hall that people tell each other about because it beat them |

### Faults, worst first

1. **The hall can be outrun. Serious.** The table of ways round has four versions of it. The first is the plan that nearly everybody will try first, so it will be found in a day. `answers.md` answers it with "the sheet melts", and by rule 3 it hasn't yet. *Cure: a small change, and two facts do it.* **A chain has to be held down until the water has arrived, and if you let go it stops there.** Then nobody's running while anything moves, and both races are gone. **And molten sap at rest kills at once,** or within half a second, instead of 2.6. Then put the run into `answers.md` as a wrong try, correct the fourteen seconds, and let both be refused in `model.py` with what the player sees. Look at the wasps again, because the nest catches somebody who's holding a chain.
2. **The last boss can be shot from the spring house. Serious.** The design says that the door has swung shut and opens from outside. You *are* outside. *Cure: a small change.* The bronze door shuts behind you once you're over the sill and stays shut till they're beaten. Until you're over it, nothing in the knot can be hit. Write the link one way in the model.
3. **A kettle holds them for ever. Serious.** They hit it, it rings, they hit it again. With the First Tap pulled they don't spin round either, so that's 28 free blows after one arrow. Without it you step sideways after every second blow. *Cure: small.* Their fist flattens it. Three kettles, one opening each, and then you've only your own quiet.
4. **The kettles are under the gold. Moderate.** They lie on the red floor. In stage two half a metre of sap covers it, heavy things sink, and then it sets. So at stage three they're cast in amber, and so is the foot of the First Tap. *Cure: small.* They hang from the fins, or they're tall enough to stand clear, and the design says how tall.
5. **Stage two from the top, and stage one on the flat. Moderate.** The south corner gives an archer somewhere to hide, and nothing makes a warrior use the slope. *Cure: small.* Fill the corner in, or let the spit run down the slope. In stage one, let the flat openings give less.
6. **Blows from hiding on somebody blind. Moderate.** Decide the figure, and count the openings again.
7. **Small ones.** The horn's red ring on the rail isn't in the views. An arrow is 136 in section 7 and 141 in the guide. The likeness between the crank under the door and the horn on the axle isn't in the table.

### Have the last round's faults gone?

| | Round 3's fault | Now |
|---|---|---|
| 1 | Two short answers to the hall, over the boat | **Shut in the model, and not in the words.** The raft's awash, and you can still cross what covers it in one second |
| 2 | Three fights won from far off | Counts-the-Cups: gone. Stages two and three: gone from the slope's far end as round 3 put it, though stage two is still weak there. **Open again from the spring house** |
| 3 | The slope trick doesn't fit | Gone. The squares are ten wide as far as x 43, which leaves nearly three metres on each side |
| 4 | The dry cupboard | Gone |
| 5 | The spring and the rivers | Gone |
| 6 | The drop at the slope's foot | Gone |
| 7 | The small ones | Gone |

**The challenge has been given 6, 6, 6 and now 7.** The guide says to stop polishing after two. I still don't think that the idea is wrong: the night gate comes from the same idea, and it holds. But this is the third round running in which the hall was undone by something nobody had tried, and this time the "no" had a reason beside it and the reason wasn't true. If the hall is open again next round, change the hall and not its rules.

### What to keep

- The night gate, whole, with the bar that lifts, the water beads, the raft on its line and the ninth cup behind you.
- The hall's designed answer: your raft left under the ceiling that used to carry it.
- The shoes, the nest, the loop of chain.
- The shore that sets on them. The gold that climbs and stops where you can see it.
- One file for every height. The list of refused crossings.
- Counts-the-Cups, all of it.

### For the guide

- **A reason for a "no" has to be put in seconds.** "The sheet melts" and "it kills you" are true and don't stop anybody. Beside each refusal write how long the player has, and how long the crossing takes at a sprint.
- **A machine that takes time to move is a race.** For every change that takes more than a second or two, ask where somebody could be when it finishes.
- **Anything that kills "after so many seconds" is a floor for that long.** Measure how far a sprint goes in it.
- **When a boss's room has a door that you came in by, say what happens to somebody who fights from the doorway.** Check the boss against the door's width and height.
- **Look for loops in a boss's habits:** if what they do sets off the thing that made them do it, it never ends.
- **For a blind or sleeping boss, say what a blow from hiding does.**
- **The comparison table shouldn't be inside the design.** A reader who's told to read the design whole will see it before making their own, as I did. Put it in a file of its own.


## Loop 1, round 4: Can we build it? (the second reader, 2026-12-30)

**Not as it's drawn, but it's close.** All nine of the last round's faults have gone. The building, the sheet, the water and the heights can be built, with no plugin of our own. What still has to change is four things around the raft and the chain, and three lines of the table that promise more than we know. Each is a small change on paper.

I read `design.md`, `answers.md`, `views.md`, `heights.py`, `model.py` and `plan.py`. I ran everything on a copy. `plan.py` makes the same `plan.json`, `maps.txt` and `design.md` again, and `model.py` gives the figures in `answers.md`. The plan checker finds no fault in 42,701 states. I've tried nothing in the game. I had finished my own checks before I read the other reader's round 4, and I say where we agree. Numbers in brackets are lines of `design.md`. *Moving*, *measured*, *promises* and *beasts* are the same files as in round 3.

### Have the nine gone?

| | Fault | Now |
|---|---|---|
| 1 | Hard sap blocks the doors at the bottom | **Gone.** Every sill down there is at 0.6 in the plan, and the sheet's top is at 0.5. That includes the den, the bar room, the spring house and the hollow |
| 2 | The boat doesn't fit | **Gone.** By the formula in `plan.py` the walls at the raft stand 11 metres apart, at every height. The pier ends 5.5 metres from the south wall, and the raft is five. Aground at 3.7 matches the slope there. The lip of drips has to stop at the ramp, because half a metre of it would leave no play at all |
| 3 | One sheet of water can't have this shape | **Gone.** I cut the cleft in two near x 40, and each half can be seen whole from many points, which is what our water tool asks for (`tools/newart/still.py`). I laid the water's boxes over every room. They touch the pier and nothing else, and that's right |
| 4 | Four heights that couldn't be | **Gone.** Marsh 28, highest water 16.85, spring 0, lower river -9, its bed -13. The fall's shaft is in the plan. The cupboard is gone |
| 5 | The lobby's door hits the sheet | **Gone.** The door goes from 8 to 10.5, and the sheet's underside is at 11. You can stand upright from there to x 42 |
| 6 | Pegs aren't a way out | **Gone.** The two slopes out of the river are about 32 degrees, and the lower one starts under water. Ropes are "use it, and the screen's dark" |
| 7 | The last room is two rooms | **Gone.** It's one room in the text, the model and the plan. The places where you fit and they don't are where the text says: about four metres of slope under a sheet at 18, and three or four under one at 12 |
| 8 | The backhand | **Gone.** Nothing uses it |
| 9 | The chute | **Gone.** It's a dark screen |

### New faults, worst first

1. **The raft lying awash stops nobody. The picture can be built, but the harm can't do its job.** Molten sap takes 2.6 seconds to kill, and "get off sooner and it stops" (198). The gap is 5.5 metres. That's 1.0 second at a run and 0.8 at a sprint, and at half speed it's still only 2.1 and 1.6. So you run through the sap, over the raft or beside it, and you're in the hall alive. In the model that's five moves, with no horn. The other reader found the same.
   One line would also make it worse if a builder followed it: "Somebody on the stuck raft stands above both" (565). The raft's deck is at 11.8, and the sheet round it reaches 12, so they stand *in* the sap. They're only above the boiling water, when the sheet's somewhere else.
   *Cure:* molten sap that's at rest kills at the first time of asking, which is within half a second. The script asks twice a second already. Correct line 565. Then say why the same sap takes only 22 a second in the last fight (432), because the table says that it's the same script (588).
2. **You can reach the chain from the sheet at 6 by jumping, and that opens the night gate.** It ends at 10.7. "Nearly five metres over your head" is really 4.7 metres over your feet. Our own checks put a standing eye at 1.7 metres and the player's reach at 2.6 metres from the eye (`tools/questform/worldcheck.py`, 45 to 47). So you reach 10.3 standing, and an ordinary jump of about a metre takes you past 10.7. If you can do that, the night gate drops from 20 moves to 15 and nobody needs to tie the raft (`answers.md` has that row).
   *Cure: take the hanging chain away.* From the raft on its line, at 9.5, your eye is at 11.2, and the ring itself at 13 is within reach. From the sheet at 6 it's 5.3 metres from your eye, and you'd have to jump 2.7. It's one thing fewer to make. Look at a jumping spell here too (fault 3).
3. **The gap can probably be jumped.** See the next part.
4. **The ramp isn't in the plan.** The text has "a stone ramp down into the Split" (335), and cold water at 10.9 is safe only because "the ramp runs down into it" (193). In `plan.py` and `heights.py` the ramp is flat, at 12, and stops at the wall. This matters. With the sheet at 18 and cold water at 10.9, the sheet is a lid over the slope, and the ramp is the only way out. Without it, somebody who gets in is shut in for good. And if it slopes down inside the doorway, molten sap at 12 runs up it into the shed.
   *Cure:* draw it. For instance, a few steps beside the doorway, outside the wall, from 12 down to about 10, out of line with the pier. Then check the gap, the lip and the plan's water again.

### Can the player jump 5.5 metres?

**Our notes have no measured jump. Everything that they do have says to assume that somebody can.**

- **There's room to run.** The views say that there isn't. On the plan the shed is six metres deep, its doorway is straight in front of the pier, and nothing stands in between: about seven and a half metres.
- **By sum, a sprint clears it.** A run is 5.3 metres a second and a sprint is 7.1 (the guide, section 14). Mod pages and forum posts give Skyrim's jump as 76 units, which is 1.1 metres ([one of them](https://www.nexusmods.com/skyrimspecialedition/mods/2877), read only as a search summary). At ordinary gravity that's about 0.9 seconds in the air: **4.6 to 5 metres at a run, and 6.2 to 6.7 at a sprint.** It's arithmetic, not a measurement.
- **They needn't get all the way.** The climbing mod can take hold after a jump, from 1.6 metres off (`puzzle-mechanics.md`, section 4: JumpToAttach, Reach 110).
- **There's a spell for it.** `mechanics.md` (line 516) says of Slowfall and Hoptoad, "Assume a long jump." Tinur's Hoptoad is sold in Helstrom, the nearest city (`newworld/sources/magic/distribution.json`), and there's a stronger one in the same mod, "Jump 200" for ten seconds (`stack-inventory.md`, 61).

So making the gap longer isn't a safe cure. The whole Split is only eleven metres wide.

*Cure: let something solid close the way, and let the raft open it.* A heavy wooden gate hangs at the pier's end and comes down to 11.8. Its foot rests on the raft's deck. Under a raft that floats loose it pushes the deck down, and stays shut. A raft that's stuck, or set in hard sap, holds it up. It works like the night gate: two settings, asked by the machine's numbers, so it's one more switched model and no new script. It shuts the jump, the loose raft and the boiling swim at once, and only fault 1's cure is left to do for the stuck raft. It needs no measuring. The designer may well find a better one, but it shouldn't depend on a distance.

### What's new since round 3

| What | Verdict | Why |
|---|---|---|
| **The raft awash, to look at** | **Yes after a trial** | A still raft inside an orange sheet that nobody can see through. The trial is whether slats a hand under the surface show at all. They must, or nobody will know why it isn't a bridge |
| **The raft, to swap** | **Yes** | Five still rafts, one switched on. When it's tied, the one at 9.5 has to be switched on while the sheet, which is a metre thick, is passing it. Write that down, or it will pop into sight |
| **The night gate** | **Yes** | Two settings. The arm at 6 and the gate agree with the heights. Fault 2 is about the chain and not the gate |
| **The hall** | **Yes,** once faults 1 and 3 are cured | The trough, its pipe at 10.5 and the hot water at 10.9 agree. The strips round the trough are three metres, and the leech is 1.6 wide |
| **The loop of chain** | **Yes** | A chain that's there and then isn't, and a box that hurts. The chain isn't in the bill |
| **Counts-the-Cups shuts the door on an archer** | **Yes after a trial,** and not "Known" (580) | They have to stop fighting, walk to a door and shut it while they're being shot. The guide says that a creature that's been hit probably goes back to fighting, and that this gets tried first. *Plainer:* the door slams by itself when an arrow comes from outside, and they're put back at their bed |
| **The Old Drinker answers a shot** | **Yes,** with a change | "Within three metres of wherever you are" (402) needs more than the four spots of line 581. The ring round the trough is about 38 metres long, so four spots leave you up to five metres away. Use eight |
| **They stay below the low place and spit** | **Yes after a trial,** and not "Known" (589) | It's the same question as the door: standing still in the middle of a fight. *Plainer:* they walk up and down below it, and the spit comes from the script |
| **The spit every four seconds** | **Yes after a trial** | The howl can be started by order (*beasts*, `werewolfbeast`: HowlStart, HowlRelease). As an attack it rests for 15 seconds, and the power swipes rest for 10. Set those to nought in our copy |
| **The run that knocks you flat** | **Yes,** with a change | The blows that knock down are the two sprinting ones, and in the record their chance is nought, so they're never used (*beasts*, `ArgonianBehemothRace`). Switch them on in our copy |
| **They get well in the gold, and can't when they're out** | **Yes** | The same box and script |
| **They come to the bowstring** | **Yes after a trial** | It's the ear again, and still the least certain thing here |

**The arithmetic of standing off.** From the knot's middle to the low place under a sheet at 18 is 42 metres, so it takes them seven seconds and not six. It changes nothing. The other figures hold.

### The heights, in the script, the text and the plan

**They agree,** and the two tables in the design are the script's own. Four small things don't:

- The spring's brim is at 0, but the spring house's floor is at 0.6, and the text says "level with the floor" (355). Let the basin lie in a hollow.
- "The end of the chain is at the height of your head" (`answers.md`). It's 1.2 metres above the raft, which is your waist. Fault 2's cure settles it.
- The ramp (fault 4).
- `answers.md` says fourteen seconds from the chains to the pier. The other reader measured about five to seven.

### The six "known parts"

**Only two are really uncertain, and two is what the guide allows.** The other four can be settled or swapped now.

| Part | Is it really uncertain? | What to do now |
|---|---|---|
| **The sheet over a slope** | **Yes.** Moving water between set heights is Skyrim's own (*moving*, section 5). Three see-through pieces that meet, and an edge that slides along a slope, are not | **Keep it.** It's the one new thing at the heart of the place |
| **Going to noises, blind** | **Yes.** Nobody has sent a blinded fighter to a spot in the middle of a fight | **Keep it,** as the second, with its plainer version ready |
| **Holding somebody** | Only a complete hold is. A slow is ordinary: Skyrim's own traps slow by 50 for three to five seconds (*measured*, 365 to 367) | **Swap it** for the strong slow. They go at a crawl. No puzzle needs more. A glued crab is slowed for good |
| **The boss's stages** | Partly. A different body for each stage is the guide's own first choice, and the hydra we hold is made of four actors in its records (`bosses.md`, 216). None has been seen working in our game | **Settle the way now:** a new actor each time, hidden by the falling ceiling and by the dark. That's "Skyrim or a mod does it, and we've still to try it". It's the first job in the plan for the next big session, so it isn't a cost of this place |
| **A person who attacks in a set order** | Yes, if every blow is ordered. The names of the blows are known (*measured*, 1425), and whether the game adds its own isn't | **Swap it.** Let them fight as people do, with no heavy blows of their own. The script counts each cut as it comes, and orders only the fifth. The player hears and learns the same thing |
| **The Old Drinker's dive** | No. It's one creature switched off and on with a splash over it, and the design's own table already says "Known" (581) | **Take it off the list.** Keep a short trial that its health comes back the same |

If one more has to go, cut the ear and take its plainer version. The kettles still work.

### The bill, against the room script

| | The design | My count | What makes the difference |
|---|---|---|---|
| Models that are the place | 35 | **38** | Its list does add up to 35. Missing: a wide gate, which also serves on the landing (1). The slope of rock and the shelf in the lower river (1). The rail with its three red rings, which runs from the bottom to the top and so can't be part of the ramp (1) |
| Models that are switched or moved | 35 | **37** | It adds up to 35. Missing: the loop of chain (1), and the loaded beam over the chest in the loft (1). The pier's gate would make it 38 |
| Of those, on Skyrim's moving models | 4 | **4** | |
| Scripts | 13 | **14** | It adds up to 13. The trough, its sleeper and the loop are down as one. The dive, with its spots, its bubbles and its answer to an arrow, is a script of its own |
| Records of creatures | 10 | **10** | It adds up |
| Work on our tools | 1 | **1** | The chain that works something in its own room. Still refused (`tools/questform/rules.py`, 1082 to 1084) |
| Plugins | 0 | **0** | |

That's within one in ten, and it's an honest bill. *To get back to 35 and 35:* the beam can be the log again. The loop can be the lid's chain, switched off. The rail can be the run of pipes. The rock slope can be a kit piece that we have. The drum is still the first thing to cut if more has to go.

### What to try first

The design's order (615 to 624) is right. Three changes:

1. In trial 2, look at whether the slats show in the orange, and time how soon the sap kills.
2. In trial 3, measure the jump at a run, at a sprint and with Hoptoad. Do it for every dungeon. Nothing here should wait for it.
3. Add one: a person and the giant, told to stand or to walk somewhere while they're being shot.

### In the end

**Not buildable as it's drawn.** It is once these are done, and none of them touches the building:

1. Molten sap at rest kills within half a second, and line 565 is put right.
2. The hanging chain goes, and the ring at 13 stays.
3. The way from the ramp to the pier is shut by something solid that only a raft that's held can open, and not by a distance.
4. The ramp is drawn, with its way out of the water, and the plan is run again.
5. Holding, and the set order, go to their plainer versions. The dive comes off the list. That leaves two known parts.
6. Lines 580 and 589 say "to be tried", with their plainer versions. The leech gets eight spots, and the giant's rests and sprinting blows are set in our copy.
7. The bill has the missing lines.

## What I did about round 4 (the designer, 2026-12-30)

This is the last round. `design.md`, `views.md`, `answers.md`, `model.py`, `heights.py`, `plan.json` and `maps.txt` are changed. `comparison.md` and `tiles.py` are new, and `major.js` and `major.play.txt` are written from this design. `plan.svg` is an older drawing.

### Is it good?

| Fault | What I did |
|---|---|
| 1. The hall can be outrun | A chain has to be held down until the water's there. Let go, and it goes back, and the water with it. Molten sap kills in half a second. A gate of bars stands across the pier's end, and only somebody with a floor under them at 12 can lift it. Each run is refused in `model.py` |
| 2. The last boss shot from the spring house | They stay under the floor until you're over the bronze sill. Then the door shuts, and they get up. There's nobody to shoot before that |
| 3. A kettle holds them for ever | They beat it flat. Three kettles, one opening each |
| 4. The kettles are under the gold | They're a metre high, and their rims stand clear of it |
| 5. Stage two from the top, stage one on the flat | They come up the slope for you wherever you stand. On the flat the openings are short, and the slide on the slope is the long one |
| 6. Blows from hiding | A blow from hiding counts as one blow |
| 7. The small ones | The red rings on the rail are in the views. The horn on the axle is in the table |

### Can we build it?

| Fault | What I did |
|---|---|
| 1. The raft awash stops nobody | As above: half a second, and the gate |
| 2. The hanging chain can be reached | It's gone. The ring at 13 can only be reached from a sheet at 12, or from the raft on its line |
| 3. The gap can be jumped | The gate of bars is solid, so the distance doesn't matter |
| 4. The ramp isn't in the plan | It's drawn, outside the wall, from 11.6 down to 10, and the plan has been run again |
| The known parts | Two: the sheet over a slope, and going to noises. The rest have gone to their plainer versions |
| The leech's spots, the bill | Eight spots. The bill is 35, 35, 14 and 10 |

### Found while making the playable version

- The pier could be jumped on to from its side. Bars now run down both sides.
- The shed's gate had two jobs. The locked door is now at the foot of the stair, and the wide gate isn't locked.
- Whoever took the shortest way round the bend in the low road never met the false floor. It now lies on the inside of the bend.
- The ending asked for a choice about the last sap-skin. That's gone. You beat them, take the prize and leave.

**The checks.** `check` finds no fault. The script finishes it with all three builds, in about twelve minutes of game time, and it steps over the fights. A second run played the fights out with random answers, and every stage of the last one changed as it should. In that run the player's health was filled up each turn, so it says nothing about how hard they are. `monkey` with 20 plays: no crash, 138 deaths, no wins. No person has played it, and nor has the referee.
