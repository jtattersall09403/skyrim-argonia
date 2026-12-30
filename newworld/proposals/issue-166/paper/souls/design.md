# The Vaults of Gemin

A Dark Souls level on paper, for Gemin (`gemin`) in Barsaebica. It's a proposal: no place record, quest or built thing has been changed. This is the second version, made after the first review ([rounds.md](rounds.md)).

**In a sentence.** The people who cut these vaults had no eyes, and nothing that lives in them now can see either, so each thing down here finds you in a way of its own, and you have to work out which.

| | |
|---|---|
| Kind | Dark Souls level |
| Danger band | Deadly (D4), for a player of about level 35 |
| Length | About an hour and a half with the deaths, over some 30 rooms on five levels and the way out |
| Deaths, very roughly | Fifteen, four or five of them to the last fight |
| Beds | One outside by the warden's mat, and one hidden on the third level |
| The one rule | **Nothing that lives here can see. Each kind knows you by one thing.** |
| The one change | You turn the falling water off. The roar and the hum that have been hiding you stop, everywhere, for good, and what was asleep under them wakes up |

**What our records say, all of it kept.** No lamp bracket on any of five levels. The Orma cut the vaults, and they were a people born without eyes. The Conclave of Baal stored tablets here, and a failed spell sank the place. Scholars drowned going back for the fragments. A visitor follows a drip across the first level, falling water across the second and a hum across the third. The fourth is flooded, with short dives from one dry landing to the next, and a stair goes over a sill to the fifth. Six giant centipedes live on the third and fifth levels, four slaughterfish on the fourth, and the largest centipede is coiled in the lowest vault. The Orma Shoes are in a niche on the third level. A chest, old tablets and a missing scholar's pack are at the bottom. Every level has a niche worn smooth by hands, and a warning is carved at the head of each stair.

**What's new here, to be agreed.**

- The drowned scholars get up and walk, on the second level only. The record lost its walking dead on 28 December, and the owner has since said that the dead can be here after all.
- Blind spiders on the first level, a leech on the climb and an old crocodile on the fourth.
- Two of the six centipedes are of a smaller, long-haired sort that sits in holes. The count is still six.
- Three diggers are living on the second level. A ruin-warden of Jal-Veesa, thought dead for nine years, is at the wheel. The missing scholar of Stormhold is alive, and is called Aurel Vant.
- The chest, the tablets and the pack are in a small room behind the vault's west wall, and not on its open floor, so that nobody can snatch them and run.

No quest goes to Gemin at present, so nothing depends on any of this. One row of `place_tie.jsonl`, for The Vault's Stone, still says otherwise and is out of date.

## 1. The seven answers

1. **What will somebody tell a friend?** "I turned the water off, and it went quiet, and then something the size of a barge came through the wall."
2. **The best moment** is in the sluice house, just after that. You stand still in a doorway for half a minute while the Old Listener eats seven dead people who made more noise than you did.
3. **From the door:** two dark slabs leaning together over a black slit. Inside there's no light but yours. The shape that's only here is the rail: a smooth stone rib along the left-hand wall, at the height of a resting hand, through every passage. All corners are round.
4. **The sound** is the level. A drip that keeps time, then a roar, then a hum you can feel in your teeth, then water close to your ears. It all stops when you turn the wheel, and from then on the loudest thing in Gemin is you.
5. **Who's in it, and what do they want?** Blind animals, who want to eat. The Conclave's drowned, who want to get to the end of the wall. Three diggers, who want what's at the bottom and want nobody else to have it. One scholar with a broken leg, who wants not to be eaten. And one old warden, who wants the water to keep running, and is right.
6. **The prize:** the Orma Shoes, in which a step makes no noise. Hush, a mace whose blows can hardly be heard. The tablet that teaches how to move in silence. Then glass armour, scrolls and gold in the Conclave's chest. You'd go back for the shoes.
7. **What does the player do here that they don't do elsewhere?** They ask of each new thing, "How does it know I'm here?"

## 2. Which cast, and why

The first version had 34 drowned scholars and hardly anything else for two levels. The review asked for living things. Then the owner said that the dead are a key part of what Argonia is and needn't be rare. So I had three casts to choose from.

| Cast | What's good | What's wrong |
|---|---|---|
| The first one: scholars on levels one and two, with a Lector and a drowned Keeper | It's this place's own story | One enemy for half the level, all beaten in one way: be quiet |
| All living things | Every level different | Nothing left of the people who drowned here, though the whole story is about them. And nothing in the fall hall for the Old Listener to eat |
| **Mixed: this one** | Five levels, five senses. The dead have one level, and it's the one where they fit best | More kinds of creature to build. All but one are bodies we already have |

**I chose the mixed one because the dead do a job in it that nothing living could.** Their ears are full of water. In the one place where you're free to make all the noise you like, you meet the one enemy that never cared about noise. They shuffle, and in the roar nobody hears it, not you, and not what's asleep below. When you stop the water, their feet are the loudest thing in Gemin, and they go on walking while it comes for them. A living animal would hide.

They're also the reason that the diggers are alive. The drowned can't work a door handle, so four people moved into the cells.

**What makes these dead Gemin's own.** They're drowned Argonians in Conclave robes, with eyes painted on their shut lids, because the Conclave admired the Orma. They walk one behind the other with a hand on the shoulder in front, reading the wall as the Orma did. Nobody raised them. Our lore says that an Argonian who drowns, or is badly buried, may get up as a bog blight, and `docs/design/ecology.md` gives the body for it. Nobody ever put these ones to rest.

**The Keeper is alive now, and it's better.** A dead man at the wheel was a monster. A living warden who has chained their own neck to it for nine years, because they know what sleeps under the noise, is somebody you wrong.

**The Lector is gone.** His scream was another noise, and there were enough.

## 3. The rule, in figures

**Who knows you by what.** The player's never told this list.

| Where | Who | Knows you by | Doesn't know | The answer |
|---|---|---|---|---|
| Level 1 | Blind spiders, 6 | **Hearing, through the web.** Any noise in the room shakes the threads. Off the web they hear badly and pat about with their front feet, to 2.4 m | Light. You, if you're still | Creep. Make the noise in the wrong place. Burn the web and take the consequences |
| Level 2 | The drowned, 11 | **Touch,** to about 1 m. Three lie in water and feel a splash | Any noise at all. Light | Know where they walk, and don't be there. Shut a door |
| Level 2 | The diggers, 3 | **Eyes and ears,** like anybody | What you do in the dark, if you put your light out | Doors, corners, and hitting the hand that gives the orders |
| Level 2 | The Keeper, 1 | **The chain,** and touch. Deaf and all but blind | You, when you're off the chain and not within arm's reach | The post |
| The climb | A giant leech, 1 | **Warmth** | Anything as cold as the water | Be where the water is |
| Level 3 | Runners, 4 | **Hearing, from the floor,** and feelers | Whatever the hum hides | Stay out of the still patches. Strike, then step |
| Level 4 | Slaughterfish 4, crocodile 1 | **Movement in water.** The crocodile only feels what climbs out near it | Anything on land | Slip in, don't jump. Get out at the corner |
| Level 5 | Sitters, 2 | **Moving air,** to 3.5 m, by long hairs. A flame's heat too | Every noise there is. The shoes are no use | Creep in the dark, or give them something else to bite, or go when the air moves |
| The vault | The Old Listener | **Hearing, everything, everywhere in the room,** best of all with its chin in a ring | Anything while it's rattling | Make it hear too much |

So quiet is the answer on two levels, useless on two, and turned inside out in the last room.

**How far a noise is heard.** All first figures. The blind hear about a quarter further than a person, and these are their distances.

| What you do | Heard from |
|---|---|
| Stand still, drink, open a bag | Not at all |
| Creep (0.67 metres a second) | 2 m |
| A burning torch, all the time | 3 m. A lantern makes no sound |
| Let yourself into water, or climb | 4 to 5 m |
| Walk (1.1) | 7 m |
| Run (5.3), jump, drop | 14 m or a little more |
| Any step on shed skin, shells or broken tablets | 14 m, whatever's on your feet |
| Strike, block, be struck, cast, loose an arrow in a fight; talk aloud | 20 m |
| Sprint (7.1) | 22 m |
| A clay rattle where it breaks | 25 m, for 2 seconds. **It can be thrown 22 m** |
| A burning torch thrown down | 11 m, for 25 seconds. **It can be thrown 14 m** |
| A hung ringing stone, or the hoist | 40 m |
| In the vault, where sound carries | A creep 4 m, a walk 16 m, anything louder everywhere |

**What hides you.**

| Where | Before you turn the wheel | After |
|---|---|---|
| The second level, the pool, the sluice house | The roar. Nothing's heard more than 3 m off but a ringing stone | Silence |
| The third level | The hum covers creeping, walking and running, and not blows, sprinting or rattles | Silence |
| Three patches in the organ hall, 4 m square | The hum cancels itself out there, and you're heard as usual | Nothing special |
| Everywhere else | Silence | Silence |

Where they can't hear you, you can't hear them.

**The dark.** Only the diggers, Vant and the two wardens can use their eyes, and the Keeper hardly can. In the dark you catch your foot every few metres if you walk or run, and that's heard at 14 m. Creeping, or a hand on the rail, is safe. A torch goes out in water. So does the lantern. Both can be lit again on the next landing, and nobody loses one for good, but you do every dive blind and by touch.

**What the shoes and Hush are for, and what they aren't.** With the shoes, creeping and walking are silent. With Hush, your blows are heard at 4 m. Together they'd have switched the rule off, so half of what comes after doesn't hear at all, or hears by other means:

- the shed skins, the shells and the broken tablets crash under any shoe;
- the fish and the crocodile feel water, and the sitters feel air;
- the Old Listener has its chin on the floor. A walk in the shoes reaches it at 8 m, and it feels Hush's blows in its own body.

What they do give is the organ hall on the way back, quiet work at the Old Listener's tail, and any other dungeon.

## 4. The research

**What I was looking for:** living things that find people without eyes, people who have learnt to be quiet, and rooms that do something to sound. "Summary" means that I read a search summary and not the page.

