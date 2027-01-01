var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
// Written by join.js from geo.js (the plan and the rounds), legend.js, minds.js and text.js. Change those.
(function () {
/* Fort Blackdoor: the plan of every floor and every guard's round, in one place. stealth.js is joined from this and text.js by join.js.
   One square is a metre, x east, y south. The keep is 40 by 30 on every floor, and the floors are at -6, 0, 6, 12 and 18, so a square on one floor is over the same square on the next. */
function geometry() {
  const grid = (w, h) => { const g = Array.from({ length: h }, () => Array(w).fill(" ")); g.r = (x, y, w, h, c) => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) g[j][i] = c; }; g.text = () => "\n" + g.map(r => r.join("")).join("\n"); return g; };
  /* outside: burnt trees, a ring wall, the west yard, and the keep */
  const f = grid(76, 66);
  f.r(1, 1, 74, 64, ","); f.r(16, 2, 1, 37, "W"); f.r(16, 38, 56, 1, "W"); f.r(71, 2, 1, 37, "W"); f.r(17, 2, 54, 36, "."); f.r(16, 2, 56, 1, "W"); f.r(38, 0, 14, 2, "~"); "abcdefghijklm".split("").forEach((k, i) => f.r(25 + i, 0, 1, 2, k));   // the ring wall is whole on the north, and outside it is the ditch the drain comes out in, with steps down to its water
  f.r(16, 20, 1, 2, "."); f.r(42, 38, 4, 1, "."); f.r(24, 4, 40, 30, "#"); f.r(39, 44, 2, 2, "P");
  /* the cellars */
  const c = grid(40, 30); c.r(0, 0, 40, 30, "#");
  ["a", "b", "c", "d", "e", "f"].forEach((k, i) => c.r(1 + i, 3, 1, 2, k)); c.r(7, 1, 3, 6, "."); c.r(3, 6, 5, 1, "."); c.r(3, 7, 2, 1, "."); c.r(1, 8, 12, 21, "."); c.r(1, 10, 6, 1, "#"); c.r(13, 27, 1, 1, ".");
  c.r(14, 13, 12, 16, "~"); c.r(14, 13, 12, 2, "."); c.r(24, 13, 2, 16, "."); c.r(14, 27, 1, 1, "."); c.r(18, 23, 2, 2, "#"); c.r(18, 18, 2, 2, "#"); c.r(26, 27, 1, 1, ".");
  c.r(27, 25, 12, 4, "."); c.r(27, 26, 3, 1, "#"); c.r(28, 24, 1, 1, "."); c.r(27, 2, 2, 22, ".");
  for (const [y, d] of [[17, 17], [13, 14], [9, 11]]) { c.r(30, y, 4, 3, "."); c.r(29, d, 1, 1, "I"); }   // three cells, each shut by locked bars
  c.r(29, 2, 4, 1, "."); c.r(33, 1, 6, 6, "."); c.r(20, 2, 6, 7, "V"); c.r(22, 1, 2, 1, "D"); c.r(15, 27, 1, 1, "s"); c.r(23, 26, 1, 3, "s");
  /* the ground floor */
  const g = grid(40, 30); g.r(0, 0, 40, 30, "#");
  g.r(36, 1, 3, 2, "."); g.r(35, 2, 1, 1, "."); g.r(34, 2, 1, 5, "."); g.r(31, 6, 3, 1, "."); g.r(31, 3, 1, 4, "."); g.r(28, 3, 3, 1, "."); g.r(28, 3, 1, 5, ".");   // the crooked scullery passage, round the back of the chimneys
  g.r(27, 8, 12, 21, "."); g.r(31, 14, 6, 2, "t"); g.r(26, 27, 1, 1, ".");
  g.r(14, 13, 12, 16, "."); for (const [x, y] of [[17, 17], [21, 17], [17, 23], [21, 23]]) g.r(x, y, 2, 2, "#"); g.r(13, 20, 1, 1, "."); g.r(19, 29, 2, 1, ".");
  g.r(1, 1, 12, 21, "."); g.r(9, 4, 4, 1, "#"); g.r(9, 8, 4, 1, "#"); g.r(9, 12, 4, 1, "#"); g.r(3, 13, 1, 3, "#"); g.r(4, 13, 2, 1, "#"); g.r(2, 22, 1, 1, ".");   // the stable: three stalls and the chimney
  g.r(1, 23, 12, 6, "."); ["1", "2", "3", "4", "5", "6"].forEach((t, i) => g.r(6 + i, 27, 1, 2, t)); g.r(12, 27, 1, 2, "6"); g.r(6, 26, 7, 1, "#");
  /* the first floor, five metres up, with the stable open below it on the west side */
  const h = grid(42, 30); h.r(0, 0, 40, 30, "#");
  h.r(1, 22, 12, 7, "."); h.r(1, 1, 12, 21, "u"); h.r(4, 14, 1, 8, "B"); h.r(4, 14, 9, 1, "B"); h.r(11, 14, 1, 8, "B"); h.r(11, 15, 1, 6, "R"); h.r(3, 13, 1, 3, "#"); h.r(4, 13, 2, 1, "#"); for (const y of [4, 8, 12]) h.r(10, y, 3, 1, "S"); h.r(13, 14, 1, 1, ".");
  h.r(14, 13, 1, 8, "."); h.r(15, 19, 1, 2, "."); h.r(14, 18, 1, 1, "q");   // the corridor, with its one loose board
  h.r(16, 17, 18, 10, "b"); h.r(17, 17, 17, 2, "L"); h.r(16, 17, 1, 10, "."); h.r(33, 17, 1, 10, "."); h.r(31, 17, 1, 2, "m"); h.r(32, 17, 1, 2, "n"); h.r(33, 17, 1, 2, ".");
  h.r(16, 21, 4, 1, "."); h.r(19, 21, 1, 4, "."); h.r(19, 24, 5, 1, "."); h.r(23, 20, 1, 5, "."); h.r(23, 20, 6, 1, "."); h.r(28, 20, 1, 4, "."); h.r(28, 23, 5, 1, ".");
  h.r(33, 15, 1, 2, "."); h.r(27, 10, 12, 5, "."); h.r(27, 1, 6, 8, "."); h.r(34, 1, 5, 8, "."); h.r(29, 9, 1, 1, "."); h.r(33, 4, 1, 1, "."); h.r(36, 9, 1, 1, ".");
  h.r(37, 15, 1, 1, "."); h.r(35, 16, 4, 11, "."); h.r(40, 0, 1, 28, "e"); h.r(39, 6, 1, 1, "v"); h.r(39, 12, 1, 1, "W"); h.r(39, 20, 1, 1, "w"); h.r(40, 20, 1, 8, "T"); h.r(34, 18, 1, 1, "z");
  /* the second floor, ten metres up: the wall walk, the rooms inside it, and the soldiers' room in the tower */
  const t = grid(40, 30); t.r(13, 0, 27, 30, "#"); t.r(0, 24, 40, 6, "#");
  t.r(1, 25, 38, 4, "."); t.r(35, 1, 4, 28, "."); t.r(36, 25, 3, 4, "#"); t.r(37, 27, 2, 2, "."); t.r(36, 28, 1, 1, "."); t.r(34, 15, 1, 1, "."); t.r(27, 13, 7, 10, "."); t.r(31, 12, 1, 1, "."); t.r(27, 1, 7, 11, "."); t.r(27, 1, 4, 7, "p");   // smashed pots all round the slop hole
  t.r(27, 13, 7, 10, "k"); for (const [x, y] of [[33, 15], [33, 14], [33, 13], [32, 13], [31, 13]]) t.r(x, y, 1, 1, ".");   // coins and crockery, and the bare boards between them
  t.r(14, 13, 11, 10, "."); t.r(22, 23, 1, 2, "."); t.r(24, 3, 2, 2, "V"); t.r(26, 4, 1, 1, "H"); "abcdefghi".split("").forEach((k, i) => t.r(14, 14 + i, 1, 1, k));
  /* the top, eighteen metres up: the soldiers' room, with the mouth of the well, the strongroom, and the hall */
  const p = grid(40, 30); p.r(12, 0, 20, 26, "#"); p.r(16, 1, 11, 5, ":"); p.r(24, 3, 2, 2, "V"); p.r(18, 6, 1, 1, ":"); p.r(16, 7, 11, 5, ":"); p.r(24, 7, 1, 4, "#"); p.r(24, 11, 1, 1, ":"); p.r(25, 7, 2, 5, ":"); p.r(19, 12, 1, 1, ":");
  p.r(14, 13, 17, 11, "_"); p.r(15, 13, 1, 9, "#"); p.r(17, 17, 5, 3, "o"); p.r(26, 17, 1, 5, "#"); p.r(18, 24, 3, 1, "y"); p.r(28, 13, 1, 1, "_"); p.r(14, 23, 2, 1, "#");   // the stair comes out through a gap one square wide, and the man with the shield stands in it
  /* under the cells: the gutter, at the level of the vault's walk, with the passage two metres over it. "g" is where there's iron overhead instead of stone */
  const u = grid(40, 30); u.r(0, 0, 40, 30, "#"); u.r(27, 7, 2, 18, "."); u.r(29, 14, 2, 1, "."); u.r(27, 7, 8, 1, "."); u.r(34, 6, 1, 1, "."); for (const y of [9, 13, 20]) u.r(27, y, 2, 2, "g");
  /* solid stone with nothing but stone round it is left empty, which is the same to walk in and quicker to look through */
  for (const m of [f, c, u, g, h, t, p]) { const o = m.map(r => r.slice()), at = (x, y) => (o[y] || [])[x] || " "; for (let y = 0; y < o.length; y++) for (let x = 0; x < o[y].length; x++) if (o[y][x] === "#") { let all = true; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) if (!"# ".includes(at(x + i, y + j))) all = false; if (all) m[y][x] = " "; } }
  return { field: f, cellar: c, gutter: u, ground: g, first: h, third: t, top: p };
}
const TRUNKS = [[12, 56], [16, 52], [21, 49], [16, 44], [22, 43], [27, 52], [31, 56], [28, 45], [9, 48], [8, 40], [46, 54], [54, 48], [37, 58], [6, 30]];
/* Every guard's round. `say` is the short form the referee is given. */
const at = (x, y, wait, face, say) => ({ at: [x, y], wait: wait || 0, face, say });
const ROUNDS = {
  lookout: { map: "field", at: [40, 45], see: 140, sneak: 8, patrol: [at(40, 45, 28, "E", "watches the road, facing east"), at(39, 45, 8, "W", "drinks from the jug on the west rail, facing west over the stumps")] },
  spear: { map: "field", at: [20, 12], sneak: 8, patrol: [at(20, 12, 3, "N", "stops at the coal hatch and looks up the yard, facing north"), at(20, 26, 31, "S", "turns his fish over the fire, with his back to the yard")] },
  carrier: { map: "cellar", at: [10, 13], torch: 4, patrol: [at(10, 13, 26, "E", "packs mud into the first rat hole, facing the east wall"), at(10, 13, 8, "W", "turns round and looks across the room, facing west"), at(10, 21, 26, "E", "packs mud into the second rat hole, facing the east wall"), at(10, 21, 8, "W", "turns round and looks across the room, facing west")] },
  bucket: { map: "cellar", at: [24, 25], see: 60, patrol: [at(24, 25, 5, "W", "fills two buckets, facing west over the water"), at(24, 14, 0), at(15, 14, 18, "N", "strains them through a cloth into the cask, for leeches, facing north"), at(24, 14, 0)] },
  jailer: { map: "cellar", at: [27, 3], torch: 4, patrol: [at(27, 3, 5, "N", "stops at the table at the north end, facing north"), at(28, 9, 3, "S", "holds the lantern over the first grating and looks down"), at(28, 13, 3, "S", "holds it over the second, by the prisoner's door"), at(28, 20, 3, "S", "holds it over the third"), at(28, 23, 8, "S", "warms his hands at the brazier at the south end, facing south")] },
  drafts: { map: "cellar", at: [37, 1], patrol: [at(37, 1, .1, "S", "comes down the stair"), at(34, 3, 25, "W", "sits down at the board to wait for the jailer, facing west"), at(28, 3, 400, "W", "plays at the jailer's own table")] },
  cook: { map: "ground", at: [37, 12], patrol: [at(37, 12, 10, "E", "fills a bowl at the hearth, facing east"), at(36, 27, 0), at(27, 27, 0), at(16, 27, 13, "W", "puts the bowl on the supper bench by the front door, facing west"), at(25, 27, 0), at(36, 27, 0)] },
  mender: { map: "ground", at: [15, 14], patrol: [at(15, 14, 8, "E", "holds the harness up to the firelight to see his stitches, facing east"), at(15, 14, 14, "N", "stitches at his bench against the north wall, facing north")] },
  porter: { map: "ground", at: [20, 15], patrol: [at(20, 15, 9, "N", "warms himself at the fire, facing north"), at(19, 28, 12, "S", "looks out through the hole in the front door, facing south")] },
  groom: { map: "ground", at: [7, 3], sneak: 8, patrol: [at(7, 3, 10, "N", "fills the manger, facing north"), at(2, 18, 14, "S", "forks straw, facing south")] },
  bracken: { map: "ground", at: [8, 24], state: "asleep", face: "W", patrol: null },
  sleep1: { map: "first", at: [17, 25], state: "asleep", face: "N", patrol: null },
  sleep2: { map: "first", at: [26, 22], state: "asleep", face: "N", patrol: null },
  sleep3: { map: "first", at: [31, 25], face: "S", patrol: null },   // the one who isn't asleep
  lamp: { map: "first", at: [31, 12], torch: 4, patrol: [at(31, 12, 5, "S", "holds his torch up at the bunkroom door, facing south"), at(29, 12, 0), at(29, 3, 4, "N", "looks at the wristbands on the wall, facing north"), at(29, 3, 4, "S", "turns round and holds the torch up to the room"), at(36, 4, 4, "E", "looks out of the window, facing east"), at(36, 12, 0)] },
  stairman: { map: "first", at: [37, 17], face: "S", patrol: null },
  sentry1: { map: "third", out: 1, sneak: 8, at: [33, 26], patrol: [at(33, 26, 8, "E", "stands at the corner end of his stretch, facing east"), at(20, 26, 8, "W", "leans on the parapet at the west end of his stretch, facing west")] },
  sentry2: { map: "third", out: 1, sneak: 8, at: [37, 20], patrol: [at(37, 20, 6, "S", "stands at the corner end of his stretch, facing south"), at(37, 2, 6, "N", "looks out at the north end, facing north")] },
  thief: { map: "third", at: [28, 18], patrol: [at(28, 18, 10, "W", "picks through the silver on the table, standing, facing west"), at(28, 18, 5, "E", "turns round and looks at the room and the door")] },
  beer: { map: "third", at: [15, 13], torch: 3, gone: 1, patrol: null },   // the man who fetches the beer, down from the hall with a candle: up there he's dice2, and prove.js sends him down when the leader leaves his workbench
  slops: { map: "third", at: [28, 5], face: "W", patrol: null },
  leader: { map: "top", at: [19, 16], deaf: 1, patrol: [at(19, 16, 44, "S", "sits in his chair, facing south"), at(16, 19, 0), at(21, 22, 8, "S", "looks over the tools on his workbench by the south wall, facing south"), at(16, 19, 0), at(19, 14, 10, "N", "beats on the iron door, facing north, and nobody on the two top floors hears anything else")] },
  guard: { map: "top", at: [15, 22], patrol: [at(15, 22, 11, "W", "stands in the top of the stair and looks down it, facing west"), at(15, 22, 5, "E", "turns round and looks over the hall, facing east")] },
  dice1: { map: "top", at: [28, 18], face: "S", patrol: null },
  dice2: { map: "top", at: [28, 21], face: "N", patrol: null }   // goes down for beer when the leader leaves his workbench, and brings it to the front of the chair
};
for (const r of Object.values(ROUNDS)) { r.see = r.see || 44; r.wide = r.wide || 90; r.hear = r.hear || 2; }
const BOXES = [ // what hides somebody, [id, kind, map, x, y, wide, deep, high]
  ["dresser", "shelf", "ground", 28, 12, 2, 1.6, 2.2], ["barrels", "barrel", "ground", 29, 24, 3, 1.6, 2], ["wood", "crate", "ground", 32, 21, 1, 5, 2.2], ["benches", "crate", "ground", 23, 25, 2, 1, 2], ["cart", "cart", "ground", 15, 20, 1.2, 3, 2.2], ["rack", "cart", "ground", 7, 18, 1, 3, 2.2], ["shelves", "shelf", "first", 31, 6, .5, 4, 2.2], ["crates", "crate", "third", 31, 16, 2, 1.6, 2], ["lead", "crate", "third", 35, 21, 1.6, 1.6, 1.4], ["heap", "crate", "third", 32, 20, 3, 1, 1.2], ["ovenE", "crate", "third", 30.5, 9, 3, 1.8, 2], ["kegs", "barrel", "cellar", 37, 4, 3, 1, 1.6], ["tipped", "crate", "third", 23, 19, 2.2, .5, 1.3],
  ["chair", "shelf", "top", 19, 15, 1.6, .3, 2]
];
const DOORS = [["ground", 26, 27], ["first", 37, 15], ["third", 34, 15], ["third", 31, 12], ["third", 22, 23], ["top", 19, 12]];   // shut unless somebody's in them
const LAMPS = [["postlamp", "field", 40, 46, 5], ["doorfire", "field", 43, 36, 9], ["yardfire", "field", 20, 28, 7], ["casklamp", "cellar", 16, 13, 9], ["walklamp", "cellar", 25, 22, 9], ["jaillamp", "cellar", 27, 2, 4], ["jailfire", "cellar", 27, 23, 4], ["boardlamp", "cellar", 35, 1, 5],
  ["kitchenfire", "ground", 38, 12, 11], ["kitchenlamp", "ground", 32, 24, 8], ["hallfire", "ground", 20, 13, 10], ["benchlamp", "ground", 14, 14, 6], ["stablelow", "ground", 7, 10, 9], ["stablelamp", "first", 7, 10, 9], ["coals", "first", 38, 13, 4], ["stairlamp", "first", 37, 23, 6], ["wallfire", "third", 28, 27, 7], ["postlight", "third", 38, 23, 7], ["desklamp", "third", 27, 18, 4], ["slopslamp", "third", 27, 7, 8], ["hanging", "top", 19, 18, 3], ["dicelamp", "top", 28, 20, 5]];
