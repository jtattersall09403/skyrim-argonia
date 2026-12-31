# Sunstone Spire: a small puzzle dungeon on paper

**In a sentence.** One burning stone lights the whole place, and its chains only ever pull it towards you. Its light opens the doors, and it kills whoever stands in it.

**If you want to try the puzzles, stop here** and read [views.md](views.md). It has what the player sees, the plans, and what opens when, and no answers. The answers are in [answers.md](answers.md), and from here on this page gives them away.

This is a proposal. No place record, quest or lore has been changed. The plans are in squares of one metre. `puzzle.js` is the game to play on paper, and it plays this version. `spire.py` holds every wall, door and eye (its figures are in `spire.json`), works out where the light falls with the heights in, plays every gallery in every order, times the fight on the sand, and writes `plan.json` for the plan checker. `maps.txt` shows each gallery with the light in each of its places. This is the version made after the third review. What changed, and why, is in `rounds.md`.

## 1. What it is

**Kind.** Small puzzle. **Danger band.** Dangerous (D3), for a player of about level 25. **Areas.** Ten. **Length.** About ten minutes for somebody who knows every answer, and 40 to 60 for everybody else. The guide gives a small puzzle 20 to 45. This is a little over because it's in the third band and has a boss that can't be skipped, and an hour is where I'd stop.

**What the record says, and what is kept.** A stepped pyramid stands on the sea bed off Yobesh, and its yellow glass windows are lit. The top step is waist-deep in the sea. Four posts stand there round an altar and a basin of Hist sap, which the divers of Bell Station refill. A door behind the altar opens on a dry stair, carved with the tribe raising a stone on its chains. Inside is one great hollow with terraces round it and dead thorn along them. The sun stone hangs in it on four bronze chains, over a floor of sand. The walls tick with heat. Wardens lie where they dried. Five giant lizards live there, the largest on the sand under the stone. A warden's bronze rod with a chip of the stone lies on the lowest terrace, and the temple's chest is on the sand. All of that stays. The machinery is what issue 166 had already asked for: "The chains that carry the sun stone can still be worked. Different doors open as its light falls in different places."

### The seven answers

1. **What will somebody tell a friend?** "I had to leave my only bit of shade hanging on a wall and run home without it." And then: "Every time I moved the sun, from the very first time, something down on the sand got up and walked after it. I was leading it about for an hour before I met it."
2. **The best moment, and where.** The mouth of the lane. The way out has been standing open since you came in, you come running at it with the light in your hand, and the light in your hand is what shuts the door in your face.
3. **What it looks like from the door, how it's lit, and the shape that's only here.** A square walk round a hole 27 metres across, with a white-gold star hanging in the hole on four chains. Every upright thing throws a shadow as hard as a wall, and all the shadows point away from the star like the petals of a flower. When the star moves, the whole flower turns.
4. **What it sounds like, and where the sound stops.** Stone ticking as it heats and cools, quicker on the lit side. Chains. The ticking stops under the terrace, where it's cold, and that's how you know you're somewhere a lizard doesn't want to be.
5. **Who's in it, and what they want.** Three dead wardens who shut themselves in with what they were guarding. Lizards that want to be warm.
6. **The prize, and would you walk back for it?** A staff that throws the sun's fire. Everybody sees its point of light through a slit, and it costs two more pulls and a fight to get to. A chest of vakka stones and gold. Yes, for the staff.
7. **What does the player do here that they don't do anywhere else?** They pull the most dangerous thing in the building towards themselves, and decide where to be standing when it comes.

**What each room asks the player to realise** is a table in [answers.md](answers.md). No two rooms are the same.

### What the machine was for

**On an ordinary day.** The tribe were told by their Hist to gather the sun, and this was where they stored it. Every gallery has stone racks with rows of bronze-lined holes, hundreds of them. All but one are empty. Each hole held a small dull vakka stone. The last full rack is in the low gallery by the way out, and when the sun goes to the far side its eleven stones light up one after another, so somebody who has never looked at a carving still sees what the place was for. A stone fills only while the great one shines full on it, so every rack had to have its hour. A chain can only pull. It can't push. So there are four, one from each side, and whoever wants the sun over there has to walk over there and haul. Upstairs the hauler filled the racks on their own side, where the sun is nearest and strongest. In the low gallery the last filling was done from underneath, and there the edge of the floor shades the near wall. So a warden on the north side filled the racks in the south, and one in the south filled the north. It took two people, on opposite sides of the hollow, and each could see what the other was doing. The wardens expected to be standing in front of it, and that's why there's a stone hood before the end of every chain. They made one round of a gallery, and the last side of the round opened the way down, so nobody could go home early.

- **The middle gallery** was their garden: aloe for burns, and thorn to dry the cloths on. They crossed it under the shield. In the south-west they sank a bed below the light, for what won't grow in it, and a pipe brings it sap and rain. The basin on the top step stands open to the sky with its rim above the sea, and whatever the rain fills it with beyond the brim runs into the pipe. That's how the bed has stayed wet all this time with nobody to fill it. Warm wet leaf rots there, and it was in that leaf that they hatched the lizards. The two black eyes over the bed are its two gates. Whoever was working in the bed hung the shield on one or the other, and the way through on the other side stayed shut to anybody who came looking for eggs.
- **The lane** was a lock. A stone that's just been filled spills its light for about twelve seconds before it settles. One that's still spilling mustn't be carried in from outside, because thieves had tried it. So the outer slab shuts in front of a shining stone, and the inner one opens only to a stone filled in there, on the wardens' own side.
- **The sand** was where the full stones were let down to, and where the wardens kept the largest lizard, which slept warm and kept strangers out. They put the pin of the lift on its collar.
- **The lift** took the full stones up to the altar on the days when the tribe stood round it.

**On the last day.** A neighbouring tribe who had turned to Sithis came to stop them. Six of them got as far as the north walk. The wardens hauled the sun up behind them, and what's left of the six is there now, black, with their staves. Then the others piled boulders on the slab over the wardens' stair and went home. One warden died on the high gallery, half in and half out of a shadow. One sat down in the garden with the shield across their knees and a hand on the lizard they'd reared, and didn't get up. The third took the last shield off its peg, let the sun down to the bottom so that nobody outside should see it in the windows, went down to the lizard with it, and didn't come back. That's where the sun is when you come in.

**The lore, and whose it is.**

- *The Elder Scrolls' own.* "Long ago the Root-Whisper Hist willed its tribe to build the Vakka-Bok xanmeer to collect sunlight" (`story/lore/topics/loading-facts.md`, line 479). "Vakka stones, 'sun stones' in Jel, are bright yellow crystals of cut meteoric glass. Ancient Argonians stored raw magicka from the sun in them" (line 480). "Before Duskfall some Argonian tribes were told by their Hist to worship the sun or collect its power. These Sun-Blessed were later betrayed by their Sithis-worshipping brethren" (line 723). The aloe is Xal-Vakka, which grew at Vakka-Bok and soothed burns (line 509).
- *From our records.* The place itself, its stone on four chains, the basin of sap, the thorn, the wardens, the lizards, the rod, the mirror shield, the pyramid that "never cracked", and Bell Station's divers.
- *New.* That stones were filled in racks. The eyes, the shields' hooks, the lock and the collar. The pipe from the basin and the warm bed. That the lizards have lived since then: they've lain in raw sun magicka all their lives and haven't aged as they should, and in the dark they stop altogether, as a lizard does in winter, and don't age at all. The boulders on the wardens' stair, which Bell Station's divers cleared off so that they could stand at the altar.

### The story in the things

Nobody tells it, and nothing written explains it.

- **The Stair of the Haulers.** Bronze panels are let into the walls all the way down. Panel after panel shows people pulling on chains. Nobody pushes. The stone is always on the side of the people who pull. In another, people walk down past a wall of little lights.
- **The six in the north walk,** burnt where they stood, all facing the same way. Each has a black staff with a coiled end.
- **Fingernail marks** on the underside of the slab over the wardens' stair, and a neat stack of boulders beside it on the top step, with one of the divers' ropes round them.
- **Three pegs** on a wall by the lower cell, each with a different claw mark cut over it. One shield is in the hands of the warden in the garden. One is on the sand, under the largest lizard's chin. The third peg's shield is on the high gallery, burnt black on both sides, under the first warden: it was an ordinary one, made in a hurry, with no wax behind it.
- **A clay bowl** in the upper cell, with a small lizard drawn on it, and tiny tooth marks on the edge.
- **Where the lizards came from.** On the edge of the sunken bed six clay bowls stand in a row, the same as the one upstairs. Each has a different claw mark painted on it, and one of the six marks is on the Sunfed's collar. The other five lizards are the ones you meet.
- **What they live on.** Fat grubs in the wet leaf of the bed, and each other. There are small gnawed ribs at the foot of the chain on the west side of the garden. There were more than five once.
- **Every dead warden** has an arm across their face.

### Beside the worked examples

One job at a time, against both of the guide's small puzzle dungeons. **Same** marks a thing in common.