| Where it's from | What it does | What I took, or why not |
|---|---|---|
| **Skyrim, the Falmer** | Blind, and hunt by ear in lit glowing caves. A common complaint is that they still seem to see you (summary) | The complaint. Here each sense is set by hand, and a light held in front of a blind thing does nothing |
| **Skyrim, spiders and chaurus** | Drop from the roof, burst from a wall | Both ways of arriving. `skyrim-measured.md` counts them |
| **Skyrim, bone alarms and tripwires** | A noise you make by touching something | The threads, the cord on Tem's wrist and the bronze plates |
| **Zelda, the Molduga** in Breath of the Wild | A beast under the sand that hears footsteps. You stand on rock and throw a bomb for it to swallow ([zeldadungeon.net](https://www.zeldadungeon.net/wiki/Molduga), summary) | You choose where it bites. That's the sitters. Bombs were dropped, for being Zelda's |
| **Zelda, Dead Hand** in Ocarina of Time | It only shows itself when you let a hand take hold of you | Being held as a cost you choose. The roots do it, against your will |
| **Dark Souls, the Tomb of the Giants** | Real darkness, and big things that wait just outside your light | How far a light should reach: about 8 m. People tire of it because every stretch is the same, so here the dark means something different on each level |
| **Demon's Souls, the Old Hero** | A blind boss who hits where you last made a noise, and is lost if you're quiet (summary) | The start of the Old Listener. In that fight creeping alone solves it. Here it mustn't |
| **Resident Evil 4, the Garrador** | A blind man with claws who charges at noise. Bells in the room can be shot ([wiki](https://residentevil.fandom.com/wiki/Garradors), summary) | A thing in the room that makes noise for you. Ours is also what hurts it |
| **Minecraft, the Warden** | Feels vibrations, sniffs, gets angrier with each noise ([wiki](https://minecraft.fandom.com/wiki/Warden), summary) | Counting. Three crashes on the shells and it's awake before you get there |
| **The Last of Us, clickers** | Blind, listen in bursts. People complain when they walk past allies' noise and hear only the player (summary) | Everything makes noise here, and everything's heard, the dead included |
| **Metro Exodus, the Blind Ones** | They feel their way round you, close enough to touch, while you hold still (summary) | The runner in the moult passage |
| **A Quiet Place: The Road Ahead** | One rule, all game: be quiet. Reviews call it tiresome and repetitive (summary) | The warning for this whole level. It's why there are five senses and not one, and why the second level lets you shout |
| **Orb-weaving spiders** | The web works as an ear, and the spider hears sound in the air through it ([Cornell](https://news.cornell.edu), and PNAS 2022, summary) | The spiders of the first level, exactly |
| **Trapdoor spiders** | Trip lines round the burrow (Australian Museum, summary) | The single threads across the floor |
| **Assassin bugs** | Creep up on a spider while the wind shakes its web (National Geographic, summary) | Moving while something bigger covers it: the breathing hall |
| **A cave centipede that hangs from the roof and catches bats** (Molinari 2005, summary) | Holds on by its back legs and strikes at what flies past | The sitters |
| **Hairs that feel air,** on spiders and crickets (summary) | They tell a wasp's wings from the wind | The sitters again, and why a draught blinds them |
| **Sand scorpions** (PMC3403539, summary) | Work out where a step was from waves in the sand | The runners, who strike where you were |
| **Alligators' faces** (University of Washington, summary) | Domes on the jaw feel one drop fall | The crocodile at the landing |
| **Leeches** (PMC7569739, summary) | Come to warmth and to movement | The leech in the climb. The wet side's too cold for it to feel you |
| **Frogs that all stop** when something comes (summary) | Silence as an alarm | Dropped. Good, but the change already uses silence |
| **Monks' sign language** (medievalists.net, summary) | Whole houses that talk with their hands | The diggers, who live in a roar and have orders for everything |
| **Whispering galleries in an oval** ([HyperPhysics](http://hyperphysics.phy-astr.gsu.edu), summary) | Only somebody at one focus hears the other clearly | The rings. The first version had this wrong |
| **Our own study,** `stealth-changes.md` | 12 and 13, 15, 20 to 23: noises that cover you, noises that call | The roar, the hum and the thrown rattle |

**What I tried and dropped.** Leeches all over the fall hall (one enemy again, and nothing sad about it). Things that hang from the roof in a row. A single long animal feeling its way round the wall in place of the six dead: clever, but it's the third centipede. A lector whose scream calls the rest. A reader who has to be turned to face the wrong way. Walking up a dead body to reach a ledge. Winding the chain round the post three times. A fifth stone with a weight over the boss. A raft on rising water. Bats that answer noise. A door that opens to a sung note. A stone that plays back what you did. Echoes of your own steps at the other ring, for all of the fight. A creature that copies voices, which is good, and would be a level by itself.

## 5. How it's put together

**The route is a line that keeps crossing one shaft.** The Throat is a shaft 8 metres by 14 that goes through the second, third and fourth levels. A river comes in at its north end and falls 27 metres into the pool. You meet it from the west on the second level, from the south on the third, from underneath on the fourth, and then from behind the water. When you turn the wheel it's dry.

```text
outside 1 ─ stair 2 ─ reading room 3 ─ junction 4 ─ cleft 4b,4c ─ drip room 5 ─ stair ─ wall walk 7 ─ fall hall 8 ─ cells 10 ─ long stair
    ┆                      ║              │  └ bowl 4h ╌╌╌ sump 9 ╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┘  ║   ╎                          │
    ┆                  bar ║              └ desk hall 4g                        chimney ║   ╎ (over the edge)          pipe walk 11
    ┆                      ║                                                            ║   ╎                          │
    ┆              sorting room 6 ═══ hoist ═══ hoist foot 15 ── organ hall 12 ── Vant's ledge 13 (bed)                │
    ┆                                                              │  │  └ moult passage 14 ─ shoes                     │
    ┆                                                              │  └────────────────────────────────────────────────┘
    ┆             landing 18 ── dive ── landing 17 ── dive ── landing 16
    ┆                 │                    └── dive ── pool 19 ── climb 20 ── sluice house 21 ═══ bridge ═══ fall hall 8
    ┆         water gate (opens when the water drops)
    ┆                 │
    └╌╌ the old way up ╌╌ room behind the clay 27 ── vault 25 ── quiet walk ── tablet hall 24 ── shell road 23 ── clawed stair 22
```

A double line opens from the far side. A dotted line only goes one way.

**Short ways back.**

| | What it joins | How it opens |
|---|---|---|
| The hoist and the bar | The third level (15) to the sorting room (6) and the reading room (3) | Ride the hoist up from 15, and lift the bar on the inside of the door |
| The chimney | The hidden bed (13) to the wall walk (7) | Push the slab off the top, from below |
| The bridge | The sluice house (21) to the fall hall (8) | It comes out of the wall when you turn the wheel |
| The holes | The first level to the second, and the second to the fourth | Fall down one. The rotten bowl, or the edge in the fall hall, which skips the whole third level. You find it by dying to something else, and after that it's a choice |

**The ways that only go one way,** and why. On this band's stamina a climb has to be over 43 metres to stop everybody by height. None of these is, so they're all stopped by their shape.

| | Height | What stops a climb back |
|---|---|---|
| The edge in the fall hall, down to the third level and the pool | 14 and 27 m | The rock leans out over the shaft all round, by a metre and a half |
| The bowl's rotten floor, down to the sump | 16 m | It comes through the middle of a roof, 5 m from any wall |
| The hoist's shaft | 26 m | It's wider at the foot than at the top |
| The Old Listener's tunnel, from the fall hall to the vault | 42 m | It goes sheer within a few metres, and leans out |
| The old way up, from the pond | 57 m | The last bank leans out over the water, and the crust is 5 m up it |

**If somebody gets past one anyway,** with a potion or a spell, nothing breaks. Up the Throat they're in places they could walk to. Down the Old Listener's tunnel they're in the vault early, with it, and the clay's still shut. In at the top of the old way up they come down behind the clay with no way through it, and climb out again. The wheel, the Keeper and the Old Listener can't be got round from any side. The checker has played it with every one of these climbed.

**Where the lowest thing shows itself early.** The review asked for hints. There's a crack in the clay bank by the path, with something papery stirring in it. There's a hollow brown horn with a hook on it, as long as an arm, in the drip room: the tip of one leg. There's a round patch of pale clay in the fall hall, scratched from behind. And there's the Keeper's drawing: a long thing asleep under wavy lines, and the same thing standing up with no lines over it.

## 6. The rooms, one row each

| Room | Size, height | Shape | How you go through it | Light | What's round you | What's done there |
|---|---|---|---|---|---|---|
| 1 Path | 22 × 18, sky | A clearing | Across stones | Late afternoon | Wet grass, a black pond, a leaning bank | Look, sleep, listen to a warden |
| 2 Slit stair | 3 × 12 | Straight stair, down 6 | Down out of the daylight | Gone after two steps | Smooth stone, the rail begins | Find out how dark it is |
| 3 Reading room | 20 × 16, 5 | Oval dome | Straight over the middle, or anywhere but | Yours | A grey silk roof, dry frogs | Creep, or choose where they land |
| 4 Junction | 6 × 4, 3 | A knot of three ways | Stand still in it | Yours | Three sounds | Listen, and choose |
| 4b, 4c Cleft | 2 wide, 31 long, 11 | A crack, tall and thin, one corner | Single file, over big stones | Yours, and it doesn't reach the top | Rock close on both sides | Notice one stone |
| 4h Bowl | 8 across, 6 | Round, floor like a dish | Round the rim | Yours | A loud drip | Want the bag. Fall |
| 4g Desk hall | 12 × 12, 2.2 | Low, square, a wood of pillars | Between pillars, from thread to thread | Yours, cut up by pillars | Desks, thickening web, a funnel | Hunt something that's sitting still |
| 5 Drip room | 10 × 10, 4 | Round-cornered square | Rest | Yours | A root, a ringing stone, a niche | Find out what a rattle does |
| Stair to 7 | 3 × 18 | Down 11 | Treads worn like spoons | Yours | The roar comes up | Notice one tread |
| 6 Sorting room | 10 × 12, 4 | Square, with a shaft and tables | Out of a cage | Yours | Tablets tied up in silk | Fight round tables. Open the short way |
| 7 Wall walk | 3 × 17, 3 | Straight | One side is safe | Yours | Wet moss, noise | Unlearn the rail |
| 8 Fall hall | 20 × 20, 9 | A square ring round a hole | Round it, in step with the dead | Grey, from above | A river falling past | Time a crossing. Or jump |
| 9 Sump | 12 × 12, 7 | A flooded box, no floor-level door | Up a wall | Yours | Bodies in ankle-deep water | Get out slowly |
| 10 Cells | 12 × 3, four rooms 4 × 4 | A passage of doors | Door by door | A covered lamp in one | Swept floor, four pairs of boots | Fight people |
| Long stair | 3 × 23 | Down 14 | A breath | Yours | The roar fades, the hum begins | Rest |
| 11 Pipe walk | 17 × 3 | Straight, mouths at your knee | Past cold air | It blows out a low flame | Moss lying flat | Rest, and doubt it |
| 12 Organ hall | 30 × 16, 14 | A huge hall, two rows of pipes, one side open | Many ways, from pipe to pipe | Yours, seen by one man | Dust that jumps, and doesn't | Choose light or dark |
| 13 Vant's ledge | 6 × 5, 2.6 | A shelf 7 m up a wall | Climb | Yours | A bed, a row of rattles | Talk |
| 14 Moult passage and niche | 16 × 3, then 6 × 7 | Knee deep | Wade | Yours | Papery skins as long as boats | Take the shoes. Hold still |
| 15 Hoist foot | a passage 32 long, then 10 × 10, 5 | A shaft at the end of it | In a cage | Yours | Rusted wheel | Oil it, or run |
| 16 to 18 Landings | 10 × 8, 8 × 10, 10 × 12 | Islands of stone | In and out of water | Yours, relit each time | A white line on the walls | Choose where to get in and out |
| The dives | 10, 28 and 10 long | Flooded tubes | Swimming, blind | None | Fish, an air pocket, roots | Hold your nerve |
| 19 Pool | 15 × 22, 8 | The bottom of a shaft | Swim under a waterfall | Grey | White water | Be safe, up to the neck |
| 20 The climb | 2 × 2, 27 high | A slot, straight up | Climb | Grey | Water down one side | Time a leech, or take the cold side |
| 21 Sluice house | 10 × 10, 4 | A square with one side open on air | Round a post | Grey, through water | A chain, nine years of marks | Beat the Keeper. Turn the wheel. Stand still |
| 22 Clawed stair | 3 × 18 | Down 12 | Down | Yours | Scratches to the roof | Rest |
| 23 Shell road | 4 × 40, 3 | Straight, a kerb down one side | On a ledge a foot wide | A flame gives you away | Shells, three holes | Balance, then one jump |
| 24 Tablet hall | 26 × 20, 7 | Four lanes between hollow shelves | With the draught | The same | Rags that lift and fall | Wait for the air |
| Quiet walk | 36 and 14 long, 3 wide | One corner | Walk | Yours | Nothing at all | Not believe it |
| 25 Vault | 48 × 36, 18 | Oval, enormous | From ring to ring | Yours, 8 m of it | A bare floor, four hung stones | The Old Listener |
| 27 Behind the clay | 5 × 4 | A round den | In over fallen clay | Yours | Everything it ever dragged home | Collect |
| The old way up | 83 long, up 57 | A tunnel that gets narrower | Up through its skins | Daylight at the end | Its whole life, backwards | Leave |

**Read down the columns.** No two rooms running have the same shape. Straight passages come up five times, and each asks for something else: one side is safe, the air's cold, the floor's loud, only the edge is quiet, nothing happens. There are three stairs that only carry you, and all three are breaths. The cleft, the low hall and the bowl were three copies of one corridor in the first version.

## 7. The plan

All five levels and the way out, on squares of one metre, x to the east and y to the south. The page of squares comes from [make_plan.py](make_plan.py), which also writes [the plan for the checker](plan.json), [the squares as data](grid.json) and [a drawing](plan.svg).

`#` wall, `.` floor, `~` water, `v` open shaft, `=` stone shelf, `E` enemy, `H` hidden enemy, `T` trap, `W` something that works, `N` niche, `P` prize, `B` bed.

<!-- maps:start -->

**Outside and the first level, the drip** (floor -6 m)

```text
              1         2         3         4        (first column x = 2)
 -33           ########################
 -32           #................~~~~~~#
 -31           #................~~~~~~#
 -30           #................~~~~~~#
 -29           #................~~~~~~#
 -28           #................~~~~~~#
 -27           #................~~~W~~#
 -26           #......................#
 -25           #......................#
 -24           #......................#
 -23           #......................#
 -22           #......................#
 -21           #......................#
 -20           #......................#
 -19           #......................#
 -18           #....B.................#
 -17           #......................#
 -16           #......................#
 -15           #......................#
 -14           ########...#############
 -13                  #...#
 -12                  #...#
 -11                  #...#
 -10                  #...#
  -9                  #...#
  -8                  #...#
  -7                  #...#
  -6                  #...#
  -5                  #...#
  -4                  #...#           ############
  -3                 ##...###         #..........#
  -2              ####......####      #..W.......#
  -1             ##............##     #.vvv......#
   0            ##..E...........##    #.vvv....E.#
   1           ##................##   #.vvv......#
   2           #..................#   #..........#
   3          ##..................##  #..........#
   4          #.................E..####..........#
   5          #..................................#
   6          #.....................W.......E....#
   7          #....................####..........#
   8          ##..................##  #..........#
   9           #..E...............#   ############
  10           ##................##
  11            ##..............##
  12             ##............##
  13              ####......####
  14                 ###..###
  15                   #..#    ##############
  16                   #..#    #............#
  17                 ###..###  #............#
  18     #############......####............#
  19     #..................................#
  20     #..................................#
  21     #..##########......####............#
  22     #..#        ###..###  #............#
  23     #..#        ##....##  #............#
  24     #..#       ##......## #............#
  25     #..#       #........# #.........E.T#
  26     #..#       #........# #..........P.#
  27     #..#       #....T...# #............#
  28     #..#       #........# ##############
  29     #..#       ##......##
  30     #T.#        ##.P..##
  31     #..#         ######
  32     #..#
  33     #..#
  34     #..#
  35     #..#
  36     #..#
  37     #..#
  38     #..#
  39  ####..######
  40  #..........#
  41  #..........#
  42  #..........#
  43  #..........###################
  44  #............................#
  45  #.N.......................T..#
  46  #............................#
  47  #..........###################
  48  #..........#
  49  #..........#
  50  ############
```

**The second level, the fall** (floor -18 m)

```text
            2         3         4         5         6            (first column x = 14)
   3                          ############
   4                          #..........#
   5                          #..........#
   6                          #.....W....#
   7                          #..........#
   8                          #.......E..#
   9                          #..........#
  10                          #....vv....#
  11                          #....vv....#
  12                          #..........#
  13                     #######........#######
  14                     #......vvvvvvvv......#
  15                     #....E.vvvvvvvv......#
  16                     #E.....vvvvvvvv......#
  17                     #......vvvvvvvv......############
  18                     #E.....vvvvvvvv......##....#....#
  19                     #......vvvvvvvv......##....#..P.#
  20                     #E.....vvvvvvvv......##.H..#....#
  21  ##############     #......vvvvvvvv......##....#....#
  22  #............#     #E.....vvvvvvvv......###.####.#######
  23  #............#     #......vvvvvvvv.....................#
  24  #..H.........#     #E.....vvvvvvvv...........T.........#
  25  #............#     #......vvvvvvvv.....................#
  26  #............#     #E.....vvvvvvvv......###.####.###...#
  27  #............#     #......vvvvvvvv......##....#....#...#
  28  #............#     #....................##...E#....#...#
  29  #............#######....................##..E.#....#...#
  30  #.......................................##....#...N#...#
  31  #.........H.............................############...#
  32  #............####.......................#          #...#
  33  #...H........#  #.......................#          #...#
  34  ##############  #...############..W..####          #...#
  35                  #...#          #.....#             #...#
  36                  #...#          #.....#             #...#
  37               ####...#          #.....#             #...#
  38               #......#          #.....#             #...#
  39               #.v....#          #.....#             #...#
  40               #......#          #.....#             #...#
  41               ####...#          #.....#             #...#
  42                  #...#          #.....#             #...#
  43                  #...#          #######             #...#
  44                  #E..#                              #...#
  45                  #...#                              #...#
  46                  #...#                              #####
  47                  #####
```

**The third level, the hum** (floor -32 m)

```text
             3         4         5         6         7         8     (first column x = 23)
  -5         ############
  -4         #..........#
  -3         #..........#
  -2         #..........#
  -1         #..........#
   0     #####..........#
   1     #..........W...#
   2     #..............#
   3     #..............#
   4     #...#..........#
   5     #...#..........#
   6     #...############
   7     #...#
   8     #...#
   9     #...#
  10     #...#
  11     #...#
  12     #...#
  13     #...#        ##########
  14     #...#        #vvvvvvvv#
  15     #...#        #vvvvvvvv#
  16     #...#        #vvvvvvvv#
  17     #...#        #vvvvvvvv#
  18     #...#        #vvvvvvvv#
  19     #...#        #vvvvvvvv#
  20     #...#        #vvvvvvvv#
  21     #...#        #vvvvvvvv#
  22     #...#        #vvvvvvvv#
  23     #...#        #vvvvvvvv#
  24     #...#        #vvvvvvvv#
  25     #...#        #vvvvvvvv#
  26     #...#        #vvvvvvvv#
  27     #...##########vvvvvvvv#############
  28     #.................................#
  29     #.................................#              ########
  30     #.................................#              #......#
  31     #.................................################......#
  32     #.......................................................#
  33     ####...................E..............................N.#
  34        #......................................H..........T..#
  35        #..............................################......#
  36        #..........E...................#              #......#
  37  #######..............................#              ########
  38  #....................................#
  39  #....W..........................E....#
  40  #.....H..............................#
  41  #.B..................................#
  42  #....................................#
  43  #######..............................#
  44        #####...###############...######
  45            #...#             #...###############
  46            #...#             #.................#
  47            #...#             #.................#
  48            #...#             #.................#
  49            #...#             ###################
  50            #...#
  51            #...#
  52            #...#
  53            #...#
  54            #...#
  55            #...#
  56            #...#
  57            #...#
  58            #...#
  59            #...#
  60            #...#
  61            #...#
  62            #####
```

**The fourth level, under water** (floor -44 m)

```text
      3         4         5         6         7         8         9          (first column x = 30)
   9              ####
  10              #..#
  11         ######..#########
  12         #~~~~~~~~~~~~~~~#
  13         #~~~~~~~~~~~~~~~#
  14         #~~~~~~~~~~~~~~~#
  15         #~~~~~~~~~~~~~~~#
  16         #~~~~~~~~~~~~~~~#
  17         #~~~~~~~~~~~~~~~#
  18         #~~~~~~~~~~~~~~~#
  19         #~~~~~~~~~~~~~~~#
  20         #~~~~~~~~~~~~~~~#
  21         #~~~~~~~~~~~~~~~#
  22         #~~~~~~~~~~~~~~~#
  23         #~~~~~~~~~~~~~~~#
  24         #~~~~~~~~~~~~~~~#
  25         #~~~~~~~~~~~~~~~#
  26         #~~~~~~~~~~~~~~~#
  27         #~~~~~~~~~~~~~~~#
  28         #~~~~~~~~~~~~~~~#
  29         #~~~~~~~~~~~~~~~#####
  30         #~~~~~~~~~~~~~~~~~~~#
  31         #~~~~~~~~~~~~~~~~~~~#
  32         #~~~~~~~~~~~~~~~~~~~#
  33         #~~~~~~~~~~~~~~~~~~~#
  34         ################~~~~#
  35                        #~~~~#
  36                        #~~~~#
  37                        #~~~~#
  38                        #~E~~#
  39                        #~~~~#
  40                        #~~~~#
  41                        #~~~~#
  42                        #~~~~#
  43                        #~~~~#
  44                        #~~~~#
  45                        #~~~~#
  46                        #~~~~#
  47                        #~~~~#
  48                        #~~~~#
  49                        #~~~~#
  50                        #~~~~#
  51                        #~~~~#
  52                        #~~E~#
  53                        #~~~~#
  54                        #~~~~#
  55                        #~~~~#
  56                        #~~~~#
  57                      ###~~~~###        ############
  58                      #........#        #......N...#
  59                      #........#        #..........#
  60                      #........#        #..........#
  61  ############        #........##########..........#
  62  #..........#        #........~~~~~~~~~~..........###################
  63  #..........##########........~~~T~E~T~~............................#
  64  #..........~~~~~~~~~~........~~~~~~~~~~.........W..................#
  65  #..........~~~~~E~~~H........##########............................#
  66  #..........~~~~~~~~~~........#        #..........###################
  67  #..........##########........#        #..........#
  68  #..........#        ##########        #..........#
  69  #..........#                          #..........#
  70  ############                          ############
```

**The fifth level, the silence** (floor -56 m)

```text
        3         4         5         6         7         8         9         0         1     (first column x = 28)
 -47                         ##############
 -46                     #####............#####
 -45                   ###....................###
 -44                 ###............W...........###
 -43               ###............................###
 -42              ##................................##
 -41             ##..................................##
 -40            ##................====................##
 -39           ##......................................##
 -38          ##........................................##
 -37         ##..........................................##
 -36         #............................................#
 -35        ##............................................##
 -34        #...............=...............=..............#
 -33       ##...............=...............=..............##
 -32       #................=...............=...............#
 -31  ######................=...............=...............##################
 -30  #...P...........................................W......................#
 -29  #......................................................................#
 -28  #.....W.......E........................................................#
 -27  #.P.P.................................................##############...#
 -26  ######......W.........=...............=...............#            #...#
 -25       #................=...............=...............#            #...#
 -24       ##...............=...............=..............##            #...#
 -23        #...............=...............=..............#             #...#
 -22        ##............................................##             #...#
 -21         #............................................#              #...#
 -20         ##..........................................##              #...#
 -19          ##........................................##               #...#
 -18           ##......................................##                #...#
 -17            ##................====................##                 #...#
 -16             ##..................................##                  #...#
 -15              ##................................##                   #...#
 -14               ###............................###                    #...#
 -13                 ###..................W.....###                      #...#
 -12                   ###....................###                        #..T#
 -11                     #####............#####                          #...#
 -10                         #####.....####                              #...#
  -9                             #.....#                                 #...#
  -8                             #..W..#                                 #...#
  -7                             #.....#                                 #...#
  -6                             #.....#                                 #...#
  -5                             #######                                 #...#
  -4                                                                     #...#
  -3                                                                     #...#
  -2                                                                     #...#
  -1                                                                     #...#
   0                                                                     #...#
   1                                                                     #...#
   2                                                                     #...#
   3                                                                     #...#
   4                                                                     #...#
   5                                                           ###########...##############
   6                                                           #..........................#
   7                                                           #..........................#
   8                                                           #......==....==............#
   9                                                           #......==....==............#
  10                                                           #......==....==............#
  11                                                           #......==....==............#
  12                                                           #......==....E=............#
  13                                                           #......==....==............#
  14                                                           #......==....==....==......#
  15                                                           #......==....==....==......#
  16                                                           #......==....==....==......#
  17                                                           #......==....==....==......#
  18                                                           #......==....==....==......#
  19                                                           #......==....==....==......#
  20                                                           #......==....==....==......#
  21                                                           #......==....==....==......#
  22                                                           #..................==......#
  23                                                           #..................==......#
  24                                                           #..........................#
  25                                                           #..........................#
  26                                                           ############....############
  27                                                                      #....#
  28                                                                      #....#
  29                                                                      #....#
  30                                                                      #....#
  31                                                                      #....#
  32                                                                      #....#
  33                                                                      #....#
  34                                                                      #....#
  35                                                                      #....#
  36                                                                      #H...#
  37                                                                      #....#
  38                                                                      #....#
  39                                                                      #....#
  40                                                                      #....#
  41                                                                      #....#
  42                                                                      #....#
  43                                                                      #....#
  44                                                                      #....#
  45                                                                      #....#
  46                                                                      #.T.H#
  47                                                                      #....#
  48                                                                      #....#
  49                                                                      #....#
  50                                                                      #....#
  51                                                                      #....#
  52                                                                      #....#
  53                                                                      #....#
  54                                                                      #....#
  55                                                                      #....#
  56                                                                      #H...#
  57                                                                      #....#
  58                                                                      #....#
  59                                                                      #....#
  60                                                                      #....#
  61                                                                      #....#
  62                                                                      #....#
  63                                                                      #....#
  64                                                                      #.W..#
  65                                                                      #....#
  66                                                                      ######
```

**The old way up** (floor -60 m)

```text
       0         1            (first column x = -1)
  -1  ####################
   0  #..................#
   1  #..................#
   2  #..................#
   3  #..................#
   4  ###############....#
   5                #....#
   6                #....#
   7                #....#
   8                #....#
   9                #....#
  10                #....#
  11                #....#
  12                #....#
  13                #....#
  14                #....#
  15  ###############....#
  16  #..................#
  17  #..................#
  18  #..................#
  19  #..................#
  20  #...################
  21  #...#
  22  #...#
  23  #...# ###############
  24  #...# #.W...........#
  25  #...# #.............#
  26  #...# ############..#
  27  #...#            #..#
  28  #...#            #..#
  29  #...#            #..#
  30  #...##############..#
  31  #...................#
  32  #...................#
  33  #...................#
  34  #####################
```

<!-- maps:end -->

## 8. The room script

Each entry says who's there, what sets it off, what there is to notice, the cover, how you die, and what somebody who knows does. Blows are the Deadly band's: an ordinary good hit takes 59 health after armour, a heavy one 118, a trap 142. An ordinary enemy has 270 health and a strong one 770.

**The rail and its marks.** The Orma marked danger where a hand would find it. A dip the size of a thumb, an arm's length before, means that the footing changes. A clean gap the width of a hand means stop. The rail's grey on grey, and people look at the floor. The Conclave's own additions have no mark, because they weren't Orma.

### First level: the drip. Silent. Floor −6

**1. The path.** The warden of Jal-Veesa sits by a bed under an awning, mending a strap. "We ask people to go in quietly. None of them has come back to say if they did." They won't go in. To the east, under a leaning clay bank, lies a black pond. *That's where you come out.* No danger.

**2. The slit stair.** The first carving, at chest height on the left-hand slab, is a flat hand held up. Nobody's here. The stair's for finding out how dark it is.

**3. The reading room.**
- *Who:* three blind spiders in the web, 3.4 m up. *What sets them off:* any noise that reaches the web, or one of three single threads across the floor. They let themselves down where they hang and run to where the noise was. *Where they are:* one over the south-west of the room, one over the north-west, one over the east. *Where you are:* anywhere on the floor but the straight line to the south door, at a creep, which reaches none of them.
- *To notice:* dry frogs and bats, light as paper. Dark places in the grey roof as wide as a cart. A thread at the ankle.
- *The rings.* The room's an oval. A noise in one worn ring shakes the web over the other, so they come down there. The whole last fight rests on this, and nobody says so.
- *Fire* on the web drops all three at once with half their health, all of them knowing where you are.
- *Cover:* none, on purpose. This is where you learn that the cover in this place is quiet.
- *How you die:* you walk. *Who knows:* creeps 16 m in 24 seconds, over three threads. Or stands by the west ring, breaks a rattle in it, and walks out behind them.

**4. The junction.** Stand still, and there are two drips. The far one keeps time, with a faint ring after it. The near one doesn't. From the east there's nothing, and then one thick note like a plucked string.
- *West, the cleft* (4b, 4c), to the drip room. At its middle a floor stone reaches from wall to wall. Tread on it and a stone the weight of a cow swings down behind you, for 142. *To notice:* the gap in the rail, and this stone isn't polished by feet. *Cover:* the roof's 11 m up and the walls are close, so you can climb over it.
- *South, the bowl* (4h). A canvas bag lies on the far side. The middle of the floor is a shell over a hole. Fall, and it's 16 m in two drops, 80 health, and the sump. *To notice:* the rail has a gap on both sides, where somebody might step off it, and the middle's dark and wet. *Who knows:* goes round by the wall, 8 m. Two health potions.
- *East, the desk hall* (4g). One spider, in a funnel, with a foot on every thread. *Cover:* the pillars, which its leap can't pass. The chest's lid is tied by a black cord to twenty bronze plates, heard at 40 m. *To notice:* a black edge under the lid. In it: lamp oil, a working lantern, 200 gold.

**5. The drip room.** Safe. The first niche, worn as smooth as soap, holds four rattles. The hung stone can be tried, and brings the spider from the desk hall. The brown horn by the wall is the tip of a leg.
- *The stair down.* The third tread from the bottom was cut by the Conclave to slope forward, and it's slimed. You arrive in the wall walk on your back, and are a second and a half getting up. *To notice:* it's the only one that isn't hollowed, and there's no mark on the rail.

**6. The sorting room.** From the hoist only. Two spiders on the floor. *What sets them off:* the hoist, if it hasn't been oiled. *Cover:* tables, which stop a leap. Lift the bar, and the first two levels are behind you for good.

### Second level: the fall. Roaring until the wheel is turned. Floor −18

**7. The wall walk.** For the first time you can run and shout. One of the drowned walks up and down with a hand on the rail. The first level taught you to follow that rail, and this one takes it back. *To notice:* slime scraped off the floor in long lines, close to that wall. *How you die:* he finds you, and you back away in a straight line. *Who knows:* keeps to the east wall. In the bay halfway along is a slab that can't be moved from above, with a draught round it.

**8. The fall hall.**
- *Who:* six of the drowned, one behind another, from the north-west corner round by the south to the north-east and back, 60 m in 53 seconds. One more, alone, close round the edge of the hole, with a cut rope at her waist.
- *What sets them off:* touch. Then all six turn in and push. The floor slopes, and it's green.
- *To notice:* a clean track in the slime a foot wide, by the edge. A light patch behind the falling water. A round patch of pale clay in the south wall.
- *Cover:* a drain-block at each south corner of the hole. Behind it you can't be pushed over.
- *How you die:* seven of them on a slope. If you go over the edge you don't die: it's 27 m into deep water, for 40 health.
- *Who knows:* waits two steps back in the wall walk for the last of the six to go by, and follows, three metres from either wall. Or jumps.

**9. The sump.** Eleven bodies in ankle-deep water. Three get up. *What sets them off:* a splash. You arrive with one. *Where they are:* in the north heap, between you and the way out, and by the south wall. *Cover:* the heaps. *Who knows:* throws a rattle at the far wall as they land. The way out is a climb of 4 m. On a body with nothing painted on its lids is a strip of lead: "We asked it for silence. It gave us everything but that."

**10. The copying cells.** Somebody has swept.
- *First on the left:* Tem, asleep, with a cord round her wrist. *What sets her off:* the other end of the cord, at your ankle, 3 m past her door. She comes out behind you, and in the roar you don't hear the door. *To notice:* the cord. Four pairs of boots and three beds.
- *First on the right:* Merrit Orle and Dagh, on their feet already. They felt the door.
- *Second on the left:* a strongbox with three moonstone ingots and a scroll. Nothing's wrong with it, and you'll spend a while looking.
- *Second on the right:* the second niche, three rattles.
- *Cover:* the doors, a metre wide. In a doorway only one of them can reach you, and Orle knows it.
- *Who knows:* wedges Tem's door in passing, and lets Orle push the wrong way.

**The long stair.** A hand laid over a mouth is carved at its head. The roar sinks behind you and the hum comes up.

### Third level: the hum. Floor −32

**11. The pipe walk.** A row of mouths at knee height, breathing cold air that the falling water drags down. The first one puts out a flame carried low. Nobody's here.

**12. The organ hall.** The hum's so strong that the dust jumps. In three places it lies still.
- *Who:* three runners, one coiled in each still place, because it's the only place where they can hear.
- *What sets them off:* a step in a still place, a blow anywhere, or a pot. Vant, 7 m up at the west end, can see a light at 26 m. He throws, it takes a second, and the two nearest runners come to it.
- *To notice:* eight dead men along the south wall, all with lanterns. A glove, palm up. The dust.
- *Cover:* pipes a metre thick. They hide a light from the ledge, one at a time, and stop a runner's spit.
- *Who knows:* puts the light out at the door and follows the south wall by hand, 18 m to the stair.
- *After the wheel:* no hum. The runners walk about. It's the hardest crossing in the level, and going down the Throat leaves it out.

**13. Vant's ledge.** Aurel Vant, a scholar of Stormhold, barefoot, with his left leg tied between two lantern poles. He broke it falling out of the chimney on his third day. He can't climb it, can't shift the slab and can't cross the hall, which is why he's still here. "It wasn't anything against you. It goes for whoever's louder." His carrier had his pack and went over the edge with it, and in the night something came and took what was in the water. "I heard the buckles go by, going down."
- *Decent to him?* He stops throwing, gives up the bed and three rattles, and once, after the change, throws a pot to the far end of the hall to save you.
- *If the hoist is oiled and the bar's off,* he hops to it, and he's on the warden's mat at the end.
- *Ask about the hum:* "I don't think it keeps them quiet. I think it keeps something else quiet."
- *Attack him* and he screams, and they all come.

**14. The moult passage and the shoes.** Skins, knee deep, and every step's a crash, which the hum hides. The shoes are on a stone foot in the third niche. Lift them, the foot rises, and a shutter drops across the pipe. **The hum stops for twenty seconds.** The runner under the skins comes feeling along the passage, passes two metres from you, and goes back. *To notice:* the foot sits a little low, and there's a groove down each side of that one pipe. *How you die:* you run. *Who knows:* stands still.

**15. The foot of the hoist.** A cage. It takes 13 seconds and it's shut and dark on the way. Dry, its wheel is heard at 40 m, and the runners are there seven seconds later. **They can't follow, because the cage's floor fills the shaft like a cork.** They're still there when it comes down. *Who knows:* pours the lamp oil on the wheel.

### Fourth level: the water. Floor −44 on the landings

**16. The first landing.** A hand with water cut over it is carved at the head of the stair down. The water's a metre below the edge, and something turns over in it.

**The dives.** The roof's just under the water. *One,* 10 m, one fish. *Two,* 28 m with a pocket of air at 12, two fish, out into the pool, where no fish comes. *Three,* 10 m, one fish and a curtain of roots down the middle, as fine as hair, that holds you for four seconds and shakes the water. There's a clear way along each side. *What sets the fish off:* a jump at 14 m, slipping in at 5. *Who knows:* breaks a rattle in the water at the far side, and slips in at the near one.

**17. The second landing.** A crocodile, seven metres long, old, blind and pale as a root, has its chin on the west edge, by the middle, where everybody climbs out. It feels the drips. *What sets it off:* getting out there. *To notice:* two knots standing up out of the water, close together. A long wet breath, every ten seconds. *Cover:* the corners. It can't turn in time. Two stamina potions in a dead man's satchel, for the climb.

**18. The third landing.** The gate hangs from a beam, and the beam's other end carries a hollow stone ball that floats in a well. The water's high, so the ball's up and the gate's down. All of it can be seen. The fourth niche: three rattles. Nothing happens here, and there's plenty of time to look.

**19. The pool.** White and loud, and nothing can hear you or be heard. The slot behind the fall is 2 m wide.

**20. The climb, 27 m.** The most that everybody in this band can be asked for. A mage needs one potion for it. Halfway up, a leech as thick as a thigh lies in a slot, and swings its open end across the dry side. *What sets it off:* warmth. *Who knows:* climbs on as it goes back in. Or goes over to the side where the water falls, and lets it pass by.

**21. The sluice house.** Section 10 has the Keeper, and section 9 what comes after.

### Fifth level: silence. Floor −56 to −60

**22. The clawed stair.** The warning's been scratched away, from floor to roof, by something with a great many feet.

**23. The shell road.** Shells from wall to wall, and a kerb a foot wide along the west side. The kerb's silent at a creep, 58 seconds for all of it. It breaks off for 3 m, and opposite the break is a hole in the wall.
- *Who:* a sitter, in that hole. Two other holes, both on the kerb side, are empty. *What sets it off:* moving air within 3.5 m: a run, a jump, a flame. *To notice:* the shells under that hole have been swept away from it, in a fan.
- *How you die:* you've learnt that quiet works, and you jump. *Who knows:* throws something past the hole. It strikes at that, hangs out two metres, and takes ten seconds to draw itself back. Then jump. Or put the light out and creep over the shells in the gap.
- *The loud way:* run, on the far side of the road from nothing. Three crashes and the Old Listener's awake, and will be by the door.

**24. The tablet hall.** Hollow stone shelves with round holes in them. The second sitter goes along inside, always to the hole nearest you. The two middle lanes crunch.
- *To notice:* the rags. Every twelve seconds they all lift for four, because the place breathes. While the air moves, it can't tell you from the draught.
- *Who knows:* stands at the start of an outer lane, waits for the rags, and runs: 20 m in four seconds. Or creeps in the dark.

**The quiet walk.** 47 m, 42 seconds, nothing. By now you won't believe that. At the corner is **the fifth niche,** with something bright at the back. A blade falls across the wrist, for 142. *To notice:* four niches were worn smooth by hands. This one still has a mason's edge.

**25. The vault,** and **27, behind the clay,** are in sections 10 and 11.

## 9. The change, second by second

The Keeper's down. You hold the wheel for three seconds.

| Seconds | What happens |
|---|---|
| 4 | The river's cut off above. The last of it falls. A bronze bridge two metres wide comes out of the wall, along where it fell. Daylight comes down the hole in the roof |
| 8 | Water runs away down some other pipe, behind the north wall. It'll come up by the front door |
| 13 | The roar has gone |
| 17 to 20 | The hum drops, breaks up and stops. The fourth level sinks by a metre and a half. You can hear feet: the drowned are still walking |
| 25 | A long way down, stone grinds on stone. The water gate |
| **40** | The clay patch in the fall hall's south wall cracks, bulges and comes in. **The Old Listener** |
| 44 to 72 | It takes the seven of them, one every four seconds. The next in the line puts a hand out for the shoulder, and it isn't there |
| 78 | It goes back the way it came |

**How it gets there.** It has a way of its own. A round tunnel 5 m wide goes from the vault's south wall, 42 m up and 42 m across, to the back of that clay. That's about 70 m of tunnel, 12 seconds at its 6 metres a second. It wakes when the hum stops, at 20, and has 20 seconds. The tunnel's sheer, so it's nobody else's way. **In the game it never travels at all:** it's taken away from the vault and put behind the clay, and nobody can see either place.

**What you do is nothing.** Stand still, or creep. A noise brings it over the bridge. It can be hurt there, and what you do lasts, but it draws off before it's lost much, because this isn't the fight. A rattle down the shaft sends it away at once.

**The Keeper, if they're alive and nobody warned them,** speaks aloud at 49 seconds. They're deaf. They don't know that the noise has gone. It comes for them.

**What it does to the whole place.** The second level's empty, and anything you do there is heard. The organ hall's runners are up. The fourth level has air over the water all the way, so a splash carries. The fifth is open. It can't be turned back: the wheel's teeth break. So nobody can set the place in a way that shuts them in.

**From the wheel to the vault** the paper play takes about five and a half minutes: the best part of a minute and a half standing still, then four. On the way for somebody who's cleared the third level already: down the shaft, two short swims, any fish they left, the crocodile, the kerb and the first sitter, the shelves and the second, and the quiet walk. Nothing's repeated, because none of it has been open before.

## 10. Everybody who fights

**How to read these.** "Turns" are good turns of hitting: about four blows for a health-first player with one hand and a shield, two for a bow or a spell. The figures are what each player carries at level 35 (section 1 of the guide). Three numbers together are health-first, stamina-first, mage.

### The blind spiders (6). 270 health: 2 turns. Level 1

| Blow | How it looks | What beats it | What doesn't | In the room | You get |
|---|---|---|---|---|---|
| Chop | The two front legs go up over its head, very slowly, and hang there | Going in under it as they fall | Moving the moment they go up. They follow | A pillar | 1 |
| Leap | All its legs fold in under it | A step aside as it leaves the floor | Backing off in a line | A table, a pillar, a doorway: it hits it | 2 |
| Thread | Its jaws work, as if it were chewing | Something solid between. A flame burns the thread off | Running straight away. Your feet stick for 4 seconds | The same | 0 |

They come three at a time, so the fight is choosing where they land.

### The drowned (11). 270 health: 2 turns. Level 2

| Blow | How it looks | What beats it | What doesn't | In the room | You get |
|---|---|---|---|---|---|
| Rake | Both arms come up wide, fingers open | A quiet step back out of touch. It has lost you altogether | Pushing back at it | A shut door | 1 |
| Lunge | Its head goes down and its tail lifts | To either side. It goes past, and doesn't know where you are | Straight back | A heap of bodies | 1 |
| The push, from the six | The hands come up flat, and the whole row leans in | Along the slope and out past the end of the row | Standing with your back to the hole | A drain-block | 1 |

### The diggers. Level 2

**Merrit Orle,** 770 health, 4 turns; **Tem** and **Dagh,** 270 each. Four of them came down a month ago, and one went on for the prize and didn't come back. They live in the roar: boots off, lamp covered, talking with their hands. They won't talk to anybody who's come for what's below.

| Blow | How it looks | What beats it | What doesn't | In the room | You get |
|---|---|---|---|---|---|
| **Orle, the sign** | Two fingers, then a flat palm past your shoulder | Turn to that side: the next blow comes from there. Or hit the hand | Watching her face | A wall on that side | 1 |
| Orle, the mace | Short, short, and a long one | In towards her on the third | Blocking all three | | 1 |
| Orle, the shoulder | She looks at the door behind you | Go round her, and she goes out of it, among the dead | Standing in it with a shield up | The doorway | 1 |
| Tem, the knife | Low, with the other hand out in front | Catch the open hand | Leaning in | | 1 |
| Dagh, the pole | The bronze end draws back a hand's breadth | Knock it aside, go up it | Backing off. It's long | A narrow door | 1 |

Orle leaves **Hush.**

### The runners (4). 770 health: 4 turns, 18, 8 or 9 blows. Level 3

Pale brown, five metres long, 5.6 metres a second: faster than your run, slower than your sprint.

| Blow | How it looks | What beats it | What doesn't | In the room | You get |
|---|---|---|---|---|---|
| The strike | The front goes up as high as a person and leans back. The head comes down **where you last made a noise** | A quiet step of two metres | Rolling. A roll's a noise | A pipe | 1, or 2 if its head's in the floor |
| The sweep | It lowers its head and spreads its feelers | Being 3 m off, or a jump | Standing still. This one's for people who stand still | A doorway | 1 |
| The spit | Its neck swells, and it coughs | Anything solid | Running straight | Pipes | 0 |

Two or three blows and a quiet step, because your blows are what it aims at.

### The water. Level 4

**Slaughterfish** (4), one good hit each. They go round once, three metres out, and turn in. **The old crocodile,** 770 health. It bites whoever climbs out by its chin and pulls them back in, for 59; then it bites and rolls, and lashes with its tail when you're on the edge. From the middle of the landing nobody has to fight it, and it can be shot.

### The sitters (2). 770 health: 4 turns. Level 5

| Blow | How it looks | What beats it | What doesn't | In the room | You get |
|---|---|---|---|---|---|
| The dart | All the hairs stand up, and then lie down, pointing | Standing dead still: it misses by an arm's length. Being flat to its own wall. Something thrown past | Running. Waving a torch at it | The next hole along is ten seconds away | 1 |
| The grip | It holds on by its back legs and arches over you | A blow at the pale joint where it bends out of the hole | Pulling back | | 1 |

It has never come all the way out of the wall, and never does.

### The Keeper (area 21). 1,450 health, 8 turns: 33, 15 or 17 blows. A lesser boss

**Who.** Nakal-Ru, ruin-warden of Jal-Veesa, missing for nine years. Very big, very old, deaf from the roar and nearly blind. They found what was asleep down here and what kept it asleep, and they put a collar on their own neck so that nobody could carry them off from the wheel. **They don't hold the water back. They keep it running.**
**How they come in.** They turn towards you and hold up one flat hand, the same hand that's carved on the slab outside. They don't strike until you touch the chain or the wheel, or come within arm's reach.
**What you have to work out.** The chain's how they feel where you are. And there's a post.
**Why nobody gets past.** The wheel's on the post, and the chain's on the wheel. Turn it with them standing and it goes round a hand's breadth and is dragged back. The gate below needs the wheel. They can't be talked to, because they can't hear. They can't be crept past, because it takes three seconds and both hands to turn it.

| Blow | How it looks | What beats it | What doesn't | In the room | You get |
|---|---|---|---|---|---|
| The sweep | The right shoulder goes down and the bar goes back, level | A jump, or being 4 m off | A shield. It's knocked aside | **The post. The bar hits stone and it rings up their arms** | 1, or 2 by the post |
| The big one, 118 | Straight up in both hands, and held, and held | In past the elbow, late | Back, towards the open side | | 1 |
| The foot | It comes down on the chain, and the toes close | Being off the chain, and still | Running with it round your feet | The post | 1 |
| The carry, in the last quarter | The bar goes down. They pull the chain in, and walk at you with both arms out | Being on the north side, or having the post between you: the chain pulls them off their feet | Standing between them and the open side. You both go to the edge, and only you go over: the chain stops them there | The post, the chain | 2 |

**Openings needed.** Plainly, about eight, one turn each. By the post, about four. That's a fight of two to three minutes.
**Cover:** the post is all there is, and there's no corner that the foot or the bar can't get to once they've felt you move. If you're thrown out, you live, and you climb back up. They're as hurt as you left them. The chain never let them leave.
**When they're beaten** they're on their knees. They point down through the floor and draw a long, long line in the air. Then it's yours to choose.
- *Finish it.*
- *Leave them.* They live until forty-nine seconds after you turn the wheel.
- *Lay a hand over your own mouth, and point at the wheel.* It's the carving from the stair. They understand. They're on the mat at the end, with a red mark round their neck.

### The Old Listener (area 25). 2,300 health, two halves of 1,150, 12 turns: 52, 24 or 26 blows. The boss

**Who.** The largest centipede in these vaults, 12 metres long and pale as candle wax. It came down here when it was as long as a finger, and it's had one sound in its head ever since. You turned that off.
**What you have to work out.** It hears best with its chin in a ring, and so that's where a noise can hurt it.
**The room.** An oval 48 by 36, 18 high: four times its length one way and three the other. A ring's worn in the floor 16 m each side of the middle. **Only an ear in one ring hears the other,** clearly and very loudly. You stood in a small one on the first level. You come in beside the east ring and hear something breathing at your shoulder. It's lying at the other end.

- *Two hung stones by the rings,* one each. Two rings in each, and then it falls.
- *Two more by the long walls,* one use each.
- *Six low shelves,* a metre and twenty high.
- *The floor* is smooth and silent. It doesn't stay that way.

**A big noise in the opposite ring goes off inside its head.** A stone puts it on its side for ten seconds, a rattle for five, and either way you get two good turns before it comes round. From ring to ring is 31 m, six seconds at a run. If its head isn't in the other ring, all you've done is tell it where you are.

| Blow | How it looks, or sounds | What beats it | What doesn't | In the room | You get |
|---|---|---|---|---|---|
| **The bash,** 118 | The head goes back over its own shoulders, and the feelers point at one spot on the floor. A second and a half | Being 4 quiet metres from your last noise | A roll. It's falling already | **A long wall's stone behind you.** Its head goes through the slab, and it stands there swaying for 5 seconds | 1, or 2 at the stone |
| **The charge** | All its feet start together, like rain | Stopping dead, well off its line | Running. It's faster | A low shelf. It goes over you, and the shelf's finished | 1 |
| **The sides** | The front half swings out, and the plates down the other side bunch up | In close behind the head, or right out | Standing level with its middle | | 1 |
| **The spit,** past 10 m | A cough. It hisses where it lands, and no stamina comes back for 5 seconds | Anything solid | Running in a line | A shelf stops one, goes soft and falls apart | 0, but drinking is silent |
| **The thrash,** second half | It goes round and round, rattling | Outside the ring it makes, or in behind the tail and out again | One more blow | It's deaf. Run, shout, drink | 2 |
| **The drop,** second half | The head has already turned | Having left before it began | Everything else | A stone or a shelf within reach | 1 |

**At half its health it changes, once.** The plates on its back have cracked, and they rattle. *Eight seconds of rattling:* it's deaf and throws itself about. *Then four seconds of perfect silence:* it stops wherever it is, with its head up, and any noise at all brings the drop, in half a second. The rings still work in the silences, if it happens to have stopped near one.

**How it answers you.**
- *Thrown things.* It goes to the first two. At the third it starts, and stops, and its head comes round to where the thing was thrown from. A torch it goes to once, and puts out with its whole front. A rattle in the opposite ring still works after that, because that isn't a lure. But it has to be in its ring, you have to be near yours, and the bag holds six.
- *The shoes and Hush.* See section 3. They make the walk to its tail possible, and that's all.
- *The doorway.* It's too big for the passage, and spits down it. Shot from there twice, it goes to the far end and gets back all it's lost in that half.
- *Smashing things early.* Every broken shelf is four metres of crunching floor for the rest of the fight.

**Openings needed.** Plainly, about twelve, one turn each. Using the room well, about six: four from the ring stones and two from the wall stones. Most people will do some of each. That's four to six minutes.

**For each sort of player.** The mage and the archer strike a ring stone from across the room, with an arrow or a spell, and then have ten seconds and no run. A warrior stands with a wall stone at their back. Somebody quiet works at the tail in the first half and runs in the rattling in the second.

**Why nobody gets past.** There's nothing in the room to take. The way out and everything worth having are behind the clay at the west end, which can't be broken by hand. It breaks when the thing dies against it.

**What becomes of the room.** It starts silent, with a lot to hide behind. It ends bare and loud. The rings last for ever, but their stones don't, and rattles in the bag are what's left to people who wasted them.

## 11. The way out

The clay's down. Behind it is a round den 5 metres by 4, where it dragged whatever it found on its floor: the Conclave's iron chest (glass armour, four scrolls, a great deal of gold), three tablets, one of which teaches how to move in silence, and Vant's pack.

On the west side the tunnel goes on, and up. **It's the way the Old Listener came down, before it grew too big to use it.** Every skin it ever shed is still lying there. The first is as wide as the tunnel, with a head like an empty boat. Then they're as long as a cart and horses. Then they're the size of the runners', then a person, an arm, a hand. The tunnel gets narrower with them, the noise under your feet gets quieter, and the air begins to smell of grass. At the top is a crust of dry clay with light in the crack, and on the last skin, no longer than a finger, sits a centipede no longer than a finger. It lifts its front half off the ground and leans its head to one side.

You push the crust. The bank leans out, so you drop five metres into the pond by the path, twelve steps from the bed. The river you turned off is running down over the front steps.

**83 metres, 73 seconds at a walk, no danger.** It can't be climbed from the pond, and it's shut at the bottom until the end. Sunstone Spire ends on a ride back past its own galleries. This ends on foot, in a place you haven't seen, with something to feel about what you've just killed.

## 12. Every puzzle's answer

**A. The two drips (4).** 1. Stand still until you hear two. 2. Notice that one keeps time. 3. Follow it west. *Likeliest wrong tries:* following the louder one, which leads to the bag and the hole. Following the rail, which goes down all three ways.

**B. The spiders (3).** 1. Creep. Or 1. see where they hang; 2. find a ring; 3. make a noise in it; 4. leave by the other side. *Wrong tries:* killing the first one quickly, because the blow brings the rest. Burning the web, which works, and gives you three at once.

**C. The line of six (8).** 1. Watch one pass. 2. Walk behind it. *Wrong tries:* sneaking past in the dark, close to the wall, because quiet's nothing to them. Fighting the last in the line.

**D. The cord (10).** 1. Look at the floor, or wonder about four pairs of boots. 2. Step over. *Wrong tries:* cutting it, which pulls it. Opening the first door to see.

**E. The pots (12).** 1. See that the dead had lanterns. 2. Put yours out. 3. Follow the south wall by hand. *Wrong tries:* running. Fighting the runners where the pot broke.

**F. The shoes (14).** 1. Take them. 2. Stand still for twenty seconds. *Wrong tries:* running, which kills you. Weighting the stone foot, which works if you thought of it beforehand, and so it should.

**G. The gate (18).** 1. See that the gate's shut because the ball floats. 2. Remember where all the water comes from. 3. Go up behind the fall. 4. Beat the Keeper and turn the wheel. 5. Get back down. *Wrong tries:* looking for a lever on the landing. Pushing the ball under: the gate lifts a finger's breadth and drops, which tells you that you're right about how it works.

**H. The kerb (23).** 1. Wonder why one hole has a clean floor under it. 2. Throw something past. 3. Jump. *Wrong tries:* jumping quietly in the shoes. Throwing a rattle back to the start of the road, which would have worked on anything else down here.

**I. The breathing hall (24).** 1. Watch the rags. 2. Go when they lift. *Wrong tries:* going when they fall. Climbing on the shelves, with it inside them.

**J. The rings (25).** 1. Hear it breathe from across the room. 2. Notice that it always goes back to lie in a ring. 3. Get it to lose you. 4. Be at the other ring, and strike. *Wrong tries:* ringing a stone while it's on its feet. Luring it to a ring with rattles, which works twice.

**K. The Keeper's warning.** 1. Remember what the carving at the head of the long stair was. 2. Make the same sign. Nobody's stopped by missing it.

**What could go round any of these.** The falling water throws off anybody who climbs beside it. The gate's slab fills its frame. The chimney's slab moves only from below. Breathing under water, which Argonians do, takes the hurry out of the dives and opens nothing. Nobody gets round the Keeper or the Old Listener (section 10).

## 13. Cover, across the whole dungeon

**Most of the cover in Gemin is noise,** and there's a plan to it. The first level has none, and you creep. The second gives you so much that you stop thinking, and then puts people in your way who never needed to hear you. The third gives half, with holes in it. The fourth gives one safe loud place, and it has the climb in it. Then you take all of it away yourself. The fifth has a draught, for four seconds in twelve. The vault has a room that throws your noise at the thing that's hunting you.

**Solid cover** is scarce, and each piece has a job: pillars that stop a leap, tables you can walk round, drain-blocks that stop a push, doors the dead can't open, pipes that hide a light, one stone post, and shelves in the vault that turn into a noisy floor. The reading room, the shell road and the quiet walk have none on purpose.

## 14. Figures, all in one place

| | |
|---|---|
| Blind spider, 6 | 270 health, 59, 4.3 m/s, feels to 2.4 m |
| Drowned, 11 | 270 health, 59, 4 m/s once touched, feels to 1.1 m |
| Tem and Dagh | 270 health, 59, 5 m/s |
| Merrit Orle | 770 health, 59 |
| Runner, 4 | 770 health, 59, 5.6 m/s |
| Slaughterfish, 4 | One good hit, 59 |
| Crocodile | 770 health, 59 |
| Sitter, 2 | 770 health, 59, reach 3.5 m, 10 seconds to draw back |
| Leech | Drags you off: a fall into the pool from halfway up |
| Keeper | 1,450 health, 59 and 118 |
| Old Listener | 2,300 health in two halves, 59 and 118, 6 m/s |
| Traps | The swinging stone and the fifth niche, 142. The rotten floor, 80. The rest cost you time or company |
| The edge in the fall hall | 40, into deep water |
| Rattles to be found | 4 in the first niche, 3 in the second, 3 from Vant, 3 in the fourth: 13. The bag holds six |
| The line of six | 60 m in 53 seconds |
| The hall's breath | 4 seconds in every 12 |
| The hum, after you take the shoes | Off for 20 seconds |

**The three players this band is for.** With 236 health, the stamina-first player dies to the fourth ordinary hit or the second heavy one. The health-first player, with 338, dies to the sixth and the third. A mage, with 202, dies to the fourth and the second.

**Times, worked out from the plan,** at 0.67 metres a second for a creep, 1.14 for a walk, 5.29 for a run and 7.14 for a sprint. Reading room 16 m: 24 seconds at a creep. The whole first level 91 m: 80 at a walk. Wall walk 15 m: 13. Fall hall to the cells 23 m: 20. Organ hall to the stair 18 m: 16, or 3.5 at a run. Moult passage 19 m: 3.6 at a run. Shell road 39 m: 58 at a creep, 5.5 at a sprint. Tablet hall 19 m: 3.7 at a run, inside a breath of four. Quiet walk 47 m: 42 at a walk. Ring to ring 31 m: 5.9 at a run. The old way up 83 m: 73 at a walk. We have no measured speed for swimming, so the dives have lengths and no times.

## 15. Can we build it?

**Yes, and most of it is ordinary.** Two things are made of known parts put together in a new way: **the noise script** and **the Old Listener's fight script.** Nothing needs a plugin of ours. Nobody rides on anything: the raft's gone, the hoist is a door, and the bridge comes out while you stand on stone.

Files named here: *moving* is `docs/research/skyrim/moving-things.md`; *engine* is `docs/research/dungeon-design/engine-extensions.md`; *measured* is `docs/research/dungeon-design/v2/skyrim-measured.md`; *mechanics* is `docs/research/dungeon-design/v2/mechanics.md`. "Try" means that it has to be seen in our game before anything's built on it.

| What the player sees and does | How it's done | How sure | New things to make | The plainer version |
|---|---|---|---|---|
| **A noise somewhere brings what can hear it** | One script with a list of noises. It calls `CreateDetectionEvent` (*engine*, line 24) and also sends each listener to a set spot. *Mechanics* 31 says to do both: "Give it a set place to go when the bell rings and don't rely on its hearing". Vanilla's bone alarm makes a noise of level 100 the same way (*measured*, "Noise traps") | **Made of known parts (1 of 2)** | The script | Fixed boxes: a noise in this box sends that creature to that spot |
| Blind things don't see you | Each has the game's blindness value turned up, which cuts sight and leaves hearing alone (the Creation Kit's page on detection, read in summary, gives the Falmer 80). Try: how much is still seen at our light levels | Skyrim does it | None | Shorter sight, and no change to anything else |
| Creeping isn't heard, running is | The game's own sneaking. The settings are read: running counts double (`fSneakRunningMult` 2.0), and noise through a wall counts 0.3 (*measured*, near line 1540) | Skyrim does it | None | None needed |
| The roar and the hum hide you | A box round each loud place gives you the game's Muffle effect while you're inside. The still patches are holes in the box. Turning the wheel switches the boxes off | Skyrim does it. Try the box | Two loops of sound | Creatures in the loud places start with no hearing, and get it back at the wheel |
| Throwing a rattle or a torch | A rattle is thrown like a spell that uses one up, breaks and calls the noise script. The mod Grab And Throw does it with real throwing and makes a noise where a thing lands (*engine*, line 20), but it hasn't been loaded on our version | Part of the noise script | A clay rattle, whole and broken | Rattles hang in fixed places, and are struck |
| Spiders drop from a web in the roof | Skyrim's spiders on a ceiling: 28 of them in 16 places, about 7.9 m up, set off by an unseen box (*measured*). Which spot each drops to depends on which box heard the noise | Skyrim does it | None. The webs are the game's own | They drop straight down |
| Burning the web | The game's breakable web pieces, with fire over them, and the three start at half health | Skyrim does it | None | The web's cut and not burnt |
| Threads, the cord on Tem's wrist, the bronze plates | The game's tripwire (`TrapTripwire01`), wired to the spiders, to Tem's door, and to the noise script | Skyrim does it | Bronze plates | None needed |
| The stone that swings (4c) | The game's battering ram trap, with our stone on it | Skyrim does it | A stone on the ram's frame | The game's ram, in stone colours |
| The bowl's floor gives way | A floor that collapses (*moving*, section 8) | Skyrim does it | The floor, whole and broken | An open hole with boards over it |
| A slimed tread throws you down | A box on the tread that knocks you down | Skyrim does it. Try the length of the slide | None | A tread that rings |
| The dead walk with hands on a wall and shoulders, and only know touch | The Bog Blight's body, on set routes 2 m apart. They're harmless until an unseen ring a metre across, carried by each of them, touches you. Skyrim's flame cloak is a ring carried like that. Their blows are the body's own fists and a shove. The hand on the next one's shoulder isn't an animation we have, so the last metre of it is imagination | Skyrim does each part. Try the ring | Robes and painted lids for that body | Fixed boxes along their route. No hands |
| Three of the dead get up out of water | Skyrim's sleepers that rise when a box is crossed | Skyrim does it. Try it in shallow water | None | They rise beside the water |
| The diggers fight, and one gives orders | People with our combat. The sign is one gesture before the next blow comes from that side | Skyrim does it | None | No sign |
| **The Keeper on a chain** | A big Saxhleel, kept to a circle round the post. The chain lies on the floor, and there's a short length on the collar. Between them, it isn't joined, because we know of no chain that follows a person. Boxes on the floor chain wake them. By the post, a box makes their sweep recoil | Skyrim does it | A collar, a wheel-bar, a chain | They stay within reach of the post and have no floor chain |
| The Keeper kneels and you choose | A character who drops to their knees at the end of the fight and can't be killed until you've answered; then a list of three | Skyrim does it | None | They die at once. The warning is only the drawing |
| The Keeper throws you out through the water | A heavy blow near the open side that sends you back over the edge, into the pool | Try the throw | None | A hit there costs health, and you step back yourself |
| Turning the wheel: water off, bridge out, light in | The fall is one thing that's switched off and a thinner one switched on. The bridge is a stone that comes out of a wall, as `XanmeerRetractableBridge01` in King of the Murkmire does. Nobody's on it when it moves. A hidden wall in the walking map opens when it's out | Skyrim and our mods do it | Our own bridge in bronze. The wheel | The bridge is there from the start, behind the water |
| The fourth level sinks by a metre and a half | Water moved between two fixed heights, as Nchardak does (*moving*) | Skyrim does it | None | It's drained while you're away |
| The gate lifts with a floating ball | A gate that's opened by the wheel. The ball goes down at the same moment. It doesn't really hold it up | Skyrim does it. Our own lever is still to be tried (guide, section 14) | A gate, a beam, a ball in a well | The gate opens by itself with no ball |
| **The Old Listener breaks in and eats the dead** | It's taken from the vault and put behind the clay while nobody can see either. The clay falls as a wall falls in Skyrim. It hates the dead and they're weak, so it kills them itself, with its own blows | Skyrim does it. Try: how fast it gets through seven | A clay patch, whole and broken | They fall one by one to a script, in the dark |
| **The last fight** | Section 10, on the pale giant centipede of King of the Murkmire: 12 m, 581 health before ours, with bites, chops, head bashes that stagger, blows to each side, a lunge and a venom spit (*measured*, the row at line 1308). All my blows are made of those. The new part is one script: it goes back to a ring when it's lost you, falls to a noise in the other ring, and in the second half has a clock of 8 seconds and 4 | **Made of known parts (2 of 2)** | The script. A cracked back, which can be a second skin on the same body | One ring stone. No clock: the second half is only faster and noisier |
| It lies on its side for ten seconds | The game's paralysis, on a body like the chaurus's. Try whether it can be hurt like that, which the guide warns about | Try | None | It staggers over and over |
| It hits a hung stone and stands swaying | Box behind the stone, the stone swapped for pieces, a long stagger. The same as breaking a pillar, which is still to be tried | Skyrim does it. Try | A hung stone, whole and in pieces | The stone falls when struck, and stuns it by noise |
| Low shelves break under it | The same | Skyrim does it. Try | Low shelf, whole and broken | They last |
| **The runners** | The ashen giant centipede of King of the Murkmire: 5.2 m, bites, chops, spit (*measured*, line 1317) | Skyrim does it | None | None needed |
| **A sitter strikes from a hole and draws back** | A small centipede behind a hole in a wall, set off by a box, as Falmer and chaurus come out of walls in 35 places (*measured*). It's kept on the spot, so it hits what's in reach and then goes back out of sight. The box asks whether you're creeping and whether you've a flame. "Anything that touches it, a creature or a thrown object" sets a box like that off (*measured*, line 275) | Skyrim does it, but for staying in the hole. Try | A wall with a hole; a hollow shelf | It comes all the way out and fights |
| The second one follows you inside the shelves | It isn't seen moving. It's taken from one hole and put at the nearest | Skyrim does it | None | One in each of three holes |
| The hall breathes | A clock: 4 seconds in 12 the rags stream, there's a gust, and the sitter's box is off | Skyrim does it | Rags on two settings | A gust you only hear |
| The leech in the climb | A leech's head in a slot, in and out on a clock. Being touched drops you. FreeClimb only holds on to things that don't move, so the wall itself is plain rock | Try, with FreeClimb | None. The leech is held | No leech: a loose stone that falls when you're under it |
| The crocodile at the landing | A crocodile that waits in the water, with an unseen box where you climb out | Skyrim does it. Try its bite at the water's edge | None | It's in the passage, and you have to swim round it |
| The roots hold you | A box that slows you and splashes | Skyrim does it | Root curtain | They only get in the way |
| Vant throws a pot at a light | A script asks whether you've a light and he can see you. A pot breaks at your feet, and the noise script does the rest | Part of the noise script | A pot | The first light brings the first pot, and no more |
| The shoes stop the hum | Taking them shuts a small shutter, turns off the hum's box, and turns it on again after 20 seconds | Skyrim does it | A shutter, a stone foot | The hum stops for good on this side |
| The hoist | A cage with a door. It's a load door that sounds like a lift, as Skyrim's own lifts are (*moving*, line 95) | Skyrim does it | A cage | None needed |
| The old way up | An ordinary tunnel, 33 degrees, as steep as our stairs. The skins are the centipede's own body with nothing in it, at eight sizes | Skyrim does it | Skins | Fewer sizes |
| Saving in the middle of any of it | Every moving thing comes back in one of its two states. The change is one number, and everything asks it | Skyrim does it | None | None needed |

**The whole bill.** *New models:* about fifteen beyond the kit: the hung stone, the clay patch, the low shelf, the hollow shelf and the bowl's floor, each whole and broken; the rattle, whole and broken; the stone pipe; the post and wheel; the ball and beam; the bronze plates; the stone foot; the skins; the collar; the shoes; Hush. *New models that move:* four, the wheel, the bridge, the gate with its ball and the shutter. *New bodies:* none. *Scripts:* five, for noise, the change, the sitters, the Keeper and the Old Listener. *New sounds:* the two drips, the roar, the hum, a ringing stone, a rattle, the hoist. The sound decides whether the level works, so it's made first.

**Who else could use them.** The noise script is for every stealth dungeon we make. The sitters could go in any mine or tomb. The clay that something breaks through is good anywhere. Hung stones that ring, and people who only know touch, are worth a second place somewhere else.

**How many at once.** The most in one place is eight: the Old Listener and seven of the dead, who don't fight you. Otherwise it's six in a row. No room has more than four lights in view, because there aren't any.

**To try first,** in this order: a noise from a script that brings a blind creature; Muffle from a box; a creature that hits from a hole and stays in it; the Old Listener on its side, and hurt while it's there; a boss that walks back to a spot when it's lost you.

**Kit:** Wild Deep, which our records give to Gemin and which isn't made yet. It needs round-cornered passages with a rail (plain, dipped and gapped). **Near neighbour:** the records also put giant centipedes in Gandranen, in the same region. Whoever designs that one should know that these hunt by ear.

## 16. How it's been checked

- **The plan checker:** no fault, with 2,124 states played, climbs and all. The end can be reached from every one. Beating the Keeper, turning the wheel and killing the Old Listener can't be left out. Everybody else can be killed or left alone with no harm to the way through.
- **On paper:** a scripted play has finished it with each of the three sorts of player, the fights being given to them as won. Forty random plays never broke it, and none of those got to the end.
- **What paper can't tell us:** whether the last fight is fun in the dark, whether the hum is pleasant to stand in, and whether anybody works out the rings without help.

**Two liberties the paper version takes.** The old way up climbs 24 of its 57 metres there, because the paper game won't let a step be higher than 0.6 m. And the bodies of the two halves of the fight are counted in good turns.

## 17. What I'd tell the guide

1. **Say that a sense can be a design tool.** "How does it know you're here?" gives more variety for less work than new monsters do. Section 7 has the pieces. Section 9 could ask it of every enemy.
2. **In a Deadly place, height alone will almost never keep a drop one way.** Nothing indoors is 43 metres. Say plainly that it's done by shape.
3. **The openings rule works, and needs a target.** I ended at about twelve plain and six clever for the last boss, eight and four for a lesser one. Whether those are right is for the owner to feel.
4. **Prizes that switch a rule off** should come with the question, "What in the rest of the place doesn't care?"
5. **The table of rooms is worth doing before the plan is drawn.** It showed at once that three of my passages were the same.
6. **Still no swimming speed,** so no dive can be timed.
