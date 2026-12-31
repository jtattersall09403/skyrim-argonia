# After the owner's first plays: what to change in each paper dungeon

You're changing one dungeon, the one your message names. It isn't a new design. The rooms, the puzzles, the route and the numbers stay. Four things change.

**Read first:** `docs/design/dungeon-design.md`, only the parts "Only what our game can do" and "The player can come at any time, with anything" in section 1; `tools/newworld/design_pages/play/FORMAT.md`; then `<kind>.js` whole. Search `design.md`; don't read it from end to end. Look up creatures' attacks in section 7 of `docs/research/dungeon-design/v2/skyrim-measured.md` with grep.

**The owner's words:**

> The play on paper dungeons shouldn't have events in that you couldn't or wouldn't get in an elder scrolls game, e.g "A brass hook has come up between two treads and closed round your left ankle." combat doesn't work like that or go to that level of detail.
>
> The dungeon master agent is leaning far too DnD and not enough like it's describing what would be happening in our actual game. E.g. "A lean man with a long pole has swung himself up through the gap in the stair, two treads below where you stand". Skyrim engine definitely isn't set up for that sort of thing.
>
> Make the dungeon master write much more concisely, there's way too much text.
>
> remember the general open world principles: you don't know when or what order these quests will be done in Vs other things in the world, and shouldn't assume that we control that. The only linearity we can control is the order of quests within a questline. E.g. what if you already have iron ore? And description says you have no pickaxe, but what if you do ... What happens if you visit this place outside of the quest? ... The description says someone up the coast told you something, but did they? When?

## The four jobs

1. **Every event is one that our game can show.** Rewrite every creature's and person's `moves`, `sight`, `look`, `truth`, `dies` and `cry`, every line that a rule says (`g.say`, `g.hear`), and every room's `truth`, wherever they hold something that Skyrim with our combat mods couldn't do. Keep each fight's character through its weapon, reach, order, speed, company and ground. A move that pulled, hooked, tripped or shoved becomes a real attack with the same danger. `tell` is at most twenty words. Keep the `id` of a move unless nothing refers to it, because rules may use it. An ambusher waits standing, sitting, lying or behind something, and walks or runs out: nobody climbs through a gap or swings on anything. Players' answers under `beats` are only what a controller can do. Machines, traps, plants and rising water that the design already shows how to build stay as they are.
2. **Shorter.** Every `look` of a room at most 60 words, and every rule's line at most 25, without losing anything that a player needs for a puzzle, a way on or the sign of a trap.
3. **Nothing is taken for granted.** The `intro`, the items at the start and the truth say only what somebody would know who has just walked up. If a quest sends them, name it, say which one in its line it is (look in `newworld/story/data/db/` and the design; don't invent one), and say only what that quest itself tells them. Anything else that the player has to know is found inside. Go through what the design needs or gives, and settle what happens if they own it already, or come before the quest, without it, or after it. Put the answer in a short new part of `design.md`, "If you come at another time", and make the `truth` agree with it.
4. **`map.js`,** as FORMAT.md describes, so that the whole dungeon can be looked round and understood without playing it.

Where `design.md` describes something that you've changed, change it there too: the same words, nothing more. If `<kind>.js` is made by a script or from parts, change the source and make it again.

**Finished when** `node tools/newworld/design_pages/play/cli.js check` finds no fault, `monkey FILE 10` finds no crash, and every play script beside it still wins with all three characters, run as `rounds.md` or the script's own heading says. `node -e` on `map.js` parses, and every stop's `at` is floor that somebody can stand on or a thing. No play with the dungeon master and no further agents: the owner's allowance is nearly gone. Don't touch the files of another dungeon or of the paper game itself, and don't commit.

Write for the owner in plain English, whole sentences, British spelling, no dashes as punctuation. Send back under 120 words: what changed in the fights, how the start and the quest stand now, the results of the checks, and anything you weren't sure of.