| The job | The House of Sliding Stones | The Moulting House | Sunstone Spire |
|---|---|---|---|
| What the player moves | A stone as big as a cart, on a track, by a winch. **Same:** a heavy thing that goes between fixed stops when you work it from the wall | Their own skin, left standing | The sun, by the end of a chain |
| What kills | Darts, for as long as you stand on a plate | Darts at whatever stands still | Light, wherever it falls |
| What keeps you alive | Walking behind the stone | Nothing. The skin is hit in your place | Shade that stands still, and you send the light round it |
| What opens the gates | A weight parked on the first stop, and the gate falls when it leaves. **Same:** moving on shuts what you'd opened | A weight on a plate or a pan | The light on an eye, or shade on a black one |
| What the hard room turns on | Two moving things and an order | Getting a beast to lie on a plate. **Near:** two pans and one skin, and the obvious pan is wrong | Which of two eyes gets the only shade, and when. It has to hang on both, one after the other. Then a light that shuts the door it opens |
| A thing you have to leave behind | A post under a gate | The skin. **Same:** you go on without what protected you | The shield, on an eye |
| The first death | Darts in the back, in the front hall | A crocodile, or darts | Two seconds in the light, or the lizard past the first door |
| Who jumps out | Skeletons in niches, on your side of the stone | People with spears, from a niche and a corner | A lizard round the sunny side of a hood, one under wet leaves, two that your own light wakes |
| Who's found alive | A keeper, two guards | People with spears, beasts in a pen | Nobody. Five lizards and the Sunfed |
| The big one | A man who works the winch himself, sends the stone at you and walks behind it | A haj mota that eats the skin, and sleeps on the plate that needed a weight. **Same:** a beast that goes where a thing you control is | A lizard that goes where the sun is |
| How the big one is beaten | His hammer sticks in the floor. A lane of darts hits him too | It isn't. It's used | Shut in the dark behind a door you lose by it, twice. Then the sun comes down on it |
| Is the prize in sight from the door? | Yes, behind bars | No | No. The staff's light is seen from the last gallery on. The chest is under a stone roof, and nobody sees it before they're on the sand |
| What the prize is | A buckler that turns arrows | The power itself | A staff of sun fire, and the temple's chest |
| How it ends | Bars lift, and you're back in the first hall | Among the hanging skins | You come up through the altar into the open air, in the sea |

That's two with the House of Sliding Stones and two with the Moulting House, and the two pans are near. They're the same likeness as the skin that you leave behind, so I haven't counted them again. Nothing more that's like either should be added. Before the second round it was five with the first. The chest in sight from the first walk, a shield that turned spells aside, and a way out into the first room are gone. The winches have gone too: you pull the ends of the four chains that our record already gives the stone.

## 2. The rules of the light

They're never told, and nothing here is a lesson. The first room can kill you in two seconds as surely as the last.

**The stone.** It's half a metre across. It hangs three metres above the floor of the high and the middle gallery, and three and a half metres *below* the floor of the low one. It has three places in each of the upper two and nine in the lowest, always seven metres apart. The place in the middle is called 0,0 here; the first figure counts east and the second south.

**The light burns.** It takes 8 health a second from the first moment, the same every second. At a little over one second smoke comes off you and your skin hisses. After two seconds in one go you catch fire and die, whatever your level. Two seconds in shade put you right again. So a run of 5 metres costs about 8 health, a sprint of 5 metres about 6, and nobody runs further than 10. Fire resistance and frost spells don't help. Potions do, but not after the second second. In the upper two galleries and on the sand it burns if it reaches your head. In the low gallery it comes from under the edge of the floor and never lies on the floor at all, and there it burns if it reaches your chest. No other light burns.

**A chain pulls the stone one place towards you.** The stone hangs on four chains, and the end of each comes out of the wall on its own side, with a ring on it. You haul for one second, and three seconds later the stone hangs seven metres nearer. It never lets out. The squares it lit go on burning until it's halfway, and then the new ones start, so nobody gets a free run while it moves. When the stone can't come nearer, the ring gives a hand's breadth and stops dead.

**The doors have eyes.** Each door is a bronze slab as wide as a passage, and a line of bronze runs along the floor and up the wall from it to its eye, a glass as big as a fist. In the high gallery and the garden it's 2.3 metres up, with a small stone hood over it and a sill under it. The sill is as deep as a forearm, and it keeps off light from a stone that hangs in a lower gallery. In the low gallery it's in a round hole at the height of a belt, 1.2 metres up, and has no hood, because there the edge of the floor does the same work. The hood is why an eye sees the stone in some places and not in others. Anybody who stands under it can see which way it opens.

**The wardens could see how their eyes stood.** On the back of every hood, facing whoever pulls the chain, a square as wide as a hand is cut in the stone, with a glass bead where each eye of that gallery is. A bead glows while the light is on its eye. It doesn't show which slab an eye belongs to: only the bronze lines do.

**The way down is marked.** The slab that leads on has a frame of small carved figures, all walking downward. It can be seen across the hollow.

- **A yellow eye's door is open while the light is on the eye.**
- **A black eye's door is open while it isn't.**
- The slab waits until nobody's under it, and then drops in half a second. If you run in under it as it falls, that's 88 health, and you're thrown clear on the side you came from. *The sign:* the floor under every slab is scored by its edge, and at the first one there's a dried forearm on the far side, cut off square.

**The warden's shield.** Bronze, waxed black behind, a metre high. Held up towards the stone it makes shade as big as you are, but only at a walk. There's a hook over every eye of the high gallery and the garden, and none in the low gallery, and the shield's grip fits it. Hung there, it keeps that eye dark. You hold it towards the stone and not towards where you're going, so you cross a gallery sideways, and a lizard comes at you from the side that isn't covered. It can't be lost, and it never leaves the garden: it has to stay hanging for you to get out. If you leave the building with it hanging somewhere else, it's back with its warden.

**The small stones.** Dull yellow, as big as an egg. Eleven are left in a rack at the way out of the low gallery. While the sun is on the rack they shine like little suns. So does one that you set in a cup, when the sun is on the cup. Take a shining one and the light goes with you, all round you, for twelve seconds, and then it's dull again. It doesn't burn, and your hands stay free. It works the two slabs of the lane and nothing else, and it wakes lizards. You carry one at a time, and it can't be dropped or sold.

**The lizards are cold-blooded.** In the light they're fast, and the hide of a small one is so hard and hot that a blow does half its work. What counts is where its head is. After three seconds in shade a small one slows to a walk, and after seven it stops, wherever it is, stiff as wood, and any blow does three times the harm. Three seconds of light wake it. One that nobody has woken is stiff if you find it in the dark, however long you've been away. So you don't fight one where it lies, on a floor that burns you: you back into a shadow and let it follow, or stand between it and the light, or pull a chain and take the light off it.

**The small ones' figures.** Four metres long. 130 health: five good blows of a sword in shade, nine in light, two while it's stiff. A bite takes 39 and reaches a metre past its nose. A slash of a front foot takes 39 and reaches to the side it's on, for whoever steps round to the shoulder too soon. A leap takes 39, covers six metres, and wants three metres to start. One that's cold doesn't leap. It runs at 5 metres a second warm and 1.5 cold. Those are our own settings, on our own copy of the creature. It sees 16 metres and hears a run at 12.

**What isn't there.** No count of moves, nothing to reset. The machinery goes anywhere it could go before. In every gallery, from every state you can get into, you can still get out (section 9).

## 3. The plan

Every gallery is 37 metres square on the outside. The walk is five metres wide. The hollow in the middle is 27 metres across from lattice to lattice. Letters: `#` stone, `:` bronze lattice, which you can see and be burnt through but not pass, `y` a door with a yellow eye, `b` one with a black eye, `E` an eye, `W` the end of a chain, `S` the shield, `@` the way in, `X` the way out. North is up. `plan.svg` has every level to scale with the rooms, the lizards, the traps and the prizes, and `maps.txt` has the light.

**The building from the side.** Everything is measured from the sand.

| Level | Floor | Ceiling | What's between it and the next one down |
|---|---|---|---|
| The top step, under a metre of sea | 34 | open sky | The stair of the haulers goes down 10 metres over 24, inside the north wall |
| High gallery | 24 | 31, a tall painted hall | 3.2 metres of stone |
| Middle gallery, the garden | 18, and 16.4 in the sunken bed | 20.8, so low that you can lay a hand on it | 1 metre. The low gallery's roof comes down to 15.4 under the bed |
| Low gallery, and the lane behind its south wall | 12 | 17, and 15 in the lane | 7.5 metres. A winding stair at the west end of the lane goes down 12 |
| The ring under the terrace, and the court of sand | 0 | 4.5 in the ring, the roof of the hollow at 31 over the court | |

The burning stone hangs at 27, 21 and 8.5 metres, and in the end lies on the sand. The sea bed outside is about level with the garden's floor, so there's no daylight below the high gallery. All the light comes from the stone. The two wardens' cells lie outside the north and the south wall, with a stair of 14 metres from each to the gallery below. The barred stair starts in the lower cell and goes up 16 metres, about 90 metres long, round the outside of the east wall to the altar. The plan checker has the place, floor and ceiling of every one of these (`boxes`), and none of them comes within half a metre of another.

**Between the walks and the hollow** there's a lattice, from the floor to the roof, with no gap wider than a hand. So nobody falls into the hollow, climbs out into it or gets from one gallery to another by it. There's no edge in the whole building to fall off or be pushed off. It has no solid foot. The light comes in under the bars as well as through them and lies on the floor, which is how you see where it's safe, and from right beside the lattice you can look down and see the sand. The one exception is along the sunken bed, where the lattice stands on a stone kerb 1.2 metres high. Without it the light would slant down on the head of whoever stood in the trough. With it, the light goes by 40 centimetres above them, and still reaches the two eyes over the pier.

**Light from another storey.** `spire.py` tries it, with the heights in. When you first come in, the stone is at the bottom and in the middle, and it reaches no square of the high walk. If you go back up later, with the stone hanging at the garden's level, up to 316 squares of the high walk are lit from below, and with it at the low gallery's, up to 34. Then up to 69 squares of the garden are lit as well. Each of those has its table. From the stair to the ring that hauls the sun up again there's never more than one lit square to cross, and whoever steps back into the garden from the lower cell is in shade. No eye sees a stone in another storey, because of its hood and its sill.

**The pipe.** Sap and rain leave the rim of the basin at 36 metres, a metre above the sea, go into the wall behind the altar at 34, and run down inside the outer wall on the west side, past the high gallery's floor at 24. The pipe comes out over the sunken bed at 19. The bed's floor is at 16.4, and there's a drain in its corner as wide as a wrist, which goes down inside the south wall and drips from the roof of the ring, at 4.5, into the sand. It's downhill all the way.

