---
name: dungeon-walkthrough
description: A fresh reader's walk through one dungeon design's page and map, place by place as the owner looks round it, opening pictures at several distances, to list what doesn't make sense and which rules or stated aims are broken, never taste. Use in the dungeon guide's review loop once the design has its one page and map, and again after every round of changes; not for marking how good a design is, and not for a built place in the game.
---

# Walking through a dungeon's map

Before this: the designer has written the design, its one page and its map by the guide
([dungeon-design](../../../docs/design/dungeon-design.md), sections 14 and 15). After this: the designer answers every
fault, and a new reader walks it again. How good the design is and whether it can be built are other readers' work, in
section 15 of the guide. When a quest goes into the dungeon, this walk is one reading of the joint round, on the same version as
the quest's readers ([quest-system](../quest-system/SKILL.md), "A quest that goes into a dungeon"). What the quest's player has understood is the paper
player's to test ([quest-playtest](../quest-playtest/SKILL.md)).

The reader is an agent that hasn't seen this dungeon. The brief gives it the page, and doesn't say what the designer was
thinking or what earlier readers found.

**The guide is the one list of requirements.** This skill holds no rules and no aims, only how to test a design against
them. If a rule seems to be missing, the fault is the guide's: report it, and never write it here.

## 1. Make the checklist

Read sections 1 and 4 of the guide, the section for this kind of dungeon, and sections 8 to 11. Take every rule and aim in them as
one line of a list for this walk, with its section number, and keep the list with the faults. Don't open the full design
yet.

Before the walk, say the dungeon's main idea in one sentence from the top of its page, and answer the guide's question about it (section 1, "The main
idea mustn't be stupid"). It's the only opinion you're asked for. If the answer is no, say so first in what you return.

## 2. Open the page and take the pictures

The page is built by `~/.argonia/venv/bin/python -m tools.newworld.design_pages.reauthoring <folder>/index.html`. Serve
that folder and open `index.html#play` with Playwright. The words, floors and map are in the tab for the dungeon's kind.

For every floor take one picture of the whole floor, one of each part at middle distance and one close up at each numbered
place. Take the model of all the floors from two sides. Where something moves, take it at several moments: the water high
and low, a door open and shut, guards at different points of their rounds. Open every picture and look at it.

## 3. Go from the first place to the last

At each numbered place, read the words, look at its pictures and answer all twelve. Know only what the page has said so far.

1. **How did I get here from the last number?** Trace the way with a finger on the map: the door, the stair, the floor it
   comes out on. Is the mark on the very spot and the right floor? Did I pass a later number on the way? If I can't trace
   it, look closely at both marks before anything else. Could I have done it from the last number's words alone, or did they only say what was there?
   Is the thing that moves drawn where it would be by now, and are the floors listed by height (section 14)? Then put the guide's four questions about a join to it (section 1,
   "From one area to the next"), with your body in mind: standing, swimming, climbing or falling at each end.
2. **Do I understand this?** A thing or word that hasn't been explained yet is a fault. Then read this place's words again as
   if they were the only ones on the page, and list every person's name in them. Do these words say who that is? Could this really be so, with water,
   light, weight and heat behaving as they do? If it looks impossible and no reason is given, it's a fault. Hold anything there is to read against the guide's row "Something to read".
3. **Does the picture show what the words say?** Count and measure. If the words say three pillars, a door in the north
   wall or a ledge above the lake, find them there and that big. Do the same with every piece of advice: if a doorway or a
   pillar stops a leap, that room has one, where the fight happens.
   **Then ask of every detail: would I see that in the game?** Stand three metres off in that room's light. If it's too small, or it's a smell
   or a feeling, the words have to say how the player gets it, by the table in section 1 of the guide, "Only count on what the player can really see".
   It's a fault if they don't, if a puzzle or a trap rests on it, or if the journal gives an answer away.
4. **What happens next?** Follow each thing the player can do to its end. Wherever they can be seen or heard, write down
   what those people do from that second until it's over. Work out every safe time from the length of the way and the
   guide's speeds. If something enormous
   lands, drags, pours or walks here, does the design say whether it's felt, and would that spoil a jump or an aim, or give the place away
   (section 1, "When the camera shakes")? That section is a guide, so a different choice with a reason isn't a fault. Then do the whole place again as somebody who can't be bothered with the way it's meant to be done, and
   hold what it costs them against section 1 of the guide, "Doing it the way you meant has to matter". Who hears it, and who sees it? Does the answer
   set off the thing it's meant to avoid? What if it's done from the other side, done twice, not done, or done when
   everybody is dead?
