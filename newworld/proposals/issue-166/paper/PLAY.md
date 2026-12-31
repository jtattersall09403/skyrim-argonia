# Brief for a tester: loop 2

You're testing a dungeon on paper: you type whatever you'd do, a dungeon master answers, and a map fills in. It stands in for a real video game, which is Skyrim with Dark Souls style combat mods. You've never seen this dungeon. **The point is to find out whether it works.** It isn't to say whether you like it. Don't give marks, don't say what was fun, dull, frightening or beautiful, and don't suggest better ideas. The owner judges all of that.

**Don't open anything about the dungeon.** That means no `design.md`, `map.js`, `views.md`, `answers.md`, `rounds.md`, `plan.json`, maps, `list.md`, the `.js` or `.play.txt` files, no git history, and no other player's notes. Don't press "Look round the whole map". If you see part of one by accident, say so in your report. You may read this page, `owner-plays.md`, and the parts "Only what our game can do", "The player can come at any time, with anything" and "Loop 2" of `docs/design/dungeon-design.md`.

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
- Do only what somebody could do with a controller in Skyrim with Dark Souls style combat: move, jump, creep, climb, roll, block, parry, bash, strike, shoot, cast, drink, and use, take or read the thing in front of you.
- Say what you do in the way the owner does. Read `owner-plays.md` beside this page first, if it's there. It has examples of what they typed, most of all in fights. Copy how much they say and what they pay attention to, and not what they decided.
- Fight your own fights at first. Once you've understood a fight and lost it three times, you may use the page's own control for deciding how a fight goes, and say that you did.
- Get to the end if you can. If you're stuck on one thing for 25 turns, write down what you believe, take the smallest hint the page offers, and count it. If there's none, stop there and say so.
- **At every new area, puzzle and boss, stop and write down four answers,** with the number of the turn: what's going on here, what are you trying to do next, what could you do about it, and is there anything you don't understand?
- For each puzzle, write your first plan and what happened to it. For each death, what killed you.

## What to send back

Go through "What's checked" under Loop 2 in section 15 of the guide. For each line say yes or no, or that you couldn't tell, with the turn that shows it. Being killed without a warning, being lost and finding it very hard are what the game wants, and none of them is a fault.

Then list, worst first:

1. **What didn't work,** each with its turn: a way that was blocked, a puzzle that opened when it shouldn't have or didn't when it should, something told that was false, something you were expected to know or own, something that couldn't happen in Skyrim.
2. **The playing tool's faults,** separately: a wrong or missing answer from the dungeon master, a map that disagrees with the words, a button that doesn't work.

Append all of it, with your four answers for each area, to `rounds.md` in the dungeon's folder without reading what's there (use `>>`), under the heading "Loop 2, round N: a tester (date, character)". Say whether you reached the end, how many turns it took, and how many hints you used. Send back under 150 words: the checks that failed, and whether you finished. Plain English, full sentences.