**The plans of the three galleries,** with every slab and its eye and what stands open when, are in [views.md](views.md), sections 3, 5 and 7. The letters there are the ones used here. The low gallery's fallen corner is filled from floor to ceiling for good, and the spur of stone that runs north from its south walk is caged in bronze, with the end of the south chain at the end of it. The nine places of the sun are named by the compass.

### The lane behind the south wall

```
#####################|###
###############C#####.###
##..|C..z..............##
##X.|z.................##
##..|..................##
```

It starts at the doorway near the east end of the south walk (top right) and runs west. `|` is a slab, `C` a cup, `z` a lizard, `X` the head of the winding stair. The first cup is fed through a slit in the wall, and the light reaches it only with the sun north-east. On the walk side, a step west of the doorway, is the rack with the eleven small stones, and it's lit with the sun anywhere along the north. From the inner cup to the last one is about 10 metres.

### The sand, 0

```
.....................................
.....................................
.....................................
...................................W.
.....................................
.....###########NNNNN###########.....
.....#..................P$E....#.....
.....#..................PPP....#.....
.....#..................PPP....#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#..............BBB........#.....
.....#....CCC.......BBB........#.....
.....#....CCC.......BBB........#.....
.....#....CCC..................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#..................AAA....#.....
.....#......DDD.........AAA....#.....
.....#......DDD.........AAA....#.....
.....#......DDD...........L....#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#....E....................#.....
.....###########SSSSS###########.....
.....................................
.W...................................
.....................................
.....................................
............@........................
```

`A` to `D` are standing stones, three metres and a half thick and 6 tall, each with a point on top. `P` is the lift in its cage, with the chest `$` on it. `L` is the last brake. `N` and `S` are the two arches, five metres wide, each with a slab of its own. `E` are their eyes, both yellow, and `W` the ends of the north and the south chain. Each hangs in the outer wall of the ring just round the corner, 17 metres along from its arch. `@` is the foot of the winding stair. The court is open to the light. The ring round it is dark.

- The **north arch** is shut while the sun is in the north, and the **south arch** while it's in the south. With the sun in the middle both are open, and with it lying on the sand both are.
- So one is always open. The low gallery leaves the sun in the north-east, so on arrival it's the south one.

### Walls that are meant to work one way

| Wall | How high, and its shape | Somebody gets up it anyway |
|---|---|---|
| The court, up towards the galleries | 12 metres to the lattice. It isn't the height that stops anybody. Above the ring's roof the wall is in the light wherever the stone is, so whoever hangs on it burns, and there's no ledge | They reach a closed lattice, with nowhere to stand. They come down. Nothing has changed |
| The four standing stones | 6 metres, ending in a point | Whoever hangs on one has no hand free. The Sunfed goes back into the light and heals. Nobody can stand on top and shoot |
| The chains, the bars of the cage | The chains hang in the open light. The bars end under the low gallery's floor | The same as the wall |
| The last slab of the lane | Shuts behind you when the light of the small stone goes out, because it's up only while a shining stone is in the cup | A bolt on the stair side keeps it up for good, so the way back up is always there |
| The slabs | Smooth bronze into a slot in the roof | |
| The lift | The gate of the cage shuts when the pin turns, and the slab behind the altar shuts after you. There's no handle on the outside | They'd be standing on the finished side of everything. Nothing needs them below |

## 4. The rooms, in order

Read down the columns: no two areas running are the same.

| Area | Size | Height | Shape | The way through | Light | What's round you | What's done there |
|---|---|---|---|---|---|---|---|
| 1. The top step and the stair | 14 x 10, then 24 x 4 | sky, then 3.5 | A platform, then a straight stair | Down | Daylight, then none | Sea, carvings | Look |
| 2. The high gallery | a ring of 37 x 37 | 7 | A tall ring | All the way round, back to where you were | From level, hard bars | Painted walls, racks, burnt people | Send the sun away from you |
| 3. The upper cell | 9 x 5, and a stair | 2.6 | A box | Down a narrow stair | One blade from a slit | Somebody's bedroom | Sleep. Let the sun down |
| 4. The garden | a ring of 37 x 37, with a bed of 9 x 5 | 2.8, and 4.4 in the bed | A low ring that dips through a wet green bed | Down into the bed, once round, and into it again from the other end | From level, under a low roof. None in the bed | Beds of ash and dead thorn. One that's alive | Decide which eye gets your only shade |
| 5. The lower cell | 9 x 5, and a stair | 2.6 | A box with three ways out | Down, or up and home | A slit | Three empty pegs | Open the way home |
| 6. The low gallery | three sides of a ring, and a spur | 5, and 3.4 under the bed | A broken ring with an arm over the hollow | Back and forth, never round | From underneath, on the ceiling | Bare, crazed stone, too hot for paint | Learn light backwards |
| 7. The closet | 4 x 6, three steps up | 3 | A cupboard | In and out | One slanting bar | A staff in a socket | Take something and not be caught |
| 8. The lane | 21 x 3 | 3 | A straight dark passage | West, against a clock | What you bring in | Two beasts like statues | Bring the light in dark |
| 9. The ring and the court | 128 round, and 25 x 25 | 4.5, and 31 | A dark ring round a bright shaft | Wherever the fight goes | Straight down on white sand | Four standing stones | Starve it of the sun |
| 10. The lift | 3 x 3 | open | A cage | Up, and out through the altar | The light going down past the bars | The court, for the last time | Go home |

**Where the surprises are, what sets each off, and where you are when it does.**

| Surprise | What sets it off | Where you are | Where the creature is |
|---|---|---|---|
| The slab falls behind you in the high gallery | The sun coming up | At the north chain, five metres from it | |
| Something gets up on the sand, and walks | The sun's first move, and every one after it | Against the lattice, in a patch of shade between three and ten metres from the chain. It lies still for four seconds before it gets up, so there's time to go and look | Under the stone, or on its way there |
| The high lizard wakes | A run within 12 metres | Coming through the north-east door | Asleep in the middle of the walk, seven metres past the door. That spot is lit with the sun in the middle and in the north, so it's warm when you come however you played it |
| The thing under the leaves | Coming within three metres of its head, with the shield or without it | On the south steps of the bed, or beside the heap. The pier's steps are at the other end, and somebody who comes in from the west, hangs the shield and goes out again never gets nearer than three and a half | Under wet leaves, with its head toward the foot of the south steps. Its bed is warm, so it's never cold |
| The lizard round the hood | Hauling on the east chain of the low gallery | With your back to the hood | Along the foot of the hood on its sunny side, where the light falls wherever the sun is |
| The shade goes from the spur | A pull from the south chain with the sun in the east | At the end of the spur | |
| Eleven stars light up | The sun coming to the north | At the north chain, three steps west of it, past the end of the hood, looking right across the hollow at the rack | |
| The closet shuts | The next pull, from the west chain | Thirteen metres from its door | |
| The closet's mirror | Lifting the staff | At the socket, on one side or the other | |
| The slab in your face | A shining stone within four metres of the lane's doorway | Running at it | |
| The two in the lane | Three seconds of a shining stone within six metres | Between the first cup and the last | 7 and 10 metres from the first cup, facing you |
| The Sunfed wakes | A run on the sand, coming within three metres, a loud noise, or a blow | In the court | Under the stone |
| It breaks a slab | A third of its health gone while it's shut in | Beside it, in the ring | |
| It comes through the arch | A shot from the ring in the third part | In the dark, where you thought nothing would come | Under the sun, and usually 12 metres off or more |

**What you see in each area** is in [views.md](views.md), and what you're meant to work out is in [answers.md](answers.md). Here is what's there besides, what happens, and how it goes wrong.

### Area 1. The top step and the stair of the haulers. "Look at the pictures. Nobody else will tell you."

**What's there.** The altar, the basin (the sap isn't yours, and drinking it does nothing but anger Bell Station), four posts, three pearls. The stack of boulders has a diver's rope round it. On the stair are four bronze pictures, over and over, down both walls, and you need a torch to see them.

**Cover.** None. Nothing here can hurt you.

### Area 2. The high gallery. "The way out is next to you, and it opens when the sun is as far away as it goes."

**What happens.** Haul on the ring by the way in and it doesn't stop. It runs for six seconds. The sun comes up out of the floor of the world, the shadows drop down the walls and settle, and the slab behind you falls. The slab to the east opens. You're shut in with it. And down on the sand, four seconds later, the long pale thing gets up, walks until it's under the light again, and lies down. The six at the west end have burnt again a hundred times, and now you know what did it.

**What to notice about the light.** The paint is bright where the panels shade it, whatever the sun does, and bleached white everywhere else. The dead warden at the north-east door lies half in a shadow, and the half that isn't is black. Beside them is a round shield, black on both sides.

**Cover.** Shade, and the room is made of it. Panels and standing stones throw about twenty bars of it, and each time the sun moves they swing. The longest run you have to make in the light is about six metres.

**How a first-timer dies.** They follow the shortest line round the corner. Or they fight the lizard where it's lying.

**What you find.** 60 gold and a ring on the warden at the door.

### Area 3. The upper cell. "Sleep here. The sun goes down when you say so."

A stone bed, a clay bowl with a small lizard drawn on it and tooth marks on its rim, a brake in the floor, and a slit that shows a hand's breadth of the hollow. Pull the brake and the sun sinks one storey and swings to the middle. The door you came by shuts, because its eye goes dark, and the slab at the foot of the stair opens, because the sun is now level with its eye. Nobody can walk the next gallery in the dark and learn it. There's a health potion in the bowl. **Cover:** none, and nothing comes in here.

### Area 4. The garden. "One piece of shade, and three things that want it."

**What to notice.** Thorn stands only where the light never falls, wherever the stone is. Everywhere it does fall, the thorn went years ago. Nobody says so. Somebody who sees it has a map of every safe place in the gallery.

**The shield.** With the sun in the middle the second warden is in the shade. Nothing stops you taking it. The hollow worn in the floor under their hand is where a lizard lay for years.

**The sunken bed.** Down here nothing can burn you. Hang the shield on the eye with the figures, and you hear the way out open, 16 metres off, behind the shut slab at the far end.

