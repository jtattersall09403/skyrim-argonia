# Sunstone Spire: the rounds

## Loop 1, round 1: a fresh reader's review of the design (2026-12-30)

**It doesn't pass.** The idea is excellent and the three galleries are honestly proved. But the third gallery repeats the second one's answer, nobody had a reason to build the machine, the design contradicts itself in six places, and the last room can be walked through in the shade.

There was no earlier round to check against. I read `design.md` whole. I ran a copy of `spire.py`, and the plan checker on `plan.json` (no fault, 17,791 states, as the design says). I also wrote two small programs on the same squares, to see where the lizards lie, what the court looks like when you arrive, and how much health the light takes over a whole gallery. Those are where the figures below come from.

### Rules broken

**Serious**

1. **"Never let two rooms have the same answer" (section 4, step 5).** The middle gallery's answer is "Hang the shield on the black eye ... Without it, go east". The low gallery's is "Hang the shield on the north-west slab's black eye", and then go home without it. Which eye it is has changed. What the player has to understand hasn't. The design says of the low gallery that "What the player has to give up is the thought that the shield is for them", but they gave that up one gallery earlier. It also says "This is where the player finds out that the shield was never the cover", and they found that out on the run home from the middle one. So the first of its two "natural plans", keeping the shield, is one that few people will try after the middle gallery.
2. **"Whoever built it had a reason. Every trap, gate and puzzle ... did a job for them" (section 1).** The design never says what the machinery was for. We learn that the wardens could work it, and that they stood next to the sun to do it. We don't learn why a temple would lock its own keepers in with something that kills in two seconds, or why the way down should open only when the stone is in the farthest corner. The record says that the building gathered and stored sunlight, and nothing in the machine gathers or stores anything.
3. **"Research what you're using ... Put the list in the design, with where each came from and which you dropped" (section 1, step 7).** There's no list. The design names no other game, no room that was studied, no variant that was dropped and nothing that players disliked. The guide's own catalogue has a burning beam in it (`mechanics.md`, number 27), and the design doesn't mention it. This probably explains the first fault: twice as many variants would have given the low gallery a job of its own.

**Middling**

4. **"Make a safe practice room" is forbidden, and the owner asked for no learning of the mechanic "in a low risk way".** Section 2 says of the rules, "Each one is met first where it costs least." The high gallery isn't really safe, so this is more an aim than a result. It's the wrong aim, though, and it shows: the first haul, which teaches both kinds of eye, is done from behind a hood where nothing can touch you. By the design's own test, a program playing at random solves the high gallery every time.
5. **"There's nowhere that somebody can stand for the whole fight and shoot. Check every ledge and corner for that" (section 9).** In the third part the Sunfed "won't follow you into" the dark ring at all. An archer can stand in the ring, in the shade of an arch, for as long as they like. Its spit reaches 14 metres and the court is 25 across. The only answer given is that it goes behind a stone, and that's a stalemate.
6. **Section 14 asks for every enemy's part in the fight, and for the cover in each room.** The small lizards have no health, no bite, no reach and no speed anywhere in the design, although there are five of them and they're half the danger. Areas 1, 3, 5 and 7 don't say what cover there is, or that there's deliberately none.
7. **"Quote the lore it stands on, and say which part is The Elder Scrolls' own, which is from our records and which is new" (section 13).** The place's record names the lore: a Hist willed its tribe to build the Vakka-Bok xanmeer to gather sunlight, and vakka stones hold raw magicka from the sun. The design uses the word "vakka" three times and never says any of this.

**Small**

8. **The record isn't followed in one thing.** It has dead thorn along the terraces, and again as a named piece of the place. The design leaves it out without saying so. It might also be useful: it's dry, and it stands in the light.
9. **Length.** The guide gives a small puzzle dungeon 20 to 45 minutes. This says "60 to 90 for everybody else". That can be allowed, but the design doesn't give a reason.

