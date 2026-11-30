"""The Agaceph claw and the Lilmoth rapier, made by changing Animated Armoury's own models (their skeleton, hilt, origin
and axes kept) to the measures of docs/research/new-art/weapon-measures.md, on the real vertices, in the game's units
(70 to the metre; the claw runs along X, the rapier along Y; the hand holds the model's origin).
  claw   (Fists/IronClaw.nif):  the grip bar made a round 3.2 cm bar on the origin and the Y axis (the donor's was a 3.8 by
         2.5 cm oblong 0.1 cm off), its two end flanges round to 3.8 cm; each of the three blades bent into a curved talon
         from the socket outward (the arc keeps the donor's reach, the tip's x), thicker at its root.
  rapier (Rapier/IronRapier.nif): the grip made a straight round 3.0 cm (the donor's was a 1.7 to 2.4 cm taper, thinner
         than any Skyrim sword's) on the origin and the Y axis, the pommel knob in proportion, the guard bar's ends swept
         toward the blade tip; the cup, blade, origin and length are the donor's own.
The scabbards and blood overlays are not part of a model measured here. Textures are the donor's own.
usage: weapon_make.py claw|rapier|all [OUT_ROOT]      writes OUT_ROOT/<id>/made.glb, donor.glb and measures.json"""
import json, sys
from pathlib import Path
import numpy as np, trimesh
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.newart.weapon import shapes, to_scene, verts, UNITS_PER_M as U

AA = Path.home() / ".argonia/scratch/make1-weapons/aa/AnimatedArmouryDAR SSE/Data/Meshes/weapons/NewArmoury"
OUT = Path("/home/ubuntu/skyrim-argonia/out/newart")
CM = U / 100.0                                                    # game units in a centimetre


def components(P, I):
    """The vertex-index lists of a shape's connected pieces, by its own triangles."""
    return [np.array(sorted(c)) for c in trimesh.graph.connected_components(trimesh.Trimesh(P, I, process=False).edges)]


def round_to(P, idx, axis_cols, diameter_cm, centre_to_zero=True):
    """Bring the vertices `idx` onto a round section of `diameter_cm` about the model's axis (the origin of `axis_cols`): each
    vertex's offset from its piece's centre is scaled so the piece's extents in both columns are the diameter."""
    a, b = axis_cols; v = P[idx]
    for c in (a, b):
        lo, hi = v[:, c].min(), v[:, c].max(); mid, ext = (lo + hi) / 2, hi - lo
        P[idx, c] = (v[:, c] - mid) * (diameter_cm * CM / ext)


def make_claw(parts):
    for p in parts:
        P, I = p["P"], p["I"]
        if p["name"] != "IronClaws_Mtl_A": continue
        comps = components(P, I)
        bar = [c for c in comps if P[c][:, 2].max() < 2 * CM and abs(P[c][:, 1]).max() < 6.4 * CM]       # the grip bar's two halves (y within 6.4 cm of the origin)
        flange = [c for c in comps if P[c][:, 2].max() < 2 * CM and abs(P[c][:, 1]).max() >= 6.4 * CM]    # its end flanges
        bar_all = np.concatenate(bar)                                                                      # the bar, ring by ring along Y (its halves share their rings), each ring a 3.2 cm round on the axis
        for yl in np.unique(P[bar_all, 1].round(3)): round_to(P, bar_all[P[bar_all, 1].round(3) == yl], (0, 2), 3.2)
        for c in flange: round_to(P, c, (0, 2), 3.8)
        for c in comps:                                                                                    # a blade: its x runs past the socket
            if P[c][:, 0].max() < 28 * CM or len(c) != 45: continue
            s0, tip = 6.9 * CM, P[c][:, 0].max(); L = tip - s0
            R = 47 * CM; a_max = 0.5; k = L / (R * np.sin(a_max))                                              # the bend's radius, its end angle, and the stretch that keeps the tip's x
            y0 = (P[c][:, 1].min() + P[c][:, 1].max()) / 2; z0 = 10.2 * CM; orig = P[c].copy()
            for _ in range(4):                                                                             # the stretch is refined until the bent tip is at the donor's tip
                for j, i in enumerate(c):
                    x, y, z = orig[j]; s = max(x - s0, 0.0); t = s / L
                    if s > 0:
                        h = z - z0; a = s * k / R; r = R + h
                        P[i, 0] = s0 + r * np.sin(a); P[i, 2] = z0 - R + r * np.cos(a)
                    else: P[i, 0], P[i, 2] = x, z
                    P[i, 1] = y0 + (y - y0) * (1 + 0.45 * (1 - t) ** 1.5)                                   # thicker at the root, tapering to the point
                k *= L / (P[c][:, 0].max() - s0)
    return parts


def make_rapier(parts):
    for p in parts:
        P, I = p["P"], p["I"]
        if "Long" not in p["name"]: continue
        comps = components(P, I)
        for c in comps:
            v = P[c]; y0, y1 = v[:, 1].min() / CM, v[:, 1].max() / CM
            if len(c) == 85:                                                                              # the grip tube with its collar and ferrule: y -12.5 to 12.1
                for i in c:
                    y = P[i, 1] / CM
                    if y < 7.9:                                                                           # the collar and the grip's two end rings: all on one 3.0 cm round, on the axis
                        r = np.hypot(P[i, 0], P[i, 2] - 0.14 * CM)
                        if r > 1e-6:
                            tgt = 1.5 * CM if y > -12.4 else 1.1 * CM * 1.0
                            P[i, 0] = P[i, 0] / r * tgt; P[i, 2] = (P[i, 2] - 0.14 * CM) / r * tgt
                        else: P[i, 2] -= 0.14 * CM
                    else: P[i, 2] -= 0.14 * CM
            elif y1 < -12.2 or (y0 < -15 and y1 < -12):                                                    # the pommel knob (57 and 20 vertices): in proportion to the thicker grip
                P[c, 0] *= 1.25; P[c, 2] = (P[c, 2] - 0.1 * CM) * 1.25
            elif y0 >= 5.9 and y1 <= 7.2 and abs(v[:, 0]).max() / CM > 10:                            # the guard bar: its ends swept toward the tip
                P[c, 1] += 3.0 * CM * (np.abs(P[c, 0]) / (11.64 * CM)) ** 2
    return parts


