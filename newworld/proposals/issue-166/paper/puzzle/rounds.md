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

## Loop 1, round 2: a fresh reader's review of the design (2026-12-30)

**It doesn't pass yet, but it's close.** The low gallery now has an idea of its own and it's the best room in the building. One serious thing is wrong: the trap that wins the boss fight asks the player to do what the boss's own table of attacks says will get them killed. After that, the garden is easier than it should be, and four statements in the design are untrue by its own files.

I marked it before I opened this file. I read `design.md` whole, `plan.json` and `maps.txt`. I ran a copy of `spire.py` outside the repository, and wrote a small program that walks every state of `plan.json` (climbs left out, 8,826 states). I tried each gallery from its plan and its table of doors before I read its answer.

### How far my own first plans got

I had the plan and the table of what each eye sees, which a player has to work out by walking about. So I had it easier than they will.

- **The high gallery.** My first plan was the answer. The only thing to notice is that the first haul stops in the middle, so the south-east slab is still shut and you have to turn again. For an opening room that's fine.
- **The garden.** My first plan was the answer, all nine acts, with nothing going wrong. Fetch the shield, carry it north, hang it, go round without it. Once you know that the line runs from the northern eye to the way out, each step is the only useful one.
- **The low gallery.** My first order of pulls was south, west, north, north, east, east, and it works. It's the short answer, not the one that section 5 gives first. I can't claim the lane as solved. The page tells you that the stone "has to go in dark" before it gives the steps, so I'd read the point before I could find it. From what the player sees, I'd have filled the stone at the cup on the walk and run at the door. That's exactly the late failure that the design wants, and the cure is two pulls away, which is just right.

### Rules broken

**Serious**

1. **"Every timed move is worked out from the plan at the game's own speeds" (section 14), and "For each, what it looks like, what to do" (section 9).** The two answers have to agree, and here they don't. The trap in section 6 has the player turn the winch "as its head comes through the arch, and go on round the ring, west", which is a straight run with the beast behind. The table of attacks says of the charge, 88, "from 6 metres or more", that what doesn't beat it is "Running from it". The lunge "covers six metres" and going back from it fails too. By the design's own timings the beast is about seven metres behind at that moment. Nothing says which attacks it uses in the ring, or how fast the charge is.

**Middling**

2. **"If it gets out one time in three, the puzzle solves itself" (section 4, step 2).** Section 9 says that the random player gets out of the garden "one time in three". My run gives 36 in the hundred within 40 acts and 75 within 100. The rule is written about the last room, and the low gallery passes it at one in ten. But the garden is a third of the dungeon, and it's also the gallery where the first good plan doesn't fail.
3. **"Nothing contradicts itself" (the table of marks, "Making sense").** See faults 3 and 4.

**Small**

