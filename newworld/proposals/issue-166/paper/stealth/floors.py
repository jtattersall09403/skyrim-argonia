"""The floors, people and crossings of Fort Gysilla. Read by walk.py."""
import math

import __main__ as W

Floor, Guard, FLOORS, area = W.Floor, W.Guard, W.FLOORS, W.area


LINEN = 3.7


def polar(cx, cy, r, a):
    return [round(cx + r * math.sin(math.radians(a)), 2), round(cy - r * math.cos(math.radians(a)), 2)]


# 1. The islet, outdoors
g = Floor(60, 60, "~").ring(30, 30, 0, 26, "%").ring(30, 30, 0, 24, ".").box(18, 18, 24, 24, "#")
g.box(24, 10, 1, 3, "B").box(19, 9, 5, 1, ".")
FLOORS["islet"] = {"g": g, "title": "1. The islet: yard 1 metre above the lake, wall-walk 8"}
beat = [polar(30, 30, 25, a) for a in range(100, 39, -10)]
w = Guard("wall-walker", beat[0], [["walk", p] for p in beat[1:]] + [["stand", 9, 315, "looks along the wall that nobody walks, then out at the reeds"]] + [["walk", p] for p in beat[-2::-1]] + [["stand", 7, 90, "looks at the landing for the supply boat"]])
top = polar(30, 30, 25.9, 342)
inn = polar(30, 30, 23.6, 342)
area(1, "The wall", "islet", [w], {"behind the bales": ([23.2, 11.5], "dim"), "round the corner of the keep": ([17.2, 21], "dim")},
     [["over the wall", [top, inn + ["walk"], [23.2, 10.2, "climbdown", 7]]],
      ["round the corner to the roof", [[23.2, 11.5], [17, 17], [17.2, 21]]], ["straight to the north side of the roof", [[23.2, 11.5], [27, 17.4], [27.1, 17.4, "climb", 12]], "bold"]], out=True, least=10)

# 3. The drying loft
g = Floor(25, 25).ring(12.5, 12.5, 0, 11).box(11, 11, 3, 3, "#").box(0, 12, 3, 1).box(20, 3, 2, 3).box(1, 18, 4, 3)
g.box(4, 9, 4, 1, "B").box(4, 10, 1, 5, "B").box(10, 8, 5, 1, "B").box(17, 9, 4, 1, "B").box(4, 16, 3, 1, "B").box(18, 16, 3, 1, "B")
FLOORS["loft"] = {"g": g, "title": "3. The drying loft, 28 metres above the lake"}
d = Guard("reed-cutter", [12.5, 21], [
    ["stand", 14, 90, "cuts a bundle at her bench, with a jar in front of her"],
    ["walk", [8.5, 14.5]], ["stand", 5, 200, "feels the bundles on the west rack, to see which are dry"],
    ["walk", [12.5, 21]], ["stand", 9, 90, "ties it"],
    ["walk", [16.5, 14.5]], ["stand", 5, 340, "hangs it on the east rack"], ["walk", [12.5, 21]]])
area(3, "The drying loft", "loft", [d], {"on the sill": ([.6, 12.5], "dark"), "first row": ([5.5, 8.4], "dim"), "second row": ([12.5, 7.4], "dim"), "third row": ([18.8, 8.2], "dim"), "in the slit": ([20.8, 3.6], "dark")},
     [["sill to first row", [[.6, 12.5], [2.8, 12.2], [2.8, 9], [5.5, 8.4]]], ["first row to second", [[5.5, 8.4], [12.5, 7.4]]],
      ["second row to third", [[12.5, 7.4], [18.8, 8.2]]], ["third row to the slit", [[18.8, 8.2], [20.8, 3.6]]]], least=10)

# 4. The long ramp and the crawl beside it
C = (18, 20)
g = Floor(36, 17).ring(*C, 11.6, 13.7, ".", 293, 67).ring(*C, 15.2, 17, '"', 292, 68)
FLOORS["ramp"] = {"g": g, "title": "4. The long ramp, and the crawl between two coats beside it, falling from 28 metres to 19"}
A = list(range(-64, 65, 8))
s = Guard("smoke-watch", polar(*C, 12.6, -64), [["stand", 5, 200, "opens the flue door at the top a finger's width and sniffs"]] + [["walk", polar(*C, 12.6, a)] for a in A[1:]]
          + [["stand", 9, 40, "does the same at the bottom, and has a pull at his flask"]] + [["walk", polar(*C, 12.6, a)] for a in A[-2::-1]])
