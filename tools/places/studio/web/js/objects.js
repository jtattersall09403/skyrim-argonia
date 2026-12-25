// Placed things drawn fast: one instanced mesh per base (a box of its bounds until its model arrives, and the
// box again far away), frustum and distance culling, models fetched lazily nearest first.
import { packGeometry } from './pack.js';
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/three-0.170.0/addons/loaders/GLTFLoader.js';
import { getMesh } from './api.js';
import { refMatrix } from './xform.js';
import { colourOf, isEffect, isLitFire } from './lights.js';
import { DRAWN } from './markers.js';
export { isEffect, isLitFire, FIRE_LIGHT } from './lights.js';
import { halfExtents, hasPrim, isRound } from './prims.js';
import { isPlacedWater } from './water_look.js';
import { WaterSurface } from './water.js';

export const KIND_COLOUR = {
  building: '#a08f78', static: '#9a9488', clutter: '#c4a46a', tree: '#4f6b3a', plant: '#6f9a4a', groundcover: '#86a35a',
  rock: '#8b8a84', furniture: '#a5754b', door: '#c98b3c', container: '#9b6a3c', light: '#f2cf6a', activator: '#7aa3b8',
  marker: '#d05ad0', actor: '#4fa3d9', water: '#3d6f78', other: '#999999',
};
// How far each kind is drawn in full, and then as a box, in game units.
// Nearer than the first: the model (the light version for plants, trees and rocks); out to the second: a stand-in
// of the bounds (a cone for trees); beyond: not drawn.
const RANGE = {
  groundcover: [4000, 4000], plant: [8000, 140000], tree: [12000, 140000], rock: [12000, 140000], clutter: [8000, 30000],
  light: [6000, 8000], marker: [6000, 8000], default: [40000, 80000],
};
const PICK_RANK = { actor: 0, door: 1, furniture: 2, container: 2, clutter: 3, light: 3, activator: 3, marker: 3,
  building: 4, static: 5, rock: 6, tree: 7, plant: 8, groundcover: 9, water: 10, other: 6 };
export const pickRank = (k) => PICK_RANK[k] ?? 6;
// picking by a model's triangles: one ray and one stand-in mesh reused, both faces counted (a wall seen from inside)
let pickRay = null, pickMesh = null;
const pickSide = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });

