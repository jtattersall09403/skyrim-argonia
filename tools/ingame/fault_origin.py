"""Where a walk fault came from, by evidence, and whether a place's rounds of cures are making progress.

A fault row's origin is one of:
  regression  made by a change since the place's previous walk (the commit, and the row whose cure it was)
  missed      there at the previous walk too and unseen (that walk looked at less, or less closely)
  new-scope   a new requirement: an owner ruling since the previous walk
A cure that did not hold is not an origin: that row's state is `reopened`.

`propose` reads the evidence and never guesses: the refs the fault is about (a ref id in the row's `what`, the still's
pointer reading, else every ref in the still's view within VIEW_RANGE; a ground paint only for a fault of the ground),
the git history of the place's files between
the previous walk and the still, only what is in the build the walk saw (`built_from` in its walk record), the rulings dated since that
share RULING_WORDS content words with the fault, and the previous walk's stills from the same spot.

Churn verdicts (per place and walk round; fixed thresholds):
  circling     its own cures make its faults: regressions >= 1 and regressions >= CIRCLING_RATE x cures landed
  churning     it opens as many as it closes: net progress <= 0
  progressing  net progress > 0 and not circling
  first walk   no cures were landed before the round
Net progress = cures seen holding - (rows found + rows reopened) in the round. Regression rate = regressions /
cures landed. Hold rate = seen / (seen + reopened).
"""
from __future__ import annotations

import json
import math
import re
import subprocess
from datetime import datetime
from pathlib import Path
from tools.game_units import say

REPO = Path(__file__).resolve().parents[2]
ORIGINS = ("regression", "missed", "new-scope")
VIEW_RANGE = 3000.0      # units (about 43 m) ahead of the camera in which a changed ref counts as in the fault's view
HFOV = 84.0              # the game's horizontal view, degrees, split into the inspector's three tile columns
NEAR_STILL = 600.0       # a previous still within this many units and HEADING_TOL degrees is "the same spot"
HEADING_TOL = 40.0
CIRCLING_RATE = 0.25     # one regression per four cures landed is circling
INSPECTOR_TABLES = Path.home() / ".argonia" / "scratch"


def _t(s: str | None) -> datetime | None:
    if not s:
        return None
    s = re.sub(r"(\.\d{6})\d*", r"\1", s.replace("Z", "+00:00"))
    return datetime.fromisoformat(s if "+" in s[10:] else s + "+00:00")


def git(*args: str, repo: Path = REPO) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=False).stdout


# ---- rounds -----------------------------------------------------------------------------------------------------

def rounds(rows: list[dict]) -> dict[str, dict]:
    """Each walk session of a place: its day and the span of its stills (start, end)."""
    out: dict[str, dict] = {}

    def note(day, at):
        if day and at:
            r = out.setdefault(day, {"start": at, "end": at})
            r["start"], r["end"] = min(r["start"], at), max(r["end"], at)
    for r in rows:
        note((r.get("spot") or {}).get("session"), _t((r.get("spot") or {}).get("taken")))
        for ev in (r.get("log") or [])[1:]:
            if ev.get("state") in ("seen", "reopened", "open") and ev.get("session"):
                note(ev["session"], _t(ev["at"]))
    return dict(sorted(out.items()))


def previous_round(rows: list[dict], day: str) -> tuple[str, dict] | None:
    rs = [(d, r) for d, r in rounds(rows).items() if d < day]
    return rs[-1] if rs else None


# ---- view geometry ----------------------------------------------------------------------------------------------

def in_view(spot: dict, p: list, tile: str | None = None) -> float | None:
    """The distance to p when p is in the still's view (its tile's column if named) within VIEW_RANGE, else None."""
    if not spot.get("pos") or spot.get("heading") is None or not p:
        return None
    dx, dy = p[0] - spot["pos"][0], p[1] - spot["pos"][1]
    d = math.hypot(dx, dy)
    if d > VIEW_RANGE:
        return None
    if d < 150:
        return d
    bearing = math.degrees(math.atan2(dx, dy))              # 0 north, 90 east: the game's heading
    off = (bearing - spot["heading"] + 180) % 360 - 180
    lo, hi = -HFOV / 2, HFOV / 2
    m = re.search(r"c(\d)", tile or "")
    if m:
        col, w = int(m.group(1)) - 1, HFOV / 3
        lo, hi = -HFOV / 2 + col * w - 5, -HFOV / 2 + (col + 1) * w + 5
    return d if lo <= off <= hi else None


