"""python -m tools.places refresh [place ...]: every named place (default: every place of the game) built once and
checked once, so the plugin is written once and every check reads that plugin (its esp_sha256 is the plugin's).

Building and checking one place at a time rewrites the whole plugin at each build, which leaves every earlier place's
check reading another plugin than the one the deploy sends: a second whole pass. Here the build of all the named
places writes the plugin once (the build skips each plan whose key is unchanged, and the write when nothing it writes
from changed), then one check run checks every named place whose check is not of this plugin or no longer stands for
its files, sharing one read of the plugin. A rerun after an interrupt skips what is already current. The heavy steps
take the machine-wide place lock as the build and check always do; run it under tooling/job_guard.sh.

A place the world moved under since its ground bundle was extracted (a world rebuild) is first brought level: its
ground bundle extracted again and its clearance stage run, before anything is built.

    python -m tools.places refresh                  # every place of the game
    python -m tools.places refresh helstrom jal-veesa
    python -m tools.places refresh --dry-run        # list what is not current, run nothing
    python -m tools.places refresh helstrom --checks doors,plugin,parity   # the fast update: those checks alone
    python -m tools.places refresh --no-level helstrom   # a check's run: writes no tracked file, says what is behind

Places outside the named set whose checks read an earlier plugin are listed at the end: the deploy refuses them until
they are checked (`python -m tools.places refresh` with no names leaves none).
"""
from __future__ import annotations

import argparse
import os
import hashlib
from tools.places import plugin_places as PP
import json
import sys
from pathlib import Path

from tools.places import build as B


def esp_sha(out: Path) -> str | None:
    esp = out / "plugin" / B.PLUGIN
    return hashlib.sha256(esp.read_bytes()).hexdigest() if esp.exists() else None


def check_of(out: Path, pid: str) -> dict:
    c = out / "shards" / pid / "check.json"
    try:
        return json.loads(c.read_text())
    except (OSError, ValueError):
        return {}


def exact(out: Path, pid: str, sha: str | None) -> bool:
    """The place's check read this very plugin (what the deploy demands)."""
    return bool(sha) and check_of(out, pid).get("esp_sha256") == sha


def green(out: Path, pid: str) -> bool:
    """The place's stored check has no red result."""
    r = check_of(out, pid).get("results") or {}
    return bool(r) and all((v or {}).get("ok", True) for v in r.values())


def current(root: Path, out: Path, pid: str, sha: str | None) -> tuple[bool, str]:
    """(the place needs nothing, why not): its check stands for the place's own inputs by content (its files, the
    check code, the world records its plan reads: handover.current_check). Another place's change rewrites the one
    plugin but not this place's records in it, so it never makes this place's check stale (2026-12-08: every landing
    stranded a different set of unchanged places as "checked against other game files", and no run reached green)."""
    if not check_of(out, pid):
        return False, "it was never checked"
    # a verdict stands only for the game files it was judged on: a check reads the whole plugin (its navmesh, the
    # records round the place), so a red of one plugin is never reused for another (2026-12-08: check_my_place
    # showed Jal-Veesa's streets red 5 for 76fa666a from a run on ca107a5e; the place's own check on 76fa666a was green)
    # a green check stands on another plugin when the place's own inputs are unchanged (its plan, its files, the world
    # records it reads, the checks' declared versions): another place's change rewrites the one plugin but never this
    # place's records (2026-12-14: a Helstrom-only change rechecked six other places, about 50 s each); a red one is
    # judged again on the plugin in hand
    if sha and not exact(out, pid, sha) and not green(out, pid):
        return False, f"its check read other game files ({(check_of(out, pid).get('esp_sha256') or '')[:8]}) and has reds"
    from tools.places import handover
    rep, ok, line = handover.current_check(root, out.parent, pid)
    # a check kept by content stands for these files, but the plugin is written from the plan on disk: when that plan
    # is of other files (an undo back to files checked before), the place is made again (Ashgate's hold door, built
    # where the undone change had moved it while its old check stood)
    key = out / "shards" / pid / "key.txt"
    plan_key = ((rep or {}).get("stamp") or {}).get("plan_key")
    if ok and not key.exists() and "another tree" in line:
        return False, "its check stands, and its plan is not on this disk: taken from where the check was made"
    if ok and plan_key and key.read_text().strip() != plan_key:
        return False, "its plan on disk is of other files than the check that stands: made again"
    from tools.places import build as B
    if ok and (out / "shards" / pid / "plan.json").exists() and not B.ids_stand(root / "newworld/places" / pid, out / "shards" / pid):
        return False, "its form ids changed since its plan (one renumbered): made again"
    return ok, line


