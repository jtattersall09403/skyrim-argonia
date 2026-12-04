// Place maps (docs/design/place-studio.md, Place maps): a drawn top-down map of the place to explore (the Map
// sheet), a minimap in Our place showing where the camera is and which way it looks, the Services list and the Ways
// in list. The map's facts come from the place's map file (tools/places/placemap.py: each structure model's real
// footprint, who lives and works where, services, rooms, roads and ways in); what stands where is read from the
// session's own place as it is now, so a moved, added or removed piece is drawn where it is at once.
//
// Installed over the studio by install(studio): it wraps openPlace, afterEdit, cameraMoved and showSpace, and adds
// two rail buttons. Nothing it does is an edit, and nothing it does is saved.
// The studio's API, or nothing in a reader with no studio (the Atlas): there the map comes whole with the page.
const API = (globalThis.STUDIO_API || '') + '/api';
async function getJSON(path) {
  const r = await fetch(API + path, { credentials: 'same-origin' });
  if (r.status === 404) return null;
  if (!r.ok) throw new Error(`GET ${path}: ${r.status}`);
  return r.json();
}

const $ = (s, el = document) => el.querySelector(s);
const NS = 'http://www.w3.org/2000/svg';
// A quest thing's plain name: the map's own, else (a map drawn before names were carried) its ref's last part in
// words; never an id.
export const questName = (q) => q.name || String(q.thing || '').split('.').pop().replace(/-/g, ' ').replace(/^./, (c) => c.toUpperCase());
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch { /* private */ } } };
const UPM = 70;   // game units a metre

// small pictograms on a 24-unit square, drawn in the canvas and in the lists
const ICON = {
  trader: 'M6 8h12l-1 12H7L6 8zM9 8a3 3 0 0 1 6 0',
  inn: 'M3 18V8M3 14h18v4M21 14v-2a3 3 0 0 0-3-3h-7v5M7 12a1.5 1.5 0 1 0 0-.1',
  smith: 'M4 9h12l3 2-3 1H9v3l3 4H6l2-4v-3H4z',
  apothecary: 'M10 3h4M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3',
  spells: 'M12 3l2 6h6l-5 4 2 7-5-4-5 4 2-7-5-4h6z',
  trainer: 'M4 6h7a3 3 0 0 1 3 3v11a2 2 0 0 0-2-2H4zM20 6h-6',
  boat: 'M3 15h18l-3 5H6zM12 4v11M12 4l6 8h-6',
  rootworm: 'M3 14c2-4 4-4 6 0s4 4 6 0 4-4 6 0',
  coach: 'M4 14h16v3H4zM7 17a2 2 0 1 0 .1 0M17 17a2 2 0 1 0 .1 0M6 14l2-6h8l2 6',
  station: 'M14 4l6 6-3 3-6-6zM11 7L4 14v6h6l7-7',
  law: 'M12 3v17M5 20h14M6 7h12M6 7l-3 6a3 3 0 0 0 6 0zM18 7l-3 6a3 3 0 0 0 6 0z',
  hist: 'M12 21v-7M12 14c-5 0-8-3-8-6 2 1 4 0 4-3 2 2 4 2 4 0 0 2 2 2 4 0 0 3 2 4 4 3 0 3-3 6-8 6z',
  sap: 'M12 3c3 5 6 8 6 11a6 6 0 0 1-12 0c0-3 3-6 6-11z',
  marker: 'M12 21s-7-7-7-12a7 7 0 0 1 14 0c0 5-7 12-7 12zM12 9a2 2 0 1 0 .1 0',
  shrine: 'M5 21h14M7 21V10l5-6 5 6v11M10 21v-5h4v5',
  quest: 'M12 3l2.6 5.6 6 .7-4.5 4.1 1.3 6L12 16.3 6.6 19.4l1.3-6L3.4 9.3l6-.7z',
  door: 'M6 21V4h12v17M14 12h.1',
  way: 'M4 12h13M12 6l6 6-6 6',
  person: 'M12 11a4 4 0 1 0 0-.1M5 21a7 7 0 0 1 14 0',
  camera: 'M4 8h4l2-2h4l2 2h4v11H4zM12 16.5a3 3 0 1 0 0-.1',
};
const SVC_ICON = (k) => k === 'station' ? 'station' : k === 'law' ? 'law' : k === 'boat-stop' ? 'boat' : k === 'rootworm-stop' ? 'rootworm'
  : k === 'coach-stop' ? 'coach' : k === 'inn-room' ? 'inn' : k === 'trainer' ? 'trainer' : k === 'trader-blacksmith' ? 'smith'
    : k === 'trader-apothecary' ? 'apothecary' : k === 'trader-spells' ? 'spells' : k === 'shrine' ? 'shrine' : 'trader';
const GROUPS = [
  ['Traders', (s) => s.kind.startsWith('trader-')], ['Beds for the night', (s) => s.kind === 'inn-room'],
  ['Trainers', (s) => s.kind === 'trainer'], ['Travel', (s) => s.kind.endsWith('-stop')],
  ['Crafting', (s) => s.kind === 'station' && s.station !== 'shrine'], ['Shrines', (s) => s.kind === 'shrine' || s.station === 'shrine'],
  ['Law', (s) => s.kind === 'law'],
];
const LAYERS = [
  ['ground', 'Ground and water', '--map-land'], ['roads', "The world's roads", '--map-road'], ['streets', 'Walks and streets', '--map-street'],
  ['structures', 'Buildings and structures', '--map-roof'], ['labels', 'Names', '--map-label'], ['services', 'Services', '--map-service'],
  ['doors', 'Doors', '--map-roof-edge'], ['notable', 'The Hist and notable things', '--map-hist'], ['people', "People's work spots", '--map-person'],
  ['quests', 'Quest spots', '--map-quest'], ['ways', 'Ways in', '--map-way'], ['trees', 'Trees and plants', '--map-hist'],
  ['stills', 'Recent stills from the game', '--map-still-bad'],
];
const LAYER_ON = { trees: false, people: false };
const svg = (name, cls = '') => `<svg class="${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICON[name]}"/></svg>`;
const hours = (h) => (h || []).map(([s, n]) => `${clock(s)} to ${clock((s + n) % 24)}`).join(', ');
const clock = (h) => `${String(Math.floor(h)).padStart(2, '0')}:${String(Math.round((h % 1) * 60)).padStart(2, '0')}`;

// ---------- the drawing ------------------------------------------------------------------------------------------
class Painter {
  constructor(pm, canvas, { mini = false } = {}) {
    this.pm = pm; this.canvas = canvas; this.ctx = canvas.getContext('2d'); this.mini = mini;
    this.c = [0, 0]; this.s = 0.05; this.w = 1; this.h = 1;
    new ResizeObserver(() => this.resize()).observe(canvas);
  }
  resize() {
    const r = this.canvas.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1);
    if (!r.width) return;
    const first = this.w <= 1;
    this.w = r.width; this.h = r.height; this.canvas.width = Math.round(r.width * d); this.canvas.height = Math.round(r.height * d);
    this.ctx.setTransform(d, 0, 0, d, 0, 0);
    if ((first || !this.moved) && this.want) this.fit(...this.want);   // until the reader moves it, the map fits its frame
    this.pm.redraw();
  }
  fit(b, pad = 1.12) {
    this.want = [b, pad]; this.moved = false;
    this.c = [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2];
    this.s = Math.min(this.w / Math.max(400, (b[2] - b[0]) * pad), this.h / Math.max(400, (b[3] - b[1]) * pad));
  }
  sx(x) { return this.w / 2 + (x - this.c[0]) * this.s; }
  sy(y) { return this.h / 2 - (y - this.c[1]) * this.s; }
  world(px, py) { return [this.c[0] + (px - this.w / 2) / this.s, this.c[1] - (py - this.h / 2) / this.s]; }
  path(pts, close) {
    const g = this.ctx; g.beginPath();
    pts.forEach((p, i) => (i ? g.lineTo(this.sx(p[0]), this.sy(p[1])) : g.moveTo(this.sx(p[0]), this.sy(p[1]))));
    if (close) g.closePath();
  }
  icon(name, x, y, colour, r = 9) {
    const g = this.ctx, k = (r * 1.3) / 24;
    g.save(); g.translate(x, y);
    g.fillStyle = colour; g.strokeStyle = this.pm.col('--map-halo'); g.lineWidth = 2;
    g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.fill(); g.stroke();
    g.translate(-12 * k, -12 * k); g.scale(k, k);
    g.strokeStyle = '#fff'; g.lineWidth = 2.2 / k * k * 1.1; g.lineCap = 'round'; g.lineJoin = 'round';
    g.stroke(this.pm.path2d(name)); g.restore();
  }
  text(t, x, y, { size = 13, weight = 600, italic = false, colour } = {}) {
    const g = this.ctx;
    g.font = `${italic ? 'italic ' : ''}${weight} ${size}px "HarmonyOS Sans", "Segoe UI", Roboto, system-ui, sans-serif`;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = 3.5; g.strokeStyle = this.pm.col('--map-halo'); g.lineJoin = 'round'; g.strokeText(t, x, y);
    g.fillStyle = colour || this.pm.col('--map-label'); g.fillText(t, x, y);
    return g.measureText(t).width;
  }
}

