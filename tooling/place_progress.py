#!/usr/bin/env python3
"""Each place's two figures over time: the built place to 90, everything else to 100. The work page's two charts and the
tick's reading.

    python3 tooling/place_progress.py set <place> <item>=<0-100|done|none> "<why>" [<item>=.. "<why>" ...] --by "<agent>"
                                        [--from "<file:line>"]    a place's agent states its items (docs/place-progress/)
                                        [--measured]    a figure measured now that reads word for word as an older one
    python3 tooling/place_progress.py settle <place> ...  this copy's items brought to their newest statements anywhere
    python3 tooling/place_progress.py collect [--board --out DIR]  fetch, add one row a place to the history
    python3 tooling/place_progress.py board --out DIR     write place-progress.json for the page; no row, no fetch
    python3 tooling/place_progress.py flat                what each place owes, which figure has not moved in three rows, and
                                                          each running agent that has stated no figure of its place in 30 minutes
    python3 tooling/place_progress.py cards               each card that is met by places reaching their bar, and what it lacks
    python3 tooling/place_progress.py card <ask> <item> "<what shows it done>" --by "<agent>"
                                                          an item of a card that no figure covers, stated done by its lane
    python3 tooling/place_progress.py show                whether the first full update may go and what is left, then
                                                          each place's two figures and its items now

The two figures (GROUPS), each the plain mean of its items, every item counting the same:
 built  the built place, four items, each scored on its own work alone. The bar is 90, for each; at 90 building stops.
          outside     the buildings seen from outside: walls, roofs, doors, how they stand. Nothing of what is set about them.
          rooms       the built rooms: shell, plan, doors, light. Nothing of how full or how dressed they are.
          furnishing  what is in the rooms: furniture, dressing, loose things.
          dressing    what is in the streets, yards and open spaces: dressing, containers, loose things.
        A building or a room is never scored down for its furnishing or dressing (the owner, chat, 2026-12-25). A place with an
        item under 90 is not at 90, whatever its average says (HELD), and a room at fault holds its furnishing under
        90 (rooms_at_fault): one under Skyrim's of its kind, empty or of a kind nobody has measured (the density table), or
        with an open fault of a walk.
 rest   everything else a place needs: people, routines, talk, services, stock, law, quests, ground, walking, doors, lights,
        sounds, records, the main branch, the play machine. The bar is 100: what the owner asked for is delivered, his rules
        and the checks pass and no gap is known. It is never an agent's idea of perfection or a matter of taste (the owner, chat,
        2026-12-25: "what I mean is 100% of what I asked for is delivered").
The places are docs/place-progress/places.json, one row a place (add new ones at the end: a place's colour is its
position); `owner` in a row is the roles that own the place, and ~/.argonia/state/roles.json, which the lead edits when an
agent is succeeded, says who holds each role now ({role: "<agent type> <agent id>"}); `as_is` in a row, the owner's words that
the place stays as it is: its line stays in the charts, marked so and outside their counts; it owes nothing and holds nothing up, and
what he asked for there is cards. What is
read for each:
 1. docs/place-progress/<place>.json, each item its newest statement in any worktree or on any branch, pushed ones too (a
    cloud session's), so nothing waits to land (stated()): the same words said again are the old statement, and the lane
    check refuses a copy that would put one back over a newer (put_back()). A figure that differs from the one main's own copy gives is shown beside
    main's, with the branch that states it (reading()). It lies in docs/ and not in the place's folder because every file
    there enters the keys that rebuild and recheck a place.
 2. the city kit's work logs, by `git show` on their branches: the mean of the per cents they give, used for the
    outside or the rooms only where the place's agent has stated none, and never from a log its branch has left
    LOG_BEHIND_H hours behind.
 3. what main and the play machine hold (game()).
Beside each figure stands what the files count by themselves (counts()): the rooms as full as Skyrim's of their kind, what
the checks find on main, the walk's open faults. They move with the work, whoever states what.
An item nobody has stated is not known: it is never guessed, it is said by name, and it adds nothing until it is stated,
so a figure never says more than was reported. A figure with nothing known in it is not known (a gap in its line). Outdoor
dressing that nobody has stated yet is left out of the mean, and the place reads under 90 until it is stated.
Conventions: an item called done with no number (`done`) counts as its group's bar, 90 or 100; one not begun counts as
0; `none` is an item the place does not have, left out of the mean. An item of `rest` under 100 says its gap in its reason.
A history row keeps the items and both figures. A row from before the two figures holds fewer items and one figure of all of
them: its two figures are worked out from the items it holds (figures()), and an item it did not keep is left out of them. In a row
from before `dressing`, `furnishing` is as it was stated, and the streets' figure put in `outside` is read as the dressing
it was (STREETS).
"""
from __future__ import annotations

import argparse
import calendar
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgers  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
KIT = Path(os.environ.get("ARGONIA_KIT_REPO", Path.home() / "codex-city-kit-builder"))
GROUPS = {"built": ("The built place", 90), "rest": ("Everything else", 100)}
ITEMS = [("outside", "Buildings outside", "built"), ("rooms", "Buildings inside", "built"),
         ("furnishing", "Furnishing and dressing of the rooms", "built"), ("dressing", "Dressing of streets and open spaces", "built"),
         ("people", "People", "rest"), ("routines", "Routines and beds", "rest"), ("talk", "Dialogue", "rest"),
         ("services", "Services", "rest"), ("stock", "Stock and who owns it", "rest"), ("law", "Law and guards", "rest"),
         ("quests", "Quest people, things and spots", "rest"), ("ground", "Ground and roads", "rest"),
         ("build", "Walking mesh and built checks", "rest"), ("doors", "Doors paired", "rest"), ("lights", "Lights", "rest"),
         ("life", "Sounds and small life", "rest"), ("records", "Records and promises", "rest"),
         ("main", "On the main branch", "rest"), ("machine", "On the play machine", "rest")]
LABEL = {k: n for k, n, _ in ITEMS}
GROUP = {k: g for k, _, g in ITEMS}
BAR = {k: GROUPS[g][1] for k, g in GROUP.items()}
MEASURED = ("main", "machine")               # read from main and the play machine's record, never stated
OLD_GAME = {0: (0, 0), 33: (100, 0), 67: (100, 50), 100: (100, 100)}   # an old row's one item: main, machine
STREETS = {("gideon", 48): 90, ("thorn", 53): 92}      # a row's `outside` that was its streets' dressing: its buildings' own figure
OWN_FILES = tuple(k for k in GROUP if k not in ("outside", "rooms", "records", *MEASURED))
LOG_BEHIND_H = 3
FLAT_ROWS = 3
COUNT_BACK_S = 6 * 3600      # a count is shown beside what it was this long before
MIN_GAP_S = 10 * 60          # two collects closer than this are one reading, so three rows are about an hour
DEPLOYS = STATE / "places-deploys.jsonl"
ROLES = STATE / "roles.json"
MAIN = "origin/main"
MOVED_S = 3600               # a branch that changed a place this lately has something to state
STATE_S = 1800               # an agent at work on a place states its figures this often, moved or not (the owner, 2026-12-25)
TRANSCRIPTS = Path.home() / ".claude" / "projects"
QUIET_H = 1.0                # an agent's stored context lasts an hour (agent_idle.py): past it a successor takes the role