def ground_behind(pid: str) -> bool:
    """Whether the world under the place's ground bundle moved since it was extracted (a world rebuild re-placed its
    plants, patched its cells or restitched its walking mesh), or the bundle names no world records at all."""
    from tools.places import worldparts as WP
    if owed_mark(pid).exists():     # extracted, but its clearance stage never finished
        return True
    st = WP.ground_stamp(pid)
    return st is None or bool(WP.changed(st))


def world_behind(repo: Path | None = None, stamp: Path | None = None, main: str = "origin/main") -> str | None:
    """What to say when the world file was written by a world run from a commit that is on main and that this branch
    does not hold: the branch's place files (their clear rows, their seats on world things) are of the world before
    it, and a build of them fails on world records that are gone ("cleared ref ... not in cell"). None when the branch
    holds the run's commit, the run's commit is not on main yet (nothing to rebase on), or it is not recorded."""
    import subprocess
    repo = repo or B.PLACES.parents[1]
    stamp = stamp or Path(B.OUT).parent / "newworld" / "rebuild" / "esm.json"
    try:
        st = json.loads(stamp.read_text())
    except (OSError, ValueError):
        return None
    head = st.get("head")
    g = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True).returncode
    if not head or g("cat-file", "-e", f"{head}^{{commit}}") or g("merge-base", "--is-ancestor", head, "HEAD") == 0 \
            or g("merge-base", "--is-ancestor", head, main):
        return None
    return (f"the world file was written by a world run from {head[:9]} ({st.get('at')}), which is on main and which "
            f"this branch does not hold: its place files are of the world before that run. Rebase on main "
            "(git pull --rebase origin main), then refresh again; nothing was built")


def owed_mark(pid: str) -> Path:
    """Set by bring_level once a place's ground bundle is extracted, cleared when its clearance stage finishes: an
    interrupt between the two leaves the place still behind, never level with stale clear rows."""
    return Path(B.OUT) / "refresh-owed" / pid


STOPPED = 3      # the update's build stopped before anything was built: a place behind the world, or a row not as committed


def rows_changed(root: Path) -> list[str]:
    """Place files of the tree that are not its commit's; a place's form ids are the build's own to add (committed after)."""
    import subprocess
    r = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--", "newworld/places"], capture_output=True, text=True)
    return [ln[3:] for ln in r.stdout.splitlines() if not ln.endswith("/formids.json")]


def take_main_ground(pid: str, bundles: Path | None = None, main: Path | None = None) -> bool:
    """A worktree whose own copy of a place's ground is behind the world takes the main tree's, when that one is level:
    the world run brought main's copy level together with main's rows, so nothing is owed in this tree. Reading the old
    copy as "before" instead followed moves the rows had long since followed, a second time (2026-12-26: 61 of
    Helstrom's things turned about a Hist trunk again, Highwater's sunk twice). True when the copy was taken."""
    import shutil
    from tools.places import outlink
    from tools.places import worldparts as WP
    bundles = bundles or WP.BUNDLES
    root = main or outlink.main_tree(B.ROOT)
    own = bundles / f"ground.{pid}"
    if root is None or own.is_symlink() or not own.is_dir():
        return False
    theirs = root / "out/places/bundles" / own.name
    st = WP.ground_stamp(pid, bundles)
    if st is not None and not WP.changed(st) and not owed_mark(pid).exists():
        return False
    level = WP.ground_stamp(pid, theirs.parent)
    if level is None or WP.changed(level):
        return False
    old = own.with_name(f".old.{own.name}")
    shutil.rmtree(old, ignore_errors=True)
    own.rename(old)
    own.symlink_to(theirs.resolve())
    shutil.rmtree(old)
    owed_mark(pid).unlink(missing_ok=True)
    return True


