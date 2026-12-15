"""The kit trials page: the archive of the stopped kit trials, with the references, taking the owner's thumbs and notes.

  python3 -m tools.newworld.design_pages.kit_trials [--live <index.html>] [--out <dir>]

The archive part is the page as published (its first builder was a scratch script, lost): read once from the artifact
with read_file into ~/.argonia/state/kit-trials/page/live-index.html, and its 493 trial stills stay on the artifact
under i/. This builder replaces the page's references with: the owner's own twelve first, at full size, then the
gathered pictures under the building kinds we mean to make, then game art, concept art and photographs under the kinds of
place we have, then southern Morrowind (the Telvanni, the giant mushrooms, the Bitter Coast); Moebius and
Beyond Skyrim: Argonia stay. The pictures are reference only and never enter the repo: they are read from
~/.argonia/state/kit-trials/refs, written beside the page as r/<file>.jpg, and listed with source, author and licence
in kit_trials_refs.json. The building styles by region (stylesdb.page_data(), read from the one style table) go first, one
card per region. The notes widget goes on last (page_notes inject, page kit-trials).

An artifact holds at most 512 files, so the gathered references and the made kit's sections are packed: each such
section's pictures go into one file, f/<section>.html (the pictures inside as data, at most about 100 a file), fetched
when the reader nears it; the widget is told to draw its thumbs again once a section arrives. The packed trial stills
are read from ~/.argonia/state/kit-trials/page/i (copied from the artifact). `main` writes publish.json beside the
out folder: the files to send and the artifact files to remove, for publish_files in patch mode."""
from __future__ import annotations

import argparse
import html as H
import json
import re
from pathlib import Path

from tools.newworld import page_notes, stylesdb

HERE = Path(__file__).parent
STATE = Path.home() / ".argonia/state/kit-trials"
REFS = STATE / "refs"
MANIFEST = HERE / "kit_trials_refs.json"
ROUND = "r1"
PACKED_TRIALS = ("kit-pieces", "kit-dressed", "kit-bare", "kit-crops")
TRIAL_STILLS = STATE / "page/i"
LOADER = """<script>{const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;const g=e.target;io.unobserve(g);
fetch(g.dataset.frag).then(r=>r.text()).then(t=>{g.innerHTML=t;dispatchEvent(new Event('pn-refresh'))}).catch(()=>{g.textContent='These pictures did not load: reload the page.'})}),{rootMargin:'1500px 0px'});
document.querySelectorAll('[data-frag]').forEach(g=>io.observe(g))}</script>"""
LIGHTBOX_OLD = "document.querySelectorAll('figure').forEach(f=>f.addEventListener('click',()=>{set=[...f.parentNode.children];ix=set.indexOf(f);show();lb.classList.add('o')}));"
LIGHTBOX_NEW = "document.addEventListener('click',e=>{const f=e.target.closest('main figure');if(!f)return;set=[...f.parentNode.children];ix=set.indexOf(f);show();lb.classList.add('o')});"
SEARCH = ("A picture archive of building trials for a game: stone houses assembled from mod pieces and from a kit of "
          "our own, with reference pictures of Mesoamerican temples, towns and stilt villages, concept art and every "
          "round of stills. Each picture and paragraph takes a thumb up or down and a note, sent in one batch.")


def _jpg(src: Path, dst: Path, side: int = 1600) -> None:
    from PIL import Image
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    im.thumbnail((side, side))
    im.save(dst, "JPEG", quality=82, optimize=True)


def _fig(rel: str, r: dict, full: bool = False) -> str:
    cap = f"<b>{H.escape(r['title'])}</b> {H.escape(r.get('why', ''))}"
    src = [H.escape(r.get("author") or "")]
    if r.get("licence"):
        src.append(H.escape(r["licence"]))
    if r.get("source_url"):
        src.append(f'<a href="{H.escape(r["source_url"])}">source</a>')
    cap += f' <span class="src">{" · ".join(s for s in src if s)}</span>'
    return (f'<figure{" class=full" if full else ""}><img loading="lazy" src="{rel}" alt="{H.escape(r["title"])}">'
            f"<figcaption>{cap}</figcaption></figure>")


def _section(sid: str, title: str, intro: str, figs: list[str], full: bool = False) -> str:
    return (f'<section id="{sid}"><h2>{H.escape(title)}</h2><p class="i">{H.escape(intro)}</p>'
            f'<div class="grid{" one" if full else ""}">{"".join(figs)}</div></section>')


def _pack(page: str, out: Path, sids: list[str]) -> tuple[str, list[str]]:
    """Move each named section's pictures into f/<sid>.html with the pictures inside; the page keeps an empty grid."""
    import base64
    made = []
    for sid in sids:
        m = re.search(rf'(<section id="{re.escape(sid)}">.*?<div class="(grid[^"]*)">)(.*?)(</div></section>)', page, re.S)
        if not m:
            continue

        def data(mm):
            src = mm.group(1)
            f = (TRIAL_STILLS / src[2:]) if src.startswith("i/") else (out / src)
            return 'src="data:image/jpeg;base64,' + base64.b64encode(f.read_bytes()).decode() + '"'
        frag = re.sub(r'src="((?:i|r)/[^"]+)"', data, m.group(3))
        (out / "f").mkdir(exist_ok=True)
        (out / f"f/{sid}.html").write_text(frag)
        made.append(f"f/{sid}.html")
        page = page[:m.start()] + m.group(1)[:-1] + f' data-frag="f/{sid}.html">' + m.group(4) + page[m.end():]
    return page, made




