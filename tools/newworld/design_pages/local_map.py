"""The local map design page (note_pages.json `local-map`): Helstrom's town map drawn in ink, three ways (#131 item 40).

Built whole from the sheets tools/places/localmap.py draws (`--set <dir>`, with bars.json beside them) and from the
research on how Skyrim draws its local map. A new round draws the sheets again and builds the page again.

    python3 -m tools.places.localmap helstrom --set <sheets>
    python3 -m tools.newworld.design_pages.local_map --sheets <sheets> --out <dir>

writes <out>/index.html (notes widget injected, page local-map) with the pictures as <out>/i/*.jpg, and
<out>/../publish.json listing the files, for the lead to publish with publish_files.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
ROUND = "r3"
FONTS = Path.home() / ".argonia/art/menus/fonts"
STYLES = [
    ("ink", "Ink on parchment",
     "Sepia ink on old paper. Water is hatched in wavy lines with reeds at its edge, buildings are cross-hatched, "
     "rocks are hatched the other way."),
    ("woodcut", "Woodcut",
     "Bone paper and black ink, as if cut from a block. Buildings are solid black with a pale cut line inside, "
     "water is cut wave lines on bare paper, and the land is left bare."),
    ("wash", "Painted wash",
     "A wash of marsh greens and water blues under inked lines, with the buildings in clay. The labels sit on a "
     "pale halo so they read over any colour."),
]
FRAMES = [("hist", "The Hist and the Landing"), ("market", "The Market and the Causeway"),
          ("xanmeer", "The Xanmeer and the Heights")]


def jpg(src: Path, dst: Path, q: int = 86) -> None:
    from PIL import Image
    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.open(src).convert("RGB").save(dst, "JPEG", quality=q, optimize=True)


def fig(src: str, cap: str, name: str, cls: str = "") -> str:
    return (f'<figure class="{cls}"><a href="{src}" target="_blank"><img src="{src}" alt="{html.escape(cap)}" '
            f'data-name="{name}" loading="lazy"></a><figcaption>{cap}</figcaption></figure>')


def section(sid: str, title: str, body: str) -> str:
    return f'<section id="{sid}"><h2>{html.escape(title)}</h2>{body}</section>'


def build(sheets: Path, out: Path) -> Path:
    bars = json.loads((sheets / "bars.json").read_text())
    by = {Path(r["png"]).stem: r for r in bars}
    out.mkdir(parents=True, exist_ok=True)
    files: list[str] = []

    def pic(stem: str) -> str:
        rel = f"i/{stem}.jpg"
        jpg(sheets / f"{stem}.png", out / rel)
        if rel not in files:
            files.append(rel)
        return rel

    hero = (f'<header class="hero">{fig(pic("ink-wide"), "Helstrom in ink on parchment, as it would fill a 16:9 screen.", "hero-ink-wide")}'
            """<div class="lede"><h1>Helstrom's map, drawn by hand</h1>
<p>Skyrim's map of a town is a photograph taken from above: grey roofs, no names, and nothing to tell a smithy from
a house. These sheets draw Helstrom instead, as a mapmaker would. Each hall and trade has its name and a sign for
what it sells, each street has its name along its line, and each home has a number with its household in the key.
The Xanmeer is drawn as its stepped tiers with the stair on its door's side, and the Hist as a great tree with its
roots. Where each road leaves the town, the map says where it goes. Where a crowded corner leaves no room for a
name beside its building, the building gets a letter and its name is in the key.</p>
<p>Everything on these maps comes from Helstrom's own place files: every building's real outline, its door and the
room behind it, the streets and lanes, the water, the Hist and the Landing. The same tool draws any town of ours.</p>
<p>Give each picture a thumb up or down, and add a note anywhere. Nothing here is in the game.</p></div></header>""")
    parts = []
    row = "".join(fig(pic(f"{k}-wide"), f"<b>{t}</b>. {html.escape(d)}", f"{k}-wide") for k, t, d in STYLES)
    parts.append(section("three-ways", "Three ways to draw it",
                         "<p>The same town in three hands. Open any picture to see it at full size.</p>"
                         f'<div class="stack">{row}</div>'))
    grid = ""
    for fid, fname in FRAMES:
        grid += f"<h3>{html.escape(fname)}</h3><div class=\"three\">" + "".join(
            fig(pic(f"{k}-{fid}"), t, f"{k}-{fid}", "game") for k, t, _ in STYLES) + "</div>"
    parts.append(section("game-size", "At the size the game shows",
        "<p>SkyUI's map menu shows the town map as a picture 800 by 450 in its own layout. At that size the whole "
        "town is too small to read, so each sheet here is one quarter of Helstrom, drawn at exactly 800 by 450 with "
        "every home named on the map. Open one to see it at that size.</p>" + grid))
    parts.append(section("phone", "On a near-square screen",
        "<p>The whole town on a square screen, as on a phone. The key moves to a narrower column at the side.</p>"
        '<div class="three">' + "".join(fig(pic(f"{k}-square"), t, f"{k}-square") for k, t, _ in STYLES) + "</div>"))
    parts.append(section("fog", "Before the town is explored",
        "<p>The same maps as a player would have them after a first walk: off the boat at the Landing, across the "
        "Hist Square, up the Hist Road and Market Street to the Market Cave. The rest is still under cloud, and the "
        "key names only the homes already seen. The Xanmeer and the Hist stand above the marsh, so they show "
        "through the cloud from the start.</p>"
        '<div class="stack">' + "".join(fig(pic(f"{k}-fog"), t, f"{k}-fog") for k, t, _ in STYLES) + "</div>"))
    w = by.get("ink-wide", {})
    rows = "".join(
        f"<tr><td>{html.escape(Path(r['png']).stem)}</td><td>{r['named_drawn']} of {r['named_held']}</td>"
        f"<td>{r['label_overlaps']}</td><td>{r['smallest_label_px']} px</td><td>{r['longest_lead_px']} px</td></tr>" for r in bars)
    parts.append(section("measured", "What each sheet was checked for",
        f"<p>The tool that draws each sheet also checks it. Every named building inside the sheet carries its name or "
        f"number ({w.get('named_held', '?')} named buildings in Helstrom). No two labels touch. The smallest letters "
        f"are at least 13 pixels tall at the size shown. No label sits more than 55 pixels from what it names, and no "
        f"building touches a solid black field. North and a 100-metre scale are on every sheet. A reader "
        f"who had not seen the brief then looked for the Xanmeer, a place to buy food, the way from the Landing "
        f"to the Hist and the way out to the west.</p>"
        f"<details><summary>The table for every sheet</summary><table><tr><th>Sheet</th><th>Named buildings shown</th>"
        f"<th>Labels touching</th><th>Smallest letters</th><th>Furthest label from its building</th></tr>{rows}</table></details>"))
    parts.append(section("in-game", "How a drawn map could go into the game",
        """<p>What Skyrim does, read from its files and from the mods that change it:</p>