def git(repo: Path, *a: str, timeout: float = 60) -> str | None:
    try:
        r = subprocess.run(["git", "--no-optional-locks", "-C", str(repo), *a], capture_output=True, text=True, timeout=timeout)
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


def worked(known: list[dict]) -> list[dict]:
    """The places that owe their bars: all but those the owner leaves as they are (`as_is`)."""
    return [p for p in known if not p.get("as_is")]


def roles() -> dict:
    """{role: the agent that holds it today}: the one file the lead edits when an agent of a role is succeeded."""
    try:
        return json.loads(ROLES.read_text())
    except (OSError, ValueError):
        return {}


def running(held: str) -> str | None:
    """The id of the agent a role holds, unless it has returned: the lead writes "returned ..." over it, or its own last act was
    its hand-back. One that returned is never woken with a line: that reads its whole context again to answer "unchanged"."""
    m = re.search(r"\ba[0-9a-f]{16}\b", held or "")
    return None if not m or held.startswith("returned") or handed_back(m.group()) else m.group()


def handed_back(agent: str) -> bool:
    """Whether the last thing an agent of this machine did was to hand its work back."""
    f = max(TRANSCRIPTS.glob(f"*/*/subagents/agent-{agent}.jsonl"), key=lambda f: f.stat().st_mtime, default=None)
    if f is None:
        return False
    with f.open("rb") as fh:
        fh.seek(max(0, f.stat().st_size - 200_000))
        tail = fh.read().decode("utf-8", "replace").splitlines()
    for ln in reversed(tail):
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        said = (r.get("message") or {}).get("content") if isinstance(r, dict) and r.get("type") == "assistant" else None
        if isinstance(said, list):
            return any(c.get("type") == "tool_use" and c.get("name") == "SubagentHandback" for c in said if isinstance(c, dict))
    return False


def last_wrote(agent: str) -> float | None:
    """When an agent of this machine last wrote to its transcript; None when it has none here."""
    got = [f.stat().st_mtime for f in TRANSCRIPTS.glob(f"*/*/subagents/agent-{agent}.jsonl")]
    return max(got, default=None)


def owner_words(names: list[str], now: float | None = None) -> str:
    """A place's roles, each with who holds it now; one that nobody holds, or whose agent has gone quiet, says so."""
    held, out = roles(), []
    for n in names:
        who = held.get(n)
        if not who:
            out.append(f"{n} (nobody: set it in {ROLES})")
            continue
        m = re.search(r"\ba[0-9a-f]{16}\b", who)
        if m and not running(who):
            out.append(f"{n} (its agent has returned: the lead's, never a message to {m.group()})")
            continue
        at = last_wrote(m.group()) if m else None
        quiet = ((now or time.time()) - at) / 3600 if at else 0.0
        out.append(who if who == n else f"{n} ({who}" + (f", quiet {quiet:.1f} h: a successor goes in {ROLES}" if quiet > QUIET_H else "") + ")")
    return ", ".join(out)


def trees() -> list[Path]:
    out = git(ROOT, "worktree", "list", "--porcelain") or ""
    return [Path(x[9:]) for x in out.splitlines() if x.startswith("worktree ")] or [ROOT]


def copies(place: str, roots: list[Path]) -> list[dict]:
    """The place's own file in each worktree that has one."""
    out = []
    for r in dict.fromkeys(roots):
        try:
            out.append(json.loads((r / "docs" / "place-progress" / f"{place}.json").read_text()))
        except (OSError, ValueError):
            continue
    return out


def stated(place: str, roots: list[Path], more: list[dict] = ()) -> dict:
    """The place's own file, each item as its newest statement has it, whichever copy holds that: two agents on two branches state side by side.
    A statement's hour is when it was first said (a figure said again word for word, by whoever states a whole file, is the old
    statement still and never outdoes one made since), and `at` is when it was last said."""
    every = [*copies(place, roots), *more]
    best: dict = max(every, key=lambda d: d.get("at", ""), default={})
    items: dict = {}
    for k in dict.fromkeys(k for d in every for k in d.get("items") or {}):
        said: dict = {}
        for d in every:
            if k in (d.get("items") or {}):
                said.setdefault(ledgers.said(d["items"][k]), []).append(d["items"][k])
        # what a copy with no hour of its own says is as old as anybody can tell: it never goes over what was said again after it. (The first
        # copy to say it may be gone with its worktree: Hist-Deek Fen's streets fell from 100 to an old 0 when one was cleared away.)
        dated = max((v.get("at", "") for vs in said.values() for v in vs if v.get("since")), default="")
        said = {w: vs for w, vs in said.items() if any(v.get("since") for v in vs) or min(v.get("at", "") for v in vs) > dated} or said
        # an hour of its own (`since`) is when it was measured; a copy without one said it when the first copy did
        first = {w: max((v["since"] for v in vs if v.get("since")), default="") or min(v.get("at", "") for v in vs) for w, vs in said.items()}
        w = max(said, key=lambda w: (first[w], max(v.get("at", "") for v in said[w])))
        items[k] = {**max(said[w], key=lambda v: v.get("at", "")), "since": first[w]}
    return {**best, "items": items} if best else {}


def told_before(ids: list[str], repo: Path = ROOT, days: float = 3, now: float | None = None) -> dict[str, list[dict]]:
    """{place: every copy of its file that a commit of the last days gave it, on any branch}: what tells a statement from the
    same words said again."""
    since = int((now or time.time()) - days * 86400)
    log = git(repo, "log", "--branches", "--remotes=origin", f"--since={since}", "--no-renames", "--raw", "--no-abbrev", "--format=", "--",
              *(f"docs/place-progress/{i}.json" for i in ids), timeout=120) or ""
    blobs = list(dict.fromkeys((x.split()[3], Path(x.split("\t")[-1]).stem) for x in log.splitlines() if x.startswith(":") and set(x.split()[3]) != {"0"}))
    out: dict[str, list[dict]] = {}
    for (_, i), d in zip(blobs, blob_texts([b for b, _ in blobs], repo)):
        if d is not None:
            out.setdefault(i, []).append(d)
    return out


