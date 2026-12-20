# ruff: noqa
"""roles.py [outdir] -- where makers put furniture/containers relative to walls, hearths, doors, beds, tables, stairs.
Reads every interior of out/places/bundles/src.*, writes roles.json + raw.json. Self-contained (role words copied from
tools.places.maker_spots.ROLES; room kinds from tools.places.room_census.KINDS; shell as interiors.shell_plan)."""
import json, math, re, sys, collections, statistics as st
from pathlib import Path
import numpy as np

def hull_eq(P):
    P = sorted(set(map(tuple, np.round(P, 3).tolist())))
    def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo = []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    up = []
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    H = lo[:-1]+up[:-1]
    if len(H) < 3: raise ValueError
    eq = []
    for i in range(len(H)):   # CCW polygon: outward normal = (dy, -dx)
        a, b = np.array(H[i]), np.array(H[(i+1) % len(H)]); d = b-a; n = np.array([d[1], -d[0]]); n = n/np.linalg.norm(n)
        eq.append([n[0], n[1], -float(n @ a)])
    return np.array(eq)
REPO = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from tools.places.maker_spots import role_of
from tools.places.room_census import kind_of
B = REPO / "out/places/bundles"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
SHELL = re.compile(r"wall|floor|interior|shell|ceiling|roof|corner|platform|plank|hut|house|room|cave|hall|stair|corridor|tunnel", re.I)
HEARTH = re.compile(r"hearth|fireplace|firepit|campfire|cookingspit|fire", re.I)
NOTFIRE = re.compile(r"firewood|fireweed|firefl|fireshield|firebomb|firebrand|firelight|fireresist|firethorn|firewalk", re.I)
STAIR = re.compile(r"stair|steps|ramp|ladder", re.I)
ROLE_KINDS = ("furniture", "container", "static", "clutter", "building", "other", "activator")

def mat(pos, rot, sc):
    def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
    def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
    def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
    R = rx(-rot[0]) @ ry(-rot[1]) @ rz(-rot[2])
    return R * (sc or 1), np.array(pos, float)

