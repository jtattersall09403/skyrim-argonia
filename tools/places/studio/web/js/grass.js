// Grass: the game grows it from each land texture's grass list (terrain.json ltex[].grasses: key, edid, model), so
// it is drawn the same way here, with the game's own grass models and textures: a ring of instanced grass round where
// the camera looks, grown where the engine grows it (growingTextures: a quadrant's base everywhere in the quadrant, an
// alpha layer where it leads), never under water, on a slope outside the record's limits, under a building or on a
// path the place's build paints bare. Each grass of a texture's list grows on its own at the game's density (spotsFor:
// the engine's 20-unit grid, density / 100 a point); spots are hashed from the position, so the same ground always
// grows the same blades (the engine's own positions differ). The browser grows a lighter density (densityScale, the
// Detail panel's Grass density) out to GRASS_NEAR and thins beyond by grassKeep; an agent's shot (shotPin) grows the
// full density near the eye.
import * as THREE from 'three';
import { ObjectLayer, loadModel } from './objects.js';
import { spotsFor, slopeOk, waterOk, heightScale, grassKeep, ringRadius, GRASS_FAR, growCentre, growingTextures, STEP } from './grass_rules.js';
import { paintLeadAt } from './paint_rule.js';

const hash = (x, y, k) => { let h = (x * 374761393 + y * 668265263 + k * 2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// the browser's caps: a blade is 10 to 60 triangles, so 20,000 is about a million triangles in one draw per grass
// model, inside a tablet's budget; the nearest blades are kept when the cap bites
const MAX_SPOTS = 20000;
export const DENSITY = { light: 0.08, full: 1 };
// a shot: the game's full density within SHOT_NEAR (about 12 m) of the eye; beyond, (SHOT_NEAR / d)^2 of it, and
// nothing past SHOT_FAR (40 m: the far carpet is the ground's own colour to the eye, and the software renderer pays by
// the blade), up to SHOT_MAX_SPOTS
const SHOT_NEAR = 850, SHOT_FAR = 4000, SHOT_MAX_SPOTS = 30000;
export class GrassLayer extends ObjectLayer {
  // terrain: bundle.js Terrain (or a getter); blocked(x, y): a drawn path; buildings(): [{pos, r}]; paint(): the place's
  // paint rows (a painted texture that leads at a point grows its own grass there, and the ground's none)
  constructor(origin, { terrain, blocked = () => false, buildings = () => [], paint = () => [] }) {
    super(origin, new Map()); this.isGrass = true;
    this.always = true; // the ring does its own thinning by distance: the blades it grows are all drawn
    this.terrain = terrain; this.blocked = blocked; this.buildings = buildings; this.paint = paint; this.view = null;
    this.on = true; this.centre = null; this.stale = true; this.good = new Map(); // grass key -> model usable (true) or missing (false)
    this.lastKey = ''; this.tall = new Map(); this.densityScale = DENSITY.light;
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
    const painted = paintLeadAt(this.paint() || [], x, y); if (painted) return [painted];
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
          // the grass's real height, its mesh's top (the GRAS record has no scale of its own): what the census and a shot's numbers read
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
      const eye = this.pin?.eye, dEye = eye ? Math.hypot((gx + 0.5) * STEP - eye[0], (gy + 0.5) * STEP - eye[1]) : de;
      if (this.pin && dEye > SHOT_FAR) continue;
      const scale = this.pin ? Math.min(1, (SHOT_NEAR / dEye) ** 2) : this.densityScale;
      for (let gi = 0; gi < gs0.length; gi++) {
        const g = gs0[gi], salt = 7919 * (gi + 1), n = spotsFor(g.density, hash(gx, gy, 9 + salt), scale);
        for (let k = 0; k < n; k++) {
          const kk = salt + 10 * k, x = (gx + hash(gx, gy, 1 + kk)) * STEP, y = (gy + hash(gx, gy, 2 + kk)) * STEP;
          if (Math.hypot(x - cx, y - cy) > RING) continue;
          if (!this.grassesAt(x, y).includes(g)) continue;
          const z = t.heightAt(x, y); if (z == null) continue;
          const w = t.waterAt(x, y); if (w != null && !waterOk(g, z - w)) continue;
          if (!slopeOk(g, t.slopeAt(x, y)) || this.blocked(x, y)) continue;
          if (blockers.some((b) => Math.hypot(b.pos[0] - x, b.pos[1] - y) < b.r)) continue;
          const s = heightScale(g, hash(gx, gy, 5 + kk)) * keep.scale;
          const rot = [0, 0, hash(gx, gy, 4 + kk) * 6.2832];
          if (g.fit_to_slope) {
            const e = 32, gxs = (t.heightAt(x + e, y) - t.heightAt(x - e, y)) / (2 * e), gys = (t.heightAt(x, y + e) - t.heightAt(x, y - e)) / (2 * e);
            rot[0] = -Math.atan(gys); rot[1] = Math.atan(gxs);
          }
          list.push({ ref: { id: `grass.${gx}.${gy}.${gi}.${k}`, base: g.key, kind: 'groundcover', pos: [x, y, z], rot, scale: s }, de: dEye });
        }
      }
    }
    const cap = this.pin ? SHOT_MAX_SPOTS : MAX_SPOTS;
    if (list.length > cap) { list.sort((a, b) => a.de - b.de); list.length = cap; }
    this.setRefs(list);
    this.count = list.length;
  }
  setDensity(scale) { this.densityScale = scale; this.invalidate(); }
}
