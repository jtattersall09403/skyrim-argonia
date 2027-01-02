# What could be a dungeon's main idea, if it has to be done somewhere already

## The short answer

**Since then (2 January 2027):** the owner has relaxed the rule a little for major dungeons. Theirs may be two or three parts from these lists, joined in a new way ([the guide](../../../docs/design/dungeon-design.md), section 14).

The rule leaves us 11 things that could carry a whole dungeon. Only 2 of them are big enough for a major one: water at set heights, and a building that turns or rearranges itself. Another 13 things are done somewhere but only carry a room.

We expect about 28 dungeons that need one (8 major and 20 small puzzle). Plain places, stealth dungeons and most Dark Souls levels don't.

"We have" below means a mod in our list. Several of these are held for their models only (Sirenroot, Project AHO), so they show the thing can be done, but we'd have to set it up ourselves. Our catalogue records very little of this as seen working in our own game (mechanics.md, "How each mechanic is marked"). The strength column is a judgement. The evidence column says where the thing was found.

File names used: **moving** = docs/research/skyrim/moving-things.md; **measured** = docs/research/dungeon-design/v2/skyrim-measured.md; **puzzles** = docs/research/dungeon-design/puzzle-mechanics.md; **guides** = docs/research/dungeon-design/skyrim-guides.md; **walks** = docs/research/dungeon-design/v2/skyrim-morrowind.md.

## 1. Things that could carry a whole dungeon