cr = lambda a, b: [polar(*C, 16.1, a + (b - a) * k / 8) for k in range(9)]
area(4, "The crawl between the coats", "ramp", [s], {f"in the crawl at {a}": (polar(*C, 16.1, a), "dark") for a in (-64, -34, 0, 32, 64)},
     [["into the straw", cr(-64, -34)], ["to the crown of the bend", cr(-34, 0)], ["down the far side", cr(0, 32)], ["the last of it", cr(32, 64)],
      ["the first two in one go", cr(-64, 0), "bold"], ["the last two in one go", cr(0, 64), "bold"], ["all of it in one go", cr(-64, 64), "wrong"]], least=6)

# 5 and 6. The sleeping coat and the ramp head
g = Floor(42, 29).ring(14.5, 14.5, 0, 13).ring(14.5, 14.5, 2.6, LINEN, "B").box(13, 13, 3, 3, "#").box(16, 12, 1, 4).box(17, 13, 2, 3).box(0, 14, 3, 1).box(0, 11, 1, 4)
for a in (0, 45, 135, 180, 225, 315):
    x, y = polar(14.5, 14.5, 10.6, a)
    g.box(int(x) - 1, int(y), 3, 1, "b")
g.box(27, 13, 6, 2).box(26, 13, 1, 2, "B").box(33, 10, 7, 8).box(29, 15, 2, 2).box(39, 8, 1, 2)
FLOORS["sleep"] = {"g": g, "title": "5 and 6. The sleeping coat and the ramp head, 19 metres"}
BEDS = (0, 45, 135, 180, 225, 315)


def counter():
    st = []
    for a in range(15, 361, 15):
        st.append(["walk", polar(14.5, 14.5, 8, a)])
        if a % 360 in BEDS:
            st.append(["stand", 3, (a - 90) % 360, "bends to a hammock and counts who is in it"])
    return Guard("bed-counter", polar(14.5, 14.5, 8, 0), st)


c = counter()
ring = lambda a, b, r=6: [polar(14.5, 14.5, r, a + (b - a) * k / 6) for k in range(7)]
IN = [[.6, 11.6], [.6, 14.5], [6, 14.5]]
FLUE = [[18.5, 13.8], [16.6, 13.6], [16.4, 12.5], [14.5, 12.5]]
h = Guard("ramp man", [35.5, 14], [["stand", c.cycle, 180, "sits at the head of the ramp and looks down the passage"]])
area(5, "Round the flue", "sleep", [c], {"in the crawl's mouth": ([.6, 11.6], "dark"), "inside the bedding, behind the flue": ([14.5, 12.5], "dim")},
     [["round with him, by the north", IN + ring(270, 425) + FLUE],
      ["round against him, by the south", IN + ring(270, 112) + [[18.5, 15.4]] + FLUE, "wrong"]], least=6)
area(6, "The ramp man, left alone", "sleep", [h], {}, [["straight at him", [[21, 14], [34, 14]], "wrong"]])
notices, track, facing, STEP = W.notices, W.track, W.facing, W.STEP

FUSE = 12  # seconds from a flue door opening to somebody smelling it


def seen_on(fl, gs, path, start):
    """The first moment at which one of them notices somebody walking this path from this second, or None."""
    tr, secs = track(path)
    for dt, p, how in tr:
        assert fl.at(*p) != "#", (p, "in a wall")
        for x in gs:
            if notices(fl, x, start + dt, p, how):
                return round(start + dt, 1), x.name, p
    return None


def windows_of(fl, gs, path, a, b):
    ok = [seen_on(fl, gs, path, a + i * .2) is None for i in range(int((b - a) / .2))]
    out, s = [], None
    for i, v in enumerate(ok + [False]):
        if v and s is None:
            s = i
        elif not v and s is not None:
            out.append([round(a + s * .2, 1), round(a + i * .2, 1)])
            s = None
    return out