def _grounding(st: dict) -> str:
    """Where a style comes from, in plain words: the owner's own words quoted, the lore, or our reading."""
    g = st.get("grounding")
    if g == "OWNER":
        q = re.search(r'"([^"]+)"', st.get("source") or "")
        return "The owner's own words" + (f": \u201c{H.escape(q.group(1))}\u201d" if q else ".")
    if g == "LORE":
        return "From the lore."
    return "Our reading of the records, not yet the owner's ruling."


def _style(st: dict) -> str:
    parts = [st.get("form"), st.get("builds"), ("Built of " + st["materials"][0].lower() + st["materials"][1:])
             if st.get("materials") else None, ("After: " + st["reference"]) if st.get("reference") else None]
    return " ".join(H.escape(x.rstrip(".") + ".") for x in parts if x)


def _regions(data: dict | None, first_gallery: str) -> tuple[str, str]:
    """The building styles by region (stylesdb.page_data()): one card each (thumbs and a note), opening to the
    region's style and where it comes from, then each people's style where it differs from the region's. A region
    with pictures or kit trials links down to them; every other says it has none yet."""
    if not data:
        return "", ""
    regs = data["regions"]
    cards = []
    for r in regs:
        name = H.escape(r.get("name") or r["id"])
        st = r.get("style") or {}
        cults = r.get("cultures") or []
        peoples = ", ".join(H.escape(c["name"]) for c in cults)
        kinds = ", ".join(f'{H.escape(k["label"])} {k["count"]}' for k in r.get("place_kinds") or [])
        kits = ", ".join(H.escape(k.replace("-", " ")) for k in r.get("kits_held") or [])
        own = []
        for c in cults:
            cs = c.get("style") or {}
            if cs and cs.get("form") != st.get("form"):
                own.append(f'<div class="rg-c"><b>{H.escape(c["name"])}</b> ({c.get("places", 0)} places): {_style(cs)}'
                           f' <i>{_grounding(cs)}</i></div>')
        places = [f'<div class="rg-o" data-pn-card="place/{H.escape(o["id"])}" data-pn-label="Place: '
                  f'{H.escape(o["name"])}"><b>{H.escape(o["name"])}</b> ({H.escape(o.get("kind") or "place")}): '
                  f'{_style(o["style"])} <i>{_grounding(o["style"])}</i></div>' for o in r.get("own_places") or []]
        has = r.get("pictures") or r.get("concept_art") or r.get("kit_trials")
        if has:
            tag = '<span class="rg-has">pictures and kit trials below</span>'
            more = (f'<div class="rg-l">See <a href="#ref-owner">the owner\'s references</a>, <a href="#{first_gallery}">'
                    'the Mesoamerican galleries</a> and <a href="#kit-pieces">the kit trials</a>.</div>')
        else:
            tag = '<span class="rg-none">no pictures yet</span>'
            more = '<div class="rg-l">No pictures, concept art or kits for this region yet.</div>'
        cards.append(
            f'<details class="rg" data-pn-card="region/{H.escape(r["id"])}" data-pn-label="Region: {name}">'
            f'<summary><b>{name}</b> {tag}<span class="rg-p">{peoples or "no settled people"}</span></summary>'
            f'<div class="rg-s">{_style(st)} <i>{_grounding(st)}</i></div>'
            + (f'<div class="rg-k">Peoples who build their own way here:</div>{"".join(own)}' if own else "")
            + (f'<div class="rg-k">Places that build their own way:</div>{"".join(places)}' if places else "")
            + f'<div class="rg-k">Places: {r.get("places", 0)} ({kinds or "none"})</div>'
            f'<div class="rg-k">Building sets we hold for it: {kits or "none"}</div>{more}</details>')
    named = [H.escape(r["name"]) for r in regs if r.get("pictures") or r.get("concept_art") or r.get("kit_trials")]
    sec = ('<section id="regions"><h2>Building styles by region</h2><p class="i">Each of the province\'s regions, with the '
           'peoples who live there and how they build. Open a region to read its style and where it comes from. '
           + (f"Pictures and kit trials so far: {', '.join(named)}." if named else "No region has pictures or kits yet.")
           + '</p><div class="rgs">' + "".join(cards) + "</div></section>")
    return sec, f'<a href="#regions">Building styles by region <span>{len(regs)}</span></a>'


