"""The main menu and interface design page (note_pages.json `ui-design`), built whole from the repo and the bucket.

Every section is made here from the sources it shows: the plates and stills by tools/newart/menus.py, the font
samples from the font files (newworld/sources/art/menus.json `sources`), Kuxeesh's lines from the talk store. A new
round changes a section here and builds again, so a section is replaced whole, never patched onto the published page.

    python3 -m tools.newworld.design_pages.ui_design [--out out/design/ui-design]

writes <out>/index.html with the notes widget (tools/newworld/page_notes.py inject); the lead publishes it to the
page's slug (note_pages.json) as a new version.
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
ROUND = "r4"
KUXEESH = ROOT / "newworld/story/talk/helstrom/helstrom.VP6HTF3EAYM7XEM7WECSPEG8FN.tsv"

# the fonts compared for the menu's words (owner, #128: "Make one be Pelagiad. Try this one [Mayan 2], this one
# [Caveat Brush]"), each with what its licence allows (mods/sourcing-register.json)
FONTS = [
    ("Pelagiad", "Pelagiad.ttf", "Open Font License. Morrowind's book face, redrawn. In the game now.", True),
    ("Macondo", "Macondo-Regular.ttf", "Open Font License. Hand-cut letters from a Latin American hand.", True),
    ("Caveat Brush", "CaveatBrush-Regular.ttf", "Open Font License. A loose brush hand.", True),
    ("Almendra", "Almendra-Regular.ttf", "Open Font License. A warm calligraphic book face.", True),
    ("IM Fell Double Pica", "IMFELLDoublePica-Regular.ttf", "Open Font License. Old inked type with a worn edge.", True),
    ("Mayan 2", "Mayan.ttf", "Not usable in the game: it has no licence. Its page says only \"100% Free\", and the "
     "download holds no licence text. Shown here so you can see it; using it would need its author's written leave.",
     False),
    ("Sofia Sans Condensed", "SofiaSansCondensed.ttf", "Round 3's face, the one that read as digital. For comparison.", True),
]
INK, GOLD, GROUND = (233, 223, 198), (214, 160, 92), (18, 17, 13)


def png(im) -> str:
    b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def jpg(im, q: int = 86) -> str:
    b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=q)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def font_card(name: str, ttf: str):
    from PIL import Image, ImageDraw, ImageFont
    from tools.newart.menus import source
    im = Image.new("RGB", (900, 300), GROUND); d = ImageDraw.Draw(im)
    big = ImageFont.truetype(str(source("fonts/" + ttf)), 64); small = ImageFont.truetype(str(source("fonts/" + ttf)), 34)
    d.text((40, 30), "Argonia", font=big, fill=INK)
    x = 40
    for w in ("Continue", "New", "Load"):
        d.text((x, 130), w, font=small, fill=GOLD if w == "New" else INK)
        x += small.getlength(w) + 44
    d.text((40, 200), "Settings   Credits   Quit   0123456789", font=small, fill=INK)
    return im


def r_closeup():
    from PIL import Image
    from tools.newart.menus import menuplate, source, spec
    before = Image.open(source(spec()["mock_menu"])).convert("RGB")
    after = menuplate()
    box = (880, 230, 940, 275)
    pair = Image.new("RGB", (2 * 360 + 20, 270), GROUND)
    pair.paste(before.crop(box).resize((360, 270), Image.NEAREST), (0, 0))
    pair.paste(after.crop(box).resize((360, 270), Image.NEAREST), (380, 0))
    return pair


def kuxeesh_lines() -> list[tuple[str, str]]:
    rows = [ln.split("\t", 1) for ln in KUXEESH.read_text().splitlines() if "\t" in ln]
    return [(k, v) for k, v in rows]


def section(sid: str, title: str, body: str) -> str:
    return f'<section id="{sid}"><h2>{html.escape(title)}</h2>\n{body}\n</section>'


def figure(src: str, cap: str, name: str) -> str:
    return (f'<figure><img src="{src}" alt="{html.escape(cap)}" data-name="{name}">'
            f"<figcaption>{html.escape(cap)}</figcaption></figure>")


def build(out: Path) -> Path:
    from tools.newart.menus import menuplate, render
    import json
    stills = out / "stills"; r = render(stills)
    from PIL import Image
    parts = []
    parts.append(section("r4-changes", "What changed in round 4", """<ul>
