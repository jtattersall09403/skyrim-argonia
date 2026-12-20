# ruff: noqa
"""Measure how makers lay plate settings, shelf runs and stacks in extracted interiors. Output groups.json."""
import json, math, re, statistics as st, collections, sys
from pathlib import Path
B = Path(__file__).resolve().parents[2] / "out" / "places" / "bundles"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
VAN = re.compile(r"^src\.(skyrim|dragonborn|scratch\.whiterunworld|candidate\.pale-capital)")

def cls(e, m):
    s = ((e or "") + " " + (m or "")).lower()
    if re.search(r"pressure|trap|bookshelfbookmarker|dummybook", s): return None
    for k, p in [("plate", r"(?<!pressure)(?<!pressure)plate(?!.*(pressure|trap))|platter"), ("bowl", r"bowl"), ("cup", r"cup|goblet|tankard|mug|chalice"),
                 ("knife", r"knife|dagger"), ("fork", r"fork"), ("spoon", r"spoon|ladle"),
                 ("jug", r"jug|pitcher|flagon|bottle|wine"),
                 ("food", r"food|bread|cheese|apple|potato|cabbage|leek|meat|fish|salmon|garlic|tomato|carrot|pie|sweetroll|stew|soup|ham|egg|gourd|ingest|venison|chicken|beef|pork|sausage|grape|pear")]:
        if re.search(p, s): return k
    return None
def is_table(e, m): return bool(re.search(r"table|counter|desk|bar\b", ((e or "")+" "+(m or "")).lower())) and not re.search(r"chair|stool|bench|candle|lantern|clutter", ((e or "")).lower())
def is_shelf(e, m): return bool(re.search(r"shelf|shelves|bookcase|cupboard|rack|sideboard|cabinet|dresser", (e or "").lower()+" "+(m or "").lower())) and not re.search(r"wardrobe|bedroll", (e or "").lower())
SMALL = {"clutter"}

def rot(dx, dy, yaw):  # world delta -> local frame of yaw
    c, s = math.cos(-yaw), math.sin(-yaw); return dx*c - dy*s, dx*s + dy*c
def wrap(a): return (a + math.pi) % (2*math.pi) - math.pi
def stats(v, nd=1):
    if not v: return None
    v = sorted(v); n = len(v)
    q = lambda p: v[min(n-1, int(n*p))]
    return {"n": n, "p10": round(q(.1), nd), "median": round(st.median(v), nd), "p90": round(q(.9), nd), "min": round(v[0], nd), "max": round(v[-1], nd)}