// ---------- the module ---------------------------------------------------------------------------------------------
export class PlaceMap {
  constructor(app, { host = null } = {}) {
    this.host = host;   // a reader's own element (the Atlas): no studio round it
    this.app = app; this.data = null; this.fp = new Map(); this.asked = new Set(); this.cols = {}; this.p2d = {};
    this.layers = { ...Object.fromEntries(LAYERS.map(([k]) => [k, LAYER_ON[k] ?? true])), ...(JSON.parse(store.get('studio.map.layers.v1') || '{}')) };
    this.sel = null; this.hover = null; this.flash = null; this.tab = 'here';
    let sheetLink = document.querySelector('link[href$="placemap.css"]');
    if (!sheetLink) {
      sheetLink = document.createElement('link'); sheetLink.rel = 'stylesheet'; sheetLink.href = new URL('../css/placemap.css', import.meta.url).href; document.head.append(sheetLink);
    }
    this.buildSheet();
    if (!host) { this.buildMini(); this.addRail(); }
    const recolour = () => { this.cols = {}; this.groundImg = null; this.redraw(); };
    if (!sheetLink.sheet) sheetLink.addEventListener('load', recolour, { once: true });   // the colours are the sheet's: draw again when it is in
    matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', recolour);
    new MutationObserver(recolour).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
    if (!host) addEventListener('focus', () => this.refetch());
  }
  col(name) {
    if (name in this.cols) return this.cols[name];
    const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    if (!v) return '#888';   // the sheet has not arrived: draw plain and never keep it (its load redraws)
    return (this.cols[name] = v);
  }
  path2d(name) { return this.p2d[name] || (this.p2d[name] = new Path2D(ICON[name])); }