| Thing | Where it's done | Could carry | Evidence |
|---|---|---|---|
| Water raised and drained to set heights, including rooms that flood and lakes that drain | Nchardak; Irkngthand; Hrothmund's Barrow; Sirenroot; Wyrmstooth | A major dungeon | moving:160-175; measured:482, 1129-1130, 1140-1141 |
| A building that turns, bends or unfolds, so the ways change | Fahlbtharz's turning tower; the bending halls and bridges of Apocrypha | A major dungeon. You stand on firm floor while it moves | measured:447; moving:90, 93, 203-210 |
| The same halls now and on the night it all went wrong | Nightcaller Temple | A small puzzle dungeon. Nightcaller replays the past once, it doesn't let you hop back and forth | walks:205, 342 |
| Too few power stones for the sockets, so you choose what runs | Nchardak's cubes; Sirenroot's gems | A small puzzle dungeon | guides:271; measured:481, 1133 |
| A carried stone that opens barriers while you hold it | King of the Murkmire | A small puzzle dungeon | measured:1123 |
| A beam of light sent from stand to stand | Kilkreath Temple | A small puzzle dungeon | measured:483; mechanics.md:264 |
| Doors opened by striking notes in the right order | Arkngthamz; Fahlbtharz | A small puzzle dungeon | measured:480; guides:277 |
| Doors that open to the right kind of spell | Labyrinthian (Shalidor's maze) | A small puzzle dungeon | puzzles:22-23 |
| One hall rebuilt by the pattern you set | Kagrumez | A small puzzle dungeon | guides:274 |
| Darkness that hurts, so you stay in the light | Apocrypha | A small puzzle dungeon, or a Dark Souls level's one rule | puzzles:33 |
| Climbing any wall, and set climbs | FreeClimb; Sirenroot's marked climbs | A Dark Souls level or a small dungeon | puzzles:73-75; measured:1127 |

## 2. Done somewhere, but only enough for a room

| Thing | Where | Evidence |
|---|---|---|
| Stone blocks that slide into steps | Sirenroot | measured:1135 |
| Blades on a beat, stopped by a lever | many Skyrim ruins | measured:404 |
| Heavy things let fall | many | measured:384, 492 |
| A floor that gives way | Kagrenzel, and others | walks, section 5 rule 7 (Kagrenzel); measured:54 |
| Gas that any flame sets off | 5 dungeons | measured:382 |
| Oil pools and hanging lamps | 35 dungeons | measured:389, 394 |
| Bone alarms that make a noise | 35 interiors | measured:1583-1590 |
| Electrified water | Kagrumez | guides:273 |
| A floor that shows itself plate by plate | Vahlok's Tomb | measured:479; moving:66 |
| Vines that lash, and roots that let go when hit | King of the Murkmire | measured:1032-1050, 1124 |
| Plates and weight stands | everywhere | measured:416 |
| Doors that send you somewhere else | Project AHO | measured:1146 |
| Walking along the bottom in heavy armour | Sink Or Swim | engine-extensions.md:29 |

## 3. The 53 mechanics in our catalogue

Numbers are those in docs/research/dungeon-design/v2/mechanics.md.

| | How many | Which |
|---|---|---|
| The thing itself is done somewhere | 17 | 1 water levels, 7 walking the bottom, 18 plants that strike, 21 roots that let go, 22 plates, 23 sliding stones, 24 heavy things let go, 27 light beam, 30 tune to a door, 32 beat, 33 marsh gas, 37 ground that gives, 41 carried stone, 42 live water, 43 turning rooms, 47 hung things, 53 seeing the past |
| Only made from known parts | 35 | all the others except 4 |
| Needs our own plugin, or nobody knows how | 1 | 4 a current that carries a swimmer |

Of the 17, only 1 and 43 are big enough for a major dungeon.

One correction: mechanic 8, burning a way through, says burnable webs are reported in Skyrim. Our measurement says webs break and don't burn (measured:449), so it counts as made from known parts.

### Good main ideas the rule now shuts out

- **The most Argonian ones:** growing or killing a root (16, 17), sap that sets and melts (19), feeding the root (20), laying the dead down with stakes (52).
- **Water and weight:** water shared between rooms (2), a water wheel and channels (3), floats (5), trapped air (6), bowls of water as weights (13), two loads on a rope (46).
- **Fire:** carrying a flame (9), oil led where you want it (10), fire that follows the draught (12).
- **Light, noise and beasts:** lamps that hold something off (26), the hour outside (28), noise that calls (31), a beast that does the heavy work (48), bait (49), a slime that eats a way through (50).
- **Others:** pressure and pipes (14), hot stone (38), ice (39), being taken for somebody (54).

Our own designed dungeons are affected. Xal-Bok's old idea (stone that shows its colours only when wet) is shut out, and its new one (water at set heights, as at Nchardak) passes. The sun stone that kills whatever stands in its light is shut out.

## 4. How many dungeons need one

| Kind | Expected | Needs one? | Why |
|---|---|---|---|
| Major | 8 (the guide says fewer than ten) | Yes | "One idea about the building, which is also its main puzzle" (guide section 6) |
| Small puzzle | 20 | Yes | Built on one mechanic (section 4) |
| Dark Souls level | 10 | Often only a rule | "A few good levels have none" (section 5) |
| Stealth | 8 | No | No machinery at all (section 7) |
| Plain place | 34 | No | A story, a fight or a view will do (section 13) |

The figures of 8, 20, 10, 8 and 34 (about 80 in all) are the ones put to you with the guide (newworld/proposals/issue-166/guide.json:70). The guide itself says fifty to a hundred. The map has 94 places marked as dungeon, cave or underwater (newworld/story/data/db/place.jsonl).

## 5. When we'd run out

The cards already say no mechanic is the main one twice, unless the second is a different size and does something new with it.

| How we count | Ideas | Runs out at |
|---|---|---|
| Every major and small puzzle dungeon different | 11 for 28 dungeons | the 12th. For majors, the 3rd |
| As the cards allow: the two major ideas used again, each in a small dungeon | 13 | the 14th |
| Two done things that change each other, a pair never twice | up to 55 pairs on paper, fewer that make sense | not within 28 |
| The same done thing again with a different twist | 11, used two or three times each | not within 28, but the 8 majors would share 2 ideas, four each |

Pairs only help if the rule counts one of the pair as the main idea and the other as what it's joined to. The guide already allows that ("what it's joined to"). It does nothing for majors, because only water and the turning building are big enough to lead.

Water is already Xal-Bok's, and the two times of one place is already the other designed major's. That leaves the turning building as the only unused idea on the list for the next major.

## 6. Recommendation

Keep the rule for what the player's machine does in the engine, and drop it for what that thing looks like and means. So a main idea passes if its one movement or switch is done in a named place, even dressed as something else: water that rises may be sap, stairs that unfold may be a root that grows, a piece slid between set places may be a bowl of water that sinks. Anything that asks creatures to behave in a new way, or relies on real weight or flow, stays out, and the new dressing is tried in one room before the dungeon is designed round it. (This would let in about a dozen more: 2, 3, 5, 13, 14, 16, 17, 19, 20, 25 for props and falling roofs, 45 for gates tied to each other, and 46.)
