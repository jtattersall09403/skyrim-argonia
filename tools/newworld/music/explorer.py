"""The music explorer page (the owner's "Black Marsh Soundtrack" artifact): the soundtrack as published (explorer_base.html,
the theme, exploration, battle and sting pieces), then the city and town music grouped by region with each piece's
brief, and the soundscape: per region its layers by period of the day, our own sounds playable.

    python3 tools/newworld/music/explorer.py <out dir>   write <out>/index.html and fetch the new pieces' audio beside it
                                                          (city and town takes from nw/music/ours, our sounds from nw/sound/ours)

Then publish <out>/index.html with the new files to the same url (docs/design/music.md "The explorer"). The base's own
audio files are already published and stay. The load order's sounds are Bethesda's and the mod authors' files and are
never put on the page: their layers are listed by name.
"""
from __future__ import annotations

import html
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
URL = "https://claude.ai/artifact/TSNTV8nfnLwojg5Xv2g1va"
BUCKET = "s3://argonia-private-050977237313"
E = html.escape
PERIOD_LABEL = {"dawn": "Dawn", "morning": "Morning", "day": "Day", "evening": "Evening", "dusk": "Dusk", "night": "Night"}
LAYER_LABEL = {"bed": "Bed", "rain": "Rain", "insects": "Insects", "frogs": "Frogs", "birds": "Birds", "shore": "Shore", "far": "Far creatures"}
EXTRA_CSS = """<style>
.region{padding-block:1rem;border-top:1px solid var(--line)}
.region h3{margin-bottom:.4rem}
table.layers{width:100%;border-collapse:collapse;font-size:.85rem;margin-top:.5rem}
table.layers th,table.layers td{text-align:left;vertical-align:top;padding:.3rem .4rem;border-top:1px solid var(--line)}
table.layers th{font:500 .72rem/1.2 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--soft)}
.wrap{overflow-x:auto;max-width:100%}
.tag{font:400 .75rem/1 var(--mono);color:var(--water)}
</style>"""


def load():
    mp = json.loads((REPO / "newworld/sources/music/pieces.json").read_text())
    sp = json.loads((REPO / "newworld/sources/soundscape/pieces.json").read_text())
    sc = json.loads((REPO / "newworld/sources/soundscape/regions.json").read_text())
    names = {json.loads(l)["id"]: json.loads(l) for l in (REPO / "newworld/story/data/db/place.jsonl").read_text().splitlines()}
    regs = {json.loads(l)["id"]: json.loads(l) for l in (REPO / "newworld/story/data/db/region.jsonl").read_text().splitlines()}
    return mp, sp, sc, names, regs


def region_name(regs, r):
    return regs.get(r, {}).get("name") or r.replace("-", " ").title()


def music_section(mp, names, regs) -> tuple[str, list[str]]:
    places = [p for p in mp["pieces"] if p["role"] in ("city music", "town music")]
    files, out = [], ['<section><h2>Cities and towns</h2>',
                      '<p class="note">Each city has its own piece, heard anywhere inside its footprint; every town of a region shares '
                      'the region\'s town piece; villages and smaller places keep the exploring music. Each piece keeps the shared '
                      'palette and the call (the game), takes its region\'s colour from that region\'s exploring pieces (the region) '
                      'and is written from the place\'s record (its own). Grouped by region.</p>']
    for r in sorted({p["region"] for p in places}, key=lambda r: region_name(regs, r)):
        out.append(f'<h3 style="margin-top:1.2rem">{E(region_name(regs, r))}</h3><ol class="tracks">')
        for p in sorted((q for q in places if q["region"] == r), key=lambda q: (q["role"], q["id"])):
            title = names[p["place"]]["name"] if p.get("place") else f"Towns of {region_name(regs, r)}"
            m = p.get("measured") or {}
            meta = f'{m["pulse_bpm"]} BPM · {m["lufs"]} LUFS as made' if m else "still to make"
            out.append(f'<li class="track"><div class="head"><h3>{E(title)}</h3><span class="meta">{E(p["role"])} · {E(meta)}</span></div>'
                       f'<p class="feel">{E(p["brief"])}</p><p class="ref">Region colour: {E(p["hierarchy"]["region"])}.</p>')
            if not p.get("pending"):
                out.append(f'<audio controls preload="none" src="{p["id"]}.mp3"></audio>')
                files.append(p["id"])
            out.append("</li>")
        out.append("</ol>")
    out.append("</section>")
    return "".join(out), files