  // ---------- data ----------
  async load() {
    const id = this.app.place?.place_id; this.data = null; this.groundImg = null; this.sel = null; this.redraw();
    if (!id) return;
    try {
      const d = await getJSON(`/place/${encodeURIComponent(id)}/map`);
      if (this.app.place?.place_id !== id) return;
      this.data = d; this.byId = new Map((d?.people || []).map((p) => [p.id, p]));
      for (const [m, f] of Object.entries(d?.models || {})) this.fp.set(m, f);
      if (d) this.fitAll();
    } catch (e) { this.data = null; console.warn('place map', e); }
    this.renderSide(); this.redraw();
  }
  async refetch() { if (this.data && this.app.place) { const k = this.data.key; await this.load(); if (this.data?.key !== k) this.app.toast?.('The map has been brought up to date with the place.', 3000); } }
  extRefs() { return [...(this.app.model?.spaces?.exterior?.refs?.values() || [])]; }
  baseOf(r) { return this.app.bases?.get(r.base) || this.app.srcBases?.get(r.base); }
  footOf(r) {
    const m = String(this.baseOf(r)?.model || '').toLowerCase(); if (!m) return null;
    const f = this.fp.get(m);
    if (f === undefined && !this.asked.has(m) && ['building', 'static'].includes(r.kind)) {
      this.asked.add(m);
      if (this.host) return null;
      getJSON(`/footprint?model=${encodeURIComponent(m)}`).then((x) => { this.fp.set(m, x?.rings ? x : null); this.redraw(); }).catch(() => {});
    }
    return f || null;
  }
  // the session's structures with their outlines posed where they stand now
  shapes() {
    if (this._shapes && this._shapesAt === this.version) return this._shapes;
    const out = [], minArea = { building: 0, static: 4000, furniture: 9000, activator: 9000, rock: 40000 };
    for (const r of this.extRefs()) {
      if (!(r.kind in minArea)) continue;
      const f = this.footOf(r); if (!f?.rings?.length) continue;
      const sc = r.scale ?? 1; if (f.area * sc * sc < minArea[r.kind]) continue;
      const rz = r.rot?.[2] || 0, c = Math.cos(rz), s = Math.sin(rz);
      const rings = f.rings.map((g) => g.map(([u, v]) => [r.pos[0] + sc * (u * c + v * s), r.pos[1] + sc * (-u * s + v * c)]));
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const g of rings) for (const [x, y] of g) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
      const info = this.data?.structures?.[r.id];
      const big = f.area * sc * sc > 2.5e6 && (f.z[1] - f.z[0]) * sc < 400;   // a carried ground piece or deck
      out.push({ ref: r, rings, box: [x0, y0, x1, y1], area: f.area * sc * sc, info, deck: big || !(r.kind === 'building' || (r.kind === 'static' && info?.label?.title)) });
    }
    out.sort((a, b) => b.area - a.area);
    this._shapes = out; this._shapesAt = this.version; return out;
  }
  bounds() {
    const b = [Infinity, Infinity, -Infinity, -Infinity];
    for (const s of this.shapes()) if (s.ref.kind === 'building') { b[0] = Math.min(b[0], s.box[0]); b[1] = Math.min(b[1], s.box[1]); b[2] = Math.max(b[2], s.box[2]); b[3] = Math.max(b[3], s.box[3]); }
    if (!isFinite(b[0])) { const d = this.data?.bounds; if (d) return d; const c = this.app.ground?.meta?.anchor || [0, 0]; return [c[0] - 4000, c[1] - 4000, c[0] + 4000, c[1] + 4000]; }
    for (const w of this.data?.ways_in || []) { b[0] = Math.min(b[0], w.at[0]); b[1] = Math.min(b[1], w.at[1]); b[2] = Math.max(b[2], w.at[0]); b[3] = Math.max(b[3], w.at[1]); }
    return b;
  }
  fitAll() { const b = this.bounds(); this.big.fit(b, 1.3); this.mini?.fit(b, 1.04); this.groundImg = null; }
  edited() { this.version = (this.version || 0) + 1; this.groundImg = this._groundEdit ? null : this.groundImg; this.redraw(); }

  // ---------- the ground, drawn once per place (and after a change of the land) ----------
  ground() {
    const t = this.app.terrain; if (!t) return null;
    if (this.groundImg) return this.groundImg;
    const b0 = this.bounds(), pad = Math.max(3000, (b0[2] - b0[0]) * 0.6, (b0[3] - b0[1]) * 0.6);
    const b = [b0[0] - pad, b0[1] - pad, b0[2] + pad, b0[3] + pad];
    const step = Math.max(24, Math.max(b[2] - b[0], b[3] - b[1]) / 900);
    const nx = Math.ceil((b[2] - b[0]) / step), ny = Math.ceil((b[3] - b[1]) / step);
    const cv = document.createElement('canvas'); cv.width = nx; cv.height = ny;
    const g = cv.getContext('2d'), img = g.createImageData(nx, ny);
    const rgb = (n) => { const x = document.createElement('canvas').getContext('2d'); x.fillStyle = this.col(n); x.fillRect(0, 0, 1, 1); return x.getImageData(0, 0, 1, 1).data; };
    const L = rgb('--map-land'), Lo = rgb('--map-land-low'), Hi = rgb('--map-land-high'), W = rgb('--map-water'), Wd = rgb('--map-water-deep'), S = rgb('--map-shore');
    const H = new Float32Array(nx * ny), WT = new Float32Array(nx * ny);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const x = b[0] + (i + 0.5) * step, y = b[3] - (j + 0.5) * step;
      H[j * nx + i] = t.heightAt(x, y) ?? -1e4; WT[j * nx + i] = t.waterAt(x, y) ?? -1e9;
    }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const k = j * nx + i, h = H[k], w = WT[k], o = k * 4;
      const hx = H[k + (i < nx - 1 ? 1 : 0)] - H[k - (i > 0 ? 1 : 0)], hy = H[k - (j > 0 ? nx : 0)] - H[k + (j < ny - 1 ? nx : 0)];
      let c;
      if (h < w) {
        const d = Math.min(1, (w - h) / 300); c = [0, 1, 2].map((q) => W[q] + (Wd[q] - W[q]) * d);
        if (w - h < 18) c = c.map((v, q) => v + (S[q] - v) * 0.5);
      } else {
        const shade = Math.max(-1, Math.min(1, (-hx - hy) / (step * 2.2)));   // light from the north-west
        const above = Math.max(0, Math.min(1, (h - Math.max(w, -200)) / 900));
        c = [0, 1, 2].map((q) => Lo[q] + (L[q] - Lo[q]) * Math.min(1, above * 3));
        c = c.map((v, q) => (shade > 0 ? v + (Hi[q] - v) * shade * 0.9 : v * (1 + shade * 0.22)));
      }
      img.data[o] = c[0]; img.data[o + 1] = c[1]; img.data[o + 2] = c[2]; img.data[o + 3] = 255;
    }
    g.putImageData(img, 0, 0);
    this.groundImg = { cv, b }; return this.groundImg;
  }

  // ---------- drawing a view of the map ----------
  redraw() {
    if (this._raf) return;
    this._raf = requestAnimationFrame(() => { this._raf = 0; if (!this.sheet.hidden) this.draw(this.big); if (this.mm && !this.mm.hidden) this.drawMini(); });
  }
  draw(P, mini = false) {
    const g = P.ctx, L = mini ? { ground: true, roads: true, streets: true, structures: true, ways: true, notable: true } : this.layers;
    g.clearRect(0, 0, P.w, P.h);
    g.fillStyle = this.col(this.app.reader ? '--map-land-low' : '--map-water'); g.fillRect(0, 0, P.w, P.h);   // a reader knows the ground only near the place
    if (!this.app.model) return;
    const gi = L.ground ? this.ground() : null;
    if (gi) { g.imageSmoothingEnabled = true; g.drawImage(gi.cv, P.sx(gi.b[0]), P.sy(gi.b[3]), (gi.b[2] - gi.b[0]) * P.s, (gi.b[3] - gi.b[1]) * P.s); }
    else { g.fillStyle = this.col('--map-land'); g.fillRect(0, 0, P.w, P.h); }
    const px = Math.max(1, P.s);   // screen pixels a game unit... scaled widths below are in game units
    if (L.roads) for (const r of this.data?.roads || []) {
      const wide = r.class === 'major' ? 300 : 210;
      g.lineCap = 'round'; g.lineJoin = 'round';
      P.path(r.pts); g.strokeStyle = this.col('--map-road-case'); g.lineWidth = Math.max(mini ? 3 : 5, wide * P.s + 3); g.stroke();
      P.path(r.pts); g.strokeStyle = this.col('--map-road'); g.lineWidth = Math.max(mini ? 1.6 : 2.6, wide * P.s); g.stroke();
    }
    if (L.streets) for (const p of this.app.model.paths?.values() || []) {
      if (!p.points?.length) continue;
      P.path(p.points); g.strokeStyle = this.col('--map-street'); g.lineCap = 'round'; g.lineJoin = 'round';
      g.lineWidth = Math.max(mini ? 1.2 : 1.8, (p.width || 160) * P.s); g.globalAlpha = 0.9; g.stroke(); g.globalAlpha = 1;
    }
    if (L.trees && !mini) {
      g.fillStyle = this.col('--map-hist'); g.globalAlpha = 0.35;
      for (const r of this.extRefs()) if (r.kind === 'tree' || r.kind === 'plant') { g.beginPath(); g.arc(P.sx(r.pos[0]), P.sy(r.pos[1]), Math.max(1.5, (r.kind === 'tree' ? 220 : 60) * (r.scale ?? 1) * P.s), 0, 7); g.fill(); }
      g.globalAlpha = 1;
    }
    const shapes = this.shapes(), selId = this.sel?.type === 'structure' ? this.sel.id : null, hovId = this.hover?.type === 'structure' ? this.hover.id : null;
    if (L.structures) for (const s of shapes) {
      if (P.sx(s.box[2]) < 0 || P.sx(s.box[0]) > P.w || P.sy(s.box[1]) < 0 || P.sy(s.box[3]) > P.h) continue;
      g.beginPath();
      for (const ring of s.rings) ring.forEach((p, i) => (i ? g.lineTo(P.sx(p[0]), P.sy(p[1])) : g.moveTo(P.sx(p[0]), P.sy(p[1]))));
      g.closePath();
      const rock = s.ref.kind === 'rock';
      g.fillStyle = this.col(rock ? '--map-rock' : s.deck ? '--map-deck' : '--map-roof');
      g.globalAlpha = rock ? 0.3 : s.deck ? 0.75 : 1; g.fill('evenodd'); g.globalAlpha = 1;
      if (!s.deck || s.ref.id === selId || s.ref.id === hovId) {
        g.strokeStyle = s.ref.id === selId || s.ref.id === hovId ? this.col('--map-sel') : this.col('--map-roof-edge');
        g.lineWidth = s.ref.id === selId ? 3 : s.ref.id === hovId ? 2.2 : mini ? 0.6 : 1; g.stroke();
      }
    }
    // the people of a chosen building: lines to where each works
    if (!mini && this.sel?.type === 'structure') this.drawTies(P, this.sel.id);
    if (!mini && this.sel?.type === 'person') this.drawPerson(P, this.byId?.get(this.sel.id));
    const marks = [];
    if (L.doors && !mini && P.s > 0.04) for (const d of this.data?.doors || []) {
      const r = this.app.model.spaces.exterior.refs.get(d.id) || d; const x = P.sx(r.pos[0]), y = P.sy(r.pos[1]);
      g.fillStyle = this.col('--map-roof-edge'); g.strokeStyle = this.col('--map-halo'); g.lineWidth = 1.5;
      g.beginPath(); g.rect(x - 3.5, y - 3.5, 7, 7); g.fill(); g.stroke();
    }
    if (L.notable) for (const n of this.data?.notable || []) {
      if (n.space !== 'exterior' || n.what === 'map-marker' && mini) continue;
      const r = this.app.model.spaces.exterior.refs.get(n.ref); if (!r && n.space === 'exterior' && this.app.model.spaces.exterior.refs.size) continue;
      const pos = r?.pos || n.pos, name = n.what.startsWith('hist') ? 'hist' : n.what === 'sap-pool' ? 'sap' : n.what === 'shrine' ? 'shrine' : 'marker';
      marks.push({ type: 'notable', id: n.ref, x: P.sx(pos[0]), y: P.sy(pos[1]), icon: name, colour: this.col(n.what === 'hist-dead' ? '--map-rock' : n.what === 'map-marker' ? '--map-roof-edge' : '--map-hist'), r: name === 'hist' ? (mini ? 7 : 12) : (mini ? 4 : 8) });
    }
    if (L.services && !mini) {
      const seen = new Map();
      (this.data?.services || []).forEach((s, i) => {
        if (s.kind === 'law') return;
        const pos = this.servicePos(s); if (!pos) return;
        const key = s.structure || `${Math.round(pos[0] / 200)},${Math.round(pos[1] / 200)}`, n = seen.get(key) || 0; seen.set(key, n + 1);
        const st = s.structure && shapes.find((x) => x.ref.id === s.structure);
        const at = st ? [(st.box[0] + st.box[2]) / 2, (st.box[1] + st.box[3]) / 2] : pos;
        if (n >= 4) return;   // a fourth and more at one spot: the badge below says how many
        marks.push({ type: 'service', id: i, key, x: P.sx(at[0]) + (n % 2 ? 1 : -1) * Math.ceil(n / 2) * 17 + (n === 0 ? 0 : 0), y: P.sy(at[1]) + (st ? 14 : 0), icon: SVC_ICON(s.kind), colour: this.col('--map-service'), r: 8 });
      });
    }
    if (L.services && !mini) {
      const count = new Map(); (this.data?.services || []).forEach((sv) => { if (sv.kind === 'law') return; const k = sv.structure || ''; if (k) count.set(k, (count.get(k) || 0) + 1); });
      for (const m of marks) if (m.type === 'service' && count.get(m.key) > 4 && !m.badge) {
        const first = marks.find((x) => x.key === m.key); if (first.badge) continue; first.badge = `+${count.get(m.key) - 4}`;
      }
    }
    if (L.people && !mini) for (const p of this.data?.people || []) {
      if (!p.work || p.work_space !== 'exterior') continue;
      marks.push({ type: 'person', id: p.id, x: P.sx(p.work[0]), y: P.sy(p.work[1]), icon: 'person', colour: this.col('--map-person'), r: 6 });
    }
    if (L.quests && !mini) for (const q of this.data?.quests || []) {
      const pos = q.space === 'exterior' ? (this.app.model.quests?.get?.(q.id)?.pos || q.pos) : q.outside; if (!pos) continue;
      marks.push({ type: 'quest', id: q.id, x: P.sx(pos[0]), y: P.sy(pos[1]), icon: 'quest', colour: this.col('--map-quest'), r: 7, hollow: q.space !== 'exterior' });
    }
    if (L.stills && !mini) for (const [i, x] of (this.data?.stills || []).entries()) {
      // a still's stand, with a wedge pointing where the camera looked (the game's heading: degrees clockwise from north)
      const sx = P.sx(x.pos[0]), sy = P.sy(x.pos[1]), a = ((x.heading || 0) * Math.PI) / 180, colour = this.col(x.role === 'good' ? '--map-still-good' : '--map-still-bad');
      g.fillStyle = colour; g.globalAlpha = 0.35; g.beginPath(); g.moveTo(sx, sy);
      g.arc(sx, sy, 34, a - Math.PI / 2 - 0.45, a - Math.PI / 2 + 0.45); g.closePath(); g.fill(); g.globalAlpha = 1;
      marks.push({ type: 'still', id: i, x: sx, y: sy, icon: 'camera', colour, r: 10 });
    }
    if (L.ways) for (const [i, w] of (this.data?.ways_in || []).entries()) marks.push({ type: 'way', id: i, x: P.sx(w.at[0]), y: P.sy(w.at[1]), way: w, r: mini ? 6 : 11 });
    // labels: the bigger buildings first, never over one another
    const taken = [], late = [];
    const free = (x0, y0, x1, y1) => { for (const t of taken) if (x0 < t[2] && x1 > t[0] && y0 < t[3] && y1 > t[1]) return false; taken.push([x0, y0, x1, y1]); return true; };
    for (const m of marks) taken.push([m.x - m.r, m.y - m.r, m.x + m.r, m.y + m.r]);
    if (L.ways && !mini && L.labels) for (const m of marks) if (m.type === 'way') {
      const w = m.way, t = w.kind === 'road' ? (w.from?.[0] ? `Road from ${w.from[0]}` : 'Road') : w.kind === 'water' ? 'Boat landing' : 'Rootworm';
      g.font = '600 12px system-ui'; const tw = g.measureText(t).width;
      const ox = -w.look[0] * (tw / 2 + m.r + 8), oy = w.look[1] * (m.r + 12);
      taken.push([m.x + ox - tw / 2, m.y + oy - 8, m.x + ox + tw / 2, m.y + oy + 8]); late.push([t, m.x + ox, m.y + oy]);
    }
    if (L.labels && !mini) {
      for (const s of shapes) {
        const t = s.info?.label?.title; if (!t || s.deck) continue;
        const cx = P.sx((s.box[0] + s.box[2]) / 2), cy = P.sy((s.box[1] + s.box[3]) / 2), wpx = (s.box[2] - s.box[0]) * P.s;
        if (cx < -50 || cx > P.w + 50 || cy < -20 || cy > P.h + 20) continue;
        const short = t.replace(/^The /, '').replace(/'s House$/, "'s"), big = wpx > 70, size = big ? 13 : 12;
        g.font = `600 ${size}px system-ui`; const tw = g.measureText(short).width;
        if (wpx < 22 && s.ref.id !== selId) continue;
        if (!free(cx - tw / 2 - 3, cy - size / 2 - 2, cx + tw / 2 + 3, cy + size / 2 + 2)) continue;
        P.text(short, cx, cy, { size });
      }
      if (P.s > 0.02) for (const r of this.data?.roads || []) {
        // the road's name where it leaves the map's view
      }
    }
    for (const m of marks) {
      if (m.x < -20 || m.y < -20 || m.x > P.w + 20 || m.y > P.h + 20) continue;
      if (m.type === 'way') this.drawWay(P, m, mini);
      else if (m.hollow) { g.save(); g.globalAlpha = 0.75; P.icon(m.icon, m.x, m.y, m.colour, m.r); g.restore(); }
      else P.icon(m.icon, m.x, m.y, m.colour, m.r);
      if (m.badge) P.text(m.badge, m.x, m.y + m.r + 8, { size: 11, colour: this.col('--map-service') });
      if ((this.sel?.type === m.type && this.sel.id === m.id) || (this.hover?.type === m.type && this.hover.id === m.id)) {
        g.strokeStyle = this.col('--map-sel'); g.lineWidth = 3; g.beginPath(); g.arc(m.x, m.y, m.r + 4, 0, 7); g.stroke();
      }
    }
    for (const [t, x, y] of late) P.text(t, x, y, { size: 12, colour: this.col('--map-way') });   // over the icons
    if (this.flash && performance.now() < this.flash.until) {
      const f = this.flash, k = (f.until - performance.now()) / 1600, x = P.sx(f.pos[0]), y = P.sy(f.pos[1]);
      g.strokeStyle = this.col('--map-sel'); g.lineWidth = 3; g.globalAlpha = Math.min(1, k * 2);
      g.beginPath(); g.arc(x, y, (mini ? 8 : 14) + (1 - k) * (mini ? 16 : 30), 0, 7); g.stroke(); g.globalAlpha = 1; this.redraw();
    }
    if (!mini) this.scaleBar(P);
    P.marks = marks; return px;
  }
  scaleBar(P) {
    const el = $('.pmap-scale', this.sheet); if (!el) return;
    const want = 110 / P.s / UPM, steps = [5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000];
    const m = steps.reduce((a, b) => (Math.abs(b - want) < Math.abs(a - want) ? b : a));
    $('i', el).style.width = `${m * UPM * P.s}px`; $('span', el).textContent = m >= 1000 ? `${m / 1000} km` : `${m} m`;
  }
  drawWay(P, m, mini) {
    const g = P.ctx, w = m.way, a = Math.atan2(-w.look[1], w.look[0]);
    g.save(); g.translate(m.x, m.y); g.rotate(a);
    g.fillStyle = this.col('--map-way'); g.strokeStyle = this.col('--map-halo'); g.lineWidth = 2;
    const r = m.r; g.beginPath(); g.moveTo(r, 0); g.lineTo(-r * 0.8, -r * 0.8); g.lineTo(-r * 0.35, 0); g.lineTo(-r * 0.8, r * 0.8); g.closePath(); g.fill(); g.stroke();
    if (!w.designed && !mini) { g.strokeStyle = this.col('--map-way'); g.setLineDash([3, 3]); g.beginPath(); g.arc(0, 0, r + 5, 0, 7); g.stroke(); }
    g.restore();
  }
  drawTies(P, sid) {
    const g = P.ctx, s = this.shapes().find((x) => x.ref.id === sid); if (!s) return;
    const c = [(s.box[0] + s.box[2]) / 2, (s.box[1] + s.box[3]) / 2];
    g.setLineDash([5, 4]); g.lineWidth = 1.6; g.strokeStyle = this.col('--map-person');
    for (const id of s.info?.people || []) {
      const p = this.byId.get(id); const w = p?.work; if (!w) continue;
      g.beginPath(); g.moveTo(P.sx(c[0]), P.sy(c[1])); g.lineTo(P.sx(w[0]), P.sy(w[1])); g.stroke();
      g.fillStyle = this.col('--map-person'); g.beginPath(); g.arc(P.sx(w[0]), P.sy(w[1]), 4, 0, 7); g.fill();
    }
    g.setLineDash([]);
  }
  drawPerson(P, p) {
    if (!p) return; const g = P.ctx;
    for (const [pos, label] of [[p.bed, 'sleeps'], [p.work, 'works']]) {
      if (!pos) continue; const x = P.sx(pos[0]), y = P.sy(pos[1]);
      g.fillStyle = this.col('--map-person'); g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill();
      P.text(`${p.name} ${label}`, x, y - 14, { size: 12, colour: this.col('--map-person') });
    }
  }
  servicePos(s) {
    if (s.space === 'exterior' && s.ref) return this.app.model.spaces.exterior.refs.get(s.ref)?.pos || s.pos;
    if (s.door) return this.app.model.spaces.exterior.refs.get(s.door)?.pos || s.pos;
    return s.pos;
  }

  // ---------- the minimap ----------
  buildMini() {
    const v = this.app.ours.view.el;
    this.mm = document.createElement('div'); this.mm.className = 'minimap'; this.mm.hidden = true;
    this.mm.innerHTML = `<canvas aria-label="Minimap: where the camera is in the place; tap to go there"></canvas><span class="mm-in"></span><button class="mm-open" aria-label="Open the map" title="Open the map">${svg('marker')}</button>`;
    v.append(this.mm);
    this.mini = new Painter(this, $('canvas', this.mm), { mini: true });
    $('.mm-open', this.mm).onclick = (e) => { e.stopPropagation(); this.open(); };
    const cv = $('canvas', this.mm);
    let down = null;
    cv.addEventListener('pointerdown', (e) => { e.stopPropagation(); down = [e.clientX, e.clientY]; });
    cv.addEventListener('pointerup', (e) => {
      e.stopPropagation(); if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 8) return;
      const r = cv.getBoundingClientRect(), [x, y] = this.mini.world(e.clientX - r.left, e.clientY - r.top);
      const hit = this.pick(this.mini, e.clientX - r.left, e.clientY - r.top, 12);
      if (hit?.type === 'way') this.goWay(this.data.ways_in[hit.id]); else this.goTo([x, y], { keepYaw: true });
    });
    for (const ev of ['wheel', 'pointermove', 'click', 'dblclick']) cv.addEventListener(ev, (e) => e.stopPropagation());
  }
  drawMini(again = false) {
    const P = this.mini, v = this.app.ours.view, inside = this.app.ours.space !== 'exterior';
    if (!this.mmFit) { this.mini.fit(this.bounds(), 1.04); this.mmFit = true; }
    this.draw(P, true);
    const g = P.ctx, o = this.app.ours.origin || [0, 0, 0], t = v.rig.target, gx = t.x + o[0], gy = t.y + o[1];
    // keep the camera in the minimap: it slides when the camera leaves its frame
    const x = P.sx(gx), y = P.sy(gy);
    if (!again && P.w > 20 && isFinite(gx) && !inside && (x < 14 || y < 14 || x > P.w - 14 || y > P.h - 14)) { P.c = [gx, gy]; return this.drawMini(true); }
    let cam = [gx, gy];
    if (inside) {
      const d = (this.app.ours.trail || [])[0]?.door; if (d?.pos) cam = d.pos;
      const sp = this.app.spaceName(this.app.ours, this.app.ours.space);
      $('.mm-in', this.mm).textContent = `Inside: ${sp}`;
    } else $('.mm-in', this.mm).textContent = '';
    const cx = P.sx(cam[0]), cy = P.sy(cam[1]);
    if (!inside) {
      const fwd = Math.atan2(Math.sin(v.rig.yaw), -Math.cos(v.rig.yaw));   // screen angle of the look direction (-cos yaw, -sin yaw)
      const half = ((v.camera.fov * v.camera.aspect) / 2) * Math.PI / 180, len = Math.max(34, Math.min(70, v.rig.dist * Math.cos(v.rig.pitch) * P.s * 1.4));
      g.fillStyle = this.col('--map-cam'); g.globalAlpha = 0.3; g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, len, fwd - Math.min(half, 0.9), fwd + Math.min(half, 0.9)); g.closePath(); g.fill(); g.globalAlpha = 1;
    }
    g.fillStyle = this.col('--map-cam'); g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.arc(cx, cy, 5, 0, 7); g.fill(); g.stroke();
  }
  showMini() {
    const on = !!this.app.model && !!this.data && store.get('studio.minimap.v1') !== 'off';
    this.mm.hidden = !on; if (on) this.redraw();
  }

  // ---------- the Map sheet ----------
  buildSheet() {
    const el = document.createElement('div'); el.className = 'pmap'; el.hidden = true; el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', 'Map of the place');
    el.innerHTML = `<div class="pmap-main"><canvas aria-label="Map of the place: drag to move, pinch or scroll to zoom, tap a thing to see it"></canvas>
      <div class="pmap-title"><strong></strong><span></span></div><div class="pmap-scale"><i></i><span></span></div>
      <div class="pmap-zoom"><button data-z="1.5" aria-label="Zoom in">+</button><button data-z="0.667" aria-label="Zoom out">−</button><button data-z="0" aria-label="Show the whole place" title="Whole place">${svg('marker')}</button></div>
      <div class="pmap-tip" hidden></div></div>
      <aside class="pmap-side"><div class="pmap-head"><div class="pmap-tabs" role="tablist"></div>
      <button class="icon-btn small pmap-close" aria-label="Close the map"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div><div class="pmap-body"></div></aside>`;
    (this.host || $('#stage')).append(el); this.sheet = el;
    if (this.host) { el.classList.add('pmap-reader'); $('.pmap-close', el).hidden = true; }
    this.big = new Painter(this, $('canvas', el));
    $('.pmap-close', el).onclick = () => this.close();
    el.addEventListener('keydown', (e) => { if (e.key === 'Escape') this.close(); });
    for (const b of el.querySelectorAll('.pmap-zoom button')) b.onclick = () => { const z = +b.dataset.z; if (!z) this.big.fit(this.bounds(), 1.3); else this.zoom(z, this.big.w / 2, this.big.h / 2); this.redraw(); };
    this.wireCanvas($('canvas', el));
  }
  zoom(k, px, py) {
    const P = this.big, [wx, wy] = P.world(px, py);
    P.moved = true; P.s = Math.max(0.004, Math.min(1.2, P.s * k)); const [ax, ay] = P.world(px, py); P.c = [P.c[0] + wx - ax, P.c[1] + wy - ay];
  }
  wireCanvas(cv) {
    const pts = new Map(); let drag = null, moved = false, pinch = null;
    cv.addEventListener('pointerdown', (e) => {
      cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.offsetX, e.offsetY]); moved = false;
      if (pts.size === 1) drag = { x: e.offsetX, y: e.offsetY, c: [...this.big.c] };
      if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), s: this.big.s }; }
    });
    cv.addEventListener('pointermove', (e) => {
      if (!pts.has(e.pointerId)) { this.hoverAt(e.offsetX, e.offsetY); return; }
      pts.set(e.pointerId, [e.offsetX, e.offsetY]);
      if (pts.size === 2 && pinch) { const [a, b] = [...pts.values()]; const d = Math.hypot(a[0] - b[0], a[1] - b[1]); this.zoom((pinch.s * d) / pinch.d / this.big.s, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); moved = true; this.redraw(); return; }
      if (drag && (moved || Math.hypot(e.offsetX - drag.x, e.offsetY - drag.y) > 5)) {
        moved = true; this.big.moved = true; cv.classList.add('dragging');
        this.big.c = [drag.c[0] - (e.offsetX - drag.x) / this.big.s, drag.c[1] + (e.offsetY - drag.y) / this.big.s]; this.redraw();
      }
    });
    const up = (e) => {
      pts.delete(e.pointerId); cv.classList.remove('dragging');
      if (!pts.size) { if (!moved && drag) this.clickAt(e.offsetX, e.offsetY); drag = null; pinch = null; }
    };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('dblclick', (e) => { const h = this.pick(this.big, e.offsetX, e.offsetY); if (h) this.goHit(h); else this.goTo(this.big.world(e.offsetX, e.offsetY)); });
    cv.addEventListener('wheel', (e) => { e.preventDefault(); this.zoom(Math.exp(-e.deltaY * (e.deltaMode ? 0.05 : 0.0015)), e.offsetX, e.offsetY); this.redraw(); }, { passive: false });
    cv.addEventListener('pointerleave', () => { this.hover = null; $('.pmap-tip', this.sheet).hidden = true; this.redraw(); });
  }
  pick(P, x, y, slop = 0) {
    for (const m of [...(P.marks || [])].reverse()) if (Math.hypot(m.x - x, m.y - y) <= m.r + 3 + slop) return { type: m.type, id: m.id };
    const [wx, wy] = P.world(x, y);
    for (const s of [...this.shapes()].reverse()) {   // smallest first: a house on a deck
      if (wx < s.box[0] || wx > s.box[2] || wy < s.box[1] || wy > s.box[3]) continue;
      let n = 0; for (const ring of s.rings) for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        const [x1, y1] = ring[j], [x2, y2] = ring[i];
        if ((y1 > wy) !== (y2 > wy) && wx < ((x2 - x1) * (wy - y1)) / (y2 - y1 || 1e-9) + x1) n++;
      }
      if (n % 2) return { type: 'structure', id: s.ref.id };
    }
    return null;
  }
  hoverAt(x, y) {
    const h = this.pick(this.big, x, y), tip = $('.pmap-tip', this.sheet);
    const same = h?.type === this.hover?.type && h?.id === this.hover?.id; this.hover = h;
    if (!h) { tip.hidden = true; if (!same) this.redraw(); return; }
    tip.innerHTML = this.tipOf(h); tip.hidden = !tip.innerHTML;
    tip.style.left = `${Math.min(x + 14, this.big.w - 270)}px`; tip.style.top = `${y + 14}px`;
    if (!same) this.redraw();
  }
  tipOf(h) {
    const d = this.data;
    if (h.type === 'structure') {
      const s = d?.structures?.[h.id], r = this.app.model.spaces.exterior.refs.get(h.id), b = r && this.baseOf(r);
      const who = (s?.people || []).map((p) => this.byId.get(p)?.name).filter(Boolean);
      return `<b>${esc(s?.label?.title || b?.name || this.app.nameOf?.(h.id) || 'A structure')}</b>${who.length ? `<br><small>${esc(who.slice(0, 4).join(', '))}${who.length > 4 ? ` and ${who.length - 4} more` : ''}</small>` : ''}`;
    }
    if (h.type === 'service') { const s = d.services[h.id]; return `<b>${esc(s.word)}</b><br><small>${esc(s.who || '')}${s.detail ? `: ${esc(s.detail)}` : ''}</small>`; }
    if (h.type === 'way') { const w = d.ways_in[h.id]; return `<b>${esc(w.label)}</b><br><small>${w.designed ? 'meets the place\'s own streets' : 'no street of the place meets it'}</small>`; }
    if (h.type === 'quest') { const q = d.quests.find((x) => x.id === h.id); return `<b>${esc(questName(q))}</b><br><small>${esc(q.about || '')}</small>`; }
    if (h.type === 'notable') { const n = d.notable.find((x) => x.ref === h.id); return `<b>${esc(NOTABLE[n.what] || n.name)}</b>`; }
    if (h.type === 'person') { const p = this.byId.get(h.id); return `<b>${esc(p.name)}</b><br><small>${esc(p.role || '')}: works here</small>`; }
    if (h.type === 'still') { const x = d.stills[h.id]; return `<b>${x.role === 'good' ? 'A fixed fault, seen fixed' : 'A fault still to fix'}</b><br><small>Tap to see the still from the game</small>`; }
    return '';
  }
  clickAt(x, y) {
    const h = this.pick(this.big, x, y);
    if (h?.type === 'still' && this.showStill) { this.showStill(this.data.stills[h.id]); return; } this.sel = h; this.tab = 'here'; this.renderSide(); this.redraw();
  }
  open(tab) {
    if (!this.app.model) return;
    this.sheet.hidden = false; if (tab) this.tab = tab;
    this.big.resize(); if (!this._fitted) { this.big.fit(this.bounds(), 1.3); this._fitted = true; }
    // the map opens where the camera is
    if (this.app.ours.space === 'exterior') { const o = this.app.ours.origin, t = this.app.ours.view.rig.target; this.cam = [t.x + o[0], t.y + o[1]]; }
    $('.pmap-title strong', this.sheet).textContent = this.data?.title || this.app.place?.title || '';
    $('.pmap-title span', this.sheet).textContent = this.data ? summary(this.data) : 'The map is being drawn.';
    this.renderSide(); this.redraw(); $('canvas', this.sheet).focus?.();
    this.app.tools?.markRail?.('map');
  }
  close() { if (this.host) return; this.sheet.hidden = true; this.hover = null; this.app.tools?.markRail?.(this.app.tools.current); }

  // ---------- the sheet's side: what is chosen, Services, Ways in, Layers ----------
  renderSide() {
    if (!this.sheet || this.sheet.hidden) return;
    const tabs = [['here', 'Chosen'], ['services', 'Services'], ['ways', 'Ways in'], ['layers', 'Layers']];
    const tl = $('.pmap-tabs', this.sheet); tl.innerHTML = '';
    for (const [k, t] of tabs) {
      const b = document.createElement('button'); b.role = 'tab'; b.textContent = t; b.setAttribute('aria-selected', String(this.tab === k));
      b.onclick = () => { this.tab = k; this.renderSide(); }; tl.append(b);
    }
    const body = $('.pmap-body', this.sheet); body.innerHTML = '';
    if (!this.data) { body.innerHTML = '<p>The map of this place is not ready. It is made from the place\'s files; reopen the map in a moment.</p>'; return; }
    if (this.tab === 'layers') body.append(this.layersEl());
    else if (this.tab === 'services') body.append(this.servicesEl({ onMap: true }));
    else if (this.tab === 'ways') body.append(this.waysEl({ onMap: true }));
    else body.append(this.cardEl());
  }
  layersEl() {
    const d = document.createElement('div'); d.className = 'pmap-layers';
    for (const [k, t, c] of LAYERS) {
      const l = document.createElement('label');
      l.innerHTML = `<input type="checkbox" ${this.layers[k] ? 'checked' : ''}><span class="sw" style="background:var(${c})"></span>${esc(t)}`;
      $('input', l).onchange = (e) => { this.layers[k] = e.target.checked; store.set('studio.map.layers.v1', JSON.stringify(this.layers)); this.redraw(); };
      d.append(l);
    }
    const mm = document.createElement('label');
    mm.innerHTML = `<input type="checkbox" ${store.get('studio.minimap.v1') !== 'off' ? 'checked' : ''}><span class="sw" style="background:var(--map-cam)"></span>Minimap in Our place`;
    $('input', mm).onchange = (e) => { store.set('studio.minimap.v1', e.target.checked ? 'on' : 'off'); this.showMini(); };
    d.append(document.createElement('h3'), mm); d.children[d.children.length - 2].textContent = 'In the editor';
    return d;
  }
  row(icon, colour, title, sub, go, more = '') {
    const li = document.createElement('li'); li.className = 'map-row'; li.tabIndex = 0;
    li.innerHTML = `<span class="ic" style="background:${colour}">${svg(icon)}</span><span><b>${esc(title)}</b>${sub ? `<small>${esc(sub)}</small>` : ''}</span>${go ? `<button class="go" title="${this.host ? 'Open the studio here' : 'Take the 3D view there'}">${this.host ? 'Studio' : 'Go'}</button>` : '<span></span>'}${more ? `<span class="more">${more}</span>` : ''}`;
    if (go) { $('.go', li).onclick = (e) => { e.stopPropagation(); go(); }; }
    return li;
  }
  cardEl() {
    const d = document.createElement('div'), h = this.sel, data = this.data; d.className = 'pmap-card';
    if (!h) {
      d.innerHTML = `<h2>${esc(data.title)}</h2><p class="sub">${esc(summary(data))}</p><p>Tap a building, a door, a service or a way in to see what it is. Double-tap anywhere to take the 3D view there. Drag to move the map, pinch or scroll to zoom.</p>`;
      return d;
    }
    const ul = document.createElement('ul');
    if (h.type === 'structure') {
      const s = data.structures[h.id] || { rooms: [], people: [], services: [], label: {} }, r = this.app.model.spaces.exterior.refs.get(h.id), b = r && this.baseOf(r);
      d.innerHTML = `<h2>${esc(s.label?.title || b?.name || this.app.nameOf?.(h.id) || 'A structure')}</h2><p class="sub">${esc(b?.edid || '')}${s.area ? `, about ${Math.round(s.area / UPM / UPM)} square metres` : ''}</p>`;
      ul.append(this.row('marker', 'var(--map-roof)', 'Go to it', 'the 3D view looks at it from above', () => this.goRef(h.id)));
      if (s.rooms.length) { const t = document.createElement('h3'); t.textContent = 'Rooms'; d.append(ul, t); }
      const rooms = document.createElement('ul');
      for (const rm of s.rooms) rooms.append(this.row('door', 'var(--map-roof-edge)', rm.name, rm.doors.length > 1 ? `through ${rm.doors.length - 1} more door${rm.doors.length > 2 ? 's' : ''}` : 'its door outside', () => this.goRoom(rm.space)));
      d.append(ul, rooms);
      const ppl = (s.people || []).map((p) => this.byId.get(p)).filter(Boolean);
      if (ppl.length) {
        const t = document.createElement('h3'); t.textContent = 'Who lives here'; const pl = document.createElement('ul');
        for (const p of ppl) pl.append(this.personRow(p));
        d.append(t, pl);
      }
      const work = (s.workers || []).map((p) => this.byId.get(p)).filter(Boolean);
      if (work.length) { const t = document.createElement('h3'); t.textContent = 'Who works here'; const pl = document.createElement('ul'); for (const p of work) pl.append(this.personRow(p)); d.append(t, pl); }
      const sv = (s.services || []).map((i) => data.services[i]);
      if (sv.length) { const t = document.createElement('h3'); t.textContent = 'Services here'; const sl = document.createElement('ul'); for (const x of sv) sl.append(this.serviceRow(x)); d.append(t, sl); }
      return d;
    }
    if (h.type === 'service') { const s = data.services[h.id]; d.innerHTML = `<h2>${esc(s.word)}</h2>`; ul.append(this.serviceRow(s, true)); d.append(ul); return d; }
    if (h.type === 'way') { const w = data.ways_in[h.id]; d.innerHTML = `<h2>${esc(w.label)}</h2>`; ul.append(this.wayRow(w)); d.append(ul); return d; }
    if (h.type === 'person') { const p = this.byId.get(h.id); d.innerHTML = `<h2>${esc(p.name)}</h2><p class="sub">${esc(p.role || '')}</p>`; ul.append(this.personRow(p)); d.append(ul); return d; }
    if (h.type === 'quest') {
      const q = data.quests.find((x) => x.id === h.id); d.innerHTML = `<h2>${esc(questName(q))}</h2><p class="sub">${esc(q.about || '')}</p>`;
      ul.append(this.row('quest', 'var(--map-quest)', 'Go to it', q.space === 'exterior' ? 'outside' : `in ${data.rooms[q.space]?.name || q.space}`, () => this.goSpot(q))); d.append(ul); return d;
    }
    if (h.type === 'notable') {
      const n = data.notable.find((x) => x.ref === h.id); d.innerHTML = `<h2>${esc(NOTABLE[n.what] || n.name)}</h2><p class="sub">${esc(n.name || '')}</p>`;
      ul.append(this.row(n.what.startsWith('hist') ? 'hist' : 'marker', 'var(--map-hist)', 'Go to it', '', () => this.goRef(n.ref))); d.append(ul); return d;
    }
    return d;
  }
  personRow(p) {
    const home = p.home_name || (p.home === 'exterior' ? 'sleeps outdoors' : p.home);
    const li = this.row('person', 'var(--map-person)', p.name, `${p.role || ''}${home ? `, ${home}` : ''}${p.hours?.length ? `, works ${hours(p.hours)}` : ''}`, p.work ? () => this.goSpot({ space: p.work_space, pos: p.work, door: null }, p) : null);
    li.onclick = () => { this.sel = { type: 'person', id: p.id }; this.redraw(); };
    return li;
  }
  serviceRow(s, full = false) {
    const where = s.kind === 'law' ? (s.work_at || '') : s.space && s.space !== 'exterior' ? `in ${this.data.rooms[s.space]?.name || s.space}` : 'outdoors';
    let sub = [s.who, where, s.hours?.length ? hours(s.hours) : ''].filter(Boolean).join(', ');
    if (s.kind === 'station') sub = where;
    let more = '';
    if (s.detail && s.kind !== 'station') more += esc(s.detail.charAt(0).toUpperCase() + s.detail.slice(1));
    const sells = this.sells(s);
    if (sells) more += `${more ? '<br>' : ''}Sells ${esc(sells)}`;
    if (s.destinations?.length) more += `${more ? '<br>' : ''}To ${s.destinations.map((x) => `${esc(x.name)}${x.fare ? ` (${x.fare} gold, ${x.hours} h)` : ''}`).join(', ')}`;
    if (s.kind === 'law' && s.jail) more += `<br>Jail: ${esc(s.jail.name)}`;
    const title = s.kind === 'law' ? (s.jail ? `Law: the jail in ${s.jail.name}` : 'Law: the native Owing, no jail') : s.kind === 'trainer' && s.detail ? s.detail.replace(/\s*\(.*\)$/, '').replace(/,.*$/, '') : s.word;
    if (s.kind === 'trainer') more = more.replace(esc(s.detail.charAt(0).toUpperCase() + s.detail.slice(1)), '').replace(/^<br>/, '');
    const li = this.row(SVC_ICON(s.kind), s.kind === 'law' ? 'var(--warn)' : 'var(--map-service)', title, sub, () => this.goService(s), more);
    li.onclick = () => this.showOnMap(this.servicePos(s), { type: 'service', id: this.data.services.indexOf(s) });
    return li;
  }
  sells(s) {
    if (!s.kind.startsWith('trader-')) return '';
    const t = (this.app.stockData?.stock?.traders || []).find((x) => x.person === s.person && (x.give_seq == null || true));
    if (!t?.items?.length) return '';
    const names = t.items.map((i) => this.app.stockItems?.get(i.item)?.name || i.why?.split(/[,(]/)[0]).filter(Boolean);
    return names.slice(0, 6).join(', ') + (names.length > 6 ? ` and ${names.length - 6} more` : '') + (t.gold ? `; holds ${t.gold} gold` : '');
  }
  servicesEl({ onMap = false } = {}) {
    const d = document.createElement('div'); d.className = 'svc-list';
    const all = this.data?.services || [];
    if (!all.length) { d.innerHTML = '<p>No one at this place offers a service yet: the place\'s people have no services in their rows.</p>'; return d; }
    for (const [title, test] of GROUPS) {
      const rows = all.filter(test); if (!rows.length) continue;
      const h = document.createElement('h3'); h.textContent = title; const ul = document.createElement('ul');
      for (const s of rows) ul.append(this.serviceRow(s));
      d.append(h, ul);
    }
    if (!all.some((s) => s.kind === 'law')) d.append(Object.assign(document.createElement('p'), { textContent: 'The place keeps no law of its own.' }));
    return d;
  }
  wayRow(w) {
    const sub = w.kind === 'road' ? (w.designed ? `meets the place's street${w.street_name ? `: ${w.street_name}` : ''}` : 'no street of the place meets it here') : w.from?.length ? `to ${w.from.join(', ')}` : '';
    const li = this.row(w.kind === 'road' ? 'way' : w.kind === 'water' ? 'boat' : 'rootworm', 'var(--map-way)', w.label, sub, () => this.goWay(w));
    li.onclick = () => this.showOnMap(w.at, { type: 'way', id: this.data.ways_in.indexOf(w) });
    return li;
  }
  waysEl() {
    const d = document.createElement('div'), ways = this.data?.ways_in || []; d.className = 'svc-list';
    const roads = ways.filter((w) => w.kind === 'road'), other = ways.filter((w) => w.kind !== 'road');
    const h = document.createElement('h3'); h.textContent = 'By road'; d.append(h);
    if (!roads.length) d.append(Object.assign(document.createElement('p'), { className: 'map-note', textContent: `No road of the world comes into ${this.data.title}: it is reached ${other.length ? 'by water or by rootworm' : 'across the marsh on foot'}.` }));
    else {
      const ul = document.createElement('ul'); for (const w of roads) ul.append(this.wayRow(w)); d.append(ul);
      const plain = roads.filter((w) => !w.designed);
      if (plain.length) d.append(Object.assign(document.createElement('p'), { className: 'map-note', textContent: plain.length === roads.length ? `${this.data.title} has no designed way in from the road: no street of the place meets ${roads.length > 1 ? 'any of its roads' : 'the road'} where it arrives.` : `${plain.length} of the ${roads.length} roads arrive where no street of the place meets them.` }));
    }
    if (other.length) { const h2 = document.createElement('h3'); h2.textContent = 'By water and by rootworm'; const ul = document.createElement('ul'); for (const w of other) ul.append(this.wayRow(w)); d.append(h2, ul); }
    return d;
  }
  showOnMap(pos, sel) {
    if (!pos) return; this.sel = sel; this.flash = { pos, until: performance.now() + 1600 };
    if (!this.sheet.hidden) { const P = this.big; const x = P.sx(pos[0]), y = P.sy(pos[1]); if (x < 40 || y < 40 || x > P.w - 40 || y > P.h - 40) P.c = [pos[0], pos[1]]; this.renderSide(); }
    this.redraw();
  }

  // ---------- the Services panel in the editor ----------
  servicesPanel(which = this.panelTab || 'services') {
    const a = this.app; this.panelTab = which; a.panels.name = 'placemap-services';
    const tabs = document.createElement('div'); tabs.className = 'svc-tabs'; tabs.role = 'tablist';
    for (const [k, t] of [['services', 'Services'], ['ways', 'Ways in']]) {
      const b = document.createElement('button'); b.textContent = t; b.setAttribute('aria-selected', String(which === k)); b.onclick = () => this.servicesPanel(k); tabs.append(b);
    }
    const intro = Object.assign(document.createElement('p'), { textContent: which === 'services' ? 'Tap a row to see it on the minimap; Go takes the 3D view to it.' : 'Where the world\'s roads and water routes come into the place. Go stands you on the way in, looking in.' });
    const body = !this.data ? Object.assign(document.createElement('p'), { textContent: 'The place map is not ready yet; it is made from the place\'s files in a moment.' }) : which === 'services' ? this.servicesEl() : this.waysEl();
    const map = document.createElement('button'); map.className = 'quiet'; map.textContent = 'Open the map'; map.style.marginTop = '14px'; map.onclick = () => this.open(which);
    a.panels.show(which === 'services' ? 'Services' : 'Ways in', [tabs, intro, body, map]);
    a.tools?.markRail?.('placemap-services');
  }

  // ---------- going there: the 3D camera ----------
  ext() { const a = this.app; if (a.ours.space !== 'exterior') a.leave(a.ours, 0); }
  goTo(pos, { yaw = null, dist = 1800, pitch = 0.8, keepYaw = false, close = true, z = null } = {}) {
    const a = this.app, v = a.ours.view; this.ext();
    const o = a.ours.origin, gz = z ?? Math.max(a.terrain?.heightAt(pos[0], pos[1]) ?? 0, a.terrain?.waterAt(pos[0], pos[1]) ?? -1e9);
    v.rig.target.set(pos[0] - o[0], pos[1] - o[1], gz - o[2]);
    v.rig.dist = dist; v.rig.pitch = pitch; if (yaw != null && !keepYaw) v.rig.yaw = yaw;
    v.changed(); a.ours.terrainMesh?.update(v.rig.target);
    this.flash = { pos, until: performance.now() + 1600 }; if (close) this.close(); this.redraw();
  }
  goRef(id) {
    const r = this.app.model.spaces.exterior.refs.get(id); if (!r) return;
    const s = this.shapes().find((x) => x.ref.id === id);
    const span = s ? Math.max(s.box[2] - s.box[0], s.box[3] - s.box[1]) : 600;
    this.goTo(r.pos, { dist: Math.max(900, span * 1.6), pitch: 0.85, keepYaw: true });
  }
  goRoom(space, spot = null) {
    const a = this.app, chain = this.data?.rooms?.[space]?.doors; if (!chain) return;
    this.ext(); this.close();
    for (const did of chain) {
      const cur = a.ours.space, door = a.model.spaces[cur]?.refs.get(did);
      if (!door) { a.toast?.('That room\'s door is no longer in the place.'); return; }
      a.enter(a.ours, door);
    }
    if (spot?.pos) {
      const v = a.ours.view, o = a.ours.origin;
      v.rig.target.set(spot.pos[0] - o[0], spot.pos[1] - o[1], (spot.pos[2] ?? v.floorZ ?? 0) - o[2]); v.rig.dist = 700; v.changed();
    }
  }
  goSpot(q, person = null) {
    if (q.space && q.space !== 'exterior') return this.goRoom(q.space, q.pos ? q : null);
    this.goTo(q.pos, { dist: 1100, pitch: 0.7, keepYaw: true, z: q.pos?.[2] ?? null });
    if (person) this.sel = { type: 'person', id: person.id };
  }
  goService(s) {
    if (s.space && s.space !== 'exterior') return this.goRoom(s.space, s.kind === 'station' ? null : null);
    const pos = this.servicePos(s); if (pos) this.goTo(pos, { dist: 1100, pitch: 0.7, keepYaw: true });
    this.sel = { type: 'service', id: this.data.services.indexOf(s) };
  }
  goWay(w) {
    // stand on the way in, looking in: the camera a little out along the road, low, facing along it
    const yaw = Math.atan2(-w.look[1], -w.look[0]), at = w.at;
    const target = [at[0] + w.look[0] * 500, at[1] + w.look[1] * 500];
    const z = Math.max(this.app.terrain?.heightAt(target[0], target[1]) ?? 0, this.app.terrain?.waterAt(target[0], target[1]) ?? -1e9) + 140;
    this.goTo(target, { yaw, dist: 900, pitch: 0.16, z });
    this.flash = { pos: at, until: performance.now() + 1600 };
  }
  goHit(h) {
    const d = this.data;
    if (h.type === 'structure') return this.goRef(h.id);
    if (h.type === 'service') return this.goService(d.services[h.id]);
    if (h.type === 'way') return this.goWay(d.ways_in[h.id]);
    if (h.type === 'quest') return this.goSpot(d.quests.find((x) => x.id === h.id));
    if (h.type === 'notable') return this.goRef(h.id);
    if (h.type === 'person') { const p = this.byId.get(h.id); return this.goSpot({ space: p.work_space, pos: p.work }, p); }
  }

  // ---------- a reader with no studio (the Atlas): Go opens the studio at the spot ----------
  readerGo(url) { if (url) window.open(url, '_blank', 'noopener'); }
  // ---------- the rail ----------
  addRail() {
    const rail = $('#rail'); if (!rail) return;
    const add = (tool, label, icon, fn) => {
      if (rail.querySelector(`[data-tool="${tool}"]`)) return;
      const b = document.createElement('button'); b.dataset.tool = tool; b.setAttribute('aria-pressed', 'false');
      b.innerHTML = `${svg(icon)}<span>${label}</span>`; b.onclick = fn; rail.append(b);
    };
    add('map', 'Map', 'marker', () => (this.sheet.hidden ? this.open() : this.close()));
    add('placemap-services', 'Services', 'trader', () => this.servicesPanel('services'));
    // the rail is built again by the tools: the two buttons come back each time
    if (!this._railWatch) { this._railWatch = new MutationObserver(() => { if (!rail.querySelector('[data-tool="map"]')) this.addRail(); }); this._railWatch.observe(rail, { childList: true }); }
  }
}
const NOTABLE = { hist: 'The Hist', 'hist-dead': 'The dead Hist', 'sap-pool': 'Sap pool', 'map-marker': 'Map marker', shrine: 'Shrine' };
function summary(d) {
  const homes = Object.values(d.structures || {}).filter((s) => s.rooms?.length || s.people?.length).length;
  const sv = (d.services || []).filter((s) => s.kind !== 'station' && s.kind !== 'law').length;
  const ways = (d.ways_in || []).length;
  return `${homes} buildings with rooms or people, ${(d.people || []).length} people, ${sv} services, ${ways} way${ways === 1 ? '' : 's'} in`;
}

