# Bled Root

**Kind.** Major dungeon. **Where.** `outpost-1-m75`, a riverbank root. **Danger band.** Lethal (D5), for somebody of about level 50. **Length.** Thirty-one numbered places on five levels. We expect about two and a half hours the first time, with the dying and the looking around. Nobody has played it yet.

**In a sentence.** A live rootworm as wide as the road kills you, then you find out what moves it, you let it swallow you, and at the end you send it.

**The one rule.** The worm goes to wherever there's fresh sap. Nobody in the dungeon says so.

The map is [root.js](root.js), the words are [the page](../../pages/root.js), and three of the rooms can be played in 3D on the same page.

## The places, in order

| Place | The one thing to realise |
|---|---|
| **The bank.** 1 River bank | The taps show how it died |
| 2 Hide shelters | The cover has somebody in it |
| 3 Under the root | The one with the spear is backing away for a reason |
| 4 Bench facing mud | None yet. It pays off at 31 |
| 5 The climb | They can lean over one side at a time |
| 6 Tapping room | The barred door is where I'll come out |
| **The round road.** 7 First meeting | It goes past regularly |
| 8 Empty hollow | I can hide from it |
| 9 Shallow hollow | Polished walls mean that it rubs here |
| 10 Green floor | The worm kills other things too |
| 11 Crack | Arriving early is worse than arriving late |
| 12 Taken | There's room for one |
| 13 Wire | They knew that I'd throw myself in |
| 14 The keeper | They pour, it comes, and I can pour too |
| **The homes.** 15 Hearths, 16 Hammocks, 17 Children's room | People lived here and left in peace. The picture with windows |
| 18 Waiting room (3D) | This is where they waited for it. Let it swallow me |
| **The deep root.** 19 The landing | I can't call it back without sap |
| 20 Leeches' water | They're slow on land |
| 21 Bowl hall (3D) | It's after the bowl and not after me |
| 22 Pale centipede | The tap makes sap, and sap brings the worm |
| 23 The landing again | It's a way home now |
| 24 Green floor | Send it over what I can't fight |
| 25 The long back (3D) | Its back is the bridge |
| 26 The last zealot | Somebody here is afraid of noise |
| 27 The lip | It's gone quiet |
| **The knot.** 28 Listens-Below | They're covered in sap, so it will come for them |
| 29 First Tap and chest, 30 Last bench, 31 The bank | I know how to get home |

Each part ends with something settled for good. They are the door from the tapping room to the bank, the keeper's door, the ride back to the waiting room from the landing, and the last bench.

## The worm's times

The road is 215 metres long. The worm is 14 metres long and moves at 14 metres a second. It drinks for four seconds at the top and turns for one second at the bottom, so a full round takes 35.7 seconds. It leaves slime, and the player moves at 3.6 metres a second at most until the slime dries (normal run 5.3). These come from the road as it's drawn.

| From, to | Metres | Seconds if they leave after it goes up | After it comes down | Seconds needed |
|---|---|---|---|---|
| Foot to empty | 30 | 31.0 | 2.7 | 8.3 |
| Empty to shallow | 28 | 26.9 | 6.9 | 7.8 |
| Shallow to green | 26 | 23.0 | 10.7 | 7.2 |
| Green to crack | 30 | 19.0 | 14.7 | 8.3 |
| Crack to taken | 30 | 14.7 | 19.0 | 8.3 |
| Taken to wire | 30 | 10.4 | 23.3 | 8.3 |
| Wire to hall | 26 | 6.4 | 27.3 | 7.2 |

So leaving after it has gone up gets tighter all the way, and at the last hollow it stops working and they have to change their mind. Somebody who goes at the best moment can pass two hollows in one go. That's allowed: it's a brave way to miss one problem, and the next pass still has to be hidden from. Without the slime a sprinter could pass four, which is why the slime is there.

After the keeper is dead it comes about every two minutes.

## Who's here, and why

Health and attacks are from the measured lists in `docs/research/dungeon-design/v2/enemies.md`.