<li>The game is called The Elder Scrolls Argonia. The old name is gone from the lettering, the page and the project.</li>
<li>The gap in the R is filled: the leg now joins the bowl.</li>
<li>Seven faces are compared for the menu's words, Pelagiad, Mayan 2 and Caveat Brush among them.</li>
<li>The main menu and the loading screen you approved are built for the game, shown below as the game will draw them.
The loading screen keeps its own face, as you asked.</li>
<li>Kuxeesh has 39 written lines. The last round said he had none, which was wrong.</li>
</ul>"""))
    parts.append(section("r4-lettering", "The name and the lettering",
        figure(jpg(menuplate().crop((740, 130, 1480, 330))), "THE ELDER SCROLLS over ARGONIA, set in Alegreya at the old line's size", "lettering-r4")
        + figure(png(r_closeup()), "The R where its leg meets the bowl: round 3 on the left, now on the right", "r-join")))
    cards = "".join(
        f'<figure class="font{"" if ok else " nogo"}">' + f'<img src="{png(font_card(n, f))}" alt="{html.escape(n)}" data-name="font-{n.lower().replace(" ", "-")}">'
        + f"<figcaption><b>{html.escape(n)}</b>. {html.escape(note)}</figcaption></figure>"
        for n, f, note, ok in FONTS)
    parts.append(section("r4-fonts", "Faces for the menu's words",
        "<p>Each card sets the title and the menu's words in one face. Pelagiad is in the game first, as the closest to the"
        " Elder Scrolls' own book type; tell me which you prefer and it is a one-line change.</p>" + cards))
    parts.append(section("r4-menu", "The main menu, as built for the game",
        figure(jpg(Image.open(r["main-menu"])), "The plate and lettering as the game will show them, the list in Pelagiad where the game puts it", "main-menu-built")))
    parts.append(selector_section())
    facts = json.loads((ROOT / "story/lore/loading-facts.json").read_text())["facts"]
    wide = sum(1 for f in facts if not f.get("regions"))
    parts.append(section("r4-loading", "The loading screen, as built for the game",
        figure(jpg(Image.open(r["loading"])), "The Hist plate with one fact, in the mock-up's face", "loading-built")
        + f"<p>{len(facts)} facts rotate. {wide} can show anywhere; the rest show only in the regions they are about,"
          " so a fact about Stormhold comes up near Stormhold.</p>"))
    lines = kuxeesh_lines()
    sample = "".join(f"<li>{html.escape(v)}</li>" for _, v in lines[:6])
    parts.append(section("r4-kuxeesh", "Kuxeesh's lines",
        f"<p>Kuxeesh, the pilgrim host of the Pilgrims' Rest in Helstrom, has {len(lines)} written lines: greetings, talk"
        " about his neighbours and the hearing. The first few:</p><ul>" + sample + "</ul>"))
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The Elder Scrolls Argonia: the main menu and the interface, round 4</title>
<style>body{{background:#12110d;color:#e9dfc6;font:17px/1.55 Georgia,serif;max-width:980px;margin:0 auto;padding:24px}}
h1{{font-weight:normal;letter-spacing:.04em}}h2{{border-top:1px solid #3a3528;padding-top:18px;font-weight:normal}}
figure{{margin:16px 0}}img{{max-width:100%;display:block}}figcaption{{color:#b9ad92;font-size:15px;margin-top:6px}}
.nogo figcaption{{color:#d98c6a}}</style></head><body>
<h1>The Elder Scrolls Argonia: the main menu and the interface, round 4</h1>
{''.join(parts)}
</body></html>"""
    out.mkdir(parents=True, exist_ok=True)
    raw = out / "raw.html"; raw.write_text(page)
    from tools.newworld import page_notes
    page_notes.main(["inject", str(raw), str(out / "index.html"), "--page", "ui-design", "--round", ROUND])
    raw.unlink()
    bridge(out)
    return out / "index.html"


