"""python -m tools.places finalise <place_id> <save_id>: the owner's save into the place, the build, the lessons,
the report (docs/design/place-studio.md, Finalise).

Seven steps: record, build, commit, atlas, learn, talk, report. Each writes `<step>.done` under out/places/runs/<run_id>/ when it ends; a
rerun skips every step with a stamp, so a run killed anywhere resumes at the first step without one. state.json is
what the studio reads (`read_run`); run.log is the log. `start` launches the chain under tooling/job_guard.sh.

Record writes the save into the place files and build seats, builds and checks them, both without a commit; commit
then puts the place files, the save and the sources into main in one commit that the normal gate passes, because the
built check is current by then. A commit of place files moves the Atlas behind: the atlas step builds its page again
and, since only an agent can publish it, asks one (a notice in state/notices.jsonl, read by the tick) to publish and mark it.

A conflict in the save stops the chain at record (nothing is applied; the save is untouched). A failed build or
check does not: the edits stay recorded and the report says what failed and what it means. A lessons agent that
fails or runs over budget leaves the skill as it was; the chain completes and the report says how to rerun it
(`--relearn`). The talk step writes general lines for each of the place's people still without them (talk-write);
a person whose writer fails stays without lines, the others keep theirs, and `--retalk` writes the rest.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shlex
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Callable

from tools.places import change_notes, edits

CODE_REPO = Path(__file__).resolve().parents[2]
STEPS = ("record", "build", "commit", "atlas", "learn", "talk", "report")
BUDGET_USD = 30.0   # the owner was told 1 to 2% of the weekly allowance per finalise (1% is about $19)
MAX_TURNS = 60
COMMIT_TRIES, COMMIT_WAIT_S = 4, 3.0   # the studio server commits saves and notes in this tree while the chain runs
VENV_PY = Path.home() / ".argonia/venv/bin/python"
PY = str(VENV_PY) if VENV_PY.exists() else sys.executable   # the project's interpreter, as the Makefile picks it


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Run:
    def __init__(self, repo: Path, place_id: str, save_id: str, run_id: str | None = None,
                 skill: Path | None = None, deploy: bool = True):
        self.deploy = deploy   # False: the build step leaves the place layer's deploy to a later, single deploy
        self.repo = Path(repo).resolve()
        self.place_id, self.save_id = place_id, save_id
        self.run_id = run_id or f"{place_id}.{save_id}"
        self.dir = self.repo / "out/places/runs" / self.run_id
        self.place = self.repo / "newworld/places" / place_id
        self.save_path = self.place / "edits" / f"{save_id}.json"
        self.skill = (Path(skill) if skill else self.repo / ".claude/skills/place-system/SKILL.md").resolve()
        self.fixes = self.repo / "docs/skill-fixes.md"
        self.draft_skill = self.dir / "place-system.SKILL.md"   # the agent's rewrite of the map, put in place by finalise
        # content edits teach their own recipes, not the building one: who a person is (identity.edit) teaches
        # place-people, what a thing holds (stock.*) teaches place-stock
        self.people_skill = self.repo / ".claude/skills/place-people/SKILL.md"
        self.draft_people_skill = self.dir / "place-people.SKILL.md"
        self.stock_skill = self.repo / ".claude/skills/place-stock/SKILL.md"
        self.draft_stock_skill = self.dir / "place-stock.SKILL.md"
        self.dir.mkdir(parents=True, exist_ok=True)

    # ---- state ----
    def state(self) -> dict:
        p = self.dir / "state.json"
        if p.exists():
            return json.loads(p.read_text())
        return {"run_id": self.run_id, "place_id": self.place_id, "save_id": self.save_id, "state": "running",
                "step": STEPS[0], "steps": {}, "started": now(), "report": None}

    def put(self, **kw) -> dict:
        st = self.state()
        steps = kw.pop("steps", {})
        st["steps"].update(steps)
        st.update(kw, updated=now())
        tmp = self.dir / "state.json.tmp"
        tmp.write_text(json.dumps(st, indent=1))
        tmp.replace(self.dir / "state.json")
        return st

    def log(self, msg: str) -> None:
        line = f"{now()} {msg}"
        print(line, flush=True)
        with open(self.dir / "run.log", "a") as f:
            f.write(line + "\n")

    def done(self, step: str):
        p = self.dir / f"{step}.done"
        return json.loads(p.read_text()) if p.exists() else None

    def stamp(self, step: str, result: dict) -> None:
        (self.dir / f"{step}.done").write_text(json.dumps(dict(result, at=now()), indent=1))
        self.put(steps={step: result})

    # ---- git ----
    def git(self, *args, check=True) -> str:
        return subprocess.run(["git", "-C", str(self.repo), *args], check=check, capture_output=True,
                              text=True).stdout.strip()

    def commit(self, msg: str, paths: list[Path]) -> str | None:
        rel = [str(Path(p).resolve().relative_to(self.repo)) for p in paths]
        if not self.git("status", "--porcelain", "--", *rel):
            return None
        lane = self.repo / "tooling/lane_commit.sh"
        if lane.exists() and os.environ.get("FINALISE_PLAIN_COMMIT") != "1":
            # the owner's edits may put a file back as it once was or take a room's files away: both are deliberate
            # here, so the guard against a stale tree undoing recent work is told so
            # another commit in the tree at the same moment (the studio server's, of a note or a save) takes git's
            # lock or carries these very files: wait and look again rather than fail the chain
            for attempt in range(COMMIT_TRIES):
                r = subprocess.run([str(lane), "-m", msg, "--", *rel], cwd=self.repo, capture_output=True, text=True,
                                   env=dict(os.environ, LANE_ALLOW_REVERT="1"))
                self.log(r.stdout.strip() + r.stderr.strip())
                if r.returncode == 0 or not self.git("status", "--porcelain", "--", *rel):
                    break
                if attempt + 1 == COMMIT_TRIES:
                    raise RuntimeError(f"lane_commit failed: {r.stderr.strip() or r.stdout.strip()}")
                time.sleep(COMMIT_WAIT_S * (attempt + 1))
        else:
            self.git("add", "--", *rel)
            self.git("commit", "-q", "-m", msg + "\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>",
                     "--", *rel)
        return self.git("rev-parse", "HEAD")


def crash_point(step: str) -> None:
    """Test hook: FINALISE_CRASH_IN=<step> kills this process mid-step, as a stopped machine would."""
    if os.environ.get("FINALISE_CRASH_IN") == step:
        os.kill(os.getpid(), signal.SIGKILL)


# ---------- 1. record ----------

def step_record(run: Run) -> dict:
    save = json.loads(run.save_path.read_text())
    edits.check_save(save, run.place_id)
    files = edits.load_place(run.place)
    after = run.dir / "after.json"
    if save["save_id"] in files["place"].get("saves_applied", []):
        run.log("record: the save is already in the place files (a resumed run)")
    elif after.exists():   # a run stopped while writing: the same files again, never the save over half of them
        edits.write_place(run.place, json.loads(after.read_text()))
        run.log("record: the applied save written again (a resumed run)")
    else:
        (run.dir / "before.json").write_text(json.dumps(files, sort_keys=True))
        src = edits.bundle_source(run.repo / "out/places/bundles")
        out = edits.apply_save(files, save, src)
        tmp = run.dir / "after.json.tmp"
        tmp.write_text(json.dumps(out))
        tmp.replace(after)
        edits.write_place(run.place, out)
        run.log(f"record: {len(save['ops'])} edits applied to {run.place.relative_to(run.repo)}")
    crash_point("record")
    if not save.get("final"):
        save["final"] = True
        tmp = run.save_path.with_name(f".{run.save_path.name}.tmp")   # whole or not at all, as the studio wrote it
        tmp.write_text(json.dumps(save, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(run.save_path)
    sources = [p for p in edits.source_paths(run.place, files).values() if p.exists() and p.resolve().is_relative_to(run.repo)]
    calls = [op.get("call", "fault") for op in save["ops"]]
    content = [op for op in save["ops"] if op["op"] in edits.CONTENT_OPS]
    res = {"status": "ok", "paths": [rel(run, p) for p in [run.place, *sources]], "ops": len(calls),
           "faults": calls.count("fault"), "taste": calls.count("taste"), "content": len(content)}
    if content:
        res["stock"] = reload_stock(run, content)
        res["paths"] += res["stock"].pop("paths", [])
    return res


def rel(run: Run, p: Path) -> str:
    return str(Path(p).resolve().relative_to(run.repo))


def stockdb_cmd(run: Run, verb: str) -> list[str] | None:
    """`python -m tools.newworld.stockdb <verb>` in the repo (FINALISE_STOCK_CMD stands in for it in a test)."""
    override = os.environ.get("FINALISE_STOCK_CMD")
    if override:
        return shlex.split(override) + [verb, str(run.repo)]
    if not (run.repo / "tools/newworld/stockdb.py").exists():
        return None
    return [PY, "-m", "tools.newworld.stockdb", verb]


def reload_stock(run: Run, content: list[dict]) -> dict:
    """The owner's content edits are in the people and stock sources: measure any item no source named before
    (`stockdb items`), reload the tables from the sources (`stockdb load`); the commit step commits them with the place. A failure stops
    the chain here; a rerun finds the save recorded and reloads again."""
    items_p = run.repo / "newworld/sources/stock/items.json"
    known = {i["id"] for i in json.loads(items_p.read_text()).get("items", [])} if items_p.exists() else set()
    named = {it["item"] for op in content for k in ("container", "loose", "possessions", "trader", "before")
             for row in [op.get(k)] if isinstance(row, dict)
             for it in (row.get("items") or ([{"item": row["item"]}] if row.get("item") else []))}
    verbs = (["items"] if named - known else []) + ["load"]
    if stockdb_cmd(run, "load") is None:
        run.log("record: the stock tables were not reloaded (tools/newworld/stockdb.py is not in this repository)")
        return {"status": "not available yet", "new_items": sorted(named - known)}
    for verb in verbs:
        cmd = stockdb_cmd(run, verb)
        run.log("record: " + shlex.join(cmd))
        r = subprocess.run(cmd, cwd=run.repo, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip()
        with open(run.dir / "run.log", "a") as f:
            f.write(out[-4000:] + "\n")
        if r.returncode:
            raise RuntimeError(f"stockdb {verb} failed (rc {r.returncode}): {out.splitlines()[-1] if out else ''}")
    paths = [rel(run, p) for p in (items_p, run.repo / "newworld/story/data/db") if p.exists()]
    return {"status": "ok", "ran": verbs, "new_items": sorted(named - known), "paths": paths}   # committed by `commit`


# ---------- 2. build ----------

def verb_available(repo: Path, verb: str) -> bool:
    return (repo / "tools/places" / f"{verb}.py").exists() or (repo / "tools/places" / verb / "__init__.py").exists()


def build_plan(repo: Path, place_id: str, why: str) -> list[tuple[str, list[str]]]:
    """The build step's commands: the ground under the place read again where the world was edited since, what he placed
    seated on it, the plants come back where a thing he moved stood and cleared where it stands, his changes made into what is built and nothing else of it (built edit), the game file written and the place
    checked, the walking mesh drawn for the studio, then the place layer onto the New World card (which waits out a live
    stream itself)."""
    from tools.places import built
    m = lambda *a: [PY, "-m", "tools.places", *a]
    made = built.record(place_id, repo / "newworld/places") is not None
    return [("ground", [PY, "-c", "import sys; from tools.places import extract; extract.fresh(sys.argv[1])", place_id]),
            ("seat", m("seat", place_id)),
            *([("follow", m("thing", place_id, "follow", "--why", why))] if made else []),
            ("build", m("built", "edit", place_id, "--changed", "--why", why) if made else m("build", place_id)),
            ("check", m("verify", place_id)), ("navexport", m("navexport", place_id)),
            ("deploy", ["bash", str(repo / "infra/gpu-box/places_deploy.sh")])]


def step_build(run: Run, skip: bool) -> dict:
    results = {}
    for name, cmd in build_plan(run.repo, run.place_id, f"the owner's edits (save {run.save_id})"):
        verb = cmd[3] if cmd[:2] == [PY, "-m"] else None
        if skip or (verb and not verb_available(run.repo, verb)):
            results[name] = {"rc": None, "status": "skipped" if skip else "not available yet", "tail": ""}
            run.log(f"build: {name} {results[name]['status']}")
            continue
        if name == "deploy" and not run.deploy:
            results[name] = {"rc": None, "status": "skipped", "tail": "left to a later deploy (--no-deploy)"}
            continue
        if name == "deploy" and any(v["status"] == "failed" for v in results.values()):
            results[name] = {"rc": None, "status": "skipped", "tail": "a step before it failed"}
            continue
        run.log("build: " + shlex.join(cmd))
        r = subprocess.run(cmd, cwd=run.repo, capture_output=True, text=True)   # the repo's own tools and files
        out = (r.stdout + r.stderr).strip().splitlines()
        with open(run.dir / "run.log", "a") as f:
            f.write("\n".join(out) + "\n")
        results[name] = {"rc": r.returncode, "status": "ok" if r.returncode == 0 else "failed",
                         "tail": "\n".join(out[-30:])}
        if r.returncode and name not in ("check", "deploy"):
            break   # a failed seat or build leaves nothing to check or deploy
    crash_point("build")
    ok = all(v["status"] in ("ok", "skipped", "not available yet") for v in results.values())
    return {"status": "ok" if ok else "failed", "verbs": results}


# ---------- 3. commit ----------

def step_commit(run: Run) -> dict:
    """One commit of what record and build wrote (the place files, the save, the sources and tables), made after the
    build so the built check is current, with the place's Atlas page recorded as owed (atlas_state owe) so the Atlas
    check passes too: the normal gate passes. A refused commit stops the chain here; a rerun
    commits again."""
    rec = run.done("record") or {}
    paths = [run.repo / p for p in rec.get("paths") or [rel(run, run.place)]]
    atlas = run.repo / "tools/newworld/atlas.json"
    if atlas.exists():   # the place's page is owed in the same commit, so the Atlas check passes until it is published
        o = subprocess.run([PY, "-m", "tools.newworld.atlas_state", "owe", run.place_id], cwd=run.repo,
                           capture_output=True, text=True)
        if o.returncode != 0:
            raise RuntimeError("the Atlas was behind before this finalise: " + o.stdout.strip()[:300])
        paths.append(atlas)
    # what is built of the place now, and of a neighbour whose cell it reached
    paths += [run.repo / p for p in {*run.git("diff", "--name-only", "HEAD", "--", "newworld/built").split(),
                                     *run.git("ls-files", "--others", "--exclude-standard", "--", "newworld/built").split()}]
    sha = run.commit(f"{run.place_id}: the owner's edits recorded (save {run.save_id}, finalised), built and checked",
                     [p for p in paths if p.exists() or run.git("ls-files", "--", rel(run, p))])
    crash_point("commit")
    return {"status": "ok", "commit": sha or run.git("rev-parse", "HEAD")}


# ---------- 4. atlas ----------

WAKE = Path.home() / ".argonia/state/notices.jsonl"   # read by the tick (tooling/tick_jobs.py); it wakes no one


def step_atlas(run: Run) -> dict:
    """The Atlas draws each place from its committed files, so its page is built after the commit; publishing it to
    its url takes an agent's artifact tools, so the step asks one (a notice in state/notices.jsonl, read by the tick) to publish every changed
    file of out/newworld/map and mark it (tools/newworld/atlas_state.py), which clears the owed entry. Main stays
    green meanwhile: the commit recorded the place as owed."""
    if not (run.repo / "tools/newworld/atlas_state.py").exists():
        return {"status": "not available yet"}
    chk = subprocess.run([PY, "-m", "tools.newworld.atlas_state", "check"], cwd=run.repo, capture_output=True, text=True)
    if chk.stdout.startswith("Atlas current"):
        return {"status": "current"}
    r = subprocess.run([PY, "-m", "tools.newworld.map_page"], cwd=run.repo, capture_output=True, text=True)
    with open(run.dir / "run.log", "a") as f:
        f.write((r.stdout + r.stderr)[-4000:] + "\n")
    ask = (f"finalise {run.run_id}: the Atlas page of {run.place_id} is owed after its commit: python3 tooling/pages.py owed, "
           "publish what it prints, then `python3 tooling/pages.py mark atlas --version <the publish's version>`")
    if os.environ.get("FINALISE_PLAIN_COMMIT") != "1":   # a test repo wakes no agent
        WAKE.parent.mkdir(parents=True, exist_ok=True)
        with open(WAKE, "a") as f:
            f.write(json.dumps({"at": now(), "by": "finalise", "what": ask}) + "\n")
    return {"status": "owed" if r.returncode == 0 else "failed", "why": ask if r.returncode == 0 else
            "the Atlas page could not be built: " + ((r.stderr or r.stdout).strip().splitlines() or [""])[-1][:300]}


# ---------- 5. learn ----------

def agent_prompt(run: Run) -> str:
    places = run.repo / "newworld/places"
    return f"""Follow the skill place-lessons ({CODE_REPO / '.claude/skills/place-lessons/SKILL.md'}) on this finalised