| Who | Where | What the room asks | Their job | Lost without them |
|---|---|---|---|---|
| Zealot with a bow | 1, 2, 5, on top of the root | Cross open mud, then climb | Makes them run for the shelters, then makes the climb dangerous | No reason to use the cover |
| Zealot with a spear, hidden | 2, nearer shelter | Look before running in | Punishes the obvious cover | The shelters are simply safe |
| Zealot with a spear | 3, under the root | Notice the snare | Backs away so that they're followed into it | The snare is easy to see with time to look |
| Zealot with a bow | 3, 4, on the river rock | Choose the shelf or the water | Covers the swim round | The river skips the trap |
| Rootworm | 7 to 14, 18 to 28 | Everything | The dungeon | All of it |
| Voriplasm | 10, the hollow's floor | Stand on the root, or lead it out | Puts a limit on the hiding | A second empty hollow. Nobody sees the worm kill a creature |
| Ashen giant centipede | 11, in the wall | Arrive late | Turns round what 8 taught | Waiting early is always right |
| Zealot with a shield | 12 | Get them out in time | Takes the one space and shoves | An empty hollow |
| The keeper (1,200 health, spear) | 14 | See what calls the worm | Shows the rule by using it | The rule is never seen in use |
| Four giant leeches | 20, in the flooded road | Use the ledge | Own the water and both hiding places | Water that's only slow |
| Pale giant centipede (1,200 health) | 22 | Fight in a closed space | Guards the tap, and explains the bones | The tap is a free gift |
| Great voriplasm | 24, the whole floor | Send the worm | It can't be fought, so the worm has to do it | An empty cave |
| Zealot with a long spear | 26, on the bridge | Cross a narrow root | Holds a place with no way round, and fights in silence | Nothing warns of who's below |
| Listens-Below (5,700 health in three parts) | 28 | Use all of it | The end of the story and of the worm | No ending |

**Nobody is at** 4 (once the bowman is behind them), 6, 15 to 17, 19, 23, 27, 29 to 31, so that they can look, rest or be alone with what just happened. In 8, 9, 13, 18, 21 and 25 the worm, a trap or the drop is enough.

There are seven zealots: four outside, two inside who each have a reason to be there, and Listens-Below.

## What kills, and what gives it away

| Danger | The sign |
|---|---|
| Hidden spear (2) | Feet under the edge of the hide |
| Snare and log (3) | The mud inside the loop is smooth |
| The worm | A rumble, then dust, about three seconds ahead |
| Shallow hollow (9) | Polished walls. The safe ones are dusty |
| Green floor (10, 24) | It looks wetter than moss |
| Crack (11) | Scratches on the floor as far as it reaches |
| Wire (13) | A groove rubbed in the bark on each side |
| Cracked wall (21) | Lamplight on the floor |

## Listens-Below

1. **Blind.** They run at the loudest thing. Steps, blows and the hanging clay cups all count.
2. **Angry.** They follow the player everywhere and smash the four pillars one at a time, so the cover runs out. The tap in a vein holds their feet. Each time, the worm hits the blocked hole from outside and it cracks more.
3. **Covered in sap.** They pull out the First Tap. The worm breaks in and comes for them again and again. It doesn't pick sides, so the player has to be out of its line.

The player can talk first. The same facts are in the rooms, for anybody who attacks at once.

## Can we build it?

| What the player sees | How | How sure |
|---|---|---|
| The worm running along the road | A longer copy of our rootworm as a moved model, with a box that kills travelling with it | Made of known parts. **Needs a trial**, above all for how smoothly it takes the bend |
| The same, plainer | The worm as a creature on a fixed path, or it appears at one end and disappears at the other | Made of known parts. Needs a trial too |
| Being swallowed | The screen goes dark, a sound plays, and they're at the other end. Nobody rides a moving thing | Skyrim does it |
| Walking on its back | Only while it lies still. A solid shape is switched on under them, and off when it leaves | Made of known parts. Needs a trial |
| It goes to a bowl that was put down | Each spot that matters is its own trigger, and the worm has one set run to each | Made of known parts. The plainer version has three spots where a bowl can be put |
| It breaks a wall or a hole | The wall is swapped for a broken one as it passes | Skyrim does it |
| Slime and fresh sap that slow people | A patch on the floor that slows whoever's in it | Skyrim does it |
| The tap in a vein | Use the vein while carrying the tap | Skyrim does it |
| Sap along the gutter | A flow that's switched on in pieces | Made of known parts |
| The voriplasm that's a whole floor | A wide flat model that kills, swapped for a wet track. It isn't a creature | Made of known parts |
| Listens-Below goes by sound | A script that sends them to the last loud thing | **Needs a trial.** Plainer: an ordinary behemoth that loses whoever stands still or creeps |
| Zealots, leeches, centipedes, voriplasm, behemoth | Ours already, from the mods we own | See the enemy list |

The whole round road is one space, because a loading door would cut off the sound of the worm.

## What was dropped

- The old machine of hot water and melting sap. All of it.
- The zealot who kept a book of cups, and the book.
- The worm being killable. It has no health, and nothing suggests that it has.

## Record changes owed, once this is signed off

- `outpost-1-m75` says that rootworms once used the road. One still does.
- The gatherers left three summers ago, and the keeper stayed.
- One vein still runs, in the keeper's hall and below.
- Listens-Below leads the seven zealots and is the behemoth at the knot.
- Two of the three voriplasms in the record are here. The third goes.
- The chest belongs to the families in Helstrom.
