"""Helstrom as it stands, by measure alone: the numbers a rebuild has to fit, and the plan drawn from them.

    ~/.argonia/bin/heavy ~/.argonia/venv/bin/python newworld/proposals/helstrom-rebuild/measure.py read CACHE
    ~/.argonia/venv/bin/python newworld/proposals/helstrom-rebuild/measure.py write CACHE

`read` opens the built place (seconds outdoors, a minute or two for the rooms) and keeps its measures in CACHE, outside
the repository. `write` makes data/*.json and plan.svg from CACHE and the place's own files. What is written is place,
size, turn and a plain word for each thing: no model, picture, outline or file name of the game or of a mod.

Metres, from the city tree's trunk: x east, y north, z up, turns in degrees clockwise from north. data/README.md has the rest.
"""
import collections
import json
import math
import pathlib
import pickle
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLACE = ROOT / "newworld/places/helstrom"
U = 70.0
OX, OY, OZ = -67768.0, 53636.0, 77.0

# number: (our key of the room behind its door, name, district, body)
B = {
    1: ("HR01PilgrimsRest", "The Pilgrims' Rest", "gate", "dome"),
    2: ("HR02OfferingHouse", "The Offering House", "gate", "hut"),
    3: ("HR03ScaleGroomer", "The Scale-Groomer's Hut", "gate", "bank"),
    4: ("01ArgonianHouseinside.11", "Beelum-Sah's House", "root", "hut"),
    5: ("01ArgonianHouseinside.7", "Nolu-Jeel's House", "hist", "mound"),
    6: ("HR06HideHouse", "The Hide House", "gate", "hut"),
    7: ("01ArgonianHouseinside.10", "Gaxeel-Oru's House", "root", "hut"),
    8: ("HR08NetLoft", "The Net Loft", "mud", "hut"),
    9: ("01ArgonianHouseinside.9", "Kuxeesh's House", "root", "mound"),
    10: ("HR10FeatherExchange", "The Feather Exchange", "gate", "tower"),
    11: ("HR11SingingHouse", "The Singing House", "mud", "tower"),
    12: ("HR12Pottery", "The Pottery", "mud", "hut"),
    13: ("01BlackRoseJail", "The Tree-Minders' Hall", "hist", "cave"),
    14: ("HR14SapHouse", "The Sap House", "mud", "tower"),
    15: ("01ArgonianHouseinside.12", "Jaxuul-Em's House", "root", "tower"),
    16: ("LevyPost", "The Levy's Post", "hist", "dome"),
    17: ("HR17Smokehouse", "The Smokehouse", "mud", "hut"),
    18: ("StewPot", "The Stew Pot", "market", "tower"),
    19: ("01ArgonianHouseinside.8", "Nesh-Deeka's House", "landing", "mound"),
    20: ("HR20ZeexaNumHut", "Zeexa-Num's Hut", "mud", "bank"),
    21: ("01ArgonianHouseinside.6", "Cheeval-Xu's House", "hist", "mound"),
    22: ("01cellDUPLICATE002", "The Market Cave", "market", "cave"),
    23: ("CarversHall", "The Carvers' Hall", "root", "dome"),
    24: ("XeechLeelCouncilHouse", "The Council House of the Xeech-Leel", "hist", "tower"),
    25: ("BalmHouse", "The Balm House", "market", "hut"),
    26: ("01ArgonianHouseinside.13", "Kehluk-Aa's House", "market", "tower"),
    27: ("01ArgonianHouseinside.14", "Hameel-Jo's House", "market", "hut"),
    28: ("MarketSmithy", "The Market Smithy", "hist", "dome"),
    29: ("RootTalkHouse", "The Root Talk House", "root", "tower"),
    30: ("SithisHut", "Sithis Hut", "root", "mound"),
    31: ("01Ship", "The Boatmen's Lodge", "landing", "ship"),
    32: ("01ArgonianHouseinside.15", "Zhasa-Lok's House", "market", "dome"),
    33: ("01ArgonianHouseinside.16", "Xaleet-Ur's House", "heights", "hut"),
    34: ("01ArgonianHouseinside.4", "Wujeel's House", "market", "mound"),
    35: ("01ArgonianHouseinside.17", "Dasheel-Ko's House", "heights", "dome"),
    36: ("HR36RaftwrightsTower", "The Raftwrights' Tower", "causeway", "tower"),
    37: ("HR37WeaversHall", "The Weavers' Hall", "heights", "dome"),
    38: ("HR38AjumTeelHouse", "Ajum-Teel's House", "heights", "hut"),
    39: ("HR39TrappersHut", "The Trappers' Hut", "causeway", "mound"),
    40: ("HR40EggHouse", "The Egg House", "causeway", "dome"),
    41: ("01ArgonianHouseinside.5", "Taleeka-Ma's House", "seat", "mound"),
    42: ("CausewayWatch", "The Causeway Watch", "causeway", "tower"),
    43: ("01ArgonianHouseinside.3", "Meshu-Ka's House", "heights", "mound"),
    44: ("01ArgonianHouseinside", "Poles-Upriver's House", "heights", "mound"),
    45: ("HelstromXanmeer", "The Xanmeer", "seat", "xanmeer"),
    46: ("01ArgonianHouseinside.2", "Weighs-Every-Coin's House", "heights", "mound"),
    47: ("SGE1MatKeepers", "The Mat-Keepers' House", "gate", "hut"),
    48: ("SGE2Hut", "Gojeel-Mur's House", "gate", "hut"),
    49: ("SGW1NetMender", "Mulaxi-Re's House", "gate", "hut"),
    50: ("ECN1Raftwright", "The Raftwrights' House", "causeway", "hut"),
    51: ("ECN2Trappers", "The Trappers' House", "causeway", "hut"),
    52: ("XeechLeelWardensQuarters", "The Council Wardens' Quarters", "hist", "dome"),
    53: ("XeechLeelStrongroom", "The Council Strongroom (inside 24)", "hist", None),
    54: ("ChainbreakersSafeHouse", "Ruusa-Wan's House (below the hatch in 22)", "market", None),
}
DISTRICTS = {  # name, fill on the plan
    "gate": ("The Gate", "#d9b25f"), "mud": ("Mud Lane", "#6b5346"), "root": ("Root Lane", "#7f9a4e"),
    "hist": ("The Hist Square", "#d98a2b"), "landing": ("The Landing", "#7fa3b0"),
    "market": ("Market Street", "#b0744a"), "causeway": ("The Causeway", "#c9bca0"),
    "heights": ("The Heights", "#4f7a6b"), "seat": ("The Seat", "#9a9a94")}