save. Inputs:
- the save's fault edits, one per line: {run.dir / 'faults.jsonl'} (the whole save, taste included: {run.save_path});
  an edit's `note` is the words of the owner's note that covers it
- the owner's notes, each with exactly the edits it covers, said as what changed, from what to what, and where:
  {run.dir / 'notes.json'} (one note is one statement about all its edits)
- the place files before the save and after it, as one JSON each: {run.dir / 'before.json'}, {run.dir / 'after.json'}
  (large: search them for the ids and positions you need rather than reading them whole)
- the build and check results: {run.dir / 'build.done'}
- every place's place.json (for taste preferences across places): {places}/*/place.json
- the place skills' map: {run.skill}; the drafting sub-skills it routes to:{sub_list(run)}
- the skill-fixes list for tool changes owed: {run.fixes}
Write each rewritten drafting sub-skill whole to <run folder>/<its name>.SKILL.md in {run.dir}, and a rewritten map
to {run.draft_skill} (only when a recipe changes; finalise puts each in place), and the lessons file to {run.dir / 'lessons.json'}. Edit nothing else but the skill-fixes list.{content_note(run)}"""


def write_notes(run: Run, save: dict) -> None:
    """notes.json: each of the owner's notes with exactly the edits it covers, each said in plain words (what was
    changed, from what to what, where), read against the place files as they stood before the save."""
    before = run.dir / "before.json"
    files = json.loads(before.read_text()) if before.exists() else None
    said = change_notes.present(save, run.place_id, files, run.repo / "out/places/bundles")
    (run.dir / "notes.json").write_text(json.dumps({"notes": said}, indent=1, ensure_ascii=False) + "\n")


DRAFT_SKILLS = ("place-plan", "place-site", "place-adapt", "place-rooms", "place-doors", "place-streets", "place-npcs", "place-law", "place-light", "place-grounds", "place-signs",
                "place-story", "place-interiors", "place-look", "place-check", "place-change")


def draft_skills(run: Run) -> list[tuple[str, Path, Path]]:
    """The drafting sub-skills the map routes to, each (name, skill, rewritten skill in the run folder), beside the
    map; a sub-skill not in the tree is left out."""
    root = run.skill.parent.parent
    return [(n, root / n / "SKILL.md", run.dir / f"{n}.SKILL.md") for n in DRAFT_SKILLS
            if (root / n / "SKILL.md").exists()]


def sub_list(run: Run) -> str:
    return "".join(f"\n  - {name}: {skill}" for name, skill, _ in draft_skills(run)) or " none"


def content_skills(run: Run) -> list[tuple[str, Path, Path, str, Callable[[str], bool]]]:
    """The recipes a content fault teaches, each (name, skill, rewritten skill in the run folder, what its edits
    change, which ops are its): who a person is (identity.edit) is place-people's, what a thing holds (stock.*)
    place-stock's."""
    return [("place-people", run.people_skill, run.draft_people_skill, "who a person is",
             lambda op: op.startswith("identity.")),
            ("place-stock", run.stock_skill, run.draft_stock_skill, "what a thing holds",
             lambda op: op.startswith("stock."))]


