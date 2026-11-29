// One 3D view: a renderer, an orbit camera driven by touch, pen and mouse, the land, the things on it, and
// the pointer routed to the active tool. Z is up throughout, as in the game.
import * as THREE from 'three';
import { drainReady } from './objects.js';

THREE.Object3D.DEFAULT_UP.set(0, 0, 1);
const TAP_MS = 350, TAP_PX = 10;
const WHEEL_QUIET = 350;  // a tap this soon after a scroll or pinch of the trackpad is part of that gesture, never a selection
const BURST_MS = 200;     // wheel events closer than this are one gesture (one pan depth, one kind of device)
const MIN_DIST = 20;   // the nearest the camera comes to what it turns and zooms about (game units)
const SKY_DIST = 1500; // looking at open sky, a turn goes about the middle of the screen this far off (about 21 m)

// One renderer and one canvas for every view: a tablet keeps each texture and mesh once, and one set of shaders.
// The canvas lies behind the views and each view draws into its own rectangle of it. The drawing buffer is kept
// between frames, so a view that has not changed is not drawn again.
const shared = { renderer: null, canvas: null, views: [] };
function sharedRenderer(host) {
  if (shared.renderer) return shared.renderer;
  let r;
  try { r = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: true }); }
  catch (e) { throw Object.assign(new Error(`no 3D graphics: ${e.message}`), { noWebGL: true }); }
  r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5)); r.outputColorSpace = THREE.SRGBColorSpace;
  r.setScissorTest(true); r.autoClear = true;
  const c = r.domElement; c.className = 'stage-canvas'; c.setAttribute('aria-hidden', 'true'); host.prepend(c);
  const fit = () => {
    const b = host.getBoundingClientRect(); if (!b.width || !b.height) return;
    r.setSize(b.width, b.height, false); for (const v of shared.views) v.resize();
  };
  new ResizeObserver(fit).observe(host); shared.fit = fit;
  // a tablet may take the graphics context away (memory pressure, a long sleep): draw everything again when it returns
  // the browser may take the graphics context away (the graphics card's memory runs short, a long sleep): nothing is
  // drawn until it gives it back (preventDefault asks for that), then every view draws again; the session and its
  // unsaved work stay as they are throughout
  c.addEventListener('webglcontextlost', (e) => { e.preventDefault(); shared.lost = true; shared.onEvent?.('context-lost', {}); });
  c.addEventListener('webglcontextrestored', () => { shared.lost = false; shared.onEvent?.('context-restored', {}); for (const v of shared.views) { for (const o of v.objects || []) o.dirty?.(); v.redraw(); } });
  shared.renderer = r; shared.canvas = c; fit();
  return r;
}

// What the views drew, for the client log: a blank view after a load says here whether the context was lost, the
// canvas has no size, the view drew nothing, or something lies over it.
export function onRendererEvent(fn) { shared.onEvent = fn; }
export function drawState() {
  const r = shared.renderer, c = shared.canvas, gl = r?.getContext();
  return { lost: !!shared.lost || !!gl?.isContextLost?.(), glError: gl ? gl.getError() : null,
    canvas: c ? [c.width, c.height, c.clientWidth, c.clientHeight] : null,
    calls: r?.info.render.calls ?? null, triangles: r?.info.render.triangles ?? null, textures: r?.info.memory.textures ?? null,
    views: shared.views.map((v) => { const b = v.el.getBoundingClientRect(), top = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
      return { name: v.name, hidden: !!v.hidden?.(), drew: !!v.drew?.calls, last: v.drew || null, rect: [Math.round(b.width), Math.round(b.height)], objects: (v.objects || []).length,
        over: top ? `${top.tagName.toLowerCase()}${top.id ? '#' + top.id : ''}${typeof top.className === 'string' && top.className ? '.' + top.className.split(' ')[0] : ''}` : null }; }) };
}

