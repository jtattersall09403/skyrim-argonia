#!/usr/bin/env python3
"""How long the #118 delivery has taken and how long it has left, measured from the logs, with a calibrated range.

    python3 tooling/projection.py --out DIR          recompute, append one row to docs/projection-history.jsonl,
                                                    write DIR/index.html (the dashboard, data inline) and print the
                                                    publish call
    python3 tooling/projection.py --dry-run          recompute and print the estimate; write nothing
    python3 tooling/projection.py --gap              the board's cards nobody has started (reopened first), then those
                                                    being worked on with who has them; write nothing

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
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "docs" / "projection-history.jsonl"
EVENTS = ROOT / "docs" / "projection-events.jsonl"
PAGE = ROOT / "tooling" / "projection_page.html"
JOBS = Path(os.environ.get("ARGONIA_JOBS", Path.home() / ".argonia" / "jobs"))
STILLS = Path(os.environ.get("ARGONIA_STILLS", Path.home() / ".argonia" / "state" / "ingame-check"))
ISSUE = 118
START = dt.datetime(2026, 12, 2, 19, 49, tzinfo=dt.timezone.utc).timestamp()   # the owner's #118 walk ended
SLUG = "6e2b67f7-82be-4394-b96e-06113fae2e48"   # the dashboard artifact: claude.ai/artifact/Ec3YujQ2pMJWzx9W79mAf9
# the closing steps (CLAUDE.md, the loop): each truly once, after every card is seen right in the game. The SKSE
# plugins and the quests' game files are no step of their own: every update of the play machine makes and copies them
TAIL_STEPS = ("making the far landscape", "the full test of the game files", "the last update of the play machine",
              "telling you on each issue what was done", "the Atlas and story explorer pages")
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
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from tools.places import variant   # the one lister of the place folders
    for f in [d / "walk-faults.jsonl" for d in variant.place_folders(repo / "newworld" / "places")
              if (d / "walk-faults.jsonl").exists()]:
        for line in f.read_text().splitlines():
            r = json.loads(line) if line.strip() else None
            log = (r or {}).get("log", [])
            if log and all(e.get("void") for e in log):
                rows.append({"place": f.parent.name, "id": r.get("id"), "what": r.get("what", ""),
                             "events": [(ts(log[0]["at"]), "void")]})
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
        # a log entry that is only a note (no time, no state) is no event
        live = [e for e in r.get("log", []) if not e.get("void") and "at" in e and "state" in e]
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
            it["state"], it["commit"] = r.get("state"), r.get("commit") or ""
            if r.get("confirmed_at"):
                c = ts(r["confirmed_at"])
                it["done"] = c if it["done"] is None else min(c, it["done"])
            if r.get("state") != "done":
                it["done"] = None
            if r.get("state") in ("merged", "dropped"):   # counted as the item it joined, or no longer work
                items.pop(r["k"], None)
    for k, got in walk_verdicts().items():   # the walk's verdicts on each item (walklist seen|reopen)
        if k in items:
            items[k]["verdicts"] = got
    return sorted(items.values(), key=lambda i: i["k"])


JUDGED = Path(os.environ.get("WALK_JUDGED", Path.home() / ".argonia" / "state" / "walklist-judged.jsonl"))


def walk_verdicts(path: Path | None = None) -> dict[int, list[tuple[float, str, str]]]:
    """{item k: [(time, seen|reopen, what)]} of #ISSUE's items as the walk judged them (tools/ingame/walklist.py)."""
    f = path or JUDGED
    out: dict[int, list] = {}
    for raw in f.read_text().splitlines() if f.exists() else []:
        try:
            r = json.loads(raw)
        except ValueError:
            continue
        m = re.fullmatch(rf"item:{ISSUE}\.(\d+)", r.get("card", ""))
        if m and r.get("verdict") in ("seen", "reopen") and r.get("at"):
            out.setdefault(int(m.group(1)), []).append((ts(r["at"]), r["verdict"], r.get("what") or ""))
    return out


def walk_reopened(i: dict, t: float) -> tuple[float, str]:
    """(time, what) of the walk's last verdict on the item at t when it was a reopening, else (0, "")."""
    v = [x for x in i.get("verdicts", []) if x[0] <= t]
    last = max(v, default=None)
    return (last[0], last[2]) if last and last[1] == "reopen" else (0.0, "")


def walk_seen(i: dict, t: float) -> float:
    """The time of the walk's last verdict on the item at t when it was `seen`, else 0."""
    v = [x for x in i.get("verdicts", []) if x[0] <= t]
    last = max(v, default=None)
    return last[0] if last and last[1] == "seen" else 0.0


