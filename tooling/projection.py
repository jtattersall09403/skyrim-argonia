#!/usr/bin/env python3
"""How long the #118 delivery has taken and how long it has left, measured from the logs, with a calibrated range.

    python3 tooling/projection.py --out DIR          recompute, append one row to docs/projection-history.jsonl,
                                                    write DIR/index.html (the dashboard, data inline) and print the
                                                    publish call
    python3 tooling/projection.py --dry-run          recompute and print the estimate; write nothing

No hand input: every number comes from the place fault ledgers (newworld/places/*/walk-faults.jsonl), the place time
logs (timelog.jsonl), the owner items ledger and its git history (docs/owner-items.jsonl), the job records
(~/.argonia/jobs) and the in-game stills (~/.argonia/state/ingame-check). The method is docs/design/projection.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import math
import os
import random
import re
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "docs" / "projection-history.jsonl"
EVENTS = ROOT / "docs" / "projection-events.jsonl"
PAGE = ROOT / "tooling" / "projection_page.html"
JOBS = Path(os.environ.get("ARGONIA_JOBS", Path.home() / ".argonia" / "jobs"))
STILLS = Path(os.environ.get("ARGONIA_STILLS", Path.home() / ".argonia" / "state" / "ingame-check"))
ISSUE = 118
START = dt.datetime(2026, 12, 2, 19, 49, tzinfo=dt.timezone.utc).timestamp()   # the owner's #118 walk ended
SLUG = "3043d1d1-8253-4957-9f4c-1e24eb0f6137"   # the dashboard artifact: claude.ai/artifact/6xgJMJ44rcq9hb7EqAD9e6
TAIL_STEPS = ("world rebuild", "LOD", "SKSE build", "quest build", "full gate", "deploy", "final walk")
# Reference class (planning fallacy: people finish later than they forecast; Buehler 1994, Flyvbjerg 2006): the
# typical software or project forecast slips by a factor near 1.5, so the prior on the finish drift k (hours the
# projected finish moves per hour that passes) is centred on 1 - 1/1.5 = 0.33. Its sd is 1.0, weak against the
# record: a few hours of estimates outweigh it, so a record whose estimate rises is never pulled back to "slipping".
PRIOR_K, PRIOR_K_SD = 0.33, 1.0
GAP_WORK = 15 * 60          # a gap between place-tool commands shorter than this counts as working time
WALK_GAP = 30 * 60          # stills further apart than this start a new walk session


def iso(t: float) -> str:
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ts(s: str) -> float:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


# ---- sources ------------------------------------------------------------------------------------------------------

def void_ranges(events_file: Path = None) -> list[tuple[int, int]]:
    """Still ranges of walks whose judgements are void (a walk that benched an old build): their seen and reopen
    events and the rows they opened are not evidence. Rows of kind "void" in docs/projection-events.jsonl."""
    f = events_file or EVENTS
    out = []
    if f.exists():
        for l in f.read_text().splitlines():
            if l.strip():
                e = json.loads(l)
                if e.get("kind") == "void" and "still_from" in e:
                    out.append((int(e["still_from"]), int(e.get("still_to") or 10 ** 9)))
    return out


def load_faults(places: Path, void: list[tuple[int, int]] | None = None) -> list[dict]:
    void = void_ranges() if void is None else void
    isvoid = lambda e: e.get("still") is not None and any(a <= int(e["still"]) <= b for a, b in void)
    rows = []
    for f in sorted(places.glob("*/walk-faults.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                log = r.get("log", [])
                if log and isvoid(log[0]):
                    continue                                 # a row opened by a void walk
                r["place"] = f.parent.name
                r["events"] = [(ts(e["at"]), e["state"]) for i, e in enumerate(log)
                               if not (i and e["state"] in ("seen", "open") and isvoid(e))]
                rows.append(r)
    return rows


def closed_rows(repo: Path) -> list[dict]:
    """Rows whose every event a voided walk set aside: once known, they stay in the work known, closed (state `void`)
    from their first event. Only the progress chart counts them."""
    rows = []
    for f in sorted((repo / "newworld" / "places").glob("*/walk-faults.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line) if line.strip() else None
            log = (r or {}).get("log", [])
            if log and all(e.get("void") for e in log):
                rows.append({"place": f.parent.name, "events": [(ts(log[0]["at"]), "void")]})
    return rows


def churn_faults(repo: Path) -> list[dict] | None:
    """The ledgers as the faults tool settles them: an event it marked void (a walk whose build was not proven) is no
    evidence, and a row opened only by void events is left out. None when the ledgers carry no void marks yet (an
    older tree): the raw ledgers with the hand-kept void ranges are read instead."""
    places = repo / "newworld" / "places"
    raw = []
    for f in sorted(places.glob("*/walk-faults.jsonl")):
        raw += [(f.parent.name, json.loads(l)) for l in f.read_text().splitlines() if l.strip()]
    if not any(e.get("void") for _, r in raw for e in r.get("log", [])):
        return None
    rows = []
    for place, r in raw:
        live = [e for e in r.get("log", []) if not e.get("void")]
        if live:
            rows.append({**r, "place": place, "events": [(ts(e["at"]), e["state"]) for e in live]})
    return rows


def churn_summary(repo: Path) -> dict | None:
    """From `faults churn --json`, over rounds whose build was proven: cures seen holding, reopened, and new faults
    the cures made (origin regression)."""
    p = subprocess.run(["python3", "-m", "tools.ingame.faults", "churn", "--json"], cwd=repo, capture_output=True,
                       text=True)
    try:
        d = json.loads(p.stdout)
    except ValueError:
        return None
    out = {"seen": 0, "reopened": 0, "regression": 0, "proven_rounds": 0}
    for rounds in d.get("places", {}).values():
        for r in rounds:
            if r.get("proven"):
                out["proven_rounds"] += 1
                out["seen"] += r.get("seen") or 0
                out["reopened"] += r.get("reopened") or 0
                out["regression"] += (r.get("origin") or {}).get("regression") or 0
    return out


def load_worklog(places: Path) -> dict[str, list[tuple[float, float]]]:
    out = {}
    for f in sorted(places.glob("*/timelog.jsonl")):
        iv = []
        for line in f.read_text().splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("t") == "cmd" and e.get("start") and e.get("end"):
                iv.append((float(e["start"]), float(e["end"])))
        out[f.parent.name] = sorted(iv)
    return out


def working_hours(iv: list[tuple[float, float]], a: float, b: float) -> float:
    """Command time plus gaps under GAP_WORK between commands, inside [a, b]."""
    tot, last = 0.0, None
    for s, e in iv:
        if e < a or s > b:
            continue
        s, e = max(s, a), min(e, b)
        if last is not None and s > last:
            if s - last < GAP_WORK:
                tot += s - last
        tot += max(0.0, e - max(s, last or s))
        last = max(e, last or e)
    return tot / 3600


def load_items(repo: Path) -> list[dict]:
    """Each #118 item with the time it entered the ledger and the time it was first done, from the ledger's git
    history (a confirmation time wins where it is earlier)."""
    rel = "docs/owner-items.jsonl"
    try:
        log = subprocess.run(["git", "-C", str(repo), "log", "--reverse", "--format=%H %ct", "--", rel],
                             capture_output=True, text=True, check=True).stdout.split("\n")
    except (subprocess.CalledProcessError, FileNotFoundError):
        log = []
    items: dict[int, dict] = {}
    for line in filter(None, log):
        sha, t = line.split()
        blob = subprocess.run(["git", "-C", str(repo), "show", f"{sha}:{rel}"], capture_output=True, text=True).stdout
        for raw in blob.splitlines():
            try:
                r = json.loads(raw)
            except ValueError:
                continue
            if r.get("kind") != "item" or r.get("issue") != ISSUE:
                continue
            it = items.setdefault(r["k"], {"k": r["k"], "item": r["item"], "added": float(t), "done": None})
            if r.get("state") == "done" and it["done"] is None:
                it["done"] = float(t)
    cur = repo / rel
    if cur.exists():
        for raw in cur.read_text().splitlines():
            r = json.loads(raw)
            if r.get("kind") != "item" or r.get("issue") != ISSUE:
                continue
            it = items.setdefault(r["k"], {"k": r["k"], "item": r["item"], "added": START, "done": None})
            if r.get("confirmed_at"):
                c = ts(r["confirmed_at"])
                it["done"] = c if it["done"] is None else min(c, it["done"])
            if r.get("state") != "done":
                it["done"] = None
    return sorted(items.values(), key=lambda i: i["k"])


JOB_KINDS = [
    ("landing", r"place_land\.sh"), ("bench", r"bench_deploy\.sh"), ("rebuild", r"tools/newworld/rebuild\.sh"),
    ("lod", r"gpu-box/lod\.sh"), ("skse", r"skse_build"), ("quest", r"quest_build|tools\.questbuild|questform build"),
    ("deploy", r"places_deploy\.sh|gpu-box/deploy\.sh|tooling/deploy\.sh"), ("gate", r"make (-C \S+ )?check"),
]


def load_jobs(d: Path) -> list[dict]:
    out = []
    for c in glob.glob(str(d / "*.cmd")):
        n = c[:-4]
        if not os.path.exists(n + ".rc"):
            continue
        cmd = Path(c).read_bytes().replace(b"\0", b" ").decode("utf8", "replace")
        kind = next((k for k, rx in JOB_KINDS if re.search(rx, cmd)), None)
        if not kind:
            continue
        try:
            rc = int(Path(n + ".rc").read_text().strip() or 1)
        except ValueError:
            rc = 1
        a, b = os.path.getmtime(c), os.path.getmtime(n + ".rc")
        if kind == "gate":
            try:
                head = Path(n + ".log").read_bytes()[:20000].decode("utf8", "replace")
            except OSError:
                head = ""
            if "FULL" not in head and "check-all" not in cmd:
                continue
        if kind == "rebuild" and "smallrun" in cmd:
            continue                                     # the small test world, not the province
        out.append({"kind": kind, "start": a, "end": b, "secs": b - a, "rc": rc,
                    "stem": re.sub(r"\d+$", "", os.path.basename(n))})
    return out


def sequences(jobs: list[dict], kind: str, t: float) -> list[float]:
    """Seconds each named run of a step took to reach green, its red tries counted (world-rebuild, world-rebuild2,
    ... world-rebuild5 is one sequence)."""
    by: dict[str, list[dict]] = {}
    for j in jobs:
        if j["kind"] == kind and j["end"] <= t:
            by.setdefault(j["stem"], []).append(j)
    out = []
    for js in by.values():
        tot = 0.0
        for j in sorted(js, key=lambda j: j["start"]):
            tot += j["secs"]
            if j["rc"] == 0:
                out.append(tot)
                tot = 0.0
    return out


# Tail steps measured outside the job records (each the longer of the measured runs, with its source).
MEASURED_ELSEWHERE = {"lod": (5208.0, "docs/phases/nw-02 row 11: full LOD 5,208 s (terrain 1,614, TexGen 283, "
                                      "DynDOLOD 2,944); the other full run took 3,457 s")}


def load_stills(d: Path) -> list[float]:
    out = []
    for f in glob.glob(str(d / "*.json")):
        try:
            t = json.loads(Path(f).read_text()).get("taken")
        except (ValueError, OSError):
            continue
        if t:
            out.append(ts(t))
    return sorted(out)


def walk_sessions(stills: list[float]) -> list[dict]:
    ses, cur = [], []
    for t in stills:
        if cur and t - cur[-1] > WALK_GAP:
            ses.append(cur)
            cur = []
        cur.append(t)
    if cur:
        ses.append(cur)
    return [{"start": s[0], "end": s[-1], "n": len(s)} for s in ses if len(s) >= 20]


def walks(stills: list[float], gap: float = 3 * 3600) -> list[dict]:
    """Walk sessions less than `gap` apart joined into one walk (a walk pauses for readings and bench deploys)."""
    out: list[dict] = []
    for s in walk_sessions(stills):
        if out and s["start"] - out[-1]["end"] < gap:
            out[-1] = {"start": out[-1]["start"], "end": s["end"], "n": out[-1]["n"] + s["n"]}
        else:
            out.append(dict(s))
    return out


# ---- (b) the bottom-up estimate ----------------------------------------------------------------------------------

def state_at(events: list[tuple[float, str]], t: float) -> str | None:
    st = None
    for a, s in events:
        if a <= t:
            st = s
    return st


def quantile(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    if not xs:
        return math.nan
    i = q * (len(xs) - 1)
    lo = int(math.floor(i))
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def med(xs, default=None):
    return statistics.median(xs) if xs else default


def beta_q(a: float, b: float, qs: tuple, seed: int = 7) -> list[float]:
    rnd = random.Random(seed)
    s = [rnd.betavariate(a, b) for _ in range(4000)]
    return [quantile(s, q) for q in qs]


def lanes(chains: list[float], n: int = 2) -> float:
    """Longest of n parallel lanes when the place chains are dealt longest first (at most two place agents run)."""
    ls = [0.0] * n
    for c in sorted(chains, reverse=True):
        ls[ls.index(min(ls))] += c
    return max(ls)


def bottom_up(t: float, faults, worklog, items, jobs, stills) -> dict | None:
    places: dict[str, dict] = {}
    reopen = seen = 0
    for r in faults:
        ev = [e for e in r["events"] if e[0] <= t]
        if not ev:
            continue
        p = places.setdefault(r["place"], {"open": 0, "cured": 0, "seen": 0, "first": ev[0][0], "cures": 0})
        p["first"] = min(p["first"], ev[0][0])
        st = ev[-1][1]
        if st in ("open", "cured", "seen"):
            p[st] += 1
        for (_, a), (_, b) in zip(ev, ev[1:]):
            if a == "cured" and b == "open":
                reopen += 1
            if a == "cured" and b == "seen":
                seen += 1
        p["cures"] += sum(1 for _, s in ev if s == "cured")
    ms, tot_h, tot_c = [], 0.0, 0
    for name, p in places.items():
        h = working_hours(worklog.get(name, []), p["first"], t)
        if p["cures"]:
            ms.append(h / p["cures"])
            tot_h += h
            tot_c += p["cures"]
    if not tot_c:
        return None                                     # no fault has been cured yet: no measured cost per fault
    # reopen share r: Beta(2, 2) prior (mean 0.5, the middle of the first projection's measured 0.32 to 0.75)
    ra, rb = reopen + 2, seen + 2
    r_lo, r_hi = beta_q(ra, rb, (0.05, 0.95))
    r_c = ra / (ra + rb)
    m_c = tot_h / tot_c
    m_lo, m_hi = (quantile(ms, 0.25), quantile(ms, 0.75)) if len(ms) > 1 else (m_c, m_c)
    m_lo, m_hi = min(m_lo, m_c), max(m_hi, m_c)

    def jmed(kind, default=None, whole=False):
        """Median green run of a repeated step; for a one-off tail step the longest green run (the shorter runs of
        the same script are partial: one stage, a test world)."""
        xs = [j["secs"] for j in jobs if j["kind"] == kind and j["rc"] == 0 and j["end"] <= t]
        v = (max(xs) if whole else med(xs)) if xs else default
        return v, "measured" if xs else "not measured"

    land, _ = jmed("landing", 274.0)
    bench, _ = jmed("bench", 468.0)
    st_before = [s for s in stills if s <= t]
    ses = walk_sessions(st_before)
    per_still = med([(s["end"] - s["start"]) / s["n"] for s in ses], 46.0)
    walk_n = max([s["n"] for s in ses], default=400)

    def loop(r, m):
        chains, detail = [], {}
        for name, p in places.items():
            rows, checked, h, rounds = p["open"], p["open"] + p["cured"], 0.0, 0
            while checked >= 1 and rounds < 40:
                h += rows * m + (land + bench) / 3600 + checked * per_still / 3600
                rounds += 1
                rows = r * checked
                checked = rows
            chains.append(h)
            detail[name] = round(h, 2)
        return lanes(chains), detail

    loop_c, chain_c = loop(r_c, m_c)
    loop_lo, _ = loop(r_lo, m_lo)
    loop_hi, _ = loop(r_hi, m_hi)
    have = [i for i in items if i["added"] <= t]
    done = [i for i in have if i["done"] is not None and i["done"] <= t]
    # the pace over whole two-hour slots of the start-anchored grid, so it does not sag minute by minute
    slot = START + math.floor((t - START) / 7200) * 7200
    rate = len(done) / max((max(slot, max((i["done"] for i in done), default=slot)) - START) / 3600, 1e-6)
    items_h = (len(have) - len(done)) / rate if rate > 0 else 0.0

    tail, measured = {}, {}
    for kind in ("rebuild", "lod", "gate", "deploy", "skse", "quest"):
        seq = sequences(jobs, kind, t)
        if kind in MEASURED_ELSEWHERE and (not seq or max(seq) < MEASURED_ELSEWHERE[kind][0] / 4):
            tail[kind], measured[kind] = MEASURED_ELSEWHERE[kind]
        elif seq:
            tail[kind], measured[kind] = max(seq), f"measured: longest of {len(seq)} runs to green, red tries counted"
        else:
            tail[kind], measured[kind] = None, "not measured"
    known = [v for v in tail.values() if v]
    stand_in = max(known) if known else 3600.0
    for k in tail:
        if tail[k] is None:
            tail[k] = stand_in
            measured[k] = "not measured: counted as the longest measured tail step"
    tail["walk"] = walk_n * per_still
    measured["walk"] = "measured"
    tail_h = (tail["rebuild"] + max(tail["lod"] + tail["skse"], tail["gate"] + tail["quest"]) + tail["deploy"]
              + tail["walk"]) / 3600
    c = max(loop_c, items_h) + tail_h
    lo = max(loop_lo, items_h * 0.8) + tail_h
    hi = max(loop_hi, items_h * 1.25) + tail_h
    dominant = sorted(chain_c.items(), key=lambda kv: -kv[1])
    return {
        "at": t, "central": round(c, 2), "low": round(lo, 2), "high": round(hi, 2),
        "inputs": {"reopen_share": [round(r_lo, 3), round(r_c, 3), round(r_hi, 3)], "reopened": reopen,
                   "seen_cured": seen, "hours_per_fault": [round(m_lo, 3), round(m_c, 3), round(m_hi, 3)],
                   "landing_s": round(land), "bench_s": round(bench), "per_still_s": round(per_still, 1),
                   "walk_stills": walk_n, "items_per_hour": round(rate, 3),
                   "tail_s": {k: round(v) for k, v in tail.items()}, "tail_measured": measured},
        "parts": {"place loop": round(loop_c, 2), "items": round(items_h, 2), "tail": round(tail_h, 2),
                  "chains": dict(dominant)},
    }


# ---- (a) scope and done over time --------------------------------------------------------------------------------

def curve(t0: float, t1: float, faults, items, step: float = 1800) -> list[dict]:
    out, t = [], t0
    while True:
        # work known never falls: a row once known stays known; ruled not a fault, or its walk voided, it is closed
        # (counted done) from then on
        rows = [s for s in (state_at(r["events"], t) for r in faults) if s]
        it = [i for i in items if i["added"] <= t]
        out.append({"t": t, "scope": len(it) + len(rows) + len(TAIL_STEPS),
                    "done": sum(1 for i in it if i["done"] and i["done"] <= t)
                            + sum(1 for s in rows if s in ("seen", "not-a-fault", "void")),
                    "fixed": sum(1 for s in rows if s == "cured")})
        if t >= t1:
            return out
        t = min(t + step, t1)


# ---- (c) calibration ---------------------------------------------------------------------------------------------

def calibrate(points: list[dict], now: float, current: dict, seed: int = 11) -> dict:
    """Fit the drift of projected finish times: F = a + k (t - now). Bayesian, normal prior on k (reference class),
    flat prior on a, noise sigma from the residuals. Honest estimator k = 0; stuck k = 1; slipping k > 1.
    True remaining = E / (1 - k), so the burn ratio (estimate hours lost per hour that passes) is b = 1 - k."""
    pts = [(p["at"], p["at"] + p["central"] * 3600, p.get("weight", 1.0)) for p in points]
    x = [(t - now) / 3600 for t, _, _ in pts]
    y = [f / 3600 for _, f, _ in pts]
    w = [wt for _, _, wt in pts]
    sigma = 2.0
    for _ in range(3):                                  # sigma and k from each other, a few passes
        sw = sum(w) + 1e-9
        xb = sum(wi * xi for wi, xi in zip(w, x)) / sw
        yb = sum(wi * yi for wi, yi in zip(w, y)) / sw
        sxx = sum(wi * (xi - xb) ** 2 for wi, xi in zip(w, x))
        sxy = sum(wi * (xi - xb) * (yi - yb) for wi, xi, yi in zip(w, x, y))
        prec = sxx / sigma ** 2 + 1 / PRIOR_K_SD ** 2
        k = (sxy / sigma ** 2 + PRIOR_K / PRIOR_K_SD ** 2) / prec
        a = yb - k * xb
        res = [yi - (a + k * xi) for xi, yi in zip(x, y)]
        n = len(res)
        sigma = max(1.0, math.sqrt(sum(wi * r * r for wi, r in zip(w, res)) / max(sum(w) - 2, 1))) if n > 2 else 4.0
    k_sd = math.sqrt(1 / prec)
    rnd = random.Random(seed)
    lo, hi = max(current["low"], 0.1), max(current["high"], current["central"] + 0.1)
    mu, s_e = math.log(max(current["central"], 0.1)), (math.log(hi) - math.log(lo)) / (2 * 1.645)
    draws, endless = [], 0
    for _ in range(20000):
        kk = rnd.gauss(k, k_sd)
        e = math.exp(rnd.gauss(mu, s_e))
        if kk >= 0.95:
            endless += 1
            draws.append(math.inf)
        else:
            draws.append(e / (1 - kk))
    draws.sort()

    def q(p):
        v = draws[min(int(p * len(draws)), len(draws) - 1)]
        return None if math.isinf(v) else round(v, 1)

    pairs = []
    for (t1, f1, _), (t2, f2, _) in zip(pts, pts[1:]):
        if t2 - t1 > 600:
            e1, e2 = (f1 - t1) / 3600, (f2 - t2) / 3600
            pairs.append({"from": t1, "to": t2, "burn": round((e1 - e2) / ((t2 - t1) / 3600), 2)})
    b = 1 - k
    words = "high" if b >= 0.75 else "medium" if b >= 0.4 else "low"
    return {"k": round(k, 3), "k_sd": round(k_sd, 3), "burn": round(b, 2), "sigma_h": round(sigma, 1),
            "p5": q(0.05), "p25": q(0.25), "p50": q(0.5), "p75": q(0.75), "p95": q(0.95),
            "p_endless": round(endless / len(draws), 3), "confidence": words, "pairs": pairs, "n": len(pts)}


def observed(estimates: list[dict]) -> dict | None:
    """What the plotted dots themselves did, first to last (the partly guessed first estimate left out): the change
    of the estimate, the hours that passed, and the change an honest estimate would have made (one hour down for each
    hour passed)."""
    ok = [e for e in estimates if e.get("kind") != "guess"]
    if len(ok) < 2:
        return None
    a, b = ok[0], ok[-1]
    hours = (ts(b["at"]) - ts(a["at"])) / 3600
    return {"from": a["at"], "to": b["at"], "first": a["central"], "last": b["central"],
            "change_h": round(b["central"] - a["central"], 1), "hours": round(hours, 1), "on_track_h": round(-hours, 1)}


def observed_line(o: dict) -> str:
    """The label of the estimates chart, in words, from the dots alone."""
    d, h = o["change_h"], o["hours"]
    moved = f"has risen {abs(d):.0f} h" if d > 0.5 else f"has fallen {abs(d):.0f} h" if d < -0.5 else "has not moved"
    return f"The estimate {moved} in {h:.1f} h; on track it would have fallen {h:.1f} h."


def units_at(t: float, faults, items) -> dict:
    """The work known at t, counted: owner items, fault rows by how they arose, the final steps; and how many are done."""
    it = [i for i in items if i["added"] <= t]
    rows = {}
    done = sum(1 for i in it if i["done"] and i["done"] <= t)
    for r in faults:
        st = state_at(r["events"], t)
        if not st or st == "not-a-fault":
            continue
        k = (r.get("origin") or {}).get("kind") or "not recorded"
        rows[k] = rows.get(k, 0) + 1
        done += st == "seen"
    return {"items": len(it), "rows": rows, "tail": len(TAIL_STEPS),
            "scope": len(it) + sum(rows.values()) + len(TAIL_STEPS), "done": done}


def split(estimates: list[dict], faults, items) -> dict:
    """Each estimate's change from the one before, split: hours passed (an honest estimate falls by them), new work
    found (the work units added since, each costed at the earlier estimate's hours per unit left) and slip (the rest:
    the same work costing more than it was estimated to)."""
    ok = sorted((e for e in estimates if e.get("kind") != "guess"), key=lambda e: ts(e["at"]))
    steps, tot = [], {"passed_h": 0.0, "scope_h": 0.0, "slip_h": 0.0, "items": 0, "rows": {}}
    for a, b in zip(ok, ok[1:]):
        ta, tb = ts(a["at"]), ts(b["at"])
        ua, ub = units_at(ta, faults, items), units_at(tb, faults, items)
        per = a["central"] / max(1, ua["scope"] - ua["done"])
        new = ub["scope"] - ua["scope"]
        passed = (tb - ta) / 3600
        scope_h = new * per
        slip_h = (b["central"] - a["central"]) + passed - scope_h
        steps.append({"at": b["at"], "passed_h": round(passed, 2), "new_units": new, "scope_h": round(scope_h, 2),
                      "slip_h": round(slip_h, 2)})
        tot["passed_h"] += passed
        tot["scope_h"] += scope_h
        tot["slip_h"] += slip_h
        tot["items"] += ub["items"] - ua["items"]
        for k in set(ua["rows"]) | set(ub["rows"]):
            tot["rows"][k] = tot["rows"].get(k, 0) + ub["rows"].get(k, 0) - ua["rows"].get(k, 0)
    tot = {k: (round(v, 1) if isinstance(v, float) else v) for k, v in tot.items()}
    return {"steps": steps, "total": tot}


def confidence_line(cal: dict) -> str:
    if cal["k"] >= 1:
        return ("At the rate so far there is no finish: work is being found faster than it is done. "
                f"On this record there is a {round(cal['p_endless'] * 100)}% chance the work does not converge.")
    b = cal["burn"]
    if b > 0:
        s = (f"Each hour that passes, the estimate of time left has come down by {b:.2f} hours, where an honest "
             f"estimate would come down by 1, so confidence is {cal['confidence']}.")
    else:
        s = ("The estimate of time left has not been coming down as hours pass, so confidence is low and the range "
             "is wide.")
    if cal["p_endless"] >= 0.05:
        s += f" There is a {round(cal['p_endless'] * 100)}% chance, on this record, that the work does not converge."
    return s


# ---- the run -----------------------------------------------------------------------------------------------------

def read_history(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def compute(now: float, repo: Path = ROOT, jobs_dir: Path = JOBS, stills_dir: Path = STILLS) -> dict:
    places = repo / "newworld" / "places"
    faults, worklog = (churn_faults(repo) or load_faults(places)), load_worklog(places)
    items, jobs, stills = load_items(repo), load_jobs(jobs_dir), load_stills(stills_dir)
    cur = bottom_up(now, faults, worklog, items, jobs, stills)
    if cur is None:
        raise SystemExit("projection: no fault has been cured yet, so no cost per fault is measured")
    hist = [h for h in read_history(repo / "docs" / "projection-history.jsonl") if ts(h["at"]) < now - 60]
    made = [{"at": ts(h["at"]), "central": h["central"], "low": h["low"],
             "high": h["high"], "kind": h.get("kind", "made"), "weight": 0.5 if h.get("kind") == "guess" else 1.0}
            for h in hist]
    # The fit sees one point per two-hour slot of a grid anchored at the start (never at now): the estimate really
    # made in that slot if there is one (made before guessed), else a backcast at the slot's grid time. A run between
    # grid points therefore reuses the same fitted drift and moves only by the bottom-up sum.
    rank = {"made": 0, "guess": 1}
    fit, back = [], []
    t = START + 2 * 3600
    while t <= now:
        inslot = [m for m in made if t - 3600 <= m["at"] < t + 3600]
        if inslot:
            fit.append(min(inslot, key=lambda m: (rank.get(m["kind"], 2), abs(m["at"] - t))))
        else:
            b = bottom_up(t, faults, worklog, items, jobs, stills)
            if b:
                p = {"at": t, "central": b["central"], "low": b["low"], "high": b["high"], "kind": "backcast",
                     "weight": 0.5}
                fit.append(p)
                back.append(p)
        t += 2 * 3600
    cal = calibrate(sorted(fit, key=lambda p: p["at"]), now, cur)
    seq = sorted(made + back, key=lambda p: p["at"]) + [{**cur, "kind": "made", "weight": 1.0}]
    events = [json.loads(l) for l in EVENTS.read_text().splitlines() if l.strip()] if EVENTS.exists() else []
    events = [e for e in events if e.get("kind") != "void" or ts(e["at"]) <= now]
    opened = [r["events"][0][0] for r in load_faults(places, void=[]) if r["events"]]
    voids = [ts(e["at"]) for e in events if e.get("kind") == "void"]
    for s in walks(stills):
        # a walk is a run of stills after which fault rows were opened; a void walk is named by its void row
        if any(s["start"] <= o <= s["end"] + 3 * 3600 for o in opened) and \
                not any(abs(v - s["start"]) < 3 * 3600 for v in voids):
            events.append({"at": iso(s["start"]), "what": f"Agent walk: {s['n']} stills", "kind": "walk"})
    fin = lambda h: None if h is None else iso(now + h * 3600)
    return {
        "now": iso(now), "start": iso(START), "spent_h": round((now - START) / 3600, 2),
        "bottom_up": cur, "calibrated": cal, "confidence": confidence_line(cal),
        "finish": {k: fin(cal[k]) for k in ("p5", "p25", "p50", "p75", "p95")},
        "estimates": [{"at": iso(p["at"]), "central": p["central"], "low": p["low"], "high": p["high"],
                       "kind": p["kind"]} for p in seq],
        "curve": [{**c, "t": iso(c["t"])} for c in curve(START, now, faults + closed_rows(repo), items)],
        "events": sorted(events, key=lambda e: e["at"]),
        "tail_steps": list(TAIL_STEPS),
        "churn": churn_summary(repo),
        "observed": observed(est := [{"at": iso(p["at"]), "central": p["central"], "kind": p["kind"]} for p in seq]),
        "split": split(est, faults, items),
        "units": units_at(now, faults, items),
    }


def history_row(d: dict) -> dict:
    c, b = d["calibrated"], d["bottom_up"]
    last = d["curve"][-1]
    return {"at": d["now"], "kind": "made", "central": b["central"], "low": b["low"], "high": b["high"],
            "calibrated": {k: c[k] for k in ("p5", "p25", "p50", "p75", "p95", "burn", "p_endless")},
            "inputs": b["inputs"], "scope": last["scope"], "done": last["done"], "fixed": last["fixed"],
            "spent_h": d["spent_h"], "units": d.get("units")}


def render(d: dict) -> str:
    page = PAGE.read_text()
    data = json.dumps(d, separators=(",", ":")).replace("</", "<\\/")
    return page.replace("/*DATA*/null", data)


def place_stills(out: Path) -> dict | None:
    """Each place's recent stills and view from the air (tools/newworld/stills.py) written under out, their paths made
    relative to the page; None when they cannot be made (the page then leaves the section out)."""
    import shutil
    shutil.rmtree(out, ignore_errors=True)
    py = Path.home() / ".argonia" / "venv" / "bin" / "python"
    r = subprocess.run([str(py) if py.exists() else sys.executable, "-m", "tools.newworld.stills", "build", "--out", str(out)],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode or not (out / "manifest.json").exists():
        print(f"projection: no stills section ({(r.stderr or r.stdout).strip()[-300:]})")
        return None
    man = json.loads((out / "manifest.json").read_text())
    for e in man["places"]:
        for x in [e["aerial"], *e["good"], *e["bad"]]:
            if x:
                x["file"] = f"stills/{x['file']}"
    return man


def walk_films(out: Path, stills: Path = STILLS) -> list[dict]:
    """Each place's latest walk film (tools/ingame/walkfilm.py's index), copied under out once it reads whole, with its
    place's name; [] when there is none."""
    sys.path.insert(0, str(ROOT))
    from tools.ingame import walkfilm
    from tools.newworld import stills as st
    names = st.names(ROOT)
    got = walkfilm.copy_latest(out, stills / "walkfilm")
    return [{"place": p, "name": names.get(p, p), **e, "file": f"film/{e['file']}"} for p, e in got.items()]


