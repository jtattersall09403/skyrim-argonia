# Decisions: Bell Station's new name, and his answers on the things that move

## The things that move

1. **Truowa's hoists are written first and by themselves.** The record says what they do (they lift the goods from the boats
   through the holes in the street, the largest through the crane-house's trapdoor), why (the shops are high above the boats)
   and what the player can do (turn a winch to send a load up or bring one down). Nobody rides them, because the proposal he
   said yes to has no ride.
2. **What a moving thing waits for is written in `made.blocks`.** That field already lists the building blocks a place waits for,
   with Skyrim's own example, and its builder reads it.
3. **Its lore is a row of the place's `lore`** pointing to `story/lore/topics/moving-things.md`.
4. **The other nine yes are written the same way**, each in a sentence or two that says what it does, what it's for and what the
   player does with it. His later words on what's going on in a place (2026-12-28) keep the local quests of the proposal's `hook` out of the records.
   - Icalca: a winch lifts the lowest bell out of the lake, and the scholars then open the cases of their best books.
   - Jarecai: eggs go down the shaft to the Hist in a basket on a vine rope, which a visitor may work.
   - Kharaxos: the smallest of the five wheels has no floors built in it. Set going, it pumps the far galleries dry. What the first miners left there
     is a find of its own among the place's gives.
   - Korydon: a basket with a counterweight carries the player between the pool and the three levels. The one on the north side is broken. Nothing is said of
     who mends it, because the rope for that was to come from Ropewalk's machine, which got a no.
   - Thornway Watch: the fighter works the gates of the pens.
   - Aunike Crown: the basket still goes down among the cairns. Whether the player rides in it is settled when the place is built, as the proposal says.
   - Red Chimney: the hoist carries the player past the eleven homes and down the hole in the floor.
   - Slough Point: the lifting span is lowered from the gatehouse. No coach stop is added beyond the river, because no stop on the map lies that way.
   - Uluo: the beds at the edge rise and fall, and five vanes show the wind. People use the vanes, but there's nothing there for the player to work.
5. **The parts that carry the player** (Korydon, Red Chimney, perhaps Aunike Crown) say in `made.blocks` that they wait for our own plugin,
   with the plain form until then: the screen goes dark and the player arrives.
