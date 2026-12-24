#!/usr/bin/env python3
"""Each place's progress to 90 per cent, over time: the chart on the work page and the tick's flat reading.

    python3 tooling/place_progress.py set <place> <item>=<0-100|none> "<why>" [<item>=.. "<why>" ...] --by "<agent>"
                                        [--from "<file:line>"]    a place's agent states its items (docs/place-progress/)
    python3 tooling/place_progress.py collect [--board --out DIR]  fetch, add one row a place to the history
    python3 tooling/place_progress.py board --out DIR     write place-progress.json for the page; no row, no fetch
    python3 tooling/place_progress.py flat                each place whose figure has not moved in its last three rows
    python3 tooling/place_progress.py show                each place's figure and items now

The places are docs/place-progress/places.json, one row a place (add new ones at the end: a place's colour is its
position). What is read for each:
 1. docs/place-progress/<place>.json, the newest copy in any worktree, so nothing waits to land. It lies in docs/ and
    not in the place's folder because every file there enters the keys that rebuild and recheck a place.
 2. the city kit's work logs, by `git show` on their branches: the mean of the per cents they give, used for the
    outside or the rooms only where the place's agent has stated none, and never from a log its branch has left
    LOG_BEHIND_H hours behind.
 3. what main and the play machine hold, for "in the game files" (game()).
The figure is the weighted sum over the items the place has. An item nobody has stated is not known: it is never
guessed, it is said by name, and it adds nothing until it is stated, so a figure never says more than was reported. A
place with nothing known has no figure (a gap in its line).
Conventions of the figures: an item its agent calls done with no number counts as 90, the bar builders stop at; one it
calls not begun counts as 0; `none` is an item the place does not have.
"""
from __future__ import annotations

import argparse
import calendar
import json
import os
import re
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
KIT = Path(os.environ.get("ARGONIA_KIT_REPO", Path.home() / "codex-city-kit-builder"))
TARGET = 90
ITEMS = [("outside", "Outside", 15), ("rooms", "Rooms and doors", 15), ("furnishing", "Furnishing and dressing", 15),
         ("people", "People", 10), ("talk", "Talk", 8), ("stock", "Stock and services", 7),
         ("quests", "Quest spots", 7), ("ground", "Ground and roads", 7), ("build", "Build and walking mesh", 5),
         ("records", "Records", 4), ("game", "In the game files", 4), ("law", "Law", 3)]
LABEL = {k: n for k, n, _ in ITEMS}
WEIGHT = {k: w for k, _, w in ITEMS}
OWN_FILES = ("furnishing", "people", "talk", "stock", "quests", "ground", "law", "build")
LOG_BEHIND_H = 3
FLAT_ROWS = 3
MIN_GAP_S = 10 * 60          # two collects closer than this are one reading, so three rows are about an hour
DEPLOYS = STATE / "places-deploys.jsonl"


def git(repo: Path, *a: str, timeout: float = 60) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def main_tree() -> Path:
    c = git(ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(c.strip()).parent if c else ROOT


def history_file() -> Path:
    """The main tree's copy, whichever checkout runs this: rows reach main with the projection tick's commit."""
    e = os.environ.get("PLACE_PROGRESS_HISTORY")
    return Path(e) if e else main_tree() / "docs" / "place-progress-history.jsonl"


def iso(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def ts(s: str) -> float:
    return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))


def places(root: Path = ROOT) -> list[dict]:
    return json.loads((root / "docs" / "place-progress" / "places.json").read_text())


def trees() -> list[Path]:
    out = git(ROOT, "worktree", "list", "--porcelain") or ""
    return [Path(x[9:]) for x in out.splitlines() if x.startswith("worktree ")] or [ROOT]


def stated(place: str, roots: list[Path]) -> dict:
    """The newest copy of the place's own file, by the time written in it."""
    best: dict = {}
    for r in dict.fromkeys(roots):
        try:
            d = json.loads((r / "docs" / "place-progress" / f"{place}.json").read_text())
        except (OSError, ValueError):
            continue
        if d.get("at", "") > best.get("at", ""):
            best = d
    return best