settings = []   # per plate
shelves = []
stackrows = []
cells_seen = 0
for src in sorted(B.glob("src.*")):
    if not (src/"bases.jsonl").exists() or not (src/"spaces").is_dir(): continue
    bases = {}
    for l in (src/"bases.jsonl").read_text().splitlines():
        r = json.loads(l); bases[r["key"]] = r
    for sp in sorted((src/"spaces").iterdir()):
        rf = sp/"refs.jsonl"
        if sp.name == "exterior" or not rf.exists(): continue
        cells_seen += 1
        refs = []
        for l in rf.read_text().splitlines():
            r = json.loads(l); b = bases.get(r.get("base"))
            if not b or b["kind"] in ("marker", "actor") or "disabled" in (r.get("flags") or []): continue
            bb = b.get("bounds")
            if not bb: continue
            sc = r.get("scale") or 1
            refs.append(dict(id=r["id"], e=b.get("edid"), m=b.get("model"), k=b["kind"], t=b["type"], p=r["pos"], yaw=r["rot"][2],
                             lo=[x*sc for x in bb[0]], hi=[x*sc for x in bb[1]], base=r["base"], c=cls(b.get("edid"), b.get("model"))))
        cell = f"{src.name}/{sp.name}"; van = bool(VAN.match(src.name))
        tables = [r for r in refs if is_table(r["e"], r["m"]) and r["k"] in ("static", "furniture", "clutter", "building", "other", "activator")]
        # (1) place settings
        plates = [r for r in refs if r["c"] == "plate"]
        sm = [r for r in refs if r["c"] and r["k"] in ("clutter",)]
        for pl in plates:
            px, py, pz = pl["p"]; top = pl["hi"][2]
            near = [o for o in sm if o is not pl and math.hypot(o["p"][0]-px, o["p"][1]-py) <= 40 and abs(o["p"][2]-pz) <= 40]
            # table: smallest table whose rotated footprint contains plate
            tb = None
            for t in tables:
                dx, dy = rot(px-t["p"][0], py-t["p"][1], t["yaw"])
                if t["lo"][0]-8 <= dx <= t["hi"][0]+8 and t["lo"][1]-8 <= dy <= t["hi"][1]+8 and abs(pz - (t["p"][2]+t["hi"][2])) < 40:
                    a = (t["hi"][0]-t["lo"][0])*(t["hi"][1]-t["lo"][1])
                    if tb is None or a < tb[1]: tb = (t, a)
            tfy = tb[0]["yaw"] if tb else 0.0
            items = []
            for o in near:
                dx, dy = o["p"][0]-px, o["p"][1]-py
                tx, ty = rot(dx, dy, tfy)          # in table frame (world if no table)
                lx, ly = rot(dx, dy, pl["yaw"])    # in plate frame
                items.append(dict(c=o["c"], edid=o["e"], dist=math.hypot(dx, dy), dz=o["p"][2]-pz, tx=tx, ty=ty, lx=lx, ly=ly,
                                  turn_plate=math.degrees(wrap(o["yaw"]-pl["yaw"])), turn_table=math.degrees(wrap(o["yaw"]-tfy)),
                                  on_plate=(math.hypot(dx, dy) <= 0.6*max(pl["hi"][0]-pl["lo"][0], 1) and pz+0.3*(top) <= o["p"][2] <= pz+top+12)))
            settings.append(dict(cell=cell, van=van, plate=pl["e"], table=tb[0]["e"] if tb else None, ptop=top,
                                 pyaw_table=math.degrees(wrap(pl["yaw"]-tfy)), items=items))
        # (2) shelves
        for sh in [r for r in refs if is_shelf(r["e"], r["m"]) and r["k"] in ("static", "furniture", "clutter", "container", "building", "other", "activator")]:
            w = sh["hi"][0]-sh["lo"][0]; d = sh["hi"][1]-sh["lo"][1]
            if min(w, d) < 8 or max(w, d) > 400: continue
            long_x = w >= d
            on = []
            for o in refs:
                if o is sh or o["k"] != "clutter" or re.search(r"bookshelfbookmarker|dummybook", (o["e"] or "").lower()): continue
                lx, ly = rot(o["p"][0]-sh["p"][0], o["p"][1]-sh["p"][1], sh["yaw"])
                if sh["lo"][0]-4 <= lx <= sh["hi"][0]+4 and sh["lo"][1]-4 <= ly <= sh["hi"][1]+4 and sh["lo"][2] <= o["p"][2]-sh["p"][2] <= sh["hi"][2]+4:
                    on.append((lx if long_x else ly, ly if long_x else lx, o, lx, ly))
            if len(on) < 2: continue
            bd = collections.defaultdict(list)
            for it in on: bd[round((it[2]["p"][2]-sh["p"][2])/6)].append(it)
            for z, its in bd.items():
                if len(its) < 3: continue
                its.sort(key=lambda t: t[0])
                rows = []
                for a, b2 in zip(its, its[1:]):
                    oa, ob = a[2], b2[2]
                    ax = lambda o: ((o["hi"][0]-o["lo"][0])*abs(math.cos(o["yaw"]-sh["yaw"]))+(o["hi"][1]-o["lo"][1])*abs(math.sin(o["yaw"]-sh["yaw"]))) if long_x else ((o["hi"][1]-o["lo"][1])*abs(math.cos(o["yaw"]-sh["yaw"]))+(o["hi"][0]-o["lo"][0])*abs(math.sin(o["yaw"]-sh["yaw"])))
                    # item extents along the run axis, approximated unrotated by shelf-aligned yaw (ignores item yaw)
                    centre = b2[0]-a[0]
                    edge = centre-(ax(oa)+ax(ob))/2
                    rows.append((centre, edge))
                turns = [abs(math.degrees(wrap(i[2]["yaw"]-sh["yaw"]))) for i in its]
                aligned = sum(1 for t in turns if t < 8 or abs(t-180) < 8 or abs(t-90) < 8)
                shelves.append(dict(cell=cell, van=van, shelf=sh["e"], n=len(its), board_z=its[0][2]["p"][2]-sh["p"][2],
                                    centres=[r[0] for r in rows], edges=[r[1] for r in rows], turns=turns, aligned=aligned,
                                    kinds=[i[2]["e"] for i in its], front_offsets=[i[1] for i in its]))
        # (3) stacks: same base, xy within 0.5*width, differing z
        small = [r for r in refs if r["k"] == "clutter"]
        by = collections.defaultdict(list)
        for r in small: by[r["base"]].append(r)
        for base, rs in by.items():
            if len(rs) < 2: continue
            rs.sort(key=lambda r: (r["p"][2]))
            w = min(r["hi"][0]-r["lo"][0], r["hi"][1]-r["lo"][1]); h = r["hi"][2]-r["lo"][2]
            if w <= 0 or h <= 0: continue
            used = set()
            for i, a in enumerate(rs):
                if i in used: continue
                chain = [a]
                for j in range(i+1, len(rs)):
                    c = rs[j]
                    if j in used: continue
                    last = chain[-1]
                    dz = c["p"][2]-last["p"][2]
                    if math.hypot(c["p"][0]-last["p"][0], c["p"][1]-last["p"][1]) <= 0.5*w and 0.15*h <= dz <= 1.6*h:
                        chain.append(c); used.add(j)
                if len(chain) >= 2:
                    for p, q in zip(chain, chain[1:]):
                        stackrows.append(dict(cell=cell, van=van, edid=a["e"], c=a["c"] or ("sack" if re.search("sack", (a["e"] or "").lower()) else "basket" if re.search("basket", (a["e"] or "").lower()) else "book" if a["k"] == "clutter" and a["t"] == "Book" else "other"),
                                              h=h, dzh=(q["p"][2]-p["p"][2])/h, dz=q["p"][2]-p["p"][2], dxy=math.hypot(q["p"][0]-p["p"][0], q["p"][1]-p["p"][1]),
                                              turn=abs(math.degrees(wrap(q["yaw"]-p["yaw"]))), size=len(chain), top=len(chain)))