def blob_texts(names: list[str], repo: Path = ROOT) -> list[dict | None]:
    """Each named blob (its hash, or ref:path) read as JSON, None where there is none."""
    try:
        got = subprocess.run(["git", "-C", str(repo), "cat-file", "--batch"], capture_output=True, timeout=120, input="".join(n + "\n" for n in names).encode()).stdout
    except (OSError, subprocess.SubprocessError):
        return [None] * len(names)
    out, at = [], 0
    for _ in names:
        end = got.find(b"\n", at)
        head, at = (got[at:end].split() if end >= 0 else []), end + 1
        d = None
        if len(head) == 3 and head[1] == b"blob":
            body, at = got[at:at + int(head[2])], at + int(head[2]) + 1
            try:
                d = json.loads(body)
            except ValueError:
                pass
        out.append(d)
    return out


def everywhere(place: str, root: Path = ROOT) -> dict:
    """The place's file as its newest statements have it, over every copy there is and was; a tree apart (a test's) by itself."""
    if root != ROOT:
        return stated(place, [root])
    return stated(place, [root, *trees()], [*branch_copies([place]).get(place, {}).values(), *told_before([place]).get(place, [])])


def put_back(paths: list[str], base: str = MAIN, root: Path = ROOT) -> list[str]:
    """A line for each item that these files would lower on `base` without having stated it: the figure an older statement gave, over a newer one."""
    out = []
    for p in (x for x in paths if re.fullmatch(r"docs/place-progress/[^/]+\.json", x) and not x.endswith("/places.json")):
        try:
            here, was = json.loads((root / p).read_text()).get("items") or {}, json.loads(git(root, "show", f"{base}:{p}") or "{}").get("items") or {}
        except (OSError, ValueError):
            continue
        low = [k for k, v in was.items() if not v.get("none") and k in here and not here[k].get("none") and here[k]["pct"] < v["pct"]]
        best = (everywhere(Path(p).stem, root).get("items") or {}) if low and root == ROOT else was
        out += [f"{Path(p).stem}: {k} would go from {was[k]['pct']} to {here[k]['pct']}, which nobody measured since: \"{here[k]['why'][:90]}\" is an older "
                f"statement than \"{best[k]['why'][:90]}\"; run python3 tooling/place_progress.py settle {Path(p).stem} and commit it, or, "
                "where it was measured anew, state it with --measured" for k in low if ledgers.said(here[k]) != ledgers.said(best[k])]
    return out


def branch_copies(ids: list[str], repo: Path = ROOT, days: float = 14, now: float | None = None) -> dict[str, dict[str, dict]]:
    """{place: {branch: its copy there}} over every branch of the last days, local and pushed, main's (MAIN) first."""
    since = (now or time.time()) - days * 86400
    refs = [MAIN] + [n for n, _, t in (x.partition(" ") for x in (git(repo, "for-each-ref", "--sort=-committerdate",
            "--format=%(refname:short) %(committerdate:unix)", "refs/heads", "refs/remotes/origin") or "").splitlines())
            if n not in (MAIN, "origin", "origin/HEAD") and float(t or 0) >= since]
    asked, out = [(r, i) for r in refs for i in ids], {}
    for (r, i), d in zip(asked, blob_texts([f"{r}:docs/place-progress/{i}.json" for r, i in asked], repo)):
        if d is not None:
            out.setdefault(i, {})[r] = d
    return out


PAPER = ("rulings.jsonl", "promises.jsonl", "STATE.md", "design.md")   # what is said of a place: nothing of it is built, so no figure moves


def moving(now: float, repo: Path = ROOT) -> dict[str, tuple[float, list[str]]]:
    """{branch: (its last commit to a place's files in the last hour, those places)}: work not on main yet by the branch that
    has it, and what reached main in the hour as main's."""
    out: dict[str, tuple[float, list[str]]] = {}
    for refs in ([MAIN], ["--branches", "--remotes=origin", "--not", MAIN]):
        t, ref = 0.0, ""
        for ln in (git(repo, "log", f"--since={int(now - MOVED_S)}", "--format=@%ct %S", "--name-only", *refs, "--", "newworld/places",
                       timeout=120) or "").splitlines():
            if ln.startswith("@"):
                s, _, ref = ln[1:].partition(" ")
                t, ref = float(s), re.sub(r"^refs/(heads|remotes/origin)/", "", ref).removeprefix("origin/")
            elif ln.count("/") > 2 and ln.rsplit("/", 1)[1] not in PAPER:
                was, ids = out.get(ref, (0.0, []))
                out[ref] = (max(was, t), ids if ln.split("/")[2] in ids else [*ids, ln.split("/")[2]])
    return out


def quiet(r: dict, now: float) -> bool:
    """Whether a place still short of a bar its agent can move has had no figure stated in STATE_S."""
    its = plain(r["items"])
    short = any(v is None or v != "none" and v < BAR[k] for k, v in its.items() if k not in MEASURED)
    return short and not (r.get("stated_at") and ts(r["stated_at"]) >= now - STATE_S)


def behind_items(its: dict) -> list[str]:
    """The items short of their bar whose figure was given over STATE_S before the place's newest: a line whose hour is old beside new ones."""
    new = max((v["at"] for v in its.values() if v.get("at")), default=None)
    return [k for k, v in its.items() if k in GROUP and k not in MEASURED and v.get("at") and not v.get("none") and (v.get("pct") or 0) < BAR[k] and ts(v["at"]) < ts(new) - STATE_S]


def silent(got: list[dict], known: list[dict], now: float) -> list[str]:
    """A line for each running agent that owns places (the first of a place's roles) and stated nothing of them in STATE_S,
    whether they moved or not: a still figure and a silent agent look the same on the owner's chart. One that has returned is not asked."""
    by, held, late = {r["id"]: r for r in got}, roles(), {}
    for p in worked(known):
        who = held.get(p["owner"][0], "")
        a = running(who)
        if a and p["id"] in by and quiet(by[p["id"]], now) and now - (last_wrote(a) or 0.0) < STATE_S:
            late.setdefault(who, []).append(by[p["id"]]["name"])
    return [f"unstated: {who} is at work and stated no figure of {', '.join(names)} in {STATE_S // 60} minutes: tell it to measure each item now, "
            "as the share done of its own count, and state it: python3 tooling/place_progress.py set (the same figure where it stands)"
            for who, names in sorted(late.items())]


def unstated(got: list[dict], branches: dict[str, tuple[float, list[str]]], known: list[dict], now: float,
             homes: dict[str, str] | None = None) -> list[str]:
    """A line for each branch that changed places in the hour while no figure of theirs was stated in it."""
    by, own, out = {r["id"]: r for r in got}, {p["id"]: p for p in worked(known)}, []
    for b, (t, ids) in sorted(branches.items()):
        late = [i for i in ids if i in by and i in own and not (by[i].get("stated_at") and ts(by[i]["stated_at"]) >= now - MOVED_S)]
        if late:
            who = (homes or {}).get(b) or "; ".join(dict.fromkeys(owner_words(own[i]["owner"], now) for i in late))
            out.append(f"unstated: {b}: it changed {', '.join(by[i]['name'] for i in late)} in the last hour and no figure was stated: tell "
                       f"{who} to state now what moved, and each time one does: python3 tooling/place_progress.py set "
                       "(the same figure where it stands)")
    return out