def log_per_cents(text: str, rows: str | None = None, but: str | None = None) -> list[float]:
    """The per cents of every table with a column headed "Per cent" or "%"; a row with no number there gives none."""
    out, col = [], None
    for ln in text.splitlines():
        if not ln.lstrip().startswith("|"):
            col = None
            continue
        cells = [c.strip().strip("*") for c in ln.strip().strip("|").split("|")]
        head = next((i for i, c in enumerate(cells) if re.fullmatch(r"(?i)per ?cent|%", c)), None)
        if head is not None:
            col = head
        elif col is not None and col < len(cells) and re.fullmatch(r"\d{1,3}(\.\d+)? ?%?", cells[col]):
            what = " ".join(c for i, c in enumerate(cells) if i < 2 or i < col)
            if (not rows or re.search(rows, what)) and not (but and re.search(but, what)):
                out.append(float(cells[col].rstrip("% ")))
    return out


def kit_side(p: dict) -> dict:
    """{item: {pct, why, at}} from the place's kit work logs; pct None with the reason where a log cannot be used."""
    out = {}
    for k in p.get("kit") or []:
        ref = f"origin/{k['branch']}"
        text = git(KIT, "show", f"{ref}:{k['log']}")
        head = git(KIT, "log", "-1", "--format=%ct", ref)
        last = git(KIT, "log", "-1", "--format=%ct", ref, "--", k["log"])
        if text is None or not head or not last:
            continue
        pcts, behind = log_per_cents(text, k.get("rows"), k.get("not")), (int(head) - int(last)) / 3600
        row = {"at": iso(int(last)), "pushed": iso(int(head)), "pct": None}
        if not pcts:
            row["why"] = "the city kit's work log gives no per cent for it"
        elif behind > LOG_BEHIND_H:
            row["why"] = f"the city kit's work log is {behind:.0f} hours behind the work it describes"
        else:
            row.update(pct=round(sum(pcts) / len(pcts)), why=f"the mean of {len(pcts)} items in the city kit's work log")
        out[k["item"]] = row
    return out


def game(p: dict, main: str = "origin/main", deploys: Path = DEPLOYS) -> dict:
    """What main and the play machine hold, in thirds: the place is on main; an update of the play machine carried it;
    its files have not changed since that update. `stands` in the place's row is a file main has only once the place
    as it is designed now is there (a place made anew over an older one)."""
    stands, folder = p.get("stands") or f"newworld/places/{p['id']}/place.json", f"newworld/places/{p['id']}"
    if git(ROOT, "cat-file", "-e", f"{main}:{stands}") is None:
        return {"pct": 0, "why": "the place as now designed is not on the main branch yet"}
    try:
        row = json.loads([x for x in deploys.read_text().splitlines() if x.strip()][-1])
    except (OSError, ValueError, IndexError):
        return {"pct": None, "why": "no record of an update of the play machine"}
    c = row.get("commit", "")
    if p["id"] not in row.get("places", []) or git(ROOT, "cat-file", "-e", f"{c}:{stands}") is None:
        return {"pct": 33, "why": "on the main branch, not yet on the play machine"}
    logs = [f":(exclude,glob){folder}/{x}" for x in ("**/*.md", "timelog*", "walk-faults.jsonl", "*edits/**", "ledger.jsonl")]
    if git(ROOT, "diff", "--quiet", c, main, "--", folder, *logs) is None:
        return {"pct": 67, "why": f"on the play machine as it was on {row['at'][:10]}; changed since"}
    return {"pct": 100, "why": f"on the play machine as it is now, since {row['at'][:10]}"}


def begun(place: str, roots: list[Path]) -> bool:
    return any((r / "newworld" / "places" / place).is_dir() for r in roots)


def overall(items: dict) -> float | None:
    has = [k for k in WEIGHT if not items.get(k, {}).get("none")]
    known = [k for k in has if items.get(k, {}).get("pct") is not None]
    if not known:
        return None
    return round(sum(WEIGHT[k] * items[k]["pct"] for k in known) / sum(WEIGHT[k] for k in has), 1)