// Textures inside a model are fetched here, not by the loader: a texture the server lacks (a missing normal map,
// or one the mod itself never shipped) falls back quietly instead of failing in the console. Normal maps are
// fetched for the big surfaces a room or a street is made of (NORMAL_KINDS: walls, floors, furniture), at the
// converter's small size, so plaster, planks and mud show their relief; small things and plants stay plain.
const WRAP = { 33071: THREE.ClampToEdgeWrapping, 33648: THREE.MirroredRepeatWrapping, 10497: THREE.RepeatWrapping };
const FLAT = (() => { const t = new THREE.DataTexture(new Uint8Array([128, 128, 255, 255]), 1, 1); t.needsUpdate = true; t.userData.flat = true; return t; })();
const texCache = new Map(); // url -> Promise<Texture|null>
// Detail set by the governor (governor.js): veg scales how far plants, trees, rocks and clutter are drawn,
// density thins far vegetation (every n-th), lod scales the distance the full model is used, tex caps texture size.
export const detail = { veg: 1, density: 1, lod: 1, tex: 4096 };
const BM = { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
function fetchTexture(url, sampler) {
  if (!texCache.has(url)) {
    texCache.set(url, fetch(url, { credentials: 'same-origin' })
      // the server answers a texture it lacks with 200 and X-Argonia-Missing: 1 (or 404): both are missing
      .then((r) => (r.ok && r.headers.get('X-Argonia-Missing') !== '1' ? r.blob() : null))
      .then((b) => (b ? createImageBitmap(b, BM) : null))
      // textures larger than the governor's size are scaled down as they arrive (detail.tex)
      .then((bm) => (bm && Math.max(bm.width, bm.height) > detail.tex
        ? createImageBitmap(bm, { ...BM, resizeWidth: Math.max(1, Math.round(bm.width * detail.tex / Math.max(bm.width, bm.height))),
          resizeHeight: Math.max(1, Math.round(bm.height * detail.tex / Math.max(bm.width, bm.height))), resizeQuality: 'medium' }) : bm))
      .then((bm) => {
        if (!bm) return null;
        const t = new THREE.Texture(bm); t.flipY = false; t.anisotropy = 2;
        t.wrapS = WRAP[sampler?.wrapS] ?? THREE.RepeatWrapping; t.wrapT = WRAP[sampler?.wrapT] ?? THREE.RepeatWrapping;
        t.needsUpdate = true; return t;
      })
      .catch(() => null));
  }
  return texCache.get(url);
}
// Plants, rocks and small things are many and seen small: their textures are asked for at a quarter of the memory.
const SMALL_TEX = new Set(['tree', 'plant', 'groundcover', 'rock', 'clutter', 'light', 'marker', 'other']);
const NORMAL_KINDS = new Set(['building', 'static', 'furniture', 'container', 'door']);
const sized = (uri, kind) => (SMALL_TEX.has(kind) ? uri.replace(/([?&]size=)(\d+)/, (m, a, n) => a + Math.min(Number(n), 256)) : uri);
class QuietTextures {
  constructor(parser, kind) { this.parser = parser; this.kind = kind; this.name = 'studio_quiet_textures'; }
  loadTexture(i) {
    const json = this.parser.json, def = json.textures[i], img = json.images?.[def.source];
    if (!img?.uri || img.uri.startsWith('data:')) return null;
    const normalOnly = !(json.materials || []).some((m) => m.pbrMetallicRoughness?.baseColorTexture?.index === i || m.emissiveTexture?.index === i);
    if (normalOnly && !NORMAL_KINDS.has(this.kind)) return Promise.resolve(FLAT);
    if (normalOnly) return fetchTexture(img.uri, json.samplers?.[def.sampler]).then((t) => t || FLAT);
    return fetchTexture(sized(img.uri, this.kind), json.samplers?.[def.sampler]).then((t) => {
      if (t) return t;
      const m = new THREE.Texture(); m.userData.missing = img.uri; return m;
    });
  }
}
const loaderFor = (kind) => new GLTFLoader().register((parser) => new QuietTextures(parser, kind));

// One plain material per look, shared: the diffuse (or, when the texture is missing, a quiet colour of the
// thing's kind from the land's palette), cut-out alpha for leaves and lily pads (blending does not sort inside
// an instanced mesh, and draws a blended pad's empty rim as a pale ring), both faces where the model wants them.
// The converter's `look` (the material's extras) says how the game draws the rest: an effect shader unlit in its
// colour, light added where it blends additively (black is nothing); glass a pale see-through tint; a glow map or
// an emissive colour drawn as the surface's own light. A normal map gives the surface its relief: Skyrim's maps
// keep green towards the texture's +v (DirectX's way), so the scale is (1, 1) on the screen-space tangents. An
// environment-mapped surface (lacquer, polished metal, glazed pots) is glossy: a highlight from each light and a
// soft reflection of a plain room (ENV), so a dark lacquer reads as polished, never as untextured black.
const matCache = new Map();
const GLASS = '#d6e4e4';
const SHEEN = 0.08;      // the game weighs the reflection by the normal map's alpha: a mean of 0.25 on its wooden bowls, 0.64 on glazed pots, 0.89 on silver
const NORMAL_SCALE = new THREE.Vector2(1, 1);
let envCube = null;
// a room's reflection, plain: a lighter ceiling, mid walls, a dark floor (game z is up; three's cube faces are +x,
// -x, +y, -y, +z, -z in its own axes, and the studio's scene keeps game axes, so +z is the ceiling)
function envMap() {
  if (envCube) return envCube;
  const face = (top, bottom) => {
    const c = document.createElement('canvas'); c.width = c.height = 16; const g = c.getContext('2d');
    const r = g.createLinearGradient(0, 0, 0, 16); r.addColorStop(0, top); r.addColorStop(1, bottom); g.fillStyle = r; g.fillRect(0, 0, 16, 16);
    return c;
  };
  const side = face('#8a8a8a', '#3a3a3a');
  envCube = new THREE.CubeTexture([side, side, side, side, face('#b0b0b0', '#b0b0b0'), face('#202020', '#202020')]);
  envCube.colorSpace = THREE.SRGBColorSpace; envCube.needsUpdate = true;
  return envCube;
}
// A placed water (a puddle, King of the Murkmire's Hist sap) is drawn as a liquid by water.js, per group; this plain
// material, in its water's colour (`tint`, the catalogue's water.shallow), is only what a part is made with first.
export function plainMaterial(m, kind, tint = null) {
  const missing = m.map?.userData.missing, map = m.map && !missing && m.map.image ? m.map : null;
  const glowMap = m.emissiveMap && !m.emissiveMap.userData.missing && m.emissiveMap.image ? m.emissiveMap : null;
  const look = m.userData?.look || 'lit', add = m.userData?.blend === 'add';
  const cut = m.alphaTest > 0 || m.transparent;
  const colour = (map || look === 'effect') ? m.color.getHexString() : tint ? tint.map((v) => v.toString(16).padStart(2, '0')).join('') : (KIND_COLOUR[kind] || '#8a8270').replace('#', '');
  const glow = glowMap || (m.emissive && m.emissive.getHex()) ? m.emissive.getHexString() : '';
  const blades = kind === 'groundcover' && cut && !!map;   // grass: cut-out blades kept whole at a distance (below)
  const nmap = map && !blades && m.normalMap && !m.normalMap.userData.flat && m.normalMap.image ? m.normalMap : null;
  const env = !!m.userData?.env && look === 'lit';
  const key = `${blades}|${map?.uuid || '-'}|${colour}|${cut}|${m.side}|${m.vertexColors}|${look}|${add}|${glowMap?.uuid || "-"}|${glow}|${env}|${nmap?.uuid || '-'}`;
  if (!matCache.has(key)) {
    let made;
    if (look === 'glass' && add) {     // a jar that adds its light over a black map: a sheen where it turns from the eye, and nothing else
      made = new THREE.MeshPhongMaterial({ color: '#000000', specular: '#3c4444', shininess: 60, envMap: envMap(), combine: THREE.AddOperation, reflectivity: 0.08,
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.FrontSide, name: m.name });
    } else if (look === 'glass') {
      made = new THREE.MeshLambertMaterial({ color: GLASS, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide, name: m.name });
    } else if (look === 'effect') {
      made = new THREE.MeshBasicMaterial({ map, color: `#${colour}`, vertexColors: m.vertexColors, transparent: true, depthWrite: false,
        blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, side: m.side, name: m.name });
    } else if (blades) {
      // grass is lit flat, as the game lights it (its ambient, no dark undersides), and unlit is what keeps a shot fast:
      // a meadow is blades drawn over each other many times, and a lit blade pays for every lamp of the place each time
      made = new THREE.MeshBasicMaterial({ map, color: new THREE.Color(`#${colour}`).multiplyScalar(GRASS_LIGHT), side: m.side,
        vertexColors: m.vertexColors, name: m.name });
      keepCoverage(made);
    } else {
      const o = { map, color: `#${colour}`, side: m.side, vertexColors: m.vertexColors,
        alphaTest: cut && map ? Math.max(0.35, m.alphaTest || 0.5) : 0, name: m.name };
      if (nmap) Object.assign(o, { normalMap: nmap, normalScale: NORMAL_SCALE });
      made = env
        ? new THREE.MeshPhongMaterial({ ...o, specular: '#383838', shininess: 48, envMap: envMap(), combine: THREE.AddOperation, reflectivity: SHEEN })
        : new THREE.MeshLambertMaterial(o);
      if (glow) { made.emissive.set(`#${glow}`); made.emissiveMap = glowMap; }
    }
    made.userData.look = look;
    matCache.set(key, made);
    if (missing) console.info(`studio: texture missing on the server, drawn plain: ${missing}`);
  }
  return matCache.get(key);
}

// A grass blade is a strip of texture a few texels wide, cut out by its alpha. Seen from a few metres the texture's
// smaller mip levels average the blade's alpha with the empty texels round it, the cut drops below the threshold and the
// blade vanishes. So here each mip level's alpha is raised by a quarter per level (the usual coverage fix), for the
// first level only (beyond, the raise turns a far clump's stray texels into dots), and the cut sits at 0.3.
// GRASS_LIGHT: the flat light on grass, matched by eye to the game's stills of Helstrom's meadow in rain
export const GRASS_LIGHT = 0.32, GRASS_CUT = 0.3, GRASS_MIP_GAIN = 0.25, GRASS_MIP_MAX = 1;
function keepCoverage(made) {
  made.alphaTest = GRASS_CUT;
  made.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
#ifdef USE_MAP
  { vec2 tx = vMapUv * vec2(textureSize(map, 0)); vec2 dx = dFdx(tx), dy = dFdy(tx);
    float lod = clamp(0.5 * log2(max(dot(dx, dx), dot(dy, dy))), 0.0, ${GRASS_MIP_MAX.toFixed(1)});
    diffuseColor.a *= 1.0 + lod * ${GRASS_MIP_GAIN.toFixed(3)}; }
#endif`);
  };
  made.customProgramCacheKey = () => 'grass-coverage';
}

