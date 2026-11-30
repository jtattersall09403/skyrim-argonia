"""Hand-held weapons made by changing a donor's own model (a mod's or the game's), kept in the game's own axes and put in
metres (70 game units to the metre) with the model's origin untouched, so the hand's place is the number it is in the
game: nothing is centred or turned. Measured from the real triangles, cut by a plane every centimetre along the long axis
(never a bounding box). Everything written is outside git (out/newart/).
usage: weapon.py scene NIF out.glb [px]            the donor's visible lit shapes (no scabbard, no blood) as a GLB
       weapon.py slices GLB AXIS                   the slice table (AXIS 0, 1 or 2): cm along, the two extents, the centre
       weapon.py view OUT.png TITLE=GLB [...] [--frame=CM --cy=CM]   broad face, edge and end-on views of every model, one scale; --frame zooms on the origin (CM across, centred CM along the long axis)"""
import io, json, os, sys, threading, http.server, functools, socketserver, shutil
from pathlib import Path
import numpy as np, trimesh
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.newart.held import reader
from tools.places.assets.nifglb import dump
from tools.places.assets.dds import decode

UNITS_PER_M = 70.0


def shapes(key: str, drop=("scb", "blood", "scabbard", "bld")):
    """[(name, P in the root's frame in game units, triangles I, UV, diffuse picture, normal picture, shape)] of a NIF's lit shapes."""
    key, read = reader(key); d = dump(read(key)); out = []
    for s in d["shapes"]:
        if s.get("hidden") or (s.get("shader") or {}).get("type") != "BSLightingShaderProperty" or s.get("P") is None: continue
        if any(w in s["name"].lower() for w in drop): continue
        m = np.array(s["m"], float).reshape(3, 4); P = np.asarray(s["P"], float) @ m[:, :3].T + m[:, 3]
        uv = np.asarray(s["UV"], float) * np.asarray(s["shader"].get("uv_scale", [1, 1])) + np.asarray(s["shader"].get("uv_offset", [0, 0]))
        tex = [t.lower().replace("\\", "/") for t in s.get("tex") or []]
        img = decode(read(tex[0])) if tex and tex[0] and read(tex[0]) else None
        nrm = decode(read(tex[1])) if len(tex) > 1 and tex[1] and read(tex[1]) else None
        out.append(dict(name=s["name"], P=P, I=np.asarray(s["I"]), UV=uv, img=img, nrm=nrm, tex=tex))
    return out


def to_scene(parts, px=1024) -> trimesh.Scene:
    sc = trimesh.Scene()
    for p in parts:
        mesh = trimesh.Trimesh(p["P"] / UNITS_PER_M, p["I"], process=False); uv = p["UV"].copy(); uv[:, 1] = 1 - uv[:, 1]
        img, nrm = p["img"], p["nrm"]
        if img is not None: img = img.convert("RGB"); img.thumbnail((px, px))
        if nrm is not None: nrm = nrm.convert("RGB"); nrm.thumbnail((px // 2, px // 2))
        mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=trimesh.visual.material.PBRMaterial(baseColorTexture=img, normalTexture=nrm, metallicFactor=0.0, roughnessFactor=0.85, doubleSided=True))
        sc.add_geometry(mesh, node_name=p["name"])
    return sc


def slices(V, axis, step=0.01):
    """[(cm along the axis (slice middle), extent over the first other axis (m), extent over the second (m), centre of the two)] per slice of `step` from the real vertices."""
    o = [a for a in (0, 1, 2) if a != axis]; lo = V[:, axis].min(); hi = V[:, axis].max(); rows = []
    for j in range(int(np.ceil((hi - lo) / step))):
        s = V[(V[:, axis] >= lo + j * step) & (V[:, axis] < lo + (j + 1) * step)]
        if len(s) >= 3: rows.append(((lo + (j + .5) * step) * 100, float(np.ptp(s[:, o[0]])), float(np.ptp(s[:, o[1]])), ((s[:, o[0]].min() + s[:, o[0]].max()) / 2, (s[:, o[1]].min() + s[:, o[1]].max()) / 2)))
    return rows


def verts(glb):
    sc = trimesh.load(glb, force="scene"); out = []
    for n in sc.graph.nodes_geometry:
        T, gn = sc.graph.get(n); g = sc.geometry[gn].copy(); g.apply_transform(T); out.append(g.vertices)
    return np.vstack(out)


def view(out: str, items: list, w=420, h=560, frame=None, cy=0.0) -> str:
    """One row per view (side, end-on from the tip, top), one column per model, every model on the same origin (a cross), each
    panel at one scale (the largest model's); long axis along the model's Y (or X for `x:` titles)."""
    import urllib.parse
    from playwright.sync_api import sync_playwright
    root = Path(os.path.commonpath([os.path.abspath(g) for _, g in items])); root = root if root.is_dir() else root.parent
    shutil.copyfile(Path(__file__).with_name("weapon_view.html"), root / "_weapon_view.html")
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root)); H.log_message = lambda *a, **k: None
    srv = socketserver.TCPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
    qs = urllib.parse.urlencode({"rows": json.dumps([[n, "/" + os.path.relpath(os.path.abspath(g), root)] for n, g in items]), **({"frame": frame, "cy": cy} if frame else {})})
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": w * len(items) + 20, "height": 300}); pg.on("console", lambda m: print("page:", m.text)); pg.on("pageerror", lambda e: print("page error:", e))
        pg.goto(f"http://127.0.0.1:{port}/_weapon_view.html?{qs}")
        pg.wait_for_function("document.title==='done'||document.title==='error'", timeout=120000)
        t = pg.title(); pg.screenshot(path=out, full_page=True); b.close()
    srv.shutdown(); (root / "_weapon_view.html").unlink(); return t


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "scene": to_scene(shapes(sys.argv[2]), int(sys.argv[4]) if len(sys.argv) > 4 else 1024).export(sys.argv[3])
    elif c == "slices":
        for y, a, b, ctr in slices(verts(sys.argv[2]), int(sys.argv[3])): print(f"{y:7.1f} cm  {a * 100:5.1f} x {b * 100:5.1f} cm  centre {ctr[0] * 100:5.1f} {ctr[1] * 100:5.1f}")
    elif c == "view":
        fr = [a for a in sys.argv[3:] if a.startswith("--frame=")]; cy = [a for a in sys.argv[3:] if a.startswith("--cy=")]
        print(view(sys.argv[2], [a.split("=", 1) for a in sys.argv[3:] if not a.startswith("--")], frame=float(fr[0][8:]) if fr else None, cy=float(cy[0][5:]) if cy else 0.0))