JOB_KINDS = [
    ("landing", r"tooling/land\.sh"), ("bench", r"bench_deploy\.sh"), ("rebuild", r"tools/newworld/rebuild\.sh"),
    ("lod", r"gpu-box/lod\.sh"), ("skse", r"skse_build"), ("quest", r"quest_build|tools\.questbuild|questform build|plugin\.sh (quests|pg-test)"), ("scenes", r"plugin\.sh scenes"),
    ("deploy", r"update_play_machine\.sh|places_deploy\.sh|gpu-box/deploy\.sh|tooling/deploy\.sh"), ("gate", r"make (-C \S+ )?check"),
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


# ---- the work pile: categories and the items the ledgers do not list ----------------------------------------------

PILE = ROOT / "tooling" / "work_pile.json"
STATUS = ROOT / "docs" / "work-status.jsonl"
ALL = "all"


def status_rows(f: Path) -> list[dict]:
    """docs/work-status.jsonl's marks in time order: the file merges by union (.gitattributes), so two lanes' marks
    may land in either order; the reader orders them, never the file."""
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    return sorted(rows, key=lambda r: ts(r["at"]) if r.get("at") else 0.0)


def load_pile(repo: Path = ROOT) -> dict:
    """tooling/work_pile.json with its groups expanded to items: {categories, faults, tail, owner_items, items}."""
    f = repo / "tooling" / "work_pile.json"
    d = json.loads(f.read_text()) if f.exists() else {"categories": [], "groups": []}
    items = []
    for g in d.get("groups", []):
        for x in g["each"]:
            sub = lambda s: s.replace("{x}", x).replace("{label}", g.get("labels", {}).get(x, x))
            fixes = [sub(s["id"]) for s in g["steps"] if not s.get("check") and not s.get("owner")]
            steps = [s for s in g["steps"] if not s.get("owner")]
            card = sub(steps[0]["id"]).rsplit(":", 1)[0] if len(steps) > 1 else sub(steps[0]["id"])
            title = sub(g["card"]) if g.get("card") else sub(steps[0]["what"])
            where = sub(g["where"]) if g.get("where") else ""
            for s in g["steps"]:
                if s.get("owner"):
                    continue                  # the owner's own act: never an item of the pile
                items.append({"id": sub(s["id"]), "what": sub(s["what"]), "category": s.get("category", g["category"]),
                              "like": s.get("like"), "scale": s.get("scale"),
                              "count": g.get("counts", {}).get(x),
                              "done_by": {k: sub(v) for k, v in (s.get("done") or {}).items()},
                              "check": bool(s.get("check")),
                              "needs": [f for f in fixes if f != sub(s["id"])] if s.get("check") else [],
                              "faults": {k: sub(v) for k, v in (s.get("faults") or {}).items()},
                              "card": card, "title": title, "where": where})
    items += ask_items(repo)
    dropped = dropped_items(repo)
    items = [i for i in items if i["id"] not in dropped]
    d["items"] = items
    return d


WORK_DROPPED = "docs/work-dropped.jsonl"


def dropped_items(repo: Path) -> set[str]:
    """Item ids taken out of the pile for good (tooling/work_status.py drop): counted in no total."""
    f = repo / WORK_DROPPED
    return {json.loads(x)["item"] for x in (f.read_text().splitlines() if f.exists() else []) if x.strip()}


ASKS = "docs/asks.jsonl"
# the steps after `landed` are the look at a fix already made: open, they count as fixed and ready to check
ASK_STEPS = {"landed": ("finished and in the shared copy of the project", None),
             "deployed": ("in the game (the play machine updated)", "with_deploy"),
             "seen": ("seen in the game by an agent walking it by hand", "per_check"),
             # a film the owner orders: shot and cut by an agent, then put on the page for him to download
             "filmed": ("filmed by hand and cut by an agent", None),
             "published": ("on the page for him to download", None)}


ASKS_MERGED = "docs/asks-merged.jsonl"


def asks_merged(repo: Path) -> dict[str, str]:
    """{ask slug: the earlier ask it is the same work as} (tooling/work_status.py merge)."""
    f = repo / ASKS_MERGED
    rows = [json.loads(x) for x in (f.read_text().splitlines() if f.exists() else []) if x.strip()]
    return {r["slug"]: r["into"] for r in rows}


def ask_items(repo: Path) -> list[dict]:
    """The owner's asks (docs/asks.jsonl, one row per ask, added by tooling/work_status.py add) as pile items, one per
    step. One deploy lays every landed ask at once and is already the tail's deploy step, so `deployed` carries no time
    of its own; `seen` is one still-checked cure of a walk, timed by the measured seconds per still (per_check);
    landing has no measured kind and carries no time until one is measured. Each item enters the pile at its ask's
    time."""
    f = repo / ASKS
    out = []
    merged = asks_merged(repo)
    for line in (f.read_text().splitlines() if f.exists() else []):
        if not line.strip():
            continue
        a = json.loads(line)
        if a["slug"] in merged:   # the same work as an earlier ask: counted once, as that ask
            continue
        for st in a["steps"]:
            what, like = ASK_STEPS[st]
            check = st in ("deployed", "seen")
            out.append({"id": f"ask:{a['slug']}:{st}", "what": f"ask: {a['title']} ({what})", "category": "ask",
                        "like": like, "scale": None, "count": None, "done_by": {},
                        "check": check, "needs": [f"ask:{a['slug']}:landed"] if check and "landed" in a["steps"] else [],
                        "faults": {}, "added": ts(a["at"]) if a.get("at") else None,
                        "card": f"ask:{a['slug']}", "title": a["title"], "where": "your ask"})
    return out


def first_commit(repo: Path, rel: str) -> float | None:
    try:
        out = subprocess.run(["git", "-C", str(repo), "log", "--reverse", "--format=%ct", "--", rel],
                             capture_output=True, text=True).stdout.split()
    except FileNotFoundError:
        return None
    return float(out[0]) if out else None


def item_category(pile: dict, k: int) -> str:
    oi = pile.get("owner_items", {})
    if str(k) in oi.get("broken_down", {}):
        return oi["broken_down"][str(k)]
    for cat, ks in oi.items():
        if isinstance(ks, list) and k in ks:
            return cat
    return oi.get("default", "tools")


def pile_done(repo: Path, pile: dict) -> dict[str, float]:
    """Each pile item's done time, from docs/work-status.jsonl (written by tooling/work_status.py as each step
    finishes), from the stations recorded proven in tools/questform/provingground/proven.json, and from the first
    commit of a named path."""
    done: dict[str, float] = {}
    st = repo / "docs" / "work-status.jsonl"
    if st.exists():
        for r in status_rows(st):
            if r.get("state") == "done":
                done[r["item"]] = min(done.get(r["item"], math.inf), ts(r["at"]))
            elif r.get("state") == "open":
                done.pop(r.get("item"), None)
    pv = repo / "tools" / "questform" / "provingground" / "proven.json"
    stations = set()
    if pv.exists():
        stations = {s.get("station") for s in json.loads(pv.read_text()).get("shapes", {}).values()
                    if isinstance(s, dict)}
    pv_t = first_commit(repo, "tools/questform/provingground/proven.json") or START
    for it in pile["items"]:
        if it["id"] in done:
            continue
        by = it["done_by"]
        if "station" in by and by["station"] in stations:
            done[it["id"]] = pv_t
        if "files" in by and (repo / by["files"]).exists():
            t = first_commit(repo, by["files"])
            if t:
                done[it["id"]] = t
    return done


def pile_items(repo: Path, pile: dict, now: float) -> list[dict]:
    """The pile's items with the time they entered the pile (the pile file's first commit) and their done time."""
    added = first_commit(repo, "tooling/work_pile.json") or now
    done = pile_done(repo, pile)
    return [{**it, "added": it.get("added") or added, "done": done.get(it["id"])} for it in pile["items"]]


AGENT_LOGS = Path(os.environ.get("ARGONIA_AGENT_LOGS",
                                  Path.home() / ".claude" / "projects" / "-home-ubuntu-skyrim-argonia"))


def _span(f: Path) -> tuple[float, float] | None:
    """First and last timestamp of an agent's transcript, read from its head and its tail only."""
    def stamp(line):
        try:
            v = json.loads(line).get("timestamp")
        except ValueError:
            return None
        return ts(v) if v else None
    try:
        with f.open("rb") as h:
            first = next((x for x in (stamp(l) for l in h.read(65536).splitlines()) if x), None)
            h.seek(max(0, f.stat().st_size - 262144))
            last = next((x for x in (stamp(l) for l in reversed(h.read().splitlines())) if x), None)
    except OSError:
        return None
    return (first, last) if first and last else None


def load_agents(d: Path = None) -> list[dict]:
    """Each finished agent run of this project: its type, description, start and end (its transcript's first and last
    timestamps). A run whose transcript changed in the last ten minutes may still be running and is left out."""
    d = d or AGENT_LOGS
    out, fresh = [], dt.datetime.now(dt.timezone.utc).timestamp() - 600
    for m in glob.glob(str(d / "*" / "subagents" / "**" / "*.meta.json"), recursive=True):
        j = Path(m[:-len(".meta.json")] + ".jsonl")
        try:
            meta = json.loads(Path(m).read_text())
            if j.stat().st_mtime > fresh:
                continue
        except (OSError, ValueError):
            continue
        sp = _span(j)
        if sp:
            out.append({"type": meta.get("agentType"), "desc": meta.get("description", ""), "start": sp[0],
                        "end": sp[1]})
    return out


def timelog_passes(places: Path) -> list[dict]:
    """Every closed pass of the places' time logs: its words, start and end."""
    out = []
    for f in sorted(places.glob("*/timelog.jsonl")):
        open_ = {}
        for line in f.read_text().splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("t") != "pass":
                continue
            if e.get("edge") == "start":
                open_[e.get("id")] = e
            elif e.get("pass") in open_:
                s0 = open_.pop(e["pass"])
                out.append({"what": s0.get("what", ""), "start": s0["at"], "end": e["at"], "place": f.parent.name})
    return out


def status_durations(repo: Path, pile: dict) -> dict[str, list[float]]:
    """Real durations of finished pile items, from a start row and the done row after it, by the item's like kind."""
    kind = {i["id"]: i["like"] for i in pile["items"]}
    f, started, out = repo / "docs" / "work-status.jsonl", {}, {}
    if f.exists():
        for r in status_rows(f):
            if r.get("state") == "start":
                started[r["item"]] = ts(r["at"])
            elif r.get("state") == "done" and r.get("item") in started and kind.get(r["item"]):
                out.setdefault(kind[r["item"]], []).append(ts(r["at"]) - started.pop(r["item"]))
    return out


def like_samples(pile: dict, t: float, jobs, agents, passes, stills, done_secs) -> dict[str, dict]:
    """Each like kind of tooling/work_pile.json measured from what the logs hold: its samples (seconds), their median
    and where they come from. A kind's finished pile items (work-status start and done) count first."""
    out = {}
    for name, k in pile.get("kinds", {}).items():
        xs, src = list(done_secs.get(name, [])), []
        if xs:
            src.append(f"{len(xs)} finished items of the pile")
        for m in k.get("measure", []):
            got = []
            if "jobs" in m:
                got = sequences(jobs, m["jobs"], t)
            elif "agents" in m:
                rx = re.compile(m.get("desc", ""), re.I)
                got = [a["end"] - a["start"] for a in agents if a["end"] <= t and
                       (not m["agents"] or a["type"] == m["agents"]) and rx.search(a["desc"])]
            elif "timelog" in m:
                rx = re.compile(m["timelog"], re.I)
                got = [p["end"] - p["start"] for p in passes if p["end"] <= t and rx.search(p["what"])]
            elif "walks" in m:
                got = [w["end"] - w["start"] for w in walks([s for s in stills if s <= t])]
            got = [g for g in got if g > 0]
            if got:
                xs += got
                src.append(f"{len(got)} {m.get('says', 'runs')}")
        if xs:
            v = med(xs)
            out[name] = {"n": len(xs), "median_s": round(v), "from": src, "thin": len(xs) < 3,
                         "label": k.get("label", name)}
        else:
            out[name] = {"n": 0, "median_s": None, "from": [], "thin": True, "label": k.get("label", name)}
    return out


def like_hours(samples: dict, item: dict) -> tuple[float | None, str]:
    """Hours of one item: its like kind's median, times its scale (batches of at most 20 writers for a place's
    people)."""
    k = samples.get(item.get("like") or "")
    if not k or k["median_s"] is None:
        return None, "not yet estimated: no like work measured"
    mult = math.ceil(item["count"] / 20) if item.get("scale") == "batches20" and item.get("count") else 1
    h = k["median_s"] / 3600 * mult
    thin = f"thin (n={k['n']}) " if k["thin"] else ""
    return h, (f"{thin}median of {k['n']} measured ({'; '.join(k['from'])}) = {k['median_s']} s"
               + (f" x {mult} batches of writers" if mult > 1 else "") + f" = {h:.2f} h")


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


def place_lanes() -> int:
    """How many places are worked at once: as many as the machine's memory holds side by side, never a fixed count:
    (total memory less the heavy admission's reserve) over the measured peak of a place build (tools/places/heavy_lock
    estimates), at least one. ARGONIA_PLACE_LANES gives the number (tests)."""
    if os.environ.get("ARGONIA_PLACE_LANES"):
        return max(1, int(os.environ["ARGONIA_PLACE_LANES"]))
    try:
        sys.path.insert(0, str(ROOT))
        from tools.places import heavy_lock as hl
        total = next(int(r.split()[1]) * 1024 for r in Path("/proc/meminfo").read_text().splitlines()
                     if r.startswith("MemTotal:"))
        need = hl.estimate(hl.lock_dir(), "place build")   # a measured peak, or none yet: one at a time
        return max(1, int((total - hl.RESERVE) // need)) if need else 1
    except (ImportError, OSError, StopIteration, ValueError):
        return 1


def lanes(chains: list[float], n: int | None = None) -> float:
    """Longest of n parallel lanes when the place chains are dealt longest first (n: place_lanes())."""
    n = n or place_lanes()
    ls = [0.0] * n
    for c in sorted(chains, reverse=True):
        ls[ls.index(min(ls))] += c
    return max(ls)


def tail_hours(tail: dict) -> float:
    """The closing steps' hours: the far landscape and the full test side by side, then the last update (its measured
    time carries the SKSE plugins' build and the quests' game files, which every update makes)."""
    return (max(tail["lod"], tail["gate"]) + tail["deploy"]) / 3600


def bottom_up(t: float, faults, worklog, items, jobs, stills, pile_its=(), roles=None, like=None) -> dict | None:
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
    cats: dict[str, dict] = {}

    def cat(c):
        return cats.setdefault(c, {"hours": 0.0, "open": 0, "unestimated": 0, "how": []})
    for i in have:
        if not (i["done"] is not None and i["done"] <= t):
            c = cat(i.get("category", "tools"))
            c["open"] += 1
            c["hours"] += 1 / rate if rate > 0 else 0.0
    samples = like_samples(like["pile"], t, jobs, like["agents"], like["passes"], stills, like["done"]) \
        if like else {}
    pile_h, unest, item_h = 0.0, [], {}
    for i in pile_its:
        if i["added"] > t or (i["done"] is not None and i["done"] <= t):
            continue
        c = cat(i["category"])
        c["open"] += 1
        if i.get("like") == "with_deploy":     # laid by the one deploy of the tail steps, which is counted there
            item_h[i["id"]] = [0.0, "no time of its own: the one deploy of the final steps lays every landed ask"]
            continue
        if i.get("like") == "per_check":
            h, how = ((per_still / 3600, f"one still-checked cure: median {per_still:.0f} s per still of {len(ses)} "
                       "measured walk sessions") if ses else (None, "not yet estimated: no walk measured"))
        else:
            h, how = like_hours(samples, i)
        if h is None:
            c["unestimated"] += 1
            unest.append(i["id"])
        else:
            c["hours"] += h
            pile_h += h
        item_h[i["id"]] = [round(h, 2) if h is not None else None, how]

    tail, measured = {}, {}
    for kind in ("lod", "gate", "deploy"):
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
    tail_h = tail_hours(tail)
    c = max(loop_c, items_h + pile_h) + tail_h
    lo = max(loop_lo, items_h * 0.8 + pile_h) + tail_h
    hi = max(loop_hi, items_h * 1.25 + pile_h) + tail_h
    fc, tc = cat((roles or {}).get("faults", "place")), cat((roles or {}).get("tail", "chain"))
    fc["hours"] += loop_c
    fc["open"] += sum(p["open"] + p["cured"] for p in places.values())
    tc["hours"] += tail_h
    tc["open"] += len(TAIL_STEPS)
    by_cat = {k: {"hours": round(v["hours"], 2), "open": v["open"], "unestimated": v["unestimated"],
                  "how": v["how"]} for k, v in cats.items()}
    dominant = sorted(chain_c.items(), key=lambda kv: -kv[1])
    return {
        "at": t, "central": round(c, 2), "low": round(lo, 2), "high": round(hi, 2),
        "inputs": {"reopen_share": [round(r_lo, 3), round(r_c, 3), round(r_hi, 3)], "reopened": reopen,
                   "seen_cured": seen, "hours_per_fault": [round(m_lo, 3), round(m_c, 3), round(m_hi, 3)],
                   "landing_s": round(land), "bench_s": round(bench), "per_still_s": round(per_still, 1),
                   "walk_stills": walk_n, "items_per_hour": round(rate, 3),
                   "tail_s": {k: round(v) for k, v in tail.items()}, "tail_measured": measured},
        "by_cat": by_cat, "unestimated": unest, "samples": samples, "item_hours": item_h,
        "parts": {"place loop": round(loop_c, 2), "items": round(items_h, 2), "pile": round(pile_h, 2),
                  "tail": round(tail_h, 2),
                  "chains": dict(dominant), "lanes": place_lanes()},
    }


# ---- fixed and ready to check, or a fix still owed ---------------------------------------------------------------

OWED = ("open", "reopened")      # a fault row in these states still owes its fix


def row_parent(r: dict) -> str | None:
    """The card a walk row checks, or None for a row that is a card of its own (`new`, or an older row naming none):
    its `card`; else the pile card or earlier row its `earlier` names; else its owner item. A row on the later list is
    in no card ("later")."""
    if r.get("later"):
        return "later"
    if r.get("new"):
        return None
    if r.get("card"):
        return str(r["card"])
    e = str(r.get("earlier") or "")
    if re.fullmatch(r"F\d+", e):
        return f"fault:{r.get('place')}:{e}"
    if ":" in e:
        return e
    oi = str(r.get("owner_item") or "")
    if re.fullmatch(r"\d+\.\d+", oi):
        return f"item:{oi}"
    return oi if ":" in oi else None


def link_rows(faults, card_ids: set[str]) -> tuple[list[dict], list[dict]]:
    """(the rows that are cards of their own, every row with `_parent` set where it checks another card). A row whose
    parent is no card on the board stays its own card; a row on the later list is in neither. A child that is only a
    look waiting for its walk (open, `look`) owes no fix: for its parent it reads as fixed and waiting."""
    own, alln = [], []
    up = {f"fault:{r.get('place')}:{r.get('id')}": row_parent(r) for r in faults}

    def resolve(par):   # a row checking an earlier row checks what that row checks, up to the card it belongs to
        seen = set()
        while par and par.startswith("fault:") and up.get(par) and up[par] != "later" and up[par] in card_ids \
                and par not in seen:
            seen.add(par)
            par = up[par]
        return par
    for r in faults:
        par = resolve(row_parent(r))
        if par == "later":
            continue
        if par and par in card_ids:
            ev = [(a, "cured" if (st == "open" and r.get("look")) else st) for a, st in r["events"]]
            r = {**r, "_parent": par, "events": ev}
        else:
            own.append(r)
        alln.append(r)
    return own, alln


def owner_rows(faults) -> dict[str, list[dict]]:
    """The fault rows of each owner item ('118.22'): its rows by their parent (row_parent), or their owner_item."""
    by: dict[str, list[dict]] = {}
    for r in faults:
        par = r.get("_parent") or ""
        if par.startswith("item:"):
            by.setdefault(par[5:], []).append(r)
        elif r.get("owner_item") and not r.get("_parent"):
            by.setdefault(str(r["owner_item"]), []).append(r)
    return by


def pile_fixed(i: dict, t: float, done_at: dict, faults, latest: dict | None = None) -> bool:
    """An open pile item is fixed and ready to check at t when it is the look in the game at work already made (a
    'check' step), every other step for the same thing is done by t, and no fault row it names is open or reopened."""
    if not i.get("check"):
        return False
    if any(n in done_at and not (done_at[n] and done_at[n] <= t) for n in i.get("needs", ())):
        return False
    # a row the walk reopened owes a fix only until the card's own fix is made again after it: the card's newest fix
    # (its needs' done time) after the row's last opening is that fix, waiting for the next update
    fix_t = max((max([done_at.get(n) or 0.0, *[a for a in (latest or {}).get(n, []) if a <= t]])
                 for n in i.get("needs", ()) if done_at.get(n) and done_at[n] <= t), default=None)
    def owes(r):
        if state_at(r["events"], t) not in OWED:
            return False
        opened = max((a for a, st in r["events"] if a <= t and st in OWED), default=0.0)
        return fix_t is None or opened > fix_t
    return not any(owes(r) for r in linked_rows([i], faults))


def linked_rows(steps: list[dict], faults) -> list[dict]:
    """The fault rows a pile card's steps name (a quest's walk faults by its code, in any case: rows say mn05)."""
    norm = lambda v: str(v or "").lower()   # noqa: E731
    card = steps[0].get("card") or steps[0].get("id") if steps else None
    out = [r for r in faults if card and r.get("_parent") == card]
    for i in steps:
        want = i.get("faults") or {}
        if want:
            out += [r for r in faults if all(norm(r.get(k)) == norm(v) for k, v in want.items()) and r not in out]
    return out


def last_verdict(steps: list[dict], marks: list[dict], faults, t: float) -> tuple[float | None, str]:
    """When a pile card was last judged not right in the game, and why: a reopening of one of its check steps (a walk's
    verdict), or a fault row of its walks opened or reopened and still open; (None, "") when it has none."""
    checks = {i["id"] for i in steps if i.get("check") and not i["id"].endswith(":deployed")}
    best, why = None, ""
    for r in marks:
        if (r.get("item") in checks or r.get("item") == (steps[0].get("card") if steps else None)) \
                and r.get("state") == "open" and str(r.get("evidence", "")).startswith("reopened") and ts(r["at"]) <= t:
            if best is None or ts(r["at"]) > best:
                best, why = ts(r["at"]), r["evidence"]
    for r in linked_rows(steps, faults):
        if state_at(r["events"], t) in OWED:
            at = max(e[0] for e in r["events"] if e[0] <= t)
            if best is None or at > best:
                best, why = at, f"its walk found: {r.get('what', '')}"
    return best, why


_CT: dict = {}


def commit_time(sha: str | None) -> float | None:
    """When a commit was made (its committer time), or None when the repository does not hold it."""
    if not sha:
        return None
    if sha not in _CT:
        out = subprocess.run(["git", "-C", str(ROOT), "show", "-s", "--format=%ct", sha], capture_output=True,
                             text=True).stdout.strip()
        _CT[sha] = float(out) if out.isdigit() else None
    return _CT[sha]


def item_fixed(i: dict, t: float, rows: dict) -> bool:
    """An open owner item is fixed and ready to check at t when its fault rows are all cured or seen (none open or
    reopened); one with no fault rows, when a fix of it is recorded (its commit) and it was not withdrawn."""
    rs = rows.get(f"{ISSUE}.{i.get('k')}", [])
    linked = [s for s in (state_at(r["events"], t) for r in rs) if s]
    fixed_at = commit_time(i.get("commit")) if i.get("commit") and i.get("state") == "doing" else None
    ro, _ = walk_reopened(i, t)
    if ro and (fixed_at is None or fixed_at <= ro) and not any(
            e[0] > ro and e[1] == "cured" for r in rs for e in r["events"] if e[0] <= t):
        return False   # the walk reopened it after its last fix (its commit or a row cured since): being fixed again
    if linked and not any(s in OWED for s in linked):
        return any(s in ("cured", "seen") for s in linked)
    if not linked:
        return bool(fixed_at is not None or (i.get("commit") and i.get("state") == "doing"))
    # a fix of the item recorded (its commit, marked when its `Cures:` landed) after its rows were last opened is its fix
    last_open = max((e[0] for r in rs for e in r["events"] if e[0] <= t and e[1] in OWED), default=0.0)
    return fixed_at is not None and last_open <= fixed_at <= t


def place_label(p: str) -> str:
    return p.replace("-", " ").capitalize()


def cards_of(pits) -> dict[str, list[dict]]:
    """The pile's items grouped into cards: one card per thing (an ask, a quest, a place's dialogue, a station), its
    steps the items; an item with no card of its own is its own card."""
    out: dict[str, list[dict]] = {}
    for n, i in enumerate(pits):
        out.setdefault(i.get("card") or i.get("id") or f"#{n}", []).append(i)
    return out


def card_counts(steps: list[dict], t: float, done_at: dict, faults, latest: dict | None = None) -> tuple[bool, bool] | None:
    """(done, fixed and ready to check) of one pile card at t, or None before any of its steps is known: done when
    every step is done; ready when every open step is a look at work already made."""
    have = [i for i in steps if i["added"] <= t]
    if not have:
        return None
    left = [i for i in have if not (i["done"] and i["done"] <= t)]
    return not left, bool(left) and all(pile_fixed(i, t, done_at, faults, latest) for i in left)


def load_marks(repo: Path) -> list[dict]:
    f = repo / STATUS.relative_to(ROOT)
    return status_rows(f) if f.exists() else []


def taken(keys: set[str], marks: list[dict], since: float) -> dict | None:
    """The agent on a card now: its latest `start` mark (tooling/work_status.py start <id> --by <who>) made after the
    card last changed (a fix recorded, a reopening, a cure); None when nobody has it."""
    best = None
    for r in marks:
        if r.get("item") in keys and r.get("state") == "start" and ts(r["at"]) > since:
            best = r
    return best


BOARD = ("not started", "doing", "queued", "checking", "done")
ON_MACHINE = "on the play machine; waits for its walk"
LIVE_S = 1800   # a walk session is live while its stills keep coming: its latest still this recent
PLAY_UPDATING = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state")) / "play-machine-updating"
DEPLOYS = Path(os.environ.get("ARGONIA_PLACES_DEPLOYS", Path.home() / ".argonia" / "state" / "places-deploys.jsonl"))


MACHINE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state")) / "play-machine.json"
SEALS = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state")) / "seals"


def _commit_time(commit: str, repo: Path = ROOT) -> float | None:
    out = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%ct", commit], capture_output=True,
                         text=True).stdout.strip()
    return float(out) if out else None


def stamped_build(stills: Path = STILLS, seals: Path = SEALS, repo: Path = ROOT) -> dict | None:
    """The game files the play machine's game held at its latest still: the still's stamped places plugin, matched to
    the checked game files (seals/*/verdicts.json `game_files`) that hold it. The same game files are checked at many
    commits, so a stamp says only "at least the earliest of them": {commit: that earliest, at: the still's time,
    game_files, builds: every checked build whose game files the stamp matches}."""
    best = None
    for e in os.scandir(stills) if stills.is_dir() else ():
        if e.name.endswith(".json") and e.name[:1].isdigit():
            m = e.stat().st_mtime
            if best is None or m > best[0]:
                best = (m, e.path)
    if not best:
        return None
    try:
        plugin = (json.loads(Path(best[1]).read_text()).get("stamp") or {}).get("plugin") or ""
    except (OSError, ValueError):
        return None
    hits = []
    for v in sorted(seals.glob("*/verdicts.json")) if plugin and seals.is_dir() else ():
        try:
            d = json.loads(v.read_text())
        except (OSError, ValueError):
            continue
        if d.get("game_files") and plugin.startswith(d["game_files"]) and d.get("commit"):
            hits.append((_commit_time(d["commit"], repo) or float("inf"), d["commit"], v.parent.name, d["game_files"]))
    if not hits:
        return None
    first = min(hits)
    return {"commit": first[1], "at": best[0], "game_files": first[3], "builds": sorted({h[2] for h in hits})}


def play_machine(deploys: Path | None = None, record: Path | None = None, stills: Path = STILLS,
                 seals: Path = SEALS) -> dict | None:
    """What the play machine holds, newest evidence first, each written by a tool: the update's own record
    (play-machine.json, written by tooling/update_play_machine.sh once its copy is done), the game files its latest
    still was taken on (that still's stamp matched to the checked game files), else the places copy's record
    (places-deploys.jsonl). {commit, at: the commit's time}; None before any."""
    found = []
    rec = record or MACHINE
    upd = None
    if rec.exists():
        try:
            upd = json.loads(rec.read_text())
            found.append((ts(upd["at"]), upd["commit"]))
        except (OSError, ValueError, KeyError):
            upd = None
    st = stamped_build(stills, seals)
    if st and upd and (upd.get("build") in st["builds"] or not upd.get("game_files")
                       or str(st["game_files"]).startswith(str(upd["game_files"])[:16])
                       or str(upd["game_files"]).startswith(str(st["game_files"])[:16])):
        # a still of the game files the update copied (or an update record from before it named them): the update's
        # own record says which commit; a still's stamp says only "at least", and wins only for other game files
        st = None
    if st:
        found.append((st["at"], st["commit"]))
    f = deploys or DEPLOYS
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
    last = next((r for r in reversed(rows) if r.get("commit")), None)
    if last:
        found.append((ts(last["at"]), last["commit"]))
    if not found:
        return None
    commit = max(found)[1]
    return {"commit": commit, "at": _commit_time(commit) or max(found)[0]}


def machine_holds(machine: dict | None, repo: Path = ROOT):
    """A test of one waiting card against the play machine's game files: True when its fix is in them. A fault row by
    its cure's commit (as landed), an owner item by its fix's commit, a pile card by its `deployed` step (marked by the
    update itself); a fix with no commit by its time, made before the update."""
    if not machine:
        return lambda kind, x, t=None: False
    seen: dict[str, bool] = {}
    latest: dict[str, float] = {}
    st = repo / "docs" / "work-status.jsonl"
    for r in status_rows(st) if st.exists() else []:
        if r.get("item", "").endswith(":deployed"):
            if r.get("state") == "done":
                latest[r["item"]] = ts(r["at"])
            elif r.get("state") == "open":
                latest.pop(r["item"], None)

    def deployed_at(item: str, first: float | None) -> float | None:
        """A deployed step's newest mark: an update after a card's newer fix marks it again (work_status.py)."""
        return max(latest.get(item, first), first) if first else None

    def has(commit: str | None) -> bool | None:
        if not commit:
            return None
        if commit not in seen:
            sys.path.insert(0, str(repo))
            from tools.ingame import faults as F
            seen[commit] = F.holds(machine["commit"], F.landed(commit, repo), repo)
        return seen[commit]

    def test(kind: str, x, t: float | None = None) -> bool:
        if kind == "fault":
            sys.path.insert(0, str(repo))
            from tools.ingame import faults as F
            got = has(F.cure_of(x, repo))
        elif kind == "item":
            got = has(x.get("commit"))
        elif kind == "commit":   # a landing's own commit (a Cures or Open line): in the copied commit or not
            got = has(x)
        elif kind == "time":     # a mark with no commit (a judge mark): by its time against the copied commit's
            got = None
        else:   # a pile card's steps
            dep = [i for i in x if i["id"].endswith(":deployed")]
            if dep:   # marked by an update (the machine holds the latest) made after the newest fix: its latest mark
                return all((d := deployed_at(i["id"], i["done"])) and (t is None or d >= t) for i in dep)
            if x and all(i.get("check") for i in x):   # a check alone (a walk the lead asks for): nothing to update
                return True
            got = None
        return got if got is not None else bool(t and t <= machine["at"])
    return test


COLUMNS = (("not_started", "Not started"), ("fixing", "Being fixed"),
           ("waiting_update", "Fixed, waiting for the next update of the play machine"),
           ("on_machine", "On the play machine, waiting for its check"),
           ("checking", "Being checked in the game now"), ("done", "Done"))
OWNERS = ROOT / "tooling" / "card_owners.json"


def column(c: dict) -> str:
    """A card's one column, from its state and line (board, with_session, with_owners)."""
    if c["state"] == "queued":
        return "on_machine" if str(c.get("line", "")).startswith(ON_MACHINE) else "waiting_update"
    return {"not started": "not_started", "doing": "fixing", "checking": "checking", "done": "done"}[c["state"]]


def owner_of(c: dict, rules: list[dict]) -> str | None:
    """Whose a card is, by the lead's table (tooling/card_owners.json): the first rule whose id pattern (its named
    group `place` filled from the card's id) and category match."""
    for r in rules:
        m = re.search(r.get("id", ""), c["id"])
        if not m or ("category" in r and c.get("category") != r["category"]):
            continue
        place = m.groupdict().get("place")
        return r["owner"].format(place=place_label(place) if place else "")
    return None


def with_owners(cards: list[dict], rules: list[dict] | None = None) -> list[dict]:
    """A card nobody has taken is given to its owner by kind the moment it is reopened or added: shown being fixed
    by them, with nothing to run. A card the table gives no owner stays not started (the lead's tick lists it)."""
    if rules is None:
        rules = json.loads(OWNERS.read_text()) if OWNERS.exists() else []
    out = []
    for c in cards:
        who = owner_of(c, rules) if c["state"] == "not started" and c.get("category") != "chain" else None
        out.append({**c, "state": "doing", "line": f"being fixed by {who}"} if who else c)
    return out


def walk_summary(rec: dict | None, cards: list[dict], updating: Path | None = None) -> dict:
    """The play machine's present turn in one plain sentence, from the walk's own record."""
    updating = updating or PLAY_UPDATING
    if live_record(rec):
        steps = rec["steps"]
        judged = sum(s["state"] in ("seen", "reopened", "not judgeable") for s in steps)
        left = sum(s["state"] in ("todo", "in hand") for s in steps)
        hand = [s for s in steps if s["state"] == "in hand"]   # read from the record itself, as the walker wrote it
        now = (f"now in hand: {hand[0].get('title') or hand[0]['card']}." if hand else "between cards.")
        return {"live": True, "session": rec["session"], "since": rec.get("started"), "judged": judged, "left": left,
                "in_hand": [s["card"] for s in hand],
                "sentence": f"A walk is running: {judged} checked, {left} still to check in this session; {now}"}
    if updating.exists():
        return {"live": False, "sentence": "The play machine is being updated with the newest checked game files."}
    return {"live": False, "sentence": "No walk is running."}


def counts(cards: list[dict]) -> dict:
    """The columns counted, the last steps apart; total is their sum."""
    work = [c for c in cards if c.get("category") != "chain"]
    n = {k: sum(column(c) == k for c in work) for k, _ in COLUMNS}
    return {**n, "total": len(work)}


def headline(n: dict, walk: dict) -> str:
    return (f"{n['done']} done, {n['checking']} being checked now, {n['on_machine']} on the play machine waiting for "
            f"their check, {n['waiting_update']} fixed and waiting for the next update, {n['fixing']} being fixed, "
            f"{n['not_started']} not started; {n['total']} in all. {walk['sentence']}")


def state(now: float, repo: Path = ROOT, stills_dir: Path = STILLS, rec: dict | None = None, rules=None) -> dict:
    """The page's one state, made by this one function from the ledgers and the live walk record at one moment:
    every number, the headline, the cards, the last steps and the chart's newest point are drawn from it."""
    places = repo / "newworld" / "places"
    faults = churn_faults(repo) or load_faults(places)
    pile = load_pile(repo)
    broken = set(pile.get("owner_items", {}).get("broken_down", {}))
    items = [{**i, "category": item_category(pile, i["k"])} for i in load_items(repo) if str(i["k"]) not in broken]
    pits = pile_items(repo, pile, now)
    rec = walk_record() if rec is None else rec
    held = machine_holds(play_machine(), repo)
    cards = board(now, faults + closed_rows(repo), items, pits, load_marks(repo),
                  machine=held,
                  recording=session_live(stills_dir, now) and not live_record(rec))
    made = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short", "HEAD"], capture_output=True,
                          text=True).stdout.strip()
    on_board = {c["id"] for c in cards}
    _, linked = link_rows(faults, on_board | {f"fault:{r['place']}:{r.get('id')}" for r in faults})
    alias = {f"fault:{r['place']}:{r.get('id')}": r["_parent"] for r in linked
             if r.get("_parent") in on_board}
    cards = unproven(now, cards, load_marks(repo), faults, alias, landings(repo), held)
    return assemble(now, cards, rec, rules, made, alias)


TRAILER = re.compile(r"^(Cures|Open):\s*(.+)$", re.M)
CARD_ID = re.compile(r"(?:fault:[a-z0-9-]+:F\d+|ask:[a-z0-9-]+|item:\d+\.\d+|quest:[A-Za-z0-9-]+|station:[a-z0-9-]+|talk:[a-z0-9-]+)")


def landings(repo: Path, days: int = 30) -> dict[str, list[tuple]]:
    """Each card a change on main named in a `Cures:` or `Open:` line: (when it reached main, the kind, its words)."""
    out = subprocess.run(["git", "-C", str(repo), "log", f"--since={days}.days", "--format=%H%x00%ct%x00%B%x01", "HEAD"],
                         capture_output=True, text=True).stdout
    got: dict[str, list[tuple[float, str, str]]] = {}
    for chunk in out.split("\x01"):
        if chunk.count("\x00") < 2:
            continue
        sha, ct, body = chunk.strip().split("\x00", 2)
        for kind, rest in TRAILER.findall(body):
            words = rest.split(" - ", 1)[1].strip() if " - " in rest else ""
            for c in CARD_ID.findall(rest.split(" - ", 1)[0]):
                got.setdefault(c, []).append((float(ct), kind, words or sha[:9], sha))
    return got


def unproven(now: float, cards: list[dict], marks: list[dict], faults, alias: dict[str, str],
             lands: dict[str, list[tuple]], machine=None) -> list[dict]:
    """A card being fixed or not started whose newest change on main (a `Cures:` or `Open:` landing naming it or one of
    its rows) came after its newest reopening, or whose owner marked it to be judged at the next walk with the reason
    (`work_status.py judge <card> --why`), with no lane taking it up since, is fixed and waits for the update: shown
    "unproven", since only the walk can say it holds. A card can be cured only by what the game shows: its last change
    is in and the walk judges it."""
    machine = machine or (lambda kind, x, t=None: False)
    by_card: dict[str, list[tuple[float, str, str | None]]] = {}
    for k, ev in lands.items():
        for t, kind, words, *sha in ev:
            by_card.setdefault(alias.get(k, k), []).append((t, words, sha[0] if sha else None, kind))
    for m in marks:
        if m.get("state") == "judge" and m.get("item"):
            by_card.setdefault(m["item"], []).append((ts(m["at"]), m.get("evidence", ""), None, "judge"))
    rows: dict[str, list[float]] = {}   # each card's reopenings: its rows' and its own marks'
    open_now: set[str] = set()          # cards with a walk row still open or reopened now: being fixed, whatever landed
    for r in faults:
        rid = f"fault:{r['place']}:{r.get('id')}"
        oi = str(r.get("owner_item") or "")
        cid = alias.get(rid) or (f"item:{oi if '.' in oi else f'{ISSUE}.{oi}'}" if oi and not r.get("_parent")
                                 else r.get("_parent") or rid)
        for a, st in r.get("events", []):
            if st in ("reopened", "open"):
                rows.setdefault(cid, []).append(a)
                rows.setdefault(rid, []).append(a)
        if state_at(r.get("events", []), now) in ("reopened", "open"):
            open_now.update({cid, rid})
    starts: dict[str, list[float]] = {}
    for m in marks:
        item = str(m.get("item") or "")
        cid = item if CARD_ID.fullmatch(item) else item.rsplit(":", 1)[0]   # a step's card: ask:x:seen -> ask:x
        if m.get("state") == "open":
            rows.setdefault(cid, []).append(ts(m["at"]))
            rows.setdefault(item, []).append(ts(m["at"]))
        if m.get("state") == "start" and not str(m.get("evidence", "")).startswith("named in a commit"):
            starts.setdefault(cid, []).append(ts(m["at"]))
    out = []
    for c in cards:
        ev = [e for e in by_card.get(c["id"], []) if e[0] <= now]
        if c["state"] not in ("doing", "not started") or c.get("category") == "chain" or not ev:
            out.append(c)
            continue
        t, why, sha, kind = max(ev, key=lambda e: e[0])
        # an `Open` landing or a judge mark fixes nothing of a walk row still open: only a `Cures` landing cures it
        if t < max(rows.get(c["id"], []), default=0.0) or any(s > t + 60 for s in starts.get(c["id"], [])) \
                or (c["id"] in open_now and kind != "Cures"):
            out.append(c)
            continue
        # on the machine when the change it waits on is in the copy: a landing by its commit, a judge mark by its time
        on = machine("commit", sha) if sha else machine("time", None, t)
        head = ON_MACHINE if on else "fixed; waits for the play machine's next update"
        out.append({**c, "state": "queued", "unproven": True,
                    "line": f"{head}; unproven, the walk judges it ({why})"[:200]})
    return out


LATER = ROOT / "docs" / "later.jsonl"
LATER_URL = "https://github.com/jtattersall09403/skyrim-argonia/blob/main/docs/later.jsonl"


def later_list(path: Path | None = None) -> dict:
    """The later list: things a walk saw that are new but neither stop a player nor look very broken (faults add
    --later), kept outside the work and its lines; the page shows their number and a link."""
    p = path or LATER
    n = sum(1 for ln in p.read_text().splitlines() if ln.strip()) if p.exists() else 0
    return {"n": n, "url": LATER_URL}


def assemble(now: float, cards: list[dict], rec: dict | None, rules=None, made: str = "",
             alias: dict[str, str] | None = None) -> dict:
    """The one state from the ledgers' cards and the walk record: the session's verdicts and the owners applied,
    each card given its one column, and everything on the page counted from those columns."""
    cards = with_owners(with_session(cards, rec, alias), rules)
    cards = [{**c, "column": column(c)} for c in cards]
    n = counts(cards)
    walk = walk_summary(rec, cards)
    return {"as_of": iso(now), "made_from": made, "columns": [{"key": k, "label": lab, "n": n[k]} for k, lab in COLUMNS],
            "counts": n, "headline": headline(n, walk), "walk": walk,
            "cards": [c for c in cards if c.get("category") != "chain"],
            "later": later_list(),
            "last_steps": [c for c in cards if c.get("category") == "chain"],
            "point": {"t": iso(now), "scope": n["total"], "done": n["done"],
                      "fixed": n["waiting_update"] + n["on_machine"] + n["checking"]}}


def short(text: str, n: int = 110) -> str:
    """A card's title: the first sentence, without its still references, cut at a word near n characters."""
    t = re.split(r"(?<=[.;!?])\s", (text or "").strip(), maxsplit=1)[0].rstrip(".;")
    t = re.sub(r"^\d+ r\dc\d(, \d+ r\dc\d)*: ", "", t)
    t = re.sub(r"\s*\((inspector|owner|lead)[^)]*\)$", "", t)
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "\u2026"


def seen_line(evidence: str) -> str:
    """Where a done card was seen, from its evidence: the stills' numbers, else the walk's film, else done."""
    st = re.findall(r"\bstills? (\d{3,5}(?:\s*(?:-|to|\u2013)\s*\d{3,5})?)", evidence or "")
    if st:
        return f"seen right in the game, still{'s' if len(st) > 1 or '-' in st[0] else ''} {', '.join(dict.fromkeys(st))}"
    film = re.search(r"\bfilm ([\w-]+)", evidence or "")
    return f"seen right in the game, film {film.group(1)}" if film else "done"


def board(t: float, faults, items, pits, marks: list[dict], checking=(), upcoming=(), machine=None,
          recording: bool = False) -> list[dict]:
    """Every piece of work as one card on the board, in one of five columns: done (seen right in the game, or done
    where there is nothing to see), checking (its fix is in the game files the play machine holds: being looked at in
    the game now, only while a walk session is live and its stills keep coming), queued (fix made, waiting for its walk:
    on the play machine already, said on the card, or waiting for the play
    machine's next update), doing (an agent has it now, by its start mark) and not started. `machine(kind, x, t)`
    says whether a fix is on the play machine (machine_holds); `checking` and `upcoming` name cards outright. Counted
    as the chart counts them."""
    machine = machine or (lambda kind, x, t=None: False)
    done_at = {i["id"]: i["done"] for i in pits if "id" in i}
    # a walk row is a check of the card whose work it checks, never a card of its own unless it is new by the owner's
    # bar (faults add --new); its parent card reads it: reopened while it owes a fix, fixed and waiting once cured
    ids = set(cards_of(pits)) | {f"item:{ISSUE}.{i['k']}" for i in items} | \
        {f"fault:{r['place']}:{r.get('id')}" for r in faults}
    # a row of the later list an agent has started (work_status start) is work under way: its own card until it is
    # cured, so "a full update is ready" never fires while it is being changed
    started = {str(m.get("item")) for m in marks if m.get("state") == "start" and ts(m.get("at") or "") <= t}
    faults = [{k: v for k, v in r.items() if k != "later"} | {"new": True}
              if r.get("later") and f"fault:{r['place']}:{r.get('id')}" in started else r for r in faults]
    own, faults = link_rows(faults, ids)
    kids: dict[str, list] = {}
    for r in faults:
        if str(r.get("_parent", "")).startswith("fault:"):
            # a child opened is its parent reopened: the parent's work was found wanting
            kids.setdefault(r["_parent"], []).extend((a, "reopened" if st == "open" else st) for a, st in r["events"])
    own = [{**r, "events": sorted(r["events"] + kids.get(f"fault:{r['place']}:{r.get('id')}", []), key=lambda e: e[0])}
           if f"fault:{r['place']}:{r.get('id')}" in kids else r for r in own]
    rows = owner_rows(faults)
    latest: dict[str, list[float]] = {}   # every done mark of each step: a fix made again counts from its newest
    for r in marks:
        if r.get("state") == "done":
            latest.setdefault(r.get("item"), []).append(ts(r["at"]))
    last = {}
    for r in marks:
        last.setdefault(r.get("item"), []).append(r)
    out = []

    def card(cid, title, where, cat, state, line, at=None, reopened=False, who=None, keys=(), on=False, again=None):
        if state == "not started" and who:
            state, line = "doing", f"with {who}"
        # being checked only while a walk session is live and looking at it; a fix already on the play machine waits
        # for its walk like the rest, said on the card (2026-12-08: 23 cards read "being checked" with the machine off)
        if state == "queued" and recording and (cid in checking or on):
            state, line = "checking", "being looked at in the game now"
        elif state == "queued" and (cid in upcoming or on):
            line = ON_MACHINE + (f"; also being changed for the next round by {again}" if again else "")
        out.append({"id": cid, "title": short(title), "full": title, "where": where, "category": cat, "state": state, "line": line,
                    "at": iso(at) if at else None, "reopened": reopened})

    for cid, steps in cards_of(pits).items():
        c = card_counts(steps, t, done_at, faults, latest)
        if c is None:
            continue
        done, ready = c
        ids = {cid, *(i.get("id") for i in steps)}
        mine = sorted((r for k in ids for r in last.get(k, []) if ts(r["at"]) <= t), key=lambda r: ts(r["at"]))
        changes = [ts(r["at"]) for r in mine if r.get("state") in ("done", "open")]
        reopened = bool(mine) and any(r.get("state") == "open" and str(r.get("evidence", "")).startswith("reopened")
                                      for r in mine[-len(steps):]) and not done
        s0 = steps[0]
        title, where = s0.get("title") or s0.get("what", cid), s0.get("where", "")
        verdict, vwhy = last_verdict(steps, mine, faults, t)
        # a fix step's every done mark counts, never only its first: a card reopened by a walk and cured again is marked
        # done again on the same step, and that newer fix is what moves it on (2026-12-08: two asks cured in 5fe25bd47
        # stayed "being worked on" because only the first fix, before the reopening, was read)
        fix_ids = {i.get("id") for i in steps if not i.get("check")}
        fixes = [i["done"] for i in steps if i["done"] and i["done"] <= t and not i.get("check")] + \
            [ts(r["at"]) for r in mine if r.get("item") in fix_ids and r.get("state") == "done"] + \
            [a for r in linked_rows(steps, faults) for a, st in r["events"] if st == "cured" and a <= t]   # its rows' cures
        if done:
            ev = next((r.get("evidence", "") for r in reversed(mine) if r.get("state") == "done"), "")
            card(cid, title, where, s0["category"], "done", seen_line(ev),
                 max((i["done"] for i in steps if i["done"]), default=None))
        elif verdict is not None and not any(f > verdict for f in fixes):
            # judged not right in the game, and no fix made since: being worked on until a new fix is in the shared copy
            lane = taken(ids, mine, 0.0)   # the lane that last worked it has it again
            by = f" by {lane.get('by') or lane.get('evidence')}" if lane else ""
            card(cid, title, where, s0["category"], "doing",
                 f"reopened in the game, being fixed{by}: {vwhy}"[:160], reopened=True)
        elif ready:
            fixed = max(fixes, default=None)
            cured = [r for r in linked_rows(steps, faults) if state_at(r["events"], t) == "cured"]
            row_t = max((a for r in cured for a, st in r["events"] if st == "cured" and a <= t), default=None)
            # a card whose newest fix is its rows' cure is on the machine when every cured row's cure is in its copy
            # (an update marks a pile card's deployed step only where a landed step names a commit)
            on = machine("pile", steps, fixed) or bool(cured and row_t is not None and fixed is not None
                                                        and row_t >= fixed and all(machine("fault", r, max(a for a, st in r["events"] if st == "cured"))
                                                                               for r in cured))
            again = taken(ids, mine, fixed or 0.0)   # a lane at it again for the next round, beside this walk's look
            card(cid, title, where, s0["category"], "queued",
                 "fix made; waits for the play machine's next update"
                 + (f"; also being changed for the next round by {again.get('by') or again.get('evidence')}" if again else ""),
                 on=on, again=again and (again.get("by") or again.get("evidence")))
        else:
            who = taken(ids, mine, max(changes, default=0.0)) or (reopened and taken(ids, mine, 0.0))
            why = next((r["evidence"] for r in reversed(mine) if r.get("state") == "open"), "") if reopened else ""
            card(cid, title, where, s0["category"], "not started", why[:140] or "nobody has it yet", reopened=reopened,
                 who=who and (who.get("by") or who.get("evidence")))
    for i in items:
        if i["added"] > t:
            continue
        cid = f"item:{ISSUE}.{i['k']}"
        linked = rows.get(f"{ISSUE}.{i['k']}", [])
        # a row of it reopened, or a walk row born open as a check of its work (a film's finding against an earlier
        # row of the item: faults add --earlier), reopens the item: said so, never "nobody has it yet"
        reopening = [r for r in linked if state_at(r["events"], t) == "reopened"
                     or (state_at(r["events"], t) == "open" and r.get("_parent") and r.get("origin"))]
        ro, ro_what = walk_reopened(i, t)
        reopened = bool(reopening) or bool(ro)
        title = i["item"]
        # a walk row still owed against the item (open, reopened, or cured and waiting for its look) keeps it off done,
        # whatever was confirmed before it: the walk's rows count from the moment they are recorded
        owed_rows = [r for r in linked if state_at(r["events"], t) in ("open", "reopened", "cured")]
        if i["done"] and i["done"] <= t and not owed_rows:
            card(cid, title, f"issue {ISSUE}, item {i['k']}", i.get("category", "tools"), "done", "done", i["done"])
        elif (sv := walk_seen(i, t)) and sv >= ((commit_time(i["commit"]) or 0.0) if i.get("commit") else 0.0) and not any(
                e[0] > sv and e[1] in OWED for r in linked for e in r["events"] if e[0] <= t):
            # the walk saw it right after its last fix: done; the lead confirms it on its issue at the close
            card(cid, title, f"issue {ISSUE}, item {i['k']}", i.get("category", "tools"), "done",
                 "seen right in the game by the walk; confirmed on its issue at the close", sv)
        elif linked and all(state_at(r["events"], t) in ("seen", "not-a-fault", "accepted", "void") for r in linked):
            # every fault row of it judged in the game: nothing left to look at; the lead confirms it on its issue at the close
            card(cid, title, f"issue {ISSUE}, item {i['k']}", i.get("category", "tools"), "done",
                 "seen right in the game (its fault rows); confirmed on its issue at the close",
                 max(e[0] for r in linked for e in r["events"] if e[0] <= t))
        elif item_fixed(i, t, rows):
            linked_on = [machine("fault", r) for r in linked if state_at(r["events"], t) == "cured"]
            card(cid, title, f"issue {ISSUE}, item {i['k']}", i.get("category", "tools"), "queued",
                 "fix made; waits for the play machine's next update",
                 on=all(linked_on) if linked_on else machine("item", i))
        else:
            since = max((e[0] for r in linked for e in r["events"] if e[0] <= t), default=0.0)
            mk = [r for r in marks if ts(r["at"]) <= t]
            who = taken({cid}, mk, since) or (reopened and taken({cid}, mk, 0.0))   # the lane that last worked it
            why = (f"reopened by {reopening[-1]['place']} {reopening[-1].get('id')}: {short(reopening[-1].get('what', ''), 90)}"
                   if reopening else f"reopened in the game: {short(ro_what, 100)}" if ro else "")
            card(cid, title, f"issue {ISSUE}, item {i['k']}", i.get("category", "tools"), "not started",
                 why or "nobody has it yet", reopened=reopened,
                 who=who and (who.get("by") or who.get("evidence")))
    for r in own:
        st = state_at(r["events"], t)
        if not st:
            continue
        cid = f"fault:{r['place']}:{r.get('id')}"
        title, where = (r.get("what") or "").strip(), f"{place_label(r['place'])}, fault {r.get('id')}"
        when = max(e[0] for e in r["events"] if e[0] <= t)
        if st in ("seen", "not-a-fault", "accepted", "void"):
            still = next((e.get("still") for e in reversed(r.get("log", [])) if e.get("state") == "seen"
                          and e.get("still") is not None and not e.get("void")), None)
            line = {"seen": f"seen fixed in the game{f', still {still}' if still is not None else ''}",
                    "not-a-fault": "ruled not a fault", "void": "set aside: its walk saw old game files",
                    "accepted": "accepted as it is on the owner's word"}[st]
            card(cid, title, where, "place", "done", line, when)
        elif st == "cured":
            card(cid, title, where, "place", "queued", "fix made; waits for the play machine's next update",
                 on=machine("fault", r, when))
        elif st == "open" and r.get("look") and not taken({cid}, [m for m in marks if ts(m["at"]) <= t], when):
            # a row whose one step is the walk's look (faults look): nothing to fix, waits for its walk; still to fix
            # never counts it, or the walk's condition (nothing left but the last steps) could never be met
            card(cid, title, where, "place", "queued", "a look in the game: nothing to fix; waits for its walk",
                 on=machine("fault", r, when))
        else:
            mk = [m for m in marks if ts(m["at"]) <= t]
            who = taken({cid}, mk, when) or (st == "reopened" and taken({cid}, mk, 0.0))   # the lane that last worked it
            card(cid, title, where, "place", "not started",
                 "reopened: the fix did not hold in the game" if st == "reopened" else "nobody has it yet",
                 reopened=st == "reopened", who=who and (who.get("by") or who.get("evidence")))
    for n, s in enumerate(TAIL_STEPS):
        card(f"last:{n}", s[:1].upper() + s[1:], "the last steps", "chain", "not started",
             "once, after every card above is seen right in the game")
    order = {k: n for n, k in enumerate(BOARD)}
    out.sort(key=lambda c: (order[c["state"]], c["category"] == "chain", not c["reopened"],
                            -(ts(c["at"]) if c["at"] else 0)))
    return out


WALK_RECORD = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state")) / "walk-session" / "record.json"


def walk_record(path: Path | None = None) -> dict | None:
    """The live walk session's record (tools/ingame/walkrecord.py), rewritten by the walker at each step."""
    p = path or WALK_RECORD
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def live_record(rec: dict | None) -> bool:
    return bool(rec) and any(s.get("state") in ("todo", "in hand") for s in rec.get("steps") or [])


# A walk writes its record at every begin and verdict (tools/ingame/walkrecord.py write); the longest gap measured
# between two writes inside a walk is 52 minutes (~/.argonia/state/walklist-judged.jsonl, 28 verdicts 2026-12-09 to
# 12-12; every larger gap, 234 minutes and up, lay between walks). An open record unwritten for twice that is a walk
# that ended without being ended (red-be2414): live only while the game runs on the play machine.
WALK_IDLE_MIN = 120


def walk_state(rec: dict | None, now: float | None = None) -> str:
    """closed (no open step), fresh (open, written within WALK_IDLE_MIN) or stale (open, older)."""
    if not live_record(rec):
        return "closed"
    import calendar
    try:
        t = calendar.timegm(time.strptime(rec.get("updated") or rec.get("started") or "", "%Y-%m-%dT%H:%M:%SZ"))
    except ValueError:
        return "stale"
    return "fresh" if (now if now is not None else time.time()) - t <= WALK_IDLE_MIN * 60 else "stale"


def open_steps(rec: dict | None) -> list[dict]:
    return [s for s in (rec or {}).get("steps") or [] if s.get("state") in ("todo", "in hand")]


def with_session(cards: list[dict], rec: dict | None, alias: dict[str, str] | None = None) -> list[dict]:
    """The board as the live session has it at this moment, read from its record (the one place the walk writes
    first): every card the session will check and has not yet judged is being checked in the game now (the one in
    the walker's hands said so), a card judged seen is done, a card reopened is being fixed; a card on the play machine
    that this session does not hold waits, with why. The ledgers say the same once each verdict is committed; where
    the ledger has moved past the record (cured again, closed) it stands. Outside a live session the board is the
    ledgers' alone. `alias`: a walk row checked in the session counts as the card it checks."""
    if not live_record(rec):
        return cards
    sys.path.insert(0, str(ROOT))
    from tools.ingame import walkrecord as WR
    states = WR.card_states(rec, alias)
    words = {(alias or {}).get(s["card"], s["card"]): s.get("words") or "" for s in rec["steps"]
             if s.get("state") == "reopened"}
    out = []
    for c in cards:
        st = states.get(c["id"])
        waiting = c["state"] == "checking" or (c["state"] == "queued" and c.get("line") == ON_MACHINE)
        if not waiting:   # the ledger has moved past the session's copy (committed, cured again, closed): it stands
            out.append(c)
            continue
        if st == "in hand":
            c = {**c, "state": "checking", "line": "in this walk session: in the walker's hands now"}
        elif st == "todo":
            c = {**c, "state": "checking", "line": "in this walk session: still to check"}
        elif st == "seen":
            c = {**c, "state": "done", "line": "seen right in the game in this session"}
        elif st == "reopened":
            c = {**c, "state": "doing", "line": f"reopened in the game, being fixed: {words.get(c['id'], '')}"[:160],
                 "reopened": True}
        elif st is None:
            c = {**c, "state": "queued", "line": ON_MACHINE + "; not in this walk session (its fix came after the "
                                                              "session began): for the next one"}
        out.append(c)
    return out


def session_live(stills_dir: Path, now: float) -> bool:
    """A walk session is being recorded now: its record names it (walkfilm/current) and its stills are still coming
    (the newest within LIVE_S). A record left behind by a session that ended, with the machine off, is no session."""
    cur = stills_dir / "walkfilm" / "current"
    if not (cur.exists() and cur.read_text().strip()):
        return False
    newest = max((f.stat().st_mtime for f in stills_dir.rglob("*.png")), default=cur.stat().st_mtime)
    return now - max(newest, cur.stat().st_mtime) <= LIVE_S


def board_counts(cards: list[dict], split: bool = True) -> dict:
    """The history row's counts, by the page's own columns (counts): `waiting` is fixed and not yet seen in the game
    (the three waiting columns), `fixed` that plus done. With split=False (a past time, when what the play machine
    held then is not known) the three waiting columns are one figure and the split keys are left out."""
    n = counts([{**c, "column": column(c)} for c in cards])
    waiting = n["waiting_update"] + n["on_machine"] + n["checking"]
    out = {"not_started": n["not_started"], "doing": n["fixing"], "waiting": waiting, "done": n["done"],
           "fixed": waiting + n["done"],
           "chain": {"open": sum(c["state"] != "done" for c in cards if c.get("category") == "chain"),
                     "done": sum(c["state"] == "done" for c in cards if c.get("category") == "chain")}}
    if split:
        out |= {"waiting_update": n["waiting_update"], "on_machine": n["on_machine"], "checking_now": n["checking"]}
    return out


def board_inputs(repo: Path) -> dict | None:
    """What the board at any past time is computed from, read once: the ledgers' faults, items, pile and marks, and
    the time of the work-status ledger's first mark (before it the cards cannot be told apart); None with no marks."""
    marks = load_marks(repo)
    if not marks:
        return None
    pile = load_pile(repo)
    broken = set(pile.get("owner_items", {}).get("broken_down", {}))
    first = min(ts(r["at"]) for r in marks)
    return {"first": first, "marks": marks, "pits": pile_items(repo, pile, first),
            "faults": (churn_faults(repo) or load_faults(repo / "newworld" / "places")) + closed_rows(repo),
            "items": [{**i, "category": item_category(pile, i["k"])} for i in load_items(repo)
                      if str(i["k"]) not in broken]}


def counts_at(inp: dict | None, t: float) -> dict | None:
    """The board's counts at t (the three waiting states as one figure), or None where they cannot be computed
    exactly: no ledger, or t before the ledger's first mark."""
    if not inp or t < inp["first"]:
        return None
    return board_counts(board(t, inp["faults"], inp["items"], inp["pits"], inp["marks"]), split=False)


def still_to_fix(b: dict | None) -> int | None:
    """Cards being worked on plus cards not started, the end-of-chain cards (`last:*`) apart and not in the sum."""
    return None if b is None else b["not_started"] + b["doing"]


def line_report(curve: list[dict], inp: dict | None = None, now_counts: dict | None = None) -> list[str]:
    """The chart's two lines read off its own series (done; fixed, waiting for its walk) and the work still to fix
    (cards being worked on plus not started, the end-of-chain cards left out), now and two and four hours back, one
    line each. The curve's values are exact at every time; still to fix is computed from the ledgers at that time
    (counts_at) and is `not known` where it cannot be."""
    tt = lambda c: ts(c["t"]) if isinstance(c["t"], str) else c["t"]   # noqa: E731
    now = tt(curve[-1])
    out = []
    for back in (0, 2, 4):
        at = now - back * 3600
        pts = [c for c in curve if tt(c) <= at + 1]
        c = pts[-1] if pts else None
        fix = still_to_fix(now_counts if not back and now_counts else counts_at(inp, at))
        label = "now" if not back else f"{back} hours back"
        out.append(f"lines {label}: " + (f"done {c['done']}, fixed and waiting for its walk {c['fixed']}, "
                                          f"still to fix {'not known' if fix is None else fix}, known {c['scope']}"
                                          if c else "not yet recorded"))
    return out


def backfill_board(repo: Path, hist: Path) -> int:
    """Recompute each history row's scope, done and fixed from the ledgers at its own time, by the one count the
    chart and the board share (board), and give it its `board` counts for the rows after the work-status ledger's
    first mark (before it the cards cannot be told apart, so a row has its three figures and no `board`). The three
    waiting states stay one figure, since what the play machine held then is not recorded. Returns the rows filled."""
    inp = board_inputs(repo)
    if not inp:
        return 0
    rows = [json.loads(l) for l in hist.read_text().splitlines() if l.strip()]
    for r in rows:
        t = ts(r["at"])
        pt = curve(t, t, inp["faults"], inp["items"], pile_its=inp["pits"], marks=inp["marks"])[-1]
        r["scope"], r["done"], r["fixed"] = pt["scope"], pt["done"], pt["fixed"]
        if "by_cat" in r:
            for k, v in r["by_cat"].items():
                v.update(pt["by"].get(k, {"scope": 0, "done": 0, "fixed": 0}))
        b = counts_at(inp, t)
        if b:
            r["board"] = b
    hist.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return len(rows)


def gap(t: float, faults, items, pits, marks=()) -> list[dict]:
    """The cards nobody has started: reopened first, the last steps last."""
    return [c for c in board(t, faults, items, pits, list(marks)) if c["state"] == "not started"]


# ---- (a) scope and done over time --------------------------------------------------------------------------------

def curve(t0: float, t1: float, faults, items, step: float = 1800, pile_its=(), roles=None, marks=()) -> list[dict]:
    """Work known, done and fixed-waiting over time, in all and by category (each piece counts one). Every point is
    the board's own cards at that time counted by state (board), so the chart and the board's columns cannot differ:
    scope is all cards, done the done column, fixed the cards whose fix is made and waiting to be seen in the game
    (waiting for the update, or on the play machine waiting for the check)."""
    out, t = [], t0
    while True:
        by: dict[str, dict] = {}
        for c in board(t, faults, items, list(pile_its), list(marks)):
            if c.get("category") == "chain":   # the last steps of the whole job: their own row, never a card
                continue
            b = by.setdefault(c["category"], {"scope": 0, "done": 0, "fixed": 0})
            b["scope"] += 1
            b["done"] += c["state"] == "done"
            b["fixed"] += c["state"] in ("queued", "checking")
        tot = {k: sum(b[k] for b in by.values()) for k in ("scope", "done", "fixed")}
        out.append({"t": t, **tot, "by": by})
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
        done += st in ("seen", "accepted")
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
    pile = load_pile(repo)
    roles = {"faults": pile.get("faults", "place"), "tail": pile.get("tail", "chain")}
    broken = set(pile.get("owner_items", {}).get("broken_down", {}))
    items = [{**i, "category": item_category(pile, i["k"])} for i in items if str(i["k"]) not in broken]
    pits = pile_items(repo, pile, now)
    like = {"pile": pile, "agents": load_agents(), "passes": timelog_passes(places),
            "done": status_durations(repo, pile)}
    cur = bottom_up(now, faults, worklog, items, jobs, stills, pits, roles, like)
    if cur is None:
        raise SystemExit("projection: no fault has been cured yet, so no cost per fault is measured")
    hist = [h for h in read_history(repo / "docs" / "projection-history.jsonl") if ts(h["at"]) < now - 60]
    made = [{"at": ts(h["at"]), "central": h["central"], "low": h["low"],
             "high": h["high"], "kind": h.get("kind", "made"), "weight": 0.5 if h.get("kind") == "guess" else 1.0,
             "by": {k: v["hours"] for k, v in (h.get("by_cat") or {}).items()}}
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
            b = bottom_up(t, faults, worklog, items, jobs, stills, pits, roles, like)
            if b:
                p = {"at": t, "central": b["central"], "low": b["low"], "high": b["high"], "kind": "backcast",
                     "weight": 0.5, "by": {k: v["hours"] for k, v in b["by_cat"].items()}}
                fit.append(p)
                back.append(p)
        t += 2 * 3600
    cal = calibrate(sorted(fit, key=lambda p: p["at"]), now, cur)
    seq = sorted(made + back, key=lambda p: p["at"]) + [{**cur, "kind": "made", "weight": 1.0,
                                                        "by": {k: v["hours"] for k, v in cur["by_cat"].items()}}]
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
                       "kind": p["kind"], "by": p.get("by") or {}} for p in seq],
        "curve": [{**c, "t": iso(c["t"])} for c in curve(START, now, faults + closed_rows(repo), items,
                                                         pile_its=pits, roles=roles, marks=load_marks(repo))],
        "categories": categories(pile, items, pits),
        "pile": [{k: i[k] for k in ("id", "what", "category", "like")} | {"done": iso(i["done"]) if i["done"] else None}
                 for i in pits],
        "events": sorted(events, key=lambda e: e["at"]),
        "tail_steps": list(TAIL_STEPS),
        "churn": churn_summary(repo),
        "observed": observed(est := [{"at": iso(p["at"]), "central": p["central"], "kind": p["kind"]} for p in seq]),
        "split": split(est, faults, items),
        "units": units_at(now, faults, items),
        "state": state(now, repo, stills_dir),
    }