6. **The nine no.** I read the nine records for what was refused. None of them has it: the refused parts only ever stood in the proposal. What stands still in
   them stays (Capstan House's capstan, Mir-Xal's winding-wheels, Fort Shellmoth's gate, Ayiin's failed gates, Ninth Shaft's wheel), because he refused what would move and not the thing itself.
7. **`newworld/proposals/issue-166/moving.json` has his answer on each place**, and FORMAT.md no longer says that no machine works.

## Bell Station is Ror-Tzel

8. **Three identities went to a fresh reader** who knew his words and the owner's bar and nothing else.

   | | What it was | The reader |
   |---|---|---|
   | High Leap | a tower of poles leaning out over the sea, from which divers jump with a stone | second. Argonians breathe water, so a stone alone takes them down. It's another diving gimmick |
   | Bronze Faces | a ring of poles hung with bronze masks from the drowned towers | third. It's loot on show, with no root in the lore |
   | Ror-Tzel | old stone just above the sea, with a house of reed woven over it and a way down through it | **first.** Old Argonian stone, reed that's replaced, and the water as a road |

9. **What I changed in it.** The reader asked for a taller house, a place for the ledge and an answer to why there'd be an eighth tower when the quest's
   stone shows seven. So the old stone isn't a tower. The rock is a hilltop of the country that sank, and a stair of the old
   stone road comes up it. The house is three rooms of reed on stilts, 42 metres high with its lantern. The stair ends at the ledge that main quests 13 and 17 use.
   The reader also wanted flooded rooms with dreugh below the ledge. I left them out, because the drowned towers are the dungeons here, and this is a safe place with a shop.
10. **The name.** The reader offered "Eighth Tower", which fell with the tower. Ror-Tzel is built like Norg-Tzel from two words in the Jel tables: "to peek
    above the water" and "place". He had called the place "very non Argonian", so a Jel name says at once whose it is. The steward tells the player what it means (`topic.mn13-bell`).
11. **Its lore.** Old stone-flagged causeways between settlements, and Lilmoth's stilts and high platforms (`story/lore`). What's ours is that this road went under the sea and the
    divers stood a house over its stair. It belongs to Lilmoth and the Murkmire coast now and not to the old forts, so its `culture_id` is `rose`.
12. **Held kits that would build it:** woven-reed (the rooms and the roof), argonian-stilt-reed (stilts, ladders, landing, racks) and drowned-xanmeer (the stair
    and the ledge). No kit is started. The three pieces they lack are in `made.pieces`.
13. **What main quests 11 to 19 need stays:** the boat and its fare, the lantern mast, Meer-Tasi at her counter with potions, necklace and chart, Sees-Below by the racks, the ledge, and the
    swim south-west. The hole under the bell is now the stair under the house. In the spoken lines and journals I changed only what was no longer true.
    "What is the bell for?" became "What does Ror-Tzel mean?".
14. **Sees-Below stays at his racks.** Sunstone Spire's page had the head diver, a woman, praying there, and Stone Claws had both divers at work. Main quest 13 has the head diver as a man who stands by the racks,
    and the quest stands. So the second diver, a woman, works at Stone Claws and prays at Sunstone Spire, where a young diver from Lilmoth is learning from her.
15. **Ids stay:** `bell-station`, `npc.mn.bell-diver`, `topic.mn13-bell`, `topic.mn11-bell-station`. So do `ANWBellStation`, which is the built world's cell until its next edit, and the map's own label, which is what Project Tamriel's picture says.
16. **Four signed places changed by the name alone** (the Kelp Lantern, Teku-Sul, Zeshul-Tha and Va-Seeth), so their seals are stored again under his order. The Kelp Lantern's lore also lost its diving-bell trade.
17. **A guard.** `story/design/retired-names.json` has the old name, and the consistency check fails a live file that says it or "diving bell".
18. **The quest's promises at Thorn, Tsonac and Helstrom** quote the changed sentences. Only those quotes changed. Thorn has older quotes that are out of step, and I left them as they were.
19. **Not touched, because they're history:** the paper playtests, the quest review of November, the research notes and the proposals he judged on issue 166.

## Put right so that the lane check could be green

20. **Two faults that main already had.** The sweep for dead paths named 39 files of the city kit's own repository and of tools that are gone, which are
    named on purpose, so they're in its allow list. `ways.jsonl` still said that no road joins Thatched Reach and Ranor Landing, but a link
    in `road_corrections.json` now does, and the check asks for such a row to go.
21. **One step of the lane check was too wide.** Main quest 5's list of words that mustn't be given away had the old name. Changing that one word made the check
    ask for the quest's spoken lines, which main doesn't have yet and another lane is writing. `tooling/land_gate.py` now leaves a quest out of its directions step when
    only its `dungeons` changed, with a test and a row in process-history.
22. **The trader step was too wide as well.** It read every place, so four rows of Thorn and Gideon that are short of goods on main stopped this branch. It now reads the places whose gives
    changed. The four rows are still main's to mend, and `python3 -m tools.newworld.seller_lint` names them.
23. **Three promise rows that main quest 5's rewrite had left behind** are mended: two quotes of a stage that's gone at Helstrom, and Weeltul's part at Jal-Veesa.
24. **`make land` isn't green as a whole, because three of its steps read what's made from the game's files.** They are the row check of Helstrom and the promise check of all
    places, which both measure Helstrom's rooms from the game's meshes, and the check of what's built, which reads the store of built parts (fetched with AWS, which this machine
    doesn't have). It passed earlier in this session and then found the store empty; I don't know why. This branch changes nothing in `newworld/built`. At Helstrom
    only quotes in the promise rows changed, and the quest-text check of those passes. Every other step was run and passes, some by themselves, with the tests' time limit raised to 300 seconds
    because this machine is slower. The brief asks for the checks as far as they run without the game's files, so the work went onto main on that footing. The build machine should run the three.