json.dump(dict(cells=cells_seen, settings=settings, shelves=shelves, stacks=stackrows), open(OUT/"raw.json", "w"))

def ex(rows, key=lambda r: r["cell"], n=3):
    seen = []
    for r in rows:
        c = key(r)
        if c not in seen: seen.append(c)
        if len(seen) >= n: break
    return seen

res = {"cells_read": cells_seen}
# (1)
res["plates"] = len(settings)
res["plates_by_edid"] = collections.Counter(s["plate"] for s in settings).most_common(15)
withn = [s for s in settings if s["items"]]
res["plates_with_neighbours"] = len(withn)
res["plates_on_table_found"] = sum(1 for s in settings if s["table"])
res["plates_by_neighbour_count"] = dict(sorted(collections.Counter(len(s["items"]) for s in settings).items()))
kinds = collections.defaultdict(lambda: dict(rows=[], plates=set()))
for i, s in enumerate(settings):
    for it in s["items"]:
        kinds[it["c"]]["rows"].append((i, it)); kinds[it["c"]]["plates"].add(i)
res["setting_items"] = {}
for k, d in kinds.items():
    rows = [r[1] for r in d["rows"]]; cl = [settings[r[0]]["cell"] for r in d["rows"]]
    onp = [r for r in rows if r["on_plate"]]
    res["setting_items"][k] = dict(
        plates_with_kind=len(d["plates"]), plates_share=round(len(d["plates"])/max(len(settings), 1), 3), items=len(rows),
        per_plate_when_present=stats([sum(1 for it in settings[p]["items"] if it["c"] == k) for p in d["plates"]], 2),
        dist=stats([r["dist"] for r in rows]), dz=stats([r["dz"] for r in rows]),
        table_frame_x=stats([r["tx"] for r in rows]), table_frame_y=stats([r["ty"] for r in rows]),
        plate_frame_x=stats([r["lx"] for r in rows]), plate_frame_y=stats([r["ly"] for r in rows]),
        turn_vs_table_abs=stats([abs(r["turn_table"]) for r in rows]), turn_vs_plate_abs=stats([abs(r["turn_plate"]) for r in rows]),
        share_turn_vs_table_within10=round(sum(1 for r in rows if min(abs(r["turn_table"]) % 90, 90-abs(r["turn_table"]) % 90) < 10)/len(rows), 3),
        on_plate=len(onp), on_plate_share=round(len(onp)/len(rows), 3), on_plate_dz=stats([r["dz"] for r in onp]),
        top_edids=collections.Counter(r["edid"] for r in rows).most_common(6),
        example_cells=ex([settings[r[0]] for r in d["rows"]]))
