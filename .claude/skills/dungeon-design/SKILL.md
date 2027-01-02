---
name: dungeon-design
description: The way in to designing or changing a dungeon of Argonia (a delve, ruin, cave, mine, tomb, wreck, fort cellar or lair, for a quest or not) - what to read, the steps in order with the file or skill that owns each, and what is left behind when it's finished. Use before having any idea for a dungeon, when one that exists is changed, or when a quest needs one. The rules are all in the dungeon guide and none are here.
---

# Designing a dungeon

**[The dungeon guide](../../../docs/design/dungeon-design.md) is the one list of what a dungeon has to be.** This skill only says
what is done in which order and where each step is described. If a rule seems to be missing, it's added to the guide, never here.

It's reached from [place-system](../place-system/SKILL.md) for a place, and from [quest-system](../quest-system/SKILL.md) for a quest
that goes into one. An order that hands a dungeon to another agent names this skill.

## Before any idea

1. Read the guide whole, then the place's record and its rulings.
2. Read what every other dungeon already does: `python3 tools/newworld/dungeon_cards.py read <place id>`.
3. Find out whether a quest goes in, from the place's record and the quests that name it. If one does, its needs have to be in its
   record first (`dungeons`, [paper-playtest](../../../docs/design/paper-playtest.md), "A dungeon in the quest"). If they aren't,
   they're agreed with whoever writes the quest before anything else.

## The steps

| # | Step | Where it's described |
|---|---|---|
| 1 | The kind of dungeon, its size from its danger band and its place in a quest's line, and the lore it will stand on | the guide, section 1 ("How long", "Know what's true before you use it") and section 2, then the section for the kind and its worked example |
| 1b | **A small puzzle dungeon or a major one:** five ideas or more, research into how games like ours do each, the ideas refined, and three fresh agents who each choose alone. The ideas, the research and what each of the three said are kept beside the design | the guide, section 1, "The main idea of a puzzle dungeon" |
| | **Any other kind:** two or three ideas, judged by one fresh agent | the guide, section 15, step 1 |
| | Nothing else is designed until an idea has passed. An agent that can't start others returns the ideas to whoever launched it | |
| 2 | The card, started when the idea is settled: `dungeon_cards.py start <place id> <kind>` | the guide, section 13 |
| 3 | The full design, with the plan and the room script. The puzzles come first and work with the building empty. Then the traps and the enemies, chosen for each room | the guide, section 14; section 9, "Enemies in a puzzle dungeon" |
| 3b | The designer's own try at breaking the order, with every way that works in the plan as a `break`. For a main quest dungeon, how it's sealed until the quest sends the player, with a try at getting in before that | the guide, section 1, "Trying to break the order" and "The player can come at any time, with anything" |
| 4 | The plan file, checked: `~/.argonia/venv/bin/python -m tools.newworld.dungeon_plan check <plan file>` | the guide, section 14, and the top of that file |
| 4b | "Can we build it?" answered by a fresh agent from the paper design, and mended there. No page, map or 3D room is made until it passes | the guide, section 15, step 2 |
| 5 | The page with its maps, and a 3D room for each puzzle that the guide asks one for | the guide, section 14; [FORMAT](../../../tools/newworld/design_pages/play/FORMAT.md) for the files |
| 6 | For a quest: each need marked on the numbered place that meets it, while the record is written by [quest-write](../quest-write/SKILL.md). `python3 -m tools.playtest needs <record>` finds no fault | [paper-playtest](../../../docs/design/paper-playtest.md), "A dungeon in the quest" |
| 7 | The review round, and again until it passes | the guide, section 15. The walk through the map is [dungeon-walkthrough](../dungeon-walkthrough/SKILL.md). For a quest the round is a joint one, with [quest-review](../quest-review/SKILL.md) and [quest-playtest](../quest-playtest/SKILL.md) |
| 8 | The page opened from the Atlas | the guide, section 15; [owner-pages](../owner-pages/SKILL.md) |
| 9 | The rooms built from it | [place-kit-rooms](../place-kit-rooms/SKILL.md), or [place-rooms](../place-rooms/SKILL.md) for a carried room |

**A change to a dungeon that exists** starts at the step whose file says the thing that's changing. Every later file that repeats it is
put right, and the round in step 7 is done again for what changed and what it touches.

## What's left behind

- the full design, with each round of review written at its end
- the page with its maps, and the 3D rooms
- the card, whole and naming the design and the page: `python3 tools/newworld/dungeon_cards.py check <place id>` finds no fault
- the plan file, with no fault
- the page opening from the dungeon's place in the Atlas
- for a quest, a record and a page that passed in the same round

## Tested on

[What your change is tested on](../../../docs/design/what-your-change-is-tested-on.md) has the tests for a page, a plan and a card.
