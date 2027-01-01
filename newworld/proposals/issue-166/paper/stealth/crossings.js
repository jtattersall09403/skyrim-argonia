/* Every crossing, in the order they're met: from one hiding place to the next, who could see or hear it, and how long their round takes. A number in `to` is a wait, {till} waits for something to happen, {need} has to be true at that moment, and {kill} is somebody dead from then on. */
const f = "field", c = "cellar", g = "ground", h = "first", t = "third", p = "top", hall = ["leader", "guard", "dice1", "dice2"], nap = ["sleep1", "sleep2", "sleep3"];
const X = (name, map, from, to, who, cycle, o) => ({ name, map, from, to, who, cycle, ...o });
const stop = (id, i) => W => { const m = W.men[id]; return m.w > 0 && m.i % m.patrol.length === i; }, left = (id, i) => W => { const m = W.men[id]; return !(m.w > 0) && m.i % m.patrol.length === i; };
module.exports = [
  X("01a marsh to the first trunk", f, [11, 57], [[15, 52]], ["lookout"], 82), X("01b trunk to trunk", f, [15, 52], [[15, 44]], ["lookout"], 82), X("01c trunk to the ring wall", f, [15, 44], [[14, 38], [14, 27]], ["lookout"], 82),
  X("02 gap to hatch", f, [14, 27], [[15, 21], [21, 11]], ["spear", "lookout"], 76),
  X("05a stub to the first dark", c, [5, 9], [[7, 9], [6, 11], [2, 13]], ["carrier"], 82), X("05b dark to dark", c, [2, 13], [[1, 20]], ["carrier"], 82), X("05c dark to the south wall", c, [1, 20], [[4, 27]], ["carrier"], 82), X("05d and out", c, [4, 27], [[13, 27]], ["carrier"], 82),
  X("06a in one go by the south wall", c, [12, 26], [[13, 27], [16, 28], [22, 28], [26, 27], [28, 28]], ["bucket"], 66),
  X("07 fallen vault to the gutter", c, [33, 28], [[30, 27], [30, 25], [28, 25], [28, 24]], ["jailer"], 86),
  X("07a under the third grating", "gutter", [28, 23], [[28, 17]], ["jailer"], 86), X("07b under the second", "gutter", [28, 17], [[28, 12]], ["jailer"], 86), X("07c under the first", "gutter", [28, 12], [[28, 7]], ["jailer"], 86), X("07d all three in one go", "gutter", [28, 23], [[28, 7]], ["jailer"], 86),
  X("08a gutter to the kegs", c, [34, 6], [[36, 5], [38, 5]], ["jailer"], 86), X("08b up the stair once he's gone in", c, [38, 5], [{ till: stop("drafts", 2), max: 400 }, [38, 3], [37, 1]], ["drafts", "jailer"], 86, { span: 60 }),
  X("10a scullery to the dresser", g, [28, 6], [[27, 11], [28, 14]], ["cook"], 86), X("10b dresser to barrels", g, [28, 14], [[29, 23]], ["cook"], 86),
  X("10c behind the cook, through his door", g, [29, 23], [[28, 23], [27, 26], [25, 27], [25, 24], [23, 24]], ["cook", "mender", "porter"], 86, { span: 200 }),
  X("11a benches to the pillar", g, [23, 24], [[22, 22], [18, 22]], ["cook", "mender", "porter"], 86, { span: 200 }), X("11b pillar to the cart", g, [18, 22], [[14, 22], [14, 20]], ["cook", "mender", "porter"], 86, { span: 200 }),
  X("12a stable door to the hay rack", g, [12, 20], [[8, 20]], ["groom"], 48), X("12b rack to the guardroom", g, [8, 20], [[2, 21], [2, 24]], ["groom"], 48),
  X("14a landing to the chimney", h, [2, 24], [[4, 21], [4, 14]], ["groom"], 48), X("14b chimney to the corridor", h, [4, 14], [[13, 14], [14, 16]], ["groom"], 48), X("14c the burnt beam in one go", h, [2, 24], [[9, 21], [9, 14], [13, 14]], ["groom"], 48),
  X("16a the nails", h, [16, 21], [[19, 21], [19, 24], [23, 24], [23, 20], [28, 20], [28, 23], [33, 23], [33, 16]], nap, 10), X("16b the shelf", h, [17, 18], [[32, 18], [33, 18], [33, 16]], nap, 10),
  X("17a into the second office behind him", h, [33, 18], [[33, 14], [29, 10], [29, 8], [32, 5]], ["lamp", "sleep3"], 60, { span: 300 }), X("17b through the third and out", h, [32, 5], [[33, 4], [38, 6], [40, 6]], ["lamp", "stairman"], 60, { span: 300 }),
  X("22a turret to the lead", t, [38, 27], [[36, 28], [35, 26], [35, 23]], ["sentry1", "sentry2"], 80, { span: 400 }), X("22b lead to the loot room", t, [35, 23], [[35, 15], [33, 15]], ["sentry1", "sentry2", "thief"], 80, { span: 400 }),
  X("23 past the thief", t, [33, 15], [[31, 13], [32, 11]], ["thief", "slops"], 14), X("24 creeping all the way to the hole", t, [32, 11], [[27, 4]], ["slops", "thief"], 90, { span: 180 }), X("24a creeping round the end of the oven", t, [32, 11], [[33, 10], [33, 9]], ["slops", "thief"], 90, { span: 180 }), X("24b from the end of the oven, running, once he has gone behind it", t, [33, 9], [[33, 8], [27, 4]], ["slops", "thief"], 90, { pace: "run", span: 180 }),
  // the last room: he has to be in his chair when the blow lands, and the man with the beer mustn't have come round to the front of it before the player is back behind the iron door
  X("29a door to the back of his chair", p, [19, 11], [[19, 12], 1, [19, 14], { need: stop("leader", 0) }], hall, 90, { span: 180 }),
  X("29 out, the blow, the key, the chest, back, and the bar down", p, [19, 11], [[19, 12], 1, [19, 14], { need: stop("leader", 0) }, 2, { kill: "leader" }, [21, 15], 5, [19, 13], [19, 11], 1, { need: W => W.v.d === 2 || W.v.d === 3 }], hall, 90, { span: 180 })
];
