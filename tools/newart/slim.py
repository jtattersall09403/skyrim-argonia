"""Slim a long weapon's pole to a measured hand size, by squeezing the real vertices toward the pole's own axis.
The pole's axis is fitted to the centres of its bare slices; each 1 cm slice below the head's socket is squeezed by the
factor that makes the bare pole `pole_cm` across (the grip band and butt cap, wider than the bare pole, get the same
factor, so they stay in proportion to it); the squeeze fades to nothing over the `fade_m` under the socket so the head
joins with no step. The pole's axis is also brought onto the model's Y axis (the donor's own), the lean eased out over the
`lean` metres under the socket. Triangles, texture places and the model's length are kept; the model may be shifted along Y
(`butt_y`) so the grip sits at the origin as the donor's does.
usage: slim.py in.glb out.glb socket_y [pole_cm=4.5] [fade_m=0.05] [butt_y]      (prints what it did)
       slim.py slices in.glb [step_m=0.01]                                      (the slice table: y, x and z extents in cm)"""
import sys, json, numpy as np, trimesh


def load(path):
    """The model's meshes with their node transforms applied: [(name, mesh)]."""
    sc = trimesh.load(path, force='scene'); out = []
    for n in sc.graph.nodes_geometry:
        T, gn = sc.graph.get(n); g = sc.geometry[gn].copy(); g.apply_transform(T); out.append((n, g))
    return out


def slices(V, step=0.01, hi=None):
    """[(y_mid, extent_x_m, extent_z_m, centre_xz)] per slice of `step` from the vertices, as the weapon measures were made."""
    lo = V[:, 1].min(); hi = V[:, 1].max() if hi is None else hi; rows = []
    for j in range(int(np.ceil((hi - lo) / step))):
        s = V[(V[:, 1] >= lo + j * step) & (V[:, 1] < lo + (j + 1) * step)]
        if len(s) >= 3: rows.append((lo + (j + .5) * step, float(np.ptp(s[:, 0])), float(np.ptp(s[:, 2])), s[:, [0, 2]].mean(0)))
    return rows


def slim(src, out, socket_y, pole_cm=4.5, fade=0.05, butt_y=None, lean=0.45, bare_max=0.082):
    parts = load(src); V = np.vstack([g.vertices for _, g in parts]); y0 = float(V[:, 1].min())
    rows = [r for r in slices(V, 0.01) if r[0] < socket_y - fade]
    d = np.array([(r[1] + r[2]) / 2 for r in rows]); yc = np.array([r[0] for r in rows]); ctr = np.array([r[3] for r in rows])
    use = (d < bare_max) & (yc > y0 + 0.05)                                                  # the bare pole's slices, not the cap or a band
    pd = np.interp(yc, yc[use], d[use]); pd = np.convolve(np.pad(pd, 4, mode='edge'), np.ones(9) / 9, 'valid')   # its diameter along its length, bands filled from neighbours
    fy = lambda y: np.interp(y, yc, (pole_cm / 100) / pd)                                    # the squeeze factor at height y
    ax = [np.polyfit(yc[use], ctr[use, k], 2) for k in (0, 1)]                               # the axis: a gentle curve through the bare slices' centres
    sc = trimesh.Scene()
    for n, g in parts:
        P = g.vertices.copy(); y = P[:, 1]; c = np.column_stack([np.polyval(ax[0], y), np.polyval(ax[1], y)])
        t = np.clip((socket_y - y) / fade, 0, 1); t = t * t * (3 - 2 * t)                    # 1 below the fade, 0 at the socket
        f = 1 + (fy(y) - 1) * t
        u = np.clip((socket_y - y) / lean, 0, 1); wc = u * u * (3 - 2 * u)                    # the axis is brought to the model's own Y axis, eased out over `lean` under the socket so the head keeps its place
        P[:, [0, 2]] = c * (1 - wc)[:, None] + (P[:, [0, 2]] - c) * f[:, None]
        if butt_y is not None: P[:, 1] += butt_y - y0
        g.vertices = P; sc.add_geometry(g, node_name=n)
    sc.export(out)
    V2 = np.vstack([g.vertices for g in sc.geometry.values()])
    return {"length_m": round(float(np.ptp(V2[:, 1])), 3), "y_range_m": [round(float(V2[:, 1].min()), 3), round(float(V2[:, 1].max()), 3)], "factor_range": [round(float(fy(yc).min()), 3), round(float(fy(yc).max()), 3)]}


def table(path, step=0.01):
    V = np.vstack([g.vertices for _, g in load(path)])
    return [(round(y, 3), round(a * 100, 1), round(b * 100, 1)) for y, a, b, _ in slices(V, step)]


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'slices':
        for r in table(a[2], float(a[3]) if len(a) > 3 else 0.01): print(*r)
    else:
        print(json.dumps(slim(a[1], a[2], float(a[3]), float(a[4]) if len(a) > 4 else 4.5, float(a[5]) if len(a) > 5 else 0.05, float(a[6]) if len(a) > 6 else None)))
