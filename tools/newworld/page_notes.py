"""Page notes: let the owner leave notes on a design page and submit them as a batch, as he does on the story explorer.

  python3 -m tools.newworld.page_notes inject <in.html> <out.html> --page <key> --round <round>
      adds the notes widget (page_notes.js) to a page: a data-pn-id on every picture and a data-pn-card on every card
      (a <figure>, or a table row with a label), both derived from the page's own headings and labels so they stay the
      same when a later round is published; ids already on the page are kept.
  python3 -m tools.newworld.page_notes pages
      lists the pages that take notes (note_pages.json) and the one read that finds their submitted batches.

The notes live in the artifact's own database (collections drafts, batches, draftReplies), apart from the page's
html, so a republish never loses them. The pick-up and the answers follow the skill story-feedback."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
WIDGET = HERE / "page_notes.js"
REGISTRY = HERE / "note_pages.json"


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def _text(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def inject(html: str, page: str, round_: str, search: str = "") -> str:
    """The page with the widget, picture ids and card ids. Idempotent: a second run changes nothing."""
    if 'name="pn-page"' in html:
        return html
    heads = [(m.start(), slug(_text(m.group(2)))) for m in re.finditer(r"<(h1|h2)[^>]*>(.*?)</\1>", html, re.S)]

    def section(pos: int) -> str:
        s = "top"
        for at, name in heads:
            if at < pos:
                s = name
        return s

    out, last, seen, cards = [], 0, {}, {}
    # cards: each <figure> (its first picture names it) and each table row that has a .n label
    for m in re.finditer(r"<figure\b|<tr>(?=(?:(?!</tr>).)*?<div class=n>([^<]+)</div>)", html, re.S):
        out.append(html[last:m.start()])
        if m.group(0).startswith("<figure"):
            end = html.find("</figure>", m.end())
            rest = re.sub(r'src="data:[^"]*"', '', html[m.end():end if end > 0 else m.end() + 4000])
            idm = re.search(r'data-pn-id="([^"]+)"', rest)
            cap = re.search(r"<figcaption>(.*?)</figcaption>", rest, re.S)
            label = _text(cap.group(1))[:80] if cap else "figure"
            cid = idm.group(1) if idm else f"{section(m.start())}/{slug(label)}"
            cards[cid] = cards.get(cid, 0) + 1
            cid = cid if cards[cid] == 1 else f"{cid}-{cards[cid]}"
            out.append(f'<figure data-pn-card="{cid}" data-pn-label="{label.replace(chr(34), "")}"')
        else:
            label = m.group(1).strip()
            out.append(f'<tr data-pn-card="row/{slug(label)}" data-pn-label="{label}">')
        last = m.end()
    out.append(html[last:])
    html = "".join(out)

    # pictures: keep an id already given; else section, nearest label, and its place among the pictures there
    out, last = [], 0
    for m in re.finditer(r"<img\b([^>]*)>", html):
        out.append(html[last:m.start()])
        attrs = m.group(1)
        if "data-pn-id" in attrs:
            out.append(m.group(0))
        else:
            before = html[max(0, m.start() - 3000):m.start()]
            card = re.findall(r'data-pn-card="([^"]+)"', before)
            key = card[-1] if card else section(m.start())
            seen[key] = seen.get(key, 0) + 1
            out.append(f'<img data-pn-id="{key}#{seen[key]}" data-pn-label="{key} picture {seen[key]}"{attrs}>')
        last = m.end()
    out.append(html[last:])
    html = "".join(out)

    meta = f'<meta name="pn-page" content="{page}"><meta name="pn-round" content="{round_}">'
    if search and 'name="claude:search"' not in html:
        meta += f'<meta name="claude:search" content="{search.replace(chr(34), "")}">'
    m = re.search(r"<head[^>]*>", html)
    html = html[:m.end()] + meta + html[m.end():] if m else meta + html
    widget = WIDGET.read_text().replace("</script", "<\\/script")
    at = html.rfind("</body>")
    at = at if at >= 0 else len(html)
    return html[:at] + f"<script>{widget}</script>" + html[at:]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="page_notes")
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("inject")
    i.add_argument("src"), i.add_argument("dst"), i.add_argument("--page", required=True), i.add_argument("--round", default=""), i.add_argument("--search", default="")
    sub.add_parser("pages")
    a = ap.parse_args(argv)
    if a.cmd == "inject":
        Path(a.dst).write_text(inject(Path(a.src).read_text(), a.page, a.round, a.search))
        return 0
    reg = json.loads(REGISTRY.read_text())
    print("Pages that take the owner's notes. For each, read the waiting batches with the artifacts database tool:")
    for p in reg["pages"]:
        print(f"- {p['name']} ({p['page']}): slug {p['slug']}  ->  db_query slug={p['slug']} collection=batches "
              f"where status == submitted  (answer by story-feedback)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