/* The vine in the well, above the slop hole. Anybody who's inside this box for half a second is struck. Metres, with z from the lip. The well is x 24 to 26 and y 3 to 5, and the hole is in its east wall. */
const VINE = { x: [24.9, 26], y: [3, 5], z: [0, 3], after: .5, harm: 300, shelf: { z: [2, 4] } };   // `shelf` is the box in the plainer version, where the lip goes on round to the far wall: it starts over the head of somebody on it


const st = (o, from, step, say) => Object.fromEntries(o.split("").map((c, i) => [c, { h: Math.round((from + step * i) * 100) / 100, say }]));
const LEGEND = {
  field: { ",": { say: "burnt ground" }, W: { h: 3, say: "the ring wall, 3 m high, its top can be walked" }, P: { h: 5, say: "the lookout's platform, 5 m up" }, "~": { h: -8, pool: "ditch", say: "the ditch, black water, 6 m below the ground" }, ...st("abcdefghijklm", -.45, -.45, "steps down to the ditch") },
  cellar: { ...st("abcdef", 3, -.5, "the coal chute, sloping down"), "~": { h: -3, ceil: 8, pool: "vault", say: "black water" }, s: { h: -1.2, ceil: 6.2, pool: "vault", say: "steps under the water" }, I: { wall: 1, see: 1, h: 9, say: "iron bars, locked" }, V: { h: -4, ceil: 13, pool: "well", say: "the cistern under the well" }, D: { h: -2.5, ceil: 13, pool: "well", say: "the mouth of the drain, under water" } },
  gutter: { g: { say: "wet stone, with iron bars overhead" } },
  ground: { t: { h: .9, say: "a long kitchen table" }, ...st("123456", .5, .5, "steps going up") },
  first: { T: { say: "the trunk of a fig tree that's rooted on the ledge, leaning up to the turret" }, z: { wall: 1, see: 1, say: "a slot in the wall, as wide as a hand" }, u: { h: -6, ceil: 11, say: "the stable floor, 6 m down" }, S: { h: -4, ceil: 9, say: "the top of a stall wall, below" }, B: { say: "a roof beam, half a metre wide, with the stable 6 m below" }, R: { loud: 1, say: "the burnt beam, charred to flakes, which drops soot" }, b: { loud: 1, say: "loose boards, which creak" }, q: { loud: 1, say: "one loose board, which creaks" }, L: { h: 2.2, say: "a stone shelf, 2.2 m up" }, m: { h: 1.5, say: "the shelf broken down into steps" }, n: { h: .8, say: "the shelf broken down into steps" }, e: { say: "a stone ledge outside the wall, 6 m above the ground" }, v: { h: .9, say: "a window without glass, its sill .9 m up" }, W: { h: 9, say: "a dirty window" }, w: { h: 9, say: "a dirty window" } },
  third: { k: { loud: 1, say: "coins and broken crockery, which crunch" }, p: { loud: 1, say: "smashed pots, which crunch" }, V: { h: -18, ceil: 40, pool: "well2", say: "the well, black all the way down" }, H: { h: 1, say: "the lip inside the slop hole" }, ...st("abcdefghi", .6, .6, "the stair up to the hall") },
  top: { "_": { say: "hall floor" }, V: { h: -24, ceil: 40, pool: "well3", say: "the well, black all the way down" }, ":": { say: "old stone, deep in dust" }, o: { say: "spilt oil" }, y: { h: .4, say: "the great window's sill, with nothing beyond it" } }
};