5. **Where does each branch go?** List every "if" in the words, and every edge, hole, shove, alarm and second door in the
   picture, whether the words mention it or not. Then stand on the spot and put the guide's three questions for finding branches,
   and its five about each one (section 1, "Branches, and the order of things"). On a walkway, a ledge or a balcony, open
   the map of the floor below as well, and find everybody on it. Go on from where it lands until it joins the way again, leaves or kills.
6. **Can the player press that, and can the game tell?** Take the verb of every sentence about the player to the table of
   actions in the guide's section 1, "Only what our game can do". Then underline every word that something depends on, and
   try to answer yes or no to it for three players who did different things on the way here. If two readers could answer
   differently, or nothing is named that would notice, it's a fault.
7. **Can I climb round it?** At every puzzle, trap, gap and locked way, go up, along and over each wall, pillar and statue in
   the picture, against section 10 of the guide, "When a wall would skip a puzzle".
8. **Who is this to me, and would they really do that?** Meet each person and creature as the player does, and put the
   questions of the rule "Everybody is there for the player" to them (section 1). Then turn round: how did they get in, what
   do they eat, can they get past their own traps and locks, can they reach and see what the words say, and why hasn't the
   thing next door eaten them? In a small puzzle dungeon or a major one,
   do two things more. Empty the building of everything that lives or walks and do this room's puzzle again: does it still work, with the same
   answer and the same clue? Then put each enemy back and move it two metres, and hold what changes against section 9 of the guide, "Enemies in a puzzle dungeon".
9. **Does it agree with every place before it?** The same person, key, door, noise, height, number and reason. Has
   everything it needs been met by now? Read it straight after the last place, as one piece of writing, against section 1
   of the guide, "Carrying on from the place before". Was anything here already in sight earlier, with nobody saying so?
10. **Could it be simpler?** Take one part away in your head at a time, and see what's lost.
11. **Which lines of the checklist does it touch?** Mark each one kept or broken, with the sentence or picture. At a puzzle,
    that includes every test in section 4, one by one.

12. **Is that what our world calls it?** Take every god, people, creature, object, tool, trade, food, drink, pastime, title and custom in these words to our lore files
    (section 1 of the guide, "Know what's true before you use it"). A thing that's called more than the lore allows is a fault.

If the puzzle can be walked through in 3D, walk it before reading its answer. Stand wherever a player would land, come in or
stop, and take a picture of what's in front of them.

**When you've reached the last number, tell the place's story back** from only what you could have seen, read or been told on the
way. Write each fact with the number where you learnt it. Then compare it with what the top of the page says happened here, and
put each fact that you couldn't have learnt against section 1 of the guide, "Finding out the story". Do it once more as somebody
who killed everybody they met and attacked first.

## 4. Go round again, trying to break it

Start at the front door once more. This time you want to get to the end in any order but the one that was meant. Take the table in
section 1 of the guide, "Trying to break the order", and carry everything in it. Nobody has told you which of the designer's ideas to leave alone.

1. **At each numbered place, and in every setting of the machine,** write down the furthest places that you can see, hear, fall to or swim to from here,
   on this floor and every other. Try to get to each of them with each thing in the table. Measure the gap, the height and the depth on the map.
2. **At each puzzle,** find the best way round it. Then try the last step first, the same step twice, two people's jobs in the wrong order, and walking away halfway.
3. **For each way that works,** go on from where it lands and play to the end from there. Answer the guide's four questions about it.
4. **Hold each against the guide.** It's a fault if the dungeon can't be finished any more, if a puzzle has been skipped, or if something that comes later no longer
   makes sense. It isn't a fault to get somewhere early and gain nothing, or to win a little by a clever trick that the design says it knows of.

Give the tries that failed as well, in a line each, with what stopped you. A list with nothing but failures is fine, as long as it shows that each thing in the table was tried.

## 5. The quest, and the full design

If a quest goes in, open its needs now (`python3 -m tools.playtest needs <record.yaml>`). For each one, go back to its number and say whether the words and the
picture there really give it, and whether somebody could go past without it in a way that `miss` doesn't say.

Then open the full design and look for anything in it that disagrees with the page. Count its rooms and puzzles against the guide's table for its band and
its place in the quest's line (section 1, "How long"). At the end every line of the checklist
is marked against the whole dungeon.

## 6. Write the faults

One row a fault: the number of the place, the sentence or picture that shows it, what's wrong in one or two plain
sentences, and the question or rule it breaks. Put the ones that break a rule or stop the player first. Don't suggest a
cure. "Dull", "too hard" and "I'd have done it differently" aren't faults here. What makes a
place easier for somebody too weak is one (section 1).

End with how many pictures of each floor were opened and at what distance, and the marked checklist. A list with no faults
for a whole dungeon is walked again by another fresh reader before it's believed.
