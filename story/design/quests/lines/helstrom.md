# Helstrom: the seat and the stake

> **Parked draft. Not the plan.** The owner withdrew this story and its four quests on 2026-12-05: "ditch the
> central tension and story for now. We will come back to it later, as well as side quests." He will author
> Helstrom's stories and side quests later. Nothing here is the world's truth or a promise, nothing here is to be
> built, and no builder, place agent or quest writer reads this page as a brief. The place record, the city's design
> and the promise list no longer state any of it. The 21 older one-line Helstrom premises in the story database
> are untouched and unbuilt, and wait on the same later authoring.

> **Owner rule for whenever this is authored (2026-12-05).** A hearing, rumour or line that names a village's sick Hist
> is true of the built game: that village's own tree is a sick state of that place at the main-quest stage the line
> speaks from, and the line is a row in `story/data/sick-hist-lines.jsonl` (schedule: `story/data/sick-hist-schedule.jsonl`;
> check: `python3 -m tools.places.sick_hist`).

This page is the plot of Helstrom's own story: what the city is about, what is inside its Xanmeer and the four
quests that carry its conflicts. It was written on 2026-12-04 to the owner's note on issue 119, in which he called
the city's first story boring and thin on lore and pointed out that the Xanmeer's inside had not been described. It
is a plot and not yet a set of outlines: the owner reads it first, and the outlines with their stage tables follow
when he has passed it. It keeps the city's 46 buildings and its 105 people as they stand
([helstrom-city](../../../../newworld/places/helstrom/design.md)). The lore behind it is gathered in
[helstrom-lore](../../../../docs/design/places/helstrom-lore.md). Lore is cited as `file:line` under `story/lore/`,
and **X** marks this page's own extrapolation from the cited lore. Everything is inside the quest ceiling
([quest-system](../../../../.claude/skills/quest-system/SKILL.md)) and asks for no new block.

**Words.** *Naheesh*: a tribe's elder, who carries its songs and its naming secrets and commands nobody
(`topics/material-culture.md:230`). *Grave-stake*: the carved post driven through an Argonian's body into the mud
at burial, cut with the story of that person's whole life (`topics/sithis-nisswo-shadowscales.md:123-126`).
*Grave-singer*: the person who stakes the dead, reads their stakes and sings over them. *Bog blight*: the walking
dead thing that a body becomes when its stake is pulled out (`topics/sithis-nisswo-shadowscales.md:126-128`).
*Xanmeer*: a stepped stone temple of the priest-kings who ruled before the fall that Argonians call Duskfall.
*Nisswo*: a travelling preacher of Sithis, the god of change, who teaches people to let go of things
(`topics/sithis-nisswo-shadowscales.md:17-21`). *The Root Talk*: the gathering of the interior's elders at Helstrom
in the holy month of Hist-Tsoko. *The Chukka-Sei*: the trial at which a young Argonian is given an adult name
(`topics/material-culture.md:210`). *The levy*: Helstrom's guard, townspeople who serve turns under arms. *The
Xeech-Leel*: the party that rules the province. *The Toh-Reel-Ka*: its secret guard, for whom the player works in
the main quest.

## 1. What Helstrom is

Helstrom is the capital in the middle of the marsh, and no army has ever taken it. Its people say so every day and
have built their whole pride on it. The Empire's legions stopped short of it in the First Era and never besieged it
(`helstrom.md:36-39`). It has no wall, because strangers die in the swamp around it. It has no stone, because stone
is the mark of the priest-kings, and Argonians gave up kings and stone together (`topics/material-culture.md:302-304`).

It has one stone building all the same. The old Xanmeer stands over the reed roofs at the north-western edge, twice
the height of anything else in the city. The city tends it as a warning, as Argonians tend every Xanmeer
(`topics/sithis-nisswo-shadowscales.md:29-32`). In its hall there is a throne. The rule of the hall is that nobody
sits on it. An old Ancestor Lizard, one of the small lizards that the lore names after the city (`helstrom.md:14`),
has slept on the seat for longer than most people can remember, and the elders say that this is the right use for a
throne (X).

A player could say the idea of the place after five minutes there: "Nobody has ever taken this city, nobody is
allowed to sit on its throne, and they are a little too pleased about both."

**The register.** The main quest is a hunt across the province with spies on both sides. Helstrom's story stays
inside one city and is a comedy with a ghost story under it. Its people are dry and hard to impress. The lore gives
that manner to the tribes of the middle marsh, who are sardonic, incurious about the world outside and willing to
help a stranger all the same (`tribes.md:92`). The main quest asks who should be trusted with the trees. Helstrom
asks a smaller and older question: what does a people that believes in letting go do with the one thing in its past
that it cannot put down?

## 2. The truth under the story

**What the player is shown.** A proud, safe city. Two elders who quarrel in public over whether strangers should be
let in before the Root Talk. A guard with a bad name. A hall where the elders sit every morning in front of an empty
throne. New grave-stakes standing beside the doors of people who are plainly alive. A water-carrier who brings
river water to the houses in some weeks and will not say what is wrong with the city's spring.

**What is true.**

1. The priest-kings of the Xanmeer kept the Root-Folk's first Hist tree walled up in a chamber of the temple, where
   its own people could not reach it. Every Xanmeer had such a chamber (`topics/material-culture.md:40`,
   `topics/hist-placement.md:29`). When the kings fell at Duskfall the people broke in and found the tree dead. The
   young tree at the Hist Square grew from its root (X: the built city tree is young for a Hist, and this is why).
   The city then made its rule about the throne.
2. In the Third Era the Empire made Helstrom one of its city-states without a siege (`helstrom.md:40-41`). The
   Empire wanted a king to deal with. The city, amused, lent it one: an elder who sat on the throne under an Imperial
   name whenever the Empire's envoy came, and got up when he left (X). People here still answer to names that
   strangers give them, as the raft-master Poles-Upriver does.
3. The last lent king was Geem-Xal, whom the Empire called King Germanus (`helstrom.md:45-46`). He liked the chair.
   He kept sitting in it when the envoy had gone. He took the Empire's pay, paid the levy out of it for forty years
   and set it to searching packs at the landing (X).
