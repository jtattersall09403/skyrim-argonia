# How a dungeon's squares, things and people are written

The paper game is a designed dungeon played in words on a phone, with Claude as the dungeon master. **It stands in for Skyrim, and not for a tabletop game.** Only what Skyrim's engine and our combat mods could show on the screen may be in the file: read "Only what our game can do" and "The player can come at any time, with anything" in section 1 of [the guide](../../../../docs/design/dungeon-design.md) before you write a word. The player types whatever they'd do. Four things share the work:

- **The program** (`core.js`) holds the truth: where everything is, what can be seen from where, time, noise, climbing, falls, health, patrols. It never forgets and never lets anybody off.
- **The referee** (Claude) reads the player's words, knows the design of the rooms round the player, and gives the program steps to carry out.
- **The narrator** (Claude) tells what happened. It is given only what the character can perceive, so it can't give anything away.
- **The page** (`view.js`) draws the map as it's explored, the room from above, and a side view.

You write one file, `<name>.js`, from your finished design. Everything in your design has to be in it, because the referee knows nothing else about the dungeon. You write facts, not a script: the player will try things you never thought of, and the referee can only be fair about them if your `truth` says how things really work.

```js
var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
Paper.dungeon({
  id: "forty-doors", name: "Forty Doors", kind: "Plain", band: "D3",
  intro: "What somebody would know who has just walked up to it. If a quest sends them: which quest, which one in its line, and only what that line has already told them. Nothing about what they own, have done or have been told elsewhere. Two to four sentences. No spoilers.",
  truth: "...",               // about the whole place: 200 to 500 words. See below
  start: { map: "up", at: [26, 10], face: "W" },
  items: { taper: { name: "A wax taper", look: "Half burnt." } },
  items_at_start: { torch: 1 },
  vars: { rent: 0 },
  maps: { up: { ... }, low: { ... } },
  things: [ ... ], foes: [ ... ], zones: [ ... ], hazards: [ ... ],
  rules(g) { ... }            // what the program does by itself
});
```

## Maps

One square is a metre. `x` runs east, `y` runs south, both from 0. Floors that lie over each other are separate maps. A shaft or a tower whose stair winds over itself is cut into maps by height; link them with stairs.

```js
up: { name: "The upper street", light: .1, ceil: 3,
  tiles: `
########
#..~~..#
#..12..#
########`,
  legend: { "~": { h: -3, pool: "well", say: "water" }, 1: { h: .5 }, 2: { h: 1, say: "stairs" }, T: { h: 0, wall: 1, see: 1, say: "iron bars" } },
  pools: [{ id: "well", level: -.4 }],
  rooms: [{ id: "lane", name: "The painted street", x: 2, y: 7, w: 4, h: 26, ceil: 3, light: .1, look: "...", truth: "..." }],
  details: [{ at: [4, 9], near: 5, text: "the paving here is worn into a dip down the middle" }] }
```

- `#` is solid, a space is nothing at all (nobody can be there), `.` is floor at height 0. Everything else is in `legend`: `h` floor height in metres, `wall` solid, `see` can be seen through, `pool`, `noclimb`, `loud` underfoot, `light`, `ceil` height of the roof over that floor, `say` a word for the referee.
- A step up of 0.6 m or less is walked. More is climbed, and the program takes the stamina. A drop of more than 1 m is a fall; over 4 m it hurts. An open pit is a square with a low `h`. A hole that drops to another map is a zone whose rule calls `g.tele`.
- A room is a rectangle (the first one that covers a square counts, so put a small room before the big one round it). **Every square a player can stand on needs a room.**
- `light` runs 0 to 1. Below 0.06 nothing is seen beyond 3 metres without a lamp. A thing with `light: 6` lights 6 metres round it.

### What a room says

- **`look`** is told when they first come in, by the narrator in its own words. Give what an eye takes in at once: shape, size in metres, height, where the ways on are by compass and by how they look, what stands out, light, sound, smell. Facts only, no meanings. 40 to 100 words. Never mention what can't be seen from the way in, or anything hidden.
- **`truth`** is for the referee only: everything true of the room, from your design. How each thing works in numbers and in cause and effect, what happens when and to whom, what each thing shows when it's looked at closely, what's hidden and what finds it, what every clever idea you can think of would do, what kills and how. 100 to 500 words. Say which parts "the program does by itself". Never "the player should".
- **`now: g => "..."`** (optional, on a room and on the dungeon itself) gives plain facts that are true to the eye or ear at this moment: what's lit, what stands open, how high the water is, whether the roar is on. The narrator gets it every turn and it wins over `look`. Anything the player can change belongs here and not in `look`. Only what can be perceived from where they are.
- When your own rule stops a walk or does harm, push a line that says what did it.
- **`details`** are small ordinary things an eye may pass over, told in passing once they're in sight and within `near` metres. This is where the sign of a trap goes: write it as a plain fact, exactly like the others. **For each one that matters write at least four that don't**, in rooms with and without traps, or the player will learn that a detail means danger. `when: "var"` and `unless: "var"` make one depend on a variable.

