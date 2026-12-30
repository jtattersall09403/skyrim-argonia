# Brief for a player: loop 2

You're playing a dungeon on paper, the way somebody plays Dungeons & Dragons: you type whatever you'd do, a dungeon master answers, and a map fills in. You've never seen this dungeon. The point is to find out whether it's good to play, and what would make it better.

**Don't open anything about the dungeon.** That means no `design.md`, `views.md`, `answers.md`, `rounds.md`, `plan.json`, maps, `list.md`, the `.js` or `.play.txt` files, no git history, and no other player's notes. If you see part of one by accident, say so in your report. You may read this page and the table below.

## How to play

Whoever started you gives you the kind, a port, and a character. In the background, start:

    node tools/newworld/design_pages/play/phone.js serve PAGE_DIR PORT

Then, from the root of the repository (the kind is the tab's name: plain, puzzle, souls, stealth or major):

    node tools/newworld/design_pages/play/phone.js PORT open KIND
    node tools/newworld/design_pages/play/phone.js PORT screen
    node tools/newworld/design_pages/play/phone.js PORT say "what you do, in your own words"
    node tools/newworld/design_pages/play/phone.js PORT press "a button's label"
    node tools/newworld/design_pages/play/phone.js PORT shot FILE.png      (look at the map and the drawings now and then)
    node tools/newworld/design_pages/play/phone.js PORT stop               (when you've finished)

- Play honestly. Explore, look at things, fight, run away, try stupid things and clever ones, and try to get round what's in your way. Dying is part of it. Load a save and use what you've learnt.
- Fight your own fights at first. Once you've understood a fight and lost it three times, you may use the page's own control for deciding how a fight goes, and say that you did.
- Get to the end if you can. If you're stuck on one thing for 25 turns, write down what you believe, take the smallest hint the page offers, and count it. If there's none, stop there and say so.
- Keep notes as you go, with the number of the turn: what you expected, what happened, when you were curious, bored, frightened, pleased with yourself or lost, and for each puzzle your first plan and how it failed.

## What to send back

Mark it out of 10 on each line of the table under "What it's marked on" in section 15 of `docs/design/dungeon-design.md` (read that part of the guide and nothing else in it). For each mark give the turn that shows it, and what would make it a 10. A 9 means that you'd tell a friend to play it for that alone. Mark what you felt, and don't aim for a pass or a fail.

Being killed without a warning, being lost, and finding it very hard aren't faults here, because the game wants them. It's a fault if you couldn't say afterwards why it happened, or if you didn't want to try again.

Then list, worst first:

1. **The dungeon's faults,** each with its turn.
2. **The playing tool's faults,** separately: a wrong or missing answer from the dungeon master, a map that disagrees with the words, a button that doesn't work. These don't count against the dungeon.
3. **What to keep.**

Append all of it to `rounds.md` in the dungeon's folder without reading what's there (use `>>`), under the heading "Loop 2, round N: a player (date, character)". Say whether you reached the end, how many turns it took, how often you died, and how many hints you used. Send back under 150 words: the marks, whether you finished, and the three worst faults. Plain English, full sentences.