def corners(b, R, t):
    lo, hi = b
    pts = [R @ np.array([x, y, z]) + t for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    return np.array(pts)

def stats(v, nd=1):
    v = sorted(x for x in v if x is not None and math.isfinite(x))
    if not v: return {"n": 0, "p10": None, "median": None, "p90": None}
    n = len(v); q = lambda p: v[min(n-1, int(n*p))]
    return {"n": n, "p10": round(q(.1), nd), "median": round(st.median(v), nd), "p90": round(q(.9), nd)}
def share(v):
    v = [x for x in v if x is not None]
    return {"n": len(v), "share": round(sum(1 for x in v if x)/len(v), 3)} if v else {"n": 0, "share": None}
def ang(a): return abs((a + 180) % 360 - 180)

pieces_out = []
cells = 0; nohull = 0
for src in sorted(B.glob("src.*")):
    if not (src/"bases.jsonl").exists() or not (src/"spaces").is_dir(): continue
    bases = {}
    for l in (src/"bases.jsonl").read_text().splitlines():
        r = json.loads(l); bases[r["key"]] = r
    for sp in sorted((src/"spaces").iterdir()):
        rf = sp/"refs.jsonl"
        if sp.name == "exterior" or not rf.exists(): continue
        kind = kind_of(sp.name); cell = f"{src.name}/{sp.name}"
        refs = []
        for l in rf.read_text().splitlines():
            r = json.loads(l); b = bases.get(r.get("base"))
            if not b or b["kind"] in ("marker", "actor") or "disabled" in (r.get("flags") or []): continue
            if not b.get("bounds") or not r.get("pos"): continue
            R, t = mat(r["pos"], r["rot"], r.get("scale"))
            ed = b.get("edid") or ""; md = b.get("model") or ""
            cs = corners(b["bounds"], R, t)
            refs.append(dict(e=ed, m=md, k=b["kind"], R=R, t=t, cs=cs, b=b["bounds"], sc=r.get("scale") or 1, name=f"{ed} {md}"))
        cells += 1
        # shell hull
        pts = []
        for p in refs:
            if p["k"] not in ("building", "static"): continue
            area = (p["b"][1][0]-p["b"][0][0])*(p["b"][1][1]-p["b"][0][1])*p["sc"]**2
            p["shell"] = bool(SHELL.search(p["e"]) or area > 250000)
            if p["shell"]: pts.extend(p["cs"][:, :2].tolist())
        hull = None
        if len(pts) >= 4:
            try:
                hull = hull_eq(np.array(pts))  # n.x + d <= 0 inside
            except Exception: pass
        if hull is None: nohull += 1; continue
        hearths = [p["t"][:2] for p in refs if p["k"] not in ("tree", "rock") and HEARTH.search(p["name"]) and not NOTFIRE.search(p["name"])]
        doors = [p["t"][:2] for p in refs if p["k"] == "door"]
        stairs = [p for p in refs if STAIR.search(p["name"]) and p["k"] in ("building", "static", "furniture", "other")]
        items = []
        for p in refs:
            if p.get("shell") or p["k"] not in ROLE_KINDS: continue
            role = role_of({"edid": p["e"], "model": p["m"]})
            if role in (None, "access"): continue
            if p["k"] in ("building",) : continue
            ext = p["b"][1][0]-p["b"][0][0], p["b"][1][1]-p["b"][0][1]
            if max(ext)*p["sc"] > 400 or max(ext) < 4: continue
            items.append(dict(p=p, role=role, c=np.mean(p["cs"][:, :2], axis=0)))
        for it in items:
            p = it["p"]; xy = p["cs"][:, :2]
            # footprint = 4 distinct xy corners
            fp = xy[[0, 2, 6, 4]]  # (lo,lo),(lo,hi),(hi,hi),(hi,lo) in (x,y) order of corners()
            c = it["c"]
            d = -(hull[:, :2] @ fp.T + hull[:, 2:3])  # facets x corners inward distance
            if (-(hull[:, :2] @ c + hull[:, 2])).min() < -20: continue   # centre outside the shell
            dm = d.min(axis=1); fi = int(dm.argmin()); gap = max(0.0, float(dm[fi]))
            n_in = -hull[fi, :2]           # inward normal
            wall_dir = np.array([-n_in[1], n_in[0]])
            lx = np.array([p["R"][0, 0], p["R"][1, 0]]); ly = np.array([p["R"][0, 1], p["R"][1, 1]])
            ex, ey = (p["b"][1][0]-p["b"][0][0]), (p["b"][1][1]-p["b"][0][1])
            long_u = (lx if ex >= ey else ly); long_u = long_u/np.linalg.norm(long_u)
            par = ang(math.degrees(math.acos(max(-1, min(1, abs(float(long_u @ wall_dir))))))) <= 15
            fr = ly/np.linalg.norm(ly)   # local +Y; the other candidate is -fr
            fin_p = bool(fr @ n_in > 0)
            # hearth
            hd = min((float(np.linalg.norm(h-c)) for h in hearths), default=None)
            # door
            dd = None; dxy = None
            if doors:
                dd = min(float(np.linalg.norm(q-c)) for q in doors); dxy = min(doors, key=lambda q: np.linalg.norm(q-c))
            # corner: two non-parallel walls within 40
            near = [i for i in range(len(dm)) if dm[i] <= 40]
            corner = any(abs(hull[i, 0]*hull[j, 1]-hull[i, 1]*hull[j, 0]) > 0.7 for i in near for j in near if i < j)
            # under stair
            ustair = False
            for s in stairs:
                if s is p: continue
                sp_ = s["cs"][:, :2]; lo_, hi_ = sp_.min(0), sp_.max(0)
                if lo_[0]-10 <= c[0] <= hi_[0]+10 and lo_[1]-10 <= c[1] <= hi_[1]+10 and p["t"][2] < s["cs"][:, 2].max()-60: ustair = True; break
            it.update(dict(cell=cell, kind=kind, gap=gap, par=bool(par), fin_p=fin_p, hd=hd, dd=dd, dxy=dxy,
                           corner=bool(corner), ustair=ustair, fr=fr, n_in=n_in, ex=ex*p["sc"], ey=ey*p["sc"], long_u=long_u, fpmin=dm,
                           headdist=None))
            # distance of centre to nearest wall (for head end of beds)
            it["cwall"] = float((-(hull[:, :2] @ c + hull[:, 2])).min())
            it["hull"] = hull
        items = [i for i in items if "gap" in i]
        beds = [i for i in items if i["role"] in ("bed", "bedroll")]
        tables = [i for i in items if i["role"] == "table"]
        for it in items:
            c = it["c"]; fr = it["fr"]
            # (d) chest vs bed
            it["bed"] = None
            if it["role"] == "chest" and beds:
                bb = min(beds, key=lambda b: np.linalg.norm(b["c"]-c))
                bd = float(np.linalg.norm(bb["c"]-c))
                u = bb["long_u"]; v = np.array([-u[1], u[0]])
                L = max(bb["ex"], bb["ey"])/2; W = min(bb["ex"], bb["ey"])/2
                hull_ = bb["hull"]
                def wd(pt): return float((-(hull_[:, :2] @ pt + hull_[:, 2])).min())
                head = 1 if wd(bb["c"]+u*L) < wd(bb["c"]-u*L) else -1   # head end = end nearer a wall
                a = float((c-bb["c"]) @ u)*(-head); lat = abs(float((c-bb["c"]) @ v))
                if bd > 400: rel = None
                elif a > L and a-L <= 150 and lat <= W+50: rel = "foot"
                elif lat > W and lat-W <= 150 and abs(a) <= L+50: rel = "side"
                else: rel = "elsewhere"
                it["bed"] = (rel, bd, bb["role"], bb["cell"] if "cell" in bb else None)
            # (e) seat vs table
            it["tab_d"] = None; it["ftab_p"] = None
            if it["role"] == "seat" and tables:
                tb = min(tables, key=lambda b: np.linalg.norm(b["c"]-c))
                it["tab_d"] = float(np.linalg.norm(tb["c"]-c))
                dirv = (tb["c"]-c)/max(np.linalg.norm(tb["c"]-c), 1e-6)
                it["ftab_p"] = bool(fr @ dirv > math.cos(math.radians(45)))
                it["ftab_m"] = bool(-fr @ dirv > math.cos(math.radians(45)))
            # (f) counter vs door angle (front +Y); angle to door direction
            it["cd_p"] = None
            if it["role"] == "counter" and it["dxy"] is not None:
                dv = it["dxy"]-c; dv = dv/max(np.linalg.norm(dv), 1e-6)
                it["cd_p"] = math.degrees(math.acos(max(-1, min(1, float(fr @ dv)))))
            pieces_out.append(it)
print("cells", cells, "no hull", nohull, "pieces", len(pieces_out), file=sys.stderr)

# front sign per role: seats by table share; others by faces-into-room among pieces against a wall (gap<60)
sign = {}
by_role = collections.defaultdict(list)
for it in pieces_out: by_role[it["role"]].append(it)
calib = {}
for role, rs in by_role.items():
    if role == "seat":
        tt = [r for r in rs if r["ftab_p"] is not None and r["tab_d"] < 200]
        pp = sum(r["ftab_p"] for r in tt); mm = sum(r["ftab_m"] for r in tt)
        sign[role] = 1 if pp >= mm else -1; calib[role] = dict(basis="seats within 200 of a table facing it", n=len(tt), plus_y=pp, minus_y=mm)
    else:
        ww = [r for r in rs if r["gap"] < 60]
        pp = sum(r["fin_p"] for r in ww); mm = len(ww)-pp
        sign[role] = 1 if pp >= mm else -1; calib[role] = dict(basis="pieces within 60 of a wall: front into room", n=len(ww), plus_y=pp, minus_y=mm)

def summarise(rs, role):
    s = sign[role]
    near = [r for r in rs if r["gap"] <= 100]
    out = {"n": len(rs), "wall_gap": stats([r["gap"] for r in rs]),
           "against_wall_share": round(len(near)/len(rs), 3),
           "parallel_share": share([r["par"] for r in near]),
           "faces_in_share": share([(r["fin_p"] if s == 1 else not r["fin_p"]) for r in near]),
           "hearth_dist": stats([r["hd"] for r in rs]),
           "door_dist": stats([r["dd"] for r in rs]),
           "in_door_swing_share": share([(r["dd"] <= 100) if r["dd"] is not None else None for r in rs]),
           "corner_share": share([r["corner"] for r in rs]),
           "near_hearth_share": share([(r["hd"] <= 150) if r["hd"] is not None else None for r in rs]),
           "under_stair_share": share([r["ustair"] for r in rs])}
    ch = [r["bed"] for r in rs if r["bed"] and r["bed"][0]]
    out["bed_rel"] = {"n": len(ch), "dist": stats([b[1] for b in ch]), **{k: round(sum(1 for b in ch if b[0] == k)/len(ch), 3) for k in ("foot", "side", "elsewhere")}} if ch else {"n": 0}
    out["table_dist"] = stats([r["tab_d"] for r in rs])
    out["faces_table_share"] = share([((r["ftab_p"] if s == 1 else r["ftab_m"]) if r["tab_d"] is not None and r["tab_d"] <= 200 else None) for r in rs]) if role == "seat" else {"n": 0, "share": None}
    out["counter_door_angle"] = stats([(r["cd_p"] if s == 1 else 180-r["cd_p"]) if r["cd_p"] is not None else None for r in rs], 0)
    out["examples"] = list(dict.fromkeys(r["cell"] for r in rs))[:3]
    return out

res = {}
for role, rs in by_role.items():
    res[role] = {"all": summarise(rs, role)}
    kc = collections.defaultdict(list)
    for r in rs: kc[r["kind"]].append(r)
    for k, v in sorted(kc.items(), key=lambda kv: -len(kv[1])):
        if len(v) >= 10: res[role][k] = summarise(v, role)
res["_meta"] = {"cells_with_hull": cells-nohull, "cells_no_hull": nohull, "pieces": len(pieces_out), "front_axis": {r: ("+Y" if s == 1 else "-Y") for r, s in sign.items()}, "calibration": calib,
                "rooms_per_kind": dict(collections.Counter(kind for kind in {(i["cell"], i["kind"]) for i in pieces_out} and [k for _, k in {(i["cell"], i["kind"]) for i in pieces_out}]))}
json.dump(res, open(OUT/"roles.json", "w"), indent=1)
json.dump([dict(role=i["role"], kind=i["kind"], cell=i["cell"], edid=i["p"]["e"], gap=round(i["gap"], 1)) for i in pieces_out], open(OUT/"raw.json", "w"))
print(json.dumps(res["_meta"], indent=1))
