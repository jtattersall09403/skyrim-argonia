var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
/* Sunstone Spire: the plan of every floor, where everybody is, and the rounds they walk. One square is a metre, x east, y south.
   All the floors are square galleries round one hollow, 24 by 24, which is under the same spot of the top step all the way down. "H" is the hollow. */
(function () {
  const grid = (w, h, c) => { const g = Array.from({ length: h }, () => Array(w).fill(c)); g.r = (x, y, w, h, c) => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) g[j][i] = c; return g; }; g.text = () => "\n" + g.map(r => r.join("")).join("\n"); return g; };
  const T = [], th = (map, id, kind, x, y, name, o) => T.push({ id, map, kind, at: [x, y], name, ...o }), bronze = "#a8742f", stone = "#8a8272";

  /* the top step, waist-deep in the sea, with a low stone house over the two stairs */
  const top = grid(40, 34, "~"); top.r(9, 5, 22, 22, "s").r(17, 7, 11, 5, "#").r(19, 9, 2, 3, "a").r(25, 9, 2, 3, "a");
  for (const [i, x, y] of [[1, 12, 9], [2, 28, 9], [3, 12, 24], [4, 28, 24]]) th("top", "post" + i, "pillar", x - .1, y, "A carved post", { size: [1.1, 1.1, 5], colour: stone });
  th("top", "altar", "altar", 20, 15, "The altar", { size: [3, 1.4, 1.1], colour: stone }); th("top", "indoor", "door", 20, 11.8, "The door", { size: [2, .5, 2.4], colour: bronze }); th("top", "outdoor", "door", 26, 11.8, "The door that opens from inside", { size: [2, .5, 2.4], colour: bronze });

  /* the high gallery: the north side and the east side of the hollow. "v" is a slot in the wall that the light comes through. */
  const high = grid(37, 39, "#"); high.r(6, 6, 24, 24, "H").r(1, 2, 33, 4, ".").r(30, 2, 4, 29, ".").r(31, 31, 2, 2, ".").r(28, 33, 6, 4, ".").r(27, 34, 1, 2, ".").r(20, 34, 7, 2, "a").r(28, 30, 1, 3, "v").r(1, 0, 3, 2, "a");
  [[8, 5], [14, 5], [20, 5], [26, 5]].forEach(([x, y], i) => th("high", "pn" + i, "pillar", x, y + .2, "A pillar", { size: [1.6, 1.4, 5], colour: stone })); [[30, 10, 1.6], [30, 15.5, 1.6], [30, 21, 1.6], [30, 27, 2.2]].forEach(([x, y, d], i) => th("high", "pe" + i, "pillar", x + .7, y, "A pillar", { size: [1.4, d, 5], colour: stone }));
  th("high", "chainhigh", "chain", 33.5, 30.1, "The first chain", { size: [.8, .8, 3], colour: bronze }); th("high", "doorhigh", "door", 32, 31.3, "The bronze door with a glass eye", { size: [2, .5, 2.4], colour: bronze }); th("high", "chaindown", "chain", 33.3, 35, "The second chain", { size: [.8, .8, 3], colour: bronze }); th("high", "blackeye", "cyl", 30.4, 34, "A black eye", { size: [.8, .8, .1], colour: "#14130f" }); th("high", "doorblack", "door", 27.4, 35, "The bronze door with a black eye", { size: [.5, 2, 2.4], colour: bronze }); th("high", "burnt1", "bones", 4.6, 4.4, "A burnt diver", { size: [1.7, .7, .3] }); th("high", "burnt2", "bones", 31.6, 25, "A burnt diver", { size: [.7, 1.7, .3] });

  /* the middle floor: the warden's walk runs from the south straight towards the sun stone, and the long passage runs away from it to the west, four metres higher */
  const mid = grid(66, 56, "#"); mid.r(42, 2, 24, 24, "H").r(52, 26, 3, 1, "w").r(52, 27, 3, 25, "l").r(55, 49, 1, 2, ".").r(56, 48, 5, 4, ".").r(61, 49, 4, 2, "a").r(51, 30, 1, 2, ".").r(48, 29, 3, 4, ".").r(38, 30, 10, 2, "a").r(36, 16, 2, 16, "t").r(34, 12, 4, 4, "t").r(39, 10, 3, 2, "f").r(15, 10, 24, 2, "f").r(14, 10, 1, 2, "t").r(11, 9, 3, 4, "t").r(11, 13, 2, 3, "a");
  th("mid", "bars", "gate", 53.5, 26.6, "Bronze bars", { size: [3, .35, 6], colour: bronze }); th("mid", "barw", "gate", 39.5, 11, "Bronze bars", { size: [.35, 2, 4], colour: bronze }); th("mid", "walkdoor", "door", 51.5, 31, "The side door", { size: [.4, 2, 2.4], colour: stone }); th("mid", "burnt3", "bones", 53, 42.5, "Somebody who ran for it", { size: [.7, 1.7, .3] });
  th("mid", "rack", "altar", 36, 15.5, "The rack with the tall shield", { size: [2, .7, 2.5], colour: bronze }); th("mid", "slab", "door", 14.5, 11, "The bronze door that drops", { size: [.5, 2, 2.4], colour: bronze }); th("mid", "chainmid", "chain", 11.6, 9.6, "The chain", { size: [.8, .8, 3], colour: bronze });

  /* the sunken garden and the wardens' cell. The hollow is beyond the garden's east wall, and the light comes in by three openings in it. */
  const garden = grid(34, 36, "#"); garden.r(1, 3, 3, 9, ".").r(1, 12, 2, 2, "a").r(1, 3, 13, 2, ".").r(11, 4, 2, 2, ".").r(10, 6, 16, 14, ".").r(29, 4, 5, 24, "H").r(26, 9, 3, 3, "v").r(26, 13, 3, 1, "v").r(26, 16, 3, 1, "v").r(24, 12, 1, 3, "p").r(14, 17, 4, 1, "p").r(19, 8, 4, 4, "b").r(15, 12, 3, 3, "b").r(22, 17, 1, 1, "b").r(11, 20, 2, 3, ".").r(6, 23, 10, 7, ".").r(13, 30, 2, 3, "a");
  th("garden", "leverbed", "lever", 10.3, 7.7, "The lever for the bed", { size: [.8, .8, 1.3], colour: bronze }); th("garden", "levermid", "lever", 16.5, 13.5, "The lever for the middle light", { size: [.7, .7, 1.3], colour: bronze }); th("garden", "eye", "cyl", 22.5, 17.5, "The black eye", { size: [.9, .9, .1], colour: "#14130f" }); th("garden", "gardendoor", "door", 12, 20.4, "The bronze door", { size: [2, .5, 2.3], colour: bronze });
  th("garden", "gap", "cyl", 24.6, 7.2, "A gap in the wall", { size: [1.4, 1.4, .1], colour: "#14130f" }); [[24, 13, 1, 3], [15.5, 17, 4, 1]].forEach(([x, y, w, h], i) => th("garden", "plants" + i, "table", x, y, "A bed of plants", { size: [w, h, .8], colour: "#6d7d4a" })); th("garden", "cot", "bed", 7, 25, "A bed", { size: [1, 2, .5] }); th("garden", "bowls", "pot", 14.6, 24, "Clay bowls", { size: [1, .8, .3] }); th("garden", "drycell", "bones", 11, 28.8, "A dead warden", { size: [1.7, .7, .3] });

  /* the low gallery: one long side of the hollow, with a chest-high wall along the edge */
  const low = grid(45, 44, "#"); low.r(14, 6, 24, 24, "H").r(3, 30, 8, 8, ".").r(4, 28, 2, 2, "a").r(11, 32, 1, 2, ".").r(12, 30, 27, 1, "k").r(12, 31, 27, 4, ".").r(39, 32, 1, 2, ".").r(40, 31, 4, 4, ".").r(41, 35, 2, 5, "a");
  th("low", "chainlow", "chain", 8, 36.4, "The chain", { size: [.8, .8, 3], colour: bronze }); [16, 19.5, 23, 27, 31, 34.5].forEach((x, i) => th("low", "dry" + i, "bones", x, 31.5, "A dead warden, sitting", { size: [.8, .8, .9] }));

  /* the sand at the bottom of the hollow, the room before it, the temple's room and the stair out */
  const sand = grid(37, 48, "#"); sand.r(4, 10, 24, 24, "_").r(11, 34, 2, 3, ".").r(8, 37, 10, 4, ".").r(18, 38, 9, 2, ".").r(27, 38, 4, 2, "a").r(15, 9, 2, 1, "_").r(11, 3, 9, 6, ".").r(20, 5, 2, 2, ".").r(22, 5, 10, 2, "a").r(30, 2, 2, 3, "a");
  [13.4, 18.6, 23.8, 30.8].forEach((y, i) => th("sand", "stone" + i, "pillar", 16, y, "A standing stone", { size: [1.5, i > 2 ? 5.4 : 3.6, 6], colour: stone })); th("sand", "chainsand", "chain", 16, 27.6, "The chain", { size: [.9, .9, 3], colour: bronze }); th("sand", "sanddoor", "door", 12, 34.4, "The bronze door with a black eye", { size: [2, .5, 3], colour: bronze }); th("sand", "gate", "gate", 16, 9.4, "The bronze gate", { size: [2, .4, 3], colour: bronze }); th("sand", "chest", "chest", 13, 4.4, "The temple's chest", { size: [1.5, .8, .8] }); th("sand", "staff", "statue", 16, 4, "The last warden, with the staff and the shield", { size: [1, 1, 2], colour: "#8a6a4a" });

  const H = { h: -11, see: true }, a = { say: "steps" }, hall = { ".": {}, H, a, l: { h: .01 }, w: { h: .01 }, v: { h: 2.2 }, p: { h: .8 }, b: { h: .02 }, k: { h: 1.2 }, t: { h: 4 }, f: { h: 4.01 } }, room = (id, name, x, y, w, h) => ({ id, name, x, y, w, h });
  const lizard = (id, map, x, y, o) => ({ id, map, at: [x, y], face: "S", name: "A giant lizard", look: "A giant lizard.", state: "sleep", life: 130, speed: 5, size: [1.2, 4.1, 1], ...o });
  Paper.dungeon({
    id: "spire", name: "Sunstone Spire", kind: "Small puzzle dungeon", band: "D3", intro: "", truth: "", start: { map: "top", at: [20, 24], face: "N" }, things: T,
    maps: {
      top: { name: "The top step", light: "day", ceil: 20, tiles: top.text(), legend: { "~": { h: -9, pool: "sea", deep: 1 }, s: { h: -1, pool: "sea" }, a }, pools: [{ id: "sea", level: 0 }], rooms: [room("top", "The top step", 0, 0, 40, 34)] },
      high: { name: "The high gallery", light: "day", ceil: 5, tiles: high.text(), legend: hall, rooms: [room("high", "The high gallery", 0, 0, 37, 38)] },
      mid: { name: "The middle floor", light: "day", ceil: 4, tiles: mid.text(), legend: hall, rooms: [room("walk", "The warden's walk", 39, 26, 27, 30), room("door", "The passage", 0, 0, 39, 33)] },
      garden: { name: "The sunken garden", light: "dim", ceil: 3, tiles: garden.text(), legend: hall, rooms: [room("garden", "The sunken garden", 0, 0, 34, 21), room("cell", "The wardens' cell", 0, 21, 28, 15)] },
      low: { name: "The low gallery", light: "day", ceil: 4, tiles: low.text(), legend: hall, rooms: [room("low", "The low gallery", 0, 0, 45, 42)] },
      sand: { name: "The sand", light: "day", ceil: 30, tiles: sand.text(), legend: { ...hall, "_": { h: 0 } }, rooms: [room("sand", "The sand", 0, 9, 37, 37), room("prize", "The temple's room", 0, 0, 37, 9)] }
    },
    foes: [
      { id: "diver1", map: "top", at: [18, 17.5], face: "N", name: "A diver from Bell Station", state: "stand", friend: true, life: 100, speed: 4 },
      { id: "diver2", map: "top", at: [22, 17.5], face: "N", name: "A diver from Bell Station", state: "stand", friend: true, life: 100, speed: 4 },
      lizard("first", "high", 32.3, 29.8, { face: "N", size: [1.8, 2, 1] }),
      { id: "warden", map: "mid", at: [53.5, 28.5], face: "N", name: "The dead warden", state: "patrol", life: 170, speed: 3, pace: 1.5, patrol: [{ at: [53.5, 28.5], wait: 4, face: "N" }, { at: [53.5, 48.5], wait: 3, face: "S" }] },
      lizard("third", "garden", 21, 10, { face: "S" }),
      { id: "sunfed", map: "sand", at: [23, 21], face: "S", name: "The Sunfed", look: "The largest lizard.", state: "sleep", life: 1380, speed: 5, size: [2.5, 9, 2.3] }
    ]
  });
})();
