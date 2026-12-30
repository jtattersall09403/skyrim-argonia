# Five dungeons on paper: the brief

The owner hasn't signed the dungeon guide off yet. To judge it, he wants to see what it makes. His words (chat, 2026-12-30):

> Use the guide, through a fresh agent, to design one dungeon in each of the 5 categories I've set (one each in a different tab in the page). Have 5 agents, one designing each, fully, but just on paper, via the process you've set out. In the artifact, I want to see interactive maps for the dungeon, and I want to in some way be able to 'play it on paper' to test out the concepts. ... figure out how to do it best to illustrate how it will feel to the player to play through the dungeon in the real game, but in a way that I can just click through (needs to be mobile friendly as I'll test on my phone). This shouldn't be like a walkthrough where you tell me the answers, I want to play each one as if it's fresh for me and kind like as if I'm actually playing it, but 'on paper' rather than in the real game obviously.

So a design has two lives: the document the guide asks for, and a playable version of it.

## Which dungeon is yours

One kind each. Choose one place from your row, whichever gives the best dungeon. Read its whole record first (`newworld/story/data/db/place.jsonl` and the other `place_*.jsonl` rows with its id, and `grep` its id and name over `newworld/`, `story/` and `docs/`), and keep what the record, the quests and the lore say of it.

| Kind | Folder | Places to choose from |
|---|---|---|
| Plain | `paper/plain/` | Forty Doors (`imperial-ruin-m19-m74`, Wild), Mudmoth (`imperial-ruin-2-m109`, Dangerous), Ninth Shaft (`mine-m17-m112`, Dangerous), Kitsa Burrow (`lilmothiit-ruin-14-m113`, Wild) |
| Small puzzle | `paper/puzzle/` | Sunstone Spire (`sunken-ruin-30-m101`), Moonstone Hill (`kothringi-ruin-m14-m71`), Vanua Nen (`ayleid-ruin-m8-m65`), Virtluush (`virtluush`), all Dangerous |
| Dark Souls level | `paper/souls/` | Fort Chalkmoth (`fort-chalkmoth`, Deadly), Vaults of Gemin (`gemin`, Deadly), Vorannuhl (`velothi-ruin-23-m73`, Lethal), Kaochalit (`kaochalit`, Lethal) |
| Major | `paper/major/` | Gandranen (`gandranen`, Deadly), Loriasel (`loriasel`, Deadly), Zeshul-Tha Spire (`sunken-ruin-27-m111`, Deadly), Orestheia (`orestheia`, Lethal) |
| Stealth | `paper/stealth/` | Fort Gysilla (`fort-gysilla`), Ald Sethan (`velothi-ruin-28-m82`), Andalas Manor (`velothi-ruin-24-m84`), Fort Blackdoor (`imperial-ruin-22-m105`), all Dangerous |

(All under `newworld/proposals/issue-166/`.) As soon as you've chosen, append one row to `paper/list.md`: name, kind, main mechanic, boss, how it opens, how it ends, the light. Read the others' rows there before you settle yours and again before you finish, and keep yours unlike theirs and unlike the worked examples.

## What binds you

1. [dungeon-design](../../../../docs/design/dungeon-design.md), read whole, and only the worked example of your own kind in [dungeon-examples](../../../../docs/design/dungeon-examples.md). Follow the guide's own order for your kind. Open a catalogue when the guide sends you there.
2. [danger](../../../../docs/design/danger.md), "The bands", for every number.
3. The owner's writing rules (`story/design/owner-bar.md`, "Writing"): plain English in full sentences, no jargon, "they" for people, no em dashes, British spelling.
4. It's a proposal. Change no place record, quest, lore, built thing or skill. Write only inside your own folder and your row of `paper/list.md`. Don't commit, don't touch git, post nothing anywhere.

## Stage 1: the design

`design.md` in your folder: everything section 14 of the guide lists, in its form, whole. And `plan.json` for the plan checker (`~/.argonia/venv/bin/python -m tools.newworld.dungeon_plan check <file>`), which must find no fault. Two additions, because it's going to be played:

- **Draw every level on squares of one metre.** Walls are whole squares. A passage is at least two squares wide unless being narrow is the point. Give each floor its height in metres. Round rooms are drawn in squares.
- **At the end, a page headed "If the guide got in the way":** where it was unclear, wrong, missing something, or pushed you to a worse design. Be blunt. This is one of the main things the owner wants to learn.

The cold reader of section 14 is stage 2's: a fresh agent will play the playable version. The game walk doesn't apply.

Size: a plain, puzzle or stealth dungeon at its proper full size. The Dark Souls level and the major dungeon at full size too: don't shrink them for the paper version.

## Stage 2: the playable version

It comes after, in the same folder, when the engine is ready. You'll be sent the format. What it can do, so that you design for it now without being ruled by it (the design is for the real game, and the paper version follows it as nearly as it can):

- The player sees a simple 3D view of the room from where they stand, and a map from above that fills in as they explore. They tap where to go, and choose to creep, walk, run or sprint. Time passes only while they act, at the game's real speeds, so patrols, gates, darts and rising water are all timed properly.
- They see only what is in front of them and in line of sight. Things behind them are heard, not seen.
- Every object offers the same few actions whatever it is (look closely, use, hit, shoot, take, climb), so the choices never give an answer away. A subtle sign is drawn faintly in the view, and it's up to the player to notice.
- Fights go blow by blow. The enemy's wind-up is described and shown, and the player answers it: roll left, right, back or in, now or late, block, get behind something, hit, shoot, cast, drink. So write each attack as: what it looks like, what beats it, what doesn't, what in the room stops it, and how many blows you then get in.
- Nothing is explained. No answer, hint or trap is ever told to the player before they've met it.