def world_things(pid: str) -> list[dict] | None:
    """The world's things of the place's ground bundle as it stands (before it is extracted again)."""
    try:
        from tools.places.draft.stages import Standing
        st = Standing(pid)
        return [dict(r) for r in (st.grd.exterior.refs if st.grd.exterior else []) if r.get("layer", "world") == "world"]
    except Exception as e:   # noqa: BLE001  no bundle yet: nothing of ours can have stood on it
        print(f"refresh {pid}: the world's things under it were not read before the extract ({type(e).__name__}: {e}): "
              "what stood on or hung from a moved one is judged by the footing check alone", flush=True)
        return None


def follow_world(pid: str, before: list[dict] | None) -> list[str]:
    """The place's free rows that stood on or hung from a world thing the world moved: followed, set down, or named
    (draft/worldmoved.py); the place's files written when any moved. One line a row."""
    if not before:
        return []
    from tools.places.draft import worldmoved
    from tools.places.draft.stages import Standing
    st = Standing(pid)
    after = [r for r in (st.grd.exterior.refs if st.grd.exterior else []) if r.get("layer", "world") == "world"]
    said = worldmoved.follow(st.ext, before, after, st.bases, st.G.height)
    if any(": OWED:" not in s for s in said):
        st.write()
    return said


SIGHT_ROUNDS = 6


def reopen_sightlines(pid: str, rows_before: list[dict]) -> list[str]:
    """When the clearance let go of a hand row that kept a line of sight open (its plant placed again elsewhere), the
    line is opened again: every world thing that now stands in the lines of an approach's landmark finding
    (approach.sight_blockers) is cleared, by the same hand and its reason. One line a row."""
    from tools.places import approach
    from tools.places.draft import stages
    from tools.places.draft.stages import Standing
    lost = [r for r in rows_before if r.get("by") not in ("draft", "owner") and stages.sightline(r)]
    if lost:
        f = B.PLACES / pid / "clear.jsonl"
        now = {(r.get("ref"), r.get("base")) for r in (B.jsonl(f) if f.exists() else [])}
        lost = [r for r in lost if (r.get("ref"), r.get("base")) not in now]
    if not lost:
        return []
    st = Standing(pid)
    world = {r["id"]: r for r in (st.grd.exterior.refs if st.grd.exterior else []) if r.get("layer", "world") == "world"}
    said = []
    for _ in range(SIGHT_ROUNDS):   # a line shows only its first blocker: cleared, the one behind it shows next
        held = {r.get("ref") for r in st.files["clear"]}
        add = []
        for wid, way in sorted(approach.sight_blockers(pid).items()):
            w = world.get(wid)
            if w is None or wid in held:
                continue       # a piece of ours, the land, or a plant already cleared: the approach check names it
            add.append({"base": w["base"], "pos": list(w["pos"]), "by": lost[0].get("by"), "ref": wid,
                        "why": f"sightline: it stands in the line from way {way} to its landmark, which the world run "
                               f"placed it in (the line was kept open before: {lost[0].get('why')})"})
            said.append(f"sightline of way {way} opened again: {w['base']} at {w['pos'][0]:.0f},{w['pos'][1]:.0f} cleared")
        if not add:
            break
        st.files["clear"] = list(st.files["clear"]) + add
        st.write()
    return said or [f"{len(lost)} sightline rows let go (their plants moved): no world thing stands in the lines now"]


