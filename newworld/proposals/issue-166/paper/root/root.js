/* Bled Root's squares, creatures and things, for the map on the review page. The maps are painted here from their shapes: a wide round brush along the
   worm's road, circles for the hollows and boxes for the rest. One square is a metre. Heights are metres from the river bank. The maps all fit in one
   building: OFF says where each one's corner is, counted from the corner of the round road's map. road.svg (make_plan.js) draws the worm's whole road on one sheet. */
var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
(() => {
"use strict";
const CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789" + Array.from({ length: 120 }, (_, i) => String.fromCharCode(0x391 + i)).filter(c => /\p{L}/u.test(c)).join("");
/* a sheet of rock to cut floors out of: h is a height, or what the height is at a square */
const sheet = (w, d, name, more) => {
  const q = Array.from({ length: d }, () => Array(w).fill(null)), set = (x, y, h, as, soft) => { if (x < 1 || y < 1 || x > w - 2 || y > d - 2 || soft && q[y][x]) return; q[y][x] = { h: Math.round((typeof h === "function" ? h(x, y) : h) * 4) / 4, ...as }; };
  const S = {
    box(x, y, a, b, h, as) { for (let j = y; j < y + b; j++) for (let i = x; i < x + a; i++) set(i, j, h, as); return S; },
    round(cx, cy, rx, ry, h, as) { for (let j = Math.floor(cy - ry); j <= cy + ry; j++) for (let i = Math.floor(cx - rx); i <= cx + rx; i++) if (((i + .5 - cx) / (rx + .01)) ** 2 + ((j + .5 - cy) / (ry + .01)) ** 2 <= 1) set(i, j, h, as); return S; },
    /* a passage along points [x, y, height]; what's cut already is left alone */
    way(pts, r, as, over) { for (let k = 1; k < pts.length; k++) { const a = pts[k - 1], b = pts[k], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) * 3); for (let t = 0; t <= n; t++) { const u = t / n, x = a[0] + (b[0] - a[0]) * u, y = a[1] + (b[1] - a[1]) * u, h = a[2] + (b[2] - a[2]) * u; for (let j = Math.floor(y - r); j <= y + r; j++) for (let i = Math.floor(x - r); i <= x + r; i++) if (Math.hypot(i + .5 - x, j + .5 - y) <= r) set(i, j, h, as, !over); } } return S; },
    rock(x, y, a, b) { for (let j = y; j < y + b; j++) for (let i = x; i < x + a; i++) if (q[j] && i < w) q[j][i] = null; return S; },
    map() { const L = {}, by = {}; let n = 0; const tiles = q.map(r => r.map(c => { if (!c) return "#"; const k = JSON.stringify(c); if (!(k in by)) { if (n >= CH.length) throw Error(name + ": too many heights"); by[k] = CH[n++]; L[by[k]] = c; } return by[k]; }).join("")).join("\n"); return { name, light: .1, ceil: 4, legend: L, tiles, ...more }; }
  };
  return S;
};

/* the round road: most of a ring, from the place at its foot where the worm turns round (0) to the keeper's hall at its top (ROAD metres) */
const OFF = { bank: [-18, 4], road: [0, 0], homes: [32, 26], deep: [88, 20], old: [46, 0], knot: [98, 60] };
const ring = a => [60 + 46 * Math.cos(a * Math.PI / 180), 44 + 32 * Math.sin(a * Math.PI / 180)], turns = [0]; for (let a = 184; a > -125; a--) { const p = ring(a), b = ring(a - 1); turns.push(turns[turns.length - 1] + Math.hypot(b[0] - p[0], b[1] - p[1])); }
const ROAD = turns[turns.length - 1], angle = s => { let i = 0; while (i < turns.length - 2 && turns[i + 1] < s) i++; return 184 - i - (s - turns[i]) / (turns[i + 1] - turns[i]); }, high = s => -12 + 4.5 * s / ROAD;
/* a spot that's so far along the road, and so far to the side of it: outwards is more than 0 */
const along = (s, o) => { const a = angle(s) * Math.PI / 180, p = ring(angle(s)), nx = Math.cos(a) / 46, ny = Math.sin(a) / 32, n = Math.hypot(nx, ny); return [p[0] + nx / n * (o || 0), p[1] + ny / n * (o || 0)]; }, sq = (s, o) => along(s, o).map(Math.floor);
const HOLLOWS = { empty: [34, 7, 3, 0], shallow: [62, 3.4, 0, 0], green: [88, -7.5, 3, -2], crack: [118, 6, 2.5, 1], taken: [148, -7, 1.9, 0], wire: [178, 7.5, 2.4, 0] };

