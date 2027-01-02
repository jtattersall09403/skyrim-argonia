# The measures of Helstrom

Everything a builder needs to rebuild the city with no game file to hand. There is no model, picture or outline of anybody's in any file here: they are positions, sizes, turns and words.

**Units.** Metres. The zero is the middle of the city tree's trunk at its foot. x is east, y is north, z is up. A turn is in degrees clockwise from north. `plan.json` gives the two sums that turn metres into the game's own units. A room has its own zero and its own axes, and does not line up with the city.

| File | What it holds |
|---|---|
| `plan.json` | the nine districts, the five ways in, the four squares, and the 76 streets and walks, each as a line with its width and how much of it lies in each district |
| `buildings.json` | the 52 buildings: the oblong each fills now and its height, every outside door (place, the way it faces, leaf size, lock, where you stand when you come out), who sleeps and works there, and `room_to_grow`, the free metres behind and beside it as you see it from the street facing its door, up to 12, before it meets a street, another house or water |
| `floors.json` | the outline of each floor of each room, level by level, and whether anybody uses it |
| `rooms.json` | the 54 rooms: floor size, the height of each floor, and every bed, seat, bench, work place, chest and door with its place, turn and size. `used_by` says that a person's day, a quest, a scene or a promise needs it. `marks` are the places where people stand or quests put something; `lights` are the lamps |
| `outdoors.json` | the 482 things that stand in the streets, and 91 marks |
| `ground.json` | the height of the ground every 5 m, and where there is water; the 131 trees and the rocks that stand there now |
| `design.json` | what the design adds: ground underfoot, landmarks, the city tree's eight roots and where they cross a street, fallen and standing trunks, the trunks that houses are made in, the upper ways, and the spots to find by their letters |

**What may not move**: every outside door, every spot in `rooms.json`, every mark, the line and level of every street, the ground. An `id` stands for the same thing before and after.

**Five things to know.** `top_of_shell` is the top of the room's present outer skin, which is higher than its ceiling. The Market Cave and the Tree-Minders' Hall have no body of their own, only the rock of a cave mouth. Several small houses have rooms wider than their outsides; the new outside grows into `room_to_grow` until the two agree better. A spot marked `off_the_floor` has no floor outline within 1.5 m. In the Boatmen's Lodge most of those are stores outside the hull and out of reach, and they stay as they are; a bed and a work place among them are used, and they stay at their own place and height. In Nesh-Deeka's House and the safe house the outlines are the ground outside the walls, so the heights and places of the spots show where their floor is. What is for sale, what is taught and who keeps which hours is in our own records and no builder needs it.

`measure.py` beside this folder makes all of it from the built city, `design.json` apart, which is written by hand.