def bring_level(ids: list[str]) -> tuple[int, list[str]]:
    """The bring-level steps of a place the world moved under (skill place-change, After a world rebuild): its ground
    bundle extracted again, then the clearance stage, which remakes its own clear rows over the world's new plants
    and lets go every clear row whose plant the world no longer places. Returns (rc, the places brought level)."""
    from tools.places import draft, extract
    done = []
    for pid in ids:
        if not ground_behind(pid):
            continue
        print(f"refresh {pid}: the world under its ground moved: its ground bundle extracted again, then the "
              "clearance stage", flush=True)
        mark = owed_mark(pid)
        mark.parent.mkdir(parents=True, exist_ok=True)
        mark.write_text("clearance owed\n")
        before = world_things(pid)
        rows_before = B.jsonl(B.PLACES / pid / "clear.jsonl") if (B.PLACES / pid / "clear.jsonl").exists() else []
        rc = extract.main(["--ground", pid]) or draft.main(["clearance", pid, "--whole"])
        if not rc:
            for line in follow_world(pid, before) + reopen_sightlines(pid, rows_before):
                print(f"refresh {pid}: {line}", flush=True)
            mark.unlink(missing_ok=True)
        if rc:
            print(f"refresh {pid}: bringing it level failed (rc {rc}); nothing built", file=sys.stderr)
            return rc, done
        done.append(pid)
    return 0, done


def stands(out: Path, pid: str) -> bool:
    """A place's check stands for the game files when its own inputs are as checked (current): read on this very plugin,
    or green and of the same plan, files, world records and check versions."""
    b = json.loads((out / "plugin" / "build.json").read_text())
    return current(B.ROOT, out, pid, b.get("esp_sha256"))[0]


def deploy_faults(out: Path) -> list[str]:
    """The deploy's rule: each place the plugin's build holds has a check that stands for it (stands())."""
    b = json.loads((out / "plugin" / "build.json").read_text())
    return [f"{pid}: its check does not stand for its inputs: python -m tools.places refresh {pid}"
            for pid in PP.all_places(b) if not stands(out, pid)]


def plan_stands(pdir: Path, out: Path, pid: str) -> bool:
    """The place's built plan stands for its files (the build would skip it), by the build's own key."""
    shard = out / "shards" / pid
    kp, wj = shard / "key.txt", shard / "world.json"
    if not (kp.exists() and wj.exists() and (shard / "plan.json").exists()):
        return False
    wk = B.world_stamp(pid, json.loads(wj.read_text())["cells"])["key"]
    held = kp.read_text()
    return bool(B.key_stands(held, pdir / pid, wk, shard=shard) or B.key_stands(held, pdir / pid, wk, ":nonav", shard))


def what(pdir: Path, out: Path, pid: str, sha: str | None, why: str) -> str:
    """What a refresh would run for a place that is not current: the checks alone that read what changed (seconds),
    the checks on the plan as built (no build), or a build of the place and its checks."""
    from tools.places import check as C
    if not plan_stands(pdir, out, pid):
        shard = out / "shards" / pid
        try:
            wk = B.world_stamp(pid, json.loads((shard / "world.json").read_text())["cells"])["key"]
            return "build and check: " + "; ".join(B.plan_why(pdir / pid, shard, wk))
        except (OSError, ValueError, KeyError):
            return f"build and check: {why}"
    if exact(out, pid, sha):
        names = C.rechecks(check_of(out, pid).get("stamp"), pdir / pid, out / "shards" / pid)
        if names is not None:
            return f"no build; checks {', '.join(names) or 'none'} alone again"
    return "no build; its checks again on the plugin"