let inFlight = 0, asked = 0; const queue = [];
// Models asked for and not yet arrived, or arrived and not yet switched on (the agent view waits for none). `asked`
// counts groups whose model was asked for and not yet handed over: a model already in the page (another group's, or
// this base's before a quest state let its group go) arrives as a promise already kept, whose hand-over runs after
// the caller's own code, so without it a shot would see nothing pending and draw without the model.
export const pendingModels = () => inFlight + queue.length + ready.jobs.length + asked;
function pump() {
  while (inFlight < 4 && queue.length) {
    queue.sort((a, b) => a.pri - b.pri);
    const job = queue.shift(); inFlight++;
    job.run().finally(() => { inFlight--; pump(); });
  }
}
const meshCache = new Map(); // model -> Promise<[{geometry, material}]>
const readyParts = new Map(); // model -> its loaded parts, once any level of it has loaded (the wall snap reads triangles)
export const partsOf = (model) => readyParts.get(String(model || '').toLowerCase()) || null;
// `alt`: a base key whose alternate textures make its own variant of the model (the converter swaps them).
export function loadModel(model, pri = 0, level = 0, kind = 'other', tint = null, alt = null) {
  const key = `${model}|${level}|${tint || ''}|${alt || ''}`;
  if (!meshCache.has(key)) {
    meshCache.set(key, new Promise((resolve) => {
      queue.push({ pri, run: async () => {
        try {
          const buf = await getMesh(model, { level, alt });
          const gltf = await loaderFor(kind).parseAsync(buf, '');
          gltf.scene.updateMatrixWorld(true);
          const parts = [];
          gltf.scene.traverse((o) => {
            if (!o.isMesh) return;
            // the converter's stand-in for a model it could not read: marked, so callers can leave it out
            if (o.name === 'placeholder' || o.material?.name === 'placeholder') parts.placeholder = true;
            // geometry the game never draws: editor markers (and all under them) show only in the Creation Kit
            for (let q = o; q; q = q.parent) if (/^editormarker/i.test(q.name || '')) return;
            const g = o.geometry.clone(); g.applyMatrix4(o.matrixWorld);
            for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k);
            // a grass mesh's vertex alpha is its sway weight for the game's grass shader (0 at the blade tips), not
            // its opacity: kept, it would cut every blade down to its foot
            if (kind === 'groundcover' && g.attributes.color?.itemSize === 4) {
              const c4 = g.attributes.color, c3 = new Float32Array(c4.count * 3);
              for (let i = 0; i < c4.count; i++) { c3[3 * i] = c4.getX(i); c3[3 * i + 1] = c4.getY(i); c3[3 * i + 2] = c4.getZ(i); }
              g.setAttribute('color', new THREE.BufferAttribute(c3, 3));
            }
            packGeometry(THREE, g);
            parts.push({ geometry: g, material: plainMaterial(o.material, kind, tint) });
          });
          if (!level || !readyParts.has(String(model).toLowerCase())) readyParts.set(String(model).toLowerCase(), parts);
          if (parts.length && !parts.placeholder) DRAWN.add(String(model).toLowerCase());   // drawn by the game whatever its base is called
          resolve(parts);
        } catch (e) { console.info(`studio: ${e.message}`); const none = []; none.failed = e.message; resolve(none); }
      } });
      pump();
    }));
  }
  return meshCache.get(key);
}
// Plants, trees and rocks are many and seen from afar: they use the light version of their model.
const LIGHT = new Set(['tree', 'plant', 'groundcover', 'rock']);

const boxGeo = new THREE.BoxGeometry(1, 1, 1).translate(0.5, 0.5, 0.5);
const coneGeo = new THREE.ConeGeometry(0.5, 1, 6, 1).rotateX(Math.PI / 2).translate(0.5, 0.5, 0.5);
const standInMat = new THREE.MeshLambertMaterial({ color: '#ff00ff', transparent: true, opacity: 0.5, side: THREE.DoubleSide, name: 'placeholder' });
const boxMats = new Map();
function boxMaterial(kind, ghost) {
  const k = `${kind}|${ghost}`;
  if (!boxMats.has(k)) {
    boxMats.set(k, ghost
      ? new THREE.MeshBasicMaterial({ color: '#d9534f', transparent: true, opacity: 0.28, depthWrite: false })
      // not yet loaded: a faint ghost of the bounds, never an opaque block
      : new THREE.MeshBasicMaterial({ color: KIND_COLOUR[kind] || '#999', transparent: true, opacity: 0.07, depthWrite: false }));
  }
  return boxMats.get(k);
}
const BIG = 420; // bounds (game units, 70 to the metre) past which a thing is never distance-culled: 6 m
// a landmark (a Hist, living, sick or dead: its models are King of the Murkmire's histtree*) loads and draws whole at any
// distance, so a place's Hist and its quest state show from far; other big things keep their near range (Helstrom)
const LANDMARK = /hist trees\/histtree/i;
const THIN = new Set(['tree', 'plant', 'groundcover', 'rock', 'clutter']);
const tmpM = new THREE.Matrix4(), tmpV = new THREE.Vector3(), boundsM = new THREE.Matrix4();
// A ref's matrix is kept with the pose it was worked out from: the world's 37,000 plants are not recomputed when
// a list is set again after an edit, and a ref moved in place (a drag) gets a new matrix because its pose differs.
const MATS = new WeakMap();
function matrixOf(ref, origin) {
  const p = ref.pos, r = ref.rot, sc = ref.scale ?? 1; let m = MATS.get(ref);
  if (m && m.o === origin && m.x === p[0] && m.y === p[1] && m.z === p[2] && m.sc === sc && m.rx === (r?.[0] || 0) && m.ry === (r?.[1] || 0) && m.rz === (r?.[2] || 0)) return m;
  m = new THREE.Matrix4().fromArray(refMatrix(p, r || [0, 0, 0], sc, origin));
  m.o = origin; m.x = p[0]; m.y = p[1]; m.z = p[2]; m.sc = sc; m.rx = r?.[0] || 0; m.ry = r?.[1] || 0; m.rz = r?.[2] || 0;
  MATS.set(ref, m); return m;
}
// Only the instances in use are sent to the GPU.
function sendInstances(mesh, n) {
  const a = mesh.instanceMatrix; a.clearUpdateRanges?.(); a.addUpdateRange?.(0, n * 16); a.needsUpdate = true;
}

