"""The music explorer page (the owner's "Black Marsh Soundtrack" artifact): the soundtrack as published (explorer_base.html,
the theme, exploration, battle and sting pieces), then the city and town music grouped by region with each piece's
brief, and the soundscape: per region its layers by period of the day, our own sounds playable.

    python3 tools/newworld/music/explorer.py <out dir>   write <out>/index.html and fetch the new pieces' audio beside it
                                                          (city and town takes from nw/music/ours; our sounds from nw/sound/ours, set to their levels here)

Then publish <out>/index.html with the new files to the same url (docs/design/music.md "The explorer"). The base's own
audio files are already published and stay. The load order's sounds are Bethesda's and the mod authors' files and are
never put on the page: their layers are listed by name.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.newworld.music import soundtrack as T  # noqa: E402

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


AUDITION_LUFS = -20.0   # the copies on this page are played alone, so they are set louder than they sit in the game


def plain(text):
    """A piece's brief as the page shows it: the signature tune named in words, never the briefs' shorthand 'the call'."""
    return re.sub(r"\bthe call\b", "the signature tune", text)


def region_style(text):
    m = re.match(r"Regional colour of the ([^:]+): (.*)", text)
    return f"the {m.group(1)}: {m.group(2)}" if m else text


def low_share(path):
    """Percent of a file's energy below 150 Hz (a phone speaker plays almost nothing there), from its spectrum."""
    import numpy as np
    pcm = subprocess.run([T.FFMPEG, "-v", "error", "-i", str(path), "-ac", "1", "-ar", "44100", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.float32)
    power, hz = np.abs(np.fft.rfft(x)) ** 2, np.fft.rfftfreq(len(x), 1 / 44100)
    return round(100 * power[hz < 150].sum() / power.sum())


def region_name(regs, r):
    return regs.get(r, {}).get("name") or r.replace("-", " ").title()


def music_section(mp, names, regs) -> tuple[str, list[str]]:
    places = [p for p in mp["pieces"] if p["role"] in ("city music", "town music")]
    files, out = [], ['<section><h2>Cities and towns</h2>',
                      '<p class="note">Each city has its own piece, heard anywhere inside its footprint; every town of a region shares '
                      'the region\'s town piece; villages and smaller places keep the exploring music. Each piece keeps the shared '
                      'palette and the signature tune that runs through all our music (the four notes described at the top), takes the style of '
                      'its region from that region\'s exploring pieces, and is written from the place\'s own record. Grouped by region.</p>']
    for r in sorted({p["region"] for p in places}, key=lambda r: region_name(regs, r)):
        out.append(f'<h3 style="margin-top:1.2rem">{E(region_name(regs, r))}</h3><ol class="tracks">')
        for p in sorted((q for q in places if q["region"] == r), key=lambda q: (q["role"], q["id"])):
            title = names[p["place"]]["name"] if p.get("place") else f"Towns of {region_name(regs, r)}"
            m = p.get("measured") or {}
            meta = f'{m["pulse_bpm"]} BPM · {m["lufs"]} LUFS as made' if m else "still to make"  # beats per minute; loudness
            out.append(f'<li class="track"><div class="head"><h3>{E(title)}</h3><span class="meta">{E(p["role"])} · {E(meta)}</span></div>'
                       f'<p class="feel">{E(plain(p["brief"]))}</p><p class="ref">Style of its region, {E(region_style(p["hierarchy"]["region"]))}.</p>')
            if not p.get("pending"):
                out.append(f'<audio controls preload="none" src="{p["id"]}.mp3"></audio>')
                files.append(p["id"])
            out.append("</li>")
        out.append("</ol>")
    out.append("</section>")
    return "".join(out), files


def sound_section(sp, sc, regs, rows=()) -> tuple[str, list[str]]:
    P = {p["id"]: p for p in sp["pieces"]}
    files = [p["id"] for p in sp["pieces"] if not p.get("pending")]
    table = ""
    if rows:
        table = ('<h3 style="margin-top:1rem">How loud each sound is</h3><p class="feel">Loudness is measured in LUFS: the closer '
                 'to 0, the louder, and every 6 LU less is about half as loud to the ear. Our music is set to -21.7, the level of Skyrim\'s own exploring music. A sound made by the '
                 'model comes out at whatever level it likes, so each one is set to its own target in the game build. The last column is '
                 'the share of the sound\'s energy below 150 Hz, the deep rumble a phone speaker cannot play; a sound with most of its '
                 'energy there is cut at 150 Hz first, so the part that is heard is set to the target. The copies you play on this page '
                 f'are all raised to {AUDITION_LUFS:g} LUFS so each can be heard on its own; in the game they sit at the "In the game" level.</p>'
                 '<div class="wrap"><table class="layers"><tr><th>Sound</th><th>As the model made it</th><th>In the game</th>'
                 '<th>Target</th><th>Energy below 150 Hz, as made</th><th>Energy below 150 Hz, in the game</th></tr>'
                 + "".join(f"<tr><td>{E(r['id'].replace('-', ' '))}</td><td>{r['raw']:.1f}</td><td>{r['game']:.1f}</td><td>{r['target']:g}</td>"
                           f"<td>{r['low_raw']}%</td><td>{r['low_game']}%</td></tr>" for r in rows) + "</table></div>")
    out = ['<section><h2>Soundscape</h2>',
           '<p class="note">The soundscape is the natural sound of each region, by period of the day, built in layers. A bed is a '
           'sound that loops all the time underneath, such as rain or insects. A far sound is a creature heard now and then from a long '
           'way off. An alarm is the cry of animals that see a predator. Layers marked <span class="tag">ours</span> are new sounds made '
           'for this game and play here; the rest are the sounds of Skyrim and the mods we use, heard in the game only. The alarm is '
           'the loudest of our sounds, so it is heard over the bed.</p>',
           '<p class="feel">The full mixes above put each region\'s layers together with its music. To hear the other periods of '
           'the day (dawn, morning, evening and dusk) without music, open the '
           '<a href="https://studio.jacktat-play.stream/listen/">Listen page</a> on our studio server.</p>', table,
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


LAYER_WORD = {"music": "Music", "bed": "Bed", "rain": "Rain", "insects": "Insects", "frogs": "Frogs", "birds": "Birds",
              "shore": "Shore", "far": "Far creatures"}


KIND_WORD = {"marsh": "a marsh", "forest": "a forest", "fall-forest": "an autumn forest", "tundra": "the tundra",
             "coast": "a coast", "mountain": "the mountains", "town": "a town"}


def mix_section(out: Path, regs) -> tuple[str, list[str]]:
    """The full mixes (combos.py): each region's soundscape with its music as two stems the page mixes, with a level
    slider for the music (one for all tracks, and one for each track that follows it until moved), each shown against
    Skyrim's gap for the region's kind (music/gap.py); grouped by region, each with its layers. Returns the section and
    the stem files it names (under mix/)."""
    from tools.newworld.music import combos as C
    from tools.newworld.music import gap as G
    mp = out / "mix" / "manifest.json"
    man = json.loads(mp.read_text()) if mp.exists() else {}
    if not man:
        return "", []
    sky = json.loads(G.OUT.read_text())["kinds"]
    rare = ", ".join(region_name(regs, r) for r in C.RARE)
    o = ['<section id="mixes"><h2>The full mix: soundscape and music together</h2>',
         f'<p class="note">Each track below is what a player hears standing in the open in a region: the region\'s soundscape and '
         f'the piece of music the game plays there, mixed from the same records and the same files the game uses. Each is '
         f'{C.MIX_SECONDS // 60} minutes long, long enough to hear the loops come round and the one-off calls come and go.</p>',
         '<p class="feel">How loud the music sits against the rest is set as Skyrim sets it. We measured Skyrim\'s own regions '
         'by day: its music plays about 12 LU (loudness units) over the background in a marsh, 13 on a coast, 14 in the '
         'tundra and the mountains, and 19 in a pine forest; its occasional calls (a bird, a gust) sit 6 to 10 LU under the '
         'music in a marsh or on a coast. Every mix here is now built to that: no background is louder against the music '
         'than Skyrim lets its own be, within 2 LU. A jungle is judged as a marsh, the nearest wet and living kind of land '
         'Skyrim has. The sea\'s waves are no longer part of any region\'s background: as in Skyrim, they play only from the '
         'shore itself, heard within about 57 metres of the water\'s edge, so these tracks, heard standing inland, do not '
         'have them.</p>',
         '<div class="levels" id="master-box"><h3>Music level</h3><p class="feel">Move the slider to try the music louder '
         'or quieter against the background, for every track at once. 0 dB is the level the game is built to. Under each '
         'track is its own slider: it follows this one until you move it, and its Reset button puts it back. Each track '
         'shows how far the music then sits over its background, beside Skyrim\'s for that kind of land. When you have '
         'levels you like, press Save my levels; we read them back and build the game to them.</p>'
         '<label class="slider"><span>All tracks</span><input type="range" id="master" min="-12" max="12" step="0.5" value="0">'
         '<output id="master-out">+0.0 dB</output></label>'
         '<p><button type="button" id="save">Save my levels</button> <span id="save-state" class="feel"></span></p></div>',
         f'<p class="feel">What is rendered: every region by day (13:00) and by night (01:00) in fair weather with its exploring '
         f'music; every city and every region\'s town music by day and by night over its region\'s soundscape; and for '
         f'{rare}, where the six drafted places stand, rain (storms sound the same here) by day and by night, and a fight '
         f'by day with one of the battle pieces. What is not rendered: dawn, morning, evening and dusk, rain in the other '
         f'regions, fights in the other regions, and the boss fight music. Where a region has several exploring pieces, the '
         f'game picks one at random; each track names the piece it uses. The game\'s own volume settings are applied as a '
         f'new game starts them; a player who moves the music or effects slider in the game changes the balance again. '
         f'There is no echo, the listener stands still, and the silent gaps the game leaves between pieces are left out.</p>']
    files, by = set(), {}
    for n, m in man.items():
        by.setdefault(m["region"], []).append((n, m))
        files |= {m["bed_file"], m["music_file"]}
    order = {"explore": 0, "combat": 1, "city": 2, "town": 3}
    for r in sorted(by, key=lambda r: region_name(regs, r)):
        o.append(f'<div class="region"><h3>{E(region_name(regs, r))}</h3><ol class="tracks">')
        for n, m in sorted(by[r], key=lambda x: (order[x[1]["kind"]], x[1]["title"] or "", x[1]["rain"], x[1]["period"] != "day")):
            kind = "town" if m["kind"] in ("city", "town") else G.kind_of(m["region"])
            head = (m["title"] + ", " if m["title"] else "") + m["condition"]
            rows = []
            for l in sorted(m["layers"], key=lambda l: (l["layer"] != "music", -(l["lufs_in_mix"] or -99))):
                name = l["src"].split(":", 1)[1].replace("-", " ")
                how = ("the music" if l["layer"] == "music" else "loops" if l["loop"] else f'one-off, chance {l["chance"]:g} a second')
                lvl = "file missing" if l["missing"] else ("not heard" if l["lufs_in_mix"] is None else f'{l["lufs_in_mix"]:.1f}')
                rows.append(f'<tr><td>{E(LAYER_WORD.get(l["layer"], l["layer"]))}</td><td>{E(name)}'
                            f'{" <span class=tag>ours</span>" if l["ours"] else ""}</td><td>{E(how)}</td><td>{lvl}</td></tr>')
            bed = m["bed_lufs_in_mix"] if m["bed_lufs_in_mix"] is not None else -70
            o.append(f'<li class="track mix" data-name="{E(n)}" data-music="{m["music_lufs_in_mix"]}" data-bed="{bed}" '
                     f'data-sky="{sky[kind]["bed_gap"]}" data-kind="{E(KIND_WORD[kind])}">'
                     f'<div class="head"><h3>{E(head)}</h3></div>'
                     f'<audio preload="none" data-role="bed" src="mix/{E(m["bed_file"])}"></audio>'
                     f'<audio preload="none" data-role="music" src="mix/{E(m["music_file"])}"></audio>'
                     '<div class="player"><button type="button" class="play">Play</button>'
                     '<input type="range" class="seek" min="0" max="120" step="0.1" value="0" aria-label="Position">'
                     '<span class="time">0:00</span></div>'
                     '<div class="own"><label class="slider"><span>Music level</span><input type="range" class="lvl" min="-12" '
                     'max="12" step="0.5" value="0"><output>+0.0 dB</output></label><button type="button" class="reset">Reset'
                     '</button><span class="follow feel">follows All tracks</span></div>'
                     '<p class="gap feel"></p>'
                     f'<details><summary>Layers and their levels</summary><div class="wrap"><table class="layers"><tr><th>Layer</th>'
                     f'<th>Sound</th><th>How it plays</th><th>Level in the mix (LUFS)</th></tr>{"".join(rows)}</table></div></details></li>')
        o.append("</ol></div>")
    o.append("</section>")
    return "".join(o), sorted(files)


MIX_CSS = """<style>
.levels{padding:1rem;border:1px solid var(--line);background:var(--panel);margin-block:1rem}
.slider{display:flex;gap:.6rem;align-items:center;flex-wrap:wrap}
.slider input{flex:1;min-width:8rem}
.slider output{font:500 .85rem/1 var(--mono);min-width:5.5rem}
.player{display:flex;gap:.6rem;align-items:center;margin-block:.4rem}
.player .seek{flex:1;min-width:6rem}
.time{font:400 .8rem/1 var(--mono);color:var(--soft);min-width:2.8rem}
.own{display:flex;gap:.6rem;align-items:center;flex-wrap:wrap}
.own .slider{flex:1}
.own.set .follow{visibility:hidden}
button{font:500 .85rem/1 var(--body);padding:.45rem .8rem;border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:4px;cursor:pointer}
button:hover{border-color:var(--water)}
.gap{margin-top:.3rem}
</style>"""

MIX_JS = r"""
(function(){
  var ctx = null, master = document.getElementById('master'), mout = document.getElementById('master-out');
  var own = {};   // track name -> its own level in dB, for the tracks moved off the master
  function fmt(v){ return (v >= 0 ? '+' : '') + Number(v).toFixed(1) + ' dB'; }
  function mm(t){ t = Math.max(0, t|0); return Math.floor(t/60) + ':' + String(t%60).padStart(2,'0'); }
  var tracks = Array.prototype.slice.call(document.querySelectorAll('li.mix')).map(function(li){
    var bed = li.querySelector('audio[data-role=bed]'), mus = li.querySelector('audio[data-role=music]');
    var t = {li: li, name: li.dataset.name, bed: bed, mus: mus, gain: null, lvl: li.querySelector('.lvl'),
             out: li.querySelector('.own output'), seek: li.querySelector('.seek'), time: li.querySelector('.time'),
             btn: li.querySelector('.play'), gapEl: li.querySelector('.gap')};
    t.db = function(){ return own.hasOwnProperty(t.name) ? own[t.name] : Number(master.value); };
    t.apply = function(){
      var d = t.db();
      t.lvl.value = d; t.out.textContent = fmt(d);
      li.querySelector('.own').classList.toggle('set', own.hasOwnProperty(t.name));
      var gap = Number(li.dataset.music) + d - Number(li.dataset.bed);
      t.gapEl.textContent = 'The music sits ' + gap.toFixed(1) + ' LU over the background here; Skyrim\'s music sits ' +
        Number(li.dataset.sky).toFixed(1) + ' LU over its own in ' + li.dataset.kind + '.';
      if (t.gain) t.gain.gain.value = Math.pow(10, d/20);
      mus.volume = t.gain ? 1 : Math.min(1, Math.pow(10, d/20));
    };
    function wire(){
      if (t.gain) return;
      try {
        ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
        var src = ctx.createMediaElementSource(mus);
        t.gain = ctx.createGain(); src.connect(t.gain); t.gain.connect(ctx.destination);
        ctx.createMediaElementSource(bed).connect(ctx.destination);
      } catch (e) { t.gain = null; }
      t.apply();
    }
    t.btn.addEventListener('click', function(){
      if (bed.paused) {
        tracks.forEach(function(o){ if (o !== t && !o.bed.paused) { o.bed.pause(); o.mus.pause(); o.btn.textContent = 'Play'; } });
        wire(); if (ctx && ctx.state === 'suspended') ctx.resume();
        mus.currentTime = bed.currentTime;
        bed.play(); mus.play(); t.btn.textContent = 'Pause';
      } else { bed.pause(); mus.pause(); t.btn.textContent = 'Play'; }
    });
    bed.addEventListener('timeupdate', function(){
      t.seek.value = bed.currentTime; t.time.textContent = mm(bed.currentTime);
      if (!mus.paused && Math.abs(mus.currentTime - bed.currentTime) > 0.15) mus.currentTime = bed.currentTime;
    });
    bed.addEventListener('ended', function(){ mus.pause(); t.btn.textContent = 'Play'; });
    t.seek.addEventListener('input', function(){ bed.currentTime = Number(t.seek.value); mus.currentTime = bed.currentTime; });
    t.lvl.addEventListener('input', function(){ own[t.name] = Number(t.lvl.value); t.apply(); });
    li.querySelector('.reset').addEventListener('click', function(){ delete own[t.name]; t.apply(); });
    t.apply();
    return t;
  });
  window.__mixTracks = tracks;
  function all(){ mout.textContent = fmt(master.value); tracks.forEach(function(t){ t.apply(); }); }
  master.addEventListener('input', all);
  // the listener's levels: kept in the page's database (levels/<viewer>), read back by us to build the game to them
  var state = document.getElementById('save-state'), save = document.getElementById('save'), store = null, me = null;
  save.disabled = true; state.textContent = 'Saving is not available in this view.';
  if (window.claude && window.claude.use) {
    Promise.all([window.claude.use('db'), window.claude.use('user')]).then(function(r){
      var db = r[0], user = r[1];
      if (!db || !user) return;
      return user.id().then(function(id){
        me = id; store = db.collection('levels').doc(id);
        save.disabled = false; state.textContent = '';
        return store.get().then(function(snap){
          if (!snap.exists) return;
          var d = snap.data() || {};
          if (typeof d.master_db === 'number') master.value = d.master_db;
          own = Object.assign({}, d.tracks || {});
          all(); state.textContent = 'Your saved levels are loaded.';
        });
      });
    }).catch(function(){ state.textContent = 'Saving is not available in this view.'; });
  }
  save.addEventListener('click', function(){
    if (!store) return;
    save.disabled = true; state.textContent = 'Saving...';
    store.set({master_db: Number(master.value), tracks: own, saved_at: new Date().toISOString()})
      .then(function(){ state.textContent = 'Saved. We will read these levels back.'; })
      .catch(function(){ state.textContent = 'Not saved: this view may not allow it.'; })
      .then(function(){ save.disabled = false; });
  });
  all();
})();
"""


def sound_files(sp, out: Path) -> list[dict]:
    """Each of our sounds as the page serves it (set to AUDITION_LUFS, cut at its own high-pass if it has one) and its numbers:
    as made, as the game build sets it, and the share of its energy below 150 Hz in each."""
    rows = []
    with tempfile.TemporaryDirectory() as t:
        for p in (q for q in sp["pieces"] if not q.get("pending")):
            raw, game, wav = Path(t) / "raw.mp3", Path(t) / "game.wav", Path(t) / "page.wav"
            subprocess.run(["aws", "s3", "cp", f"{BUCKET}/nw/sound/ours/{p['id']}.mp3", str(raw), "--region", "eu-west-2",
                            "--only-show-errors"], check=True)
            T.gain_to(raw, game, p["target_lufs"], highpass=p.get("highpass_hz"))
            T.gain_to(raw, wav, AUDITION_LUFS, highpass=p.get("highpass_hz"))
            subprocess.run([T.FFMPEG, "-v", "error", "-y", "-i", str(wav), "-c:a", "libmp3lame", "-q:a", "4",
                            str(out / f"{p['id']}.mp3")], check=True)
            rows.append({"id": p["id"], "target": p["target_lufs"], "raw": T.loudness(raw)[0], "game": T.loudness(game)[0],
                         "low_raw": low_share(raw), "low_game": low_share(game)})
    return rows


def build(out: Path) -> list[str]:
    mp, sp, sc, names, regs = load()
    base = (Path(__file__).parent / "explorer_base.html").read_text()
    out.mkdir(parents=True, exist_ok=True)
    rows = sound_files(sp, out)
    ms, mfiles = music_section(mp, names, regs)
    ss, sfiles = sound_section(sp, sc, regs, rows)
    mx, xfiles = mix_section(out, regs)
    # a plain player pauses the others; a mix's two stems play together and are left to the mix's own button
    page = base.replace("</style>\n<main>", "</style>\n" + EXTRA_CSS + "\n" + MIX_CSS + "\n<main>", 1) + ms + mx + ss + "\n</main>\n<script>\n" \
        'document.addEventListener("play",function(ev){if(ev.target.dataset.role)return;document.querySelectorAll("audio").forEach(function(a){if(a!==ev.target&&!a.dataset.role)a.pause()})},true);\n' \
        + MIX_JS + "</script>\n"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    for f in mfiles:
        if not (out / f"{f}.mp3").exists():
            subprocess.run(["aws", "s3", "cp", f"{BUCKET}/nw/music/ours/{f}.mp3", str(out / f"{f}.mp3"), "--region", "eu-west-2",
                            "--only-show-errors"], check=True)
    return mfiles + sfiles + ["mix/" + f for f in xfiles]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(" ".join(build(Path(sys.argv[1]))))