def homes() -> dict[str, str]:
    """{branch: the agent whose own worktree it is}, where the worktree's name says so and it has not returned."""
    out, tree = {}, ""
    for ln in (git(ROOT, "worktree", "list", "--porcelain") or "").splitlines():
        if ln.startswith("worktree "):
            tree = Path(ln[9:]).name
        elif ln.startswith("branch ") and (m := re.fullmatch(r"agent-(a[0-9a-f]{16})", tree)) and running(m[1]):
            out[ln[7:].removeprefix("refs/heads/")] = m[1]
    return out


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
    """{main, machine}: whether main, which the game files are made from, holds the place, and whether the play machine
    does (50 when it holds the place as it was before main last changed it). `stands` in the place's row is a file main
    has only once the place as it is designed now is there (a place made anew over an older one)."""
    stands, folder = p.get("stands") or f"newworld/places/{p['id']}/place.json", f"newworld/places/{p['id']}"
    if git(ROOT, "cat-file", "-e", f"{main}:{stands}") is None:
        no = "the place as now designed is not on the main branch yet"
        return {"main": {"pct": 0, "why": no}, "machine": {"pct": 0, "why": no}}
    on = {"pct": 100, "why": "on the main branch: the next update's game files are made from it"}
    try:
        row = json.loads([x for x in deploys.read_text().splitlines() if x.strip()][-1])
    except (OSError, ValueError, IndexError):
        return {"main": on, "machine": {"pct": None, "why": "no record of an update of the play machine"}}
    c = row.get("commit", "")
    if p["id"] not in row.get("places", []) or git(ROOT, "cat-file", "-e", f"{c}:{stands}") is None:
        return {"main": on, "machine": {"pct": 0, "why": "not on the play machine yet"}}
    logs = [f":(exclude,glob){folder}/{x}" for x in ("**/*.md", "timelog*", "walk-faults.jsonl", "*edits/**", "ledger.jsonl")]
    if git(ROOT, "diff", "--quiet", c, main, "--", folder, *logs) is None:
        return {"main": on, "machine": {"pct": 50, "why": f"on the play machine as it was on {row['at'][:10]}; changed since"}}
    return {"main": on, "machine": {"pct": 100, "why": f"on the play machine as it is now, since {row['at'][:10]}"}}


def begun(place: str, roots: list[Path]) -> bool:
    return any((r / "newworld" / "places" / place).is_dir() for r in roots)


def row_items(row: dict) -> dict:
    """A history row's items as the items are now. A row from before the two figures kept one item for main and the play
    machine; what it did not keep at all is not in the answer."""
    its = dict(row.get("items") or {})
    if "game" in its:
        g = its.pop("game")
        its["main"], its["machine"] = OLD_GAME.get(g, (None, None))
    if "dressing" not in its and (row.get("place"), its.get("outside")) in STREETS:
        its["outside"], its["dressing"] = STREETS[row["place"], its["outside"]], its["outside"]
    return {k: its[k] for k in GROUP if k in its}


def figures(its: dict) -> dict:
    """{built, rest} of a row's items ({item: per cent, "none" or None}): the mean over the items the place has, one not
    known adding nothing; None where nothing of the group is known. Dressing not known is left out of the built mean."""
    out = {}
    for g in GROUPS:
        has = [v for k, v in its.items() if GROUP[k] == g and v != "none" and (k, v) != ("dressing", None)]
        known = [v for v in has if v is not None]
        out[g] = round(sum(known) / len(has), 1) if known else None
    if out["built"] is not None and any(GROUP[k] == "built" and v != "none" and (v or 0) < BAR[k] for k, v in its.items()):
        out["built"] = min(out["built"], HELD)     # one item short of the bar, or not known: the place is, whatever the mean says
    return out


COUNTED = re.compile(r"\d+ of \d+ (rooms at Skyrim's figure for their kind)")


def last_count(own: dict, place: str, state: Path | None = None) -> dict:
    """A place's stated items, its furnishing brought to the density table's reading where that is the newer and the figure stated
    is the table's own count (furnish.py states it as each count ends; rooms measured after it are in the table alone)."""
    f, v = (state or STATE) / f"furnish-density-{place}.json", (own.get("items") or {}).get("furnishing") or {}
    m = COUNTED.fullmatch(v.get("why") or "")
    if not m or not f.exists() or iso(f.stat().st_mtime) <= ledgers.since(v):
        return own
    try:
        rooms = json.loads(f.read_text())
    except ValueError:
        return own
    if not rooms or any("under" not in r for r in rooms.values()):
        return own
    ok, at = sum(not (r["under"] or r.get("empty")) for r in rooms.values()), iso(f.stat().st_mtime)
    return {**own, "items": {**own["items"], "furnishing": {**v, "pct": int(100 * ok / len(rooms)), "why": f"{ok} of {len(rooms)} {m[1]}", "at": at, "since": at}}}


def reading(p: dict, roots: list[Path], branches: dict[str, dict] | None = None, before: list[dict] = ()) -> dict:
    """One place now. `on_main`: the two figures main's own copy gives; `ahead`: {figure: the branches whose newer statement
    makes it differ from main's}, empty where main says the same."""
    branches = branches or {}
    kit, held, not_begun = kit_side(p), game(p), not begun(p["id"], roots)
    own = last_count(stated(p["id"], roots, [*branches.values(), *before]), p["id"])
    faults = rooms_at_fault(p["id"], since=ledgers.since((own.get("items") or {}).get("furnishing") or {}))
    table = STATE / f"furnish-density-{p['id']}.json"
    read_at = iso(table.stat().st_mtime) if table.exists() else ""
    items = items_of(own, kit, held, not_begun, faults, read_at)
    pushed = max((v["pushed"] for v in kit.values()), default=None)
    got = {"id": p["id"], "name": p["name"], "owner": owner_words(p["owner"]), "as_is": bool(p.get("as_is")), "items": items, **figures(plain(items)),
           "stated_at": max((v["at"] for v in items.values() if v.get("at")), default=None), "kit_pushed": pushed,
           "on_main": None, "ahead": {}}
    if MAIN in branches:
        base = items_of(branches[MAIN], kit, held, not_begun, faults, read_at)
        got["on_main"], got["main_items"] = figures(plain(base)), plain(base)
        for g in GROUPS:
            if got["on_main"][g] == got[g]:
                continue
            new = {k: items[k] for k in GROUP if GROUP[k] == g and items[k] != base[k]}
            by = [b for b, d in branches.items() if b != MAIN and any(
                ledgers.said((d.get("items") or {}).get(k, {})) == ledgers.said(v) for k, v in new.items())]
            got["ahead"][g] = by[:2] or ["a working copy with nothing committed yet"]
    return got


