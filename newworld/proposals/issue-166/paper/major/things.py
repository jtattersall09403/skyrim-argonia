# Read by build.py. thing(kind, name, x, y, height, note, letter on the map)
LEGEND.update({".": "floor", "s": "stair or slope", "#": "wall", ":": "open drop, or the shaft of a pan", "+": "door", "G": "gate or portcullis", "%": "wall the slaves cut through later", "x": "way out, one way",
               "=": "barred window", "L": "the lid under the dome", "S": "reading stand", "c": "stone reading screen, 1.4 metres high", "o": "stone block, desk, bier or press, taller than a person unless the script says", "t": "table, waist high",
               "e": "enemy in the open", "h": "enemy hidden", "^": "trap", "w": "lever, wheel or order stone", "k": "key or found item", "*": "prize", "b": "bed", "p": "person who may talk"})
for x in range(56, 64):
    for y in range(46, 54): cells[2, x, y] = [0, "2 floor", "L"]
rect("3 porch", 72, 46, 3, 1, 0); rect("4 ledge", 45, 53, 3, 1, 8)
def many(kind, name, pts, h, note="", mark=None):
    for k, (x, y) in enumerate(pts, 1): thing(kind, f"{name} {k}" if len(pts) > 1 else name, x, y, h, note, mark)
