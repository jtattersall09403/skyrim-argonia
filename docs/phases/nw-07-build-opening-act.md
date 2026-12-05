# Build the opening act

Using the Skills and lessons learned from the BM&V project, implement the opening act, adapted to our new world.

Do not rebuild LOD at this point.

## Magic in this phase (added by the lead)

- Teel-Fen Weir's communion at the end of main quest 3, and Jal-Veesa's deed once its tree is healed (M30); the communion powers' records come from the patch lane (M12). The rows are in [nw-magic](nw-magic.md).

## MN01's walk (added by the MN01 lane)

The agent's walk of MN01 "No Name on the Work Roll" (quest-build section 6; [agent-walks](../design/agent-walks.md),
"A quest's walk"). Built in `ArgoniaQuests.esp` (`plugin.sh quests`); the quest is `ARG_MN01`. A real new game from
the main menu, by hand (not `walk_ready.sh --new-game`, whose console race menu stands in for stage 20). Before it,
the proving-ground stations pg01, pg02, pg05, pg06, pg08, pg11, pg13 and pg18 are green (`python3 -m tools.questform
proven`); pg01 covers the line results the picks use.

Each row: the stage with its journal and objective, the player's action, the stand-in that makes the game see it
(then the action itself done by hand), what is seen, what is read.

| Stage | Journal, objective | Action | Stand-in | Seen | Read |
|---|---|---|---|---|---|
| 10 | "I woke in the hold of a barge..."; Speak to Okeeh in the barge's hold | New game | none: the start itself | first person, on the bunk mat in the hold; Okeeh by the cook-pot; the hold door locked | `getstage ARG_MN01` 10; `player.getitemcount` of lockpicks 2 |
| 20 | "Okeeh told me where I am..."; Tell Okeeh your trade | ask Okeeh's name line, give a name | none: the line | the character menu opens (race, looks, name) once | `getstage ARG_MN01` 20; `player.getrace` the chosen race |
| 31 to 36 | "I told Okeeh I was a warrior..." (one per trade); Go out onto the landing | name a trade | none: the line | the bar lifts from the hold door | stage 31 to 36; `player.getav` of each of the trade's five skills up by 5; the trade's spells by `player.hasspell` (34 to 36) |
| 37 | "I told Okeeh my trade was none of hers..."; Name five skills to Okeeh | "None of those. I'll name my own." (a second new game, or `resetquest ARG_MN01` then stage 20 by its line) | none | each skill line once, closed after five | `getav` up by 5 per skill named; the counter `GetQuestVariable` is not read: the five lines' closing is |
| 40 | "I named my five skills..."; Go out onto the landing | "That is all five." | none | the hold door opens | stage 40; the door unlocked (`getlocked` on its ref 0) |
| 50 | "Dralin Uveran ... met me on the landing..."; Take your pick of Dralin's gear | walk out of the hold door to the landing | `player.moveto` Dralin's ref when the walk to him fails | Dralin speaks first: "You. Off the barge." | stage 50 |
| 51 to 54 | "I chose the ..."; the same objective | pick one of the gear lines | none: the line | the item in the inventory | stage 51 to 54 then 90; `player.getitemcount` of the chosen item 1 (bow: arrows 20 and the knife) |
| 90 | "I need to gather Sithis' beard at Reed-Sill Weir..."; quest completed | or "I'll manage without." | none | the quest completes; MN02's start | `getstage ARG_MN01` 90; `getstage ARG_MN02` |
| 95 | "Okeeh is dead..." (failed) | Okeeh dies before stage 50 | `kill` on Okeeh's ref (untested as a player's kill) | the hold door opens | stage 95 |
| 96 | "Dralin Uveran is dead..." (failed) | Dralin dies at stage 50 or later | `kill` on Dralin's ref | none | stage 96 |

### The walk's console

Form ids below are local; the console takes them with the plugin's load index in front (`<xx>` for
ArgoniaNWPlaces.esp, `<yy>` for ArgoniaQuests.esp, read once at the start with `help ARG_MN01 0` and `prid` on a known
ref). The quest is read by its editor id.

| What | Id | Reads |
|---|---|---|
| the quest `ARG_MN01` | `<yy>800000` | `getstage ARG_MN01`; `sqs ARG_MN01` (stages done) |
| Okeeh | `<xx>0180BD` | `prid <xx>0180BD`, then `getdistance player` |
| Hara-Jeel | `<xx>01816A` | |
| Dralin Uveran | `<xx>0181BA` | his stand-in at 50: `player.moveto <xx>0181BA`; at 96: `prid <xx>0181BA`, `kill` |
| the hold's inner door | `<xx>018000` | `prid <xx>018000`, `getlocked` (1 until 31 to 36 or 40) |
| the hold key | `<xx>0184E1` | |
| the bunk mat (the start) | `<xx>0182C3` | the player wakes standing on it |
| mudcrabs, crocodile | `<yy>800001`, `<yy>800003`, `<yy>800005` | `prid`, `getdead` |

