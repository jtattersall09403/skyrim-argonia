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

  /* the high gallery: the north side and the east side of the hollow */
  const high = grid(37, 38, "#"); high.r(6, 6, 24, 24, "H").r(1, 2, 33, 4, ".").r(30, 2, 4, 29, ".").r(31, 31, 2, 2, ".").r(30, 33, 4, 2, ".").r(31, 35, 2, 2, "a").r(1, 0, 3, 2, "a");
  [[8, 5], [14, 5], [20, 5], [26, 5]].forEach(([x, y], i) => th("high", "pn" + i, "pillar", x, y + .2, "A pillar", { size: [1.6, 1.4, 5], colour: stone })); [[30, 10, 1.6], [30, 15.5, 1.6], [30, 21, 1.6], [30, 27, 3]].forEach(([x, y, d], i) => th("high", "pe" + i, "pillar", x + .7, y, "A pillar", { size: [1.4, d, 5], colour: stone }));
  th("high", "chainhigh", "chain", 33.5, 30.3, "The chain", { size: [.8, .8, 3], colour: bronze }); th("high", "doorhigh", "door", 32, 31.3, "The bronze door", { size: [2, .5, 2.4], colour: bronze });

  /* the middle floor: the warden's walk along the south side, and the passage that runs away from the hollow to the west */
  const mid = grid(60, 35, "#"); mid.r(28, 2, 24, 24, "H").r(28, 26, 24, 2, "w").r(27, 29, 26, 4, ".").r(53, 30, 1, 2, ".").r(54, 29, 4, 4, ".").r(58, 30, 2, 2, "a").r(26, 30, 1, 2, ".").r(22, 29, 4, 4, ".").r(22, 16, 2, 13, ".").r(20, 12, 4, 4, ".").r(5, 10, 20, 2, "l").r(26, 8, 2, 6, "w").r(4, 10, 1, 2, ".").r(1, 9, 3, 4, ".").r(1, 13, 2, 3, "a");
  for (let i = 0; i < 9; i++) th("mid", "bar" + i, "gate", 28.5 + i * 2.95, 28.5, "Bronze bars", { size: [2.9, .35, 4], colour: bronze }); th("mid", "barw", "gate", 25.5, 11, "Bronze bars", { size: [.35, 2, 4], colour: bronze });
  th("mid", "rack", "altar", 22, 15.5, "The rack with the tall shield", { size: [2, .7, 2.5], colour: bronze }); th("mid", "slab", "door", 4.5, 11, "The bronze door that drops", { size: [.5, 2, 2.4], colour: bronze });

  /* the sunken garden and the wardens' cell. The hollow is beyond the garden's east wall. */
  const garden = grid(34, 36, "#"); garden.r(1, 3, 3, 9, ".").r(1, 12, 2, 2, "a").r(1, 3, 13, 2, ".").r(11, 4, 2, 2, ".").r(10, 6, 16, 14, ".").r(29, 4, 5, 24, "H").r(26, 9, 3, 3, "v").r(26, 17, 3, 1, "v").r(13, 8, 2, 4, "p").r(14, 15, 4, 2, "p").r(23, 12, 2, 3, "p").r(18, 8, 5, 5, "l").r(21, 16, 2, 2, "l").r(11, 20, 2, 3, ".").r(6, 23, 10, 7, ".").r(13, 30, 2, 3, "a");
  th("garden", "gardenlever", "lever", 10.5, 13.6, "The lever", { size: [.8, .8, 1.3], colour: bronze }); th("garden", "eye", "cyl", 21.5, 16.5, "The black eye", { size: [1.1, 1.1, .1], colour: "#14130f" }); th("garden", "gardendoor", "door", 12, 20.4, "The bronze door", { size: [2, .5, 2.3], colour: bronze });
  th("garden", "cot", "bed", 7, 25, "A bed", { size: [1, 2, .5] }); th("garden", "bowls", "pot", 14.6, 24, "Clay bowls", { size: [1, .8, .3] }); th("garden", "drycell", "bones", 11, 28.8, "A dead warden", { size: [1.7, .7, .3] });

  /* the low gallery: the south, east and north sides of the hollow, with the sun under the floor */
  const low = grid(45, 42, "#"); low.r(14, 6, 24, 24, "H").r(4, 30, 7, 4, ".").r(4, 28, 2, 2, "a").r(11, 31, 1, 2, ".").r(12, 30, 30, 4, ".").r(38, 2, 4, 32, ".").r(14, 2, 28, 4, ".").r(39, 34, 2, 2, ".").r(38, 36, 4, 2, ".").r(39, 38, 2, 3, "a");
  th("low", "chainlow", "chain", 9.6, 30.6, "The chain", { size: [.8, .8, 3], colour: bronze }); th("low", "doorlow", "gate", 40, 34.4, "A doorway", { size: [2, .4, .2], colour: stone }); [[40.6, 14], [40.6, 21]].forEach(([x, y], i) => th("low", "bedlow" + i, "plant", x, y, "A bed of dead thorn", { size: [1.6, 4, .9] }));

  /* the sand at the bottom of the hollow, the room before it, the temple's room and the stair out */
  const sand = grid(37, 46, "#"); sand.r(4, 10, 24, 24, "_").r(14, 34, 4, 3, ".").r(12, 37, 8, 4, ".").r(20, 38, 9, 2, ".").r(29, 38, 3, 2, "a").r(15, 9, 2, 1, "_").r(11, 3, 9, 6, ".").r(20, 5, 2, 2, ".").r(22, 5, 10, 2, "a").r(30, 2, 2, 3, "a");
  [13.6, 18.4, 23.2, 28].forEach((y, i) => th("sand", "stone" + i, "pillar", 16, y, "A standing stone", { size: [1.4, 3.8, 5], colour: stone })); th("sand", "chainsand", "chain", 14.5, 35, "The chain", { size: [.8, .8, 3], colour: bronze }); th("sand", "gate", "gate", 16, 9.4, "The bronze gate", { size: [2, .4, 3], colour: bronze }); th("sand", "chest", "chest", 13, 4.4, "The temple's chest", { size: [1.5, .8, .8] }); th("sand", "staff", "statue", 16, 4, "The warden who holds the staff", { size: [1, 1, 2], colour: "#8a6a4a" });

  const H = { h: -11, see: true }, a = { say: "steps" }, hall = { ".": {}, H, a, l: { h: .01 }, w: { h: .01 }, v: { h: 2.2 }, p: { h: .95 } }, room = (id, name, x, y, w, h) => ({ id, name, x, y, w, h });
  const lizard = (id, map, x, y, o) => ({ id, map, at: [x, y], face: "S", name: "A giant lizard", look: "A giant lizard.", state: "sleep", life: 130, speed: 5, size: [1.2, 4.1, 1], ...o });
  Paper.dungeon({
    id: "spire", name: "Sunstone Spire", kind: "Small puzzle dungeon", band: "D3", intro: "", truth: "", start: { map: "top", at: [20, 24], face: "N" }, things: T,
    maps: {
      top: { name: "The top step", light: "day", ceil: 20, tiles: top.text(), legend: { "~": { h: -9, pool: "sea", deep: 1 }, s: { h: -1, pool: "sea" }, a }, pools: [{ id: "sea", level: 0 }], rooms: [room("top", "The top step", 0, 0, 40, 34)] },
      high: { name: "The high gallery", light: "day", ceil: 5, tiles: high.text(), legend: hall, rooms: [room("high", "The high gallery", 0, 0, 37, 38)] },
      mid: { name: "The middle floor", light: "day", ceil: 4, tiles: mid.text(), legend: hall, rooms: [room("walk", "The warden's walk", 26, 24, 34, 11), room("door", "The passage", 0, 0, 26, 24)] },
      garden: { name: "The sunken garden", light: "dim", ceil: 3, tiles: garden.text(), legend: hall, rooms: [room("garden", "The sunken garden", 0, 0, 34, 21), room("cell", "The wardens' cell", 0, 21, 28, 15)] },
      low: { name: "The low gallery", light: "day", ceil: 4, tiles: low.text(), legend: hall, rooms: [room("low", "The low gallery", 0, 0, 45, 42)] },
      sand: { name: "The sand", light: "day", ceil: 30, tiles: sand.text(), legend: { ...hall, "_": { h: 0 } }, rooms: [room("sand", "The sand", 0, 9, 37, 37), room("prize", "The temple's room", 0, 0, 37, 9)] }
    },
    foes: [
      { id: "diver1", map: "top", at: [18, 17.5], face: "N", name: "A diver from Bell Station", state: "stand", friend: true, life: 100, speed: 4 },
      { id: "diver2", map: "top", at: [22, 17.5], face: "N", name: "A diver from Bell Station", state: "stand", friend: true, life: 100, speed: 4 },
      lizard("first", "high", 32.3, 29.5, { face: "N", size: [1.8, 2, 1] }),
      { id: "warden", map: "mid", at: [30, 27], face: "N", name: "The dead warden with the shield", state: "patrol", life: 170, speed: 3, pace: 1.1, patrol: [{ at: [31, 27], wait: 3, face: "N" }, { at: [49, 27], wait: 3, face: "N" }] },
      lizard("second", "mid", 40, 31.7, { face: "E" }),
      { id: "archer", map: "mid", at: [26.8, 9], face: "W", name: "The dead warden with the bow", state: "stand", life: 170, speed: 3 },
      lizard("third", "garden", 20.4, 10.4, { face: "S" }),
      lizard("fourth", "low", 20, 3.6, { face: "E" }), lizard("fifth", "low", 30, 3.6, { face: "E" }),
      { id: "sunfed", map: "sand", at: [22, 21], face: "S", name: "The Sunfed", look: "The largest lizard.", state: "sleep", life: 1380, speed: 5, size: [2.5, 9, 2.3] }
    ]
  });
})();
