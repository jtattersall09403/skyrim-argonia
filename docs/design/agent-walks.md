# Agent walks: checking the deployed game by hand

After each deploy, an agent walks the game on the play machine and judges by eye whether each item was delivered.
The agent plays the game the way the owner would. It moves the player, looks, reads what cannot be seen, and writes
down what it found. This page is the recipe. The owner's ruling behind it is in
[owner-rulings](../owner-rulings.md) (2026-12-03, #118).

## The rules of a walk

- No route is scripted. The walker decides where to go next from what it sees, one action at a time.
- No verdict is automatic. A capture or a state line never passes an item by itself. The walker looks at the
  capture and judges the item, doubting its own handling first (a console move, a console hour, a person held still,
  a console start): it tries another vantage or another way of reaching the state before recording a fault, as
  place-walk's "The walker's judgement at each step" says.
- The game state is read only for what the eye cannot see: a door's lock, who owns a thing or a room, the music
  that is playing, the hour and the place.
- The walker keeps one game running through a session where it can and moves by the console's `coc` and the
  plugin's move command; it never switches the stack in a session. After any crash it resumes from the session's
  live record (`walklist resume`): a save loaded, or the state reached by console; nothing judged is done again.
- The play machine is used only when the owner is not streaming on it.
- Build-time checks of the records are a gate on the build. They are never evidence that something was delivered
  in the game.
- A session is filmed whole (`tools/ingame/walkfilm.py start --session`), with the walker's notes as captions and
  the game's sound when the play machine can capture it, and cut afterwards by place and by quest: each place's or
  quest's film replaces its last one; the progress dashboard and the Atlas's place details show each place's latest
  film with a download link. How to film is in the `place-walk` skill.

## One session checks everything

The play machine is started for a full update and one session, and stopped between (the owner, chat 2026-12-07).
The loop: every card is fixed; when nothing is being fixed and main is ready, the lead is woken once ("a full update
is ready: N cards"), starts the play machine and updates it (`tooling/update_play_machine.sh`); one agent walks every
card whose fix is on it, in one session; each card is marked seen or reopened as judged, and each fault's fix is
started as soon as it is recorded, by the agent that owns that kind of work; the machine is stopped; when every known
fix is in, the loop goes round again. When every card is confirmed done, the closing steps follow
(the far landscape last). Nothing starts the machine for part of a batch.

`python3 -m tools.ingame.walklist` prints the list: per card where to stand and what to look for, and how many cards
wait for the next update and how many are still being fixed. Its order is a suggestion the walker changes as it goes:
first every card that needs a fresh new game, together, in one new game; then place by place; then each quest's main line whole,
start to end (its other routes only where they use a block not yet seen working: quest-build, "The agent's walk"), from its own console start state (`tools.questform.startstate`), never walked to reach another. The
walker begins each card with `walklist begin <card>` (a chapter of the film, and a mark of the card's place or quest)
and judges it with `walklist seen <card> --still N` or `walklist reopen <card> --still N --what "..."`: a fault row
in its place's ledger, a pile card at its check step, an owner item recorded for the lead to confirm on its issue. A
card it cannot judge in that session stays on the list for the next. The film runs from `walkfilm start --session`
to `walkfilm stop`; a place entered with no card begun is marked with `walkfilm mark <place>`. The talk cards leave
out every person who is always hostile; one hostile by default who turns friendly on joining a faction is talked to
in the friendly state only.

## The proving ground's walk

The proving ground's walk is the block proof ([block-test](block-test.md)): the walker hand-drives each block's
station in game, reads the recorder's log and the screen for each result, and loops cure-and-retry until every
block and connection passes; a builder or generic-script change sends its shapes back to their station. The
place is temporary, so its looks are not walked and no look fault is recorded for it. The rules of a walk above
still hold: no scripted route, and no pass without the walker's eye on the screen as well as the log.

## The crash drill

The session's first minutes, on the real play machine, before any real work. It proves on this build that a session
can be cut off and carried on with nothing lost. Each step's output goes in the walk's notes.

1. `python3 -m tools.ingame.walklist session`, then `python3 -m tools.ingame.walkfilm start --session`.
2. `walklist begin <the first card>`. It makes the save `<session>_001`: open its still and read the console's
   answer. A refused save is written in the notes.
3. Take one still of the card and judge it (`walklist seen|reopen|skip`). `walklist next` must name the second step.
4. Wait until `walkfilm status` shows the recording past three minutes, then judge one more step. The record's `film`
   must list a piece, and `ls ~/.argonia/state/ingame-check/walkfilm/<session>/seg` must show it on the build VM.
5. Kill the game: `infra/gpu-box/run.sh ps "Stop-Process -Name SkyrimSE -Force"`.
6. `python3 -m tools.ingame.walklist resume`. It starts the game. If `walkfilm status` says the recorder stopped, it
   starts the film's next part. It then prints the next step.
7. Load the save by console (`load <session>_001`): the still must show the place it was made at. Then
   `walklist save drill_after_load`, and read the console's answer. That answer settles whether a loaded game still
   saves. If it does not, every resume after this one reaches its step by the console way.
8. `walklist next` must name the step after the two judged ones, and the fault ledgers must hold each verdict once.
   Only then does the real work begin.

## A quest's walk

A quest is walked from a new game (the opening) or from a `coc` to its first place, after the proving-ground
stations its shapes need have passed. The walker cannot play every step as a player would, so it makes the game
see each action happen. A stand-in does what the player would do, and the quest's own trigger then moves the stage.
That way the walk tests the trigger as well as the stage. `setstage` skips the trigger, so it is used only where no
stand-in exists, and that step is then marked untested in the walk sheet.

The walk is planned per stage from the read-back form (`plugin.sh questform-read`), one row per stage:

| Column | What goes in it |
|---|---|
| stage | the stage number, and the journal entry and the objective text the player should read there, copied from the read-back form |
| the player's action | what a player does to move the stage on: talk to someone, take a thing, open a door, kill someone, arrive somewhere |
| the stand-in | the console or hand command that makes the game see that action, and then the action itself done by hand |
| seen on screen | what the walker must see: the line said, the journal and objective, the marker on the map and over the target (the compass strip is off), what was given |
| read from the state | what the eye cannot see, read once the screen has been judged: the stage, a lock, an item count, a number |

The stand-ins, from nearest to the real action to furthest:

- **Talk**: walk up to the person by hand (`-Keys`, short steps) and press E. This is the real action and is always
  possible once the walker stands near the person. To get there, `-Cmd 'pos=...'` to a spot near them, never onto
  them.
- **Go through a door**: move to just inside the door (`-Cmd 'pos=...|drop=1'`), aim at it and press E. Never a
  `coc` into the cell behind it, which would skip the door and its lock.
- **Arrive at a place**: move to just outside the arrival box and walk into it by hand.
- **Take a thing**: stand by it and press E on it. Where it is out of reach (deep water, a high shelf), `player.additem
  <id> 1` stands in for the take, because the quest's take alias fires on the item reaching the player.
- **A skill a level-one character lacks** (a lock, a pocket, a Speech check): raise the skill by console
  (`player.setav lockpicking 100`), then do the action by hand. The check is still the game's.
- **A fight**: never by hand; every fight, killing and fight branch is passed by console and marked forced (place-walk,
  "Doing the act"). The death trigger is the game's own.
- **A step no stand-in reaches**: `setstage <quest> <stage>`, written in the sheet as "untested: setstage" with the
  reason. The trigger that should have moved it is listed among the untested.

Each row is judged by eye from the still first, then the state is read. A row passes only when both agree with the
plan. A miss is a fault for the quest's lane, with the still, the stage and what was seen.

A quest's walk is a part of the session's film: `walklist begin quest:<CODE>` marks its chapter, notes by
`walkfilm note` at each stage. When the session's film is cut, the quest's chapters become its film, kept as
quest-<code>; it reaches the progress dashboard's "Quest walks" group, with the quest's name as its title, and the
Atlas page of the place the quest starts in. The film is silent when the play machine hears no sound.

Place checks ride along. The cards of every place on the quest's route are on the same list; read too the place's
`STATE.md` in-game list. On the way through each place, take those stills
from their spots and hours as well, and record each against the place's row: `faults state <place> <id> seen
--still N` when it is cured, `reopen --still N --what "..."` when it is not, each still read with the version of the
game files it was taken on. An in-game list item with no fault row is ticked in the place's `STATE.md` with the still
and the version, or added as a fault row.

## The machine and the start

The play machine is the Windows game machine (`infra/gpu-box/run.sh`). One command takes it from stopped to a
loaded game:

    tools/ingame/walk_ready.sh [--coc ANWHelstrom]
    tools/ingame/walk_ready.sh --new-game [--name Walker]

The command refuses unless `infra/gpu-box/run.sh streaming` says `idle` or `stopped`. It then does these steps:

1. It starts the machine.
2. It builds the hand plugin if the plugin's source has changed, and stages it (`infra/gpu-box/hand_plugin.sh`).
3. It starts the New World card with the hand plugin laid (`stack.py menu --hand`) and keeps the game running.
4. It enters the world. By default it types `coc <cell>` at the main menu, as the deploy's start check does. With
   `--new-game` it starts a real new game instead: New, then yes, then the race menu with Argonian chosen, then the
   name. A new game starts at the start place, in the cell ArgoniaNWStart. The coc is typed in lower case (a
   capital is typed with Shift, and Shift with a letter can open a mod's panel over the menu). Check the ready still:
   a caption that reads `cell ?` and NOT SETTLED is still the main menu, whatever the job printed.
5. It closes the console and any menu the start left open, and turns on god mode (`tgm`), so that a fall or a
   creature never ends the walk in a reload.
6. It takes one still and prints its caption.

The command only chains these existing actions. It drives no route and judges nothing.

A walk needs a new game only when an item is about the start of the game. Otherwise `coc` is faster.

When the walk is done, stop the machine with `infra/gpu-box/run.sh stop`. It also stops itself when idle. Never
switch off the idle-stop alarm.

## The hand plugin

`skse/ArgoniaHandState` is our own SKSE plugin. It is the walker's hands and its reader of the game state. Four
times a second it does two things. It applies the latest command from `C:\argonia\logs\hand-cmd.txt`, and it
writes the game's state as one line to `C:\argonia\logs\hand-state.json`.

The plugin is laid only when the game is started with the `-Hand` switch (`stack.ps1 on -Hand`, which
`walk_ready.sh` uses). The owner's cards never pass that switch, and the next `stack.ps1 on` without it takes the
plugin away again. So the owner's game never holds the plugin. It is kept out of his game for two reasons. It
reads a command file and does a few ray casts four times a second. Also, a command left in that file would move
his player when his game starts.

`deploy.sh` stages the plugin at every deploy. If the staging fails, the deploy still goes ahead, and
`walk_ready.sh` stages the plugin again.

## Moving, looking and reading

Every action is one call. It ends with one still at `~/.argonia/state/ingame-check/<NNN>-<label>.jpg`, and the
game's state is written beside the still and burnt into a caption strip under it:

    tools/ingame/hand.sh <label> <action>

- **Keys**: `-Keys 'W:1.5,SPACE'` holds W for 1.5 seconds and then presses Space. E activates, Tab closes a menu,
  and `TILDE` (by that name) opens or closes the console.
- **Mouse**: `-Mouse '400,0'` turns the view. `-Mouse 'wheel,10'` zooms in and `'wheel,-10'` zooms out.
  `-Mouse click` clicks. When the console is open, `-Mouse 'pick,x,y'` selects the thing under that screen pixel.
- **Console**: `-Console 'line|line'` opens the console, enters each line and closes it again. `-KeepConsole` leaves
  it open, so the still shows the replies. Start every call with the console closed, and type console lines in
  lower case (`player.getav onehanded`, `getstage arg_mn01`): a capital letter can reach the game as a hotkey and
  open a menu or the animation panel below instead of being typed. Before sending a line that matters, take one
  still with `-KeepConsole` and check that the console's lines are on it: when a menu or a panel has taken the keys,
  the still shows that menu, and the line has to be sent again once it is closed.
- **Closing what is open**: no console command closes a menu or clears the screen (`clr` is not one). Read the
  still's `.json` (`state.console`, `state.menu`) and press the key for what is open: the console, the tilde key; a
  message box (PASS, FAIL, a quest's message), Enter, and only once the console is closed (while it is open it takes
  the keys); a container, the inventory or the magic list, Tab; the tween menu (Skills, Magic, Items, Map), Escape.
  Tab with nothing open opens the tween menu, which happens when a conversation or a container has already closed
  itself (Take All, R, closes the container). A conversation does not show in `state.menu`; Tab ends it.
- **Talking as a player does**: talk counts as seen when it is opened the player's way. Stand a few hundred units
  off, walk up with W, turn to face the person, take a still to read the prompt ("E Talk <name>"), then press E.
  When the crosshair finds something else first (a rack, a bed roll), step round it as a player would. A sleeping
  person shows no talk prompt, as in Skyrim.
- **Talking without aiming**: `-Console '<person ref>.activate player'` opens the conversation with that person
  wherever the camera points. A ref given as a form id that starts with a digit does not parse that way: send
  `prid <id>|activate player`. It stands in for E only: say so in the walk's notes each time, and the talk is seen
  only once someone at that place has also been opened by a walk-up and E.
- **Holding a person still**: `prid <id>|tai` stops that person's AI so he stays where he is put, but a person with
  his AI stopped cannot speak a reply: his topics grey as said, he answers with a generic line ("All right, then.")
  and the line's results never run. Turn his AI back on (`tai` again) before pressing E; to keep a wanderer near, put
  him by the player with `moveto player` and talk at once.
- **A person who will not talk**: when neither E nor the console opens a person who shows "Talk", read what holds
  them before calling it a fault: `sqv <quest>` on the place's arrival scene (`ARG_SC_<Place>_Arrival...`, in
  ArgoniaScenes.esp) and on the place talk quest `ARG_PlaceTalk` shows whether each runs and who fills its
  aliases. On a new game the opening quest (MN01) runs from stage 10; for a place walk (not a quest walk) the
  console may end it before talk is read (`setstage arg_mn01 90`, its freed ending), said in the walk's notes.
- **Locked doors and chests**: E on a locked door opens the lockpicking screen and can take the HUD and activation away
  for the rest of the session. Unlock it by console first (`<door ref>.unlock`), then press E.
- **The animation panel**: Open Animation Replacer's window (a dark list of "Replacer Mods" on the left) takes every
  key while it is open, and only its X closes it: `-Mouse 'pick,857,29'` on a 1920-wide screen (the still is scaled
  to 1280 wide, so multiply a still's pixel by 1.5).
- **Move**: `-Console 'coc ANWReedSillWeir'` travels to a place. The cell names are listed in
  `out/newworld/plugin/map/teleports.md`. The plugin's command
  `-Cmd 'pos=x,y,z|drop=1|angle=pitch,heading|view=first' -Wait` moves the player, puts them on the surface under the
  point and turns them. `-Wait` returns only after the game has finished loading and the player has stood still for
  a second. `pos` moves the player within the cell they are in: sent from inside a room with outdoor coordinates,
  it drops them into that room's void. To go outdoors from a room, first move to a person or thing that stands
  outdoors (`-Console 'player.moveto <ref>'`, `prid <id>|...` style for an id that starts with a digit), then send
  `pos`.
- **Look**: `python3 -m tools.ingame.look <place> <from> <at>` stands the player at one point, turns them towards
  another point and takes a still. A point with no height is stood on the place's own ground there (or the water's
  top), never dropped from the sky. Put `--` before points that start with a minus sign. To look at a thing, give
  `stand` as the first point (`look <place> stand <ref>`): the player stands where the studio's `look <place> stand
  --for <ref>` chooses, on walked ground with the thing in sight, never at an offset picked by hand (an offset stands
  in a channel or behind a tent wall). Take each look twice, from two angles.
- **Set the hour**: `-Cmd 'hour=22' -Wait` sets the game's hour. Wait about 20 seconds and take the still again,
  because the sky changes slowly. Read the hour on every still's caption: it can jump hours between two stills
  (after a stalled call or a long load), so set it again before any read that depends on it.
- **A key left held**: a hand call stopped part-way can leave a movement key down, and the player then runs on by
  themselves. Read the position on two stills a few seconds apart; if it moves while no key is sent, tap that key
  (`-Keys W`) and read twice again. Never stop a hand call that is mid-move; let it finish.
- **Try a door, a person, a sign or a bed as a player would**: walk up to it with short steps (`-Keys 'W:0.3'`), and
  turn by a small angle to aim the crosshair at it (`-Mouse '40,0'` turns a little right, `'-40,0'` a little left,
  `'0,30'` a little down). The still is a grab of the screen, so it shows the game's prompt under the crosshair.
  Read the prompt's words, for example "Open", "Locked (Expert)", "Requires Key", "Talk", the sign's name or
  "Sleep". Then press the activate key (`-Keys E`) and take the still again. Say what happened: you went in (the
  caption's cell changed), a conversation or a menu opened, or nothing changed.
- **Read a lock and an owner**: this is a second source beside the try above, never a replacement for it. Open the console, pick the door or chest with `-Mouse 'pick,x,y'`, then send
  `-Cmd 'ref=selected' -Wait`. To read a thing whose form id you know, send `-Cmd 'ref=<hex id>'` instead. From then
  on every caption shows that thing's lock (unlocked, novice, apprentice, adept, expert, or "master or needs a key"),
  its owner, and the owner of the cell it stands in.

The caption has three lines:

1. Where the player stands: the position, the cell, the facing, the hour, the weather, and first or third person.
2. What the eye cannot see: the music that is playing (its music type), the cell's own music type, its acoustic
   space, the cell's owner, and the chosen thing's lock and owner.
3. A red REFUSED line, when the still cannot be trusted. That happens when the camera is inside something, when it
   is pressed against the player's body, while the world is still loading, or while a menu or the console is open.
   Fix the cause and take the still again.

Music: the caption names which music is playing, so the walker can judge from it whether town music comes on, or
whether eerie music plays indoors. Nothing on the machine records sound, so how the music and the soundscape sound
can be judged only by the owner.

## The walk sheet

A walk checks many items in one loaded game. Before the walk, the walker lists the items and plans the order to
visit them in. It visits each item, captures it and judges it, and writes one row per item:

| Column | What goes in it |
|---|---|
| item | the owner's item, with its issue and number |
| where | the place and the spot: the landmark, and the side of it |
| hour | the game hour of the look |
| what was looked at | the thing judged, and from where |
| capture | the still's path, or more than one |
| verdict | delivered, partly or not |
| what is wrong | in plain words: what the walker saw, and where. Empty when the item was delivered |
| walker's impression | how the place feels to walk through: its mood, its life, whether it is believable. Marked as the walker's impression |

An item that only the owner can judge, such as how something sounds, gets the verdict "owner only" and the reason.

The stills of a room or a place go to an `inspector` agent before the lead sees them (its brief: the stills, one line
naming the kind of place, the path for its reading). It cuts each still into enlarged tiles
(`python -m tools.places look tiles <still>`), opens every tile and writes a table per tile: thing, what it rests on
or hangs from, fault. Its tables go with the walk sheet, one file per room, beside the capture column's paths; a
room with no tables is not handed over.

## Faults, their origins and churn

Each fault is a row of the place's ledger, `newworld/places/<place>/walk-faults.jsonl`, kept by `python3 -m
tools.ingame.faults` (its help lists every verb). A row's origin says where the fault came from:

| Origin | Meaning | Evidence `faults propose` reads |
|---|---|---|
| regression | a change since the place's previous walk made it | a ref added, moved, turned, re-based, re-scaled or deleted, a world ref cleared or put back, or (for a fault of the ground) a paint stroke, in the window between the previous walk's last still and this still, in the still's view (its tile's column if named) within 43 m, or named by the row or the still's pointer; the commit, and the row that commit (or its studio save) says it cures |
| missed | there at the previous walk too, and unseen | nothing in view changed; the previous walk's still from the same spot (within 9 m and 40 degrees) and the rows it gave |
| new-scope | a new requirement | an owner ruling dated since the previous walk that shares three or more content words with the fault |

Only changes inside the build the walk saw count: a walk's record (`newworld/places/walks.jsonl`) holds the plugin
hash on the play machine and the tree's hash, or the commit its plugin was built from (`built_from`). A cure that did
not hold is the state `reopened`, never a new row. A walk that saw an older build is voided with `faults void-walk
<day> --build <commit> --why`: a seen or reopened judgement stands only where the row's cure commit is an ancestor of
the build; the others stay in the log marked void and no longer set the row's state, and the walk's new rows are
flagged for a retake.

A retake is walked by hand: a row's recorded stands (`faults retakes`) are where the walking agent starts. It makes
each move itself with `hand.sh`, looks at each still as it comes, and moves again (another side, nearer, lower,
another hour) until it can judge the thing in 3D. A planned stand from files is only a starting point and proves
nothing by itself; no step takes stills in bulk without an agent looking between them.

`faults churn [--json]` reports per place and walk round, and in total: rows found by origin, cures landed before
the round, cures seen holding, cures reopened, the regression rate (regressions per cure landed), the hold rate
(seen / (seen + reopened)) and net progress (seen minus rows found and reopened in the round). The verdict, by fixed
thresholds:

| Verdict | When |
|---|---|
| first walk | no cures landed before the round |
| circling | one or more regressions, and at least one per four cures landed: its own cures make its faults |
| churning | not circling, and net progress is zero or less: it opens as many as it closes |
| progressing | net progress above zero, and not circling |
| build not proven | the walk's record lacks the plugin and tree hashes, or the walk is void: not judged, not counted |

A place churning or circling gets no more cures of the same kind: the lead reads its regression rows with the commits
that made them and changes the method before the next round.

## The bench: a room or a place's outside in the real engine

The bench shows a changed room or exterior in the running game with its real light, fire and shaders, for a look
by hand. It is never checked and never the owner's: every one of his cards lays the checked places plugin back, and
a card that finds a bench game running closes it first.

1. Gather every room and exterior changed since the last bench, and show them in one session. The machine stays up
   for the whole session and stops itself when idle; `run.sh streaming` must say idle or stopped.
2. Lay a bench plugin once: `infra/gpu-box/bench_deploy.sh <place> [--room <space> ...] [--tree <worktree>]
   [--coc <cell>]`. It plans only the named rooms (the whole place, without navmesh, when a room is new), swaps the
   plugin, starts the game with the hand plugin and enters the cell. A room's cell is `ANP_<space>`; the place's
   marker is `ANW<Place>`. Rooms on a lane's branch are benched with `--tree` set to that lane's worktree; the
   plugin is then planned and written by that worktree's own tools, so a base only the lane has added is known. The
   start enters the cell itself, as the deploy's start proof does, and turns on god mode.
3. For each change after that, `bench_deploy.sh <place> --live [--tree <worktree>]`. The hand plugin moves, turns,
   rescales, deletes, adds and swaps refs in the running game, then takes one still. It prints anything a live change
   cannot show: a new room, a door pair, a record's own fields such as a light's, land, navmesh, people, or a ref added
   live and changed again. Those need step 2 again. With `--reload` the game keeps running: the player goes out to
   the test cell qasmoke, the engine reloads the plugin (`fcf`, then `hlp ArgoniaNWPlaces`), and the player enters
   the cell again. Reloading with one of our cells loaded crashes the game. A reload also restarts the plugin's
   quests.
4. In each room, first the cold look from at least three views: the door, the opposite corner, and the hearth or
   counter close up. Read each as if you had never seen the room and say what is literally in it. Read the six
   enlarged tiles saved beside every still (`<still>-t1.jpg` to `-t6.jpg`), because small faults hide at the size of
   the whole picture. Then answer the questions of [reviewers-sheet](reviewers-sheet.md) that are marked for the game,
   one still each. Where a door or a bed is tried, the still shows the prompt the HUD gives.
   A still of place files that are not committed carries a red "TEST CHANGES IN THIS STILL" line. A test change is
   always undone before the session ends.
5. End the session with `bench_deploy.sh --restore`, which lays the checked plugin back, then `run.sh stop`.

## What breaks

- A save is refused while a talk is pending (a force-greet current from afar) or a fight is on beside the player;
  the walk's saves are made by `walklist` (place-walk, "A session survives a crash"), and a refused one is read for that
  state, the cause stepped away from and the save made again. A refusal with neither is a fault for quest-build.
- A `coc` from an interior straight to an exterior can stop the world from loading. Go through a door instead.
- Placing the player by command can put them inside a mesh. The REFUSED line says so. Step out and take the still
  again.
- A "Survival Mode?" box appears the first time a game stands outside with fighting controls on, and it closes the
  console. A new game started by our opening never shows it (the opening answers it off); a game reached from the
  main menu by `coc` does. Answer No: Tab moves the choice to No, then Enter. Enter alone answers Yes.
- Leave the crash-prone steps for last: Helstrom (heavy), travel to the island worldspaces, and `coc` into an
  interior.
