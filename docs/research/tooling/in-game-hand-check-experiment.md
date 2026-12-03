# An agent checking the game by hand: the experiment of 2 December 2026

The owner asked for one experiment: an agent starts the game on the play machine, watches it reach the main menu,
starts a new game, makes a character, travels to a place, and then checks something there by sending one command at a
time, taking a screenshot after each, looking at it, and deciding the next command from what it saw. It was not to be
a test script or anything that runs blind. This is the record of that run, what it found, and whether the method is
worth keeping.

The game was the build the owner walked on 2 December; the fixes made that night were not on it. The first check was
the South Gate way into Helstrom and the street from it towards the Hist Square, with the sky and light there at noon
and at night. The lead then added a second check: the outside doors of Jal-Veesa, which the owner had seen "standing
out in thin air".

The screenshots are not in the repository: decision 0003 keeps every capture of the game out of it. They are on the
build machine in `~/.argonia/state/ingame-check/`, numbered in the order they were taken, and each one below is named
by its number.

## How to use it

The tools:

- `tools/ingame/hand.sh <label> [action]` does one action on the running game and brings back one screenshot. The
  action is one of these:
  - press keys: `-Keys 'DOWN,ENTER'`
  - type text: `-Type check`
  - enter console lines: `-Console 'line|line'`. The helper closes the console again unless `-KeepConsole` is given.
  - turn the camera: `-Mouse '0,-300'`
  - scroll the camera in or out: `-Mouse 'wheel,15'`
  - click a screen point: `-Mouse 'pick,960,150'`. With the console open, this names the object there.
  - give a command to the state plugin: `-Cmd '...' -Wait`

  The still is a JPEG 1280 pixels wide, or 1920 with `-Width 1920`. It lands in `~/.argonia/state/ingame-check/`,
  never in git.
- **A state line beside every still.** `ArgoniaHandState` is a small SKSE plugin of ours (`skse/ArgoniaHandState`).
  Four times a second it writes the game's state: position, cell, worldspace, facing, game hour, weather, first or
  third person, menus and loading, and whether every nearby cell has loaded. It also reports whether the camera is
  inside something (walled in on five or six of six short rays, or cut off from the head by geometry) or pressed
  against the player's own body.

  Every still comes back with that line beside it (`<NNN>-<label>.json`) and burnt into a strip under the picture. A
  look that cannot be trusted says so on the strip in red.
- **Stand here and look at that.** `python3 -m tools.ingame.look <place> <from> <at>` stands the player at `from`. Both
  `from` and `at` are a reference id from the place's files or a point `x,y[,z]`. The player is seated on the first
  surface under that point, set to first person (`--third` for third person) and turned towards `at`. The still is
  taken only when the plugin reports that the move has been made and the game has settled: nothing loading, every
  nearby cell loaded, and the player still for a second. There is no fixed wait. The command refuses the look (exit
  4) when the camera is inside something, is pressed against the body, or the game did not settle. It keeps the
  still and says why.
- `hand.sh` refuses to act while a person is connected to the play machine. Tests: `tools/tests/test_ingame_hand.py`
  and `skse/ArgoniaHandState/tests`.

The recipe:

1. Only while `infra/gpu-box/run.sh streaming` says idle or stopped, and only for a lane that has changed how a place
   looks, or that cannot find the cause of something the owner saw.