def categories(pile: dict, items, pits) -> list[dict]:
    """The filter's categories: those the pile file names, then any other an item carries, in that order."""
    out = [dict(c) for c in pile.get("categories", [])]
    seen = {c["id"] for c in out}
    for c in [pile.get("faults", "place"), pile.get("tail", "chain"), *(i["category"] for i in [*items, *pits])]:
        if c not in seen:
            seen.add(c)
            out.append({"id": c, "label": c})
    return out


def history_row(d: dict) -> dict:
    c, b = d["calibrated"], d["bottom_up"]
    last = d["curve"][-1]
    return {"at": d["now"], "kind": "made", "central": b["central"], "low": b["low"], "high": b["high"],
            "calibrated": {k: c[k] for k in ("p5", "p25", "p50", "p75", "p95", "burn", "p_endless")},
            "inputs": b["inputs"], "scope": last["scope"], "done": last["done"], "fixed": last["fixed"],
            "board": board_counts(d["state"]["cards"] + d["state"]["last_steps"]),
            "spent_h": d["spent_h"], "units": d.get("units"),
            "by_cat": {k: {"hours": v["hours"], "open": v["open"], "unestimated": v["unestimated"],
                           **last.get("by", {}).get(k, {})} for k, v in b.get("by_cat", {}).items()}}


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
    """Each place's and each quest's latest walk film (tools/ingame/walkfilm.py's index; a walk of several parts is one film), copied under out once it reads whole, with its
    place's name; [] when there is none."""
    sys.path.insert(0, str(ROOT))
    from tools.ingame import walkfilm
    from tools.newworld import stills as st
    names = st.names(ROOT)
    got = walkfilm.copy_latest(out, stills / "walkfilm")
    return [{"place": p, "group": "quest" if e.get("quest") else "place",
             "name": walkfilm.quest_title(e["quest"]) if e.get("quest") else names.get(p, p),
             **e, "file": f"film/{e['file']}"} for p, e in got.items()]


