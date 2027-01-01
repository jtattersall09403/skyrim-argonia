/* Bled Root's squares, creatures and things, for the map on the review page. The maps are painted here from their shapes: a wide round brush along the
   worm's road, circles for the hollows and boxes for the rest. One square is a metre. Heights are metres from the river bank. */
var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
(() => {
"use strict";
const CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";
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

/* the round road: most of a ring, from the bowl at its low end (0) to the keeper's bowl at its top (ROAD metres) */
const ring = a => [60 + 46 * Math.cos(a * Math.PI / 180), 44 + 32 * Math.sin(a * Math.PI / 180)], turns = [0]; for (let a = 184; a > -125; a--) { const p = ring(a), b = ring(a - 1); turns.push(turns[turns.length - 1] + Math.hypot(b[0] - p[0], b[1] - p[1])); }
const ROAD = turns[turns.length - 1], angle = s => { let i = 0; while (i < turns.length - 2 && turns[i + 1] < s) i++; return 184 - i - (s - turns[i]) / (turns[i + 1] - turns[i]); }, high = s => -8 + 5 * s / ROAD;
/* a spot that's so far along the road, and so far to the side of it: outwards is more than 0 */
const along = (s, o) => { const a = angle(s) * Math.PI / 180, p = ring(angle(s)), nx = Math.cos(a) / 46, ny = Math.sin(a) / 32, n = Math.hypot(nx, ny); return [p[0] + nx / n * (o || 0), p[1] + ny / n * (o || 0)]; }, sq = (s, o) => along(s, o).map(Math.floor);
const HOLLOWS = { empty: [34, 7, 3, 0], shallow: [62, 3.4, 0, 0], green: [88, -7.5, 3, -2], crack: [118, 6, 2.5, 1], taken: [148, -7, 1.9, 0], wire: [178, 7.5, 2.4, 0] };

const bank = sheet(64, 50, "The river bank", { light: 1, ceil: 30, pools: [{ id: "river", level: -1.5 }] }).box(4, 17, 56, 21, 0).round(33, 23, 7, 14, 9).box(25, 11, 16, 10, 9).round(32, 20, 1.6, 1.6, 8).box(4, 36, 56, 12, -4, { pool: "river" }).box(27, 36, 12, 3, -.5).round(12, 41, 3, 2.5, .5).box(4, 11, 21, 6, 0).rock(4, 11, 7, 5);

const road = sheet(118, 92, "The round road"); { const pts = []; for (let s = 0; s <= ROAD; s += 2) pts.push([...along(s), high(s)]); road.way(pts, 1.9); for (const [s, o, r, dip] of Object.values(HOLLOWS)) { if (Math.abs(o) > 5) { const c = along(s, o), h = high(s) + dip; road.way([[...along(s), high(s)], [...along(s, o * .45), high(s) + dip / 2], [...c, h]], 1.2).round(c[0], c[1], r, r, h); } else { const c = along(s, 2.4); road.round(c[0], c[1], 1.7, 1.7, high(s)); } } }
{ const k = along(ROAD - 2), e = along(34, 14), h = high(34); road.round(k[0], k[1], 8.5, 7.5, -3).way([[...along(ROAD - 12), high(ROAD - 12)], [...k, -3]], 1.9).way([[k[0] - 6, k[1] + 1, -3], [18, 24, -2]], 1.1).round(13, 26, 5.5, 5, -2).way([[9, 29, -2], [6, 33, -3], [5, 42, -5.5], [7, 50, -7.4], [14.5, 53, -7.6]], 1.3).round(k[0] + 7, k[1] - 7, 2.2, 2.2, -3.5).way([[k[0] + 3, k[1] - 3, -3], [k[0] + 7, k[1] - 7, -3.5]], 1).way([[...along(34, 7), h], [...e, h]], .9).round(e[0], e[1], 2.6, 2.6, h); }

const homes = sheet(62, 46, "The gatherers' homes").round(15, 12, 8, 7, -14).way([[4, 5, -12.5], [9, 9, -14]], 1.2).round(4, 5, 2, 2, -12.5).way([[22, 11, -14], [30, 10, -14]], 1.1).box(29, 5, 14, 10, -14).way([[40, 14, -14], [40, 23, -14.5]], 1.1).box(14, 21, 32, 7, -14.5).way([[1, 29, -16], [9, 30.5, -15.75], [18, 30, -15.5], [42, 30, -15.5], [51, 30.5, -15.75], [60, 29, -16]], 2).way([[30, 31, -15.5], [30, 42, -16.5]], 1.8).box(56, 27, 5, 5, -26).box(1, 27, 4, 5, -24).way([[15, 17, -14], [16, 23, -14.5]], 1.5);

const deep = sheet(72, 56, "The deep root", { pools: [{ id: "dip", level: -27 }] });
deep.way([[1, 16, -27], [14, 16, -27], [17, 17, -27]], 2).round(29, 21, 11, 6, -28.5, { pool: "dip" }).way([[17, 17, -27], [20, 18, -27.75]], 1.6, { pool: "dip" }).way([[38, 20, -27.75], [41, 19, -27]], 1.6, { pool: "dip" }, 1).way([[41, 19, -27], [45, 19, -27]], 1.8);
deep.box(6, 9, 13, 5, -26.5).way([[18, 12, -26.5], [23, 14, -26], [33, 14, -26], [38, 15.5, -26.5], [42, 18, -27]], .8).box(44, 11, 18, 15, -27).way([[55, 12, -27], [55, 1, -27]], 2).round(47, 28, 3, 2.5, -27).way([[55, 25, -27], [55, 32, -27.5]], 1.9).round(54, 42, 12, 10, -28).way([[44, 42, -28], [34, 42, -27.5], [20, 38, -27.25], [10, 30, -27], [8, 17, -27]], 1.9);

const old = sheet(74, 68, "The old road", { light: .5, pools: [] });
old.way([[3, 4, -17], [3, 10, -17.5], [10, 12, -18.5]], 1.9).box(9, 6, 15, 13, -18.5).way([[23, 12, -18.5], [33, 10, -21], [45, 11, -23.5], [54, 15, -25.5]], 2).round(38, 16, 2.6, 2.6, -22.5).way([[38, 11, -22.25], [38, 16, -22.5]], 1.4).way([[54, 15, -25.5], [55, 23, -27]], 1.3).way([[55, 23, -27], [50, 25, -27]], 1.2).box(37, 23, 13, 8, -27).box(37, 31, 13, 9, -45).box(37, 40, 13, 6, -27);
old.way([[49, 43, -27], [57, 42, -27], [60, 46, -27.5]], 1.2).box(53, 45, 15, 9, -27.5).way([[62, 53, -27.5], [62, 61, -28]], 1.1).round(62, 61, 2.5, 2.2, -28).way([[54, 50, -27.5], [44, 49.5, -28], [32, 49, -28]], 1.2).box(14, 44, 18, 9, -28).box(8, 53, 30, 4, -29.5).way([[15, 48, -28], [7, 48, -28.5], [5, 52, -28.5], [5, 61, -28.5]], 1).round(5, 62, 3, 3, -28.5);

const knot = sheet(58, 48, "The knot").round(25, 27, 17, 15, -42).way([[3, 27, -38], [9, 27, -39.5], [13, 27, -42]], 1.5, {}, 1).round(5, 27, 3, 4, -38).way([[25, 13, -42], [25, 7, -42]], 1.2).round(25, 7, 5, 4, -42).way([[29, 7, -42], [43, 7, -42]], 1.1).box(38, 4, 12, 5, -42).way([[46, 1, -43], [47, 11, -43], [48, 20, -43], [45, 27, -42.5], [40, 27, -42]], 2);
for (const [x, y] of [[17, 22], [30, 17], [17, 32], [30, 37]]) knot.round(x, y, 1.6, 1.6, -33);

const P = (map, kind, id, at, more) => ({ id, kind, map, at, name: id, ...more }), F = (map, id, at, name, more) => ({ id, map, at, name, look: name, truth: name, life: 2, ...more });
const run = []; for (let s = 2; s < ROAD - 3; s += 12) run.push({ at: sq(s) }); run.push({ at: sq(ROAD - 4), wait: 4 }); for (let i = run.length - 2; i > 0; i--) run.push({ at: run[i].at }); run[0].wait = 4;
const WORM = { size: [2.4, 14, 2.4], pace: 14, speed: 14, life: 99, face: "E" }, SAP = "#d9a12e", bowl = (map, id, at) => P(map, "cyl", id, at, { size: [1.2, 1.2, 1], colour: SAP });
Paper.dungeon({
  id: "root", name: "Bled Root", kind: "Major", band: "D5", intro: "A dying root on a river bank.", truth: "The worm goes to fresh sap, and fresh sap holds fast whatever stands in it.",
  start: { map: "bank", at: [58, 30], face: "W" }, items: {}, vars: {},
  road: { length: ROAD, along, hollows: HOLLOWS },
  maps: { bank: bank.map(), road: road.map(), homes: homes.map(), deep: deep.map(), old: old.map(), knot: knot.map() },
  things: [
    P("bank", "table", "bench0", [8, 18], { size: [3, .7, .5] }), bowl("bank", "bowl4", [11, 17]), P("bank", "box", "hide1", [48, 24], { size: [4, 3, 2], solid: 1, colour: "#a07d52" }), P("bank", "box", "hide2", [47, 32], { size: [4, 3, 2], solid: 1, colour: "#a07d52" }), P("bank", "box", "hide3", [17, 31], { size: [4, 3, 2], solid: 1, colour: "#a07d52" }), P("bank", "box", "wire0", [31, 37], { size: [.2, 2.6, .3], colour: "#4d3a24" }), P("bank", "door", "foot", [26, 30], { turn: 90 }),
    P("road", "bed", "bedroll", [37, 13]), P("road", "door", "keepers", [19, 23], { turn: 90 }), bowl("road", "bowl0", sq(ROAD - 1)), bowl("road", "bowl3", sq(1)), P("road", "box", "wire1", sq(178, 4), { size: [2, .2, .3], colour: "#4d3a24" }), P("road", "box", "cart", sq(149, -3), { size: [1.5, 1.5, 1], colour: "#7a5c3c" }), P("road", "chest", "store", sq(34, 15)),
    ...[[11, 9], [19, 15]].map((a, i) => P("homes", "fire", "hearth" + i, a, { colour: "#6b6257" })), ...[32, 36, 40].map((x, i) => P("homes", "bed", "hammock" + i, [x, 7])),
    ...[[18, 24], [24, 24], [36, 24]].map((a, i) => P("homes", "table", "bench" + i, a, { size: [4, .7, .5] })), bowl("homes", "bowl1", [41, 27]), P("homes", "box", "break1", [15, 19], { size: [3, .8, 3], solid: 1, colour: "#5d4a35" }), P("homes", "door", "side", [14, 24], { turn: 90 }), P("homes", "box", "plug", [30, 33], { size: [3.6, 1, 3], solid: 1, colour: "#1d1510" }),
    P("deep", "table", "bench4", [10, 11], { size: [4, .7, .5] }), bowl("deep", "bowl2", [13, 14]), P("deep", "box", "clay", [55, 26], { size: [4, .8, 3], solid: 1, colour: "#a1845c" }), P("deep", "box", "wall", [43, 42], { size: [.8, 4, 3], solid: 1, colour: "#5d4a35" }), P("deep", "altar", "shrine", [60, 18], { turn: 90 }), bowl("deep", "drip3", [60, 48]), P("deep", "box", "rotten", [28, 13], { size: [3, 1, .2], colour: "#3d3226" }),
    bowl("old", "drip4", [30, 12]), P("old", "door", "shutdoor", [55, 19]), bowl("old", "drip5", [48, 27]), P("old", "cyl", "post", [40, 38], { size: [1.5, 1.5, 9], solid: 1, colour: "#a39c86" }), bowl("old", "bowl5", [27, 51]), bowl("old", "drip6", [54, 46]), P("old", "door", "green", [13, 48], { turn: 90, colour: "#4a6b4c" }), P("old", "bed", "bedroll2", [17, 45]), ...[[56, 47], [60, 47], [64, 47], [57, 51], [65, 51]].map((a, i) => P("old", "box", "skin" + i, a, { size: [1.2, 1.2, 1.6], colour: "#c98a2e" })),
    P("knot", "door", "small", [24, 11], { turn: 0 }), P("knot", "box", "hole", [41, 27], { size: [.8, 4, 3], solid: 1, colour: "#5d4a35" }), ...[[12, 20], [37, 21], [36, 34], [14, 35]].map((a, i) => P("knot", "cyl", "cup" + i, a, { size: [.7, .7, .5], colour: "#9a5f3c" })), bowl("knot", "drip7", [22, 13]), bowl("knot", "drip8", [24, 41]), bowl("knot", "drip9", [48, 5]), P("knot", "chest", "chest", [25, 4]), P("knot", "table", "bench5", [43, 5], { size: [3, .7, .5] })
  ],
  foes: [
    F("bank", "archer", [33, 30], "The zealot with the bow on top of the root", { face: "S" }), F("bank", "waiter", [48, 27], "The zealot behind the hide flap", { face: "W" }), F("bank", "spear", [29, 37], "The zealot with the spear under the root", { face: "E" }), F("bank", "fisher", [12, 41], "The zealot with the bow on the rock", { face: "NE" }),
    F("road", "worm", sq(2), "The rootworm", { ...WORM, patrol: run }), F("road", "ooze", sq(88, -9.5), "The voriplasm in the hollow", { size: [3, 3, 1] }), F("road", "legs", sq(118, 7), "The centipede in the wall", { size: [1.5, 4, 1] }), F("road", "hider", sq(148, -7), "The zealot with the shield", { face: "E" }), F("road", "keeper", [33, 21], "The keeper", { face: "E", life: 4 }),
    F("homes", "worm2", [3, 29], "The rootworm", { ...WORM, patrol: [{ at: [2, 29], wait: 12 }, { at: [18, 30] }, { at: [34, 30], wait: 8 }, { at: [42, 30] }, { at: [58, 29], wait: 30 }, { at: [42, 30] }, { at: [34, 30], wait: 8 }, { at: [18, 30] }] }),
    ...[[23, 20], [30, 18], [27, 25], [35, 22]].map((a, i) => F("deep", "leech" + i, a, "A giant leech", { size: [1, 2.5, 1] })), F("deep", "worm3", [55, 3], "The rootworm", { ...WORM, state: "still", face: "S" }), F("deep", "dreugh", [56, 44], "The dreugh", { size: [3, 3, 3.5], life: 4, face: "N" }),
    F("old", "hunter", [38, 16], "The voriplasm that follows you", { size: [3, 3, 1], life: 4 }), F("old", "bowman", [47, 42], "The zealot with the bow across the gap", { face: "N" }), F("old", "worm5", [40, 32], "The rootworm", { ...WORM, patrol: [{ at: [40, 32], wait: 9 }, { at: [40, 36] }] }), F("old", "worm4", [10, 54], "The rootworm", { ...WORM, patrol: [{ at: [9, 54], wait: 8 }, { at: [25, 54], wait: 7 }, { at: [36, 54], wait: 8 }] }),
    F("knot", "listens", [27, 26], "Listens-Below", { size: [4, 5, 4], life: 18, face: "E" })
  ]
});
})();
