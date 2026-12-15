"""The kit trials page: the archive of the stopped kit trials, with the references, taking the owner's thumbs and notes.

  python3 -m tools.newworld.design_pages.kit_trials [--live <index.html>] [--out <dir>]

The archive part is the page as published (its first builder was a scratch script, lost): read once from the artifact
with read_file into ~/.argonia/state/kit-trials/page/live-index.html, and its 493 trial stills stay on the artifact
under i/. This builder replaces the page's references with: the owner's own twelve first, at full size, then the
gathered pictures under the building kinds we mean to make, then Morrowind's swamp and mushroom places; Moebius and
Beyond Skyrim: Argonia stay. The pictures are reference only and never enter the repo: they are read from
~/.argonia/state/kit-trials/refs, written beside the page as r/<file>.jpg, and listed with source, author and licence
in kit_trials_refs.json. The notes widget goes on last (page_notes inject, page kit-trials). The lead publishes the
out folder with publish_files in patch mode: index.html and every r/ file; i/ and ruin.html are kept."""
from __future__ import annotations

import argparse
import html as H
import json
import re
from pathlib import Path

from tools.newworld import page_notes

HERE = Path(__file__).parent
STATE = Path.home() / ".argonia/state/kit-trials"
REFS = STATE / "refs"
MANIFEST = HERE / "kit_trials_refs.json"
ROUND = "r1"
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


def build(live: str, out: Path) -> str:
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
    page = re.sub(r'<meta name="claude:search" content="[^"]*">', f'<meta name="claude:search" content="{SEARCH}">', page)
    n = page.count("<img")
    page = re.sub(r"(Stopped 15 December 2026, unfinished\. )\d+ pictures\. Click any picture to open it large",
                  rf"\g<1>{n} pictures. Press a thumb to like or dislike a picture, tap a caption or a paragraph for a "
                  "note, and send them all with Submit batch (Notes, bottom right). Click a picture to open it large",
                  page)
    page = page.replace("</style>", ".grid.one{grid-template-columns:minmax(0,1fr)}.grid.one img{aspect-ratio:auto;"
                        "object-fit:contain;max-height:90vh}figcaption b{color:var(--tx);font-weight:600}"
                        "figcaption .src{display:block;margin-top:2px;font-size:11px}figcaption a{color:var(--ac)}"
                        "</style>", 1)
    return page_notes.inject(page, "kit-trials", ROUND, "")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit_trials")
    ap.add_argument("--live", default=str(STATE / "page/live-index.html"))
    ap.add_argument("--out", default=str(STATE / "page/out"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(build(Path(a.live).read_text(), out))
    files = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    print(f"{out}: {len(files)} files, {sum((out / f).stat().st_size for f in files) // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
