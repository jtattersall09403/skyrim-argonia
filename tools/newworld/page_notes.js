/* Page notes: the owner leaves notes and thumbs (up or down) on a design page (a run of text, a paragraph, a spot or
a box on a picture, a whole picture, a whole card),
keeps them as drafts that follow him across sessions and devices, and submits them as one batch. The schema is the
story explorer's (collections drafts, batches, draftReplies; see the skill story-feedback). Injected into a page by
tools/newworld/page_notes.py, which also gives every picture data-pn-id and every card (figure, table row, paragraph)
data-pn-card. A note is {kind, note, verdict: "up" | "down" | null, ...}; a thumb alone is a note with empty words. */
(function () {
  const PAGE = document.querySelector('meta[name="pn-page"]')?.content || 'page';
  const ROUND = document.querySelector('meta[name="pn-round"]')?.content || '';
  const LKEY = 'pn-drafts:' + PAGE, GKEY = 'pn-gone:' + PAGE;
  let db = null, uid = null, drafts = [], gone = {}, batches = [], dreplies = {}, marking = false, syncT = null;
  try { drafts = JSON.parse(localStorage.getItem(LKEY) || '[]'); gone = JSON.parse(localStorage.getItem(GKEY) || '{}'); } catch (e) {}
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const slug = s => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
  const newId = () => 'n' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

  /* --- merge this device's drafts with the shared ones: newest change wins, a removal is remembered --- */
  function mergeDrafts(local, gone, remote) {
    const by = {}, g = {...gone}, upload = [], tomb = [];
    for (const r of remote) {
      if (r.deleted) { g[r.id] = Math.max(g[r.id] || 0, r.updatedAt || 0); continue; }
      by[r.id] = r;
    }
    for (const l of local) {
      if (g[l.id] && g[l.id] >= (l.updatedAt || 0)) continue;
      const r = by[l.id];
      if (!r || (l.updatedAt || 0) > (r.updatedAt || 0)) { by[l.id] = l; upload.push(l); }
    }
    for (const id in gone) if (!remote.some(r => r.id === id && r.deleted)) tomb.push(id);
    for (const id in g) if (by[id] && g[id] >= (by[id].updatedAt || 0)) delete by[id];
    return {drafts: Object.values(by).sort((a, b) => (a.createdAt || 0) - (b.createdAt || 0)), gone: g, upload, tomb};
  }
  window.__pnMerge = mergeDrafts;
  const saveLocal = () => { try { localStorage.setItem(LKEY, JSON.stringify(drafts)); localStorage.setItem(GKEY, JSON.stringify(gone)); } catch (e) {} };
  const queueSync = () => { clearTimeout(syncT); syncT = setTimeout(sync, 400); };
  async function sync() {
    if (!db) return;
    try {
      const col = db.collection('drafts'), snap = await col.get();
      const remote = snap.docs.map(d => ({id: d.id, ...d.data()})).filter(r => r.page === PAGE);
      const m = mergeDrafts(drafts, gone, remote);
      for (const n of m.upload) await col.doc(n.id).set({...n, page: PAGE, by: uid, deleted: false});
      for (const id of m.tomb) await col.doc(id).set({page: PAGE, by: uid, updatedAt: m.gone[id], deleted: true});
      drafts = m.drafts; gone = m.gone; saveLocal(); render();
      setStatus('Saved to your account');
    } catch (e) { setStatus('Not saved to your account yet: kept in this browser'); }
  }
  function upsert(n) { n.updatedAt = Date.now(); const i = drafts.findIndex(d => d.id === n.id); if (i < 0) drafts.push(n); else drafts[i] = n; saveLocal(); render(); queueSync(); }
  function remove(id) { drafts = drafts.filter(d => d.id !== id); gone[id] = Date.now(); saveLocal(); render(); queueSync(); }

  /* --- anchors --- */
  const contentRoot = document.body;
  function sectionOf(node) {
    let el = node.nodeType === 1 ? node : node.parentElement, h = null;
    const hs = [...document.querySelectorAll('h1,h2')].filter(x => !x.closest('.pn-ui'));
    for (const x of hs) if (x.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING || x === el || x.contains(el)) h = x;
    return h ? (h.closest('section')?.id || slug(h.textContent)) : 'top';
  }
  function textNodes() {
    const w = document.createTreeWalker(contentRoot, NodeFilter.SHOW_TEXT, {acceptNode: n => n.parentElement.closest('.pn-ui,script,style') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT});
    const out = []; let n; while ((n = w.nextNode())) out.push(n); return out;
  }
  function findRange(note) {
    const nodes = textNodes(); let flat = '', map = [];
    for (const n of nodes) { map.push([flat.length, n]); flat += n.data; }
    const q = note.quote.replace(/\s+/g, ' ').trim(); if (!q) return null;
    const norm = flat.replace(/\s/g, ' ');
    let idx = -1, from = 0;
    while ((from = norm.indexOf(q, from)) >= 0) { const [, n] = map.filter(m => m[0] <= from).pop(); if (sectionOf(n) === note.section) { idx = from; break; } if (idx < 0) idx = from; from++; }
    if (idx < 0) return null;
    const at = off => { const [s, n] = map.filter(m => m[0] <= off).pop(); return [n, Math.min(off - s, n.data.length)]; };
    const r = document.createRange(); const [a, ao] = at(idx), [b, bo] = at(idx + q.length);
    r.setStart(a, ao); r.setEnd(b, bo); return r;
  }
  const imgById = id => document.querySelector(`[data-pn-id="${CSS.escape(id)}"]`);
  const cardById = id => document.querySelector(`[data-pn-card="${CSS.escape(id)}"]`);

  /* --- ui --- */
  const css = `.pn-ui{font:15px/1.4 system-ui,sans-serif;color:#1d1a14}
  .pn-bar{position:fixed;right:16px;bottom:16px;z-index:9000;display:flex;gap:8px}
  .pn-btn{background:#e9e3d0;color:#1d1a14;border:0;border-radius:6px;padding:10px 14px;font:600 15px system-ui;cursor:pointer;box-shadow:0 2px 8px #0008}
  .pn-btn.on{background:#dba65e}.pn-count{background:#d1654a;color:#fff;border-radius:10px;padding:0 7px;margin-left:6px}
  .pn-side{position:fixed;top:0;right:0;bottom:0;width:min(420px,92vw);background:#f4efe2;z-index:9001;overflow:auto;padding:16px 18px 90px;box-shadow:-4px 0 18px #0009;display:none}
  .pn-side.open{display:block}.pn-side h3{margin:16px 0 6px;font-size:17px}.pn-item{background:#fff;border-radius:6px;padding:10px;margin:8px 0;border-left:4px solid #dba65e}
  .pn-item.sub{border-left-color:#7d7563}.pn-q{color:#5d5544;font-size:13px;margin-bottom:4px}.pn-r{background:#e8f0dc;padding:6px 8px;margin-top:6px;border-radius:4px}
  .pn-item textarea,.pn-ed textarea{width:100%;min-height:80px;font:15px system-ui;padding:6px}
  .pn-row{display:flex;gap:8px;margin-top:6px;flex-wrap:wrap}.pn-row button{padding:6px 10px;border-radius:5px;border:1px solid #8a7f63;background:#fff;cursor:pointer}
  .pn-ed{position:fixed;z-index:9002;left:50%;top:30%;transform:translate(-50%,0);width:min(460px,92vw);background:#f4efe2;padding:14px;border-radius:8px;box-shadow:0 6px 30px #000a}
  .pn-float{position:absolute;z-index:9000;display:none}.pn-pin{position:absolute;z-index:8999;min-width:22px;height:22px;border-radius:11px;background:#dba65e;color:#1d1a14;font:700 12px/22px system-ui;text-align:center;box-shadow:0 1px 4px #000a;cursor:pointer;padding:0 5px}
  .pn-pin.sub{background:#b7ad95}.pn-box{position:absolute;z-index:8998;border:2px solid #dba65e;background:#dba65e22;pointer-events:none}.pn-box.sub{border-color:#b7ad95;background:transparent}
  .pn-card-btn{position:absolute;z-index:8999;font:600 12px system-ui;background:#e9e3d0cc;border:0;border-radius:4px;padding:3px 7px;cursor:pointer}
  .pn-marking img[data-pn-id]{cursor:crosshair}.pn-status{font-size:12px;color:#5d5544}
  [data-pn-card]{position:relative}[data-pn-kind=p]{cursor:pointer;border-radius:4px}[data-pn-kind=p]:hover{background:#dba65e1a}
  .pn-tb{position:absolute;z-index:8;top:4px;right:4px;display:flex;gap:4px}.pn-lay-tb{position:absolute;z-index:8999}
  .pn-tb button,.pn-v button{min-width:40px;min-height:36px;border:0;border-radius:6px;background:#e9e3d0d9;color:#1d1a14;font:700 15px system-ui;cursor:pointer;padding:2px 8px;box-shadow:0 1px 4px #0007}
  .pn-tb button.up,.pn-v button.up{background:#5fae6b;color:#fff}.pn-tb button.down,.pn-v button.down{background:#c8553d;color:#fff}
  .pn-v{display:flex;gap:8px;margin:6px 0}.pn-vd{font-weight:700}.pn-vd.up{color:#3d8a4a}.pn-vd.down{color:#b23f29}
  tr[data-pn-card] .pn-tb{position:static;display:inline-flex;margin:4px 0}
  ::highlight(pn-draft){background-color:#dba65e66}::highlight(pn-sub){background-color:#b7ad9566}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  const ui = document.createElement('div'); ui.className = 'pn-ui';
  ui.innerHTML = `<div class="pn-bar"><button class="pn-btn" id="pnMark">Mark a picture</button><button class="pn-btn" id="pnOpen">Notes<span class="pn-count" id="pnCount">0</span></button></div>
  <div class="pn-side" id="pnSide"></div><button class="pn-btn pn-float" id="pnSel">Note this</button><div id="pnLayer"></div>`;
  document.body.appendChild(ui);
  const $ = id => document.getElementById(id);
  let statusText = '';
  const setStatus = t => { statusText = t; const s = document.querySelector('.pn-status'); if (s) s.textContent = t; };

  /* drawn thumbs: an emoji may have no font on the owner's device */
  const thumbSvg = flip => `<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" style="vertical-align:-3px${flip ? ';transform:scaleY(-1)' : ''}" fill="currentColor"><path d="M2 21h4V9H2v12zm20-11a2 2 0 0 0-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 7.9 6 8.4 6 9v10a2 2 0 0 0 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z"/></svg>`;
  const UP = thumbSvg(false), DOWN = thumbSvg(true);
  const vword = v => v === 'up' ? 'Liked' : v === 'down' ? 'Disliked' : '';
  /* the one draft that carries the thumb of a whole thing (a card, a paragraph, a whole picture) */
  const tkey = n => n.kind === 'card' ? 'c:' + n.card : n.kind === 'image' && n.whole ? 'i:' + n.image : null;
  const draftFor = key => drafts.find(d => tkey(d) === key);
  function editor(note, isNew) {
    if (isNew && tkey(note)) { const had = draftFor(tkey(note)); if (had) { note = had; isNew = false; } }
    document.querySelector('.pn-ed')?.remove();
    const ed = document.createElement('div'); ed.className = 'pn-ed pn-ui';
    let v = note.verdict || null;
    const what = note.kind === 'text' ? `“${esc(note.quote.slice(0, 160))}”` : note.kind === 'image' ? (note.whole ? esc(note.label) : `a ${note.w ? 'box' : 'spot'} on ${esc(note.label)}`) : esc(note.label);
    ed.innerHTML = `<div class="pn-q">Note on ${what}</div><div class="pn-v"><button id="pnUp" title="I like this">${UP} Like</button><button id="pnDown" title="I do not like this">${DOWN} Dislike</button></div>
      <textarea id="pnText" placeholder="Words for the agents (optional with a thumb)">${esc(note.note || '')}</textarea>
      <div class="pn-row"><button id="pnSave">Save draft</button><button id="pnCancel">Cancel</button>${isNew ? '' : '<button id="pnDel">Delete</button>'}</div>`;
    ui.appendChild(ed);
    const paint = () => { $('pnUp').className = v === 'up' ? 'up' : ''; $('pnDown').className = v === 'down' ? 'down' : ''; };
    $('pnUp').onclick = () => { v = v === 'up' ? null : 'up'; paint(); };
    $('pnDown').onclick = () => { v = v === 'down' ? null : 'down'; paint(); };
    paint(); if (!matchMedia('(pointer:coarse)').matches) $('pnText').focus();
    $('pnSave').onclick = () => { const t = $('pnText').value.trim(); if (t || v) upsert({...note, note: t, verdict: v}); else if (!isNew) remove(note.id); ed.remove(); };
    $('pnCancel').onclick = () => ed.remove();
    if (!isNew) $('pnDel').onclick = () => { remove(note.id); ed.remove(); };
  }
  /* one tap: thumb a whole thing up or down; the same again clears it, the other switches it */
  function thumb(target, v) {
    const had = draftFor(tkey(target));
    if (!had) { upsert({...target, note: '', verdict: v}); return; }
    const nv = had.verdict === v ? null : v;
    if (!nv && !had.note) remove(had.id); else upsert({...had, verdict: nv});
  }
  const cardTarget = c => ({...base('card'), card: c.dataset.pnCard, label: c.dataset.pnLabel || c.dataset.pnCard});
  const imgTarget = img => ({...base('image'), image: img.dataset.pnId, label: img.dataset.pnLabel || img.dataset.pnId, whole: true});
  function base(kind) { return {id: newId(), kind, page: PAGE, round: ROUND, createdAt: Date.now(), reply: null, verdict: null}; }

  /* text: select (mouse or touch), then "Note this" */
  let selT = null;
  document.addEventListener('selectionchange', () => { clearTimeout(selT); selT = setTimeout(() => { const s = getSelection(); if (s && !s.isCollapsed && !(s.anchorNode?.parentElement?.closest('.pn-ui'))) offerSel(); }, 350); });
  document.addEventListener('mouseup', e => {
    if ((e.target.closest && e.target.closest('.pn-ui')) || marking) return;
    offerSel();
  });
  function offerSel() {
    setTimeout(() => {
      const s = getSelection(), t = s && s.toString().replace(/\s+/g, ' ').trim();
      const b = $('pnSel');
      if (!t || t.length < 3) { b.style.display = 'none'; return; }
      const r = s.getRangeAt(0).getBoundingClientRect();
      b.style.left = (r.right + scrollX - 60) + 'px'; b.style.top = (r.bottom + scrollY + 6) + 'px'; b.style.display = 'block';
      const q = {...base('text'), quote: t, section: sectionOf(s.anchorNode)};
      b.onclick = () => { b.style.display = 'none'; editor(q, true); getSelection().removeAllRanges(); };
    }, 10);
  }
  /* tap a paragraph, a caption or a table row: its note box opens (a tap on a picture keeps the page's own action) */
  document.addEventListener('click', e => {
    if (marking || e.target.closest('.pn-ui,a,button,input,textarea,select,label,img,video,iframe')) return;
    const s = getSelection(); if (s && !s.isCollapsed && s.toString().trim()) return;
    const c = e.target.closest('[data-pn-card]'); if (!c) return;
    if (c.tagName === 'FIGURE' && !e.target.closest('figcaption')) return;
    e.preventDefault(); e.stopPropagation(); editor(cardTarget(c), true);
  }, true);

  /* pictures: in marking mode, click for a spot, drag for a box (kept as fractions of the picture) */
  $('pnMark').onclick = () => { marking = !marking; $('pnMark').classList.toggle('on', marking); document.body.classList.toggle('pn-marking', marking); $('pnMark').textContent = marking ? 'Marking: click or drag on a picture' : 'Mark a picture'; };
  let drag = null;
  document.addEventListener('pointerdown', e => {
    if (!marking) return; const img = e.target.closest('img[data-pn-id]'); if (!img) return;
    e.preventDefault(); const r = img.getBoundingClientRect();
    drag = {img, x0: (e.clientX - r.left) / r.width, y0: (e.clientY - r.top) / r.height, box: document.createElement('div')};
    drag.box.className = 'pn-box pn-ui'; $('pnLayer').appendChild(drag.box);
  }, true);
  document.addEventListener('pointermove', e => {
    if (!drag) return; const r = drag.img.getBoundingClientRect();
    const x = Math.min(Math.max((e.clientX - r.left) / r.width, 0), 1), y = Math.min(Math.max((e.clientY - r.top) / r.height, 0), 1);
    drag.x1 = x; drag.y1 = y; place(drag.box, drag.img, Math.min(drag.x0, x), Math.min(drag.y0, y), Math.abs(x - drag.x0), Math.abs(y - drag.y0));
  });
  document.addEventListener('pointerup', () => {
    if (!drag) return; const d = drag; drag = null; d.box.remove();
    let x = d.x0, y = d.y0, w = 0, h = 0;
    if (d.x1 !== undefined && (Math.abs(d.x1 - d.x0) > .01 || Math.abs(d.y1 - d.y0) > .01)) { x = Math.min(d.x0, d.x1); y = Math.min(d.y0, d.y1); w = Math.abs(d.x1 - d.x0); h = Math.abs(d.y1 - d.y0); }
    const r4 = v => Math.round(v * 10000) / 10000;
    editor({...base('image'), image: d.img.dataset.pnId, label: d.img.dataset.pnLabel || d.img.dataset.pnId, x: r4(x), y: r4(y), w: r4(w), h: r4(h)}, true);
  });
  document.addEventListener('click', e => { if (marking && e.target.closest('img[data-pn-id]')) { e.preventDefault(); e.stopPropagation(); } }, true);

  function place(el, img, x, y, w, h) {
    const r = img.getBoundingClientRect();
    el.style.left = (r.left + scrollX + x * r.width) + 'px'; el.style.top = (r.top + scrollY + y * r.height) + 'px';
    if (w !== undefined) { el.style.width = (w * r.width) + 'px'; el.style.height = (h * r.height) + 'px'; }
  }

  /* --- render: pins, boxes, highlights, card buttons, the side list --- */
  function all() {
    const sub = []; for (const b of batches) for (const n of (b.notes || [])) sub.push({...n, _batch: b});
    return {d: drafts, s: sub};
  }
  function render() {
    const {d, s} = all(); $('pnCount').textContent = d.length; $('pnCount').style.display = d.length ? '' : 'none';
    const layer = $('pnLayer'); layer.innerHTML = '';
    const hd = [], hs = [];
    [...d.map(n => [n, false]), ...s.map(n => [n, true])].forEach(([n, isSub], i) => {
      if (!isSub && !n.note && tkey(n)) return;  /* a bare thumb shows on its thing's buttons, not as a pin */
      const num = (n.verdict === 'up' ? UP : n.verdict === 'down' ? DOWN : '') + (isSub ? '✓' : String(d.indexOf(n) + 1));
      let pin = document.createElement('div'); pin.className = 'pn-pin pn-ui' + (isSub ? ' sub' : ''); pin.innerHTML = num; pin.title = (vword(n.verdict) + ' ' + (n.note || '')).trim();
      pin.onclick = () => isSub ? openSide() : editor(n, false);
      if (n.kind === 'text') { const r = findRange(n); if (!r) return; (isSub ? hs : hd).push(r); const rr = r.getBoundingClientRect(); pin.style.left = (rr.right + scrollX + 2) + 'px'; pin.style.top = (rr.top + scrollY - 12) + 'px'; }
      else if (n.kind === 'image') { const img = imgById(n.image); if (!img) return;
        if (n.w) { const bx = document.createElement('div'); bx.className = 'pn-box pn-ui' + (isSub ? ' sub' : ''); place(bx, img, n.x, n.y, n.w, n.h); layer.appendChild(bx); }
        place(pin, img, n.x + (n.w || 0), n.y); pin.style.marginLeft = '-11px'; pin.style.marginTop = '-11px'; }
      else if (n.kind === 'card') { const c = cardById(n.card); if (!c) return; const r = c.getBoundingClientRect(); pin.style.left = (r.left + scrollX + 4) + 'px'; pin.style.top = (r.top + scrollY + 4) + 'px'; }  /* the thumbs sit top right */
      layer.appendChild(pin);
    });
    if (window.CSS && CSS.highlights && window.Highlight) { CSS.highlights.set('pn-draft', new Highlight(...hd)); CSS.highlights.set('pn-sub', new Highlight(...hs)); }
    /* thumbs and a note button on every card (inside it, so they scroll with it) and every picture outside a card */
    const tb = (target, el) => {
      const cur = draftFor(tkey(target)), v = cur?.verdict;
      const w = el || document.createElement('span'); w.className = 'pn-tb pn-ui';
      w.innerHTML = `<button data-v="up" class="${v === 'up' ? 'up' : ''}" title="I like this">${UP}</button><button data-v="down" class="${v === 'down' ? 'down' : ''}" title="I do not like this">${DOWN}</button><button data-v="note" title="Write a note">${cur?.note ? '✎•' : '✎'}</button>`;
      w.onclick = e => { e.preventDefault(); e.stopPropagation(); const k = e.target.closest('button')?.dataset.v; if (!k) return; k === 'note' ? editor(target, true) : thumb(target, k); };
      return w;
    };
    document.querySelectorAll('[data-pn-card]:not([data-pn-kind=p])').forEach(c => {
      const host = c.tagName === 'TR' ? (c.cells[c.cells.length - 1] || c) : c;
      const old = [...host.children].find(x => x.classList.contains('pn-tb'));
      host.appendChild(tb(cardTarget(c), old));
    });
    document.querySelectorAll('img[data-pn-id]').forEach(img => {
      if (img.closest('[data-pn-card]:not([data-pn-kind=p])')) return;
      const r = img.getBoundingClientRect(); if (!r.width) return;
      const w = tb(imgTarget(img)); w.classList.add('pn-lay-tb'); w.style.position = 'absolute';
      w.style.left = (r.right + scrollX - 140) + 'px'; w.style.top = (r.top + scrollY + 4) + 'px'; layer.appendChild(w);
    });
    if ($('pnSide').classList.contains('open')) openSide();
  }
  function where(n) { return n.kind === 'text' ? `“${n.quote.slice(0, 120)}”` : n.kind === 'image' ? (n.whole ? `Picture: ${n.label}` : `${n.w ? 'Box' : 'Spot'} on ${n.label}`) : `${n.label}`; }
  const vd = n => n.verdict ? `<span class="pn-vd ${n.verdict}">${n.verdict === 'up' ? UP : DOWN} ${vword(n.verdict)}</span> ` : '';
  function openSide() {
    const side = $('pnSide'); side.classList.add('open');
    const {d} = all();
    const past = batches.slice().sort((a, b) => (b.submittedAt || '').localeCompare(a.submittedAt || ''));
    side.innerHTML = `<div class="pn-row" style="justify-content:space-between"><b>Your notes on this page</b><button id="pnClose">Close</button></div>
      <div class="pn-status">${esc(statusText || (db ? '' : 'Connecting to your account…'))}</div>
      <h3>Not yet submitted (${d.length}${d.length ? `: ${d.filter(n => n.verdict === 'up').length} liked, ${d.filter(n => n.verdict === 'down').length} disliked` : ''})</h3>
      ${d.map((n, i) => `<div class="pn-item"><div class="pn-q">${i + 1}. ${vd(n)}${esc(where(n))}</div><textarea data-id="${esc(n.id)}">${esc(n.note)}</textarea>
        <div class="pn-row"><button data-go="${esc(n.id)}">Show</button><button data-del="${esc(n.id)}">Delete</button>${dreplies[n.id] ? `<div class="pn-r">${esc(dreplies[n.id])}</div>` : ''}</div></div>`).join('') || '<p>Nothing unsent. Press a thumb on a picture or card, tap a paragraph or caption, select words, or press Mark a picture.</p>'}
      ${d.length ? '<div class="pn-row"><button id="pnSubmit" style="background:#dba65e;font-weight:700">Submit batch</button></div><p class="pn-q">Nothing is acted on until you submit. Unsent notes stay with your account.</p>' : ''}
      <h3>Submitted</h3>
      ${past.map(b => `<div class="pn-q">Batch of ${esc((b.submittedAt || '').replace('T', ' ').slice(0, 16))} UTC, ${esc(b.status)}${b.reply ? ': ' + esc(b.reply) : ''}</div>` +
        (b.notes || []).map(n => `<div class="pn-item sub"><div class="pn-q">${vd(n)}${esc(where(n))}</div>${esc(n.note)}${n.reply ? `<div class="pn-r">${esc(n.reply)}</div>` : '<div class="pn-q">Not answered yet.</div>'}</div>`).join('')).join('') || '<p>None yet.</p>'}`;
    $('pnClose').onclick = () => side.classList.remove('open');
    side.querySelectorAll('textarea[data-id]').forEach(t => t.onchange = () => { const n = drafts.find(x => x.id === t.dataset.id); if (n && (t.value.trim() || n.verdict)) upsert({...n, note: t.value.trim()}); });
    side.querySelectorAll('[data-del]').forEach(b => b.onclick = () => remove(b.dataset.del));
    side.querySelectorAll('[data-go]').forEach(b => b.onclick = () => { const n = drafts.find(x => x.id === b.dataset.go); const el = n.kind === 'text' ? findRange(n)?.startContainer.parentElement : n.kind === 'image' ? imgById(n.image) : cardById(n.card); $('pnSide').classList.remove('open'); el?.scrollIntoView({block: 'center'}); });
    const sb = $('pnSubmit'); if (sb) sb.onclick = submit;
  }
  $('pnOpen').onclick = () => $('pnSide').classList.contains('open') ? $('pnSide').classList.remove('open') : openSide();

  async function submit() {
    if (!db) { setStatus('Cannot submit: the page is not connected to your account. Your notes are kept.'); openSide(); return; }
    const id = 'b' + Date.now().toString(36), sent = drafts.map(n => n.id);
    try {
      await db.collection('batches').doc(id).set({status: 'submitted', submittedAt: new Date().toISOString(), page: PAGE, round: ROUND, by: uid,
        notes: drafts.map(({_batch, ...n}) => ({...n, verdict: n.verdict || null, reply: null}))});
      const now = Date.now();
      for (const i of sent) { gone[i] = now; try { await db.collection('drafts').doc(i).set({page: PAGE, by: uid, updatedAt: now, deleted: true}); } catch (e) {} }
      drafts = []; saveLocal(); setStatus('Batch submitted'); render(); openSide();
    } catch (e) { setStatus('Submit failed; your notes are kept. Try again.'); openSide(); }
  }

  addEventListener('resize', () => render()); addEventListener('load', () => render());
  addEventListener('pn-refresh', () => render());  /* a page that fetches a section of pictures later says so */
  render();
  (async () => {
    try { db = window.claude ? await window.claude.use('db') : null; } catch (e) { db = null; }
    if (!db) { setStatus('Not connected to your account: notes are kept in this browser only'); return; }
    try { const u = await window.claude.use('user'); uid = u ? await u.id() : null; } catch (e) { uid = null; }
    sync();
    db.collection('batches').onSnapshot(s => { batches = s.docs.map(x => ({id: x.id, ...x.data()})).filter(b => b.page === PAGE); render(); }, () => {});
    db.collection('draftReplies').onSnapshot(s => { dreplies = Object.fromEntries(s.docs.map(x => [x.id, x.data().reply || ''])); render(); }, () => {});
    db.collection('drafts').onSnapshot(() => queueSync(), () => {});
  })();
})();