def space_of(spot: dict) -> str:
    """The place space a still stands in: exterior outside, else the room named by its cell (ANP_<Space>)."""
    if spot.get("worldspace"):
        return "exterior"
    return re.sub(r"^ANP_", "", (spot.get("cell") or "").split()[0])


# ---- what changed between two walks -----------------------------------------------------------------------------

def _rows(text: str) -> list[dict]:
    return [json.loads(ln) for ln in text.splitlines() if ln.strip()]


def _centre(poly: list) -> list:
    return [sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly), 0.0] if poly else []


def changes(place: str, since: datetime, until: datetime, repo: Path = REPO) -> list[dict]:
    """Every ref, cleared world ref, paint stroke and person a commit to the place's files changed in the window,
    oldest commit first: {commit, at, subject, kind, space, id, pos, what, cures}."""
    pdir = f"newworld/places/{place}"
    out = []
    log = git("log", "--reverse", "--format=%H|%aI|%s", "--", pdir, repo=repo).splitlines()
    for ln in log:
        sha, at, subject = ln.split("|", 2)
        when = _t(at)
        if not (since < when <= until):
            continue
        files = [f for f in git("show", "--name-only", "--format=", sha, "--", pdir, repo=repo).splitlines() if f]
        saves = {}
        for f in files:
            if "/agent-edits/" in f or "/edits/" in f:
                try:
                    s = json.loads(git("show", f"{sha}:{f}", repo=repo) or "{}")
                except json.JSONDecodeError:
                    continue
                for op in s.get("ops", []):
                    saves.setdefault(op.get("id"), set()).update(re.findall(r"\bF\d{3}\b", s.get("name", "")))
        msg_ids = set(re.findall(r"\bF\d{3}\b", git("show", "-s", "--format=%B", sha, repo=repo)))
        for f in files:
            if not f.endswith(("/refs.jsonl", "/clear.jsonl", "/paint.jsonl", "/people.jsonl")):
                continue
            old = _rows(git("show", f"{sha}^:{f}", repo=repo))
            new = _rows(git("show", f"{sha}:{f}", repo=repo))
            base = dict(commit=sha[:9], at=at, subject=subject)
            if f.endswith("/refs.jsonl"):
                space = f.split("/spaces/")[1].split("/")[0]
                o, n = {r["id"]: r for r in old}, {r["id"]: r for r in new}
                for i in o.keys() | n.keys():
                    a, b = o.get(i), n.get(i)
                    if a == b:
                        continue
                    if a is None:
                        what = "added"
                    elif b is None:
                        what = "deleted"
                    else:
                        what = ",".join(k for k, test in (
                            ("re-based", a.get("base") != b.get("base")),
                            ("moved", math.dist(a.get("pos") or [0] * 3, b.get("pos") or [0] * 3) > 1.0),
                            ("turned", any(abs(x - y) > 0.01 for x, y in zip(a.get("rot") or [0] * 3, b.get("rot") or [0] * 3))),
                            ("re-scaled", abs((a.get("scale") or 1) - (b.get("scale") or 1)) > 0.001)) if test)
                        if not what:
                            continue
                    r = b or a
                    pos = [(b or {}).get("pos"), (a or {}).get("pos")]
                    out.append(dict(base, kind="ref", space=space, id=i, base_form=r.get("base"), pos=[p for p in pos if p],
                                    what=what, cures=sorted(saves.get(i) or msg_ids)))
            elif f.endswith("/clear.jsonl"):
                key = lambda r: r.get("ref") or json.dumps(r.get("pos"))
                o, n = {key(r): r for r in old}, {key(r): r for r in new}
                for k in o.keys() ^ n.keys():
                    r = n.get(k) or o[k]
                    out.append(dict(base, kind="clear", space="exterior", id=r.get("ref") or "", base_form=r.get("base"),
                                    pos=[r.get("pos")], what="cleared" if k in n else "back in the world", cures=sorted(msg_ids)))
            elif f.endswith("/paint.jsonl"):
                o, n = {r.get("id"): r for r in old}, {r.get("id"): r for r in new}
                for k in o.keys() | n.keys():
                    if o.get(k) != n.get(k):
                        r = n.get(k) or o[k]
                        out.append(dict(base, kind="paint", space="exterior", id=k, base_form=r.get("texture"),
                                        pos=[_centre(r.get("polygon") or [])], what="painted", cures=sorted(msg_ids)))
            elif f.endswith("/people.jsonl"):
                o = {json.dumps(r, sort_keys=True) for r in old}
                n = {json.dumps(r, sort_keys=True) for r in new}
                for r in [json.loads(x) for x in o ^ n]:
                    out.append(dict(base, kind="person", space="", id=r.get("id") or "", name=r.get("name") or "",
                                    pos=[], what="person changed", cures=sorted(msg_ids)))
    return out


