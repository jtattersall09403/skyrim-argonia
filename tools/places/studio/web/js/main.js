// Place Studio: the owner's editor for one of our places beside the source place it was seeded from.
import * as THREE from 'three';
import { api, API_BASE } from './api.js';
import { off } from './offline.js';
import { nextSaveState } from './save_state.js';
import { frameGate, REBUILDING } from './frame_gate.js';
import { OfflineUI } from './offline_ui.js';
import { loadBundle, seatZ, applyNeighbourLand } from './bundle.js';
import { EditLog, modelFromFiles, describe, vegKey, expand, clearRows } from './edits.js';
import { unitsOf } from './units.js';
import { isHelper } from './markers.js';
import { View, drawState, onRendererEvent } from './view.js';
import { TerrainMesh, LandTex } from './terrain_mesh.js';
import { ObjectLayer, releaseModels } from './objects.js';
import { isLitFire, withFires } from './lights.js';
import { GrassLayer, DENSITY } from './grass.js';
import { pathLtexes, roadSetName } from './path_paint.js';
import { bounds as paintBounds } from './paint_rule.js';
import { setupAtlas } from './atlas.js';
import { fitPoint, unfitPoint } from './xform.js';
import { roomWaterPlane } from './water_look.js';
import { worldWaterPatch } from './water.js';
import { Tools } from './tools.js';
import { People } from './people.js';
import { stateView, defaultState, stateLabel } from './states.js';
import { gameLine } from './ingame.js';
import { Needs } from './needs.js';
import { Quests } from './quests.js';
import { Panels, plainKind } from './panels.js';
import { segDist, clock } from './geom.js';
import { Governor } from './governor.js';
import { NoteBar } from './notes_bar.js';
import { ViewLighting, lightOf, nightOutside, noonOutside, lightInside, isNight } from './lighting.js';
import { getJSON } from './api.js';
import { Sticks } from './sticks.js';
import { WalkLayer } from './walk_layer.js';
import { WalkTools } from './walk_tools.js';
import { PaintTool } from './paint_tool.js';

const VEG = new Set(['tree', 'plant', 'groundcover']);
// The page tells the server what it is doing and what went wrong (out/places/studio-client.log), so a fault on the
// tablet can be read from the build machine.
const T0 = performance.now();
export function report(stage, extra = {}) {
  try {
    const body = JSON.stringify({ stage, t: Math.round(performance.now() - T0), ...extra });
    if (!navigator.sendBeacon?.(`${API_BASE}/clientlog`, body)) fetch(`${API_BASE}/clientlog`, { method: 'POST', body, credentials: 'same-origin', keepalive: true }).catch(() => {});
  } catch { /* never in the way */ }
}
addEventListener('error', (e) => report('error', { message: String(e.message || e.error || e).slice(0, 500), at: `${(e.filename || '').split('/').pop()}:${e.lineno || 0}` }));
addEventListener('unhandledrejection', (e) => report('rejection', { message: String(e.reason?.stack || e.reason).slice(0, 700) }));
// the graphics context taken away and given back: logged, said over the views in plain words, and the detail lowered
// so the graphics card's memory holds next time; the session and its unsaved work are never touched
onRendererEvent((stage, extra) => { report(stage, extra); window.studio?.contextEvent(stage); });
const $ = (s) => document.querySelector(s);
// The agent view (/?place=<id>&agent=1): the same scene, no interface, no dialog, no loop, nothing saved; drawn only
// when tools/places/look.py asks (agent.js).
export const AGENT = new URLSearchParams(location.search).get('agent') === '1';
// One room alone (/?place=<id>&agent=1&room=<space id>): the look inside a room loads that room, never the town, its
// land or its source (2026-12-15: Helstrom's town took about 5 GB to show one room).
export const ROOM = AGENT ? new URLSearchParams(location.search).get('room') : null;
// The agent view opens one place: only that one is asked for, so no other place's bundle is built for a look.
const AGENT_PLACE = AGENT ? new URLSearchParams(location.search).get('place') : null;
if (AGENT) document.documentElement.classList.add('agent');
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* private window */ } } };