// Models that have arrived wait here and are switched on a few at a time, their textures sent to the GPU first,
// so a burst of arrivals never stalls a frame (view.js calls drainReady before each draw).
const ready = { jobs: [], push(fn, parts, layer) { if (!layer?.disposed) this.jobs.push({ fn, parts, layer }); } };
const sent = new WeakMap(); // renderer -> WeakSet of textures and materials already on its GPU
// Shader programs are linked off the main thread (compileAsync, parallel compile) before a model is switched
// on: a link done inside a draw stalls the page for a second or more on a slow GPU.
const PAR = new WeakMap();
const parallel = (r) => { if (!PAR.has(r)) PAR.set(r, !!r.extensions.has('KHR_parallel_shader_compile')); return PAR.get(r); };
export function drainReady(renderer, layers = [], scene = null, camera = null, budgetMs = 8) {
  const t0 = performance.now(), mine = sent.get(renderer) || new WeakSet(); sent.set(renderer, mine);
  let left = 0, newLook = false;
  for (let i = 0; i < ready.jobs.length; i++) {
    const j = ready.jobs[i];
    if (layers && !layers.includes(j.layer)) continue;
    left++;
    const fresh = j.parts.filter((p) => !mine.has(p.material));
    if (fresh.length && scene && camera) {
      // without parallel compile (software GL) the link happens at the first draw: one new look per frame
      if (!parallel(renderer)) {
        if (newLook) continue;
        newLook = true; for (const p of fresh) mine.add(p.material);
      } else {
      if (!j.compiling) {
        const probe = new THREE.Group();
        for (const p of fresh) { const m = new THREE.InstancedMesh(p.geometry, p.material, 1); m.frustumCulled = false; probe.add(m); }
        j.compiling = renderer.compileAsync(probe, camera, scene).catch(() => {}).then(() => { for (const p of fresh) mine.add(p.material); j.compiling = null; });
      }
      continue;
      }
    }
    if (performance.now() - t0 > budgetMs) continue;
    for (const p of j.parts) { const m = p.material.map; if (m && !mine.has(m)) { renderer.initTexture(m); mine.add(m); } }
    j.fn(); ready.jobs.splice(i--, 1); left--;
  }
  return left;
}

// Every arrived model switched on at once, textures sent first (the agent view: no frame to keep smooth).
export function drainAll(renderer) {
  const mine = sent.get(renderer) || new WeakSet(); sent.set(renderer, mine);
  for (const j of ready.jobs.splice(0)) {
    for (const p of j.parts) { const m = p.material.map; if (m && !mine.has(m)) { renderer.initTexture(m); mine.add(m); } mine.add(p.material); }
    j.fn();
  }
}

// A light with no model of its own (the game's light records are invisible): drawn as a small bulb of its own colour
// when lights are shown (the Select tool, or the Lights toggle), with a faint ring at its radius when it is selected
// or near the camera; picked like anything else while shown. A sound marker (a SOUN: a fire's embers, boats lapping)
// is drawn the same way in its own colour, its ring at the distance it is heard to (the ref's radius, else its
// output model's silent distance).
export const isSound = (base, kind) => (kind === 'sound' || base?.type === 'SOUN' || base?.type === 'SoundMarker') && !base?.model;
export const isBulb = (base, kind) => (kind === 'light' && !base?.model) || isSound(base, kind);
const SOUND_COLOUR = [120, 230, 170];
export const BULB = 10;           // the bulb's radius, game units
export const RING_NEAR = 1500;    // a light this near the camera shows its radius ring
export const lightRadius = (ref, base) => (ref.radius > 0 ? ref.radius : 0) || base?.light?.radius || base?.sound?.max || 0;
export const lightColour = (base) => {
  const c = isSound(base) ? SOUND_COLOUR : colourOf(base?.light?.colour) || [255, 220, 150];
  return new THREE.Color(c[0] / 255, c[1] / 255, c[2] / 255);
};
// a bulb keeps a few pixels across however far the camera stands (BULB units near, a hundredth of the distance far)
const bulbScale = (d) => Math.max(1, (d * 0.01) / BULB);
const bulbGeo = new THREE.SphereGeometry(BULB, 10, 8);
const ringGeo = new THREE.RingGeometry(0.985, 1, 64);
// two crossed sheets, each a flame's shape from a soft-edged gradient, drawn additively (never hides what is behind)
const flameGeo = (() => {
  const g = new THREE.BufferGeometry();
  const P = [-0.5, 0, 0, 0.5, 0, 0, 0.5, 0, 1, -0.5, 0, 1, 0, -0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1];
  const UV = [0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0];
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2));
  g.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]); return g;
})();
let flameMatC = null;
function flameMat() {
  if (flameMatC) return flameMatC;
  const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d');
  g.save(); g.translate(32, 112); g.scale(1, 3.2);
  const r = g.createRadialGradient(0, 0, 0, 0, 0, 30);
  r.addColorStop(0, 'rgba(255,245,200,1)'); r.addColorStop(0.3, 'rgba(255,190,80,0.95)'); r.addColorStop(0.65, 'rgba(230,100,20,0.55)'); r.addColorStop(1, 'rgba(160,40,0,0)');
  g.fillStyle = r; g.beginPath(); g.arc(0, 0, 30, 0, Math.PI * 2); g.fill(); g.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  flameMatC = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, name: 'flame' });
  return flameMatC;
}
// A ref's primitive (a kept collision box: an invisible wall; a trigger or sound volume) has no model either: drawn
// with the helpers as a faint box of its real size with its edges outlined a pixel or two wide (or a faint wire
// sphere), every one of the layer in one instanced mesh, filled only when the layer changes; picked by its box.
const PRIM_COLOUR = new THREE.Color('#7fd8ff');
const primBoxGeo = new THREE.BoxGeometry(2, 2, 2);
const primSphereGeo = new THREE.SphereGeometry(1, 16, 10);
const primBoxMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uFill: { value: 0.06 }, uLine: { value: 0.75 } },
  vertexShader: `varying vec3 vP; varying vec3 vC;
    void main() {
      vP = position;
      #ifdef USE_INSTANCING_COLOR
        vC = instanceColor;
      #else
        vC = vec3(1.0);
      #endif
      gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0);
    }`,
  // pixels to each face's plane: on a face the nearest is the face itself, so the edge is the middle of the three
  fragmentShader: `uniform float uFill; uniform float uLine; varying vec3 vP; varying vec3 vC;
    void main() {
      vec3 d = (1.0 - abs(vP)) / max(fwidth(vP), vec3(1e-6));
      float mid = max(min(d.x, d.y), min(max(d.x, d.y), d.z));
      gl_FragColor = vec4(vC, mix(uFill, uLine, 1.0 - smoothstep(0.75, 1.75, mid)));
    }`,
});
const OUTLINE_VS = `uniform float width;
  void main() {
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vec3 n = normalize(normalMatrix * normal);
    mv.xyz += n * (-mv.z) * width;
    gl_Position = projectionMatrix * mv;
  }`;