def smoke_up(phase):
    """The flue door is opened when the bed-counter is `phase` seconds into his round."""
    fl = FLOORS["sleep"]["g"]
    man = Guard("ramp man", [35.5, 14], [["stand", FUSE, 180, "sits at the head of the ramp"], ["run", [27, 14]], ["run", [18.4, 14.2]],
                ["stand", 32, 180, "beats at the flue door with a wet hide and shouts for the kitchen to open theirs", "deaf"], ["walk", [27, 14]], ["walk", [35.5, 14]], ["stand", 60, 180, "sits down again"]], loop=False)
    at, f, _ = c.where(phase)
    st, t = [], 0
    while t < FUSE:      # he finishes what he is doing until he smells it
        q, f, _ = c.where(phase + t)
        q2, _, _ = c.where(phase + t + .5)
        st.append(["walk", list(q2)] if math.dist(q, q2) > .4 else ["stand", .5, f])
        t += .5
    here = c.where(phase + t)[0]
    a = math.degrees(math.atan2(here[0] - 14.5, 14.5 - here[1])) % 360
    way = [polar(14.5, 14.5, 7, a + (90 - a) * k / 6) for k in range(1, 6)]   # round the bedding, whichever side is shorter
    if a > 270:
        way = [polar(14.5, 14.5, 7, a + (450 - a) * k / 6) for k in range(1, 6)]
    st += [["run", p] for p in way] + [["run", [18.2, 15.6]], ["stand", 32, 180, "holds the hide", "deaf"], ["walk", [22.5, 14.5]], ["stand", 60, 0, "gets his breath back"]]
    return fl, [man, Guard("bed-counter", list(at), st, loop=False)]


HIDES = {"south-east, behind the hammocks": ([[16.6, 14.5], [18.5, 15], [20.5, 18], [23, 20.5], [22.2, 23.4]], [[22.2, 23.4], [24.6, 20], [26, 16], [27.5, 14], [33.5, 14], [36, 12], [39.6, 10.5], [39.6, 8.5]]),
         "north-east, behind the hammocks": ([[16.6, 14.5], [18.5, 14], [20.5, 11], [23, 8.6], [22.2, 5.6]], [[22.2, 5.6], [24.6, 9], [26, 13], [27.5, 14], [33.5, 14], [36, 12], [39.6, 10.5], [39.6, 8.5]]),
         "the recess in the passage": ([[16.6, 14.5], [18.5, 14.3], [27.5, 14.3], [30, 16.4]], [[30, 16.4], [31, 14.3], [33.5, 14], [36, 12], [39.6, 10.5], [39.6, 8.5]]),
         "back behind the flue": ([[16.6, 14.5], [16.4, 12.5], [14.5, 12.5]], [[14.5, 12.5], [16.4, 12.5], [18.4, 13.4], [27.5, 13.6], [33.5, 14], [36, 12], [39.6, 10.5], [39.6, 8.5]])}


ASLEEP_BESIDE = {"north-east, behind the hammocks"}   # somebody walking within 2 m of a sleeper wakes them; the south-east hammock is empty


def event6():
    say, res = [], []
    for name, (go, on) in HIDES.items():
        good = []
        for phase in range(0, int(c.cycle), 2):
            fl, gs = smoke_up(phase)
            bold = [p + ["walk"] if i else p for i, p in enumerate(go)]
            for how, path in (("creeping", go), ("walking", bold)):
                if seen_on(fl, gs, path, 0) or any(notices(fl, x, i * STEP, go[-1], "still", "dark") for x in gs for i in range(int(track(path)[1] / STEP), 160)):
                    continue
                w = windows_of(fl, gs, on, 10, 50)
                w = [x for x in w if x[1] - x[0] >= 2]
                if w and not (how == "walking" and name in ASLEEP_BESIDE):
                    good.append((phase, how, w))
                    break
        res.append({"hide": name, "works_when_the_bed_counter_is_at_s": [g[0] for g in good], "then_leave_between_s": good[0][2] if good else []})
        say.append(f"6. smoke, then {name}: works at {len(good)} of {len(range(0, int(c.cycle), 2))} moments of his round " + (f"{[g[0] for g in good]} e.g. {good[len(good) // 2]}" if good else ""))
    return {"area": 6, "name": "Smoke at the flue door", "fuse_s": FUSE, "tries": res, "say": say, "ok": bool(res[0]["works_when_the_bed_counter_is_at_s"])}


W.EVENTS.append(event6)


