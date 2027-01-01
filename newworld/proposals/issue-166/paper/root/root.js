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

/* the round road: most of a ring, from the dark hole at its low end (0) to the keeper's bowl at its top (ROAD metres) */
const ring = a => [60 + 46 * Math.cos(a * Math.PI / 180), 44 + 32 * Math.sin(a * Math.PI / 180)], turns = [0]; for (let a = 184; a > -125; a--) { const p = ring(a), b = ring(a - 1); turns.push(turns[turns.length - 1] + Math.hypot(b[0] - p[0], b[1] - p[1])); }
const ROAD = turns[turns.length - 1], angle = s => { let i = 0; while (i < turns.length - 2 && turns[i + 1] < s) i++; return 184 - i - (s - turns[i]) / (turns[i + 1] - turns[i]); }, high = s => -8 + 5 * s / ROAD;
/* a spot that's so far along the road, and so far to the side of it: outwards is more than 0 */
const along = (s, o) => { const a = angle(s) * Math.PI / 180, p = ring(angle(s)), nx = Math.cos(a) / 46, ny = Math.sin(a) / 32, n = Math.hypot(nx, ny); return [p[0] + nx / n * (o || 0), p[1] + ny / n * (o || 0)]; }, sq = (s, o) => along(s, o).map(Math.floor);
const HOLLOWS = { empty: [34, 7], shallow: [62, 3.4], green: [88, -7.5], crack: [118, 7], taken: [148, -7.5], wire: [178, 7.5] };

const bank = sheet(64, 50, "The river bank", { light: 1, ceil: 30, pools: [{ id: "river", level: -1.5 }] }).box(4, 17, 56, 21, 0).round(33, 23, 7, 14, 9).box(25, 11, 16, 10, 9).round(32, 20, 1.6, 1.6, 8).box(4, 36, 56, 12, -4, { pool: "river" }).box(27, 36, 12, 3, -.5).round(12, 41, 3, 2.5, .5).box(4, 11, 21, 6, 0).rock(4, 11, 7, 5);

const road = sheet(118, 84, "The round road"); { const pts = []; for (let s = 0; s <= ROAD; s += 2) pts.push([...along(s), high(s)]); road.way(pts, 1.9); for (const [s, o] of Object.values(HOLLOWS)) { if (Math.abs(o) > 5) { const c = along(s, o); road.way([[...along(s), high(s)], [...c, high(s)]], 1.2).round(c[0], c[1], 3, 3, high(s)); } else { const c = along(s, 2.4); road.round(c[0], c[1], 1.7, 1.7, high(s)); } } }
{ const k = along(ROAD - 2); road.round(k[0], k[1], 8.5, 7.5, -3).way([[...along(ROAD - 12), high(ROAD - 12)], [...k, -3]], 1.9).way([[k[0] - 6, k[1] + 1, -3], [18, 24, -2]], 1.1).round(13, 26, 5.5, 5, -2).way([[9, 29, -2], [6, 33, -3], [5, 42, -5.5], [7, 50, -7.4], [14.5, 53, -7.6]], 1.3).round(k[0] + 7, k[1] - 7, 2.2, 2.2, -3.5).way([[k[0] + 3, k[1] - 3, -3], [k[0] + 7, k[1] - 7, -3.5]], 1); }

const homes = sheet(60, 40, "The gatherers' homes").round(15, 12, 8, 7, -14).way([[4, 5, -12.5], [9, 9, -14]], 1.2).round(4, 5, 2, 2, -12.5).way([[22, 11, -14], [28, 9, -14]], 1.1).box(27, 5, 13, 8, -14).way([[39, 9, -14], [46, 11, -14]], 1.1).round(48, 12, 4.5, 4.5, -14).way([[48, 16, -14], [46, 23, -14.5]], 1.1).box(16, 21, 32, 6, -14.5).way([[1, 33, -16], [12, 30, -15.75], [24, 29, -15.5], [40, 29, -15.5], [50, 31, -15.75], [59, 35, -16]], 2);