BODY = {"tower": "exttower.nif", "dome": "dome.nif", "hut": "dwelling.nif", "mound": "tel_ext_cap_03.nif",
        "bank": "altr16.nif", "xanmeer": "1mjyaztecbuilding3redone.nif"}
PORCH = ("entrance.nif", "extentrance.nif")

WORDS = [  # the first pattern that fits an editor name gives the plain word
    (r"Bed.*Double|DoubleBed", "bed for two"), (r"Bedroll", "bedroll"), (r"Child0?1?.*Bed|BedChild", "child's bed"),
    (r"Bed\w*", "bed"), (r"Throne", "throne"), (r"TableTwoBenches", "table with two benches"),
    (r"CookingPot", "cooking pot"), (r"TanningRack", "tanning rack"), (r"AlchemyWorkbench", "alchemy bench"),
    (r"Enchanting", "enchanting bench"), (r"ArmorWorkbench", "armour bench"), (r"Sharpening", "grindstone"),
    (r"Forge", "forge"), (r"Anvil", "anvil"), (r"Smelter", "smelter"), (r"Sawmill", "saw bench"),
    (r"CarpentersWorkbench|DraftingTable", "workbench"), (r"ChoppingBlock", "chopping block"),
    (r"WoodPile", "wood pile"), (r"BarStool|Stool", "stool"), (r"Bench", "bench"), (r"Chair", "chair"),
    (r"Table", "table"), (r"CounterBarLean|CounterLean|LeanTable", "place to lean at a counter"),
    (r"WallLean", "place to lean on a wall"), (r"HammerWall", "place to hammer at a wall"),
    (r"HammerTable", "place to hammer at a table"), (r"Sweep", "place to sweep"), (r"Browse", "place to look at goods"),
    (r"Meditate|Pray", "place to pray"), (r"SitLedge|SitOnKnees|LayOnFloor|PlayDoll", "place to sit or play"),
    (r"PlayDrum|PlayFlute|PlayLute", "place to play music"), (r"Drinking", "place to drink"),
    (r"BookReading|WritingLedger", "place to read or write"), (r"CleanWeapon", "place to clean a blade"),
    (r"WipeBrow|Patrol|LookFar|WarmHands|Flowers|Searching|SearchBody", "place to stand at work"),
    (r"Cupboard", "cupboard"), (r"Wardrobe", "wardrobe"), (r"Dresser|ChestDrawers", "chest of drawers"),
    (r"EndTable", "side table"), (r"StrongBox|Strongbox", "strongbox"), (r"Barrel", "barrel"), (r"Basket", "basket"),
    (r"Sack|Satchel|Knapsack", "sack or bag"), (r"Jar|Urn", "jar"), (r"Chest|Footlocker|SapBox", "chest")]
SKIP = re.compile(r"XMarker|Collision|BlackPlane|AMB|Room|Portal|North|WaterCurrent|MapMarker|Prison|WoodBurner|SmelterST|FX|Vossa")


def word(edid):
    for pat, w in WORDS:
        if re.search(pat, edid or ""):
            return w
    return None


def at(p):
    return [round((v - o) / U, 2) for v, o in zip(p, (OX, OY, OZ))]


def turn(yaw):
    return round(-yaw % 360, 1)


def read(cache):
    sys.path.insert(0, str(ROOT))
    import numpy as np
    from tools.places.look.scene import Scene

    def rows(S):
        out = []
        for p in S.pieces:
            if p.get("missing"):
                continue
            m = np.array(p["m"])
            lo, hi = np.array(p["lo"], float), np.array(p["hi"], float)
            c, s = (m @ np.append((lo + hi) / 2, 1))[:3], np.linalg.norm(m[:3, 0])
            out.append(dict(id=p["id"], kind=p["kind"], model=p["model"], edid=p["edid"], c=c.tolist(),
                            size=((hi - lo) * s).tolist(), yaw=math.degrees(math.atan2(m[1, 0], m[0, 0])),
                            org=m[:3, 3].tolist(), door=p.get("door")))
        return out
    S = Scene("helstrom")
    xs, ys = np.arange(-101000, -58000, 350), np.arange(44000, 95000, 350)
    H = [[S.ground.height(float(x), float(y)) for x in xs] for y in ys]
    W = [[S.ground.water(float(x), float(y)) for x in xs] for y in ys]
    rooms = {}
    for key, *_ in B.values():
        R = Scene("helstrom", space=key)
        V, T = np.asarray(R.ground.V, float), np.asarray(R.ground.T, int)
        A = V[T]
        area = abs(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])[:, 2]) / 2
        levels = []
        for z, w in sorted(zip(A[:, :, 2].mean(1), area)):
            if levels and z - levels[-1][1] < 70:
                levels[-1][1:] = [z, levels[-1][2] + w, levels[-1][3] + z * w]
            else:
                levels.append([z, z, w, z * w])
        flat = V[np.unique(T)]
        rooms[key] = dict(rows=rows(R), floor=dict(lo=flat.min(0).tolist(), hi=flat.max(0).tolist(),
                          area=float(area.sum()), levels=[(a[3] / a[2], a[2]) for a in levels if a[2] > 15000]))
        print(key, round(area.sum() / U / U), "m2")
    with open(cache, "wb") as f:
        pickle.dump(dict(out=rows(S), xs=xs.tolist(), ys=ys.tolist(), H=H, W=W, rooms=rooms), f)