# 7. The keep: the landing, the kitchen, the hall
g = Floor(28, 26).box(2, 1, 2, 2).box(2, 3, 10, 6).box(3, 9, 2, 5).box(2, 14, 10, 9).box(8, 12, 3, 2).box(12, 4, 3, 2).box(12, 18, 3, 1).box(15, 3, 11, 20).box(24, 23, 2, 2)
g.box(19, 10, 3, 2, "b").box(18, 6, 1, 1, "B").box(18, 15, 1, 1, "B").box(22, 6, 1, 1, "B").box(22, 15, 1, 1, "B").box(4, 17, 4, 2, "b")
FLOORS["keep"] = {"g": g, "title": "7. The keep: landing 10 metres, kitchen and barracks hall 8"}
D1, D2, D3, SG, TM = [20.5, 9.4], [18.4, 11], [22.6, 11], [16.5, 6.5], [24.5, 4.5]
calm = [Guard("dicer facing south", D1, [["stand", 60, 90, "dice"]]), Guard("dicer facing east", D2, [["stand", 60, 0, "dice"]]), Guard("dicer facing west", D3, [["stand", 60, 180, "dice"]]),
        Guard("sergeant", SG, [["stand", 60, 45, "leans by the door and watches the game"]]), Guard("toll-master", TM, [["stand", 60, 60, "writes on the lid of the toll chest"]])]
HATCH, CROSS = [[9.5, 13.4], [9.5, 14.6], [11, 16.5], [11.5, 18.5], [14, 18.5]], [[14, 18.5], [15.5, 18.6], [18, 21], [24.8, 22.4], [24.8, 24.5]]
area(7, "The hall, with everybody in it", "keep", calm, {"on the landing, by the flue door": ([9.5, 8.5], "dim"), "in the kitchen, by the flue door": ([9.5, 12.8], "dim"), "in the serving hatch": ([13.2, 18.5], "dark")},
     [["landing to flue door", [[2.8, 1.5], [4, 6], [9.5, 8.5]]], ["flue door to kitchen", [[9.5, 8.5], [4, 8.5], [4, 14.6], [8.6, 14.6], [9.5, 13.4]]], ["kitchen to hatch", HATCH], ["straight across the hall", CROSS, "wrong"]])


def smoke_landing(opener_first=True):
    """The kitchen's flue door is shut at 0, and the landing's is open. FUSE seconds later they smell it."""
    up = [[15.5, 5], [12, 5], [9.5, 7.6]]
    kit = [[15.5, 5], [12, 5], [4.2, 6], [4, 9], [4, 13.5], [9.3, 14.4]]
    beat = lambda who, at, f, n: Guard(who, at, [["stand", FUSE + n, f, "dice"]] + [["run", p] for p in up[:2]] + [["run", [9.5 - n, 7.6]], ["stand", 26 - n, 90, "beats at the landing's flue door with a wet hide", "deaf"]] + [["walk", p] for p in up[1::-1]] + [["walk", at], ["stand", 40, f, "dice again"]], loop=False)
    return [beat("first dicer", D1, 90, 0), beat("second dicer", D2, 0, 1),
            Guard("third dicer", D3, [["stand", FUSE, 180, "dice"]] + [["run", p] for p in kit] + [["stand", 14, 270, "opens the kitchen's flue door, and waits to hear it draw"]] + [["walk", p] for p in kit[-2::-1]] + [["walk", D3], ["stand", 40, 180, "dice again"]], loop=False),
            Guard("sergeant", SG, [["stand", FUSE, 45, "watches the game"], ["walk", [15.5, 5]], ["walk", [13.5, 5]], ["stand", 26, 180, "stands in the doorway and shouts up at them"], ["walk", [15.5, 5]], ["walk", SG], ["stand", 40, 45, "watches the game"]], loop=False),
            Guard("toll-master", TM, [["stand", FUSE + 1, 180, "looks up"], ["stand", 27, 270, "kneels to the chest, and tries every lock on it"], ["stand", 40, 120, "sits on it, with his face to the hall"]], loop=False)]