def showcase_film(out: Path, stills: Path = STILLS) -> dict | None:
    """The latest showcase film (walkfilm start --showcase) as the page plays and saves it: its init and parts copied
    under out, paths relative to the page; None when there is none."""
    sys.path.insert(0, str(ROOT))
    from tools.ingame import walkfilm
    got = walkfilm.copy_showcase(out, stills / "walkfilm")
    if not got:
        return None
    return {**got, "init": f"film/{got['init']}", "parts": [f"film/{q}" for q in got["parts"]],
            **({"download_head": f"film/{got['download_head']}"} if got.get("download_head") else {})}


BATCH_MIB = 60   # a publish call carries at most 64 MiB
VERSION_MIB = 256   # the artifact server, 2026-12-12: "manifest total size exceeds 268435456 bytes (256 MiB), the most
# one version of this artifact may hold"
VERSION_WARN_MIB = 240


def page_total(out: Path) -> str:
    """The page's published bytes against the most one version may hold; loud from VERSION_WARN_MIB."""
    n = sum(f["size"] if "size" in f else Path(f["path"]).stat().st_size for b in batches(out) for f in b)
    line = f"page folder {n} bytes ({n / 2 ** 20:.1f} MiB) of the {VERSION_MIB} MiB one version may hold"
    return ("OVER THE WARNING LINE: " + line + f"; past {VERSION_WARN_MIB} MiB the publish may be refused"
            if n / 2 ** 20 > VERSION_WARN_MIB else line)


