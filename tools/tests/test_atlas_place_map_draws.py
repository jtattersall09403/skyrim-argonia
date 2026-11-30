"""A drafted place's map in the Atlas draws its ground, buildings and paths in the map's own colours, even when the map's
stylesheet arrives after the first draw (a phone on a slow link). The map module caches colours it reads from the
stylesheet; read before the sheet had loaded they were all the fallback grey, so the page showed a grey field with a few
white icons. Headless Chromium on a synthetic place; skipped cleanly without Playwright's Chromium."""
import functools
import http.server
import json
import re
import shutil
import threading
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")
WEB = Path(__file__).resolve().parents[1] / "places" / "studio" / "web"
HTML = """<!doctype html><meta charset=utf-8><body style="margin:0"><div id=h style="position:fixed;inset:0"></div>
<script type=module>import {reader} from './js/placemap.js'; window.pm = reader(document.getElementById('h'), %s); window.ready = true;</script>"""
SQUARE = [[[-300, -300], [300, -300], [300, 300], [-300, 300]]]
PLACE = {
    "place_id": "t", "title": "T", "centre": [0, 0], "bounds": [-1000, -1000, 1000, 1000], "ways_in": [], "roads": [], "services": [],
    "notable": [], "quests": [], "doors": [], "people": [],
    "structures": {"b1": {"kind": "building", "rooms": [], "people": [], "services": [], "label": {"title": None, "icons": []}}},
    "refs": [{"id": "b1", "kind": "building", "base": "x:1", "pos": [0, 0], "rot": [0, 0, 0], "scale": 1}],
    "base_models": {"x:1": "t/house.nif"}, "models": {"t/house.nif": {"rings": SQUARE, "area": 360000.0, "z": [0, 500]}},
    "paths": [{"id": "p1", "kind": "path", "width": 160, "points": [[-900, 450], [900, 450]]}], "ground": None,
}


def _colour_of(css: str, name: str) -> tuple:
    h = re.search(name + r":\s*#([0-9a-f]{6})", css).group(1)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def test_place_map_draws_in_its_colours_when_the_sheet_is_late(tmp_path):
    shutil.copytree(WEB / "js", tmp_path / "js")
    shutil.copytree(WEB / "css", tmp_path / "css")
    (tmp_path / "index.html").write_text(HTML % json.dumps(PLACE))
    css = (WEB / "css" / "placemap.css").read_text()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp_path))
    handler.func.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with pw.sync_playwright() as p:
            try:
                b = p.chromium.launch()
            except Exception as e:  # noqa: BLE001
                pytest.skip(f"no Chromium: {e}")
            pg = b.new_page(viewport={"width": 430, "height": 1400})

            def late(route):
                pg.wait_for_timeout(700)
                route.continue_()
            pg.route("**/placemap.css", late)
            pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
            pg.wait_for_function("window.ready === true")
            pg.wait_for_timeout(2500)
            got = pg.evaluate("""() => { const pm = window.pm, P = pm.big, c = P.ctx.canvas, k = c.width / P.w;
              const px = (x, y) => [...P.ctx.getImageData(Math.round(P.sx(x) * k), Math.round(P.sy(y) * k), 1, 1).data.slice(0, 3)];
              return { roof: px(0, 0), street: px(0, 450), land: px(0, -450) }; }""")
            b.close()
    finally:
        srv.shutdown()
    assert tuple(got["roof"]) == _colour_of(css, "--map-roof"), got
    assert tuple(got["land"]) != (136, 136, 136), got   # the fallback grey
    assert tuple(got["street"]) != tuple(got["land"]), got
