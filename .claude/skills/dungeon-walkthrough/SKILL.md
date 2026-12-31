---
name: dungeon-walkthrough
description: A fresh reader's walk through one dungeon design's page and map, place by place as the owner looks round it, opening pictures at several distances, to list what doesn't make sense and which rules or stated aims are broken, never taste. Use in the dungeon guide's review loop once the design has its one page and map, and again after every round of changes; not for marking how good a design is, and not for a built place in the game.
---

# Walking through a dungeon's map

Before this: the designer has written the design, its one page and its map by the guide
([dungeon-design](../../../docs/design/dungeon-design.md), sections 14 and 15). After this: the designer answers every
fault, and a new reader walks it again. How good the design is and whether it can be built are other readers' work, in
section 15 of the guide.

The reader is an agent that hasn't seen this dungeon. The brief gives it the page, and doesn't say what the designer was
thinking or what earlier readers found.

**The guide is the one list of requirements.** This skill holds no rules and no aims, only how to test a design against
them. If a rule seems to be missing, the fault is the guide's: report it, and never write it here.

## 1. Make the checklist

Read section 1 of the guide, the section for this kind of dungeon, and sections 8 to 10. Take every rule and aim in them as
one line of a list for this walk, with its section number, and keep the list with the faults. Don't open the full design
yet.

## 2. Open the page and take the pictures

The page is built by `~/.argonia/venv/bin/python -m tools.newworld.design_pages.reauthoring <folder>/index.html`. Serve
that folder and open `index.html#play` with Playwright. The words, floors and map are in the tab for the dungeon's kind.

For every floor take one picture of the whole floor, one of each part at middle distance and one close up at each numbered
place. Take the model of all the floors from two sides. Where something moves, take it at several moments: the water high
and low, a door open and shut, guards at different points of their rounds. Open every picture and look at it.

## 3. Go from the first place to the last

At each numbered place, read the words, look at its pictures and answer all eight. Know only what the page has said so far.

1. **Do I understand this?** A person, thing or word that hasn't been explained yet is a fault.
2. **Does the picture show what the words say?** Count and measure. If the words say three pillars, a door in the north
   wall or a ledge above the lake, find them there and that big. Do the same with every piece of advice: if a doorway or a
   pillar stops a leap, that room has one, where the fight happens.
3. **What happens next?** Follow each thing the player can do to its end. Who hears it, and who sees it? Does the answer
   set off the thing it's meant to avoid? What if it's done from the other side, done twice, not done, or done when
   everybody is dead?
4. **Can the player press that?** Take the verb of every sentence about the player to the table of actions in the guide's
   section 1, "Only what our game can do".
5. **Would they really do that?** For each person and creature: how did they get in, what do they eat, can they get past
   their own traps and locks, can they reach and see what the words say, and why hasn't the thing next door eaten them?
6. **Does it agree with every place before it?** The same person, key, door, noise, height, number and reason.
7. **Could it be simpler?** Take one part away in your head at a time, and see what's lost.
8. **Which lines of the checklist does it touch?** Mark each one kept or broken, with the sentence or picture.

Then open the full design and look for anything in it that disagrees with the page. At the end every line of the checklist
is marked against the whole dungeon.

## 4. Write the faults

One row a fault: the number of the place, the sentence or picture that shows it, what's wrong in one or two plain
sentences, and the question or rule it breaks. Put the ones that break a rule or stop the player first. Don't suggest a
cure. "Dull", "too hard" and "I'd have done it differently" aren't faults here.

End with how many pictures of each floor were opened and at what distance, and the marked checklist. A list with no faults
for a whole dungeon is walked again by another fresh reader before it's believed.