### The dungeon's own truth

What the place was and what happened (so that people and finds agree), the one habit or rule it teaches with its exact numbers, how light and noise work here, what's true of every creature of a kind, the ways out, and what counts as finished. The referee gets this every turn, with the truth of the rooms within 7 metres, and nothing else.

## Things

```js
{ id: "door3", kind: "door", map: "up", at: [1, 14], turn: 90, name: "A green front door", seen: "a brass knocker, a clay lamp beside it", look: "A small fish is cut in the doorpost at knee height.", truth: "Opens and shuts from both sides in half a second. A giant breaks it in three blows, six seconds." }
```

- `kind`: door, gate, lever, wheel, chain, rope, plate, wire, chest, barrel, crate, table, chair, bed, pillar, block, coffin, statue, lamp, torch, fire, body, note, book, key, item, ore, ladder, bridge, altar, root, stone, pot, curtain, web, cart, mirror, bell, crystal, plant, bones, rug, shelf, spout, stairs, box, cyl, ball, mark, person. The kind only sets its size and how it's drawn; `size: [wide, deep, high]` changes it.
- `name` is what anybody would call it on sight ("An iron lever", never "The flood control"). `seen` is what's visible from a few metres. `look` is what's found close to. `truth` is for the referee.
- `turn` degrees (a door in a west or east wall is 90). `up` metres above the floor. `z` height above the map's zero, where it isn't on the floor. `solid`, `stand` (it can be stood on), `heavy` (it holds a plate down), `clear` (seen through), `big` (told from far off), `glow` (seen in the dark), `light`, `life` (blows to break it), `hidden` (not there yet), `faint` (there, but never told or drawn: use it with a detail for a tripwire).
- `item` is what's taken with "take". `read` is text shown whole. `lock: "key-item"`, `locked: "what it says"`, `barred: "what it says"`. `to: { map, at, face }` makes stairs or a ladder that "use" goes through. Doors open and shut without any rule. `kills` on a gate: what it says when it comes down on somebody.

## Creatures and people

```js
{ id: "land", map: "low", at: [38, 18], face: "W", name: "A spider the size of a cart", look: "Legs as long as a man is tall, grey hair on the joints, one front leg missing its last part.", band: "spiders", state: "asleep", life: 14, speed: 4.3, pace: 1.2, see: 12, hear: 1.5,
  sight: "Something very large is folded up on the long table.", truth: "...stages, what wakes her, what she can't do...",
  patrol: [{ at: [20, 30], wait: 4, face: "N" }],
  moves: [{ id: "lunge", tell: "She rocks back until her belly touches the floor, front legs drawn in.", hears: "Hard feet scrape on stone, close.", does: "Springs straight forward 6 metres, fangs first.", beats: "Stepping or rolling to either side as she leaves the ground, or having anything waist high between you. Going back is the worst: she covers more ground than you.", dmg: "heavy", reach: 7, min: 2, opening: 3, stage: [1, 2] }] }
```

- **Every move is an attack that this body really has in our game.** People strike, strike heavily, sweep, strike several times in a row, bash, shoot, cast and drink. A creature has the attacks listed for its body in section 7 of `docs/research/dungeon-design/v2/skyrim-measured.md`; put the name in `anim`. Nothing grabs, hooks, trips, wrestles or pulls a shield away. What a move does is harm and perhaps a stagger. What beats it is one or more of: out of reach, a roll or a step to a side, in close, a block, a parry, something solid between, height.
- `tell` is one short sentence, at most twenty words: what the whole body and the weapon do, as it'd be seen from three metres off.
- `look` must be enough to plan a fight by: size against a person, build, what it wears and where it's bare, weapon and how long it is, how it stands and moves, any limp or habit.
- `life` is counted in turns that go well, each of which stands for about four blows in the game: 2 for an ordinary enemy, 4 for a strong one or a miniboss, 8 for a lesser boss, 6 for each stage of a major boss (that is the fight table in `docs/design/danger.md`, the same for all three players, since those who hit harder hit less often). Something meant to fall at once has 1. `state`: still, patrol, asleep, hid (not there until a rule wakes it). `friend: true` for people who don't attack; put how they talk and all they know, and what they'd hold back, in `truth`.
- **Every move** has a `tell` that shows the body and never the answer; `does`; `beats` (what works, what half works, what is worst, and what the room can do about it); `dmg` ordinary, heavy, or a number of heavy blows; `reach` and `min` metres; `opening`, how many blows can be landed after it's beaten; `then` the id of a move that always follows; `stage`; `once`; `often` (1 is usual). `kills` is what's said when it kills. The program picks the next move among those that reach. Give an ordinary enemy three or four, a boss four or five a stage. For a boss, a rule changes the stage: `g.on("hurt", "land", (n) => ...)`, or `foe.stage`.
- The program walks, hunts, hears, sees, loses and forgets by itself from `see`, `hear` (1 is a person), `wide` (degrees each side), `blind`, `deaf`, `speed`, `gives_up` seconds, `band` (its friends within `shout` metres come), `stays` (won't follow through stairs), `fly` metres up, `swims`, `water` (can't leave it), `holds` (never moves from its spot).