def outlines(cache):
    """The outline of each floor of each room, in the room's own metres: the floor's real triangles joined level by level."""
    sys.path.insert(0, str(ROOT))
    import numpy as np
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from tools.places.look.scene import Scene
    with open(cache, "rb") as f:
        C = pickle.load(f)
    for key, *_ in B.values():
        R = Scene("helstrom", space=key)
        V, T = np.asarray(R.ground.V, float), np.asarray(R.ground.T, int)
        lo, tri = np.array(C["rooms"][key]["floor"]["lo"]), V[T]
        tri, out = (tri - lo) / U, []
        mid = tri[:, :, 2].mean(1)
        for z0 in np.arange(0, mid.max() + .01, .7):
            part = [Polygon(t[:, :2]).buffer(.02) for t in tri[(mid >= z0) & (mid < z0 + .7)]]
            g = unary_union([p for p in part if p.area > 0]) if part else None
            for p in (getattr(g, "geoms", [g]) if g is not None and not g.is_empty else []):
                if p.area > .8:
                    p = p.simplify(.12)
                    out.append(dict(z=[round(float(z0), 1), round(float(z0) + .7, 1)], area=round(p.area, 1),
                                    outline=[[round(x, 1), round(y, 1)] for x, y in p.exterior.coords[:-1]]))
        C["rooms"][key]["outlines"] = out
        print(key, len(out))
    with open(cache, "wb") as f:
        pickle.dump(C, f)


def jl(name):
    return [json.loads(line) for line in open(PLACE / name) if line.strip()]


def dump(name, obj):
    """One row a line, so a change of one thing is one line."""
    def line(v):
        return json.dumps(v, ensure_ascii=False)
    parts = []
    for k, v in obj.items():
        if isinstance(v, list) and v and isinstance(v[0], (dict, list)):
            parts.append(f'{line(k)}: [\n  ' + ",\n  ".join(line(r) for r in v) + "\n]")
        else:
            parts.append(f"{line(k)}: {line(v)}")
    (HERE / "data" / name).write_text("{\n" + ",\n".join(parts) + "\n}\n")


def users():
    """Each thing and spot a person's day, a quest, a scene or a promise rests on, by our key."""
    use = collections.defaultdict(set)
    key = re.compile(r"helstrom\.[A-Za-z0-9]+")
    for p in jl("people.jsonl"):
        for k in key.findall(json.dumps({k: p.get(k) for k in ("bed", "work", "routine")})):
            use[k].add("a person's day")
    for name, why in (("quests.jsonl", "a quest"), ("promises.jsonl", "a promise of the place"), ("states.jsonl", "a quest")):
        for k in key.findall((PLACE / name).read_text()):
            use[k].add(why)
    for f in (ROOT / "newworld/story").rglob("*.yaml"):
        for k in key.findall(f.read_text()):
            use[k].add("a quest" if "quests" in f.parts else "a street scene")
    return {k: sorted(v) for k, v in use.items()}


def locks():
    """How hard each locked door and chest is, by our key."""
    out = {}

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("lock"), dict) and o["lock"].get("level"):
                for k in ("id", "key", "ref"):
                    if isinstance(o.get(k), str):
                        out[o[k]] = o["lock"]["level"]
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for f in PLACE.glob("spaces/*/refs.jsonl"):
        walk([json.loads(line) for line in open(f) if line.strip()])
    walk(json.loads((PLACE / "place.json").read_text()))
    return out


def floors(C, rms):
    """Each room's floors as outlines, and which of them somebody uses; a spot off every outline says so."""
    from shapely.geometry import Point, Polygon
    out = []
    for r in rms:
        rows = [dict(o, used=False) for o in C["rooms"][r["room"]]["outlines"]]
        for s in r["spots"]:
            p, on = Point(s["at"][:2]), False
            for o in rows:
                if o["z"][0] - 1 <= s["at"][2] <= o["z"][1] + 1 and Polygon(o["outline"]).buffer(0).distance(p) < 1.5:
                    o["used"] = on = True
            if not on:
                s["off_the_floor"] = True
        out.append(dict(number=r["number"], name=r["name"], floors=rows))
    return out


def box_of(p):
    """A thing's oblong: centre, width, depth, height, turn."""
    s = [round(v / U, 2) for v in p["size"]]
    return dict(at=at(p["c"]), wide=s[0], deep=s[1], high=s[2], turn=turn(p["yaw"]))


def gap(p, x, y):
    t = math.radians(p["yaw"])
    dx, dy = x - p["c"][0], y - p["c"][1]
    a = abs(dx * math.cos(t) + dy * math.sin(t)) - p["size"][0] / 2
    b = abs(dy * math.cos(t) - dx * math.sin(t)) - p["size"][1] / 2
    return math.hypot(max(a, 0), max(b, 0))


