/* Fort Blackdoor: the ground plan and every guard's round, in one place. stealth.js is joined from this and text.js by join.js.
   One square is a metre, x east, y south. */
function geometry() {
  const grid = (w, h) => { const g = Array.from({ length: h }, () => Array(w).fill(" ")); g.r = (x, y, w, h, c) => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) g[j][i] = c; }; g.box = (x, y, w, h, c) => { g.r(x, y, w, 1, c); g.r(x, y + h - 1, w, 1, c); g.r(x, y, 1, h, c); g.r(x + w - 1, y, 1, h, c); }; g.text = () => "\n" + g.map(r => r.join("")).join("\n"); return g; };
  /* the ground: stumps, yard, guardhouse, hall, and the strongroom's lower floor */
  const y = grid(62, 83);
  y.r(1, 1, 60, 81, ",");
  y.r(8, 33, 46, 24, "."); y.box(7, 32, 48, 26, "W");
  y.r(43, 57, 4, 1, "."); y.r(12, 57, 2, 1, ".");           // the gate, and the gap in the south-west
  y.r(7, 43, 1, 3, "l");                                    // where the west wall is lowest
  y.r(25, 41, 11, 8, "W"); y.r(26, 42, 9, 6, "."); y.r(25, 44, 1, 2, "."); // the guardhouse
  ["1", "2", "3", "4", "5", "6"].forEach((c, i) => y.r(28 + i, 44, 1, 2, c));
  y.r(15, 41, 4, 6, "W"); y.r(16, 42, 2, 4, "."); y.r(18, 42, 1, 1, "."); y.r(15, 43, 1, 1, ".");                                  // a stub of the old barrack wall
  y.r(24, 4, 14, 14, "#"); y.r(26, 6, 10, 10, ":"); y.r(30, 16, 1, 2, ":");
  y.box(19, 18, 24, 15, "#"); y.r(20, 18, 22, 14, "_"); y.r(24, 17, 14, 1, "#"); y.r(30, 16, 1, 2, ":"); y.r(19, 18, 5, 1, "#"); y.r(38, 18, 5, 1, "#"); y.r(30, 32, 2, 1, "_");
  y.r(19, 24, 1, 1, "s"); y.r(28, 22, 5, 3, "o"); y.r(25, 22, 1, 5, "#");
  y.r(35, 63, 2, 2, "P");
  ["a", "b", "c", "d", "e", "f", "g"].forEach((c, i) => y.r(34, 14 - i, 2, 1, c)); y.r(34, 6, 2, 2, "g");
  /* below, drawn running east and then turned over so that it runs west from the steps: the store, the bunkroom, the cells, the flooded cellar, the drain */
  const u = grid(50, 58), M = (x, y, w, h, c) => u.r(50 - x - w, y, w, h, c);
  M(1, 41, 25, 14, "#"); M(2, 42, 22, 12, "."); M(5, 42, 1, 6, "#");
  M(24, 41, 22, 12, "#"); M(24, 44, 2, 2, "."); y; M(14, 43, 2, 2, "#"); M(26, 42, 18, 10, "b"); M(26, 42, 17, 2, "L"); M(26, 44, 1, 8, "."); M(43, 42, 1, 10, "."); M(41, 42, 1, 2, "m"); M(42, 42, 1, 2, "n");
  M(27, 46, 3, 1, "."); M(29, 47, 1, 3, "."); M(29, 49, 5, 1, "."); M(33, 45, 1, 5, "."); M(33, 45, 6, 1, "."); M(38, 45, 1, 4, "."); M(38, 48, 5, 1, ".");
  M(42, 18, 4, 24, "#"); M(43, 19, 2, 22, "."); M(43, 41, 1, 1, ".");
  for (const a of [36, 31, 26]) { M(37, a - 1, 6, 5, "#"); M(38, a, 4, 3, "."); M(42, a === 31 ? 32 : a === 36 ? 36 : 28, 1, 1, "."); }
  M(12, 15, 24, 14, "#"); M(13, 16, 22, 12, "~"); M(13, 26, 22, 2, "k"); M(33, 18, 2, 3, "."); M(35, 18, 10, 3, "#"); M(35, 19, 9, 1, "."); M(43, 19, 2, 3, ".");
  M(16, 17, 5, 4, "v"); M(26, 18, 2, 2, "#"); M(26, 22, 2, 2, "#"); M(22, 21, 2, 2, "#");
  M(1, 16, 12, 4, "#"); M(2, 17, 11, 2, "D"); M(2, 17, 2, 2, "V");
  return { yard: y, under: u };
}
const TRUNKS = [[8, 74], [12, 70], [17, 67], [12, 62], [18, 61], [23, 70], [27, 74], [29, 67], [23, 60], [5, 66], [4, 58], [42, 72], [50, 66], [33, 76]];
/* Every guard's round. `why` is what somebody watching could work out, and `say` is the short form the referee is given. */
const ROUNDS = {
  lookout: { map: "yard", at: [36, 63], see: 140, wide: 90, patrol: [{ at: [36, 63], wait: 28, face: "E", say: "watches the road, facing east" }, { at: [35, 63], wait: 8, face: "W", say: "drinks from the jug on the west post, facing west over the stumps" }] },
  wood: { map: "yard", at: [38, 44], see: 44, wide: 90, patrol: [{ at: [38, 44], wait: 5, face: "E", say: "loads wood at the pile, facing east" }, { at: [38, 38], wait: 0 }, { at: [29, 38], wait: 0 }, { at: [29, 35], wait: 5, face: "N", say: "feeds the brazier at the hall gate, facing north" }, { at: [22, 38], wait: 0 }, { at: [22, 51], wait: 5, face: "S", say: "feeds the fire by the south wall, facing south" }, { at: [38, 51], wait: 0 }] },
  gaps: { map: "yard", at: [14, 54], see: 44, wide: 90, patrol: [{ at: [14, 54], wait: 6, face: "S", say: "looks out through the south-west gap, facing south" }, { at: [44, 54], wait: 6, face: "S", say: "looks out through the gate, facing south" }] },
  gate: { map: "yard", at: [31, 31], see: 44, wide: 90, face: "S", patrol: null },
  dice1: { map: "yard", at: [22, 24], see: 44, wide: 90, face: "S", patrol: null },
  dice2: { map: "yard", at: [22, 27], see: 44, wide: 90, face: "N", patrol: null },
  leader: { map: "yard", at: [30, 21], see: 44, wide: 90, patrol: [{ at: [30, 21], wait: 24, face: "S", say: "sits in his chair, facing south" }, { at: [27, 25], wait: 0 }, { at: [29, 30], wait: 17, face: "S", say: "stands in the hall gate and shouts to the lookout, facing south" }, { at: [27, 25], wait: 0 }] },
  carrier: { map: "under", at: [39, 49], see: 44, wide: 90, patrol: [{ at: [39, 49], wait: 8, face: "E", say: "gets a sack on his shoulder at the east pile, facing east" }, { at: [31, 49], wait: 8, face: "W", say: "sets the sack down on the west pile, facing west" }] },
  jailer: { map: "under", at: [5, 20], see: 44, wide: 90, patrol: [{ at: [5, 20], wait: 8, face: "N", say: "drinks at his table at the north end, facing north" }, { at: [6, 32], wait: 5, face: "SE", say: "looks in on the prisoner, facing south-east into the cell" }, { at: [6, 39], wait: 26, face: "S", say: "warms his hands at the brazier at the south end, facing south" }] },
  sleep1: { map: "under", at: [22, 50], state: "asleep", hear: 3, face: "N", patrol: null },
  sleep2: { map: "under", at: [13, 47], state: "asleep", hear: 3, face: "N", patrol: null },
  sleep3: { map: "under", at: [8, 50], state: "asleep", hear: 3, face: "N", patrol: null },
  slops: { map: "under", at: [18, 26], see: 60, wide: 90, patrol: [{ at: [18, 26], wait: 8, face: "N", say: "tips the slop bucket into the water and watches it, facing north" }, { at: [34, 26], wait: 4, face: "S", say: "ties the bucket to the rope and waits for a full one, facing the south wall" }] }
};
const BOXES = [ // what hides somebody, [id, kind, map, x, y, wide, deep, high]
  ["cart", "cart", "yard", 11, 50, 3, 1.6, 2.2], ["ram", "cart", "yard", 27, 37, 5, 1, 1.6], ["mantletW", "shelf", "yard", 28, 19, 3, .4, 2], ["mantletE", "shelf", "yard", 33, 19, 3, .4, 2],
  ...[47, 48, 49, 50, 51, 52].map((y, i) => ["p" + (i + 1), "crate", "under", 41, y, 2, 1, 2]), ["q0", "crate", "under", 29, 46, 2, 1, 2], ["q1", "crate", "under", 29, 47, 2, 1, 2], ["q2", "crate", "under", 29, 48, 2, 1, 2]
];
const LAMPS = [["fire", "yard", 41, 49, 9], ["brazier", "yard", 28, 34, 6], ["fire2", "yard", 22, 53, 6], ["lamp", "yard", 30, 22, 9], ["dicelamp", "yard", 22, 25, 5], ["postlamp", "yard", 36, 64, 5], ["storelamp", "under", 34, 51, 9], ["jaillamp", "under", 5, 19, 7], ["jailfire", "under", 5, 40, 5], ["gallerylamp", "under", 18, 27, 13], ["hoistlamp", "under", 34, 27, 13]];
if (typeof module !== "undefined") module.exports = { geometry, TRUNKS, ROUNDS, BOXES, LAMPS };
