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
if (typeof module !== "undefined") module.exports = { VINE, geometry, TRUNKS, ROUNDS, BOXES, LAMPS, DOORS };
