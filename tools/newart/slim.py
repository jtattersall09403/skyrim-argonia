"""Slim a long weapon's pole to a measured hand size, by squeezing the real vertices toward the pole's own axis.
The pole's axis is fitted to the centres of its bare slices; each 1 cm slice below the head's socket is squeezed by the
factor that makes the bare pole `pole_cm` across (the grip band and butt cap, wider than the bare pole, get the same
factor, so they stay in proportion to it); the squeeze fades to nothing over the `fade_m` under the socket so the head
joins with no step. Every slice of the hand span (-0.30 to 0.44 m, its grip band included) is brought to the same width, so
nothing wider than the pole is under the hands. The pole's own centre line (smoothed over 7 cm) is made the model's Y axis, the
donor's, along its whole length; the head above the socket is carried sideways as one with it. Triangles, texture places and the model's length are kept; the model may be shifted along Y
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
    """[(y_mid, extent_x_m, extent_z_m, mid-extent centre_xz)] per slice of `step` from the vertices, as the weapon measures were made."""
    lo = V[:, 1].min(); hi = V[:, 1].max() if hi is None else hi; rows = []
    for j in range(int(np.ceil((hi - lo) / step))):
        s = V[(V[:, 1] >= lo + j * step) & (V[:, 1] < lo + (j + 1) * step)]
        if len(s) >= 3: rows.append((lo + (j + .5) * step, float(np.ptp(s[:, 0])), float(np.ptp(s[:, 2])), (s[:, [0, 2]].min(0) + s[:, [0, 2]].max(0)) / 2))
    return rows


def slim(src, out, socket_y, pole_cm=4.5, fade=0.05, butt_y=None, hand=(-0.30, 0.44), passes=2):
    """Squeeze, straighten and shift as the module's docstring says. `socket_y` is in the source's Y; `hand` is the span (m, in the
    output's Y, after the shift) whose every slice is brought to `pole_cm`, ornament on it included. The factors are read per 1 cm
    slice and laid between slices, so each of the `passes` measures what the last one left and corrects it."""
    parts = load(src); sh = 0.0 if butt_y is None else butt_y - float(np.vstack([g.vertices for _, g in parts])[:, 1].min())
    for i in range(passes): fac = _pass(parts, socket_y + (sh if i else 0.0), pole_cm, fade, hand, 0.0 if i else sh, i == 0)
    sc = trimesh.Scene()
    for n, g in parts: sc.add_geometry(g, node_name=n)
    sc.export(out)
    V2 = np.vstack([g.vertices for g in sc.geometry.values()])
    return {"length_m": round(float(np.ptp(V2[:, 1])), 3), "y_range_m": [round(float(V2[:, 1].min()), 3), round(float(V2[:, 1].max()), 3)], "first_pass_factor_range": [round(float(fac.min()), 3), round(float(fac.max()), 3)]}


def _pass(parts, socket_y, pole_cm, fade, hand, shift, first=True, bare_max=0.082):
    """One squeeze and straightening of `parts` in place, then moved up by `shift` (the first pass only); returns the factors."""
    V = np.vstack([g.vertices for _, g in parts]); y0 = float(V[:, 1].min())
    rows = [r for r in slices(V, 0.01) if r[0] < socket_y]
    yc = np.array([r[0] for r in rows]); d = np.array([(r[1] + r[2]) / 2 for r in rows]); ctr = np.array([r[3] for r in rows])   # per slice: height, diameter, centre of its extents
    use = (d < bare_max) & (yc > y0 + 0.05)                                                  # the bare pole's slices, not the cap or a band
    pd = np.interp(yc, yc[use], d[use]); pd = np.convolve(np.pad(pd, 4, mode='edge'), np.ones(9) / 9, 'valid')   # the bare pole's diameter along its length
    ds = np.array([np.median(d[max(i - 1, 0):i + 2]) for i in range(len(d))])               # each slice's own diameter, steadied by its neighbours
    w = np.clip(np.minimum(yc + shift - hand[0], hand[1] - yc - shift) / 0.03, 0, 1); w = w * w * (3 - 2 * w)  # 1 on the hand span, easing out over 3 cm at its ends
    fac = (pole_cm / 100) / (pd * (1 - w) + ds * w)                                           # the squeeze factor per slice
    if not first: fac = 1 + (fac - 1) * w                                                     # later passes only touch the hand span
    k = np.column_stack([np.convolve(np.pad(ctr[:, j], 3, mode='edge'), np.ones(7) / 7, 'valid') for j in (0, 1)])   # the pole's own centre line, per slice, bands and cap on it too
    for n, g in parts:
        P = g.vertices.copy(); y = P[:, 1]; yy = np.minimum(y, socket_y)                      # the head above the socket moves as one with its last slice
        c = np.column_stack([np.interp(yy, yc, k[:, 0]), np.interp(yy, yc, k[:, 1])])
        t = np.clip((socket_y - y) / fade, 0, 1); t = t * t * (3 - 2 * t)                    # 1 below the fade, 0 at the socket
        f = 1 + (np.interp(y, yc, fac) - 1) * t
        P[:, [0, 2]] = (P[:, [0, 2]] - c) * f[:, None]                                       # about the pole's centre line, which becomes the Y axis
        P[:, 1] += shift; g.vertices = P
    return fac


def table(path, step=0.01):
    V = np.vstack([g.vertices for _, g in load(path)])
    return [(round(y, 3), round(a * 100, 1), round(b * 100, 1)) for y, a, b, _ in slices(V, step)]


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'slices':
        for r in table(a[2], float(a[3]) if len(a) > 3 else 0.01): print(*r)
    else:
        print(json.dumps(slim(a[1], a[2], float(a[3]), float(a[4]) if len(a) > 4 else 4.5, float(a[5]) if len(a) > 5 else 0.05, float(a[6]) if len(a) > 6 else None)))