def nif(p):
    return (p["model"] or "").rsplit("/", 1)[-1].lower()


def buildings(C):
    people = jl("people.jsonl")
    doors = collections.defaultdict(list)
    for p in C["out"]:
        if p["kind"] == "door" and p.get("door"):
            doors[p["door"].get("to_space")].append(p)
    out = []
    for n, (key, name, dist, body) in B.items():
        if body is None:
            continue
        ds = doors[key]
        x, y, _ = ds[0]["org"]
        near = [p for p in C["out"] if gap(p, x, y) < 800]
        if body == "ship":
            main = max((p for p in near if p["kind"] == "building"), key=lambda p: p["size"][0] * p["size"][1] * p["size"][2])
        elif body == "cave":
            main = min((p for p in near if p["kind"] == "rock"), key=lambda p: gap(p, x, y))
        else:
            main = min((p for p in near if nif(p) == BODY[body]), key=lambda p: gap(p, x, y))
        rows = []
        for d in ds:
            porch = [p for p in near if nif(p) in PORCH and gap(p, *d["org"][:2]) < 1]
            out_way = math.degrees(math.atan2(d["org"][1] - main["c"][1], d["org"][0] - main["c"][0]))
            # Door models differ in which way their own front looks: the side of the leaf that looks away from the body.
            wide = 0 if d["size"][0] >= d["size"][1] else 90
            face = min((d["yaw"] + wide + 90, d["yaw"] + wide - 90), key=lambda a: abs((a - out_way + 180) % 360 - 180))
            r = dict(id=d["id"], at=at(d["org"]), faces=round((90 - face) % 360, 1),
                     leaf_wide=round(max(d["size"][:2]) / U, 2), leaf_high=round(d["size"][2] / U, 2))
            if d["door"].get("arrival"):
                r["player_arrives_outside_at"] = at(d["door"]["arrival"])
            if porch:
                r["porch"] = box_of(porch[0])
            rows.append(r)
        sleepers = sorted({p["name"] for p in people if p.get("home") == key})
        workers = sorted({p["name"] for p in people for e in p.get("routine") or []
                          if e["kind"] == "work" and e["at"].get("space") == key})
        out.append(dict(number=n, name=name, district=DISTRICTS[dist][0], room=key, body=box_of(main), doors=rows,
                        sleeps_here=sleepers, works_here=workers))
    return out


def rooms(C, use):
    out = []
    people = jl("people.jsonl")
    quests = jl("quests.jsonl")
    for n, (key, name, *_) in B.items():
        R = C["rooms"][key]
        lo = R["floor"]["lo"]

        def rel(p):
            return [round((p[i] - lo[i]) / U, 2) for i in range(len(p))]
        spots, lights = [], []
        for p in R["rows"]:
            w = word(p["edid"]) if p["kind"] in ("furniture", "container", "marker") and not SKIP.search(p["edid"] or "") else None
            if p["kind"] == "door":
                w = "door"
            if p["kind"] == "light":
                lights.append(rel(p["org"]))
            if w is None and p["id"] not in use:
                continue
            r = dict(id=p["id"] if p["id"].startswith("helstrom.") else None, what=w or "thing a person, quest or promise uses",
                     at=rel(p["org"]), turn=turn(p["yaw"]), wide=round(p["size"][0] / U, 2), deep=round(p["size"][1] / U, 2),
                     high=round(p["size"][2] / U, 2))
            if r["id"] is None:
                r["id"] = f"room{n}.{w.replace(' ', '-')}.{len(spots) + 1}"
            if p["kind"] == "door" and p.get("door"):
                r["leads_to"] = next((m for m, b in B.items() if b[0] == p["door"].get("to_space")), "outside")
            if p["id"] in use:
                r["used_by"] = use[p["id"]]
            spots.append(r)
        marks = []
        for q in quests:
            if q.get("space") == key and q.get("pos"):
                marks.append(dict(at=rel(q["pos"]), turn=turn(math.degrees(-(q.get("rot") or [0, 0, 0])[2])), why="a quest"))
        seen = set()
        for p in people:
            for e in p.get("routine") or []:
                a = e["at"]
                if a.get("space") == key and a.get("pos") and tuple(a["pos"]) not in seen:
                    seen.add(tuple(a["pos"]))
                    marks.append(dict(at=rel(a["pos"]), within=round(a.get("radius", 0) / U, 1), why=f"{p['name']}'s day"))
        hi = R["floor"]["hi"]
        built = [p for p in R["rows"] if p["kind"] in ("building", "static") and max(p["size"]) > 200]
        top = max((p["c"][2] + p["size"][2] / 2 for p in built), default=hi[2])
        out.append(dict(number=n, name=name, room=key,
                        floor_wide=round((hi[0] - lo[0]) / U, 1), floor_deep=round((hi[1] - lo[1]) / U, 1),
                        floor_area=round(R["floor"]["area"] / U / U), top_of_shell=round((top - lo[2]) / U, 1),
                        levels=[dict(z=round((z - lo[2]) / U, 2), area=round(a / U / U)) for z, a in R["floor"]["levels"]],
                        spots=spots, marks=marks, lights=lights))
    return out


