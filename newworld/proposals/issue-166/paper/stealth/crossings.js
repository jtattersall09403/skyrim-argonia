/* Every crossing, in the order they're met: from one hiding place to the next, who could see or hear it, and how long their round takes. A number in `to` is a wait, and {till} waits for something to happen. */
const f = "field", c = "cellar", g = "ground", h = "first", t = "third", p = "top", hall = ["leader", "guard", "dice1", "dice2"], nap = ["sleep1", "sleep2", "sleep3"];
const X = (name, map, from, to, who, cycle, o) => ({ name, map, from, to, who, cycle, ...o });
const stop = (id, i) => W => { const m = W.men[id]; return m.w > 0 && m.i % m.patrol.length === i; }, left = (id, i) => W => { const m = W.men[id]; return !(m.w > 0) && m.i % m.patrol.length === i; };
module.exports = [
  X("01a marsh to the first trunk", f, [11, 57], [[15, 53]], ["lookout"], 38), X("01b trunk to trunk", f, [15, 53], [[15, 44]], ["lookout"], 38), X("01c trunk to the ring wall", f, [15, 44], [[14, 27]], ["lookout"], 38),
  X("02 gap to hatch", f, [14, 27], [[15, 21], [21, 11]], ["spear", "lookout"], 76),
  X("05a stack to pillar", c, [7, 11], [[1, 19]], ["carrier"], 46), X("05b pillar to south stack", c, [1, 19], [[5, 27]], ["carrier"], 46), X("05c along behind it", c, [5, 27], [[13, 27]], ["carrier"], 46),
  X("06a in one go by the south wall", c, [12, 26], [[13, 27], [16, 28], [22, 28], [26, 27], [28, 28]], ["bucket", "float"], 66), X("06b to the pillar", c, [12, 26], [[13, 27], [17, 24]], ["bucket", "float"], 66), X("06c pillar to the far archway", c, [17, 24], [[16, 28], [22, 28], [26, 27], [28, 28]], ["bucket", "float"], 66),
  X("07a fallen vault to first cell", c, [33, 28], [[28, 24], [30, 18]], ["jailer"], 82), X("07b past his back to the last cell", c, [30, 18], [[30, 9]], ["jailer"], 82), X("07c to the stair foot", c, [30, 9], [[35, 5], [38, 5]], ["jailer"], 82),
  X("08 up the stair once he's gone in", c, [38, 5], [{ till: stop("drafts", 2), max: 400 }, [38, 3], [37, 1]], ["drafts", "jailer"], 82, { span: 60 }),
  X("10a scullery to the dresser", g, [28, 6], [[27, 11], [28, 14]], ["cook"], 86), X("10b dresser to barrels", g, [28, 14], [[29, 23]], ["cook"], 86),
  X("10c behind the cook, through his door", g, [29, 23], [[28, 23], [27, 26], [25, 27], [25, 24], [23, 24]], ["cook", "mender", "porter"], 86, { span: 200 }),
  X("11a benches to the pillar", g, [23, 24], [[22, 22], [18, 22]], ["cook", "mender", "porter"], 86, { span: 200 }), X("11b pillar to the cart", g, [18, 22], [[14, 22], [14, 20]], ["cook", "mender", "porter"], 86, { span: 200 }), X("11c benches to cart in one go", g, [23, 24], [[22, 22], [14, 22], [14, 20]], ["cook", "mender", "porter"], 86, { span: 200 }),
  X("12a stable door to the hay rack", g, [12, 20], [[8, 20]], ["groom"], 48), X("12b rack to the guardroom", g, [8, 20], [[2, 21], [2, 24]], ["groom"], 48),
  X("14a landing to the chimney", h, [2, 24], [[4, 21], [4, 14]], ["groom"], 48), X("14b chimney to the doorway", h, [4, 14], [[13, 14]], ["groom"], 48), X("14c the burnt beam in one go", h, [2, 24], [[9, 21], [9, 14], [13, 14]], ["groom"], 48),
  X("16a the nails", h, [16, 21], [[19, 21], [19, 24], [23, 24], [23, 20], [28, 20], [28, 23], [33, 23], [33, 16]], nap, 10), X("16b the shelf", h, [16, 19], [[17, 18], [32, 18], [33, 18], [33, 16]], nap, 10),
  X("17a into the second office behind him", h, [33, 18], [[33, 14], [29, 10], [29, 8], [32, 5]], ["lamp", "winder", "sleep3"], 60, { span: 300 }), X("17b through the third and out", h, [32, 5], [[33, 4], [38, 6], [39, 6]], ["lamp", "winder", "stairman"], 60, { span: 300 }),
  X("22a turret to the lead", t, [38, 27], [[36, 28], [35, 26], [35, 23]], ["sentry1", "sentry2"], 80, { span: 400 }), X("22b lead to the counting room", t, [35, 23], [[35, 15], [33, 15]], ["sentry1", "sentry2", "tally"], 80, { span: 400 }),
  X("22c behind Ushtei to the mess", t, [38, 27], [[36, 28], [22, 25], [23, 18]], ["sentry1", "sentry2", "beer"], 80, { span: 400 }), X("22d mess to the passage", t, [23, 18], [[24, 14], [25, 14], [27, 11]], ["beer", "tally"], 90, { span: 180 }),
  X("23 past the tallyman", t, [33, 15], [[31, 13], [32, 11]], ["tally", "slops"], 14), X("24a creeping to the hole", t, [32, 11], [[27, 4]], ["slops", "tally"], 90, { span: 180 }), X("24b running to it", t, [32, 11], [[27, 4]], ["slops", "tally"], 90, { pace: "run", span: 180 }), X("24c from the mess side, running", t, [27, 11], [[27, 4]], ["slops"], 90, { pace: "run", span: 180 }),
  X("29a door to screen", p, [19, 11], [[19, 13], 1, [22, 13]], hall, 90, { span: 180 }), X("29b screen to chest and back", p, [22, 13], [[20, 14], [21, 15], 5, [19, 13], [19, 11], 1], hall, 90, { span: 180 })
];
