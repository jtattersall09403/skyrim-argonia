"""Captures of made pieces beside the game's own neighbour, for the acceptance checklist (PROPOSAL section 9): per piece
one row of five views, front-on flat-lit, then from a standing eye at 2, 8 and 30 m, then from three-quarter.
usage: distances.py REF.glb OUT.png NAME=PIECE.glb [NAME=PIECE.glb ...]   (all GLBs under one folder; served from it)"""
import json, os, sys, threading, http.server, functools, socketserver, shutil, urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright


def face_on(glb: str) -> str:
    """A copy turned so the piece faces the camera, from its real vertices: its thinnest axis along Z (toward the
    viewer), of the other two the one nearer the vertical along Y, standing on the ground, centred. A path ending in
    ':flip' is turned the other way round (a two-faced piece, a disc or a drum, whose faces' normals cancel out)."""
    import numpy as np, trimesh
    flip = glb.endswith(":flip"); glb = glb[:-5] if flip else glb
    sc = trimesh.load(glb); v = sc.to_geometry().vertices; w, V = np.linalg.eigh(np.cov((v - v.mean(0)).T))
    thin, a, b = V[:, 0], V[:, 1], V[:, 2]
    main = max(sc.dump(), key=lambda g: len(g.faces))                   # the face that carries the picture: the busiest shape
    if ((main.area_faces[:, None] * main.face_normals).sum(0) @ thin < 0) != flip: thin = -thin
    up = a if abs(a[1]) > abs(b[1]) else b; up = up if up[1] > 0 else -up; side = np.cross(up, thin)
    R = np.eye(4); R[:3, :3] = np.array([side, up, thin])
    sc.apply_transform(R); bb = sc.bounds; sc.apply_translation([-(bb[0][0] + bb[1][0]) / 2, -bb[0][1], -(bb[0][2] + bb[1][2]) / 2])
    out = str(Path(glb).with_suffix(".faceon.glb")); sc.export(out); return out


def capture(ref: str, out: str, pieces: list) -> str:
    ref, pieces = face_on(ref), [(n, face_on(g)) for n, g in pieces]
    root = Path(os.path.commonpath([os.path.abspath(p) for p in [ref] + [g for _, g in pieces]]))
    root = root if root.is_dir() else root.parent
    shutil.copyfile(Path(__file__).with_name("distances.html"), root / "_distances.html")
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root)); H.log_message = lambda *a, **k: None
    srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    rel = lambda p: "/" + os.path.relpath(os.path.abspath(p), root)
    qs = urllib.parse.urlencode({"ref": rel(ref), "rows": json.dumps([[n, rel(g)] for n, g in pieces])})
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 2140, "height": 300})
        pg.goto(f"http://127.0.0.1:{port}/_distances.html?{qs}")
        pg.wait_for_function("document.title==='done'||document.title==='error'", timeout=300000)
        t = pg.title(); pg.screenshot(path=out, full_page=True); b.close()
    srv.shutdown(); (root / "_distances.html").unlink()
    return t


if __name__ == "__main__":
    print(capture(sys.argv[1], sys.argv[2], [a.split("=", 1) for a in sys.argv[3:]]))