def growth(b, blds, ways, wet):
    """Metres a rebuilt body can grow behind its door and to either side, seen from the street, before it meets a street, a house or water."""
    from shapely import affinity
    from shapely.geometry import LineString, box
    from shapely.ops import unary_union

    def oblong(c, more=0.0):
        g = box(-c["wide"] / 2 - more, -c["deep"] / 2 - more, c["wide"] / 2 + more, c["deep"] / 2 + more)
        return affinity.translate(affinity.rotate(g, -c["turn"], origin=(0, 0)), *c["at"][:2])
    me = oblong(b["body"])
    other = unary_union([oblong(o["body"], 1.5) for o in blds if o is not b]
                        + [LineString([p[:2] for p in w["line"]]).buffer(w["wide"] / 2 + .5) for w in ways]
                        + ([] if b["number"] == 31 else wet))
    other = other.difference(me.buffer(.3))
    out = {}
    for side, a in (("behind", 180), ("left", 90), ("right", -90)):
        t = math.radians(b["doors"][0]["faces"] + a)
        n = 0
        while n < 12 and not affinity.translate(me, (n + 1) * math.sin(t), (n + 1) * math.cos(t)).intersects(other):
            n += 1
        out[side] = n
    return out


def nearest(blds, x, y):
    """The house a spot of ground belongs to, and so its district: the nearest, from its wall."""
    return min(blds, key=lambda b: math.dist(b["body"]["at"][:2], (x, y)) - max(b["body"]["wide"], b["body"]["deep"]) / 2)


def streets(C, blds):
    doors = [(b["number"], d["at"]) for b in blds for d in b["doors"]]
    out, k = [], 0
    for r in jl("paths.jsonl"):
        pts = [at(p) for p in r["points"]]
        name = r.get("name") or ""
        known = bool(name) and not name.startswith("the walk to")
        ends = []
        for e in (pts[0], pts[-1]):
            n, d = min(((n, math.dist(e[:2], a[:2])) for n, a in doors), key=lambda t: t[1])
            ends.append(n if d < 9 else None)
        if not known:
            k += 1
            to = [n for n in ends if n]
            name = f"Walk {k}" + (f", to the door of {' and '.join(str(n) for n in dict.fromkeys(to))}" if to else "")
        wide = round(r["width"] / U, 1)
        kind = "street" if wide > 3 else "lane" if wide > 2.5 else "landing walk" if wide > 2 else "walk"
        long = sum(math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:]))
        runs = collections.OrderedDict()
        for a, b in zip(pts, pts[1:]):
            n = max(1, round(math.dist(a[:2], b[:2])))
            for i in range(n):
                x, y = (a[j] + (b[j] - a[j]) * (i + .5) / n for j in (0, 1))
                d = nearest(blds, x, y)["district"]
                runs[d] = runs.get(d, 0) + math.dist(a[:2], b[:2]) / n
        runs = {d: round(v, 1) for d, v in runs.items()}
        out.append(dict(id=r["id"], name=name, kind=kind, wide=wide, long=round(long, 1), metres_in=runs, line=pts))
    return out


def outdoors(C, use):
    """What stands in the open that somebody works at, sits on, sells from, is guided by or sees by."""
    names = {"01housedressignpost": "direction post", "TorchbugLantern01": "torchbug lamp", "01lightpost": "lamp post",
             "01redlight": "red lamp", "XanmeerBrazier": "stone brazier", "XanmeerBrazier03": "stone brazier",
             "01guardstand": "stall or stand", "01Market1": "stall", "MrkDocksideBridge01": "timber bridge, one length",
             "DockStepsDown01": "timber steps", "DockStepsDown02": "timber steps", "DockStrSol01": "pier, one length",
             "ArgoniaSignDiscSap": "trade disc", "MurkmireWatchtower01": "watch stand", "00GV_FishRack": "fish rack",
             "WaterPuddle": "heart-mud pool", "ArgoniaHistSapPool": "the tree's pool of sap",
             "HistTree03": "the city tree (the held Hist: never made again, never moved)",
             "HistRoot05": "a root of the city tree (held)", "HistRoot10": "a root of the city tree (held)",
             "CypressStockadePalisadeStraight": "stockade at the South Gate", "XanmeerRuinArch02": "a small stone arch on the north road (stays)"}
    out = []
    for p in C["out"]:
        e = p["edid"] or ""
        w = names.get(e)
        if w is None and p["kind"] in ("furniture", "container", "marker") and not SKIP.search(e):
            w = word(e)
        if w is None and p["id"] in use and p["kind"] not in ("door",):
            w = "thing a person, quest or promise uses"
        if w is None:
            continue
        r = dict(id=p["id"], what=w, at=at(p["org"]), turn=turn(p["yaw"]),
                 wide=round(p["size"][0] / U, 2), deep=round(p["size"][1] / U, 2), high=round(p["size"][2] / U, 2))
        if p["id"] in use:
            r["used_by"] = use[p["id"]]
        out.append(r)
    marks = []
    seen = set()
    for p in jl("people.jsonl"):
        for e in p.get("routine") or []:
            a = e["at"]
            if a.get("space") == "exterior" and a.get("pos") and tuple(a["pos"]) not in seen:
                seen.add(tuple(a["pos"]))
                marks.append(dict(at=at(a["pos"]), within=round(a.get("radius", 0) / U, 1), why=f"{p['name']}'s day"))
    for q in jl("quests.jsonl"):
        if q.get("space") == "exterior" and q.get("pos"):
            marks.append(dict(at=at(q["pos"]), turn=turn(math.degrees(-(q.get("rot") or [0, 0, 0])[2])), why="a quest"))
    return sorted(out, key=lambda r: (r["what"], r["id"])), marks


