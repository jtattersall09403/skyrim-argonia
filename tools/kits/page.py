"""The kit's page: one self-contained folder (<kit>/page/), images beside it, no outside requests, light and dark.

Tabs: each extra tab given as (title, an HTML file whose <body> is carried with its images), then the kit trial tab
and the concept art tab, built from the kit folder: page_text.json (every sentence on the page: intro, gap rows,
style, the per-piece faults, recommendation, cost lines), kit.json, pieces/*/piece.json, trial/renders,
concepts/concepts.json with concepts/verdicts.json, refs/refs.json. Nothing culture-specific is written here."""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

CSS = """:root{color-scheme:light dark;--bg:#f6f4ef;--fg:#1f1d1a;--mute:#6b665d;--line:#d8d3c8;--card:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#171614;--fg:#ebe7df;--mute:#a39d92;--line:#38352f;--card:#211f1c}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,sans-serif}
main{max-width:1320px;margin:0 auto;padding:0 20px 60px}nav{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);z-index:2}
nav div{max-width:1320px;margin:0 auto;padding:0 20px;display:flex;gap:4px}nav button{font:inherit;background:none;border:0;border-bottom:3px solid transparent;
padding:12px 14px;color:var(--mute);cursor:pointer}nav button[aria-selected=true]{color:var(--fg);border-color:currentColor}
section[hidden]{display:none}img{max-width:100%;height:auto;display:block;border-radius:4px}figure{margin:0}figcaption{color:var(--mute);font-size:14px;margin:4px 0 0}
.g2{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:14px;margin:12px 0}.g3{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px;margin:12px 0}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:15px}td,th{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
.card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px;margin:16px 0}.mute{color:var(--mute)}h2{margin-top:36px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:10px}.pair.head h3{margin:8px 0}.x{text-align:center}"""
JS = """for(const b of document.querySelectorAll('nav button'))b.onclick=()=>{for(const c of document.querySelectorAll('nav button'))
c.setAttribute('aria-selected',c===b);for(const s of document.querySelectorAll('main>section'))s.hidden=s.id!==b.dataset.t;history.replaceState(0,'','#'+b.dataset.t)};
const h=location.hash.slice(1);const t=document.querySelector(`nav button[data-t="${h}"]`);if(t)t.click();"""

e = html.escape


class Img:
    def __init__(self, out: Path):
        self.out = out
        (out / "img").mkdir(parents=True, exist_ok=True)

    def __call__(self, src: Path, name: str, width: int = 1280) -> str:
        """a still copied into the page as a JPEG no wider than width; a missing still is said plainly"""
        if not src.exists():
            return f'<p class="mute">(no image yet: {e(src.name)})</p>'
        dest = self.out / "img" / f"{name}.jpg"
        if not dest.exists() or dest.stat().st_mtime < src.stat().st_mtime:
            from PIL import Image
            im = Image.open(src).convert("RGB")
            if im.width > width:
                im = im.resize((width, round(im.height * width / im.width)))
            im.save(dest, quality=86)
        return f'<img src="img/{e(name)}.jpg" alt="{e(name)}" loading="lazy">'


def fig(img: str, cap: str = "") -> str:
    return f"<figure>{img}<figcaption>{e(cap)}</figcaption></figure>" if cap else f"<figure>{img}</figure>"