# ---- rulings ----------------------------------------------------------------------------------------------------

def rulings(place: str, places: Path) -> list[dict]:
    out = []
    for p in (places / "rulings.jsonl", places / place / "rulings.jsonl"):
        if p.exists():
            out += _rows(p.read_text())
    return out


def ruling_day(r: dict) -> str:
    m = re.search(r"\d{4}-\d{2}-\d{2}", r.get("source") or "")
    return m.group(0) if m else ""


# ---- previous stills --------------------------------------------------------------------------------------------

def same_spot(spot: dict, day: str, stills: Path) -> list[tuple[str, float]]:
    """The previous walk's stills (taken that day) from within NEAR_STILL units and HEADING_TOL degrees."""
    out = []
    for p in stills.glob("*.json"):
        try:
            d = json.loads(p.read_text())
        except (json.JSONDecodeError, OSError):
            continue
        st = d.get("state") or {}
        if (d.get("taken") or "")[:10] != day or not st.get("pos") or not spot.get("pos"):
            continue
        if (st.get("worldspace") or "") != (spot.get("worldspace") or "") or (not spot.get("worldspace") and st.get("cell") != spot.get("cell")):
            continue
        dist = math.dist(st["pos"][:2], spot["pos"][:2])
        h = (st.get("facing") or {}).get("z")
        if dist <= NEAR_STILL and h is not None and abs((h - spot["heading"] + 180) % 360 - 180) <= HEADING_TOL:
            out.append((p.stem, dist))
    return sorted(out, key=lambda x: x[1])


def inspector_lines(name: str, tables: Path = INSPECTOR_TABLES) -> list[str]:
    n = name.split("-")[0]
    hits = []
    for p in sorted(tables.glob("walk-*/insp-*.md")):
        for ln in p.read_text(errors="replace").splitlines():
            if ln.startswith(f"| {n} |") and not ln.rstrip().endswith("| none |"):
                hits.append(f"{p.parent.name}/{p.name}: {ln[:140]}")
    return hits


# ---- the proposal -----------------------------------------------------------------------------------------------

STOP = {"that", "with", "from", "this", "their", "them", "they", "what", "where", "when", "each", "have", "into", "only",
        "than", "there", "which", "will", "none", "still"}
RULING_WORDS = 3        # content words a fault shares with a ruling's words to be its new scope
GROUND = {"ground", "grass", "sand", "mud", "dirt", "soil", "paint", "texture", "hump", "bank"}


def content(s: str) -> set[str]:
    return {w.lower().rstrip("s") for w in re.findall(r"[A-Za-z]{4,}", s)} - STOP


def is_ancestor(sha: str, build: str, repo: Path = REPO) -> bool:
    return subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", sha, build], capture_output=True).returncode == 0