HELD = 89                    # the most the built place reads while an item of it is short, and its furnishing while a room is at fault


def rooms_at_fault(place: str, root: Path = ROOT, state: Path | None = None, since: str = "") -> dict[str, str]:
    """{room: what is wrong}: from the density table's last reading (tools/places/placing/density.py, `under` of each room)
    and the walk's faults still open whose spot is indoors. A reading older than the figure stated (`since`) says how the rooms were
    before it, and holds nothing down."""
    out, f = {}, (state or STATE) / f"furnish-density-{place}.json"
    try:
        got = json.loads(f.read_text()) if iso(f.stat().st_mtime) >= since else {}
    except (OSError, ValueError):
        got = {}
    for room, r in got.items():
        if r.get("empty") or r.get("under"):
            out[room] = "empty" if r.get("empty") else r["under"] if isinstance(r["under"], str) else ", ".join(r["under"])
    f = root / "newworld" / "places" / place / "walk-faults.jsonl"
    for r in map(json.loads, filter(str.strip, f.read_text().splitlines() if f.exists() else [])):
        spot = r.get("spot") or {}
        if r.get("state") in ("open", "reopened") and spot.get("cell") and not spot.get("worldspace"):
            room = re.sub(r"^ANP_| [0-9A-F]{8}$", "", spot["cell"])
            out[room] = "; ".join(x for x in (out.get(room), f"walk fault {r['id']}") if x)
    return out


def rooms_owed(place: str, root: Path, table: dict, read_at: float) -> list[str]:
    """The rooms of this copy whose figures in the density table are of other rows than stand here now: those this copy changed itself, and
    those main changed after they were read. A copy behind main, or one beside the lane that is changing a room, never reads it over."""
    folder, out = f"newworld/places/{place}/spaces", []
    base = (git(root, "merge-base", "HEAD", MAIN) or "").strip()
    mine = set((git(root, "diff", "--name-only", base, "--", folder) or "").split()) if base else set()
    behind = set((git(root, "diff", "--name-only", MAIN, "--", folder) or "").split()) - mine
    for f in sorted((root / folder).glob("*/refs.jsonl")):
        room, at = f.parent.name, f"{folder}/{f.parent.name}/refs.jsonl"
        was = table.get(room)
        if room == "exterior" or at in behind or was and was.get("key") == hashlib.sha1(f.read_bytes()).hexdigest()[:16]:
            continue
        if was is None or at in mine or float(git(root, "log", "-1", "--format=%ct", MAIN, "--", at) or 0) > was.get("read", read_at):
            out.append(room)
    return out


def recount(place: str, root: Path = ROOT, state: Path | None = None) -> str:
    """The density table brought to the rooms as they stand, as `furnishing` is stated: the rooms that changed are read again (seconds each,
    nothing is placed), and a table whose rooms all stand is marked read now."""
    f, py = (state or STATE) / f"furnish-density-{place}.json", Path.home() / ".argonia/venv/bin/python"
    heavy = Path.home() / ".argonia/bin/heavy"
    try:
        table, at = json.loads(f.read_text()), f.stat().st_mtime
    except (OSError, ValueError):
        table, at = {}, 0.0
    owed = rooms_owed(place, root, table, at)
    if owed:
        if not py.exists() or not heavy.exists():
            return f"{len(owed)} rooms changed since they were read against Skyrim's; this machine cannot read them"
        r = subprocess.run([str(heavy), str(py), "-m", "tools.places.placing.density", place, "--rooms", ",".join(owed)], cwd=root, capture_output=True, text=True)
        if r.returncode not in (0, 1) or "Furnished:" not in r.stdout:
            return f"the rooms could not be read against Skyrim's: {(r.stderr.strip().splitlines() or ['no word'])[-1][:200]}"
    elif not table:
        return ""
    os.utime(f)
    n = counts(place, root, state)["rooms"]
    return f"{n[0]} of {n[1]} rooms as full as Skyrim's of their kind, {len(owed)} of them read again"


def counts(place: str, root: Path = ROOT, state: Path | None = None, mains: list[str] | None = None) -> dict:
    """{rooms: [as full as Skyrim's of their kind, of how many measured, when], main: the checks' findings on main, walk: the
    walk's faults still open}, each only where a file gives it."""
    state, out = state or STATE, {}
    f = state / f"furnish-density-{place}.json"
    try:
        rooms = json.loads(f.read_text())
        if any("under" not in r for r in rooms.values()):      # measured before the table kept its verdict: judged now
            sys.path.insert(0, str(root))
            from tools.places.placing import density
            density.table(place, rooms, {})
        if rooms:
            out["rooms"] = [sum(not (r.get("under") or r.get("empty")) for r in rooms.values()), len(rooms), iso(f.stat().st_mtime)]
    except (OSError, ValueError, KeyError, ImportError):
        pass
    if mains is not None:
        out["main"] = sum(int(m[1]) for x in mains if (m := re.match(rf"{re.escape(place)}: (\d+) finding", x)))
    w = root / "newworld" / "places" / place / "walk-faults.jsonl"
    if w.exists():
        out["walk"] = sum(json.loads(x).get("state") in ("open", "reopened") for x in w.read_text().splitlines() if x.strip())
    return out


def live_words(n: dict, was: dict, furnishing: dict | None = None) -> dict[str, list[str]]:
    """The counts in words, by the figure they stand under; `was` is the row of some hours before. The rooms' count stands only beside the
    figure it goes with: one read before `furnishing` was measured says how the rooms were before it, and one more than STATE_S behind its
    last statement is not the place's newest, so neither is shown."""
    f = furnishing or {}
    if "rooms" in n and f.get("at") and not (n["rooms"][2] >= ledgers.since(f) and ts(n["rooms"][2]) >= ts(f["at"]) - STATE_S):
        n = {k: v for k, v in n.items() if k != "rooms"}
    out: dict[str, list[str]] = {g: [] for g in GROUPS}
    if "rooms" in n:
        ok, of, at = n["rooms"]
        old = (was.get("n") or {}).get("rooms")
        out["built"].append(f"{ok} of {of} rooms as full as Skyrim's of their kind, measured {at[8:10]} {time.strftime('%b', time.strptime(at[:10], '%Y-%m-%d'))} {at[11:16]}"
                            + (f" ({old[0]} of {old[1]} at {was['at'][11:16]})" if old and old[:2] != [ok, of] else ""))
    for k, say in (("main", "fault{} the checks find on the main branch"), ("walk", "fault{} from the walk still open")):
        if k in n:
            old = (was.get("n") or {}).get(k)
            out["rest"].append(f"{n[k]} {say.format('' if n[k] == 1 else 's')}" + (f" ({old} at {was['at'][11:16]})" if old not in (None, n[k]) else ""))
    return out


