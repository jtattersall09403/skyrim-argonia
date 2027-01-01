/* Proves every crossing of Fort Blackdoor on the squares of the plan (geo.js, legend.js), by the guide's own distances.
     node prove.js [name]            each crossing: when, in a round, can somebody set off and get there unseen?
     JIT=3 node prove.js [name]      the same with every stop of every man up to 3 seconds longer or shorter (default 3; JIT=0 leaves it out)
     SAFE=name node prove.js         a map of who can see what in that room, for finding hiding places
   Somebody is noticed when a man has a clear line to them inside his 190 degrees and near enough, or hears them creep near enough behind him or through a wall.
   The distances are the Sneak study's sum (docs/research/dungeon-design/v2/stealth.md, section 3), for light clothes. These metres are what the design rests on. Which Sneak number gives them in the game is found in the first trial, and about 30 is where it starts for most of the men. Indoors:
     creeping, lit 17 m; standing still, lit 16; creeping in the dark 12; STANDING STILL IN THE DARK 6 (the sum says 4); creeping behind him 5; through a wall 1.5; standing still behind anything, never.
   For the men marked 8 in geo.js, a metre less indoors. Outdoors it's reckoned as broad daylight: 40 m in view, 4.5 behind, 3 through a wall.
   Lit means inside the reach of a lamp, or of the lantern somebody's carrying, whether or not something stands between, because the game adds up every lamp in reach. Men take .6 seconds to turn. */
"use strict";
const { geometry, ROUNDS, BOXES, TRUNKS, DOORS, LAMPS } = require("./geo.js"), LEG = require("./legend.js"), G = geometry(), RUNS = require("./crossings.js");
const DT = .2, CREEP = .67, WALK = 1.14, SWIM = 1.1, RUN = 3.2, DIR = { E: 0, SE: 45, S: 90, SW: 135, W: 180, NW: 225, N: 270, NE: 315 };
let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
/* ---------- the ground ---------- */
const solid = {}, height = {}, boxes = {};
for (const m in G) { height[m] = G[m].map(r => r.map(c => { const l = LEG[m] && LEG[m][c]; return c === "#" || c === " " ? 99 : l && l.h !== undefined ? (l.pool ? Math.max(l.h, -.3) : l.h) : 0; })); boxes[m] = BOXES.filter(b => b[2] === m).map(([id, , , x, y, w, d, h]) => ({ id, a: x + .5 - w / 2, b: x + .5 + w / 2, c: y + .5 - d / 2, d: y + .5 + d / 2, h })); }
for (const [x, y] of TRUNKS) boxes.field.push({ id: "trunk", a: x + .1, b: x + .9, c: y + .1, d: y + .9, h: 2.4 });
const H = (m, x, y) => { const r = height[m][Math.floor(y)]; const h = r && r[Math.floor(x)]; return h === undefined ? 99 : h; };
const water = (m, x, y) => { const l = LEG[m] && LEG[m][G[m][Math.floor(y)][Math.floor(x)]]; return l && l.pool && l.h < -1.3; };
const inBox = (m, x, y, pad = .1) => boxes[m].find(b => x > b.a - pad && x < b.b + pad && y > b.c - pad && y < b.d + pad);
let shutNow = new Set();   // the doors that are shut at this moment
const line = (m, a, b, under) => { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .1); for (let k = 1; k < n; k++) { const t = k / n, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t, z = a[2] + (b[2] - a[2]) * t; if (shutNow.size && shutNow.has(m + Math.floor(x) + "," + Math.floor(y))) return false; if (H(m, x, y) > z + .001 && !(under && "BR".includes(G[m][Math.floor(y)][Math.floor(x)]))) return false; const q = inBox(m, x, y, 0); if (q && q.h + (H(m, x, y) > 50 ? 0 : 0) > z) return false; } return true; };
function way(m, from, to, who) { // eight ways, nobody cuts a corner
  const g = height[m], w = g[0].length, h = g.length, key = (x, y) => y * w + x, s = [Math.floor(from[0]), Math.floor(from[1])], e = [Math.floor(to[0]), Math.floor(to[1])], best = new Map([[key(...s), 0]]), prev = new Map(), open = [[0, ...s]];
  const ok = (x, y) => x >= 0 && y >= 0 && x < w && y < h && g[y][x] < 50 && (!inBox(m, x + .5, y + .5, -.05) || x === e[0] && y === e[1]) && !(who && water(m, x + .5, y + .5));
  while (open.length) { let bi = 0; for (let i = 1; i < open.length; i++) if (open[i][0] < open[bi][0]) bi = i; const [, x, y] = open.splice(bi, 1)[0], c = best.get(key(x, y)); if (x === e[0] && y === e[1]) { const p = []; let k = key(x, y); while (k !== undefined) { p.unshift([k % w + .5, Math.floor(k / w) + .5]); k = prev.get(k); } return p; }
    for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { if (!i && !j || !ok(x + i, y + j) || i && j && (!ok(x + i, y) || !ok(x, y + j)) || Math.abs(g[y + j][x + i] - g[y][x]) > 1.55) continue; const n = c + Math.hypot(i, j), k = key(x + i, y + j); if (n < (best.get(k) ?? 1e9)) { best.set(k, n); prev.set(k, key(x, y)); open.push([n + Math.hypot(e[0] - x - i, e[1] - y - j), x + i, y + j]); } } }
  return null; }