def reading(p: dict, roots: list[Path]) -> dict:
    own, kit = stated(p["id"], roots), kit_side(p)
    items = {}
    for k in WEIGHT:
        s = (own.get("items") or {}).get(k)
        if k == "game":
            items[k] = game(p)
        elif s:
            items[k] = {x: s[x] for x in ("pct", "none", "why", "from", "at") if x in s}
        elif k in kit:
            items[k] = {x: kit[k][x] for x in ("pct", "why", "at")}
        else:
            items[k] = {"pct": None, "why": "nobody has stated it"}
    if not begun(p["id"], roots):
        for k in OWN_FILES:
            if items[k].get("pct") is None and not items[k].get("none"):
                items[k] = {"pct": 0, "why": "not begun: the place has no files of its own in any copy of the project"}
    pushed = max((v["pushed"] for v in kit.values()), default=None)
    return {"id": p["id"], "name": p["name"], "owner": p["owner"], "pct": overall(items), "items": items,
            "stated_at": own.get("at"), "kit_pushed": pushed}


def read_all() -> list[dict]:
    roots = trees()
    return [reading(p, roots) for p in places()]


def load(f: Path | None = None) -> list[dict]:
    f = f or history_file()
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []


def row_of(r: dict, at: str) -> dict:
    return {"at": at, "place": r["id"], "pct": r["pct"],
            "items": {k: ("none" if v.get("none") else v.get("pct")) for k, v in r["items"].items()}}


def collect(now: float, f: Path | None = None, fetch: bool = True) -> tuple[list[dict], int]:
    """Read every place and append one row each; none when the last collect was under MIN_GAP_S ago."""
    f = f or history_file()
    last = max((ts(r["at"]) for r in load(f) if not r.get("stated")), default=0.0)
    if fetch:
        git(KIT, "fetch", "-q", "origin")
        git(ROOT, "fetch", "-q", "origin")
    got = read_all()
    if now - last < MIN_GAP_S:
        return got, 0
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a") as fh:
        fh.write("".join(json.dumps(row_of(r, iso(now))) + "\n" for r in got))
    return got, len(got)


def ago(at: str | None, now: float) -> str:
    return f"{(now - ts(at)) / 3600:.1f} h ago" if at else "never"


def flat(rows: list[dict], known: list[dict], details: dict | None = None, now: float | None = None) -> list[str]:
    """One line for each place under the target whose figure is the same in its last FLAT_ROWS rows, or not known in all."""
    out, now = [], now or time.time()
    for p in known:
        mine = [r for r in rows if r["place"] == p["id"] and not r.get("stated")]
        if len(mine) < FLAT_ROWS:
            continue
        last = mine[-1]
        if len({r["pct"] for r in mine[-FLAT_ROWS:]}) > 1 or (last["pct"] or 0) >= TARGET:
            continue
        n = 0
        for r in reversed(mine):
            if r["pct"] != last["pct"]:
                break
            n += 1
        its = last["items"]
        under = [f"{LABEL[k]} {its[k]}" for k in WEIGHT if isinstance(its.get(k), (int, float)) and its[k] < TARGET]
        unknown = [LABEL[k] for k in WEIGHT if its.get(k) is None]
        d = (details or {}).get(p["id"], {})
        out.append(f"place {p['name']} flat at {'not known' if last['pct'] is None else last['pct']} for {n} rows "
                   f"({(ts(last['at']) - ts(mine[-n]['at'])) / 3600:.1f} h): items under {TARGET}: "
                   f"{', '.join(under) or 'none'}; not known: {', '.join(unknown) or 'none'}; owner {p['owner']}; "
                   f"its agent last stated its items {ago(d.get('stated_at'), now)}"
                   + (f", its kit branch last moved {ago(d.get('kit_pushed'), now)}" if p.get("kit") else "")
                   + ": find out why this tick")
    return out


def thin(pts: list[dict]) -> list[dict]:
    """A run of the same reading is drawn from its two ends."""
    def same(a, b):
        return {k: v for k, v in a.items() if k != "t"} == {k: v for k, v in b.items() if k != "t"}
    return [x for i, x in enumerate(pts) if not (0 < i < len(pts) - 1 and same(pts[i - 1], x) and same(x, pts[i + 1]))]