Each stage's still: the screen at the moment the row's "Seen" names, plus the journal and the map's marker once per
stage (the quest's objective and its marker on Okeeh or Dralin). Stills are read cold, tile by tile, from more than
one view of each room.

## MN02's walk (added by the MN02 lane)

The agent's walk of MN02 "The Dry Tree" (quest-build section 6; [agent-walks](../design/agent-walks.md), "A quest's
walk"). Built in `ArgoniaQuests.esp` (`plugin.sh quests`); the quest is `ARG_MN02`, started when MN01 reaches stage 90,
so it follows MN01's walk on the same save. Before it, the proving-ground stations pg01, pg03, pg05, pg11 and pg13 are
green (`python3 -m tools.questform proven`). Reed-Sill Weir is `outpost-m11-m63`; Jal-Veesa is `jal-veesa`.

| Stage | Journal, objective | Action | Stand-in | Seen | Read |
|---|---|---|---|---|---|
| 10 | "Dralin Uveran told me that Vosh-Leera..."; Pick Sithis' beard at Reed-Sill Weir. | pick the moss on the weir's log walk | `pos` to the north bank by the weir (-107300,165500), walk on by hand and press E on the moss; if the crocodiles close in, `kill` each crocodile ref (the game's own death) | the marker on the moss, compass and map; the crocodiles below the weir; "Grey Sithis' Beard" taken | `getstage ARG_MN02` 20; `player.getitemcount` of the moss 1 |
| (10) | the same | talk to Weeltul before the moss | `pos` near her seat at the Hist's foot (-88850,174600), `set gamehour to 10`, walk up and press E | "What are you waiting for?" sends the player to the weir and to Vosh-Leera | stage still 10 |
| 20 | "I picked Sithis' beard..."; Bring Sithis' beard to Vosh-Leera in her house in Jal-Veesa. | go into Vosh-Leera's House and give her the moss | `set gamehour to 10`; `pos` just outside the elders' hut's door (-83551,173300); aim at the door named "Vosh-Leera's House" and press E; walk to her | the door's name; her lines for "I brought the Sithis' beard, as you asked." | stage 25 |
| 25 | "Vosh-Leera greeted me in her house..."; Bring Sithis' beard to Weeltul at Jal-Veesa's Hist. | give Weeltul the moss | `set gamehour to 10`; `pos` near the Hist's foot (-88850,174600), walk up, press E; "I brought Sithis' beard from the weir." | the marker on Weeltul; her four responses; the moss leaves the inventory | stage 30; moss count 0 |
| 30 | "I gave the moss to Weeltul..."; Speak to Vosh-Leera in her house in Jal-Veesa. | ask Vosh-Leera why she freed the player, then answer | the door by hand as at 20; "Why did you have me freed?", then "I will work for the order." | her four responses; fifty gold given | stage 90; `player.getgoldamount` up 50 |
| 40 | "Vosh-Leera told me whom she answers to..."; Tell Vosh-Leera in her house in Jal-Veesa if I will work for the order after all. | on a save made at 30, answer "No. I will not work for them.", then come back | none: the lines; then "I have thought about it. I will work for the order." | the decline lines, the objective, then the join lines | stage 40, then 90 and the gold |
| 90 | "Vosh-Leera told me whom she answers to..."; quest completed | ask for the second task | none: "You said you had a second task for me." | MN03 starts | `getstage ARG_MN02` 90 |
| 95 | "Vosh-Leera is dead..." (failed) | Vosh-Leera dies | on a save before 90: `prid` her ref, `kill` | the failure entry; the main quest's thread-severed message | stage 95 |
| 96 | "Weeltul, the tree-minder of Jal-Veesa, is dead..." (failed) | Weeltul dies before stage 30 | on a save at 20 or 25: `prid` her ref, `kill` | the same | stage 96 |

### The walk's console

Ids are local; put the plugin's load index in front (`<xx>` ArgoniaNWPlaces.esp, `<yy>` ArgoniaQuests.esp).

| What | Id |
|---|---|
| the quest `ARG_MN02` | `<yy>8000CD` |
| Weeltul | `<xx>028F4C` |
| Vosh-Leera | `<xx>028F89` |
| the door of Vosh-Leera's House | `<xx>0295E2` |
| the moss (placed), its item | `<yy>8000D6`, `<yy>8000D7` |
| the crocodiles | `<yy>8000CE`, `<yy>8000D0` |
| the mudcrabs | `<yy>8000D2`, `<yy>8000D4` |

Each stage's still: the screen at the moment the row's "Seen" names, then the journal and the map's marker once.
Stills of the weir and of the Hist from two directions about 90 degrees apart.