4. In 3E 433 the Hist trees called every Argonian home and the Empire's grip ended
   (`topics/history-timeline.md:73`). Geem-Xal would not get up. The levy carried him through the stone door at the
   west end of the hall into the old tree's chamber and shut the door on him, as the kings had once shut it on the
   tree. He died in there. The grave-singer of the day staked him at the dead tree's stump, as every dead Argonian
   is staked (X).
5. A generation later the An-Xileel ruled, and to have served the Empire was the fault that no tribe forgave
   (`tribes.md:122-126`). His own grandchildren went in by night and pulled his stake, so that nothing in Helstrom
   would name a king. He rose as a bog blight. They shut the door again. His family has kept the stake and the
   door's key ever since, because no Argonian will destroy a grave-stake. Since then the recitation of the city's
   history at the Root Talk has had a pause of one breath in it where his name was (X).
6. The family is the household of Kuxeesh, the pilgrim host. Ooxa-Leet, the elder who would shut the landing to
   strangers, is its head in this matter. The guard who stands at the stone door every day, Raxeela-Hut, lodges in
   the same house. The elders' morning sitting in the hall is a watch on that door, kept between the dead king and
   his chair. The Xeech-Leel's council holds its open sittings on the same benches and has never asked what is
   behind the door (`topics/material-culture.md:305-307`).
7. The chamber's pool feeds the city's spring. In the weeks when the blight wades in the pool, the spring runs sour
   (X, from `helstrom.md:59-65`).
8. Books in the rest of Tamriel still name King Germanus of Helstrom. A stranger can arrive knowing the one fact
   that the city has buried. That is the real reason for Ooxa-Leet's stand at the landing.
9. This season a Nisswo, Uta-Tei, lodged for a week at the Pilgrims' Rest, in the family's own house. The
   grave-singer Ekaneesh had told her about the gap in the city's row of stakes. A Nisswo's way of preaching is to
   steal a thing and leave clues so that it can be found (`topics/sithis-nisswo-shadowscales.md:19`). Uta-Tei took
   the king's stake from Ooxa-Leet's keeping and hid it in the Xanmeer, in the room behind the throne. She paid the
   city's stake carver, Huzeel-Tan, to cut grave-stakes for five living people and stand them at their doors. Each
   one tells its owner's life so far, and one line on each is about the king. Then she walked on. She is not in the
   city when the player arrives (X).

Nothing here needs a new idea about how the world works. A pulled stake makes a bog blight, Nisswo steal things as
sermons, the Empire did hold the city, and the lore does give it a king.

## 3. The people who matter

Every person below already lives in the city. The ids are those of the people source
(`newworld/sources/people/helstrom.json`).

| Who | Id | What they want | What they hide, or what it costs them |
|---|---|---|---|
| **Ooxa-Leet**, an elder of the assembly, who gives the young their adult names | `helstrom.PADKRG87WPNXXSJ0N7W8TWYS51` | the stake back and sunk where no preacher will find it; the landing shut to strangers | she is the lent king's great-granddaughter. She cannot say what was stolen from her without saying what it is, so she asks after "a post, of no importance" |
| **Hixee-Ra**, the other elder, who recites the city's history at the Root Talk | `helstrom.9NSKR4AZPYF3XXEDHPN0TX6WQK` | the breath of silence in the recitation filled, whatever it holds; strangers let in on an elder's word | she vouched for Nesh-Deeka, whom she takes for a tally-keeper, and so let the Toh-Reel-Ka's handler into the city. If the stake is read out, the house that pays is one in which she has eaten all her life |
| **Ekaneesh**, the grave-singer | `helstrom.E4G7P7W1SB055JJNA9BMYTA5FC` | the dead man staked and sung, as every dead person is owed | she told the Nisswo about the gap in the row. She does not say so until the stake is planted |
| **Huzeel-Tan**, the stake carver | `helstrom.BW3NCY7HAY3B814SESJG6NG0ZW` | to be paid, and to carve well | he lives in Kuxeesh's house and carved the lines about his own kin without asking what they were about. He is starting to guess |
| **Kuxeesh**, pilgrim host | `helstrom.VP6HTF3EAYM7XEM7WECSPEG8FN` | a full house in the pilgrim season | he lodged the thief for a week and took a sermon as payment. He sells pilgrims a cup that is not what he says it is (quest 4) |
| **Raxeela-Hut**, of the day watch, who stands at the stone door | `helstrom.H2SJRZ04Y8B7N1Q9D4SC7R8Z02` | a quiet post | she carries the key to the door at her belt and believes she guards a gaol of old traps |
| **Meeja-Tsoi**, pilgrim guide, who takes the day's offerings up to the lizard | `helstrom.JTM30R0H4G18Z3F47P0AS01C6B` | Kuxeesh brought down, since they fight over every pilgrim | she lent the Nisswo her key to the room behind the throne and saw her carry a long bundle in |
| **Tzalun**, the oldest of the levy, who leads the day watch | `helstrom.87WTH0EW4WJ6AQ9CTRC7GXAZTS` | the night watch's custom ended before the Root Talk | the day watch's own habit of searching packs was begun on a king's pay |
| **Nine-Teeth**, of the night watch | `helstrom.6E8A5X2P02B4VC5QE4D7CPY62V` | the night left as it is | last season her watch put a pilgrim in the mud, and the elders blamed the whole levy |
| **Taleeka-Ma**, tree-minder and healer | `helstrom.V7CK5843EKQS34ZEHS9HJ39CHN` | no pilgrim soothed with a lie in the tree's name | she allows so little sap to be drawn that the lie has a market |
| **Uxal-Dee**, of the night watch at the Xanmeer Way | `helstrom.K4PGMQRCH4TMQD9YTKRX4889CV` | to be believed | he hears the stone door struck from inside on some nights |
| **Ruxa-Neel**, the water-carrier | `helstrom.Y46N24V2QMQMA14C1EF3ZC8NP0` | to sell river water | she knows which weeks the spring sours and has been told not to discuss it |

Nesh-Deeka, the player's handler in the main quest, has one line here and no part (section 8).