<ul>
<li>The town map is not a stored picture. Each time the map opens, the game films the loaded town from a camera high
above it, then tints the film with a shader. The cloud over unexplored ground is part of that shader. (Read in
CommonLibSSE's LocalMapMenu and LocalMapCamera, and in the shader that Local Map Upgrade and Community Shaders
ship.)</li>
<li>SkyUI's map file loads that film into a picture 800 by 450 and draws the door markers and the player's arrow on
top, where the game places them from the camera.</li>
<li>No mod we could find draws a picture of its own for each town. The mods that touch this map change the film's
resolution (HD Local Map) or its shader (Local Map Upgrade). The paper map mods change only the world map.</li>
<li>Our own plugin, ArgoniaLocalMap, already reaches into the map menu: it hides the quest markers there.</li>
</ul>
<p>The cheapest way in: when the map opens, our plugin finds which town the player is in and swaps the film for
that town's drawn picture, kept as a texture in the game's interface folder. The camera is held still at its first
zoom, so the door markers and the player's arrow land on the drawing. The plugin work and one trial in the game
would take one to two days; after that each town costs one picture from this tool. In a drawn town the map would
no longer pan or zoom, and the cloud would be drawn rather than the shader's.</p>
<p>A lighter way keeps the film and changes its shader to look like ink on paper. Zoom, pan and cloud stay as they
are, but there would be no names and no drawn streets.</p>"""))
    font64 = base64.b64encode((FONTS / "Pelagiad.ttf").read_bytes()).decode()
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Helstrom's map, drawn by hand</title>
<style>@font-face{{font-family:Pelagiad;src:url(data:font/ttf;base64,{font64})}}
:root{{--obsidian:#16181b;--bone:#e8dfc8;--ash:#b4ab96;--reed:#7f8a5a}}
body{{background:var(--obsidian);color:var(--bone);font:18px/1.6 Georgia,serif;margin:0}}
main{{max-width:1180px;margin:0 auto;padding:0 24px 80px}}
h1,h2,h3{{font-family:Pelagiad,Georgia,serif;font-weight:normal}}
h1{{font-size:44px;margin:.2em 0}}h2{{font-size:32px;margin:64px 0 12px}}h3{{font-size:22px;margin:28px 0 8px;color:var(--ash)}}
p,li{{max-width:72ch}}a{{color:var(--bone)}}
.hero figure{{margin:0}}.hero img{{width:100%;display:block;border:0}}.hero figcaption{{padding:6px 24px}}
.lede{{max-width:1180px;margin:0 auto;padding:12px 24px 0}}
figure{{margin:18px 0}}img{{max-width:100%;display:block;border:1px solid #3b3a33}}
figcaption{{color:var(--ash);font-size:15px;margin-top:6px;max-width:80ch}}
.three{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:18px}}
.stack figure{{margin:28px 0}}
table{{border-collapse:collapse;font-size:15px;margin-top:10px}}td,th{{border-bottom:1px solid #3b3a33;padding:4px 14px 4px 0;text-align:left}}
summary{{cursor:pointer;color:var(--ash)}}
a:focus-visible,summary:focus-visible{{outline:2px solid var(--reed);outline-offset:3px}}
</style></head><body>{hero}<main>{''.join(parts)}</main></body></html>"""
    from tools.newworld import page_notes
    page = page_notes.inject(page, "local-map", ROUND,
                             "Hand-drawn town maps of Helstrom for a game, in ink, woodcut and painted wash, with "
                             "thumbs and notes on each picture.")
    dst = out / "index.html"
    dst.write_text(page)
    (out.parent / "publish.json").write_text(json.dumps(
        {"folder": str(out), "files": ["index.html"] + files, "mode": "create: publish_files with every file; "
         "then declare_capabilities {db:{}, user:{}} and add the slug to note_pages.json"}, indent=1))
    return dst


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sheets", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    print(build(a.sheets, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
