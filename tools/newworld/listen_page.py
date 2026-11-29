"""The Listen page: the soundscape's preview mixes by region and period, served by the place studio at /listen/
(owner-only), with the region's music to play under a mix (tools/newworld/soundscape_mix.py writes it)."""
from __future__ import annotations

import html
import json

from tools.newworld import soundscape as S

E = html.escape
LABEL = {"dawn": "Dawn", "morning": "Morning", "day": "Day", "evening": "Evening", "dusk": "Dusk", "night": "Night"}


def page(man: dict) -> str:
    rec = json.loads((S.REPO / "newworld/sources/music/records.json").read_text())
    cls = {k: v[0] for k, v in json.loads(S.ATMOS.read_text())["regions"].items()}
    places = [json.loads(l) for l in (S.REPO / "newworld/story/data/db/place.jsonl").read_text().splitlines()]
    names = {json.loads(l)["id"]: json.loads(l)["name"] for l in (S.REPO / "newworld/story/data/db/region.jsonl").read_text().splitlines()}
    regions = sorted({m["region"] for m in man.values()}, key=lambda r: names.get(r, r))
    rows = []
    for r in regions:
        music = [(f"music/{s}.mp3", f"Exploring (day): {s.replace('explore-', '')}") for s in rec["day"][cls[r]]]
        music += [(f"music/{s}.mp3", f"Exploring (night): {s.replace('explore-', '')}") for s in rec["night"]]
        music += [(f"music/{rec['cities'][p['id']]}.mp3", f"City: {p['name']}") for p in places if p["region_id"] == r and p["place_kind_id"] == "city"]
        if r in rec["towns"]:
            music.append((f"music/{rec['towns'][r]}.mp3", "Towns of the region"))
        opts = '<option value="">no music</option>' + "".join(f'<option value="{E(u)}">{E(t)}</option>' for u, t in music)
        cells = []
        for p in S.ORDER:
            m = man.get(f"{r}-{p}")
            cells.append(f'<td><button data-mix="mix/{r}-{p}.mp3">{LABEL[p]}</button></td>' if m else "<td></td>")
        extra = [f'<button data-mix="mix/{n}.mp3">{"Rain" if v["rain"] else "Alarm: " + v["alarm"]}</button>'
                 for n, v in sorted(man.items()) if v["region"] == r and (v["rain"] or v["alarm"])]
        layers = {}
        for p in S.ORDER:
            for l in (man.get(f"{r}-{p}") or {}).get("layers", []):
                layers.setdefault((l["layer"], l["src"], l["ours"]), []).append(LABEL[p])
        lay = "".join(f'<li><b>{E(k[0])}</b> {E(k[1])}{" <i>(ours)</i>" if k[2] else ""}: {", ".join(v)}</li>'
                      for k, v in sorted(layers.items()))
        rows.append(f'<tr><th>{E(names.get(r, r))}<div class="cls">{E(cls[r])}</div></th>{"".join(cells)}'
                    f'<td>{" ".join(extra)}</td><td><select data-region="{r}">{opts}</select></td></tr>'
                    f'<tr class="layers"><td colspan="9"><details><summary>Layers and sources</summary><ul>{lay}</ul></details></td></tr>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Listen</title><style>
:root{{color-scheme:dark;--bg:#0f1512;--ink:#e3e9da;--soft:#9aa894;--line:#2a362e;--acc:#58bfb0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}}
main{{max-width:72rem;margin:0 auto;padding:1.5rem 16px 4rem}}
h1{{font-size:1.8rem;margin:0 0 .5rem}} p{{color:var(--soft);max-width:70ch}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;width:100%}}
th,td{{border-top:1px solid var(--line);padding:.35rem .4rem;text-align:left;vertical-align:top}}
th{{min-width:10rem}} .cls{{font-weight:400;font-size:.75rem;color:var(--soft)}}
button{{background:#17201b;color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:.3rem .6rem;cursor:pointer}}
button.on{{border-color:var(--acc);color:var(--acc)}} select{{background:#17201b;color:var(--ink);border:1px solid var(--line)}}
tr.layers td{{border-top:none;font-size:.8rem;color:var(--soft)}} #now{{position:sticky;top:0;background:var(--bg);padding:.5rem 0}}
</style></head><body><main>
<h1>Listen: the soundscape</h1>
<p>Each region's natural sound by period of the day, mixed from the same spec the game's records are built from: the beds
looped, the one-shots rolled by their chances (each heard at least once in the 50 seconds), our own sounds at their
target levels against the music. Pick a piece of the region's music to hear it under the mix at the balance it is built
to. These mixes hold Skyrim's and the mods' own sounds, so they live here on our machine and never on an outside page.</p>
<div id="now">Now playing: <span id="what">nothing</span> <button id="stop">Stop</button></div>
<div class="wrap"><table><tr><th>Region</th>{"".join(f"<th>{LABEL[p]}</th>" for p in S.ORDER)}<th>Variants</th><th>Music under it</th></tr>
{"".join(rows)}</table></div>
<audio id="mix"></audio><audio id="mus"></audio>
<script>
const mix=document.getElementById('mix'),mus=document.getElementById('mus'),what=document.getElementById('what');
function stop(){{mix.pause();mus.pause();document.querySelectorAll('button.on').forEach(b=>b.classList.remove('on'));what.textContent='nothing'}}
document.getElementById('stop').onclick=stop;
document.querySelectorAll('button[data-mix]').forEach(b=>b.onclick=()=>{{stop();const row=b.closest('tr');const sel=row.querySelector('select');
mix.src=b.dataset.mix;mix.play();b.classList.add('on');what.textContent=row.querySelector('th').firstChild.textContent+', '+b.textContent;
if(sel&&sel.value){{mus.src=sel.value;mus.volume=1;mus.currentTime=0;mus.play();what.textContent+=' with '+sel.options[sel.selectedIndex].text}}}});
mix.onended=()=>{{mus.pause()}};
</script></main></body></html>
"""
