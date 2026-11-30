"""The asset explorer on a phone: a two-finger pinch zooms the 3D view (spreading the fingers brings the camera nearer
the model, closing them takes it away), and a desktop wheel still zooms or slides without the orbit controls also
acting on it. Headless Chromium with touch, on a synthetic one-box catalogue; skipped cleanly without Playwright's
Chromium or without the network that serves three.js."""
import functools
import http.server
import json
import os
import shutil
import threading
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")
PAGE = Path(os.environ.get("EXPLORER_PAGE", Path(__file__).resolve().parents[1] / "newart" / "asset_explorer_page.html"))

# a 1 m box as glTF with its buffer inline
_POS = [-.5, 0, -.5, .5, 0, -.5, .5, 1, -.5, -.5, 1, -.5, -.5, 0, .5, .5, 0, .5, .5, 1, .5, -.5, 1, .5]
_IDX = [0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 7, 6, 3, 6, 2, 0, 4, 7, 0, 7, 3, 1, 2, 6, 1, 6, 5]


def _box_gltf() -> dict:
    import base64
    import struct
    pos = struct.pack("<%df" % len(_POS), *_POS); idx = struct.pack("<%dH" % len(_IDX), *_IDX)
    buf = pos + idx
    return {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
            "buffers": [{"byteLength": len(buf), "uri": "data:application/octet-stream;base64," + base64.b64encode(buf).decode()}],
            "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)}, {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx)}],
            "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-.5, 0, -.5], "max": [.5, 1, .5]},
                          {"bufferView": 1, "componentType": 5123, "count": len(_IDX), "type": "SCALAR"}]}


CATALOG = {"version": "t", "assets": [{
    "id": "box", "name": "Box", "short": "Box", "kind": "test", "best": "v1", "summary": "", "status": "",
    "brief": {"text": ""}, "need": {"why": "", "lore": "", "use": ""}, "fees": {"total": 0, "lines": [], "note": ""},
    "versions": [{"id": "v1", "label": "One", "group": "making", "verdict": "kept", "line": "", "made_by": "t", "price_usd": 0}],
    "stages": [], "measures": {}}]}


@pytest.fixture()
def site(tmp_path):
    shutil.copy(PAGE, tmp_path / "index.html")
    (tmp_path / "data").mkdir(); (tmp_path / "models").mkdir()
    (tmp_path / "data" / "catalog.json").write_text(json.dumps(CATALOG))
    (tmp_path / "models" / "box.v1.gltf.json").write_text(json.dumps(_box_gltf()))
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp_path))
    handler.func.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/index.html"
    srv.shutdown()


DIST = "() => R.cam.position.distanceTo(R.ctl.target)"


def _open(p, url, **ctx):
    try:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"no Chromium: {e}")
    pg = b.new_context(**ctx).new_page()
    try:
        pg.goto(url)
        pg.wait_for_function("typeof R !== 'undefined' && R && R.A.root", timeout=20000)
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"page did not load three.js (no network?): {e}")
    pg.wait_for_timeout(500)
    return b, pg


def _pinch(pg, spread: float):
    """Two fingers about the viewer's middle, moved apart (spread > 0) or together, in small steps."""
    r = pg.evaluate("() => { const b = R.renderer.domElement.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; }")
    cdp = pg.context.new_cdp_session(pg)
    cx, cy = r
    pts = lambda d: [{"x": cx - d, "y": cy, "id": 1}, {"x": cx + d, "y": cy, "id": 2}]  # noqa: E731
    d0 = 60.0
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": pts(d0)})
    for k in range(1, 11):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": pts(d0 + spread * k / 10)})
        pg.wait_for_timeout(20)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    pg.wait_for_timeout(600)


def test_a_phone_pinch_zooms(site):
    with pw.sync_playwright() as p:
        b, pg = _open(p, site, viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=2)
        try:
            d0 = pg.evaluate(DIST)
            _pinch(pg, 100)          # fingers apart: nearer
            d1 = pg.evaluate(DIST)
            _pinch(pg, -40)          # fingers together: further
            d2 = pg.evaluate(DIST)
        finally:
            b.close()
    assert d1 < d0 * 0.8, f"spreading two fingers did not bring the camera nearer: {d0:.2f} m to {d1:.2f} m"
    assert d2 > d1 * 1.1, f"closing two fingers did not take the camera away: {d1:.2f} m to {d2:.2f} m"


def test_a_desktop_wheel_zooms_once_and_a_slide_pans(site):
    with pw.sync_playwright() as p:
        b, pg = _open(p, site, viewport={"width": 1200, "height": 900})
        try:
            box = pg.evaluate("() => { const b = R.renderer.domElement.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; }")
            pg.mouse.move(*box)
            d0 = pg.evaluate(DIST)
            pg.mouse.wheel(0, 30)    # a trackpad slide (pixels, no Ctrl): pans, never zooms
            pg.wait_for_timeout(600)
            d1 = pg.evaluate(DIST)
            pg.keyboard.down("Control"); pg.mouse.wheel(0, 40); pg.keyboard.up("Control")   # a trackpad pinch
            pg.wait_for_timeout(600)
            d2 = pg.evaluate(DIST)
        finally:
            b.close()
    assert abs(d1 / d0 - 1) < 0.02, f"a two-finger slide zoomed: {d0:.3f} m to {d1:.3f} m"
    want = 1.4918  # exp(40 * 0.01), the page's own pinch rate, with nothing added by the orbit controls
    assert abs(d2 / d1 / want - 1) < 0.05, f"a trackpad pinch zoomed by {d2 / d1:.3f}, want {want:.3f}"