def propose(place: str, row: dict, rows: list[dict], places: Path, stills: Path, repo: Path = REPO,
            tables: Path = INSPECTOR_TABLES, build: str | None = None) -> dict:
    """{origin, commit, cures, evidence: [lines]} for one row, from evidence only. With build (the commit the walk's
    plugin was built from) only changes in that build can have made what the walk saw."""
    spot = row.get("spot") or {}
    day = spot.get("session") or ""
    prev = previous_round(rows, day)
    ev: list[str] = []
    if prev is None:
        return {"origin": None, "evidence": [f"no walk of {place} before {day}: a first walk's rows have no origin"]}
    pday, pr = prev
    since, until = pr["end"], _t(spot.get("taken"))
    ev.append(f"window: walk {pday} (last still {since:%H:%M}) to this still ({until:%Y-%m-%d %H:%M})")
    what = row["what"]
    # new scope: a ruling dated since the previous walk sharing RULING_WORDS content words with the fault
    news = []
    for r in rulings(place, places):
        shared = content(what) & content(r.get("words", "") + " " + " ".join(r.get("touches", [])))
        if ruling_day(r) >= pday and len(shared) >= RULING_WORDS:
            news.append(r)
            ev.append(f"ruling since the previous walk: {r.get('id')} ({r.get('source')}; shares {', '.join(sorted(shared))})")
    ch = changes(place, since, until, repo)
    if build:
        kept = [c for c in ch if is_ancestor(c["commit"], build, repo)]
        ev.append(f"the walk's plugin was built from {build[:9]}: {len(kept)} of {len(ch)} changes in the window are in it")
        ch = kept
    ground = bool(GROUND & content(what))
    ch = [c for c in ch if c["kind"] != "paint" or ground]   # a ground paint makes only a fault of the ground
    name = json.loads((stills / f"{row['name']}.json").read_text()) if (stills / f"{row['name']}.json").exists() else {}
    pointer = ((name.get("state") or {}).get("ref") or (name.get("state") or {}).get("pointer") or "")
    pointer = pointer if isinstance(pointer, str) else json.dumps(pointer)
    named = set(re.findall(r"[\w-]+\.[0-9A-Z]{6,}|\b[0-9A-F]{8}\b", what + " " + pointer))
    people = {p.get("name") for p in (name.get("state") or {}).get("people", []) if p.get("name") and p["name"] in what}
    hits = []
    sp = space_of(spot)
    for c in ch:
        if c["kind"] == "person":
            if c.get("name") in people:
                hits.append((0.0, c, f"person {c['name']} changed"))
            continue
        if c["id"] in named or any(n in c["id"] for n in named):
            hits.append((0.0, c, "named by the row or the pointer"))
            continue
        if c["space"] != sp:
            continue
        ds = [d for d in (in_view(spot, p, row.get("tile")) for p in c["pos"]) if d is not None]
        if ds:
            hits.append((min(ds), c, f"{say(min(ds))} ahead, in view"))
    hits.sort(key=lambda h: h[0])
    for d, c, why in hits[:8]:
        cures = f", its commit cures {'/'.join(c['cures'])}" if c["cures"] else ""
        ev.append(f"{c['commit']} {c['kind']} {c['what']}: {c['id'].split('.')[-1]} {c.get('base_form') or ''} ({why}){cures} - {c['subject'][:70]}")
    if len(hits) > 8:
        ev.append(f"... and {len(hits) - 8} more changes in view")
    if not hits:
        ev.append(f"no ref, clearance, paint or person of {place} changed in view in the window ({len(ch)} changes elsewhere)")
    prevs = same_spot(spot, pday, stills)
    if prevs:
        n0, d0 = prevs[0]
        listed = [f"{r['id']} {r['what'][:50]}" for r in rows if r.get("name") == n0]
        ev.append(f"the previous walk has still {n0} {say(d0)} away, same heading; its rows: {'; '.join(listed) or 'none'}")
        ev += [f"  inspector: {x}" for x in inspector_lines(n0, tables)[:4]]
    else:
        ev.append(f"the previous walk has no still from this spot (within {say(NEAR_STILL)} and {HEADING_TOL:.0f} degrees)")
    if news:
        out = {"origin": "new-scope", "commit": None, "cures": None}
    elif hits:
        c = hits[0][1]
        out = {"origin": "regression", "commit": c["commit"], "cures": "/".join(c["cures"]) or None}
    else:
        out = {"origin": "missed", "commit": None, "cures": None}
    out["evidence"] = ev
    return out


# ---- churn ------------------------------------------------------------------------------------------------------

def proven(w: dict | None) -> bool:
    """A walk counts when its record holds the plugin hash the play machine loaded and the tree's hash, and it is not void."""
    return bool(w and w.get("plugin_hash") and w.get("tree_hash") and not w.get("void"))


def churn_place(rows: list[dict], walks: list[dict] | None = None, place: str | None = None) -> list[dict]:
    """Per walk round of one place: rows found by origin, cures landed (before it), seen, reopened, the rates,
    net progress and the verdict; a round whose build is not proven is listed and not judged."""
    rows = [dict(r, log=[ev for ev in r.get("log") or [] if not ev.get("void")]) for r in rows]
    rs = rounds(rows)
    days = list(rs)
    from tools.ingame.faults import of_day
    out = []
    for i, day in enumerate(days):
        start = rs[day]["start"]
        pstart = rs[days[i - 1]]["start"] if i else None
        found = [r for r in rows if (r.get("spot") or {}).get("session") == day]
        by = {o: sum((r.get("origin") or {}).get("kind") == o for r in found) for o in ORIGINS}
        by["unset"] = len(found) - sum(by.values())
        cures = sum(1 for r in rows for ev in r["log"] if ev.get("state") == "cured" and (pstart is None or _t(ev["at"]) > pstart)
                    and _t(ev["at"]) < start)
        seen = sum(1 for r in rows for ev in r["log"] if ev.get("state") == "seen" and ev.get("session") == day)
        reo = sum(1 for r in rows for ev in r["log"] if ev.get("state") == "reopened" and ev.get("session") == day)
        rec = dict(round=day, found=len(found), origin=by, cures=cures, seen=seen, reopened=reo,
                   **rates(by["regression"], cures, seen, reo, len(found)))
        mine = of_day(walks or [], day, place)   # a round is proven when a walk record of its day and place is
        if not any(proven(w) for w in mine):
            void = next((w["void"] for w in mine if w.get("void")), None)
            rec["verdict"] = "build not proven" + (f" (void: {void})" if void else "")
            rec["proven"] = False
        else:
            rec["proven"] = True
        out.append(rec)
    return out