// A wheel event that can only be a mouse's wheel: counted in lines or pages. A trackpad always counts in pixels (as
// Chromium's mouse wheel does too: there Ctrl and the wheel zoom, and the wheel alone slides like the trackpad).
export function wheelIsMouse(e) { return e.deltaMode !== 0; }

export class View {
  constructor(el, { name, app }) {
    this.el = el; this.name = name; this.app = app;
    this.canvas = el.querySelector('.canvas-holder'); this.canvas.setAttribute('aria-label', name);
    this.renderer = sharedRenderer(el.parentElement); shared.views.push(this);
    this.scene = new THREE.Scene();
    this.scene.add(new THREE.HemisphereLight('#e8f0ff', '#4a4636', 1.6));
    const sun = new THREE.DirectionalLight('#fff4e0', 1.4); sun.position.set(0.4, -0.6, 1); this.scene.add(sun);
    this.camera = new THREE.PerspectiveCamera(50, 1, 20, 120000);
    this.rig = { target: new THREE.Vector3(), dist: 6000, yaw: -Math.PI / 2, pitch: 0.75 };
    this.world = new THREE.Group(); this.scene.add(this.world);
    this.overlay = new THREE.Group(); this.scene.add(this.overlay);
    this.pointers = new Map(); this.needs = true; this.lastCull = 0;
    this.listen(); this.makeCompass(); this.resize();
    new ResizeObserver(() => this.resize()).observe(el);
    this.setTheme(false);
  }
  setTheme(dark) {
    this.dark = dark;
    this.scene.background = new THREE.Color(dark ? '#1d2528' : '#cfdbe0');
    this.scene.fog = new THREE.Fog(this.scene.background, 30000, 90000);
    if (this.camera) this.updateCamera();
    this.lighting?.applyBackground(); this.redraw();   // by night the game's sky and fog (lighting.js)
  }
  // What this view shows: origin (subtracted from all game positions), terrain, objects.
  setContent({ origin, terrain = null, objects = [], interior = false }) {
    this.world.clear(); this.origin = origin; this.terrain = terrain; this.objects = objects; this.interior = interior;
    if (terrain) this.world.add(terrain.group);
    for (const o of objects) { this.world.add(o.root); o.onDirty = () => this.redraw(); }
    this.redraw();
  }
  frame(box) { // box: [x0,y0,x1,y1,z] in game units
    this.rig.target.set((box[0] + box[2]) / 2 - this.origin[0], (box[1] + box[3]) / 2 - this.origin[1], (box[4] ?? 0) - this.origin[2]);
    this.rig.dist = Math.max(800, Math.max(box[2] - box[0], box[3] - box[1]) * 1.5); this.changed();
  }
  resize() {
    const r = this.el.getBoundingClientRect(); if (!r.width || !r.height) return;
    this.w = r.width; this.h = r.height; this.camera.aspect = r.width / r.height; this.camera.updateProjectionMatrix(); this.redraw();
    this.app?.viewResized?.(this);   // what stands over the view (the handles) is placed again for its new size
  }
  // Hidden under the other view shown full screen.
  hidden() { const full = this.el.parentElement?.querySelector('.view.full'); return !this.el.offsetWidth || (full && full !== this.el); }
  // Draw this view into its own rectangle of the shared canvas.
  draw() {
    const r = this.el.getBoundingClientRect(), b = shared.canvas.getBoundingClientRect();
    const x = r.left - b.left, y = b.bottom - r.bottom;
    this.lighting?.beforeDraw();
    this.renderer.setViewport(x, y, r.width, r.height); this.renderer.setScissor(x, y, r.width, r.height);
    this.renderer.render(this.scene, this.camera);
    this.drew = { calls: this.renderer.info.render.calls, triangles: this.renderer.info.render.triangles, at: Math.round(performance.now()) };
  }
  redraw() { this.needs = true; }
  changed(fromLink) {
    this.updateCamera(); this.redraw();
    if (!fromLink) this.app.cameraMoved?.(this);
  }
  updateCamera() {
    const r = this.rig, cp = Math.cos(r.pitch);
    this.camera.position.set(r.target.x + r.dist * cp * Math.cos(r.yaw), r.target.y + r.dist * cp * Math.sin(r.yaw), r.target.z + r.dist * Math.sin(r.pitch));
    this.camera.near = Math.max(5, r.dist / 400); this.camera.far = Math.max(120000, r.dist * 2 + 60000); this.camera.updateProjectionMatrix();
    if (this.scene.fog) { this.scene.fog.near = Math.max(20000, r.dist * 2.5); this.scene.fog.far = this.scene.fog.near * 4; }
    this.lighting?.cameraMoved();
    this.camera.lookAt(r.target); this.camera.updateMatrixWorld();
    this.camera.userData.focus = r.target;  // where the view looks: what is near it shows its detail (a light's ring)
    if (this.rose) { const h = this.heading(); this.rose.style.transform = `rotate(${-h}deg)`; this.compass.dataset.heading = Math.round(h) % 360; }
  }
  // Which way the camera looks, in degrees clockwise from north (game +Y north, +X east): 0 north, 90 east.
  heading() { const fx = -Math.cos(this.rig.yaw), fy = -Math.sin(this.rig.yaw); return ((Math.atan2(fx, fy) * 180 / Math.PI) + 360) % 360; }
  // A compass at the view's lower left: its needle points to north on screen; a tap turns the view to face north.
  makeCompass() {
    const b = document.createElement('button'); b.className = 'compass'; b.type = 'button';
    b.setAttribute('aria-label', `Turn the view of ${this.name} to face north`); b.title = 'Turn to face north';
    b.innerHTML = '<svg viewBox="-24 -24 48 48" aria-hidden="true"><g class="rose"><circle r="21" class="dial"/>'
      + '<path d="M0 -11 L4.5 1 L-4.5 1 Z" class="north"/><path d="M0 12 L4.5 1 L-4.5 1 Z" class="south"/>'
      + '<text y="-16" x="0" class="n" text-anchor="middle" dominant-baseline="central">N</text></g></svg>';
    b.addEventListener('pointerdown', (e) => e.stopPropagation());
    b.addEventListener('click', () => { this.rig.yaw = -Math.PI / 2; this.changed(); });
    this.el.appendChild(b); this.compass = b; this.rose = b.querySelector('.rose');
  }
  render(now) {
    if (!this.needs || shared.lost || this.hidden()) return false;
    // models that have arrived are switched on whichever view draws: the views share one renderer, so the view
    // not in use does not wait its turn for its models
    const waiting = drainReady(this.renderer, null, this.scene, this.camera);
    if (now - this.lastCull > 120 || this.objects?.some((o) => o._dirty)) {
      for (const o of this.objects || []) o.cull(this.camera); this.lastCull = now;
    }
    this.draw();
    this.needs = waiting > 0 || !!this.objects?.some((o) => o._dirty);
    return true;
  }
  // ---- pointer: fingers navigate when a pen is about; the pen (or a finger with no pen) works the tool ----
  listen() {
    const c = this.el.querySelector('.canvas-holder');
    c.addEventListener('pointerdown', (e) => this.down(e));
    c.addEventListener('pointermove', (e) => this.move(e));
    c.addEventListener('pointerup', (e) => this.up(e));
    c.addEventListener('pointercancel', (e) => this.up(e, true));
    // two fingers on a trackpad slide the view, a pinch (or Ctrl and the wheel) zooms, Shift and the wheel tilts;
    // the page never takes the scroll (no back-swipe on a sideways slide)
    c.addEventListener('wheel', (e) => { e.preventDefault(); this.wheel(e); }, { passive: false });
    c.addEventListener('contextmenu', (e) => e.preventDefault());
  }
  // One wheel event. A trackpad's two-finger slide drags the scene in the screen plane as a page scrolls under the
  // same gesture (sideways as surely as up and down); a pinch comes as the wheel with Ctrl and zooms; a wheel counted
  // in lines (a mouse's, in some browsers) zooms. The depth a slide moves at is settled at its first event.
  wheel(e) {
    const now = e.timeStamp || performance.now(), fresh = now - (this.lastWheel || 0) > BURST_MS; this.lastWheel = now;
    const unit = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? (this.h || 800) : 1, dx = e.deltaX * unit, dy = e.deltaY * unit;
    if (e.ctrlKey) { this.zoom(Math.exp(dy * 0.01)); return; }
    if (e.shiftKey) { this.tilt(this.rig.pitch + (dy || dx) * 0.003); return; }
    if (wheelIsMouse(e)) { this.zoom(Math.exp(dy * 0.0012)); return; }
    if (fresh || this.wheelDepth == null) this.wheelDepth = this.depthAt(e.clientX, e.clientY);
    this.pan(-dx, -dy, false, this.wheelDepth);
  }
  // How far in front of the camera (along its line of sight) the first surface under a point of the page lies, else
  // the distance to the point turned about: a slide moves what is under the fingers with them.
  depthAt(px, py) {
    const r = this.canvas.getBoundingClientRect(), rc = new THREE.Raycaster();
    rc.setFromCamera(new THREE.Vector2(((px - r.left) / r.width) * 2 - 1, -((py - r.top) / r.height) * 2 + 1), this.camera);
    const d = this.surfaceAt(rc.ray); if (d == null) return this.rig.dist;
    const fwd = new THREE.Vector3(); this.camera.getWorldDirection(fwd);
    return Math.max(MIN_DIST, d * rc.ray.direction.dot(fwd));
  }
  info(e) {
    const r = this.canvas.getBoundingClientRect();
    const ndc = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    const rc = new THREE.Raycaster(); rc.setFromCamera(ndc, this.camera);
    return { view: this, x: e.clientX - r.left, y: e.clientY - r.top, ndc, ray: rc.ray, pressure: e.pointerType === 'pen' ? (e.pressure || 0.5) : 0.5,
      pointerType: e.pointerType, ground: () => this.groundAt(rc.ray), shift: e.shiftKey };
  }
  role(e) {
    if (e.pointerType === 'pen') this.app.penSeen = true;
    // a mouse or trackpad: the main button works the tool, the other button tilts and turns, the wheel button (or
    // either with Shift) slides the view
    if (e.pointerType === 'mouse') return e.button === 0 && !e.shiftKey ? 'tool' : (e.button === 1 || e.shiftKey ? 'pan' : 'orbit');
    if (e.pointerType === 'touch' && this.app.penSeen) return 'nav';
    if (e.pointerType === 'touch') return 'touch';
    return 'tool';
  }
  // How many fingers are on this view (those on a selection's handles among them).
  touches() { return [...this.pointers.values()].filter((q) => q.role === 'touch' || q.role === 'nav').length; }
  down(e, { handle = false } = {}) {
    if (!handle) this.canvas.setPointerCapture?.(e.pointerId);
    this.el.parentElement?.querySelectorAll('.view').forEach((v) => v.classList.toggle('focus', v === this.el));
    this.app.focusView?.(this);
    const role = this.role(e);
    const now = e.timeStamp || performance.now();   // when it happened, however long the page took to hear of it
    const p = { id: e.pointerId, role, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: now, moved: false, toolActive: false, handle };
    this.pointers.set(e.pointerId, p);
    // two pointers at once make a gesture of the view: neither is ever a tap
    if (this.pointers.size >= 2) for (const q of this.pointers.values()) q.multi = true;
    const navs = [...this.pointers.values()].filter((q) => q.role !== 'tool');
    if (navs.length >= 2) { // a second finger: cancel any tool gesture it began
      for (const q of navs) if (q.toolActive) { this.app.tool?.cancel?.(this.info(e)); q.toolActive = false; }
      if (navs.some((q) => q.handle) && this.app.tools?.drag) this.app.tools.gizmoCancel();   // a handle's drag gives way
      // the two-finger gesture begins where the fingers touched down, before either has moved
      this.pinch = this.twoBegin(navs[0], navs[1]);
    }
    if (handle) return;
    const tool = this.app.toolFor(this);
    if (role === 'tool' || (role === 'touch' && navs.length < 2 && tool?.wantsDrag?.(this.info(e)))) {
      if (tool?.down?.(this.info(e)) !== false && tool?.wantsDrag?.(this.info(e))) p.toolActive = true;
    }
  }
  move(e) {
    const p = this.pointers.get(e.pointerId);
    if (!p) { if (e.pointerType !== 'touch') this.app.toolFor(this)?.hover?.(this.info(e)); return; }
    const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY;
    if (Math.hypot(e.clientX - p.x0, e.clientY - p.y0) > TAP_PX) p.moved = true;
    if (p.toolActive) { this.app.toolFor(this)?.move?.(this.info(e)); return; }
    const navs = [...this.pointers.values()].filter((q) => q.role !== 'tool' && !q.toolActive);
    if (navs.length >= 2) {
      const [a, b] = navs, cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2, d = Math.hypot(a.x - b.x, a.y - b.y);
      const ang = Math.atan2(b.y - a.y, b.x - a.x);
      // the same every time, selected or not, worked out from where the two fingers began (so no lost or reordered
      // move can drift it): their middle drags the scene in the screen plane, their spread dollies towards the point
      // under them as they began (the ground there), their twist turns the view
      if (!this.pinch) this.pinch = this.twoBegin(a, b);
      const P = this.pinch, r = this.rig;
      r.target.copy(P.rig.t); r.dist = P.rig.dist; r.yaw = P.rig.yaw; r.pitch = P.rig.pitch; this.updateCamera();
      this.pan(cx - P.cx, cy - P.cy, true);
      this.zoomAt(P.d / Math.max(1, d), P.at, true);
      r.yaw -= ang - P.ang; this.changed();
      return;
    }
    if (p.role === 'pan') this.pan(dx, dy);
    else if (p.role !== 'tool' && p.moved && !p.afterTwo) { if (!p.orbiting) { p.orbiting = true; this.orbitBegin(); } this.orbit(dx, dy); }
  }
  up(e, cancelled) {
    const p = this.pointers.get(e.pointerId); if (!p) return;
    this.pointers.delete(e.pointerId); this.pinch = null;
    // a finger left on the glass after a two-finger gesture starts afresh: it never turns the view by the jump
    for (const q of this.pointers.values()) { q.x0 = q.x; q.y0 = q.y; q.moved = false; q.afterTwo = true; }
    if (p.handle) return;
    const tool = this.app.toolFor(this);
    // a deliberate tap: one pointer, down and up on the same spot soon after, with no second pointer, scroll or pinch
    // before or during it (a press during or just after a scroll or pinch of the trackpad belongs to that gesture,
    // judged by when each happened, whichever the page heard of first); a gesture that moved the view never selects
    const quiet = !p.multi && !p.afterTwo && p.t0 - (this.lastWheel ?? -1e9) > WHEEL_QUIET;
    const isTap = !cancelled && quiet && !p.moved && (e.timeStamp || performance.now()) - p.t0 < TAP_MS * 2 && this.pointers.size === 0;
    // a stroke the tool began ends in the tool however long the pen rested (a slow or wobbly tap is still a tap there);
    // only one cancelled or begun in a scroll or pinch is dropped
    if (p.toolActive) { cancelled || !quiet ? tool?.cancel?.(this.info(e)) : tool?.up?.(this.info(e)); return; }
    // with a pen about, a finger tap only selects (a resting palm never edits)
    if (isTap && (p.role === 'tool' || p.role === 'touch' || (p.role === 'nav' && tool?.fingerTap))) tool?.tap?.(this.info(e));
  }
  // how steeply the view looks down (Shift and the wheel): 0.08 (along the ground) to 1.52 (from straight above); the
  // thumb sticks (sticks.js) look up past level
  tilt(p) { this.rig.pitch = Math.max(0.08, Math.min(1.52, p)); this.changed(); }
  // Turning the view turns it about whatever is in the middle of the screen as the turn begins: the first surface
  // the middle ray meets (a piece's real triangles, else the ground). The camera does not move at the start: the
  // rig's target slides along the line of sight onto that surface, so near a wall it turns about the wall, from far
  // off about the ground or roof there. Looking at open sky, it turns about the middle of the screen SKY_DIST away.
  orbitBegin() {
    const rc = new THREE.Raycaster(); rc.setFromCamera(new THREE.Vector2(0, 0), this.camera);
    const d = this.surfaceAt(rc.ray) ?? SKY_DIST;
    const s = Math.max(MIN_DIST, d), r = this.rig;
    r.target.copy(rc.ray.origin).addScaledVector(rc.ray.direction, s); r.dist = s; this.updateCamera();
  }
  orbit(dx, dy) {
    const r = this.rig;
    r.yaw -= dx * 0.006; r.pitch = Math.max(Math.min(0.08, r.pitch), Math.min(1.52, r.pitch + dy * 0.005));
    this.changed();
  }
  // How far along the ray the first surface lies, in view units, or null: the nearest triangle of any piece shown
  // (each model's own mesh, after a box test per placed copy), or the land (an interior's floor).
  surfaceAt(ray) {
    let best = null;
    const rc = this._src || (this._src = new THREE.Raycaster()); rc.ray.copy(ray); rc.near = 0; rc.far = Infinity;
    const tmp = this._srcMesh || (this._srcMesh = new THREE.Mesh()), inv = new THREE.Matrix4(), lr = new THREE.Ray(), box = new THREE.Box3(), p = new THREE.Vector3();
    for (const layer of this.objects || []) {
      if (layer.isGrass || !layer.groups || !layer.root?.visible) continue;
      for (const grp of layer.groups.values()) {
        if (!grp.fullParts || grp.ghost || grp.fx || grp.bulb || grp.prim || grp.unseen) continue;
        box.min.set(...grp.bmin); box.max.set(grp.bmin[0] + grp.bsize[0], grp.bmin[1] + grp.bsize[1], grp.bmin[2] + grp.bsize[2]);
        for (let i = 0; i < grp.refs.length; i++) {
          const m = grp.matrices[i]; p.setFromMatrixPosition(m);
          const rr = grp.radius * (grp.refs[i].scale ?? 1) + 1;
          if (ray.distanceSqToPoint(p) > rr * rr) continue;
          inv.copy(m).invert(); lr.copy(ray).applyMatrix4(inv); if (!lr.intersectsBox(box)) continue;
          tmp.matrixWorld.copy(m);
          for (const part of grp.fullParts) {
            tmp.geometry = part.geometry; tmp.material = part.material;
            const h = rc.intersectObject(tmp, false)[0];
            if (h && (best == null || h.distance < best)) best = h.distance;
          }
        }
      }
    }
    const g = this.groundAt(ray);
    if (g && this.origin) {
      const d = Math.hypot(g[0] - this.origin[0] - ray.origin.x, g[1] - this.origin[1] - ray.origin.y, g[2] - this.origin[2] - ray.origin.z);
      if (best == null || d < best) best = d;
    }
    return best;
  }
  // The point turned and zoomed about, in view coordinates, or null.
  pivot() { const g = this.app.pivotFor?.(this); return g && this.origin ? [g[0] - this.origin[0], g[1] - this.origin[1], g[2] - this.origin[2]] : null; }
  // The scene follows the fingers in the screen plane: dragging right slides it right, dragging down slides it down
  // (the view moves up), never towards or away from the camera.
  // depth: how far ahead what is dragged lies (else the point turned about), so it stays under the fingers.
  pan(dx, dy, quiet, depth = null) {
    const k = (2 * (depth ?? this.rig.dist) * Math.tan((this.camera.fov * Math.PI) / 360)) / (this.h || 800);
    const right = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 0), up = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 1);
    this.rig.target.addScaledVector(right, -dx * k).addScaledVector(up, dy * k);
    if (!quiet) this.changed(); else this.updateCamera();
  }
  // Where a two-finger gesture begins: the fingers' middle, spread and twist, the ground under their middle and the camera.
  twoBegin(a, b) {
    const r = this.rig, cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2;
    return { cx, cy, d: Math.hypot(a.x - b.x, a.y - b.y), ang: Math.atan2(b.y - a.y, b.x - a.x), at: this.pointAt(cx, cy),
      rig: { t: r.target.clone(), dist: r.dist, yaw: r.yaw, pitch: r.pitch } };
  }
  // The ground under a point of the view (page pixels), in game units, or null.
  pointAt(px, py) {
    const r = this.canvas.getBoundingClientRect(), rc = new THREE.Raycaster();
    rc.setFromCamera(new THREE.Vector2(((px - r.left) / r.width) * 2 - 1, -((py - r.top) / r.height) * 2 + 1), this.camera);
    return this.groundAt(rc.ray);
  }
  // Dolly towards (f < 1) or away from a point in game units (else the point looked at), which stays put on the screen.
  zoomAt(f, at, quiet) {
    const d0 = this.rig.dist; this.rig.dist = Math.max(MIN_DIST, Math.min(80000, d0 * f));
    const k = this.rig.dist / d0, t = this.rig.target;
    if (at && this.origin && k !== 1) { const P = [at[0] - this.origin[0], at[1] - this.origin[1], at[2] - this.origin[2]]; t.set(P[0] + (t.x - P[0]) * k, P[1] + (t.y - P[1]) * k, P[2] + (t.z - P[2]) * k); }
    quiet ? this.updateCamera() : this.changed();
  }
  // Zooming goes towards what is selected (it stays where it is on the screen), else towards where the view looks.
  zoom(f, quiet) {
    const d0 = this.rig.dist; this.rig.dist = Math.max(MIN_DIST, Math.min(80000, d0 * f));
    const P = this.pivot(), k = this.rig.dist / d0, t = this.rig.target;
    if (P && k !== 1) t.set(P[0] + (t.x - P[0]) * k, P[1] + (t.y - P[1]) * k, P[2] + (t.z - P[2]) * k);
    quiet ? this.updateCamera() : this.changed();
  }
  // ---- the ground under a ray: the land (or an interior's floor) ----
  groundAt(ray) {
    const t = this.terrainData;
    if (t) {
      let prev = 0, step = 64; const o = ray.origin, d = ray.direction, P = new THREE.Vector3();
      const above = (s) => { P.copy(d).multiplyScalar(s).add(o); const h = t.heightAt(P.x + this.origin[0], P.y + this.origin[1]); return h == null ? null : P.z + this.origin[2] - h; };
      let a0 = above(0);
      for (let s = step; s < 150000; s += step, step *= 1.04) {
        const a = above(s);
        if (a != null && a0 != null && a <= 0) { let lo = prev, hi = s; for (let i = 0; i < 20; i++) { const m = (lo + hi) / 2; (above(m) > 0 ? lo = m : hi = m); } P.copy(d).multiplyScalar(hi).add(o); return [P.x + this.origin[0], P.y + this.origin[1], P.z + this.origin[2]]; }
        prev = s; a0 = a;
      }
      return null;
    }
    const z = (this.floorZ ?? this.origin[2]) - this.origin[2];
    if (Math.abs(ray.direction.z) < 1e-6) return null;
    const s = (z - ray.origin.z) / ray.direction.z; if (s < 0) return null;
    const P = ray.origin.clone().addScaledVector(ray.direction, s);
    return [P.x + this.origin[0], P.y + this.origin[1], P.z + this.origin[2]];
  }
  toScreen(gp) { // game point -> css px in this view
    const v = new THREE.Vector3(gp[0] - this.origin[0], gp[1] - this.origin[1], gp[2] - this.origin[2]).project(this.camera);
    return { x: (v.x + 1) / 2 * this.w, y: (1 - v.y) / 2 * this.h, behind: v.z > 1 };
  }
}