REGION_CSS = (".rgs{display:grid;gap:6px}.rg{border:1px solid #8884;border-radius:6px;padding:6px 10px}"
              ".rg summary{cursor:pointer;padding-right:96px}.rg summary b{color:var(--tx)}.rg-p{display:block;font-size:12px;opacity:.8}"
              ".rg-has{font-size:12px;color:#5fae6b;margin-left:6px}.rg-none{font-size:12px;opacity:.6;margin-left:6px}"
              ".rg-o{font-size:13px;margin:4px 0 4px 12px;padding:44px 8px 4px 8px;border-left:2px solid #8886}"
              ".rg-s{margin:6px 0}.rg-k,.rg-l{font-size:13px;margin:3px 0}.rg-c{font-size:13px;margin:3px 0 3px 12px}")


def build(live: str, out: Path, regions: dict | None = None) -> str:
    m = json.loads(MANIFEST.read_text())
    secs, nav = [], []

    def add(sid, title, intro, items, full=False):
        figs = []
        for r in items:
            rel = "r/" + re.sub(r"\.[a-z]+$", ".jpg", r["file"])
            _jpg(REFS / r["file"], out / rel, 2000 if full else 1600)
            figs.append(_fig(rel, r, full))
        secs.append(_section(sid, title, intro, figs, full))
        nav.append(f'<a href="#{sid}">{H.escape(title)} <span>{len(items)}</span></a>')

    add("ref-owner", "The owner's references", "The twelve pictures the owner chose: they set the direction, and "
        "everything gathered below is sorted under the same kinds of building.", m["owner"], full=True)
    for h in m["headings"]:
        items = [r for r in m["gathered"] if r["heading"] == h["slug"]]
        if items:
            add("ref-" + h["slug"], h["title"], h["intro"], items)

    page = live
    # the old Morrowind references go; the new sections go before Moebius
    page = re.sub(r'<section id="ref-morrowind">.*?</section>', "", page, flags=re.S)
    page = re.sub(r'<a href="#ref-morrowind">.*?</a>', "", page, flags=re.S)
    at = page.index('<section id="ref-moebius">')
    page = page[:at] + "".join(secs) + page[at:]
    at = page.index('<a href="#ref-moebius">')
    page = page[:at] + "".join(nav) + page[at:]
    first = next((h["slug"] for h in m["headings"] if any(r["heading"] == h["slug"] for r in m["gathered"])), "ref-owner")
    rsec, rnav = _regions(regions, "ref-" + first)
    if rsec:
        at = page.index('<section id="ref-owner">')
        page = page[:at] + rsec + page[at:]
        at = page.index('<a href="#ref-owner">')
        page = page[:at] + rnav + page[at:]
    page = re.sub(r'<meta name="claude:search" content="[^"]*">', f'<meta name="claude:search" content="{SEARCH}">', page)
    n = page.count("<img")
    page = re.sub(r"(Stopped 15 December 2026, unfinished\. )\d+ pictures\. Click any picture to open it large",
                  rf"\g<1>{n} pictures. Press a thumb to like or dislike a picture, tap a caption or a paragraph for a "
                  "note, and send them all with Submit batch (Notes, bottom right). Click a picture to open it large",
                  page)
    page = page.replace("</style>", ".grid.one{grid-template-columns:minmax(0,1fr)}.grid.one img{aspect-ratio:auto;"
                        "object-fit:contain;max-height:90vh}figcaption b{color:var(--tx);font-weight:600}"
                        "figcaption .src{display:block;margin-top:2px;font-size:11px}figcaption a{color:var(--ac)}"
                        "" + REGION_CSS + "</style>", 1)
    page = page.replace(LIGHTBOX_OLD, LIGHTBOX_NEW)
    page = page_notes.inject(page, "kit-trials", ROUND, "")
    gathered = ["ref-" + h["slug"] for h in m["headings"] if any(r["heading"] == h["slug"] for r in m["gathered"])]
    page, _ = _pack(page, out, gathered + list(PACKED_TRIALS))
    at = page.rfind("</body>")
    return page[:at] + LOADER + page[at:]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit_trials")
    ap.add_argument("--live", default=str(STATE / "page/live-index.html"))
    ap.add_argument("--out", default=str(STATE / "page/out"))
    ap.add_argument("--no-regions", action="store_true", help="leave out the building styles by region")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    live = Path(a.live).read_text()
    (out / "index.html").write_text(build(live, out, None if a.no_regions else stylesdb.page_data()))
    packed = set()
    for sid in PACKED_TRIALS:
        sec = re.search(rf'<section id="{sid}">(.*?)</section>', live, re.S)
        packed |= set(re.findall(r'src="(i/[^"]+)"', sec.group(1))) if sec else set()
    send = ["index.html"] + sorted(str(p.relative_to(out)) for p in (out / "f").glob("*.html"))
    pub = {"files": [{"as": f, "path": str(out / f)} for f in send], "remove": sorted(packed)}
    (out.parent / "publish.json").write_text(json.dumps(pub, indent=1))
    big = max((out / f).stat().st_size for f in send)
    print(f"{out}: send {len(send)} files ({sum((out / f).stat().st_size for f in send) // 1024} KB, largest {big // 1024} KB), "
          f"remove {len(packed)}; {out.parent / 'publish.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