def items_of(own: dict, kit: dict, held: dict, not_begun: bool, faults: dict[str, str] | None = None, read_at: str = "") -> dict:
    items = {}
    for k in GROUP:
        s = (own.get("items") or {}).get(k)
        if k in MEASURED:
            items[k] = held[k]
        elif s:
            items[k] = {x: s[x] for x in ("pct", "none", "why", "from", "at", "since") if x in s}
            if re.fullmatch(r"[a-z]+=\w+", s.get("why", "")):       # the next item's figure taken for this one's reason, by the old command
                items[k]["why"] = "its agent gave no reason"
        elif k in kit:
            items[k] = {x: kit[k][x] for x in ("pct", "why", "at")}
        else:
            items[k] = {"pct": None, "why": "not stated yet"}
    f = items["furnishing"]
    if faults and (f.get("pct") or 0) > HELD:
        some = ", ".join(f"{n} ({w})" for n, w in list(faults.items())[:4]) + (" ..." if len(faults) > 4 else "")
        f["why"] = f"stated {f['pct']}, held under 90: {len(faults)} room{'s' * (len(faults) > 1)} at fault: {some}. {f.get('why', '')}".strip()
        f["pct"] = HELD
        if read_at > f.get("at", ""):          # what holds it was read then
            f["at"] = f["since"] = read_at
    if not_begun:
        for k in OWN_FILES:
            if items[k].get("pct") is None and not items[k].get("none"):
                items[k] = {"pct": 0, "why": "not begun: the place has no files of its own in any copy of the project"}
    return items


def plain(items: dict) -> dict:
    return {k: ("none" if v.get("none") else v.get("pct")) for k, v in items.items()}


def read_all() -> list[dict]:
    roots, known = trees(), places()
    on, before = branch_copies([p["id"] for p in known]), told_before([p["id"] for p in known])
    try:
        sys.path.insert(0, str(ROOT))
        from tools.places import lanecheck
        mains = lanecheck.mains_owed()
    except Exception as e:  # noqa: BLE001 - the counts stand beside the figures, which never wait on them
        print(f"place progress: main's findings not counted ({type(e).__name__}: {e})", file=sys.stderr)
        mains = None
    return [{**reading(p, roots, on.get(p["id"]), before.get(p["id"], [])), "n": counts(p["id"], mains=mains)} for p in known]


def load(f: Path | None = None) -> list[dict]:
    f = f or history_file()
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []


def row_of(r: dict, at: str) -> dict:
    its = plain(r["items"])
    return {"at": at, "place": r["id"], **figures(its), "items": its, **({"on_main": r["on_main"]} if r.get("ahead") else {}),
            **({"n": r["n"]} if r.get("n") else {}), **({"said": r["stated_at"]} if r.get("stated_at") else {})}


def news(old: list[dict], new: list[dict]) -> list[dict]:
    """The rows worth writing: a place's reading the same as its last FLAT_ROWS rows says nothing they don't (the file came to
    1 MB in ten days, over the no-assets guard's limit, 2027-01-02). The chart draws the present reading by itself."""
    def what(r):
        return {k: v for k, v in r.items() if k != "at"}
    runs, out = {}, []
    for r in old:
        runs.setdefault(r["place"], []).append(what(r))
    for r in new:
        mine = runs.setdefault(r["place"], [])
        if len(mine) < FLAT_ROWS or any(x != what(r) for x in mine[-FLAT_ROWS:]):
            out.append(r)
            mine.append(what(r))
    return out


def collect(now: float, f: Path | None = None, fetch: bool = True) -> tuple[list[dict], int]:
    """Read every place and append a row for each that `news` has one for; none when the last row is under MIN_GAP_S old."""
    f = f or history_file()
    old = load(f)
    last = max((ts(r["at"]) for r in old if not r.get("stated")), default=0.0)
    if fetch:
        git(KIT, "fetch", "-q", "origin")
        git(ROOT, "fetch", "-q", "origin")
    got = read_all()
    if now - last < MIN_GAP_S:
        return got, 0
    f.parent.mkdir(parents=True, exist_ok=True)
    add = news(old, [row_of(r, iso(now)) for r in got])
    with f.open("a") as fh:
        fh.write("".join(json.dumps(r) + "\n" for r in add))
    return got, len(add)


def ago(at: str | None, now: float) -> str:
    return f"{(now - ts(at)) / 3600:.1f} h ago" if at else "never"


def under(its: dict, group: str) -> tuple[list[str], list[str]]:
    """The items of a group short of its bar, with their figures, and those not known, by name."""
    mine = [k for k in GROUP if GROUP[k] == group]
    return ([f"{LABEL[k]} {its[k]}" for k in mine if isinstance(its.get(k), (int, float)) and its[k] < BAR[k]],
            [LABEL[k] for k in mine if its.get(k) is None])


def still_for(mine: list[dict], group: str) -> int:
    """How many of the last rows give the same figure for the group."""
    figs, n = [figures(row_items(r))[group] for r in mine], 0
    for v in reversed(figs):
        if v != figs[-1]:
            break
        n += 1
    return n


def flat(rows: list[dict], known: list[dict], details: dict | None = None, now: float | None = None) -> list[str]:
    """What the tick acts on. The built place: a line only where its figure is under 90 and the same in its last FLAT_ROWS
    rows, or not known in them; at 90 it is left alone, and one under 90 is worked to 90, whichever place it is. Everything else: a line for every place under 100,
    each item short of 100 by name, saying where the figure has not moved."""
    out, now = [], now or time.time()
    for p in worked(known):
        mine = [r for r in rows if r["place"] == p["id"] and not r.get("stated")]
        if not mine:
            continue
        its, d = row_items(mine[-1]), (details or {}).get(p["id"], {})
        fig = figures(its)
        who = (f"; owner {owner_words(p['owner'], now)}; its agent last stated its items {ago(d.get('stated_at'), now)}"
               + (f", its kit branch last moved {ago(d.get('kit_pushed'), now)}" if p.get("kit") else ""))
        ahead = d.get("ahead") or {}
        for g, (name, bar) in GROUPS.items():
            if (fig[g] or 0) >= bar:
                continue
            n = still_for(mine, g)
            if g == "built" and n < FLAT_ROWS:
                continue
            short, unknown = under(its, g)
            hours = (now - ts(mine[-n]["at"])) / 3600          # a reading that repeats is not written again
            out.append(f"place {p['name']}, {name.lower()}: {'not known' if fig[g] is None else fig[g]} of {bar}"
                       + (f", flat for {n} rows ({hours:.1f} h): find out why this tick" if n >= FLAT_ROWS else "")
                       + f"; items under {bar}: {', '.join(short) or 'none'}; not known: {', '.join(unknown) or 'none'}"
                       + (f"; main's own copy says {d['on_main'][g]}, the newer is on {', '.join(ahead[g])}" if g in ahead else "")
                       + who)
    return out