**Rules I checked and found kept:** the danger band and its figures (the slab, the bites and the boss's health all come from the table); no way round the puzzles; nobody shut in for ever, up to the lift (see fault 4); climbing, with lattice that leans far enough; traps that can be spotted; nothing levelled to the player; nothing copied from another game's items; no smoke; no matching of colours that matters (yellow and black are also light and dark); a wrong try never loses the puzzle; a short way out; a boss's room built for the boss, with the reason for its size written down.

### Does it do what this kind is for?

**Yes, for two galleries and most of the third.** It's a box with one mechanic, made of the building itself, and every room is that mechanic. The danger is also the tool. The middle gallery is a really good puzzle: the thing you want is at the far end from where it's needed, and it costs you your safety. What's missing is a last puzzle that asks for a new thought, and that's what this kind of dungeon is judged on.

### Marks

| | Mark | What shows it | What would make it a 10 |
|---|---|---|---|
| **The idea** | 8 | "A winch only ever pulls it towards you. Its light opens the doors, and it kills whoever stands in it." It makes sense said aloud, and it's lore of this province | A reason for the machine that's as good as the machine, and that somebody could guess from looking at it |
| **Pull** | 7 | The chest, the beast and the lower walks are in sight from the high gallery. The slab with figures walking downward says where to go. But each gallery ends in a cell and a brake, and then there's another square walk the same size | Something seen in the high gallery that means something else by the low one. The closet noticed from above, before it can be reached |
| **The areas** | 5 | "Size. As the high gallery." "Size. As the others." Three walks of 37 metres square, five wide, 5.5 high, flat, each cut in four by a slab near each corner. Only the shadows differ. The guide allows one space crossed three times, "as long as each crossing asks something new", but here the way you move never changes | Give each storey a shape of its own in the same hollow: one that's broken by a gap, one on two heights, one with spurs running out towards the stone |
| **The challenge** | 7 | The middle gallery is a 9 by itself: an exit in the south whose eye is in the north and is always lit. The high one is a good opening. The low one is a longer version of the middle one, though it's hard to do by luck (one time in seventeen within 40 acts) | A third idea in the low gallery. See the first fault |
| **Enemies and bosses** | 6 | Shutting the light away from the Sunfed is a fine idea, and its six attacks are different and readable. The small ones all have the same answer (step back into the shade), one can't move, and the boss's third part throws the good idea away | Lizards that change the puzzle by what they do. A third part that's the cleverest use of the doors or the light, and not the end of them |
| **Traps and surprises** | 6 | The rod's shutter is excellent, because it catches the careful player. The lizard on the hood is good. The slab that drops a lizard in front of you can't happen as it's written (fault 3) | Two more that come from the light and the chains and that aren't "you stood in it" |
| **Making sense** | 5 | The rules themselves are clean, and the beads on the winch hoods are a very good answer to "what did I just change?". But six things contradict each other (faults 2 to 4 and the list after them) | Put those right |
| **Pace and length** | 6 | There's a good rest after each gallery. But three galleries running have the same rhythm of walk, turn and walk back, over 122, 239 and 201 metres for somebody who already knows. For a first-timer that's well over a kilometre of the same corridor | A shorter middle, and one crossing done in a completely different way or at a different speed |
| **The story and the people** | 6 | The three pegs, the dish with the lizard drawn on it and the arm across each face are lovely, and nobody has to read anything. But I can't tell what happened. The wardens "wanted to go home", there's a stair home behind a bar on their own side, and we don't learn why they didn't take it | One thing to see that says why the last day went wrong, and it ought to be the machine that says it |
| **The reward and the end** | 7 | The ride up on the counterweight, past your own shield on its hook, is one of the best ways out I've read. The staff is a real prize. But most people could miss the staff without knowing that it was there, and the chest can be taken without waking anything | A last room that can't be crossed by just keeping to the shade, and one glimpse of the rod from somewhere everybody goes |
| **Being remembered** | 8 | "I had to leave my only bit of shade hanging on a wall and run home without it." I'd tell somebody that. It isn't like anything else in the list | A third gallery with a sentence of its own that's as good |

### Faults, worst first

1. **The last puzzle is the one before it, made longer.** *It needs fresh research and a new part.* Study how a carried shade, a moved light or a single blocker changes its job from room to room: Zelda's light and mirror temples, the Tears of the Kingdom shrines with one piece too few, and puzzle games made of beams and shadows. The shield could do something other than cover an eye. The stone could be wanted in two places at once. One of the lizards could be what casts the shadow, since it follows the light and you decide where the light is. Whatever it is, the plan that worked in the middle gallery should be the one that fails here, near the end.

2. **The final room can be beaten by not doing anything.** *It needs a new part.* Section 6 says the way to the chest is shade for "all but two metres". On the design's own squares it's better than that. With the sun where the low gallery has to leave it, in the south-east, there's unbroken shade from the north arch to the chest (16 metres) and from the chest to the lift (8 metres). Nobody meets the light at all. The beast is asleep and wakes only if you run, touch it or come within three metres. So a careful player walks in, takes the treasure and rides home. The way past the boss may stay, because it's clever to notice it, but it should cost something: the chest in the light, the beast lying across the shade, or a sun that has to be moved first. (If there ever are two metres of light on that path, somebody creeping at 0.67 metres a second would be in it for three seconds, and they'd burn to death at two.)

3. **Two creatures can't do what the script says.** *A small change each.*
   - *The stiff lizard in the middle gallery.* "When the slab goes up for the first time, half a ton of lizard falls through the doorway onto the floor in front of you." That slab, the south-west one, opens only when the sun is in the east. Only the east winch brings it there, so the player is always standing at the far side of the building when it opens. The lizard falls with nobody there to see it.
   - *The lizard in the high gallery.* It's said to be "lying in full light on the east side". The answer has the player pull the sun north before going east, and on the design's own squares the place where it lies is then in shade. After the seven seconds the rules allow, it would be stiff. The first lizard is supposed to teach that they're fast in the light, and somebody who plays the gallery correctly may find a statue.

4. **The lift contradicts itself, and the checker never plays it.** *A small change, and the plan checker again.* The lift "is the stone's counterweight". The stone hangs about seven metres above the sand when the pin is pulled, and sinks seven. The lift goes up eighteen. If they really were on one chain, the lift would also have moved each time a brake let the stone down a storey, and it wouldn't be at the bottom when you arrive. Say how it's geared and what holds it down until the pin is pulled. Then `plan.json` needs the state after the ride: the stone lying on the sand, which arches are open, and whether the high winch can bring it up again from there. At the moment the ride changes nothing in the plan, so the sentence "nobody's shut out of anything they left behind" hasn't been proved.

5. **The machine has no purpose, so the story has no cause.** *A new part.* Decide what the wardens did in a day, and let the eyes, the hoods and the order of the storeys be that. Then the last day can go wrong in a way that can be seen from where the sun was left. This would mend the story, the idea and rule 2 together.

6. **The Sunfed's third part drops the fight's one good idea, and its figures don't agree.** *A new part.* "In the dark it takes one cold spell for each third: ten blows at three times the harm." Ten such blows from a sword is the whole of its 870 health, so that's three or four blows for each third. And the last third can't have a cold spell at all, because by then it won't go into the dark. Three other things need deciding:
   - **How the trap is closed.** You turn the chain twice, with three seconds for each turn to arrive, while nine metres of lizard, still at full speed, is beside you in a passage five metres wide. Work out second by second where the player stands. It may be wonderful, or it may be impossible.
   - **Whether its body fits.** It has to be right through the arch, and round the corner, before the slab falls half a second later.
   - **What frost does.** Each spell counts as two seconds of shade, so five spells stop it anywhere, even in full sun as this is written. Ten more hits is then a very easy fight for a mage.

7. **Three storeys of the same corridor.** *A new part.* See the mark for the areas. The dungeon is crossed on the flat, always round the same square, always past four slabs. Nobody climbs, drops, goes out over the hollow or goes nearer to the stone. The hollow is the best thing in the building, and the player only ever looks at it.

8. **The proof is flat, and the building isn't.** *A small program.* `spire.py` works on one storey at a time. When you arrive, the stone hangs seven or eight metres above the sand, in an open hollow, and the lattice runs "from floor to roof". Its light must slant up through the high gallery's lattice, so somebody walking within a metre or two of the edge would be burnt from the chest up, in a gallery that's described as "Dark". The same thing happens downwards. Either give each walk a lip or a solid foot to its lattice and prove that it's enough, or use it, because light that comes from below is a new thing to think about.

9. **What the light takes over a whole gallery isn't written down.** *A small change.* The design gives the cost of one run (about 11 health). Somebody who makes no mistakes and hugs the shade as well as it can be done still loses about 95 health in the high gallery and 120 in the middle one. By the shortest safe way it's about 130 and 155. The stamina-first player has 196 and the mage has 172, before any lizard, and there's one potion. That's hard, and hard is right. But it means that one wrong plan in the middle gallery usually kills by adding up, which isn't the death the design describes. Decide if you want that, and say so.

**Smaller things that don't agree**

- "Every door of this gallery looks at the sun from the east wall." The table puts two of the six eyes, the way out's and the rod's, in the west. So "You can see all of it from the first step" isn't true either, and what can't be seen is the one fact that matters most: where the way out wants the sun.
- The rod's door, its eye and the closet are missing from the drawn map of the low gallery.
- "Five giant lizards live there, the largest on the sand", then "the four small ones" (twice). The rooms have five small ones and the Sunfed, which is also what the record asks for.
- The lump on the hood's shadow shows "with the sun in the east". The sun can't be brought to the eastern places without standing at that winch first, so the sign always comes too late. The droppings and the worn edge are enough by themselves.
- In the seven answers the prize is the staff, and in the rooms the staff is something you find "if they saw it open". Somebody who turns the south winch twice without looking round never knows.

### What to keep

- The sentence, and the winch that only pulls towards you. Every good moment comes out of it.
- The whole of the middle gallery's puzzle, and the hook that fits the shield.
- The high gallery's opening: the sun coming up through the floor, the slab falling behind you, and the way out standing fifteen metres away and opening only when the sun is farthest off.
- The moment four metres from the open door. Find a way for more people to reach it.
- The beads on the winch hoods, the hoods that show which places an eye can see, and the ticking that stops in the shade.
- Shade that's safe for you and stops them.
- The warden's closet, and the trap that catches whoever stands on the careful side.
- The lift, with the shadows climbing after you.
- The dish with the lizard drawn on it, the three pegs, and the bitten shield.
- Shutting the door between the beast and the light, and the beast breaking the doors you used.
- `spire.py`. Every rework should go through it.

### For the guide

1. **"The same answer" needs saying more exactly.** This designer knew the rule and still broke it, because the settings, the eye and the route were all different. A test that would have caught it: write, for each room, the one thing the player has to realise. If two of those sentences are the same, it's one room.
2. **Ask what the machine did on an ordinary day.** "Whoever built it had a reason" is easy to nod at. Section 14 could ask for two lines in every design: what the builders used this for, and how they got through it themselves each morning.
3. **Play the answer against the creatures.** The plan checker knows the doors and the light program knows the squares, but nothing asked where each creature is, and where the player is standing, at the moment when each surprise is meant to happen. The room script could ask for it: for every surprise, say what sets it off, and where the player must be at that moment.
4. **A height is part of the proof.** If light, sight or sound passes between storeys, a proof made one storey at a time isn't enough.
5. **Add up slow harm over the whole room.** Section 8 asks for the harm in a second and when it kills. It should also ask what a perfect run costs from the door to the way out, beside the health of the three players.
6. **One space crossed three times still has to change how you move.** Section 4, step 9 says that each crossing should ask "something new", and this designer took that to be about the puzzle only. Point from there to "Areas that differ from each other", which reads as though it's for long dungeons.
7. **The way past a boss should cost something.** The guide allows a boss to be won another way, but doesn't say what stops that from being the first thing that everybody does.
8. **Check that the research is there before a design goes to review.** It's a rule in section 1, but it isn't in section 14's list of what has to be written, so it's easy to leave out.

## Loop 1, round 1: the rework (2026-12-30)

The high gallery's opening and the garden's puzzle are as they were. The low gallery, the lane, the last fight, the reason for the machine and the end of the ride are new. Every figure comes from `spire.py`, the plan checker or a play of the script.

### The rules that were broken

1. **The same answer twice.** The low gallery no longer has the shield in it. The stone hangs below the floor there, so near is safe and far isn't, and the way out asks for a stone to be lit inside a dark lane. Section 1 has a table with the one thing to realise in each room, and no two are alike.
2. **No reason for the machine.** Section 1, "What the machine was for". It filled vakka stones. That explains the racks, a winch that pulls to its own side, the hoods, the order of the galleries and the lock.
3. **No research.** Section 11 has 24 variants for five jobs of the light, each with where it's from, and why 15 were dropped.
4. **"Met first where it costs least."** That sentence is gone. The first room kills in two seconds like the last. It's still the easiest puzzle, on purpose, because it's four turns long and is over quickly.
5. **The archer's spot.** The Sunfed never lies in line with an arch, and in the light its wounds close when nobody's within nine metres. The standing stones end in points, and the walls of the court are in the light.
6. **The small lizards' figures, and the cover.** The figures are in section 2. Every area now says what cover it has, or that it has none and why.
7. **The lore.** Quoted in section 1, with what's The Elder Scrolls' own, what's from our records and what's new.
8. **The thorn.** It's in the garden. It stands only where the light never falls, so it's also a true map of the shade for whoever notices.
9. **Length.** It's 40 to 60 minutes now, with the reason.

### The faults

1. **The last puzzle.** As above. The first sensible plan fills the small stone at the cup on the walk and runs, and the slab comes down in front of it. That's six to eight pulls in. It can't be rushed either: the most reckless player still needs six. An earlier layout of mine fell to one brave run of seven metres, and was thrown away.
2. **The last room could be strolled through.** The owner has ruled that a boss can't be skipped. The chest and the lift are in a cage that opens only to a pin on the beast's collar. It wakes within three metres, and in every state the lift needs it dead (the checker plays that). The doors, the shade and the last brake make the fight easier and never replace it.
3. **The two impossible scenes.** The falling lizard is gone. The high gallery's lizard lies where the light falls both with the sun in the middle and in the north, so it's warm however it's reached. Section 4 has a table with what sets off each surprise, where the player is and where the creature is.
4. **The lift.** It isn't a counterweight to the sun any more. It has a weight of its own, held by the pin. The checker plays the ride, the sun on the sand, the arches after it, and the sun hauled up again.
5. **No purpose.** As above. The last day can now be read from six burnt attackers, boulders, fingernail marks, three empty pegs and where the sun was left.
6. **The Sunfed.** The third part is the cleverest use of the sun: you drop it. The figures agree (four blows for each third while it's stiff). The trap is worked out second by second, with about a second and a half to spare, and the body fits: it's through the arch 1.8 seconds after its head and the slab falls at 3.5. Frost cools it only in shade. It has only the attacks that its body has, so the spit, the tail and the rearing up are gone.
7. **Three floors of one corridor.** A tall painted hall, a low garden among beds, and a broken ring with an arm out over the hollow, lit from below. The lane is a straight dark passage, and the ride goes past all of them.
8. **The flat proof.** `spire.py` has the heights in it. The upper lattices stand on a solid foot, and it finds no square of either upper walk that the stone reaches from below. In the low gallery the same thing is the puzzle.
9. **The light's cost.** Section 9 has it for each gallery beside the three players' health. It was too much, so the light now takes 8 a second and not 12.

**The smaller things.** The line about the east wall is gone. The closet is on the map, and in the proof. There are five small lizards and the Sunfed. The lump on the shadow is gone. The staff's point of light shows through a slit that everybody passes.

### Can it be built?

Section 12 has the table. The light is about 730 fixed boxes for the 15 places in the galleries, and more for the sand, worked out beforehand and switched when a winch is turned. Nothing senses brightness and nothing bounces. A box that's about to hurt you asks whether this shield is on your arm, whether you're holding it up, and whether you're facing the stone. A pillar's shade is simply where there's no box. Nobody stands on the stone. The ride has a plainer version, a load door, and nothing depends on it. All the creatures are the Megalania that we have. Five things have to be tried first, and each has a plainer version except levers in their own room, which every dungeon needs.

The plan checker has every room's floor and ceiling now. The first try put the altar two metres too low, and the winding stair up against the low gallery. Both are moved. There's no edge in the building to fall from, so there are no falls to write as links. The quickest way enters every room but the closet.

### The dead

The new ruling lets the dead walk here. I've left them lying. The record has lizards where another ruin would have walking wardens, and everything the light does is about lizards.

### What I'd look at hardest

- Whether a first-timer sees soon enough that the low gallery's light is backwards.
- Whether luring the Sunfed into the ring feels fair in the game, with one and a half seconds to spare.
- Trials 1 to 3 of section 12.