# the selector candidates (owner, #128, 2026-12-18: "we should have our own version of the selector icon. Make one
# with Fal"): each mark (menus.json `selector`) drawn into the built start menu by menus.swap_selector and the menu
# drawn by Ruffle at the five screen shapes (menu_cover.render_shapes), the stills kept under SELECTOR_STILLS/<mark>/
SELECTOR_STILLS = Path.home() / ".argonia/state/ui-design/stills/selector-128b"
SELECTORS = [
    ("claw", "The claw", "An Argonian talon laid flat as an arrowhead, its point at the entry and its root cut square, drawn "
     "in the same hand as the map markers."),
    ("spear", "The bone spearhead", "A broad bone spearhead bound to its socket with cord, its point at the entry, "
     "taken from the reeds and blades of the map markers and drawn in their hand."),
    ("xanmeer", "The xanmeer step", "A stepped xanmeer laid on its side into an arrowhead, its narrow top at the entry "
     "and its doorway at the back, taken from the stepped tiers of the map markers and drawn in their hand."),
]
ENTRY = (1560, 720, 1920, 820)   # the selected entry and its selector in the 16:9 still (1920 x 1080)


def selector_section() -> str:
    from PIL import Image
    shots = ("4x3", "near-square", "16x9", "21x9", "tall-9x16")
    sky = Image.open(SELECTOR_STILLS / "skyrim-16x9.png").convert("RGB").crop((1840, 730, 1910, 795))
    body = ("<p>Three marks of our own to stand beside the chosen entry in place of Skyrim's knot, drawn in the same "
            "hand as the map markers, so the menu and the map read as one set. Each was made with Fal and drawn into the menu as the game builds it. Each is shown at its true size beside the entry, "
            "enlarged, and on five screen shapes. Skyrim's knot comes first, for comparison. None is in the game yet: "
            "tell me which you want and it goes in with the next update.</p>"
            + figure(png(sky.resize((sky.width * 4, sky.height * 4), Image.LANCZOS)), "Skyrim's knot, enlarged", "selector-skyrim"))
    for key, name, note in SELECTORS:
        d = SELECTOR_STILLS / key
        entry = Image.open(d / "startmenu-16x9.png").convert("RGB").crop(ENTRY)
        big = entry.crop((270, 15, 350, 95)).resize((320, 320), Image.LANCZOS)
        row = Image.new("RGB", (entry.width + 40 + big.width, big.height), GROUND)
        row.paste(entry, (0, (big.height - entry.height) // 2)); row.paste(big, (entry.width + 40, 0))
        strip = [Image.open(d / f"startmenu-{k}.png").convert("RGB") for k in shots]
        strip = [im.resize((round(im.width * 240 / im.height), 240), Image.LANCZOS) for im in strip]
        sh = Image.new("RGB", (sum(im.width for im in strip) + 10 * (len(strip) - 1), 240), GROUND); x = 0
        for im in strip:
            sh.paste(im, (x, 0)); x += im.width + 10
        body += (f"<h3>{html.escape(name)}</h3><p>{html.escape(note)}</p>"
                 + figure(png(row), f"{name}: beside the chosen entry at true size, and enlarged", f"selector-{key}")
                 + figure(jpg(sh), f"{name}: the menu at 4:3, near-square, 16:9, 21:9 and a tall phone screen",
                          f"selector-{key}-shapes"))
    return section("r4-selector", "The pointer beside the chosen entry", body)


# Which round 3 section each round 4 section overwrites, found on the live page by its heading. Round 3's other
# sections (the marks, the screens, the emblem, the models) stay as they are until he has reviewed them.
OVERWRITES = [("r4-changes", "What changed since round 2"), ("r4-menu", "The main menu"),
              ("r4-lettering", "The title lettering")]
# placed after the named round 3 section, overwriting nothing (new subjects)
AFTER = [("r4-selector", "r4-menu"), ("r4-fonts", "r4-lettering"), ("r4-loading", "r4-fonts"), ("r4-kuxeesh", "r4-loading")]
PATCH = r"""(async () => {
  const r = await fetch('r4.html'); if (!r.ok) return;
  const t = document.createElement('template'); t.innerHTML = await r.text();
  for (const st of t.content.querySelectorAll('style')) document.head.append(st);
  const s4 = id => t.content.getElementById(id).cloneNode(true);
  const byHead = h => [...document.querySelectorAll('section')].find(x => x.querySelector('h2')?.textContent.trim() === h);
  for (const [id, h] of OVER) { const old = byHead(h); if (old) old.replaceWith(s4(id)); else document.body.append(s4(id)); }
  for (const [id, after] of AFTER) document.getElementById(after).after(s4(id));
  for (const f of document.querySelectorAll('figure')) {
    const c = f.querySelector('figcaption'); if (!c) continue;
    if (/no lines written yet/.test(c.textContent)) c.innerHTML = c.innerHTML.replace(/He has no lines written yet, so the subtitle says so\./, 'He has 39 written lines (see <a href="#r4-kuxeesh">Kuxeesh\u2019s lines</a>); this mock-up shows a stand-in.');
    if (/^Loading screen\./.test(c.textContent.trim()) && !f.closest('#r4-loading')) c.innerHTML += ' <i>Superseded: the screen as built is in <a href="#r4-loading">The loading screen, as built</a>.</i>';
  }
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) if (n.nodeValue.includes('Elder Souls')) n.nodeValue = n.nodeValue.replace(/Elder Souls:? ?/g, 'The Elder Scrolls ');
  document.title = TITLE;
  const h1 = document.querySelector('h1'); if (h1) h1.textContent = TITLE;
  const toc = document.querySelector('.toc ol');
  if (toc) toc.innerHTML = [...document.querySelectorAll('section[id]')].map(x => `<li><a href="#${x.id}">${x.querySelector('h2').textContent}</a></li>`).join('');
  dispatchEvent(new Event('resize'));  // the notes widget places its buttons on the new pictures
})();"""
TITLE = "The Elder Scrolls Argonia: the main menu and the interface, round 4"


def bridge(out: Path) -> Path:
    """What overwrites round 3's named sections on the live page, the rest kept: out/r4.html (the sections and their
    style) and out/r4.js (the replacing-in), added as files beside the page, and out/edits.json, two small edits of
    the page for the artifact tool edit_version (the round, and the script tag)."""
    import json
    import re
    page = (out / "index.html").read_text()
    secs = "".join(re.findall(r'<section id="r4-[^"]+">.*?</section>', page, re.S))
    style = re.search(r"<style>(.*?)</style>", page, re.S).group(1)
    style = re.sub(r"body\{[^}]*\}|h1\{[^}]*\}|h2\{[^}]*\}", "", style)  # round 3's own page styles stand
    (out / "r4.html").write_text(f"<style>{style}</style>{secs}")
    (out / "r4.js").write_text(PATCH.replace("OVER)", json.dumps(OVERWRITES) + ")").replace("AFTER)", json.dumps(AFTER) + ")")
                               .replace("TITLE", json.dumps(TITLE)))
    edits = [{"old_text": '<meta name="pn-round" content="r3">', "new_text": f'<meta name="pn-round" content="{ROUND}">'},
             {"old_text": "</script></body></html>", "new_text": '</script><script src="r4.js"></script></body></html>'}]
    (out / "edits.json").write_text(json.dumps(edits))
    return out / "edits.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "out" / "design" / "ui-design")
    a = ap.parse_args(argv)
    print(build(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
