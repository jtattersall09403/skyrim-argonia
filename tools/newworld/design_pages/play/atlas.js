/* The finished dungeon designs in the Atlas: the list of them, the line on a place's own entry, and a design opened over the Atlas.
   This file ends list.js (dungeon_pages.py), which is all that the Atlas loads. The rest is fetched when somebody opens a design.
   A design is drawn inside a shadow root, so that neither page's styles reach the other. */
(function () {
"use strict";
const L = window.PAPER_DUNGEONS, BASE = "designs/", esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
let box = null, home = null, ready = null, from = null;
const css = (to, href) => new Promise((ok, no) => { const e = document.createElement("link"); e.rel = "stylesheet"; e.href = href; e.onload = ok; e.onerror = no; to.append(e); });
const script = src => new Promise((ok, no) => { const e = document.createElement("script"); e.src = BASE + src + window.PAPER_V; e.onload = ok; e.onerror = () => { e.remove(); no(); }; document.head.append(e); });
function make() {
  box = document.createElement("div"); box.id = "design-box"; box.setAttribute("role", "dialog"); box.setAttribute("aria-modal", "true"); box.setAttribute("aria-label", "A dungeon's design");
  box.style.cssText = "position:fixed;inset:0;z-index:55;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left);overflow:hidden";
  const s = box.attachShadow({ mode: "open" }), fix = document.createElement("style"); fix.textContent = ":host #play{display:block;height:100%}:host #play .dg{height:100%}.wait{padding:24px}.dg nav .back{position:sticky;left:0;z-index:1;background:var(--sky)}";
  home = document.createElement("div"); home.id = "play"; s.append(fix, home); document.body.append(box); window.PAPER_ROOT = home; window.PAPER_BASE = BASE;
  addEventListener("keydown", e => { if (e.key === "Escape" && !box.hidden && !home.querySelector(".p3")) close(); });      // in a 3D room Escape only lets go of the mouse
}
const others = on => { for (const e of document.body.children) if (e !== box && !/^(SCRIPT|STYLE|LINK)$/.test(e.tagName)) e.inert = on; };
function close() { if (window.DungeonView) window.DungeonView.close(); home.innerHTML = ""; box.hidden = true; others(false); if (from && from.isConnected) from.focus(); }
const wait = t => { home.innerHTML = `<div class="wait"><p role="status">${t}</p><button>Back to the Atlas</button></div>`; const b = home.querySelector("button"); b.onclick = close; b.focus(); };
async function open(place) {
  const d = L.find(x => x.place === place); if (!d) return;
  if (!box) make(); from = document.activeElement; box.hidden = false; box.dataset.theme = document.documentElement.dataset.theme || ""; others(true); wait("Loading the design");
  const mine = open.n = (open.n || 0) + 1;
  try {
    ready = ready || (async () => { const s = box.shadowRoot; css(document.head, window.PAPER_FONTS).catch(() => { }); await Promise.all([css(s, BASE + "base.css" + window.PAPER_V), css(s, BASE + "view.css" + window.PAPER_V)]); for (const f of ["bands.js", "core.js", "view.js"]) await script(f); })();
    await ready;
  } catch (e) { ready = null; if (!box.hidden) wait("The design didn't load. Close it and open it again."); return; }
  if (box.hidden || mine !== open.n) return;
  window.DungeonView.open({ only: d.id, back: close, backWords: "Back to the Atlas", notes: false }); home.querySelector("[data-a=home]").focus();
}
window.DungeonDesigns = {
  open,
  /* the button on the Atlas's first page, and the list behind it */
  chip: L.length ? `<button class="chip" data-designs>Designed dungeons: a map and a page for each</button>` : "",
  list: name => `<h2>Designed dungeons</h2><p>These are the dungeons whose designs are finished. Each one opens on its own page, with a map that you can look round floor by floor.</p>${L.map(d => `<div class="note"><h3>${esc(name(d.place))}</h3><p>${esc(d.kind)} dungeon. ${esc(d.length)}.</p><p>${esc(d.status)}</p><p class="pm-line"><button class="pm-open" data-design="${esc(d.place)}">Open the design</button><button class="chip" data-place="${esc(d.place)}">See the place</button></p></div>`).join("")}`,
  /* the line on a place's own entry */
  at: place => { const d = L.find(x => x.place === place); return d ? `<p class="pm-line"><button class="pm-open" data-design="${esc(place)}">Open the dungeon's design</button><span>${esc(d.status)}</span></p>` : ""; },
};
const link = () => { const m = /(?:^#|&)design=([^&]+)/.exec(location.hash); if (m) open(decodeURIComponent(m[1])); };   // #design=<place id> opens it
addEventListener("hashchange", link); if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", link); else link();
})();