class Studio {
  constructor() {
    this._seat = new WeakMap(); this._vk = new WeakMap(); this.penSeen = false; this.selection = new Set(); this.srcSel = []; this.showCleared = false; this.time = 9;
    this.ours = { view: new View($('#view-ours'), { name: 'Our place', app: this }), space: 'exterior', side: 'ours' };
    this.src = { view: new View($('#view-src'), { name: 'Source place', app: this }), space: 'exterior', side: 'src' };
    this.ours.view.side = this.ours; this.src.view.side = this.src;
    for (const s of [this.ours, this.src]) s.view.lighting = new ViewLighting(s.view, () => this.lightSource(s));
    this.tools = new Tools(this); this.people = new People(this); this.needs = new Needs(this); this.quests = new Quests(this); this.panels = new Panels(this); this.noteBar = new NoteBar(this);
    this.offline = new OfflineUI(this);
    this.walkLayer = new WalkLayer(this); this.walkTools = new WalkTools(this); this.paintTool = new PaintTool(this);
    if (!AGENT) this.sticks = new Sticks(this, $('#views'));
    // offline, the search, the item search and the seat are answered here from what is held (offline.js)
    off.providers = { bases: () => [...(this.srcBases?.values() || []), ...(this.bases?.values() || [])], items: () => this.stockItems || new Map(),
      terrain: () => (this.terrain ? { terrain: this.terrain, water: this.ground?.spaces.exterior?.info?.water?.default_height ?? null } : null) };
    this.linked = false; this.dirtySave = false; this.revs = {}; this.loop(!AGENT);
    this.wireChrome();
  }
  // ---------- loading ----------
  async start() {
    window.__studioBooted = true;
    report('boot', { gl: glInfo(), w: innerWidth, h: innerHeight, dpr: devicePixelRatio, mem: navigator.deviceMemory });
    // online or offline, decided before anything is read; a device holding a place takes a new version of the app
    // when the machine answers (the held places' files and the work not sent yet are kept)
    const b = await off.boot().catch(() => ({ held: [], online: true }));
    if (b.online && b.held.length && off.status?.versions?.web && b.held[0].web !== off.status.versions.web && !sessionStorage.getItem('studio.shell')) {
      try { sessionStorage.setItem('studio.shell', '1'); if (await off.updateShell(off.status.versions.web)) { location.reload(); return; } } catch { /* the held app stays */ }
    }
    this.offline.render();
    // every place's work held in this browser goes to the build machine first, by itself, so the place opens on it
    if (b.online && !AGENT) await this.offline.autoSend().catch(() => {});
    this.places = await api.places(AGENT_PLACE);
    if (!this.places?.length) { this.loading('No place has a draft yet. Run the draft step for a place first.'); return; }
    const sel = $('#place-pick'); sel.innerHTML = '';
    // a variant draft is listed under its place, labelled as a draft of it
    for (const p of this.places) sel.add(new Option((p.variant_of ? '\u2003\u21b3 ' : '') + (p.title || p.place_id) + (p.variant_of ? ' (not in the game)' : '') + (p.served_behind ? ' (not the latest version yet)' : ''), p.place_id));
    // the place asked for in the address, else the one this browser last had open, else the lightest
    const has = (id) => id && this.places.some((p) => p.place_id === id);
    const asked = new URLSearchParams(location.search).get('place'), last = AGENT ? null : store.get('studio.place');
    const lightest = [...this.places].sort((a, b) => (a.bytes ?? Infinity) - (b.bytes ?? Infinity))[0].place_id;
    const want = has(asked) ? asked : has(last) ? last : lightest;
    sel.value = want; sel.onchange = () => this.openPlaceSafe(sel.value);
    if (!AGENT) this.heartbeat(), this.statusCheck();
    // the guide shows while the place loads, and can be put away at once
    if (!AGENT && !store.get('studio.intro.v1')) this.panels.intro();
    await this.openPlaceSafe(want);
  }
  // Opening a place never hangs: a failed or malformed fetch shows a plain message and a Retry button; a place whose
  // draft changed under the tab (its key moved while loading) is read again once, from the places list.
  async openPlaceSafe(id, again = true) {
    try { await this.openPlace(id, again); }
    catch (e) {
      if (e?.draftMoved && again) {
        try { this.places = await api.places(AGENT_PLACE); } catch { /* the retry below reports it */ }
        return this.openPlaceSafe(id, false);
      }
      console.error(e); report('load-failed', { message: String(e?.stack || e).slice(0, 700) });
      this.loadFailed(e?.message || String(e), () => this.openPlaceSafe(id));
    }
  }
  loadFailed(message, retry) {
    const l = $('#loading'); l.hidden = false;
    $('#loading-text').textContent = `The place could not be loaded (${message}). Nothing has been lost.`;
    l.querySelector('.spinner')?.setAttribute('hidden', '');
    let b = l.querySelector('button.retry');
    if (!b) { b = document.createElement('button'); b.className = 'retry primary'; b.textContent = 'Retry'; l.append(b); }
    b.hidden = false; b.onclick = () => { b.hidden = true; l.querySelector('.spinner')?.removeAttribute('hidden'); retry(); };
  }
  // A calm line under the views while the rest of the place streams in; gone when it is all there.
  progress(what, n, of) {
    const el = $('#progress'); if (!el) return;
    el.hidden = n >= of; el.querySelector('span').textContent = `${what}: ${Math.round((100 * n) / of)}%`;
    el.querySelector('i').style.width = `${(100 * n) / of}%`;
  }
  loading(text) {
    report('loading', { text: text === false ? 'done' : text });
    // a step that takes far longer than it should offers a way out instead of a spinner for ever
    clearTimeout(this.slowT);
    if (text !== false) this.slowT = setTimeout(() => { report('slow', { text }); this.loadFailed(`"${text}" is taking far longer than it should`, () => location.reload()); }, 120000);
    const l = $('#loading'); l.querySelector('button.retry')?.setAttribute('hidden', ''); l.querySelector('.spinner')?.removeAttribute('hidden');
    if (text === false) { l.hidden = true; return; } l.hidden = false; $('#loading-text').textContent = text;
  }
  async openPlace(id, checkKey = true) {
    await this.leavePlace();
    this.place = this.places.find((p) => p.place_id === id); this.placeFit = normaliseFit(this.place.fit);
    $('#use-variant').hidden = !this.place.variant_of;
    this.loading(`Loading ${this.place.title || id}: the ground`);
    this.landTex = this.landTex || await new LandTex().init();
    // who the place's people are and what it holds: a small JSON beside the bundles, needed before a save's ops apply
    const stock = api.stock(id).catch((e) => { report('stock-failed', { message: String(e?.message || e) }); return null; });
    // the things the quests put here and their spots (the place's quests.jsonl): the quest ops apply to those spots
    const quests = this.quests.load(id).catch(() => null);
    const [ground, draft] = await Promise.all([loadBundle(`ground.${id}`, { terrain: !ROOM }), loadBundle(`draft.${id}`, { extras: true, optional: true, terrain: false })]);
    // the world's frame the bundles were built in: work is stamped with it; online, a place whose bundles are not
    // yet in the world's frame now does not open for editing (frame_gate.js)
    const gate = frameGate([ground?.meta, draft?.meta], { offline: off.active });
    off.bundleFrame[id] = gate.frame;
    if (!gate.ok) {
      this.place = null; this.loading(REBUILDING);
      clearTimeout(this.reopenTimer); this.reopenTimer = setTimeout(() => this.openPlaceSafe(id), 60000);   // tried again by itself
      return;
    }
    this.setStock(await stock); const questData = await quests;
    const moved = draft?.meta?.stamp?.key && this.place.stamps?.draft?.key && draft.meta.stamp.key !== this.place.stamps.draft.key;
    if (moved && checkKey) throw Object.assign(new Error('the draft changed while loading'), { draftMoved: true });
    this.ground = ground; this.draft = draft || emptyDraft(id);
    if (!draft) this.toast('This place has no draft yet: you see our ground with nothing placed on it.', 6000);
    // the served tree could not take the latest landed version of this place: said plainly (tools/places/studio/served.py)
    else if (this.place.served_behind) this.toast(this.place.served_behind, 20000);
    this.bases = new Map([...ground.bases, ...this.draft.bases]); this.npcs = new Map([...ground.npcs, ...this.draft.npcs]);
    if (!this.lightPairs) getJSON('/light_pairs', { optional: true }).then((t) => { this.lightPairs = t || {}; }).catch(() => { this.lightPairs = {}; });
    this.terrain = ground.spaces.exterior?.terrain;
    // the neighbouring places' land, as the game will have it (bundle.js applyNeighbourLand); a clash is said
    const nclash = applyNeighbourLand(this.terrain, this.draft.files?.neighbour_land, this.draft.files?.land);
    if (nclash.length) this.toast(`${nclash.length} ground point${nclash.length > 1 ? 's' : ''} where this place's neighbours' land disagree: the game's build refuses these (first at vertex ${nclash[0].vertex.join(', ')}).`, 12000);
    const spaces = {}; for (const [sid, s] of Object.entries(this.draft.spaces)) spaces[sid] = s.refs;
    this.model = modelFromFiles({ spaces, ...this.draft.files, ...this.stockFiles(), quests: questData?.spots || [] });
    this.model.place = { ...(this.model.place || {}), agent_answers: this.place.agent_answers || [] };   // edits.rebaseOp, the Notes panel
    this.spaceInfo = Object.fromEntries(Object.entries(this.draft.spaces).map(([k, v]) => [k, v.info]));
    // what the stories need of the place: fetched beside the rest, never waited for
    if (!AGENT) this.needs.load(id).then(() => { if (this.place?.place_id === id && this.panels.name === 'needs') this.needs.panel(); });
    if (this.terrain) this.terrain.override = this.model.land;
    this.people.invalidateRoutes(); this.people.setNav(null); this.walkLayer.setNav(null); this.walkLayer.state = null; this.walkTools.sel = null;
    // the built place's walking mesh, for people's routes and the Walking mesh view (which says its own age): fetched
    // beside the rest, never waited for
    api.nav(id).then((d) => { if (this.place?.place_id === id && d?.spaces) { this.people.setNav(d.spaces); this.walkLayer.setNav(d); if (d.from_last_build && !this.walkLayer.on) this.toast('The walking mesh and routes are from the last build, older than the place as it stands now.', 6000); } }).catch(() => {});
    if (!AGENT) this.walkLayer.loadState();
    this.log = new EditLog(this.model);
    this.log.on((kind, ops) => this.afterEdit(kind, ops)); this.noteBar.render();
    this.loadStates(); this.showGameLine();
    this.leavePlace();
    this.worldRefs = ROOM ? [] : (ground.spaces.exterior?.refs || []).filter((r) => r.layer !== 'place'); this._wbk = null;
    const origin = ground.meta.anchor ? ground.meta.anchor.map(Math.round) : [0, 0, 0];
    this.ours.origin = origin;
    this.ours.world = new ObjectLayer(origin, this.bases); this.ours.place = new ObjectLayer(origin, this.bases);
    this.ours.place.always = true; this.ours.world.always = true;   // everything placed is drawn whole at any zoom
    this.ours.place.groundAt = this.ours.world.groundAt = (x, y) => this.terrain?.heightAt(x, y) ?? null;   // a placed water's depth
    this.ours.grass = this.makeGrass(this.ours, origin, () => this.terrain, () => [...this.worldRefs, ...(this.model.spaces.exterior?.refs.values() || [])]);
    this.ours.grass.view = this.ours.view;
    this.loading('Drawing the land');
    const focus = focusOf([...(this.model.spaces.exterior?.refs.values() || [])], origin, this.ground.meta.place);
    this.ours.terrainMesh = this.terrain ? await new TerrainMesh(this.terrain, origin, { paths: () => [...this.model.paths.values()], paint: () => this.paintTool.rows(), showChanged: !AGENT /* a still shows the ground's own colour, never the studio's amber over patched land */, landTex: this.landTex })
      .build({ focus, onProgress: (n, of) => this.progress('Drawing the land', n, of) }) : null;
    if (this.ours.terrainMesh) this.ours.terrainMesh.onChange = () => this.ours.view.redraw();
    // sources: the allocated one first, then the similar places
    const srcSel = $('#source-pick'); srcSel.innerHTML = '';
    this.sourceIds = [this.place.source_id, ...(this.place.similar || [])];
    this.sourceIds.forEach((s, i) => srcSel.add(new Option(i === 0 ? `${s} (allocated)` : `${s} (similar)`, s)));
    srcSel.onchange = () => this.openSource(srcSel.value);
    await this.openSource(this.place.source_id);
    this.showSpace(this.ours, ROOM && this.model.spaces[ROOM] ? ROOM : 'exterior', true);
    // link every shader the scene uses now, behind the loading screen, so no link stalls a later touch
    this.loading('Preparing the views');
    for (const v of [this.ours.view, this.src.view]) {
      v.updateCamera(); for (const o of v.objects || []) o.cull(v.camera);
      // hidden meshes (stand-ins, empty instances) are shown for the link: compile skips what is not visible
      const hid = []; v.scene.traverse((o) => { if (!o.visible) { hid.push(o); o.visible = true; } });
      try { await v.renderer.compileAsync(v.scene, v.camera); } catch { v.renderer.compile(v.scene, v.camera); }
      for (const o of hid) o.visible = false;
      v.draw(); await new Promise((r) => requestAnimationFrame(r));
    }
    this.ready = true; this.loading(false); if (!AGENT) store.set('studio.place', id);
    this.watchDrawn(id);
    if (!AGENT) this.choosing = this.panels.startChoice().finally(() => { this.choosing = null; });
    this.tools.use('select');
  }
  // Leaving a place: its layers, land and every model, material and texture it loaded are let go of on the GPU, so
  // the next place has the memory the last one held (renderer.info.memory returns to where it started).
  leavePlace() {
    this.ready = false; clearTimeout(this.drawnT); this.hideBlank();
    for (const s of [this.ours, this.src]) {
      for (const l of [s.world, s.place, s.grass, s.layer]) l?.dispose();
      s.terrainMesh?.dispose();
      s.returnRig = null; s.trail = [];   // a room's way back belongs to the place left: never the next place's camera
      s.view.setContent({ origin: s.origin || [0, 0, 0], objects: [] }); s.view.overlay.clear();
    }
    releaseModels();
    report('released', { memory: { ...this.ours.view.renderer.info.memory } });
  }
  // 3 s after a place is ready, what each view drew goes to the client log; a shown view that drew nothing says so in
  // words over it, with a button to load the place again.
  watchDrawn(id) {
    clearTimeout(this.drawnT);
    this.drawnT = setTimeout(() => {
      if (this.place?.place_id !== id || !this.ready) return;
      let st; try { st = drawState(); } catch (e) { report('error', { message: `drawState: ${e.message}` }); return; }
      for (const v of [this.ours.view, this.src.view]) if (!v.hidden()) { v.redraw(); v.render(performance.now()); }
      const after = drawState(), blank = after.views.filter((v) => !v.hidden && !v.drew);
      report('drawn', { place: id, ...st, after: { lost: after.lost, glError: after.glError, views: after.views } });
      if (blank.length || after.lost) {
        const why = after.lost ? 'the graphics context was lost and has not come back' : `${blank.map((v) => v.name).join(' and ')} drew nothing`;
        report('blank', { place: id, why, state: after }); this.showBlank(id, why);
      }
    }, 3000);
  }
  showBlank(id, why) {
    let el = $('#blank-note');
    if (!el) {
      el = document.createElement('div'); el.id = 'blank-note'; el.className = 'blank-note'; el.setAttribute('role', 'alert');
      el.innerHTML = '<p></p><button type="button" class="primary">Reload this place</button>'; $('#views').append(el);
    }
    el.querySelector('p').textContent = `This view has drawn nothing (${why}). The log on the build machine has the details.`;
    el.querySelector('button').onclick = () => { this.hideBlank(); report('blank-reload', { place: id }); this.openPlaceSafe(id); };
    el.hidden = false;
  }
  hideBlank() { const el = $('#blank-note'); if (el) el.hidden = true; }
  // The browser took the views' graphics context away (the graphics card ran short of memory): the views stop drawing
  // and say so; when it is given back they draw again with less detail, the place and its work as they were. If it
  // does not come back the note offers a reload, after the work not yet saved has been saved.
  contextEvent(stage) {
    let el = $('#lost-note');
    if (stage === 'context-lost') {
      if (!el) {
        el = document.createElement('div'); el.id = 'lost-note'; el.className = 'blank-note'; el.setAttribute('role', 'alert');
        el.innerHTML = '<p></p><button type="button" class="primary" hidden>Reload the studio</button>'; $('#views').append(el);
      }
      el.querySelector('p').textContent = 'The browser has taken the 3D views away for a moment (the graphics card ran short of memory). They come back by themselves in a few seconds; your work is kept.';
      const b = el.querySelector('button'); b.hidden = true;
      b.onclick = async () => { b.disabled = true; try { await this.autosave(); } catch { /* the reload keeps the autosave there is */ } location.reload(); };
      el.hidden = false; clearTimeout(this.lostT);
      this.lostT = setTimeout(() => {
        el.querySelector('p').textContent = 'The 3D views have not come back. Your work is saved: reload the studio to carry on. If the views are still missing after the reload, close the browser fully and open it again.';
        b.hidden = false; b.disabled = false;
      }, 8000);
      if (this.governor?.mode === 'auto') this.governor.set(Math.min(this.governor.level, 2));
    } else if (stage === 'context-restored') {
      clearTimeout(this.lostT); if (el) el.hidden = true;
      for (const v of [this.ours.view, this.src.view]) v.redraw();
    }
  }
  async openSource(sid) {
    this.loading(`Loading the source place ${sid}`);
    const bid = `src.${sid}`;
    this.srcBundle = await loadBundle(bid, { terrain: !ROOM });
    if (ROOM) {   // a room alone: the source's bases for the room's pieces, none of its town drawn
      this.fit = sid === this.place.source_id && this.placeFit ? this.placeFit : this.fitFromAnchors();
      this.srcBases = this.srcBundle.bases; this.sourceId = sid; this.pathStyles = {};
      this.src.origin = this.srcBundle.meta.anchor ? this.srcBundle.meta.anchor.map(Math.round) : [0, 0, 0];
      this.src.layer = new ObjectLayer(this.src.origin, this.srcBases); this.src.space = 'exterior'; this.srcSel = [];
      this.loading(false); return;
    }
    for (const l of [this.src.layer, this.src.grass]) l?.dispose();
    this.src.terrainMesh?.dispose();
    this.fit = sid === this.place.source_id && this.placeFit ? this.placeFit : this.fitFromAnchors();
    this.srcBases = this.srcBundle.bases; this.sourceId = sid;
    const s = this.src, terr = this.srcBundle.spaces.exterior?.terrain;
    s.origin = this.srcBundle.meta.anchor ? this.srcBundle.meta.anchor.map(Math.round) : [0, 0, 0];
    s.terrain = terr; s.layer = new ObjectLayer(s.origin, this.srcBases); s.layer.always = true; s.layer.groundAt = (x, y) => s.terrain?.heightAt?.(x, y) ?? null;
    this.tools?.lightsShown?.();
    s.grass = this.makeGrass(s, s.origin, () => s.terrain, () => this.srcBundle.spaces.exterior?.refs || []); s.grass.view = s.view;
    s.terrainMesh = terr ? await new TerrainMesh(terr, s.origin, { landTex: this.landTex })
      .build({ focus: focusOf(this.srcBundle.spaces.exterior?.refs || [], s.origin) }) : null;
    if (s.terrainMesh) s.terrainMesh.onChange = () => s.view.redraw();
    this.pathStyles = this.derivePathStyles();
    this.ours.terrainMesh?.setPathStyles(this.pathStyles); this.ours.terrainMesh?.update(this.ours.view.rig.target); s.terrainMesh?.update(s.view.rig.target);
    this.srcSel = []; this.showSpace(s, 'exterior', true); this.loading(false);
  }
  // The path looks the source place uses: its land textures named like roads, paths, streets or mud.
  derivePathStyles() {
    const out = {}, re = /(path|road|street|cobble|dirt|mud|track|gravel|plank|trail)/i;
    for (const terr of [this.srcBundle.spaces.exterior?.terrain, this.terrain]) {
      if (!terr) continue;
      const used = new Set(); for (const c of terr.list) for (const q of c.quadrants) { used.add(q.base); for (const l of q.layers) used.add(l.tex); }
      for (const key of used) {
        const lt = terr.ltex[key] || {}, words = `${lt.edid || ''} ${lt.diffuse || key || ''}`;
        if (key && re.test(words) && !out[key]) out[key] = { tex: key, texs: [key, key, key], label: plainTexName(lt.edid || lt.diffuse || key) };
      }
      Object.assign(this.ltexAll || (this.ltexAll = {}), terr.ltex);
    }
    if (!Object.keys(out).length) out.path = { tex: null, colour: '#7a6446', label: 'Dirt path' };
    for (const p of this.model.paths.values()) {
      if (out[p.style]) continue;
      // a style word is painted with the world's land textures the build picks for it: the ground's road set (path_paint.js)
      const word = STYLE_WORD[p.style], texs = pathLtexes(p.style, this.terrain?.ltex, roadSetName(this.terrain));
      out[p.style] = { tex: texs?.[0] ?? null, texs, colour: word?.colour || '#7a6446', label: word?.label || plainTexName(this.terrain?.ltex[p.style]?.edid || p.style) };
    }
    return out;
  }
  // Without a fit in place.json, the source's anchor lands on ours.
  fitFromAnchors() {
    const a = this.srcBundle.meta.anchor || [0, 0, 0], b = this.ground.meta.anchor || [0, 0, 0];
    return { dx: b[0] - a[0], dy: b[1] - a[1], dz: 0, rot: 0, scale: 1 };
  }
  // A flooded room's one level of water, over the whole of the room's box.
  roomWater(v, p) {
    if (!p) return;   // its own material: a room opened by itself has no land, so no land's water
    const mat = this._roomWater ||= Object.assign(new THREE.MeshLambertMaterial({ color: new THREE.Color(0.09, 0.16, 0.16), transparent: true,
      opacity: 0.75, depthWrite: false }), { onBeforeCompile: worldWaterPatch });
    const w = new THREE.Mesh(new THREE.PlaneGeometry(p.w, p.h), mat), o = v.origin;
    w.position.set(p.x - o[0], p.y - o[1], p.z - o[2]); w.renderOrder = 2; w.userData.water = { height: p.z }; v.world.add(w);
  }
  // ---------- spaces: outside or a room ----------
  showSpace(side, sid, first) {
    side.space = sid; const v = side.view;
    if (side === this.ours) { this._units = null; this.selection.clear(); this.tools.selectionChanged(); }
    const interior = sid !== 'exterior';
    v.terrainData = interior ? null : (side === this.ours ? this.terrain : side.terrain);
    const layers = side === this.ours ? [this.ours.world, this.ours.place] : [side.layer];
    if (!interior && side.grass) layers.push(side.grass);
    v.setContent({ origin: side.origin, terrain: interior ? null : side.terrainMesh, objects: layers, interior });
    v.overlay.clear();
    this.refreshSide(side);
    const refs = this.refsOf(side);
    if (interior) {
      const bx = boxOf(refs); v.floorZ = bx[5]; bx[4] = bx[5];
      v.rig.pitch = 1.0; v.frame(bx);
      if (side === this.ours) this.roomWater(v, roomWaterPlane(this.spaceInfo?.[sid]?.water, bx));
    } else if (first || side.returnRig) {
      if (side.returnRig) { Object.assign(v.rig, side.returnRig); v.rig.target = side.returnRig.target.clone(); side.returnRig = null; v.changed(); }
      else {
        const pr = refs.filter((r) => r.layer !== 'world');
        // the whole town in each view, at a pitch that reads as a place; taps fly closer
        if (pr.length) {
          const b = townBox(pr, side === this.ours ? this.ground.meta.radius_m : 0), z = side.terrain?.heightAt?.((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) ?? (side === this.ours ? this.terrain?.heightAt((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) : null) ?? boxOf(pr)[4];
          v.rig.pitch = 0.9; v.frame([...b.slice(0, 4), z]);
        }
        else if (side === this.ours) {
          const pl = this.ground.meta.place, c = pl ? [pl.world_x, pl.world_y] : side.origin;
          v.frame([c[0] - 6000, c[1] - 6000, c[0] + 6000, c[1] + 6000, this.terrain?.heightAt(c[0], c[1]) ?? 0]);
        } else if (v.terrainData) { const b = v.terrainData.bounds(); v.frame([...b, 0]); }
      }
    }
    if (!interior) side.terrainMesh?.update(v.rig.target);
    this.crumbs(side); this.people.refresh(); if (side === this.ours) { this.needs.drawNames(); this.quests.refresh(); this.walkLayer.refresh(); }
  }
  enter(side, door) {
    const to = door.door?.to_space; if (!to) return;
    const has = side === this.ours ? this.model.spaces[to] : this.srcBundle.spaces[to];
    if (!has) { this.toast('That door leads to a room this place does not have.'); return; }
    if (side.space === 'exterior') side.returnRig = { ...side.view.rig, target: side.view.rig.target.clone() };
    side.trail = [...(side.trail || []), { space: side.space, door }];
    this.showSpace(side, to);
  }
  leave(side, idx = 0) {
    const t = side.trail || []; const back = t[idx]; if (!back) return;
    side.trail = t.slice(0, idx); this.showSpace(side, back.space);
  }
  crumbs(side) {
    const nav = side.view.el.querySelector('.crumbs'); nav.innerHTML = '';
    if (side.space === 'exterior') return;
    (side.trail || []).forEach((t, i) => {
      const b = document.createElement('button'); b.textContent = i === 0 ? '← Outside' : this.spaceName(side, t.space);
      b.onclick = () => this.leave(side, i); nav.append(b);
    });
    const here = document.createElement('span'); here.className = 'view-title'; here.textContent = this.spaceName(side, side.space); nav.append(here);
  }
  spaceName(side, sid) {
    if (sid === 'exterior') return 'Outside';
    const info = side === this.ours ? this.spaceInfo[sid] : this.srcBundle.spaces[sid]?.info;
    return info?.name || sid.replace(/([a-z])([A-Z0-9])/g, '$1 $2');
  }
  // ---------- what each view draws ----------
  refsOf(side) {
    if (side === this.ours) {
      const placed = this.shownInState([...(this.model.spaces[side.space]?.refs.values() || [])]);
      return side.space === 'exterior' ? [...this.worldRefs, ...placed] : placed;
    }
    const refs = this.srcBundle.spaces[side.space]?.refs || [];
    const hid = this.srcStateHidden(); return hid.size ? refs.filter((r) => !hid.has(r.id)) : refs;
  }
  // ---------- quest states (states.js): the place as the player sees it in each state a quest puts it in ----------
  loadStates() {
    this.states = this.draft?.files?.states || [];
    const wrap = $('#state-wrap'), sel = $('#state-pick');
    if (wrap) wrap.hidden = !this.states.length;
    if (sel) {
      sel.innerHTML = '';
      for (const s of this.states) { const o = document.createElement('option'); o.value = s.id; o.textContent = stateLabel(s); sel.append(o); }
      sel.onchange = () => this.setQuestState(sel.value);
    }
    this.setQuestState(defaultState(this.states)?.id || null, { quiet: true });
  }
  setQuestState(id, { quiet = false } = {}) {
    this.stateId = id; this._srcState = null;
    const st = (this.states || []).find((s) => s.id === id), start = defaultState(this.states);
    if ($('#state-pick') && id) $('#state-pick').value = id;
    document.body.dataset.questState = id || '';
    if (this.log) this.log.state = st && st !== start ? st.id : null;
    this.computeState();
    if (this.ours?.place) { this.refreshSide(this.ours); this.people.refresh(); this.quests.refresh(); }
    if (this.src?.layer && this.srcBundle) this.refreshSide(this.src);
    if (!quiet && st) this.toast(st === start ? `${st.name}: the place as the game starts.`
      : `${st.name}: the place as the player sees it then. What you change now is marked as made in this state.`, 5000);
  }
  computeState() {
    const refs = Object.values(this.model?.spaces || {}).flatMap((s) => [...(s.refs?.values() || [])]);
    this.questState = stateView(this.states || [], this.stateId, refs);
    return this.questState;
  }
  shownInState(refs) {
    const hid = this.questState?.hidden; return hid?.size ? refs.filter((r) => !hid.has(r.id)) : refs;
  }
  // the source shows the same state by its own enable parents: each of our parents carried from a source ref
  srcStateHidden() {
    const st = this.questState?.state, bundle = this.srcBundle;
    if (!st || !bundle) return new Set();
    if (this._srcState?.bundle === bundle && this._srcState.id === st.id) return this._srcState.hidden;
    const ours = new Map(Object.values(this.model?.spaces || {}).flatMap((s) => [...(s.refs?.values() || [])]).map((r) => [r.id, r]));
    const parents = {};
    for (const [p, on] of Object.entries(st.parents || {})) if (ours.get(p)?.src) parents[ours.get(p).src] = on;
    const refs = Object.values(bundle.spaces || {}).flatMap((s) => s.refs || []);
    const hidden = stateView([{ id: st.id, parents }], st.id, refs).hidden;
    this._srcState = { bundle, id: st.id, hidden }; return hidden;
  }
  placeRefsById() { return this.model.spaces[this.ours.space]?.refs || new Map(); }
  // The units of the space shown (units.js), worked out once per change of the place.
  unitIndex() {
    if (!this._units || this._units.space !== this.ours.space) {
      const ix = unitsOf([...this.placeRefsById().values()], (r) => this.bases.get(r.base) || this.srcBases?.get(r.base), (r) => this.seated(r).pos);
      this._units = Object.assign(ix, { space: this.ours.space });
    }
    return this._units;
  }
  // A placed ref as drawn: seated on the land as it is now.
  // The answer is kept with the pose, seat rule and nearby land it came from, so a redraw only re-seats what moved
  // or stands on land that changed (a thing seated on another thing is always worked out afresh).
  seated(ref) {
    if (this.ours.space !== 'exterior' || !ref.seat) return ref;
    const s = ref.seat, t = this.terrain, on = s.mode === 'on';
    let c = on ? null : this._seat.get(ref);
    const ver = t && !on ? t.verNear(ref.pos[0], ref.pos[1]) : 0;
    if (c && c.x === ref.pos[0] && c.y === ref.pos[1] && c.z === ref.pos[2] && c.rz === (ref.rot?.[2] || 0) && c.seat === s && c.dz === s.dz && c.ver === ver) return c.out;
    const z = seatZ(t, ref, this.placeRefsById());
    const out = z === ref.pos[2] ? ref : { ...ref, pos: [ref.pos[0], ref.pos[1], z] };
    if (!on) this._seat.set(ref, { x: ref.pos[0], y: ref.pos[1], z: ref.pos[2], rz: ref.rot?.[2] || 0, seat: s, dz: s.dz, ver, out });
    return out;
  }
  vegKeyOf(r) { let k = this._vk.get(r); if (!k) this._vk.set(r, (k = vegKey(r))); return k; }
  worldByKey(k) {
    if (!this._wbk) { this._wbk = new Map(); for (const r of this.worldRefs) if (VEG.has(r.kind) || r.kind === 'rock' || r.kind === 'clutter') this._wbk.set(this.vegKeyOf(r), r); }
    return this._wbk.get(k);
  }
  // The clear row's key that switches world plant r off (the build's rule, edits.js clearRows), or undefined.
  clearKeyOf(r) {
    const m = this.model, v = m.clearVer || 0;
    if (!this._crk || this._crkModel !== m || this._crkVer !== v || this._crkWorld !== this.worldRefs) {
      this._crk = clearRows(this.worldRefs, m.clear); this._crkModel = m; this._crkVer = v; this._crkWorld = this.worldRefs;
    }
    const k = this.vegKeyOf(r);
    return this._crk.get(k) ?? (m.clear.has(k) ? k : undefined);
  }
  isCleared(r) { return this.clearKeyOf(r) !== undefined; }
  underPath(r) {
    for (const p of this.model.paths.values()) {
      const w = p.width / 2 + 40, bb = pathBox(p);
      if (r.pos[0] < bb[0] - w || r.pos[0] > bb[2] + w || r.pos[1] < bb[1] - w || r.pos[1] > bb[3] + w) continue;
      for (let i = 1; i < p.points.length; i++) if (segDist(r.pos, p.points[i - 1], p.points[i]) < w) return true;
    }
    return false;
  }
  // Grass for one view: footprints are the buildings' bounds, paths the ones the owner drew (ours).
  makeGrass(side, origin, terrain, refs) {
    const g = new GrassLayer(origin, {
      terrain, blocked: (x, y) => side === this.ours && this.underPath({ pos: [x, y] }),
      paint: () => (side === this.ours ? this.paintTool?.rows() || [] : []),
      // no grass inside a building's walls nor up through the middle of a rock (a rock's footprint taken at half its
      // reach, so blades still stand round its foot, as in game)
      buildings: () => refs().filter((r) => r.kind === 'building' || r.kind === 'rock').map((r) => {
        const b = (this.bases.get(r.base) || this.srcBases?.get(r.base))?.bounds;
        const s = b ? Math.hypot(b[1][0] - b[0][0], b[1][1] - b[0][1]) / 2 : 200;
        return { pos: r.pos, r: s * (r.scale ?? 1) * (r.kind === 'rock' ? 0.5 : 0.8) };
      }),
    });
    g.on = this.grassOn() && this.floraOn(); g.densityScale = DENSITY[this.grassDensity()]; return g;
  }
  grassOn() { return !AGENT && store.get('studio.grass.v1') !== 'off'; }
  // Grass density: light (the default, smooth on a tablet) or full (every blade the game grows near the eye)
  grassDensity() { return store.get('studio.grass.density.v1') === 'full' ? 'full' : 'light'; }
  // The view bar's Grass button steps off, light, full; the Detail panel says the same
  stepGrass() {
    const now = !this.grassOn() ? 'off' : this.grassDensity(), next = { off: 'light', light: 'full', full: 'off' }[now];
    if (next !== 'off') { store.set('studio.grass.density.v1', next); for (const s of [this.ours, this.src]) s.grass?.setDensity(DENSITY[next]); }
    this.setGrass(next !== 'off');
  }
  showGrassBtn() {
    const b = $('#grass-btn'); if (!b) return;
    const now = !this.grassOn() ? 'off' : this.grassDensity();
    b.querySelector('span').textContent = `Grass: ${now}`; b.setAttribute('aria-pressed', String(now !== 'off'));
  }
  // The helpers the game never shows in play (markers.js): drawn and picked while Markers is on (on by default).
  markersOn() { return store.get('studio.markers.v1') !== 'off'; }
  setMarkers(on) {
    store.set('studio.markers.v1', on ? 'on' : 'off'); $('#markers-btn')?.setAttribute('aria-pressed', String(on));
    if (!on) { for (const id of [...this.selection]) { const r = this.placeRefsById().get(id); if (r && isHelper(r, this.bases.get(r.base))) this.selection.delete(id); } }
    this.refreshSide(this.ours, { world: false, grass: false }); this.tools.selectionChanged();
  }
  helperShown(r) { return this.markersOn() || !isHelper(r, this.bases.get(r.base) || this.srcBases?.get(r.base)); }
  setGrass(on) {
    store.set('studio.grass.v1', on ? 'on' : 'off');
    for (const s of [this.ours, this.src]) s.grass?.setOn(on && this.floraOn());
    this.showGrassBtn();
  }
  // Trees and plants (the world's and the place's trees, plants, ground cover and grass): hidden, they are neither
  // drawn nor picked, so the built things can be seen and worked; kept for this browser session.
  floraOn() { try { return sessionStorage.getItem('studio.flora.v1') !== 'off'; } catch { return true; } }
  setFlora(on) {
    try { sessionStorage.setItem('studio.flora.v1', on ? 'on' : 'off'); } catch { /* the toggle still holds for the page */ this._floraOff = !on; }
    $('#flora-btn')?.setAttribute('aria-pressed', String(!on));
    if (!on) { for (const id of [...this.selection]) { const r = this.placeRefsById().get(id); if (r && VEG.has(r.kind)) this.selection.delete(id); } }
    for (const s of [this.ours, this.src]) s.grass?.setOn(on && this.grassOn());
    this.refreshSide(this.ours, { grass: false }); if (this.src?.layer) this.refreshSide(this.src, { grass: false });
    this.tools.selectionChanged();
  }
  floraShown(r) { return !VEG.has(r.kind) || (this.floraOn() && !this._floraOff); }
  // world: the world's plants too (after clearing, restoring or a path); grass: regrow it (not during a drag's preview)
  refreshSide(side, { world = true, grass = true } = {}) {
    if (grass) side.grass?.invalidate();
    if (side === this.ours) {
      if (side.space === 'exterior' && world) {
        const list = [];
        for (const r of this.worldRefs) {
          const veg = VEG.has(r.kind) || r.kind === 'rock' || r.kind === 'clutter';
          const off = veg && (this.isCleared(r) || (VEG.has(r.kind) && this.underPath(r)));
          if (!this.floraShown(r)) continue;
          if (!off) list.push({ ref: r }); else if (this.showCleared) list.push({ ref: r, ghost: true });
        }
        side.world.setRefs(list);
      } else if (side.space !== 'exterior') side.world.setRefs([]);
      this.computeState();
      side.place.setRefs(this.shownInState([...(this.model.spaces[side.space]?.refs.values() || [])]).filter((r) => this.helperShown(r) && this.floraShown(r)).map((r) => ({ ref: this.seated(r) })));
      this.tools.drawSelection();
    } else side.layer.setRefs(this.refsOf(side).filter((r) => this.floraShown(r)).map((r) => ({ ref: r })));
    side.view.lighting?.invalidate();   // a light added, moved or taken away lights the night view at once
    side.view.redraw();
  }
  // ---------- day and night (lighting.js) ----------
  // What a view's night is lit by: its placed lights (seated as drawn), the game's night for the space it shows, and
  // the ground under a point (the pools of the lights not drawn as real lights fall on it).
  lightSource(side) {
    const ours = side === this.ours, sid = side.space, interior = sid !== 'exterior';
    if (ours ? !this.model : !this.srcBundle) return null;
    const bases = ours ? this.bases : this.srcBases, placed = [], fires = [];
    for (const r of this.refsOf(side)) {
      const b = bases?.get(r.base) || this.srcBases?.get(r.base), pos = ours ? this.seated(r).pos : r.pos;
      if (r.kind !== 'light') { if (!r.removed && isLitFire(b)) fires.push({ pos: [pos[0], pos[1], pos[2] + 40], id: r.id }); continue; }
      const l = lightOf(r, b);
      if (l) placed.push({ ...l, pos, id: r.id });
    }
    const lights = withFires(placed, fires);   // a lit fire lights its surroundings, by its own light or a fire's
    const sky = (ours ? this.ground?.spaces.exterior?.info : this.srcBundle?.spaces.exterior?.info)?.sky;
    const night = interior ? lightInside(this.roomInfo(side, sid)) : nightOutside(sky, this.weatherKey());
    const terr = interior ? null : ours ? this.terrain : side.terrain;
    const noon = interior ? null : noonOutside(sky, this.weatherKey());   // an outside still taken at midday (look --noon)
    return { lights, night, noon, ground: interior ? () => side.view.floorZ ?? null : (x, y) => terr?.heightAt(x, y) ?? null };
  }
  // A room's lighting: the source cell a copied room comes from (read once from that source's bundle).
  roomInfo(side, sid) {
    if (side === this.src) return this.srcBundle?.spaces[sid]?.info;
    const info = this.spaceInfo?.[sid];
    if (!info?.copy_of || info.light) return info;
    const [srcId, cell] = [info.copy_of.slice(0, info.copy_of.lastIndexOf('/')), info.copy_of.slice(info.copy_of.lastIndexOf('/') + 1)];
    if (this.srcBundle?.id === `src.${srcId}` && this.srcBundle.spaces[cell]) return this.srcBundle.spaces[cell].info;
    this._rooms = this._rooms || new Map();
    const k = `${srcId}/${cell}`;
    if (!this._rooms.has(k)) {
      this._rooms.set(k, null);
      getJSON(`/bundle/src.${srcId}/spaces/${encodeURIComponent(cell)}/space.json`, { optional: true })
        .then((d) => { this._rooms.set(k, d); side.view.lighting?.invalidate(); }).catch(() => {});
    }
    return this._rooms.get(k);
  }
  weatherKey() { return store.get('studio.weather.v1') || null; }
  setWeather(key) { store.set('studio.weather.v1', key || ''); for (const s of [this.ours, this.src]) s.view.lighting?.invalidate(); }
  // The time of day drives both views while the People tool is on; otherwise each view's own switch.
  timeLight() {
    if ($('#timebar').hidden) return;
    const sky = this.ground?.spaces.exterior?.info?.sky, mode = isNight(this.time, sky) ? 'night' : 'day';
    for (const s of [this.ours, this.src]) s.view.lighting?.setMode(mode);
  }
  // The place's people and stock sources as the server read them (GET stock), the draft's for contents: the content
  // ops apply to these, as the place's ops apply to the draft's files.
  setStock(d) {
    this.stockData = d || null;
    this.stockItems = new Map(Object.entries(d?.items || {}));
  }
  stockFiles() { return this.stockData ? { identities: this.stockData.identities, stock: this.stockData.stock } : {}; }
  // ---------- edits ----------
  push(ops, space) { return this.log.push(ops, space ?? this.ours.space); }
  afterEdit(kind, ops) {
    this.noteBar.changed(kind); this._units = null;
    ops = expand(ops);   // a unit moved whole touches its members, its people's spots and its quest spots
    // a fault-or-taste call or a note changes no thing in the place: only the lists that show them
    if (kind === 'call' || kind === 'note') { this.markUnsaved(); this.panels.historyChanged(); this.panels.notesChanged(); return; }
    const touched = new Set(ops.map((o) => o.op.split('.')[0]));
    if (touched.has('land') || touched.has('path')) { this.ours.grass?.invalidate(); }
    if (touched.has('land')) { const keys = new Set(ops.filter((o) => o.op === 'land.patch').map((o) => o.cell.join(','))); this.ours.terrainMesh?.refreshCells(keys); this.ours.terrainMesh?.tintCells(keys); }
    if (touched.has('path')) this.ours.terrainMesh?.rebakeAll(pathsBox(ops));
    if (touched.has('paint')) this.ours.terrainMesh?.rebakeAll(paintBox(ops));
    if (touched.has('veg') || touched.has('path')) this.refreshSide(this.ours);
    else this.refreshSide(this.ours, { world: false });
    if (touched.has('ref') || touched.has('path') || touched.has('land')) this.people.invalidateRoutes();
    if (touched.has('person') || touched.has('ref')) this.people.refresh();
    if (touched.has('quest')) { this.quests.refresh(); if (this.panels.name === 'quests') this.quests.panel(); }
    if (touched.has('walk') || touched.has('ref') || touched.has('land') || touched.has('path')) { this.walkLayer.refresh(); if (touched.has('walk')) this.walkTools.after(); }
    // what a person is or carries: the People panel shows it (the Selected panel is drawn again below)
    if ((touched.has('identity') || touched.has('stock')) && this.panels.name === 'people') this.panels.peoplePanel();
    this.markUnsaved();
    this.panels.historyChanged(); this.panels.notesChanged(); this.updateUndo();
    // the selection may point at things that undo took away
    for (const id of [...this.selection]) if (!this.placeRefsById().has(id)) this.selection.delete(id);
    this.tools.selectionChanged();
    if (this.needs.names) this.needs.drawNames();
    // a change to something a story needs: a plain warning, never a block (the change stands unless undone)
    if (kind === 'push') this.needs.afterPush(ops);
  }
  updateUndo() { $('#undo').disabled = !this.log?.canUndo(); $('#redo').disabled = !this.log?.canRedo(); }
  nameOf(keyOrId) {
    const who = this.model.people.get(keyOrId) || (this.model.identities?.people || []).find((p) => p.id === keyOrId);
    if (who) return who.name;
    const item = this.stockItems?.get(keyOrId);
    if (item) return item.name || item.edid || keyOrId;
    const r = this.placeRefsById().get(keyOrId) || this.findRef(keyOrId);
    const key = r ? r.base : keyOrId, b = this.bases.get(key) || this.srcBases?.get(key);
    return b ? friendly(b, r?.kind) : (keyOrId || 'something');
  }
  findRef(id) { for (const s of Object.values(this.model.spaces)) if (s.refs.has(id)) return s.refs.get(id); return null; }
  describe(op) { return describe(op, (k) => this.nameOf(k)); }
  // ---------- saves ----------
  // What belongs to one place's session (its saves' revisions, whether it was finalised, unsaved edits, the
  // selection): the place left is saved first, then all of it starts afresh for the next, so nothing of one place's
  // session is ever sent as another's.
  async leavePlace() {
    if (this.place && this.dirtySave && !this.finalised && this.log) { clearTimeout(this.autoT); try { await this.autosave(); } catch { /* said on the line */ } }
    clearTimeout(this.autoT); clearTimeout(this.reopenTimer);
    this.revs = {}; this.finalised = false; this.dirtySave = false; this.saveError = null;
    const line = $('#save-state'); if (line) line.dataset.state = '';   // the place left's red line is not the next place's
    this.selection = new Set(); this.srcSel = [];
    if (this.panels) this.panels.droppedFor = null;
  }
  markUnsaved() {
    if (AGENT) return;
    this.dirtySave = true; this.saveState('unsaved');
    clearTimeout(this.autoT); this.autoT = setTimeout(() => this.autosave(), 1500);
  }
  saveState(s) {
    const el = $('#save-state'); s = nextSaveState(el.dataset.state, s); el.dataset.state = s; this.showGameLine();
    el.textContent = { saved: 'Stored on the build machine', unsaved: 'Unsaved changes', saving: 'Saving…',
      failed: `Not stored on the build machine${this.saveError ? `: ${this.saveError}` : ''}. Your work is in this tab: keep it open. Trying again.`,
      conflict: `Not stored on the build machine${this.saveError ? `: ${this.saveError}` : ''}. Your work is in this tab: keep it open.`, tablet: 'Kept on this tablet' }[s];
  }
  // the line saying what of the place shown the game does not have yet (ingame.js); never in the agent's scene
  showGameLine() {
    const el = $('#game-line'); if (!el) return;
    const p = this.place, n = this.finalised || !this.log ? 0 : this.log.applied().length;
    const gameTitle = this.places?.find((x) => x.place_id === p?.game?.game_place)?.title;
    const text = AGENT || !p ? '' : gameLine(p.game, n, p.title || p.place_id, gameTitle);
    el.textContent = text; el.hidden = !text;
  }
  saveBody(save_id, name, final = false) {
    return { save_id, place_id: this.place.place_id, name, at: new Date().toISOString(), final, rev: this.revs[save_id] || 0,
      base: { draft_key: this.place.stamps?.draft?.key || this.draft.meta.stamp?.key || null, ground_sha: this.place.stamps?.ground_sha || this.status?.ground_sha || null },
      ops: this.log.applied(), notes: this.log.notesFor() };
  }
  // After a finalise has recorded the edits they are part of the place: the unsaved copy of them is emptied, so the
  // next visit starts on the finalised place and is not offered the same edits again.
  async dropAutosave() {
    clearTimeout(this.autoT); this.finalised = true;
    try { const r = await api.putSave(this.place.place_id, 'autosave', { ...this.saveBody('autosave', 'Autosave'), ops: [], notes: [] }); if (!r.conflict) this.revs.autosave = r.rev; this.dirtySave = false; }
    catch { /* the start sheet's Discard does the same */ }
  }
  async autosave() {
    if (this.finalised) return;
    this.saveState('saving');
    try {
      let r = await this.putSave('autosave', 'Autosave');
      if (r.conflict) r = await this.autosaveConflict(r);
      if (r.conflict) { this.saveError = r.error || 'the build machine refused it'; this.saveState('conflict'); return; }
      this.dirtySave = false; this.saveError = null; this.saveState(r.kept === 'tablet' ? 'tablet' : 'saved');
      if (r.keptAs) this.toast(`Your work is stored as "${r.keptAs}", beside the work another tab saved for this place.`, 12000);
    }
    catch (e) { this.saveError = e?.message || 'the studio server did not answer'; this.saveState('failed'); clearTimeout(this.autoT); this.autoT = setTimeout(() => this.autosave(), 5000); }
  }
  // The server's autosave moved on from the revision this tab holds. Read it: when it holds nothing this session lacks
  // (empty, or every op of it is in this session), this session is sent again at its revision; otherwise both are
  // kept: this session as a new named save beside it. Never a reload, never his work dropped.
  async autosaveConflict(r) {
    let theirs = null;
    try { theirs = await api.save(this.place.place_id, 'autosave'); } catch { return r; }
    if (!theirs) { this.revs.autosave = 0; return this.putSave('autosave', 'Autosave'); }
    const mine = new Set(this.log.applied().map((o) => JSON.stringify(o)));
    const covered = !theirs.final && (theirs.ops || []).every((o) => mine.has(JSON.stringify(o)));
    if (covered) { this.revs.autosave = theirs.rev || 0; return this.putSave('autosave', 'Autosave'); }
    const when = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 12), sid = `kept-${when}`;
    const k = await api.putSave(this.place.place_id, sid, { ...this.saveBody(sid, `Kept from this tab (${new Date().toLocaleString()})`), rev: 0 });
    if (k.conflict) return k;
    this.revs.autosave = theirs.rev || 0;
    return { ...k, keptAs: sid };
  }
  // Write a save at the rev this tab last read; the server answers 409 when another tab moved it on.
  async putSave(sid, name, final = false) {
    const r = await api.putSave(this.place.place_id, sid, this.saveBody(sid, name, final));
    if (!r.conflict) this.revs[sid] = r.rev;
    return r;
  }
  // The draft as the builder and the agent's answers left it, with no save applied: a fresh model.
  draftModel() {
    const spaces = {}; for (const [sid, s] of Object.entries(this.draft.spaces)) spaces[sid] = s.refs;
    const m = modelFromFiles({ spaces, ...this.draft.files, ...this.stockFiles(), quests: this.quests.data?.spots || [] });
    m.place = { ...(m.place || {}), agent_answers: this.place.agent_answers || [] };   // his ops replay over the agent's answers
    return m;
  }
  // How a save would open over the current draft, without opening it: {opened, of, err}.
  fits(save) {
    const log = new EditLog(this.draftModel()), err = log.load(save.ops || [], save.notes || []);
    return { opened: log.ops.length, of: (save.ops || []).length, err };
  }
  async loadSave(save) {
    if (save.save_id) this.revs[save.save_id] = save.rev || 0;
    // back to the draft, then the save's ops in order
    const m = this.draftModel();
    Object.assign(this.model, m); if (this.terrain) this.terrain.override = this.model.land;
    this.log.model = this.model; this.people.invalidateRoutes(); const err = this.log.load(save.ops || [], save.notes || []);
    if (err) { console.error(err); this.toast(`Opened ${this.log.ops.length} of ${save.ops.length} changes. The next one no longer fits the draft: ${err.message}`, 8000); }
    this.terrain?.bump(null); this.ours.terrainMesh?.refreshCells(this.ours.terrainMesh.cells.keys()); this.ours.terrainMesh?.rebakeAll(); this.ours.terrainMesh?.tint?.();
    this.ours.trail = []; this.showSpace(this.ours, 'exterior');
    this.refreshSide(this.ours); this.panels.historyChanged(); this.panels.notesChanged(); this.updateUndo(); this.noteBar.changed('load');
  }
  // "Use this version": the variant draft open now becomes its place; the draft it replaces is kept as variant
  // `previous`. Refused (and said why) while either has unsaved studio edits.
  async useVariant() {
    const p = this.place; if (!p?.variant_of) return;
    if (!confirm(`Use "${p.title}" as ${p.variant_of}? The current draft is kept as a variant called "previous".`)) return;
    try { await api.useVariant(p.place_id); } catch (e) { this.toast(`Not changed: ${e?.message || e}`, 8000); return; }
    location.search = '?place=' + encodeURIComponent(p.variant_of);
  }
  // ---------- chrome ----------
  wireChrome() {
    $('#undo').onclick = () => this.log?.undo(); $('#redo').onclick = () => this.log?.redo();
    $('#finalise-btn').onclick = () => (off.active ? this.offline.finaliseOffline() : this.panels.finalise());
    $('#settings-btn').onclick = () => this.panels.settings();
    $('#use-variant').onclick = () => this.useVariant();
    $('#player-names').onclick = () => this.needs.setNames(!this.needs.names);
    const sb = $('#sticks-btn'), sticksShown = () => sb.setAttribute('aria-pressed', String(!!this.sticks?.state.shown));
    sb.onclick = () => { this.sticks?.setShown(!this.sticks.state.shown); sticksShown(); }; sticksShown();
    const wb = $('#walkmesh-btn'); wb.onclick = () => this.walkLayer.setShown(!this.walkLayer.on); wb.setAttribute('aria-pressed', String(this.walkLayer.on));
    setupAtlas({ placeId: () => this.place?.place_id, toast: (t, ms) => this.toast(t, ms), offline: () => off.active });
    $('#link').onclick = (e) => { this.linked = !this.linked; e.currentTarget.setAttribute('aria-pressed', this.linked); if (this.linked) this.cameraMoved(this.ours.view); };
    // the source place can be put away to make room, and asked back; remembered on this device
    const srcShown = (on) => {
      $('#views').dataset.src = on ? 'shown' : 'hidden'; $('#show-src').hidden = on; store.set('studio.src.v1', on ? 'shown' : 'hidden');
      $('#view-src').classList.remove('full'); if (!on && this.focused === this.src.view) this.focused = this.ours.view;
      for (const v of [this.ours.view, this.src.view]) { v.resize(); v.redraw(); }
    };
    $('#hide-src').onclick = () => srcShown(false); $('#show-src').onclick = () => srcShown(true);
    if (store.get('studio.src.v1') === 'hidden') srcShown(false);
    $('#swap').onclick = () => { const v = $('#views'); v.dataset.swapped = v.dataset.swapped === 'true' ? 'false' : 'true'; };
    $('#frame-sel').onclick = () => this.frameSelection();
    $('#grass-btn').onclick = () => this.stepGrass(); this.showGrassBtn();
    $('#markers-btn').onclick = () => this.setMarkers(!this.markersOn()); $('#markers-btn').setAttribute('aria-pressed', String(this.markersOn()));
    // A small dot in the middle of each view: the point a turn goes about. On by default; the choice is kept.
    const centreDot = (on) => { store.set('studio.centredot.v1', on ? 'on' : 'off'); $('#views').classList.toggle('no-centre-dot', !on); $('#centre-dot-btn').setAttribute('aria-pressed', String(on)); };
    $('#centre-dot-btn').onclick = () => centreDot($('#views').classList.contains('no-centre-dot'));
    centreDot(store.get('studio.centredot.v1') !== 'off');
    $('#flora-btn').onclick = () => this.setFlora(!this.floraOn()); $('#flora-btn').setAttribute('aria-pressed', String(!this.floraOn()));
    // dark by default (the bright scene beside a white page is too much); the choice is kept in this browser
    const setTheme = (t) => { store.set('studio.theme.v1', t); document.documentElement.dataset.theme = t; $('#theme-btn').setAttribute('aria-pressed', String(t === 'dark')); this.applyTheme?.(); };
    $('#theme-btn').onclick = () => setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
    $('#theme-btn').setAttribute('aria-pressed', String(document.documentElement.dataset.theme === 'dark'));
    document.querySelectorAll('.view .fs').forEach((b) => { b.onclick = () => { const v = b.closest('.view'); v.classList.toggle('full'); b.setAttribute('aria-pressed', v.classList.contains('full')); }; });
    $('#time').oninput = (e) => this.setTime(Number(e.target.value));
    // each view's day and night switch; with the People tool on it moves the time of day, which both views follow
    for (const s of [this.ours, this.src]) {
      const sw = s.view.el.querySelector('.daynight'), L = s.view.lighting;
      const show = (m) => sw.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.mode === m)));
      L.onMode = (m) => { show(m); s.view.el.dataset.light = m; if (m === 'night' && L.state().plain) this.toast('This view has no weather or room lighting from the game yet, so it shows a plain night.', 6000); };
      sw.querySelectorAll('button').forEach((b) => { b.onclick = () => {
        if (!$('#timebar').hidden) { const sky = this.ground?.spaces.exterior?.info?.sky; if (isNight(this.time, sky) !== (b.dataset.mode === 'night')) this.setTime(b.dataset.mode === 'night' ? 23 : 12); }
        else L.setMode(b.dataset.mode);
      }; });
    }
    const orient = () => { $('#views').dataset.layout = innerHeight > innerWidth ? 'stack' : 'side'; };
    addEventListener('resize', orient); orient();
    addEventListener('keydown', (e) => {
      if (e.target.matches('input, textarea, select')) return;
      if ((e.ctrlKey || e.metaKey) && e.key === 'z') { e.preventDefault(); e.shiftKey ? this.log.redo() : this.log.undo(); }
      if ((e.ctrlKey || e.metaKey) && e.key === 'y') { e.preventDefault(); this.log.redo(); }
      this.tools.key?.(e);
    });
    // no page zoom, pull to refresh, double-tap zoom or long-press menus
    for (const ev of ['gesturestart', 'gesturechange', 'dblclick']) document.addEventListener(ev, (e) => e.preventDefault(), { passive: false });
    // (a slider is still dragged with a finger: the time of day)
    document.addEventListener('touchmove', (e) => { if (!e.target.closest('#panel-body, input[type=range], .sheet')) e.preventDefault(); }, { passive: false });
    document.addEventListener('contextmenu', (e) => { if (!e.target.closest('input, textarea')) e.preventDefault(); });
    const mq = matchMedia('(prefers-color-scheme: dark)');
    const theme = () => { const dark = document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : mq.matches; this.ours.view.setTheme(dark); this.src.view.setTheme(dark); };
    mq.addEventListener('change', theme); theme(); this.applyTheme = theme;
    addEventListener('beforeunload', (e) => { if (this.dirtySave) { this.autosave(); e.preventDefault(); } });
  }
  setTime(t) { this.time = t; $('#time').value = t; $('#time-out').textContent = clock(t); this.people.refresh(); this.timeLight(); }
  heartbeat() {
    const beat = () => { if (document.visibilityState === 'visible') api.heartbeat(); };
    beat(); this.hbT = setInterval(beat, 60000);
    document.addEventListener('visibilitychange', beat);
  }
  async statusCheck() {
    try { this.status = off.status || await api.status(); } catch { return; }
    const s = this.status, fp = $('#fingerprint'), short = (x) => (x || 'unknown').slice(0, 10);
    fp.textContent = `World build ${short(s.ground_sha)}`; fp.dataset.ok = String(!!s.match);
    fp.title = `This view is built from world file ${s.ground_sha}. The play machine has ${s.deployed_sha}.`;
    const w = $('#warn');
    if (!s.match) { w.hidden = false; w.textContent = `The world shown here (build ${short(s.ground_sha)}) is not the one on the play machine (build ${short(s.deployed_sha)}). Heights, water and plants may differ from the game until the two match.`; }
    else w.hidden = true;
  }
  toolFor(view) { return this.tools.forView(view); }
  viewResized(view) { if (view === this.ours?.view && this.model) this.tools?.placeGizmo(); }
  // What the view of our place turns and zooms about: the selected unit's middle, else the selection's, else nothing.
  pivotFor(view) {
    if (view !== this.ours.view || !this.model || !this.selection.size) return null;
    const u = this.tools.selUnit(); return u ? this.tools.unitCentre(u) : this.tools.centre(this.tools.selRefs());
  }
  // Frame the selection: the view looks at it from where it stands, close enough to see it whole.
  frameSelection() {
    const T = this.tools, u = T.selUnit(), refs = T.selRefs();
    if (!u && !refs.length) { this.toast('Select something first.'); return; }
    const b = u ? u.box : refs.map((r) => this.seated(r).pos).reduce((m, p) => ({ x0: Math.min(m.x0, p[0] - 150), y0: Math.min(m.y0, p[1] - 150), x1: Math.max(m.x1, p[0] + 150), y1: Math.max(m.y1, p[1] + 150), z0: Math.min(m.z0, p[2]) }), { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity, z0: Infinity });
    this.ours.view.frame([b.x0, b.y0, b.x1, b.y1, b.z0]);
  }
  focusView(view) { this.focused = view; }
  cameraMoved(view) {
    const side = view === this.ours.view ? this.ours : this.src;
    if (side.space === 'exterior') side.terrainMesh?.update(view.rig.target);
    // while a stick drives the camera only the ground and the handles follow each frame; the labels, routes and pins
    // are worked out once it stops, so the turn never waits on them
    if (this._driving) { this._camLater = view; this.tools.cameraMoved(view); return; }
    this.tools.cameraMoved(view); this.people.cameraMoved(view); this.needs.cameraMoved(view); this.quests.cameraMoved(view);
    this.walkLayer.cameraMoved(view); this.walkTools.cameraMoved(view);
    if (!this.linked || this.ours.space !== 'exterior' || this.src.space !== 'exterior') return;
    const [a, b] = view === this.ours.view ? [this.ours, this.src] : [this.src, this.ours];
    const ga = [a.view.rig.target.x + a.origin[0], a.view.rig.target.y + a.origin[1], a.view.rig.target.z + a.origin[2]];
    const toOurs = a === this.src, k = this.fit.scale || 1;
    const gb = toOurs ? fitPoint(this.fit, ga) : unfitPoint(this.fit, ga);
    const rb = b.view.rig;
    rb.target.set(gb[0] - b.origin[0], gb[1] - b.origin[1], gb[2] - b.origin[2]);
    rb.yaw = a.view.rig.yaw + (toOurs ? 1 : -1) * (this.fit.rot || 0);
    rb.pitch = a.view.rig.pitch; rb.dist = a.view.rig.dist * (toOurs ? k : 1 / k);
    b.view.changed(true); if (b.space === 'exterior') b.terrainMesh?.update(rb.target); this.tools.cameraMoved(b.view); this.people.cameraMoved(b.view);
  }
  toast(text, ms = 3500) { const t = $('#toast'); t.textContent = text; t.hidden = false; clearTimeout(this.toastT); this.toastT = setTimeout(() => { t.hidden = true; }, ms); }
  loop(run = true) {
    this.governor = new Governor([this.ours.view, this.src.view], { onChange: () => this.panels?.detailShown?.() });
    if (!run) return;
    let n = 0;
    const tick = (now) => {
      // the view in use draws every frame it changes; the other, while the first moves, every srcEvery-th frame
      const main = this.focused === this.src.view ? this.src.view : this.ours.view, other = main === this.ours.view ? this.src.view : this.ours.view;
      const driving = !!this.sticks?.frame(now);   // a stick or controller moves the view it drives every frame (sticks.js)
      if (driving !== !!this._driving) { this._driving = driving; if (!driving && this._camLater) { const v = this._camLater; this._camLater = null; this.cameraMoved(v); } }
      const t0 = performance.now(), a = main.render(now);
      const b = !driving && (!a || ++n % this.governor.srcEvery() === 0) ? other.render(now) : false;
      this.governor.frame(now, a || b, performance.now() - t0);
      if (a || b) this.frames = (this.frames || 0) + 1;
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
  stats() {
    return { detail: this.governor.state(), drawn: { world: this.ours.world?.drawn, place: this.ours.place?.drawn, src: this.src.layer?.drawn },
      refs: { world: this.worldRefs?.length, place: this.model?.spaces.exterior?.refs.size, src: this.srcBundle?.spaces.exterior?.refs.length } };
  }
}

// [x0, y0, x1, y1, mean z, min z] of some refs.
// With trim, the outer tenth each side is left out, so a few far-flung refs do not set the frame.
function boxOf(refs, trim = 0) {
  if (!refs.length) return [-1000, -1000, 1000, 1000, 0, 0];
  const q = (k) => { const a = refs.map((r) => r.pos[k]).sort((x, y) => x - y), i = Math.floor(trim * (a.length - 1)); return [a[i], a[a.length - 1 - i]]; };
  const [x0, x1] = q(0), [y0, y1] = q(1), zs = refs.map((r) => r.pos[2]);
  return [x0, y0, x1, y1, zs.reduce((s, v) => s + v, 0) / zs.length, Math.min(...zs)];
}
// The town's extent [x0, y0, x1, y1]: the buildings and doors (all the place's refs when it has none), the outer
// 3% each side left out, never wider than the place's radius (metres, 70 units each) either side of its middle.
function townBox(refs, radiusM) {
  const core = refs.filter((r) => ['building', 'door'].includes(r.kind)), use = core.length >= 3 ? core : refs;
  let [x0, y0, x1, y1] = boxOf(use, 0.03);
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, cap = radiusM ? radiusM * 70 : Infinity;
  const hx = Math.min((x1 - x0) / 2, cap), hy = Math.min((y1 - y0) / 2, cap);
  const pad = 300; // the buildings' own size, past their middles
  return [cx - hx * 1.15 - pad, cy - hy * 1.15 - pad, cx + hx * 1.15 + pad, cy + hy * 1.15 + pad];
}
// The draft's style words for paths (paths.jsonl `style` when it is not a land texture key).
const STYLE_WORD = { boardwalk: { colour: '#8b6b47', label: 'Wooden boards' }, dirt: { colour: '#7a6446', label: 'Dirt' },
  mud: { colour: '#5f4d38', label: 'Mud' }, gravel: { colour: '#8d8678', label: 'Gravel' }, stone: { colour: '#80796d', label: 'Stone' } };
// The ground a set of path ops touches (each path as it was and as it is), for redrawing only those cells.
// the box the paint ops reach (game units), so only the cells under them are drawn again
function paintBox(ops) {
  let b = null;
  for (const o of ops) {
    const r = o.paint; if (!r) continue; const q = paintBounds(r);
    b = b ? [Math.min(b[0], q[0]), Math.min(b[1], q[1]), Math.max(b[2], q[2]), Math.max(b[3], q[3])] : q;
  }
  return b;
}
function pathsBox(ops) {
  const b = [Infinity, Infinity, -Infinity, -Infinity];
  for (const o of ops) for (const p of [o.path, o.before]) {
    if (!p?.points) continue; const w = (p.width || 256) * 0.7;
    for (const [x, y] of p.points) { b[0] = Math.min(b[0], x - w); b[1] = Math.min(b[1], y - w); b[2] = Math.max(b[2], x + w); b[3] = Math.max(b[3], y + w); }
  }
  return b[0] === Infinity ? null : b;
}
const PATH_BOX = new WeakMap();
const pathBox = (p) => { let b = PATH_BOX.get(p); if (!b) PATH_BOX.set(p, (b = boxOfPoints(p.points))); return b; };
function boxOfPoints(pts) {
  const b = [Infinity, Infinity, -Infinity, -Infinity];
  for (const [x, y] of pts) { b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y); }
  return b;
}
// Where the land is drawn first: the middle (median) of the place's own buildings and doors, in view coordinates.
function focusOf(refs, origin, pl) {
  const core = refs.filter((r) => r.layer !== 'world' && ['building', 'door', 'furniture'].includes(r.kind));
  const use = core.length ? core : refs.filter((r) => r.layer !== 'world');
  if (!use.length) return pl ? [pl.world_x - origin[0], pl.world_y - origin[1]] : [0, 0];
  const med = (a) => a.sort((x, y) => x - y)[a.length >> 1];
  return [med(use.map((r) => r.pos[0])) - origin[0], med(use.map((r) => r.pos[1])) - origin[1]];
}
// place.json's fit: one transform, or per cluster (the first is the place's main frame).
function normaliseFit(f) {
  if (!f) return null;
  if (f.pivot && (f.anchor || f.to)) { // the draft's global fit: turn clockwise by rot_deg about pivot, pivot lands on anchor
    const rot = -((f.rot_deg ?? 0) * Math.PI) / 180, c = Math.cos(rot), s = Math.sin(rot), to = f.anchor || f.to;
    return { dx: to[0] - (c * f.pivot[0] - s * f.pivot[1]), dy: to[1] - (s * f.pivot[0] + c * f.pivot[1]), dz: f.dz || 0, rot, scale: 1 };
  }
  const c = Array.isArray(f.clusters) ? f.clusters[0] : Array.isArray(f) ? f[0] : f;
  return c && 'dx' in c ? { dx: c.dx || 0, dy: c.dy || 0, dz: c.dz || 0, rot: c.rot || 0, scale: c.scale || 1 } : null;
}
function glInfo() {
  try {
    const r = studio.ours.view.renderer, gl = r.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info');
    return { gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER), webgl2: r.capabilities.isWebGL2, maxTex: r.capabilities.maxTextureSize,
      parallel: !!r.extensions.has('KHR_parallel_shader_compile') };
  } catch (e) { return { error: String(e) }; }
}
function emptyDraft(id) {
  return { id: `draft.${id}`, meta: { spaces: ['exterior'], stamp: null }, bases: new Map(), npcs: new Map(),
    spaces: { exterior: { id: 'exterior', info: { space_id: 'exterior', type: 'exterior' }, refs: [] } }, files: {} };
}
function plainTexName(s) {
  // land texture keys read like 'LDirt02Duplicate002': drop the L prefix, copy markers and numbers
  const w = String(s).split('/').pop().replace(/\.\w+$/, '').replace(/^L(?=[A-Z])/, '').replace(/^L(?=(dirt|grass|mud|gravel|road|stone|sand|moss|swamp|marsh|rock|forest|field))/, '').replace(/_?duplicate\d*/ig, '').replace(/\d+/g, ' ').replace(/([a-z])([A-Z0-9])/g, '$1 $2').replace(/[_-]+/g, ' ').replace(/\s+/g, ' ').trim();
  return w ? w[0].toUpperCase() + w.slice(1).toLowerCase() : 'Path';
}
export function friendly(base, kind) {
  const n = base?.name || base?.edid || base?.key || 'something';
  return n.length > 40 ? n.slice(0, 38) + '…' : n || plainKind(kind);
}
// A browser that will not give the page a graphics context (3D switched off, or blocked for the site after the
// graphics card ran out of memory) is told so in plain words, with what to do, instead of a raw error.
function noGraphics(e) {
  window.__studioBooted = true; report('no-webgl', { message: String(e?.message || e).slice(0, 300) });
  const l = $('#loading'); l.hidden = false; l.querySelector('.spinner')?.setAttribute('hidden', '');
  $('#loading-text').textContent = 'The browser will not let the studio draw in 3D just now. This happens after the graphics card has run out of memory: the browser then blocks 3D for this site for a while. Close any other studio tabs and press Try again; if it still fails, close the browser fully, open it again and come back. Nothing has been lost: your work is saved on the build machine.';
  const b = document.createElement('button'); b.className = 'retry primary'; b.textContent = 'Try again'; b.onclick = () => location.reload(); l.append(b);
}
let studio = null;
try { studio = new Studio(); } catch (e) { if (!e?.noWebGL) throw e; noGraphics(e); }
if (studio) {
  window.studio = studio; window.THREE = THREE;
  if (AGENT) import('./agent.js').then((m) => m.install(studio));
  else import('./placemap.js').then((m) => m.install(studio));   // the place map, its minimap, Services and Ways in
  const boot = () => studio.start().catch((e) => { console.error(e); studio.loadFailed(e.message, boot); });
  boot();
}