## 4. The Xanmeer, room by room

**What it is in the lore.** A Xanmeer is a temple of the priest-kings: stone built to last for ever by people who
were afraid of death and of being forgotten (`topics/sithis-nisswo-shadowscales.md:17-21`). Each had a chamber where
the kings kept the tribe's Hist tree, safe from invaders and cut off from its own people
(`topics/material-culture.md:40`). Argonians now build in reed and mud that is meant to be replaced. They look after
the old temples all the same, as lessons. Visiting Nisswo tend them (`topics/sithis-nisswo-shadowscales.md:29-37`).

**What ours is.** The outside is the stepped temple that stands on the city's north-western edge, 25 metres tall,
above the northern way in. The inside is the throne wing of a larger ruin from one of our mods (King of the
Murkmire's Teeth of Sithis Halls), lit and cleaned. The main quest uses that whole ruin, dark and full of enemies,
as the drowned tower of Teku-Sul. A player who has stood in Helstrom's hall will know Teku-Sul's when they reach it:
the same hall with its lamps out.

**Who has it now.** Nobody owns it, so nothing done inside it is a crime. The assembly's elders sit in the hall each morning, and the Xeech-Leel's council
uses the same benches for its open sittings. The levy posts one guard inside. The key to the stone door hangs at the belt of the guard who stands by it, who is
of Ooxa-Leet's household. The pilgrim guide has the key to the room behind the throne.

| Room | State | What it is | What a player finds and can do |
|---|---|---|---|
| **The Lamp Walk** | built | The long entrance passage, lit with gold lamps down its length. | It is open from 8 to 20. It leads straight to the hall. |
| **The Hall of the Seat** | built, but the lizard and its offering bowl are to add | A high hall with the throne on a raised floor in the middle and six stone benches in two arcs on its west side. The benches stand between the throne and the stone door. The Ancestor Lizard sleeps on the seat, and people leave it frogs. | From 9 to 12 Hixee-Ra and Ooxa-Leet sit on their benches and can be heard disagreeing. Raxeela-Hut stands at the stone door, which is an odd place for a hall's guard, and says only that it has been her post since she joined the watch. The throne cannot be sat on. A player who asks why is told that it is taken. |
| **The Name Room** (south door) | built and bare; pegs and necklaces to add | The room where a young Root-Folk waits out the night before the naming trial. Necklaces of crocodile teeth, one for each child not yet named, hang on pegs (`topics/material-culture.md:170`). | Open by day. Ooxa-Leet can be asked here what an adult name is. It is the first sight of the necklace that she offers in quest 2. |
| **The Warm Room** (east door, behind the throne) | built and bare; reed bundles and a sleeping mat for the lizard to add | The king's old bedchamber. The stone here stays warm, and the lizard sleeps in it at night. Meeja-Tsoi stores the offerings here. | Locked (Adept). This is where the Nisswo hid the stake, a wall away from the elders who sit looking for it every morning. Quest 1 ends here. |
| **The stone door** (west) | built and locked; it cannot be picked | The door that the levy shut on the king in 3E 433. | It opens only with the key that Raxeela-Hut carries. Ooxa-Leet has it opened for the player in quest 2. A player who lifts the key earlier can go in early: the blight is there and can be fought, but the stump and the water do nothing for a player without the stake. |
| **The Gate** | to build | A short passage behind the stone door, with the kings' old drop-gate standing raised. | The first room of the only dangerous place inside the city. Mud on the floor, and the drag marks of something that paces. |
| **The Root Chamber** | to build | A long sunken hall, flooded deep, with a stone causeway down the middle to a landing at the far end. The dead stump of the first tree stands on the landing among hanging roots. This is the chamber in which the kings walled the tree. | The bog blight that was Geem-Xal walks the landing, still wrapped as he was buried. He carries the crown that the Empire gave him. A tablet that the old kings cut stands by the stump. Quest 2 is decided here: the player plants the stake at the stump, at the blight's end of the hall, or throws it into the deep water from the near end of the causeway. |

**The two rooms to build** are not new work from a kit. The ruin that our hall was cut from goes on to the west of
the stone door: first a guarded gate passage, then a sunken hall with deep water under a causeway and tree pieces
along its walls (sized from the source ruin's refs by reading, to be confirmed in the studio by the place's agent: floor at 576 units below the hall, water planes, six causeway pieces, 15
tree and root pieces). The plan is to widen the cut of that same ruin by those two rooms, wall off the arch beyond
them and strip their traps and their creatures, as the hall was stripped. A dead Hist piece for the stump, the
tablet (a carved stone of King of the Murkmire's, under our name) and the blight (Curse of Cipactli's bog blight, at
a fixed level of 15) are added.

**What is forbidden.** Sitting on the throne. Going through the stone door. Carrying any of the temple's stone away.

**What a player can do there, by stage of the game.**

- *On first arriving:* walk in, hear the elders, meet the lizard, look into the Name Room, try two locked doors.
- *During Helstrom's story:* find the stake in the Warm Room (quest 1); go through the stone door and settle the
  king (quest 2).
- *Afterwards:* if the stake was planted, the stone door stands open for good, the stake stands at the stump and
  the spring runs clean. If it was sunk, the door is locked again.
- *Late in the main quest:* a player who has seen the drowned hall at Teku-Sul can say so to Hixee-Ra, who answers
  that the city keeps its own hall lit so that it never becomes that one.

**Its secret, and how it bears on the city.** The city that was never taken was once bought, and the proof walks
about behind the hall where the city is governed. Both elders' stands follow from it. Ooxa-Leet fears strangers
because strangers have read the books. Hixee-Ra wants the silence filled without knowing what is in it.

**How it bears on the main quest.** Lightly. The tablet by the stump gives the kings' reason for walling the tree:
they did not trust their own people with it. The main quest's tablet in Orestheia, the Kothringi capital, gives the same kings' reason
for sealing the Root. A player who reads both has learnt something about the people who made the Eye. No stage of the
main quest reads anything from this story.

## 5. What a visitor notices in the first ten minutes

1. At the landing, a guard goes through the player's pack while an old woman asks the raft-master who vouches for
   the stranger. A second old woman comes down the bank and says that she does. They argue in front of everyone
   (built: the arrival scene).
2. There is no stone and no wall anywhere, and then the stone temple shows over the roofs.
3. A carved post stands beside the door of the boatmen's lodge. It is a grave-stake, and the name on it is the
   lodge-keeper's. He is serving stew ten paces away and would rather not discuss it (to add: five posts).
4. In the temple a lizard is asleep on the throne (it keeps to the seat). Two elders on stone benches talk across it, and a guard has her
   back to a shut stone door (built, except the lizard).
5. A woman goes by with yokes of river water, in a city that has a spring (built).
6. After dark a guard on the plank walks tells the player, politely, that he is going to fight them now (quest 3).

## 6. The story

Every skill check below is a fixed number. Speech, Pickpocket, Alchemy and Restoration checks are at 25 in quests 3
and 4 and at 35 in quests 1 and 2. A check that fails has its own refusal and leaves the other ways open. Nobody in
these quests has to stay alive for the quest to go on: what a death changes is said with each quest.

### The central tension: never taken

The city's boast against what its one stone building keeps. Each side has a real case.

*Ooxa-Leet's case.* The boast does work. Armies never tried the city because the city was known never to fall, and
the young are raised to deserve it. One weak old man who took foreign pay should not be allowed to unmake that two
hundred years after his death. Nor should his great-grandchildren be shunned for him. They would be, because
serving the Empire is never forgiven (`tribes.md:122-126`).

*Hixee-Ra's case.* The dead belong to the Hist, whatever they did in life. A city that pulled a man's stake to
improve its own story has done what Sithis's preachers warn against, which is to grip the past so
hard that it hurts (`topics/sithis-nisswo-shadowscales.md:21`). The spring is sour for weeks at a time and the
door is being struck. And a city that can say "we were bought once, and we ended it ourselves" has less to fear
from a stranger with a book.

*What is not what it seems.* The morning sitting is a watch that passes for a council. The guard in the hall is
guarding the city from one room of it. The elder who hates strangers has to ask a stranger
for help, because no Root-Folk will touch a king's stake: whoever handled it would be taken for his kin or his
servant. An outsider's hands put no mark on any house, and an outsider can be disowned afterwards.

**1. The Stakes by the Doors** (Helstrom: the doors of five buildings, the Singing House, the Offering House and
the Xanmeer's Warm Room). The quest begins when the player reads any of the five new grave-stakes, asks Huzeel-Tan
about them at the Singing House, or is asked by Ooxa-Leet at the Levy's Post whether they have seen "a post, an old
one, of no importance". The stakes stand at the Boatmen's Lodge (Sleeps-Last's), the Balm House (Ajum-Teel's), the
Levy's Post (Tzalun's), Hixee-Ra's house (hers) and Kuxeesh's house (Ooxa-Leet's). Each is fixed in the ground and
is read where it stands, as a few lines on a message box. It tells its owner's life so far in the manner of a
grave-stake, drily. Its owner has an opinion of it. Ajum-Teel's father says that the carving is the best
likeness of his son yet made. One line on each stake does not belong to its owner. Three of those lines say what
happened: a seated one who paid the watch for forty floods before the watch shut a door on him; a house that
pulled what it had planted; a city that says "never taken" and leaves a breath where a name was. Two say where to
look: the old one now basks where the seated one sat, and the post lies warm at the seat's back. At the Singing
House the grave-singer Ekaneesh answers the topics *grave-stake*, *Nisswo* and *a stake pulled*, so that a new
player knows before the end what a pulled stake does to the dead. The player works out from the lines that a king's
grave-stake lies in the room behind the throne. No marker shows that room until the player reaches its door (the
ceiling's riddle block). A player who does not care for riddles has a plain way to the same place: Meeja-Tsoi at
the Offering House, asked about the Nisswo, says that the preacher borrowed her key to the room behind the throne
and carried a long bundle up there, and from that line on the journal marks the door. Huzeel-Tan recites every line
that he carved for 50 gold, or for nothing to a player who talks him round (Speech). The Warm Room's door has an
Adept lock. The player picks it (Lockpicking), lifts the key from Meeja-Tsoi (Pickpocket), buys an offering for the
lizard at her counter for 40 gold, at which she sends a girl to unlock the room for the delivery, or tells her that
they bring an offering of their own (Speech), with the same result. Inside, the king's stake leans among the reed
bundles. It is nobody's property. The player takes it and can read it. It tells his whole life in under 150 words,
as stakes do: his name, the name that the Empire gave him, the chair, the pay, the door and the night when his
grandchildren came. Under the old cuts is a fresh line in the Nisswo's hand: two will ask for this, the one who
names the young and the one who recites; hear both, then go west. Taking the stake ends the quest, and it does so
for a player who found the room before anyone spoke to them of it. *If they die:* nobody here is needed. Each
stake's owner has lines only while alive. *Leads on:* the journal records the Nisswo's line and marks Ooxa-Leet,
who names the young, and Hixee-Ra, who recites.

**2. Between Him and His Chair** (Helstrom: the Levy's Post, the Root Talk House, the Xanmeer's Gate and Root
Chamber, the Singing House). Each elder speaks to a player who has the stake. Ooxa-Leet tells the story as her house
tells it and asks the player to carry the stake through the stone door and throw it into the deep water of the
chamber, where it will lie with him and no preacher will find it. Hixee-Ra tells the player about the breath in
the recitation and asks them to plant the stake at the stump, which lays a blight for good, as nothing else does,
and to take word to Ekaneesh, who will read it to the city. Each says plainly what the other's way costs, and each
says what she will give (section 7). Both warn the player about what is behind the door, and Uxal-Dee of the night
watch describes the knocking to anyone who asks. Ooxa-Leet has the stone door unlocked for any player who says
that they will go in. She does not ask them to promise which way they will choose, because she believes that an
outsider will take the easier job. A player can lift the key from Raxeela-Hut instead (Pickpocket), or take it from
her body. Behind the door the blight walks the landing at the far end of the causeway. He is the hardest fight in
the city, at a fixed level of 15. The deep water is used from the near end of the causeway, out of his reach, so
sinking the stake needs no fight and no skill: it is the easier job. The stump stands on his landing. To plant the
stake the player must reach it: by killing him first (blade, bow or spell), by going quietly along the dark side of
the causeway (Sneak), or by running for it and taking his blows. The stake driven in at the stump lays him at once:
he falls where he stands, whatever state the fight was in. Either act uses up the stake. He carries the Empire's
crown, so the crown comes to every player who plants the stake and to a player who kills him before sinking it.
The tablet is there to read. The player then reports: to Ekaneesh at the Singing House if the stake was planted,
to Ooxa-Leet if it was sunk. A blight that was killed and not staked rises again, so when a player who killed him
and sank the stake reports, he is walking once more behind the locked door. *If they die:* with Ooxa-Leet dead, the
stone door opens only with the guard's key, and Kuxeesh takes the report of a sinking and gives the necklace
without the name. With Ekaneesh dead, Hixee-Ra takes the report of a planting at the Root Talk House and gives the
dead singer's book of the Staking Verse. With both of a pair dead, the journal closes the quest with what was done
and nothing is given. The Nisswo's line on the stake tells a player what the two ways are even when both elders are
dead. *Leads on:* nothing further.

### A lesser tension: whose city the night is

The lore's two plainest facts about Helstrom are that its guard is dangerous and that its alleys are both wonderful
and dangerous (`helstrom.md:11-12`). A weak hint of a fighting tradition comes with them: the city's team in a
gladiators' league would have been called the Pit Daemons (`helstrom.md:54-57`). Our city makes all three true with
one custom (X). By day the levy is Tzalun's. It searches packs and asks who vouches. By night the plank walks
belong to the night watch, who by old custom may call out anyone who is abroad after the lamps are lit. The two
fight until one yields, the loser pays a forfeit, and the matter is over by morning, as quarrels between Argonians
are meant to be (`tribes.md:117-121`). Raft crews from three rivers come to try the Helstrom night and call the
night watch the Pit Daemons.

*Tzalun's case.* Last season the night watch called out an old pilgrim who did not know that she could refuse.
She has not walked since, and Taleeka-Ma still tends her. The elders blamed the whole levy. The Root Talk is coming
and the city will be full of old people from other tribes. He cannot order the night watch to stop, because a
tribal levy has no captain.

*Nine-Teeth's case.* Every quarrel in Helstrom is taken to the night watch, which is why no raft crew has ever drawn a knife
in the market. A guard that only searches packs is a toll-keeper. The night's custom is older than the day's, and the night watch is the half of the levy that never took the king's
pay, which is the truest thing in the city's boast, though she does not know it. One bad night in a hundred years is a reason to explain the custom better. It is no reason to end it.

*What is not what it seems.* The guard who stops the player in the dark is not robbing them. He is paying them the
city's oldest compliment, which is to treat a stranger as worth fighting.

**3. The Night Watch's Round** (Helstrom: the door of the Stew Pot by night, the Levy's Post, the plank walks of
Mud Lane). Tzalun, at the Levy's Post by day, warns any new arrival about the night and can be asked what he would
change. Gahzeel of the night watch stands by the Stew Pot's door through the night. He speaks first and calls the
player out. He explains the custom in three plain lines, says that refusing costs nothing and tells the player
about the Round whether they fight him or not: three of the watch in turn, himself, Hulun-Kesh and Nine-Teeth. By
the Round's own rule, whoever beats all three names Nine-Teeth's forfeit. Tzalun asks the player to win the Round
and name the Round itself as the forfeit, which is how it can end by its own rule. Gahzeel yields
when he is badly hurt (the ceiling's fight to a yield) and pays a forfeit of 40 gold. Hulun-Kesh fights, or
concedes to a player who talks well (Speech), or to one who pays his forfeit for him, 60 gold. Nine-Teeth must be
fought. Any way of fighting is allowed. None of the three can die in a bout, but the player can: the game has no
way for the player to yield, and Gahzeel says so. A character who cannot fight tells Gahzeel that the Round is not
for them, which closes the quest at no cost. Before her bout Nine-Teeth makes her case and her offer: she will
teach a player who leaves the night alone. When she yields, the player names the forfeit (a choice on a message
box): the Round ends, or she teaches. Quest 1's stake at the Levy's Post gives this quarrel its beginning: the day watch's
searching of packs began on the king's pay. *If they die:* a dead Gahzeel or Hulun-Kesh counts as beaten. With
Nine-Teeth dead the Round is over, and Tzalun pays what he promised, without thanks. With Tzalun dead the forfeit
is still named and the blade is not given. *Leads on:* nothing.

### A lesser tension: what the pilgrims are sold

Pilgrims come to Helstrom's tree for the Root Talk, and this year they are coming early, because trees in their own
villages have fallen sick. That is the trouble at the heart of the main quest, seen here from the roadside. They want
to taste the capital's sap and hear the Hist. They come to this tree because of the boast: the tree of the city
that never fell must be the oldest and strongest in the marsh. It is the youngest of the great trees, grown from the
root of the one that the kings walled in (section 2), and only the tree-minders know its age. The tree-minders allow very little sap to be drawn. Sap taken raw
and in quantity is also dangerous: it poisons Argonians who take too much, and it sends other races into a killing
rage (`topics/hist-and-sap.md:34-39`).

*Taleeka-Ma's case.* A pilgrim who is told a comfortable lie in the tree's name goes home knowing less than when
they came, and their own tree is still sick.

*Kuxeesh's case.* They have walked three weeks. He gives them one good night for the price of a mat. The
tree-minders give them nothing at all, and the pilgrims then go to the tree by night and drink raw sap.

*What is not what it seems.* The fraud is the safe thing and the real thing is the poison.

**4. Grove Sap** (Helstrom: the Tree-Minders' Hall, the Pilgrims' Rest, the sap pool at the city tree, Wujeel's
stall). A pilgrim sits sick in the Tree-Minders' Hall with a gold tongue and waking dreams. Meeja-Tsoi tells
everyone that Kuxeesh's "grove sap", sold by the cup at the Pilgrims' Rest, has poisoned him. Taleeka-Ma asks the
player to bring her a cup of it. Kuxeesh sells his cup only to pilgrims. An Argonian player is taken for one and
pays 10 gold. Any other player takes a cup from the shelf by the pot, which is theft if they are seen (Sneak), or
talks the cook Lumeexa into pouring one (Speech). Every cup is the same thing, a Cup of Grove Sap, and it is a real
drink that restores a little stamina. A player who knows the craft tells Taleeka-Ma what it is as they hand it over
(Alchemy). For any other player Wujeel names it for 30 gold, or Taleeka-Ma finds out for herself, which costs the
player her better opinion and nothing else. It is lumberry syrup and spring water. It could not have turned a
tongue gold. Taleeka-Ma then says that only one thing does that. It comes from one place. At the city tree
a pilgrim's bowl lies at the edge of the sap pool, sticky with raw sap. The rootworm handler Cheeval-Xu, who works
beside the tree, says that he saw the sick man himself kneeling at the pool in the night. A player with some skill
in healing can ease the man (Restoration), and he then says it in his own words: he drank Kuxeesh's cup, felt
nothing and went to the tree alone. The player reports to Taleeka-Ma and chooses how much to say: that the man
drank from the pool, which is true and enough to treat him, or that with what Kuxeesh's cup really holds. Kuxeesh
and Taleeka-Ma have each made their case to the player before that, and Taleeka-Ma has said what follows if the
cup goes on being sold: more of them at the pool, and no time left for her pupils. *If they die:* with the pilgrim dead the bowl
and Cheeval-Xu still give the answer. With Taleeka-Ma dead her daughter Xilsa-Jee takes the report and can give
nothing of her mother's. With Kuxeesh dead only the full report can be made. *Leads on:* nothing. The player has
now met the household of quest 2 as kindly cheats, before learning what else it hides.

### Smaller quarrels that are already built

They stay as they are: the sap-seller Wujeel and his son Ajum-Teel, who undersells him from the Balm House; the two
porters who race for every raft; the pilgrim host and the pilgrim guide at the South Gate; the landing crew's
false river monster (the built quest The River Monster).

## 7. The endings, and what each gives and costs

No ending of one quest shuts another quest. Each ending records a number in the game. The lines named below read it.

Quest 2. Each elder tells the player this trade before they go through the door.

| Outcome | What the player gains in play | What the player loses or can no longer get | Who pays, and where the player sees it | What builds it |
|---|---|---|---|---|
| **Sung** (the stake planted, word taken to Ekaneesh) | Ekaneesh teaches the Staking Verse (Skyrim's Repel Lesser Undead, under our name). The Empire's crown, a circlet of Skyrim's with its template's fixed enchantment on magicka, of use to a spell-caster. Hixee-Ra goes on training Speech. The stone door stays open | the adult name and its necklace; Tzalun's training in One-Handed, since the stake says what the levy did for pay | Kuxeesh's household: Ooxa-Leet, Kuxeesh and Huzeel-Tan greet the player as the stranger who did it. Ruxa-Neel has no water to sell. Away from the player, the planted stake is switched on at the stump | a taught spell; training lines gated on the stored number; a thing switched on from the Singing House |
| **Sunk** (the stake thrown into the deep water, word taken to Ooxa-Leet) | Ooxa-Leet gives the player an adult name of the city (one fixed name, by which her household and the levy then greet them) and the Named One's Necklace (a necklace of Skyrim's under our name, with the fixed enchantment of its Necklace of Wielding) and 300 gold. Tzalun goes on training. The crown too, but only for a player who chose to kill the blight | the Staking Verse; Hixee-Ra's training, since she guesses what was done; the Root Chamber, which is locked again and its key taken back | Ekaneesh, who has no more to say to the player. The dead man, who walks. Uxal-Dee, who goes on hearing the door. Ruxa-Neel goes on carrying water | a given item; a door locked and a key taken; a second blight switched on behind it where the first was killed; lines gated on the stored number |

The sinking is the easier job and pays a fighter: gold, a necklace for the sword arm and the levy's trainer. The
planting asks the player to get past the blight and pays a talker or a spell-caster: a spell, a crown for magicka
and a Speech trainer. A player who never reports has whatever they took and nothing else.

Quest 3.

| Outcome | What the player gains in play | What the player loses or can no longer get | Who pays, and where the player sees it | What builds it |
|---|---|---|---|---|
| **The Round ends** | Tzalun gives the player the Day Watch's Blade (an Argonian sword of the load order under our name, with its fixed enchantment) and raises One-Handed by two | Nine-Teeth's teaching | Nine-Teeth and her watch, who keep their posts and call nobody out, and say so. The raft crews at the lodge, who say that there is now no reason to come upriver | a given item; a skill raised; lines gated on the stored number |
| **She teaches** | Nine-Teeth raises Block by two at once and trains it afterwards | the blade | Tzalun, whom the elders will blame again. The old pilgrim's kin, and Taleeka-Ma, who will tend the next one | a skill raised; training lines gated on the stored number |

Quest 4.

| Outcome | What the player gains in play | What the player loses or can no longer get | Who pays, and where the player sees it | What builds it |
|---|---|---|---|---|
| **The pool only** | Kuxeesh teaches the recipe of his cup (made at any cooking pot) and gives the player a mat at the Pilgrims' Rest for good | Taleeka-Ma's sap, and her training in Restoration: the cup still sends its disappointed drinkers to the pool, the sick mat in her hall is never empty again and she has no hours for a pupil | Taleeka-Ma, and her daughter Xilsa-Jee, who is set to watch the pool every night and says what that costs her. The sick pilgrim on the mat, who stays | a recipe opened; ownership of a bed; training lines and Xilsa-Jee's night post gated on the stored number, switched from the Pilgrims' Rest |
| **The whole of it** | Taleeka-Ma goes on training Restoration and sells the player jars of Hist sap, which she sells to nobody else. A jar is a strong potion of health and stamina with its template's fixed strength, and she says what it does before the player chooses | the recipe and the mat, and the Pilgrims' Rest itself, the cheapest bed and stew in the city, which serves the player no more | Kuxeesh and Lumeexa, whose pot is taken off the fire while the player is in the hall. The pilgrims at the Rest, who say that they slept badly | lines gated on the stored number for her stock; the pot, its cups and the sick pilgrim switched off from the Tree-Minders' Hall |

## 8. Where it touches the main quest

- **Quest 5 of the main quest** brings the player to Helstrom to meet their handler, Nesh-Deeka. Hixee-Ra vouched
  for her. The elder whose openness the player may come to admire has already let the province's secret guard into
  the city. She does not know it. Nothing is made of this in any stage. It is there for a player to notice.
- **Nesh-Deeka's one line.** A player in her service who shows her the stake is told to give it to neither elder
  and keep it, because a city that owes a silence is more use than a city that is grateful. It is in her character:
  she likes the power that her post gives her. The line moves nothing.
- **The pilgrims** arrive early because trees at home have fallen sick (quest 4).
- **Quest 13 of the main quest** reaches the drowned hall of Teku-Sul, which is Helstrom's hall in ruin, and quest
  15 reads the kings' tablet at Orestheia, which answers the tablet in the Root Chamber.

Helstrom's story can be played before, during or after the main quest and uses nothing that the main quest needs.

## 9. What it needs, and what it changes elsewhere

**Of the ceiling:** nothing new. It uses the riddle place with no marker, the fight to a yield, the choice on a
message box and the stage that kills one named creature, all of them approved blocks.

**Of the mods:** Curse of Cipactli's bog blight (already on the marsh's list of creatures) and its carved Xanmeer post, which two
faction lines already use as the grave-stake; a small lizard of the load order under the name Ancestor Lizard
(Black Marsh's horned lizard, bound in the ecology); King of the Murkmire's carved stone for the tablet and its dead
Hist piece for the stump; a circlet and a necklace of Skyrim's and an Argonian sword of the load order, each under
our name with the fixed enchantment of its template; Skyrim's Repel Lesser Undead. The quest writer takes each
template's key and shown name from the base index, as the quest skill requires, and invents none.

### What each quest needs of its places

| Place | The thing | Quest | What happens there | How the player knows it |
|---|---|---|---|---|
| Helstrom | five carved grave-stakes fixed in the ground, one beside each door: the Boatmen's Lodge, the Balm House, the Levy's Post, Hixee-Ra's house, Kuxeesh's house | 1. The Stakes by the Doors | The player reads each where it stands. | each stake shows its owner's name when looked at ("Sleeps-Last's Grave-Stake"); its owner speaks of it |
| Helstrom | the Ancestor Lizard on the throne of the Xanmeer's hall, keeping to the seat, with an offering bowl on the raised floor | 1. The Stakes by the Doors | Two stakes point to it. | it is seen on the seat; the game names it "Ancestor Lizard"; the elders and the guard speak of it |
| Helstrom | the counter of the Offering House, where Meeja-Tsoi stands by day | 1. The Stakes by the Doors | She tells of the Nisswo and sells the offering. | the door shows "The Offering House"; she speaks first of offerings |
| Helstrom | the Warm Room of the Xanmeer (the built east room), its door with an Adept lock and a key that Meeja-Tsoi carries; reed bundles; the king's grave-stake leaning among them, owned by nobody | 1. The Stakes by the Doors | The player gets in and takes the stake. | the door shows "Warm Room"; Meeja-Tsoi speaks of the room behind the seat |
| Helstrom | the Name Room of the Xanmeer (the built south room) with necklaces of teeth on pegs | 2. Between Him and His Chair | Ooxa-Leet's offer is seen before it is made. | the door shows "Name Room" |
| Helstrom | the stone door of the Xanmeer's hall opening on two more rooms cut from the same ruin: the Gate and the Root Chamber, with a causeway over deep water, a place at its near end from which the deep water is used, a landing at its far end, a dead Hist stump to use on the landing, a carved tablet to read, the bog blight on the landing and steps out of the water | 2. Between Him and His Chair | The player sinks the stake from the near end, or reaches the stump and plants it. | the door shows "Stone Door", the rooms "The Gate" and "The Root Chamber"; the stump shows "The Old Stump" and the water's edge "The Deep Water"; both elders describe the chamber |
| Helstrom | Gahzeel's night post a step from the door of the Stew Pot | 3. The Night Watch's Round | He speaks first and calls the player out. | he speaks first |
| Helstrom | a sick pilgrim seated on a mat in the Tree-Minders' Hall; a bowl at the edge of the sap pool at the city tree; a pot of "grove sap" and a shelf of filled cups in the Pilgrims' Rest; a mat there that can be made the player's | 4. Grove Sap | The player gets a cup, finds the bowl and eases the pilgrim. | the pilgrim is named "Sick Pilgrim"; the cups show "Cup of Grove Sap" and the bowl "Pilgrim's Bowl"; Taleeka-Ma sends the player |

### What it changes, priced

Costs: *none* (already true as built); *a record row* (one row of a source file, generated tables following); *a
rewrite of N lines* (talk or scene lines already written); *an hour of place work* (the place's agent in the
studio); *a room to build*.

| Change | Built already? | Cost | Applied in this commit set? |
|---|---|---|---|
| The city's idea, its conflict, its secret, its faith and its history in the place record say the new story | the record is written; nothing built depends on the old words | 5 record rows | yes |
| The design table's rows for the Xanmeer, the hut kept for Sithis, the Singing House and the Offering House, and its paragraph on what Helstrom is | plan only | plan text | yes |
| The lore page on stone and Xanmeers says how the hall is shared | lore page | one sentence | yes |
| The hut kept for Sithis is described as the lore has such places: open, known to everyone, the Nisswo's lodging. People give directions to it | the hut is built and dressed; its dressing fits both readings | none to the build; plan text | yes |
| The elders' sitting, the guard at the stone door, the benches between the door and the throne | built exactly so | none | not needed |
| The arrival scenes at the landing and the South Gate | built; they remain true | none | not needed |
| Talk already written for the twelve people of section 3 gains the lines of this story | their talk is built and stays true; the new lines are quest lines | written with each quest by its quest writer, about 60 lines in all | no: quest lines are written from a passed plot, and the owner has not passed this one yet |
| Tzalun trains One-Handed and Hixee-Ra trains Speech, as the city's design table already plans (Taleeka-Ma teaches healing in the people source already); Nine-Teeth trains Block; Xilsa-Jee's night post at the pool; fixed levels for Gahzeel, Hulun-Kesh and Nine-Teeth (6, 9 and 13) | not in the people source | 7 record rows | no: they are quest rewards, and they follow the owner's pass with the quests |
| The Ancestor Lizard and its bowl; pegs and necklaces in the Name Room; reed bundles in the Warm Room; names on the rooms and the stone door; the stone door's key on Raxeela-Hut; the throne made a thing that cannot be sat on | not built | an hour of place work | no: it is studio work, and this lane was told to keep out of the studio while the build machine is short of memory |
| Five grave-stakes beside doors | not built | an hour of place work | no, for the same reason |
| The Gate and the Root Chamber | not built | two rooms to build, by widening the cut of the ruin that the hall came from. They are sized from the source ruin's refs by reading, to be confirmed in the studio by the place's agent before the cut is made | no, for the same reason |
| The four quests | not written. Four older one-line premises for Helstrom in the story database (the grave-poles with living names, the sour spring, the painted sermon, the shelved family name) are answered by quests 1 and 2 and would be withdrawn | four quest records | no: outlines and records follow the owner's pass |
| Twenty-one more one-line premises for Helstrom in the story database, most of them about registers, licences, ledgers and sessions of the assembly | not written | none now | no: they are not part of this story. They read as the bureaucratic Helstrom that the owner has turned down, and each should be judged against this page before any of them is written |

**What it makes untrue elsewhere:** nothing in the main quest or in any faction's line. The grave-singers' order of
the Sisei-Xul line has its hall in the Tree-Minders' Hall and is not told about the king: the elders keep the
Xanmeer, and the order has never been let through the stone door.

## 10. Read on paper
Fresh readers played the story on paper, one quest's sheet at a time, each as a player with values of their own
(a lover of the lore; one who plays for reward; one who distrusts every institution; one who protects ordinary
people). A fourth reader, with the quest form, the blocks and the people source open, read the page for whether it
can be built.

**Round 1.** All three players connected the living man's stake, the sour spring, the guarded door and the lizard
on the throne before anyone explained them. All three could retell the king's story after reading his stake, named
that reading as the best moment and wanted more of the city. Both elders were found fair; Ooxa-Leet surprised two
readers by not being a villain. Two planted the stake and one sank it. The faults:

- The Round's choice was lopsided. All three kept the night custom, and two said that a blade was a poor trade for
  training. The day watch's reason to end a custom did not convince them. *Changed:* Tzalun now has the old pilgrim who did
  not know that she could refuse, and warns every arrival; each side now raises a skill, and the costs are said by
  the people who bear them.
- In Grove Sap two readers took the man at the pool for a second culprit. *Changed:* Cheeval-Xu saw the sick man
  himself.
- A new player did not know what a pulled stake does. *Changed:* Ekaneesh answers three topics at the Singing House.
- The reward player called the sinking plainly the better deal and the planting needed the hardest fight.
  *Changed:* the sinking is the easier job by design; the planting can be reached by Sneak or by running, and the
  stake lays the blight; the two sides' rewards were made different in kind.
- The buildability reader's 28 findings were answered in one pass. The chief ones: no ending needed a kill that a
  weak character cannot make; the Xanmeer is owned by nobody, so nothing in it is a crime; rewards are given by
  stages and not left in a chest that any thief could open on the first day; what each person's death changes is
  said with each quest; the needs table gained Gahzeel's post, the offering counter, the Deep Water's place and
  the pilgrim's mat; trainers and fixed levels are priced as record rows.

**Round 2,** with three fresh players on the changed sheets. The Round split them two to one, each by their own
values, and each made the other side's case honestly. All three spared Kuxeesh's cup, where round 1 had split the
other way two to one; one asked what the sap was worth. *Changed:* Taleeka-Ma says what a jar does before the
choice. All three followed the riddle or took its plain way, retold the king's story and predicted what each elder
would ask. All three planted the stake, and the reward player called planting the better deal for a player who
sneaks. *Changed:* the sinking pays 300 gold again and the crown is said to be a spell-caster's. No reader was
lost, and no new fault of understanding appeared.

**Round 3,** one fresh player on all four sheets, a plain fighter who judges by reward and effort alone, to test that
last change. He sank the stake, as the easier job with a fighter's pay, and said that planting suits a spell-caster,
a sneak or a player who wants the truth told. With rounds 1 and 2 the central choice has now been taken both ways,
each time for the reader's own reasons. He asked again what a jar of sap does, which his sheet did not yet say. No
new fault appeared.

**After the rounds,** on the lead's read: sparing the cup had no cost that a player felt, and most readers took it.
*Changed:* the pool-only ending now costs Taleeka-Ma's training and puts Xilsa-Jee on a night watch at the pool. Each
lesser tension was tied to the boast by one fact. 

**Round 4,** two fresh players (a healer who sides with the kind; a thief and trader who likes rogues) on the
changed Grove Sap. Both told Taleeka-Ma everything, each for a reason of their own, and each made Kuxeesh's case
honestly; with round 2's three sparings the choice has now been taken both ways. Both said that telling paid a
little better. *Changed:* telling now also shuts the Pilgrims' Rest, the city's cheapest bed and stew, to the
player. No reader was lost. The reading stops here.

Findings that were weighed and left: the Round and Grove Sap read as separate from the king's story (they are the
city's lesser tensions and are meant to be; quest 1's stake at the Levy's Post and quest 4's household tie them
lightly); the impatient reader found the five stakes a lot to read (the plain way through Meeja-Tsoi skips them);
a lore reader found a walled Hist and a walking crowned king close to other Elder Scrolls stories (both are the
lore's own: `topics/material-culture.md:40`, `topics/sithis-nisswo-shadowscales.md:123-129`; he is one frightened
old man and no warlord).

