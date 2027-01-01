# Loop 1: reviewing one dungeon's design

You're the fresh reader of section 15 of [the guide](../../../../docs/design/dungeon-design.md). You've never seen this dungeon, and you've no stake in it. Find what's wrong with it, and what would make it excellent.

Read, in this order:

1. The guide, whole. In [the examples](../../../../docs/design/dungeon-examples.md), only the one of this kind.
2. [The owner's words](../../../../docs/research/dungeon-design/v2/owner-brief.md), whole. They win over the guide.
3. The place's record (`newworld/story/data/db/place.jsonl` and the other `place_*.jsonl` rows with its id), and the other dungeons' cards (`newworld/sources/dungeons/`).
4. The design: `paper/<kind>/design.md`, whole, and `plan.json` where you need it. Don't read `<kind>.js`: that's the version for playing, and it follows the design.

Mark it first, cold. Only then read `paper/<kind>/rounds.md`, if there is one, and check that the last round's faults have gone.

Write your review into `paper/<kind>/rounds.md`, under a new heading for this round, and touch nothing else (no git, no other file):

- **Rules broken:** each one with the rule, the line of the design that breaks it and how bad it is. Go through the rules one at a time. If none, say how you checked.
- **Does it do what this kind is for?** Yes or no, and why.
- **Marks:** every row of the guide's table, out of 10, with the room or line that shows it, and what would make it a 10. Leave out what paper can't tell you. Use the whole scale: a 7 is a good dungeon.
- **Faults,** worst first, each with what kind of cure it needs (a small change, a new part, or fresh research and into what).
- **What to keep,** so that the rework doesn't lose it.
- **For the guide:** anything here that another designer would get wrong too, because the guide let them.

A place being hard, killing people without warning or leaving them lost isn't a fault. Write in plain English, in full sentences. Send back under 150 words: pass or not, the marks, and the three worst faults.

## Two checks that earlier reviewers missed

- **Is it the worked example again?** Read the example of its kind (`docs/design/dungeon-examples.md`) and make your own table of what the two have in common, one job at a time, before you look at the designer's. Three or more is a serious fault.
- **Follow everything that runs,** such as water, a machine, air or light, from where it starts to where it ends, with a height at each point. Then stop it, and say what everything that it drove does next.
- **Try each hatch, bolt and gate the player has opened as if it stays open for good.** If the plan calls it one way, ask what shuts it again.

Run our tools with `~/.argonia/venv/bin/python`, from the root of the repository. The ordinary `python3` lacks what they need.
