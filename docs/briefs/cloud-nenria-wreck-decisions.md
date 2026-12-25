# Nenria and the wreck, everything that is not building: rules and decisions

## The rules that bind this work

1. "Quests and people and dialogue and services and stocking and navmesh etc etc as usual just need to be delivered to my specifications with no known gaps or issues." (owner, #131, 2026-12-25). A gap that text or data can close is closed. Any other is written down with the command that closes it.
2. "Your responsibility is to deliver up to the end of main quest 7 (the one that goes to the pale harvest), not the whole game!" (owner, chat, 2026-12-25).
3. "can we safely just change the record whilst delivering the quest's core needs? If so we should always do that as it's much cheaper than changing what's built" (owner, 2026-12-05). Prose gives way first, everywhere it is said (docs/design/consistency.md).
4. "I don't want the other later main quest locations reauthored or changed." (owner, chat, 2026-12-24). The wreck's record is not rewritten here.
5. "Nothing invented from nothing" (owner, 2026-11-09): no person, tie or quest is added.
6. Nothing is levelled against the player. A chest stays inside its tier's budget, and every reward is useful (owner's rulings, section Stock and goods).
7. A place is changed narrowly, and every other row stays as it is (owner, 2026-11-10).
8. No claim about the game that was not measured. A figure cites what was measured and when (owner, 2026-12-12).
9. Only the brief's files are changed. No build, placing run or world step is run here.
10. Text a person reads is plain and literal: no personification, and no figurative "keep" or "hold".

## Decisions

1. **The dead looter (a8) is built.** The hall has a skull and ribs with a satchel and a lantern beside them (`nenria.IN_skull`, `IN_ribs`, `IN_satchel`, `IN_lantern`), so no body has to be placed. A reader given no reasons judged "One dead looter lies in a pale hall." true of the placed rows. The sentence stands and the promise now points at the bones.
2. **No quest stands at Nenria.** Main quest 4 passes it twice as a landmark. No other quest record speaks of it.
3. **Nenria's summary** said that daylight falls through the hollow column to the stone in the undercroft. The undercroft is a separate room behind a door, so no light passes. The two sentences now say what is built. `made.interiors`, which the record's check asks for, is filled in.
4. **Nenria's people figure is "none"**: nobody lives there. Its foes are judged by the built checks, under walking mesh and built checks.
5. **The wreck's fifth give, the white saltrice, had no delivery.** It is built (48 plants, 22 of them in rows), so it has its row. The other four rows quoted old words of the record and now say what delivers each give.
6. **Nenria's stock is unchanged.** design.md lists a jewelled necklace in the reliquary. The goods there are worth 1,335 of the 1,600 its tier allows, and the cheapest jewelled necklace of that tier is 380, so the design's words give way.
7. **Two records figures go to 95, the wreck's down from 100**, because the reader found sentences that are false and that these files cannot cure. Each is in the place's STATE.md with its cure.
8. **The generated tables are not committed.** `newworld/story/data/db/` and `story/design/world/` are made from these sources by `python3 -m tools.newworld.refresh`, which needs the world's build. The lane check remakes them.