def batches(out: Path, limit: float = BATCH_MIB) -> list[list[dict]]:
    """The page's files split into publish calls under the size limit: index.html first, then films, then stills."""
    files = sorted((p for p in out.rglob("*") if p.is_file() and not p.name.startswith("pp-")
                    and not p.name.endswith(".tmp")),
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


def write_board(out: Path, data: dict) -> Path:
    """board.json beside the page (it reads it at load and every minute), and pp-board.json, the one-file publish."""
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / "board.json.tmp"
    tmp.write_text(json.dumps(data, separators=(",", ":")))
    tmp.replace(out / "board.json")
    (out / "pp-board.json").write_text(json.dumps([{"as": "board.json", "path": str((out / "board.json").resolve())}]))
    return out / "board.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="folder for index.html")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--gap", action="store_true",
                    help="print the cards nobody has started (reopened first) and who has each card being worked on")
    ap.add_argument("--board-only", action="store_true",
                    help="with --out: write only the board's data (board.json) and its publish list; no history row")
    ap.add_argument("--backfill-board", action="store_true",
                    help="fill the board counts of earlier history rows that lack them, where computable exactly")
    ap.add_argument("--now", help="ISO time to compute at (tests)")
    ap.add_argument("--no-history", action="store_true",
                    help="with --out: make the page now without a history row (the rows stay two-hourly)")
    a = ap.parse_args(argv)
    now = ts(a.now) if a.now else dt.datetime.now(dt.timezone.utc).timestamp()
    if a.backfill_board:
        print(f"filled {backfill_board(ROOT, HISTORY)} history rows")
        return 0
    if a.board_only:
        if not a.out:
            ap.error("--board-only needs --out")
        out = write_board(Path(a.out).expanduser(), state(now))
        print(f"wrote {out}; send it alone: mcp__claude-artifacts__publish_files slug={SLUG} mode=patch, the files in "
              f"{out.parent / 'pp-board.json'}")
        return 0
    if a.gap:
        st = state(now)
        by = {k: [c for c in st["cards"] if c["column"] == k] for k, _ in COLUMNS}
        print(f"Unassigned ({len(by['not_started'])}): give each an owner in tooling/card_owners.json, or start it "
              "(work_status.py start <id> --by <who>)")
        for c in by["not_started"]:
            print(f"  {'REOPENED ' if c['reopened'] else ''}{c['id']}  {c['where'] + ': ' if c['where'] else ''}"
                  f"{c['title'][:110]}")
        print(st["headline"])
        print(f"Being fixed ({len(by['fixing'])}):")
        for c in by["fixing"]:
            print(f"  {c['id']}  {c['title'][:80]}  [{c['line']}]")
        return 0
    d = compute(now)
    c = d["calibrated"]
    print(f"spent {d['spent_h']:.1f} h; left (calibrated) {c['p50']} h, 50% {c['p25']}-{c['p75']}, "
          f"90% {c['p5']}-{c['p95']}; bottom-up {d['bottom_up']['central']} h; burn {c['burn']}")
    for k, v in d["bottom_up"]["by_cat"].items():
        print(f"  {k}: {v['open']} open, {v['hours']:.1f} h" + (f", {v['unestimated']} not yet estimated"
                                                                  if v["unestimated"] else ""))
    print("\n".join(line_report(d["curve"], board_inputs(ROOT), board_counts(d["state"]["cards"] + d["state"]["last_steps"]))))
    if a.dry_run:
        print(d["state"]["headline"] + " (--gap lists them)")
        return 0
    if not a.no_history:
        with HISTORY.open("a") as f:
            f.write(json.dumps(history_row(d)) + "\n")
    if a.out:
        out = Path(a.out).expanduser()
        out.mkdir(parents=True, exist_ok=True)
        d["stills"] = place_stills(out / "stills")
        d["films"] = walk_films(out / "film")
        d["showcase"] = showcase_film(out / "film")
        (out / "index.html").write_text(render(d))
        write_board(out, d["state"])
        for old in out.glob("pp-files-*.json"):
            old.unlink()
        bs = batches(out)
        for i, b in enumerate(bs, 1):
            (out / f"pp-files-{i}.json").write_text(json.dumps(b, indent=1))
        print(page_total(out))
        print("declare capabilities {downloads: true} before publishing")
        print(f"wrote {out / 'index.html'}, {len(d['films'])} walk films and the stills; publish them in "
              f"{len(bs)} call(s) of mcp__claude-artifacts__publish_files slug={SLUG} (base_version from get_artifact): "
              f"pp-files-1.json with mode=replace" + (", then " + ", ".join(f"pp-files-{i}.json" for i in
                                                                          range(2, len(bs) + 1)) + " with mode=patch"
                                                     if len(bs) > 1 else "") + f", each its files list, from {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