const wayC = new Map(), wayOf = (m, a, b, who) => { const k = [m, Math.floor(a[0]), Math.floor(a[1]), Math.floor(b[0]), Math.floor(b[1]), who].join(); if (!wayC.has(k)) wayC.set(k, way(m, a, b, who)); return wayC.get(k); };
/* ---------- the men ---------- */
class World {
  constructor(who, o) { this.t = 0; this.o = o || {}; this.jit = 0; this.v = {}; this.men = {}; const all = new Set(who); if (who.some(i => ["slops", "dice2", "beer"].includes(i))) all.add("leader");
    for (const id of all) { const r = { ...ROUNDS[id], ...(this.o.rounds || {})[id] }; this.men[id] = { id, map: r.map, x: r.at[0] + .5, y: r.at[1] + .5, face: DIR[r.face || (r.patrol ? r.patrol[0].face : "S")], turn: null, patrol: r.patrol, i: 0, w: r.patrol ? r.patrol[0].wait : 0, still: !r.patrol, gone: r.gone, sneak: r.sneak || 10, torch: r.torch, ez: r.ez, out: r.map === "field" || r.out, asleep: r.state === "asleep", at: r.at, home: DIR[r.face || "S"] }; } }
  clone() { const c = Object.create(World.prototype); Object.assign(c, this, { v: { ...this.v }, men: Object.fromEntries(Object.entries(this.men).map(([k, m]) => [k, { ...m, path: m.path && m.path.slice() }])) }); return c; }
  go(m, to, dt, fast) { if (!m.path || m.goal !== to.join()) { m.goal = to.join(); m.path = (wayOf(m.map, [m.x, m.y], [to[0] + .5, to[1] + .5], true) || []).slice(1); } let n = WALK * dt * (fast || 1); while (n > 0 && m.path.length) { const [px, py] = m.path[0], dx = px - m.x, dy = py - m.y, r = Math.hypot(dx, dy); if (r > .01) m.want = Math.atan2(dy, dx) * 180 / Math.PI; if (r <= n) { m.x = px; m.y = py; n -= r; m.path.shift(); } else { m.x += dx / r * n; m.y += dy / r * n; n = 0; } } return !m.path.length; }
  tick(dt) { this.t += dt; const L = this.men.leader, v = this.v;
    for (const m of Object.values(this.men)) { if (m.patrol && !m.gone) { const p = m.patrol[m.i % m.patrol.length]; if (m.w > 0) { m.w -= dt; if (m.w <= 0) m.i++; } else if (this.go(m, p.at, dt)) { m.w = p.wait ? Math.max(.6, p.wait + (this.jit ? (rnd() * 2 - 1) * this.jit : 0)) : .01; if (p.face) m.want = DIR[p.face]; } }
      if (m.want !== undefined) { let d = ((m.want - m.face + 540) % 360) - 180; const s = 300 * dt; m.face = Math.abs(d) <= s ? m.want : m.face + Math.sign(d) * s; } }
    const C = this.men.cook; if (C && Math.hypot(C.x - 26.5, C.y - 27.5) < 1) this.v.cookdoor = this.t;
    this.hammer = L && L.i % L.patrol.length === 4 && L.w > 0;
    const S = this.men.slops; if (S) { if (this.hammer) { v.hs = (v.hs || 0) + dt; } else v.hs = 0; const late = 1 + (this.jit ? .5 : 0); if (v.hs > late || !this.hammer && v.sOut && (v.sIn = (v.sIn || 0) + dt) < late) { v.sOut = 1; if (this.go(S, [29, 11], dt, 2)) S.want = 45; } else { if (v.sOut && !this.hammer) { if (this.go(S, S.at, dt)) { S.want = 180; v.sOut = 0; v.sIn = 0; } } } }
    const off = L && L.i % L.patrol.length === 3;   // he has just left his workbench, and one of the dice players goes down for the beer before the noise starts
    const D = this.men.dice2; if (D) { if (off && !v.d) { v.d = 1; } if (v.d === 1 && this.go(D, [16, 22], dt)) { v.d = 2; v.dt = 38 + (this.jit ? (rnd() * 2 - 1) * this.jit : 0); D.gone = 1; } else if (v.d === 2 && (v.dt -= dt) < 0) { v.d = 3; D.gone = 0; } else if (v.d === 3 && this.go(D, [20, 17], dt)) { v.d = 5; D.want = 225; v.dt = 3; } else if (v.d === 5 && (v.dt -= dt) < 0) v.d = 6; else if (v.d === 6 && this.go(D, D.at, dt)) { v.d = 4; D.want = 270; } else if (v.d === 4 && !off) v.d = 0; }
    const B = this.men.beer; if (B) { if (off && !v.b) { v.b = 1; v.bt = 17 + (this.jit ? (rnd() * 2 - 1) * this.jit : 0); } if (v.b === 1 && (v.bt -= dt) < 0) { v.b = 2; B.gone = 0; B.face = B.want = 0; } else if (v.b === 2 && this.go(B, [18, 13], dt)) { v.b = 3; B.want = 270; v.bt = 22; } else if (v.b === 3 && (v.bt -= dt) < 0) v.b = 4; else if (v.b === 4 && this.go(B, B.at, dt)) { v.b = 5; B.gone = 1; } else if (v.b === 5 && !off) v.b = 0; }
  }
  /* a door is open while somebody is in it, and the cook's swings to 15 seconds after him */
  shut(map, x, y) { const o = new Set(); for (const [dm, dx, dy] of DOORS) if (dm === map) { const near = (a, b) => Math.hypot(a - dx - .5, b - dy - .5) < 1; if (near(x, y) || Object.values(this.men).some(m => m.map === map && !m.gone && near(m.x, m.y))) continue; if (dm === "ground" && dx === 26 && this.t - (this.v.cookdoor ?? -99) < 15) continue; o.add(map + dx + "," + dy); } return o; }
  lit(map, x, y) { for (const [, m, lx, ly, r] of LAMPS) if (m === map && Math.hypot(lx + .5 - x, ly + .5 - y) < r) return true; for (const m of Object.values(this.men)) if (m.torch && m.map === map && !this.away(m) && Math.hypot(m.x - x, m.y - y) < m.torch) return true; return false; }
  away(m) { return m.gone || m.w > 0 && m.patrol && m.patrol[m.i % m.patrol.length].gone; }
  /* who notices somebody at x, y? */
  sees(id, map, x, y, how) { const m = this.men[id]; if (m.dead || this.away(m)) return false;
    if (map === "gutter") { if (id !== "jailer") return false; const r = Math.hypot(x - m.x, y - m.y), iron = [...Array(5)].some((_, k) => G.gutter[Math.floor(y + (k - 2) * .15)][Math.floor(x)] === "g"); return iron ? r < 5 && (!how.still || r < 4) : !how.still && r < 1.5; }   // from above he sees and hears only through the iron
    if (m.map !== map && !(m.id === "groom" && map === "first") || m.asleep && how.still) return false;
    const up = id === "groom" && map === "first", z = H(map, x, y) + (how.up ? 1.5 : .9), ez = m.ez || (up ? -6 : H(m.map, m.x, m.y)) + 1.6, r = Math.hypot(x - m.x, y - m.y, up ? 6 : m.ez || 0), less = m.sneak <= 8 ? 1 : 0;
    if (m.asleep) return !how.still && r < 1.5;
    const [far, near, wall] = m.out ? [40, 4.5, 3] : [(this.lit(map, x, y) || up ? how.still ? 16 : 17 : how.still ? 6 : 12) - less, 5 - less, 1.5 - less / 2];
    if (r > far) return false; shutNow = this.shut(map, x, y); const clear = line(map, [m.x, m.y, ez], [x, y, z], up); if (clear) { const a = Math.abs(((Math.atan2(y - m.y, x - m.x) * 180 / Math.PI - m.face + 540) % 360) - 180); if (a <= 95) return true; }
    if (how.still || m.ez || this.hammer && (map === "third" || map === "top")) return false; return r < (clear ? near : wall) * (how.fast ? 2 : 1); }
}
/* ---------- one crossing ---------- */
function walk(run, W, trace) { let [x, y] = [run.from[0] + .5, run.from[1] + .5], bad = 0, t0 = W.t; const map = run.map, who = run.who;
  const look = how => { let b = null; for (const i of who) if (W.sees(i, map, x, y, how)) b = i; if (b) { bad += DT; if (bad > .35) { if (trace) trace.push(`${b} at ${(W.t - t0).toFixed(1)} s, player ${x.toFixed(1)},${y.toFixed(1)}, he's at ${W.men[b].x.toFixed(1)},${W.men[b].y.toFixed(1)} facing ${Math.round(W.men[b].face)}`); return false; } } else bad = Math.max(0, bad - DT / 2); return true; };
  for (const s of run.to) { if (s.need) { if (!s.need(W)) return false; continue; } if (s.kill) { W.men[s.kill].dead = 1; continue; } if (typeof s === "number" || s.till) { let n = s.till ? s.max || 120 : s; while (n > 0 && !(s.till && s.till(W))) { W.tick(DT); n -= DT; if (!look({ still: 1, up: s.up })) return false; } if (s.till && n <= 0) return false; continue; }
    const p = (wayOf(map, [x, y], [s[0] + .5, s[1] + .5]) || []).slice(1); if (!p.length && (Math.floor(x) !== s[0] || Math.floor(y) !== s[1])) throw Error(`${run.name}: no way to ${s} from ${x},${y}`);
    while (p.length) { let n = DT * (run.pace === "run" ? RUN : water(map, x, y) ? SWIM : CREEP); while (n > 0 && p.length) { const [px, py] = p[0], dx = px - x, dy = py - y, r = Math.hypot(dx, dy); if (r <= n) { x = px; y = py; n -= r; p.shift(); } else { x += dx / r * n; y += dy / r * n; n = 0; } } W.tick(DT); if (!look({ fast: run.pace === "run" })) return false; } }
  return W.t - t0; }