def content_note(run: Run) -> str:
    """The content edits' part of the prompt: each content fault is a lesson for its own recipe (content_skills),
    passed through to the same agent; a recipe whose skill is not in the tree is left out."""
    if not (run.dir / "faults.jsonl").exists():
        return ""
    ops = [json.loads(x)["op"] for x in (run.dir / "faults.jsonl").read_text().splitlines() if x.strip()]
    out = []
    for name, skill, draft, what, mine in content_skills(run):
        n = sum(op in edits.CONTENT_OPS and mine(op) for op in ops)
        if n and skill.exists():
            out.append(f"""
{n} of the fault edits change {what} (the place's people source and stock source, before and after under
"identities" and "stock" in the two JSON files). Those are lessons for the {name} skill ({skill}), not the drafting sub-skills:
when its recipe changes, write the whole rewritten {name} skill to {draft} (finalise puts it in place) and give
those lessons "skill": "{name}" in the lessons file.""")
    return "".join(out)


def agent_cmd(run: Run, budget: float, turns: int) -> list[str]:
    override = os.environ.get("FINALISE_AGENT_CMD")
    if override:
        return shlex.split(override) + [str(run.dir), str(run.skill)]
    dirs = sorted({str(run.dir), str(run.repo), str(run.skill.parent), str(run.fixes.parent),
                   *(str(skill.parent) for _, skill, *_ in [*draft_skills(run), *content_skills(run)])})
    return ["claude", "-p", agent_prompt(run), "--agent", "place-lessons", "--output-format", "json",
            "--max-budget-usd", f"{budget:.2f}", "--max-turns", str(turns), "--permission-mode", "acceptEdits",
            "--allowedTools", "Read,Glob,Grep,Edit,Write", "--no-session-persistence",
            *[a for d in dirs for a in ("--add-dir", d)]]


