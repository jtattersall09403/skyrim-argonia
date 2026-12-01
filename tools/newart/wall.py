"""A made piece hung where it will hang, beside its comparator, in one scene: each piece a GLB placed as a reference is
(position in metres, turn in degrees about x, y, z, scale), a 1.8 m standing figure for size, seen from a standing eye
at the views the scene names. The sign recipe's comparison: the piece and the game's own sign on one wall, at 2, 8 and
15 m and at an angle (docs/research/new-art/signs-how-skyrim-does-it.md, section 6).
usage: wall.py SCENE.json OUT.png    SCENE: {"pieces": [{"url": path, "pos": [x,y,z], "rot": [x,y,z], "scale": s}],
                                             "figure": [x, z], "px": [w, h] of a view, "views": [[label, cx, cy, cz, lx, ly, lz, fov?]]}
Paths are relative to the scene file's folder, which is served."""
import json, sys, threading, http.server, functools, socketserver, shutil, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright


def capture(scene_path: str, out: str) -> str:
    root = Path(scene_path).resolve().parent; scene = json.loads(Path(scene_path).read_text())
    for p in scene["pieces"]: p["url"] = "/" + p["url"]
    shutil.copyfile(Path(__file__).with_name("wall.html"), root / "_wall.html")
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root)); H.log_message = lambda *a, **k: None
    srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pw, ph = scene.get("px", [480, 320]); pg = b.new_page(viewport={"width": (pw + 10) * len(scene["views"]), "height": ph + 10})
        pg.goto(f"http://127.0.0.1:{port}/_wall.html?" + urllib.parse.urlencode({"scene": json.dumps(scene)}))
        pg.wait_for_function("document.title==='done'||document.title==='error'", timeout=300000)
        t = pg.title(); pg.screenshot(path=out, full_page=True); b.close()
    srv.shutdown(); (root / "_wall.html").unlink()
    return t


if __name__ == "__main__":
    print(capture(sys.argv[1], sys.argv[2]))