// ---------- installing over the studio ----------
export function install(app) {
  if (app.placeMap) return app.placeMap;
  const pm = new PlaceMap(app); app.placeMap = pm;
  const wrap = (name, after) => { const f = app[name].bind(app); app[name] = function (...args) { const r = f(...args); try { after(r, ...args); } catch (e) { console.warn('place map', e); } return r; }; };
  // a place is ready when its loading screen goes: the map of that place is read then (once per place opened)
  const q = new URLSearchParams(location.search), at = q.get('at'), room = q.get('room'), way = q.get('way');
  let asked = !!(at || room || way != null);
  const ready = () => {
    if (!app.ready || !app.place || pm.loadedFor === app.place) return;
    pm.loadedFor = app.place; pm.mmFit = false; pm._fitted = false; pm.version = 0; pm.fp.clear(); pm.asked.clear();
    pm.load().then(() => {
      pm.showMini();
      if (!asked || !pm.data || app.place.place_id !== q.get('place')) return;
      asked = false;   // the spot the Atlas asked for, once
      if (room) pm.goRoom(room); else if (way != null && pm.data.ways_in[+way]) pm.goWay(pm.data.ways_in[+way]);
      else if (at) { const [x, y] = at.split(',').map(Number); if (isFinite(x) && isFinite(y)) pm.goTo([x, y], { dist: 1600, keepYaw: true }); }
    }).catch(() => {});
  };
  wrap('loading', (r, text) => { if (text === false) setTimeout(ready, 0); });
  wrap('afterEdit', (r, kind, ops) => { const land = (ops || []).some((o) => String(o.op || '').startsWith('land')); if (land) pm.groundImg = null; pm.edited(); if (!pm.sheet.hidden) pm.renderSide(); });
  wrap('cameraMoved', (r, view) => { if (view === app.ours.view && !pm.mm.hidden) pm.redraw(); });
  wrap('showSpace', () => pm.redraw());
  ready();
  return pm;
}