const bank = sheet(64, 50, "The river bank", { light: 1, ceil: 30, pools: [{ id: "river", level: -1.5 }] }).box(4, 17, 56, 21, 0).round(33, 23, 7, 14, 9).box(25, 11, 16, 10, 9).round(32, 20, 1.6, 1.6, 8).box(4, 36, 56, 12, -4, { pool: "river" }).box(27, 36, 12, 3, -.5).round(12, 41, 3, 2.5, .5).box(4, 11, 21, 6, 0).rock(4, 11, 7, 5);

const road = sheet(118, 92, "The round road"); { const pts = []; for (let s = 0; s <= ROAD; s += 2) pts.push([...along(s), high(s)]); road.way(pts, 1.9); for (const [s, o, r, dip] of Object.values(HOLLOWS)) { if (Math.abs(o) > 5) { const c = along(s, o), h = high(s) + dip; road.way([[...along(s), high(s)], [...along(s, o * .45), high(s) + dip / 2], [...c, h]], 1.2).round(c[0], c[1], r, r, h); } else { const c = along(s, 2.4); road.round(c[0], c[1], 1.7, 1.7, high(s)); } } }
/* the foot, where it turns round, and the smooth slope that goes on from there to the benches. The keeper's hall has the road right across it */
{ const e = along(34, 14), h = high(34); road.round(14, 38, 4.6, 4.6, -12).way([[18, 38, -12], [20, 38.5, -11.5], [25, 39.5, -8.5]], 1.9); road.round(34, 18, 8.5, 7.5, -7).way([[...along(ROAD - 14), high(ROAD - 14)], [39, 17, -7.5], [28.5, 19, -7.5]], 1.9, {}, 1).way([[32, 23, -7], [24, 25.5, -4.75], [22, 25.8, -4.75], [18, 26, -2]], 1.1).round(13.5, 26, 5, 5, -2).way([[11, 28.5, -2], [9.8, 31, -4.25], [8, 34, -5.25], [6, 38, -7.5], [5, 42, -8.5], [7, 50, -10.25], [14.5, 53, -11.5]], 1.3).way([[37, 24, -7], [38, 31, -8.5]], 1.1).way([[...along(34, 7), h], [...e, h]], .9).round(e[0], e[1], 2.6, 2.6, h); }

const homes = sheet(54, 42, "The gatherers' homes").way([[1, 14, -16], [6, 14, -19.5], [46, 14, -19.5], [51, 14, -16]], 2).box(20, 16, 18, 9, -18.25).way([[25.6, 12, -19.5], [25.6, 3, -20.5]], 1.8).round(12, 28, 7, 6, -18).way([[9, 18, -13.25], [3, 21, -14.5], [2.6, 31, -17.75], [6, 31.5, -18]], 1.1).way([[15, 24, -18], [20, 20.8, -18.25]], 1.3).box(24, 31, 14, 8, -18).way([[18, 31, -18], [25, 34, -18]], 1.1).way([[27, 31, -18], [23, 27.5, -18.25], [22.6, 25, -18.25]], 1.1);

const deep = sheet(76, 52, "The deep root", { pools: [{ id: "dip", level: -27.25 }] });
deep.way([[1, 20, -24], [5, 20, -27.5], [14, 20, -27.5], [18, 13, -27.5], [24, 6, -27.5], [30, 5, -27.5], [36, 4, -22], [44, 4, -22], [50, 4, -27.5], [62, 4, -27.25], [66, 8, -27], [66, 14, -27]], 2).box(6, 23, 13, 5, -26.5);
deep.round(31, 18, 10, 6, -31.5, { pool: "dip" }).way([[19, 25, -26.5], [20.5, 22, -27], [24, 20, -28.5]], 1.5, { pool: "dip" }, 1).way([[37, 18, -29], [42, 17.5, -27]], 1.5, { pool: "dip" }, 1).way([[18, 25.5, -26.5], [20.5, 22.5, -26.75]], 1.3, {}, 1).way([[41.5, 17.5, -27], [45, 17, -27], [49, 14.5, -27], [53.4, 15, -27], [53.4, 19, -27]], 1.1, {}, 1);
deep.way([[20, 22, -26.5], [20, 15, -26.25], [24, 11.4, -26.25], [38, 11.4, -26.25], [42, 14, -26.75], [43, 16, -27]], .8).box(51, 18, 4, 6, -27).box(56, 14, 18, 15, -27).box(55, 21, 1, 2, -27);
deep.way([[56, 26.6, -27], [43, 26.6, -27], [39, 28, -23], [35, 31, -23], [31.5, 35, -27.5], [31, 41, -28], [20, 43, -27.75], [8, 39, -27.5], [3, 31, -27.5], [3, 23, -27.5], [6, 20, -27.5]], 1.9).way([[49.7, 27, -27], [49.7, 34, -28]], 1.1).round(50, 41, 9.5, 7.5, -28).way([[41, 41, -28], [31, 41, -28]], 1.9).way([[28, 23, -31.5], [27, 29, -34]], 1.3);

