"""The built asset explorer, opened in headless Chromium at a tablet and a desktop size: every asset's page boots
without an error, and every version of every asset loads and draws (the person and grid hidden, so only the model can
make the canvas differ from its background). Run over the built site (`python3 -m tools.newart.asset_explorer`);
skipped cleanly without the built site, Playwright's Chromium or the network that serves three.js.
Run: ~/.argonia/venv/bin/python -m pytest -q tools/tests/test_newart_explorer_loads_every_version.py"""
import functools
import http.server
import io
import json
import subprocess
import threading
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")
Image = pytest.importorskip("PIL.Image")
MAIN = Path(subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                           capture_output=True, text=True, check=True).stdout.strip()).resolve().parent
SITE = MAIN / "out/newart/explorer-site"
VIEWPORTS = {"tablet": {"width": 1180, "height": 820}, "desktop": {"width": 1280, "height": 800}}
HIDE_PERSON = "() => { for (const k of ['A', 'B']) R[k].man.visible = R[k].grid.visible = false; }"


@pytest.fixture(scope="module")
def url():
    if not (SITE / "index.html").is_file():
        pytest.skip(f"the explorer is not built ({SITE})")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    handler.func.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/index.html"
    srv.shutdown()


def drawn_fraction(png: bytes) -> float:
    im = Image.open(io.BytesIO(png)).convert("RGB"); w, h = im.size; bg = im.getpixel((2, 2)); px = im.load()
    n = sum(1 for y in range(0, h, 3) for x in range(0, w, 3) if sum(abs(a - b) for a, b in zip(px[x, y], bg)) > 24)
    return n / ((h // 3 + 1) * (w // 3 + 1))


@pytest.mark.parametrize("vp", VIEWPORTS)
def test_every_version_of_every_asset_loads_and_draws(url, vp):
    cat = json.loads((SITE / "data/catalog.json").read_text())
    with pw.sync_playwright() as p:
        try:
            b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        except Exception as e:  # noqa: BLE001
            pytest.skip(f"no Chromium: {e}")
        pg = b.new_context(viewport=VIEWPORTS[vp], has_touch=vp == "tablet").new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(f"page error: {e}"))
        pg.on("console", lambda m: errors.append(f"console error: {m.text[:200]}") if m.type == "error" else None)
        try:
            pg.goto(url)
            pg.wait_for_function("typeof R !== 'undefined' && R && R.A.root", timeout=30000)
        except Exception as e:  # noqa: BLE001
            pytest.skip(f"page did not load three.js (no network?): {e}")
        fails = []
        for a in cat["assets"]:
            errors.clear()
            pg.evaluate("id => { location.hash = id; }", a["id"]); pg.wait_for_timeout(300)
            if pg.evaluate("() => S.asset.id") != a["id"] or errors:
                fails.append(f"{a['id']}: page did not open: {errors[:2]}")
                continue
            for v in a["versions"]:
                errors.clear()
                pg.evaluate("v => { $('#hudA').textContent = ''; show(v, true); }", v["id"])
                try:
                    pg.wait_for_function("() => /m (tall|long)|could not be loaded/.test($('#hudA').textContent)", timeout=60000)
                except Exception:  # noqa: BLE001
                    fails.append(f"{a['id']}.{v['id']}: never finished loading"); continue
                pg.evaluate(HIDE_PERSON); pg.wait_for_timeout(400)
                hud = pg.inner_text("#hudA"); frac = drawn_fraction(pg.locator("#viewer canvas").first.screenshot())
                if "could not be loaded" in hud or errors or frac < 0.002:
                    fails.append(f"{a['id']}.{v['id']}: {hud!r}, drawn {frac:.4f}, {errors[:2]}")
        b.close()
    assert not fails, "\n".join(fails)