## Zones, hazards, rules

- `zones: [{ id, map, area: [x, y, w, h], ground: true, weight: true }]`: `enter`, `leave`, and with `weight` also `press` and `release`.
- `hazards: [{ id, map, area, every, first, on, share, kills, how, say, from, high }]`: something that strikes an area every so many seconds: darts, blades, a falling thing. `share` of the band's trap harm. `from` is the side it comes from, so that cover stops it.
- `rules(g)`: `g.on(event, id, fn)`. Events: `use look hit shoot take give` on a thing or a creature; `enter leave press release` on a zone; `room` on a room's id; `dead hurt beaten spotted lost struck answered` on a creature; `opened shut broken arrive` on a thing; `filled` on a pool; `timer` on a name; `start tick rest fell`. A handler that returns `false` lets the usual thing happen too.
- What a rule can do: `g.say hear ask read`, `g.open shut move gone show set`, `g.fill hazard dim setTiles`, `g.wake calm send place`, `g.give drop holds`, `g.after(sec, "name", arg)`, `g.trap(how, share)`, `g.hurt`, `g.noise`, `g.tele(map, at, face)`, `g.win(text)`, and `g.v` for variables, which are saved. **Keep nothing in a variable of your own**: only `g.v` and `g.set` survive a reload.
- Write a rule for whatever must be exact and the same every time: water, gates, timers, traps, plates, the boss's stages, the way out, the win. Leave to `truth` what is a matter of sense. Where both could do a thing, say in `truth` that the program does it.
- What `say` tells is what the character perceives, in the third person or as a plain fact, and never what it means.

## The page and its map (`pages/<kind>.js`)

The words, floors, stairs, numbered places and pictures that the owner sees are in a second file with the same name. Both are in the dungeon's own folder, `newworld/sources/dungeons/<place id>/`, and its card names them as `page` (`tools/newworld/design_pages/dungeon_pages.py` says how). The first five dungeons' files are where their cards say. Copy the shape of one that's there. `floors` go from the highest to the lowest, each made of `parts` (a map, its offset so that the floors lie over one another, and the heights `lo` to `hi` that belong to it). `tools/tests/test_paper_play.py` fails if a numbered place, stair, guard or label isn't on a floor that the page draws. The text keeps the writing rules, and explains every person and thing where it first comes up.

A place's `then` is what comes next. It waits with the answer if there is one, and otherwise follows `text`. A link (`{ t, after }`) or a label (`[map, at, text, { after }]`) that gives a puzzle away names the puzzle's place in `after`, and the map shows it once the reader is past that place or looking at its answer. A thing or a creature in the map file takes `after` in the same way, and `until` for what's gone by then. A link's `back` is what it says at its far end, where `t` would be wrong or would be printed twice.

A place's `next` is how somebody gets from it to the next number: what they do, then which way they walk. Every place but the last has one. The viewer prints it under "To get to 7, The upper gallery", inside the answer when there is one.

**When something big moves,** the page has `states`, one for each place where it stops, in the order they're met: `{ low: { pool: { well: -18 } }, high: {...} }`, where `pool` is the level of each pool then. A place's `him` says which one it is in, or several in a row when the player moves it there (`["low", "high"]`). A picture's own `him` is for what it shows. The viewer draws a floor from the map called `<map>@<state>` where there is one. A floor that moves has its `h` and `deep` given for each state. A thing, a creature, a link and a label take `him` too, for when they're only there or only open in some of them. `side` is the picture of the building from the side: its `name`, `where` and `says` for the line under it, and `draw(state, floor)`. Floors with an `h` are put in order of height by the viewer. A map square may have its own colour (`tint`). Xal-Bok's page is the one to copy. Titles, floor names and the other labels say what somebody sees who hasn't solved anything yet.

`tools/newworld/dungeon_cards.py check` asks every page for a part headed "How it ends", a part headed "What you get" or "What you win", and, in a major dungeon, the words for each stage of its boss. The boss's place names them in `stages`: the words that each stage begins with in its `text`, `answer` or `then`, in order.

A numbered place that the player can leave out has `side`, which says what shows that there's somewhere to look. When a quest goes into the dungeon, a place also has `quest`, which says what it gives that quest. Both are described in [the paper playtest](../../../../docs/design/paper-playtest.md#a-dungeon-in-the-quest). The viewer doesn't show them.
