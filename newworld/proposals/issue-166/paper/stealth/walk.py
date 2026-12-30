"""Fort Gysilla: the floors in squares of one metre, every guard's timetable, and the proof that each crossing can be made.

    ~/.argonia/venv/bin/python walk.py          writes walk.json and maps.txt beside this file, prints the windows; exits 1 if one fails

A floor is a grid of one-metre squares (x east, y south, both counted from 0). '#' is solid, 'B' is tall cover, 'b' is low cover that hides
somebody creeping, '.' is floor, '"' is dry straw, which rustles. A guard is a list of steps that repeats: ["walk", [x, y]], ["run", [x, y]] or
["stand", seconds, facing]. 0 degrees is east, 90 south, 180 west, 270 north. Every tenth of a second we ask of each guard: is there a clear line,
is the player within 95 degrees of the way they face, how far apart are they, and is that inside the distance at which they'd notice."""
import json
import math
import sys
from pathlib import Path

CREEP, WALK, RUN, GWALK, GRUN, CLIMB, CLIMBDOWN = .674, 1.14, 5.3, 1.144, 5.3, 1.43, 1.11
STEP = .1
# metres at which somebody with Sneak 15 notices a player with Sneak 15 in light clothes (stealth.md, section 3)
SEEN = {"creep": 20, "walk": 25, "climb": 25, "run": 35, "still": {"dark": 10, "dim": 14, "bright": 18}}
HEARD_OPEN = {"creep": 11, "walk": 16, "climb": 16, "run": 32, "still": 0}
HEARD_WALL = {"creep": 4, "walk": 8, "climb": 8, "run": 16, "still": 0}
RUSTLE = {"creep": 8, "walk": 16, "climb": 16, "run": 32, "still": 0}
OUTDOORS = 2.1
SPEED = {"creep": CREEP, "walk": WALK, "run": RUN, "climb": CLIMB, "climbdown": CLIMBDOWN}


class Floor:
    def __init__(self, w, h, fill="#"):
        self.g = [[fill] * w for _ in range(h)]
        self.w, self.h, self.known = w, h, {}

    def box(self, x, y, w, h, c="."):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.g[j][i] = c
        return self

    def ring(self, cx, cy, r1, r2, c=".", a1=None, a2=None):
        """Squares whose middle is between two radii; angles clockwise from north."""
        for j in range(self.h):
            for i in range(self.w):
                dx, dy = i + .5 - cx, j + .5 - cy
                a = math.degrees(math.atan2(dx, -dy)) % 360
                inside = a1 is None or (a1 <= a <= a2 if a1 <= a2 else a >= a1 or a <= a2)
                if r1 <= math.hypot(dx, dy) < r2 and inside:
                    self.g[j][i] = c
        return self

    def at(self, x, y):
        i, j = int(math.floor(x)), int(math.floor(y))
        return self.g[j][i] if 0 <= i < self.w and 0 <= j < self.h else "#"

    def clear(self, a, b):
        k = (round(a[0], 1), round(a[1], 1), round(b[0], 1), round(b[1], 1))
        if k not in self.known:
            self.known[k] = self.clear_line(a, b)
        return self.known[k]

    def clear_line(self, a, b):
        d = math.dist(a, b)
        n = max(1, int(d / .1))
        return all(self.at(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) not in "#Bb" for k in range(1, n))

    def rows(self):
        return ["".join(r) for r in self.g]


def facing(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360


class Guard:
    def __init__(self, name, at, steps, loop=True):
        self.name, self.start, self.steps, self.loop = name, at, steps, loop
        self.legs, t, p, f = [], 0.0, tuple(at), 0
        for s in steps:
            if s[0] == "stand":
                f = s[2] if len(s) > 2 and s[2] is not None else f
                self.legs.append((t, t + s[1], p, p, f, s[3] if len(s) > 3 else "", len(s) > 4))
                t += s[1]
            else:
                q = tuple(s[1])
                f = facing(p, q)
                dt = math.dist(p, q) / (GRUN if s[0] == "run" else GWALK)
                self.legs.append((t, t + dt, p, q, f, "", len(s) > 2))
                t, p = t + dt, q
        self.cycle = t
        assert not loop or math.dist(p, at) < .01, name

    def where(self, t):
        t = t % self.cycle if self.loop else min(t, self.cycle - .001)
        for a, b, p, q, f, _, deaf in self.legs:
            if a <= t < b:
                k = (t - a) / (b - a)
                return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k), f, deaf
        return self.legs[-1][3], self.legs[-1][4], self.legs[-1][6]

    def table(self):
        return [{"from_s": round(a, 1), "to_s": round(b, 1), "from": p, "to": q, "faces_deg": round(f), "why": w} | ({"too_much_noise_to_hear": True} if d else {}) for a, b, p, q, f, w, d in self.legs]


def notices(fl, g, t, p, how, light="dim", out=False):
    at, f, deaf = g.where(t)
    d = math.dist(at, p)
    m = OUTDOORS if out else 1
    if d > (SEEN["still"][light] if how == "still" else SEEN[how]) * m:
        return False
    line = fl.clear(at, p)
    rustle = fl.at(*p) == '"' and d < RUSTLE[how]
    if deaf:
        rustle = False
    if not line:
        return rustle or not deaf and d < HEARD_WALL[how] * m
    off = abs((facing(at, p) - f + 180) % 360 - 180)
    if off <= 95:
        lim = SEEN["still"][light] if how == "still" else SEEN[how]
        return rustle or d < lim * m
    return rustle or d < (1.2 if deaf else HEARD_OPEN[how] * m)