def write(cache):
    with open(cache, "rb") as f:
        C = pickle.load(f)  # noqa: S301 - written by `read` above
    use = users()
    blds = buildings(C)
    ways = streets(C, blds)
    things, marks = outdoors(C, use)
    place = json.loads((PLACE / "place.json").read_text())
    squares = [dict(name=s["name"], at=at(s["at"]), radius=round(s["r"] / U, 1)) for s in place["draft"]["squares"]]
    ins = [
        dict(name="The South Gate", by="road from the south and west", at=at([-76098, 54600])),
        dict(name="The East Causeway's head", by="roads from the east, the north-east and the south-east", at=at([-65640, 73988])),
        dict(name="The Xanmeer Way", by="road from the north", at=at([-82983, 88768])),
        dict(name="The Landing", by="raft and boat", at=at([-63268, 47657])),
        dict(name="The root landing", by="rootworm", at=at([-68918, 52936]))]
    from shapely.geometry import box
    wet = [[None if w is None or w <= h else round((w - OZ) / U, 1) for h, w in zip(a, b)] for a, b in zip(C["H"], C["W"])]
    half = (C["xs"][1] - C["xs"][0]) / 2
    pools = [box(*at([x - half, y - half]), *at([x + half, y + half])) for y, r in zip(C["ys"], wet) for x, w in zip(C["xs"], r) if w is not None]
    locked, rms = locks(), rooms(C, use)
    for b in blds:
        b["room_to_grow"] = growth(b, blds, ways, pools)
        for d in b["doors"]:
            if d["id"] in locked:
                d["lock"] = locked[d["id"]]
    for r in rms:
        for s in r["spots"]:
            if s["id"] in locked:
                s["lock"] = locked[s["id"]]
    flr = floors(C, rms)
    dump("plan.json", dict(unit="metres from the city tree's trunk; x east, y north, z up; turns in degrees clockwise from north",
                           to_game_units=dict(scale=U, add=[OX, OY, OZ]), districts=[
                               dict(name=v[0], buildings=[n for n, b in B.items() if b[2] == k]) for k, v in DISTRICTS.items()],
                           ways_in=ins, squares=squares, streets=ways))
    dump("buildings.json", dict(buildings=blds))
    dump("rooms.json", dict(unit="metres from the low south-west corner of each room's own floor", rooms=rms))
    dump("floors.json", dict(unit="metres from the same corner as rooms.json; z is the band of heights the outline lies in", rooms=flr))
    dump("outdoors.json", dict(things=things, marks=marks))
    dump("ground.json", dict(step=round((C["xs"][1] - C["xs"][0]) / U, 2), first=at([C["xs"][0], C["ys"][0]]),
                             order="one row for each step north, from west to east",
                             height=[[round((h - OZ) / U, 1) for h in r] for r in C["H"]], water=wet,
                             trees=[dict(at=at(p["org"]), high=round(p["size"][2] / U, 1)) for p in C["out"] if p["kind"] == "tree"],
                             rocks=[box_of(p) for p in C["out"] if p["kind"] == "rock"]))
    draw(blds, ways, squares, ins, C)
    draw(blds, ways, squares, ins, C, json.loads((HERE / "data/design.json").read_text()))
    print(len(blds), "buildings", len(ways), "streets and walks", len(things), "things outdoors", len(marks), "marks")