def file_git(path: Path, *args) -> str:
    return subprocess.run(["git", "-C", str(path.parent), *args], capture_output=True, text=True).stdout


def restore_from_head(path: Path) -> None:
    """Put a file back to its committed text (a lessons run that did not finish)."""
    top = Path(file_git(path, "rev-parse", "--show-toplevel").strip())
    text = file_git(path, "show", f"HEAD:{path.resolve().relative_to(top)}")
    if text:
        path.write_text(text)


def _kept(run: Run) -> list[tuple[Path, Path]]:
    return [(run.skill, run.dir / "skill.before"), (run.fixes, run.dir / "fixes.before"),
            *((skill, run.dir / f"{name}.before") for name, skill, _ in draft_skills(run)),
            *((skill, run.dir / f"{name}.before") for name, skill, *_ in content_skills(run))]


def keep_texts(run: Run) -> None:
    """Keep the skill and the fixes list as they stand before the lessons agent runs."""
    for src, kept in _kept(run):
        kept.unlink(missing_ok=True)
        if src.exists():
            kept.write_text(src.read_text())


def put_back(run: Run) -> None:
    """Put the skill and the fixes list back as they stood before the lessons agent ran (a run that did not
    finish): as kept, so rows another agent added to the fixes list and has not committed yet stay."""
    for src, kept in _kept(run):
        if kept.exists():
            src.write_text(kept.read_text())
        elif src.exists():
            restore_from_head(src)


def run_taught(run: Run) -> set[str]:
    """The edit keys this run's lessons agent has marked taught in the place's ledger."""
    from tools.places import lessons_now
    led = lessons_now.ledger(run.place)
    rows = [json.loads(ln) for ln in led.read_text().splitlines() if ln.strip()] if led.exists() else []
    return {r.get("key") for r in rows if r.get("run") == run.run_id}