def event7():
    fl, gs = FLOORS["keep"]["g"], smoke_landing()
    hid = seen_on(fl, gs, HATCH, 0)
    stay = [round(i * STEP, 1) for i in range(100, 600) if any(notices(fl, x, i * STEP, (13.2, 18.5), "still", "dark") for x in gs)]
    w = windows_of(fl, gs, CROSS, 8, 45)
    late = [seen_on(fl, gs, [[9.5, 13.4], [9.5, 13.5]], t) for t in range(10, 20)]
    # the tempting way: open the landing's door while the kitchen's is shut, and wait on the landing or in the kitchen
    wrong = {n: any(notices(fl, x, i * STEP, p, "still", "dim") for x in gs for i in range(int(FUSE / STEP), 420)) for n, p in {"on the landing, in the far corner": (2.6, 8.4), "on the back stair": (4, 11), "in the kitchen, behind the table": (3.4, 18.5)}.items()}
    N = [[9.5, 8.5], [4, 8.5], [4, 14.6], [9, 15.5], [11, 16.5], [11.5, 18.5], [14, 18.5]] + CROSS[1:]
    flee = {how: [t for t in range(0, 40) if seen_on(fl, gs, [p + [how] if i else p for i, p in enumerate(N)], t) is None] for how in ("creep", "walk", "run")}
    dash = windows_of(fl, gs, [[4, 11], [4, 14.6], [9, 15.5], [11, 16.5], [11.5, 18.5], [14, 18.5]] + CROSS[1:], 8, 45)
    say = [f"7. smoke on the landing: kitchen to hatch noticed: {hid}; hatch seen at {stay[:1]}; leave the hatch in {w}; staying at the kitchen's flue door: {next((x for x in late if x), None)}",
           f"   hiding places that fail: {wrong}; from the back stair to the vault, all in one go: {dash}; from the landing door to the vault, at every pace: {flee}"]
    return {"area": 7, "name": "The kitchen's flue door shut with the landing's open", "leave_the_hatch_s": w, "places_that_look_safe": wrong, "from_the_landing_to_the_vault": flee, "guards": [{"who": x.name, "table": x.table()} for x in gs], "say": say,
            "ok": hid is None and not stay and any(b - a >= 4 for a, b in w) and all(wrong.values()) and not any(flee.values())}


W.EVENTS.append(event7)

# 8 and 9. The vault, the lid gallery and the hollow
g = Floor(27, 32).box(10, 3, 12, 13).box(3, 6, 6, 7).box(9, 6, 1, 7, "|").box(20, 1, 2, 2).box(15, 16, 2, 1).box(8, 17, 15, 4).box(9, 21, 1, 1).box(4, 22, 8, 7).box(1, 25, 3, 2)
g.box(13, 8, 2, 2, "B").box(18, 8, 2, 2, "B").box(19, 12, 2, 2, "B").box(18, 17, 1, 2, "B")
FLOORS["vault"] = {"g": g, "title": "8 and 9. The vault, the lid gallery and the hollow, 2 metres"}
STOOL, LID3, BARS = [16, 14], [9.5, 19.8], [10.6, 11]
KEY, NOOK, SPOT, LOCK, EAST = [17.5, 17.5], [19.5, 17.5], [11.5, 4.5], [10.5, 8.6], [21.4, 13]
r1 = [["stand", 12, 270, "sits on his stool with the hook across his knees, facing the stair"], ["walk", [16, 18.6]], ["walk", LID3], ["stand", 4, 90, "knocks three times on the third lid"], ["stand", 14, 90, "listens for somebody to knock back"],
      ["walk", [16, 18.6]], ["walk", STOOL]]
j = Guard("Counts-the-Lids", STOOL, r1)
P2, WEST = [20.6, 6.4], [13.8, 7.2]
GAL = [[16.5, 17.3], KEY]
area(8, "The vault, while he keeps his round", "vault", [j], {"at the foot of the stair": ([21.4, 1.6], "dark"), "behind the east pillar": (P2, "dim"), "behind the south-east pillar": (EAST, "dim"), "in the lit square": (SPOT, "bright"), "behind the west pillar": (WEST, "dim"), "by the buttress in the gallery": (NOOK, "dark")},
     [["stair to the east pillar", [[21.4, 1.6], P2]], ["east pillar to the lit square", [P2, [19, 4.4], SPOT]], ["south-east pillar to the lock-room door", [EAST, [18, 11], LOCK]],
      ["lock-room door to the lit square", [LOCK, SPOT]], ["behind the west pillar to the lit square", [WEST, SPOT]], ["for the key, with nobody shouting", [P2, [21.4, 14.6], [18, 14.8], [16.6, 15.2]] + GAL, "wrong"]], least=6)


def shouted(t0):
    """You step into the lit square t0 seconds into his round. The prisoners see you at once and start to shout."""
    at, f, _ = j.where(t0)
    st, t = [], 0
    while t < 1.5:
        q, f, _ = j.where(t0 + t)
        q2 = j.where(t0 + t + .5)[0]
        st.append(["walk", list(q2)] if math.dist(q, q2) > .4 else ["stand", .5, f])
        t += .5
    here = j.where(t0 + t)[0]
    if here[1] > 16:
        st += [["walk", [16, 18.6]]] if here[0] < 15.5 else []
        st += [["walk", STOOL]]
    st += [["walk", BARS, "deaf"], ["stand", 24, 180, "strikes the bars with his hook and swears at them", "deaf"], ["walk", STOOL], ["stand", 60, 270, "sits down again"]]
    return Guard("Counts-the-Lids", list(at), st, loop=False)