def sound_section(sp, sc, regs) -> tuple[str, list[str]]:
    P = {p["id"]: p for p in sp["pieces"]}
    files = [p["id"] for p in sp["pieces"] if not p.get("pending")]
    lv = sc["levels"]
    out = ['<section><h2>Soundscape</h2>',
           f'<p class="note">Each region\'s natural sound by period of the day, in layers. Levels against the music (built to '
           f'{lv["music_lufs"]} LUFS): {E(lv["bed"])}; {E(lv["one_shot"])}; {E(lv["far"])}; {E(lv["alarm"])}. Layers marked '
           f'<span class="tag">ours</span> are new sounds made for this game and play here; the rest are the sound records of '
           f'Skyrim and the mods we use, heard in the game only.</p>',
           '<p class="feel">To hear every region layered as it will sound, period by period, with its music under it, open the '
           '<a href="https://studio.jacktat-play.stream/listen/">Listen page</a> on our studio server. It lives there because those mixes '
           'contain Skyrim\'s and the mods\' own sounds, which we never put on an outside page.</p>',
           '<h3 style="margin-top:1rem">Alarm calls</h3><p class="feel">When a predator is close and no fight has started, the '
           'animals near it raise the alarm from its side: marsh birds squawk and lift off, jungle birds mob and scold, shore birds '
           'pipe and fly, a goat snorts in the hills, and at night the frogs break off and splash away. A hunter in the air gets '
           'a thin, high whistle instead. Each predator calls it once in '
           f'{sc["alarm"]["cooldown_s"]} seconds, and the frogs and insects near it fall quiet for {sc["alarm"]["hush_s"]} seconds, '
           'fading out and back.</p><ol class="tracks">']
    for p in (q for q in sp["pieces"] if q["layer"] == "alarm"):
        out.append(f'<li class="track"><div class="head"><h3>{E(p["voice"].title())}</h3><span class="meta">alarm</span></div>'
                   f'<p class="ref">{E(p["prompt"])}</p>' + (f'<audio controls preload="none" src="{p["id"]}.mp3"></audio>' if not p.get("pending") else "") + "</li>")
    out.append("</ol>")
    for r, reg in sorted(sc["regions"].items(), key=lambda kv: region_name(regs, kv[0])):
        out.append(f'<div class="region"><h3>{E(region_name(regs, r))}</h3><div class="wrap"><table class="layers"><tr><th>Period</th>'
                   + "".join(f"<th>{LAYER_LABEL[l]}</th>" for l in LAYER_LABEL) + "</tr>")
        for per in PERIOD_LABEL:
            cells = []
            for l in LAYER_LABEL:
                here = [x for x in reg["layers"] if x["layer"] == l and per in x["periods"]]
                txt = []
                for x in here:
                    kind, name = x["source"].split(":", 1)
                    txt.append(f'{E(name.replace("-", " "))} <span class="tag">ours</span>' if kind == "piece" else E(name.replace("-", " ")))
                cells.append("<td>" + "<br>".join(txt) + "</td>")
            out.append(f"<tr><td>{PERIOD_LABEL[per]}</td>{''.join(cells)}</tr>")
        out.append("</table></div>")
        mine = sorted({x["source"][6:] for x in reg["layers"] if x["source"].startswith("piece:") and not P[x["source"][6:]].get("pending")})
        for m in mine:
            out.append(f'<p class="note">{E(m.replace("-", " "))}: {E(", ".join(P[m]["creatures"]))}</p>'
                       f'<audio controls preload="none" src="{m}.mp3"></audio>')
        out.append("</div>")
    out.append("</section>")
    return "".join(out), files


def build(out: Path) -> list[str]:
    mp, sp, sc, names, regs = load()
    base = (Path(__file__).parent / "explorer_base.html").read_text()
    ms, mfiles = music_section(mp, names, regs)
    ss, sfiles = sound_section(sp, sc, regs)
    page = base.replace("</style>\n<main>", "</style>\n" + EXTRA_CSS + "\n<main>", 1) + ms + ss + "\n</main>\n<script>\n" \
        'document.addEventListener("play",function(ev){document.querySelectorAll("audio").forEach(function(a){if(a!==ev.target)a.pause()})},true);\n' \
        "</script>\n"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    for f in mfiles + sfiles:
        if not (out / f"{f}.mp3").exists():
            src = f"{BUCKET}/nw/music/ours/{f}.mp3" if f in mfiles else f"{BUCKET}/nw/sound/ours/{f}.mp3"
            subprocess.run(["aws", "s3", "cp", src, str(out / f"{f}.mp3"), "--region", "eu-west-2", "--only-show-errors"], check=True)
    return mfiles + sfiles


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(" ".join(build(Path(sys.argv[1]))))