def step_learn(run: Run, budget: float, turns: int) -> dict:
    from tools.places import lessons_now
    save = json.loads(run.save_path.read_text())
    faults = [op for op in save["ops"] if op.get("call", "fault") == "fault"]
    if not faults:
        return {"status": "nothing to learn", "why": "every edit was marked as a taste call"}
    if (run.dir / "learn.commit-owed").exists():   # the agent ran; its commit was refused
        return commit_lessons(run, {**save, "ops": [op for op in faults if lessons_now.op_key(op) in run_taught(run)]})
    learnt = lessons_now.taken(run.place)   # edits a lessons run took mid-session are never learnt twice
    save["ops"] = [op for op in save["ops"] if op.get("call", "fault") != "fault" or lessons_now.op_key(op) not in learnt]
    if not any(op.get("call", "fault") == "fault" for op in save["ops"]):
        return {"status": "nothing to learn", "why": "the lessons from every one of these edits were drawn already, as you went"}
    if not run.skill.exists():
        return {"status": "did not run", "why": f"the place skills' map is not at {run.skill}"}
    started = run.dir / "learn.started"
    if started.exists():          # a killed run may have left a half-written skill
        put_back(run)
    else:
        keep_texts(run)
    started.write_text(now())
    said = change_notes.note_of(save)
    with open(run.dir / "faults.jsonl", "w") as fh:
        for op in save["ops"]:
            if op.get("call", "fault") == "fault":
                row = op | ({"note": said[op["n"]]} if op["n"] in said else {})
                fh.write(json.dumps(row, separators=(",", ":")) + "\n")
    write_notes(run, save)
    (run.dir / "lessons.json").unlink(missing_ok=True)
    run.draft_skill.unlink(missing_ok=True)
    for _, _, draft, *_ in [*draft_skills(run), *content_skills(run)]:
        draft.unlink(missing_ok=True)
    cmd = agent_cmd(run, budget, turns)
    run.log("learn: the lessons agent started (budget $%.2f, %d turns)" % (budget, turns))
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_")}
    try:
        r = subprocess.run(cmd, cwd=CODE_REPO, capture_output=True, text=True, env=env, timeout=3600)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        rc, out, err = -1, "", str(e)
    (run.dir / "agent.out.json").write_text(out)
    meta = {}
    try:
        meta = json.loads(out) if out.strip().startswith("{") else {}
    except json.JSONDecodeError:
        pass
    cost = meta.get("total_cost_usd")
    turns_used = meta.get("num_turns")
    run.log(f"learn: agent rc {rc}, cost ${cost}, turns {turns_used}, {meta.get('subtype', '')} {err[-300:]}")
    crash_point("learn")
    lessons_p = run.dir / "lessons.json"
    failed = rc != 0 or meta.get("is_error") or not lessons_p.exists()
    if failed:
        put_back(run)
        why = ("it went over its budget" if "budget" in str(meta.get("subtype", "")) + err
               else "it ran out of turns" if "max_turns" in str(meta.get("subtype", ""))
               else "it stopped with an error" if rc != 0 or meta.get("is_error")
               else "it finished without writing its lessons")
        return {"status": "did not run", "why": why, "cost_usd": cost, "turns": turns_used}
    return commit_lessons(run, save, cost, turns_used)


def commit_lessons(run: Run, save: dict, cost=None, turns_used=None) -> dict:
    """Put the agent's skill drafts in place, mark its edits taught and commit them; a refused commit is made again by
    a rerun from the drafts and the ledger already in the tree, without running the agent again."""
    from tools.places import lessons_now
    lessons = json.loads((run.dir / "lessons.json").read_text())
    if run.draft_skill.exists() and run.draft_skill.read_text().strip():
        run.skill.write_text(run.draft_skill.read_text())
    rewritten = []
    for _, skill, draft, *_ in [*draft_skills(run), *content_skills(run)]:
        if skill.exists() and draft.exists() and draft.read_text().strip():
            skill.write_text(draft.read_text())
            rewritten.append(skill)
    titles = "; ".join(lz.get("lesson", "")[:90] for lz in lessons.get("lessons", []))
    taken = lessons_now.mark(run.place, [op for op in save["ops"] if op.get("call", "fault") == "fault"], run.run_id)
    paths = [run.skill] + rewritten + ([run.fixes] if run.fixes.exists() else []) + [taken]
    owed = run.dir / "learn.commit-owed"
    owed.write_text(now())
    sha = commit_skill(run, f"place skills: lessons from {run.place_id} (save {run.save_id}): {titles or 'nothing general'}",
                       paths)
    owed.unlink()
    return {"status": "ok", "commit": sha, "cost_usd": cost, "turns": turns_used}


def commit_skill(run: Run, msg: str, paths: list[Path]) -> str | None:
    """The skill change is its own commit, so one git revert removes the lesson. The skill may live in another
    repository (a scratch copy in a proof); the commit is made in the skill's own repository."""
    top = Path(file_git(run.skill, "rev-parse", "--show-toplevel").strip())
    if top == run.repo:
        return run.commit(msg, [p for p in paths if p.resolve().is_relative_to(run.repo)])
    rel = [str(p.resolve().relative_to(top)) for p in paths if p.resolve().is_relative_to(top)]
    if not file_git(run.skill, "status", "--porcelain", "--", *rel):
        return None
    file_git(run.skill, "add", "--", *rel)
    file_git(run.skill, "commit", "-q", "-m", msg + "\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>",
             "--", *rel)
    return file_git(run.skill, "rev-parse", "HEAD").strip()


# ---------- 4. talk ----------

TALK_BUDGET_USD = 4.0   # one person's lines (dialogue-write with its corpus-find agents)
TALK_TURNS = 80
TALK_AT_ONCE = 8        # writers at once (talk-write allows up to 20; the build VM runs other lanes)
PRIVATE = Path("/home/ubuntu/argonia-private")


def talkers(run: Run) -> list[str]:
    """The ids of the place's living people (its people source), each a talker of talk-write."""
    src = run.repo / "newworld/sources/people" / f"{run.place_id}.json"
    if not src.exists():
        return []
    return [p["id"] for p in json.loads(src.read_text()).get("people", []) if p.get("status", "alive") == "alive"]


def make_briefs(run: Run, out: Path) -> None:
    """One brief per talker, by talk-write's loop step 3."""
    override = os.environ.get("FINALISE_TALK_BRIEFS_CMD")
    cmd = (shlex.split(override) + [str(run.repo / "newworld/sources/people" / f"{run.place_id}.json"), str(out)]
           if override else
           [PY, "-m", "tools.argonia_world.talk_place", "briefs", "--place", run.place_id, "--out", str(out)])
    subprocess.run(cmd, cwd=CODE_REPO, check=True, capture_output=True, text=True)