foods_on = collections.Counter(it["edid"] for s in settings for it in s["items"] if it["c"] == "food" and it["on_plate"])
foods_off = collections.Counter(it["edid"] for s in settings for it in s["items"] if it["c"] == "food" and not it["on_plate"])
res["foods_on_plate"] = foods_on.most_common(20); res["foods_near_not_on"] = foods_off.most_common(10)
res["plates_with_food_on"] = sum(1 for s in settings if any(i["c"] == "food" and i["on_plate"] for i in s["items"]))
res["plate_yaw_vs_table_abs"] = stats([abs(s["pyaw_table"]) for s in settings if s["table"]])
res["plate_ex_cells"] = ex(settings)
# plates only on tables with ≥2 plates: spacing between plates
res["settings_vanilla_only"] = sum(1 for s in settings if s["van"])
# (2)
res["shelf_boards"] = len(shelves)
res["shelf_boards_vanilla"] = sum(1 for s in shelves if s["van"])
cent = [c for s in shelves for c in s["centres"]]; edg = [e for s in shelves for e in s["edges"]]
res["shelf_centre_spacing"] = stats(cent); res["shelf_edge_gap"] = stats(edg)
res["shelf_edge_gap_share"] = dict(overlap_lt0=round(sum(1 for e in edg if e < 0)/len(edg), 3), touching_0_5=round(sum(1 for e in edg if 0 <= e < 5)/len(edg), 3),
                                  small_5_15=round(sum(1 for e in edg if 5 <= e < 15)/len(edg), 3), gap_15_40=round(sum(1 for e in edg if 15 <= e < 40)/len(edg), 3), big_ge40=round(sum(1 for e in edg if e >= 40)/len(edg), 3))
tn = [t for s in shelves for t in s["turns"]]
res["shelf_item_turn_abs_vs_shelf"] = stats(tn)
res["shelf_item_aligned_share"] = round(sum(s["aligned"] for s in shelves)/len(tn), 3)
res["shelf_items_per_board"] = stats([s["n"] for s in shelves])
res["shelf_front_offset"] = stats([f for s in shelves for f in s["front_offsets"]])
res["shelf_kinds"] = collections.Counter(k for s in shelves for k in s["kinds"]).most_common(15)
res["shelf_by_shelfedid"] = collections.Counter(s["shelf"] for s in shelves).most_common(10)
res["shelf_ex_cells"] = ex(shelves)
# gap rows: share of boards having at least one gap >=40, and the median centre spacing per board
res["boards_with_a_gap_ge40"] = round(sum(1 for s in shelves if any(e >= 40 for e in s["edges"]))/len(shelves), 3)
res["board_median_edge_gap"] = stats([st.median(s["edges"]) for s in shelves])
# (3)
res["stack_pairs"] = len(stackrows)
res["stacks_by_class"] = {}
for c in sorted({r["c"] for r in stackrows}):
    rs = [r for r in stackrows if r["c"] == c]
    res["stacks_by_class"][c] = dict(pairs=len(rs), cells=len({r["cell"] for r in rs}), dz=stats([r["dz"] for r in rs]), dz_over_height=stats([r["dzh"] for r in rs], 2),
        xy_offset=stats([r["dxy"] for r in rs]), turn_abs=stats([r["turn"] for r in rs]), share_turned_gt10=round(sum(1 for r in rs if r["turn"] > 10)/len(rs), 3),
        height=stats([r["h"] for r in rs]), top_edids=collections.Counter(r["edid"] for r in rs).most_common(5), example_cells=ex(rs))
json.dump(res, open(OUT/"groups.json", "w"), indent=1, default=str)
print("cells", cells_seen, "plates", len(settings), "boards", len(shelves), "stackpairs", len(stackrows))