2. Once per build of the plugin: `infra/gpu-box/skse_build.sh build`. This leaves the DLL in
   `C:\argonia\skse\out\windows-dev\hand\`.
3. Before starting the game: `infra/gpu-box/run.sh put infra/gpu-box/hand.ps1 C:/argonia/infra/` sends the helper.
   Then `infra/gpu-box/run.sh desktop "& C:\argonia\infra\hand.ps1 -Install"` copies the plugin into the game's Data
   folder. The next time the mod stack is laid, the plugin is taken off again, so it never reaches a player's game.
4. Start the game with `stack.ps1 play-newworld` and travel from the main menu with a console travel command.
5. Take each viewpoint with `tools.ingame.look`. Read the strip on every still before you judge the picture. Take a
   second angle before you call anything a fault.
6. Stop the game, then the machine.

The game was started with the owner's own launch command (`stack.ps1 play-newworld`). The wait for the main menu was
a single command that waited until the game's own log said its data had loaded, which took 35 seconds; no timed waits.

## What happened, stage by stage

| Stage | Clock (UTC) | Time taken | What happened |
|---|---|---|---|
| Start the play machine | 22:25 | 1 min | It was stopped; nobody was streaming. |
| Get a screenshot tool | 22:26 | 2 min | The screen-capture program was not on the machine. I installed it. |
| Launch the game, reach the main menu | 22:27 | 4 min | Two screenshots of the loading screens, then the menu (004). |
| New game | 22:31 | 3 min | The first key press did nothing: my helper passed its own options as text. Fixed, then "Start a new game?" and yes. |
| Character creation | 22:34 | 7 min | The game went straight to the race menu, with no cart ride. Argonian chosen with six presses of the up arrow. The name box ignored typed characters; it took real key codes. Named "check". |
| First view of the world | 22:41 | | Third person, in rain, in a meadow (014). |
| Travel to Helstrom | 22:42 | 4 min | A "Survival Mode?" box appeared after the console's travel command; answered no. The console works and its replies can be read in a screenshot. |
| Helstrom check | 22:46 | 20 min | Thirteen viewpoints, set out below. |
| Jal-Veesa check | 23:06 | 15 min | Thirteen viewpoints, set out below. |
| Stop | 23:21 | 1 min | Game closed, machine stopped. |

The whole run took 57 minutes of machine time and 77 screenshots, of which I looked at 72.

## Helstrom: the South Gate and the street to the Hist Square

These are my own observations, written before reading what the owner reported.

| Shot | What I meant to see | What the screenshot showed | Was the screenshot itself right? | What it tells us |
|---|---|---|---|---|
| 023 | The way in from 60 metres south, facing north. | Tall grass and bulrushes, a rock dome on the right, no gate. | No. I then measured the road's line from the world's road data and found I was standing 14 metres east of the road, in the meadow. | Nothing about the road. |
| 028 | The same, standing on the road's line, facing the gate. | Solid tall grass and bulrushes all the way ahead. Far off: a red speck of banner, one lit lamp and the top of a tower. | Yes: position and facing proved by the console. | From 60 metres you would not know where the way in is, except by a single lamp and a speck of red. No road surface shows anywhere. |
| 029 | What is under my feet there. | A patch of bare brown earth, a few metres across, hemmed in by grass. | Yes, though still in third person: the first-person key did nothing. | The road's bed is there but grass hides all of it except a patch. |
| 031 | The view from 30 metres out. | The camera was still pointing at the ground: my camera turn was sent while the console was open, so it went nowhere. It did show a sandy strip about one and a half metres wide running north under the player, with grass leaning over both edges. | Pointing wrong, but useful by luck. | The road is a narrow overgrown track, not a road. |
| 032 | The same, with the camera level. | Two tall banners on poles with lamps hanging from them, one each side of the way ahead, and a wooden house on stilts on the right. Tall grass reaches right up to the banners. | Yes. | From 30 metres the way in is readable by its two banners. Still no road surface. |
| 034 | Stand between the gate markers and look towards the Hist Square (east-south-east). | A banner pole and a lamp on the left, a great tree on the right, grass ahead. No street leaving. | The picture was right; my aim was wrong. The street plan says the main street "turns east" at the South Gate, but the street's own line starts 22 metres north of the gate markers. | At the markers there is no street to follow. A player who arrives at the banners sees grass and a tree, not a street. |
| 036 | Just inside the gate, facing north along the road. | A grassy bank rising on the left, a fence and palms on the right, trees ahead. No houses in view, no street surface. | Yes. | Inside the gate the first thing you see is more meadow, not the town. |
| 038 | The street from above, to see whether a road bed exists under the grass. | A plank rope bridge, two grey stone drums, a fence, and in one corner a bare brown earth track. | Only partly: the frame covers about ten metres of ground, so it cannot show the street's course. | The only road bed I saw anywhere is brown earth. I saw nothing like black tarmac. |
| 040 | Midway along the Hist Road, facing along it. | Here the ground is a proper street bed: flat brown mud with sparse green shoots, the tall grass stopping at its edge. An ivy-covered trunk fills the middle of the frame. | Blocked: I could not see along the street. | The Hist Road, once found, does read as a street. |
| 042 | Near the Hist Square. | A wide flat mud square with sparse shoots, market stalls with awnings and a few people about 50 metres off, a huge arching root on the left. A clear bubble with something inside on the right. | Yes. | The square reads as a square. |
| 044 | The same at noon, full size. | Rain, grey overcast, strong pale shafts of light through the trees. The bubble is resting on the mud with a plant or seed inside: an egg or pod, not something floating. | Yes. A second, larger look corrected my first impression of the bubble. | Noon looks like a wet, bright day. Nothing floating. |
| 046 | The same at 11 at night, four seconds after setting the hour. | Blue-grey, everything plainly visible to 50 metres, mist lit pale, the lamps at the stalls barely glowing. A townsperson in a fur-collared coat had walked up; no grey shape round him. | It might have been caught mid-change, so I took another. | |
| 047 | The same, sixteen seconds after setting the hour. | Still bright as an overcast day. A bright sun-like glare with light shafts in the upper right. Five townspeople had gathered round me (one named Opaxi). No grey shapes round any of them. | Yes. | At 11 at night it does not look like night: the sky is grey, not dark, a glare like the sun shines through the trees, and the lamps make no difference. |

What I found at the South Gate, in short:

- **No road shows on the approach or inside the gate.** The road's line is under solid tall grass and bulrushes. Looked
  at closely there is a narrow bare strip and a few patches of brown earth under the grass, so the road bed is painted
  but buried.
- **The road texture, where it shows, is brown earth or mud.** I saw no black, tarmac-like surface anywhere on this
  stretch.
- **From 60 metres you cannot tell where the way in is**, except by a lamp and a speck of red banner. From 30 metres
  the two banners and their lamps make it plain.
- **On entering you see meadow first**: grass, a bank, a fence and trees. The street to the Hist Square starts 22 metres
  further north than the gate markers, so at the markers there is no street to follow.
- **I could not find a sign or a service from the street** on this stretch. I did not see one, but the views inside
  the gate were short, so this is not proof there is none.
- **Nothing floating, missing or plainly wrong** on this stretch. No grey shapes round people, no doors out of doorways.
- **At night the place looks like a dull day**, with a glare like sunlight in the trees.

## Jal-Veesa: the outside doors

The question was whether the doors stand in their doorways or in the air, and if in the air, whether the building is
missing, moved or not drawn at that distance.

| Shot | What I meant to see | What the screenshot showed | Was the screenshot itself right? | What it tells us |
|---|---|---|---|---|
| 049 | Arrive at Jal-Veesa at noon. | A meadow of lupins and red-leaved trees, in rain, the settlement's marker on the compass. | Yes. | |
| 051 to 054 | The market door from 5 metres. | The Active Effects menu, with my console line typed into its search box. | No. The console had already been closed, so my helper opened and shut it in the wrong order and my command was typed into the game as keys. Three screenshots to get out of the menu. | Whether the console is open is something the game does not report; the helper now always closes it itself. |
| 056, 057 | The market door from 5 metres west, facing east. | A thatched roof under me, a fire bowl and jars on a deck below. The console said I faced west, not east, and stood two metres above the door. | No: wrong facing, and standing on the market hut's own roof. | The market hut is west of its door; the door faces east. |
| 059 | The same, facing east. | Thatch and a log ridge, red leaves. | No: still on the roof. | |
| 060, 061 | 5 metres east of the door, facing west. | Posts, a flat grey slab and a dark flat ceiling, sand and bulrushes. The console said I had fallen four and a half metres, under the stilted deck. | No: under the deck. | |
| 063 | The same, on the deck, with no-clip on so I could not fall. | A plank wall under a thatched eave with a plank door set square in its framed doorway, between two posts. Everything around it black. | The door reading is sound; the black surroundings mean the camera was probably inside some other object, so the lighting is not to be trusted. | **The market door stands in its doorway.** |
| 064, 065 | The market door from 30 metres east. | A plank walkway leading to a hut, with two huge flat brown planes cutting across the view; then, three metres higher, a dark slot between two flat walls. | No: the camera was inside a large object (a trunk or a rock). | I nearly reported these planes as a fault. |
| 066 | From 30 metres north-east. | The market hut's roof and a lit deck, clear. But a vast smooth brown plane filled the lower half and the "sky" was a flat brown wall. | Uncertain. | See the brown plane below. |
| 068, 069 | The second door (KW6A8AR0SAXCJJA8DSTMEXNKQQ) from 5 metres. | A plank house with lit windows; the brown plane again. In third person the plane was still there, so it is not my own character's head seen from inside. A plank door stood in a framed doorway in a plank wall. | Yes. | **The second door stands in its doorway.** |
| 070 to 073 | Find out what the brown plane is. | From under it: a huge smooth dark-brown slab with stretched, banded texture over the hut, casting a shadow on the sand. It comes and goes between screenshots taken from the same spot. Clicking it with the console open picked the levy's bunkhouse behind it, not the slab. | Yes. | The slab cannot be selected. It is not in the place's files (nothing there is scaled up). It sits at about 1,400 units high, above a town built between 300 and 1,275. |
| 075 | Look down on the town from above the slab. | Plank houses on sand, a chimney smoking, drying racks, lit torch posts, shallow water. No slab. | Yes. | The slab shows only from underneath. |
| 076 | The market door from 100 metres east. | Tall trees with the market hut's thatched roof and its plank walkway under them. No door floating. A flat raised rectangle of bare earth with hard edges on the right. | Yes. | At 100 metres the hut is drawn and nothing stands in the air. The raised rectangle looks like a levelled patch of ground. |
| 077 | The market door from 15 metres east. | A dark slot between two walls. | No: inside a large object again. | |

What I found at Jal-Veesa, in short:

- **The two doors I could see properly both stand square in their doorways**, at 5 metres. At 100 metres the market
  hut is drawn and no door is floating. I did not see a door in the air.
- **I did see something plainly wrong that could look like "doors standing in thin air" from the ground**: a huge,
  smooth, dark brown slab hanging over parts of the town at about 1,400 units high, seen only from beneath, flickering
  between frames, and impossible to select with the console. Standing under it, the houses below it look as if they
  stand under a brown sky, cut off from what is behind them. It is not one of the place's own objects. Its cause needs
  a reading of what covers those cells at that height: the world's water height for the cells (a water surface seen
  from underneath is smooth, unselectable and invisible from above), or a large object from another plugin.
- **A good part of the town's air is inside large objects.** Three of my viewpoints, at 15 and 30 metres east of the
  market door and 1,350 to 1,750 units high, were inside something big.

## Conclusions

### What worked

- **The loop works.** Keys, typed text, console lines, mouse turns, scrolling and clicks all reach the game, and a
  screenshot comes back that is a true frame of the game. Starting, the main menu, a new game, character creation and
  travel by console all went through without a person.
- **The console is the best instrument.** It moves the player exactly, reads position and facing as text in the
  screenshot, sets the hour, and with a click names an object and its location. Every wrong conclusion I nearly drew
  was caught by reading the console.
- **Looking twice pays.** The bubble at the Hist Square looked like something floating and was a pod resting on the
  mud. The brown planes at Jal-Veesa looked like a fault and were, three times out of four, the camera inside a tree or
  rock; the fourth time, a third-person view proved that one was real.

### What was slow or fragile, and why

- **Each look took 30 to 50 seconds.** As full-size PNG images (3 to 4 MB) a look took 35 to 51 seconds; as 1280-wide
  JPEGs it took about 30. Most of that is not the picture: it is starting a scheduled task in the desktop session and
  copying files over SSH, each step its own connection.
- **The large PNG images tripped the machine's "is someone streaming" test**: that test counts outgoing traffic, so
  my own downloads looked like the owner playing. Other tools read that answer as "keep off". The helper now asks only
  whether a person is connected. The traffic test in `run.sh` gives false alarms whenever a tool copies large files off
  the machine; I left it as it is.
- **The game keeps state the screenshots do not show.** Whether the console is open, which way the character's body
  faces against the camera, and whether a menu is waiting all changed what my keys did. Three of my failures (the lost
  console line that opened a menu, the camera turn that went nowhere, the travel command answered by a Survival Mode
  box) came from this.
- **Getting the camera where I meant took more looks than the check itself.** At Jal-Veesa, eight of thirteen
  screenshots were spent finding a position that was not on a roof, under a deck or inside a tree. The game puts the
  player where told even inside a mesh.
- **Some ordinary controls did not work as expected.** The first-person key did nothing (scrolling the camera in did);
  typed characters did not reach the name box (real key codes did).

### Where I was fooled, or nearly

- I stood 14 metres off the road and nearly judged the road from a meadow (023). Caught by measuring the road's line.
- I took the street plan's words "turns east at the South Gate" as the street's course and looked into the forest
  (034). Caught by reading the street's line in the place files.
- I took grey and brown planes seen from inside trees and rocks for faults (061, 064, 065, 077). Caught by taking a
  second angle and by third person.
- I thought a pod on the ground was floating (042). Caught by a larger, second look.
- The night view might have been mid-change (046). I took a second one after it settled (047).

### What would make it sound

1. **A state read in every screenshot**: position, facing, cell, hour, whether the console or a menu is open, and
   whether the camera is inside an object, written as a line of text beside each image. This needs a small SKSE plugin
   (or the old ArgoniaBridge, which did this) and would have saved about a third of my looks.
2. **A "stand here and look at that" command**: given a target object's reference or position, put the player on the
   ground (or a floor) at a given distance and bearing, clear of meshes, facing the target with the camera level, in
   first or third person. Most of my lost time was doing this by hand.
3. **A faster capture path**: one long-running agent in the desktop session that takes commands and returns frames
   over one connection, instead of a scheduled task and two copies per look. It should bring a look down from about 30
   seconds to a few.
4. **A known start**: a clean save made once just after character creation, so that a check starts at its place in
   one load instead of ten minutes of menus, and the Survival Mode question is already answered.
5. **The streaming test should count connected people, not traffic**, so that a check never looks like the owner
   playing.

### What it suits, and what it does not

It suits questions about how a thing looks from where a player stands, where the records cannot answer: whether a road
can be seen, whether a way in can be found from a distance, what you see first on arriving, whether night looks like
night, whether something is floating, and finding what an object on screen is. It also suits chasing a fault the
records cannot explain, like the Jal-Veesa doors: this run found a concrete suspect (the brown slab) that a records
lane had not.

It does not suit anything that needs movement or time: walking a route, combat, people's routines, sounds, or anything
judged by how it feels to play. It is too slow for anything wide, such as every door in a province. It must never be a
test or a gate.

### Cost

- **Time**: about 57 minutes of machine time for two checks. Starting the game and making a character took 16 minutes,
  of which about 9 were my own tool fixes; next time it should take about 7. After that, each viewpoint cost two to
  three looks at 30 seconds or more each, so about 1.5 minutes per viewpoint, and a check of 10 viewpoints about 15 to
  20 minutes.
- **Machine money**: the play machine runs at roughly $1 an hour, so about $1 for this run.
- **Model use**: 72 screenshots looked at, plus the reasoning between them; I could not measure it from inside the run.

### Recommendation

Use it, as a tool in active development and never as a test or gate, for one kind of job: a lane that has changed how
a place looks, or cannot find the cause of something the owner saw, sends an agent to look at that one thing from five
to fifteen chosen viewpoints and come back with screenshots and a plain account. It should run only while the owner is
not streaming, at night or between his sessions.

Use it with the two tools that "How to use it" describes: the state line beside every still (1 above) and "stand here
and look at that" (2 above). With them, a check like the South Gate should take about 15 minutes and waste few looks.
The agent must keep the critical habit shown here: prove its position by
reading the console, and take a second angle before it calls anything a fault.

## For the owner, to compare with his walk

The Helstrom observations above were written before reading what you reported. The Jal-Veesa part was a check the lead
added because of your note about doors; I did not see a door in the air, but I did find a large brown surface over the
town that looks wrong and may be what you saw.

## Third check: what the dark slab is (a second session, 23:37 to 23:56)

The lead asked me to find what the dark brown slab over Jal-Veesa is, because the owner has also seen "a big charcoal
grey flat plane" black out the sky at Reed-Sill Weir, and planes at Jal-Veesa and Hulzeeth; a records lane had blamed
the guards' clothing without proof. The screenshots are in `~/.argonia/state/ingame-check/slab/`.

Method this time: from the main menu, a console travel command straight into the world (no character creation), then
the same one-action, one-look loop at 960 pixels wide. 22 screenshots in 19 minutes.

| Shot | What I did | What it showed | What it tells us |
|---|---|---|---|
| 005, 006 | Stood at the second door at noon, first person, then looked up. | The door square in its doorway. Above: grey rain clouds and trees. No slab. | The slab is not always there at the same spot. |
| 008, 009 | Repeated the north-east viewpoint where the slab showed most in the first session. | Tall flat dark walls round the view and a black shape near the middle. The console said I had fallen from 1,450 to 508 (god mode had not taken). | The walls showed in the moment after the move. |
| 011, 012 | The same spot, a few seconds later. | No walls. An armoured figure with a horned helmet stood ahead; clicking it with the console gave RefID 00000014, which is the player. | The "guard" was my own character, and no grey planes stood round it. |
| 014, 015 | Lifted myself to repeat the fall test. | My character died from the fall and the game brought it back elsewhere, now in plain clothes, at night. | My mistake (god mode was off); it cost two looks. |
| 016 | At the second door, third person. | Daylight on the sand, with a large hard-edged shadow over it. | |
| 017 | The same, looking up. | A night sky full of stars, two seconds after a daylight frame. A huge dark silhouette of my character's head and shoulders against the stars, with stars showing through it. | The sky shows night while the ground is lit as day, and the sky draws over my own character. |
| 018 | Took off all my character's clothes, same view. | The silhouette is still there, now without the collar. | It is not clothing that makes it. |
| 019 | First person, same spot. | Daylight again, the hut and door clear, the big shadow on the sand. | Day and night swap between frames a few seconds apart. |
| 021, 022 | Third person, looking up, then the sky switched off with the console (`ts`). | With the sky on: stars over and through my character's dark shape. With the sky off: the same shape is plainly my character's back, solid, with its scale pattern. | The "silhouette in the sky" is my own character near the camera, with the night sky drawn over it. |

What this shows, and what it does not:

- **The sky is drawn wrong at Jal-Veesa.** Within seconds the same spot shows a daylit ground and a starry night sky,
  and the sky is drawn over near objects (stars through my character). The first session's night at Helstrom (047)
  showed the reverse: bright light at 11 at night with a sun-like glare. A sky that is out of step with the light, and
  drawn on top of things, is the leading candidate for "the sky gets completely blacked out by a big charcoal grey flat
  plane": the dark night sky, or something wrongly drawn in front of it, appearing over parts of the view while the
  ground is lit as day.
- **The guards' clothing is not the cause of what I saw.** The shapes came with my own plain-clothed character, stayed
  when it wore nothing, and no grey planes stood round the one armoured figure I saw (which was my own character). I
  did not see a guard of the 24 November kit at Jal-Veesa in either session, so I cannot clear that kit as a separate,
  second cause.
- **I did not reproduce the first session's brown slab itself**, and I did not get to switch off LOD (`tll`), water
  (`tws`) or fog one at a time under it. I stopped the machine early, at 19 minutes of a 40-minute allowance; that was
  my error, not a limit of the method.

What should come next, cheapest first:

1. Records: the new world's worldspace and its region weathers, the climate's sunrise and sunset hours, and whether
   any weather used there (or Community Shaders' sky settings) has a cloud or sky layer that is dark or drawn without
   depth. A sky drawn over near objects points at the sky settings rather than at the place.
2. In game, one short session: stand where the sky flips, and switch off one thing at a time (sky, LOD, water, fog,
   Community Shaders' features from its menu), one look after each, until the flip and the dark shapes stop.

## Fourth check: the sky over the player at Jal-Veesa (3 December)

I stood at Jal-Veesa's second door with the game's hour and weather left as they were. The game had set 8.19 in the morning and an overcast sky. Looking up, I saw no day-to-night flip and nothing drawn over the trees or the roof. Stills are kept on the work machine, not in git: `~/.argonia/state/ingame-check/sky/`.

| Still | What was set | What it showed |
|---|---|---|
| 007, 008 | untouched (8.19, overcast) | plain grey sky; the player is solid |
| 010 | hour 22 | night sky; the player is solid |
| 013, 016 | vanilla clear weather (81a); our Althii Fair (0A080B00) | stars; the player is solid |
| 021 | after a respawn, open ground | the player is solid |
| 024 | moved by console back to the door, under the eave, camera pushed into the body | the player is a dark shape with stars showing through it: the fault as seen before |
| 025, 027, 029 | sky off; fog off; LOD off, each restored after | the dark shape stays in each |
| 032, 036, 043 | vanilla weather; Community Shaders height fog off; Sky Sync off | the dark shape stays in each |
| 052 | one step out from under the eave | the player is half see-through |
| 055 | three steps into the open | the player is solid; the fault is gone |
| 057 | hour 13 | plain noon sky with clouds and the sun |

**Cause.** The see-through player is the game's own fade. When the camera is pressed against the player's body, the game fades the body out so it does not fill the screen. Here the camera was jammed in by the low eave and by being moved by console. The fade changed only when the camera moved away from the body. It did not change when the sky, the fog, the far landscape (LOD), the weather or the two Community Shaders sky features were turned off. This is how the camera works under a low roof, not a fault of our sky. I made it worse in my earlier checks by moving the player by console against walls.

**What remains open.** I did not see the dark brown slab at about 1400 high this time, so its cause is still unknown. The day-to-night flip seen in the second check did not come back without the hour being set by console. Most likely it was the hour change I made just before. Reed-Sill Weir and Hulzeeth were not reached in the time. Hulzeeth's base form is 1B028092; reaching her needs her placed reference.

**The new lighting branch.** It replaces our weather records. It would not change this fade, which belongs to the camera. It may change the slab if the slab is a weather layer.

## Fifth check: Reed-Sill Weir's map marker (3 December)

**From the files.** Reed-Sill Weir (outpost-m11-m63) and Jal-Veesa both lie in the Barsaebica region. Its six weathers (Fair, Cloudy, Mist, Rain, Storm, Steam, form ids 0A080B28 to 0A080B2D in this load order) all set a Community Shaders fog height of 190, with a falloff of 2.0. Their densities run from 0.098 (Fair) to 0.447 (Mist and Steam). The ground at the map marker is at about z 56, so the fog's height is about 134 above the ground, near eye height. At Jal-Veesa's second door the ground is at about 360, so the fog's height is below the ground there. No fog height of this region stands far above either place. The only fog height near 1400 belongs to the highland class (1340), which is not this region's.

**In the game.** I travelled there by console to the map marker, at z 120, in first person, with the hour untouched (8.15, rain).

| Still | Weather and hour | Looking up |
|---|---|---|
| 006 | as found: rain, 8.15 | grey rain clouds; sky not covered |
| 007, 009 | Mist; Steam | the sky is a flat tan fill with clouds faint behind it: the fog colouring the sky, not a plane |
| 008 | Storm | dark grey rain clouds; not covered |
| 013 | Steam, 20.00, looking level | normal evening; a person, Nur-daro, looks right |
| 016, 018 | Storm, 23.00; risen to z 400 | dark night sky with rain; no ceiling while rising |

**What I found.** The sky was not blacked out at the marker in any of the region's weathers, at morning, evening or night. Mist and Steam paint the whole sky a flat tan, which may read as a veil, but it is not charcoal and not a plane. The owner's charcoal plane is not reproduced. I did not reach the place by the Travel power, so an arrival-only state, such as the first frames after a fast travel, is not ruled out.