def rates(reg: int, cures: int, seen: int, reo: int, found: int) -> dict:
    net = seen - (found + reo)
    rr = reg / cures if cures else None
    hold = seen / (seen + reo) if seen + reo else None
    if not cures:
        v = "first walk"
    elif reg >= 1 and reg >= CIRCLING_RATE * cures:
        v = "circling"
    elif net <= 0:
        v = "churning"
    else:
        v = "progressing"
    return dict(regression_rate=rr, hold_rate=hold, net=net, verdict=v)


def measure_first(rows: list[dict]) -> list[dict]:
    """Rows cured twice or more and open again: two cures that changed nothing seen say the cause was guessed. The next
    order on such a row is to measure the cause first (where the stand is, what the piece under the crosshair is, what
    the cure changed at that spot), never a third cure of the same guess."""
    out = []
    for r in rows:
        log = [ev for ev in r.get("log") or [] if not ev.get("void")]
        cures = sum(ev.get("state") == "cured" for ev in log)
        if cures >= 2 and r.get("state") in ("reopened", "open"):
            out.append({"id": r["id"], "cures": cures, "what": r.get("what", "")[:80]})
    return out


def churn(places: Path, names: list[str], walks: list[dict] | None = None) -> dict:
    """Every place's rounds, and totals over the proven rounds only."""
    from tools.ingame import faults
    out: dict = {"places": {}, "total": {}}
    tot = dict(found=0, cures=0, seen=0, reopened=0, origin={o: 0 for o in (*ORIGINS, "unset")})
    for p in names:
        rows = faults.read(p, places)
        rs = churn_place(rows, walks, p)
        out["places"][p] = rs
        out.setdefault("measure_first", {})[p] = measure_first(rows)
        for r in [r for r in rs if r["proven"]]:
            for k in ("found", "cures", "seen", "reopened"):
                tot[k] += r[k]
            for k, v in r["origin"].items():
                tot["origin"][k] += v
    last = [[r for r in rs if r["proven"]][-1] for rs in out["places"].values() if any(r["proven"] and r["cures"] for r in rs)]
    last = [r for r in last if r["cures"]]
    # the total verdict is over the rounds that landed cures (a first walk opens rows with nothing to close)
    reg = sum(r["origin"]["regression"] for r in last)
    tot.update(rates(reg, sum(r["cures"] for r in last), sum(r["seen"] for r in last), sum(r["reopened"] for r in last),
                     sum(r["found"] for r in last)))
    tot["latest_rounds"] = len(last)
    if not last:
        tot["verdict"] = "no proven walk with cures landed: build not proven"
    out["total"] = tot
    return out


def _pct(x):
    return "-" if x is None else f"{x:.0%}"


def churn_text(c: dict) -> str:
    out = []
    for p, rs in c["places"].items():
        for r in rs:
            o = r["origin"]
            out.append(f"{p:<20} {r['round']}  found {r['found']:>2} (regression {o['regression']}, missed {o['missed']}, "
                       f"new-scope {o['new-scope']}, unset {o['unset']}); cures {r['cures']:>2}, seen {r['seen']:>2}, "
                       f"reopened {r['reopened']:>2}; regression rate {_pct(r['regression_rate'])}, hold {_pct(r['hold_rate'])}, "
                       f"net {r['net']:+d}: {r['verdict']}")
    t = c["total"]
    o = t["origin"]
    out.append(f"{'total':<20} all rounds  found {t['found']} (regression {o['regression']}, missed {o['missed']}, new-scope "
               f"{o['new-scope']}, unset {o['unset']}); cures {t['cures']}, seen {t['seen']}, reopened {t['reopened']}")
    out.append(f"{'total':<20} latest rounds with cures ({t['latest_rounds']} places): regression rate {_pct(t['regression_rate'])}, "
               f"hold {_pct(t['hold_rate'])}, net {t['net']:+d}: {t['verdict']}")
    for p, ms in (c.get("measure_first") or {}).items():
        for m in ms:
            out.append(f"{p:<20} {m['id']} cured {m['cures']} times and open again: next order MEASURE THE CAUSE FIRST "
                       f"(the stand: python3 -m tools.ingame.stand_check {p} {m['id']}; the piece at the spot; what each cure "
                       f"changed there), no third cure of the same guess: {m['what']}")
    return "\n".join(out)
