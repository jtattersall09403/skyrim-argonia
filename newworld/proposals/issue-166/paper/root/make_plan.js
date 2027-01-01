/* Writes plan.json (what the plan checker reads) and road.svg (the worm's whole road on one sheet) from root.js.
     node newworld/proposals/issue-166/paper/root/make_plan.js
   Everything is in one frame: metres from the corner of the round road's map, x to the east, y to the south, heights from the river bank. */
const fs = require("fs"), path = require("path");
globalThis.Paper = require(path.join(__dirname, "../../../../../tools/newworld/design_pages/play/core.js")); require("./root.js");
const P = Paper.dungeons.root, O = P.off, grid = {}; for (const [m, M] of Object.entries(P.maps)) grid[m] = M.tiles.split("\n").map(r => [...r].map(c => M.legend[c] || null));
/* the highest point of the roof over a square: 4 metres over the worm's road, 3 over a passage for people, and more in the halls */
const top = {
  bank: () => 30,
  road: (x, y, h) => { const e = Math.hypot((x - 60) / 46, (y - 44) / 32); return h + (Math.hypot(x - 34, y - 18) < 9 ? 5 : e < .9 || e > 1.07 ? 3 : 4); },
  homes: (x, y, h) => h + (y >= 16 ? 4.7 : 4),
  deep: (x, y, h) => h < -28.5 && y < 25 ? -22.5 : x >= 56 && y >= 14 ? -22 : x > 40 && y > 33 ? -22.5 : h + 4,
  old: (x, y, h) => { const X = x + 46; return X >= 112 && X < 125 && y >= 14 && y < 37 ? -34 : X >= 129 && y >= 43 && y < 53 && X < 147 ? -34.8 : X < 66 && y < 20 ? -16.5 : h + (h < -43 ? 3.6 : 4); },
  knot: (x, y, h) => ((x - 25) / 17.1) ** 2 + ((y - 27) / 15.1) ** 2 <= 1 ? -41 : h + 4
};
/* where one map goes on into the next, the squares of both are one passage */
const JOINS = [["the third way", "homes", [25, 5], "old", [11, 28], 5], ["the wet slope", "deep", [27, 27], "old", [67, 48], 4.5], ["the slope to the heart", "old", [77, 53], "knot", [25, 2], 5], ["the worm's road to the heart", "old", [108, 59], "knot", [56, 2], 5]];
const part = (m, x, y) => { for (const [n, a, p, b, q, r] of JOINS) if (m === a && Math.hypot(x - p[0], y - p[1]) < r || m === b && Math.hypot(x - q[0], y - q[1]) < r) return n; return m; };
const boxes = []; for (const m in grid) { const G = grid[m], used = new Set(), key = (x, y) => { const l = G[y] && G[y][x]; return l && !used.has(x + "," + y) ? part(m, x, y) + "|" + l.h + "|" + top[m](x, y, l.h).toFixed(2) : null; };
  for (let y = 0; y < G.length; y++) for (let x = 0; x < G[y].length; x++) { const k = key(x, y); if (!k) continue; let w = 1, h = 1; while (key(x + w, y) === k) w++; for (;; h++) { let ok = 1; for (let i = 0; i < w; i++) if (key(x + i, y + h) !== k) ok = 0; if (!ok) break; } for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) used.add((x + i) + "," + (y + j)); const [n, f, t] = k.split("|"); boxes.push([n, x + O[m][0], y + O[m][1], w, h, +f, +t]); } }
const open = JOINS.flatMap(([n, a, , b]) => [[n, a], [n, b]]);