const spans = a => { const o = []; for (const k of a) { const l = o[o.length - 1]; if (l && l[1] === k - 1) l[1] = k; else o.push([k, k]); } return o; };
function prove(run) { const W = new World(run.who, run); for (let k = 0; k < 200 / DT; k++) W.tick(DT); const n = run.span || Math.max(120, 2 * (run.cycle || 60)), snaps = []; for (let k = 0; k < n; k++) { snaps.push(W.clone()); for (let j = 0; j < 1 / DT; j++) W.tick(DT); }
  const [fx, fy] = [run.from[0] + .5, run.from[1] + .5], safe = snaps.map((w, k) => run.who.some(i => w.sees(i, run.map, fx, fy, { still: 1 })) ? k : -1).filter(k => k >= 0);
  const jit = process.env.JIT === undefined ? 3 : +process.env.JIT, ok = [], firm = []; let secs = 0; const why = [];
  snaps.forEach((w, k) => { const tr = process.env.WHY ? [] : null, t = walk(run, w.clone(), tr); if (t === false) { if (tr) why.push(k + ": " + tr); return; } ok.push(k); secs = secs ? Math.min(secs, t) : t; if (jit) { let g = 0; for (let j = 0; j < 30; j++) { const c = w.clone(); c.jit = jit; if (walk(run, c) !== false) g++; } if (g >= 27) firm.push(k); } });
  const f = a => { const l = spans(a).map(([a, b]) => b - a + 1); return l.length ? l.join(" ") : "never"; };
  return { name: run.name, safe: safe.length ? "NOT safe " + spans(safe).map(s => s.join("-")).join(" ") : "safe", secs, ok: f(ok), firm: f(firm), at: spans(ok).map(s => s.join("-")).join(" "), n, why, okN: ok, firmN: firm }; }
