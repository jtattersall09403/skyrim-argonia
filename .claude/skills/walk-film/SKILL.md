---
name: walk-film
description: The film of a walk session in the game and the owner's showcase - recorded for the whole session, marked by place and quest, captioned as the walker goes, cut into one film per place and per quest, checked and handed to the lead. Use before the first move of any walk session (place-walk, quest-build's walk), when a film is cut, owed or unfit, and when a showcase is filmed.
---

# The walk's film

Part of the walk in the game ([place-walk](../place-walk/SKILL.md), for a place's cards and a quest's): place-walk owns
what is walked and judged, this page how it is filmed.

## One session, one film

The session is filmed whole: `python3 -m tools.ingame.walkfilm start --session --hours N` once the game is loaded (N is the round's length in hours,
sized from its cards; the disk room asked on each machine is N hours at the rate of past session recordings, twice over, and
a refusal says the number: lower N to the real length; default 8), before the
first move, and `walkfilm stop` at the end. The game is never closed inside a session: a fresh new game is taken from
the game's own menu, so the recording runs on; if `walkfilm status` says the recorder stopped, `walkfilm start --session --continue` starts its next part at once and the cut
joins the parts; it continues only a session begun on the play machine's present update, and after a newer update it
starts a session of its own, so one film is one walk. Every `hand.sh` move is logged by itself, and each `walklist begin`
marks the card's place or quest as a chapter; a place entered with no card begun is marked with `walkfilm mark
<place>` (a quest with `--quest <code>`). A mark stands until the next one, wherever the stills are taken, so each place
walked on to is marked as it is entered; the cut says which stills lie nearest another place. At each stand and each verdict the walker runs `python3 -m
tools.ingame.walkfilm note "<text>"`: one or two plain sentences for a viewer who knows nothing of the project,
saying what is being checked, what is seen and what is concluded (no ids, file names or tool names). A note is
written after its stills are read cold, while the walker is still at the view, and says only what those frames show
(the film puts a `--look` note over the view just before it when the next console move begins within a second of it,
and any other note over the view after it): the cure that was meant, a record or a
check's pass is never a caption, and a frame that shows a fault has the fault said, whatever the walk set out to
confirm. `walkfilm status` reads the recording's size and length on the play machine while it runs, and says whether
sound is being captured. `walkfilm stop` ends it and fetches the recording; that is the walker's last step. The
cut then runs by itself as a job (`film-cut-<session>`, every part joined): one film per place and per quest (each
caption's shot kept from its note to the next, everything uncaptioned dropped,
about 8 MiB each), with a chapter for each card begun in it. Every place and quest the session filmed on purpose (a
`walklist begin`, a `walkfilm mark`, a start naming it) gets its film from this session, replacing its last one
(`walkfilm index`): one film per place and per quest, always the most recent; only a place the stills alone found the
walker passing through keeps its older film. The cut's log warns of each place with a card in the walk and no chapter
begun or marked, with the command that keeps its film (`walkfilm cut <session> --only <place>`), run before
`inspected`, or the film its footage is in, when an earlier mark still stood. Each film is copied into the progress
dashboard's film folder with the date it was filmed (a quest's, `quest-<code>`, shows in the "Quest walks" group and
on the Atlas page of the place the quest starts in), and the lead woken with the films that changed to publish and each film's contact sheets (a frame every
four seconds, nine to a sheet: `walkfilm sheets <film>`). The lead gives each place's sheets to an `inspector` with
no brief but the kind of place; its findings, with their film times, go to the owners of the cards they belong to,
never new cards by themselves, and onto the later list where no card holds them and no player is stopped. A session left uncut (a crash, a stop cut off) is
cut by the next `walkfilm start --session`. `walkfilm owed [<session>]` lists each place and quest the session filmed
with no film from it (exit 1 while any; the tick's readings print it); `walkfilm inspected <session>`, run after the
inspectors' read, deletes the raw recording only when nothing is owed, or with `--discard "<why>"` (an uncut session
too, when it was at no place and no quest, as one that crashed at the menu), written to the session's log, and a session with that reason in its log owes no film (`owed` prints the reason and exits 0): run
`inspected` before the raw recording goes, so a film that can never be cut is never left owed. Nothing about the films is left for the walker to remember.

## Faults and forcings on the film

- A fault that does not block: `python3 -m tools.ingame.walkfilm fault "<what>"`, and the walk goes on.
- A fault that blocks: `walkfilm fault "<what>" --blocking`; then each console line that passes it is written down
  with the state it set (`walkfilm forced "<line>" --why "<the block>" --state "<the state>"`).
- At a quest's last stage: `walkfilm end`.

## A film the owner can follow

A caption opens a shot: each `walkfilm note` keeps the film from a second before it until the walker's next note
(or the next card; the last runs 12 s past its note), with the caption on screen throughout, and every second with
no caption falls out of the film. Inside a shot the cut leaves out by itself every console use of the walk's tools
(`hand.sh -Console`, the console key, and every tool that goes through `hand.sh`: doors, waits, `walk_ready.sh`) to a
settle after it, every still the console shows, and every span marked `walkfilm cut-out start "<why>"` to
`cut-out end`, and every dead frame (a view that does not change while the walker thinks, waits or loads) past each
caption's reading time. What it keeps: movement and action, talk whole for as long as a conversation or a trade
window is on screen, still or not, and a look: a note made with `--look` holds its still view on the thing under check
for its reading time and four seconds more. A caption whose shot opens on a console move, or said while one runs or settles, is read on the view the move
lands on; a caption whose picture is all cut out is in no film, and the cut warns of it with the time it was said. Captions are drawn at the top of the frame, clear of the game's
subtitles, dialogue menu and trade window. A check is the run of captions from one `walklist begin` or console
move to the next: the cut keeps each check whole or leaves it out whole, never part of one, and a film over its size
leaves out whole checks and says which in `film.json`. `walkfilm stop` prints each shot's seconds kept and seconds the
view moves, says a shot over 60 s (caption again where the view changes), fails a shot whose caption says an
approach and whose view barely moves, and writes all of it into the film's `film.json`. So the walker, filming for a
viewer who knows nothing of the project:
- Films each check whole, from its first caption to its verdict, captioning every step of it, so the film never
  says "in we go" and cuts to another check; only idle, console and staring-at-a-wall stretches fall out. The check
  runs without a break (the opening caption, the approach, the act and its result) with no console move inside it (a
  console move ends it). Fewer checks shown whole beat bits of many: a check it will not show whole it leaves
  uncaptioned.
- Writes a note at each view it wants in the film, once the view is settled and framed: the cell loaded, true first
  person, nothing pressed on the lens; then does on camera what the note says, and writes the next note when the view
  changes to the next thing. A stretch it does not want in the film it does not caption, or marks as a cut-out.
- Opens each card on a framed view of its own place from a few paces off, captioned; walks the approach on foot,
  holding the movement key (`hand.sh <label> -Keys 'W:3'`) and turning by the mouse, never by a console jump, so the
  film shows the walk; the act last. A position set by console (`pos=`, `coc`) is a jump the film cannot show as a
  walk: it brings the walker to a few paces off, captioned only once the view is framed.
- Reads the still after every move. A frame pressed on a trunk, post, wall or door leaf, or taken at plank or ankle
  height, is stepped back from and framed again before it is captioned; no tool finds such a frame reliably, so the
  walker's eye and the inspector's read of the cut are what keep it out.
- Films a door from a few paces back with its frame in view, then through it. The lens is never on the leaf.
- Captions name only what the frame shows. A caption said by mistake is taken out with its span as a cut-out; a
  cut-out never covers a fault.
- Distances in notes and captions are written as `python3 -m tools.game_units <units>` prints them: units with
  their metres beside them.
- The free camera is never used. A wide or high view is reached on foot, or by a console move to a spot a player
  can stand on, and taken in first person.
- A showcase for the owner (`walkfilm start <id> --showcase`, 1080p at 30 fps) follows the same rules. Its shot list
  gives each shot's place, hour and weather (set by console inside a cut-out), what is played in it (a conversation
  whole, a trade with its wares on screen, walking, sneaking, a fight), and each caption sits beside the line of the
  place record or quest it comes from; a still view on the thing under check is captioned with `--look`. A wrongly hung
  sign or a known fault is never framed. Menus stay in the film; a shot that shows one is captioned with
  `note --shows barter|training|talk|book|container`, and the cut checks the stills of its moves show that menu (the
  hand plugin's `menus` once its build reports them; until then the walker reads the menu on its still): a training window captioned as buying is retaken. A filmed move that leaves a menu open has
  its pointer pushed into the corner by `hand.sh` itself. Before the film is cut, `walkfilm framecheck <walk>` puts
  the planned cut on numbered sheets (a frame every 2 s); an `inspector` with no brief marks each frame whose lens is
  on a wall, a body or the ground into `framecheck/bad.txt`, and `walkfilm cut <walk>` drops those spans, folds a
  caption left with no footage into the next, and writes into `film.json` the seconds kept and moving, the pieces
  planned and the frames marked, and `fit` with every reason it is not (no eye-check read, a shot failing its report,
  a menu not shown). A film is shown to the owner only when `fit` is true; an inspector reading the cut a frame every
  8 s is the last look.
