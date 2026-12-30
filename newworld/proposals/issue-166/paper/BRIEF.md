# Five dungeons on paper: the brief

The owner hasn't signed the dungeon guide off yet. To judge it, he wants to see what it makes. His words (chat, 2026-12-30):

> Use the guide, through a fresh agent, to design one dungeon in each of the 5 categories I've set (one each in a different tab in the page). Have 5 agents, one designing each, fully, but just on paper, via the process you've set out. In the artifact, I want to see interactive maps for the dungeon, and I want to in some way be able to 'play it on paper' to test out the concepts. ... figure out how to do it best to illustrate how it will feel to the player to play through the dungeon in the real game, but in a way that I can just click through (needs to be mobile friendly as I'll test on my phone). This shouldn't be like a walkthrough where you tell me the answers, I want to play each one as if it's fresh for me and kind like as if I'm actually playing it, but 'on paper' rather than in the real game obviously.

So a design has two lives: the document the guide asks for, and a playable version of it.

## Which dungeon is yours

One kind each. Choose one place from your row, whichever gives the best dungeon. Read its whole record first (`newworld/story/data/db/place.jsonl` and the other `place_*.jsonl` rows with its id, and `grep` its id and name over `newworld/`, `story/` and `docs/`), and keep what the record, the quests and the lore say of it.

| Kind | Folder | Places to choose from |
|---|---|---|
| Plain | `paper/plain/` | Mudmoth (`imperial-ruin-2-m109`, Dangerous), Ninth Shaft (`mine-m17-m112`, Dangerous), Kitsa Burrow (`lilmothiit-ruin-14-m113`, Wild) |
| Small puzzle | `paper/puzzle/` | Sunstone Spire (`sunken-ruin-30-m101`), Moonstone Hill (`kothringi-ruin-m14-m71`), Vanua Nen (`ayleid-ruin-m8-m65`), Virtluush (`virtluush`), all Dangerous |
| Dark Souls level | `paper/souls/` | Fort Chalkmoth (`fort-chalkmoth`, Deadly), Vaults of Gemin (`gemin`, Deadly), Vorannuhl (`velothi-ruin-23-m73`, Lethal), Kaochalit (`kaochalit`, Lethal) |
| Major | `paper/major/` | Gandranen (`gandranen`, Deadly), Loriasel (`loriasel`, Deadly), Zeshul-Tha Spire (`sunken-ruin-27-m111`, Deadly), Orestheia (`orestheia`, Lethal) |
| Stealth | `paper/stealth/` | Ald Sethan (`velothi-ruin-28-m82`), Andalas Manor (`velothi-ruin-24-m84`), Fort Blackdoor (`imperial-ruin-22-m105`), all Dangerous |

(All under `newworld/proposals/issue-166/`.) As soon as you've chosen, append one row to `paper/list.md`: name, kind, what the player does there (a mechanic only for a small puzzle or a major dungeon; never for a plain place or a stealth dungeon), boss, how it opens, how it ends, the light. Read the others' rows there before you settle yours and again before you finish, and keep yours unlike theirs and unlike the worked examples.

## What binds you

1. [dungeon-design](../../../../docs/design/dungeon-design.md), read whole, and only the worked example of your own kind in [dungeon-examples](../../../../docs/design/dungeon-examples.md). Follow the guide's own order for your kind. Open a catalogue when the guide sends you there.
2. [danger](../../../../docs/design/danger.md), "The bands", for every number.
3. The owner's writing rules (`story/design/owner-bar.md`, "Writing"): plain English in full sentences, no jargon, "they" for people, no em dashes, British spelling.
4. It's a proposal. Change no place record, quest, lore, built thing or skill. Write only inside your own folder and your row of `paper/list.md`. Don't commit, don't touch git, post nothing anywhere.

## What the first round got wrong

> Forty doors sounds frankly extremely stupid. And I really am not convinced by any of these smoke mechanics you've proposed, here and before. Ban them. And your example there makes me think you've misunderstood my brief for the stealth dungeons. They don't need those kinds of puzzles. I was clear about what they should be like. Go back to my original message about it. And the library - if the books are flying then they won't weigh down the scales now will they!

- **Plain** means a believable place with no trick: Skyrim's and Morrowind's own mines, caves, delves and forts, done better. No invented rule, no odd habit for its creatures, no single clever idea it all hangs on.
- **Stealth** means his own words: "Placement and patrols of guards, enemies, traps, light, perhaps sound-making floors, and other stuff is designed over a whole series of areas and levels such that there is a sequence of movements that works if you get the timing right to sneak through unseen, and can get to the loot/prize in the final room by stealth. If you're caught they attack you and either you fight your way out or reload an earlier save. And if you're a bulky melee build you can just do it your own way and bulldoze in and fight everyone." Nothing else is a puzzle there.
- **Stealth must be long and must build.** His words: "The stealth dungeon also sounds kind of short. Ok with it being fort backdoor but I would expect to be working my way *up* through a number of levels and many rooms (possibly starting by going down a hatch outside into a cellar or something), with escalating stealth puzzles difficulty and varying things that affect the challenge throughout. All stealth dungeon places should have escalating difficulty, varying stealth puzzles throughout and different things that interact with the stealth mechanic at various points. But do not mandate that they all do this in the same way or all climb up a building or something, agents should design place by place."
- **No smoke,** anywhere, for anything.
- **Say your idea aloud in one sentence.** If somebody would laugh at it, or say it couldn't work like that, start again.

## Stage 1: the design

`design.md` in your folder: everything section 14 of the guide lists, in its form, whole. And `plan.json` for the plan checker (`~/.argonia/venv/bin/python -m tools.newworld.dungeon_plan check <file>`), which must find no fault. Two additions, because it's going to be played:

- **Draw every level on squares of one metre.** Walls are whole squares. A passage is at least two squares wide unless being narrow is the point. Give each floor its height in metres. Round rooms are drawn in squares.
- **At the end, a page headed "If the guide got in the way":** where it was unclear, wrong, missing something, or pushed you to a worse design. Be blunt. This is one of the main things the owner wants to learn.

The cold reader of section 14 is stage 2's: a fresh agent will play the playable version. The game walk doesn't apply.

Size: a plain, puzzle or stealth dungeon at its proper full size. The Dark Souls level and the major dungeon at full size too: don't shrink them for the paper version.

## Stage 2: the playable version

It comes after, in the same folder, when the engine is ready. You'll be sent the format. What it can do, so that you design for it now without being ruled by it (the design is for the real game, and the paper version follows it as nearly as it can):

The format is `tools/newworld/design_pages/play/FORMAT.md`: the player types whatever they'd do, Claude is the dungeon master, a map from above fills in as they explore, and there are drawings of the room from above and from the side. Everything true about each room has to be written down, because the player will try things you didn't think of.

## Lengths, areas and mechanics

- Read "How long", "Areas that differ from each other" and "Research what you're using" in section 1 of the guide, and do all three. The table of rooms and the list of variants you looked at go in `design.md`.
- `now: g => "..."` on a room or on the dungeon gives what's true to the eye at this moment. Everything the player can change goes there and not in `look`.

## What the paper game is for

It's a rough test, so that the owner can judge the dungeon's design. They'll use their imagination for the fights. Put the time into the dungeon. When they say something about one of these dungeons, first ask what it means for the guide, and change the guide for it as well as the dungeon.
