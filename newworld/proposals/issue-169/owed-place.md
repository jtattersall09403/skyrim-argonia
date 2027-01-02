# Main quest 5: what the next game session owes for Xal-Bok, Lake Ulaish and Truowa

Nothing here is built. The steps are in order. Everything is for issue 169 (ask i169-3 is the site and Basket Willow).
The lake monsters are measured against the lake bed's rule, not against the built ground, so step 3 begins with a measurement.

## 1. The world's names follow the record

| What | Source |
|---|---|
| The place `outpost-9-m85` is now Xal-Bok, a sunken ruin. Its name and its type of map marker change. Run the `markers` step of skill `world-markers`, and commit the plugin and its form ids. | `newworld/story/data/db/place.jsonl`, `tools/newworld/world/mapdata.py` |
| Its named cell changes from `ANWBasketWillow` to `ANWXalBok`. The travel menu already names the new one, so the cell and the menu must go onto the play machine in the same update. Run `python3 -m tools.newworld.travel_menu check --plugin <plugin>` against the fresh `teleports.json`. | `newworld/sources/travel/menu.json` |
| The island stays. No order to remove it is left in any record. Lay nothing on it that removes or lowers it. | `newworld/sources/research/places/heartland.json` (`outpost-9-m85`, `made.brief`) |

## 2. Xal-Bok on its island

1. Read the built heights of the island. The record says 82 by 94 metres from the map, and the ground doesn't move. If a door or the landing can't be seated on it, the owner has to order the ground edit first (`newworld/sources/ground_ordered.jsonl`).
2. Build the outside from the kit `xanmeer-stone`: a stepped foot at most 46 metres square, the waist, and the stone bowl leaning outward on top. The great door, the eye over it and the landing face Truowa (bearing 136 from the island). Source: the record's `made`.
3. Make the landing for Nedhiel's boat on that side, with a dry walk from it to the door. Source: the record's `quest_needs`, asked by mn05.
4. Take the wild plants and creatures off the ground that the pyramid covers (skills `world-plants`, `world-creatures`).
5. Build the inside from `drowned-xanmeer` to the dungeon lane's design (`newworld/sources/dungeons/outpost-9-m85.json`). The mn05 needs are the five tablets, each of them a door that opens when it's read, the four smaller things to read, the jar, the three dead Unbound and the letter.
6. Try the twelve things below, in order, on test pieces. Then make the fifteen that follow. The design has every one of them under "Can we build it?", with a plainer version of each. The lining has two others, and one of the three has to work.

**The trials, in this order:**

| | What is tried | What it settles | If it fails |
|---|---|---|---|
| 1 | **The smooth lining:** a wall marked as moving scenery, with somebody climbing at it with our climbing mod, dry and swimming | Nobody gets round the serpent, the raft, the stage in the hatching hall, the slime or the yard | Make it a thing that can be pressed, which the mod also refuses, or add the rule to our own copy of the mod. The house isn't begun until one of the three works |
| 2 | **The lever block:** a lever, and a space that's stood in, each working a gate through our own builder, and how fast the gate falls | Both levers, the keepers' chain, puzzle 2, the bars inside the far doors, and the gates of the slime's room and the yard. Every dungeon needs it | It's made before anything else |
| 3 | **Water switched on beside the player** behind a shutter, with the serpent and the raft, and a save and a load half way. Does swimming follow the sheet? What becomes of a body and a dropped thing on a piece that's switched off? Do a companion and an enemy walk into him once he's there, with the box that cuts the walking mesh taken away? Then the ring at the foot of the nine's ladder: he's switched on at the brim before the player lands on him through the ring's door | The three heights, in the well and the halls that it fills | Slide the one sheet behind the same shutter, as Nchardak does. Script A moves what lies in him to the gallery's edge. A companion waits on the gallery, and an enemy that can't get at the player for ten seconds goes back to its post whole |
| 4 | **The wamasu leaves the fight** at 660 health, walks to its hole and comes out again when the clay breaks. It comes out whole if the clay isn't broken within a minute, or if the player has left the yard | The second stage | It waits in the hole from the start, and the clay brings it out with 495 health for each of two stages |
| 5 | **The wamasu's turning blows:** does it choose them when somebody's at its side, and is its shock doubled in the wet? | How hard the fight is | The two strikes with shock, and a wet floor that costs a little health each second |
| 6 | **The leeches** follow somebody out of the water onto steps and go back in after them, **the slaughterfish** keep out of the gap in the serpent's side, and **the snake** stays on top of its root | Puzzle 1's pool, the flooded room, the well and the way over the roots | The leeches start on the steps, out of the water. The fish follow, and there's air to fight in on the shelf. The snake lies in the lane below |
| 7 | **A far door:** the slab, up and down, and the bar inside that's walked or swum into | Nobody gets across without the serpent, and nobody is shut in | The bar is pressed by hand, standing on the sill |
| 8 | **Recall** to a Mark that's now inside the serpent's wood, within a metre of his teeth | Nobody ends up inside a wall | That metre of him is made hollow as well |
| 9 | **Step Through Shadows, telekinesis and arrows** at a grille that's one solid sheet, and **Levitate** under the yard's roof, 5 metres up, with the wamasu below | That nothing goes through the bars, and that its jaws reach somebody who floats | Nothing rests on the first. For the second, the roof comes down to 4.5 metres |
| 10 | **A fall of 25 metres** into 3 metres of water | The jump from the ledge at low | The shelf round him goes deeper |
| 11 | **Argonian bones with a bow** | The four archers | They throw a spell that we hold, from the same places |
| 12 | **Full heavy armour in the water:** sinking, walking, climbing out by the steps and the stair, and swimming again with the breastplate off | The swims | They swim like everybody else, and no room changes |

