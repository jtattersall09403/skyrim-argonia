var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
/* Sunstone Spire: the plan of every floor, where everybody is, and the rounds they walk. One square is a metre, x east, y south.
   All the floors are square galleries round one hollow, 24 by 24, which is under the same spot of the top step all the way down. "H" is the hollow. */
(function () {
  const grid = (w, h, c) => { const g = Array.from({ length: h }, () => Array(w).fill(c)); g.r = (x, y, w, h, c) => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) g[j][i] = c; return g; }; g.text = () => "\n" + g.map(r => r.join("")).join("\n"); return g; };
  const T = [], th = (map, id, kind, x, y, name, o) => T.push({ id, map, kind, at: [x - .5, y - .5], name, ...o }), bronze = "#a8742f", eye = "#14130f", clear = "#bfe0e6", stone = "#8a8272";

  /* the top step, waist-deep in the sea. Behind the altar a low stone house stands on a plinth with steps up to it, so both stairs inside are dry */
  const top = grid(40, 36, "~"); top.r(9, 5, 22, 24, "s").r(16, 7, 13, 8, "2").r(16, 13, 13, 1, "1").r(16, 14, 13, 1, "0").r(17, 7, 11, 5, "#").r(19, 9, 2, 3, "e").r(25, 9, 2, 3, "e");
  for (const [i, x, y] of [[1, 11, 9], [2, 29.8, 9], [3, 11, 27], [4, 29, 27]]) th("top", "post" + i, "pillar", x - .1, y, "A carved post", { size: [1.1, 1.1, 5], colour: stone });
  th("top", "altar", "altar", 20, 18, "The altar", { size: [3, 1.4, 1.1], colour: stone }); th("top", "indoor", "door", 20, 11.8, "The door", { size: [2, .5, 2.4], colour: bronze }); th("top", "outdoor", "door", 26, 11.8, "The door with no handle", { size: [2, .5, 2.4], colour: bronze });

  /* the high gallery: the north side and the east side of the hollow. "j" is a slot in the wall that the light comes through. */
  const high = grid(37, 39, "#"); high.r(6, 6, 24, 24, "H").r(1, 2, 33, 4, ".").r(30, 2, 4, 29, ".").r(31, 31, 2, 2, ".").r(28, 33, 6, 4, ".").r(27, 34, 1, 2, ".").r(20, 34, 7, 2, "a").r(28, 30, 1, 3, "j").r(1, 0, 3, 2, "a");
  [[8, 5], [14, 5], [20, 5], [26, 5]].forEach(([x, y], i) => th("high", "pn" + i, "pillar", x, y + .2, "A pillar", { size: [1.6, 1.4, 5], colour: stone })); [[30, 10, 1.6], [30, 15.5, 1.6], [30, 21, 1.6], [30, 27, 2.2]].forEach(([x, y, d], i) => th("high", "pe" + i, "pillar", x + .7, y, "A pillar", { size: [1.4, d, 5], colour: stone }));
  th("high", "chainhigh", "chain", 33.5, 30.1, "The first chain", { size: [.8, .8, 3], colour: bronze }); th("high", "doorhigh", "door", 32, 31.3, "The bronze door with a clear eye", { size: [2, .5, 2.4], colour: bronze }); th("high", "chaindown", "chain", 33.3, 35, "The second chain", { size: [.8, .8, 3], colour: bronze }); th("high", "blackeye", "cyl", 30.4, 34, "A black eye", { size: [.8, .8, .1], colour: eye }); th("high", "doorblack", "door", 27.4, 35, "The bronze door with a black eye", { size: [.5, 2, 2.4], colour: bronze }); th("high", "burnt1", "bones", 4.6, 4.4, "A burnt diver", { size: [1.7, .7, .3] }); th("high", "burnt2", "bones", 31.6, 25, "A burnt diver", { size: [.7, 1.7, .3] });

  /* the middle floor: the warden's walk runs from the south straight towards the sun stone. From its side door, steps climb four metres to the two doors, one behind the other, and the chain's room beside the hollow. */
  const mid = grid(66, 56, "#"); mid.r(42, 2, 24, 24, "H").r(52, 26, 3, 1, "w").r(52, 27, 3, 25, "l").r(55, 49, 1, 2, ".").r(56, 48, 5, 4, ".").r(61, 49, 4, 2, "a").r(51, 30, 1, 2, ".").r(48, 29, 3, 4, ".").r(38, 30, 10, 2, "a").r(35, 30, 3, 2, "t").r(31, 26, 4, 6, "t").r(33, 25, 2, 1, "t").r(33, 17, 6, 8, "f").r(35, 16, 2, 1, "t").r(34, 11, 5, 5, "t").r(35, 10, 1, 1, "t").r(33, 4, 7, 6, "t").r(40, 8, 2, 1, "q").r(33, 0, 2, 4, "a");
  th("mid", "bars", "gate", 53.5, 26.6, "Bronze bars", { size: [3, .35, 6], colour: bronze }); th("mid", "walkdoor", "door", 51.5, 31, "The side door", { size: [.4, 2, 2.4], colour: bronze }); th("mid", "walkeye", "cyl", 53.3, 28.6, "A black eye in the floor", { size: [.8, .8, .1], colour: eye }); th("mid", "burnt3", "bones", 53, 42.5, "Old black bones with bronze arm rings", { size: [.7, 1.7, .3] });
  th("mid", "rack", "altar", 31.8, 25.8, "The rack", { size: [1.6, .5, .5], colour: stone }); th("mid", "tallshield", "altar", 31.8, 26.4, "The tall shield", { size: [1.6, .2, 2.4], colour: bronze }); th("mid", "chip", "cyl", 36, 24.6, "The chip of sun stone", { size: [.9, .5, 1.7], colour: "#ffc53d" }); th("mid", "doora", "door", 36, 16.4, "The first door", { size: [2, .4, 2.3], colour: bronze }); th("mid", "eyea", "cyl", 37.3, 17.1, "The black eye, high on the wall", { size: [.6, .2, 3], colour: eye }); th("mid", "doorb", "door", 35.5, 10.4, "The second door", { size: [1, .4, 2.3], colour: bronze }); th("mid", "eyeb", "cyl", 36.5, 11.1, "The clear eye", { size: [.5, .2, 2.3], colour: clear });
  th("mid", "chainmid", "chain", 39.3, 4.8, "The third chain", { size: [.8, .8, 3], colour: bronze }); th("mid", "eyec", "cyl", 36, 6.5, "A black eye", { size: [.8, .8, .1], colour: eye }); th("mid", "doorc", "door", 34, 3.7, "The bronze door with a black eye", { size: [2, .5, 2.4], colour: bronze });

  /* the sunken garden and the wardens' cell. The hollow is beyond the garden's east wall, and light comes in by two openings in it, one for each end of the lizard's walk. */
  const garden = grid(34, 42, "#"); garden.r(3, 3, 10, 2, "a").r(13, 3, 2, 3, ".").r(12, 6, 14, 19, ".").r(28, 4, 6, 24, "H").r(26, 10, 2, 3, "j").r(26, 19, 2, 3, "j").r(20, 8, 4, 4, "b").r(20, 19, 4, 4, "b").r(13, 13, 4, 2, "p").r(15, 19, 4, 2, "p").r(21, 25, 2, 4, ".").r(13, 29, 11, 7, ".").r(13, 36, 2, 4, "a");
  for (const [i, y] of [[1, 10], [2, 21]]) th("garden", "light" + i, "table", 22, y, "Light from the hollow", { size: [4, 4, .03], colour: "#ffe27a" });
  th("garden", "leverbed", "lever", 16.7, 7.5, "The first lever", { size: [.7, .7, 1.4], colour: bronze }); th("garden", "levermid", "lever", 20, 14.4, "The second lever", { size: [.7, .7, 1.4], colour: bronze }); th("garden", "slab", "table", 22, 17.2, "The pale slab", { size: [2, 1.8, .15], colour: "#d8cda8" }); th("garden", "strip", "table", 22, 21.5, "A strip of bronze in the floor", { size: [.15, 6.6, .05], colour: bronze }); th("garden", "gardendoor", "door", 22, 25.4, "The bronze door", { size: [2, .5, 2.3], colour: bronze });
  th("garden", "gap", "cyl", 24.8, 7, "A gap in the wall", { size: [1.4, 1.2, .1], colour: eye }); [[15, 14, 4, 1.8], [17, 20, 4, 1.8]].forEach(([x, y, w, h], i) => th("garden", "plants" + i, "table", x, y, "A bed of plants", { size: [w, h, .8], colour: "#6d7d4a" })); th("garden", "cot", "bed", 14.2, 31, "A bed", { size: [1, 2, .5] }); th("garden", "bowls", "pot", 22.8, 30.2, "Clay bowls", { size: [1, .8, .3] }); th("garden", "drycell", "bones", 19, 35, "A dead warden", { size: [1.7, .7, .3] });

  /* the low gallery: one long side of the hollow, with a chest-high wall along the edge */
  const low = grid(45, 44, "#"); low.r(14, 6, 24, 24, "H").r(3, 30, 8, 8, ".").r(4, 28, 2, 2, "a").r(11, 32, 1, 2, ".").r(12, 30, 27, 1, "k").r(12, 31, 27, 4, ".").r(39, 32, 1, 2, ".").r(40, 31, 4, 4, ".").r(41, 35, 2, 5, "a");
  th("low", "chainlow", "chain", 8, 36.4, "The fourth chain", { size: [.8, .8, 3], colour: bronze }); th("low", "shape", "table", 7.4, 37.8, "The pale shape on the burnt wall", { size: [1, .2, 2], colour: "#d8cda8" }); th("low", "eyelow", "cyl", 37.6, 33, "A black eye", { size: [.8, .8, .1], colour: eye }); th("low", "doorlow", "door", 39.5, 33, "The bronze door with a black eye", { size: [.5, 2, 2.4], colour: bronze }); [16, 19.5, 23, 27, 31, 34.5].forEach((x, i) => th("low", "dry" + i, "bones", x, 31.5, "A dead warden, sitting", { size: [.8, .8, .9] }));

  /* the sand at the bottom: a room of 36 by 27 under the hollow, which is 24 by 24 in the middle of its roof. South of it the quiet room, north of it the temple's room and the stair out. */
  const sand = grid(40, 50, "#"); sand.r(1, 11, 36, 27, "_").r(6, 38, 2, 3, ".").r(3, 41, 10, 4, ".").r(13, 42, 15, 2, ".").r(28, 42, 5, 2, "a").r(9, 10, 2, 1, "_").r(5, 3, 9, 7, ".").r(14, 5, 2, 2, ".").r(16, 5, 18, 2, "a").r(34, 2, 2, 5, "a");
  [[17.4, 4.3], [22, 4.3], [26.6, 4.3], [31.4, 4.7]].forEach(([y, d], i) => th("sand", "stone" + i, "pillar", 19, y, "A standing stone", { size: [1.5, d, 6], colour: stone })); th("sand", "chainsand", "chain", 17.8, 31.4, "The last chain", { size: [.8, .8, 3], colour: bronze }); th("sand", "mouth", "gate", 7, 38.3, "An arch carved as a lizard's open mouth", { size: [2, .5, .3], colour: stone }); th("sand", "gate", "gate", 10, 10.4, "The bronze gate", { size: [2, .4, 3], colour: bronze }); th("sand", "chest", "chest", 6.6, 4.4, "The temple's chest", { size: [1.5, .8, .8] }); th("sand", "staff", "statue", 10, 4, "The last warden, with the staff and the shield", { size: [1, 1, 2], colour: "#8a6a4a" });

  const H = { h: -11, see: true }, a = { say: "steps" }, hall = { ".": {}, H, a, l: { h: .01 }, w: { h: .01 }, j: { h: .5 }, q: { h: 4.5 }, p: { h: .8 }, b: { h: .02 }, k: { h: 1.2 }, t: { h: 4 }, f: { h: 4.01 } }, room = (id, name, x, y, w, h) => ({ id, name, x, y, w, h });
  const lizard = (id, map, x, y, o) => ({ id, map, at: [x, y], face: "S", name: "A giant lizard", look: "A giant lizard.", state: "sleep", life: 130, speed: 5, size: [1.2, 4.1, 1], ...o });
  Paper.dungeon({
    id: "spire", name: "Sunstone Spire", kind: "Small puzzle dungeon", band: "D3", intro: "", truth: "", start: { map: "top", at: [20, 26], face: "N" }, things: T,
    maps: {
      top: { name: "The top step", light: "day", ceil: 20, tiles: top.text(), legend: { "~": { h: -9, pool: "sea", deep: 1 }, s: { h: -1, pool: "sea" }, 0: { h: .3, say: "steps" }, 1: { h: 1.2, say: "steps" }, 2: { h: 2 }, e: { h: 2, say: "steps" }, a }, pools: [{ id: "sea", level: 0 }], rooms: [room("top", "The top step", 0, 0, 40, 36)] },
      high: { name: "The high gallery", light: "day", ceil: 5, tiles: high.text(), legend: hall, rooms: [room("high", "The high gallery", 0, 0, 37, 38)] },
      mid: { name: "The middle floor", light: "day", ceil: 4, tiles: mid.text(), legend: hall, rooms: [room("walk", "The warden's walk", 39, 26, 27, 30), room("door", "The two doors", 30, 10, 9, 22), room("chain", "The third chain's room", 32, 0, 9, 10)] },
      garden: { name: "The sunken garden", light: "dim", ceil: 4, tiles: garden.text(), legend: hall, rooms: [room("garden", "The sunken garden", 0, 0, 34, 25), room("cell", "The wardens' cell", 0, 25, 28, 17)] },
      low: { name: "The low gallery", light: "day", ceil: 4, tiles: low.text(), legend: hall, rooms: [room("low", "The low gallery", 0, 0, 45, 42)] },
      sand: { name: "The sand", light: "day", ceil: 30, tiles: sand.text(), legend: { ...hall, "_": { h: 0 } }, rooms: [room("sand", "The sand", 0, 10, 40, 40), room("prize", "The temple's room", 0, 0, 40, 10)] }
    },
    foes: [
      { id: "diver1", map: "top", at: [18, 20.5], face: "N", name: "A diver from Bell Station", state: "stand", friend: true, life: 100, speed: 4 },
      { id: "diver2", map: "top", at: [22, 20.5], face: "N", name: "A diver from Bell Station", state: "stand", friend: true, life: 100, speed: 4 },
      lizard("first", "high", 32.3, 29.8, { face: "N", size: [1.8, 2, 1] }),
      { id: "warden", map: "mid", at: [53.5, 27.8], face: "N", name: "The dead warden", state: "patrol", life: 170, speed: 3, pace: 1.1, patrol: [{ at: [53.5, 27.8], wait: 4, face: "N" }, { at: [53.5, 48.5], wait: 3, face: "S" }] },
      lizard("third", "garden", 22, 9.8, { face: "S", size: [1.2, 4, 1] }),
      { id: "sunfed", map: "sand", at: [28, 23], face: "S", name: "The Sunfed", look: "The largest lizard.", state: "sleep", life: 1380, speed: 5, size: [2.5, 9, 2.3] }
    ]
  });
})();
