/* A dungeon's squares, things and people, with a clock that moves them: what the maps on the review page are drawn from.
   This file is the rules and the clock and knows nothing of a screen: view.js draws it.
   The format a dungeon is written in: FORMAT.md. */
(function (root) {
"use strict";
const D = {};                                   // every dungeon registered, by id
const SPEED = { creep: 0.67, walk: 1.14, run: 5.3, sprint: 7.1 };
const NOISE = { creep: 1.2, walk: 5, run: 11, sprint: 15 };
const DIRS = { N: -Math.PI / 2, E: 0, S: Math.PI / 2, W: Math.PI, NE: -Math.PI / 4, SE: Math.PI / 4, SW: 3 * Math.PI / 4, NW: -3 * Math.PI / 4 };
const HALF = 62 * Math.PI / 180;                // half of what the player sees in front of them
const SHAPE = 7;                                 // in the dark the walls and the floor are still made out this far, so that the map can be walked by; people and things aren't
const DARK = .06;                                // below this nothing is seen beyond an arm's length
const EYE = 1.6, STEP = 0.6, REACH = 1.7;
const CLIMB = { v: 1.43, cost: 10, top: 12 };   // metres a second, stamina a second, the pull over the top (FreeClimb's own)
// kind: [width, depth, height, solid, colour]
const KINDS = {
  lever: [.3, .3, 1.1, 0, "#8a8f98"], wheel: [.9, .3, 1.2, 0, "#8a7a5a"], chain: [.15, .15, 2, 0, "#8a8f98"], rope: [.1, .1, 2.5, 0, "#a08a5c"], plate: [1, 1, .04, 0, "#77736a"],
  wire: [2, .02, .02, 0, "#55524a"], door: [1, .15, 2.2, 1, "#6d4c2f"], gate: [1, .15, 2.4, 1, "#5b616b"], chest: [.9, .6, .6, 1, "#7a5528"], barrel: [.7, .7, 1, 1, "#7a5a34"], crate: [.9, .9, .9, 1, "#80643e"],
  table: [1.8, .9, .8, 1, "#6e4f30"], chair: [.5, .5, .9, 0, "#6e4f30"], bed: [1, 2, .5, 0, "#6b5a48"], pillar: [.9, .9, 3, 1, "#8d8a80"], block: [1, 1, 1, 1, "#8d8a80"], coffin: [.9, 2, .9, 1, "#7f7b72"],
  statue: [.8, .8, 2.2, 1, "#9a978c"], lamp: [.25, .25, .4, 0, "#ffc46b"], torch: [.12, .12, .5, 0, "#ff9d3c"], fire: [.8, .8, .7, 0, "#ff7a2a"], body: [1.7, .5, .3, 0, "#6f5a50"], note: [.25, .2, .03, 0, "#e6dcc0"],
  book: [.3, .22, .08, 0, "#7c3b2e"], key: [.2, .08, .03, 0, "#d9b45a"], item: [.35, .35, .3, 0, "#d9b45a"], ore: [.9, .5, .9, 0, "#8c5a3a"], ladder: [.6, .15, 3, 0, "#80643e"], bridge: [2, 1, .15, 0, "#80643e"],
  altar: [1.6, .9, 1, 1, "#9a978c"], root: [.6, .6, .5, 0, "#5d4a35"], stone: [.8, .8, .6, 1, "#837f75"], pot: [.4, .4, .6, 0, "#9c6b48"], curtain: [1, .06, 2.2, 0, "#7d3f3f"], web: [1.2, .05, 2, 0, "#c9c9c4"],
  cart: [2, 1.2, 1.2, 1, "#6e4f30"], mirror: [.8, .1, 1.6, 1, "#b9d3da"], bell: [1, 1, 1.1, 1, "#b08d45"], crystal: [.4, .4, .7, 0, "#9fe0ff"], plant: [.6, .6, .8, 0, "#4f7a3f"], bones: [.9, .5, .15, 0, "#d8d2bd"],
  rug: [2, 1.4, .02, 0, "#6d3b3b"], shelf: [1.5, .4, 2, 1, "#6e4f30"], spout: [.4, .5, .4, 0, "#8d8a80"], stairs: [1, 1, .1, 0, "#a39d8c"], box: [1, 1, 1, 0, "#8d8a80"], cyl: [1, 1, 1, 0, "#8d8a80"], ball: [.5, .5, .5, 0, "#8d8a80"],
  mark: [1, 1, .01, 0, "#6d6a60"], person: [.5, .5, 1.8, 1, "#b98b6b"]
};
const WAIST = 0.75;                             // a solid thing this tall stops a charge or a thrust
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const turnTo = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const ang = (a) => typeof a === "string" ? DIRS[a] : a;
const copy = (o) => JSON.parse(JSON.stringify(o));

class Game {
  constructor(def, build, bands, seed) {
    this.d = def; this.hooks = {}; this.out = []; this.bands = bands; this.stop = false; this.modal = null; this.deaths = 0; this.grid = {}; this.thingDef = {}; this.foeDef = {}; this.zoneDef = {}; this.hazDef = {}; this.cache = {};
    for (const [m, map] of Object.entries(def.maps)) this.readMap(m, map);
    for (const t of def.things || []) this.addThing(t);
    for (const f of def.foes || []) this.foeDef[f.id] = f;
    for (const z of def.zones || []) this.zoneDef[z.id] = z;
    for (const h of def.hazards || []) this.hazDef[h.id] = h;
    this.build = build; this.b = bands.players[def.band][build]; this.gear = bands.builds[build];
    const s = this.s = { t: 0, map: def.start.map, x: def.start.at[0] + .5, y: def.start.at[1] + .5, face: ang(def.start.face || "N"), hp: this.b.health, st: this.b.stamina, mg: this.b.magicka || 0, torch: false, up: 0,
      items: copy({ health: 3, stamina: 2, ...(this.gear.items || {}), ...(def.items_at_start || {}) }), seen: {}, th: {}, foes: {}, v: copy(def.vars || {}), q: [], tiles: {}, pools: {}, haz: {}, inz: {}, pr: {}, looked: {}, met: {}, notes: [], rooms: {}, r: seed || 7, fight: null, act: null, breath: null, won: false };
    for (const [m, map] of Object.entries(def.maps)) for (const p of map.pools || []) s.pools[p.id] = { level: p.level };
    for (const [id, f] of Object.entries(this.foeDef)) s.foes[id] = { map: f.map, x: f.at[0] + .5, y: f.at[1] + .5, face: ang(f.face || "S"), life: f.life || 3, max: f.life || 3, state: f.state || (f.patrol ? "patrol" : "still"), i: 0, w: 0, sus: 0, stage: 1, fly: f.fly || 0 };
    for (const [id, h] of Object.entries(this.hazDef)) s.haz[id] = { on: h.on !== false, n: h.first || 0 };
    if (def.rules) def.rules(this);
    this.fire("start"); this.perceive(true); this.enterRoom(); this.first = this.snapshot(); this.saved = this.first;
  }
  /* ---------- reading ---------- */
  readMap(m, map) {
    const rows = map.tiles.replace(/^\n+|\s+$/g, "").split("\n"), w = Math.max(...rows.map(r => r.length)), cells = [];
    const legend = { "#": { wall: 1 }, " ": { none: 1 }, ".": {}, ...(map.legend || {}) };
    rows.forEach((r, y) => { for (let x = 0; x < w; x++) { const c = r[x] || " ", l = legend[c]; if (!l) throw Error(`${m}: '${c}' at ${x},${y} is not in the legend`); cells.push({ h: 0, mat: "stone", ...l, c }); } });
    this.grid[m] = { w, h: rows.length, cells, map };
    for (const r of map.rooms || []) for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) { const c = cells[y * w + x]; if (c) { c.room = r.id; if (r.ceil !== undefined && c.ceil === undefined) c.ceil = r.ceil; } }
  }
  addThing(t) {
    const k = KINDS[t.kind]; if (!k) throw Error(`${t.id}: no kind '${t.kind}'`);
    const size = t.size || k.slice(0, 3);
    this.thingDef[t.id] = { solid: !!k[3], colour: k[4], name: "Something", up: 0, turn: 0, open: 0, ...t, size };
  }
  /* ---------- state as it stands ---------- */
  tile(m, x, y) {
    x = Math.floor(x); y = Math.floor(y); const g = this.grid[m]; if (!g || x < 0 || y < 0 || x >= g.w || y >= g.h) return { none: 1, h: -99 };
    const c = g.cells[y * g.w + x], o = this.s.tiles[m] && this.s.tiles[m][x + "," + y]; return o ? { ...c, ...o } : c;
  }
  get(id) { const d = this.thingDef[id]; if (!d) throw Error("no thing " + id); const o = this.s.th[id]; const t = o ? { ...d, ...o } : { ...d }; t.x = t.at[0] + .5; t.y = t.at[1] + .5; return t; }
  things(m) { const key = "th" + this.ver; if (this.cache.k !== key) this.cache = { k: key, m: {} }; return this.cache.m[m] || (this.cache.m[m] = Object.keys(this.thingDef).map(i => this.get(i)).filter(t => t.map === m && !t.gone)); }
  touch() { this.ver = (this.ver || 0) + 1; }
  passable(t) { return (t.kind === "door" || t.kind === "gate") && t.open > 0.6; }
  box(t) { const q = Math.round(turnTo(t.turn * Math.PI / 180) / (Math.PI / 2)) & 1; return q ? [t.size[1], t.size[0]] : [t.size[0], t.size[1]]; }
  covers(t, x, y, pad) { const [w, d] = this.box(t); return Math.abs(x - t.x) <= w / 2 + (pad || 0) && Math.abs(y - t.y) <= d / 2 + (pad || 0); }
  waterAt(m, x, y) { const c = this.tile(m, x, y); if (!c.pool) return null; return this.s.pools[c.pool].level; }
  floor(m, x, y) { let h = this.tile(m, x, y).h; for (const t of this.things(m)) if (t.stand && this.covers(t, x, y, .1)) h = Math.max(h, (t.z === undefined ? this.tile(m, t.x, t.y).h : t.z) + t.up + t.size[2]); return h; }
  z(m, x, y) { const f = this.floor(m, x, y), w = this.waterAt(m, x, y); return w !== null && w - f > 1.3 ? w - .2 : f; }
  blocked(m, x, y, who) {
    const c = this.tile(m, x, y); if (c.none || c.wall) return true;
    for (const t of this.things(m)) if (t.solid && !t.stand && !this.passable(t) && t.id !== who && t.up < 1.7 && this.covers(t, x, y, .12)) return true;
    return false;
  }
  zbase(t) { return (t.z === undefined ? this.floorNoStand(t.map, t.x, t.y) : t.z) + t.up; }
  floorNoStand(m, x, y) { const h = this.tile(m, x, y).h; return h < -90 ? 0 : h; }
  solids(m) { this.things(m); return this.cache.m['s' + m] || (this.cache.m['s' + m] = this.things(m).filter(t => (t.solid || t.blind) && !this.passable(t) && !t.clear).map(t => { const [w, d] = this.box(t), z = this.zbase(t); return { t, x0: t.x - w / 2, x1: t.x + w / 2, y0: t.y - d / 2, y1: t.y + d / 2, z0: z, z1: z + t.size[2] * (t.kind === 'door' || t.kind === 'gate' ? 1 - t.open : 1) }; })); }
  /* can a line pass from a to b, both [x, y, height above sea]? returns true, or what stops it */
  line(m, a, b, skip) {
    const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / .2)), g = this.grid[m], ov = this.s.tiles[m];
    // the solid things whose box the line crosses at all, by the slab test, so that the walk along it looks at few
    let sol = null; for (const o of this.solids(m)) { if (o.t.id === skip) continue; let t0 = 0, t1 = 1; if (dx) { let p = (o.x0 - a[0]) / dx, q = (o.x1 - a[0]) / dx; if (p > q) [p, q] = [q, p]; t0 = Math.max(t0, p); t1 = Math.min(t1, q); } else if (a[0] < o.x0 || a[0] > o.x1) continue; if (dy) { let p = (o.y0 - a[1]) / dy, q = (o.y1 - a[1]) / dy; if (p > q) [p, q] = [q, p]; t0 = Math.max(t0, p); t1 = Math.min(t1, q); } else if (a[1] < o.y0 || a[1] > o.y1) continue; if (t0 > t1) continue; const za = a[2] + dz * t0, zb = a[2] + dz * t1; if (Math.max(za, zb) < o.z0 || Math.min(za, zb) > o.z1) continue; (sol = sol || []).push([t0, o.t]); }
    let lx = -1, ly = -1, c = null; const first = sol ? sol.sort((p, q) => p[0] - q[0])[0] : null;
    for (let i = 1; i < n; i++) {
      const k = i / n; if (first && k >= first[0]) return first[1]; const x = a[0] + dx * k, y = a[1] + dy * k, z = a[2] + dz * k, ix = Math.floor(x), iy = Math.floor(y);
      if (ix !== lx || iy !== ly) { lx = ix; ly = iy; c = ix < 0 || iy < 0 || ix >= g.w || iy >= g.h ? { none: 1, h: -99 } : ov ? this.tile(m, ix, iy) : g.cells[iy * g.w + ix]; }
      if ((c.wall && !c.see) || c.none && !c.open || c.h > z + .02 || (c.ceil !== undefined && c.h + c.ceil < z)) return { wall: 1, x, y };
    }
    if (first) return first[1];
    return true;
  }
  light(m, x, y) {
    const c = this.tile(m, x, y), g = this.grid[m].map, r = (g.rooms || []).find(r => r.id === c.room); let l = c.light !== undefined ? c.light : r && r.light !== undefined ? r.light : g.light !== undefined ? g.light : .35;
    if (this.s.dim && r && this.s.dim[r.id] !== undefined) l = this.s.dim[r.id];
    this.things(m); const lit = this.cache.m['l' + m] || (this.cache.m['l' + m] = this.things(m).filter(t => t.light)); for (const t of lit) { const d = Math.hypot(t.x - x, t.y - y); if (d < t.light) l += .75 * (1 - d / t.light); }
    if (this.s.torch && m === this.s.map) { const d = Math.hypot(this.s.x - x, this.s.y - y); if (d < 9) l += .7 * (1 - d / 9); }
    return clamp(l, 0, 1);
  }
  eye() { const s = this.s, c = this.tile(s.map, s.x, s.y), e = this.z(s.map, s.x, s.y) + s.up + (s.low ? 1.05 : EYE); return c.ceil === undefined ? e : Math.min(e, this.floor(s.map, s.x, s.y) + c.ceil - .2); }
  inCone(x, y, half) { return Math.abs(turnTo(Math.atan2(y - this.s.y, x - this.s.x) - this.s.face)) <= (half || HALF); }
  sees(m, x, y, z, skip, all) { const s = this.s; if (m !== s.map) return false; const d = Math.hypot(x - s.x, y - s.y); if (d > .9 && !all && !this.inCone(x, y)) return false; return this.line(m, [s.x, s.y, this.eye()], [x, y, z], skip) === true; }
  seesFoe(id, all) { const f = this.s.foes[id], d = this.foeDef[id]; if (f.gone || f.map !== this.s.map || f.state === "hid") return false; const z = this.z(f.map, f.x, f.y) + f.fly, h = (d.size && d.size[2]) || 1.8, dist = Math.hypot(f.x - this.s.x, f.y - this.s.y); if (this.light(f.map, f.x, f.y) < DARK && dist > 1.4) return false; return this.sees(f.map, f.x, f.y, z + h * .85, null, all) || this.sees(f.map, f.x, f.y, z + h * .5, null, all); }
  seesThing(t, all) { if (t.hidden || t.gone) return false; const zb = this.zbase(t); if (this.lit(t.x, t.y, Math.hypot(t.x - this.s.x, t.y - this.s.y)) < DARK && !t.glow && !t.light && Math.hypot(t.x - this.s.x, t.y - this.s.y) > 1.3) return false; const [w, d] = this.box(t); if (this.covers(t, this.s.x, this.s.y, .3)) return true;
    for (const [ax, ay] of [[0, 0], [w * .45, 0], [-w * .45, 0], [0, d * .45], [0, -d * .45]]) for (const k of [.9, .2]) if (this.sees(t.map, t.x + ax, t.y + ay, zb + t.size[2] * k + .03, t.id, all)) return true; return false; }
  /* what to call one of several alike: they keep the number they were first seen with, in the words and on the drawings */
  callIt(id) { const d = this.foeDef[id]; if (this.s.foes[id].vis) this.number(id); const n = this.s.foes[id].no; return n ? `${d.name}, number ${n}` : d.name; }
  number(id) { const f = this.s.foes[id], d = this.foeDef[id]; if (f.no !== undefined) return; const alike = Object.keys(this.foeDef).filter(o => this.foeDef[o].name === d.name); f.no = alike.length < 2 ? 0 : 1 + Math.max(0, ...alike.map(o => this.s.foes[o].no || 0)); }
  room(m, x, y) { const c = this.tile(m || this.s.map, x === undefined ? this.s.x : x, y === undefined ? this.s.y : y); return (this.grid[m || this.s.map].map.rooms || []).find(r => r.id === c.room); }
  dist(x, y) { return Math.hypot(this.s.x - x, this.s.y - y); }
  rnd() { this.s.r = (this.s.r * 48271) % 2147483647; return this.s.r / 2147483647; }
  /* ---------- telling the player ---------- */
  say(text, how) { this.out.push({ text, how: how || "say" }); this.stop = true; }
  where(x, y) { const a = turnTo(Math.atan2(y - this.s.y, x - this.s.x) - this.s.face) * 180 / Math.PI, b = Math.abs(a); const side = a < 0 ? "left" : "right"; return b < 30 ? "ahead of you" : b < 70 ? `ahead of you, to the ${side}` : b < 115 ? `on your ${side}` : b < 155 ? `behind you, to the ${side}` : "behind you"; }
  hear(text, at, far) { if (at) { const d = this.dist(at[0] + .5, at[1] + .5); if (d > (far || 30)) return; text += ` (${this.where(at[0] + .5, at[1] + .5)}${d > 12 ? ", some way off" : ""})`; } this.out.push({ text, how: "hear" }); this.stop = true; }
  ask(text, opts) { this.modal = { text, opts: opts.map(o => o[0]), fns: opts.map(o => o[1]) }; this.stop = true; }
  choose(i) { const m = this.modal; this.modal = null; if (m && m.fns[i]) m.fns[i](this); }
  read(title, text) { this.s.notes.push([title, text]); this.out.push({ title, text, how: "read" }); this.stop = true; }
  /* ---------- hooks and clock ---------- */
  on(ev, id, fn) { if (typeof id === "function") { fn = id; id = "*"; } (this.hooks[ev + ":" + id] = this.hooks[ev + ":" + id] || []).push(fn); }
  fire(ev, id, ...a) { let r; for (const f of [...(this.hooks[ev + ":" + id] || []), ...(this.hooks[ev + ":*"] || [])]) { const v = f(...(id === undefined ? a : [...a, id])); if (v !== undefined) r = v; } return r; }
  has(ev, id) { return !!(this.hooks[ev + ":" + id]); }
  get v() { return this.s.v; }
  after(sec, name, arg) { this.s.q.push([this.s.t + sec, name, arg]); }
  cancel(name) { this.s.q = this.s.q.filter(q => q[1] !== name); }
  set(id, props) { if (!this.thingDef[id]) throw Error("no thing " + id); this.s.th[id] = { ...(this.s.th[id] || {}), ...props }; this.touch(); }
  show(id) { this.set(id, { hidden: false, gone: false }); }
  gone(id) { this.set(id, { gone: true }); }
  open(id, sec) { this.set(id, { to: 1, rate: 1 / (sec || .8) }); }
  shut(id, sec) { this.set(id, { to: 0, rate: 1 / (sec || .8) }); }
  move(id, path, speed) { this.set(id, { path: path.map(p => [...p]), speed }); }
  halt(id) { this.set(id, { path: null }); }
  setTile(m, x, y, props) { const o = this.s.tiles[m] = this.s.tiles[m] || {}; o[x + "," + y] = { ...(o[x + "," + y] || {}), ...props }; this.touch(); this.geo = (this.geo || 0) + 1; }
  setTiles(m, [x, y, w, h], props) { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) this.setTile(m, i, j, props); }
  fill(pool, level, sec) { const p = this.s.pools[pool]; p.to = level; p.rate = Math.abs(level - p.level) / (sec || 1); }
  hazard(id, on) { this.s.haz[id].on = on; this.s.haz[id].n = this.s.t + (this.hazDef[id].first || 0); }
  dim(room, l) { this.s.dim = { ...(this.s.dim || {}), [room]: l }; this.touch(); }
  foe(id) { return this.s.foes[id]; }
  wake(id) { const f = this.s.foes[id]; if (f.gone || f.life <= 0) return; const was = f.state; f.state = "hunt"; f.sus = 1; f.lost = 0; f.seen = [this.s.x, this.s.y]; if (was === "hid") this.stop = true; }
  calm(id) { const f = this.s.foes[id]; f.state = this.foeDef[id].patrol ? "patrol" : "still"; f.sus = 0; f.path = null; }
  place(id, m, at, face) { Object.assign(this.s.foes[id], { map: m, x: at[0] + .5, y: at[1] + .5, path: null, gone: false }); if (face) this.s.foes[id].face = ang(face); }
  send(id, at, then) { Object.assign(this.s.foes[id], { state: "sent", goal: [at[0] + .5, at[1] + .5], then: then || null, path: null }); }
  give(item, n) { this.s.items[item] = (this.s.items[item] || 0) + (n === undefined ? 1 : n); }
  drop(item, n) { this.s.items[item] = Math.max(0, (this.s.items[item] || 0) - (n || 1)); if (!this.s.items[item]) delete this.s.items[item]; }
  holds(item) { return this.s.items[item] || 0; }
  itemName(i) { const o = (this.d.items || {})[i]; return o ? o.name : { health: "Health potion", stamina: "Stamina potion", magicka: "Magicka potion", arrows: "Arrows", torch: "Torch" }[i] || i; }
  tele(m, at, face) { const s = this.s; const from = [s.map, s.x, s.y]; s.map = m; s.x = at[0] + .5; s.y = at[1] + .5; if (face !== undefined) s.face = ang(face); s.act = null; s.up = 0;
    for (const [id, f] of Object.entries(s.foes)) if (f.state === "hunt" && f.map === from[0] && f.life > 0 && !this.foeDef[id].stays) { const d = Math.hypot(f.x - from[1], f.y - from[2]); if (d < 25) s.q.push([s.t + .8 + d / (this.foeDef[id].speed || 4.5), "_follow", [id, m, at]]); }
    s.fight = null; this.perceive(true); this.enterRoom(); this.stop = true; }
  hurt(n, how) { const s = this.s; if (s.hp <= 0 || s.won) return; if (n > 0 && n <= 1) n = n * this.b.health; s.hp -= n; this.flash = (this.flash || 0) + 1; this.stop = true; if (s.hp <= 0) { s.hp = 0; this.dead = how || "You died."; s.act = null; s.fight = null; this.modal = null; this.deaths++; this.out.push({ text: this.dead, how: "dead" }); } }
  trap(how, share) { this.hurt((share || 1) * this.bands.trap[this.d.band], how); }
  heal(n) { this.s.hp = Math.min(this.b.health, this.s.hp + n); }
  /* a single puzzle taken out of a dungeon is solved when its own rule says so */
  solved() { const s = this.s; if (!this.d.done || s.won || this.dead) return; let ok = false; try { ok = this.d.done(this); } catch (e) { } if (ok) this.win("The puzzle is solved."); }
  win(text) { this.s.won = true; this.s.act = null; this.s.fight = null; this.out.push({ text, how: "won" }); this.stop = true; }
  /* ---------- saving ---------- */
  snapshot() { return JSON.stringify(this.s); }
  canSave() { return !this.s.fight && !this.modal && !this.dead && !this.s.act; }
  save() { if (this.canSave()) { this.saved = this.snapshot(); return true; } return false; }
  load(text) { this.s = JSON.parse(text || this.saved); for (const f of Object.values(this.s.foes)) if ((f.state === "look" || f.state === "sent") && !f.goal) f.state = "still"; this.dead = null; this.modal = null; this.out = []; this.stop = false; this.geo = (this.geo || 0) + 1; this.touch(); this.perceive(true); }
  /* ---------- finding a way ---------- */
  way(m, from, to, o) {
    o = o || {}; const g = this.grid[m], w = g.w, sx = Math.floor(from[0]), sy = Math.floor(from[1]), tx = Math.floor(to[0]), ty = Math.floor(to[1]), best = new Map(), prev = new Map(), open = [[0, sx, sy]], near = o.near || 0; best.set(sy * w + sx, 0);
    const zc = new Map(), Z = (x, y) => { const k = y * w + x; if (!zc.has(k)) zc.set(k, this.blocked(m, x + .5, y + .5, o.who) ? null : this.z(m, x + .5, y + .5)); return zc.get(k); };
    const z0 = this.z(m, from[0], from[1]); zc.set(sy * w + sx, z0); let end = null, n = 0;
    while (open.length && n++ < 9000) {
      let bi = 0; for (let i = 1; i < open.length; i++) if (open[i][0] < open[bi][0]) bi = i; const [, x, y] = open.splice(bi, 1)[0], k = y * w + x, c = best.get(k), za = Z(x, y);
      if ((x === tx && y === ty) || (near && Math.hypot(x + .5 - to[0], y + .5 - to[1]) <= near && (!o.ok || o.ok(x + .5, y + .5, za)))) { end = k; break; }
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
        if (!i && !j) continue; const X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= w || Y >= g.h) continue; const zb = Z(X, Y); if (zb === null) continue; if (i && j && (Z(x, Y) === null || Z(X, y) === null || Math.abs(Z(x, Y) - za) > STEP || Math.abs(Z(X, y) - za) > STEP)) continue;
        const dz = zb - za; let extra = 0; if (dz > STEP) { if (!o.climb || (i && j) || this.tile(m, X, Y).noclimb) continue; extra = 30 + dz * 4; } else if (dz < -1) { if (!o.climb || (i && j)) continue; extra = 25 - dz * 2; } else if (dz < -STEP && o.who) continue;
        if (o.who && this.waterAt(m, X + .5, Y + .5) !== null && !o.swims && this.waterAt(m, X + .5, Y + .5) - this.floor(m, X + .5, Y + .5) > 1.3) continue; if (o.water && !(this.waterAt(m, X + .5, Y + .5) - this.floor(m, X + .5, Y + .5) > .3)) continue;
        const nc = c + Math.hypot(i, j) + extra, K = Y * w + X; if (best.has(K) && best.get(K) <= nc) continue; best.set(K, nc); prev.set(K, k); open.push([nc + Math.hypot(X - tx, Y - ty), X, Y]);
      }
    }
    if (end === null) return null; const path = []; for (let k = end; k !== undefined; k = prev.get(k)) path.unshift([k % w + .5, Math.floor(k / w) + .5]); if (path.length > 1) path.shift(); else if (!near) path[0] = [to[0], to[1]];
    let up = 0, down = 0, za = z0; for (const p of path) { const b = Z(Math.floor(p[0]), Math.floor(p[1])); if (b - za > STEP) up = Math.max(up, b - za); if (b - za < -1) down = Math.max(down, za - b); za = b; } return { path, up, down };
  }
  plan(x, y) { const a = this.way(this.s.map, [this.s.x, this.s.y], [x, y]); if (a) return a; return this.way(this.s.map, [this.s.x, this.s.y], [x, y], { climb: true }); }
  length(p) { let d = 0, a = [this.s.x, this.s.y]; for (const b of p.path) { d += Math.hypot(b[0] - a[0], b[1] - a[1]); a = b; } return d; }
  /* ---------- what the player can do ---------- */
  busy() { return !!this.s.act; }
  go(x, y, pace, then, care) { let p = this.plan(x, y); if (!p) { const q = this.way(this.s.map, [this.s.x, this.s.y], [x, y], { near: 2.5, climb: true, ok: (a, b) => this.line(this.s.map, [a, b, this.z(this.s.map, a, b) + 1], [x, y, this.z(this.s.map, a, b) + 1]) !== false }); if (q) p = q; } if (!p) { this.out.push({ text: "You can't see a way to get there.", how: "no" }); return false; } const e = p.path[p.path.length - 1]; if (Math.hypot(e[0] - this.s.x, e[1] - this.s.y) > 1.5) this.s.head = Math.atan2(e[1] - this.s.y, e[0] - this.s.x); this.s.act = { type: "go", path: p.path, pace: pace || "run", then: then || null, care: care ? 1 : 0 }; return true; }
  /* every square that can be walked to from here within so many metres, without a climb or a drop */
  flood(max) { const s = this.s, m = s.map, g = this.grid[m], w = g.w, cost = new Map(), Z = new Map(), z = (x, y) => { const k = y * w + x; if (!Z.has(k)) Z.set(k, this.blocked(m, x + .5, y + .5) ? null : this.z(m, x + .5, y + .5)); return Z.get(k); }; const a = Math.floor(s.x), b = Math.floor(s.y), Q = [[a, b]]; Z.set(b * w + a, this.z(m, s.x, s.y)); cost.set(b * w + a, 0);
    while (Q.length) { const [x, y] = Q.shift(), c = cost.get(y * w + x), za = z(x, y); for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { if (!i && !j) continue; const X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= w || Y >= g.h) continue; const zb = z(X, Y); if (zb === null || zb - za > STEP || zb - za < -1) continue; if (i && j && (z(x, Y) === null || z(X, y) === null || Math.abs(z(x, Y) - za) > STEP || Math.abs(z(X, y) - za) > STEP)) continue; const n = c + Math.hypot(i, j), K = Y * w + X; if (n > max || (cost.has(K) && cost.get(K) <= n + 1e-6)) continue; cost.set(K, n); Q.push([X, Y]); } }
    return [...cost].map(([k, c]) => [k % w + .5, Math.floor(k / w) + .5, c]); }
  /* towards a spot that may be unseen, or solid: as near to it as the floor goes */
  toward(x, y, pace) { const s = this.s, d0 = this.dist(x, y); let best = null; for (const [X, Y, c] of this.flood(d0 * 1.6 + 5)) { const d = Math.hypot(X - x, Y - y) + c * .02; if (!best || d < best[0]) best = [d, X, Y]; } if (!best || Math.hypot(best[1] - s.x, best[2] - s.y) < .8) { this.out.push({ text: "There's no way on there from here.", how: "no" }); return false; } if (!this.go(best[1], best[2], pace)) return false; s.act.until = "room"; return true; }
  /* a direction in words, against the way they were last going: never against a turn of the head in a fight */
  angle(dir) { const C = { east: 0, "south-east": 1, south: 2, "south-west": 3, west: 4, "north-west": 5, north: 6, "north-east": 7, e: 0, se: 1, s: 2, sw: 3, w: 4, nw: 5, n: 6, ne: 7 }, k = String(dir).toLowerCase().replace(/^(north|south)[ _]?(east|west)$/, "$1-$2"), h = this.s.head ?? this.s.face; if (k in C) return C[k] * Math.PI / 4; const R = { forward: 0, forwards: 0, ahead: 0, on: 0, right: 1, back: 2, backwards: 2, left: 3 }; if (!(k in R)) throw Error("no direction " + dir); return h + R[k] * Math.PI / 2; }
  goDir(dir, dist, pace) { const s = this.s, a = this.angle(dir), D = Math.max(1, Math.min(60, dist || 14)); let best = null; for (const [X, Y, c] of this.flood(D * 1.5 + 3)) { const p = (X - s.x) * Math.cos(a) + (Y - s.y) * Math.sin(a), q = Math.abs((Y - s.y) * Math.cos(a) - (X - s.x) * Math.sin(a)); if (p < .7) continue; const v = Math.abs(D - p) + q * .6 + c * .02; if (!best || v < best[0]) best = [v, X, Y]; } if (!best) { this.out.push({ text: `There's no way on ${dir} from here.`, how: "no" }); return false; } const X = best[1], Y = best[2]; if (!this.go(X, Y, pace)) return false; s.head = a; if (!dist) s.act.until = "room"; return true; }
  wait(sec) { this.s.act = { type: "wait", t: sec }; }
  face(a) { this.s.face = turnTo(ang(a)); this.perceive(); }
  targets(verb) { return { look: 3, use: REACH, hit: REACH + .4, take: REACH, give: REACH }[verb] || 0; }
  /* verb: look use hit shoot take give(item). On a thing. Walks up to it first where it has to. */
  act(verb, id, pace, item) {
    const isFoe = !!this.s.foes[id], t = isFoe ? this.s.foes[id] : this.get(id), s = this.s, r = this.targets(verb);
    if (verb === "shoot") return this.shoot(id, isFoe);
    if (isFoe && verb === "look" && !this.foeDef[id].friend) { s.act = { type: "do", verb, id, t: 1 }; return true; }
    const reach = (x, y, z) => { const zb = isFoe ? this.z(t.map, t.x, t.y) : this.zbase(t); return isFoe || Math.abs(zb - z) < 2.6 + (verb === "look" ? 1.5 : 0) && this.line(s.map, [x, y, z + 1.4], [t.x, t.y, zb + t.size[2] * .5], id) === true; }, edge = isFoe ? 0 : Math.min(1.4, Math.max(...this.box(t)) / 2 - .2);
    if (Math.hypot(t.x - s.x, t.y - s.y) <= r + Math.max(0, edge) && reach(s.x, s.y, this.z(s.map, s.x, s.y))) { s.act = { type: "do", verb, id, item, t: verb === "look" ? 1 : .6 }; return true; }
    const p = this.way(s.map, [s.x, s.y], [t.x, t.y], { near: r + Math.max(0, edge), ok: reach });
    if (!p) { if (verb === "look" && !isFoe) { const far = this.dist(t.x, t.y); let b = null; for (const [X, Y, c] of far > 5 ? this.flood(far * 1.6 + 5) : []) { const d = Math.hypot(X - t.x, Y - t.y) + c * .02; if (!b || d < b[0]) b = [d, X, Y]; } const then = { type: "do", verb: "far", id, t: .5 }; if (b && b[0] < far - 3 && this.go(b[1], b[2], pace, then)) return true; s.act = then; return true; } this.out.push({ text: "You can't get to it from here.", how: "no" }); return false; }
    s.act = { type: "go", path: p.path, pace: pace || "run", then: { type: "do", verb, id, item, t: verb === "look" ? 1 : .6 } }; return true;
  }
  finish(a) { this.ended = (this.ended || 0) + 1;
    const s = this.s, id = a.id, isFoe = !!s.foes[id];
    if (isFoe) { const f = s.foes[id], d = this.foeDef[id]; s.face = Math.atan2(f.y - s.y, f.x - s.x); if (this.fire(a.verb, id, a.item) !== undefined || this.has(a.verb, id)) return; if (a.verb === "hit") return this.strikeFirst(id, "hit"); this.say(a.verb === "look" ? d.look || d.name + "." : "They don't answer."); return; }
    const t = this.get(id); if (t.gone) return; s.face = Math.atan2(t.y - s.y, t.x - s.x) || s.face; if (a.verb === "look") s.looked[id] = 1;
    const own = this.has(a.verb, id); let r = this.fire(a.verb, id, a.item);
    if (own && r !== false) return;
    if (a.verb === "far" && !t.far && this.dist(t.x, t.y) < 9) { s.looked[id] = 1; return this.say(t.look || `${t.name}.`); } if (a.verb === "far") return this.say(t.far || `${t.name}. It's too far off to make out more.`);
    if (a.verb === "look") { if (t.read) return this.read(t.name, t.read); return this.say(t.look || `${t.name}. Nothing more to see.`); }
    if (a.verb === "take") { if (t.item) { this.give(t.item, t.count || 1); this.gone(id); return this.say(t.got || `You take it. ${this.itemName(t.item)}.`); } return this.say("You can't take that."); }
    if (a.verb === "use") {
      if (t.to && typeof t.to === "object") return this.tele(t.to.map, t.to.at, t.to.face);
      if (t.kind === "door" || t.kind === "gate" && t.byhand) { if (t.lock) { if (this.holds(t.lock)) { this.set(id, { lock: null }); this.say("The key turns."); } else return this.say(t.locked || "It's locked."); } if (t.barred) return this.say(t.barred); t.open > .5 ? this.shut(id) : this.open(id); this.s.act = { type: "wait", t: .8 }; return this.noise(5); }
      if (t.kind === "bed") return this.rest(); if (t.item) return this.finish({ ...a, verb: "take" }); if (t.read) return this.read(t.name, t.read); return this.say("Nothing happens.");
    }
    if (a.verb === "hit") { this.noise(12); if (t.life) { const l = t.life - 1; this.set(id, { life: l }); if (l <= 0) return this.smash(id); return this.say("It cracks, and holds."); } return this.say("You hit it. It doesn't mind."); }
    if (a.verb === "give") return this.say("That does nothing here.");
  }
  rest() { const s = this.s; if (Object.values(s.foes).some(f => f.state === "hunt" && f.map === s.map && f.life > 0)) return this.say("You can't sleep with somebody after you."); s.hp = this.b.health; s.st = this.b.stamina; s.mg = this.b.magicka || 0; s.act = null; this.fire("rest"); this.saved = this.snapshot(); this.say("You sleep, and wake whole. The game is saved here."); }
  smash(id) { this.set(id, { gone: true }); this.fire("broken", id); this.say(this.get(id).broke || "It breaks."); }
  shoot(id, isFoe) {
    const s = this.s, t = isFoe ? s.foes[id] : this.get(id), mage = this.build === "mage"; if (mage ? s.mg < 12 : !this.holds("arrows")) { this.out.push({ text: mage ? "You haven't the magicka." : "You have no arrows.", how: "no" }); return false; }
    const h = isFoe ? ((this.foeDef[id].size || [0, 0, 1.8])[2]) * .6 : t.size[2] * .5, z = (isFoe ? this.z(t.map, t.x, t.y) + t.fly : this.zbase(t)) + h, l = this.line(s.map, [s.x, s.y, this.eye()], [t.x, t.y, z], id);
    s.face = Math.atan2(t.y - s.y, t.x - s.x); mage ? s.mg -= 12 : this.drop("arrows"); s.act = { type: "shot", id, isFoe, ok: l === true, by: l.id, t: .8 }; return true;
  }
  shotLands(a) { this.ended = (this.ended || 0) + 1; const mage = this.build === "mage"; if (!a.ok) { if (a.by) { this.fire("shoot", a.by, mage ? "fire" : "arrow"); } return this.say("It strikes something on the way."); }
    if (a.isFoe) return this.strikeFirst(a.id, "shoot"); const had = this.has("shoot", a.id); const r = this.fire("shoot", a.id, mage ? "fire" : "arrow"); if (had && r !== false) return; const t = this.get(a.id); if (t.life) { this.set(a.id, { life: t.life - 1 }); if (t.life <= 1) return this.smash(a.id); } this.say("You hit it. Nothing comes of it."); }
  one(k) { const w = this.bands.worth && this.bands.worth[this.d.band]; return w ? Math.max(.25, w[this.build] / (4 * w["health-first"])) * k : k / 2; }
  strikeFirst(id, how) { const f = this.s.foes[id], sneaky = f.state !== "hunt"; this.wound(id, this.one(sneaky ? (how === "hit" ? 3 : 2) : 1), how, sneaky && f.sus < .35); if (f.life > 0) this.out.push({ text: `${how === "hit" ? "The blow" : this.build === "mage" ? "The fire" : "The arrow"} hits ${this.callIt(id)}, who stays standing.`, how: "good" }); if (f.life > 0) { this.wake(id); this.shout(id); } else if (how === "hit") this.noise(3); }
  drink(item) { const s = this.s; if (!this.holds(item)) return false; const p = this.fire("item", item); if (p !== undefined) return true; const d = (this.d.items || {})[item]; if (item === "health") this.heal(this.b.health * .5); else if (item === "stamina") s.st = Math.min(this.b.stamina, s.st + 75); else if (item === "magicka") s.mg = Math.min(this.b.magicka || 0, s.mg + 60); else { if (d && d.read) this.read(d.name, d.read); else this.say(d && d.look ? d.look : "You turn it over in your hands."); return true; } this.drop(item); return true; }
  noise(r) { const s = this.s; for (const [id, f] of Object.entries(s.foes)) if (f.map === s.map && f.life > 0 && !f.gone && !["hunt", "hid", "sent"].includes(f.state)) { const d = this.dist(f.x, f.y), hears = (this.foeDef[id].hear === undefined ? 1 : this.foeDef[id].hear) * (f.state === "asleep" ? .4 : 1); if (d < r * hears) this.suspect(id, [s.x, s.y]); } }
  suspect(id, at) { const f = this.s.foes[id], d = this.foeDef[id]; if (d.deaf || f.life <= 0 || f.state === "hunt") return; if (this.fire("suspect", id, at) === false) return; f.state = "look"; f.goal = [...at]; f.path = null; f.w = 6; if (this.seesFoe(id)) this.say(`${d.name} turns towards the noise.`); }
  shout(id) { const f = this.s.foes[id], d = this.foeDef[id]; for (const [o, g] of Object.entries(this.s.foes)) if (o !== id && g.map === f.map && g.life > 0 && !g.gone && !["hid", "hunt"].includes(g.state) && d.band && this.foeDef[o].band === d.band && Math.hypot(g.x - f.x, g.y - f.y) < (d.shout || 14)) this.wake(o); }
  wound(id, n, how, sneaky) { const f = this.s.foes[id], d = this.foeDef[id]; if (this.fire("hurt", id, n, how) === false) return; f.life -= n; if (sneaky) this.out.push({ text: `${this.callIt(id)} hadn't seen the character.`, how: "good" });
    if (f.life <= 0) { f.life = 0; if (this.fire("beaten", id, how) === true) return; f.state = "dead"; f.path = null; if (this.s.fight && this.s.fight.now && this.s.fight.now.foe === id) this.s.fight.now = null; this.out.push({ text: `${this.callIt(id)} is down and dead. ${d.dies || ""}`, how: "good" }); this.stop = true; this.fire("dead", id); } }
  /* ---------- the clock ---------- */
  run(max) { let n = 0; this.stop = false; do { this.tick(.1); n += .1; } while (this.s.act && !this.stop && !this.dead && !this.modal && n < (max || 600)); return n; }
  tick(dt) {
    const s = this.s; if (this.dead || s.won || this.modal) return; s.t += dt;
    for (const id in s.th) { const o = s.th[id], t = this.thingDef[id]; if (o.to !== undefined) { const v = o.open === undefined ? t.open : o.open, n = v < o.to ? Math.min(o.to, v + o.rate * dt) : Math.max(o.to, v - o.rate * dt); o.open = n; if (n === o.to) { delete o.to; this.fire(n > .5 ? "opened" : "shut", id); } this.touch(); if (n < .6 && v >= .6) this.crush(id); }
      if (o.path && o.path.length) this.roll(id, o, dt); }
    for (const [id, p] of Object.entries(s.pools)) if (p.to !== undefined) { p.level = p.level < p.to ? Math.min(p.to, p.level + p.rate * dt) : Math.max(p.to, p.level - p.rate * dt); if (p.level === p.to) { delete p.to; this.fire("filled", id); } }
    if (this.dead) return;
    if (s.q.length) { const due = s.q.filter(q => q[0] <= s.t).sort((a, b) => a[0] - b[0]); if (due.length) { s.q = s.q.filter(q => q[0] > s.t); for (const q of due) { if (q[1] === "_follow") { const [id, m, at] = q[2], f = s.foes[id]; if (f.life > 0 && f.state === "hunt" && s.map === m) { this.place(id, m, at); this.hear("Somebody comes through after you.", at); } } else if (q[1] === "_steps") this.later && this.later(q[2]); else this.fire("timer", q[1], q[2]); } } }
    if (this.film && (this.filmN = (this.filmN || 0) + 1) % 3 === 1 && this.film.length < 1200) this.film.push(this.frame());
    this.hazards(); if (this.dead) return; this.player(dt); if (this.dead) return; for (const id in s.foes) this.foeTick(id, dt); this.zones(); this.fire("tick", undefined, dt);
    const n = Math.floor(s.t * 5); if (n !== this.lastP) { this.lastP = n; this.perceive(); } if (!s.fight && !this.dead) this.maybeFight(); else if (s.fight && s.act && !s.fight.now && !this.dead && !this.modal && this.foesNear().some(id => this.movesOf(id).some(a => this.canHit(id, a)))) { this.nextBlow(); if (s.fight && s.fight.now) this.stop = true; }
  }
  /* where everybody is at this moment, so that the page can show what moved while a turn was carried out */
  frame() { const s = this.s, F = {}, H = {}; for (const id in s.foes) { const f = s.foes[id]; if (f.map === s.map && !f.gone) F[id] = [f.x, f.y, f.face, f.vis, f.state, f.life]; } for (const id in s.th) { const o = s.th[id]; if (o.path || o.to !== undefined) H[id] = [o.at, o.open]; } return { map: s.map, x: s.x, y: s.y, face: s.face, up: s.up, F, H, L: Object.fromEntries(Object.entries(s.pools).filter(p => p[1].to !== undefined).map(p => [p[0], p[1].level])) }; }
  crush(id) { const t = this.get(id), s = this.s; if (t.map === s.map && this.covers(t, s.x, s.y, .3)) { if (t.kills) return this.hurt(9999, t.kills); const a = s.face + Math.PI; s.x -= Math.cos(a) * -.8; s.y -= Math.sin(a) * -.8; } }
  roll(id, o, dt) { const t = this.get(id), p = o.path[0], dx = p[0] + .5 - t.x, dy = p[1] + .5 - t.y, d = Math.hypot(dx, dy), n = (o.speed || 1) * dt; o.at = d <= n ? [...p] : [t.at[0] + dx / d * n, t.at[1] + dy / d * n]; this.touch(); const s = this.s, u = this.get(id);
    if (t.solid && t.map === s.map && !t.stand && this.covers(u, s.x, s.y, .25)) { const nx = s.x + (d ? dx / d : 0) * (n + .1), ny = s.y + (d ? dy / d : 0) * (n + .1); if (this.blocked(s.map, nx, ny, id)) this.hurt(9999, t.kills || "It crushed you against the wall."); else { s.x = nx; s.y = ny; if (t.runs) this.trap(t.runs); } }
    if (t.carries && t.map === s.map && this.covers(t, s.x, s.y, 0)) { s.x += u.x - t.x; s.y += u.y - t.y; }
    for (const [f, g] of Object.entries(s.foes)) if (t.solid && g.map === t.map && g.life > 0 && t.runs && this.covers(u, g.x, g.y, .2)) this.wound(f, 99, "crushed");
    if (d <= n) { o.path.shift(); if (!o.path.length) { o.path = null; this.fire("arrive", id); } } }
  hazards() { const s = this.s; for (const id in this.hazDef) { const h = this.hazDef[id], o = s.haz[id]; if (!o.on || s.t < o.n) continue; o.n = Math.max(o.n + (h.every || 1), s.t - .05); o.last = s.t; const [x, y, w, d] = h.area;
      const hit = (px, py, pz, m) => { if (h.map !== m || px < x || py < y || px >= x + w || py >= y + d) return false; if (h.high !== undefined && pz > h.high) return false; if (h.from) { const z = pz + .9, src = h.from.length ? [h.from[0] + .5, h.from[1] + .5, z] : { N: [px, y - .4, z], S: [px, y + d + .4, z], W: [x - .4, py, z], E: [x + w + .4, py, z] }[h.from]; const l = this.line(m, [px, py, z], src); if (l !== true && !l.wall) return false; } return true; };
      if (hit(s.x, s.y, this.z(s.map, s.x, s.y), s.map)) { if (this.fire("hazard", id) !== false) { if (h.kills) this.hurt(9999, h.kills); else this.trap(h.how || "You were hit.", h.share); if (!this.dead) this.out.push({ text: h.say || "You're hit.", how: "bad" }); } if (this.dead) return; }
      if (h.foes !== false) for (const [f, g] of Object.entries(s.foes)) if (g.life > 0 && !g.gone && g.state !== "hid" && hit(g.x, g.y, this.z(g.map, g.x, g.y), g.map)) this.wound(f, h.toll || 1, "hazard"); } }
  player(dt) {
    const s = this.s, a = s.act, m = s.map, depth = (this.waterAt(m, s.x, s.y) === null ? 0 : this.waterAt(m, s.x, s.y) - this.floor(m, s.x, s.y)), c = this.tile(m, s.x, s.y);
    const moving = a && (a.type === "climb" || a.type === "go" && a.pace === "sprint"); if (!moving && !s.up) s.st = Math.min(this.b.stamina, s.st + (s.fight ? 9 : 50) * dt); s.mg = Math.min(this.b.magicka || 0, s.mg + 1.5 * dt);
    if (c.ceil !== undefined && depth > 1.3 && this.waterAt(m, s.x, s.y) > c.h + c.ceil - .25) { s.breath = (s.breath === null ? 20 : s.breath) - dt; if (s.breath < 6 && s.breath + dt >= 6) this.say("Your chest is starting to burn."); if (s.breath <= 0) this.hurt(this.b.health * .12 * dt * 3, "You drowned."); } else s.breath = null;
    s.low = !!(a && a.pace === "creep") || (!a && s.low); if (!a) return;
    if (a.type === "wait") { a.t -= dt; if (a.t <= 0) s.act = null; return; } if (a.type === "do" || a.type === "shot") { a.t -= dt; if (a.t <= 0) { s.act = null; a.type === "shot" ? this.shotLands(a) : this.finish(a); } return; }
    if (a.type === "climb") return this.climbing(a, dt);
    if (a.type !== "go") return; let pace = a.pace; if (pace === "sprint") { s.st -= 12 * dt; if (s.st <= 0) { s.st = 0; a.pace = "run"; } }
    let v = SPEED[pace], n; if (depth > 1.3) v = pace === "creep" || pace === "walk" ? 1.2 : 2.6; else if (depth > .3) v = v * (depth > .8 ? .5 : .7); n = v * dt;
    while (n > 0 && a.path.length) { const p = a.path[0], dx = p[0] - s.x, dy = p[1] - s.y, d = Math.hypot(dx, dy); if (d > .02) s.face = Math.atan2(dy, dx);
      if (Math.floor(p[0]) !== Math.floor(s.x) || Math.floor(p[1]) !== Math.floor(s.y)) { const dz = this.z(m, p[0], p[1]) - this.z(m, s.x, s.y); if (this.blocked(m, p[0], p[1])) { s.act = null; this.say("Something's in the way."); return; } if (dz > STEP) { s.act = { type: "climb", to: p, h: dz, done: 0, rest: a }; return; } if (dz < -1 && a.care && !c.noclimb && !this.tile(m, p[0], p[1]).noclimb && this.waterAt(m, p[0], p[1]) === null) { s.x = p[0]; s.y = p[1]; s.up = -dz; s.act = { type: "climb", down: 1, to: p, h: -dz, done: 0, rest: a }; return; } if (dz < -1) { s.x = p[0]; s.y = p[1]; a.path.shift(); this.fall(-dz); if (!a.path.length || this.dead) { s.act = this.dead ? null : a.then; } return; } }
      if (d <= n) { s.x = p[0]; s.y = p[1]; n -= d; a.path.shift(); } else { s.x += dx / d * n; s.y += dy / d * n; n = 0; } }
    this.stepN = (this.stepN || 0) + v * dt; if (this.stepN > 1.5) { this.stepN = 0; this.noise((c.loud ? 2.2 : 1) * NOISE[pace]); } this.enterRoom(); if (!a.path.length && s.act === a) { s.act = a.then || null; if (!a.then) this.fire("stopped"); }
  }
  climbing(a, dt) { const s = this.s; if (a.down) { s.st -= CLIMB.cost * dt; a.done += CLIMB.v * dt; s.up = Math.max(0, a.h - a.done); if (a.done >= a.h) { s.up = 0; a.rest.path.shift(); s.act = a.rest.path.length ? a.rest : a.rest.then; this.say("They've climbed down."); this.enterRoom(); } else if (s.st <= 0) { const h = s.up; s.st = 0; s.up = 0; s.act = null; this.say("Their arms give out, and they fall."); this.fall(h); } return; } s.st -= CLIMB.cost * dt; a.done += CLIMB.v * dt; s.up = a.done; const left = a.h - a.done;
    if (a.done >= a.h) { s.st = Math.max(0, s.st - CLIMB.top); s.up = 0; s.x = a.to[0]; s.y = a.to[1]; a.rest.path.shift(); s.act = a.rest.path.length ? a.rest : a.rest.then; this.enterRoom(); return; }
    if (s.st <= 0) { s.st = 0; s.up = 0; s.act = null; this.say("Your arms give out, and you fall."); this.fall(a.done); return; }
    if (s.st < 20 && !a.warned) { a.warned = 1; const m = `Your arms are shaking. There's still about ${Math.max(1, Math.round(left))} metre${left >= 1.5 ? "s" : ""} to go.`; const o = [["Go on", () => { }]]; if (this.holds("stamina")) o.push(["Drink a stamina potion", g => { g.drink("stamina"); a.warned = 0; }]); o.push(["Let go", g => { g.s.up = 0; g.s.act = null; g.fall(a.done); }]); this.ask(m, o); } }
  fall(h) { const s = this.s, w = this.waterAt(s.map, s.x, s.y); if (w !== null && w - this.floor(s.map, s.x, s.y) > 1.3) return this.out.push({ text: "You hit the water.", how: "say" }); if (h > 4) this.hurt(Math.pow(h - 4, 1.5) * 9, "The fall killed you."); if (!this.dead) this.out.push({ text: h > 4 ? "You land badly." : "You drop down.", how: "say" }); this.noise(10); this.stop = this.stop || h > 4; this.enterRoom(); this.fire("fell", undefined, h); }
  blind() { return this.light(this.s.map, this.s.x, this.s.y) < DARK; }
  enterRoom() { const s = this.s, r = this.room(); if (r && this.blind()) { if (s.in !== r.id) { s.in = r.id; if (!s.rooms[r.id]) { this.out.push({ text: r.dark || "It's too dark to see further than an arm's length.", how: "room", title: "", id: r.id }); this.stop = true; } this.fire("room", r.id); } return; } if (r && s.in === r.id && !s.rooms[r.id]) s.in = null; if (r && s.in !== r.id) { s.in = r.id; if (!s.rooms[r.id]) { s.rooms[r.id] = 1; if (this.first) this.perceive(true); this.out.push({ text: r.look || r.name || "", how: "room", title: r.name, id: r.id }); this.stop = true; } this.fire("room", r.id); } }
  zones() { const s = this.s; for (const id in this.zoneDef) { const z = this.zoneDef[id], [x, y, w, h] = z.area, over = (m, X, Y) => m === z.map && X >= x && Y >= y && X < x + w && Y < y + h; const me = over(s.map, s.x, s.y) && !(z.ground && s.up > 0); if (me && !s.inz[id]) { s.inz[id] = 1; this.fire("enter", id); if (this.dead) return; } else if (!me && s.inz[id]) { delete s.inz[id]; this.fire("leave", id); }
      if (z.weight) { let w8 = me ? "you" : null; if (!w8) for (const [f, g] of Object.entries(s.foes)) if (g.life > 0 && !g.gone && g.state !== "hid" && !g.fly && over(g.map, g.x, g.y)) w8 = f; if (!w8 && z.weight !== "living") for (const t of this.things(z.map)) if (t.heavy && over(t.map, t.x, t.y)) w8 = t.id; if (w8 && !s.pr[id]) { s.pr[id] = w8; this.fire("press", id, w8); } else if (!w8 && s.pr[id]) { delete s.pr[id]; this.fire("release", id); } } } }
  /* the light on the side of a thing that faces the player: a wall, or the first step into a dark doorway, is seen from a lit room */
  lit(X, Y, d) { const s = this.s, k = Math.max(0, 1 - 1.2 / Math.max(1.2, d)); return Math.max(this.light(s.map, X, Y), this.light(s.map, s.x + (X - s.x) * k, s.y + (Y - s.y) * k)); }
  perceive(all) {
    const s = this.s, g = this.grid[s.map], L = Math.ceil(g.w * g.h);
    // while the player only watches, the squares in sight stay as they are, and only who's in them is looked at again
    if (this.idle && this.now && this.idleKey === (this.idleKey = [s.map, s.x, s.y, s.face, this.geo || 0, s.torch, Math.floor(s.t)].join())) return this.meet(all);
    let a = this.seenArr && this.seenArr.m === s.map && this.seenArr.src === s.seen[s.map] ? this.seenArr.a : null; if (!a) { a = new Uint8Array(L); const t = s.seen[s.map] || ""; for (let i = 0; i < t.length; i++) if (t[i] === "1") a[i] = 1; }
    const now = this.now = new Uint8Array(L), z = this.eye(), R = 40;
    for (let y = Math.max(0, Math.floor(s.y - R)); y < Math.min(g.h, s.y + R); y++) for (let x = Math.max(0, Math.floor(s.x - R)); x < Math.min(g.w, s.x + R); x++) { const i = y * g.w + x, c = this.tile(s.map, x, y); if (c.none) continue; const X = x + .5, Y = y + .5, d = Math.hypot(X - s.x, Y - s.y); if (d > SHAPE && this.lit(X, Y, d) < DARK) continue;
      if (c.wall) { const k = Math.max(0, 1 - 1.05 / Math.max(1.05, d)), px = s.x + (X - s.x) * k, py = s.y + (Y - s.y) * k; let ok = this.line(s.map, [s.x, s.y, z], [px, py, z]) === true; if (ok) now[i] = 1; } else { const fz = Math.max(this.floor(s.map, X, Y), this.waterAt(s.map, X, Y) === null ? -99 : this.waterAt(s.map, X, Y)); if (this.line(s.map, [s.x, s.y, z], [X, Y, fz + .1]) === true || d < 1.5) now[i] = 1; } if (now[i]) a[i] = 1; }
    s.seen[s.map] = Array.from(a, v => v ? "1" : "0").join(""); this.seenArr = { m: s.map, a, src: s.seen[s.map] }; this.meet(all);
  }
  meet(all) { const s = this.s;
    for (const t of this.things(s.map)) if (this.seesThing(t, true)) s.met[t.id] = 1;
    for (const [id, f] of Object.entries(s.foes)) if (this.seesFoe(id, all)) { const was = f.vis; f.vis = 1; f.last = [f.x, f.y, s.t]; if (!f.known) { f.known = 1; this.number(id); if (f.life > 0) { this.stop = true; this.out.push({ text: (this.foeDef[id].sight || "Somebody comes into view.") + ` (${this.callIt(id)}, ${this.where(f.x, f.y)})`, how: "see" }); } } else if (!was && f.state === "hunt") this.stop = true; } else f.vis = 0;
  }
  /* ---------- the others ---------- */
  alert(id) { // how fast this one is becoming sure of the player, a second: 0 when they can't see them
    const s = this.s, f = s.foes[id], d = this.foeDef[id]; if (f.state === "asleep" || d.blind || f.map !== s.map) return 0; const r = this.dist(f.x, f.y), a = Math.abs(turnTo(Math.atan2(s.y - f.y, s.x - f.x) - f.face)); if (a > (d.wide || 75) * Math.PI / 180) return 0;
    const l = this.light(s.map, s.x, s.y), pace = s.act && s.act.pace, range = (d.see || 18) * (.25 + .75 * l) * (s.low ? .55 : 1) * (pace === "run" || pace === "sprint" ? 1.25 : 1); if (r > range) return 0;
    if (this.line(s.map, [f.x, f.y, this.z(f.map, f.x, f.y) + 1.6], [s.x, s.y, this.z(s.map, s.x, s.y) + s.up + (s.low ? .9 : 1.5)]) !== true) return 0; return .4 + 2.2 * (1 - r / range);
  }
  /* one that has been given nonsense to do stands still, and never stops the game */
  foeTick(id, dt) { try { return this.foeMind(id, dt); } catch (e) { const f = this.s.foes[id]; this.faults = [...(this.faults || []), `${id}: ${e.message}`].slice(-9); f.state = f.state === "hid" ? "hid" : "still"; f.path = null; f.goal = null; } }
  foeMind(id, dt) {
    const s = this.s, f = s.foes[id], d = this.foeDef[id]; if (f.gone || f.life <= 0 || f.state === "hid") return; if (this.fire("mind", id, dt) === false) return; const near = f.map === s.map;
    if (near && !d.friend && f.state !== "hunt") { const a = this.fire("alert", id) ?? this.alert(id); if (a > 0) { f.sus = Math.min(1, f.sus + a * dt); if (f.sus > .35 && !f.warned) { f.warned = 1; if (f.vis) this.say(`${d.name} has noticed something.`); } if (f.sus >= 1) { this.wake(id); this.fire("spotted", id); this.say(f.vis ? d.cry || `${d.name} has seen you.` : /^(man|person)$/.test(d.kind || "") || (d.size || [.7])[0] < 1 && !/alit|spider|snake|rat|dog|fish|centipede|croc/i.test(d.name) ? "Somebody shouts, out of sight." : "Something out of sight has turned this way, and it's coming."); this.shout(id); } } else { f.sus = Math.max(0, f.sus - dt * .15); if (!f.sus) f.warned = 0; } }
    if (f.state === "still" || f.state === "asleep") return; const v = f.state === "hunt" ? d.speed || 4.5 : d.pace || 1.14;
    if (f.state === "patrol") { const p = d.patrol[f.i % d.patrol.length]; if (f.w > 0) { f.w -= dt; if (f.w <= 0) f.i++; return; } if (this.walkFoe(id, [p.at[0] + .5, p.at[1] + .5], v, dt)) { f.w = p.wait || .01; if (p.face !== undefined) f.face = ang(p.face); this.fire("post", id, f.i % d.patrol.length); } return; }
    if (f.state === "sent") { if (this.walkFoe(id, f.goal, d.pace || 1.14, dt)) { f.state = "still"; const t = f.then; f.then = null; if (t) this.fire("timer", t, id); } return; }
    if (f.state === "look") { if (Math.hypot(f.goal[0] - f.x, f.goal[1] - f.y) > 1.5 && this.walkFoe(id, f.goal, v * 1.3, dt) === false) return; f.w -= dt; f.face += dt * .9; if (f.w <= 0) { this.calm(id); if (!d.patrol) { f.state = "sent"; f.goal = [d.at[0] + .5, d.at[1] + .5]; f.then = null; f.path = null; } } return; }
    if (f.state === "hunt") { if (!near) return; const see = this.line(s.map, [f.x, f.y, this.z(f.map, f.x, f.y) + 1.5], [s.x, s.y, this.z(s.map, s.x, s.y) + 1.2]) === true; if (see) { f.seen = [s.x, s.y]; f.lost = 0; } else f.lost = (f.lost || 0) + dt; if (f.lost > (d.gives_up || 12)) { f.state = "look"; f.goal = f.seen; f.w = 14; f.sus = .3; this.fire("lost", id); return; }
      const r = this.dist(f.x, f.y), reach = this.reachOf(id); f.face = Math.atan2(s.y - f.y, s.x - f.x); if (d.holds || (f.down || 0) > s.t) return; if (see && r <= Math.min(reach, d.keep || reach) * .85) return; this.walkFoe(id, f.seen, v, dt, true); }
  }
  walkFoe(id, to, v, dt, chase) { const f = this.s.foes[id], d = this.foeDef[id]; if (Math.hypot(to[0] - f.x, to[1] - f.y) < .15) { f.path = null; return true; } f.age = (f.age || 0) + dt; const key = Math.floor(to[0]) + "," + Math.floor(to[1]); if (!f.path || f.key !== key && f.age > .5 || !f.path.length) { f.key = key; f.age = 0; const p = d.fly ? { path: [to] } : this.way(f.map, [f.x, f.y], to, { who: id, swims: d.swims, water: d.water, near: chase ? 1.2 : 0 }); if (!p) { f.path = null; f.stuck = 1; return null; } f.stuck = 0; f.path = p.path; }
    let n = v * dt; while (n > 0 && f.path.length) { const p = f.path[0], dx = p[0] - f.x, dy = p[1] - f.y, r = Math.hypot(dx, dy); if (r > .02) f.face = Math.atan2(dy, dx); if (this.blocked(f.map, p[0], p[1], id) && !d.fly) { const dd = this.things(f.map).find(t => t.kind === "door" && !t.lock && !t.barred && this.covers(t, p[0], p[1], .12)); if (dd) this.open(dd.id, .5); else f.path = null; return false; } if (Object.entries(this.s.foes).some(([o, g]) => o !== id && g.map === f.map && g.life > 0 && !g.gone && g.state !== "hid" && Math.hypot(g.x - p[0], g.y - p[1]) < .75 && Math.hypot(g.x - to[0], g.y - to[1]) < Math.hypot(f.x - to[0], f.y - to[1]))) return false; if (r <= n) { f.x = p[0]; f.y = p[1]; n -= r; f.path.shift(); } else { f.x += dx / r * n; f.y += dy / r * n; n = 0; } } return f.path && !f.path.length && !chase ? Math.hypot(to[0] - f.x, to[1] - f.y) < .8 : false; }
  /* ---------- fights ---------- */
  movesOf(id) { const f = this.s.foes[id], m = this.foeDef[id].moves || []; return m.filter(a => (a.stage === undefined || [].concat(a.stage).includes(f.stage)) && !(a.once && f["once_" + a.id]) && !a.combo); }
  reachOf(id) { return Math.max(1.8, ...this.movesOf(id).filter(a => a.sort !== "shot").map(a => a.reach || 2)); }
  foesNear() { const s = this.s; return Object.keys(s.foes).filter(id => { const f = s.foes[id]; return f.state === "hunt" && f.life > 0 && !f.gone && f.map === s.map && this.dist(f.x, f.y) < 28; }); }
  lineTo(id) { const f = this.s.foes[id], s = this.s; return this.line(s.map, [f.x, f.y, this.z(f.map, f.x, f.y) + f.fly + 1.3], [s.x, s.y, this.z(s.map, s.x, s.y) + 1.2]); }
  canHit(id, a) { const f = this.s.foes[id], r = this.dist(f.x, f.y), dz = Math.abs(this.z(f.map, f.x, f.y) + f.fly - this.z(this.s.map, this.s.x, this.s.y) - this.s.up); if (r > (a.reach || 2) || r < (a.min || 0)) return false; if (a.sort !== "shot" && a.sort !== "area" && dz > (a.high || 1.6)) return false; const l = this.lineTo(id); return l === true || (a.sort === "area" && a.cover === false) || (!!l.id && a.breaks && a.sort !== "shot"); }
  maybeFight() { const n = this.foesNear().filter(id => this.movesOf(id).some(a => this.canHit(id, a))); if (!n.length) return; const s = this.s; s.act = null; if (s.up && s.up < 1.6) s.up = 0; s.fight = { n: 0, now: null, open: null }; this.stop = true; this.fire("fight", undefined, n); this.nextBlow(); }
  nextBlow() { const s = this.s, F = s.fight; if (!F) return; F.now = null; const near = this.foesNear(); if (!near.length || (!near.some(id => this.dist(s.foes[id].x, s.foes[id].y) < 16 && this.lineTo(id) === true) && (F.away = (F.away || 0) + 1) > 2)) { s.fight = null; return; } if (near.some(id => this.lineTo(id) === true)) F.away = 0;
    let q = []; for (const id of near) { const f = s.foes[id]; if ((f.down || 0) > s.t) continue; const c = f.combo && (this.foeDef[id].moves || []).find(a => a.id === f.combo); f.combo = null; if (c && this.dist(f.x, f.y) <= (c.reach || 2) + 3) { q = [[id, c, 99]]; break; } for (const a of this.movesOf(id)) if (this.canHit(id, a)) q.push([id, a, (a.often || 1) * (F.lastFoe === id && near.length > 1 ? .3 : 1) * (F.last === a.id ? .35 : 1)]); } if (!q.length) return;
    let r = this.rnd() * q.reduce((n, x) => n + x[2], 0), p = q[0]; for (const x of q) { r -= x[2]; if (r <= 0) { p = x; break; } } const [id, a] = p, f = s.foes[id]; F.last = a.id; F.lastFoe = id; if (a.once) f["once_" + a.id] = 1; const seen = !f.unseen && this.sees(f.map, f.x, f.y, this.z(f.map, f.x, f.y) + f.fly + 1.2); f.unseen = 0; F.now = { foe: id, a: a.id, seen, tell: seen ? a.tell : a.hears || `Something moves ${this.where(f.x, f.y)}.` }; if (seen || near.length === 1 && !this.foeDef[id].sneaks) s.face = Math.atan2(f.y - s.y, f.x - s.x); }
  attack() { const n = this.s.fight && this.s.fight.now; return n && (this.foeDef[n.foe].moves || []).find(a => a.id === n.a); }
  /* one exchange of a fight, as the referee judged it: result clean | graze | hit | crushed, strikes the player lands, where both end up */
  exchange(o) {
    const s = this.s, F = s.fight; if (!F || this.dead) return; F.n++; const n = F.now, a = this.attack(), id = this.s.foes[o.foe] ? o.foe : n ? n.foe : this.nearest(), D = this.bands.blow[this.d.band], res = n ? o.result || "hit" : ["hit", "crushed", "graze"].includes(o.result) ? o.result : "clean"; F.away = 0;
    if (o.stamina) s.st = clamp(s.st - Math.max(o.stamina, 15 * Math.min(4, o.strikes || 0)), 0, this.b.stamina); else s.st = Math.max(0, s.st - (n ? 25 : 0) - 18 * Math.min(4, o.strikes || 0));
    if (o.to) { const p = this.way(s.map, [s.x, s.y], [o.to[0] + .5, o.to[1] + .5], { near: 1 }); if (p) { let left = 11, x = s.x, y = s.y; for (const q of p.path) { left -= Math.hypot(q[0] - x, q[1] - y); if (left < 0) break; [x, y] = q; } const went = Math.hypot(x - s.x, y - s.y); s.x = x; s.y = y; if (went > .8) this.out.push({ text: "They've moved to another spot.", how: "say" }); } this.enterRoom(); }
    if (o.foe_to && n) { const f = s.foes[n.foe], d = Math.hypot(o.foe_to[0] + .5 - f.x, o.foe_to[1] + .5 - f.y); if (d < 14 && (!this.blocked(f.map, o.foe_to[0] + .5, o.foe_to[1] + .5, n.foe) || this.foeDef[n.foe].fly)) { f.x = o.foe_to[0] + .5; f.y = o.foe_to[1] + .5; f.path = null; } }
    if (n) { const f = s.foes[n.foe], raw = (typeof a.dmg === "number" ? a.dmg * D.heavy : D[a.dmg || "ordinary"]) * (1 - this.b.armour), k = { clean: 0, graze: .5, hit: 1, crushed: 1.6 }[res]; if (k === undefined) throw Error("result " + res);
      if (k) { this.out.push({ text: `${this.callIt(n.foe)} ${k < 1 ? "catches the player a glancing blow" : k > 1 ? "hits the player as hard as it can" : "hits the player"}.`, how: "bad" }); this.fire("struck", n.foe, a.id); this.hurt(raw * k, a.kills || this.foeDef[n.foe].kills || `${this.foeDef[n.foe].name} killed you.`); if (this.dead) return; }
      this.fire("answered", n.foe, a.id, res); if (a.then && f.life > 0) f.combo = a.then; f.down = s.t + (k ? .4 : 1.2 + (a.opening || 0) * .6); }
    const cap = (n ? (res === "clean" ? (a.opening === undefined ? 1 : a.opening) + 2 : 1) : 3) , hits = Math.min(cap, o.strikes || 0);
    if (hits > 0 && s.foes[id]) { if (o.shot) { const mage = this.build === "mage"; let k = hits; while (k-- && (mage ? s.mg >= 12 : this.holds("arrows"))) { mage ? s.mg -= 12 : this.drop("arrows"); this.wound(id, 1, "shoot"); } } else { this.wound(id, hits, "hit"); } if (s.foes[id].life > 0) this.out.push({ text: `The player lands ${hits === 1 ? "one good blow" : hits + " good blows"} on ${this.callIt(id)}.`, how: "good" }); }
    if (!s.fight || this.dead || this.modal) return; F.now = null; this.pass(1.6); if (!this.dead && s.fight) this.nextBlow();
  }
  /* a jump across: up to 4.5 metres on the level, less upward */
  leap(x, y) { const s = this.s, z0 = this.z(s.map, s.x, s.y), d = Math.hypot(x - s.x, y - s.y), a = Math.atan2(y - s.y, x - s.x), far = Math.min(d, 4.5); s.face = a; s.act = null; s.st = Math.max(0, s.st - 12); let last = [s.x, s.y]; for (let k = .25; k <= far + .01; k += .25) { const X = s.x + Math.cos(a) * k, Y = s.y + Math.sin(a) * k; if (this.blocked(s.map, X, Y) || this.z(s.map, X, Y) - z0 > 1.2) break; last = [X, Y]; } s.x = last[0]; s.y = last[1]; s.t += .8; const z = this.z(s.map, s.x, s.y); this.noise(9); if (z0 - z > 1) this.fall(z0 - z); this.enterRoom(); this.zones(); this.perceive(); this.stop = true; return d <= 4.5; }
  nearest() { const s = this.s; return this.foesNear().sort((a, b) => this.dist(s.foes[a].x, s.foes[a].y) - this.dist(s.foes[b].x, s.foes[b].y))[0]; }
  top(t) { return this.zbase(t) + t.size[2] - this.floorNoStand(t.map, t.x, t.y); }
  pass(sec) { const k = Math.round(sec / .1); for (let i = 0; i < k && !this.dead && this.s.fight && !this.modal; i++) this.tick(.1); }
  shove(id, a, d) { const f = this.s.foes[id]; for (let i = 0; i < d / .25; i++) { const x = f.x + Math.cos(a) * .25, y = f.y + Math.sin(a) * .25; if (this.blocked(f.map, x, y, id)) break; const dz = this.z(f.map, x, y) - this.z(f.map, f.x, f.y); if (dz > 1) break; if (dz < -2 && !this.foeDef[id].fly) { f.x = x; f.y = y; if (this.fire("over", id, -dz) === undefined) { this.out.push({ text: `${this.foeDef[id].name} goes over the edge.`, how: "good" }); this.wound(id, 99, "fall"); } return; } f.x = x; f.y = y; } f.path = null; }
  after_us() { const s = this.s; return Object.keys(s.foes).filter(id => { const f = s.foes[id]; return f.life > 0 && !f.gone && !this.foeDef[id].friend && ["hunt", "look"].includes(f.state) && (f.map === s.map && this.dist(f.x, f.y) < 45); }); }
  /* those who are really in the fight: they're after the player, and can see them or get to them */
  fighting() { const s = this.s; return this.after_us().filter(id => { const f = s.foes[id]; return s.fight && s.fight.now && s.fight.now.foe === id || this.seesFoe(id, true) || !!this.way(s.map, [f.x, f.y], [s.x, s.y], { near: 2.5 }); }); }
  winFight() { const had = this.fighting().length; for (let n = 0; n < 12; n++) { const L = this.fighting(); if (!L.length) break; for (const id of L) this.wound(id, 999, "skipped"); if (this.modal) break; } if (!this.fighting().length) this.s.fight = null; else if (this.s.fight) this.s.fight.now = null; if (had && !this.s.fight && !this.modal) this.out.push({ text: "The fight is over, and everybody who was after the character is beaten.", how: "good" }); }
  /* a climb part of the way up the wall in front, and staying there: height above the floor, 0 to come down */
  hang(h) { const s = this.s, from = s.up || 0; h = Math.max(0, h); if (h > from) { const need = (h - from) / CLIMB.v * CLIMB.cost; if (need > s.st) { const got = from + s.st / CLIMB.cost * CLIMB.v; s.st = 0; s.up = 0; this.say("Their arms give out, and they fall."); this.fall(got); return; } s.st -= need; } s.t += Math.abs(h - from) / CLIMB.v; s.up = h; this.perceive(); this.out.push({ text: h ? `They're on the wall now, holding on, ${Math.round(h * 10) / 10} m above the floor.` : "They climb back down.", how: "say" }); }
  /* how much room there is: metres to a wall or an edge, by the character's own sides */
  room4() { const s = this.s, out = []; for (const [n, a] of [["ahead", 0], ["to the right", Math.PI / 2], ["behind", Math.PI], ["to the left", -Math.PI / 2]]) { let d = 0, zp = this.floor(s.map, s.x, s.y), what = "open ground for 12 m or more"; for (d = .5; d <= 12; d += .5) { const x = s.x + Math.cos(s.face + a) * d, y = s.y + Math.sin(s.face + a) * d, c = this.tile(s.map, x, y); if (c.wall || c.none) { what = `a wall at ${Math.max(1, Math.round(d))} m`; break; } if (this.blind() && d > 1.5) { what = "too dark to tell"; break; } const zn = this.floor(s.map, x, y), dz = zn - zp; zp = zn; if (dz < -1.2) { what = `a drop of ${Math.round(-dz)} m at ${Math.max(1, Math.round(d))} m`; break; } if (dz > 1.2) { what = `a ledge ${Math.round(dz)} m high at ${Math.max(1, Math.round(d))} m`; break; } } out.push(`${n}, ${what}`); } return out.join("; "); }
}
const Paper = { dungeon(d) { D[d.id] = d; }, dungeons: D, Game, KINDS, SPEED, DIRS, turnTo };
if (typeof module !== "undefined" && module.exports) module.exports = Paper; else root.Paper = Paper;
})(typeof window !== "undefined" ? window : globalThis);