const deep = sheet(88, 74, "The deep root", { pools: [{ id: "dip", level: -27 }, { id: "sump", level: -35.5 }] });
deep.way([[1, 16, -27], [14, 16, -27], [20, 17, -27]], 2).way([[20, 17, -27.5], [28, 20, -28.25], [36, 20, -28.25]], 2, { pool: "dip" }).way([[36, 20, -27.5], [45, 19, -27]], 2).round(25, 26, 2.6, 2.6, -28.5, { pool: "dip" }).round(33, 27, 2.6, 2.6, -28.5, { pool: "dip" }).way([[25, 20, -28.25], [25, 26, -28.5]], 1.2, { pool: "dip" }).way([[33, 21, -28.25], [33, 27, -28.5]], 1.2, { pool: "dip" });
deep.box(6, 9, 13, 5, -26.5).way([[18, 12, -26.5], [22, 13.5, -26], [30, 16, -26], [38, 16, -26.5], [41, 17, -27]], .8);
deep.box(44, 11, 18, 15, -27).way([[55, 12, -27], [55, 1, -27]], 2).round(47, 28, 3, 2.5, -27).way([[55, 25, -27], [55, 32, -27.5]], 1.9).round(54, 41, 11, 10, -28).way([[45, 41, -28], [36, 40, -27.5], [26, 36, -27.25], [14, 30, -27], [9, 17, -27]], 1.7).way([[30, 38, -27.5], [26, 48, -28]], 1.2).round(25, 54, 8, 7, -28.5);
deep.way([[32, 56, -28.5], [39, 60, -28.5]], 1.2).box(38, 56, 9, 10, -28.5).box(47, 56, 8, 10, -46).box(55, 56, 7, 10, -28.5).way([[61, 61, -28.5], [64, 61, -28.5]], 1.1).box(64, 53, 13, 16, -37, { pool: "sump" }).box(64, 60, 13, 2, -28.5).round(81, 61, 4.5, 5, -28.5);

const knot = sheet(58, 48, "The knot").round(25, 27, 17, 15, -42).way([[3, 27, -38], [9, 27, -39.5], [13, 27, -42]], 1.5, {}, 1).round(5, 27, 3, 4, -38).way([[25, 13, -42], [25, 7, -42]], 1.2).round(25, 7, 5, 4, -42).way([[29, 7, -42], [43, 7, -42]], 1.1).box(38, 4, 12, 5, -42).way([[46, 1, -43], [47, 11, -43], [48, 20, -43], [45, 27, -42.5], [40, 27, -42]], 2);
for (const [x, y] of [[17, 20], [33, 20], [17, 34], [33, 34]]) knot.round(x, y, 1.6, 1.6, -33);

