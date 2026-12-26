---
name: owner-checklist
description: The owner's own walk checklist - what goes on it (look, feel and taste that only he can judge, and every fault a check suggests that nobody has looked into), how each check is written, where the list is kept and when it is posted. Use when a place, a quest or the world leaves something for him to look at in the game, and when his walk is prepared.
---

# The owner's walk checklist

One list serves the world, its places and its quests: the newest `~/.argonia/state/owner-walk-checklist-<date>.md`. Each skill that finds something for him
to look at adds it here.

1. **What goes on it.** An agent tries every check it can first ([place-walk](../place-walk/SKILL.md)); what it cannot judge goes to the owner: the look
   and feel in the game (relief, water, ground, plants, air, the far view, the map), how it feels to play, sound balance, taste. What a file proves is
   never asked of him.
2. **Possible faults go on it too.** A fault that a check suggests and nobody has looked into (trees that may hover, a rock that may show its
   hollow side) is written with the thing, the check that suggests it, the teleport and where to stand, and what he would see if it is
   real. It is said as a possible fault, never as a known one, and it leaves the list when someone has looked or it is mended.
3. **How a check is written.** One check per bullet: the place named, how to get there, what to look for, how to reply, in the owner's
   writing rules ([owner-bar](../../../story/design/owner-bar.md), Writing). Each starts with a console teleport from
   `out/newworld/plugin/map/teleports.md` (`coc ANW<Place>` for every place, `coc ANWWalk<Water>` for each kind of water, `coc ArgoniaNWStart`), never a cell
   number.
4. **When it is posted.** The lead posts it on the owner's issue it belongs on (`tooling/owner_inbox.py --post check --on N`) only when the
   whole read-back has passed ([world-build](../world-build/SKILL.md), section 7) and the play machine holds this world file, its far view, the places
   and the mods.