**What has changed when you come back.** The first time you were in the bed you came from the west, went up the west end of the pier, and nothing stirred. This time you come down the south steps, into the dark, and the dark has been safe for an hour. A heap of leaves at the foot of the steps stands up. It's what lay under the warden's hand. Shade doesn't stop it, because the rotting leaf keeps it as warm as the sun would. *What there is to notice,* the first time through: every plant in the bed leans to the light but the ones round that heap, which lean away from it. *What beats it:* cold stone. Back out up the steps to the first bar of shade on the walk, three metres past the slab, and across to the far side of it, so that its head stops in the dark. It follows you out of its bed, and in three seconds it slows, and in seven it's stiff. *What doesn't:* the pier, where it's in the light and so are you. Whoever goes up to the heap on the first visit wakes it then, and has the fight early, with the shield on their arm.

**What you find.** The shield. On the warden, a string of vakka beads worth 180 gold. In the bed, three leaves of the old burn-plant, Xal-Vakka. Each heals 50.

**Cover.** Shade from the panels and the thorn, as before. Then for 14 metres you have shade of your own, and then you give it up, and it's 125 metres before you can touch it again. In the bed the whole room is cover from the light, and none at all from what lives there.

**How a first-timer dies.** They hang the shield, hear the way out open, and set off as easily as they came. Or they stand in the dark at the bottom of the steps and wait for the thing to go stiff.

### Area 5. The lower cell. "Three pegs, and the way home."

Three pegs on the wall with a claw mark over each, all empty. A mat, a brake, a slit. A second stair going up, with a bar across it on your side. The brake is a lever, like the one upstairs. It lets the sun down past the low gallery, and the slab at the foot of the other stair opens. Lift the bar, and the narrow stair takes you home, now or whenever you like, and lets you in this way for ever after. **Cover:** none, and nothing comes in here.

### Area 6. The low gallery. "Everything you know about the light is upside down."

**How you see where it burns.** The floor is never bright here, so looking at your feet tells you nothing. The panels, the back wall and the ceiling are lit, and wherever the light comes in past the edge of the floor there's dust hanging in it: a slanting sheet, as clear as a pane, whose lower side is the lower side of the light. It burns you when it reaches your chest. Where you can walk with the sheet over your head you're safe, and where it cuts you in two you aren't.

**Who's there.** One lizard lies along the foot of the east hood, on the side towards the hollow. The light falls there wherever the sun is, so it's always warm, and from the walk you can't see it. When the chain runs, it comes round the end of the hood behind you. *What there is to notice:* the last hand's breadth of a tail, the colour of the stone, sticks out past the south end of the hood. *What beats it:* the walk by the wall is dark, so go along it. It has to come after you out of its sun.

**The other trap.** The hood at the end of the spur shades you from the north. When you pull from there with the sun in the east, the sun comes round the hood. You have about a second and a half to get off the spur. *What there is to notice:* the hood is on one side of the chain only.

**Cover.** Panels, stones, and the edge of the floor, which is the best cover of all and looks like nothing. The racks hide nobody. On the spur there's only the hood.

**How a first-timer dies.** They go and stand as far from the sun as they can.

### Area 7. The warden's closet. "The careful side is the wrong side."

**How you find it.** In the west walk there's a slab two metres wide, with a slit beside it as thin as a finger. There's always a point of white light in the slit. Anybody who passes sees it. The slab's eye wants the sun south-east. Somebody on the shortest way finds it shut, with the light in the slit, and goes on without it: that's the price of being quick. Somebody who wants what's in there pulls the sun east as well before they come. The slab is open when they get here, and the chain that they need next, thirteen metres further on, shuts it.

**The trap.** The staff's weight keeps a bronze shutter up in the wall. Lift it and the shutter drops, and behind it is polished bronze that throws the bar of sun at the north side, where anybody careful is standing. It takes 53 health at once and then burns like the rest until you're out of it. *What there is to notice:* the shutter has a clean line round it. On the north wall is the grey shape of a person with one arm out, and all round it the plaster's bleached. *What beats it:* take the staff from the south side, across the bar. Or put it back.

**Cover.** One corner, and it's the narrow one. **What you find.** The rod: a staff that throws the sun's own fire. A wound that it makes doesn't close in the light, and that's worth having downstairs.

### Area 8. The lane. "Bring it in dark."

**What happens.** With the stone dull they're statues. Set it in the cup, let it fill and take it out, and you're carrying the sun towards two things that have been waiting for it for years. Three seconds later they're awake, and you have about nine seconds left. *What beats it:* kill them first, while they're stiff, which takes two blows each and makes no sense until you've thought of what the light will do. Or be quick: at a sprint it's about two seconds from cup to cup, and they need three to wake. Then they're behind you, for as long as the stone still shines.

**When the stone goes dull** the slab comes down again. On the stair side there's a bolt, and once it's drawn the slab stays up for good. If the light dies on the way, go back to the inner cup. The sun hasn't moved.

**Cover.** None, on purpose. It's three metres wide, and they fill it.

### Area 9. The ring and the court. "It's only quick while it's warm, and you're the one with the sun on a chain."

**From the door.** You come down in the south of the ring, in the dark, with the end of a chain round the corner to the west and the south arch open a few metres to the east. Through it there's white sand, four standing stones, and the stone burning higher than a house. Across the sand, in the corner, is a bronze cage with a stone roof, dark inside, with a chest in it. Under the stone, in the light, something the length of a barge is lying with its chin on a shield.

**What happens.** Section 6. **Cover.** Section 6: the stones, the arches and the sun itself.

**What you find.** The chest: vakka stones and gold, and the temple's treasure. The third warden's bronze mirror shield, which takes a good part out of any fire. Its grip has been bitten through.

### Area 10. The lift. "Up through the altar."

Section 7.

## 5. The puzzles' answers

They're in [answers.md](answers.md), with the likeliest wrong tries, what being wrong costs, how the garden was found, and how often somebody who does anything at all gets out.

## 6. The Sunfed

**What it is, and why it's here.** The wardens' pet. It hatched in the garden, as long as a hand, they drew it on a bowl, and it has lain in raw sun magicka ever since. It isn't guarding anything. It goes where the light is. The pin of the lift hangs from the ring on its neck, because the wardens put it where nobody would take it.

**It can't be skipped.** The chest and the only way out from here are behind the same gate, and the pin opens the gate and works the lift. The pin is under its jaw, riveted to the ring. While it's alive nobody can get at that, however softly they come: it wakes when anybody comes within three metres. The chest can't be reached through the bars. The way back up by the bolt is still there for somebody who's had enough, but they leave with nothing.

**What you have to work out.** "Get it out of the light, and shut the light out."

**How it comes in.** You've been leading it about since your first pull. Whenever the sun moves, in any gallery, it lies there for four seconds more, gets up, walks until it's under the stone again, and lies down. It pays you no attention until you set foot on the sand. When you come down it's lying where you left it.

**If you run straight at it.** From the south arch to where it lies is 20 metres, in the light. That's four seconds, and you burn in two. You have to go by the shade of the stones, and by the second one it's up.

**Its figures.** Nine metres long, two and a half wide, two high at the shoulder. The court is 25 metres square, so it's less than three times its length each way. That's on purpose: it fills it, and the four stones cut the court into lanes. The ring adds 128 metres of passage. 870 health, a lesser boss of this band: 30 good blows from a health-first player's sword, 13 or 15 from the other two. We set its speed ourselves, at 5 metres a second warm and 1.5 cold. In shade it's as quick as ever for six seconds, then it's slow and doesn't leap, and after ten it's stiff. While it's stiff every blow does three times the harm, and it stays stiff until it's had three seconds of light or lost the third that it's in. No blow takes it past the end of the third it's in. It can't be paralysed or calmed.

**In every part, in the light, with nobody within nine metres,** its wounds close at 58 health a second, back to where that part began, so a whole third is closed in five seconds. It goes on healing while it runs across the light at somebody, until it's nine metres from them or in the dark. A creature that you've called up doesn't count as somebody. So nobody wins by shooting from a distance. A power attack from the health-first player does 58 and closes in a second. An arrow does 67, or 133 from hiding, and closes in little more than one second, or two and a bit. A spell from both hands does 132, the same. To take a third of 290 before it lands on them four seconds later, an archer would need an arrow from hiding and then six more, one every 0.7 seconds. The mage would need a spell from both hands every 1.4 seconds, four in all. One of those costs 2.8 times the 133 magicka of a [Fireball](https://en.uesp.net/wiki/Skyrim:Fireball), before skill and perks bring it down, and the mage has 244. Trial 6 times a full draw of the bow, and the healing goes up if that's quicker than we think. In the first two parts there's one exception: a wound from the rod stays open for twenty seconds. Somebody who went back for the staff can start each of those parts from the mouth of an arch, a second in the light at a time, and the first few blows last. Somebody who didn't can see, each time a wound closes, what the thing in the slit was for. In the third part its hide has split and the light gets into every crack, and then nothing done from more than nine metres stays open, whatever did it.

### The first two parts: the doors

The end of the south chain hangs in the outer wall of the ring just round the south-west corner, 17 metres along from the south arch, in the dark. Bring the sun to the middle, so that both arches are open and one more pull shuts yours. Wake the beast from the arch, with a shot, a spell or a run on the sand. From the dark of the ring you see an end of it at the most, and from most places nothing, so you do it from the mouth of the arch, in the light, and you've a second to spare. It takes two seconds to get up and nearly three and a half to reach the arch. You need three and a half to reach the chain. Then:

| Second | You | Its head, along its own way from the arch | Between you | What it could do now |
|---|---|---|---|---|
| 0 | Take hold as its head comes under the arch | 0 | 17 m | Nothing reaches |
| 1 | The ring's down. Go, up the west side | 5 m | 12 m | It's just near enough for the long leap. It has to stop and growl for a second first, and by then you're round the corner. It goes straight, and ends against the wall |
| 2 | 6 m on | 10 m. Its tail is through the arch | 9 m, the nearest it comes is 8.6 | The lunge covers 6 m and lands short |
| 3 | 11 m on | 15 m, cutting the corner | 10 m | The same |
| 4 | 16 m on. **The slab falls** | 20 m | 11 m | Now it's straight behind you. It stops and growls before a long leap, for a second, and in that second you're five metres further off |
| 6 | 27 m on | 30 m | 11 m | The same |
| 7 | 32 m on | 34 m | 12 m | It slows. No more leaps. It's been in the dark for six seconds, because light comes in at the arch until the slab falls and lies five metres along the ring |
| 9 | Stop at 40 m, and turn round | 37 m | 11 m | A bite, if you go to it |
| 11 | Go back | 40 m, stiff | 9 m | Nothing |

The figures come from `spire.py trap`. In it the beast is two and a half metres wide and takes the shortest way to you that a body that size can take, so it cuts the corner and doesn't run to the chain first. The way round to the north-east is the same turned about.

**How sharp you have to be.**

| When you take hold | The nearest it comes |
|---|---|
| Two seconds before its head is under the arch | It's inside with its tail exactly as the slab falls. Any sooner and it's shut out |
| A second before | 8 m |
| As its head comes under | 8.6 m |
| Half a second late, or half a second lost in turning round | 7.2 m, and the lunge lands short |
| A second late | 5.3 m, and the lunge has you: 65, and it's the price of being late |

If you're much too early it's shut out, and stands in the light healing. Nothing's lost but the time. All this needs its speed to be 5 metres a second. At 6 it would come to within 4.6 even if you were on time.

**If it turns round instead of coming after you,** it goes back to the slab, and there's no light there. It's stiff ten seconds after the light goes, wherever it is. Nothing here needs it to be unable to turn.

**In both parts, stop at 40 metres.** The other arch is open, and its light lies across the ring 46 to 48 metres from the chain. The only time it doesn't is the first part with the sun in the east, which is where the low gallery leaves it.

Stiff, it takes 87 from a good sword blow, so four blows finish a third. A blow every second and a half on something that doesn't move is six seconds. You have as long as you like, since no light comes in here. When the third is gone it shudders from end to end, is warm for a moment out of pure rage, and goes through the slab you shut on it. That arch is open for good.

**In the second part** you do the same with the north arch and the north chain, just round the north-east corner. The seconds are the same, and three things make it harder.

| What's different | What it does to you | What you do |
|---|---|---|
| The sun is in the south, where you left it, and the first pull only brings it back to the middle | You have to haul twice, with the beast awake, and nothing falls the first time | Pull once as soon as it's gone out of the south arch, while you still have the ring to yourself |
| The south arch can't be shut | It can come at you round either side of the ring, and the longer way is dark for only part of it | Stand where the north arch is much the nearer. If it comes by the south, it has 56 metres of dark to cross and it's stiff long before it gets to you. You've lost no door, but it's stiff out there with the light 20 metres behind it, and that's a third you can still take |
| With the sun in the north, light comes in at the broken arch and lies right across the ring | It can't be shut out any more. If you run on round, you run into it at 46 metres, and you burn | Stop at 40, as before |

It breaks that slab too.

### The third part: the sun

There's nothing left to shut, and it won't stay in the ring any more. It fights you round the stones. When you keep it in the shade of one for a second and a half, it turns away and runs to lie right under the sun.

**If you stay in the ring and shoot,** it answers. With the sun in the north or the south there are 50 to 84 dark squares, by how it's lying, that see some of it: its head, its side or its tail. About twenty of them see its middle, from 9 or 12 metres. With the sun in the middle there are 16 to 35, and they see only an end of it, from 10 metres or more. From the first shot it takes two seconds to get up, and then it comes for you by the shortest way and makes its long leap, through the arch or from inside the ring. It lands on where you stood between four and nine seconds after that first shot, and `spire.py ring` tries every one of those squares. There's no stone in there for it to stun itself on. It comes down on its feet, turns, and goes straight out again, and from the squares near the arch it's back in the light within three seconds. If you stepped aside you've time for one blow. The further round the ring you stand, the longer it's in the dark: up to seven seconds, and nearly ten once the stone is on the sand. After six it's slow. That's your reward for drawing it in deep, and it's worth a few blows. Five seconds after it's back in the light, everything you did has closed. So you can go on like that for as long as you can go on stepping aside, and you've won nothing.

On the east side of the court there's a lever, in a slot in the sand, right behind stone A. You've pulled two just like it. The other two let the sun down. It's in A's shade whenever the sun is in the north or in the middle.

Pull it when the beast is lying there, and a second and a half later the sun comes down on its back. That's 290, which is all it has left. Pull it too soon and the stone lies on the sand for the rest of the fight. Both arches are open then, there's nothing to drop, and the light comes along the ground and throws the shadows of the four stones right to the walls. That's slower and it's still a fight: you keep a stone between it and the sun, it stiffens in those long shadows, and you finish it by hand.

| Second | You | It |
|---|---|---|
| 0 | At the lever behind stone A, with the stone between you and the sun | Beside you, in the shade |
| 1.5 | Still there. It bites or slashes once in that time, and the stone's at your back | It turns away |
| 1.5 to 5 | In the shade. You can't see it from here. You can hear it run, 16 metres round the stone, or lean out into the light and look | Running to lie under the sun. It leaves its back to you |
| 6 | You hear it go down on the sand. Pull | Lying down |
| 7.5 | Still in the shade | The sun lands on it |

The hard part is standing with your back to a wall beside something nine metres long, and then not pulling when it goes. Somebody who pulls as it turns away drops the sun on bare sand.

**Or pull it first of all,** while it's asleep. It takes the first third at once. But the arches never shut again, and the other two thirds have to be won by the long shadows. That's a real choice.

### What it does

It has only the attacks that its body has: bites, slashes with either front foot, and two leaps. What announces each one is taken from the movements that its body has too. The seconds are what we're after, and they're set from the game when somebody has watched each one.

| Attack | What it looks like | What beats it | What doesn't | What in the room stops it | How long you have, and blows | In the ring |
|---|---|---|---|---|---|---|
| **The lunge,** 65. The short leap, 6 metres, when you're within 6 | It crouches where it stands. 0.9 seconds | Step to either side as it leaves the ground | Going back | A stone, or a corner | 3 seconds, 1 to run in: one blow, two for a quick weapon | Only if you're late |
| **The slash,** 39, bleeding | It steps onto one front foot. 0.6 seconds | Go to the side that foot is on | Stepping round its head to the other side, which is where everybody goes after the lunge | Nothing. It's too close | 2 seconds: one | Never. You're 9 metres off |
| **The bite,** 39, poison 5 a second for 6 seconds | Its head draws back. 0.7 seconds | A step back, and in as the head passes | Standing at its nose to hit it | A stone | 2 seconds: one | Never |
| **The long leap,** 88. 12 metres in a straight line, from 6 metres or more | It stops, plants its feet and growls. 1.2 seconds | Something solid between you, a step aside at the last moment, or being round a corner | Going straight back from it across the sand. The court is 25 metres wide and half of that's in the light | A stone or a wall. It reels, and stands there | 5 seconds at a stone: three. Otherwise one | In the first two parts it ends at the corner, and you're round it. In the third it comes through the broken arch with it at anybody who shoots from in there. It lands on its feet and goes out again: one blow |
| **The thrash,** 65, all round it to 4 metres | It staggers, then slashes to both sides. 1 second. Only as each third ends | Be gone | Staying for one more blow | Nothing | None | Yes, after the last blow. Back off along the passage |

**Counted.** On the sand a blow lands about every five seconds, and the light allows you two of them at a time, so 30 blows straight is two and a half minutes of never being wrong. With both doors and the sun it's eight blows, and the rest is running and hauling: about four minutes. The clever way isn't quicker. It's just possible.

**The light is on you too.** Between the stones you burn as you do upstairs. The shade of a stone is five to eleven metres long while the sun hangs, and moves when you pull. The air round the beast isn't hot, and it needs no other trick.

**For each sort of player.** The health-first one can stand one mistake more, and still needs the doors. The stamina-first one's sprint makes the trap easy to close. An archer has no safe spot. In the first two parts they can shoot it from the mouth of an arch, and then it gets up and comes, and what they shot from there closes again. In the third it leaps through the arch at them. What an archer does best is shoot it while it's stiff. The mage has the least health, and the long leap takes half of it. A creature they've called up can stand in the arch and hold it there, and that's a good way to hold the door for the chain, though its wounds close all the while.

**What it leaves.** The pin, on a broken ring. The mirror shield. Its skin, which makes one good thing. The small ones stop attacking when it's dead, and only bask.

**If one of the others is dead already.** No door, cup or chain needs a lizard alive or dead.

## 7. The short way out

The pin opens the gate of the cage, and then fits a socket in its floor. Turn it. The gate shuts, something as heavy as a house lets go inside the wall, and a chain begins to run. The same pin frees the sun's chain, because the wardens never left the sun hanging with nobody below. If it's still up it sinks past the bars, and the shadows of the four stones stretch out across the sand and climb the walls. That's four seconds. Then it's dark, and there's the sound of the chain for a little longer, and then of water.

You step out from behind the altar on the top step, in the open air, up to your waist in the sea, with the basin of sap over your head. The slab closes behind you and it's part of the altar's carving again. Whoever goes down the stair a last time can look through the lattice at the sun lying on the sand, and at their own shield on its hook across the garden. The windows under the water are still lit, from lower down.

**Afterwards.** The sun lies on the sand. Every black eye is dark, so the way in and the garden's way out are open, and the barred stair too. If somebody hauls the sun up again from the high gallery, everything works as it did. The bolt, the broken arches, the bar and the dead stay as they were left.

## If you come at another time

No quest sends anybody here, so the start says only what is in front of you: a stepped pyramid with lit windows, an altar, a basin, a doorway. Bell Station is learnt from the dipper and the divers' rope.

