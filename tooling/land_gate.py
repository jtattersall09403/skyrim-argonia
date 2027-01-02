#!/usr/bin/env python3
"""The landing gate: only what protects main from harm that is costly to undo, in under two minutes, always.

    python3 tooling/land_gate.py [--base origin/main] [paths...]      (make land GATE_BASE=origin/main)

1. the no-assets guard: no game or mod file is ever committed (decision 0003);
2. ruff on the changed Python files: a syntax error or an undefined name breaks every tool that imports it;
3. the tests beside the changed code: for a changed a changed module y.py under tools/ or tooling/, the test files named after it
   (test_*y*.py under tools/tests and tooling/tests) and every changed test file; at most MAX_TESTS files, never the
   studio's browser tests;
4. our SKSE plugin's C++ tests when skse/ changed (bash skse/check.sh, seconds);
5. each changed place's changed rows and the rules they reach (`python -m tools.places.lanecheck <id>`), a finding
   main already has printed apart as main's and never blocking; the whole place is built and checked after landing;
6. every changed JSON, JSONL and YAML file parses;
7. the prose linter's mechanical bans on the place, region and culture record fields the change wrote.
A lane that changes a place and has no ledger of the owner's rulings is told so, never stopped (rulings_ledger.py).
Nothing else: page state, cross-place consistency, the story stages and every built check are the deploy check's
(`make check-all WHY=deploy`; docs/design/gate.md). Each step's red line says what to run.
"""
from __future__ import annotations

import argparse
import json
import re
import os
import shutil
import subprocess
import tempfile
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MAX_TESTS = 12
# a script named by more tests than this is a shared one (a deploy script), whose readers the cap ranks; below it every reader runs
READERS_MAX = 8
TEST_BUDGET = int(os.environ.get("LAND_GATE_TEST_BUDGET", "120"))   # seconds of tests, at most
PLACE_BUDGET = 90   # processor seconds for the changed places' rows (tools/places/lanecheck.py)
TEST_DIRS = ("tools/tests", "tooling/tests")
SKIP_TESTS = ("tools/places/studio/web/test/",)
# tests that sweep the whole repo's code or docs for a class of fault (a bare units figure, a place-folder walk that
# skips variant.game_places, a path that no longer exists)
SWEEPS = ("tools/tests/test_game_units.py", "tools/tests/test_places_variant.py", "tooling/tests/test_dead_paths.py")


def _py() -> str:
    v = Path.home() / ".argonia" / "venv" / "bin" / "python"
    return str(v) if v.exists() else sys.executable


def changed(base: str | None) -> list[str]:
    def git(*a):
        return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True).stdout.split("\n")
    if base:
        out = git("diff", "--name-only", "--diff-filter=d", f"{base}...HEAD")
    else:
        out = git("diff", "--name-only", "--diff-filter=d", "--cached") + git("diff", "--name-only", "--diff-filter=d")
    return sorted({p for p in out if p and (REPO / p).is_file()})


def imports(test: str, module: str) -> bool:
    """Whether the test file names the module: `tools.places.draft.check`, or `from tools.places.draft import check`
    (tooling's own modules are imported bare)."""
    dotted = module[:-3].replace("/", ".")
    pkg, _, name = dotted.rpartition(".")
    try:
        text = (REPO / test).read_text(errors="ignore")
    except OSError:
        return False
    if module.startswith("tooling/"):
        return f"import {name}" in text or f"{name}.py" in text or f"from {name} " in text
    return dotted in text or re.search(rf"from {re.escape(pkg)} import [^\n]*\b{re.escape(name)}\b", text) is not None


def world_stages_of(paths: list[str]) -> list[str]:
    """The world stages (tools/newworld/worldfile.py) whose `reads` name a changed Python file: each must still name every
    file its tool now imports (2026-12-23: smithing.py began to keep its gear list by rowcache.py, no test of its own
    says what the stage reads, and test_newworld_worldfile.py stayed red on main)."""
    code = {f"src:{p}" for p in paths if p.endswith(".py") and "/tests/" not in p}
    if not any(p.startswith("src:tools/") for p in code) or not (REPO / "tools/newworld/worldfile.py").is_file():
        return []        # nothing of a stage's, or a tree without the world's tools (a test's own repo)
    sys.path.insert(0, str(REPO))
    from tools.newworld import worldfile as rebuild
    return [s.name for s in rebuild.STAGES if code & set(s.reads + s.check_reads)]




def tests_for(paths: list[str], cap: int | None = None) -> list[str]:
    picked = [p for p in paths if Path(p).name.startswith("test_") and p.endswith(".py")
              and not p.startswith(SKIP_TESTS)]
    mods = {p for p in paths if p.endswith(".py") and p.startswith(("tools/", "tooling/"))
            and not Path(p).name.startswith(("test_", "conftest", "__"))}
    pool = [t.relative_to(REPO).as_posix() for d in TEST_DIRS for t in sorted((REPO / d).glob("test_*.py"))]
    for m in sorted(mods):
        s = Path(m).stem
        named = [t for t in pool if Path(t).stem == f"test_{s}" or Path(t).stem.startswith(f"test_{s}_")
                 or Path(t).stem.endswith(f"_{s}") or f"{Path(m).parent.name}_{s}" in Path(t).stem]
        # a name shared by many modules (check, io, build) is the module only when the test imports it: the draft
        # check's check.py once picked every test_*_check.py (ten files, minutes) for a one-row change
        picked += [t for t in named if imports(t, m)]
        # a package's own test (test_<parent>_<package>.py: test_places_draft.py for tools/places/draft/) when it imports
        # the module or a module of the package that calls it, one level (2026-12-10: a change to draft/doors.py never
        # ran test_places_draft.py, which reaches it through draft.check, and it stayed red on main unseen)
        pkg = Path(m).parent
        own = {f"test_{pkg.parent.name}_{pkg.name}", f"test_{pkg.name}"}
        callers = [c.as_posix() for c in sorted((REPO / pkg).glob("*.py")) if c.name != Path(m).name and
                   re.search(rf"\bimport [^\n]*\b{re.escape(s)}\b|\bfrom \.{re.escape(s)} import|\b{re.escape(s)}\.\w+\(",
                             c.read_text(errors="ignore"))]
        callers = [str(Path(c).relative_to(REPO)) for c in callers]
        picked += [t for t in pool if Path(t).stem in own and (imports(t, m) or any(imports(t, c) for c in callers))]
        # the tests by name of a module beside it that calls it (2026-12-25: a rule added to questform/rules.py refused every
        # sketch with a door, which only test_questform_sketch.py reads, and it stayed red on main unseen)
        near = {f"test_{pkg.name}_{Path(c).stem}": c for c in callers}
        picked += [t for t in pool if (c := near.get(Path(t).stem)) and imports(t, c)]
        # a test that runs the module as a file (copies it into a repo of its own, as test_land.py does land_gate.py)
        picked += [t for t in pool if t not in named and f"{Path(m).name}" in (REPO / t).read_text(errors="ignore")
                   and Path(m).parent.name in ("tooling",)]
    # a script (shell, PowerShell) is tested by the tests that run it: test_<its name>.py, or any test that names its
    # file (2026-12-08: tooling/land.sh changed and test_land.py, which runs it, was never picked)
    for sc in sorted(p for p in paths if p.endswith((".sh", ".ps1")) and p.startswith(("tools/", "tooling/", "infra/"))):
        name, stem = Path(sc).name, Path(sc).stem
        picked += [t for t in pool if Path(t).stem == f"test_{stem}"
                   or re.search(rf"(?<![\w.-]){re.escape(name)}\b", (REPO / t).read_text(errors="ignore"))]
    # a data file of a tool (a schema, a table) is tested by the tests that name its path (2026-12-08: the quest form's
    # schema gained two result words and test_playtest.py, which reads the schema, was never picked)
    for df in sorted(p for p in paths if p.endswith(".json") and p.startswith("tools/")):
        picked += [t for t in pool if df in (REPO / t).read_text(errors="ignore")]
    # a dungeon's page (the files that its card names, or the code that draws them) is opened by these two
    page = [p for p in paths if p.endswith((".js", ".css"))]
    if page:
        cards = "".join(c.read_text(errors="ignore") for c in (REPO / "newworld/sources/dungeons").glob("*.json"))
        if any(p in cards or p.startswith("tools/newworld/design_pages/play/") for p in page):
            picked += [t for t in pool if Path(t).name in ("test_dungeon_pages.py", "test_paper_play.py")]
    # a skill or an agent definition is read by the tests that name its path or its folder (2026-12-11: text-review's
    # SKILL.md was rewritten and test_writing_rules_source.py, which reads it, was never picked)
    for sk in sorted(p for p in paths if p.startswith((".claude/skills/", ".claude/agents/"))):
        keys = {sk, sk.rsplit("/", 1)[0] + "/"} if sk.startswith(".claude/skills/") else {sk}
        picked += [t for t in pool if any(k in (REPO / t).read_text(errors="ignore") for k in keys)]
    # a source data file of the world (newworld/sources/) is tested by the own tests of the modules that read its
    # folder, the nearest folder some module names, as "a/b/c" or "a" / "b" / "c" (an ecology roster changed and the
    # soundscape's generated-design test was never picked; a stock source changed and the stock pin was never picked)
    data = [p for p in paths if p.startswith("newworld/sources/") and not p.endswith(".py")]
    if data:
        mods = [m.relative_to(REPO).as_posix() for d in ("tools", "tooling") for m in sorted((REPO / d).rglob("*.py"))
                if "/tests/" not in m.as_posix() and not m.name.startswith(("test_", "__"))]
        texts = {m: (REPO / m).read_text(errors="ignore") for m in mods}
        at = len(picked)
        for df in sorted(data):
            parts = Path(df).parts[:-1]
            for n in range(len(parts), 2, -1):
                seg = parts[:n]
                keys = ("/".join(seg), " / ".join(f'"{s}"' for s in seg))
                readers = [m for m, t in texts.items() if any(k in t for k in keys)]
                if readers:
                    picked += tests_for(readers, cap=10 ** 6)
                    break
        # a test's pin (tools/tests/data/*.json) keyed by the changed source's own id (a place's stock source
        # helstrom.json and the stock pin's "helstrom") is read by the tests that name the pin
        stems = {Path(p).stem for p in data}
        for pin in sorted((REPO / "tools/tests/data").glob("*.json")):
            try:
                keys = json.loads(pin.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(keys, dict) and stems & set(keys):
                picked[at:at] = [t for t in pool if pin.name in (REPO / t).read_text(errors="ignore")]   # a pin first
    # the repo's sweeps read every tool or doc, so no module's own tests name them: run first with any code or doc
    # change (four seconds)
    code = any(p.endswith(".md") or (p.endswith(".py") and not Path(p).name.startswith(("__", "conftest")))
               for p in paths)
    sweeps = [s for s in SWEEPS if (REPO / s).exists()] if code else []
    # under the cap, the tests the most changed paths reach go first (2026-12-12, red-be2414's cure: seven changed
    # paths picked 27 tests, the cap kept the first 12 in path order and test_papyrus_walk_live.py, reached by three of
    # them, was dropped and went red on main)
    reach = {t: picked.count(t) for t in picked}
    ranked = sorted(dict.fromkeys(picked), key=lambda t: -reach[t])
    # a change to the landing's own files (gate_files.txt, land.sh) runs the landing's tests whatever the cap: the
    # land itself (test_land.py) and the file's own (test_<name>*.py); a red there stops every lane, and the count
    # cap once cut test_land.py from a land_gate.py change of nineteen paths (red-8a4f73)
    gates = set(gate_files()) | {"tooling/land.sh"}
    own = [t for g in sorted(set(paths) & gates) for t in pool
           if Path(t).name == "test_land.py" or Path(t).stem == f"test_{Path(g).stem}"
           or Path(t).stem.startswith(f"test_{Path(g).stem}_")]
    # a changed script's tests that read it by its path (or test_<its name>.py) run whatever the cap: the fast update's
    # quests step (tools/ArgoniaPlugin/plugin.sh) moved its checks and test_update_play_machine.py, which reads that
    # script, was cut by the cap and went red on main (red-3098b8); every reader of a script read by up to
    # READERS_MAX tests is kept (a sixth reader of plugin.sh once turned the pick off at five and the rule went red)
    sh = []
    for sc in sorted(p for p in paths if p.endswith((".sh", ".ps1")) and p.startswith(("tools/", "tooling/", "infra/"))):
        # read by its path, written whole or in segments (ROOT / "infra" / "gpu-box" / "records_jobs.sh"): a reader
        # that built the path from segments was cut by the cap and test_papyrus_walk_live.py went red on main
        segs = " / ".join(f'"{s}"' for s in Path(sc).parts)
        readers = [t for t in pool if sc in (txt := (REPO / t).read_text(errors="ignore")) or segs in txt]
        sh += [t for t in pool if Path(t).stem == f"test_{Path(sc).stem}"] + (readers if len(readers) <= READERS_MAX else [])
    keep = list(dict.fromkeys(sweeps + own + sh ))
    rest = [t for t in dict.fromkeys(ranked) if t not in keep]
    return keep + rest[:max((MAX_TESTS if cap is None else cap) - len(keep), 0)]


def mains_red(paths: list[str]) -> dict[str, str]:
    """The test files the shared test last recorded red on main (state/tests-judged.json), at a commit this lane
    stands on, that the lane itself did not change: a lane is stopped only by a red its own change makes, and main's
    red is the shared test's to report (2026-12-15: one stage's key test, red on main from another lane's landing,
    stopped every lane whose change reached it, 250 s a try)."""
    f = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "tests-judged.json"
    try:
        d = json.loads(f.read_text())
        commit = d["commit"]
        if subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=REPO, capture_output=True).returncode:
            return {}
        return {t: commit for t in d.get("red") or [] if t not in paths}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