def table(head: list[str], rows: list[list]) -> str:
    th = "".join(f"<th>{e(str(h))}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{th}</tr>{tr}</table>"


def carried(title_file: tuple[str, str], out: Path, n: int) -> tuple[str, str]:
    """an existing page's body carried as a tab, its images copied under a prefix"""
    title, f = title_file
    src = Path(f).expanduser()
    body = re.search(r"<body[^>]*>(.*)</body>", src.read_text(), re.S).group(1)
    pre = f"t{n}_"

    def move(m):
        name = m.group(2)
        if not re.match(r"[a-z]+:", name):
            dest = out / "img" / (pre + Path(name).name)
            shutil.copyfile(src.parent / name, dest)
            name = f"img/{pre}{Path(name).name}"
        return f'{m.group(1)}"{name}"'
    return title, re.sub(r'(src=)"([^"]+)"', move, body)


def kit_tab(k: Path, kit: dict, T: dict, img: Img) -> str:
    o = [f"<h1>{e(T['kit_title'])}</h1>"]
    if T.get("top_note"):
        o.append(f'<div class="card"><p>{e(T["top_note"])}</p></div>')
    o += [f"<p>{e(p)}</p>" for p in T.get("intro", [])]
    R = k / "trial" / "renders"
    cams = sorted(kit["trial"]["cameras"], key=int)
    o.append(f"<h2>{e(T['trial_heading'])}</h2>" + "".join(f"<p>{e(p)}</p>" for p in T.get("trial", [])))
    for c in cams:
        o.append('<div class="pair">' + fig(img(R / f"house_bare_cam{c}.png", f"bare_{c}"), T.get("cam_captions", {}).get(c, "") + " Bare.")
                 + fig(img(R / f"house_dressed_cam{c}.png", f"dressed_{c}"), "Dressed.") + "</div>")
    o.append(f"<h2>{e(T['gap_heading'])}</h2>" + "".join(f"<p>{e(p)}</p>" for p in T.get("gap_intro", [])))
    o.append(table(["What it does", "What we own", "Verdict"], T["gap"]))
    o.append(f"<h2>{e(T['kit_heading'])}</h2>" + "".join(f"<p>{e(p)}</p>" for p in T.get("kit_intro", [])))
    comps = sorted({c for v in kit["reach"].values() for c in v})
    rows = [[p] + ["yes" if c in kit["reach"][p] else "" for c in comps] + ["made" if p in kit["pieces"] else "still to make"] for p in kit["reach"]]
    o.append(table(["Piece"] + comps + ["Made?"], rows))
    o.append(f"<h2>{e(T['style_heading'])}</h2>" + "".join(f"<p>{e(p)}</p>" for p in T.get("style", [])))
    o.append("<ul>" + "".join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for t, u in T.get("links", [])) + "</ul>")
    o.append(f"<h2>{e(T['pieces_heading'])}</h2>")
    grade = json.loads((k / "trial" / "grade.json").read_text()) if (k / "trial" / "grade.json").exists() else {}
    left_out = kit.get("not_yet_made_well", {})
    for p, spec in kit["pieces"].items():
        if p in left_out:
            continue
        meta = json.loads((k / "pieces" / p / "piece.json").read_text()) if (k / "pieces" / p / "piece.json").exists() else {}
        cl = meta.get("clean", {})
        con = next((k / "pieces" / p / f for f in ("concept.png", "concept.jpg") if (k / "pieces" / p / f).exists()), k / "pieces" / p / "concept.png")
        facts = []
        if cl:
            facts.append(f"{cl.get('tris', 0):,} triangles after the cut, from {cl.get('raw_tris', 0):,}.")
            if cl.get("scale_xyz"):
                facts.append("Stretched to its grid box by " + " x ".join(f"{v:g}" for v in cl["scale_xyz"]) + " (across, deep, high).")
        if p in grade:
            facts.append(f"Colour brought to the kit's stone by a gain of {', '.join(f'{v:g}' for v in grade[p]['gain'])}.")
        cost = sum(float(meta.get(s, {}).get("cost_usd", 0) or 0) for s in ("concept", "mesh"))
        facts.append(f"Cost ${cost:.2f}.")
        o.append(f'<div class="card"><h3>{e(T["piece_names"].get(p, p))}</h3><p class="mute">{e(" ".join(facts))}</p>'
                 '<div class="g3">'
                 + fig(img(con, f"concept_{p}", 700), "The concept painting it was made from.")
                 + fig(img(R / f"piece_{p}.png", f"piece_{p}", 700), "The model.")
                 + fig(img(R / f"piece_{p}_wire.png", f"wire_{p}", 700), "The same with its triangles drawn.") + "</div></div>")
    if left_out:
        o.append(f"<h2>{e(T.get('left_out_heading', 'Not yet made well'))}</h2><ul>" + "".join(f"<li>{e(T['piece_names'].get(p, p))}: {e(w)}</li>" for p, w in left_out.items()) + "</ul>")
    o.append(f"<h2>{e(T['cost_heading'])}</h2>" + "".join(f"<p>{e(p)}</p>" for p in T.get("cost", [])))
    o.append(f"<h2>{e(T['rec_heading'])}</h2>" + "".join(f"<p>{e(p)}</p>" for p in T.get("recommendation", [])))
    return "".join(o)