- **Somebody who has never heard of it** finds the whole place open, and everything needed is inside. The shield, the pin and the rod are here and nowhere else.
- **If a later quest wants something from here,** it counts what you already have. A rod, mirror shield or treasure that's been taken stays taken.
- **Halfway, and back in a month:** the sun, the shield on its hook, the bolt, the bar, the broken arches and the dead are as you left them.
- **Finished:** the sun lies on the sand, the chest is empty, the black-eyed slabs stand open, and anybody can haul the sun up again.
- **What you bring:** your own shield, mirror, fire staff or spells change nothing about the eyes or the hook. A torch helps with the stair's pictures. A follower isn't burnt by the light and can't work an eye, but fights the lizards.

## 8. Cover, over the whole dungeon

It's one idea, and each area changes what it is. In the high gallery there's plenty of shade and you learn to use it. In the garden you're handed shade of your own and have to hang it up again almost at once, and the one place that's dark from end to end has something in it that likes the dark. In the low gallery the best cover is the edge of the floor, and it works only when the sun is close. In the closet the obvious cover is the trap. In the lane there's none, and you've brought the light yourself. On the sand it's a corner of the ring to be round when the beast leaps, and doors, which get broken, and then stones, which don't. In the last part the dark of the ring, which has been your side of the fight till then, is the place it leaps into. In the cells and on the top step there's none because nothing comes there.

Against the lizards it's the opposite. Shade is where they stop, so every bar of it is a place to turn round and wait. The one in the wet leaf is the exception.

## 9. What the checks say

- **The plan checker:** no fault, in 21,078 states, the lift and what follows it included. Every link that goes one way says why, in `plan.json`. Hauling the sun up, both brakes, taking the shield, hanging it on the plain black eye and then on the way out's, taking a small stone and filling it at the inner cup can't be left out. The lift needs the Sunfed dead, in every state. The rooms fit together, with half a metre or more between any two that aren't joined, the sunken bed and the low gallery's lower roof under it included. The quickest way enters every room but the closet. An earlier run found a real fault: with the sun let down and the small stone dull, somebody back at the top of the winding stair was shut in for ever. The bolt is the answer.
- **The light, with the heights in,** is proved by `spire.py`. It was all worked out again without the foot under the lattice. In the two upper galleries what's lit at a head is now lit down to the floor as well, square for square, and the only squares that aren't are the few behind the kerb of the bed. So the puzzles, the metres and the random play came out as they were, and what the player sees now agrees with them. No gallery needs a run of much more than six metres in the light. Somebody who dares fourteen, which is the most that anybody can live through, still needs three pulls in the high gallery, seven acts in the garden and six pulls in the low one. So daring gains nothing.
- **The low gallery burns from the chest up,** and its answers were worked out again at that height, because what the player sees there is the sheet of dust and not a bright floor. The eight pulls that the last version asked of a careful player are now six for everybody.
- **A slab that's open lets a little light through.** With the leaves out of the way the light reaches one or two more squares, all of them in the doorway or beside it. The table takes every slab in the galleries as shut, and doorways are lit if two of their neighbours are. On the sand the arches do matter, and there's a table for each place of the sun with each arch open or shut. A broken arch is an open one.
- **The trap on the sand** is worked out second by second by `spire.py trap`, for six different moments of taking hold of the chain, for half a second lost in turning, and for a faster beast. The beast cuts the corner in it.
- **The last part of the fight** is worked out by `spire.py ring`: from every dark square of the ring that can see any part of the beast lying under the sun, whichever way it lies, in all nine places of the sun, its leap gets there in four to nine seconds.
- **The view of the sand.** After every pull there's a dark square against the lattice, from which the sand can be seen, 3 to 9.5 metres from the chain. That's two seconds at a run, and the beast lies still for four.
- **Nobody is ever stuck.** For every longest run from 6 metres to 14, every state still leads out.
- **What the light costs a perfect player,** from door to door, by the shadiest way that isn't silly:

| Gallery | Acts | States | Metres walked | Metres in the light | Health, running | Health, sprinting |
|---|---|---|---|---|---|---|
| High | the haul and 3 | 4 | 122 | 59 | 88 | 66 |
| Garden | 7 | 65 | 199 | 83 | 125 | 93 |
| Low | 6 pulls | 16 | 185 | 33 | 49 | 37 |

That's 506 metres of gallery in all, a hundred less than before.

The three players have 268, 196 and 172. There's a bed after each of the first two galleries, a potion in each cell and three healing leaves in the garden. The first plan in the garden costs about 150 more at a run, or 110 at a sprint, on top of the right one. Wrong and then right come to 274 or 204, so at a run that's more than any of the three has without the leaves or a potion. So one wrong plan there, or two in the high gallery, can kill by adding up, and any lizard makes that worse. That's meant. It's a second way to die, slower than the first, and it's the one that punishes not thinking.

- **The game on paper** plays this version, at full size.

## 10. What to build it from

**Kits.** The stone Xanmeer kit and the drowned Xanmeer kit that the record names, for walls, stairs and piers. Where those two haven't been made yet, the held Xanmeer pieces from King of the Murkmire stand in (`story/data/sources/assets/registry-kotm.jsonl`). New pieces are counted room by room in section 12.

**Sounds.** The tick of cooling stone, one set of sounds for each place of the sun, switched with the light. The chains. A slab's drop. No music until the haul.

## 11. What was studied, and what was dropped

I looked at how other games change the job of one light from room to room, because the first version of this dungeon asked for the same thing twice. Each line says where the variant comes from. The dungeon needed five jobs for the light, and this lists 24. For this round I went back to one of them, the blocker with two jobs, and asked what makes the order matter. In the games below a blocker is hung, the way is walked, and that's the end of it. Here it has to be hung twice, and the first hanging is what gets you to where the second one is any use. The search that found it is told in section 5.

**Used, and what became of it here**