# a place's files no draft check reads: its edits, its append-only logs (merged by union, read by projection.py) and its
# in-game walk's fault ledger (tools/ingame/faults.py; never built: tools/places/build.py NOT_BUILT)
LOGS = ("edits", "timelog.jsonl", "walk-faults.jsonl")


def places_of(paths: list[str]) -> list[str]:
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    said = [p for p in paths if p.startswith("newworld/sources/programmes/") and p.endswith(".json")]
    goods = stocked(paths)   # what is in the place and who holds it
    if not said and not goods and not any(p.startswith("newworld/places/") for p in paths):
        return []   # no place file: nothing to import (a tree without the place tools, as a test's own repo, lands too)
    try:
        from tools.places.check import OWED_LISTS   # a built check's owed list: that check reads it, no draft check does
    except ImportError:   # a tree without the place tools has no built checks to owe lists to
        OWED_LISTS = {}
    skip = set(LOGS) | set(OWED_LISTS.values())
    sys.path.insert(0, str(REPO / "tooling"))
    try:
        from every_place_stamp import place_reads   # one list of a place's notes for every gate (owed_places reads it too)
    except ImportError:   # a tree without it (a test's own repo): every place file counts
        def place_reads(p: str) -> bool:
            return True
    out = set()
    for p in paths:
        parts = p.split("/")
        if p.startswith("newworld/places/") and len(parts) > 3 and "@" not in parts[2] and parts[3] not in skip \
                and place_reads(p) \
                and (REPO / "newworld/places" / parts[2] / "place.json").exists():
            out.add(parts[2])
    out |= {s for s in goods if (REPO / "newworld/places" / s / "place.json").exists()}
    for p in said:   # a city's programme says what each room gives, the rooms of a fort built with it among them
        doc = json.loads((REPO / p).read_text()) if (REPO / p).exists() else {}
        out |= {s for s in {Path(p).stem, *(r.get("site") for r in doc.get("rooms") or [])}
                if s and (REPO / "newworld/places" / s / "place.json").exists()}
    return sorted(out)


CELL = 4096.0   # units a side