const old = sheet(112, 62, "The old road", { light: .3, pools: [] }); { const G = pts => pts.map(([x, y, h]) => [x - 46, y, h]);
old.way(G([[57.6, 29, -20.5], [57.6, 27, -20.5]]), 1.9).round(57.6 - 46, 26.5, 3.4, 3.4, -20.5).way(G([[57.6, 24, -20.5], [57.6, 20, -21.5]]), 1.2).box(50 - 46, 6, 16, 14, -21.5).way(G([[65.5, 11, -21.5], [70, 10, -23], [80, 8, -27], [96, 5.5, -34], [106, 7, -38]]), 1.9).way(G([[77, 7, -25.75], [77, 3.5, -25.75]]), 1.1).round(77 - 46, 3.2, 2, 2, -25.75).way(G([[106, 7, -38], [108, 13, -39.5], [112, 16.2, -40]]), 1.2);
old.box(112 - 46, 14, 13, 8, -40).box(112 - 46, 22, 13, 9, -62).box(112 - 46, 31, 13, 6, -40).way(G([[117.5, 46, -40], [117.5, 54, -40], [122, 58, -40], [143, 58, -40], [145, 52, -40]]), 1.2).box(129 - 46, 43, 18, 10, -40).box(128 - 46, 46, 1, 2, -40).round(123.6 - 46, 47, 3.6, 3.2, -41).way(G([[123.6, 49, -41], [123.6, 53, -42.5]]), 1.3);
old.way(G([[112, 33.5, -40], [104, 35, -39.25], [104, 45, -37], [113, 48.5, -34.5]]), 1.2);
/* the worm's own road: down from the third way, then a round that goes over the gap and past the green door, with a branch down to the heart */
old.way(G([[60, 26, -20.5], [61.5, 26, -20], [66, 26, -15.5], [74, 24, -25], [88, 19.5, -37], [99, 16, -43.75], [106, 13, -43.75], [113, 10, -43.75]]), 1.9).way(G([[115.4, 13.9, -43.75], [115.4, 9, -43.75], [130, 6, -43.75], [149, 8, -43], [155, 16, -42], [155, 28, -42], [155, 36, -37], [151, 41, -37], [146, 41, -41.25], [128, 41, -41.25], [119, 41, -43.5], [115.4, 37, -43.75]]), 1.9).way(G([[152, 41, -37], [155, 48, -42.5], [154, 60, -47]]), 1.9);
/* the way on from the far ledge goes over the top of the worm's road, and so does the end of the gallery */
old.way(G([[121.6, 36, -40], [121.5, 38, -39.25], [120.5, 41, -38.5], [119, 44, -39.25], [117.5, 46, -40]]), 1.2).way(G([[106, 7, -38], [108, 13, -39.5], [112, 16.2, -40]]), 1.2); }

const knot = sheet(60, 61, "The knot").round(25, 27, 17, 15, -50).way([[25.6, 1, -46], [22, 5, -47.5], [29, 9, -49], [25.6, 13, -50]], 1.5, {}, 1).way([[25, 41, -50], [25, 46, -50]], 1.1).round(25, 47, 4.5, 3, -50).way([[21, 48, -50], [17, 49, -50]], 1.1).box(8, 47, 10, 6, -50).way([[56, 1, -47], [55, 12, -50], [47.5, 22, -51.25], [46, 34, -51.25], [44, 42, -46], [39, 49, -46], [33, 55, -51.25], [20, 55.5, -51.25], [2, 55.5, -51.25]], 2).way([[42, 27, -50], [46, 27, -51.25]], 1.9);
for (const [x, y] of [[17, 22], [30, 17], [17, 32], [30, 37]]) knot.round(x, y, 1.6, 1.6, -41);

