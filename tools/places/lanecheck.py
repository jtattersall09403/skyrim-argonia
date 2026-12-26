"""`python -m tools.places.lanecheck <place> [--base origin/main]`: the place step of the lane check, and the look a
place agent runs after each hand change. It judges only what this branch changed in the place:

1. the place's rows changed since the merge base (every *.jsonl row by its id; any other place file reaches every
   rule), from this branch's own commit plus the working tree;
2. the draft check's scoped rules those rows reach (tools/places/draft/check.py `scoped`: seat, lights, signs,
   ways, doors, life, glaze, promises, rooms, blocks, stock), in seconds; `floating` (a support chain over the town's meshes, 86 to 784 s
   for Helstrom) is the full draft check's, after landing, or `check_my_place.sh <place> --only floating` by hand;
3. the same rules over the place's files as they stand at the merge base (exported from git, never another tree),
   so each finding is attributed: new at this branch's commit is the lane's own and blocks; one the merge base
   already has is main's, printed apart with the last commit on main that touched the place, written to the
   main's-findings ledger for the owner of that change, and never blocks.

The whole build and every built check of the place run after landing, in the shared test (tooling/ready_build.sh);
`tooling/check_my_place.sh <place> --whole` runs them in a worktree when a lane wants them first.
Exit 0 when the lane's own findings are none.

`--mains`: the ledger's open findings of main's, each judged on main as it stands by the one rule it came from over the one
row it cites, and cleared with the evidence when it is gone (`judge_mains`, run by every tick).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
def _state() -> Path:
    return Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state"))


STATE = _state()
MAINS = "mains-findings.jsonl"
ALL = ("seat", "lights", "signs", "ways", "doors", "life", "glaze", "promises", "rooms", "serves", "cast", "blocks", "kits", "links", "stock", "land")
PROGRAMMES = "newworld/sources/programmes"
STOCK = "stock.json"           # and here a change to its stock source, or to its people source (who holds and sells it)
PROGRAMME = "programme.json"   # the name a change to the place's programme goes by here
# the place files no rule reads (logs, notes, owed lists the built checks read, form ids): they reach nothing
QUIET = re.compile(r"(^|/)(edits|agent-edits)/|timelog.*\.jsonl$|walk-faults\.jsonl$|formids(\.\d+)?\.json$|\.md$|"
                   r"\.sh$|talk-seen\.jsonl$|localmap\.json$")
# which rules a changed file reaches (the first match); a file matched by none reaches every rule
REACH = (
    (re.compile(rf"^{PROGRAMME}$"), {"serves", "cast"}),
    (re.compile(rf"^{STOCK}$|^(stock|useful|spread)_owed\.jsonl$"), {"stock"}),
    (re.compile(r"^spaces/[^/]+/space\.json$"), {"doors", "glaze", "serves", "cast"}),
    (re.compile(r"^spaces/exterior/refs\.jsonl$"), {"seat", "lights", "signs", "ways", "doors", "blocks", "kits", "links", "stock"}),
    (re.compile(r"^spaces/[^/]+/refs\.jsonl$"), {"lights", "signs", "doors", "glaze", "rooms", "cast", "serves", "kits", "links", "stock"}),
    (re.compile(r"^spaces/"), {"doors", "glaze"}),
    (re.compile(r"^kit_blocks\.json$"), {"blocks"}),
    (re.compile(r"^outdoors\.json$"), set()),      # what it placed is judged by its own rows, and its spaces by `bare_streets`
    (re.compile(r"^land\.jsonl$"), {"seat", "signs", "ways", "land"}),
    (re.compile(r"^clear\.jsonl$|^paint\.jsonl$"), {"ways"}),
    (re.compile(r"^paths\.jsonl$|^approaches\.json$"), {"ways", "doors"}),
    (re.compile(r"^people\.jsonl$|^states\.jsonl$|^runner\.json$"), {"life", "promises", "serves", "cast", "stock"}),
    (re.compile(r"^promises\.jsonl$|^quests\.jsonl$"), {"promises"}),
    (re.compile(r"^rulings\.jsonl$|^glaze_owed\.jsonl$"), {"glaze"}),
    (re.compile(r"^signs?_owed\.jsonl$|^scales_owed\.jsonl$|^edges_owed\.jsonl$"), {"signs"}),
    (re.compile(r"^ledger\.jsonl$"), {"seat"}),
)


def git(*a: str, repo: Path = ROOT) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True).stdout


def state_dir() -> Path:
    return STATE


def merge_base(base: str, repo: Path = ROOT) -> str:
    return git("merge-base", "HEAD", base, repo=repo).strip()


def speaks_of(pid: str, mb: str, repo: Path = ROOT) -> bool:
    """Whether a programme this branch changed holds rows of the place (its own, or a city's it was built with)."""
    for f in git("diff", "--name-only", mb, "--", PROGRAMMES, repo=repo).split():
        p = repo / f
        if p.stem == pid or p.exists() and any(r.get("site") == pid for r in json.loads(p.read_text()).get("rooms") or []):
            return True
    return False


def stock_files(pid: str) -> tuple[str, str]:
    return f"newworld/sources/stock/places/{pid}.json", f"newworld/sources/people/{pid}.json"


def changed_files(pid: str, mb: str, repo: Path = ROOT) -> list[str]:
    """The place's files this branch changed since `mb` (its commits and its working tree), relative to the place."""
    pre = f"newworld/places/{pid}/"
    out = set(git("diff", "--name-only", mb, "--", pre, repo=repo).split())
    out |= set(git("ls-files", "--others", "--exclude-standard", "--", pre, repo=repo).split())
    files = sorted(f[len(pre):] for f in out if not QUIET.search(f[len(pre):]))
    if speaks_of(pid, mb, repo):
        files.append(PROGRAMME)
    if git("diff", "--name-only", mb, "--", *stock_files(pid), repo=repo).split() or \
            git("ls-files", "--others", "--exclude-standard", "--", *stock_files(pid), repo=repo).split():
        files.append(STOCK)
    if "place.json" in files and place_keys(pid, mb, repo) <= QUIET_KEYS:
        files.remove("place.json")   # only its bookkeeping moved (the agent saves it has applied)
    return files


QUIET_KEYS = {"agent_saves_applied", "ground"}   # place.json keys no rule reads (ground: the sha seat stamps)


def place_keys(pid: str, mb: str, repo: Path = ROOT) -> set[str]:
    """The top-level keys of place.json this branch changed."""
    p = repo / "newworld/places" / pid / "place.json"
    try:
        old = json.loads(git("show", f"{mb}:newworld/places/{pid}/place.json", repo=repo) or "{}")
        new = json.loads(p.read_text()) if p.exists() else {}
    except ValueError:
        return {"?"}
    return {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}


def rules_reached(files: list[str]) -> set[str]:
    got: set[str] = set()
    for f in files:
        hit = next((r for pat, r in REACH if pat.search(f)), None)
        if hit is None:
            return set(ALL)
        got |= hit
    return got


def _ids(text: str) -> dict[str, str]:
    rows = {}
    for ln in text.splitlines():
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if isinstance(r, dict) and r.get("id") is not None:
            rows[str(r["id"])] = ln
    return rows


def changed_ids(pid: str, mb: str, files: list[str], repo: Path = ROOT) -> set[str]:
    """Every row id of a changed jsonl file that this branch added, removed or rewrote."""
    out: set[str] = set()
    for f in files:
        if not f.endswith(".jsonl"):
            continue
        p = repo / "newworld/places" / pid / f
        old = _ids(git("show", f"{mb}:newworld/places/{pid}/{f}", repo=repo))
        new = _ids(p.read_text()) if p.exists() else {}
        out |= {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}
    return out


LAND_NEAR = 2048.0   # a ref this near a changed ground vertex (its plan reaches it) is judged by the ground rules


def land_targets(text: str) -> dict[tuple[int, int], float]:
    """Each global ground vertex's summed dz under the land rows (as seat.Ground.apply_patches sums them)."""
    out: dict[tuple[int, int], float] = {}
    for ln in text.splitlines():
        try:
            r = json.loads(ln)
            cx, cy = int(r["cell"][0]), int(r["cell"][1])
            for row, col, dz in r["verts"]:
                g = (cx * 32 + int(col), cy * 32 + int(row))
                out[g] = out.get(g, 0.0) + float(dz)
        except (ValueError, KeyError, TypeError):
            continue
    return out


def land_refs(pid: str, mb: str, repo: Path = ROOT) -> set[str]:
    """The exterior refs standing near a ground vertex whose height this branch truly changed: the rows the ground
    rules (seat, signs, ways) judge for a land change, never the whole place."""
    pdir = repo / "newworld/places" / pid
    old = land_targets(git("show", f"{mb}:newworld/places/{pid}/land.jsonl", repo=repo))
    new = land_targets((pdir / "land.jsonl").read_text() if (pdir / "land.jsonl").exists() else "")
    moved = [g for g in old.keys() | new.keys() if abs(old.get(g, 0.0) - new.get(g, 0.0)) > 1e-6]
    if not moved:
        return set()
    import numpy as np
    from scipy.spatial import cKDTree
    tree = cKDTree(np.array(moved, dtype=float) * 128.0)
    out = set()
    for f in (pdir / "spaces/exterior/refs.jsonl",):
        for ln in f.read_text().splitlines() if f.exists() else []:
            try:
                r = json.loads(ln)
                if tree.query(r["pos"][:2], distance_upper_bound=LAND_NEAR)[0] <= LAND_NEAR:
                    out.add(str(r["id"]))
            except (ValueError, KeyError, TypeError, IndexError):
                continue
    return out


def door_spaces(pid: str, mb: str, files: list[str], repo: Path = ROOT) -> set[str]:
    """The spaces whose doors this branch's rows reach: for each changed door row (old or new, of any space) its space
    and the space it leads to. Empty: no door row changed, and the door rules have nothing of this branch's to judge."""
    got: set[str] = set()
    for f in files:
        parts = f.split("/")
        if parts[0] != "spaces" or len(parts) < 3 or not f.endswith("refs.jsonl"):
            if parts[0] == "spaces" and len(parts) >= 3:
                got.add(parts[1])    # a room's other files (its cell, its copy) reach its doors
            continue
        p = repo / "newworld/places" / pid / f
        old = _ids(git("show", f"{mb}:newworld/places/{pid}/{f}", repo=repo))
        new = _ids(p.read_text()) if p.exists() else {}
        for k in old.keys() | new.keys():
            if old.get(k) == new.get(k):
                continue
            for ln in (old.get(k), new.get(k)):
                r = json.loads(ln) if ln else {}
                if r.get("kind") == "door" or r.get("door"):
                    got.add(parts[1])
                    if (r.get("door") or {}).get("to_space"):
                        got.add(r["door"]["to_space"])
    return got


LANDS = ":(glob)newworld/places/*/land.jsonl"    # the ground at a place is every place's changes there summed


def export_base(pid: str, mb: str, dest: Path, repo: Path = ROOT, rule: str = "") -> Path:
    """The place's files at the merge base, from git (the place folder and the shared rulings), under dest; for the land
    rule with every place's land rows, which it sums."""
    for path in (f"newworld/places/{pid}", "newworld/places/rulings.jsonl", PROGRAMMES, "newworld/sources/cast_owed.json",
                 *stock_files(pid), *([LANDS] if rule == "land" else [])):
        blob = subprocess.run(["git", "-C", str(repo), "archive", mb, "--", path], capture_output=True).stdout
        if blob:
            with tarfile.open(fileobj=BytesIO(blob)) as t:
                t.extractall(dest, filter="data")
    return dest / "newworld/places"


def norm(f: str) -> str:
    """A finding compared by its words: its figures (heights, distances, coordinates) moved by a few units between two
    runs are the same finding. A land patch's figures are the vertex it is about: each vertex is a finding of its own."""
    if f.startswith("land patch at"):
        return f.partition(", from")[0]
    return re.sub(r"(?<![\w.])-?\d+(\.\d+)?(?![\w.])", "#", f)


def attribute(head: list[str], base: list[str]) -> tuple[list[str], list[str]]:
    """(the lane's own findings, main's): a finding the merge base already has is main's."""
    had = {norm(f) for f in base}
    return [f for f in head if norm(f) not in had], [f for f in head if norm(f) in had]


def last_main_commit(pid: str, mb: str, repo: Path = ROOT) -> str:
    return git("log", "-1", "--format=%h %an: %s", mb, "--", f"newworld/places/{pid}", repo=repo).strip()


# the code each rule judges by: a rule changed after the place's last commit found what that commit could not have
RULE_SRC = {"land": ["tools/places/kit_land.py"], "seat": ["tools/places/seat.py"], "lights": ["tools/places/draft/hang.py"],
            "signs": ["tools/places/signhang.py"], "ways": ["tools/places/ways.py"], "doors": ["tools/places/draft/doors.py"],
            "life": ["tools/places/life.py"], "glaze": ["tools/places/rulings.py"],
            "promises": ["tools/places/promises.py"], "serves": ["tools/places/serves.py", "tools/places/whose.py"],
            "cast": ["tools/places/built_first.py"], "links": ["tools/places/links.py"], "rooms": ["tools/places/rooms_rest.py"],
            "stock": ["tools/places/stock/rules.py", "newworld/sources/stock/reach.json", "newworld/sources/stock/items.json"]}


def owner_of(rule: str, pid: str, mb: str, repo: Path = ROOT) -> tuple[str, str]:
    """(commit, kind) that owes a finding of main's: the rule's own last commit as a levelling when the rule changed
    after the place last did (a new rule's findings are its lane's to level), else the place's last commit."""
    place = git("log", "-1", "--format=%ct %h %an: %s", mb, "--", f"newworld/places/{pid}", repo=repo).strip()
    src = [f for f in RULE_SRC.get(rule, []) if (repo / f).exists()]
    ruled = git("log", "-1", "--format=%ct %h %an: %s", mb, "--", *src, repo=repo).strip() if src else ""
    if ruled and place and int(ruled.split()[0]) > int(place.split()[0]):
        return ruled.split(" ", 1)[1], "levelling"
    return (place.split(" ", 1)[1] if place else ""), "place"


def open_mains(state: Path | None = None) -> dict[str, list[dict]]:
    """{place: the rows of the main's-findings ledger still open}: written, and neither cured nor closed since."""
    led = (state or STATE) / MAINS
    by: dict[str, list[dict]] = {}
    for ln in led.read_text().splitlines() if led.exists() else []:
        try:
            r = json.loads(ln)
            pid, kind = r["place"], r.get("kind")
            if kind == "close":
                by.pop(pid, None)
            elif kind == "cured":
                by[pid] = [x for x in by.get(pid, []) if norm(x["finding"]) != norm(r["finding"])]
            else:
                by.setdefault(pid, []).append({**r, "finding": r.get("finding", ""), "commit": r.get("commit", "")})
        except (ValueError, KeyError, TypeError):
            continue
    return {p: rs for p, rs in by.items() if rs}


def record_mains(pid: str, found: list[str], commit: str, state: Path | None = None, kind: str = "place",
                 rule: str = "") -> int:
    """main's findings into the ledger, one row a place and finding (a finding already there is not written again);
    the tick readings show them as owed by the owner of that change. Returns how many were new."""
    state = state or STATE
    led = state / MAINS
    seen = {norm(r["finding"]) for r in open_mains(state).get(pid, [])}
    new = [f for f in found if norm(f) not in seen]
    if new:
        state.mkdir(parents=True, exist_ok=True)
        with led.open("a") as fh:
            for f in new:
                fh.write(json.dumps({"place": pid, "finding": f, "commit": commit, "at": time.strftime("%Y-%m-%d %H:%M"),
                                     "card": f"main-red:{pid}", "owed": kind, "rule": rule}) + "\n")
    return len(new)


def mains_owed(state: Path | None = None) -> list[str]:
    """The main's-findings ledger by place: one line a place with its count and the commit that last touched it, owed
    by the owner of that change until its one rule, run over the row it cites on main, no longer finds it (`judge_mains`,
    each tick) or a lane check does not."""
    by = open_mains(state)
    out = []
    for pid, rs in sorted(by.items()):
        groups: dict[tuple, list[dict]] = {}
        for r in rs:
            groups.setdefault((r.get("owed", "place"), r["commit"]), []).append(r)
        for (kind, commit), g in groups.items():
            why = (f"a levelling: its rule changed after {pid} last did" if kind == "levelling"
                   else f"the last commit on main that touched {pid}")
            out.append(f"{pid}: {len(g)} finding(s) of main's, owed by the lane of {commit[:80]} ({why}; "
                       f"first: {g[0]['finding'][:90]})")
    return out


def close_mains(pid: str, state: Path | None = None) -> None:
    state = state or STATE
    with (state / MAINS).open("a") as fh:
        fh.write(json.dumps({"place": pid, "kind": "close", "at": time.strftime("%Y-%m-%d %H:%M")}) + "\n")


def cure_mains(pid: str, judged: set[str], ids: set[str], found: list[str], state: Path | None = None) -> int:
    """main's findings of the place that this lane check judged again and no longer finds are cured: a finding of a rule
    that ran, absent from what it found now, and, for a rule run over the changed rows alone (NARROWED), naming one of
    them. Returns how many."""
    state = state or STATE
    now = {norm(f) for f in found}
    named = re.compile(r"[\w.]+")
    gone = [r for r in open_mains(state).get(pid, []) if norm(r["finding"]) not in now
            and (rule := r.get("rule", rule_of(r["finding"]))) in judged
            and (rule not in NARROWED or ids & set(named.findall(r["finding"])))]
    write_cured(pid, gone, "a lane check of the place ran its rule and no longer finds it", state)
    return len(gone)


def write_cured(pid: str, rows: list[dict], evidence: str, state: Path) -> None:
    if rows:
        with (state / MAINS).open("a") as fh:
            for r in rows:
                fh.write(json.dumps({"place": pid, "kind": "cured", "finding": r["finding"],
                                     "at": time.strftime("%Y-%m-%d %H:%M"), "evidence": evidence}) + "\n")


JUDGED = "mains-judged.json"    # {place: {finding: the inputs its rule last found it on}}: judged again only when one moved
IN_ROOM = re.compile(r"\bin room ([^\s:,]+)")


def one_rule(r: dict) -> str:
    """The one rule a finding of main's came from, "" where no rule alone gives it. The whole check and the build write
    their own name on a row; what they say of the land is the land rule's."""
    rule, f = r.get("rule") or rule_of(r["finding"]), r["finding"]
    if rule == "whole":
        return "land" if f.startswith("land patch at") else rule_of(f)
    if rule == "build":
        return "land" if "VHGT delta" in f else ""
    return rule if rule in ALL or rule == "floating" else ""


def row_ids(pdir: Path) -> set[str]:
    """The id of every row in the place's files that a rule reads. The form ids, the logs and the saved edits still speak
    of a deleted row: a mention there is no row."""
    return {i for f in pdir.rglob("*.jsonl") if not QUIET.search(str(f.relative_to(pdir))) for i in _ids(f.read_text())}


def cited(finding: str, ids: set[str]) -> list[str]:
    return [w for x in re.findall(r"[\w.-]+", finding) if (w := x.strip(".-")) in ids]


def inputs_of(pid: str, rule: str, room: str, ref: str, repo: Path = ROOT) -> str:
    """The content, on `ref`, of what a rule reads for this place: its files, logs and form ids
    apart (for the rooms rule no other room's), the shared sources that reach it, and its code."""
    pre = f"newworld/places/{pid}/"
    also = ["newworld/places/rulings.jsonl", "tools/places/draft/check.py", *RULE_SRC.get(rule, [])]
    lands = [x for x in git("ls-tree", "-r", ref, "--", "newworld/places", repo=repo).splitlines() if x.endswith("/land.jsonl")] if rule == "land" else []
    also += [PROGRAMMES] if rule in ("serves", "cast") else [*stock_files(pid)] if rule == "stock" else []
    got = []
    for ln in git("ls-tree", "-r", ref, "--", pre, *also, repo=repo).splitlines():
        blob, _, f = ln.partition("\t")
        rel = f[len(pre):] if f.startswith(pre) else None
        if rel is None or not QUIET.search(rel) and not (room and rel.startswith("spaces/") and rel.split("/")[1] != room):
            got.append(f"{blob.split()[2]} {f}")
    return hashlib.sha1("\n".join(got + lands).encode()).hexdigest()


def judge_mains(state: Path | None = None, repo: Path = ROOT, ref: str = "origin/main", scoped=None) -> list[str]:
    """Each open finding of main's judged on main as it stands, by the one rule it came from over the one row it cites,
    never by a check of the place: the row is gone from the place files, or the rule no longer says it: cured, with that
    as its evidence. Judged again only when something the rule reads has moved. Returns what it did, a line a finding."""
    state, scoped = state or STATE, scoped or alone
    f = state / JUDGED
    try:
        had = json.loads(f.read_text())
    except (OSError, ValueError):
        had = {}
    out: list[str] = []
    at = git("rev-parse", "--short=10", ref, repo=repo).strip()
    owed = open_mains(state)
    had = {p: {k: v for k, v in rs.items() if k in {norm(r["finding"]) for r in owed.get(p, [])}} for p, rs in had.items() if p in owed}
    for pid, rows in sorted(owed.items()):
        todo = []
        for r in rows:
            m, rule = IN_ROOM.search(r["finding"]), one_rule(r)
            room = m[1] if m and rule == "rooms" else ""
            key = inputs_of(pid, rule, room, ref, repo)
            if had.get(pid, {}).get(norm(r["finding"])) != key:
                todo.append((r, rule, room, key))
        if not todo:
            continue
        with tempfile.TemporaryDirectory(prefix="mains-") as tmp:
            places = export_base(pid, at, Path(tmp) / "now", repo)
            here = row_ids(places / pid)
            then: dict[str, set[str]] = {}
            asked: dict[tuple, list[str]] = {}
            for r, rule, room, key in todo:
                sha = (r["commit"].split() or [""])[0]
                if sha not in then:
                    then[sha] = row_ids(export_base(pid, sha, Path(tmp) / f"then-{len(then)}", repo) / pid) if sha else set()
                ids = cited(r["finding"], here | then[sha])
                why = ""
                if ids and ids[0] not in here:
                    why = f"its row {ids[0]} is gone from {pid}'s files on main at {at}"
                elif rule:
                    words = kw(rule, None, {*ids} or None, {room} if room else None)
                    ask = (rule, json.dumps(words, default=sorted))
                    try:
                        if ask not in asked:
                            asked[ask] = scoped(pid, {rule}, places=places if rule != "land" else
                                                export_base(pid, at, Path(tmp) / "land", repo, rule), **words)
                    except Exception as e:  # noqa: BLE001 - a rule that cannot run clears nothing
                        out.append(f"{pid}: {rule} did not run ({type(e).__name__}: {str(e)[:120]}): {r['finding'][:90]}")
                        continue
                    still = any(x.startswith("land step") for x in asked[ask]) if r.get("rule") == "build" \
                        else norm(r["finding"]) in {norm(x) for x in asked[ask]}
                    why = "" if still else f"the {rule} rule{' over ' + (room or ', '.join(ids)) if words and (room or ids) else ''} no longer finds it on main at {at}"
                if why:
                    write_cured(pid, [r], why, state)
                    out.append(f"{pid}: cleared, {why}: {r['finding'][:90]}")
                else:
                    had.setdefault(pid, {})[norm(r["finding"])] = key
                    out.append(f"{pid}: stands on main at {at} ({rule or 'no one rule gives it: its build clears it'}): {r['finding'][:90]}")
                f.write_text(json.dumps(had))     # as it goes: a tick cut off keeps what it judged
    return out


def rule_of(finding: str) -> str:
    """The rule a finding written before rows carried their rule came from, by its first word."""
    w = finding.split(" ", 1)[0]
    return {"way": "ways", "sign": "signs", "banner": "signs", "door": "doors", "building": "doors"}.get(w, "")


def room_spaces(files: list[str]) -> set[str]:
    """The rooms whose own files this branch changed: the rooms the `rooms` rule judges."""
    return {f.split("/")[1] for f in files if f.startswith("spaces/") and f.count("/") >= 2 and f.split("/")[1] != "exterior"}


# the rules a lane check runs over the changed rows or their spaces alone; every other rule reads the whole place
NARROWED = ("rooms", "doors", "floating", "ways", "signs", "seat")


def kw(rule: str, spaces: set[str] | None, rows: set[str] | None, rooms: set[str] | None = None) -> dict:
    if rule == "rooms":
        return {"spaces": rooms}
    return {"spaces": spaces} if rule == "doors" else {"rows": rows} if rule in ("floating", "ways", "signs", "seat") else {}


def bare_streets(pid: str, mb: str, files: list[str], repo: Path = ROOT) -> list[str]:
    """Each street or open space whose row in outdoors.json this branch changed and which is still barer than Skyrim's
    own streets (tools/places/placing/street_life.py): a space is filled to the bar in the branch that fills it."""
    if "outdoors.json" not in files:
        return []
    r = subprocess.run([sys.executable, "-m", "tools.places.placing", "bare", pid, "--changed", mb], cwd=repo, capture_output=True, text=True)
    got = [" ".join(x.split()) for x in r.stdout.splitlines() if x.startswith("BARE ")]
    return got if got or r.returncode == 0 else [f"streets {pid}: the look measure did not run: {(r.stderr or r.stdout).strip()[-300:]}"]


def heavy_view(pid: str, mb: str, files: list[str], repo: Path = ROOT) -> list[str]:
    """The heaviest view of a place built from a kit where this branch took it over the draws, triangles or textures of Skyrim's own heaviest walled city
    (tools/kits/view_cost.py)."""
    from tools.kits.view_cost import kit_built
    refs = repo / "newworld/places" / pid / "spaces/exterior/refs.jsonl"
    if not {"spaces/exterior/refs.jsonl", "kit_blocks.json"} & set(files) or not refs.exists() or not kit_built(pid, repo):
        return []
    with tempfile.TemporaryDirectory(prefix="lanecheck-") as tmp:
        export_base(pid, mb, Path(tmp), repo)
        r = subprocess.run([sys.executable, "-m", "tools.kits.view_cost", pid, "--against", tmp], cwd=repo, capture_output=True, text=True)
    got = [x for x in r.stdout.splitlines() if x.startswith("HEAVY ")]
    return got if got or r.returncode == 0 else [f"view {pid}: its heaviest view was not counted: {(r.stderr or r.stdout).strip()[-300:]}"]


START = "forkserver"     # never a plain fork: the admission's sampling thread runs here, and a lock it holds would stay shut in the copy


def _judge(pid: str, rule: str, kept: bool, words: dict) -> list[str]:
    from tools.places import edits
    from tools.places.draft import check as dcheck
    from tools.places.draft import io, rowcache
    io.READ_ONLY = True         # one parse a bundle
    edits.PEOPLE_LAZY = True    # read-only: every scene shares the run's one read of the place files

    def judge():
        return dcheck.scoped(pid, {rule}, **words)
    room = "-".join(sorted(words["spaces"])) if rule == "rooms" else ""
    args = {k: sorted(v) if v is not None else None for k, v in words.items() if k in ("spaces", "rows")}
    return rowcache.cached(f"lane-{rule}/{pid}{'.' + room if room else ''}", judge, args) if kept else judge()


def alone(pid: str, names: set[str], **words) -> list[str]:
    """Each rule judged in a process of its own, `rooms` a room at a time, and its findings kept by what it read and ran:
    after a cure in one room of one place only that room is judged again, and what a rule held is gone before the next.
    A process of its own because a file already in memory is not seen to be read. A tree given (`places`, the merge
    base's temporary copy) is judged and not kept."""
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    ctx = get_context(START)
    if START == "forkserver":
        ctx.set_forkserver_preload(["tools.places.draft.check"])
    out = []
    for rule in sorted(names):
        parts = [{**words, "spaces": {s}} for s in sorted(words["spaces"])] if rule == "rooms" and words.get("spaces") is not None else [words]
        for w in parts:
            with ProcessPoolExecutor(1, mp_context=ctx) as one:
                out += one.submit(_judge, pid, rule, "places" not in words, w).result()
    return out


def run(pid: str, base: str = "origin/main", repo: Path = ROOT, scoped=None) -> int:
    t0 = time.time()
    mb = merge_base(base, repo)
    if not mb:
        print(f"lanecheck {pid}: no merge base with {base}")
        return 2
    files = changed_files(pid, mb, repo)
    if not files:
        print(f"lanecheck {pid}: no place file this branch changed reaches a rule: nothing to judge")
        return 0
    rules = rules_reached(files)
    ids = changed_ids(pid, mb, files, repo)
    if "land.jsonl" in files:
        ids |= land_refs(pid, mb, repo)   # a land change reaches the refs on its moved vertices, judged as changed rows
    spaces = None if any(rules_reached([f]) == set(ALL) for f in files) else door_spaces(pid, mb, files, repo)
    if scoped is None:
        scoped = alone
    head: list[str] = []
    by_rule: dict[str, list[str]] = {}
    took = []
    whole = any(rules_reached([f]) == set(ALL) for f in files)
    own = None if whole else ids    # the exterior rows floating judges (None: every row)
    if spaces == set() and "doors" in rules:
        rules = rules - {"doors"}   # no door row changed: the door rules judge nothing of this branch's
    for rule in sorted(rules):   # one rule at a time: its time said, and only a rule with findings judged at the base
        t = time.time()
        got = scoped(pid, {rule}, **kw(rule, spaces, own, room_spaces(files)))
        took.append(f"{rule} {time.time() - t:.0f}s")
        print(f"lanecheck {pid}: {took[-1]}, {len(got)} found", file=sys.stderr, flush=True)
        head += got
        by_rule[rule] = got
    # a finding that names a row this branch changed is the branch's own; any other is judged at the merge base
    named = re.compile(r"[\w.]+")
    # (a stock finding names its holder, whose place may have moved with the row untouched: judged at the base always)
    ours = [f for f in head if ids & set(named.findall(f)) and f not in by_rule.get("stock", ())]
    rest = [f for f in head if f not in ours]
    red = {rule for rule, fs in by_rule.items() if set(fs) & set(rest)}
    base_found: list[str] = []
    if red:
        with tempfile.TemporaryDirectory(prefix="lanecheck-") as tmp:
            bplaces = export_base(pid, mb, Path(tmp), repo)
            if red == {"stock"} or (bplaces / pid / "place.json").exists():
                t = time.time()
                base_found = [f for rule in sorted(red) for f in scoped(pid, {rule}, places=bplaces if rule != "land" else
                              export_base(pid, mb, Path(tmp) / "land", repo, rule), **kw(rule, spaces, own, room_spaces(files)))]
                took.append(f"merge base ({','.join(sorted(red))}) {time.time() - t:.0f}s")
    mine, mains = attribute(rest, base_found)
    mine = ours + mine
    t = time.time()
    bare = bare_streets(pid, mb, files, repo)
    if "outdoors.json" in files:
        took.append(f"bare {time.time() - t:.0f}s")
    t = time.time()
    view = heavy_view(pid, mb, files, repo)
    took.append(f"view {time.time() - t:.0f}s")
    mine += bare + view
    print(f"lanecheck {pid}: {len(files)} changed files, {len(ids)} changed rows; rules {', '.join(took)}")
    for f in mine:
        print(f"FAIL {f}")
    if mains:
        n = 0
        for rule, fs in by_rule.items():
            mine_r = [f for f in mains if f in fs]
            if mine_r:
                commit, kind = owner_of(rule, pid, mb, repo)
                n += record_mains(pid, mine_r, commit, kind=kind, rule=rule)
                print(f"main's ({rule}): owed by {commit[:70]} ({kind})")
        print(f"main's, not this branch's ({len(mains)}; on main at {mb[:9]}; {n} new in {state_dir() / MAINS}):")
        for f in mains:
            print(f"  main's: {f}")
    cure_mains(pid, set(by_rule), ids, head)
    if not mains and rules == set(ALL) and (state_has := (state_dir() / MAINS)).exists() and f'"place": "{pid}"' in state_has.read_text():
        close_mains(pid)   # main's earlier findings here are gone
    print(f"lanecheck {pid}: {'PASS' if not mine else f'{len(mine)} of this branch'} ({time.time() - t0:.0f} s)")
    return 1 if mine else 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    base = "origin/main"
    if "--base" in argv:
        i = argv.index("--base")
        base = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        print(__doc__)
        return 2
    from tools.places.heavy_lock import heavy_lock
    if argv == ["--mains"]:     # main's findings, each by its one rule over its one row (the tick)
        if open_mains():
            with heavy_lock("places lanecheck mains findings", world="none"):
                print("\n".join(judge_mains()))
        return 0
    rc = 0
    for pid in argv:   # each place inside the machine's admission: its own measured peak, else charged by place size
        with heavy_lock(f"places lanecheck {pid}", world="none"):   # judges place files, never the world
            rc = max(rc, run(pid, base))
    return rc


if __name__ == "__main__":
    sys.exit(main())
