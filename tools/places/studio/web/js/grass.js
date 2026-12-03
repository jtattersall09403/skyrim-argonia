// Grass: the game grows it from each land texture's grass list (terrain.json ltex[].grasses: key, edid, model), so
// it is drawn the same way here: a ring of instanced grass round where the camera looks, grown where the engine grows
// it (growingTextures: a quadrant's base everywhere in the quadrant, an alpha layer where it leads), never under
// water, on a steep slope or under a building, and in the owner's view not on a path he drew. Spots are a jittered
// grid hashed from the position, so the same ground always grows the same blades. The ring widens with the view (the
// whole town from where one looks at it) and thins with distance from the eye by grassKeep (grass_rules.js): far
// spots are fewer and their blades larger. An agent's shot pins the ring where it stands (shotPin), grows it as
// densely as the game near the eye, from the land's textures alone, with full models and a plain tuft per spot.
import * as THREE from 'three';
import { ObjectLayer, loadModel } from './objects.js';
import { spotsFor, slopeOk, waterOk, heightScale, grassKeep, ringRadius, GRASS_FAR, growCentre, growingTextures } from './grass_rules.js';

const STEP = 150;     // one spot per 150 units (about 2 m)
const hash = (x, y, k) => { let h = (x * 374761393 + y * 668265263 + k * 2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// a ring's cap: a blade is 10 to 60 triangles, so 6000 of them is under 400,000 triangles in one draw per grass
// model, well inside a tablet's budget; the nearest spots are kept when the cap bites
const MAX_SPOTS = 6000;
// a shot standing in the cover: spots this many times denser within SHOT_NEAR of the eye, up to SHOT_MAX_SPOTS
const SHOT_DENSITY = 4, SHOT_NEAR = 3000, SHOT_MAX_SPOTS = 24000;
export class GrassLayer extends ObjectLayer {
  // terrain: bundle.js Terrain (or a getter); blocked(x, y): a drawn path; buildings(): [{pos, r}]
  constructor(origin, { terrain, blocked = () => false, buildings = () => [] }) {
    super(origin, new Map()); this.isGrass = true;
    this.always = true; // the ring does its own thinning by distance: the blades it grows are all drawn
    this.terrain = terrain; this.blocked = blocked; this.buildings = buildings; this.view = null;
    this.on = true; this.centre = null; this.stale = true; this.good = new Map(); // grass key -> model usable (true) or missing (false)
    this.lastKey = ''; this.tall = new Map(); this.tufts = null;
  }
  invalidate() { this.stale = true; this._blockersStale = true; this._dirty = true; this.onDirty(); }
  setOn(on) { this.on = on; this.invalidate(); }
  // The land texture that dominates a point: the heaviest of its alpha layers (each opacity a weight) and the base
  // (1 - their sum).
  texAt(x, y) {
    const t = this.terrain(); if (!t) return null;
    const cell = t.cellAt(x, y), c = t.cells.get(cell.join(',')); if (!c) return null;
    const lx = (x - cell[0] * t.size) / t.size, ly = (y - cell[1] * t.size) / t.size;
    const qi = (ly >= 0.5 ? 2 : 0) + (lx >= 0.5 ? 1 : 0), q = c.quadrants[qi]; if (!q) return null;
    const col = Math.max(0, Math.min(16, Math.round(((lx - (qi % 2) * 0.5) / 0.5) * 16)));
    const row = Math.max(0, Math.min(16, Math.round(((ly - (qi >> 1) * 0.5) / 0.5) * 16)));
    let best = q.base, sum = 0, top = 0;
    for (const l of q.layers) { const a = l.alpha ? l.alpha[row * 17 + col] : 0; sum += a; if (a > top) { top = a; best = l.tex; } }
    return top > 1 - sum ? best : q.base;
  }
  // The textures that grow grass at a point (growingTextures: the quadrant's base everywhere, a layer where it leads).
  texesAt(x, y) {
    const t = this.terrain(); if (!t) return [];
    const cell = t.cellAt(x, y), c = t.cells.get(cell.join(',')); if (!c) return [];
    const lx = (x - cell[0] * t.size) / t.size, ly = (y - cell[1] * t.size) / t.size;
    const qi = (ly >= 0.5 ? 2 : 0) + (lx >= 0.5 ? 1 : 0), q = c.quadrants[qi];
    const col = Math.max(0, Math.min(16, Math.round(((lx - (qi % 2) * 0.5) / 0.5) * 16)));
    const row = Math.max(0, Math.min(16, Math.round(((ly - (qi >> 1) * 0.5) / 0.5) * 16)));
    return growingTextures(q, row, col);
  }
  grassesAt(x, y) {
    const out = [], seen = new Set();
    for (const tex of this.texesAt(x, y)) for (const g of this.grassesOf(tex)) if (!seen.has(g.key)) { seen.add(g.key); out.push(g); }
    return out;
  }
  grassesOf(tex) {
    const t = this.terrain(); const list = t?.ltex?.[tex]?.grasses || [];
    const out = [];
    for (const g of list) {
      if (!g.model) continue;
      if (!this.good.has(g.key)) {
        this.good.set(g.key, undefined);
        this.bases.set(g.key, { key: g.key, kind: 'groundcover', model: g.model, bounds: [[-30, -30, 0], [30, 30, 60]] });
        // a model the game cannot find either (the converter's placeholder box) grows nothing
        loadModel(g.model, 0, 1, 'groundcover').then((parts) => {
          this.good.set(g.key, !!parts?.length && !parts.placeholder);
          // the grass's real height, its mesh's top (the GRAS record has no scale of its own): the tufts' height
          let top = 0; for (const pt of parts || []) { pt.geometry.computeBoundingBox(); top = Math.max(top, pt.geometry.boundingBox.max.z); }
          this.tall.set(g.key, top); this.invalidate();
        });
      }
      if (this.good.get(g.key)) out.push(g);
    }
    return out;
  }
  cull(camera) {
    const v = this.view, t = this.terrain();
    if (v && t && this.on && (this.pin || v.rig.dist < GRASS_FAR)) {
      const { cx, cy, d } = growCentre(v.rig, this.origin, this.pin);
      // grown again when the view slides a fifth of the ring or zooms by a third
      if (this.stale || !this.centre || Math.hypot(cx - this.centre[0], cy - this.centre[1]) > ringRadius(d) * 0.2
        || d / this.grownAt > 1.33 || this.grownAt / d > 1.33) this.regrow(cx, cy, t, d);
    } else if (this.refs.length) { this.centre = null; this.setRefs([]); }
    return super.cull(camera);
  }
  regrow(cx, cy, t, dist = 3000) {
    this.stale = false; this.centre = [cx, cy]; this.grownAt = dist;
    const RING = ringRadius(dist);
    // the buildings are listed once per change of the place, and only those near the ring are tested per spot
    if (!this._blockers || this._blockersStale) { this._blockers = this.buildings(); this._blockersStale = false; }
    const blockers = this._blockers.filter((b) => Math.hypot(b.pos[0] - cx, b.pos[1] - cy) < RING + b.r), list = [];
    const x0 = Math.floor((cx - RING) / STEP), x1 = Math.ceil((cx + RING) / STEP), y0 = Math.floor((cy - RING) / STEP), y1 = Math.ceil((cy + RING) / STEP);
    for (let gx = x0; gx <= x1; gx++) for (let gy = y0; gy <= y1; gy++) {
      // how far the eye is from this spot (the view's distance and the spot's from where it looks): far spots thin
      const de = Math.hypot(dist, (gx + 0.5) * STEP - cx, (gy + 0.5) * STEP - cy), keep = grassKeep(de);
      if (keep.p < 1 && hash(gx, gy, 8) >= keep.p) continue;
      const gs0 = this.grassesAt((gx + 0.5) * STEP, (gy + 0.5) * STEP); if (!gs0.length) continue;
      // a shot standing in the cover (pinned) grows it as densely as the game does near the eye and, like the game,
      // from the land's textures alone: a drawn path is grassless only where the build paints it so
      const n = spotsFor(gs0[0].density * (this.pin && de < SHOT_NEAR ? SHOT_DENSITY : 1), hash(gx, gy, 9));
      for (let k = 0; k < n; k++) {
        const x = (gx + hash(gx, gy, 1 + 10 * k)) * STEP, y = (gy + hash(gx, gy, 2 + 10 * k)) * STEP;
        if (Math.hypot(x - cx, y - cy) > RING) continue;
        const gs = this.grassesAt(x, y); if (!gs.length) continue;
        const g = gs[Math.floor(hash(gx, gy, 3 + 10 * k) * gs.length) % gs.length];
        const z = t.heightAt(x, y); if (z == null) continue;
        const w = t.waterAt(x, y); if (w != null && !waterOk(g, z - w)) continue;
        const slope = t.slopeAt(x, y);
        if (!slopeOk(g, slope) || (!this.pin && this.blocked(x, y))) continue;
        if (blockers.some((b) => Math.hypot(b.pos[0] - x, b.pos[1] - y) < b.r)) continue;
        const s = heightScale(g, hash(gx, gy, 5 + 10 * k)) * keep.scale;
        const rot = [0, 0, hash(gx, gy, 4 + 10 * k) * 6.2832];
        if (g.fit_to_slope) {
          const e = 32, gxs = (t.heightAt(x + e, y) - t.heightAt(x - e, y)) / (2 * e), gys = (t.heightAt(x, y + e) - t.heightAt(x, y - e)) / (2 * e);
          rot[0] = -Math.atan(gys); rot[1] = Math.atan(gxs);
        }
        list.push({ ref: { id: `grass.${gx}.${gy}.${k}`, base: g.key, kind: 'groundcover', pos: [x, y, z], rot, scale: s }, de });
      }
    }
    const cap = this.pin ? SHOT_MAX_SPOTS : MAX_SPOTS;
    if (list.length > cap) { list.sort((a, b) => a.de - b.de); list.length = cap; }
    this.setRefs(list);
    this.growTufts(this.pin ? list : []);
  }
  // A shot standing in the cover (pinned) also draws each spot as a plain tuft of five crossed blades at the grass's
  // real height: a grass mesh is mostly cut-out leaves, which the agent's software renderer thins to a few stalks, so
  // the still would show bare ground where the game shows grass to the chest.
  growTufts(list) {
    if (this.tufts) { this.root.remove(this.tufts); this.tufts.dispose(); this.tufts = null; }
    const spots = list.filter((e) => (this.tall.get(e.ref.base) || 0) > 4);
    if (!spots.length) return;
    this.tufts = new THREE.InstancedMesh(tuftGeometry(), tuftMaterial(), spots.length);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e3 = new THREE.Euler(), v = new THREE.Vector3(), sc = new THREE.Vector3();
    spots.forEach((e, i) => {
      const r = e.ref, h = this.tall.get(r.base) * (r.scale ?? 1);
      v.set(r.pos[0] - this.origin[0], r.pos[1] - this.origin[1], r.pos[2] - this.origin[2]);
      q.setFromEuler(e3.set(0, 0, r.rot[2])); sc.set(h * 0.35, h * 0.35, h);
      this.tufts.setMatrixAt(i, m.compose(v, q, sc));
    });
    this.tufts.frustumCulled = false; this.tufts.userData.grassTufts = true; this.root.add(this.tufts);
  }
}

let tuftGeo = null, tuftMat = null;
// five tapered blades crossed and leaning a little, a unit high, darker at the foot
function tuftGeometry() {
  if (tuftGeo) return tuftGeo;
  const pos = [], col = [];
  for (let k = 0; k < 5; k++) {
    const a = (k * Math.PI) / 5, cx = Math.cos(a) * 0.25, cy = Math.sin(a) * 0.25, lean = (k % 2 ? 0.2 : -0.2);
    pos.push(-cx, -cy, 0, cx, cy, 0, -cy * lean, cx * lean, 1);
    col.push(0.12, 0.15, 0.07, 0.12, 0.15, 0.07, 0.3, 0.36, 0.17);
  }
  tuftGeo = new THREE.BufferGeometry();
  tuftGeo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  tuftGeo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  tuftGeo.computeVertexNormals();
  return tuftGeo;
}
function tuftMaterial() {
  return tuftMat ??= new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
}