BATCH_MIB = 60   # a publish call carries at most 64 MiB


def batches(out: Path, limit: float = BATCH_MIB) -> list[list[dict]]:
    """The page's files split into publish calls under the size limit: index.html first, then films, then stills."""
    files = sorted((p for p in out.rglob("*") if p.is_file() and not p.name.startswith("pp-files-")),
                   key=lambda p: (p.name != "index.html", p.suffix != ".mp4", p.as_posix()))
    out_b, cur, size = [], [], 0.0
    for p in files:
        mib = p.stat().st_size / 2 ** 20
        if cur and size + mib > limit:
            out_b.append(cur)
            cur, size = [], 0.0
        cur.append({"as": p.relative_to(out).as_posix(), "path": str(p.resolve())})
        size += mib
    return out_b + ([cur] if cur else [])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="folder for index.html")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--now", help="ISO time to compute at (tests)")
    a = ap.parse_args(argv)
    now = ts(a.now) if a.now else dt.datetime.now(dt.timezone.utc).timestamp()
    d = compute(now)
    c = d["calibrated"]
    print(f"spent {d['spent_h']:.1f} h; left (calibrated) {c['p50']} h, 50% {c['p25']}-{c['p75']}, "
          f"90% {c['p5']}-{c['p95']}; bottom-up {d['bottom_up']['central']} h; burn {c['burn']}")
    if a.dry_run:
        return 0
    with HISTORY.open("a") as f:
        f.write(json.dumps(history_row(d)) + "\n")
    if a.out:
        out = Path(a.out).expanduser()
        out.mkdir(parents=True, exist_ok=True)
        d["stills"] = place_stills(out / "stills")
        d["films"] = walk_films(out / "film")
        (out / "index.html").write_text(render(d))
        for old in out.glob("pp-files-*.json"):
            old.unlink()
        bs = batches(out)
        for i, b in enumerate(bs, 1):
            (out / f"pp-files-{i}.json").write_text(json.dumps(b, indent=1))
        print("declare capabilities {downloads: true} before publishing")
        print(f"wrote {out / 'index.html'}, {len(d['films'])} walk films and the stills; publish them in "
              f"{len(bs)} call(s) of mcp__claude-artifacts__publish_files slug={SLUG} (base_version from get_artifact): "
              f"pp-files-1.json with mode=replace" + (", then " + ", ".join(f"pp-files-{i}.json" for i in
                                                                          range(2, len(bs) + 1)) + " with mode=patch"
                                                     if len(bs) > 1 else "") + f", each its files list, from {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