def after_write():
    """The shared test's scenes and quests started beside the place checks once the plugin is written
    (ARGONIA_REFRESH_AFTER_WRITE, places_deploy.sh), their output to ARGONIA_EARLY_LOG; this process waits for them
    as it exits, whatever path it leaves by. None when not asked."""
    cmd = os.environ.pop("ARGONIA_REFRESH_AFTER_WRITE", "")
    if not cmd:
        return None
    import subprocess
    log = open(os.environ.get("ARGONIA_EARLY_LOG", os.devnull), "w")
    print("refresh: the plugin is written: the scenes and quests start beside the checks", flush=True)
    import atexit
    proc = subprocess.Popen(cmd, shell=True, stdout=log, stderr=subprocess.STDOUT)
    atexit.register(wait_early, proc)
    return proc


def wait_early(early) -> None:
    """The early scenes and quests waited for, their step lines shown."""
    if early is None:
        return
    early.wait()
    try:
        for ln in open(os.environ.get("ARGONIA_EARLY_LOG", os.devnull)):
            if ln.startswith(("-- ", "early:", "RED")) or ": stale:" in ln or "inputs unchanged" in ln:
                print(f"early: {ln.rstrip()}", flush=True)
    except OSError:
        pass


def lane_places(every: list[str]) -> list[str]:
    """The places a refresh with no names makes: in a lane's own worktree only the places its change touches (every
    other place is the shared test's, made in its own tree); in the main tree and the shared test's tree, every place.
    2026-12-07: lanes refreshing every place for a change to one place or to none held the memory the play machine
    waited on."""
    import subprocess
    g = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()
    if os.environ.get("READY_IN_TREE") or g("rev-parse", "--git-dir") == g("rev-parse", "--git-common-dir"):
        return every
    changed = set(g("diff", "--name-only", "origin/main...HEAD").splitlines()) | \
        {ln[3:] for ln in subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.splitlines()}
    mine = sorted({p.split("/")[2] for p in changed if p.startswith("newworld/places/") and p.count("/") >= 3} & set(every))
    print(f"refresh: this lane's change touches {', '.join(mine) or 'no place'}; every other place is the shared "
          "test's (name places to refresh them here)", flush=True)
    return mine

def clusters(ids: list[str], pdir: Path) -> list[list[str]]:
    """The named places in sets planned by one process each: places that share a walking mesh or whose ground meets
    are one set, in the order named."""
    from tools.places import navgroup, neighbour_land
    left, got = list(ids), []
    while left:
        pid = left[0]
        kin = {pid, *navgroup.group(pid, pdir, B.NAV_RING), *neighbour_land.ground_group(pid, pdir)}
        got.append([q for q in left if q in kin])
        left = [q for q in left if q not in kin]
    return got


def plan_all(ids: list[str], pdir: Path, out: Path) -> int:
    """Every named place's plan made side by side, neighbours in one process (clusters: each of two processes planning
    Giovesse and South Watch also planned Gideon and made the three places' one walking mesh for itself, 374 s of the
    update of 2026-12-23), every other place its own process (`build <place> --no-write`), its heavy
    steps admitted by the machine's memory as that place's; each one's lines printed whole, in the order named. The
    plugin is then written once, every plan standing (2026-12-08: nine places planned one after another, 955 s). A
    place whose plan stands returns at once. Inside a job admitted for its children's memory they run in the build
    itself, one after another, as before."""
    sets = clusters(ids, pdir)
    if not sets or os.environ.get("ARGONIA_HEAVY_HELD") == "1" or os.environ.get("ARGONIA_PLACES_NO_LOCK") == "1":
        return 0
    if len(sets) == 1 and all(plan_stands(pdir, out, pid) for pid in sets[0]):
        return 0      # nothing to plan; where there is, it is planned by a process of its own, inside the admission
    import subprocess
    procs = [(" ".join(s), subprocess.Popen([sys.executable, "-m", "tools.places", "build", *s, "--no-write",
                                             "--places-dir", str(pdir), "--out", str(out)], stdout=subprocess.PIPE,
                                            stderr=subprocess.STDOUT, text=True)) for s in sets]
    rc = 0
    for pid, pr in procs:
        text, _ = pr.communicate()
        print(text, end="", flush=True)
        if pr.returncode:   # said again in one line, the failing place and its last words: the summary hides the trace
            last = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith(("heavy:", " "))][-3:]
            print(f"refresh: {pid}'s plan failed (rc {pr.returncode}): {' | '.join(last)[-400:]}", flush=True)
        rc = rc or pr.returncode
    return rc


