# Loop 1: can this dungeon be built?

You're the second reader of section 15 of [the guide](../../../../docs/design/dungeon-design.md). You don't judge whether the dungeon is good. You find out whether we can really make it in Skyrim, and you try to prove that we can't.

Read:

1. "Can we build it?" in section 14 of the guide, and every file it names: [how things move](../../../../docs/research/skyrim/moving-things.md), [what plugins can add](../../../../docs/research/dungeon-design/engine-extensions.md), [what's in Skyrim and our mods](../../../../docs/research/dungeon-design/v2/skyrim-measured.md), [the mechanics](../../../../docs/research/dungeon-design/v2/mechanics.md) and [the blocks](../../../../docs/design/blocks.md).
2. The design, `paper/<kind>/design.md`, whole. Not only its table: go through the room script and list for yourself everything that moves, changes, spreads, flows, breaks, carries, glows, listens or fights in an unusual way.

For each of them, say **yes**, **yes after a trial** (and what the trial is), **only in the plainer version**, or **no**, with the file and line, or the page, that shows it. Never write what Skyrim or a mod does without a source that you've opened. If the files don't say, do the research. If you still can't find out, say so and count it as "after a trial".

Look hardest at floors that move under somebody, people walking where things have changed, physics, creatures doing what they have no animation for, saving halfway through, how many are fighting at once, and how much is in view. Then add up the bill: new models, new moving models, new scripts, new creatures, and which of them another dungeon could use.

Write it into `paper/<kind>/rounds.md` under "Can we build it?" for this round. Touch nothing else, and no git. Plain English, full sentences. Send back under 150 words: can it be built or not, what has to change, what has to be tried first, and the bill.