const P = (map, kind, id, at, more) => ({ id, kind, map, at, name: id, ...more }), F = (map, id, at, name, more) => ({ id, map, at, name, look: name, truth: name, life: 2, ...more });
const run = [{ at: [14, 38], wait: 4 }]; for (let s = 2; s < ROAD - 12; s += 12) run.push({ at: sq(s) }); run.push({ at: [30, 18], wait: 4 }); for (let i = run.length - 2; i > 0; i--) run.push({ at: run[i].at });
const there = pts => [...pts, ...pts.slice(1, -1).reverse().map(({ at }) => ({ at }))];
/* the worms below the round road go straight from point to point (fly), because the humps are too steep for the page's own walking */
const WORM = { size: [2.4, 14, 2.4], pace: 14, speed: 14, life: 99, face: "E" }, SAP = "#d9a12e", WOOD = "#7a5c3c", bowl = (map, id, at) => P(map, "cyl", id, at, { size: [1.2, 1.2, 1], colour: SAP }), dry = (map, id, at) => P(map, "cyl", id, at, { size: [1.2, 1.2, 1], colour: "#9a5f3c" }), o = (x, y) => [x - 46, y];
Paper.dungeon({
  id: "root", name: "Bled Root", kind: "Major", band: "D5", intro: "A dying root on a river bank.", truth: "The worm goes to fresh sap, and fresh sap holds fast whatever stands in it.",
  start: { map: "bank", at: [58, 30], face: "W" }, items: {}, vars: {},
  road: { length: ROAD, along, hollows: HOLLOWS }, off: OFF,
  maps: { bank: bank.map(), road: road.map(), homes: homes.map(), deep: deep.map(), old: old.map(), knot: knot.map() },
  things: [
    P("bank", "table", "bankbench", [7, 18], { size: [4, 1, .5], colour: WOOD }), bowl("bank", "bowl4", [11, 17]), P("bank", "box", "hide1", [50, 27], { size: [4, 3, 2], solid: 1, colour: "#a07d52" }), P("bank", "box", "hide2", [43, 33], { size: [4, 3, 2], solid: 1, colour: "#a07d52" }), P("bank", "box", "wire0", [31, 37], { size: [.2, 2.6, .3], colour: "#4d3a24" }), P("bank", "door", "foot", [26, 25], { turn: 90 }),
    P("road", "bed", "bedroll", [30, 23]), P("road", "door", "keepers", [18, 25], { turn: 90 }), P("road", "door", "stairdoor", [37, 26], { turn: 0 }), bowl("road", "bowl0", [27, 19]), bowl("road", "bowl3", [14, 36]), P("road", "box", "handle1", [33, 25], { size: [.6, .6, 1], colour: WOOD }), P("road", "box", "handle2", [33, 11], { size: [.6, .6, 1], colour: WOOD }), P("road", "box", "wire1", sq(178, 4), { size: [2, .2, .3], colour: "#4d3a24" }), P("road", "box", "cart", sq(149, -3), { size: [1.5, 1.5, 1], colour: WOOD }), P("road", "chest", "store", sq(34, 15)),
    ...[[9, 26], [15, 30]].map((a, i) => P("homes", "fire", "hearth" + i, a, { colour: "#6b6257" })), ...[27, 31, 35].map((x, i) => P("homes", "bed", "hammock" + i, [x, 37])),
    ...[23, 27, 31].map((x, i) => P("homes", "table", "bench" + i, [x, 19], { size: [3, .7, .5], colour: WOOD })), bowl("homes", "bowl1", [34, 16]), P("homes", "box", "break1", [19, 20], { size: [.8, 3, 3], solid: 1, colour: "#5d4a35" }), P("homes", "box", "plug", [25, 11], { size: [3.6, 1, 3], solid: 1, colour: "#1d1510" }), P("homes", "box", "fallen", [23, 26], { size: [2.4, 1.4, 2], solid: 1, colour: "#8d8069" }),
    P("deep", "table", "bench4", [10, 24], { size: [4, .7, .5], colour: WOOD }), bowl("deep", "bowl2", [14, 23]), P("deep", "box", "clay", [55, 26], { size: [.8, 3.6, 3], solid: 1, colour: "#a1845c" }), P("deep", "box", "wall", [40, 41], { size: [.8, 4, 3], solid: 1, colour: "#5d4a35" }), P("deep", "altar", "shrine", [73, 21], { turn: 90 }), bowl("deep", "drip3", [55, 45]), P("deep", "box", "rotten", [30, 11], { size: [3, 1, .2], colour: "#3d3226" }),
    bowl("old", "drip4", o(53, 17)), bowl("old", "drip5", o(103, 8)), P("old", "door", "shutdoor", o(107, 9)), bowl("old", "drip6", o(123, 16)), P("old", "box", "bridge", o(115, 20), { size: [2.8, .9, 2.3], solid: 1, colour: "#a39c86" }), ...[[120, 24], [120, 28]].map((a, i) => P("old", "cyl", "stump" + i, o(...a), { size: [1.5, 1.5, 9], solid: 1, colour: "#7f7a68" })), P("old", "cyl", "post", o(115, 28), { size: [1.9, 1.9, 9], solid: 1, colour: "#c9bf9f" }), bowl("old", "bowl5", o(141, 43)), P("old", "door", "green", o(128, 46), { turn: 90, colour: "#4a6b4c" }), P("old", "bed", "bedroll2", o(131, 50)),
    P("knot", "door", "small", [24, 43], { turn: 0 }), P("knot", "box", "hole", [43, 27], { size: [.8, 4, 3], solid: 1, colour: "#1d1510" }), ...[[12, 20], [37, 21], [36, 34], [14, 35]].map((a, i) => P("knot", "cyl", "cup" + i, a, { size: [.9, .9, .5], colour: "#9a5f3c" })), bowl("knot", "drip7", [15, 16]), bowl("knot", "drip8", [33, 40]), dry("knot", "bowl9", [16, 53]), P("knot", "chest", "chest", [27, 48]), P("knot", "table", "bench5", [12, 50], { size: [4, .7, .5], colour: WOOD })
  ],
  foes: [
    F("bank", "archer", [33, 30], "The zealot with the bow on top of the root", { face: "S" }), F("bank", "waiter", [47, 27], "The zealot behind the nearer shelter", { face: "E" }), F("bank", "spear", [29, 37], "The zealot with the spear under the root", { face: "E" }), F("bank", "fisher", [12, 41], "The zealot with the bow on the rock", { face: "NE" }),
    F("road", "worm", [14, 38], "The rootworm", { ...WORM, patrol: run }), F("road", "ooze", sq(88, -9.5), "The voriplasm in the hollow", { size: [3, 3, 1] }), F("road", "legs", sq(118, 7), "The centipede in the wall", { size: [1.5, 4, 1] }), F("road", "hider", sq(148, -7), "The zealot with the shield", { face: "E" }), F("road", "keeper", [33, 23], "The keeper", { face: "N", life: 4 }),
    F("homes", "worm2", [3, 14], "The rootworm", { ...WORM, fly: .01, patrol: there([{ at: [3, 14], wait: 12 }, { at: [18, 14] }, { at: [33, 14], wait: 8 }, { at: [42, 14] }, { at: [49, 14], wait: 30 }]) }),
    ...[[25, 17], [32, 15], [29, 21], [37, 19]].map((a, i) => F("deep", "leech" + i, a, "A giant leech", { size: [1, 2.5, 1] })), F("deep", "worm3", [66, 7], "The rootworm", { ...WORM, fly: .01, patrol: there([{ at: [66, 11], wait: 30 }, { at: [65, 6] }, { at: [61, 4] }, { at: [36, 4] }, { at: [30, 5] }, { at: [24, 6] }, { at: [18, 13] }, { at: [14, 19] }, { at: [12, 20], wait: 8 }, { at: [3, 20], wait: 25 }]) }), F("deep", "dreugh", [50, 43], "The dreugh", { size: [3, 3, 3.5], life: 4, face: "N" }),
    F("old", "hunter", o(77, 3), "The voriplasm that follows you", { size: [3, 3, 1], life: 4 }), F("old", "bowman", o(123, 33), "The zealot with the bow across the gap", { face: "N" }), F("old", "worm4", o(155, 30), "The rootworm", { ...WORM, fly: .01, patrol: [{ at: o(155, 30) }, { at: o(155, 17) }, { at: o(149, 8) }, { at: o(131, 6) }, { at: o(116, 9) }, { at: o(115, 18) }, { at: o(115, 36) }, { at: o(119, 41) }, { at: o(140, 41), wait: 7 }, { at: o(150, 41) }, { at: o(154, 37) }] }),
    F("knot", "listens", [27, 26], "Listens-Below", { size: [4, 5, 4], life: 18, face: "N" }), F("knot", "worm5", [46, 27], "The rootworm", { ...WORM, fly: .01, patrol: [{ at: [46, 27], wait: 5 }, { at: [47, 23] }, { at: [46, 31] }] })
  ]
});
})();
