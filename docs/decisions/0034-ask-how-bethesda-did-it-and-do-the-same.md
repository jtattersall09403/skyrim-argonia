# 0034: Before any rule of ours: ask how Bethesda solved it in Skyrim, measure it, and do the same where Skyrim did it well

**Status:** decided 2026-11-01; amended 2026-12-12 and 2026-12-29 (owner rulings; a golden rule beside [0032](0032-every-world-call-is-grounded-in-the-lore.md)).

## Decision

1. **Every system we build is first asked three questions:** what are we trying to achieve; did Skyrim's builders
   face the same problem; how did they solve it. The answer is measured in the game's own data (Skyrim.esm and its
   sibling files, read by our own tools; the running game where data cannot show it), written down with the
   numbers, and then **we do the same thing**, in the same records, with our own content, wherever Skyrim did it well: how the
   world is laid, lit, populated, stored and run. Where Skyrim is known to be weak, its way is not the model (point 6).
2. **Our own invention is the last resort**, taken only after the measurement shows Bethesda never faced the
   problem, solved it badly, or solved it in a way the engine no longer allows, and the record says which.
3. **The measurement is reusable:** the script that measured it lives in the tree and its record in
   `docs/research/`, so the next system asks the same question the same way.
4. This applies to the world, combat, progression, quests, AI and sound alike. A brief names the vanilla
   measurement it stands on, or says that none exists yet and owes one.
5. **A fault in one place is first cured as our other places do it** (owner, chat, 2026-12-26: "don't do this, find how we have
   done it elsewhere, e.g Helstrom."). Where a place of ours, Helstrom first, already has the thing working, the cure copies it;
   Skyrim is measured only where none has.

6. **Skyrim is the model for how a thing is made to work, and not always for how good it should be.** Dungeons and puzzles are the
   named exception (owner, chat, 2026-12-29: "Skyrim's puzzles are famously rubbish, so don't base any of ours on those particularly
   closely. I'm thinking especially of the rotating pillar puzzles"; and of this rule, "change that rule to make it more nuanced, and
   cite dungeons as exceptions"). Their design is taken from Zelda, Dark Souls 1 and puzzle designers, by
   [dungeon-design](../design/dungeon-design.md); Skyrim is measured there for what the engine can do and what it costs. Another
   exception is made only by his word or with evidence that Skyrim's way is poor.
7. **What the engine does is where we start, and it can be added to** (owner, chat, 2026-12-29: "think about what we can do to extend it or
   edit it or add on to it ... lots of mods have added things into Skyrim that the original engine didn't do"). Before a mechanic is
   called impossible, three things are looked at in turn: what a mod already does and we could depend on, what records and our generic
   scripts could do, and what our own SKSE plugin could do. The answer says which, what it costs and what trial it needs. Nothing rests
   on an extension until it has been tried.

Amended 2026-12-12 (owner, chat: "standing rule, never make a claim about Skyrim without measuring, always
measure"; and "belief is not good enough. Measure."): no statement about what Skyrim, the engine, a mod or the play
machine's setup does or is goes to the owner, into a brief, a fix, a skill or a record unless it was measured for
this case: the game's own records read, the file on the machine read, a trial run in the game, or documentation
quoted with its source, and the measurement is taken before anything is said. There is no "not measured" answer, no
"I believe", no "by default", no "likely" (owner, 2026-12-12: "I said it MUST be measured, I didn't say just palm me
off with an excuse"): an agent that lacks the measurement goes and takes it and answers only then; where it truly
cannot be taken at that moment (the play machine in the owner's use, say), the agent says nothing on the point,
takes it at the first moment it can, and offers no belief in its place. A fix that rests on engine behaviour is not called fixed until that behaviour is
measured. (The lead's reading of his words.)

## Why

An early plan invented "sills" at every river step. The owner asked how Skyrim does it; measuring Skyrim.esm's 80
stepped river edges gave a better rule in an hour: a sloped bed through the edge under a rapids chain, no sill.
Everything we had invented for that problem was worse than what was already in the data we own. The fix is to make
the question a habit, not a rescue.

## Consequences

- CLAUDE.md carries the rule as one line.