def draw(blds, ways, squares, ins, C, design=None):
    from shapely.geometry import LineString, Point, Polygon, box
    from shapely.ops import unary_union
    x0, x1, y0, y1 = -430, 110, -125, 570
    k = 2.0
    top = 92

    def q(p):
        return f"{(p[0] - x0) * k:.1f},{(y1 - p[1]) * k + top:.1f}"

    def path(g):
        polys = [g] if isinstance(g, Polygon) else list(getattr(g, "geoms", []))
        return " ".join("M" + " L".join(q(p) for p in r.coords) + "Z" for h in polys for r in (h.exterior, *h.interiors))
    step = (C["xs"][1] - C["xs"][0]) / U
    wet = []
    for j, (hr, wr) in enumerate(zip(C["H"], C["W"])):
        for i, (h, w) in enumerate(zip(hr, wr)):
            if w is not None and w > h + 8:
                x, y = at([C["xs"][i], C["ys"][j]])
                wet.append(box(x - step / 2 - .1, y - step / 2 - .1, x + step / 2 + .1, y + step / 2 + .1))
    frame = box(x0, y0, x1, y1)
    water = unary_union(wet).buffer(3).buffer(-3).buffer(2.5, join_style=1).simplify(.8).intersection(frame)
    # A district is the ground nearer to its houses than to any other's, as far as its streets and yards go.
    reach = unary_union([Point(b["body"]["at"][:2]).buffer(30) for b in blds]
                        + [LineString([p[:2] for p in w["line"]]).buffer(13) for w in ways])
    by = collections.defaultdict(list)
    side = 4
    for gx in range(x0, x1, side):
        for gy in range(y0, y1, side):
            x, y = gx + side / 2, gy + side / 2
            if reach.contains(Point(x, y)):
                by[B[nearest(blds, x, y)["number"]][2]].append(box(gx, gy, gx + side, gy + side))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {(x1 - x0) * k:.0f} {(y1 - y0) * k + top + 364:.0f}" '
         'font-family="Georgia, serif">',
         '<title>Helstrom as it stands: streets, doors and buildings, with the nine districts of the design</title>',
         '<rect width="100%" height="100%" fill="#f4efe2"/>',
         f'<text x="30" y="46" font-size="32" fill="#2b261f">{"Helstrom, as it would be rebuilt" if design else "Helstrom, from what is built"}</text>',
         f'<text x="30" y="74" font-size="17" fill="#5a5145">{"The same streets, doors and buildings, with what the design adds. North is up." if design else "Every street, door and building where it stands today. Colours are the nine districts of the design. North is up."}</text>',
         f'<clipPath id="f"><rect x="0" y="{top}" width="{(x1 - x0) * k:.0f}" height="{(y1 - y0) * k:.0f}"/></clipPath><g clip-path="url(#f)">',
         f'<path d="{path(water)}" fill="#a9c4c6"/>']
    for d, polys in by.items():
        g = unary_union(polys).buffer(4).buffer(-7).buffer(3).simplify(.6)
        o.append(f'<path d="{path(g)}" fill="{DISTRICTS[d][1]}" fill-opacity=".38" fill-rule="evenodd"/>')
    for s in squares:
        o.append(f'<circle cx="{q(s["at"]).split(",")[0]}" cy="{q(s["at"]).split(",")[1]}" r="{s["radius"] * k:.0f}" fill="#efe3c4" fill-opacity=".75" stroke="#8a7a5c" stroke-dasharray="6 5"/>')
    for w in sorted(ways, key=lambda w: w["wide"]):
        d = "M" + " L".join(q(p) for p in w["line"])
        o.append(f'<path d="{d}" fill="none" stroke="#8a7a5c" stroke-width="{w["wide"] * k + 2:.1f}" stroke-linejoin="round" stroke-linecap="round"/>')
    for w in sorted(ways, key=lambda w: w["wide"]):
        d = "M" + " L".join(q(p) for p in w["line"])
        o.append(f'<path d="{d}" fill="none" stroke="#fbf6e6" stroke-width="{w["wide"] * k:.1f}" stroke-linejoin="round" stroke-linecap="round"/>')
    tx, ty = q((0, 0)).split(",")
    o.append(f'<circle cx="{tx}" cy="{ty}" r="{40 * k:.0f}" fill="#d98a2b" fill-opacity=".16" stroke="#b46a12" stroke-width="2"/>'
             f'<circle cx="{tx}" cy="{ty}" r="{28 * k:.0f}" fill="none" stroke="#b46a12" stroke-dasharray="3 5"/>'
             f'<circle cx="{tx}" cy="{ty}" r="9" fill="#8a4d0a"/>')
    for g in design["tree_roots"] if design else []:
        pts = g["line"]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            w = g["thick"][0] + (g["thick"][1] - g["thick"][0]) * i / (len(pts) - 1)
            o.append(f'<path d="M{q(a)} L{q(b)}" stroke="#8a4d0a" stroke-width="{max(w, 1) * k:.1f}" stroke-linecap="round" stroke-opacity=".8"/>')
    for g in design["trunks_lying"] if design else []:
        o.append(f'<path d="M{" L".join(q(p) for p in g["line"])}" stroke="#5d3a22" fill="none" stroke-width="{g["thick"] * k:.0f}"/>')
    for b in blds:
        c, n = b["body"], b["number"]
        cx, cy = (float(v) for v in q(c["at"]).split(","))
        w, h = c["wide"] * k, c["deep"] * k
        col = DISTRICTS[B[n][2]][1]
        o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(w, h) * .3:.1f}" '
                 f'transform="rotate({c["turn"]} {cx:.1f} {cy:.1f})" fill="{col}" stroke="#2b261f" stroke-width="1.5"/>')
    for g in design["trunks_standing"] if design else []:
        X, Y = q(g["at"]).split(",")
        o.append(f'<circle cx="{X}" cy="{Y}" r="5" fill="#4f7a6b" stroke="#2b261f"/>')
    for g in design["upper_ways"] if design else []:
        o.append(f'<path d="M{" L".join(q(p) for p in g["line"])}" stroke="#1d4f8f" fill="none" stroke-width="3.5" stroke-dasharray="8 5"/>')
    for b in blds:
        for d in b["doors"]:
            x, y = (float(v) for v in q(d["at"]).split(","))
            a = math.radians(d["faces"])
            o.append(f'<path d="M{x:.1f},{y:.1f} l{9 * math.sin(a):.1f},{-9 * math.cos(a):.1f}" stroke="#a11d10" stroke-width="4.5"/>')
    for b in blds:
        cx, cy = (float(v) for v in q(b["body"]["at"]).split(","))
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="12.5" fill="#fffdf6" stroke="#2b261f"/>'
                 f'<text x="{cx:.1f}" y="{cy + 5.5:.1f}" font-size="16" text-anchor="middle" fill="#2b261f">{b["number"]}</text>')
    halo = 'paint-order="stroke" stroke="#f4efe2" stroke-width="5" stroke-linejoin="round"'
    for name, x, y, a in LABELS_STREET:
        X, Y = q((x, y)).split(",")
        o.append(f'<text x="{X}" y="{Y}" font-size="16" font-style="italic" fill="#4a4031" {halo} transform="rotate({a} {X} {Y})" text-anchor="middle">{name}</text>')
    for name, x, y in LABELS_DISTRICT:
        X, Y = q((x, y)).split(",")
        o.append(f'<text x="{X}" y="{Y}" font-size="25" font-weight="bold" letter-spacing="2" fill="#2b261f" {halo} text-anchor="middle">{name.upper()}</text>')
    for g in design["landmarks"] if design else []:
        p = g.get("at") or next(b["body"]["at"] for b in blds if b["number"] == g["building"])
        X, Y = (float(v) for v in q(p).split(","))
        Y -= 24 if g["building"] else 0
        star = " ".join(f"{X + r * math.sin(i * math.pi / 5):.1f},{Y - r * math.cos(i * math.pi / 5):.1f}" for i in range(10) for r in [15 if i % 2 == 0 else 6.5])
        o.append(f'<polygon points="{star}" fill="#ffe14d" stroke="#2b261f" stroke-width="1.5"/>'
                 f'<text x="{X + 17 if g["building"] != 42 else X - 52:.1f}" y="{Y + 2:.1f}" font-size="15" font-weight="bold" fill="#2b261f" {halo}>{g["high"]} m</text>')
    for g in design["finds"] if design else []:
        X, Y = (float(v) for v in q(g["at"]).split(","))
        X, Y = X + {"l": -26, "d": -26}.get(g["id"], 20), Y + {"l": -16, "d": 14}.get(g["id"], 24)
        o.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="10" fill="#1d4f8f" stroke="#fff" stroke-width="1.5"/>'
                 f'<text x="{X:.1f}" y="{Y + 5:.1f}" font-size="14.5" font-weight="bold" text-anchor="middle" fill="#fff">{g["id"]}</text>')
    for w in ins:
        X, Y = (float(v) for v in q(w["at"]).split(","))
        o.append(f'<path d="M{X:.1f},{Y - 9:.1f} l9,9 l-9,9 l-9,-9z" fill="#a11d10" stroke="#fff"/>')
    o.append("</g>")
    Y = (y1 - y0) * k + top
    o.append(f'<path d="M40,{Y - 30} h{100 * k} m0,-7 v14 M40,{Y - 37} v14" stroke="#2b261f" stroke-width="3" fill="none"/><text x="{40 + 100 * k + 12}" y="{Y - 24}" font-size="18" fill="#2b261f">100 metres</text>'
             f'<path d="M60,{Y - 150} l14,50 l-14,-12 l-14,12z" fill="#2b261f"/><text x="60" y="{Y - 160}" font-size="20" text-anchor="middle" fill="#2b261f">N</text>')
    names = [(b["number"], b["name"]) for b in blds]
    rows = math.ceil(len(names) / 4)
    for i, (n, name) in enumerate(names):
        o.append(f'<text x="{24 + (i // rows) * 268}" y="{Y + 28 + (i % rows) * 19.5:.1f}" font-size="14.5" fill="#2b261f">{n}  {name.replace("The Council House of the Xeech-Leel", "The Council House")}</text>')
    yy = Y + 28 + rows * 19.5 + 12
    o.append(f'<path d="M24,{yy - 5} l12,0" stroke="#a11d10" stroke-width="5"/><text x="44" y="{yy}" font-size="14.5" fill="#2b261f">door, pointing the way it faces</text>'
             f'<path d="M290,{yy - 14} l9,9 l-9,9 l-9,-9z" fill="#a11d10"/><text x="306" y="{yy}" font-size="14.5" fill="#2b261f">way into the city</text>'
             f'<circle cx="470" cy="{yy - 5}" r="9" fill="#d98a2b" fill-opacity=".3" stroke="#b46a12"/><text x="486" y="{yy}" font-size="14.5" fill="#2b261f">the city tree: trunk, root foot and crown</text>')
    if design:
        yy += 24
        o.append(f'<path d="M24,{yy - 5} h22" stroke="#8a4d0a" stroke-width="8"/><text x="54" y="{yy}" font-size="14.5" fill="#2b261f">root of the city tree</text>'
                 f'<path d="M220,{yy - 5} h22" stroke="#5d3a22" stroke-width="13"/><text x="250" y="{yy}" font-size="14.5" fill="#2b261f">fallen trunk</text>'
                 f'<path d="M360,{yy - 5} h30" stroke="#1d4f8f" stroke-width="3.5" stroke-dasharray="8 5"/><text x="398" y="{yy}" font-size="14.5" fill="#2b261f">climbed way over or under the streets</text>'
                 f'<circle cx="672" cy="{yy - 5}" r="5" fill="#4f7a6b" stroke="#2b261f"/><text x="684" y="{yy}" font-size="14.5" fill="#2b261f">bare trunk with a deck</text>'
                 f'<text x="860" y="{yy}" font-size="14.5" fill="#2b261f">star: landmark and its height</text>')
        yy += 24
        o.append(f'<circle cx="35" cy="{yy - 5}" r="10" fill="#1d4f8f"/><text x="35" y="{yy}" font-size="14.5" font-weight="bold" text-anchor="middle" fill="#fff">a</text>'
                 f'<text x="54" y="{yy}" font-size="14.5" fill="#2b261f">a hidden or climbed spot, told by its letter in the design</text>')
    o.append("</svg>")
    (HERE / ("plan-rebuilt.svg" if design else "plan.svg")).write_text("\n".join(o) + "\n")


LABELS_STREET = [
    ("The West Road", -317, 416, -65),
    ("Market Street", -192, 271, 86),
    ("The East Causeway", -58, 279, 0),
    ("Root Lane", -115, 186, -88),
    ("Dome Lane", -78, 195, 0),
    ("Mud Lane", -219, 117, 0),
    ("The Hist Road", -61, 44, 0),
    ("Mound Lane", -212, 74, 0),
    ("Heights Lane", -355, 352, 42),
    ("The Landing Walk", 22, -70, 42),
    ("Xanmeer Way", -230, 461, 0)]
LABELS_DISTRICT = [
    ("The Gate", -195, 18),
    ("Mud Lane", -168, 144),
    ("Root Lane", -41, 132),
    ("The Hist Square", -72, -40),
    ("The Landing", -5, -108),
    ("Market Street", -345, 232),
    ("The Causeway", -48, 330),
    ("The Heights", -348, 266),
    ("The Seat", -231, 518)]

if __name__ == "__main__":
    {"read": read, "outlines": outlines, "write": write}[sys.argv[1]](sys.argv[2])