4. **"No smoke. Smoke is never part of a puzzle, a trap, a fight" (section 10, and the owner's ban).** Section 2 says, "At a little over one second your sleeve smokes". It's only a warning, but it's the player's one warning in every room. Let the sleeve brown and glow at the edge, or let it hiss.
5. **"Everybody who lives there eats and drinks something, and it comes from somewhere" (section 13).** The Sunfed is explained by the sun magicka it lies in. The five small lizards aren't. The wardens kept one, so where did the others come from, and what do they live on in a sealed building?

**Checked and kept.** I went through section 1's rules, section 4's ten steps, and sections 8 to 10, 13 and 14. Deadliness fits the band, and the damage and health come from its table. There's a short way out. Every trap has a sign, and each one is faint. Nobody is shut in. The boss can't be skipped, because the pin needs it dead. Its room was chosen for it, with cover that's used up. Climbing gains nothing. The builders had a reason for everything. No two rooms ask for the same realisation. The research is there, with what was dropped. The length is over the guide's figure and the reason is given.

### Does it do what this kind is for?

**Yes.** It's one mechanic, made of the building, and it changes its job in every room: a thing to send away, a thing to hide from an eye, a thing that's safe when it's near, a thing you carry, and a thing you drop on somebody. The last gallery's first good plan fails in the last two seconds for a reason you can see.

### Marks

| | Mark | What shows it | What would make it a 10 |
|---|---|---|---|
| **The idea** | 9 | "A winch only ever pulls it towards you." It now has a reason too: each side of the hollow had to have its hour with the stone | The racks doing something in a room, so that a player who never reads a relief still guesses what the place was for |
| **Pull** | 9 | From the first gallery you can see a point of light with "something long and pale" under it. The way out of the first gallery is beside you and shut, and the way out of the last one is ahead of you and open | The beast moving from the very first haul (fault 3) |
| **The areas** | 8 | The low garden, the broken ring with its spur and the light on the ceiling, the dark lane, and the ride are all different. But three areas are still the same square of 37 metres with a walk five metres wide, and you walk 609 metres of it if you make no mistakes | One stretch of the garden that isn't a walk round the edge: a sunken bed to go through, or a side that's crossed at another height |
| **The challenge** | 8 | The low gallery and the lane are a 9. The garden is a fine idea that gives way to the first sensible plan | A garden where the first plan fails late (fault 2) |
| **Enemies and bosses** | 8 | Shutting the beast in the dark, losing each door as you use it, then dropping the sun on it, is a fight that belongs only here. The lizards make shade mean two things. But every enemy has the same body, and the trap and the attacks don't agree | Fault 1 put right, and one small lizard that asks for something other than "back into the shade" |
| **Traps and surprises** | 9 | The closet catches the careful player, and the grey shape on its wall says so afterwards. The spur's hood shades one side only. The two in the lane are woken by the light you need | A surprise in the garden that isn't the lizard on the west side. It has none |
| **Making sense** | 7 | The rules are clean, and the beads on the hoods say what each pull changed. Four statements in the design are wrong (faults 1, 3 and 4) | Those put right |
| **Pace and length** | 8 | Each gallery ends in somewhere quiet, and the lane and the ride are quick. The garden and the low gallery are 239 and 248 metres for somebody who already knows, one straight after the other | The last lap of the garden shorter, or changed by something that has happened since |
| **The story and the people** | 9 | The six burnt attackers, the marks under the slab, the three pegs and the arm over each face tell it with nothing written | Where the small lizards came from, shown by one thing |
| **The reward and the end** | 9 | The staff's light in the slit, the mirror shield with its grip bitten off, and the ride up past your own shield on its hook | A reason in the last fight to be glad of the staff, or to be sorry that you haven't got it |
| **Being remembered** | 9 | "I had to leave my only bit of shade hanging on a wall and run home without it." The light that shuts the door in your face is a second one as good | The beast that follows the sun being true for the whole hour |

### Faults, worst first

1. **The boss's trap and its attacks don't agree.** *A small change, and the times worked out again.* Say which attacks it uses in the ring and why. For instance, it might have no room to rake the sand and charge, or the lunge might be the price of being late. Then put those into the second-by-second table. Two figures in that table are also wrong on the design's own squares. The winch is at 12,34 and the ring's corner is 10 metres from it, and not "17 metres on, at the corner": at 3.5 seconds the player is well round it. From that corner on to the north arch is about 46 metres, and not "68 metres round". The second part of the fight has no table at all, and it's described as the harder one.
2. **The garden can be solved by going straight forward.** *A new part, and perhaps a little research.* Its idea is right and has to stay. What's missing is a plan that looks right and fails near the end. The black eye on the east wall is meant to be that, but it fails at once and costs a short walk. Look at whether the order can matter, so that hanging the shield too early shuts off the way round. Then run the random player again, and aim for well under one in three.
3. **The best promise is only kept for one gallery.** *A small change.* The seven answers say, "I was leading it about for an hour before I met it", and area 9 says, "You've been leading it about for an hour." The table of surprises and section 12 have it move only while the player is in the low gallery, which is the last third. Let it move from the first haul, where it can be seen from above, or change the sentence. The first is much better.
4. **Two things the design says about its galleries aren't so.** *A small change each.*
   - Section 2 says that somebody who goes back up for the shield "can have it in the low gallery, where it saves them burns and opens nothing". In `plan.json` nobody can. In none of the 8,826 states is the shield in the player's hands anywhere outside the garden, because the garden's way out needs it on the hook whenever the sun is there, and with the sun lower the north of the garden is cut off. Take the sentence out, or open a way.
   - Area 6 and section 5 say that the six-pull answer needs "two runs of up to fourteen metres". `spire.py` finds six pulls as soon as it's allowed seven metres, and the longest run in the light on that route is 6.8. So the short answer is hardly braver than the long one. It also passes the closet while that's shut, and it meets the lizard on the hood only at the fifth pull. Decide if you want that, because it's the order I took.
5. **The small rules:** the smoking sleeve, and the small lizards' food and origin. *A small change each.*

### Were the last round's faults cured?

**Yes, nearly all.** The low gallery has its own answer. The machine has a purpose. The research is there. The boss can't be strolled past. The lizards are where the script says, the lift is explained and played by the checker, the light is proved with the heights in, and its cost is added up. The areas are better but not finished, because the outline of the walk is the same three times. The figures for the Sunfed's cold spells now agree with each other. The question about how the trap is closed was answered with a table, and that table has the new faults above.

### What to keep

- All of the low gallery and the lane, and above all how cheap it is to try again after the door shuts in your face.
- The closet, its slit of light, and the shape on its wall.
- The garden's idea, the thorn that grows only in the shade, and the walk home without cover.
- The beads on the hoods.
- Losing each door as you use it, and the third brake that looks like the first two.
- The purpose of the machine, and the last day told by things.
- The ride.

### For the guide

1. **Play the boss's answer against its table of attacks.** Section 9 asks for both and never asks whether they agree. For every trick that beats a boss, go through its attacks one at a time and say what each does to somebody in the middle of the trick.
2. **Say which rooms the random test is for.** Section 4 gives it for the last room only. In a dungeon of three puzzles the middle one needs a figure too, and the first may be let off.
3. **A sentence for a friend has to be true.** Question 1 of section 13 could ask for the lines in the room script that make it so.
4. **When the design says that a player can do something extra, ask the plan checker whether they can.** It's only asked about what's needed, so a promise that nothing depends on is never tested.

## Loop 1, round 2: Can we build it? (the second reader, 2026-12-30)

**Not as it's drawn. Yes, once nine things are changed, and none of them touches the idea.** The heart of it is sound: a stone with a few fixed places, a table of which squares each place burns, and doors that read the same table. Skyrim has burning light that works nearly this way. What fails is how some of it is done. The light can't be 730 boxes, the low gallery has no light on its floor to show the danger, and the call that stiffens the lizards also lets you walk through them. The trap that wins the boss fight has the player bitten while they're still at the winch, and the last ride isn't needed. No plugin of our own is needed.

**What I read, and what I couldn't.** I read the design whole, section 14 of the guide, *how things move* and *what plugins can add* whole. In *what's in Skyrim*, *the mechanics* and *the blocks* I read the parts that bear on this design, and not every line. I also opened [puzzle mechanics](../../../../../docs/research/dungeon-design/puzzle-mechanics.md), [low gaps, falls and climbing](../../../../../docs/research/skyrim/minor-place-promises.md), [the creature catalogue](../../../../../docs/research/dungeon-design/v2/enemies.md), [the audit of modding notes](../../../../../docs/research/modding-skills/AUDIT.md), and the public source of two mods that we have: [Papyrus Extender](https://github.com/powerof3/PapyrusExtenderSSE/blob/master/src/Papyrus/Functions/Actor.cpp) and [True Directional Movement](https://github.com/ersh1/TrueDirectionalMovement/blob/master/src/DirectionalMovementHandler.cpp). That's today's source, and our installed copies may differ. I ran `spire.py` on a copy. The game's files aren't on this machine, and the Creation Kit's pages refused me. "Summary" means a search engine's account of a page that I haven't opened. Those are leads, not facts. Nothing here has been tried in the game. Bare line numbers are lines of `design.md`.

### What has to change

1. **The burning light: one question asked often, and not 730 boxes. No, as written.** Three things are against the boxes (678).
   - The player is standing still at a winch when the new set comes on round them. The Creation Kit's page says that when a box comes back it "may" send "entered" for "some or all" of what's inside, and that "entered" and "left" can come in the wrong order (summary of [OnTriggerEnter](https://ck.uesp.net/wiki/OnTriggerEnter_-_ObjectReference); also `AUDIT.md`, 650). So somebody could stand in the sun unhurt, or burn in the shade.
   - The same wiki asks for boxes at least 128 units thick each way, which is 1.8 metres (`puzzle-mechanics.md`, 12). Many of these are one metre.
   - The lizards already need a number "from the square it's on" (688). So the design has two ways of asking the same thing.

   *Cure:* one script asks where the player is about four times a second, turns that into a square, and looks it up in the table for the stone's place. It does the same for each lizard that's awake. The boxes go. It must count the two seconds by the clock and not by its own beats, because one measured note has short waits stretching to between half a second and a second in a heavy game (`AUDIT.md`, 688, measured in VR). With the design's beats of half a second, somebody could die anywhere from one and a half seconds to over two. The harm itself is better as a spell that's put on and taken off, so that it runs smoothly. **Yes after a trial.** The plainer version (Skyrim's own script on boxes) has the first two faults as well, so it isn't a safe thing to fall back on for the switching.

2. **In the low gallery the floor is never lit. Only in the plainer version.** The design shows danger by "bright floor and wall pieces cut to the same boxes" (679). There the light comes up past the edge of the floor. I asked `spire.py` how many squares are lit at different heights:

   | Height above the floor | Squares lit, over the nine places |
   |---|---|
   | 5 cm | none |
   | Half a metre | 58 to 66 |
   | One metre | 152 to 181 |
   | A head, 1.6 m (what burns you) | 175 to 278 |

   So there's nothing to paint on the floor, and in a good many squares only your head is in the light. A player looking at their feet sees shade and burns. *Cure:* show it on what the light does touch, which is the walls, the panels and the ceiling, and hang a slanting sheet of lit dust whose lower edge is the edge of the light. Then burn from chest height and not from the top of the head, or move the edge of the harm in by a square. This has to be looked at in the game before the gallery is built, because the whole puzzle is reading that light. In the upper two galleries the bright pieces are fine.

3. **For three seconds after every pull, nothing burns anywhere.** "Both the old set and the new are off" while the stone moves (680). That's 16 metres at a run and 21 at a sprint, through anything. I let a player do that after every pull in the proof, and no gallery got any shorter: still 3, 9 and 8 pulls or acts, or 6 in the low one for the reckless player. But it takes away the trap on the spur (451), and gives three free seconds on the sand. *Cure:* the old squares burn until the stone is halfway, and the new ones from then on. With change 1 that's one line.

4. **`FreezeActor` makes a ghost of the lizard. No, by that road.** I read what it does. Its first kind switches the creature's thinking off, and also sets "no character collisions" and stops its body recording knocks. So by its own code you'd walk straight through the two in the lane that "fill it" (477). It does nothing at all if the creature's body isn't loaded. Whether something frozen like that can be hurt and die, I couldn't find out. A measured note says that a body can vanish if its thinking is switched back on after it has died (`AUDIT.md`, 710). *What to try, in this order:* the call's second kind, which holds the body rigid as paralysis does and may be nearer to "stiff as wood". Then thinking switched off with `EnableAI`, and nothing else. Then a slow so strong that it can't take a step, with its blows taken away. That last one doesn't look like a statue, but it's solid and it can be hurt. The design's own plainer version, paralysis, drops it as a loose rag (`AUDIT.md`, 667), so "facing you, one foot off the ground" is lost. For the lane, use a still model of a lizard that's switched for the live one, or that breaks when it's killed. **Yes after a trial.**

5. **The Sunfed's trap doesn't add up. No, as timed.** The rules say that you turn a winch for a second and the stone hangs in its new place three seconds after that (85), and that every pull takes four seconds (668). The table has the stone arriving at 3.5 and the player "9 metres on" after 1.8 seconds, which leaves no time for the turning (546 to 553). The winch is about four metres from the near side of the arch. At the design's own 5 metres a second, the beast's head gets there in under a second, while you still have both hands on the winch. *Cure:* turn it when the beast is about ten metres short of the arch. Then it's nearly three seconds from you when you start. You're about nine metres round when it gets to the winch, its tail is through at about 3.8 seconds, and the slab falls at 4 to 4.5. That's half a second to spare, and it can only be settled by trying it. Or put the winch 12 metres along from the arch. The first reader has a fault with the same trap, so do both together.

6. **"It can't turn round in the ring" isn't something the game does for us.** Nothing in our files says that a creature is stopped from turning by walls nearer than its own length. The catalogue only says that sabre cats turn slowly and are very fast (`enemies.md`, 336). It may well turn on the spot with its tail through the wall. If it does, the 68 metres round to the other arch (552) are gone, and it goes back to the slab and stands there. That's no loss, because it stiffens at ten seconds either way. *Cure:* write the fight so that both are all right. **And its speed has no source.** The table's "1 x the player's" is its **level**, not its speed (*measured*, 1254; the design reads it as speed at 704). The sabre cat's own run may be about 8 metres a second, going by another project's notes (summary of [this](https://github.com/Ggargur/skyforge/pull/255)), and that's faster than a sprint. So set the speed ourselves, for the small ones and the big one. The level has to be fixed too, or it grows with the player.

7. **The leaps are switched off on that body, and none of the signs is known to exist. Only in the plainer version.** The Megalania's list has both leaps with no harm, a chance of nought and a rest of 999 seconds (`skyrim-measured-beasts.jsonl`, line 14). So the lunge and the charge have to be switched on in a copy of ours, and what they look like on this body has to be seen first. How long any attack takes to come wasn't measured (*measured*, 1176). So "0.9 seconds", "its tail goes stiff", "rakes the sand twice with one claw", "the mouth stays open" and "the other shoulder lifts" (575 to 581) are wishes. Its list of other movements is: a growl and run, a warning, a stagger, two sizes of recoil, lying down and looking left and right, sitting, feeding and turning (line 304). From those: the warning before the charge, the large recoil when it hits a stone, and the stagger with a circle of harm for the thrash. "Two bites, one after the other" and "it bites the stone" aren't in it. Write the signs from the game, after watching each attack.

8. **After a save, the statues are awake.** "Each lizard's coldness starts at nothing" when the room loads (711). Nothing is warm. So somebody who saves in the lane comes back to two lizards that can move for seven seconds. *Cure:* one that loads in the dark starts stiff. **And a place resets** after 10 days, or 30 once it's cleared: creatures, doors and what a script remembers go back, and what's switched on or off doesn't (`puzzle-mechanics.md`, 88 and 100). Then the stone and its light would disagree. Mark this dungeon as one that never resets, and keep the stone's place, the bolt, the broken arches and the bar in a quest.

9. **The lizard on the hood has no way to be there. Only in the plainer version.** Row 695 says "ambush packages, Skyrim does it". Of the 1,089 creatures that ambush indoors, the only ones that come from above are spiders, out of a waiting place made for them (*measured*, 875 and 889 and the table after it). I found nothing for a creature on a ledge with no walking mesh. *Cure:* a still model lies on the hood. When it's due, that's switched off and a live one is switched on behind the hood and comes round it. Or it lies along the foot of the wall, which the catalogue suggests (`enemies.md`, 294) and which its body can do.

### The light, the shade and the machinery

| What | Verdict | Why |
|---|---|---|
| Light that burns, and shade that doesn't | **Yes after a trial**, by change 1 | `bwcLightDamageTrigger` in the Twilight Sepulcher takes 5 or 20 in the hundred each half second (*measured*, 301) |
| The shade looks like shade | **Yes after a trial**, and it's the one I'd look at first after change 1 | One light has to reach over 30 metres. Our files don't say whether a light that casts no shadow stops at a panel. If it doesn't, the safe side of a panel is as bright as the rest. *Plainer:* a weak even glow for the place, a small shadow-casting light at the stone, and the bright pieces doing the work. No spot in Skyrim has more than four shadow-casting lights (`skyrim-asset-methods.md`, 236) |
| Light through a door that has just opened | **Has to be decided** | `spire.py` takes every slab as shut for the light, even when it's open. On the sand the arches do change it, so the sand needs a set for each place *and* each state of the arches, the broken ones too |
| **The shield held up** | **Yes after a trial** | Asking for "is blocking" is marked as unproven in our notes (`AUDIT.md`, 703). What helps: our third-person mod turns the player to where the camera points while they block, by default. So you point the camera at the stone and walk sideways or backwards, not seeing where you're going. When you've locked on to a lizard, that's switched off and you face the lizard, so the light gets you. That's a lovely fight, but the player has to be able to see why. Whether holding it up slows you to a walk with our combat mods isn't in our files. If it doesn't, the garden's crossing is easier than it reads. *Plainer:* the design's own |
| The shield on a hook | **Yes** | One thing taken, one switched on, a number changed |
| **The small stone in the hand** | **Yes after a trial** | Swapping it for a torch of ours puts it in the left hand and puts away a shield, a bow or a two-hander. Nothing says so in the design. The twelve seconds must start when it's in the hand. The slab should ask whether they *have* the lit stone, not whether they're holding it, or somebody puts it away and walks through. It has to be a thing that can't be dropped or sold. *Plainer:* the design's own, and it's nearly as good |
| The slabs | **Yes after a trial** | Skyrim's gates (*moving things*, section 2). The walking mesh with a box that comes and goes is that page's trial T2 |
| **A slab that falls on you takes 88 and throws you to one side** (95) | **Only in the plainer version** | Not in the table. A gate doesn't do it by itself. Use a circle of harm under it, and move the player to a marker on the side they came from |
| A slab that lands on the beast's back, stops, and comes down later (555) | **Only in the plainer version** | Not in the table. It would be a third position. Have the slab wait until there's nobody under it |
| The stone and its chains | **Yes** | Moved between fixed markers (*moving things*, 68 and 117). Give it no solid part, since nobody can touch it. The chains can't stretch or swing while it moves, so they're hidden by the flash and come back at the end: 16 places and four chains, 64 pieces |
| The winch, brakes, cups and bolt in their own room | **Yes after a trial**, and it comes before all the others | Our quest form refuses it (`tools/questform/rules.py`, about 1084) and our place builder writes no such link (*moving things*, 73 to 77) |
| The beads | **Yes** | Switched with the slabs |
| The rod's mirror | **Yes after a trial** | It comes on round somebody who's already there, which is change 1 again |
| The mirror shield that "turns back one spell in three" (485) | **Only in the plainer version**, until somebody finds one | Not in the table. A chosen new enchantment is a new piece of work for our tools (`minor-place-promises.md`, 56). Use one that Skyrim already puts on a shield |
| A staff that throws fire and also lights (467) | **Fire yes. Light after a trial** | The second half isn't in the table |
| The ticking that follows the lit wall (628) | **Yes after a trial** | One set of sounds for each place, switched like the lights |
| Doors on the top step, in water to the waist | **Yes** | Skyrim has them (`minor-place-promises.md`, 63) |

**Floors that move under somebody.** There's only one, the lift. Moving the player and the platform together with the controls off is a fall-back that nobody has tried (*moving things*, 267), and forum posts report that the solid part of a moved thing is left behind and that riders slip (summary of [this thread](https://www.gamesas.com/getting-collisions-move-with-translateto-t260961.html)). It comes at the very end, 24 metres up, and a save in the middle is the worst place for one. The design rests nothing on it. **Only in the plainer version**, unless trial T3a on the rising floor goes well. The dark screen can come after four seconds of light sinking past the bars.

### The creatures

| What | Verdict | Why |
|---|---|---|
| The small ones at half size | **Yes** | A little over a metre high and four long, so they fit everywhere. Their reach, speed, bite and level are all ours to set, on a copy |
| They go back to the light when they're cold | **Yes after a trial** | A creature that's fighting doesn't go for a walk because it has an errand. Our own held people needed a flag to ignore the fight (`blocks.md`, 102). *Plainer:* it stops where it is |
| Blows do half in the light and triple when it's stiff | **Yes after a trial** | Known parts. One great blow on a stiff Sunfed can take more than a third, so the script has to stop it at each third |
| They keep to their own walks | **Yes after a trial** | The slab's box has to turn them back. What one does when it sees you across the hollow and there's no way round isn't in the design |
| The Sunfed following the stone about, seen from above | **Yes after a trial** | It has to be peaceful until you're on the sand, or it starts a fight with somebody two floors up. Skyrim's ambushers wait that way, with their wish to fight at nought (*measured*, "How it is built"). It's far below you and it's the best cheap thing in the place |
| It lies down and gets up | **Yes** | In its list of movements |
| It heals in the light, the hot air round it, going to the spot under the sun | **Yes after a trial** | As the design says. "Nobody within nine metres" has to say whether a summoned creature counts. If it does, a mage sends one in and shoots from the dark |
| It breaks a slab | **Yes after a trial** | One piece switched for another. The box that shuts the walking mesh has to go at the same moment |
| The stone let down on it | **Yes** | A circle of harm |
| Frost that takes a second off (587) | **Yes after a trial** | Not in the table. It's one more thing to catch, and it could go |
| Paralysis and calm, which the player may have | **Has to be decided** | Both are in our spell list (`puzzle-mechanics.md`, 36 to 41). Either ends the fight without the light. Make the Sunfed proof against them |
| The collar | **Yes after a trial** | It has to be fitted to this skeleton. *Plainer:* paint it into the Sunfed's own skin |
| Bites that land where the jaw is | **Yes** | Our file for that has a block for big lizards (`newworld/sources/precision/blocks.json`, "Big cats and lizards"). Try it at the size used |
| Where the Megalania comes from | **Has to be asked** | Copying its record into ours needs its maker's word before we publish (`mods/dependencies.json`, "megalania"). That's true wherever we use it, not only here |

### How many fight, and how much is in view

One at a time, two in the lane, and the Sunfed alone. That's light. What's in view is heavier: three galleries and the sand, all through lattice, in one indoor place, always. I found no figure to say whether it's too much. Make the lattice in long pieces, and don't put loose things on the far walks. Changing over about 60 bright pieces at once is also untried, and the flash covers it.

### The bill, counted again

| | The design says | I count |
|---|---|---|
| New models | 14 | About 40. Not counted by the design: bright pieces for wall and ceiling as well as floor, the sheet of lit dust, the lattice and its foot, racks with holes, hooks, brakes, the bolt, the bronze lines, the closet's plate and polished slab, the staff, the second shield and the burnt one, the cage, its gate and its glass, the standing stones, the beds with ash and thorn, about ten reliefs, burnt bodies and dried wardens, two still lizards, the pin. Some may be found among what we hold |
| Of those, models that move by themselves | 4 | 6: winch, slab, brake, bolt, cage gate, closet plate. None of our tools has written one yet (*moving things*, 53 to 55) |
| Moved by script | In the four | 2: the stone, and the lift if it's kept |
| Scripts | 3 | About 8: the stone and its doors; the burning and the shield; the small stone and its cups; hot and cold for the lizards; the Sunfed's three parts; the hook; what's under a falling slab; the closet. A ninth for the lift |
| Spells and effects | 5 | About 9 |
| Creatures | None new | None new, but two copies of ours, small and large, each with its own speed, reach, level and attacks |
| Plugins | None | None |
| Work on our own tools | One | The lever in its own room |

**What another dungeon could use:** the lever (nearly all of them), the winch, slab and eye (any old temple), the harm read from a table (steam, cold, falling water), the shield on a hook, and hot and cold for any lizard. The stone, the small stone and the Sunfed's fight are for this place only. The guide allows one or two things "made of known parts". There are four here: the burning table with the shield, the carried stone, the stiff lizards, and the ride. Take the plainer version of the ride. If the carried stone takes its plainer version too, two are left, and they are the dungeon.

### To be tried first, in this order

1. A winch that moves a stone and shuts a slab in the same room, by our own builder. Save in the middle of a pull.
2. The table: stand still while the light changes round you, walk along an edge, die at two seconds, and do it again when the game is busy.
3. The shield, facing it and not, in first and third person, with and without a lock on a lizard. Measure how fast you walk.
4. How the light looks: one panel in the high gallery, and ten metres of the low one lit from below. Ask somebody who hasn't read this where it's safe.
5. A lizard stiffened each of the ways in change 4: is it solid, can it be hurt, does it die properly, and is it the same after a load?
6. The Megalania at both sizes: its speed, how it turns in five metres, both leaps, and how long each attack takes to come.
7. The trap in the ring, with the figures from 6. *If it fails,* the slab waits for the beast and not for the clock.
8. The small stone in the hand.

## Loop 1, round 2: what was done about it (2026-12-30)

The idea hasn't changed. The garden is a new puzzle, the boss's trap has been worked out again, everything that was hard to build has gone or has a plainer form, and four things that were too like the guide's own example have gone. `puzzle.js` still plays the version before this one. It's brought into line when the design has passed.

### The design review's faults

1. **The boss's trap and its attacks.** *Cured.* The end of each chain is now in a corner of the ring, 14 metres from its arch. The table in section 6 goes second by second, with the pull taking its full four seconds, the distance between you and the beast, and what each attack could do at that moment. The beast never comes nearer than nine metres if you take hold as its head comes under the arch. The lunge covers six. The long leap goes straight, and you're round the corner. Half a second late still works, and a second late costs you the lunge, and it's said that this is the price of being late. The attacks table has a column for the ring. The second part has its own table of what makes it harder. `spire.py trap` prints the figures for both arches and five moments of starting. The wrong 17 and 68 metres are gone.
2. **The garden.** *A new puzzle.* There's one shield and there are two black eyes, side by side in a sunken bed. The first plan that anybody makes is to hang the shield on the way out's eye. It works, the way out opens, and three pulls and 109 metres later you're at a shut slab with the way out three metres behind it. The bronze line leads you back to the eye that you left bare. The answer is to hang it on the other eye first, walk the round without it, and move it when you come back into the bed from the other end. Random play gets out 7 times in 100 within 20 acts, 14 within 40 and 35 within 100. It was 13, 36 and 75. That's one in seven and not the one in ten that was hoped for. A version at one in nine exists, and it takes two laps, so I left it. The longest run for a careful player is under six metres, daring fourteen gains nothing, and nobody's ever stuck. **I can't say how far a fresh reader's first plan gets, because I've read the answer.** The program that takes "hang it on the way out's eye at the first chance" fails from there in every order of pulls.
3. **The beast follows for the whole hour.** *Cured, the better way.* It moves from the first haul and at every pull after it. The seven answers, the high gallery, the surprises table, section 6 and section 12 all say so.
4. **Two things that weren't so.** The shield never leaves the garden, and section 2 says that now. The six-pull answer has no long run in it. Because the low gallery burns from the chest up now, six pulls is the answer for everybody, with no run over six metres. It passes the closet while that's shut, and **that's meant**: the staff is for whoever turns aside, and costs two more pulls and 68 metres. The lizard round the hood meets both.
5. **The small rules.** The sleeve browns, glows and hisses. Six painted eggshells lie in the warm bed, and the lizards live on the grubs in it and on each other.

### What would have made each a 10

| | What was asked for | What was done |
|---|---|---|
| The idea | Racks that do something | The last full rack stands by the way out of the low gallery. When the sun comes north its eleven stones light up across the hollow, and that's how the player learns what a small stone is for. It replaces the cup on the walk |
| Pull | The beast moving from the first haul | Done |
| The areas | A stretch of the garden that isn't a walk round the edge | The sunken bed: down 1.6 metres, green, wet, and dark, with the light going by overhead. You go in from one end the first time and from the other the second |
| The challenge | A first plan that fails late | Fault 2 |
| Enemies | Trap and attacks agree, and a small lizard that asks something else | Fault 1. The lizard in the bed lies on warm rotting leaf, and shade doesn't stop it. It has to be brought out on cold stone |
| Traps | A surprise in the garden that isn't the west lizard | The same one. It stands up out of the leaves the second time you come, when you've no shield. The west lizard is gone |
| Making sense | The wrong statements | Faults 1, 3, 4 and 5 |
| Pace | The last lap shorter, or changed | From the bed to the way out is 18 metres. The garden is 199 metres and was 239. The low gallery is 185 and was 248 |
| The story | Where the small lizards came from, by one thing | The eggshells. One has the mark that's on the Sunfed's collar |
| The reward | A reason in the last fight to be glad of the staff | A wound from the rod doesn't close in the light for twenty seconds. Every other wound from a distance does |
| Being remembered | The beast following for the whole hour | Done |

### The table against the guide's own examples

It's in section 1, against both, fourteen jobs long. Before this round there were **five** things in common with the House of Sliding Stones: a heavy thing worked from the wall between stops, gates that shut when it moves on, the chest in sight from the first walk, a shield that turned spells aside, and a way out into the first room. The last three have gone. The chest is under a stone roof, the mirror shield only takes the edge off fire, and you come up behind the altar in the open air. The winches are now the ends of the four chains that our record gives the stone. **Two are left with that example, and two with the Moulting House** (a thing you leave behind, and a beast that goes where something of yours is).

### The build check's nine changes

1. **The light:** a table of squares, asked four times a second by one script, for the player and for every lizard that's awake. No boxes. The two seconds go by the clock, and the harm is a spell put on and taken off.
2. **The low gallery:** the danger is shown on the panels, the walls and the ceiling, and by a slanting sheet of lit dust. It burns from chest height, 1.2 metres, and the gallery was solved again at that height. The small lizards have a table at one metre, and it differs by six squares at most.
3. **While the chain runs:** the old squares burn until the stone is halfway, and then the new ones.
4. **Stiff lizards:** three ways to try, in the reader's order, and none is the one that lets you walk through them. The last resort is a strong slow. A still model for the lane is there only if all three look wrong.
5. **The trap's times:** fault 1.
6. **Turning in the ring:** the trap works whether it turns or not. Its speed and level are set on our own copy.
7. **The leaps and the signs:** the leaps are switched on in our copy, and every sign is now a movement from the body's own list. "Two bites" and "it bites the stone" are gone. The seconds are marked as what we're after.
8. **Saves and resets:** what loads in the dark starts stiff. The place is marked never to reset, and a quest holds the stone, the shield's eye, the bolt, the bar and the arches.
9. **The hood lizard** lies on the floor on the hood's sunny side and comes round it. The ride is a loading door after four seconds of sinking light.

**The other verdicts.** Light through an open slab was worked out: it's one or two squares, in the doorway, so the galleries' tables take slabs as shut, and the sand has a table for each state of its arches. The slab waits for whoever is under it. The carried light is a light on the player, as Candlelight is, so nothing is put away and it can't be dropped. Cold lizards stop where they are. One that can't get to you doesn't start a fight. The Sunfed is peaceful until you're on the sand, a called-up creature doesn't stop it healing, no blow takes it past its third, and it can't be paralysed or calmed. Frost, the hot air and the yellow glass are gone. The collar is painted on. The maker of the Megalania has to be asked, and it says so.

### The bill

It's counted room by room in section 12: **10 new models and 5 new surfaces on models we have** (the reader counted about 40), **one that moves by itself** (6), one thing moved by a script (2), **5 scripts** (8) and **6 spells** (9). What brought it down was looking through our lists of held models for each thing by name: a pull chain with a ring, an anchor chain, the vakka stone, levers, a pedestal that fires when its load is lifted, a cage with a gate that opens, planters, Argonian eggs, burnt bodies and a staff. Nobody has looked at them in this place yet, and each that looks wrong adds one.

### Checks

`spire.py` for all three galleries, careful and reckless. The plan checker finds no fault in 21,078 states, and nothing can be left out of the garden's answer: the shield has to hang on both eyes. `plan.json`, `plan.svg` and `maps.txt` are made from the same `spire.json`.

## Loop 1, round 3: a fresh reader's review of the design (2026-12-30)

**It doesn't pass as it stands, but only one thing stops it, and that's a small change.** In the last part of the boss fight, somebody who has the staff can stand in the dark and shoot the Sunfed dead, and the design gives it no answer. That breaks a rule of section 9. The new garden works: its first good plan fails a whole round later, for a reason you can see. I found no serious fault.

I wrote my marks and my own table against both examples before I opened this file or the designer's table (section 1, "Beside the worked examples"). One mark changed afterwards, and I say which. I ran a copy of `spire.py` outside the repository, a small program of my own for the garden's doors and for the wrong plan, and the plan checker on a copy of `plan.json` (no fault, 21,078 states).

### How far my own first plans got

I read each gallery's plan and door table first, which a player has to find out by walking. The design also gives things away before the puzzles: the table in section 1 says which eye gets the shade first, and that the lane has to be entered dark. So I can't claim either as found, and I say below what I'd have done without them.

- **The high gallery.** My first plan was the answer: north, north, round by the east, south twice, out. There's nothing to be wrong about. As the opening room it's let off.
- **The garden.** Without the hint I'd have hung the shield on the way out's eye, as the design expects. It's the eye with the walking figures, and you hear the slab go up 16 metres off. Then west, north and east with three pulls, and I'd have stood at the south-east slab, shut, with the way out three metres behind it. That's 161 metres from the door, nearly all of the plan, and it's the last slab that stops it. The bronze line says why. The second plan takes two thoughts and not one: the other eye first, and then come back into the bed from the far end and move the shield. My own search of the doors finds seven acts and the same order.
  - **What it cost.** Being wrong and then right is 411 metres, against 199. It takes about 274 health running or 204 sprinting, against 125 and 93. So the mistake costs about 150 or 110 more, and not "about a hundred".
  - **Did I enjoy it?** Yes. It's the good sort of wrong, because the plan was sensible, and the slab that stops you is also the clue. The way back is less fun: 77 metres to the west chain and then the same round again, with nothing new in it until the leaves stand up.
- **The low gallery.** My order of pulls was south, west, north, north, and then a shining stone and a run at the door. That's four pulls, and it fails in the last two seconds. The cure is two pulls on the east chain. It's cheap, it's funny, and it's still the best mistake in the building. Getting the sun to the north is less of a puzzle than it looks, because each pull opens the one slab that leads to the next chain.

### Rules broken

1. **"There's nowhere that somebody can stand for the whole fight and shoot. Check every ledge and corner for that," and "A stage that has no answer to that is over" (section 9).** *Middling.* It's the third part.
   - Section 6 says that the Sunfed "won't go into the ring any more", and that it runs "to lie right under the sun". By then both arches are broken and the sun hangs in the north-east.
   - On the design's own squares, twenty dark squares of the ring see it lying there through the north arch. The nearest is 12 metres off. Round 1 was told that it "never lies in line with an arch", and that isn't so.
   - Without the staff its wounds close, so that's no use to anybody. But "a wound from the rod stays open for twenty seconds", and section 12 builds that as a mark that stops *all* its healing. One bolt every twenty seconds, and an archer's arrows (67 each) finish the last 290 in about five shots, from the dark, with no risk. "An archer has no safe spot" is untrue for whoever has the prize, and they miss the best moment of the fight.

**How I checked the rest.** I went through section 1's rules, section 4's ten steps, sections 8 to 10, 13 and 14, and the owner's words, one at a time. Kept: the damage and health for the band; a short way out; a faint sign for every trap; no way round a puzzle; nobody shut in; the boss needed for the pin; climbing that gains nothing; cover decided everywhere; no two rooms with the same realisation; no smoke; no loose physics; nothing that the owner has cut (the walking wardens stay dead); the length, with its reason.

**What opens and stays open.** The bar on the home stair, the bolt at the end of the lane and the two broken arches stay open for good. None of them lets anybody past a puzzle they haven't done, because the first two can be opened only from the far side and the arches only by the fight. The slabs shut again by themselves, by where the sun is.

### Does it do what this kind is for?

**Yes.** One mechanic, made of the building, changes its job in every room. Both of the middle puzzles now have a first plan that fails late, and random play gets out of the garden 7 times in 100 within 20 acts and 35 within 100. That's still a little over one in three at the longest, but a hundred acts in this garden is hours of walking.

### Marks

| | Mark | What shows it | What would make it a 10 |
|---|---|---|---|
| **The idea** | 9 | "Its chains only ever pull it towards you." It's from our own record and the lore, and it can be said in a breath | The reason for the chains being true in the low gallery as well (fault 2) |
| **Pull** | 8 | The point of light with "something long and pale" under it, and the way out of the last gallery open from the first step. The garden's pull is weaker: you want to get out of it, but nothing in it draws you on | Something seen across the garden that you want, as the slit of light does below |
| **The areas** | 8 | The sunken bed is the change that was needed, green and wet and dark, and entered from both ends. The spur, the light on the ceiling and the lane are all their own. The high gallery and the garden are still the same square ring, walked the same way round | One side of the high gallery that isn't flat, or isn't a walk |
| **The challenge** | 8 | The garden's slab with the way out behind it, and the lane's door in your face. But the garden turns on a choice between two eyes, so the second try is nearly bound to be right, and the high gallery asks for no thought | A garden with a second sensible plan that also fails, or something new to work out on the second round |
| **Enemies and bosses** | 7 | Shutting it in the dark by a door that you lose is excellent, and now the seconds and the attacks agree. The bed's lizard turns the rule round. I had 8 when I marked it cold. I took one off when I'd worked out that arrows count too while the rod's mark is on, so the last part can be over in five shots | The last part having an answer to somebody in the ring (rule 1) |
| **Traps and surprises** | 8 | The closet, whose careful side is the wrong one, and the heap that lay under the warden's hand. The spur's hood shades one side only | The heap following a rule that the player could find (fault 4) |
| **Making sense** | 8 | Every slab, burn and death can be explained afterwards, and the beads say what each pull did. The history doesn't fit the low gallery | Faults 2 to 5 put right |
| **Pace and length** | 8 | Quiet cells between loud galleries, a garden of 199 metres with a last lap of 18, and a quick lane. A wrong plan in the garden is another 212 metres of ground you know | Something changed on the way round the second time |
| **The story and the people** | 9 | The six facing the same way, the marks under the slab, the worn hollow under a dead hand, the painted eggshells | The sun coming to a rack in a way that shows the wardens' day |
| **The reward and the end** | 8 | The staff, seen through a slit and paid for with two pulls. Coming up behind the altar with your shield still on its hook below. The staff is now worth too much in the last fight | The staff helping in the last fight without ending it |
| **Being remembered** | 9 | "I had to leave my only bit of shade hanging on a wall and run home without it", and something on the sand that gets up and walks after every pull | |

### Is it the worked example again?

No, but it's near the line. This is my own table, made before the designer's, with only the jobs where I found something. Every other row of the two examples has no partner here.

| Job in the example | Where I found it here | In common? |
|---|---|---|
| *Sliding Stones.* A winch sends a great stone on to its next stop | A chain brings the sun on to its next stop | Yes, in the handling. The job is the opposite: there it's your shelter, and here it's the danger |
| *Sliding Stones.* The thing that shelters you is also what holds the gate | The shield, on an eye | Yes |
| *Sliding Stones.* The keeper's own darts hit him too | The sun dropped on the beast | Half. Light mostly heals it |
| *Sliding Stones.* The prize is a buckler against darts | The mirror shield against fire | Half. It's the lesser prize, and our record names it |
| *Moulting House.* You leave your protection behind to hold the way, and run without it | The run home from the bed | Yes |
| *Moulting House.* Two pans and one skin, and the obvious pan is wrong | Two eyes and one shield, and the obvious eye is wrong | Near. It's the row above again, but here the shield has to hang on both, in order, and that's new |
| *Moulting House.* A beast goes to what you've left, lies down there, and that's what you needed | The Sunfed goes to lie under the sun, and you drop it | Yes |
| *Moulting House.* The house reared the beast | So did the wardens | Half |

That's two clear ones with each, and the designer's table says the same. It leaves out the two pans, and it should have them, because that's the garden's nearest relation. Don't add anything more that's like either.

### Following everything that runs

- **The light.** From the stone, at 27, 21 and 8.5 metres and at last on the sand, to each table of squares. No square of the two upper walks is lit from a lower place. When the sun is let down, the yellow eyes above shut and the black ones open, and nobody's caught, because both cells have a stair home.
- **The sap.** From the basin on the top step (over 34 metres) by a pipe to the bed (16.4). It runs downhill, but it isn't finished: see fault 5.
- **The chains and the lift.** They stop with the sun on the sand. The chest, the pin and the way up don't need them any more.
- **The heat of the bed.** It comes from rotting leaf and not from the sun, so it goes on when the sun is gone. The beast in it has been awake all these years, with the black-eyed slabs open in the dark. That's a good thought and it holds.

### Faults, worst first

1. **The last part of the fight can be won from the dark with the staff.** *A small change.* See rule 1. Either the beast has an answer, or the mark does less. For instance: when it's hurt in the third part it gets up and lies where the stones hide it from both arches; or only the rod's own wound stays open, and arrows close; or it leaps through the broken arch, which its long leap of 12 metres would just do. Then try it from those twenty squares.
2. **The reason for the chains fails in the gallery where the player sees a rack work.** *A small change, in the story.* Section 1 says that a stone "fills only while the great one shines on it from close by", and that this is why a chain pulls the sun to its own side. It also says that the last rack lights "when the sun comes to that side". In the low gallery it's the other way about: the rack in the south lights when the sun is in the *north*, and the inner cup when it's as far off as it goes. A warden there who pulled the sun to their own side would have put their own rack out. Say what this gallery was for instead. Perhaps two wardens worked it, each filling the other's side, or it's where the light had to come from below to finish the stones.
3. **The table of surprises puts the player at the wrong chain.** *A small change.* "Eleven stars light up" is given "At the west chain, looking across the hollow". The west chain can't bring the sun north. It's the north chain, and the view from there is right across the hollow to the rack, which is better. In the same way, section 6 has the beast "running to the middle" in the third part, when the sun is in the north-east. The 11 metres are right for that.
4. **The heap in the bed obeys a rule that nobody could find.** *A small change.* It wakes within three metres, but only if you come "without the shield". Nothing else in the building cares about that. The design then says that you can "find it the first time, from behind the shield, and have the fight then". Let it wake for anybody who comes near. On the first visit the pier is just over three metres from it, so a player who goes straight there and back still doesn't disturb it, and the surprise is kept.
5. **The sap has no source and no end.** *A small change.* The pipe carries what "runs over from the basin", and the basin is filled by hand, by divers. For all the years before them nothing ran over, and the bed should have dried. Rain into an open basin would do it. Then say where it goes at the bottom of a trough that has had no drain for all that time, and draw the pipe, since it has to pass the high gallery.
6. **What the garden's mistake costs.** *A small change.* Section 9 says "about a hundred more". It's about 150 running and 110 sprinting. Running, the whole visit takes 274, which is more than any of the three players has (268, 196 and 172) without the leaves and a potion. If that's meant, say it with the right figure.

### Were the last round's faults cured?

- **The boss's trap against its attacks:** yes. `spire.py trap` gives nine metres between you and it, and the lunge covers six.
- **The garden:** yes, and it's a real cure and not a longer walk.
- **The beast following for the whole hour:** yes, everywhere I looked.
- **The two untrue statements:** yes. No careful run is over about six metres, and the shield stays in the garden.
- **The smoking sleeve, and the lizards' food and origin:** yes.
- **From round 1, the archer's safe spot:** no longer. It was closed by the healing, and the staff's new gift in this version opened it again.

### What to keep

- The garden as it is: both eyes in one place, the first plan that goes nearly all the way, and the way out three metres behind the slab that stops you.
- The bed, and that it's entered from both ends.
- The low gallery, the rack that lights up across the hollow, and the lane.
- The closet, the trap in the ring, and the third brake that looks like the first two.
- The staff mattering in the fight, once it's a help and not an answer.

### For the guide

1. **When a prize is given a new use, play the last fight again with it.** Section 5 (Dark Souls levels) asks for that, but nothing in section 4 or 9 does, and this is a puzzle dungeon. It should hold for every kind.
2. **Try the machine's purpose in every room, and not only in the first.** "Whoever built it had a reason" was checked here where the reason was thought of, and it fails two floors down, where the rule turns round.
3. **Work out what being wrong costs, as well as being right.** Section 8 asks for the sum of a perfect run. In a puzzle whose first plan is meant to fail, the run that matters most is the wrong one followed by the right one.
4. **Keep the design's own hints away from the puzzles.** The table of "one thing to realise" stands before the plans, so no reader can try the rooms fresh. Section 14 could put that table with the answers.

## Loop 1, round 3: Can we build it? (the second reader, 2026-12-30)

**Not yet. Three things in it can't work as written, and each has a small cure.** The stone kerb under the lattice blocks the light and the view that the two upper galleries depend on. In the boss's trap the beast gets closer than the table says, so being half a second late is punished. And whoever pulls the last lever burns to death by the design's own rule. The new garden can be built once the kerb is dealt with. Of the nine faults from the last build check, seven have gone, and two have come back in another place. The bill is about twice what the design says for models: **20 new models and 9 new surfaces**, not 10 and 5. No plugin of ours is needed.

**What I read, and what I couldn't.** I read `design.md`, `spire.py`, `maps.txt` and *how things move* whole, and in the other files named in the guide the parts that this design leans on. I ran `spire.py`, its trap and the plan checker on copies (no fault, 21,078 states, and the same `plan.json` comes out). I wrote small programs on the same squares, and the figures below come from those. I looked up every held piece in `story/data/sources/assets/`. That gives a name, a size and a record type and **no picture**, and the game's files aren't on this machine. So I can say that a piece exists and is the right size, and not that it looks right. Nothing here has been tried in the game.

### What has to change

1. **The kerb under the lattice. No, as written.** Section 3 stands the lattice of the high gallery and the garden on a solid foot 1.6 metres high, so that the stone can't reach a head from below. But the stone hangs only three metres above those floors, so the foot also shades the walk behind it from the stone's own light. I took every square that `spire.py` calls lit in the two galleries, and asked how much of it is lit at each height:

   | Height above the floor | High gallery | Garden |
   |---|---|---|
   | The floor | 0 in 100 | 0 in 100 |
   | 1 metre, the back of a small lizard | 9 | 12 |
   | 1.2 metres, a chest | 40 | 42 |
   | 1.6 metres, a head | 100 | 100 |

   So four things that the design needs aren't there:
   - No light falls on either floor. The bright pieces "laid on the squares that are lit", the hard bars of shade and the worn hollow "in the light" beside the warden have nothing to make them. It's the low gallery's old fault, two floors up. The last check called the bright pieces there "fine", and that was wrong.
   - A lizard one metre high is hardly ever in the light, so the one in the high gallery would be stiff when you meet it.
   - An eye at 1.7 metres can't look down over the foot. From one metre behind the lattice, the lowest thing you can see in the middle of the hollow is 24 metres above the sand. So "far below there's a white-gold point" and the beast that "gets up, walks until it's under the light again" can't be seen from the high gallery or the garden.
   - It can't be mended by moving the eye. If the stone's light can't reach your head, your eye can't see the stone.

   *Cure:* take the foot away, except along the sunken bed. There it has to stay, one metre high, or the light slants down on to the head of somebody standing in the trough. The tables are already worked out as if it weren't there, so no puzzle changes. When you arrive, the stone is low and in the middle, and even without a foot it reaches no square of the high walk. It matters only to somebody who goes back up later. With the stone at the garden's level, 427 to 640 of the high walk's 640 squares are lit from below. With it at the low gallery's level, 112 of the garden's are. Those need tables of their own, which `below()` can already make.

   **The beast is still hard to see.** Without the foot you have to stand within about a metre of the lattice to see the sand. The chains are on the outer wall, about four metres from it. *Cure:* let the beast wait three or four seconds before it gets up, so that somebody who has just pulled can walk over and look, and put a shaded place at the lattice near each chain.

2. **The trap in the ring. Yes after a trial, once the chain is moved.** `spire.py trap` measures along the ring, as if the beast ran to the chain and then turned the corner. A beast that wants you cuts the corner while you're still running back out of it. I let one 2.5 metres wide take the shortest clear way at 5 metres a second:

   | When you take hold | Nearest, by the design | Nearest, cutting the corner |
   |---|---|---|
   | As its head comes under the arch | 9 m | 6.8 m |
   | Half a second late | 6.5 m, "the lunge just misses" | 5.1 m, and the lunge covers 6 |
   | A second late | 4 m | 3.3 m |

   On time it still works. Half a second late it doesn't, and neither does losing half a second in turning round (5.1 metres). *Cure:* put the end of the chain just round the corner, on the west wall (squares 2,32 to 2,30). Then the figures are 9.0, 7.2 and 5.4, which is what the design wants. Do the same in the north-east. The beast's speed must really be 5: at 6 metres a second it comes to 3.5. The tail is through the arch in good time either way. Two smaller things. Light comes in at the open arch and lies about five metres along the ring to the west, so the beast's cold starts about a second later than the table says. And the north arch is open in the first part as well, so the warning to stop at 40 metres belongs to both parts.

3. **The last lever kills whoever pulls it. No, as placed.** The table in "The third part" has the player leave the shade at about second 3, pull at 5.5 and be back in shade at 7. That's more than three seconds of light, and two seconds in one go is death. The lever isn't "three metres" from the shade of stone A either. With the sun in the north-east, where the second part leaves it, the nearest shade is 5.8 metres off. That's 2.2 seconds there and back at a run and 1.6 at a sprint, before any pulling. *Cure:* put the lever in the shade behind A, at 26,23. That square is dark with the sun in the north-east and in the east.

4. **A lizard cools by where its head is, and not its middle.** In the garden you're told to back up to "the first bar of shade on the walk, three metres past the slab". It's there, and it's three metres wide. The lizard is four metres long and stops with its middle about three metres from you, so in most places its middle is still in the light and it never cools. *Cure:* the script asks for the square under its head. The Sunfed's figures are written that way already. **Yes after a trial** (trial 5).

### Have the last nine faults gone?

| | Fault | Now |
|---|---|---|
| 1 | 730 boxes for the light | **Gone.** One table and one script |
| 2 | Nothing lit on the floor to show the danger | **Gone from the low gallery**, which has the dust and burns from the chest. **There in the upper two** (change 1) |
| 3 | Three free seconds after every pull | **Gone.** The old squares burn until the stone is halfway |
| 4 | Frozen lizards that you walk through | **Gone.** Three ways to try, and none is that one |
| 5 | The trap's times | **Better, and not finished** (change 2) |
| 6 | Turning in the ring, and a speed with no source | **Gone.** It works either way, and we set the speed and the level |
| 7 | Leaps switched off, signs that don't exist | **Gone, with one thing to watch.** The leaps are switched on in our copy. The body's list has a growl and run, a warning, two combat idles, a stagger and two recoils (`skyrim-measured-beasts.jsonl`, 304, and not line 304 of `skyrim-measured.md`, where the design points). "It crouches", "steps onto one front foot" and "its head draws back" aren't in it. They may be how the attacks themselves begin, and trial 6 shows that |
| 8 | Statues awake after a save, and the place resetting | **Gone** |
| 9 | The lizard on the hood, and the ride | **Gone.** It lies on the floor, and the lift is a loading door |

### The garden, piece by piece

| What | Verdict | Why |
|---|---|---|
| Two black eyes and one shield | **Yes** | A thing given and taken back, and a number in the table. The doors do what the text says in all 65 states, and nobody is stuck |
| The eyes on the pier are lit from all three places | **Yes** | At 2.3 metres they clear any kerb. The hung shield just fits under a roof of 2.8 |
| The bed is dark for a player | **Yes, with a kerb of one metre along the bed** | Without any kerb the light comes down to 17.3 metres at the foot of the pier, and a head there is at 18. With one metre it passes over, and still reaches the eyes |
| The slab between the bed and the walk, with a lizard coming through after you | **Yes after a trial** | The walking mesh with a box that comes and goes, trial T2 of *how things move* |
| The lizard under the leaves | **Yes, moved a little** | It's at 15,33 and four metres long, in a trough nine metres long whose steps start at 16. It would lie on the steps and against the slab. Put its middle near 13,33, and keep its nose three metres from both eyes |
| "Knee-deep" leaf over it | **Only in the plainer version** | The held leaves are flat sheets with no thickness (`rtleaves01`, 4.9 by 2.8 metres, 4 cm). Heap them over a held mound, or it lies in plain sight |
| Crossing 14 metres behind the shield | **Yes after a trial** | Trial 3, as before |
| Stone beds down both sides of a walk five metres wide | **Yes** | The held planter is 2 by 2.5 metres and 1.05 high. Two of them leave one metre between, so they can't face each other where a lizard has to pass |

### The pieces we already have

| The design wants | What's in our lists | Would it do? |
|---|---|---|
| Pull chain with a ring | `genpullchain01`, 1.2 metres, worked by hand | **Yes.** It's kept in the Nordic folder, so somebody has to look at it (decision 0006) |
| Long chains to the stone | `shipanchorchain01`, 2.9 metres long and **6 to 8 cm thick** | **Only made larger.** At its own size it's a thread across 27 metres. About 74 metres of chain hang in each place, so it's some 380 pieces at its own size and 130 at three times |
| The sun, the small stones, the beads | `vakkastone`, 20 cm wide and half a metre tall | **Yes** |
| Lever | The design doesn't say which. King of the Murkmire has one of its own, `XanmeerLever01` | **Yes.** Use that one |
| Pedestal that fires when its load is lifted | `XanmeerTrapPedestal01`, 1.3 metres tall | **Yes.** A two-metre staff on top of it touches a three-metre roof, so sink it |
| Panels | `xanmeer_room_wallpartition`, 3.6 by 3.7 metres | **Yes** |
| Standing stones | `xanmeer_room_wallcornercolumn`. It's the **inside corner of a wall**, 1.8 metres wide and 3.8 tall | **No.** Use the free-standing `xanmeer_room_columnfull` at 1.6 times its size: 3.5 wide and 6 tall, a little fatter than the plan's. It has a flat top, and that's all right while the sun hangs, because the top is in the light. With the sun on the sand somebody could stand up there and shoot, so it still needs a point |
| The cage and its gate | `metalcage01`, 2.9 metres square and 4 tall, and `metalcagedoor01`, a door | **Yes.** It just takes the chest and a player. It's named as metal and not bronze |
| Planters, dead shrub, ash, a bed | All there | **Yes.** The shrub is 5.6 metres across, so it has to be made smaller |
| Eggs | `dragoneggs1` to `5`, whole, 34 by 44 cm | **No.** The design wants six *broken* shells. There's no broken egg in the lists |
| The nest | `creaturenest01hay`, with no size and no record | **Unknown.** Nobody has ever placed it |
| Snake statue for the spout | `snakestatue01`, **10.8 metres tall** | **Yes**, at a tenth of its size |
| Burnt bodies | Five, in the base game | **Yes** |
| A staff for the rod | `argstaff`, a bone staff of 1.6 metres | **Yes**, with the stone joined on |
| A shield to repaint | No piece is named. There's no bronze or Argonian one | **Has to be chosen** |
| The burn-plant, Xal-Vakka | Not in the design's list. There's an `aloe01` with no size | **Has to be looked at** |

### Everything else that moves, glows or fights

| What | Verdict | Why |
|---|---|---|
| The table, asked four times a second | **Yes after a trial** | Trial 2. A run covers 1.3 metres between two questions, so the edge is a metre or so soft |
| Hard shadows from bright pieces | **Yes after a trial** | The bars run slantwise, and squares of a metre make a staircase of them. Lay long wedges along each ray, not squares. The three galleries come to 644 pieces on their squares, and at most 64 belong to one place of the sun |
| The sheet of dust | **Yes after a trial** | Trial 4 |
| Being held for a second while you haul | **Yes after a trial** | **It isn't in the design's table.** The held pull chain doesn't hold anybody. The player's controls have to go off and on again, and a save in that second has to give them back. Add it to trial 1 |
| A slab that waits for whoever is under it | **Yes after a trial** | Known parts |
| The lift, the cage, the pin | **Yes** | A loading door, and a key |
| The staff's mark that stops the healing | **Yes** | One condition. The other reader's fault about shooting from the ring changes what it stops, and either way is as easy to build |
| No blow takes the Sunfed past its third | **Yes after a trial** | A script hears of a blow after it has landed. Hold its health up from below and don't try to catch the blow |
| Two lizards in the lane, the Sunfed alone | **Yes** | Never more than two at once |
| Three galleries and the sand in one view | **Nobody has measured it** | With trial 4, as the design says |

### The bill, counted again

| | The design | I count | What's missing from the design's count |
|---|---|---|---|
| New models | 10 | **20** | A second slab: two metres wide in the galleries, five by four in the arches, and one can't be stretched into the other. The frame of walking figures. The low gallery's eye, in a round hole with no hood. The altar's slab. A broken eggshell. Two dead wardens, one seated with a shield across their knees and one with an arm over their face, because a new surface doesn't pose a body. The pin on its ring. The bent slab, because a flat leaf doesn't bend. One flat mark for the grey shape, the nail marks and the scored floors |
| New surfaces | 5 | **9** | The grey shape moves to the models. Add the painted wall and its bleached half, the six black staves, the burnt round shield, the mirror shield with its bitten grip, and the dish with the lizard and the tooth marks |
| Models that move by themselves | 1 | **2** | The second slab |
| Things moved by a script | 1 | 1 | |
| Scripts | 5 | **7** | The shield on its eye. The small stone, with its rack, cups and slab |
| Spells and effects | 6 | **9** | The hard and the soft hide are two. The hold, after the slow. The Sunfed's proof against paralysis and calm |
| Creatures | two copies | two copies | |
| Plugins | none | none | |
| Work on our own tools | one | one | The lever in its own room (`tools/questform/rules.py`, 1084) |

By room, the ten extra models are: the altar's slab in 1; the frame and one warden in 2; the eggshell and the other warden in 4; the round eye in 6; the flat mark in 7; and the arch's slab, the bent slab and the pin in 9. A still lizard for the lane would be one more, and so would points for the standing stones.

**How to bring it down.** Six can go without hurting a puzzle: lay both wardens down as ordinary bodies and drop the poses, cover the broken slab with held rubble, leave the eggs whole and empty, carve the walking figures into the slab's own surface, and use the held bronze mural (`mural01`, 3 by 1.7 metres) with a new surface for the relief. That's 14 models and about 11 surfaces.

**What another dungeon could use:** as the design lists, and both slabs.

### To be tried first

The design's seven trials are the right ones in the right order. Add to 1: the second that the player is held. Add to 4: long wedges and not squares, and whether you can see the beast from the lattice. Add to 5: cooling by the head. Do 7 with the chain in its new place.

## Loop 1, round 3: what was done about it (2026-12-30)

The idea, the garden and its wrong plan, the low gallery, the lane and the closet are as they were. `spire.py` was run again after every change to the building, and `puzzle.js` now plays this version at full size.

### The design review

1. **Shooting from the ring in the last part.** *Cured in two ways.* The beast now answers. It gets up, comes to the broken arch by the shortest way, growls, and makes its long leap in at whoever shot it. That lands four to six seconds after the first shot. `spire.py ring` tries it from every dark square that can see the beast, in all nine places of the sun, and it lands on every one. It's back in the light within three seconds, so the cold doesn't slow it. And in that part the staff's mark no longer keeps a wound open, so nothing done from further off than nine metres lasts. The staff still helps in the first two parts. I tried the first of the reader's ideas, a place to lie where the stones hide it from both arches, and there isn't one.
2. **The reason for the chains.** *Cured.* A chain can pull and can't push, so there are four. Upstairs whoever hauled filled their own racks. In the low gallery the edge of the floor turns that round, and it took two people, on opposite sides of the hollow.
3. **The surprises table.** *Cured.* The eleven stars are at the north chain. The hood is in the way of whoever is hauling, so the row says where to stand: three steps west, past its end. Section 6 has the beast running to lie under the sun, wherever that is.
4. **The heap.** *Cured.* It wakes for anybody within three metres of its head. Somebody who comes from the west and stays at the eyes is more than four metres from it.
5. **The sap.** *Cured.* Rain, an open basin, a pipe with its heights, and a drain that drips into the ring.
6. **What the mistake costs.** *Cured.* The right figures, 150 at a run and 110 at a sprint, and that the leaves or a potion are needed at a run. That's meant.

The worked examples' table has the two pans and one skin in it now, as the garden's nearest relation.

**Hints before the puzzles.** What the player sees is in `views.md`, and the answers, the wrong tries and the one thing to realise in each room are in `answers.md`. The top of `design.md` sends a reader to the first before it gives anything away.

### The build check

1. **The foot under the lattice.** *Gone,* but for a kerb of 1.2 metres along the sunken bed. Everything was worked out again. The light at a head is the same square for square, and now it lies on the floor as well. Every puzzle has the answer, the metres and the random play that it had. Without the foot, a stone in another storey can throw some light up or down into a walk, so there are tables for that too, and each eye has a sill that keeps it out. The longest run it forces on anybody is one metre. After each pull there's a dark spot at the lattice within ten metres, and the beast waits four seconds before it gets up.
2. **The trap.** *Both chains moved,* to just round their corners. The beast cuts the corner in `spire.py trap` now. On time it gets no nearer than 8.6 metres. Half a second late it's 7.2, and the lunge falls short. A second late it's 5.3, and the lunge has you.
3. **The last lever.** *Moved* to the shade behind stone A. Nobody has to leave the shade to pull it. The table of seconds is new.
4. **Cooling by the head.** *Done,* and the text says to go to the far side of the first bar of shade.

**The smaller ones.** The lizard's middle is at 13,33. The leaf is heaped over a mound. The planters don't face each other where a lizard passes. The levers are King of the Murkmire's own. The anchor chain is at three times its size. The pedestal is sunk. The warden's shield has a held piece to start from. The second of hauling holds the player and gives them back. The Sunfed's health is held up from below at each third. The bright pieces are long wedges. The standing stones are the free-standing column with a point on it, three metres square on the plan, and the fight and the shade were worked out again with them.

**The bill.** All six cuts are taken, the corner column and the eggs are replaced, and it's **14 new models and 11 new surfaces**, counted room by room in section 12. The eggs are six clay bowls, one for each lizard.

**One-way links.** Each one in `plan.json` says why. The checker finds no fault and has nothing to say about them.

### The game on paper

`puzzle.js` was rewritten where it still played the old version: the chains, the sunken bed with its two black eyes, the rack of eleven stones, the sheet of dust, the light from other storeys, the ring, the leap through the arch, the last lever and the way out behind the altar. It tells the player what can be seen and heard, and never what it means. Three things differ from the design because it's on paper. The light changes all at once when the stone stops, and not halfway. Whoever has the staff uses their own shots for it. And "Win the fight" passes over all of what's left of the boss.

| Check | Result |
|---|---|
| `check` | No fault |
| `run`, health-first, stamina-first and mage | Won, 440 seconds each. The script does the first trap in the ring by play and passes over the rest of the fight |
| `monkey`, 20 plays | No crash |
| `test_paper_play.py` | 7 passed |
| The leap from the ring, and the last lever behind stone A | Each played by hand from a state set up for it, and each did what section 6 says |
| Plan checker | No fault, 21,078 states |

Nothing has been tried in the game. What needs it is in section 12, under "To be tried first".

## Loop 1, round 4: the last changes, for both readers (2026-12-30)

**It passes.** No rule is broken, I found no serious fault, no mark is under 8, and it can be built, with the trials that section 12 already lists. Six small faults are left, for the designer to mend on the way into loop 2. The first is one missing figure, and the last part of the fight depends on it.

I hadn't seen this dungeon before. I read the design and `answers.md` whole, and most of `views.md`, then ran `spire.py`, its trap and its ring, and the plan checker, all on a copy. The checker finds no fault in 21,078 states, and `spire.py plan` writes the same `plan.json`. I wrote small programs of my own on the same squares for the leap, the lever and the garden's wrong plan. Nothing has been tried in the game.

### Have the named faults gone?

| The fault | Now | What shows it |
|---|---|---|
| **The rule: the last part had no answer to somebody shooting from the dark ring** | **Gone** | The Sunfed gets up, comes and lands on them. `spire.py ring` tries only the squares that see its middle. I tried every dark square that sees any part of its nine metres, with the sun hanging in each of its nine places and lying in each of them. It reaches every one, in 4 to 9 seconds. The staff no longer keeps a wound open in this part (sections 6 and 12) |
| Why the chains pull, in the low gallery | **Gone** | Two people on opposite sides, each filling the other's racks. It agrees with the rack, which is in the south and lights with the sun in the north |
| The surprises table put the player at the wrong chain | **Gone** | It's the north chain, three steps west, past the hood |
| The heap's rule that nobody could find | **Gone** | It wakes for anybody within three metres. The way in from the west to the figures' eye comes no nearer to its head than 4.2 metres |
| The sap had no source and no end | **Gone,** but for one height (small fault 5) | Rain, an open basin, a pipe that goes down all the way, and a drain |
| What the garden's mistake costs | **Gone** | My own run of it: 161 metres to the slab that stops you, and 410 in all. That's 274 health running and 204 sprinting, so 149 and 111 more than the right plan |
| Build: the foot under the lattice | **Gone** | See "the light" below |
| Build: the trap, half a second late | **Gone** | 8.6 metres on time and 7.2 half a second late, and the lunge covers 6. A second late it's 5.3, and it has you |
| Build: the last lever killed whoever pulled it | **Gone** | The lever's square (26,23) is dark with the sun anywhere in the north or the middle, before the stone falls and after. The second part always leaves the sun in the north |
| Build: a lizard cools by its head | **Gone** | Sections 2 and 12, and the text sends you to the far side of the bar of shade |

### Have the changes broken anything?

- **The light on every floor.** No. In the high gallery every square that's lit at a head is lit at the floor, at one metre and at a chest as well. In the garden 9 to 14 squares, behind the bed's kerb, are dark at the floor and lit from a metre up. A head in the bed clears the light by 41 centimetres. From another storey, nobody has to cross more than one lit square.
- **The garden's best wrong plan.** It's the same plan, and it still fails at the south-east slab, with the way out three metres behind it. The answer is still seven acts, in 65 states, with nobody stuck. Playing at random gets out 7 times in 100 within 20 acts.
- **The trap's timing.** It holds. The program leaves out the long leap, so I tried that too: at every moment of the chase, let it stop, growl for 1.2 seconds and leap 12 metres. On time, half a second late, half a second lost in turning, or both, it never lands on you. Everything still rests on a speed of 5 metres a second, and section 12 says so.
- **The new leap: can its body do it?** The body has two leaps in its list, and both are switched off. So it's *yes after a trial*, as section 12 says. Nobody has measured that it can cover 12 metres. It isn't needed, though. If the leap falls short, the beast can run in and bite, and that's an ordinary answer to somebody far off.
- **Is the leap fair?** Yes. It growls for 1.2 seconds first, it lands where you were standing, and the ring is five metres wide, with room to step along it. It takes 88, and all three players live through one.
- **The last lever.** It works, and it's a better moment than before: your back is to the stone, you can't see the beast, and you have to listen for it.

### Small faults left

1. **The design never says how fast the Sunfed heals.** It matters now. Its last part has 290 health and it takes four to six seconds to arrive, or up to nine from the far squares. A first arrow from hiding (133) and three more (67 each) make 334. Three spells from both hands make 396. If the healing were slow, somebody quick could kill it before it landed. The paper game heals it by about 43 health a second, which is enough. *Cure:* write that figure into section 6 and the healing row of section 12, and say that it goes on healing while it runs across the light.
2. **"With the sun in the middle nobody in the dark can see it at all" isn't so,** and neither is "nobody in the ring can see it from the dark" in the first part. `ring` looks only for its middle. Depending on how it lies, 18 to 43 dark squares see its head, tail or side, from 15 metres. With the sun in the north or south it's 65 to 87 and not "about twenty". It reaches them all, so nothing breaks. *Cure:* change the sentences, and let `ring` test the whole body.
3. **From the far squares it's in the dark for longer than three seconds.** It has to run some way along the ring before it leaps, and coming back can take nearly five with the sun in the north. With the stone on the sand it can take eight, and it's slow after six. That's a fair reward for somebody who draws it deep. *Cure:* say so, and don't promise three seconds everywhere.
4. **The leap's plainer version is weaker than it need be.** In it the beast stands in the arch and does nothing to the shooter. *Cure:* let it run in, bite and run out. The trial should also look at the height of the arch, which is 4 metres, and not only its width.
5. **The basin's rim is given as 35 metres,** which is the level of the sea. Section 1 has it above the sea, and section 7 has it over your head. *Cure:* give it the right height.
6. **"Line 304" in section 12** still points at the wrong file. The body's attacks are in `skyrim-measured-beasts.jsonl`. The last build check said so too.

### Marks

| | Mark | What shows it | What would make it a 10 |
|---|---|---|---|
| **The idea** | 9 | "Its chains only ever pull it towards you", and now the reason holds in all three galleries | A player seeing the wardens' day in one look, without the carvings |
| **Pull** | 8 | The first haul shuts the slab behind you, and something far below gets up. The slit of light in the west walk | Something across the garden that you want |
| **The areas** | 8 | The green bed, the ceiling lit from below, the spur, the lane. The two upper galleries are still the same square ring | One side of the high gallery with another shape |
| **The challenge** | 8 | The garden's slab with the way out behind it, and the lane's door that your own light shuts. The high gallery hardly asks for thought | A second sensible plan in the garden that also fails |
| **Enemies and bosses** | 8 | Shutting it in by a door that you then lose, and a third part where the dark isn't safe any more. The healing's speed is missing | Fault 1 put right, and a small lizard with a different way of fighting |
| **Traps and surprises** | 8 | The closet's careful side, the heap that lay under the warden's hand, and the leap into the ring | A surprise on the second round of the garden, before the bed |
| **Making sense** | 8 | The beads, the bronze lines, and a heap that now obeys a plain rule. A few sentences claim more than the squares show | Faults 2, 3 and 5 |
| **Pace and length** | 8 | Quiet cells between loud galleries, and four minutes of boss. A wrong plan in the garden is another round of ground you know | Something changed on that second round |
| **The story and the people** | 9 | The six burnt facing one way, the marks under the slab, six bowls and one of their marks on the collar | |
| **The reward and the end** | 8 | The staff helps in two parts and doesn't end the third. Then up through the altar, with your shield still hanging below | A use for the mirror shield before you leave |
| **Being remembered** | 9 | Running home without your only shade, and leading something about for an hour before you meet it | |

### Can it be built?

**Yes, with the trials.** The changes add no new model, script or plugin beyond the bill. I added the bill up by room, and it comes to 14 models and 11 surfaces, as it says. The leap uses the same parts as the beast's run back to the light. Trial 6 comes before the ring is built, because the speed, the leap and the trap all rest on it.

### What was done about them (2026-12-30)

1. **Healing:** 58 health a second, so a whole third closes in five seconds. That's quicker than the paper game's old 43, because an archer or a mage who kept shooting could have got near the end of the third at 43. Section 6 checks it against each player's best blow, and it says that the healing goes on while it runs across the light. `puzzle.js` has the same figure.
2. **Who sees it from the dark:** the sentences are put right, and `spire.py ring` now tests its whole length, lying in four directions, with the stone hanging and on the sand. It reaches every square, in 4 to 9 seconds.
3. **How long it's in the dark:** three seconds near the arch, up to seven further round, and nearly ten with the stone on the sand. Section 6 says so.
4. **The plainer version of the leap:** it runs in, bites, and runs out. The trial looks at the height of the arch too.
5. **The basin's rim:** 36 metres, a metre above the sea.
6. **"Line 304":** it now names the row in the right file.

## Loop 2, round 1: a player (2026-12-30, Archer)

I didn't reach the end. I got as far as the middle gallery, the second of three. It took about 160 turns (counted by hand, so roughly). I died once, used no hints and didn't use the fight control. The background server hit its 30 minute limit at about turn 90. Only my first save survived, so I replayed the upper part (about 30 turns of the 160).

### Puzzles

| Puzzle | First plan, written before trying | How far it got and how it failed | Turns |
|---|---|---|---|
| The way in | Don't trust the carved doorway. Jam the open slab with boulders and take the narrow stair. | A barred door at the foot (turn 8). The doorway was safe after all. | about 10 |
| The high gallery: the stone on its chains | Haul the north chain from behind the hood, open a slab, go through the shade and find a way down. | A slab opened, but the east walk ended at a shut one. I then lit an eye with my blade as a mirror: the glass glittered, nothing moved, and doing it close up killed me. Solved by hauling north twice, then from the south hood,, with no shield or mirror needed. | about 65 |
| The middle gallery: the two black eyes | Hang the dead man's bronze shield on the hook over the eye with the walking figures, then go down. | The shield fitted and something ground open beyond the east slab, which stayed shut. The second black eye kept glittering. Wet leaf burnt off it, a clay bowl slid off the sill, the stone was lit on it from west, middle and east, and the lever had nothing left. Unsolved. | about 40 |

What I believe where I stopped: both black eyes must be dark at once to open the way down, and the shield covers only one. Something else must shade the other: the stone further off in some direction, a thing on the sill that fits a slope, or the pier with the two worn hollows.

### Marks

| Line | Mark | The turn that shows it | What would make it a 10 |
|---|---|---|---|
| The idea | 9 | 22: the whole gallery lights when the stone climbs out of the hollow | The player told once, by a picture, that eyes work slabs |
| Pull | 8 | 15: the long pale thing under the stone | Seeing from above where I'm trying to get to |
| The areas | 7 | 85: the low garden after the high walks | The four high walks are hard to tell apart; give each one landmark |
| The challenge | 8 | 104 and 128: the wooden shield burns, the bronze one fits the hook | Fewer long laps to see what a haul did |
| Enemies and bosses | 5 | 30 and 135: two lizards, both beaten by shooting and rolling | A second lizard that can only be beaten with the light or the leaf |
| Traps and surprises | 6 | 16: the slab shut behind me; 135: a lizard stands up out of the leaf | A sign by the first eye that I could have read afterwards; I never knew what shut that slab for sure |
| Making sense | 7 | 118: the bead square changes with each haul | A way to tell which bead is which eye, and why a haul sometimes takes effect only later |
| Pace and length | 5 | 30 to 80 and 140 to 160: sprint, stop in shade, sprint again | Shortcuts that open behind you, and bands of light that ask for a choice and not only a sprint |
| The story and the people | 7 | 10: the haulers on the bronze panels | One thing that says who the lizards' keepers were |
| The reward and the end | not marked | not reached | |
| Being remembered | 8 | 128: hanging the shield over the eye | A 9 once the second eye has an answer I could have worked out |

### The dungeon's faults, worst first

1. The second black eye (turns 130 to 160). After the shield, nothing I could see suggested what else would shade it, and every sensible try failed.
2. Crossing light is a chore once understood (turns 30 to 80, 140 to 160). The harm is small, so there's no decision, only another sentence about red skin.
3. Working out which haul lights which eye is slow (turns 55 to 80). The beads are a lovely idea but hard to read in words, and I got the route partly by luck when the stone swung while I was elsewhere.
4. A mirrored patch makes the glass glitter and never moves a slab, with no sign why (turns 45 to 50).
5. The two lizards ask for the same answer.

### The playing tool's faults

1. After the server restarted, only the first save of the game was there, though I had saved often.
2. It described two slates by a yellow eye (turn 30), then said twice it had no record of any (turns 41 and 42). I had been counting on them for shade.
3. A move to somewhere stops at the first bar of light unless the words say not to stop, so many turns were spent repeating an order.
4. "From the shade" at turn 50 was ignored: it walked me into full light and I burnt to death.
5. It said I took a stoppered bottle, and the bottle never showed in What I have. The potion count still read three after I had drunk one (turns 55 and 83).
6. It said it didn't know what I meant by the pale root it had just described (turn 137), and twice added a line asking me to search or move again after it had answered.
7. Left and right, and which slab is open, sometimes contradict each other between one sentence and the next.
8. On the map, labels pile on top of each other (six "Black shape on the floor"), and the scale bar lies across walls.

### What to keep

- One stone that is the light, the danger and the key at once.
- The wooden shield crumbling to ash, then the bronze one on a dead chest with a grip made for the hook. This was the best moment.
- The failed tries getting real answers: mud baking off the glass, the bowl sliding off a sloped sill.
- The square of beads in each hood.
- The huge pale thing that gets up and follows the light.
- The haulers' panels, which taught shade and chains without a word.
