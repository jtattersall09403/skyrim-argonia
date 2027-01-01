"""Page notes: let the owner leave notes on a design page and submit them as a batch, as he does on the story explorer.

  python3 -m tools.newworld.page_notes inject <in.html> <out.html> --page <key> --round <round>
      adds the notes widget (page_notes.js) to a page: a data-pn-id on every picture and a data-pn-card on every card
      (a <figure>, a table row with a label, a paragraph with words), each taking thumbs up or down and notes, derived from the page's own headings and labels so they stay the
      same when a later round is published; ids already on the page are kept.
  python3 -m tools.newworld.page_notes pages
      lists the pages that take notes (the story explorer, its Dialogue page among it, and note_pages.json) and the one
      read that finds their submitted batches.
  python3 -m tools.newworld.page_notes show <batch.json> [--root <tree>]
      prints each note of a batch (a db_query answer saved to a file, one batch or a list of them), with its verdict
      (up: he likes it, keep it and do more like it; down: he does not like it; none: words only): for a note made on
      the Dialogue page, the speaker, place, quest, prompt, row, the words selected with their offsets, the whole answer
      as it stood, the store file and line, and whether that row's text has changed since.

The notes live in the artifact's own database (collections drafts, batches, draftReplies), apart from the page's
html, so a republish never loses them. The pick-up and the answers follow the skill story-feedback; the page itself is design-pages'."""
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

    # paragraphs with words: a card each, named by section and first words, tapped to take a note
    out, last = [], 0
    for m in re.finditer(r"<p\b([^>]*)>(.*?)</p>", html, re.S):
        words = _text(m.group(2))
        if "data-pn-card" in m.group(1) or len(words) < 3:
            continue
        out.append(html[last:m.start()])
        cid = f"{section(m.start())}/p-{slug(words)[:32].strip('-')}"
        cards[cid] = cards.get(cid, 0) + 1
        cid = cid if cards[cid] == 1 else f"{cid}-{cards[cid]}"
        label = words[:80].replace('"', "")
        out.append(f'<p data-pn-card="{cid}" data-pn-kind="p" data-pn-label="{label}"{m.group(1)}>{m.group(2)}</p>')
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


def _batches(d) -> list[dict]:
    if isinstance(d, list):
        return [b for x in d for b in _batches(x)]
    if isinstance(d, dict) and "notes" in d:
        return [d]
    if isinstance(d, dict):
        for k in ("docs", "results", "documents", "items"):
            if k in d:
                return [{**(x.get("data") or x), "id": x.get("id")} for x in d[k]]
    return []


def show(d, root: Path) -> str:
    """Each note in plain lines; a Dialogue note with its whole context and a check of the row against the tree."""
    import sys
    sys.path.insert(0, str(root))
    from tools.dialogue_review.store import read_text
    out = []
    for b in _batches(d):
        out.append(f"batch {b.get('id', '?')}  status {b.get('status')}  submitted {b.get('submittedAt', '?')}  "
                   f"data {b.get('dataVersion', '?')}  {len(b.get('notes') or [])} notes")
        for n in b.get("notes") or []:
            dl = n.get("dl")
            v = n.get("verdict")
            out.append(f"- [{n.get('kind', 'text')}] {('THUMB ' + v.upper() + ' ') if v else ''}{n.get('note') or ''}")
            if not dl:
                at = n.get("card") or n.get("image") or n.get("section")
                out.append(f"    on {n.get('label')} ({at})" + (f"  quote: {n.get('quote', '')[:200]}" if n.get("quote") else "")
                           + (f"  field {n['field']} block {n.get('block')}" if n.get("field") else ""))
                continue
            row = dl.get("row")
            out.append(f"    speaker {dl.get('speakerName')} ({dl.get('speaker')}), {dl.get('placeName')} ({dl.get('place')})"
                       + (f", quest {dl['quest']}" if dl.get("quest") else ""))
            out.append(f"    topic {dl.get('topic')}, prompt \"{dl.get('prompt')}\""
                       + (f", {dl['condition']}" if dl.get("condition") else ""))
            where = "the prompt" if row == "p" else f"line {row} of {len(dl.get('rows') or [])}" if row else "the whole answer"
            out.append(f"    on {where}; answer {dl.get('answer')}; store {dl.get('store')}; file {dl.get('file')}:{dl.get('line')}"
                       f"; page data {dl.get('dataVersion')}")
            if dl.get("start") is not None:
                out.append(f"    selected \"{n.get('quote')}\" at characters {dl['start']} to {dl['end']} of the line")
            for i, t in enumerate(dl.get("rows") or [], 1):
                out.append(f"    {'>' if i == row else ' '} {i}. {t}")
            rid = dl.get("rowId")
            if rid and row not in (None, "p"):
                try:
                    now = read_text(root, rid)
                except (OSError, KeyError, IndexError, ValueError):
                    now = None
                was = (dl.get("rows") or [None])[row - 1] if isinstance(row, int) else None
                if now is None:
                    out.append(f"    row {rid}: not found in the tree now (search for the quote)")
                elif was is not None and now.split(": ", 1)[-1] != was.split(": ", 1)[-1] and now != was:
                    out.append(f"    row {rid} has changed since: now \"{now}\"")
                else:
                    out.append(f"    row {rid}: unchanged in the tree")
            if n.get("reply"):
                out.append(f"    reply: {n['reply']}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="page_notes")
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("inject")
    i.add_argument("src"), i.add_argument("dst"), i.add_argument("--page", required=True), i.add_argument("--round", default=""), i.add_argument("--search", default="")
    sub.add_parser("pages")
    sh = sub.add_parser("show")
    sh.add_argument("batch"), sh.add_argument("--root", default=str(HERE.parents[1]))
    a = ap.parse_args(argv)
    if a.cmd == "show":
        print(show(json.loads(Path(a.batch).read_text()), Path(a.root)))
        return 0
    if a.cmd == "inject":
        Path(a.dst).write_text(inject(Path(a.src).read_text(), a.page, a.round, a.search))
        return 0
    reg = json.loads(REGISTRY.read_text())
    print("Pages that take the owner's notes. For each, read the waiting batches with the artifacts database tool:")
    ex = json.loads((HERE / "story_explorer.json").read_text())
    print(f"- The story explorer and its Dialogue page (explorer): {ex.get('url')}  ->  db_query slug={ex.get('url', '').rsplit('/', 1)[-1]} "
          "collection=batches where status == submitted; save the answer and run `page_notes show <file>` for each "
          "Dialogue note's speaker, topic, row and file line  (answer by story-feedback)")
    for p in reg["pages"]:
        if p.get("answers"):
            print(f"- {p['name']} ({p['page']}): slug {p['slug']}  ->  {p['answers']}")
            continue
        print(f"- {p['name']} ({p['page']}): slug {p['slug']}  ->  db_query slug={p['slug']} collection=batches "
              f"where status == submitted  (answer by story-feedback)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