| Variant | Where it's from | Here |
|---|---|---|
| The light is the danger, and you go from shade to shade | Twilight Sepulcher in Skyrim ([skyrim-measured](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md), line 301); the Frenzied Flame tower in [Elden Ring](https://eldenring.wiki.fextralife.com/Frenzied+Flame+Village) | The whole dungeon |
| You move the source, and never the thing it falls on | Our own [mechanics](../../../../../docs/research/dungeon-design/v2/mechanics.md), number 27, turned round | The chains |
| One blocker with two jobs, and only one at a time | [The Talos Principle](https://blog.zarfhome.com/2014/12/the-talos-principle-design-ruminations), where a thing that jams a gate is also something to stand on | The shield, in the middle gallery |
| Light comes up from below, so near is safe and far isn't | Found while proving the galleries with their heights in. I haven't seen it in another game | The low gallery |
| Charge something in the light, and use it before it fades | The Stone Tower's mirrors in [Majora's Mask](https://www.zeldaspalace.com/majorasmask/soluce.php?p=21), which hold light for about ten seconds | The small stone |
| Carried light that something comes after | The Sol in the [Palace of Twilight](https://www.zeldaspalace.com/twilightprincess/soluce.php?p=22), which a hand comes to take back | The two lizards that the small stone wakes |
| The light is what opens the way for you and shuts it too | Black and yellow eyes, from the sun switches of the [Spirit Temple](https://gamewith.net/zelda-ocarina-of-time/76531) with a false one beside the true one | Every gallery, and above all the lane |
| Take the enemy's light away and it changes | Jalhalla in the [Earth Temple](https://zeldauniverse.net/guides/the-wind-waker/walkthrough/chapter-13-the-earth-temple/), turned round: there light makes a ghost weak, and here the dark does | The lizards, and the first two parts of the Sunfed |
| Bring the source down on the boss | Dragging the boss into the sun, in Boktai | The last part of the Sunfed |

**Dropped, and why**

| Variant | Where it's from | Why not |
|---|---|---|
| Light turns an enemy to stone, and the stone is a weight | Earth Temple | It rests on where a heavy body comes to a stop. That's real physics, which section 14 of the guide rules out |
| A chain of mirrors through several rooms | Spirit Temple, Earth Temple | Skyrim has no beam that really bounces. It's also the first thing that anybody would expect |
| Walk an enemy into place to cast the shadow | A mummy that copies you, in the Spirit Temple | A beast's exact spot can't be relied on, and shade has to be worked out beforehand |
| Hold two eyes at once with one source | The idols in the Earth Temple | Tried on the squares. It came out as the middle gallery again, with more walking |
| Sun blocks that vanish in light | Stone Tower | They'd make the slabs pointless |
| Turn the building over | Stone Tower | Far too large for a small dungeon |
| Discs with holes that must line up | Lightning Temple in [Tears of the Kingdom](https://www.nintendolife.com/guides/zelda-tears-of-the-kingdom-lightning-temple-walkthrough-all-puzzle-solutions) | It's about waiting and timing, and the chains are about choosing |
| Light lifted into place on something that floats | The same temple | It needs physics |
| A pillar pushed in and out of a beam | The same temple, and the sun block in the Spirit Temple | It would be a second thing to move, and the chains would matter less |
| Shade that moves by itself, and you walk in it | Shadow games such as UMBRA and In My Shadow | It needs moving harm, which is much harder to build than fixed bars that switch |
| Walk in a big enemy's shadow | A design note by a small developer | The same, and the beast would have to be harmless |
| Harm in pulses, with a sound before each | Frenzied Flame tower; Inside's shock wave | It turns a puzzle about where to stand into one about when. Kept in mind for another dungeon |
| The light grows from nothing over minutes | The sun in V Rising | Players there say that it's good at first and then takes the game out of their hands |
| Thorns that grow in the light and give shade | Our [mechanics](../../../../../docs/research/dungeon-design/v2/mechanics.md), pairing 11 | A second new thing at the heart. The dead thorn is here, and does a smaller job |
| A beam that you carry from stand to stand | Kilkreath in Skyrim | The player only follows it |

**What players disliked, and what I did about it.** The sheer number of alike puzzles in The Talos Principle, and time limits on puzzles that need thought: so there are three galleries and no more, and none is walked round twice, and the only clock (the small stone) starts when the player chooses and can be started again as often as they like. Sunlight in V Rising that takes over: so the stone never moves by itself. Mirrors that take a minute to turn: so every pull takes four seconds.

## 12. Can we build it?

Everything here that isn't an ordinary room, door, chest, light or person standing still. Nothing in it has been tried in the game yet. "Moving things" is [docs/research/skyrim/moving-things.md](../../../../../docs/research/skyrim/moving-things.md), "measured" is [skyrim-measured.md](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md), "held" means a model that's in our lists of the mods and the game (`story/data/sources/assets/`), and a bare number after "review" is one of the nine changes in `rounds.md`.

**How the burning light is done, because everything rests on it.** Skyrim can't tell how bright a spot is, so nothing here senses light. The stone has 15 fixed places in the galleries. For each one `spire.py` works out beforehand which squares of a metre it reaches, with every wall, hood, panel and height in, and writes them as a table of noughts and ones. **One script asks where the player is about four times a second, turns that into a square, and looks it up.** It does the same for each lizard that's awake, with the square under its head. The small ones are a metre high, so in the low gallery they have a table of their own, worked out at that height, which is nearly the same. A stone that hangs in another storey has its own tables for the two upper walks. There are no boxes to walk in and out of, so nobody can burn in the shade because a box was late. The two seconds are counted by the clock and not by the number of times it asked. The harm is a spell that's put on at the edge of the light and taken off at the edge of the shade, so it runs smoothly between. While a chain runs, the old table holds until the stone is halfway and the new one from then on (review, 1 and 3).

The bright and dark that the player sees is made from the same table: one set of bright pieces for each place, laid as long wedges along the rays from the stone and not as squares, so that the edges aren't staircases, a weak even glow, and one small light at the stone that throws shadows. In the low gallery nothing is laid on the floor, because no light falls there. The bright pieces go on the panels, the wall and the ceiling, and a slanting sheet of lit dust hangs at each edge (review, 2).

| What the player sees and does | How it's done | How sure | New things to make | The plainer version |
|---|---|---|---|---|
| **The light burns.** 8 a second, dead at two seconds in one go | The table, asked four times a second, and a spell put on and taken off | Made of known parts. **Trial 2.** Skyrim's own burning light, in the Twilight Sepulcher, uses boxes (measured, line 301) | One script, one spell | Asked twice a second, and death at the third second |
| **Hard shadows that jump round when the stone moves** | One set of bright pieces for each place, in long wedges, at most 64 at a time, and a half-second flash that covers the change | Skyrim switches lights and beams with records only. How it looks, and whether the safe side of a panel looks safe: **trial 4** | One bright sheet, used on floors, walls and ceilings | A dark painted line on the floor at each edge |
| **The low gallery's sheet of lit dust** | A slanting see-through sheet for each edge of the light, one set for each of the nine places | The same trial | One sheet | A line of glowing dust at chest height |
| **A chain pulls the stone seven metres** | The end of the chain is the held pull chain with a ring (`genpullchain01`), which springs back by itself. It's kept in the Nordic folder, so somebody has to look at it. For the second that you haul, your controls are taken off and given back, and a load in that second gives them back too. Skyrim's dungeons have 202 pull chains that work something (measured, line 461). The stone is a mesh with no solid part, moved between fixed markers (moving things, 68 and 117). The long chains are the held anchor chain at three times its size, one straight set for each place, about 74 metres and 130 pieces in all, hidden by the flash while the stone moves | Skyrim does each part. Working something in the same room is what our own tools can't write yet: **trial 1**, and nearly every dungeon needs it | One script, for the sun and everything that reads its place | The stone goes out and lights again in its next place |
| **A slab opens and shuts by an eye** | A gate with two states, as every portcullis is, with a bronze leaf in place of the bars. After each pull the script reads which places each eye sees. A box that cuts the walking mesh goes on when it's shut | Skyrim does it. The walking mesh is trial T2 of moving things | The slab, a wide one for the arches, a thin one behind the altar, the eye, and the low gallery's eye in its round hole | The held Xanmeer gate as it is |
| **A slab that falls hurts, and throws you clear** | It waits while anybody stands under it. Somebody who runs in as it falls is caught by a circle of harm, and moved to a marker on the side they came from | Skyrim does both parts | A few lines on each slab | It waits, and nothing more |
| **The beads on the hoods** | Small held vakka stones, with a lit and an unlit look, switched with the slabs | Skyrim does it | None. The plate is part of the hood | The same |
| **Hold the warden's shield up and walk through the light** | An ordinary shield. When the table says "lit", the script asks three things: is this the shield they have on, are they holding it up, and is the stone in front of them | Made of known parts. **Trial 3.** Our third-person mod turns you to where the camera points while you block, so you look at the stone and walk sideways. When you've locked on to a lizard you face the lizard, and burn. That's meant, and it's the choice in that fight | A new surface for a held shield, the game's tall Imperial one, 1.1 metres high | They needn't face the stone: held up is enough |
| **Hang the shield on an eye, and take it back** | The eye is the thing you touch. It takes the shield from the pack, switches on a hung one, and is marked dark in the table | Skyrim does it (a thing given to an altar) | None. The hook is part of the eye's hood | The same |
| **Take a shining stone, and the light goes with you for twelve seconds** | The rack gives you the stone and puts a light on you, as Skyrim's Candlelight does, for twelve seconds. The slab, the last cup and the lizards ask whether that light is on you. When it ends, the stone in your pack is dull. Nothing is held in the hand, so nothing is put away. It's a quest item, so it can't be dropped or sold | Skyrim does it, not yet built by us | One spell | A cup lights a lamp for twelve seconds, and you run without it |
| **Eleven stones light up in the rack** | A lit and an unlit look, switched with the sun's place | Skyrim does it | The rack | The same |
| **The lane's slab shuts in front of a shining stone** | A box four metres deep on each side. While somebody with that light on them is in it, the slab is shut | Skyrim does it | None | The same |
| **Lizards that stiffen in the dark, and stay solid** | The table says when each was last in the light. It's the square under its head that's looked up, and not its middle. Past three seconds a spell slows it. Past seven it's held. In this order we try: the freeze that holds the body rigid (not the first kind, which lets you walk through it), then its thinking switched off and nothing else, then a slow so strong that it can't take a step, with its blows taken away | Made of known parts. **Trial 5:** is it solid, can it be hurt, does it die properly, is it the same after a load | One script, two spells | The strong slow. It's solid and it can be hurt, and it looks less like a statue |
| **The two in the lane** | The same. If none of the three ways gives a good statue, a still model stands there and a live one is switched on in its place when it wakes, or when it's struck | The same trial | None, or one still model | The switch |
| **What cold lizards do** | They stop where they are. The design no longer needs them to go back to the light | Skyrim does it | None | The same |
| **The warm bed** | The bed's squares count as warm in the table, for lizards only. It lies on its belly with its middle at 13,33 and its head to the east. The held leaf litter is flat sheets, so it's heaped over a held mound of earth, and the mound goes as it gets up | Skyrim does it (ambushes on coming near) | None | The same |
| **The lizard round the hood** | It lies on the walking mesh at the foot of the hood, always in the light, and gets up when the chain is pulled. Nothing comes from above (review, 9) | Skyrim does it | None | The same |
| **A lizard that sees you across the hollow** | Its wish to fight stays at nought until its quarter of the walk is joined to yours. The table of slabs knows that. Until then it watches you | Skyrim's ambushers wait that way (measured, "How it is built") | None | The same |
| **The staff's trap** | The held pedestal that fires when its load is lifted. A shutter drops, and a second table holds for the closet while the staff's off it. 53 at once, and then it burns | Skyrim does the pedestal. It's 1.3 metres tall, so it's sunk into the floor to leave room for a staff of two metres. The rest is the table: trial 2 | None. The shutter is a slab's leaf at a third of its size | The same |
| **The rod** | A held Argonian staff with a small vakka stone at its end, and Skyrim's own fire bolt. It doesn't light your way | Skyrim does it | One joined model | The same |
| **A wound from the rod stays open for twenty seconds** | The bolt leaves a mark on the Sunfed for that long, and its healing asks for the mark first, in the first two parts only | Skyrim does it (two conditions on a healing effect) | None | The bolt does more harm to it |
| **The Sunfed follows the sun, seen from above** | One errand for each place of the stone, from the first haul on, four seconds after the stone stops. Its wish to fight is at nought until somebody's on the sand | Skyrim does it. **Trial 6** | None | It lies in the middle and doesn't move, and three sentences of this design are cut |
| **It heals in the light, and goes to lie under the sun** | Healing, 58 health a second, while the table says lit and the player is more than nine metres off. A creature they called up doesn't count. In the third part only, its wish to fight goes to nought and it has an errand to the marker under the sun, until it's hit or it's there | Made of the same parts as the lizards | One spell | No healing |
| **It leaps through the broken arch at whoever shoots from the ring** | In the third part a hit from somebody in the ring gives it an errand to the sand in front of that arch, and then its wish to fight comes back until it has leapt. As soon as it has landed and turned, an errand takes it back under the sun | The same parts as the last row. **Trial 6** looks at the leap through an opening five metres wide and four high | None | It runs in, bites, and runs out again |
| **No blow takes it past its third** | A script hears of a blow after it has landed, so its health is held up from below: it can't fall under the floor of its third until the script lets it | Made of known parts. **Trial 6** | None | It loses what it loses, and a great blow can skip a part |
| **The two leaps** | They're on the body and switched off in its own list. We switch them on in our copy, and set how far, how often and how hard | To be watched first: **trial 6** | None | A run and a bite in place of each leap |
| **A slab shut behind it, and the Sunfed breaking it** | At the end of a third, the slab and its box on the walking mesh are taken away in one moment behind a burst of dust, and held rubble and a heap of dust cover the slot | Skyrim does it | None | The slab grinds open when it wakes |
| **The sun let down on it** | The lever sends the stone to a marker on the sand. If the Sunfed is in a circle of three and a half metres it takes 290 | Skyrim does it (a falling weight and a circle of harm) | None | The harm comes with the lever |
| **The cage and the pin** | A held cage and its gate, which asks for the pin as a key. The pin is a thing in its pack that can be taken only when it's dead, with a held key for its model. The collar is painted into its skin | Skyrim does it | A new skin | The same |
| **The lift** | The gate shuts, the light sinks for four seconds, the screen goes dark, and it's a loading door to the top step. Nobody rides on anything (review, "Floors that move") | Skyrim's own lifts are loading doors | None | It is the plainer version |

**The creatures' bodies.**

- **All six are the Megalania** that we have already (`mods/dependencies.json`, "megalania"; measured, `BW21_MegalaniaRace` 000800): 2.3 metres wide, 8.2 long, 2.1 high, on a sabre cat's skeleton. The five small ones are a copy of ours at half size, and the Sunfed is another at one and a tenth. On each copy we fix the speed, the reach, the blows and the level, so that neither grows with the player. Its maker has to be asked before we publish.
- **What that body can do** (measured, the row `BW21_MegalaniaRace` in [skyrim-measured-beasts.jsonl](../../../../../docs/research/dungeon-design/v2/skyrim-measured-beasts.jsonl)): bites forward that stagger, a slash of either front foot, and two leaps that are switched off. A growl, a warning, a run, a stagger, two sizes of recoil, lying down and looking left and right, sitting, feeding, getting up and turning. Section 6 uses nothing else.
- **The wardens** are ordinary bodies with a dried surface, laid down by hand. None is posed: the one in the garden lies against the end of a bed with the shield on top of them. None of them walks. The owner's rule on the dead would allow it now, but this place's record has lizards in place of walking wardens, and the lizards are what the light is about.

**One indoor place.** Nothing can be seen or heard through a loading door. The hollow is seen from everywhere, and the Sunfed is watched from three floors up, so everything from the high gallery down to the sand is one indoor place. The two cells, the closet, the lane and all the stairs are in it too. The only loading doors are at the top step and in the lift. That's a lot in view at once, so the lattice is made in long pieces, and no loose things lie on the far walks. Nobody has measured whether that's enough: it's looked at with trial 4.

**What a save, a load or a long absence does.** The dungeon is marked never to reset. A quest remembers the stone's place, which eye has the shield, the bolt, the bar, the broken arches and who's dead, and when the place loads the script puts everything where the quest says. A creature that loads in the dark starts stiff, and one that loads in the light starts warm. So a save in the lane comes back to two statues. A save while a chain runs comes back with the stone arrived. A light on you comes back with whatever was left of its twelve seconds.

**The standing stones.** The held corner column was the inside corner of a wall and has gone. In its place is the free-standing Xanmeer column, `xanmeer_room_columnfull`, at 1.6 times its size: three and a half metres thick and six tall. The plan has them three metres square, and the fight and the shade were worked out again with that. Its top is flat, and with the sun on the sand somebody could stand up there in the shade and shoot. So a point goes on it, and that's a model of its own.

**The bill, room by room.** A model is counted in the room where it's first needed. The reader counted 20 new models where I had counted 10, and they were right: I'd left out everything that was a second size or a second shape of something. The six cuts they named have been taken.

| Where | New models | New surfaces on held models | Held pieces that do the rest |
|---|---|---|---|
| 1. The top step and the stair | **1:** the thin slab behind the altar | The four pictures, on the held bronze mural (`mural01`, 3 by 1.7 metres) | Xanmeer walls, stairs and posts |
| 2. The high gallery | **7:** the lattice, the bright wedge, the slab, the eye with its hood, sill and hook, the chain's hood with its bead plate, the bronze line, the rack | The sun (a held vakka stone, made large and bright). The dried wardens. The painted wall and its bleached half. The burnt round shield. The six black staves. The walking figures, on the slab | Pull chain, anchor chain, small vakka stones for beads, Xanmeer partitions for the panels, the game's burnt bodies |
| 3. The upper cell | 0 | The bowl with the lizard, and six more with claw marks, all on one sheet, on the game's plain bowl | Xanmeer bed, King of the Murkmire's own lever (`XanmeerLever01`) |
| 4. The garden | 0 | The warden's shield, on the Imperial one | Xanmeer planters, one side of the walk at a time where a lizard has to pass, a dead shrub made smaller, ash pile, leaves over a mound, held mushrooms, a snake statue at a tenth of its size for the spout |
| 5. The lower cell | 0 | | Lever, gate |
| 6. The low gallery | **2:** the sheet of dust, the eye in its round hole | | Everything from room 2 |
| 7. The closet | **2:** the rod, the grey shape on the wall | | The pedestal trap, a slab's leaf for the shutter and the mirror |
| 8. The lane | 0 | | Pedestals for the cups, lever for the bolt |
| 9. The ring and the court | **2:** the wide slab of the arches, the point for the standing stones | The Sunfed, with its collar. The mirror shield, with its bitten grip | Xanmeer columns, the cage and its gate, rubble for the broken slab, a held key for the pin |
| 10. The lift | 0 | | The cage |
| **In all** | **14** | **11** | |

| | My last count | The reader's | Now |
|---|---|---|---|
| New models | 10 | 20, or 14 with six cuts | **14** |
| New surfaces | 5 | 9, or 11 with the cuts | **11** |
| Models that move by themselves | 1 | 2 | 2: the slab, and the wide one. The pull chain, the lever, the cage's gate and the pedestal move already |
| Things moved by a script | 1 | 1 | 1, the sun |
| Scripts | 5 | 7 | 7: the sun and what reads it, the burning, hot and cold, the Sunfed's parts, what's under a falling slab, the shield on its eye, the small stone with its rack, cups and slab |
| Spells and effects | 6 | 9 | 9: the burn, the carried light, the slow, the hold, the hard hide, the soft hide, the Sunfed's healing, its proof against paralysis and calm, the rod's mark |
| Creatures | two copies | two copies | Two copies, small and large |
| Plugins of ours | none | none | None |
| Work on our own tools | one | one | One: something that works something in its own room (`tools/questform/rules.py`) |

**How the fourteen come out.** From the reader's twenty: the two posed wardens, the bent slab, the broken eggshell, the frame of figures and the relief panel have gone, which leaves fourteen. The pin on its ring went too, and the point for the standing stones came in.

**What isn't settled.** I've read the held pieces' names and sizes and what's written about them. Nobody has looked at them in this place yet, and each one that looks wrong here adds a model or a surface. `aloe01`, which the burn-plant is made from, has no size in our lists and has to be looked at first. If the lane needs its still lizard, that's one more model. The held cage is listed as metal and not as bronze, and if it doesn't pass for bronze it needs a new surface.

**What went, to get there.** The lift that carried you, the hot air round the Sunfed, frost that cools it, the yellow glass, lizards that walk back to the light, the small stone as a torch, the cup on the walk, the winch, the broken slab as a model of its own, the shield with a hole in it, the eggshells and their nest.

**What another dungeon could use:** both slabs, the lever or chain that works something in its own room (nearly all of them), the slab and its eye, the harm read from a table (steam, cold, falling water), a shield on a hook, and hot and cold for any lizard.

**To be tried first, in this order.** Each is small enough to build alone in an empty room.

1. A pull chain that moves a stone and shuts a slab in the same room, by our own builder. Save in the middle of a pull, and in the second that you're held.
2. The table: stand still while the light changes round you, walk along an edge, die at two seconds, and again when the game is busy.
3. The shield, facing the stone and not, in first and third person, with and without a lock on a lizard. Measure how fast you walk.
4. How the light looks: one panel in the high gallery, and ten metres of the low one lit from below. Lay the bright pieces as long wedges. Ask somebody who hasn't read this where it's safe, and whether they can see the beast get up from beside the lattice. Then the whole hollow, for its cost.
5. A lizard held in each of the three ways, cooling by where its head is.
6. The Megalania at both sizes: its speed, how it turns in five metres, both leaps, how long each attack takes to come, whether it follows the sun, the long leap through an arch five metres wide and four high, and how long a full draw of the bow takes.
7. The trap in the ring, with the chain round the corner and the figures from 6. It must run at 5 metres a second and no faster. If it fails, the slab waits for the beast and not for the clock.

**Two things here are made of known parts and new to us:** harm read from a table, with a shield that stops it, and beasts that stiffen. The guide allows one or two. Both have a plainer version, and with both plainer versions the dungeon still has every one of its puzzles.

## If the guide got in the way

1. **An openness test would have caught my first low gallery.** By the plan checker it was sound. A player who dared one run of seven metres could do it in two pulls. The guide could say: if a puzzle's walls are made of danger, solve it once for a careful player and once for the most reckless one, and look at both answers.
2. **The most useful new line was "one thing to realise for each room".** I threw away two low galleries that kept the shield because of it.
3. **"Go through the boss's attacks one at a time" is best done with a program.** Putting the beast's speed, the length of its body and the time of the pull into twenty lines showed me where the chain had to be, which I'd never have placed by eye. The program has to let the beast take the shortest way. My first one made it run to the chain and turn, and that was two metres too kind.
4. **It could say how to look for a first plan that fails late.** Name the first good plan as a move ("hang it on the way out's eye at the first chance"), let a program make many small layouts, and keep those where that move doesn't end it, nobody is stuck, and random play seldom gets out. It took an afternoon's worth of thought off this garden.
5. **The table against the worked examples works, but only with the jobs written down first.** I'd looked at the first example twice and seen one thing in common. By jobs, there were five.
6. **Slow harm needs a target.** "Add it up" is there now, but not how much is too much. I aimed for a perfect run costing a third to a half of the middle player's health in each gallery, and the garden is a little over.
7. **A cure can break something two floors up.** I put a solid foot under the lattice to settle one question about light from below, and it took the light off both floors. When a wall is added to a building that runs on light, every table has to be asked again at the floor, at a beast's back, at a chest and at an eye.