def carried_cells(pid: str, rev: str | None) -> set[tuple[int, int]] | None:
    """The world cells a place's own rows stand in or patch, at a commit (None: the working tree); None when the place
    has no outdoor rows there, so was never drafted."""
    def text(name: str) -> str:
        p = f"newworld/places/{pid}/{name}"
        if rev is None:
            return (REPO / p).read_text() if (REPO / p).is_file() else ""
        return subprocess.run(["git", "-C", str(REPO), "show", f"{rev}:{p}"], capture_output=True, text=True).stdout
    refs = [json.loads(x) for x in text("spaces/exterior/refs.jsonl").splitlines() if x.strip()]
    if not refs:
        return None
    out = {(int(r["pos"][0] // CELL), int(r["pos"][1] // CELL)) for r in refs if len(r.get("pos") or []) >= 2}
    return out | {tuple(r["cell"]) for r in map(json.loads, filter(str.strip, text("land.jsonl").splitlines())) if r.get("cell")}


def owes_whole_check(paths: list[str], base: str) -> dict[str, str]:
    """The changed places whose WHOLE draft check runs before they land, on trial or not, each with why: a place's first
    landing, and one that takes in a cell it did not carry. Only that check writes the place beside its neighbours, so only it
    finds a cell two places both change, which stops every place's write once on main (Nenria, 2026-12-24)."""
    mb = _git("merge-base", "HEAD", base)
    out = {}
    for pid in places_of(paths):
        now = carried_cells(pid, None)
        if not now:
            continue
        was = carried_cells(pid, mb)
        if was is None:
            out[pid] = "its first landing"
        elif new := sorted(now - was):
            out[pid] = f"takes in {len(new)} cell(s) it did not carry: {', '.join(f'{x},{y}' for x, y in new[:4])}"
    return out


def same_place(pid: str, was: str, now: str) -> bool:
    """Whether two trees of a place's folder differ in nothing a check reads."""
    r = subprocess.run(["git", "-C", str(REPO), "diff", "--name-only", was, now], capture_output=True, text=True)
    return r.returncode == 0 and unread([f"newworld/places/{pid}/{f}" for f in r.stdout.split()])


def whole_checks(paths: list[str], base: str) -> bool:
    """Each place owes_whole_check names, checked whole. A pass is kept for the place's files as they are, so the same
    files are not checked twice (a landing tried again, or one more commit elsewhere in the lane)."""
    kept_f = Path(_git("rev-parse", "--absolute-git-dir")) / "whole-draft.json"
    kept = json.loads(kept_f.read_text()) if kept_f.exists() else {}
    ok = True
    for pid, why in owes_whole_check(paths, base).items():
        tree = _git("rev-parse", f"HEAD:newworld/places/{pid}")
        # the check writes its time log into the folder it judged: the folder as a whole is never the same twice
        if kept.get(pid) and same_place(pid, kept[pid], tree):
            print(f"land gate: whole draft check {pid}: these files passed it already")
            continue
        print(f"land gate: {pid}: {why}: its whole draft check, the places that share its cells or its walking mesh with it", flush=True)
        if step(f"whole draft check {pid}", [_py(), "-m", "tools.places.draft.whole", pid, "--base", base],
                f"python -m tools.places draft check {pid}, and cure what it names (skill place-check, step 1)"):
            if not [f for f in dirty_reads() if f.startswith(f"newworld/places/{pid}/")]:   # else it judged no commit
                kept[pid] = tree
                kept_f.write_text(json.dumps(kept))
        else:
            ok = False
    return ok


STOCK_RULES = ("tools/places/stock/rules.py", "tools/places/stock/useful.py", "tools/places/stock/spread.py", "tools/places/stock/dress.py",
               "tools/places/stock/reach.py", "newworld/sources/stock/reach.json", "newworld/sources/stock/items.json",
               "newworld/sources/stock/item_material.json", "newworld/sources/stock/materials.json")


def stocked(paths: list[str]) -> list[str]:
    """The places whose stock or people source changed and that hold stock."""
    pids = {Path(p).stem for p in paths if p.startswith(("newworld/sources/stock/places/", "newworld/sources/people/")) and p.endswith(".json")}
    return sorted(p for p in pids if (REPO / "newworld/sources/stock/places" / f"{p}.json").exists())


def stock_stops(paths: list[str], base: str) -> bool:
    """A place whose stock, people or things changed, asked the build's own two questions of its stock rows (whose each
    thing is, and whether each chest stands and opens), on trial or not: either stops the place's plan, and the play
    machine's update with it (Gideon 4229947b0, Helstrom 4bf0b56eb, 2026-12-24)."""
    rows = [p for p in paths if p.startswith(("newworld/sources/stock/places/", "newworld/sources/people/"))
            or p.startswith("newworld/places/") and p.endswith(("/people.jsonl", "/refs.jsonl"))]
    pids = sorted(set(stocked(rows)) | {p for p in places_of(rows) if (REPO / "newworld/sources/stock/places" / f"{p}.json").exists()})
    return not pids or step(f"stock the build takes ({', '.join(pids)})", [_py(), "-m", "tools.places.stock.rules", "--stops", base, *pids],
                            "each FAIL names the row: give it an owner the build knows, or a chest that stands there and opens (place-stock)")


NAV_READS = ("tools/navmesh/", "tools/newworld/world/relief_read.py", "tools/newworld/world/units.py", "tools/newworld/world/land.py")


def walking_mesh(paths: list[str]) -> bool:
    """Code that reads a mesh or makes the walking mesh changed: a block of the world's cells made by it, beside the
    world's own, on trial or not. Every place's mesh joins the world's, so one moved cell stops every place's plan (the
    collision reader of 4f4cf929b, 2026-12-24)."""
    if not any(p.startswith(NAV_READS) and p.endswith((".py", ".cs", ".csproj")) for p in paths):
        return True
    return step("the world's walking mesh by this code", [str(Path.home() / ".argonia/bin/heavy"), _py(), "-m", "tools.navmesh", "against"],
                "the cells named come out unlike the world's: read what only our kits need for our kits alone (meshes.own_kit; place-streets)")


def figures_stand(paths: list[str], base: str) -> bool:
    """No figure of the owner's charts goes back to an older statement by this landing: each item it would lower was stated so since."""
    import place_progress
    got = place_progress.put_back(paths, base)
    if got:
        print("land gate: the places' figures RED: " + "\n  ".join(got))
    return not got


def built_stands(paths: list[str]) -> bool:
    """Every place is built as its record says (python -m tools.places built check): a part changed on the disk or by a tool
    with no edit asked for it, and a file of a place that says what no edit has built. A finding at a place this change does
    not touch is main's: said, never blocking."""
    if not (REPO / "newworld/built").is_dir():
        return True
    t = time.time()
    r = subprocess.run([_py(), "-m", "tools.places", "built", "check"], cwd=REPO, capture_output=True, text=True)
    said = [ln for ln in r.stdout.splitlines() if not ln.startswith("built check:")]
    mine = set(places_of(paths)) | {Path(p).stem for p in paths if p.startswith("newworld/built/")}
    own = [ln for ln in said if ln.split(":")[0] in mine] if r.returncode in (0, 1) else [r.stderr[-1500:]]
    print(f"land gate: what is built {'RED' if own else 'ok'} ({time.time() - t:.0f}s)", flush=True)
    for ln in said:
        print(f"  {'' if ln in own else 'not of this change: '}{ln}")
    if own and own[0] not in said:
        print(own[0])
    return not own


def built_over(st: dict, base: str) -> bool:
    """After a rebase: where main and the lane both changed what is built of a place, or main took a form id of the lane's, the
    lane's edits are made again over main's (tools/places/built.py over) and committed."""
    if not st.get("tree") or not _git("diff", "--name-only", st["main"], st["tree"], "--", "newworld/built/places"):
        return True
    r = subprocess.run([_py(), "-m", "tools.places", "built", "over", st["main"], st["tree"], base], cwd=REPO, capture_output=True, text=True)
    if r.returncode:
        print(f"land gate: the lane's edits over main's RED\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
        return False
    made = [*_git("diff", "--name-only", "HEAD", "--", "newworld/built", "newworld/places").split("\n"),
            *_git("ls-files", "--others", "--exclude-standard", "--", "newworld/built", "newworld/places").split("\n")]
    made = [f for f in made if f]
    if made:
        commit_own(made, f"what is built of {r.stdout.split(chr(10))[-2].strip()}: this lane's edits made over main's")
    return True


def stands_changed(paths: list[str]) -> bool:
    """The rule of what a trader shows, or a trader's list: judged at every drafted place's stands, not only the
    changed places (a rule added unswept left a stand red on main until the place was next touched)."""
    return any(p == "tools/places/displays.py"
               or (p.startswith("newworld/sources/stock/places/") and p.endswith(".json")) for p in paths)


def plugin_cpp(p: str) -> bool:
    """A file of a plugin's own Windows-built C++: skse/<plugin>/src or the shared build files, not its tested core."""
    return p.startswith("skse/") and ("/src/" in p or p in ("skse/CMakeLists.txt", "skse/CMakePresets.json")
                                      or p.startswith("skse/cmake/")) and p.endswith((".cpp", ".h", ".txt", ".json", ".cmake"))


def skse_compiled(repo: Path = REPO) -> bool:
    """This tree's skse/ compiled cleanly by the game's toolchain (infra/gpu-box/skse_build.sh records it)."""
    tree = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD:skse"], capture_output=True, text=True).stdout.strip()
    f = Path.home() / ".argonia" / "state" / "skse-compiled.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
    return bool(tree) and any(r.get("skse") == tree for r in rows)


PAPYRUS_WALK_LIVE = 5   # records_jobs.sh papyrus: refused while a walk is live


def papyrus_owed_banner(why: str) -> str:
    """A changed script landing uncompiled (a walk is live): never a red of the lane, but said loudly, since the
    shared test reads the last compiled scripts and goes red until the compile runs (red-be2414)."""
    bar = "!" * 100
    return (f"{bar}\nland gate: PAPYRUS COMPILE OWED: this change lands a script not compiled ({why}).\n"
            "THE LEAD, BEFORE THE SHARED TEST: when the walk is over, end it (python3 -m tools.ingame.walklist end: "
            "refused while a step is todo, each listed), then run infra/gpu-box/records_jobs.sh papyrus; until then "
            f"the shared test's papyrus row reads the last compiled scripts and is red.\n{bar}")


def scripts_changed(paths: list[str]) -> bool:
    """A change to a Papyrus source (or the compile script) whose compiled scripts the lane must bring."""
    return any(re.fullmatch(r"papyrus/(generated/)?[^/]+\.psc", p) or p == "infra/gpu-box/records_jobs.ps1" for p in paths)


def parse_faults(paths: list[str]) -> list[str]:
    bad = []
    for p in paths:
        f = REPO / p
        if not f.exists():   # a deleted file has nothing to parse (a stage's output removed, a moved file's old path)
            continue
        try:
            if p.endswith(".json"):
                json.loads(f.read_text())
            elif p.endswith(".jsonl"):
                for i, ln in enumerate(f.read_text().splitlines(), 1):
                    if ln.strip():
                        try:
                            json.loads(ln)
                        except ValueError as e:
                            raise ValueError(f"line {i}: {e}") from None
            elif p.endswith((".yaml", ".yml")):
                import yaml
                yaml.safe_load(f.read_text())
        except Exception as e:  # noqa: BLE001 - every parse fault is reported
            bad.append(f"{p}: {e}")
    return bad


STAMP = "land-gate.json"   # in the lane's git dir: what the last green gate passed
# files the lane check's own runs write (a place built for its check gives form ids, a run adds time-log rows): they
# are committed by the check itself, so a green check is never followed by "the worktree has uncommitted changes"
# (2026-12-08: a Helstrom landing's green gate thrown away twice in an hour, 668 s lost, for its form ids)
TOOL_WRITTEN = re.compile(r"^newworld/places/(formid_blocks\.json|[^/]+/(formids(\.\d+)?\.json|timelog\.jsonl))$"
                          r"|^newworld/story/(quests|scenes)/formids\.json$")


# a place's figures and notes: no build and no check reads them, so one that changes, or stands uncommitted, voids no green
# check (their data is parsed when they land). Fort Thornmoth's 47 minute check was lost to its own figures' file (2026-12-25)
UNREAD = re.compile(r"^docs/place-progress/[^/]+\.json$|^newworld/places/[^/]+/(timelog|STATE|walk-trials-|walk-faults\.jsonl$|walks\.jsonl$|.*\.md$)")
# what a landing commits itself when an agent left it uncommitted: a check's own output and a place's stated figures
LANDS_ITSELF = re.compile(TOOL_WRITTEN.pattern + r"|^docs/place-progress/[^/]+\.json$")


def unread(files: list[str]) -> bool:
    """Whether no check's verdict stands on any of these files: what the checks write themselves, and the notes."""
    return all(TOOL_WRITTEN.match(f) or UNREAD.match(f) for f in files)


def dirty_reads() -> list[str]:
    """The tracked files changed and not committed that a check reads: a verdict on them would be of no commit."""
    return [f for f in _git("diff", "--name-only", "HEAD").split() if not unread([f])]


# one lock a worktree over `make land` and `tooling/land.sh` (2026-12-24: a lane's `make land` read the place files while
# the same lane's rebase had main's old ones checked out, and committed those over Thorn's rows: 1a65937ae). land.sh
# takes the same file and calls this tool under it (LAND_LOCK_HELD).
LOCK_ENV = "LAND_LOCK_HELD"
_LOCK = None          # the open lock file, held until the process ends
_HEAD: str | None = None   # the commit this check reads; its own commits move it, nothing else may


def lock_worktree() -> None:
    """Hold this worktree's landing lock, or end at once saying which command has it."""
    global _LOCK
    import fcntl
    f = Path(_git("rev-parse", "--absolute-git-dir")) / "land.lock"
    if _LOCK is not None or os.environ.get(LOCK_ENV) == str(f):
        return
    fh = open(f, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.seek(0)
        sys.exit(f"LAND GATE REFUSED: {fh.read().strip() or 'another landing command'} is at work in this worktree: "
                 "wait for it to end, then run this again")
    fh.truncate(0)
    fh.write(f"make land (pid {os.getpid()}, since {time.strftime('%H:%M:%S')})")
    fh.flush()
    _LOCK = fh


def head_stands(files=()) -> None:
    """End the check when HEAD moved, or a rebase began, since it read its files: what it made is of another commit."""
    d = Path(_git("rev-parse", "--absolute-git-dir"))
    busy = any((d / n).exists() for n in ("rebase-merge", "rebase-apply"))
    now = _git("rev-parse", "HEAD")
    if _HEAD is None or (now == _HEAD and not busy):
        return
    left = f"; it rewrote {' '.join(files)} from the old files: `git checkout HEAD -- <them>` unless an edit of yours is in them" if files else ""
    sys.exit(f"LAND GATE RED: {'a rebase is at work' if busy else f'HEAD moved from {_HEAD[:9]} to {now[:9]}'} in this worktree "
             f"since the check read its files: nothing is committed or stamped{left}. Then run make land again, alone")


def own_commit(message: str, files: list[str]) -> bool:
    """A commit of the check's own, by path, only on the commit it read."""
    global _HEAD
    head_stands(files)
    r = subprocess.run(["git", "-C", str(REPO), "commit", "-q", "-m", message, "--", *files])
    if _HEAD is not None:
        _HEAD = _git("rev-parse", "HEAD")
    return r.returncode == 0


def commit_tool_written() -> list[str]:
    """Commit, by path, the tracked files the check's own runs changed, when they are the only changes; returns them."""
    # the names alone: a stripped porcelain line loses its first column (" M f" read as "ewworld/..."), which once
    # left a green check unstamped and its landing refused (hel-land42)
    dirty = _git("diff", "--name-only", "HEAD").split()
    if not dirty or not all(LANDS_ITSELF.match(f) for f in dirty):
        return []
    own_commit("What the lane check's own runs wrote (form ids, time log) and the places' stated figures\n\n"
               "Cards: none - written by the check, no card of the board", dirty)
    return dirty


def _git(*a: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True).stdout.strip()


def commit_own(files: list[str], what: str) -> bool:
    """A step that writes files from the lane's own (canonical order, the world tables, the tally) commits them by
    path itself, so a green check is never refused for its own rewrite; False when there is nothing to commit."""
    files = [f for f in files if _git("status", "--porcelain", "--", f)]
    if not files:
        return False
    ok = own_commit(f"{what} (written by the lane check)\n\nCards: none - written by the check, no card of the board", files)
    print(f"land gate: committed {what}: {' '.join(files)}", flush=True)
    return ok


def ledgers() -> list[str]:
    """The files whose diff a rebase changes with nothing the lane did (.gitattributes): the ledgers git merges by line,
    row or key (merge=union, jsonl-id or json-keys: form ids) and the made files (merge=remade)."""
    return attributed("union", "jsonl-id", "json-keys", "remade")


def attributed(*drivers: str) -> list[str]:
    """The .gitattributes globs merged by one of `drivers`."""
    try:
        lines = (REPO / ".gitattributes").read_text().splitlines()
    except OSError:
        return []
    return [ln.split()[0] for ln in lines if len(ln.split()) > 1
            and ln.split()[1] in {f"merge={d}" for d in drivers}]


def remade_both(st: dict, base: str) -> list[str]:
    """The made files (merge=remade) both the lane and main changed: the rebase kept one side's, so their maker runs.
    Read from the tree the lane check passed, as a lane's copy that came out equal to main's is gone from its commits."""
    if not st.get("tree"):
        return []
    import fnmatch
    moved = set(_git("diff", "--name-only", f"{st['main']}..{base}").split("\n"))
    own = _git("diff", "--name-only", st["main"], st["tree"]).split("\n")
    return [f for f in own if f in moved and any(fnmatch.fnmatch(f, g) for g in attributed("remade"))]


def patch_id(base: str) -> str:
    """The lane's own change, by content: the same after a rebase that moved nothing of its own. The ledgers are left
    out: a rebase merges other lanes' rows into them by line, which changes their diff but nothing the lane did
    (2026-12-08: lanes' green stamps voided this way, the whole lane check run again and timed out)."""
    own = _git("diff", "--name-only", f"{base}...HEAD").split()
    ex = [f":(exclude,glob){g}" for g in ledgers()] + [f":(exclude,literal){f}" for f in own if UNREAD.match(f)]
    diff = subprocess.run(["git", "-C", str(REPO), "diff", f"{base}...HEAD", "--", ".", *ex], capture_output=True).stdout
    return subprocess.run(["git", "patch-id", "--stable"], input=diff, capture_output=True).stdout.decode().split(" ")[0]


def inputs_of(paths: list[str], tests: list[str]) -> list[str]:
    """What the gate's verdict read (paths or folder prefixes): the changed files, the tests run, the guard and the
    gate, and for a changed place the place tools its draft check runs."""
    # a changed place's own files are inputs; the place tools are not: another lane's change to them is judged on main
    # after it lands (the shared test, tooling/ready_build.sh), never by voiding this lane's green check
    return sorted({*paths, *tests, "tooling/guards/", "tooling/land_gate.py", "Makefile",
                   *(["skse/"] if any(p.startswith("skse/") for p in paths) else [])})


def stamp_path() -> Path:
    return Path(_git("rev-parse", "--absolute-git-dir")) / STAMP


def carry(base: str) -> tuple[list[str] | None, str]:
    """After the rebase onto `base`: (files to check again, why). [] when the green stamp carries over (main brought
    in nothing the lane check read); some files when main changed some of what it read (only their checks run again);
    None when the lane's own change is not what was checked (the whole lane check again)."""
    try:
        st = json.loads(stamp_path().read_text())
    except (OSError, ValueError):
        return None, "no green lane check"
    if st.get("tree") == _git("rev-parse", "HEAD^{tree}"):
        return [], "the lane check passed this very tree"
    if st.get("patch") != patch_id(base):
        return None, "the lane's own change differs from what the lane check passed"
    moved = [f for f in _git("diff", "--name-only", f"{st['main']}..{base}").split("\n") if f]
    rules = sorted(set(moved) & set(gate_files()))
    if rules:
        # main changed the lane check's own rules (which tests a change reaches, what it refuses): the lane's own change
        # is checked again under them, its quick part (2026-12-10: red-f3a5a7 landed checked by the rule before
        # b05593f2b, "re-ran nothing"); a kept place check stands by content
        own = [f for f in _git("diff", "--name-only", f"{base}...HEAD").split("\n") if f and (REPO / f).is_file()]
        if own:
            return own, f"main changed the lane check's own rules ({', '.join(rules[:3])}): the lane's change checked again under them"
    import fnmatch
    led = ledgers()   # a ledger's rows merge by line: other lanes' rows in it change nothing this lane's check judged
    hit = sorted(f for f in moved if any(f == i or (i.endswith("/") and f.startswith(i)) for i in st["inputs"])
                 and (REPO / f).is_file() and not any(fnmatch.fnmatch(f, g) for g in led))
    if not hit:
        return [], f"main brought in {len(moved)} file(s), none the lane check read"
    return hit, f"main brought in {len(hit)} file(s) the lane check read: {', '.join(hit[:4])}"


def holds(base: str) -> str | None:
    got, why = carry(base)
    return why if got == [] else None


def restamp(st: dict, base: str) -> None:
    stamp_path().write_text(json.dumps({**st, "tree": _git("rev-parse", "HEAD^{tree}"), "main": _git("rev-parse", base),
                                        "at": time.strftime("%H:%M:%S")}))


BANNER_SOURCES = ("newworld/sources/art/faction-banners.json", "tools/newart/banners.py", "tools/newart/emblem.py")
TALLY = "tools/questform/provingground/tally.json"
TALLY_SOURCES = (TALLY, "newworld/story/quests/main/", "tools/questform/provingground/planned.json", "tools/questform/provingground/tally.py")


def told_ways(text: str) -> dict:
    """A quest record without its `dungeons`, which the directions check never reads (tools/questform/directions.py)."""
    import yaml
    return {k: v for k, v in (yaml.safe_load(text) or {}).items() if k != "dungeons"}


def directions_records(paths: list[str], base: str | None = None) -> list[str]:
    """The quest records whose directions a change reaches: a changed record, or the record of changed lines. With a
    base, a record changed in its `dungeons` alone is not one: what main owes of its directions is main's."""
    views = REPO / "newworld/story/quests"
    out = {p for p in paths if p.startswith("newworld/story/quests/") and p.endswith(".yaml") and (REPO / p).exists()}
    for p in sorted(out) if base else []:
        was = subprocess.run(["git", "show", f"{base}:{p}"], cwd=REPO, capture_output=True, text=True)
        if was.returncode == 0 and told_ways(was.stdout) == told_ways((REPO / p).read_text(encoding="utf-8")):
            out.discard(p)
    for p in paths:
        if p.startswith("story/data/quest_lines/") and p.endswith(".json"):
            out |= {str(v.relative_to(REPO)) for v in views.glob(f"*/{Path(p).stem}.yaml")}
    return sorted(out)


def quest_text_changed(paths: list[str]) -> bool:
    """A change that can move what a quest says of a place: a quest record, its lines, or the place database."""
    return any(p.startswith(("newworld/story/quests/", "story/data/quest_lines/", "newworld/story/data/db/",
                              "tools/places/promises.py")) for p in paths)


def tables_made(stdout: str) -> list[str]:
    """The committed table files the refresh changed: the last line it prints (the tools it runs print their own
    progress lines above it, which are not files)."""
    body = stdout[:-1] if stdout.endswith("\n") else stdout    # the list's own line ends the output
    return body.split("\n")[-1].split()


def tables_sources_changed(paths: list[str]) -> bool:
    import fnmatch
    sys.path.insert(0, str(REPO))
    from tools.newworld.worldfile import DB_SOURCES
    pats = [x.split(":", 1)[1].split("#")[0] for x in DB_SOURCES if x.startswith("src:")]
    return any(fnmatch.fnmatch(p, pat.replace("**/", "*")) or fnmatch.fnmatch(p, pat) for p in paths for pat in pats)


DIGEST_SOURCES = ("newworld/story/data/db/", "newworld/story/data/schema.sql", "tools/newworld/story_digest.py",
                  "story/design/world/index.md", "story/design/world/province.md", "story/design/world/people.md",
                  "story/design/world/regions/")


def digest_sources_changed(paths: list[str]) -> bool:
    """A change the story digest (story/design/world) is generated from: the database's tables, its schema or the
    generator; the gate remakes the digest for it, as it remakes the world tables."""
    return any(p.startswith(DIGEST_SOURCES) for p in paths)


def _draft_key(pid: str, cwd: Path) -> str:
    """What a place's draft check reads, by content: the place's files and the code (tools/), committed and not."""
    import hashlib
    g = lambda *a: subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True).stdout
    h = hashlib.sha256()
    # the place tools by content, never all of tools/: a landing anywhere in tools/ changed the key, and no result
    # was ever reused (2026-12-08: twelve keys, no hit)
    code = ("tools/places", "tools/__init__.py")
    for part in (g("rev-parse", f"HEAD:newworld/places/{pid}"), *(g("rev-parse", f"HEAD:{c}") for c in code),
                 g("rev-parse", "HEAD:newworld/places/rulings.jsonl"),
                 g("diff", "HEAD", "--", f"newworld/places/{pid}", *code, "newworld/places/rulings.jsonl"),
                 g("ls-files", "--others", "--exclude-standard", "--", f"newworld/places/{pid}", *code)):
        h.update(part.encode())
    return f"{pid}-{h.hexdigest()[:16]}"


def _faults(pid: str, cwd: Path) -> tuple[int, set[str], str]:
    """The draft check's result on these inputs: kept by what it reads, so a landing tried again on unchanged places,
    or main's result asked again, never loads the place a second time (a draft check of Helstrom holds 4 GB)."""
    keep = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "draft-results"
    f = keep / (_draft_key(pid, cwd) + ".json")
    if f.exists():
        d = json.loads(f.read_text())
        return d["rc"], set(d["faults"]), d["out"]
    r = _draft_run(pid, cwd)
    # a fault is compared by its words: a promise key (a hash of where the words are said) is no part of the fault
    faults = {re.sub(r" \([0-9a-f]{10}\)", "", ln) for ln in r.stdout.splitlines() if ln.startswith("FAIL ")}
    if r.returncode < 128:   # a check stopped by a signal judged nothing
        keep.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"rc": r.returncode, "faults": sorted(faults), "out": (r.stdout + r.stderr)[-6000:]}))
    return r.returncode, faults, r.stdout + r.stderr


def _draft_run(pid: str, cwd: Path):
    return subprocess.run([_py(), "-m", "tools.places", "draft", "check", pid, "--no-build"], cwd=cwd,
                          capture_output=True, text=True)


def draft_check(pid: str, base: str | None) -> bool:
    """The place's draft check judges the lane's change: a fault the same check finds on `base` (origin/main) is
    reported as already red on main and does not block (the shared test's table carries it); only a fault the lane's diff made blocks."""
    t = time.time()
    base = base or "origin/main"     # a main-tree commit (lane_commit) is judged as a lane is: by its own faults
    code, mine, out = _faults(pid, REPO)
    if not code:
        print(f"land gate: draft check {pid} ok ({time.time() - t:.0f}s)", flush=True)
        return True
    old: set[str] = set()
    if base and mine:
        tmp = Path(tempfile.mkdtemp(prefix="land-main-"))
        try:
            _git("worktree", "add", "-q", "--detach", str(tmp / "t"), base)
            if (tmp / "t/newworld/places" / pid / "place.json").exists():
                old = _faults(pid, tmp / "t")[1]
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", str(tmp / "t")], cwd=REPO, capture_output=True)
            shutil.rmtree(tmp, ignore_errors=True)
    new = sorted(mine - old)
    for f in sorted(mine & old):
        print(f"  already red on main (not this lane's): {f}")
    if mine and not new:
        print(f"land gate: draft check {pid} ok for this lane: {len(mine & old)} faults already red on main ({time.time() - t:.0f}s)", flush=True)
        return True
    print(f"land gate: draft check {pid} RED ({time.time() - t:.0f}s)\n" + ("\n".join(new) if new else out[-3000:]))
    print(f"land gate: fix: python -m tools.places draft check {pid} --no-build, and fix what it names", flush=True)
    return False


def preflight(base: str | None) -> list[str]:
    """Everything the lane check can refuse without building or testing, asked all at once in its first seconds and
    every refusal said, not the first only: the checks' own code behind main's, the no-assets guard, the ledgers,
    the commits' trailers (Cures, Guard, Skill, Trials, Cards; a red's lesson; a class's skill line). check_my_place
    asks it before its long run. Returns the names of the refusals."""
    red = []
    if base and (behind := tooling_behind(base)):
        print(f"land gate: rebase first: main changed what the checks run ({', '.join(behind[:4])}"
              f"{' ...' if len(behind) > 4 else ''}): `git rebase {base}`; a check already run keeps its result over it")
        red.append("rebase first")
    steps = [("no-assets guard", ["python3", "tooling/guards/no_assets.py", "--since", base or "HEAD"],
              "remove the game or mod file it names from the commit (git rm --cached <file>)", True),
             ("ledgers one row a key", [_py(), "tooling/ledgers.py", "check"],
              "python3 tooling/ledgers.py single <the file it names>, read what it kept, commit it by path", True)]
    if base:
        steps += [("nothing of another lane's undone", [*UNDOES, base], UNDOES_CURE, True),
                  ("red lesson", [_py(), "tooling/red_lesson.py", "branch", base],
                   "write how to prevent that red into the skill it belongs to (.claude/skills/), as clean recipe, in "
                   "this branch", (REPO / "tooling/red_lesson.py").exists()),
                  ("skill lessons", [_py(), "tooling/skill_lessons.py", "gate", base],
                   "name in the commit's Skill line the skill this change rewrote for the class",
                   (REPO / "tooling/skill_lessons.py").exists()),
                  ("cards named", [_py(), "tooling/card_marks.py", "check", base],
                   "add to a commit message `Cures: <card>` with its Guard, Skill (and Trials) lines, or `Open: <card> - "
                   "<why>`, or `Cards: none - <why>` (git commit --amend, or a fixup in this branch)",
                   (REPO / "tooling/card_marks.py").exists())]
    for name, cmd, cure, there in steps:
        if there and not step(name, cmd, cure):
            red.append(name)
    return red


# what gives a settlement its people, its spot or its way (tools/newworld/roadnet.py)
ROAD_SOURCES = ("newworld/sources/research/", "newworld/sources/roads/", "newworld/sources/road_corrections.json",
                "newworld/sources/travel/network.json", "tools/newworld/roadnet.py")
UNDOES = ("python3", "tooling/guards/undoes.py")
UNDOES_CURE = "write main's version of each file back, or say it is meant: `Undoes: <path> - <why>` in a commit message of the lane"
PREFLIGHT = ("no-assets guard", "ledgers one row a key", "red lesson", "skill lessons", "cards named")


def fair_share(load: float | None = None, cores: int | None = None) -> float:
    """The share of a core one task gets now, measured: the cores over the runnable tasks (the one-minute load), at
    most 1. A step's budget is spent at this rate, so a loaded machine never turns a test's speed red."""
    cores = cores or os.cpu_count() or 1
    load = os.getloadavg()[0] if load is None else load
    return min(1.0, cores / max(load, 1e-9))


def tree_cpu(pid: int) -> float:
    """The processor seconds a process and everything under it have used so far (user and system, with the children
    each has already reaped), read from /proc: what a step costs whatever else the machine is doing."""
    tick = os.sysconf("SC_CLK_TCK")
    kids: dict[int, list[int]] = {}
    use: dict[int, float] = {}
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            f = open(f"/proc/{d}/stat").read().rsplit(")", 1)[1].split()
        except (OSError, IndexError):
            continue
        kids.setdefault(int(f[1]), []).append(int(d))
        use[int(d)] = sum(int(x) for x in f[11:15]) / tick   # utime, stime, cutime, cstime
    todo, live = [pid], set()
    while todo:
        q = todo.pop()
        live.add(q)
        todo += kids.get(q, [])
    # a live child's own time is in its row; its parent's row holds only the children it has reaped
    return sum(use.get(q, 0.0) for q in live)


RED_STEPS: list[str] = []   # this run's red steps, for the second-red ledger (tooling/lane_reds.py)
WALL_FACTOR = 4   # a step whose fair-share wall time passes this many budgets is hung or asleep, not slow


def place_tool_absent(cmd: list[str]) -> bool:
    """A step that runs one of the project's modules (`-m tools...`) in a tree with no place tools: a test's own small
    repo, where every such step could only fail on the import (c12553da2's step reddened test_land.py on main)."""
    mod = cmd[cmd.index("-m") + 1] if "-m" in cmd[:-1] else ""
    return mod.startswith("tools.") and not (REPO / "tools/places").is_dir()


def step(name: str, cmd: list[str], cure: str, budget: int | None = None, share=fair_share, cpu=tree_cpu) -> bool:
    """Run one step; a step past its budget is stopped and is red: a check cut off has not passed. The budget is
    processor seconds of the step's own processes (tree_cpu), which a loaded machine does not stretch (2026-12-15: a
    120 s wall budget missed at 189 s while load ran 28 to 45, and again at load 3 on a test file that waits 78 s
    using 2 s of processor). A step that uses no processor is stopped as hung when its wall time, counted at the
    share of a core one task gets now (fair_share), passes WALL_FACTOR budgets."""
    if place_tool_absent(cmd):
        print(f"land gate: {name} not asked: this tree has no place tools", flush=True)
        return True
    t = time.time()
    p = subprocess.Popen(cmd, cwd=REPO)
    spent, last, used = 0.0, t, 0.0
    while True:
        try:
            p.wait(timeout=1.0)
            break
        except subprocess.TimeoutExpired:
            now = time.time()
            spent += (now - last) * share()
            last = now
            used = max(used, cpu(p.pid))
            if budget is not None and (used > budget or spent > budget * WALL_FACTOR):
                p.kill()
                p.wait()
                why = (f"{used:.0f}s of processor" if used > budget else f"hung or waiting: {used:.0f}s of processor in")
                print(f"land gate: {name} RED: stopped at its {budget}s budget ({why} {now - t:.0f}s of wall time), "
                      f"unfinished; the slow test is the fault (run: {cure} --durations=5; a test must not "
                      "touch a machine, write a big file or sleep)", flush=True)
                RED_STEPS.append(f"{name} (stopped at its budget)")
                return False
    print(f"land gate: {name} {'ok' if p.returncode == 0 else 'RED'} ({time.time() - t:.0f}s)", flush=True)
    if p.returncode:
        print(f"land gate: cure: {cure}", flush=True)
        RED_STEPS.append(name)
    return p.returncode == 0


def after_rebase(base: str) -> int:
    """land.sh's step after the rebase: the stamp carried over, or only the checks of what main brought in run again
    (the whole lane check only when the lane's own change moved). Prints what re-ran and why."""
    t0 = time.time()
    files, why = carry(base)
    try:
        st = json.loads(stamp_path().read_text())
        remade = remade_both(st, base)
        if not built_over(st, base):
            return 1
    except (OSError, ValueError):
        remade = []
    if remade and not makers(remade, True):
        return 1
    if remade:
        print(f"re-ran the makers of {len(remade)} made file(s) both changed")
    if files == []:
        st = json.loads(stamp_path().read_text())
        restamp(st, base)
        print(f"re-ran nothing: {why}")
        return 0
    if files is None:
        print(f"re-ran the whole lane check: {why}", flush=True)
        rc = main(["--base", base])
    else:
        st = json.loads(stamp_path().read_text())
        print(f"re-ran the checks of {len(files)} file(s): {why}", flush=True)
        rc = main(files)
        if rc == 0:
            restamp(st, base)
    print(f"({time.time() - t0:.0f} s)")
    return rc


GATE_FILES = REPO / "tooling" / "gate_files.txt"


def gate_files(repo: Path = REPO) -> list[str]:
    f = repo / "tooling" / "gate_files.txt"
    return [x.strip() for x in f.read_text().splitlines() if x.strip() and not x.startswith("#")] if f.exists() else []


def tooling_behind(base: str, repo: Path = REPO) -> list[str]:
    """The files the checks themselves run (tooling/gate_files.txt) that main changed since this lane's branch point:
    a lane on older check code runs the old checks (a new flag crashed an old check_my_place), so it rebases first.
    Any other tooling change on main never sends a lane back."""
    mb = subprocess.run(["git", "-C", str(repo), "merge-base", "HEAD", base], capture_output=True, text=True).stdout.strip()
    files = gate_files(repo)
    if not mb or not files:
        return []
    r = subprocess.run(["git", "-C", str(repo), "diff", "--name-only", mb, base, "--", *files],
                       capture_output=True, text=True)
    return r.stdout.split()


def gone(base: str | None) -> list[str]:
    """The files the lane deleted: no check reads them, but what was made from them is made again."""
    return _git("diff", "--name-only", "--diff-filter=D", f"{base}...HEAD").split() if base else []


def makers(paths: list[str], own: bool) -> bool:
    """The steps that make committed files from the changed sources, and judge nothing: the place files in canonical
    order, the world tables, the story digest, the block-shape tally. Each runs only when one of its sources is in
    `paths`, with every check on or skipped (the blackout trial skips checks, never a maker). `own`: a lane, whose
    made files are committed here; else every maker runs, the caller is told once to commit what they made, and the
    answer is False."""
    ok, owe = True, []
    if places_of(paths):   # the place files in canonical order (the draft check's round trip demands it)
        sys.path.insert(0, str(REPO / "tooling"))
        import place_stamp
        before = {p: (place_stamp.files_hash(p, REPO), place_stamp.stamped(p, REPO)) for p in places_of(paths)}
        r = subprocess.run([_py(), "-m", "tools.places.canonical", *places_of(paths)], cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            print(f"land gate: canonical order RED\n{r.stdout}{r.stderr}")
            ok = False
        elif r.stdout.strip() and own:
            commit_own(r.stdout.split(), "the place files in canonical order")
            # a reorder moves no row: the place's own check stands for the same rows (its stamp is carried)
            place_stamp.write([p for p, (h, s) in before.items() if s and place_stamp.files_hash(p, REPO) == h], REPO)
        elif r.stdout.strip():
            owe += r.stdout.split()
    if ok and (REPO / "tools/newworld/refresh.py").exists() and tables_sources_changed(paths):
        # the world tables made from the lane's changed sources, by the tool (people or stock alone: stockdb load, a
        # second; anything else: build_db under admission), so no reader ever reads tables older than their sources
        t = time.time()
        src = [p for p in paths if tables_sources_changed([p])]
        r = subprocess.run([_py(), "-c", "import sys; from pathlib import Path; from tools.newworld import refresh as R; "
                            "print(*R.refresh_tables(Path('.').resolve(), False, sys.argv[1:])[1])", *src],
                           cwd=REPO, capture_output=True, text=True)
        made = tables_made(r.stdout)
        paths = [*paths, *made]   # the digest is made from the tables: remade for these too
        print(f"land gate: world tables {'RED' if r.returncode else 'remade' if made else 'ok'} ({time.time() - t:.0f}s)", flush=True)
        if r.returncode:
            print(r.stderr[-1500:])
            ok = False
        elif made and own:
            commit_own(made, "the world tables remade from the lane's sources")
        else:
            owe += made
    if ok and (REPO / "tools/newworld/story_digest.py").exists() and digest_sources_changed(paths):
        # the story digest is generated from the database: a lane that changes a table or the generator remakes it
        r = subprocess.run([_py(), "-c", "from pathlib import Path; from tools.newworld import refresh as R; "
                            "print(*R.refresh_digest(Path('.').resolve(), False))"],
                           cwd=REPO, capture_output=True, text=True)
        made = r.stdout.split()
        print(f"land gate: story digest {'RED' if r.returncode else 'remade' if made else 'ok'}", flush=True)
        if r.returncode:
            print(r.stderr[-1500:])
            ok = False
        elif made and own:
            commit_own(made, "the story digest remade from the lane's database")
        else:
            owe += made
    if ok and any(p.startswith(TALLY_SOURCES) for p in paths):
        # the block-shape tally is made from the main-quest records: a lane that changes one remakes it here
        r = subprocess.run([_py(), "-m", "tools.questform.provingground.tally"], cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            print(f"land gate: tally RED\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
            ok = False
        elif _git("status", "--porcelain", "--", TALLY) and own:
            commit_own([TALLY], "the block-shape tally remade from the lane's records")
        elif _git("status", "--porcelain", "--", TALLY):
            owe.append(TALLY)
    if owe:
        print(f"land gate: remade from the changed sources: commit them by path with the sources: {' '.join(owe)}")
    return ok and not owe


def blackout_on() -> bool:
    sys.path.insert(0, str(REPO / "tooling"))
    try:
        import blackout
    except ImportError:
        return False
    return blackout.active()


def committed() -> bool:
    """Whether every file a check reads is in the commit, so the green stands for it; else said by name."""
    left = dirty_reads()
    if left:
        print(f"land gate: NOT STAMPED: changed while the check ran and not committed: {' '.join(left)}. Commit them, then make "
              "land again: what the change does not reach is kept")
    return not left


def blackout_gate(a, paths: list[str]) -> int:
    """The lane check under the blackout trial (tooling/blackout.py): the no-assets guard, the changed data parses, the
    makers run for the changed sources and the records plugin is built and read back; every check else is logged to the
    skipped log with the command that runs it."""
    import blackout
    ok = step("no-assets guard", ["python3", "tooling/guards/no_assets.py", "--since", a.base or "HEAD"],
              "remove the game or mod file it names from the commit (git rm --cached <file>)")
    ok = ok and (not a.base or bool(a.paths) or step("nothing of another lane's undone", [*UNDOES, a.base], UNDOES_CURE))
    bad = parse_faults([p for p in paths if p.endswith((".json", ".jsonl", ".yaml", ".yml"))]) if ok else []
    if bad:
        print("land gate: data files do not parse:\n  " + "\n  ".join(bad[:20]))
        ok = False
    ok = ok and makers(paths + (gone(a.base) if not a.paths else []), bool(a.base and not a.paths))
    if ok:
        good, why = blackout.build(REPO)
        print(f"land gate: build {'ok' if good else 'RED'}: {why}", flush=True)
        ok = good
    if ok and a.base and not a.paths:
        ok = figures_stand(paths, a.base) and built_stands(paths) and stock_stops(paths, a.base) and walking_mesh(paths) and whole_checks(paths, a.base)
    head = _git("rev-parse", "HEAD")
    whole = [_py(), "tooling/land_gate.py", *(["--base", a.base] if a.base else []), *([] if not a.paths else a.paths)]
    skipped = [(n, None) for n in PREFLIGHT if n != "no-assets guard"] + [
        ("ruff, tests, place and draft checks, promises, prose lints, stamps, papyrus/skse compiled", whole)]
    for name, cmd in skipped:
        blackout.log("land_gate", name, cmd or whole, ref=head)
    print(blackout.banner(len(skipped)))
    print("LAND GATE " + ("GREEN" if ok else "RED") + f" ({len(paths)} changed files, blackout)")
    if ok and a.base and not a.paths:
        head_stands()
        wrote = commit_tool_written()
        if wrote:
            print(f"land gate: committed what its own runs wrote: {' '.join(wrote)}")
    if ok and a.base and not a.paths and committed():
        stamp_path().write_text(json.dumps({"tree": _git("rev-parse", "HEAD^{tree}"), "patch": patch_id(a.base),
                                            "main": _git("rev-parse", a.base), "inputs": sorted(paths + gone(a.base)), "makers": True, "blackout": True,
                                            "at": time.strftime("%H:%M:%S")}))
    return 0 if ok else 1


def blackout_holds(base: str) -> int:
    """land.sh's step after the rebase under the blackout trial: no check runs again; a maker does only for a source
    of the lane's that main changed too, whose made files now stand on both changes, or for every source of the lane's
    when its lane check ran no maker (a branch from before they ran under the trial)."""
    st = json.loads(stamp_path().read_text())
    if not built_over(st, base):
        return 1
    moved = set(_git("diff", "--name-only", f"{st['main']}..{base}").split("\n"))
    both = [p for p in st["inputs"] if p in moved] if st.get("makers") else changed(base) + gone(base)
    both = sorted({*both, *remade_both(st, base)})
    if both and not makers(both, True):
        return 1
    restamp(st, base)
    print(f"re-ran the makers of {len(both)} file(s): blackout" if both
          else "re-ran nothing: blackout (tooling/blackout.py)")
    return 0


def main(argv=None) -> int:
    global _HEAD, _LOCK
    outer = _HEAD is None
    try:
        return _main(argv)
    finally:
        if outer:      # the check is over (a check inside a landing's step leaves the landing's own hold standing)
            _HEAD = None
            if _LOCK is not None:
                _LOCK.close()
                _LOCK = None


def _main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base")
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--holds", metavar="BASE", help="exit 0 when the last green lane check still stands over BASE")
    ap.add_argument("--preflight", nargs="?", const="", metavar="BASE", help="only what can be refused without building, "
                    "all at once (check_my_place asks it before its long run)")
    ap.add_argument("--tests-since", metavar="COMMIT", help="the shared test's step: every test the changes since COMMIT "
                    "reach, uncapped; each red said as `  RED unit test <file>`")
    ap.add_argument("--tests-carry", metavar="TEST", action="append", default=[], help="with --tests-since: a test file "
                    "red when last judged: run only if the changes reach it or changed it, else said red again with no run")
    ap.add_argument("--tests-also", metavar="TEST", action="append", default=[], help="with --tests-since: a test file to "
                    "run as well (one still red when the tests were last judged)")
    ap.add_argument("--unread", choices=["voids", "lands"], help="land.sh's question over the file names on its input: exit 0 "
                    "when none voids a green check (voids), or when the landing commits them all itself (lands)")
    ap.add_argument("--tooling-behind", metavar="BASE", help="exit 1, said why, when main changed a file the checks run "
                    "since this lane began (check_my_place asks it in its first second)")
    a = ap.parse_args(argv)
    if a.unread:
        files = sys.stdin.read().split()
        ok = unread(files) if a.unread == "voids" else all(LANDS_ITSELF.match(f) for f in files)
        return 0 if ok and not parse_faults([f for f in files if f.endswith((".json", ".jsonl"))]) else 1
    if (a.tooling_behind or a.preflight is not None) and blackout_on():
        import blackout
        blackout.log("land_gate", "preflight" if a.preflight is not None else "rebase first (checks' code behind main)",
                     [_py(), "tooling/land_gate.py", *(["--preflight", a.preflight] if a.preflight is not None
                                                      else ["--tooling-behind", a.tooling_behind])])
        print(blackout.banner(1))
        print("land gate preflight: ok (blackout)")
        return 0
    if a.tooling_behind:
        behind = tooling_behind(a.tooling_behind)
        if behind:
            print(f"rebase first: main changed what the checks run ({', '.join(behind[:4])}{' ...' if len(behind) > 4 else ''}): "
                  f"`git rebase {a.tooling_behind}`, then run the check")
        return 1 if behind else 0
    if a.holds or (a.base and not a.paths):   # the forms that commit and stamp: one at a time in a worktree
        global _HEAD
        lock_worktree()
        _HEAD = None
        head_stands()
        _HEAD = _git("rev-parse", "HEAD")
        if not a.holds and (left := dirty_reads()):
            print(f"LAND GATE REFUSED: not committed: {' '.join(left)}. A green check would stand for no commit: commit them by "
                  "path, then make land")
            return 2
    if a.holds and blackout_on():
        return blackout_holds(a.holds)
    if a.holds:
        return after_rebase(a.holds)
    if a.base and not a.paths and (why := holds(a.base)):
        if bad := parse_faults([f for f in changed(a.base) if UNREAD.match(f) and f.endswith((".json", ".jsonl"))]):
            print("LAND GATE RED: data files do not parse:\n  " + "\n  ".join(bad))
            return 1
        restamp(json.loads(stamp_path().read_text()), a.base)   # the stamp names this tree, so land.sh lands it
        print(f"LAND GATE GREEN (stands: {why})")
        return 0
    if a.tests_since:
        paths = subprocess.run(["git", "-C", str(REPO), "diff", "--name-only", f"{a.tests_since}..HEAD"],
                               capture_output=True, text=True).stdout.split()
        tests = [t for t in tests_for(paths, cap=10_000) if (REPO / t).exists()]
        # and the tests still red at the commit they were last judged at (the shared test passes them: --tests-also)
        tests += [t for t in a.tests_also if t not in tests and (REPO / t).exists()]
        print(f"unit tests the changes since {a.tests_since[:9]} reach: {len(tests)}")
        red = []
        for t in a.tests_carry:   # red when last judged, and nothing that could cure it has moved: red as it was
            if t not in tests and t not in paths and (REPO / t).exists():
                red.append(t)
                print(f"  RED unit test {t}: red as it was at {a.tests_since[:9]}: nothing the changes reach it by has moved")
        for t in tests:
            r = subprocess.run([_py(), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-m", "not deploy", t], cwd=REPO,
                               capture_output=True, text=True)
            if r.returncode not in (0, 5):
                red.append(t)
                print(f"  RED unit test {t}: " + " | ".join(ln for ln in r.stdout.splitlines() if ln.startswith("FAILED"))[:300])
        return 1 if red else 0
    if a.preflight is not None:
        red = preflight(a.preflight or None)
        print(f"land gate preflight: {'RED: ' + ', '.join(red) if red else 'ok'}")
        return 1 if red else 0
    paths = a.paths or changed(a.base)
    if a.base and not a.paths and (REPO / "tooling/rulings_ledger.py").exists():
        sys.path.insert(0, str(REPO / "tooling"))   # said, never a red: the lane's ledger of the owner's rulings
        import rulings_ledger
        if w := rulings_ledger.lane_warning(paths, _git("rev-parse", "--abbrev-ref", "HEAD")):
            print(f"land gate: {w}")
    if blackout_on():
        return blackout_gate(a, paths)
    red = preflight(a.base)   # every refusal that needs no build, all at once, before anything long
    if red:
        print(f"LAND GATE RED (preflight: {', '.join(red)})")
        if a.base and not a.paths:
            sys.path.insert(0, str(REPO / "tooling"))
            import lane_reds
            lane_reds.record(_git("rev-parse", "--abbrev-ref", "HEAD"), red)
        return 1
    subprocess.run(["bash", str(REPO / "tooling/git_merge_setup.sh")], capture_output=True)   # every rebase merges by rows
    ok = True
    # the no-assets guard, the ledgers and the commits' trailers were asked in the preflight
    py = [p for p in paths if p.endswith(".py")]
    ruff = Path.home() / ".argonia" / "venv" / "bin" / "ruff"
    if ok and py:
        ok = step("ruff", [str(ruff) if ruff.exists() else "ruff", "check", "-q", *py], f"ruff check --fix {' '.join(py)}")
    if a.base:
        # a tool's code changed with no output version bumped: the shared test keys a step by its version alone, so
        # say it (a warning: the deploy check remakes everything whatever the versions; tools/output_versions.json)
        sys.path.insert(0, str(REPO))
        try:   # a tree without the versions (a test's small repo) has nothing to warn of
            from tools import output_versions
            warns = output_versions.unbumped(paths, _git("log", "--format=%B", f"{a.base}..HEAD"))
        except (ImportError, OSError, ValueError):
            warns = []
        for w in warns:
            print(f"WARNING output version: {w} changed and its version in tools/output_versions.json is not bumped: "
                  "bump it with the reason, or put `Output: none - <why>` in the commit")
    tests = tests_for(paths)
    held = mains_red(paths)
    for t in [t for t in tests if t in held]:
        print(f"  already red on main (not this lane's; the shared test recorded it at {held[t][:9]}): {t}: not run here")
    tests = [t for t in tests if t not in held]
    if ok and tests:
        ok = step(f"tests ({len(tests)} files)", [_py(), "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "-m", "not deploy", *tests],
                  f"{_py()} -m pytest -q {' '.join(tests)}", budget=TEST_BUDGET)
    if ok and "tools/newworld/worldfile.py" not in paths and (stages := world_stages_of(paths)):
        ok = step(f"world stages' reads ({len(stages)})", [_py(), "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                  *(f"tools/tests/test_newworld_worldfile.py::test_each_stage_reads_the_code_its_tool_runs_on[{n}]" for n in stages)],
                  "add each file it names to that stage's `reads` in tools/newworld/worldfile.py")
    if ok and {"newworld/sources/built_world.json", "newworld/sources/world_edits.jsonl"} & set(paths):
        import whose_tree
        # written by an edit alone (tools/newworld/edit.py): a record changed by hand would take in what nobody asked for
        ok = step("built world", [_py(), "-m", "tools.newworld.built", "check", "--out", str((whose_tree.main_tree(REPO) or REPO) / "out/newworld")],
                  "make the change by tools/newworld/edit.sh in the main tree, and leave these two files to it")
    if ok and any(p.startswith("skse/") for p in paths):
        ok = step("skse", ["bash", "skse/check.sh"], "bash skse/check.sh, and fix the C++ test it names")
    if ok and any(plugin_cpp(p) for p in paths):
        # a plugin's own C++ (beyond the Linux-tested core) is compiled by the game's toolchain before it lands: the
        # build VM has no Windows headers, so the play machine compiles it (never while a walk is live)
        ok = step("skse compiled", [_py(), "-c", "import sys; sys.path.insert(0, 'tooling'); import land_gate as G; "
                                    "sys.exit(0 if G.skse_compiled() else 1)"],
                  "infra/gpu-box/skse_build.sh build in this lane (it starts the play machine; refused while a walk is "
                  "live: compile after it ends), then make land again")
    if ok and any(p.startswith("newworld/places/") for p in paths):
        # a source row cleared while a drafted place's room is copied from it fails that place's plan and the plugin that
        # must hold it; a fifth of a second
        ok = step("sources in use", [_py(), "-m", "tools.places.sources_in_use"],
                  "put back the row it names: a source leaves the list only when no drafted place names it")
    if ok and any(p in BANNER_SOURCES for p in paths):
        # a banner made or changed lands with its emblem shown on its cloth, as the shared test reads it
        ok = step("banners check", [_py(), "-m", "tools.newart.banners", "check"],
                  "python -m tools.newart.banners check, and cure what it names by the skill banner-make")
    ok = ok and built_stands(paths)
    if ok and (REPO / "tooling/every_place_stamp.py").exists():
        # a change to an input every place's built check stands on lands with those checks made again, or with the
        # input kept out of the stamp (a check-only table): else the shared test goes red on every place at once
        ok = step("every place's check stands", [_py(), "tooling/every_place_stamp.py", "check", *paths],
                  "run tooling/check_my_place.sh <place> for each place it names (under tooling/job_guard.sh), or move "
                  "what only a check reads into a file the build never reads (newworld/sources/stock/reach.json)")
    if ok and a.base and any(p == "newworld/places/rulings.jsonl" or p.endswith("/rulings.jsonl") and p.startswith("newworld/places/")
                             for p in paths):
        # a ruling row gaining a machine rule lands with every place it reaches holding it, or owing its findings
        ok = step("new machine rules hold", [_py(), "-m", "tools.places", "rulings", "--new-rules", a.base],
                  "cure each place the rule names in this change, or owe its findings in the place's owed list")
    if ok and scripts_changed(paths):
        # a changed script lands compiled: the compile is the lane's, never left for the shared test to find
        # while a walk is live the compile is refused (nothing is sent to the play machine): said, never a red of
        # the lane; the compile is owed and runs once the walk ends
        r = subprocess.run(["env", "PAPYRUS_CHECK_ONLY=1", "bash", "infra/gpu-box/records_jobs.sh", "papyrus"],
                           cwd=REPO, capture_output=True, text=True)
        if r.returncode == PAPYRUS_WALK_LIVE:
            print(papyrus_owed_banner(r.stdout.strip().removeprefix("papyrus: ")))
        else:
            ok = step("papyrus compiled", ["env", "PAPYRUS_CHECK_ONLY=1", "bash", "infra/gpu-box/records_jobs.sh", "papyrus"],
                      "infra/gpu-box/records_jobs.sh papyrus (it starts the play machine when off and stops it after; "
                      "refused while the owner streams or a walk is live), then make land again")
    if ok and a.base and not a.paths:
        ok = whole_checks(paths, a.base)
    own = bool(a.base and not a.paths)   # a lane's check commits what its own steps write; a main-tree commit is told
    ok = ok and makers(paths + (gone(a.base) if own else []), own)
    if ok and any(p.startswith(ROAD_SOURCES) for p in paths):
        # a settlement, a fort or a road changed: every one with people still has a road or a marked way (two seconds)
        ok = step("every settlement has a way", [_py(), "-m", "tools.newworld.roadnet", "check"],
                  "a `link` row of newworld/sources/road_corrections.json for a road, or a row of "
                  "newworld/sources/roads/ways.jsonl for a way that is none (world-build, changes.md, Roads)")
    if ok and (REPO / "tools/argonia_world/times_ago.py").is_file() and any(
            p.startswith(("story/", "newworld/story/")) for p in paths):
        # no changed line, entry or note dates a thing from now ("a month ago"): the changed files only
        from tools.argonia_world import times_ago
        read = [p for p in paths if times_ago.mode_of(p) != "none"]
        if read:
            ok = step("no set time before now", [_py(), "-m", "tools.argonia_world.times_ago", "check", *read],
                      "say what happened with no date, or \"recently\" (owner-bar, People and talk, B81); a daily round or "
                      "a time the game keeps gets its row in story/data/times_ago_allow.json")
    texts = [p for p in paths if (REPO / p).is_file()]
    if ok and texts and (REPO / "story/design/retired-names.json").exists():
        # a retired faction or office name in a changed file (the deploy check's names family, cut to the change)
        r = subprocess.run([_py(), "-c", "import sys; from pathlib import Path; from tools.newworld import consistency as C; "
                            "[print(f'{f.evidence}: {f.what}') for f in C.retired_names_in(Path('.').resolve(), sys.argv[1:])]",
                            *texts], cwd=REPO, capture_output=True, text=True)
        bad = r.returncode != 0 or bool(r.stdout.strip())
        print(f"land gate: retired names {'RED' if bad else 'ok'}", flush=True)
        if bad:
            print(f"{r.stdout}{r.stderr[-1500:]}land gate: cure: write the current name (story/design/retired-names.json "
                  "gives it, with each name's allowed senses)")
            ok = False
    recs = directions_records(paths, a.base) if ok else []
    if recs:
        ok = step(f"directions bookkeeping ({len(recs)} quests)",
                  [_py(), "-m", "tools.questform.directions", "check", *recs],
                  "python -m tools.questform.directions check <record>: a sending stage without `sends`, a journal "
                  "entry or a written teller's line (bookkeeping only; the directions themselves are checked by the "
                  "quest-review agent; docs/design/quest-form.md, Directions)")
    # a place's talk store, or its scenes (a hearing's outcome is told in its talk: talk_names hearings),
    talk = sorted({p.split("/")[3] for p in paths if p.startswith("newworld/story/talk/") and p.count("/") >= 4}
                  | {p.split("/")[3][:-5] for p in paths if p.startswith("newworld/story/scenes/") and p.endswith(".yaml")
                     and (REPO / "newworld/story/talk" / p.split("/")[3][:-5]).is_dir()}
                  # or its walk rows (a stand that asks someone a topic is checked against the talk)
                  | {p.split("/")[2] for p in paths if p.startswith("newworld/places/") and p.endswith("/walk-faults.jsonl")
                     and (REPO / "newworld/story/talk" / p.split("/")[2]).is_dir()})
    if ok and talk:
        ok = step(f"place talk ({len(talk)} places)",
                  [_py(), "-m", "tools.argonia_world.talk_check", *[a for t in talk for a in ("--place", t)]],
                  "python -m tools.argonia_world.talk_check --place <place>: a name, a talk file without its person, or a "
                  "shared answer that names one of the people who say it (give that person their own answer to the "
                  "topic: dialogue-write section 4, talk-write rule 1), or a hearing's outcome not yet in the talk "
                  "(python3 -m tools.argonia_world.talk_names hearings --place <place>)")
    scened = sorted({p.split("/")[3][:-5] for p in paths if p.startswith("newworld/story/scenes/") and p.endswith(".yaml")
                     and p.split("/")[3] != "formids.json"})
    if ok and scened:
        ok = step(f"scenes ({len(scened)} places)", [_py(), "-m", "tools.questform.scenes", "check", *scened],
                  "python -m tools.questform.scenes check <place>: a scene's rules, or lines changed since a reader with no "
                  "brief last followed them (dialogue-write section 6: scenes listen <place> <id>, then --pass)")
    if ok and quest_text_changed(paths):
        ok = step("places' promises (quest text)", [_py(), "-m", "tools.places", "promises", "--quest-text"],
                  "a place's promise row says quest text that changed: python -m tools.places promises <place> --fill, "
                  "then judge and write each row by hand against the new words (place-story; consistency.md)")
    if ok and (REPO / "tools/places/promises_all.py").exists():   # every place's promises, about 3 s
        main_faults = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "main-promise-faults.json"
        ok = step("every place's promises", [_py(), "-m", "tools.places.promises_all", "--new-against",
                                             str(main_faults)],
                  "this change breaks a place's promise list (above): python -m tools.places promises <place> --check, "
                  "then fix the quest, station or place row it reads (place-story)")
    if ok and places_of(paths):   # every accepted entry holds wherever the place is checked (seconds, no build)
        from tools.places import accept
        bad_acc = [f for pid in places_of(paths) for f in accept.faults(REPO / "newworld/places" / pid)]
        for f in bad_acc:
            print(f"land gate: {f}")
        if bad_acc:
            print("land gate: cure: python -m tools.places accept <place> --check <check> --ids ... --why ... --still FILE",
                  flush=True)
            ok = False
    if ok and places_of(paths):   # the rows this branch changed and the rules they reach; main's findings apart
        ok = step(f"place rows changed ({', '.join(places_of(paths))})",
                  [_py(), "-m", "tools.places.lanecheck", *places_of(paths), "--base", a.base or "origin/main"],
                  "python -m tools.places.lanecheck <place>: mend each FAIL line (this branch's own); a line marked "
                  "main's is not this branch's and never blocks", budget=PLACE_BUDGET)
    undrafted = [s for s in stocked(paths) if s not in places_of(paths)]
    if ok and undrafted:   # a place stocked or peopled with no draft yet: its stock rules alone
        ok = step(f"stock rows changed ({', '.join(undrafted)})",
                  [_py(), "-m", "tools.places.lanecheck", *undrafted, "--base", a.base or "origin/main"],
                  "python -m tools.places.stock.rules <place> names each row and its rule (place-stock)")
    if ok and any(p.startswith(STOCK_RULES) for p in paths):   # a rule or a scale changed: every place, under a minute
        ok = step("the stock rules at every place", [_py(), "-m", "tools.places.stock.rules"],
                  "python -m tools.places.stock.rules names each break: cure it in the stock source, or, for a new rule, "
                  "owe it (--owe <place>) and tell the place's agent")
    if ok and any(p.startswith("newworld/story/quests/") or p == "tools/places/stock/rules.py" for p in paths):
        ok = step("quest rewards are ordinary items", [_py(), "-m", "tools.places.stock.rules", "--quests"],
                  "python -m tools.places.stock.rules --quests names each reward (quest-write)")
    if ok and any(p.startswith(("story/design/quests/lines/", "newworld/story/quests/main/")) or p == "tools/questform/titles.py"
                  for p in paths):
        ok = step("quest titles are not all built alike", [_py(), "-m", "tools.questform.titles"],
                  "python -m tools.questform.titles names the line and its habit: retitle the quests (story-line, A title)")
    if ok and stands_changed(paths):   # every drafted place, about 7 s
        ok = step("goods on show at every trader's stand", [_py(), "-m", "tools.places.displays"],
                  "python -m tools.places.displays names each piece: take out what the trader does not sell, or lay "
                  "what they do (place-stock, Goods on show)")
    if ok and any(p.startswith("newworld/sources/research/") or p == "tools/newworld/place_record.py" for p in paths):
        ok = step("each changed place in the one form", [_py(), "-m", "tools.newworld.place_record", "check", "--base", a.base or "HEAD"],
                  "python -m tools.newworld.place_record check --base <base> lists each fault: a field that is not of the form, a fact "
                  "stored twice, a section over its words (docs/design/place-record.md; place-research)")
    if ok and any(p.startswith("newworld/sources/research/") for p in paths):
        # the record prose this change wrote: the linter's mechanical bans on new and changed sentences only (those not
        # yet rewritten are listed by --all, never blocking); every other writing rule is a reader agent's
        ok = step("record prose (new and changed fields)", [_py(), "-m", "tools.newworld.prose_lint", "--base", a.base or "HEAD"],
                  "python -m tools.newworld.prose_lint --base <base> lists each field and ban: rewrite that field whole "
                  "(text-review skill)")
    if ok and any(p.startswith("newworld/sources/research/places/") and p.endswith(".json") for p in paths):
        ok = step("sellers' goods (changed places)", [_py(), "-m", "tools.newworld.seller_lint", "--base", a.base or "HEAD"],
                  "python -m tools.newworld.seller_lint --base <base> lists each row: name goods the player can use "
                  "(place-research, step 8)")
    if ok and any(p.startswith("newworld/sources/research/places/") or p == "tools/newworld/economy_gives.py" for p in paths):
        ok = step("what a place lives on and what it gives agree (changed places)",
                  [_py(), "-m", "tools.newworld.economy_gives", "--base", a.base or "HEAD"],
                  "python -m tools.newworld.economy_gives --base <base> lists each place: what its economy line offers is a give, "
                  "and a give of a trade the line has dropped goes (place-research, step 8)")
    if ok and any(p.startswith("newworld/sources/research/places/") or p == "tools/newworld/discovery.py" for p in paths):
        ok = step("every minor place a discovery of its own (changed places)",
                  [_py(), "-m", "tools.newworld.discovery", "check", "--base", a.base or "HEAD"],
                  "python -m tools.newworld.discovery check --base <base> lists each repeat: write the one thing found only "
                  "there (place-research, A minor place is a discovery)")
    if ok and any(p.startswith("newworld/sources/research/places/") or p == "tools/newworld/place_names.py" for p in paths):
        ok = step("every new place name grounded", [_py(), "-m", "tools.newworld.place_names", "check", "--base", a.base or "HEAD"],
                  "python -m tools.newworld.place_names check --base <base> lists each name: build it from attested words and write "
                  "`name_from` (docs/design/places-of-wonder.md, Names)")
    if ok and any(p.startswith(("newworld/sources/research/places/", "newworld/sources/own/kit_statics/")) or p in (
            "tools/newworld/place_designs.py", "tools/newworld/outlines.py", "newworld/places/kits.jsonl",
            "newworld/story/data/db/place.jsonl") for p in paths):
        ok = step("every place designed, no two outlines alike", [_py(), "-m", "tools.newworld.place_designs", "check"],
                  "python -m tools.newworld.place_designs check lists each pair: change the mass, height or roof line of "
                  "one (docs/design/province-silhouettes.md, section 7)")
    if ok and any(p.startswith(("newworld/sources/research/", "newworld/sources/styles/", "newworld/sources/wfc/"))
                  for p in paths):
        ok = step("building style in one home, agreeing with every town's look", [_py(), "-m", "tools.newworld.stylesdb", "check"],
                  "python -m tools.newworld.stylesdb check names each place or file: correct the culture's row in "
                  "building_styles.jsonl, or give the place its own row from its record's words (place-research, step 1)")
    if ok and any(p.startswith("newworld/sources/magic/") or p.startswith("newworld/sources/stock/places/")
                  or p == "tools/newworld/spell_ways.py" for p in paths):
        ok = step("every player spell has a way", [_py(), "-m", "tools.newworld.spell_ways", "check"],
                  "python -m tools.newworld.spell_ways check lists each spell: add its seller row to sellers.json or a "
                  "site to magic.json tomes_found, then `python -m tools.newworld.spell_ways run` (place-stock, Magic in stock)")
    if ok and any(p == "newworld/story/data/db/place_give.jsonl" or p.endswith("/people.jsonl")
                  or (p.startswith("newworld/story/talk/") and p.endswith(".tsv"))
                  or (p.startswith("newworld/sources/research/") and p.endswith(".json")) for p in paths):
        # a person's service copies the record's give word for word: a reworded give leaves the copy behind; a
        # trader's own Services line says the hours their day trades (a talk rewrite never makes the game files)
        ok = step("services match the record (every place)", [_py(), "-m", "tools.places.services_match"],
                  "python -m tools.places draft people <place> reads each person's services from the record again")
    if ok and any(p.startswith("story/data/sick-hist-") or p.endswith("/states.jsonl") for p in paths):
        ok = step("sick Hist", [_py(), "-m", "tools.places.sick_hist"],
                  "python -m tools.places.sick_hist names the line or village; fix the line's stage or build the state")
    if ok and any("formids" in p or p.startswith("tools/savecarry/") for p in paths):
        # the owner's save names records by form id: a landed key never moves, goes or gives its id away
        ok = step("save-safe form ids", [_py(), "-m", "tools.savecarry.compat", "--base", a.base or "origin/main"],
                  "python -m tools.savecarry.compat names each key: give it back its id, or record a removal in "
                  "tools/savecarry/gone.jsonl (docs/design/save-carry.md)")
    bad = parse_faults([p for p in paths if p.endswith((".json", ".jsonl", ".yaml", ".yml"))]) if ok else []
    if bad:
        print("land gate: data files do not parse:\n  " + "\n  ".join(bad[:20]))
        ok = False
    print("LAND GATE " + ("GREEN" if ok else "RED") + f" ({len(paths)} changed files)")
    if not ok and a.base and not a.paths:
        sys.path.insert(0, str(REPO / "tooling"))
        import lane_reds
        lane_reds.record(_git("rev-parse", "--abbrev-ref", "HEAD"), RED_STEPS)
    if ok and a.base and not a.paths:
        head_stands()
        wrote = commit_tool_written()
        if wrote:
            print(f"land gate: committed what its own runs wrote: {' '.join(wrote)}")
    if ok and a.base and not a.paths and committed():
        stamp_path().write_text(json.dumps({"tree": _git("rev-parse", "HEAD^{tree}"), "patch": patch_id(a.base), "main": _git("rev-parse", a.base),
                                            "inputs": inputs_of(paths, tests), "at": time.strftime("%H:%M:%S")}))
    return 0 if ok else 1


if __name__ == "__main__":
    os.environ.setdefault("PAGES_DEFERRED", "1")
    os.environ.setdefault("CPU_TURN_OFF", "1")   # two minutes of small work never queues behind a full run
    sys.exit(main())