def thin(pts: list[dict]) -> list[dict]:
    """A run of the same reading is drawn from its two ends."""
    def same(a, b):
        return {k: v for k, v in a.items() if k != "t"} == {k: v for k, v in b.items() if k != "t"}
    return [x for i, x in enumerate(pts) if not (0 < i < len(pts) - 1 and same(pts[i - 1], x) and same(x, pts[i + 1]))]


def board(got: list[dict], rows: list[dict], now: float) -> dict:
    """The page's data. A point's item is its per cent, "none", null (not known) or "-" (the row did not keep it). A row
    `stated` (one figure for a whole place from an old note, with no items) has neither figure and is not drawn. A point with
    `s` is the first after its agent stated something, moved or not; `quiet`: nothing stated lately and still short."""
    keys, out = list(GROUP), []
    for r in got:
        mine = sorted((x for x in rows if x["place"] == r["id"] and x.get("items")), key=lambda x: x["at"])
        pts = [{"t": x["at"], **figures(its), "items": [its.get(k, "-") for k in keys],
                **({"m": x["on_main"]} if x.get("on_main") else {})}
               for x, its in ((x, row_items(x)) for x in [*mine, row_of(r, iso(now))])]
        for a, x, q in zip([None, *mine], [*mine, row_of(r, iso(now))], pts):
            if a and a.get("said") and x.get("said", "") > a["said"]:
                q["s"] = 1
        was = next((x for x in reversed(mine) if x.get("n") and ts(x["at"]) <= now - COUNT_BACK_S), next((x for x in mine if x.get("n")), {}))
        out.append({"id": r["id"], "name": r["name"], "live": live_words(r.get("n") or {}, was, r["items"]["furnishing"]), "built": r["built"], "rest": r["rest"], "ahead": r.get("ahead") or {},
                    "said": r.get("stated_at"), "quiet": quiet(r, now) and not r.get("as_is"), "as_is": bool(r.get("as_is")),
                    "points": thin(pts),
                    "why": [r["items"][k].get("why", "") for k in keys], "at": [r["items"][k].get("at") for k in keys],
                    "since": [r["items"][k].get("since") for k in keys]})
    return {"as_of": iso(now), "groups": [{"key": g, "label": n, "bar": b} for g, (n, b) in GROUPS.items()],
            "items": [{"key": k, "label": n, "group": g} for k, n, g in ITEMS], "places": out}


def first_update(got: list[dict], green: set[str], checks: list[str]) -> str:
    """One line: whether the first full update of the play machine may go, and what is left (the lead, 2026-12-25): every place
    has everything else at 100 on main, and the deploy check is green on main as it stands. The built figure does not count: a place
    under 90 follows in the next update. `green`: the checks green on main's files now; `checks`: all of them."""
    left, got = [], [r for r in got if not r.get("as_is")]
    for r in got:
        its = r.get("main_items") or {}
        short = [f"{k} {'not known' if its.get(k) is None else its[k]}" for k in GROUP
                 if GROUP[k] == "rest" and k != "machine" and its.get(k) != "none" and (its.get(k) or 0) < BAR[k]]
        if short:
            left.append(f"{r['name']}: {', '.join(short)}")
    owed = [c for c in checks if c not in green]
    return ("first update: " + ("GO: every place's everything else is at 100 on main and the deploy check is green" if not left and not owed else
            f"not yet: {len(left)} of {len(got)} places short on main ({'; '.join(left) or 'none'}); deploy check "
            + (f"not green on main now: {', '.join(owed)}" if owed else "green")))


def deploy_green() -> tuple[set[str], list[str]]:
    """(the deploy checks green on main's files now, every check there is): tooling/deploy_check.py's record, which counts for
    one tree of files alone."""
    import deploy_check
    try:
        d = json.loads((STATE / "deploy-check.json").read_text())
    except (OSError, ValueError):
        d = {}
    if d.get("tree") != (git(ROOT, "rev-parse", f"{MAIN}^{{tree}}") or "").strip():
        return set(), ["not run on main's files as they stand"]
    return set(d["green"]), [s[0] for s in deploy_check.STAGES]


def write_board(out: Path, got: list[dict] | None = None, now: float | None = None) -> Path:
    now = now or time.time()
    out.mkdir(parents=True, exist_ok=True)
    f, tmp = out / "place-progress.json", out / "place-progress.json.tmp"
    tmp.write_text(json.dumps(board(got if got is not None else read_all(), load(), now), separators=(",", ":")))
    tmp.replace(f)
    return f


def set_items(place: str, words: list[str], by: str, src: str, now: float, root: Path = ROOT, measured: bool = False) -> dict:
    """Write the items named; the others stay as their newest statement anywhere has them. One said word for word as an older
    statement, with a newer one made since, is not a statement: it is left out and said, unless `measured`."""
    if place not in {p["id"] for p in places(root)}:
        raise SystemExit(f"{place} has no row in docs/place-progress/places.json: add one at its end")
    every = [*copies(place, [root, *(trees() if root == ROOT else [])]),
             *([*branch_copies([place]).get(place, {}).values(), *told_before([place]).get(place, [])] if root == ROOT else ())]
    d = stated(place, [], every) or {"place": place, "items": {}}
    i = 0
    while i < len(words):
        k, eq, v = words[i].partition("=")
        if k not in GROUP or k in MEASURED or not eq or not (v in ("none", "done") or v.isdigit() and int(v) <= 100):
            raise SystemExit(f"{words[i]!r}: an item is one of {', '.join(x for x in GROUP if x not in MEASURED)}, "
                             "=0 to 100, done or none")
        if i + 1 >= len(words) or not words[i + 1].strip() or re.match(r"[a-z]+=", words[i + 1]):
            raise SystemExit(f"{k}: give its reason in one line after it")
        new = {**({"none": True} if v == "none" else {"pct": BAR[k] if v == "done" else int(v)}), "why": words[i + 1],
               **({"from": src} if src else {}), "at": iso(now), "since": iso(now)}
        i, was = i + 2, d["items"].get(k)
        if was and not measured and ledgers.said(new) == ledgers.said(was):
            new["since"] = ledgers.since(was)
        elif was and not measured and any(ledgers.said(x["items"][k]) == ledgers.said(new) for x in every if k in (x.get("items") or {})):
            print(f"{k}: left at {'none' if was.get('none') else was['pct']}, stated {ledgers.since(was)} ({was['why'][:100]}): what you say of it is an older "
                  "statement word for word. State only what you measured; one measured now that comes out the same takes --measured")
            continue
        d["items"][k] = new
    d["at"], d["by"] = iso(now), by
    f = root / "docs" / "place-progress" / f"{place}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, indent=1) + "\n")
    return d