/* What these people do that isn't in their rounds: how far they notice somebody (the plan's own distances, the same as prove.js), the lights they carry, the doors, the hammer, and everybody who answers something. Nothing is kept outside g.v. */
const DIRSOF = { E: 0, SE: Math.PI / 4, S: Math.PI / 2, W: Math.PI, N: -Math.PI / 2 };
const CARRY = { carrier: "lantern", jailer: "jaillantern", lamp: "torchlight", dice2: "candle" };
const DOORID = { "ground26,27": "kitchendoor", "first29,9": "odoorA", "first33,4": "odoorB", "first36,9": "odoorC", "third34,15": "countdoor", "third31,12": "northdoor", "third22,23": "messdoor" };
function minds(g) {
  const foe = id => g.s.foes[id], alive = id => foe(id).life > 0 && !foe(id).gone, calm = id => alive(id) && ["patrol", "still", "asleep", "sent"].includes(foe(id).state);
  const at = (id, i) => { const f = foe(id); return f.life > 0 && f.state === "patrol" && f.w > 0 && f.i % ROUNDS[id].patrol.length === i; };
  const v = new Proxy({}, { get: (_, k) => g.v[k], set: (_, k, x) => { g.v[k] = x; return true; } });
  const outdoors = () => g.s.map === "field" || g.s.map === "third" && (g.s.y >= 24 || g.s.x >= 35);
  const still = () => { const a = g.s.act; return !a || a.type === "wait" || a.type === "do" || a.type === "shot"; }, pace = () => g.s.act && g.s.act.pace, fast = () => ["walk", "run", "sprint"].includes(pace());
  const carries = (id, m) => { const f = foe(id), r = ROUNDS[id]; return alive(id) && f.map === m && f.state !== "hunt" && (id === "dice2" ? (m === "third" || v.em >= 6 && v.em <= 8) && 4 : r.torch || 0); };
  const lit = () => { const s = g.s; if (s.torch) return true; for (const [id, m, x, y, r] of LAMPS) if (m === s.map && Math.hypot(x + .5 - s.x, y + .5 - s.y) < r) return true; for (const id in CARRY) { const r = carries(id, s.map); if (r && Math.hypot(foe(id).x - s.x, foe(id).y - s.y) < r) return true; } return false; };
  /* how sure somebody becomes in a second: 0 is not at all */
  const seen = (f, sneak, o) => { const s = g.s, less = sneak <= 8 ? 1 : 0, q = still(), up = fast(), z = g.z(s.map, s.x, s.y) + s.up, dx = s.x - f.x, dy = s.y - f.y, r = Math.hypot(dx, dy, o.high || 0);
    const [far, near, wall] = o.out ? [40, 4.5, 3] : [(lit() ? q ? 16 : 17 : q ? 6 : 12) - less, o.hard ? 1.2 : 5 - less, o.hard ? 0 : 1.5 - less / 2]; const reach = far * (up ? 1.6 : 1); if (r > reach) return 0;
    const clear = o.line ? o.line() : g.line(s.map, [f.x, f.y, o.ez], [s.x, s.y, z + (up ? 1.5 : .9)]) === true, a = Math.abs(Paper.turnTo(Math.atan2(dy, dx) - f.face));
    if (clear && a <= 95 * Math.PI / 180) return .9 + 1.8 * (1 - r / reach); if (q || v.hammer && ["third", "top"].includes(s.map) || o.deaf) return 0; return r < (clear ? near : wall) * (up ? 2 : 1) ? 1.6 : 0; };
  g.on("alert", id => { const s = g.s, f = foe(id), r = ROUNDS[id]; if (f.state === "hid") return 0;
    if (id === "above") { const d = Math.hypot(s.x - f.x, s.y - f.y), iron = [-.3, -.15, 0, .15, .3].some(k => g.tile("gutter", s.x, s.y + k).c === "g"), q = still(); return s.x < 29 && (iron ? d < (q ? 4 : 5) : !q && d < 1.5 * (fast() ? 3 : 1)) ? 2.4 : 0; }   // from over the drain he sees and hears only through the iron
    if (!r || g.foeDef[id].friend) return 0;
    if (!still() && g.tile(s.map, s.x, s.y).loud && !(v.hammer && ["third", "top"].includes(s.map)) && f.map === s.map && f.state !== "asleep") { const d = Math.hypot(s.x - f.x, s.y - f.y); if (d < 8 && !(d >= 4 && s.map === "third" && (s.y < 12.5) !== (f.y < 12.5)) || d < 12 && g.line(s.map, [f.x, f.y, g.z(f.map, f.x, f.y) + 1.6], [s.x, s.y, g.z(s.map, s.x, s.y) + .9]) === true) return 2.4; }   // a floor that crunches or creaks
    if (f.state === "asleep") { if (!still() && g.dist(f.x, f.y) < 1.5) g.suspect(id, [s.x, s.y]); return 0; }
    if (id === "stairman" && s.y > 15 && s.x < 34.6) return 0;
    if (s.map === "third" && !r.out && outdoors() && !["thief", "slops", "dice2"].includes(id)) return 0;
    if (id === "groom" && s.map === "first") { if (s.x > 13.9 || g.floor("first", s.x, s.y) < -1) return 0; const z1 = g.floor("first", s.x, s.y) + .9; return seen(f, 8, { high: 6, line: () => { for (let k = .04; k < 1; k += .04) { const x = f.x + (s.x - f.x) * k, y = f.y + (s.y - f.y) * k, c = g.tile("first", x, y); if (c.wall || c.none || !"uSBR".includes(c.c) && c.h > -4.4 + (z1 + 4.4) * k) return false; } return true; } }); }
    return seen(f, r.sneak || 10, { hard: r.deaf, out: outdoors() && r.out || s.map === "field", ez: g.z(f.map, f.x, f.y) + 1.6 }); });
  g.on("tick", dt => {
    const s = g.s, J = foe("jailer"), L = foe("leader"), A = foe("above");
    if (J.life > 0 && J.y > 7 && J.y < 24.5 && J.x < 29) { if (A.state === "hid") A.state = "still"; if (A.state === "still") { A.x = J.x; A.y = J.y; A.face = J.face; } } else A.state = "hid";
    const n = Math.floor(s.t * 5); if (v._m === n) return; v._m = n;
    /* the hammer covers every noise on the two top floors */
    const hammer = at("leader", 4); v.hammer = hammer ? 1 : 0;
    for (const id in ROUNDS) if (g.foeDef[id]) { const r = ROUNDS[id]; g.foeDef[id].hear = hammer && (r.map === "third" || r.map === "top") && !r.out ? .02 : (r.out || r.map === "field" ? 1.6 : 1) * (foe(id).map === s.map && (g.dist(foe(id).x, foe(id).y) > 18 || g.line(s.map, [foe(id).x, foe(id).y, g.z(s.map, foe(id).x, foe(id).y) + 1.6], [s.x, s.y, g.z(s.map, s.x, s.y) + 1.5]) !== true) ? .3 : 1); }   // a wall takes off as much as it does in the plan: 5 metres to 1.5
    /* the lights they carry go where they go */
    if (n % 2 === 0) for (const id in CARRY) { const t = CARRY[id], r = carries(id, s.map), f = foe(id), o = g.get(t); if (r) { const p = [Math.round((f.x - .5) * 4) / 4, Math.round((f.y - .5) * 4) / 4]; if (o.hidden || o.map !== s.map || o.at[0] !== p[0] || o.at[1] !== p[1]) g.set(t, { hidden: false, map: s.map, at: p, up: 1 }); } else if (!o.hidden) g.set(t, { hidden: true }); }
    /* doors: somebody in the way opens one, and it shuts itself two seconds after */
    v.dt = v.dt || {}; for (const [dm, x, y] of DOORS) { const id = DOORID[dm + x + "," + y]; if (!id || dm !== s.map) continue; const d = g.get(id), near = (a, b) => Math.hypot(a - x - .5, b - y - .5) < .95, me = near(s.x, s.y) && !!s.act && s.act.type === "go" && (Math.floor(s.x) === x && Math.floor(s.y) === y || Math.cos(Math.atan2(y + .5 - s.y, x + .5 - s.x) - s.face) > .3), man = Object.entries(s.foes).some(([, f]) => f.map === dm && f.life > 0 && !f.gone && f.state !== "hid" && near(f.x, f.y)), open = d.to === 1 || d.open > .5 && d.to === undefined;
      if (id === "kitchendoor") { const C = foe("cook"); if (Math.hypot(C.x - x - .5, C.y - y - .5) < 1.2 && C.life > 0 && C.map === dm) { if (!open) g.open(id, .4); v.dt[id] = s.t + 15; } else if (me && !open) { g.open(id, .4); v.dt[id] = s.t + 15; for (const w of ["porter", "mender", "cook"]) if (calm(w)) g.suspect(w, [26.5, 27.5]); } }
      else if (man || me) { if (!open) g.open(id, .3); v.dt[id] = s.t + 2; }
      if (open && !man && !me && !(Math.floor(s.x) === x && Math.floor(s.y) === y) && s.t > (v.dt[id] || 0)) g.shut(id, .5); }
    /* the man by the slop hole can't stand the hammer, and gets behind the oven until it stops */
    const V = foe("slops"); if (V.life > 0) { if (hammer && !v.out && V.state === "still") { v.outt = v.outt || s.t + 1; if (s.t >= v.outt) { v.out = 1; v.outt = 0; g.foeDef.slops.pace = 2.28; g.send("slops", [29, 11]); } } else if (!hammer && v.out && ["still", "sent"].includes(V.state)) { v.out = 0; g.foeDef.slops.pace = 1.14; g.send("slops", [28, 5]); } if (V.state === "still") V.face = v.out ? Math.PI / 4 : Math.PI; else if (!["sent"].includes(V.state)) { v.out = 0; g.foeDef.slops.pace = 1.14; } }
    beer(L);
    /* one man, and one stable, on two floors */
    const R = foe("groom"); if (R.life > 0 && R.state === "patrol") { if (s.map === "first" && R.map === "ground") { R.map = "first"; R.path = null; } else if (s.map === "ground" && R.map === "first") { R.map = "ground"; R.path = null; } }
    for (const id of ["dice1", "stairman", "sleep3"]) { const f = foe(id); if (f.life > 0 && f.state === "still" && !(id === "stairman" && f.y > 19)) f.face = DIRSOF[ROUNDS[id].face]; } for (const id of ["sleep1", "sleep2", "bracken"]) { const f = foe(id); if (f.life > 0 && f.state === "still") f.state = "asleep"; }
    /* the prisoner is over the side branch of the drain */
    const H = foe("captive"), m = s.map === "gutter" ? "gutter" : "cellar"; if (H.map !== m && !H.gone) g.place("captive", m, m === "gutter" ? [30, 14] : [31, 14], "W");
  });
  /* two men who meet in a doorway squeeze past each other */
  g.on("tick", () => { const s = g.s, on = Object.values(s.foes).filter(f => f.map === s.map && f.life > 0 && f.state === "patrol" && !(f.w > 0)); for (let i = 0; i < on.length; i++) for (let j = i + 1; j < on.length; j++) { const a = on[i], b = on[j], d = Math.hypot(a.x - b.x, a.y - b.y); if (d < 1.1 && Math.cos(a.face - b.face) < -.5 && Math.cos(Math.atan2(b.y - a.y, b.x - a.x) - a.face) > .5) { [a.x, a.y, b.x, b.y] = [b.x, b.y, a.x, a.y]; a.path = b.path = null; } }
    /* and somebody who comes up behind a man who's standing in the way steps round him */
    for (const f of Object.values(s.foes)) { if (!(f.life > 0) || !["patrol", "sent"].includes(f.state) || !f.path || !f.path.length || f.w > 0) { f.held = 0; continue; } const k = Math.round(f.x * 20) + "," + Math.round(f.y * 20); if (f.heldat !== k) { f.heldat = k; f.held = s.t; } else if (f.held && s.t - f.held > 1.2 && f.path.length > 1) { const p = f.path[0]; if (Object.values(s.foes).some(o => o !== f && o.map === f.map && o.life > 0 && !o.gone && o.state !== "hid" && Math.hypot(o.x - p[0], o.y - p[1]) < .8)) { f.path.shift(); f.x = f.path[0][0]; f.y = f.path[0][1]; f.held = 0; } } } });
  /* one of the dice players goes down for the beer as the leader leaves his workbench, and he's back in the hall with it, and with a torch in his hand, when the leader has been sitting for about half a minute */
  const beer = L => { const s = g.s, D = foe("dice2"), off = L.life > 0 && L.state === "patrol" && L.i % 5 === 3; if (!(D.life > 0) || !["still", "sent"].includes(D.state)) return; const go = (n, p) => { v.em = n; g.send("dice2", p); }, there = () => D.state === "still";
    if (!v.em && off) { v.emt = s.t; go(1, [16, 22]); } else if (v.em === 1 && there() && s.t > v.emt + 17) { g.place("dice2", "third", [15, 13], "E"); go(2, [18, 14]); } else if (v.em === 2 && there()) { v.em = 3; v.emw = s.t + 27; } else if (v.em === 3) { D.face = -Math.PI / 2; if (s.t > v.emw) go(4, [15, 13]); } else if (v.em === 4 && there()) { v.em = 5; v.emw = s.t + 3; D.state = "hid"; }
    else if (v.em === 6 && there()) { v.em = 7; v.emw = s.t + 3; D.face = -3 * Math.PI / 4; } else if (v.em === 7 && s.t > v.emw) go(8, [28, 21]); else if (v.em === 8 && there()) v.em = 9; if (v.em === 9 || !v.em) { if (there()) D.face = -Math.PI / 2; if (v.em === 9 && !off) v.em = 0; } };
  g.on("tick", () => { const D = foe("dice2"); if (v.em === 5 && g.s.t > v.emw) { g.place("dice2", "top", [16, 22], "E"); v.em = 6; g.send("dice2", [20, 17]); } });
}

