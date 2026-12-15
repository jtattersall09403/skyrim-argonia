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
    parts.append(section("s0", "What changed in round 4", """<ul>
<li>The game is called The Elder Scrolls Argonia. The old name is gone from the lettering, the page and the project.</li>
<li>The gap in the R is filled: the leg now joins the bowl.</li>
<li>Seven faces are compared for the menu's words, Pelagiad, Mayan 2 and Caveat Brush among them.</li>
<li>The main menu and the loading screen you approved are built for the game, shown below as the game will draw them.
The loading screen keeps its own face, as you asked.</li>
<li>Kuxeesh has 39 written lines. The last round said he had none, which was wrong.</li>
</ul>"""))
    parts.append(section("s1", "The name and the lettering",
        figure(jpg(menuplate().crop((740, 130, 1480, 330))), "THE ELDER SCROLLS over ARGONIA, set in Alegreya at the old line's size", "lettering-r4")
        + figure(png(r_closeup()), "The R where its leg meets the bowl: round 3 on the left, now on the right", "r-join")))
    cards = "".join(
        f'<figure class="font{"" if ok else " nogo"}">' + f'<img src="{png(font_card(n, f))}" alt="{html.escape(n)}" data-name="font-{n.lower().replace(" ", "-")}">'
        + f"<figcaption><b>{html.escape(n)}</b>. {html.escape(note)}</figcaption></figure>"
        for n, f, note, ok in FONTS)
    parts.append(section("s2", "Faces for the menu's words",
        "<p>Each card sets the title and the menu's words in one face. Pelagiad is in the game first, as the closest to the"
        " Elder Scrolls' own book type; tell me which you prefer and it is a one-line change.</p>" + cards))
    parts.append(section("s3", "The main menu, as built for the game",
        figure(jpg(Image.open(r["main-menu"])), "The plate and lettering as the game will show them, the list in Pelagiad where the game puts it", "main-menu-built")))
    facts = json.loads((ROOT / "story/lore/loading-facts.json").read_text())["facts"]
    wide = sum(1 for f in facts if not f.get("regions"))
    parts.append(section("s4", "The loading screen, as built for the game",
        figure(jpg(Image.open(r["loading"])), "The Hist plate with one fact, in the mock-up's face", "loading-built")
        + f"<p>{len(facts)} facts rotate. {wide} can show anywhere; the rest show only in the regions they are about,"
          " so a fact about Stormhold comes up near Stormhold.</p>"))
    lines = kuxeesh_lines()
    sample = "".join(f"<li>{html.escape(v)}</li>" for _, v in lines[:6])
    parts.append(section("s5", "Kuxeesh's lines",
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
    return out / "index.html"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "out" / "design" / "ui-design")
    a = ap.parse_args(argv)
    print(build(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