def check_all(todo: list[str], out: Path, pdir: Path) -> int:
    """Every named place's check: each its own process, admitted by the machine's memory as that place's check, so
    as many run at once as memory allows (the outposts beside Helstrom, not after it); each one's lines printed whole,
    in the order named. Inside a job already admitted for its children's memory (ARGONIA_HEAVY_HELD) they run one
    after another in this process, as before."""
    from tools.places import check as C
    if len(todo) < 2 or os.environ.get("ARGONIA_HEAVY_HELD") == "1" or os.environ.get("ARGONIA_PLACES_NO_LOCK") == "1":
        return C.main([*todo, "--keep-going", "--out", str(out), "--places-dir", str(pdir)])
    import subprocess
    procs = [(pid, subprocess.Popen([sys.executable, "-m", "tools.places", "check", pid, "--out", str(out),
                                     "--places-dir", str(pdir)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True)) for pid in todo]
    rc = 0
    for pid, pr in procs:
        text, _ = pr.communicate()
        print(text, end="", flush=True)
        rc = rc or pr.returncode
    return rc


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places refresh")
    ap.add_argument("places", nargs="*", metavar="place_id")
    ap.add_argument("--places-dir", default=str(B.PLACES))
    ap.add_argument("--out", default=str(B.OUT))
    ap.add_argument("--dry-run", action="store_true", help="list what is not current; build and check nothing")
    ap.add_argument("--checks", default="", help="comma list: only these checks, run again on the built plugin for the "
                    "named places (the fast update); each place's check is left of its earlier plugin, so the next full "
                    "pass checks it whole")
    ap.add_argument("--no-level", action="store_true", help="a check's run: never bring a place level with the world "
                    "(that writes its committed files); a place behind the world is said to be main's to level and "
                    "built as committed")
    a = ap.parse_args(argv)
    from tools.places import check as C, outlink, variant
    pdir, out = Path(a.places_dir), Path(a.out)
    root = pdir.parent.parent
    every = variant.game_places(pdir)
    ids = a.places or (lane_places(every) if Path(a.places_dir) == Path(B.PLACES) else every)
    behind_world = world_behind() if Path(a.places_dir) == Path(B.PLACES) else None
    if behind_world:
        print(f"refresh: {behind_world}", file=sys.stderr, flush=True)
        if not a.dry_run:
            return 2
    if a.dry_run:
        sha = esp_sha(out)
        for pid in ids:
            ok, why = current(root, out, pid, sha)
            if ok and not B.world_stands(pid, out / "shards" / pid):
                ok, why = False, "its plan reads world records the world file no longer holds as they were (a build leaves it out)"
            behind = "; the world moved under its ground: extract --ground and clearance first" if ground_behind(pid) else ""
            print(f"{pid}: {'current' if ok and not behind else 'to refresh: ' + what(pdir, out, pid, sha, why) + behind}")
        return 0
    for pid in ids:
        if take_main_ground(pid):
            print(f"refresh: {pid}: its own copy of the ground was behind the world: main's level copy taken", flush=True)
    if outlink.update_tree():       # it builds the commit it was given, to the row, or stops and says why it cannot
        why = [f"{pid} is behind the world: main's to level" for pid in ids if ground_behind(pid)]
        why += [f"{f} is not as committed" for f in rows_changed(root)]
        if why:
            print("\n".join(f"refresh: {w}" for w in why) + "\nrefresh: nothing built", file=sys.stderr, flush=True)
            return STOPPED
    if a.no_level:
        for pid in ids:
            if ground_behind(pid):
                print(f"refresh: {pid} is behind the world: main's to level (built as committed)", flush=True)
    try:
        rc, levelled = (0, []) if a.no_level or outlink.update_tree() else bring_level(ids)
    except SystemExit as e:   # a tool that stops with a message (the C# writer's failure) is a failed build too
        print(e.code if isinstance(e.code, str) else "", file=sys.stderr)
        rc, levelled = (e.code if isinstance(e.code, int) and e.code else 1), []
    if rc:
        print(f"refresh: the build failed (rc {rc}, bringing level with the world); nothing checked", file=sys.stderr)
        return rc
    if levelled:
        print(f"refresh: brought level with the world: {' '.join(levelled)}; commit the place files the clearance "
              "stage changed", flush=True)
    try:
        rc = plan_all(ids, pdir, out)   # each place's plan side by side, as memory admits
        if not rc:
            rc = B.main([*ids, "--places-dir", str(pdir), "--out", str(out)])   # one write of the plugin
            if not rc:
                after_write()
    except SystemExit as e:   # ArgoniaPlacesBuild write failed (two records with one FormKey): never a pass
        print(e.code if isinstance(e.code, str) else "", file=sys.stderr)
        rc = e.code if isinstance(e.code, int) and e.code else 1
    if rc:
        print(f"refresh: the build failed (rc {rc}); nothing checked", file=sys.stderr)
        return rc
    if os.environ.get("ARGONIA_REFRESH_NO_CHECKS"):   # the blackout trial's update, the quest check: built, not checked
        print(f"refresh: built {len(ids)} places; their own checks not run", flush=True)
        return 0
    if a.checks:
        names = tuple(n for n in a.checks.split(",") if n)
        unknown = [n for n in names if n not in C.CHECKS]
        if unknown or not a.places:
            print(f"refresh --checks: unknown checks {unknown} or no place named", file=sys.stderr)
            return 2
        for pid in ids:
            if not check_of(out, pid):
                print(f"refresh --checks: {pid} was never checked whole: run the full check first", file=sys.stderr)
                rc = 1
                continue
            rc = C.recheck(pid, out, pdir, names) or rc
            rr = check_of(out, pid).get("results", {})
            red = [n for n in names if not rr.get(n, {}).get("ok")]
            if red:
                print(f"refresh --checks: {pid} red: {', '.join(red)}", file=sys.stderr)
                rc = 1
        return rc
    sha = esp_sha(out)
    todo = [pid for pid in ids if not current(root, out, pid, sha)[0]]
    # a check stale only by files the checks alone read (a promise list's edit): those checks alone, on this plugin
    # ...and the same for a green check of another plugin: it stands on a newer plugin while the place's own inputs are
    # unchanged (current()), so a check whose code alone moved, or a new check, runs alone on the plugin in hand
    # (2026-12-15: one new check ran all twenty-five of five places, Helstrom's 1,068 s, 1,147 s of processor)
    for pid in list(todo):
        if exact(out, pid, sha) or green(out, pid):
            names = C.rechecks(check_of(out, pid).get("stamp"), pdir / pid, out / "shards" / pid)
            if names:
                print(f"refresh {pid}: only {', '.join(names)} read what changed: run again alone", flush=True)
                rc = C.recheck(pid, out, pdir, names) or rc
                todo.remove(pid)
    if todo:
        print(f"refresh: checking {len(todo)} of {len(ids)}: {' '.join(todo)}", flush=True)
        rc = check_all(todo, out, pdir) or rc
    else:
        print(f"refresh: every check of {len(ids)} reads this plugin and stands", flush=True)
    behind = [pid for pid in every if pid not in ids and not current(root, out, pid, sha)[0]]
    if behind:
        print("refresh: these checks read an earlier plugin; the deploy refuses them until checked: "
              f"python -m tools.places refresh {' '.join(behind)}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
