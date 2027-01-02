# Cloud brief: Bell Station's new name and look, and his answers on the things that move

## Read first, whole, and obey
CLAUDE.md; docs/phases/next-big-session.md, section 7; docs/rulings-for-current-work.md; docs/design/consistency.md; docs/design/dungeon-design.md; story/design/owner-bar.md; the skills place-design, quest-system and quest-write; newworld/proposals/issue-166/moving.json.
You have no game files, no build and no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-moving-and-bell-station-decisions.md, and carry on; never wait for anybody. Branch cloud/moving-and-bell-station.

## His words (issue 166's review page, 2027-01-01)
On Bell Station: "This whole place is kind of dumb and very non Argonian. I overrule my earlier thing accepting a company casting bells for divers. Change the name of this place to something else and change it's visual identity and get rid of all the diving bell stuff."
On the things that move: his ten yes and nine no are listed under the table of section 7.

## Items
1. Bell Station gets a new name and a new identity: what it is, who built it and why it stands there, what it lives on, its look told by its silhouette alone, each with its lore (story/lore) or the extrapolation. Propose three to a fresh reader of your own that knows only his words and the owner's bar, and take the best. It goes on giving what main quests 11 to 18 need of it. Everywhere it is said, it changes in the same commit: the place records and their sources, ties, travel stops, story lines, quest records and their lines, the riddle that its steward gives (main-plot, section 6), the Atlas's sources. The place's id stays. No kit is started (kits are paused): say which held kits would build it.
2. The ten yes are written into their places' records as what the player can use and why, each with its need; Truowa's first and by itself as the first commit, since the town is being built now: working hoists lift goods from the boats through the holes in the street, the largest through the crane-house's trapdoor. The nine no are taken out wherever they stand in a record.
3. Nothing of the two looks back at what was: no "formerly".

## Checks
The place, discovery, rulings, promises (as far as they run without the game's files), quest compile and prose checks of the changed rows; `grep -ri "diving bell\|bell station"` finds only the rulings, this brief and history; make land GATE_BASE=origin/main green. Then put it on main yourself, settling conflicts (he allows it: "You have my go ahead to get everything on main any time").

## Done means
Every item is on main, a fresh reader of yours finds no record that disagrees with another, and the pull request ends with the comment `Finished: nothing owed`.