def section_polygon(glb, y_cm, ax=1):
    """The closed outline, in the other two axes, of the real cut at `y_cm` along `ax` that encloses the model's own axis
    (x = z = 0): from the triangles cut by the plane, never a bounding box. Returns (points, centre, diameter_cm, extents_cm) or None."""
    sc = trimesh.load(glb, force="scene"); segs = []
    for n in sc.graph.nodes_geometry:
        T, gn = sc.graph.get(n); g = sc.geometry[gn].copy(); g.apply_transform(T)
        nrm = np.zeros(3); nrm[ax] = 1; o = np.zeros(3); o[ax] = y_cm / 100
        s = trimesh.intersections.mesh_plane(g, nrm, o)
        if len(s): segs.append(s)
    if not segs: return None
    S = np.vstack(segs); other = [a for a in (0, 1, 2) if a != ax]; S2 = S[:, :, other]
    key = lambda p: tuple(np.round(p, 5)); adj = {}
    for a, b in S2: adj.setdefault(key(a), []).append(key(b)); adj.setdefault(key(b), []).append(key(a))
    seen, loops = set(), []
    for k0 in adj:                                                                                        # chains of connected cut segments, each a closed loop when it returns
        if k0 in seen: continue
        stack, comp = [k0], []; seen.add(k0)
        while stack:
            k = stack.pop(); comp.append(k)
            for q in adj[k]:
                if q not in seen: seen.add(q); stack.append(q)
        loops.append(np.array(comp))
    def inside(poly, pt):                                                                                 # the loop's points ordered by angle about its centroid, then point-in-polygon
        c = poly.mean(0); ang = np.arctan2(poly[:, 1] - c[1], poly[:, 0] - c[0]); q = poly[np.argsort(ang)]
        x, y = pt; n = len(q); ins = False
        for i in range(n):
            x1, y1 = q[i]; x2, y2 = q[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: ins = not ins
        return ins
    hit = [l for l in loops if len(l) >= 6 and inside(l, (0.0, 0.0))]
    if not hit: return None
    l = max(hit, key=lambda l: len(l)) if len(hit) == 1 else min(hit, key=lambda l: np.ptp(l, axis=0).prod())   # the innermost loop that holds the axis
    c = (l.min(0) + l.max(0)) / 2; rad = np.hypot(*(l - l.mean(0)).T)
    return l, c, float(2 * rad.mean() * 100), (np.ptp(l, axis=0) * 100)


def grip_table(glb, y_range_cm, ax=1, step=1.0):
    """Per cut: y, the outline's mean diameter, its two extents and the distance of its centre from the axis, all in cm."""
    rows = []; y = y_range_cm[0]
    while y <= y_range_cm[1] + 1e-9:
        r = section_polygon(glb, y, ax)
        if r: rows.append(dict(at_cm=round(y, 1), diameter_cm=round(r[2], 2), extents_cm=[round(float(e), 2) for e in r[3]], centre_off_axis_cm=round(float(np.hypot(*r[1]) * 100), 2)))
        y += step
    return rows


def length_and_reach(glb, ax):
    V = verts(glb); return float(V[:, ax].max() - V[:, ax].min()), float(V[:, ax].min()), float(V[:, ax].max())


def build(which, root=OUT):
    spec = {"agaceph-claw": ("Fists/IronClaw.nif", make_claw, 1, (-3.0, 3.0), 0), "lilmoth-rapier": ("Rapier/IronRapier.nif", make_rapier, 1, (-11.0, 7.0), 1)}[which]
    nif, fn, ax, rng, longax = spec; d = Path(root) / which; d.mkdir(parents=True, exist_ok=True)
    to_scene(shapes(str(AA / nif))).export(d / "donor.glb")
    to_scene(fn(shapes(str(AA / nif)))).export(d / "made.glb")
    out = {}
    for ver, f in (("donor", d / "donor.glb"), ("made", d / "made.glb")):
        V = verts(f); ext = V.max(0) - V.min(0); L, lo, hi = length_and_reach(f, longax)
        out[ver] = dict(size_m=[round(float(e), 3) for e in ext], long_axis="XYZ"[longax], length_m=round(L, 3), tail_m=round(lo, 3), tip_m=round(hi, 3),
                        triangles=int(sum(len(g.faces) for g in trimesh.load(f, force="scene").geometry.values())),
                        grip_cuts=grip_table(f, rng))
    (d / "measures.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    for w in (["agaceph-claw", "lilmoth-rapier"] if sys.argv[1] == "all" else ["agaceph-claw" if sys.argv[1] == "claw" else "lilmoth-rapier"]):
        r = build(w, sys.argv[2] if len(sys.argv) > 2 else OUT)
        for ver, m in r.items():
            ds = [c["diameter_cm"] for c in m["grip_cuts"]]; off = [c["centre_off_axis_cm"] for c in m["grip_cuts"]]
            print(w, ver, "size_m", m["size_m"], "length", m["length_m"], "grip dia cm", (min(ds), max(ds)) if ds else None, "off-axis max cm", max(off) if off else None)