/* the worm's road. `seen` is where the map draws it; a hump between two maps is drawn here only */
const along = (a, b) => { const o = []; for (let s = a; s <= b; s += 5) { const p = P.road.along(s), g = grid.road[Math.floor(p[1])][Math.floor(p[0])]; o.push([...p, g ? g.h : -7]); } return o; };
const ROADS = [
  ["1", "#a83a16", "The round road, and its hump down to the benches", [[30, 18, -7.5], ...along(0, P.road.length - 12).reverse(), [14, 38, -12], [20, 38.5, -11.5], [25, 39.5, -8.5], [33, 40, -16]]],
  ["2", "#c77a12", "Past the benches, and over a hump to the landing", [[33, 40, -16], [38, 40, -19.5], [78, 40, -19.5], [83, 40, -16], [89, 40, -24]]],
  ["3", "#3f7d4e", "From the landing to the hole in the bowl hall", [[89, 40, -24], [102, 40, -27.5], [106, 33, -27.5], [112, 26, -27.5], [124, 24, -22], [138, 24, -27.5], [150, 24, -27.25], [154, 28, -27], [154, 34, -27]]],
  ["4", "#3f7d4e", "Broken open at the bowl and at the cave: behind the clay, and back to the landing", [[154, 34, -27], [146, 44, -27], [144, 46.6, -27], [131, 46.6, -27], [127, 48, -23], [119.5, 55, -27.5], [108, 63, -27.75], [96, 59, -27.5], [91, 45, -27.5], [94, 40, -27.5]], 1],
  ["5", "#2f6aa0", "Broken open at the black sap: the third way, down to the old road", [[57.6, 40, -19.5], [57.6, 27, -20.5], [61.5, 26, -20], [66, 26, -15.5], [74, 24, -25], [88, 19.5, -37], [99, 16, -43.75], [113, 10, -43.75]], 1],
  ["6", "#2f6aa0", "The old road: round and round, over the gap and past the green door", [[115.4, 10, -43.75], [115.4, 37, -43.75], [119, 41, -43.5], [128, 41, -41.25], [146, 41, -41.25], [151, 41, -37], [155, 36, -37], [155, 28, -42], [155, 16, -42], [149, 8, -43], [130, 6, -43.75], [115.4, 10, -43.75]], 1],
  ["7", "#6b3a80", "Down past the heart to the last bench, and up to the river bank", [[151, 41, -37], [155, 48, -42.5], [154, 61, -47], [153, 72, -50], [145.5, 82, -51.25], [144, 94, -51.25], [142, 102, -46], [137, 109, -46], [131, 115, -51.25], [118, 115.5, -51.25], [100, 115.5, -51.25], [40, 115, -35], [0, 104, -24], [-13, 84, -17], [-13, 50, -7], [-10, 21, -.5]], 1]
];
const HEART = [[140, 87, -50], [144, 87, -51.25]];
/* every point of it that lies on a map has to be on that map's floor, at that height */
const bad = []; for (const [n, , , pts] of ROADS) for (const [x, y, h] of pts) { const on = Object.keys(grid).filter(m => m !== "bank").map(m => { let best = 99; for (const [i, j] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) { const g = (grid[m][Math.floor(y - O[m][1]) + j] || [])[Math.floor(x - O[m][0]) + i]; if (g) best = Math.min(best, Math.abs(g.h - h)); } return best; }); if (Math.min(...on) > 1.6 && !(n === "7" && y > 100 || x < 0)) bad.push([n, x, y, h, Math.min(...on)].join(" ")); }
const STOPS = [["Keeper's bowl", 27.5, 19.5, 1], ["Bottom bowl", 14.5, 36.5, 1], ["Benches", 66.5, 42.5, 1], ["Landing", 102.5, 43.5, 1], ["Bowl hall", 154, 36, 1], ["Behind the black sap", 57.6, 31, 1], ["The gap", 115.5, 28.5, 1], ["Green door", 141.5, 43.5, 1], ["The heart", 138, 87, 0], ["Last bench", 114, 113, 1], ["Bench on the bank", -7, 21, 1]];
const X = x => (x + 24) * 5, Y = y => (y + 6) * 5; let g = ""; const tint = { road: "#efe2c8", homes: "#ecd6b0", deep: "#d9dfc6", old: "#d3dde6", knot: "#ded3e4", bank: "#f4efe2" };
for (const m of ["bank", "knot", "old", "deep", "homes", "road"]) { let d = ""; grid[m].forEach((r, y) => { for (let x = 0; x < r.length; x++) if (r[x]) { let w = 1; while (r[x + w]) w++; d += `M${X(x + O[m][0])} ${Y(y + O[m][1])}h${w * 5}v5h${-w * 5}z`; x += w; } }); g += `<path d="${d}" fill="${tint[m]}" fill-opacity=".8"/>`; }
const line = (pts, c, dash) => `<polyline points="${pts.map(p => X(p[0]).toFixed(0) + "," + Y(p[1]).toFixed(0)).join(" ")}" fill="none" stroke="${c}" stroke-width="5" stroke-linejoin="round" ${dash ? 'stroke-dasharray="12 7"' : ""}/>`;
for (const [, c, , pts, later] of ROADS) g += line(pts, c, later); g += line(HEART, "#6b3a80", 1);
for (const [n, , , pts] of ROADS) { const q = pts[n === "1" ? Math.floor(pts.length * .6) : n === "7" ? 10 : n === "6" ? 9 : n === "2" ? 2 : Math.floor(pts.length / 2)], p = n === "2" ? [74, 40] : q; g += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="12" fill="#2b2118"/><text x="${X(p[0])}" y="${Y(p[1]) + 5}" text-anchor="middle" fill="#fff" font-weight="700">${n}</text>`; }
for (const [t, x, y] of STOPS) g += `<circle cx="${X(x)}" cy="${Y(y)}" r="6" fill="#e8a92c" stroke="#2b2118" stroke-width="2"/><text x="${X(x) + 10}" y="${Y(y) + 16}" stroke="#fbf7ec" stroke-width="4" paint-order="stroke" fill="#2b2118">${t}</text>`;
const H = Y(122) + 20 + ROADS.length * 22; ROADS.forEach(([n, c, t, pts, later], i) => { const y = Y(122) + 20 + i * 22, hs = pts.map(p => -p[2]); g += `<line x1="20" x2="70" y1="${y}" y2="${y}" stroke="${c}" stroke-width="5" ${later ? 'stroke-dasharray="12 7"' : ""}/><text x="80" y="${y + 5}">${n}. ${t}. ${Math.round(Math.min(...hs))} to ${Math.round(Math.max(...hs))} metres down.</text>`; });
fs.writeFileSync(path.join(__dirname, "road.svg"), `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${X(168)} ${H}" font-family="Alegreya,Georgia,serif" font-size="15" fill="#2b2118"><rect width="100%" height="100%" fill="#fbf7ec"/>${g}</svg>\n`);

const levels = [["bank", "The river bank", "G"], ["road", "The round road"], ["homes", "The homes"], ["deep", "The deep root"], ["old", "The old road"], ["knot", "The heart"]].map(([m, name]) => ({ name, rooms: boxes.filter(b => b[3] * b[4] > 3 && grid[m][b[2] - O[m][1]] && grid[m][b[2] - O[m][1]][b[1] - O[m][0]] && (b[0] === m || JOINS.some(j => j[0] === b[0]))).map(b => ["x", b[1], b[2], b[3], b[4]]), ways: [], marks: [] }));
const shut = { third: "shut" }, opened = { third: "open" };
const plan = { dungeons: [{ id: "bled-root", name: "Bled Root", levels, start: "1", goal: "4end", exit: "4end",
  state: { tapping: "barred", keeper: "alive", clay: "whole", cave: "whole", pot: 0, third: "shut", amber: "broken", bar: "down", gap: "open", key: 0, boss: "alive" },
  links: [["1", "2"], ["1", "3"], ["2", "3"], ["2", "4"], ["3", "4"], ["2", "5"], ["4", "5"], ["5", "6"], ["1", "6", { tapping: "open" }],
    ["6", "7"], ["7", "8"], ["8", "9"], ["9", "10"], ["8", "10"], ["10", "11"], ["11", "12"], ["12", "13"], ["13", "14"], ["6", "14", { keeper: "dead" }], ["14", "15", { keeper: "dead" }],
    ["15", "16", shut, "oneway", "the roof comes down behind you, and the worm takes you on"], ["15", "16", opened],
    ["16", "17", shut], ["17", "14", shut, "oneway", "the worm goes on up to the keeper's bowl if you stay in it"],
    ["17", "18"], ["18", "19", {}, "oneway", "the way in falls shut, and the bowl opens the clay"], ["19", "20", { clay: "broken" }], ["17", "20", { cave: "broken" }],
    ["16", "21", opened], ["21", "23", opened], ["14", "22", opened], ["7", "22", opened], ["23", "24", { amber: "mended" }], ["24", "25", { bar: "up" }], ["25", "25far", { gap: "crossed" }],
    ["25far", "26", opened], ["26", "18", opened], ["25far", "27"], ["27", "28", { key: 1 }], ["28", "29"], ["29", "30", { boss: "dead" }], ["30", "31"], ["31", "4end", { pot: 1 }, "oneway", "the worm's road is too narrow to turn round in"]],
  acts: [{ at: "6", do: "lift the bar of the tapping room's door", set: { tapping: "open" }, once: true }, { at: "14", do: "kill the keeper and take their key", set: { keeper: "dead" }, once: true },
    { at: "19", do: "put a bowl down in front of the clay", set: { clay: "broken" }, once: true }, { at: "20", do: "take the sap pot", set: { pot: 1 }, once: true }, { at: "20", do: "throw the pot and bring the worm", if: { pot: 1 }, set: { cave: "broken" }, once: true },
    { at: "16", do: "throw the pot through the crack in the black sap", if: { pot: 1, third: "shut" }, set: { third: "open" }, once: true }, { at: "23", do: "mend the floor with the pot", if: { pot: 1 }, set: { amber: "mended" }, once: true },
    { at: "24", do: "hold the voriplasm and lift the bar", if: { pot: 1 }, set: { bar: "up" }, once: true }, { at: "25", do: "stop the worm across the gap", if: { pot: 1 }, set: { gap: "crossed" }, once: true },
    { at: "27", do: "take the key from the body in the worm", if: { third: "open" }, set: { key: 1 }, once: true }, { at: "29", do: "kill Listens-Below", set: { boss: "dead" }, once: true }],
  needed: ["kill the keeper and take their key", "put a bowl down in front of the clay", "take the sap pot", "throw the pot and bring the worm", "throw the pot through the crack in the black sap", "mend the floor with the pot", "hold the voriplasm and lift the bar", "stop the worm across the gap", "take the key from the body in the worm", "kill Listens-Below"],
  boxes, open }] };
for (const l of plan.dungeons[0].links) if (l.length < 3) l.push({});
fs.writeFileSync(path.join(__dirname, "plan.json"), JSON.stringify(plan).replace(/\],\["/g, '],\n["') + "\n"); console.log(boxes.length, "boxes", bad.length ? "off the floor:\n" + bad.join("\n") : "and the worm's road is on its floor all the way");