// ---------- a reader with no studio: the Atlas ----------
// The same map, drawn by the same code, from the map file alone: the structures' poses, the streets and a small grid
// of the ground come in the file (tools/places/placemap.py). Go opens the place in the studio at that spot.
function gridTerrain(g) {
  if (!g) return null;
  const dec = (b) => { const s = atob(b), a = new Int16Array(s.length / 2); for (let i = 0; i < a.length; i++) a[i] = (s.charCodeAt(2 * i) | (s.charCodeAt(2 * i + 1) << 8)) << 16 >> 16; return a; };
  const H = dec(g.h), W = dec(g.w), n = g.n;
  const at = (A, x, y) => {
    const fx = (x - g.x0) / g.step - 0.5, fy = (y - g.y0) / g.step - 0.5;
    const i = Math.max(0, Math.min(n - 2, Math.floor(fx))), j = Math.max(0, Math.min(n - 2, Math.floor(fy))), u = Math.min(1, Math.max(0, fx - i)), v = Math.min(1, Math.max(0, fy - j));
    const a = A[j * n + i], b = A[j * n + i + 1], c = A[(j + 1) * n + i], d = A[(j + 1) * n + i + 1];
    return a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v;
  };
  return { heightAt: (x, y) => at(H, x, y), waterAt: (x, y) => { const w = W[Math.max(0, Math.min(n - 1, Math.floor((y - g.y0) / g.step))) * n + Math.max(0, Math.min(n - 1, Math.floor((x - g.x0) / g.step)))]; return w === -32768 ? null : w; } };
}
export function reader(host, data, { studio = 'https://studio.jacktat-play.stream', showStill = null } = {}) {
  const refs = new Map((data.refs || []).map((r) => [r.id, r]));
  const app = {
    reader: true, place: { place_id: data.place_id, title: data.title },
    model: { spaces: { exterior: { refs } }, paths: new Map((data.paths || []).map((q) => [q.id, q])), quests: null },
    bases: new Map(Object.entries(data.base_models || {}).map(([k, m]) => [k, { model: m }])), srcBases: null,
    terrain: gridTerrain(data.ground), ground: { meta: { anchor: data.centre } }, toast() {}, nameOf: () => null, tools: null,
  };
  const pm = new PlaceMap(app, { host });
  pm.data = data; pm.byId = new Map((data.people || []).map((p) => [p.id, p])); pm.showStill = showStill;
  for (const [m, f] of Object.entries(data.models || {})) pm.fp.set(m, f);
  const url = (q) => `${studio}/?place=${encodeURIComponent(data.place_id)}&${q}`;
  pm.goTo = (pos) => pm.readerGo(url(`at=${Math.round(pos[0])},${Math.round(pos[1])}`));
  pm.goRef = (id) => { const r = refs.get(id); if (r) pm.goTo(r.pos); };
  pm.goRoom = (space) => pm.readerGo(url(`room=${encodeURIComponent(space)}`));
  pm.goWay = (w) => pm.readerGo(url(`way=${data.ways_in.indexOf(w)}`));
  pm.goSpot = (q) => (q.space && q.space !== 'exterior' ? pm.goRoom(q.space) : pm.goTo(q.pos));
  pm.goService = (sv) => (sv.space && sv.space !== 'exterior' ? pm.goRoom(sv.space) : pm.servicePos(sv) && pm.goTo(pm.servicePos(sv)));
  pm.sheet.hidden = false; pm.big.resize(); pm.big.fit(pm.bounds(), 1.3); pm._fitted = true;
  if (data.stills?.length) {   // the recent stills' pins: one button shows or hides them (the Layers tab has the same switch)
    const b = document.createElement('button'); b.className = 'pmap-stills';
    const say = () => { b.textContent = pm.layers.stills ? 'Hide the stills' : `Show the stills (${data.stills.length})`; b.setAttribute('aria-pressed', String(!!pm.layers.stills)); };
    b.onclick = () => { pm.layers.stills = !pm.layers.stills; store.set('studio.map.layers.v1', JSON.stringify(pm.layers)); say(); pm.redraw(); };
    say(); $('.pmap-main', pm.sheet).append(b);
  }
  $('.pmap-title strong', pm.sheet).textContent = data.title;
  $('.pmap-title span', pm.sheet).textContent = summary(data);
  pm.renderSide(); pm.redraw();
  return pm;
}