def board(got: list[dict], rows: list[dict], now: float) -> dict:
    keys = [k for k, _, _ in ITEMS]
    out = []
    for r in got:
        pts = [{"t": x["at"], "pct": x["pct"], **({"stated": x["stated"]} if x.get("stated") else
                                                {"items": [x["items"].get(k) for k in keys]})}
               for x in sorted((x for x in rows if x["place"] == r["id"]), key=lambda x: x["at"])]
        cur = row_of(r, iso(now))
        pts.append({"t": iso(now), "pct": r["pct"], "items": [cur["items"][k] for k in keys]})
        out.append({"id": r["id"], "name": r["name"], "pct": r["pct"], "points": thin(pts),
                    "why": [r["items"][k].get("why", "") for k in keys]})
    return {"as_of": iso(now), "target": TARGET,
            "items": [{"key": k, "label": n, "weight": w} for k, n, w in ITEMS], "places": out}


def write_board(out: Path, got: list[dict] | None = None, now: float | None = None) -> Path:
    now = now or time.time()
    out.mkdir(parents=True, exist_ok=True)
    f, tmp = out / "place-progress.json", out / "place-progress.json.tmp"
    tmp.write_text(json.dumps(board(got if got is not None else read_all(), load(), now), separators=(",", ":")))
    tmp.replace(f)
    return f


def set_items(place: str, words: list[str], by: str, src: str, now: float, root: Path = ROOT) -> dict:
    """Write the items named; the others stay as the newest copy in any worktree has them."""
    if place not in {p["id"] for p in places(root)}:
        raise SystemExit(f"{place} has no row in docs/place-progress/places.json: add one at its end")
    d = stated(place, [root, *(trees() if root == ROOT else [])]) or {"place": place, "items": {}}
    i = 0
    while i < len(words):
        k, eq, v = words[i].partition("=")
        if k not in WEIGHT or k == "game" or not eq or not (v == "none" or v.isdigit() and int(v) <= 100):
            raise SystemExit(f"{words[i]!r}: an item is one of {', '.join(x for x in WEIGHT if x != 'game')}, =0 to 100 or none")
        if i + 1 >= len(words) or not words[i + 1].strip():
            raise SystemExit(f"{k}: give its reason in one line after it")
        d["items"][k] = {**({"none": True} if v == "none" else {"pct": int(v)}), "why": words[i + 1],
                         **({"from": src} if src else {}), "at": iso(now)}
        i += 2
    d["at"], d["by"] = iso(now), by
    f = root / "docs" / "place-progress" / f"{place}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, indent=1) + "\n")
    return d


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=["set", "collect", "board", "flat", "show"])
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--by", default="")
    ap.add_argument("--from", dest="src", default="")
    ap.add_argument("--out", help="the folder of the work page")
    ap.add_argument("--board", action="store_true", help="with collect: write the page's data too")
    a, now = ap.parse_args(argv), time.time()
    if a.verb == "set":
        if len(a.rest) < 3 or not a.by:
            ap.error('set <place> <item>=<per cent> "<why>" ... --by "<agent>"')
        set_items(a.rest[0], a.rest[1:], a.by, a.src, now)
        print(f"docs/place-progress/{a.rest[0]}.json written; the chart reads it from this worktree at once; commit it with your work")
        return 0
    if a.verb == "flat":
        got = read_all()
        lines = flat(load(), places(), {r["id"]: r for r in got}, now)
        print("\n".join(lines) or "no place is flat")
        return 0
    if (a.verb == "board" or a.board) and not a.out:
        ap.error("the page's data needs --out DIR")
    got = None
    if a.verb == "collect":
        got, n = collect(now)
        print(f"{n} rows added to {history_file()}" if n else "no rows added: the last reading is under ten minutes old")
    if a.verb == "board" or a.board:
        print(f"wrote {write_board(Path(a.out).expanduser(), got, now)}")
    if a.verb == "show":
        for r in read_all():
            print(f"{r['name']}: {'not known' if r['pct'] is None else r['pct']}  " + ", ".join(
                f"{k} {'-' if v.get('none') else '?' if v.get('pct') is None else v['pct']}" for k, v in r["items"].items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