STEPOUT, FETCH = [SPOT, WEST], [WEST, [16.4, 7], [16.9, 13], [16.5, 15.5], [16.5, 17.2], KEY, [16.5, 17.2], [16.6, 15.2], [18, 14.6], [21.4, 14.8], EAST]


def event8():
    fl, how = FLOORS["vault"]["g"], {}
    for t0 in range(0, 11):
        k = shouted(t0)
        stay = seen_on(fl, [k], [SPOT, [SPOT[0] + .01, SPOT[1]]], 0) or any(notices(fl, k, i * STEP, tuple(SPOT), "still", "bright") for i in range(0, 80))
        for name in ("creep", "walk"):
            out = seen_on(fl, [k], [SPOT, WEST + [name]], 1.5)
            w = [x for x in windows_of(fl, [k], [p + [name] if i else p for i, p in enumerate(FETCH)], 3, 30) if x[1] - x[0] >= 2]
            how.setdefault(name, []).append({"he_has_sat_s": t0, "stay_in_the_light": bool(stay), "step_out_noticed": out, "leave_the_pillar_s": w})
    back = any(notices(fl, shouted(5), i * STEP, tuple(EAST), "still", "dim") for i in range(700))
    say = [f"8. seen in the lit square, then the key, {n}: {[(a['he_has_sat_s'], a['stay_in_the_light'], a['step_out_noticed'], a['leave_the_pillar_s']) for a in v[::3]]}" for n, v in how.items()] + [f"   behind the south-east pillar while he walks back: {'seen' if back else 'safe'}"]
    return {"area": 8, "name": "Seen on purpose", "ways": how, "guards": [{"who": j.name, "table": shouted(5).table()}], "say": say, "ok": all(a["leave_the_pillar_s"] and not a["step_out_noticed"] for a in how["walk"]) and not back}


W.EVENTS.append(event8)

# 2. The outside of the thatch, drawn as you face it: across, and metres above the lake
g = Floor(14, 30, " ").box(1, 0, 12, 29, "=").box(1, 16, 12, 1, "_").box(2, 6, 4, 7, "n").box(6, 7, 4, 5, "o").box(9, 5, 4, 5, "/").box(6, 1, 2, 1, "D").box(1, 28, 12, 1, "_")
FLOORS["thatch"] = {"g": g, "title": "2. The outside of the thatch, seen from the yard. The top row is 29 metres above the lake, the bottom row 1", "marks": []}

# 6b. The lower ramp
g = Floor(29, 29).ring(14.5, 14.5, 11.6, 13.7, ".", 75, 330)
FLOORS["lower"] = {"g": g, "title": "6b. The lower ramp, falling from 19 metres to 10. Nobody walks it"}

MARKS = {
    "islet": [("1", 21, 4), ("w", 54, 34), ("g", 28, 56), ("g", 32, 56)],
    "loft": [("s", 0, 12), ("F", 10, 12), ("c", 12, 21), ("e", 21, 4), ("z", 2, 19)],
    "ramp": [("S", 6, 14), ("t", 6, 9), ("t", 24, 5), ("F", 7, 15), ("F", 29, 15)],
    "sleep": [("F", 16, 14), ("k", 14, 6), ("r", 35, 14), ("v", 39, 8)] + [("z", int(polar(14.5, 14.5, 10.6, a)[0]), int(polar(14.5, 14.5, 10.6, a)[1])) for a in (0, 45, 225, 315)],
    "keep": [("v", 2, 1), ("F", 9, 8), ("F", 9, 12), ("d", 20, 9), ("d", 18, 11), ("d", 22, 11), ("G", 16, 6), ("T", 24, 4), ("$", 25, 3), ("H", 13, 18), ("v", 24, 24), ("Y", 25, 12)],
    "vault": [("^", 20, 1), ("t", 21, 2), ("L", 16, 14), ("*", 11, 4), ("p", 5, 7), ("p", 5, 9), ("p", 6, 11), ("O", 9, 8), ("K", 17, 17), ("$", 10, 14), ("3", 9, 21), ("2", 13, 21), ("1", 20, 21), ("$", 5, 27), ("h", 6, 23), ("h", 10, 24), ("h", 9, 28), ("h", 5, 24), ("h", 7, 28), ("h", 11, 26), ("<", 1, 25)],
}
for k, m in MARKS.items():
    FLOORS[k]["marks"] = m