**A small arrival box.** The journal writes down the sign on the dead woman's hand as the player comes up beside her (main quest 5, stage 45). Our arrival box is 1,200 units wide (`docs/design/blocks.md`, "An arrival"), about 17 metres, which would go off in the pool. The block needs a size that can be set, here the landing alone: about 2 metres each way.

**Names.** Every key and locked door is named for its sign, as in "Key with a Knife on It".

**The front door has two states.** Until main quest 5's stage 20 one whole slab fills the doorway. It's a solid thing and not a door, so nothing can open it. Then it's gone and the same slab stands forced in front of the house's own door, with iron bars lying by it (`thing.mn05.front-slab` and `thing.mn05.forced-door` in the quest's record). Nothing else in the house opens to the outside.

**What has to be made, fifteen things:** eleven models (the serpent with his crest, the lining, the raft with the bronze post that it lifts, the bowl, the far door with its slab, arm and bar, the nest, the picture floor, the clay whole and broken, the slab that's all five tablets, the nine warriors standing and lying down, the maul's head), three scripts (A the water and what goes with it, B the clay that breaks, C the wamasu's stages) and the lever block. The lining and the lever block are for every dungeon.

**To be read or measured before the room that needs it is built:**

| What | For |
|---|---|
| On the model: that the archer can't see somebody who stands at the foot of the stage's front, and that nobody in the hatching hall is in line with the bowl's gate | The hatching hall |
| On the model: what can be seen of the gallery's floor through his eyes. Widen the eyes if the whole picture doesn't show | Puzzle 5 |
| On the model: that a straight line from the raft room's top step to the priest's ledge ends at the rock or at him (Whirlwind Sprint) | Puzzle 4 |
| What the slime's and the wamasu's blows look like, by watching each one | The "looks like" columns in the design, which the page's advice rests on |

**Who works what.** The lever block runs the bowl: a space over the whole of it lifts the slab to the knee, and a space a metre across at the rim beside the spout starts ten seconds, then the swap to the full bowl with the slab left up. Leaving that space stops the ten seconds and they begin again from nothing. Until then a fixed step behind the slab fills the gap. It also runs the bars inside the far doors. Script A runs the far doors, the bronze bars at the bottom of the well (hanging open at low, level and shut at high and at the brim, with a flap that's worked like the bar inside a far door), the raft and its rope, and the dry store's slab. The rope is part of the raft's model in two states, taut and slack. The knot can be pressed from the start, and with the water up it's pulled too tight. Script A also shuts the door at the foot of the well whenever the serpent isn't at low, and puts whoever followed the player into him back at their own post.

**What's held already:** the necklace for breathing water in the dry store is Skyrim's `EnchNecklaceWaterbreathing` (`0FC067`) under our name. The one under the picture's stone is `EnchNecklaceResistShock`: read each strength's figure in the records and take the one nearest to a third. Two sets of abilities on the mod's creatures haven't been read (the voriplasm's "Flame Atronach abilities" and the wamasu's "Frost Atronach abilities"), and they come off our copies.

**The walking check** comes from `plan.json` beside the design (`python3 -m tools.newworld.dungeon_plan check <it>`). Lay the rooms to its boxes and heights, because every jump, swim and climb was judged on them.
7. Put it on the far landscape and the world map (`lod.sh catch-up`).

## 3. The monsters in the lake

Plan: `newworld/proposals/issue-169/lake-monsters.json`. Written and proved by `lake_monsters.py` beside it (`--check`). It has 42 spots and 50 creatures, all at D4:

| Where | What |
|---|---|
| A ring 92 metres from the island's centre | 16 crocodiles, half of them bulls |
| Three rows across the line from Truowa, 175, 255 and 345 metres out | 15 crocodiles |
| Deep water, 300 metres towards Truowa and two more spots west and east | 3 swamp leviathans |
| The gaps to the four nearest islets (the nearest is 146 metres) | 4 bull crocodiles |
| Near the line and the gaps | 8 slaughterfish, 4 giant leeches |

The widest gap that any swimmer can find, from any land, passes 18.7 metres from a crocodile or a leviathan. No wamasu is used: the one we hold that can swim can't attack in water (`docs/research/skyrim/minor-place-promises.md`, 1b).

1. First read which creatures already stand in those cells, and the built depth at every spot.
2. Measure how far off the crocodile and the leviathan notice a swimmer. The spacing is made for 20 metres. If it's less, add rows until `--check` passes at the measured figure (`NEAR`).
3. Measure that the two kinds don't fight each other.
4. Add one operation to the creature patches that places a creature at a given spot. None of today's operations does. It wasn't written now because changing that code makes every cell lay again. Source to write the rows into: `newworld/sources/ecology_patches.jsonl`.
5. Lay them with `tools/newworld/edit.sh creatures --why ... --cells ...`, those cells alone.
6. Check that nothing hostile stands within 30 metres of the island's shore or 40 metres of Truowa's water. Nedhiel's crossing is a fade, so the boat itself needs nothing cleared.

The swamp leviathan is now in the lake's roster (`newworld/sources/ecology/regions/lake-ulaish.json`). That alone places none.

## 4. Truowa, which isn't built

The quest can't be played until this much of it stands. Source for every row: `newworld/sources/research/places/heartland.json`, record `truowa` (`quest_needs` asked by mn05, and `gives`).

- The quay stair, from the front landing to the street.
- The Half-Stair half way up it: one drinking room open to the stair with no door, a counter, and a rented room behind. Hums-at-Dusk (Argonian man) sells ale, willow beer and brandy there every evening. The quest asks for three drinks, so he must carry at least three.
- Nedhiel's net-loft over the first fishers' berth, and her boat in that berth. The quest lane owns her as a person.
- A walk from her seat to her boat with no door, jump or swim. Prove it with `python -m tools.places reach truowa --from <her seat> --to <the berth>`.
- Sounds-the-Lake (Argonian man), raft-master. He needs the service `boat-stop` with Helstrom among its destinations.
- People who can be asked about the island and Nedhiel: those two, the quay merchant, the smith, the herb seller, the watch captain and the tree-minder.

**Helstrom needs no change.** Poles-Upriver already has Truowa among her destinations (`newworld/places/helstrom/people.jsonl`) and already says "Truowa thirty" in her talk. Her ride isn't offered in the game because nobody in Truowa can send the player back (`return_operator` in `tools/places/build.py`). Once Sounds-the-Lake is placed, build her again and check that the ride is offered both ways.

## 5. Basket Willow's things

- The Green Shield now grows at Spear Willows, still on its stem at the look-out (`newworld/sources/research/places/northwest.json`, `outpost-m21-m74`). It's owed when Spear Willows is built.
- The aunt's eel pie and willow beer are sold at the Half-Stair.
- The room to let, the fishing and the cooking fire are not replaced. Truowa, Heartwood and Marzai have them.

## 6. Pages

The Atlas and the story explorer both need republishing by the lead (`python3 tooling/pages.py owed`).

## Before the first change on the build machine

Run `python3 -m tools.places.promises_all` there, and rebuild the Atlas whole. This work was done on a cloud machine without the game's files. The promises check can't run on one, because it makes each room again from the game's own collision. The Atlas's drawn map of Helstrom is the old one with the old quest's marks taken off.