def _breaks(check: str, place: str, root: Path) -> list[str] | None:
    """What a check of a place's rooms (CHECKS) finds against it in this copy; None where the place has no programme of rooms.
    `serves`: every room gives the player something. `whose`: a room shows the people or faction it belongs to."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from tools.places import serves, whose
    P = serves.load(place, root / "newworld" / "places")
    if P["rows"] is None:
        return None
    if check == "whose":
        return [*whose.faults(P["rows"], P["refs"], P.get("runner") or {}), *(f"{r['room']} is still owed what shows its owner" for r in P["rows"] if r.get("whose_owed"))]
    return [*serves.faults(place, root / "newworld" / "places"), *serves.owed(P)]


CHECKS = ("serves", "whose")


def cards(root: Path = ROOT, state: Path | None = None) -> dict[str, tuple[str, list[str], list[str]]]:
    """{ask: (what shows it met, what it still lacks, which of that is measured)} for the cards of docs/place-cards.json ({ask:
    {places, items, checks, also, done}}), from this copy's own figures and files alone: each named item of each place at its
    bar, or one the place does not have; each named check (CHECKS) with nothing found; and each thing the ask's words ask for
    beyond both (`also`) stated done with what shows it (state_card). `places` is a list, or "all": every place worked on."""
    f, out = root / "docs" / "place-cards.json", {}
    known = {p["id"]: p for p in places(root)}
    for ask, c in (json.loads(f.read_text()) if f.exists() else {}).items():
        said, lacks = [], []
        for pid in [p["id"] for p in worked(list(known.values()))] if c["places"] == "all" else c["places"]:
            on = {"pct": 100 if (root / (known[pid].get("stands") or f"newworld/places/{pid}/place.json")).exists() else 0}
            its = plain(items_of(stated(pid, [root]), {}, {"main": on, "machine": {"pct": None}}, False, rooms_at_fault(pid, root, state)))
            lacks += [f"{pid} {k} {'not known' if its[k] is None else its[k]} of {BAR[k]}" for k in c["items"]
                      if its[k] != "none" and (its[k] is None or its[k] < BAR[k])]
            if c["items"]:
                said.append(f"{pid} " + " ".join(f"{k} {its[k]}" for k in c["items"]))
            for k in c.get("checks") or []:
                if k not in CHECKS:
                    raise ValueError(f"docs/place-cards.json: {ask}: no check {k!r}")
                bad = _breaks(k, pid, root)
                if bad is None:       # what nobody can judge is not known, never met
                    bad = ["no programme of its rooms (newworld/sources/programmes)"]
                lacks += [f"{pid} {k}: {len(bad)}, {bad[0]}"] if bad else []
                said += [f"{pid} {k} 0"] if bad == [] else []
        measured, done = list(lacks), c.get("done") or {}
        lacks += [f"{k}: {what}" for k, what in c["also"].items() if k not in done]
        out[ask] = ("; ".join(said + [f"{k}: {done[k]['shows']} ({done[k]['by']})" for k in c["also"] if k in done]), lacks, measured)
    return out


def state_card(ask: str, item: str, shows: str, by: str, now: float, root: Path = ROOT) -> None:
    """An item of a card that no figure covers, done: what shows it, who says so."""
    f = root / "docs" / "place-cards.json"
    all_ = json.loads(f.read_text())
    ask = ask.removeprefix("ask:")
    if item not in all_.get(ask, {}).get("also", {}) or not shows.strip() or not by.strip():
        raise SystemExit(f"card <ask> <item> \"<what shows it done>\" --by \"<agent>\": the items of {ask} are "
                         f"{', '.join(all_.get(ask, {}).get('also', {})) or 'none: no such card, or its figures are all of it'}")
    all_[ask].setdefault("done", {})[item] = {"shows": shows.strip(), "by": by.strip(), "at": iso(now)}
    f.write_text(json.dumps(all_, indent=1) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=["set", "collect", "board", "flat", "show", "cards", "card", "settle"])
    ap.add_argument("--measured", action="store_true", help="with set: the figure was measured now, though it reads as an older statement")
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--by", default="")
    ap.add_argument("--from", dest="src", default="")
    ap.add_argument("--out", help="the folder of the work page")
    ap.add_argument("--board", action="store_true", help="with collect: write the page's data too")
    a, now = ap.parse_args(argv), time.time()
    if a.verb == "set":
        if len(a.rest) < 3 or not a.by:
            ap.error('set <place> <item>=<per cent|done|none> "<why>" ... --by "<agent>"')
        if any(w.startswith("furnishing=") for w in a.rest) and (said := recount(a.rest[0])):
            print(said)
        left = behind_items(set_items(a.rest[0], a.rest[1:], a.by, a.src, now, measured=a.measured)["items"])
        if left:
            print(f"short of the bar and not stated in this half hour, so the chart shows their old hour: {', '.join(left)}: measure and state each")
        print(f"docs/place-progress/{a.rest[0]}.json written; the chart reads it from this worktree at once; commit it with your work")
        return 0
    if a.verb == "settle":
        for i in a.rest:
            (ROOT / "docs" / "place-progress" / f"{i}.json").write_text(json.dumps(everywhere(i), indent=1) + "\n")
        print(f"{', '.join(a.rest) or 'no place named'}: each item as its newest statement has it")
        return 0
    if a.verb == "card":
        if len(a.rest) != 3:
            ap.error('card <ask> <item> "<what shows it done>" --by "<agent>"')
        state_card(*a.rest, a.by, now)
        print("docs/place-cards.json written; commit it with your work: the landing marks the card once nothing is lacking")
        return 0
    if a.verb == "cards":
        for ask, (said, lacks, _measured) in cards().items():
            print(f"ask:{ask}: " + (f"lacks {'; '.join(lacks)}" if lacks else f"met: {said}"))
        return 0
    if a.verb == "flat":
        got = read_all()
        lines = flat(load(), places(), {r["id"]: r for r in got}, now)
        lines += silent(got, places(), now) + unstated(got, moving(now), places(), now, homes())
        print("\n".join(lines) or "every place is at its bars: nothing owed")
        print(first_update(got, *deploy_green()))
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
        now_all = read_all()
        print(first_update(now_all, *deploy_green()))
        for r in now_all:
            for g, (name, bar) in GROUPS.items():
                print(f"{r['name']}, {name.lower()}: {'not known' if r[g] is None else r[g]} of {bar}  " + ", ".join(
                    f"{k} {'-' if v == 'none' else '?' if v is None else v}" for k, v in plain(r["items"]).items() if GROUP[k] == g))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