def writer_prompt(brief: Path, out: Path) -> str:
    return f"""Write this person's general dialogue by the skill dialogue-write, as the skill talk-write's loop step 4
starts it. The brief: {brief}. Write the lines to {out} (TSV, `<topic>\\t<text>` per line, the topics the brief
names) and your notes beside it as {out.with_suffix('.notes.md')}. The finalise chain commits the lines: commit
nothing yourself."""


def writer_cmd(brief: Path, out: Path) -> list[str]:
    override = os.environ.get("FINALISE_TALK_CMD")
    if override:
        return shlex.split(override) + [str(brief), str(out)]
    dirs = sorted({str(brief.parent), str(out.parent), str(CODE_REPO), str(PRIVATE)})
    return ["claude", "-p", writer_prompt(brief, out), "--agent", "dialogue-writer", "--output-format", "json",
            "--max-budget-usd", f"{TALK_BUDGET_USD:.2f}", "--max-turns", str(TALK_TURNS),
            "--permission-mode", "acceptEdits", "--allowedTools", "Read,Grep,Glob,Bash,Write,Edit,Agent",
            "--no-session-persistence", *[a for d in dirs for a in ("--add-dir", d)]]


def write_one(run: Run, pid: str, brief: Path, final: Path) -> dict:
    """One person's lines: the writer writes into the run folder, and only a finished, non-empty file is moved to
    the place's talk store, so a writer killed or failed leaves the person still without lines."""
    work = run.dir / "talk/lines" / final.name
    work.parent.mkdir(parents=True, exist_ok=True)
    work.unlink(missing_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_")}
    env.setdefault("ARGONIA_PRIVATE", str(PRIVATE))
    try:
        r = subprocess.run(writer_cmd(brief, work), cwd=CODE_REPO, capture_output=True, text=True, env=env,
                           timeout=3600)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        rc, out, err = -1, "", str(e)
    try:
        meta = json.loads(out) if out.strip().startswith("{") else {}
    except json.JSONDecodeError:
        meta = {}
    cost = meta.get("total_cost_usd") or 0.0
    ok = rc == 0 and not meta.get("is_error") and work.exists() and any(
        "\t" in x for x in work.read_text().splitlines())
    if ok:
        final.parent.mkdir(parents=True, exist_ok=True)
        work.replace(final)
    return {"person": pid, "ok": ok, "cost_usd": cost, "why": "" if ok else (err.strip()[-200:] or "no lines written")}


def step_talk(run: Run) -> dict:
    """General dialogue for the place's people once it is finalised (talk-write): a brief each, then one
    dialogue-writer per person still without a lines file. Resumed from the people still without lines; one
    person's failure loses nobody else's; the cost is logged and kept."""
    from concurrent.futures import ThreadPoolExecutor
    from tools.argonia_world.talk_place import _slug
    ids = talkers(run)
    if not ids:
        return {"status": "did not run", "why": "the place has no people source yet (place-people)"}
    store = run.repo / "newworld/story/talk" / run.place_id
    final = {pid: store / f"{pid}.tsv" for pid in ids}
    todo = [pid for pid in ids if not final[pid].exists()]
    # lines a writer finished as a run was stopped, before their commit
    have = [final[p] for p in ids if final[p].exists()]
    if have:
        run.commit(f"talk: {run.place_id} general lines (talk-write)", have)
    if not todo:
        return {"status": "ok", "written": 0, "had": len(ids), "cost_usd": 0.0}
    briefs = run.dir / "talk/briefs"
    briefs.mkdir(parents=True, exist_ok=True)
    try:
        make_briefs(run, briefs)
    except subprocess.CalledProcessError as e:
        tail = (e.stderr or e.stdout or "").strip().splitlines()
        return {"status": "did not run", "why": "the briefs could not be made: " + (tail[-1][:300] if tail else str(e))}
    run.log(f"talk: {len(todo)} of {len(ids)} people without lines; writers started, {TALK_AT_ONCE} at once")
    lock = threading.Lock()

    def one(pid):
        res = write_one(run, pid, briefs / f"{_slug(pid)}.md", final[pid])
        run.log(f"talk: {pid} {'written' if res['ok'] else 'failed: ' + res['why']} (${res['cost_usd']:.2f})")
        if res["ok"]:
            with lock:
                run.commit(f"talk: {run.place_id} {pid}'s general lines (talk-write)", [final[pid]])
                crash_point("talk")
        return res
    with ThreadPoolExecutor(TALK_AT_ONCE) as ex:
        results = list(ex.map(one, todo))
    cost = round(sum(r["cost_usd"] for r in results), 2)
    failed = [r["person"] for r in results if not r["ok"]]
    run.log(f"talk: {len(todo) - len(failed)} written, {len(failed)} failed, cost ${cost:.2f}")
    return {"status": "ok" if not failed else "partial", "written": len(todo) - len(failed), "failed": failed,
            "had": len(ids) - len(todo), "cost_usd": cost}


# ---------- 5. report ----------

VERB_WORDS = {"seat": "Seating everything on the ground", "thing": "Bringing the plants back where things stood", "ground": "Reading the ground", "build": "Making your changes in the built place",
              "check": "Checking the built place"}


def step_report(run: Run) -> dict:
    rec, bld, lrn = run.done("record") or {}, run.done("build") or {}, run.done("learn") or {}
    save = json.loads(run.save_path.read_text())
    lessons = {}
    if (run.dir / "lessons.json").exists() and lrn.get("status") == "ok":
        lessons = json.loads((run.dir / "lessons.json").read_text())
    title = save.get("name") or run.save_id
    L = [f"# Your edits to {run.place_id.title()}: what happened", ""]
    L += ["## Your edits are saved into the place", "",
          f"All {rec.get('ops', 0)} of your edits from the save \"{title}\" are now part of the place. "
          f"You marked {rec.get('faults', 0)} as the builder's mistakes and {rec.get('taste', 0)} as your own "
          "preference. From now on the build uses your version, not the builder's first draft.", ""]
    if rec.get("content"):
        st = rec.get("stock") or {}
        L += [f"{rec['content']} of them changed who people are or what things hold. They are written into the "
              "place's people and stock lists" + (", and the world database was reloaded from them." if st.get("status") == "ok"
                                                  else "; the world database is reloaded from them at the next full "
                                                       "database build (the reload tool is not in this copy)."), ""]
    L += ["## The build", ""]
    for verb, v in bld.get("verbs", {}).items():
        word = VERB_WORDS.get(verb, verb)
        if v["status"] == "ok":
            L.append(f"- {word}: done.")
        elif v["status"] == "not available yet":
            L.append(f"- {word}: this part of the tooling is not finished yet, so it did not run. Your edits are "
                     "kept and will be built when it is.")
        elif v["status"] == "skipped":
            L.append(f"- {word}: not run this time (a test run).")
        else:
            meaning = ("the place was built, but something in it is not right yet. Your edits are kept; the "
                       "problems below need fixing before the place goes into the game."
                       if verb == "check" else
                       "the place could not be built, so nothing was checked. Your edits are kept.")
            tail = v.get("tail", "")
            if "Traceback" in tail:
                last = tail.strip().splitlines()[-1] if tail.strip() else ""
                L.append(f"- {word}: failed, because the tool itself broke: a fault in our code, not in your edits. "
                         "Your edits are kept; an agent needs to fix the tool and run this step again. "
                         f"(The tool's last words, for that agent: `{last[:200]}`)")
            else:
                L.append(f"- {word}: failed. This means {meaning}")
                L += ["", f"  What the {'checker' if verb == 'check' else 'tool'} said:", ""]
                L += ["      " + x for x in tail.splitlines()[-12:]]
    L.append("")
    L += ["## What the builder has learned", ""]
    if lrn.get("status") == "ok" and lessons:
        recipe = [x for x in lessons.get("lessons", []) if x.get("where") == "recipe"]
        tools_owed = [x for x in lessons.get("lessons", []) if x.get("where") == "tool"]
        if recipe:
            L.append("The builder's instructions now say something different. For each change: the mistake, "
                     "why the old instructions led to it, and what they say now.")
            L.append("")
            for x in recipe:
                L += [f"- **{x.get('lesson', '')}** {x.get('why', '')} {x.get('change', '')}".rstrip(), ""]
        else:
            L += ["The builder's instructions did not need to change.", ""]
        if tools_owed:
            L += ["Some mistakes come from a tool's fixed rule rather than the instructions. These were not "
                  "changed automatically; each is listed for an agent to fix in the tool:", ""]
            L += [f"- {x.get('lesson', '')} {x.get('why', '')}".rstrip() for x in tools_owed] + [""]
        if lessons.get("one_offs"):
            L += ["Mistakes that happened once, with no pattern behind them, are fixed in this place only:", ""]
            L += [f"- {x.get('what', '')}" for x in lessons["one_offs"]] + [""]
        if lrn.get("commit"):
            L += [f"To undo these changes to the builder's instructions, ask an agent to revert commit "
                  f"{lrn['commit'][:10]} (one command: git revert {lrn['commit'][:10]}). Your edits to the place "
                  "stay either way.", ""]
    elif lrn.get("status") == "nothing to learn":
        L += ["You marked every edit as your own preference, so there was nothing for the builder to learn.", ""]
    else:
        L += [f"The learning step did not run: {lrn.get('why', 'it did not finish')}. Your edits are saved and the "
              "builder's instructions are unchanged. To run it again, ask an agent to run "
              f"`python -m tools.places finalise {run.place_id} {run.save_id} --relearn`.", ""]
    tlk = run.done("talk") or {}
    L += ["## What the place's people say", ""]
    if tlk.get("status") in ("ok", "partial"):
        L.append(f"{tlk.get('written', 0)} people were given their everyday lines (greetings, who they are, the place, "
                 f"their work, directions); {tlk.get('had', 0)} had them already. This cost about "
                 f"${tlk.get('cost_usd', 0):.2f}. Quest lines are added when each quest is built.")
        if tlk.get("failed"):
            L.append(f"The writing failed for {len(tlk['failed'])} of them ({', '.join(tlk['failed'])}); the others "
                     "keep theirs. To write the rest, ask an agent to run "
                     f"`python -m tools.places finalise {run.place_id} {run.save_id} --retalk`.")
    else:
        L.append(f"No lines were written: {tlk.get('why', 'the step did not run')}.")
    L.append("")
    prefs = [p for p in edits.load_place(run.place)["place"].get("preferences", []) if p.get("save") == run.save_id]
    L += ["## Your preferences for this place", ""]
    if prefs:
        L += ["These edits were your taste, not the builder's mistakes. They are kept as this place's own "
              "preferences and never become rules for other places:", ""]
        L += [f"- {p.get('note') or describe(p)}" for p in prefs] + [""]
    else:
        L += ["None this time.", ""]
    cands = lessons.get("taste_candidates", []) if lessons else []
    if cands:
        L += ["You have made these preference calls in several places. They are not rules yet; if you want any of "
              "them to become one, say so:", ""] + [f"- {c.get('what', c) if isinstance(c, dict) else c}" for c in cands] + [""]
    (run.dir / "report.md").write_text("\n".join(L).rstrip() + "\n")
    crash_point("report")
    return {"status": "ok", "report": str(run.dir / "report.md")}


def describe(p: dict) -> str:
    return {"ref.move": "an object moved", "unit.move": "a whole unit moved", "ref.remove": "an object removed", "ref.add": "an object added",
            "veg.clear": "plants cleared", "veg.restore": "plants put back", "land.patch": "the ground reshaped",
            "identity.edit": "who a person is changed", "stock.container.set": "what a container holds changed",
            "stock.container.remove": "a container's stock taken away", "stock.possessions.set": "what a person carries changed",
            "stock.trader.set": "what a trader sells changed", "stock.loose.add": "a thing laid out",
            "stock.loose.remove": "a thing taken away", "stock.loose.edit": "a thing laid out changed",
            "stock.delivery.set": "how a promise is kept changed"
            }.get(p["op"], p["op"].replace(".", " ")) + f" ({p.get('what')})"


# ---------- the chain ----------

STEP_WORDS = {"record": "writing your changes into the place files", "build": "building and checking the place",
              "commit": "saving the place with your changes", "atlas": "redrawing the Atlas",
              "learn": "improving the place-building recipe", "talk": "writing what the place's people say",
              "report": "writing the report"}


def finalise(run: Run, skip_build=False, budget=BUDGET_USD, turns=MAX_TURNS) -> int:
    run.put(state="running")
    for step in STEPS:
        if run.done(step):
            continue
        run.put(step=step)
        run.log(f"step {step}")
        try:
            from tools.places import variant
            if step == "record":
                res = step_record(run)
            elif step == "build":   # a variant draft is never built into the game
                res = step_build(run, skip_build or variant.is_variant(run.place_id))
            elif step == "commit":
                res = step_commit(run)
            elif step == "atlas":
                res = step_atlas(run) if not skip_build else {"status": "skipped"}
                crash_point("atlas")
            elif step == "learn" and variant.is_variant(run.place_id):
                res = {"status": "did not run", "why": "a variant draft teaches the recipes only once it is used"}
            elif step == "learn":
                res = step_learn(run, budget, turns)
            elif step == "talk" and variant.is_variant(run.place_id):
                res = {"status": "did not run", "why": "a variant draft is never put into the world"}
            elif step == "talk":
                res = step_talk(run)
            else:
                res = step_report(run)
        except edits.EditError as e:
            run.log(f"record: the save could not be applied: {e}")
            (run.dir / "report.md").write_text(
                f"# Your edits to {run.place_id.title()} were not applied\n\nThe save no longer matches the place: "
                f"{e}.\n\nNothing was changed and your save is kept as it was. This happens when the place changed "
                "after you started editing. Open the save in the studio again; it will show the edit that no "
                "longer fits.\n")
            run.put(state="failed", steps={step: {"status": "failed", "why": str(e)}},
                    report=str(run.dir / "report.md"))
            return 1
        except Exception as e:  # noqa: BLE001  the tool itself broke: say so plainly, keep what was recorded
            run.log(f"{step}: stopped: {e!r}")
            kept = ("Your edits are recorded in the place's files." if run.done("record")
                    else "Nothing was changed and your save is kept as it was.")
            (run.dir / "report.md").write_text(
                f"# Finalising {run.place_id.title()} stopped\n\nThe step \"{STEP_WORDS.get(step, step)}\" could not "
                f"finish because the tool itself failed, not because of anything in your edits. {kept}\n\n"
                f"What it said: `{str(e)[:400]}`\n\nRunning finalise again on the same save carries on from this "
                "step.\n")
            run.put(state="failed", steps={step: {"status": "failed", "why": str(e)[:400]}},
                    report=str(run.dir / "report.md"))
            return 1
        run.stamp(step, res)
    run.put(state="done", step="report", report=str(run.dir / "report.md"))
    run.log("finalise: done")
    return 0


def read_run(run_dir: Path, tail: int = 40) -> dict:
    """What GET /api/place/<id>/runs/<run_id> returns: state, step, log tail, the report when done."""
    run_dir = Path(run_dir)
    st = json.loads((run_dir / "state.json").read_text()) if (run_dir / "state.json").exists() else {"state": "queued"}
    log = run_dir / "run.log"
    st["log_tail"] = log.read_text().splitlines()[-tail:] if log.exists() else []
    rep = run_dir / "report.md"
    st["report_md"] = rep.read_text() if rep.exists() and st.get("state") in ("done", "failed") else None
    return st


def start(place_id: str, save_id: str, repo: Path = CODE_REPO) -> str:
    """Launch the chain under tooling/job_guard.sh (the machine stays awake until it ends); returns run_id."""
    run_id = f"{place_id}.{save_id}"
    subprocess.Popen([str(repo / "tooling/job_guard.sh"), "run", f"finalise.{run_id}", "--",
                      PY, "-m", "tools.places", "finalise", place_id, save_id],
                     cwd=repo, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return run_id


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places finalise")
    ap.add_argument("place_id")
    ap.add_argument("save_id")
    ap.add_argument("--repo", default=str(CODE_REPO), help="the repository holding newworld/places and out/places")
    ap.add_argument("--skill", help="the place skills' map to rewrite (default: the repo's)")
    ap.add_argument("--relearn", action="store_true", help="run the lessons step and the report again")
    ap.add_argument("--retalk", action="store_true", help="write the lines of the people still without them, then report")
    ap.add_argument("--skip-build", action="store_true", help="do not seat, build or check (a test run)")
    ap.add_argument("--no-deploy", action="store_true", help="build and check, but leave the place layer's deploy to a later one")
    ap.add_argument("--budget", type=float, default=BUDGET_USD)
    ap.add_argument("--plan", action="store_true", help="print the build step's commands in order and run nothing")
    ap.add_argument("--max-turns", type=int, default=MAX_TURNS)
    a = ap.parse_args(argv)
    if a.plan:
        repo = Path(a.repo)
        for i, (name, cmd) in enumerate(build_plan(repo, a.place_id, f"the owner's edits (save {a.save_id})"), 1):
            print(f"{i}. {name}: {shlex.join(cmd)}")
        return 0
    run = Run(Path(a.repo), a.place_id, a.save_id, skill=a.skill, deploy=not a.no_deploy)
    import fcntl
    run.dir.mkdir(parents=True, exist_ok=True)
    held = open(run.dir / "run.lock", "w")   # one chain per run: a second would run the lessons agent twice
    try:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(f"finalise {run.run_id} is already running; it resumes from where it stops")
        return 3
    if a.relearn:
        for s in ("learn", "report"):
            (run.dir / f"{s}.done").unlink(missing_ok=True)
        (run.dir / "learn.started").unlink(missing_ok=True)
    if a.retalk:
        for s in ("talk", "report"):
            (run.dir / f"{s}.done").unlink(missing_ok=True)
    return finalise(run, a.skip_build, a.budget, a.max_turns)