const P = (map, kind, id, at, more) => ({ id, kind, map, at, name: id, ...more }), F = (map, id, at, name, more) => ({ id, map, at, name, look: name, truth: name, life: 2, ...more });
const run = []; for (let s = 2; s < ROAD - 3; s += 12) run.push({ at: sq(s) }); run.push({ at: sq(ROAD - 4), wait: 3 }); for (let i = run.length - 2; i > 0; i--) run.push({ at: run[i].at }); run[0].wait = 1;
const WORM = { size: [2.4, 14, 2.4], pace: 14, speed: 14, life: 99, face: "E" };
Paper.dungeon({
  id: "root", name: "Bled Root", kind: "Major", band: "D5", intro: "A dead root on a river bank.", truth: "The worm goes to where there's fresh sap.",
  start: { map: "bank", at: [58, 30], face: "W" }, items: {}, vars: {},
  road: { length: ROAD, along, hollows: HOLLOWS },
  maps: { bank: bank.map(), road: road.map(), homes: homes.map(), deep: deep.map(), knot: knot.map() },
  things: [
    P("bank", "table", "bench0", [8, 18], { size: [3, .7, .5] }), P("bank", "box", "hide1", [48, 24], { size: [4, 3, 2], solid: 1, colour: "#a07d52" }), P("bank", "box", "hide2", [47, 32], { size: [4, 3, 2], solid: 1, colour: "#a07d52" }), P("bank", "box", "hide3", [17, 31], { size: [4, 3, 2], solid: 1, colour: "#a07d52" }), P("bank", "door", "foot", [26, 30], { turn: 90 }),
    P("road", "bed", "bedroll", [12, 23]), P("road", "door", "keepers", [19, 23], { turn: 90 }), P("road", "cyl", "bowl0", sq(ROAD - 1), { size: [1.4, 1.4, 1], colour: "#d9a12e" }),
    ...[[11, 9], [19, 15]].map((a, i) => P("homes", "fire", "hearth" + i, a, { colour: "#6b6257" })), ...[30, 34, 38].map((x, i) => P("homes", "bed", "hammock" + i, [x, 7])),
    ...[22, 28, 34].map((x, i) => P("homes", "table", "bench" + i, [x, 24], { size: [4, .7, .5] })), P("homes", "cyl", "bowl1", [41, 26], { size: [1.2, 1.2, 1], colour: "#d9a12e" }),
    P("deep", "table", "bench4", [10, 11], { size: [4, .7, .5] }), P("deep", "cyl", "bowl2", [16, 13], { size: [1, 1, 1], colour: "#d9a12e" }), P("deep", "altar", "shrine", [60, 18], { turn: 90 }), P("deep", "cyl", "basin", [55, 58], { size: [1.2, 1.2, .4], colour: "#d9a12e" }),
    P("knot", "chest", "chest", [25, 4]), P("knot", "table", "bench5", [43, 5], { size: [3, .7, .5] })
  ],
  foes: [
    F("bank", "archer", [33, 30], "The zealot with the bow on top of the root", { face: "S" }), F("bank", "waiter", [48, 27], "The zealot behind the hide flap", { face: "W", state: "hid" }), F("bank", "spear", [35, 37], "The zealot with the spear under the root", { face: "E" }), F("bank", "fisher", [12, 41], "The zealot with the bow on the rock", { face: "NE" }),
    F("road", "worm", sq(2), "The rootworm", { ...WORM, patrol: run }), F("road", "ooze", sq(HOLLOWS.green[0], -8), "The voriplasm in the hollow", { state: "hid", size: [3, 3, 1] }), F("road", "legs", sq(HOLLOWS.crack[0], 8.4), "The centipede in the crack", { state: "hid", size: [1.5, 4, 1] }), F("road", "hider", sq(HOLLOWS.taken[0], -7), "The zealot with the shield", { face: "W" }), F("road", "keeper", [33, 21], "The keeper", { face: "E", life: 4 }),
    F("homes", "worm2", [3, 32], "The rootworm", { ...WORM, patrol: [{ at: [2, 32], wait: 12 }, { at: [24, 29] }, { at: [40, 29] }, { at: [57, 34], wait: 12 }, { at: [40, 29] }, { at: [24, 29] }] }),
    ...[[23, 19], [30, 21], [25, 27], [33, 28]].map((a, i) => F("deep", "leech" + i, a, "A giant leech", { size: [1, 2.5, 1] })), F("deep", "worm3", [55, 3], "The rootworm", { ...WORM, state: "still", face: "S" }), F("deep", "pale", [56, 44], "The pale centipede", { size: [2, 7, 3], life: 4, face: "N" }), F("deep", "ooze2", [25, 54], "The great voriplasm", { size: [7, 7, 1], life: 4 }), F("deep", "last", [71, 60], "The zealot with the long spear", { face: "W" }),
    F("knot", "listens", [27, 26], "Listens-Below", { size: [4, 5, 4], life: 18, face: "E" })
  ]
});
})();