const OUTLINE_FS = `uniform vec3 colour; void main() { gl_FragColor = vec4(colour, 0.7); }`;
let outlineMat = null; const outlineMats = {}; const edgesOf = new WeakMap();   // the selection's line drawing: one material, each model's edges once
const primSphereMat = new THREE.MeshBasicMaterial({ color: '#ffffff', wireframe: true, transparent: true, opacity: 0.3, depthWrite: false });
// One base's instances.
class Group {
  constructor(layer, base, kind, ghost, prim = false) {
    this.layer = layer; this.base = base; this.kind = kind; this.ghost = ghost; this.refs = [];
    this.full = null; this.cap = 0; this.box = null; this.wantModel = false; this.matrices = [];
    // effects: the game's effect meshes, wherever a mod keeps them (Bethesda names them fx*: Dragonborn's Apocrypha
    // mist lives in dlc02\dungeons, not effects\)
    this.fx = isEffect(base);
    this.flame = this.fx && !ghost && isLitFire(base);
    // a light with no model is a bulb (shown with the lights); any other thing with no model (a marker, a trigger
    // volume) has nothing to show: it is neither drawn nor picked, but a sound marker is a bulb and an idle marker (an IDLM: where a person
    // stands to warm hands, browse or look far) is drawn as a small marker box so it can be seen, picked and moved
    this.bulb = isBulb(base, kind) && !ghost;
    // refs with a primitive are a group of their own (setRefs), drawn as their boxes with the helpers
    this.prim = prim && !ghost;
    this.idle = base?.type === 'IDLM' && !base?.model && !ghost;
    this.unseen = !base?.model && !ghost && !this.bulb && !this.prim && !this.idle;
    // a placed water: a liquid's surface over the ground under it (water.js), with the look of its water type
    this.surface = isPlacedWater(base) && !ghost && !this.prim ? new WaterSurface(base.water) : null;
    if (this.bulb) this.colour = lightColour(base);
    // effects and markers carry the record's "everything" bounds; draw them as a small box (a bulb: its sphere)
    let b = this.bulb ? [[-BULB, -BULB, -BULB], [BULB, BULB, BULB]] : base?.bounds || [[-32, -32, 0], [32, 32, 64]];
    if (b[1].some((v, i) => v - b[0][i] > 20000)) b = [[-32, -32, 0], [32, 32, 64]];
    this.bmin = b[0]; this.bsize = [0, 1, 2].map((i) => Math.max(1, b[1][i] - b[0][i]));
    this.radius = Math.hypot(...this.bsize) / 2;
    this.middle = this.bmin.map((v, i) => v + this.bsize[i] / 2);   // of the model, however far its own origin is from it
    boundsM.makeScale(...this.bsize); boundsM.setPosition(...this.bmin); this.boxLocal = boundsM.clone();
    if (this.flame) {   // a flame half the fire's width (a hand to an arm's length across), a little taller than wide
      const w = Math.min(64, Math.max(16, Math.min(this.bsize[0], this.bsize[1]) * 0.5));
      this.flameLocal = new THREE.Matrix4().makeScale(w, w, w * 1.6).setPosition(this.bmin[0] + this.bsize[0] / 2, this.bmin[1] + this.bsize[1] / 2, 0);
    }
  }
  ensure(n) {
    if (n <= this.cap) return;
    this.cap = Math.max(8, Math.ceil(n * 1.5));
    const mk = (geo, mat) => { const m = new THREE.InstancedMesh(geo, mat, this.cap); m.count = 0; m.frustumCulled = false; m.userData.group = this; this.layer.root.add(m); return m; };
    if (this.box) { this.layer.root.remove(this.box); this.box.dispose(); }
    this.box = this.flame ? mk(flameGeo, flameMat()) : mk(this.kind === 'tree' ? coneGeo : boxGeo, boxMaterial(this.kind, this.ghost));
    if (this.fullParts) this.makeFull();
  }
  makeFull() {
    if (this.full) for (const m of this.full) { this.layer.root.remove(m); m.dispose(); }
    // every part of one model shares one buffer of instance matrices
    let shared = null;
    this.full = this.fullParts.map((p) => {
      const m = new THREE.InstancedMesh(p.geometry, this.ghost ? boxMaterial(this.kind, true) : this.surface ? this.surface.material(p.material) : p.material, shared ? 1 : this.cap);
      if (shared) m.instanceMatrix = shared; else shared = m.instanceMatrix;
      if (this.surface) m.renderOrder = 3;
      m.count = 0; m.frustumCulled = false; m.userData.group = this; this.layer.root.add(m); return m;
    });
  }
  setRefs(refs) {
    this.refs = refs; this.ensure(refs.length);
    this.matrices = refs.map((r) => matrixOf(r, this.layer.origin));
    let s = 1; for (const r of refs) if ((r.scale ?? 1) > s) s = r.scale;
    this.big = this.radius * 2 * s > BIG;
    if (this.surface) this.setSurface();
  }
  // the ground under the placed waters, as depth, for the surface's shading
  setSurface() {
    const ax = Math.max(Math.abs(this.bmin[0]), Math.abs(this.bmin[0] + this.bsize[0])), ay = Math.max(Math.abs(this.bmin[1]), Math.abs(this.bmin[1] + this.bsize[1]));
    const r0 = Math.hypot(ax, ay) || 64;
    this.surface.setGrid(this.refs.map((r) => ({ pos: r.pos, r: r0 * (r.scale ?? 1) })), this.layer.origin, this.layer.groundAt);
  }
  // Fill instance buffers from what the camera can see.
  cull(cam, frustum, sphere) {
    // effects (mist, waterfall sheets, glows) are shader tricks of the game's: drawn here they are pale rings
    // and sheets over the land, so they stay unseen (still listed and pickable)
    if (this.flame) return this.cullFlames(cam, frustum, sphere);
    if (this.fx || this.unseen) { this.box.visible = false; this.box.count = 0; return 0; }
    if (this.prim) { this.box.visible = false; this.box.count = 0; return this.layer.showLights ? this.refs.length : 0; }
    if (this.bulb) { this.box.visible = false; this.box.count = 0; return this.layer.showLights ? this.layer.addBulbs(this, cam, frustum, sphere) : 0; }
    // everything placed (layer.always) is drawn whole at any distance: zoomed right out, every building, plant, tree
    // and rock shows, the ground cover placed one by one too; the grown grass (grass.js) thins itself by distance
    const always = !!this.layer.always;
    const [near, far] = RANGE[this.kind] || RANGE.default;
    // anything big (a building, dock, bridge, ship, big rock or tree: bounds over a few metres) is never thinned or
    // cut by distance, at any detail level; only small clutter and plants thin out (the frustum still applies)
    const big = this.big;
    const mark = this.mark ??= LANDMARK.test(this.base?.model || '');
    // detail only changes how near the full model starts and how many small plants are skipped; plants and trees
    // are drawn out past the whole place (the far range) at every level, and trees are never skipped
    const thin = THIN.has(this.kind) && !big, scale = big ? 1 : this.layer.rangeScale * (thin ? detail.veg : 1);
    const farD = far * (big ? 1 : this.layer.rangeScale);
    // plants, trees and rocks use their light model all the way out once it has arrived: no stand-ins
    const nearD = LIGHT.has(this.kind) && this.full ? farD : near * scale * (thin ? detail.lod : 1);
    const skips = thin && detail.density > 1 && this.kind !== 'tree' && this.kind !== 'rock';
    let nf = 0, nb = 0, nearest = Infinity;
    this.drawnIdx = this.drawnIdx || [];   // instance k of the full model is refs[drawnIdx[k]] (the agent view's id buffer)
    for (let i = 0; i < this.refs.length; i++) {
      const m = this.matrices[i];
      tmpV.setFromMatrixPosition(m);
      const d = tmpV.distanceTo(cam.position);
      if (!big && !always && d > farD + this.radius) continue;
      const st = this.layer.stage;   // an agent's --stage: nothing past the stage's radius drawn
      if (st && (Math.hypot(tmpV.x - st.x, tmpV.y - st.y) > st.r || (st.world && (this.kind === 'plant' || this.kind === 'groundcover')))) continue;
      sphere.center.set(...this.middle).applyMatrix4(m); sphere.radius = this.radius * (this.refs[i].scale ?? 1) * 1.8 + 50;
      if (!frustum.intersectsSphere(sphere)) continue;
      if (skips && d > near * scale * 0.5 && i % detail.density) continue;
      nearest = Math.min(nearest, d);
      if ((always || mark || d < nearD) && this.full) { this.drawnIdx[nf] = i; this.full[0].setMatrixAt(nf++, m); }
      // no stand-in boxes: a model not yet here, or too far for its kind, shows nothing (cleared plants keep their ghost)
      else if (this.ghost || this.idle) { tmpM.multiplyMatrices(m, this.boxLocal); this.box.setMatrixAt(nb++, tmpM); }
    }
    // an empty instanced mesh still costs a draw setup: hide it
    this.box.count = nb; this.box.visible = nb > 0; if (nb) sendInstances(this.box, nb);
    if (this.full) { for (const fm of this.full) { fm.count = nf; fm.visible = nf > 0; } if (nf) sendInstances(this.full[0], nf); }
    if (!this.fullParts && !this.wantModel && nearest < (always || mark ? Infinity : Math.max(near * scale * 1.3, LIGHT.has(this.kind) ? farD : 0)) && this.base?.model) {
      this.wantModel = true; asked++;
      // a grass ring pinned to an agent's shot (grass.js) draws the full blades: the light version keeps a few of them
      loadModel(this.base.model, nearest, LIGHT.has(this.kind) && !this.layer.pin ? 1 : 0, this.kind, this.base.water?.shallow || null,
        this.base.alt_tex?.length ? this.base.key : null).then((parts) => {
        asked = Math.max(0, asked - 1);   // handed over in this same turn: queued below, or marked empty
        // a model that would not load is drawn as its bounds, flagged as a stand-in (the agent view hatches and lists
        // it), never left out unseen; a model that loads and holds nothing drawable (a furniture marker) is empty
        if (parts && !parts.length && !parts.failed) { this.empty = true; return; }
        if (!parts || !parts.length || parts.placeholder) parts = this.standIn(parts?.failed || 'the converter could not read it');
        ready.push(() => { this.fullParts = parts; this.makeFull(); this.layer.dirty(); this.layer.onModel?.(this); }, parts, this.layer);
        this.layer.onDirty();   // a view at rest draws again, so a model that arrives is switched on without waiting for a touch
      });
    }
    return nf + nb;
  }
  cullFlames(cam, frustum, sphere) {
    let n = 0;
    for (let i = 0; i < this.refs.length; i++) {
      const m = this.matrices[i]; tmpV.setFromMatrixPosition(m);
      if (tmpV.distanceTo(cam.position) > 8000) continue;
      sphere.center.copy(tmpV); sphere.radius = 200; if (!frustum.intersectsSphere(sphere)) continue;
      tmpM.multiplyMatrices(m, this.flameLocal); this.box.setMatrixAt(n++, tmpM);
    }
    this.box.count = n; this.box.visible = n > 0; if (n) sendInstances(this.box, n);
    return n;
  }
  standIn(why) {
    const parts = [{ geometry: boxGeo.clone().applyMatrix4(this.boxLocal), material: standInMat }];
    parts.placeholder = true; parts.why = why; return parts;
  }
  dispose() {
    for (const m of [this.box, ...(this.full || [])]) if (m) { this.layer.root.remove(m); m.dispose(); }
  }
}