def concept_tab(k: Path, T: dict, img: Img) -> str:
    o = [f"<h1>{e(T['concept_title'])}</h1>"] + [f"<p>{e(p)}</p>" for p in T.get("concept_intro", [])]
    vf = k / "concepts" / "verdicts.json"
    verdicts = json.loads(vf.read_text()) if vf.exists() else {}
    if verdicts.get("text"):
        o.append('<div class="card"><h3>The comparison</h3>' + "".join(f"<p>{e(p)}</p>" for p in verdicts["text"]) + "</div>")
    passed = set(verdicts.get("passed", []))
    cs = json.loads((k / "concepts" / "concepts.json").read_text())
    shown = [c for c in cs if not passed or c["file"] in passed]
    o.append(f"<h2>{e(T.get('concept_ours', 'Ours'))}</h2>")
    for c in shown:
        o.append(fig(img(k / "concepts" / c["file"], "c_" + c["file"].replace("/", "_").rsplit(".", 1)[0], 1600), c.get("caption") or c.get("prompt_summary", "")))
    if T.get("refs_note"):
        o.append(f"<p class='mute'>{e(T['refs_note'])}</p>")
    refs = json.loads((k / "refs" / "refs.json").read_text())
    for g, label in T.get("ref_groups", {}).items():
        o.append(f"<h2>{e(label)}</h2><div class='g3'>")
        for r in [r for r in refs if r["group"] == g]:
            cap = f'{r["title"]}. {r["artist"]}.'
            o.append(f'<figure>{img(k / "refs" / r["file"], "r_" + Path(r["file"]).stem, 900)}<figcaption>{e(cap)} '
                     f'<a href="{e(r["source_page_url"])}">Source</a></figcaption></figure>')
        o.append("</div>")
    rest = [c for c in cs if passed and c["file"] not in passed]
    if rest:
        for r in verdicts.get("rounds", []):
            o.append(f'<div class="card"><h3>{e(r["title"])}</h3>' + "".join(f"<p>{e(p)}</p>" for p in r["text"]) + "</div>")
        o.append(f"<h2>{e(T.get('concept_rest', 'The other rounds'))}</h2><div class='g3'>")
        for c in rest:
            o.append(fig(img(k / "concepts" / c["file"], "c_" + c["file"].replace("/", "_").rsplit(".", 1)[0], 600), f"Round {c.get('round', '')}: " + (c.get("caption") or c.get("prompt_summary", ""))))
        o.append("</div>")
    return "".join(o)


def build(k: Path, brief: dict, kit: dict, extra: list | None = None) -> Path:
    T = json.loads((k / "page_text.json").read_text())
    out = k / "page"
    img = Img(out)
    tabs = [carried(tf, out, i) for i, tf in enumerate(extra or [])]
    tabs.append((T["kit_tab"], kit_tab(k, kit, T, img)))
    if (k / "concepts" / "concepts.json").exists():
        tabs.append((T.get("concept_tab", "Concept art"), concept_tab(k, T, img)))
    ids = [re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") for t, _ in tabs]
    nav = "".join(f'<button data-t="{i}" aria-selected="{str(n == len(tabs) - 2 if len(tabs) > 1 else n == 0).lower()}">{e(t)}</button>'
                  for n, (i, (t, _)) in enumerate(zip(ids, tabs)))
    first = len(tabs) - 2 if len(tabs) > 1 else 0
    secs = "".join(f'<section id="{i}"{"" if n == first else " hidden"}>{b}</section>' for n, (i, (_, b)) in enumerate(zip(ids, tabs)))
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>{e(T["page_title"])}</title><style>{CSS}</style></head><body><nav><div>{nav}</div></nav><main>{secs}</main><script>{JS}</script></body></html>')
    (out / "index.html").write_text(doc)
    return out / "index.html"