def track(path):
    """[(seconds from the start, place, how)] along [[x, y], [x, y, how], ...]"""
    out, t = [], 0.0
    for a, b in zip(path, path[1:]):
        how = b[2] if len(b) > 2 else "creep"
        d, v = math.dist(a[:2], b[:2]) if len(b) < 4 else b[3], SPEED[how]
        n = max(1, round(d / v / STEP))
        for k in range(n):
            out.append((t + k * STEP, (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n), "climb" if how == "climbdown" else how))
        t += d / v
    out.append((t, tuple(path[-1][:2]), "creep"))
    return out, t


def windows(ok, cycle, loop=True):
    """Runs of true in a list of tenths, joined over the end of the cycle."""
    runs, s = [], None
    for i, v in enumerate(ok + [False]):
        if v and s is None:
            s = i
        elif not v and s is not None:
            runs.append([s * STEP, i * STEP])
            s = None
    if loop and len(runs) > 1 and runs[0][0] == 0 and runs[-1][1] >= len(ok) * STEP - .01:
        runs[0][0] = runs.pop()[0] - cycle
    return [[round(a, 1), round(b, 1)] for a, b in runs]


def common(gs):
    """The time after which everybody repeats together; every group here shares one round or stands alone."""
    c = max(g.cycle for g in gs)
    assert all(abs(c / g.cycle - round(c / g.cycle)) < .02 for g in gs), [(g.name, g.cycle) for g in gs]
    return c


def leg(fl, gs, path, lights=(), out=False, loop=True):
    tr, secs = track(path)
    c = common(gs) if gs else 60
    ok = [not any(notices(fl, g, i * STEP + dt, p, how, "dim", out) for g in gs for dt, p, how in tr) for i in range(int(c / STEP))]
    for dt, p, how in tr:
        assert fl.at(*p) not in "#", (p, "in a wall")
    return secs, windows(ok, c, loop), sum(math.dist(a[:2], b[:2]) for a, b in zip(path, path[1:]))


def hold(fl, gs, p, light="dim", out=False, loop=True):
    c = common(gs) if gs else 60
    bad = [any(notices(fl, g, i * STEP, p, "still", light, out) for g in gs) for i in range(int(c / STEP))]
    return windows(bad, c, loop)


FLOORS, AREAS, EVENTS = {}, [], []


def area(no, name, floor, gs, holds, legs, out=False, loop=True, least=0):
    AREAS.append({"no": no, "name": name, "floor": floor, "gs": gs, "holds": holds, "legs": legs, "out": out, "loop": loop, "least": least})


from floors import *  # noqa: E402,F403  the place itself


def main():
    bad, res = 0, []
    for a in AREAS:
        fl = FLOORS[a["floor"]]["g"]
        print(f"\n{a['no']}. {a['name']}   " + ", ".join(f"{g.name} {g.cycle:.1f}s" for g in a["gs"]))
        r = {"area": a["no"], "name": a["name"], "floor": a["floor"], "guards": [{"who": g.name, "round_s": round(g.cycle, 1), "repeats": g.loop, "table": g.table()} for g in a["gs"]], "holds": {}, "legs": []}
        for n, (p, light) in a["holds"].items():
            u = hold(fl, a["gs"], p, light, a["out"], a["loop"])
            r["holds"][n] = {"at": p, "light": light, "unsafe_s": u}
            print(f"   hold {n} {p} {light}: " + ("safe for ever" if not u else f"seen {u}"))
        for l in a["legs"]:
            n, path = l[0], l[1]
            after = l[2] if len(l) > 2 else None
            secs, win, m = leg(fl, a["gs"], path, out=a["out"], loop=a["loop"])
            best = max((b - s for s, b in win), default=0)
            r["legs"].append({"leg": n, "path": path, "metres": round(m, 1), "takes_s": round(secs, 1), "safe_starts_s": win, "longest_window_s": round(best, 1)})
            fail = best < a["least"]
            if after == "bold":
                r["legs"][-1]["a_bold_try"] = True
                fail = best < 2
            if after == "wrong":
                r["legs"][-1]["a_wrong_try"] = True
                fail = bool(win)
            bad += fail
            print(f"   {'FAIL ' if fail else ''}{n}: {m:.1f} m, {secs:.1f} s, start in {win}")
        res.append(r)
    here = Path(__file__).parent
    for e in EVENTS:
        r = e()
        print("\n" + "\n".join(r.pop("say")))
        bad += not r.pop("ok")
        res.append(r)
    here.joinpath("walk.json").write_text(json.dumps({"speeds": SPEED | {"guard": GWALK}, "seen_m": SEEN, "heard_clear_m": HEARD_OPEN, "heard_through_wall_m": HEARD_WALL, "on_dry_straw_m": RUSTLE, "outdoors_times": OUTDOORS, "floors": {k: {"title": f["title"], "rows": f["g"].rows(), "marks": f.get("marks", [])} for k, f in FLOORS.items()}, "areas": res}, indent=1))
    out = []
    for k, f in FLOORS.items():
        out.append(f"{f['title']}\n    " + "".join(str(i // 10) if i % 10 == 0 else " " for i in range(f["g"].w)) + "\n    " + "".join(str(i % 10) for i in range(f["g"].w)))
        marks = {(int(x), int(y)): c for c, x, y in f.get("marks", [])}
        out += [f"{j:3d} " + "".join(marks.get((i, j), c) for i, c in enumerate(row)) for j, row in enumerate(f["g"].rows())]
        out.append("")
    here.joinpath("maps.txt").write_text("\n".join(out))
    print("\n" + (f"{bad} failed" if bad else "every crossing can be made, and every wrong try is caught"))
    return bad and 1


if __name__ == "__main__":
    sys.exit(main())