/* Everything the map draws of Fort Blackdoor besides the squares and the rounds in geo.js: who stands where, and what stands beside them. The words about the place are in ../../pages/stealth.js. */
const G = geometry();
const T = (id, kind, map, at, o) => ({ id, kind, map, at, ...o });
const lampAt = id => { const l = LAMPS.find(x => x[0] === id); return T(id, /fire|coals/.test(id) ? "fire" : "lamp", l[1], [l[2], l[3]], { light: l[4], glow: 1, solid: false }); };
const boxAt = b => T(b[0], b[1], b[2], [b[3], b[4]], { size: b.slice(5), solid: true });
const man = (id, name, o) => { const r = ROUNDS[id]; return { id, name, map: r.map, at: r.at, see: 60, wide: 95, hear: 1, far: r.out || r.map === "field" ? 40 : 17, life: 2, speed: 4.4, shout: 16, face: r.face || (r.patrol && r.patrol[0].face), ...(r.patrol ? { patrol: r.patrol.map(({ at, wait, face }) => ({ at, wait, face })) } : {}), ...(r.state ? { state: r.state } : {}), ...o }; };
const foes = [
  man("lookout", "A lookout on a platform", { holds: true }), man("spear", "A man with a spear"),
  man("carrier", "A man with a lantern"), man("bucket", "A young man with two buckets"), man("jailer", "The jailer", { life: 4 }), man("drafts", "A man with a board game"),
  man("cook", "The cook"), man("mender", "A man sewing harness"), man("porter", "The porter", { life: 4 }), man("groom", "An old man in the stable"), man("bracken", "A man asleep in the moss"),
  man("sleep1", "A man asleep"), man("sleep2", "A man asleep on his back"), man("sleep3", "A man in the far bunk"), man("lamp", "A man with a torch"), man("stairman", "A man against the door", { life: 4 }),
  man("sentry1", "The sentry on the south wall"), man("sentry2", "The sentry on the east wall"), man("thief", "A man who steals from the others"), man("slops", "A man who washes the pots"),
  man("leader", "The bandits' leader", { life: 8, stays: true }), man("guard", "A guard at the head of the stair", { life: 4, stays: true }), man("dice1", "A man throwing dice", { stays: true }), man("dice2", "Another man at the dice", { stays: true }),
  { id: "above", map: "gutter", at: [27, 7], face: "S", state: "still", name: "The jailer, overhead", see: 60, hear: 1, holds: true, stays: true, life: 4 },   // the jailer's place on the map of the drain under him: minds.js moves him
  { id: "captive", map: "cellar", at: [31, 14], face: "W", name: "The prisoner", friend: true }
];
const IRON = { size: [1.9, 1.9, .04], colour: "#4a4f55" };
const things = [
  ...TRUNKS.map(([x, y], i) => T("trunk" + i, "pillar", "field", [x, y], { size: [.9, .9, 2.4] })), ...LAMPS.map(l => lampAt(l[0])), ...BOXES.map(boxAt),
  T("road", "box", "field", [59, 42], { size: [31, 3, .01], colour: "#b59c6c" }), T("nails", "plate", "field", [16, 20.5], { size: [1, 2, .02], solid: false, colour: "#8a6a55" }),
  ...[9.5, 13.5, 20.5].flatMap((y, i) => [T("iron" + i, "plate", "cellar", [27.5, y], IRON), T("under" + i, "plate", "gutter", [27.5, y], IRON)]),
  T("ratholeN", "box", "cellar", [12, 13], { size: [.3, .7, .3], colour: "#2c2117" }), T("ratholeS", "box", "cellar", [12, 21], { size: [.3, .7, .3], colour: "#2c2117" }),
  T("moss", "cyl", "ground", [8, 24], { size: [2, 1.6, .8], colour: "#6f7f4a" }), T("mace", "ball", "ground", [7, 27.5], { size: [.8, .8, .8], colour: "#3a3d42" }), T("worn", "plate", "ground", [5, 26], { size: [.8, .8, .02], solid: false, colour: "#e3d3a4" }), T("plaster", "box", "ground", [.9, 27.5], { size: [.3, 1.1, .05], solid: false, colour: "#c9a27a" }),
  T("purse", "item", "first", [22, 26]), T("wristbands", "box", "first", [29, .7], { size: [3, .35, .3], colour: "#b9873a" }), T("burningbow", "item", "first", [40, 1], { size: [.5, 1, .2] }), T("fig", "root", "first", [40, 24], { size: [1, 7, 1], colour: "#55783f" }),
  ...["third"].flatMap(m => G[m].flatMap((r, y) => r.flatMap((c, x) => c === "k" || c === "p" ? [T("bits" + x + "_" + y, "plate", m, [x, y], { size: [.55, .45, .02], turn: 0, solid: false, colour: c === "k" ? "#b98b3e" : "#8a4b2e" })] : []))),
  T("boards", "plate", "first", [25, 21.5], { size: [17.6, 9.6, .01], solid: false, colour: "#c9ab78" }),
  T("oil", "cyl", "top", [19, 18], { size: [5, 3, .01], solid: false, colour: "#3b2c17" }), T("hanglamp", "cyl", "top", [19, 18], { size: [1, 1, .4], up: 4, solid: false, colour: "#e0b13a" }),
  T("well-n", "box", "third", [24, 2.5], { size: [4, 1, 5], colour: "#1f1d1c" }), T("well-w", "box", "third", [22.5, 4], { size: [1, 4, 5], colour: "#1f1d1c" }), T("well-e", "box", "third", [25.5, 3], { size: [1, 2, 5], colour: "#1f1d1c" }),   // the tower goes on round its well
  ...["ground", "first", "third"].map(m => T("tower" + m, "box", m, [24, m === "third" ? 8.6 : 6], { size: m === "third" ? [4.8, 5.6, 5] : [5, 11, 5], colour: "#1f1d1c" })),
  T("vine", "root", "third", [25.3, 3.2], { size: [.7, 1.4, 2.6], up: 1, solid: false, colour: "#4a4a35" }), T("loose", "plate", "first", [14, 18], { size: [.9, .9, .02], solid: false, colour: "#c9ab78" }),
  T("bones", "box", "third", [25.2, 3], { size: [.8, .3, .3], solid: false, colour: "#e8e2cf" }), T("bones2", "box", "cellar", [23, 3], { size: [.8, .3, .3], solid: false, colour: "#e8e2cf" }),
  T("silver", "table", "third", [27, 18], { size: [.6, 1.2, 1], solid: false }), T("rungs", "ladder", "third", [25, 4], { size: [.3, .6, 5] }), T("hoist", "box", "third", [20, 28.3], { size: [1.8, 1.2, .2], colour: "#80643e" }),
  T("chest", "chest", "top", [21, 14]), T("workbench", "table", "top", [21, 23.3], { size: [2.4, .6, .9] }),
  T("post", "cyl", "field", [40, 46], { size: [2, 1, 5], solid: false }),
  T("frontdoor", "door", "field", [43, 34], { size: [2, 0.3, 2.6] }),
  T("hatchladder", "ladder", "cellar", [1, 4], { size: [0.3, 1, 1] }),
  T("rice", "crate", "cellar", [1, 19], { size: [0.4, 17, 1.1], solid: false }),
  T("cask", "barrel", "cellar", [14, 13], { size: [1, 1, 1.8], solid: false }),
  T("jailtable", "table", "cellar", [27, 2], { size: [0.9, 0.6, 0.8], solid: false }),
  ...[11, 13, 17].map(y => T("bars" + y, "gate", "cellar", [29, y], { turn: 90 })), T("cellsteps", "stairs", "cellar", [29.5, 25], { size: [2, 1, .1] }), T("rubble", "crate", "cellar", [31.6, 28], { size: [1.2, 1, 1.3], solid: false, colour: "#8d8674" }),
  T("bench", "chair", "cellar", [34, 2], { size: [1, 0.6, 0.5] }),
  T("cellarstair", "stairs", "cellar", [37, 1], { size: [1, 1.5, 0.1] }),
  T("lantern", "lamp", "cellar", [10, 13], { size: [0.25, 0.25, 0.4], solid: false, hidden: true, light: 4, up: 1 }),
  T("jaillantern", "lamp", "cellar", [28, 9], { size: [0.25, 0.25, 0.4], solid: false, hidden: true, light: 4, up: 1 }),
  T("downstair", "stairs", "ground", [37, 1], { size: [1, 1.5, 0.1] }),
  T("kitchendoor", "door", "ground", [26, 27], { size: [1, 0.15, 2.2], solid: false, blind: true, turn: 90 }),
  T("bench2", "table", "ground", [14, 13], { size: [1, 0.6, 0.9], solid: false }),
  T("supper", "table", "ground", [14, 27], { size: [0.8, 1.6, 0.5], solid: false }),
  T("bardoor", "door", "ground", [19, 29], { size: [2, 0.3, 2.6] }),
  T("stairdoor", "door", "ground", [6, 27.5], { size: [2, 0.2, 2.2], turn: 90 }),
  T("guardstair", "stairs", "ground", [12, 27.5], { size: [1, 2, 0.1] }),
  T("firststair", "stairs", "first", [11, 27], { size: [1, 1.5, 0.1] }),
  T("gangway", "bridge", "first", [13, 14], { size: [0.9, 0.6, 0.1] }),
  T("bed1", "bed", "first", [17, 25]),
  T("bed2", "bed", "first", [26, 22]),
  T("bed3", "bed", "first", [31, 25]),
  T("bed4", "bed", "first", [21, 25]),
  T("bigdesk", "table", "first", [37, 3], { solid: false }),
  T("leandoor", "door", "first", [37, 15], { size: [1, 0.2, 2.2] }),
  T("bigstair", "stairs", "first", [36, 26], { size: [2, 1, 0.1] }),
  T("torchlight", "torch", "first", [31, 12], { size: [0.25, 0.25, 0.4], solid: false, hidden: true, light: 4, up: 1 }),
  T("walkstair", "stairs", "third", [37, 28], { size: [1, 0.8, 0.1] }),
  T("countdoor", "door", "third", [34, 15], { size: [1, 0.15, 2.2], solid: false, blind: true, turn: 90 }),
  T("messdoor", "door", "third", [22, 23], { size: [1, 0.15, 2.2], solid: false, blind: true }),
  T("northdoor", "door", "third", [31, 12], { size: [1, 0.15, 2.2], solid: false, blind: true }),
  T("messtable", "table", "third", [19, 18], { size: [1.2, 5, 0.8], solid: false }),
  T("beer", "barrel", "third", [18, 13], { size: [0.7, 0.6, 1.2], solid: false }),
  T("messstair", "stairs", "third", [14, 15], { size: [1, 3, 0.1] }),
  T("candle", "torch", "third", [15, 13], { size: [0.25, 0.25, 0.4], solid: false, hidden: true, light: 4, up: 1 }),
  T("bunkA", "bed", "top", [20, 1.6]),
  T("bunkB", "bed", "top", [22, 1.6]),
  T("table3", "table", "top", [19, 4], { solid: false }),
  T("shelf-step-1", "crate", "first", [31.5, 18], { size: [1, 2, 1.5], solid: false, colour: "#b9ab90" }), T("shelf-step-2", "crate", "first", [32.5, 18], { size: [1, 2, .8], solid: false, colour: "#d2c6ab" }),   // where the shelf has broken down into steps
  T("racks", "shelf", "top", [20, 7], { size: [6, 0.4, 2], solid: false }),
  T("grille", "gate", "top", [24, 11], { size: [1, 0.1, 2.6], turn: 90 }),
  T("cuirass", "item", "top", [25, 9], { size: [0.6, 0.6, 1.6] }),
  T("bar", "box", "top", [19, 11], { size: [1.6, 0.2, 0.25], up: 1 }),
  T("irondoor", "door", "top", [19, 12], { size: [1, 0.2, 2.4] }),
  T("cleat", "lever", "top", [30, 16], { size: [0.3, 0.3, 0.3], up: 1.2 }),
  T("dicetable", "table", "top", [28, 20], { size: [1.4, 1, 0.8], solid: false }),
  T("topstair", "stairs", "top", [14, 21], { size: [1, 1, 0.1] }),
];
const MAPS = { field: ["Outside", 60, [["ditch", -6]]], cellar: ["The cellars", 5, [["vault", -.05], ["well", -.05]]], gutter: ["The drain under the cells", 1.9], ground: ["The ground floor", 5], first: ["The first floor", 5], third: ["The second floor", 5, [["well2", -14]]], top: ["The top floor", 6, [["well3", -20]]] };
const maps = Object.fromEntries(Object.entries(MAPS).map(([id, [name, ceil, pools]]) => [id, { name, ceil, tiles: G[id].text(), legend: LEGEND[id], rooms: [], pools: (pools || []).map(([id, level]) => ({ id, level })) }]));
Paper.dungeon({ id: "stealth", name: "Fort Blackdoor", kind: "Stealth", band: "D3", start: { map: "field", at: [11, 57], face: "N" }, maps, things, foes, rules: minds });
})();