function safeMap(run) { const W = new World(run.who, run), m = run.map; for (let k = 0; k < 200 / DT; k++) W.tick(DT); const g = height[m], c = g.map(r => r.map(() => 0)), N = 2 * (run.cycle || 60); for (let k = 0; k < N; k++) { for (let y = 0; y < g.length; y++) for (let x = 0; x < g[0].length; x++) if (g[y][x] < 50 && !inBox(m, x + .5, y + .5, -.05) && run.who.some(i => W.sees(i, m, x + .5, y + .5, { still: 1 }))) c[y][x]++; for (let j = 0; j < 1 / DT; j++) W.tick(DT); }
  console.log("    " + g[0].map((_, i) => i % 10 ? " " : i / 10).join("")); g.forEach((r, y) => console.log(String(y).padStart(3) + " " + r.map((h, x) => h > 50 ? (G[m][y][x] === "#" ? "#" : " ") : inBox(m, x + .5, y + .5, -.05) ? "B" : c[y][x] ? c[y][x] / N < .25 ? ":" : c[y][x] / N < .5 ? "+" : "x" : ".").join(""))); }
if (require.main === module) { if (process.env.SAFE) { const r = RUNS.find(r => r.name.startsWith(process.env.SAFE)); safeMap(r); } else for (const r of RUNS) if (!process.argv[2] || r.name.startsWith(process.argv[2])) { const p = prove(r); console.log(`${p.name}: starts ${p.safe}; takes ${p.secs.toFixed(1)} s; seconds to set off in, over ${p.n}: ${p.ok}; with men ${process.env.JIT ?? 3} s out: ${p.firm}${process.env.AT ? "  at " + p.at : ""}`); if (process.env.WHY) console.log("   " + p.why.join("\n   ")); } }
module.exports = { prove, World, height, G };