// Leaving a place: every model, material and texture loaded so far is let go of, on the GPU and in memory, and the
// models still queued are dropped, so the next place starts from what the device had before the last one (a tablet
// that has drawn Helstrom has little left). Called after the old place's layers are disposed.
export function releaseModels() {
  queue.length = 0; ready.jobs.length = 0; asked = 0;
  for (const p of meshCache.values()) p.then((parts) => { for (const x of parts || []) x.geometry.dispose(); });
  meshCache.clear();
  for (const m of matCache.values()) m.dispose();
  matCache.clear();
  for (const p of texCache.values()) p.then((t) => { if (t) { t.dispose(); t.image?.close?.(); } });
  texCache.clear();
}

export class ObjectLayer {
  // Leaving the place: its instanced meshes let go of; models that arrive later for it are not switched on.
  dispose() {
    this.disposed = true;
    for (const g of this.groups.values()) g.dispose();
    for (const m of [this.primBoxes, this.primSpheres, this.bulbs, this.rings]) if (m) { this.root.remove(m); m.dispose(); }
    this.groups.clear(); this.root.removeFromParent();
  }
  constructor(origin, bases) {
    this.origin = origin; this.bases = bases; this.root = new THREE.Group(); this.groups = new Map();
    this.rangeScale = 1; this.refs = []; this.byId = new Map(); this._dirty = true; this.onDirty = () => {};
    // lights without a model: every bulb of the layer in one instanced mesh, every near or selected ring in another
    this.showLights = false; this.ringIds = new Set(); this.bulbs = null; this.rings = null; this.nBulb = 0; this.nRing = 0;
    // primitives: one instanced mesh of boxes, one of spheres, filled when the layer changes (fillPrims)
    this.primBoxes = null; this.primSpheres = null; this.nPrim = 0;
  }
  primMeshes(n) {
    if (this.primBoxes && this.primBoxes.instanceMatrix.count >= n) return;
    const cap = Math.max(16, Math.ceil(n * 1.5));
    for (const m of [this.primBoxes, this.primSpheres]) if (m) { this.root.remove(m); m.dispose(); }
    this.primBoxes = new THREE.InstancedMesh(primBoxGeo, primBoxMat, cap);
    this.primSpheres = new THREE.InstancedMesh(primSphereGeo, primSphereMat, cap);
    for (const m of [this.primBoxes, this.primSpheres]) {
      m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3);
      m.count = 0; m.visible = false; m.frustumCulled = false; m.renderOrder = 2; m.userData.prims = true; this.root.add(m);
    }
  }
  // Every primitive of the layer, at its ref's pose and its own size, when the helpers are shown.
  fillPrims() {
    const groups = [...this.groups.values()].filter((g) => g.prim);
    let nb = 0, ns = 0;
    if (this.showLights && groups.length) {
      this.primMeshes(groups.reduce((n, g) => n + g.refs.length, 0));
      for (const g of groups) {
        for (let i = 0; i < g.refs.length; i++) {
          const r = g.refs[i], h = halfExtents(r), round = isRound(r);
          tmpM.makeScale(...h).premultiply(g.matrices[i]);
          const mesh = round ? this.primSpheres : this.primBoxes, k = round ? ns++ : nb++;
          mesh.setMatrixAt(k, tmpM); mesh.setColorAt(k, PRIM_COLOUR);
        }
      }
    }
    for (const [m, k] of [[this.primBoxes, nb], [this.primSpheres, ns]]) {
      if (!m) continue;
      m.count = k; m.visible = k > 0;
      if (k) { sendInstances(m, k); m.instanceColor.needsUpdate = true; }
    }
    this.nPrim = nb + ns;
  }
  setShowLights(on) { if (this.showLights !== !!on) { this.showLights = !!on; this.dirty(); } }
  setRingIds(ids) { this.ringIds = new Set(ids); this.dirty(); }
  lightMeshes(n) {
    if (this.bulbs && this.bulbs.instanceMatrix.count >= n) return;
    const cap = Math.max(32, Math.ceil(n * 1.5));
    for (const m of [this.bulbs, this.rings]) if (m) { this.root.remove(m); m.dispose(); }
    this.bulbs = new THREE.InstancedMesh(bulbGeo, new THREE.MeshBasicMaterial({ color: '#ffffff' }), cap);
    this.rings = new THREE.InstancedMesh(ringGeo, new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.35,
      side: THREE.DoubleSide, depthWrite: false }), cap);
    for (const m of [this.bulbs, this.rings]) { m.count = 0; m.frustumCulled = false; m.userData.lights = true; this.root.add(m); }
    this.bulbs.renderOrder = 2; this.rings.renderOrder = 3;
  }
  // The bulbs of one light group the camera can see, and the rings of those near it or selected.
  addBulbs(g, cam, frustum, sphere) {
    this.lightMeshes(this.nBulb + g.refs.length);
    const [, far] = RANGE.light, focus = cam.userData.focus || cam.position; let n = 0;
    for (let i = 0; i < g.refs.length; i++) {
      const m = g.matrices[i]; tmpV.setFromMatrixPosition(m);
      const d = tmpV.distanceTo(cam.position);
      const ring = this.ringIds.has(g.refs[i].id) || tmpV.distanceTo(focus) < RING_NEAR;
      if (d > far * this.rangeScale && !ring) continue;
      sphere.center.copy(tmpV); sphere.radius = BULB * 2;
      if (!frustum.intersectsSphere(sphere) && !ring) continue;
      const s = bulbScale(d);
      tmpM.makeScale(s, s, s).setPosition(tmpV.x, tmpV.y, tmpV.z);
      this.bulbs.setMatrixAt(this.nBulb, tmpM); this.bulbs.setColorAt(this.nBulb++, g.colour); n++;
      const r = lightRadius(g.refs[i], g.base);
      if (ring && r > 0) {
        tmpM.makeScale(r, r, 1).setPosition(tmpV.x, tmpV.y, tmpV.z);
        this.rings.setMatrixAt(this.nRing, tmpM); this.rings.setColorAt(this.nRing++, g.colour);
      }
    }
    return n;
  }
  dirty() { this._dirty = true; this.onDirty(); }
  // refs: [{ref, ghost?}] for the current space.
  setRefs(list) {
    const buckets = new Map();
    this.refs = list; this.byId = new Map(list.map((e) => [e.ref.id, e]));
    for (const e of list) {
      const base = this.bases.get(e.ref.base), kind = e.ref.kind || base?.kind || 'other';
      const prim = hasPrim(e.ref) && !e.ghost, k = `${e.ref.base}|${e.ghost ? 1 : 0}${prim ? '|p' : ''}`;
      if (!buckets.has(k)) buckets.set(k, { base, kind, ghost: !!e.ghost, prim, refs: [] });
      buckets.get(k).refs.push(e.ref);
    }
    // a group left with no refs (a quest state hiding its pieces, a delete undone later) keeps its loaded model, so
    // the pieces draw again at once when they come back; only a layer that is let go disposes its groups
    for (const [k, g] of this.groups) if (!buckets.has(k)) g.setRefs([]);
    for (const [k, b] of buckets) {
      let g = this.groups.get(k);
      if (!g) { g = new Group(this, b.base, b.kind, b.ghost, b.prim); this.groups.set(k, g); }
      g.setRefs(b.refs);
    }
    this.dirty();
  }
  cull(camera) {
    const frustum = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    const sphere = new THREE.Sphere(); let n = 0;
    if (this._dirty) this.fillPrims();
    this.nBulb = 0; this.nRing = 0;
    for (const g of this.groups.values()) n += g.cull(camera, frustum, sphere);
    for (const [m, k] of [[this.bulbs, this.nBulb], [this.rings, this.nRing]]) {
      if (!m) continue;
      m.count = k; m.visible = k > 0;
      if (k) { sendInstances(m, k); if (m.instanceColor) m.instanceColor.needsUpdate = true; }
    }
    this._dirty = false; this.drawn = n; return n;
  }
  // Everything the ray meets, nearest first: a piece whose model has arrived by its real triangles (the first one the
  // ray meets), one still drawn as its box by the box, a bulb by its sphere and a primitive by its box. A ray that
  // only passes through a piece's bounds, beside or under its mesh, does not pick it.
  pick(ray, { kinds, includeGhosts = false } = {}) {
    const hits = [], inv = new THREE.Matrix4(), lr = new THREE.Ray(), box = new THREE.Box3(), p = new THREE.Vector3();
    const rc = pickRay || (pickRay = new THREE.Raycaster()), tmp = pickMesh || (pickMesh = new THREE.Mesh());
    rc.ray.copy(ray); rc.near = 0; rc.far = Infinity;
    for (const g of this.groups.values()) {
      if (g.unseen || g.fx || ((g.bulb || g.prim) && !this.showLights)) continue;
      if (g.ghost && !includeGhosts) continue;
      if (kinds && !kinds.has(g.kind)) continue;
      box.min.set(...g.bmin); box.max.set(g.bmin[0] + g.bsize[0], g.bmin[1] + g.bsize[1], g.bmin[2] + g.bsize[2]);
      for (let i = 0; i < g.refs.length; i++) {
        const m = g.matrices[i];
        tmpV.setFromMatrixPosition(m);
        if (g.bulb) {  // a bulb is picked by the sphere drawn: its size for the distance, a little generous
          const d = tmpV.distanceTo(ray.origin), r = BULB * bulbScale(d) * 1.5;
          if (ray.distanceSqToPoint(tmpV) <= r * r) hits.push({ ref: g.refs[i], kind: g.kind, ghost: g.ghost, dist: d, point: tmpV.clone() });
          continue;
        }
        if (g.prim) {  // a primitive is picked by its own box
          const h = halfExtents(g.refs[i]); box.min.set(-h[0], -h[1], -h[2]); box.max.set(h[0], h[1], h[2]);
        } else if (ray.distanceSqToPoint(tmpV) > (g.radius * (g.refs[i].scale ?? 1) * 2 + 40) ** 2) continue;
        inv.copy(m).invert(); lr.copy(ray).applyMatrix4(inv);
        if (!lr.intersectBox(box, p)) continue;
        if (!g.prim && g.fullParts) {   // the model is here: its own triangles decide
          tmp.matrixWorld.copy(m); let best = null;
          for (const part of g.fullParts) {
            tmp.geometry = part.geometry; tmp.material = pickSide;
            const h = rc.intersectObject(tmp, false)[0];
            if (h && (!best || h.distance < best.distance)) best = h;
          }
          if (best) hits.push({ ref: g.refs[i], kind: g.kind, ghost: g.ghost, dist: best.distance, point: best.point.clone() });
          continue;
        }
        p.applyMatrix4(m);
        hits.push({ ref: g.refs[i], kind: g.kind, ghost: g.ghost, dist: p.distanceTo(ray.origin), point: p.clone() });
      }
    }
    // nearest first; two things met at the same spot (a cup on a table) go by kind, the smaller thing first
    hits.sort((a, b) => (Math.abs(a.dist - b.dist) > 4 ? a.dist - b.dist : pickRank(a.kind) - pickRank(b.kind) || a.dist - b.dist));
    return hits;
  }
  // World-space box corners of a ref, for selection outlines and lasso tests.
  // A faint outline round the selected things' outer edge only, nothing drawn over their surfaces: each piece's mesh
  // again, its back faces pushed out along their normals by a few pixels' width (the same on screen near or far), so
  // only the rim that stands past the thing's own front shows. A unit of many pieces shows each piece's rim. A ref
  // whose model has not arrived yet, or that has none, is drawn by nothing here.
  // `colour` draws it in another colour, thicker and through what stands in front (one piece pointed at in a list).
  outlineOf(refs, colour = null) {
    const out = new THREE.Group(); out.renderOrder = 9;
    const mat = colour ? (outlineMats[colour] ||= new THREE.ShaderMaterial({
      side: THREE.BackSide, transparent: true, depthWrite: false, depthTest: false,
      uniforms: { colour: { value: new THREE.Color(colour) }, width: { value: 0.008 } },
      vertexShader: OUTLINE_VS, fragmentShader: OUTLINE_FS,
    })) : outlineMat || (outlineMat = new THREE.ShaderMaterial({
      side: THREE.BackSide, transparent: true, depthWrite: false,
      uniforms: { colour: { value: new THREE.Color('#1fb5a8') }, width: { value: 0.0035 } },
      vertexShader: OUTLINE_VS, fragmentShader: OUTLINE_FS,
    }));
    const want = new Map(refs.map((r) => [r.id, r]));
    for (const g of this.groups.values()) {
      if (!g.fullParts || g.ghost || g.prim || g.bulb) continue;
      for (const r0 of g.refs) {
        const r = want.get(r0.id); if (!r) continue;
        const m = new THREE.Matrix4().fromArray(refMatrix(r.pos, r.rot || [0, 0, 0], r.scale ?? 1, this.origin));
        for (const part of g.fullParts) {
          let e = edgesOf.get(part.geometry);
          if (!e) { e = part.geometry.attributes.normal ? part.geometry : part.geometry.clone(); if (!e.attributes.normal) e.computeVertexNormals(); edgesOf.set(part.geometry, e); }
          const l = new THREE.Mesh(e, mat); l.matrixAutoUpdate = false; l.matrix.copy(m); l.renderOrder = 9; out.add(l);
        }
      }
    }
    return out;
  }
  worldBox(ref) {
    const base = this.bases.get(ref.base), h = hasPrim(ref) ? halfExtents(ref) : null;
    const b = h ? [h.map((v) => -v), h] : base?.bounds || [[-32, -32, 0], [32, 32, 64]];
    const m = new THREE.Matrix4().fromArray(refMatrix(ref.pos, ref.rot || [0, 0, 0], ref.scale ?? 1, this.origin));
    const pts = [];
    for (const x of [b[0][0], b[1][0]]) for (const y of [b[0][1], b[1][1]]) for (const z of [b[0][2], b[1][2]]) pts.push(new THREE.Vector3(x, y, z).applyMatrix4(m));
    return pts;
  }
}