# 1
thing("trap", "the loose covers", 49, 75, 8 * (84 - 75) / 23, "a slide of books, set off by the smooth boards", "^")
thing("prize", "the wet satchel", 46, 71, 8 * (84 - 71) / 23, "four scrolls", "*")
thing("bed", "Tumma-Shah's bedroll", 39, 60, 8, "round the outside of the dome", "b")
thing("person", "Tumma-Shah", 41, 60, 8, "guide and cook to the party from Stormhold", "p")
# 2
thing("stand", "the dome stand", 60, 55, 0, "calls the books to the dome", "S")
many("cover", "reading screen", [(66, 54), (53, 54), (53, 45), (66, 45), (57, 42), (62, 42)], 0, "stone, 1.4 metres high, 2 metres wide", "c")
thing("stand", "the roof stand, high", 60, 50, 17, "no book on it", None)
thing("prize", "the books that teach", 63, 41, 8, "three skill books and the spell tomes, on the north gallery", "*")
# 3
thing("stand", "the east stand", 73, 47, 0, "calls the books to the east pan; the niche is behind it", "S")
many("chain", "chain of the east pan", [(77, 44), (88, 44), (77, 55), (88, 55)], 0)
thing("foe", "the brood-mother", 83, 50, -8, "pale giant centipede, 6.3 metres long, rears to 12", "e")
thing("key", "second small key", 87, 54, -8, "on a dead man in the drain, below the pan's reach", "k")
# 4
thing("stand", "the west stand", 46, 52, 8, "calls the books to the west pan; the niche is behind it", "S")
many("chain", "chain of the west pan", [(31, 44), (42, 44), (31, 55), (42, 55)], 0)
# 5
thing("foe", "the shield man", 36, 30, 8, "beside the stair head, on the hinge side", "e")
thing("foe", "the crossbow woman", 45, 28, 8, "behind the turned table", "e")
thing("hidden", "the boy with the glue pot", 42, 34, 8, "under the binding table", "h")
many("cover", "turned table", [(43, 27), (43, 28), (43, 29)], 8, "stops four bolts, then breaks", "t")
thing("trap", "the glue on the stair head", 34, 30, 8, "lit from the brazier", "^")
thing("work", "the bar", 47, 45, 8, "bars the gallery door from this side", "w")
thing("prize", "the party's strongbox", 46, 25, 8, "", "*")
# 6
thing("person", "the maker, dead", 32, 65, 14, "sitting at her desk", "p")
thing("key", "the last volume", 33, 65, 14, "the book the roof stand lacks", "k")
# 7
many("trap", "reading light", [(53, 33), (67, 30), (53, 27)], 0, "a blue crystal; its beam crosses the room at knee height", "^")
many("cover", "stone desk", [(x, y) for y in (25, 28, 31) for x in (55, 56, 62, 63, 64)], 0, "chest high", "o")
thing("prize", "the copyist's drawer", 66, 25, 0, "", "*")
# 8
many("hidden", "giant leech", [(63, 68), (69, 70), (60, 73)], 0, "under the wet books", "h")
thing("prize", "the forty tellings", 71, 76, 0, "forty versions of one bad play, and what's behind them", "*")
# 9
thing("foe", "the crossbow man", 93, 49, 0, "shoots straight through both arches", "e")
thing("hidden", "the swordsman by the door", 92, 47, 0, "on your left as you come in", "h")
thing("work", "the great wheel", 103, 49, 0, "one notch, which takes the tooth", "w")
# 10
many("cover", "rack of hides", [(x, y) for x in (17, 20, 23) for y in (45, 46, 47, 48, 51, 52, 53, 54)], 0, "stops a look and nothing else", "t")
thing("hidden", "the archer among the hides", 18, 47, 0, "", "h")
thing("foe", "the quartermaster", 15, 54, 0, "asleep, with the first small key on his belt", "e")
thing("key", "first small key", 14, 54, 0, "", "k")
thing("trap", "the bell thread", 26, 49, 0, "shin high, from the door frame to a rack", "^")
# 11
many("cover", "stone press", [(x, y) for y in (10, 13, 16) for x in range(53, 65)], 0, "3.5 metres high; they fall north, one onto the next", "o")
thing("trap", "the falling presses", 55, 11, 0, "set off by lifting the tooth", "^")
thing("key", "the tooth", 54, 8, 0, "a bronze bar as long as a forearm", "k")
thing("key", "third small key", 66, 9, 0, "on a hook in the far corner of the same aisle", "k")
thing("work", "the bar at the stair head", 59, 37, 8, "bars the north gallery door from this side", "w")
# 12, 13, 14, 15
thing("hidden", "the tunnel centipede", 72, 17, 8 - 16 * 28 / 47, "in a side hole at chest height, behind you once you pass", "h")
thing("prize", "the Alteration tome", 72, 30, 8 - 16 * 15 / 47, "half out of the wall. The wall comes with it", "*")
thing("trap", "the soft wall", 73, 29, 8 - 16 * 14 / 47, "", "^")
thing("trap", "the sorting chute", 64, 30, -8, "a square of floor two metres across; tablets fall", "^")
thing("trap", "the ram's plate", 77, 30, -8, "wall to wall", "^")
thing("trap", "the ram", 81, 30, -8, "swings west along the passage", None)
many("foe", "scroll centipede", [(39, 26), (50, 36)], -8, "three metres; they go round the ring the same way", "e")
thing("prize", "the three brothers' packs", 19, 28, -8, "", "*")
# 16 to 19
many("foe", "slave cutting", [(78, 94), (83, 94)], -16, "naga skeleton with a maul; doesn't look up", "e")
thing("work", "the order stone, CUT", 81, 91, -16, "", "w")
many("trap", "loose roof", [(75, 90), (79, 87), (86, 92)], -16, "a stone falls on every sixth stroke, each spot in turn", "^")
many("foe", "slave guarding", [(60, 86), (60, 91)], -16, "naga skeleton with a maul", "e")
thing("work", "the order stone, KILL", 55, 93, -16, "in the far corner", "w")
many("cover", "stone bier", [(64, 85), (64, 92), (58, 88), (58, 89)], -16, "waist high; two maul blows each", "o")
many("cover", "clamp table", [(42, 87), (43, 87), (44, 87)], -16, "waist high", "t")
thing("prize", "the box of signs", 49, 83, -16, "", "*")
many("foe", "slave bearing the roof", [(23, 86), (26, 90)], -16, "naga skeletons with the roof on their shoulders", "e")
thing("work", "the order stone, LIFT", 25, 88, -16, "", "w")
# 20, 21
thing("foe", "the Cataloguer", 101, 49, 8, "", "e")
many("cover", "leaning case", [(96, 46), (96, 53), (103, 46), (103, 53)], 8, "a bookcase 3 metres high; its books go when he calls", "o")
thing("key", "the ribbon", 102, 49, 8, "", "k")
thing("person", "Ilvani Serethi", 21, 50, 8, "leader of the party from Stormhold", "p")
many("cover", "long table", [(x, y) for y in (46, 53) for x in range(17, 25)], 8, "waist high, stone; you can crawl under", "t")
thing("work", "the winch of the roof stand", 14, 49, 8, "", "w")
thing("prize", "the case of glass", 14, 55, 8, "", "*")
# 22, 23, 24
many("foe", "doorkeeper", [(57, 65), (57, 74)], -16, "naga skeletons with the door's chains on their shoulders", "e")
thing("work", "the order stone, GUARD", 59, 69, -16, "", "w")
many("cover", "half-cut block", [(x + i, y + j) for x in (22, 29, 36, 43) for y in (63, 75) for i in (0, 1) for j in (0, 1)], -16, "2 metres square, 2.4 high", "o")
thing("foe", "the Fenlord", 16, 69, -16, "on the white throne", "e")
thing("prize", "the king's stone chest", 6, 70, -16, "", "*")
