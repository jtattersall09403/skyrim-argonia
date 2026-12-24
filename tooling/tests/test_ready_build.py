"""tooling/ready_build.sh: main is made ready for the play machine in the test's own tree after each arrival; a pass
wakes no one, a failure wakes with one line."""
import json
import os
import subprocess
import sys
from pathlib import Path

SH = Path(__file__).resolve().parents[1] / "ready_build.sh"
ROOT = SH.parents[1]

GREEN = ('d="$ARGONIA_STATE/seals/a900000000000000"; mkdir -p "$d/places/plugin"; printf esp > "$d/places/plugin/ArgoniaNWPlaces.esp"; '
         'h=$(sha256sum "$d/places/plugin/ArgoniaNWPlaces.esp" | cut -c1-16); '
         'echo \'{"all_places": ["camp", "helstrom"]}\' > "$d/places/plugin/build.json"; '
         'echo "{\\"game_files\\": \\"$h\\", \\"places\\": [{\\"place\\": \\"camp\\", \\"checked_against\\": \\"$h\\", \\"checks\\": {\\"streets\\": \\"green\\"}}, '
         '{\\"place\\": \\"helstrom\\", \\"checked_against\\": \\"$h\\", \\"checks\\": {\\"streets\\": \\"HELSTROM\\"}}]}" > "$d/verdicts.json"; '
         'echo "PLACES GAME FILES CHECK OK: build a900000000000000 checked at $d (built from main $(git rev-parse --short HEAD))"')

# what a red run leaves in its tree's out/: Helstrom's people check red, MN05 not read back
OUT = r"""mkdir -p out/places/plugin out/places/shards/helstrom out/questform-nw
echo '{"esp_sha256": "e1e1", "all_places": ["helstrom"]}' > out/places/plugin/build.json
echo '{"esp_sha256": "e1e1", "results": {"people": {"ok": false, "n": 2}, "streets": {"ok": true, "n": 0}}}' > out/places/shards/helstrom/check.json
echo '{}' > out/questform-nw/quest.main.mn01.json; echo '{}' > out/questform-nw/quest.main.mn05.json
printf '%s\n' '{"quest": "", "check": "seed", "ok": true}' '{"quest": "", "check": "talk", "ok": true}' \
  '{"quest": "quest.main.mn01", "check": "read back", "ok": true}' '{"quest": "quest.main.mn05", "check": "read back", "ok": false}' \
  > out/questform-nw-verdicts.jsonl
pwd > "$ARGONIA_STATE/ran-in"
"""


def ENV(tmp_path, state, repo):
    return {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(state), "ARGONIA_MAIN": str(repo),
            "READY_TREE": str(tmp_path / "ready")}


def git(cwd, env, cmd):
    subprocess.run(cmd, shell=True, cwd=cwd, env=env, check=True, capture_output=True)


def run(tmp_path, ok, helstrom="green", files=None):
    repo, state = tmp_path / "repo", tmp_path / "state"
    state.mkdir()
    (repo / "infra/gpu-box").mkdir(parents=True)
    (repo / "newworld/places/helstrom").mkdir(parents=True)
    (repo / "newworld/places/helstrom/people.jsonl").write_text("{}\n")
    fake = (GREEN.replace("HELSTROM", helstrom)
            if ok else 'echo "FAIL people (2)"; echo "     helstrom.P1 stop off the walking mesh"; '
                       'echo "  helstrom: its checks failed: people (2)" >&2; exit 1')
    (repo / "infra/gpu-box/places_deploy.sh").write_text(OUT + fake + "\n")
    (repo / ".gitignore").write_text("out/\n__pycache__/\n")
    (repo / "tooling").mkdir()
    for f in ("ready_build.sh", "ready_table.py", "seal_whole.py", "judged.py", "sums.py"):
        (repo / "tooling" / f).write_text((SH.parent / f).read_text())
    for f, text in (files or {}).items():
        (repo / f).write_text(text)
    (repo / "tools/places").mkdir(parents=True)
    (repo / "tools/__init__.py").write_text(""); (repo / "tools/places/__init__.py").write_text("")
    for f in ("verdicts.py", "plugin_places.py"):
        (repo / "tools/places" / f).write_text((ROOT / "tools/places" / f).read_text())
    (repo / "tools/questform").mkdir(parents=True); (repo / "tools/questform/__init__.py").write_text("")
    (repo / "tools/questform/quest_table.py").write_text((ROOT / "tools/questform/quest_table.py").read_text())
    (repo / "tools/places/heavy_lock.py").write_text((ROOT / "tools/places/heavy_lock.py").read_text())
    env = ENV(tmp_path, state, repo)
    git(repo, env, "git init -q -b main && git add -A && git -c user.email=a@b -c user.name=a commit -qm one && "
                   "git init -q --bare ../origin.git && git remote add origin ../origin.git && git push -q origin main "
                   "&& git fetch -q origin")
    return again(tmp_path, env), state


def again(tmp_path, env):
    return subprocess.run(["bash", str(tmp_path / "repo/tooling/ready_build.sh")], cwd=tmp_path / "repo", env=env,
                          capture_output=True, text=True)


def test_a_pass_runs_in_the_tests_own_tree_marks_main_ready_and_wakes_no_one(tmp_path):
    r, state = run(tmp_path, True)
    d = json.loads((state / "ready.json").read_text())
    assert r.returncode == 0 and d["build"] == "a900000000000000" and len(d["commit"]) == 40 and "is ready" in r.stdout
    assert (state / "ran-in").read_text().strip() == str(tmp_path / "ready")
    assert not (state / "agent-wake-pending").exists()
    assert [p["place"] for p in d["judged"]["places"]] == ["camp", "helstrom"] and Path(d["log"]).exists()


def test_the_main_tree_moving_never_touches_the_run(tmp_path):
    """The main tree is the studio's: a commit or a pull there no longer voids or restarts anything."""
    r, state = run(tmp_path, True)
    env = ENV(tmp_path, state, tmp_path / "repo")
    git(tmp_path / "repo", env, "echo x > notes.txt && git add notes.txt && "
                                "git -c user.email=a@b -c user.name=a commit -qm local")   # not on origin
    (state / "ready.json").unlink()
    r2 = again(tmp_path, env)
    assert "is ready" in r2.stdout and (state / "ready.json").exists(), r2.stdout + r2.stderr


def test_a_pass_judges_origin_s_newest_commit(tmp_path):
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    git(repo, env, "git -c user.email=a@b -c user.name=a commit -qm two --allow-empty && git push -q origin main")
    r2 = again(tmp_path, env)
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
    assert json.loads((state / "ready.json").read_text())["commit"] == head, r2.stdout


def test_a_failure_wakes_with_one_line_and_keeps_the_last_ready(tmp_path):
    r, state = run(tmp_path, False)
    assert not (state / "ready.json").exists()
    n = json.loads((state / "notices.jsonl").read_text().splitlines()[-1])["what"]
    assert "not ready for the play machine" in n and "stop off the walking mesh" in n and "helstrom:" in n
    wake = (state / "agent-wake-pending").read_text().splitlines()
    assert len(wake) == 1 and "red: helstrom: people red 2" in wake[0] and "log " in wake[0]
    assert "unbound variable" not in r.stderr + r.stdout   # the failure path never set `built` (2026-12-09)


def test_the_same_fault_wakes_once(tmp_path):
    r, state = run(tmp_path, False)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    git(repo, env, "echo '{}' >> newworld/places/helstrom/people.jsonl && git add -A && "
                   "git -c user.email=a@b -c user.name=a commit -qm two && git push -q origin main")
    r2 = again(tmp_path, env)
    assert "no new notice" in r2.stdout
    assert len((state / "agent-wake-pending").read_text().splitlines()) == 1


def test_a_passed_run_with_a_red_carried_over_place_is_not_ready(tmp_path):
    """Main at c750ef126: Helstrom was carried over, not remade, and its streets check was red; it was called ready."""
    r, state = run(tmp_path, True, helstrom="red 5")
    assert not (state / "ready.json").exists() and "NOT ready" in r.stdout
    assert "streets red 5" in r.stdout


def test_a_red_run_shows_its_table_with_the_quests_rows(tmp_path):
    r, state = run(tmp_path, False)
    n = json.loads((state / "notices.jsonl").read_text().splitlines()[-1])["what"]
    assert "the table it was judged on" in n and "people red 2" in n
    t = json.loads((state / "ready-build-last-table.json").read_text())
    assert t["commit"] and t["places"][0]["checks"]["people"] == "red 2"
    q = {x["quest"]: x["checks"] for x in t["quests"]}
    assert q["quest.main.mn05"]["read back"] == "red" and q["all quests"]["quest records"] == "not reached"


def test_the_agents_commands_parse_and_print_their_use():
    s = SH.parent / "check_my_place.sh"
    assert subprocess.run(["bash", "-n", str(s)]).returncode == 0
    r = subprocess.run(["bash", str(s), "--help"], capture_output=True, text=True)
    assert r.returncode == 0 and "check_my_place.sh [<place> ...]" in r.stdout
    q = (SH.parent / "check_my_quests.sh").read_text()
    assert "newworld/story/quests/formids.json" in q and "exit $rc" in q and "not committed" in q
    # every places build of the quest check goes through the admission, and never plans a place whose plan stands
    assert "-m tools.places build" not in q
    assert q.count('"${HEAVY:-$HOME/.argonia/bin/heavy}" "$py" -m tools.places refresh') == 2


def test_help_prints_help_and_starts_nothing(tmp_path):
    """2026-12-07 15:12: `ready_build.sh --help` started a run in the foreground and the run it killed went red."""
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(tmp_path / "state"),
           "ARGONIA_MAIN": str(tmp_path / "nowhere"), "READY_TREE": str(tmp_path / "ready")}
    r = subprocess.run(["bash", str(SH), "--help"], env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "Keeps main ready" in r.stdout and not (tmp_path / "ready").exists()
    assert subprocess.run(["bash", str(SH), "--bogus"], env=env, capture_output=True).returncode == 2


def test_a_quest_change_touching_one_place_builds_over_every_place(tmp_path):
    """2026-12-07: a quest change that touched one place's file rebuilt that place's game file alone, and the place
    talk built over it failed on a Helstrom person the file did not hold."""
    repo, ready = tmp_path / "lane", tmp_path / "ready/out/places/shards"
    for pid in ("helstrom", "p1"):
        (ready / pid).mkdir(parents=True); (ready / pid / "plan.json").write_text(f'"{pid} ready"')
    (repo / "newworld/places/p1").mkdir(parents=True); (repo / "newworld/places/p1/people.jsonl").write_text("a\n")
    (repo / "tools/places").mkdir(parents=True)
    (repo / "tooling").mkdir(); (repo / "tooling/quest_places.py").write_text((SH.parent / "quest_places.py").read_text())
    (repo / "tools/__init__.py").write_text(""); (repo / "tools/places/__init__.py").write_text("")
    # the stand-in refresh records which shards it was given, then stops the command
    (repo / "tools/places/__main__.py").write_text(
        "import pathlib, sys\nd = pathlib.Path('out/places/shards')\n"
        "print('SHARDS', sorted(p.name for p in d.iterdir()), (d / 'p1').exists() and (d / 'p1/plan.json').read_text())\n"
        "sys.exit(1)\n")
    (repo / ".gitignore").write_text("out/\n__pycache__/\n")
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(tmp_path / "state"),
           "ARGONIA_MAIN": str(tmp_path / "main"), "READY_TREE": str(tmp_path / "ready"), "HEAVY": "env"}
    (tmp_path / "main").mkdir()
    git(repo, env, "git init -q -b main && git add -A && git -c user.email=a@b -c user.name=a commit -qm one && "
                   "git init -q --bare ../o.git && git remote add origin ../o.git && git push -q origin main && "
                   "echo b >> newworld/places/p1/people.jsonl")
    r = subprocess.run(["bash", str(SH.parent / "check_my_quests.sh")], cwd=repo, env=env, capture_output=True, text=True)
    # the newest plan of every place is taken, the touched one's too: refresh plans it again where it does not stand
    assert "SHARDS ['helstrom', 'p1'] \"p1 ready\"" in r.stdout, r.stdout + r.stderr


def test_an_agent_check_on_inputs_already_judged_gives_that_result_again(tmp_path):
    """2026-12-07: seven agent checks ran again on unchanged inputs (4,019 s); a change in the tree runs anew."""
    repo = tmp_path / "t"; repo.mkdir()
    (repo / "tooling").mkdir()
    (repo / "tooling/same_inputs.sh").write_text((SH.parent / "same_inputs.sh").read_text())
    (repo / "tooling/chk.sh").write_text('set -uo pipefail\nsource "$(dirname "$0")/same_inputs.sh" "$0" "$@"\n'
                                         'echo ran >> "$HOME/count"; echo "  NO  x red"; exit 1\n')
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(tmp_path / "state")}
    git(repo, env, "git init -q && echo a > f && git add -A && git -c user.email=a@b -c user.name=a commit -qm one")
    go = lambda *a: subprocess.run(["bash", "tooling/chk.sh", *a], cwd=repo, env=env, capture_output=True, text=True)
    r1, r2 = go("p"), go("p")
    assert r1.returncode == r2.returncode == 1 and "checked already" in r2.stdout and "NO  x red" in r2.stdout
    assert (tmp_path / "count").read_text().count("ran") == 1
    (repo / "f").write_text("b\n")             # a change not committed is a new input
    assert "checked already" not in go("p").stdout and (tmp_path / "count").read_text().count("ran") == 2
    assert "checked already" not in go("p", "--again").stdout


def test_a_quest_change_touching_no_place_writes_this_commits_places_never_another_trees(tmp_path):
    """2026-12-08: a quest check with no place change fell back to the main tree's places game file of 05:45 and judged
    a walk on a walking mesh nine hours old. Every place's plan is taken from the shared test's tree, the plugin
    written here for this commit's files (python -m tools.places refresh, through the admission: a standing plan is not
    planned again), never another tree's file."""
    repo, ready = tmp_path / "lane", tmp_path / "ready/out/places/shards"
    for pid in ("helstrom", "p1"):
        (ready / pid).mkdir(parents=True); (ready / pid / "plan.json").write_text(f'"{pid} ready"')
    (repo / "newworld/story").mkdir(parents=True); (repo / "newworld/story/q.yaml").write_text("a\n")
    (repo / "tools/places").mkdir(parents=True)
    (repo / "tools/__init__.py").write_text(""); (repo / "tools/places/__init__.py").write_text("")
    (repo / "tools/places/variant.py").write_text("def game_places(p):\n    return ['helstrom', 'p1']\n")
    (repo / "tools/places/__main__.py").write_text(
        "import pathlib, sys\nd = pathlib.Path('out/places/shards')\n"
        "print('VERB', sys.argv[1], sys.argv[2:], sorted(p.name for p in d.iterdir()), file=sys.stderr)\nsys.exit(1)\n")
    (repo / ".gitignore").write_text("out/\n__pycache__/\n")
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(tmp_path / "state"),
           "ARGONIA_MAIN": str(tmp_path / "main"), "READY_TREE": str(tmp_path / "ready"), "HEAVY": "env"}
    (tmp_path / "main/out/places/plugin").mkdir(parents=True)   # the main tree's old places: never read
    git(repo, env, "git init -q -b main && git add -A && git -c user.email=a@b -c user.name=a commit -qm one && "
                   "git init -q --bare ../o.git && git remote add origin ../o.git && git push -q origin main && "
                   "echo b >> newworld/story/q.yaml")
    r = subprocess.run(["bash", str(SH.parent / "check_my_quests.sh")], cwd=repo, env=env, capture_output=True, text=True)
    out = r.stdout + r.stderr
    assert "VERB refresh ['--no-level', 'helstrom', 'p1'] ['helstrom', 'p1']" in out, out
    assert "could not be written for this commit" in out and str(tmp_path / "main") not in out


def test_the_shared_test_queues_in_turn_with_the_lanes_and_first_only_for_the_update():
    """2026-12-09: lanes' place checks waited 117 to 151 s each behind the shared test's, which ran at the top class.
    2026-12-15: in the background class each of its steps waited the class's ten minutes behind every lane job (711 s
    to start, 802, 1,080 and 640 s for three seeds, with 10 GB free), at the lowest processor class. It is a job like
    a lane's, and first only when the update waits on it."""
    from pathlib import Path
    s = (Path(__file__).resolve().parents[1] / "ready_build.sh").read_text()
    assert 'if [ -n "${READY_FINAL:-}" ]; then export ARGONIA_HEAVY_PRIORITY=1; cls=top' in s
    assert 'else unset ARGONIA_HEAVY_PRIORITY; cls=ordinary; fi' in s
    assert 'fixing=$(' not in s
    g = (Path(__file__).resolve().parents[1] / "job_guard.sh").read_text()
    assert 'case "$name" in update-play*|upm*) JOB_FIRST=1 ;; esac' in g and "film-cut-*|ready-build" not in g
    # 2026-12-23: the update's builds ran at nice 10 beside twenty runnable tasks and took 4.5% of a core
    assert "renice -n -5 -p $BASHPID" in g[g.index('if [ -n "${JOB_FIRST:-}" ]'):g.index("the film cut takes only cores")]


def test_check_my_place_runs_the_draft_check_first_and_stops_at_its_red():
    """hel-land72: 6 minutes of building and 4 of the built check before the gate's draft check found the fault."""
    s = (SH.parent / "check_my_place.sh").read_text()
    assert s.index("G.draft_check(") < s.index("tools.places refresh")
    assert "nothing built, no stamp\"; exit 1" in s


def test_a_pass_the_world_changed_under_gives_no_verdict_and_runs_again():
    from pathlib import Path
    s = (Path(__file__).resolve().parents[1] / "ready_build.sh").read_text()
    assert 'export ARGONIA_HEAVY_YIELD_AGAIN=$yielded' in s
    i = s.index('if [ -f "$yielded" ]; then')
    assert 'touch "$again"; continue' in s[i:i + 400] and i < s.index("red_lesson.py record")


def test_ready_means_the_updates_map_step_passes():
    from pathlib import Path
    d = Path(__file__).resolve().parents[1]
    s = (d / "ready_build.sh").read_text()
    assert 'bash tooling/map_check.sh "$1"' in s and 'run map-check --version map-check' in s
    m = (d / "map_check.sh").read_text()
    assert "mapdata build --plugin \"$tmp\"" in m and "nwmap check" in m and 'cp -r "$plug/map" "$tmp/map"' in m


def _seal_the_world(state, world):
    """The fake pass's checked game files, given the manifest a real one has: the world file hashed in place."""
    import hashlib
    d = state / "seals/a900000000000000"
    (d / "manifest.json").write_text(json.dumps({"key": d.name, "files": {}, "outside": {
        "world": {"path": str(world), "sha256": hashlib.sha256(world.read_bytes()).hexdigest()}}}))


def test_a_mark_whose_world_file_was_rewritten_is_passed_again(tmp_path):
    """2026-12-10: a patch run rewrote the world file after main was marked ready; the update's pass said "already
    ready" and the copy then refused, the checks having read the world file before. The mark is of the checked files."""
    r, state = run(tmp_path, True)
    env = ENV(tmp_path, state, tmp_path / "repo")
    world = tmp_path / "world.esm"; world.write_bytes(b"one")
    _seal_the_world(state, world)
    assert "is already ready" in again(tmp_path, env).stdout
    world.write_bytes(b"two")
    r2 = again(tmp_path, env)
    assert "no longer hold what they checked" in r2.stdout and "making main at" in r2.stdout, r2.stdout


def test_owed_things_leave_the_game_files_copyable_and_main_not_ready(tmp_path):
    """A map marker off is owed: the game files are copyable (the update says it first), main is not ready."""
    fail = "#!/bin/bash\necho 'FAIL marker helstrom-gate: the map data puts it at 1, 2, 3'\necho 'RED map: 1 marker'\nexit 1\n"
    r, state = run(tmp_path, True, files={"tooling/map_check.sh": fail})
    c = json.loads((state / "copyable.json").read_text())
    assert c["build"] == "a900000000000000" and any("helstrom-gate" in o for o in c["owed"]), c
    assert not (state / "ready.json").exists() and "NOT ready: it owes" in r.stdout, r.stdout


def test_the_updates_pass_judges_the_pinned_commit_whatever_lands(tmp_path):
    """2026-12-10: a landing during the update's pass moved the tip it was judged against and the update refused."""
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    pin = subprocess.run(["git", "-C", str(repo), "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
    git(repo, env, "git -c user.email=a@b -c user.name=a commit -qm two --allow-empty && git push -q origin main")
    (state / "ready.json").unlink(); (state / "copyable.json").unlink()
    r2 = subprocess.run(["bash", str(repo / "tooling/ready_build.sh")], cwd=repo, env={**env, "READY_PIN": pin},
                        capture_output=True, text=True)
    assert json.loads((state / "copyable.json").read_text())["commit"] == pin, r2.stdout + r2.stderr


def test_faces_an_update_baked_never_void_the_mark(tmp_path):
    """2026-12-10 20:02: after the update baked eight faces into the checked game files, the shared test found
    "derived/argonia-faces/stamps.json is not the file checked" and ran a whole pass for nothing."""
    import hashlib
    r, state = run(tmp_path, True)
    env = ENV(tmp_path, state, tmp_path / "repo")
    d = state / "seals/a900000000000000"; f = d / "derived/argonia-faces/stamps.json"
    f.parent.mkdir(parents=True); f.write_text("one")
    (d / "manifest.json").write_text(json.dumps({"key": d.name, "outside": {}, "files": {
        "derived/argonia-faces/stamps.json": hashlib.sha256(b"one").hexdigest()}}))
    f.write_text("baked")
    assert "is already ready" in again(tmp_path, env).stdout


def test_two_passes_never_run_in_the_tree_at_once(tmp_path):
    """2026-12-15: two passes started a minute apart both ran in the one tree (1,752 s and 2,048 s, each building
    the same files). The background job that finds the tree's lock held leaves its mark and ends; a pass somebody
    waits on waits its turn; the pass at work then judges the newest main once more."""
    import time
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    slow = (repo / "infra/gpu-box/places_deploy.sh").read_text()
    (repo / "infra/gpu-box/places_deploy.sh").write_text(
        'echo $$ >> "$ARGONIA_STATE/passes"; [ -f "$ARGONIA_STATE/in-pass" ] && echo TWO >> "$ARGONIA_STATE/passes"; '
        'touch "$ARGONIA_STATE/in-pass"; python3 -c "import time; time.sleep(3)"; rm -f "$ARGONIA_STATE/in-pass"\n' + slow)
    git(repo, env, "git add -A && git -c user.email=a@b -c user.name=a commit -qm slow && git push -q origin main")
    sh = ["bash", str(repo / "tooling/ready_build.sh")]
    first = subprocess.Popen(sh, cwd=repo, env=env, stdout=subprocess.PIPE, text=True)
    while not (state / "in-pass").exists():
        time.sleep(0.1)
    bg = subprocess.run(sh, cwd=repo, env={**env, "READY_BG": "1", "READY_LOCK_WAIT": "0"}, capture_output=True, text=True)
    assert bg.returncode == 0 and "a pass is running" in bg.stdout and (state / "ready-build.again").exists()
    fg = subprocess.Popen(sh, cwd=repo, env=env, stdout=subprocess.PIPE, text=True)   # waits its turn
    first.communicate(); fg.communicate()
    assert "TWO" not in (state / "passes").read_text()


def test_a_start_from_inside_a_pass_takes_the_lock_itself():
    s = SH.read_text()
    assert "env -u READY_LOCKED -u READY_IN_TREE" in s and 'exec flock -o "$lock" env READY_LOCKED=1' in s


def passes(state):
    f = state / "passes"
    return len(f.read_text().split()) if f.exists() else 0


WHOLE = ('; python3 -c \'import hashlib, json, sys; from pathlib import Path; d = Path(sys.argv[1]); '
         'f = "places/plugin/ArgoniaNWPlaces.esp"; (d / "manifest.json").write_text(json.dumps({"key": d.name, "outside": {}, '
         '"files": {f: hashlib.sha256((d / f).read_bytes()).hexdigest()}}))\' "$ARGONIA_STATE/seals/a900000000000000"\n')


def counted(repo, env):
    """The fake game files check counts its runs and leaves a whole set of checked game files."""
    f = repo / "infra/gpu-box/places_deploy.sh"
    f.write_text('echo run >> "$ARGONIA_STATE/passes"\n' + f.read_text().rstrip("\n") + (WHOLE if "GAME FILES CHECK OK" in f.read_text() else "\n"))
    git(repo, env, "git add -A && git -c user.email=a@b -c user.name=a commit -qm counted && git push -q origin main")


def land(repo, env, path, text="x\n"):
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(text)
    git(repo, env, "git add -A && git -c user.email=a@b -c user.name=a commit -qm change && git push -q origin main")


def test_a_commit_that_moves_nothing_a_pass_reads_takes_the_last_verdict_with_no_pass(tmp_path):
    """2026-12-15: about sixty landings in two hours, most of them ledger rows ("Cards marked", "work status"), each
    started a whole pass, and while main was red the skip for ledgers never fired."""
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    counted(repo, env)
    assert "is ready" in again(tmp_path, env).stdout and passes(state) == 1       # a game file moved: a pass
    for path in ("docs/work-status.jsonl", "docs/design/gate.md", ".claude/skills/x/SKILL.md",
                 "tooling/tests/test_x.py", "newworld/places/helstrom/walk-faults.jsonl"):
        land(repo, env, path)
        r2 = again(tmp_path, env)
        head = subprocess.run(["git", "-C", str(repo), "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
        assert "its verdict stands" in r2.stdout and "is ready" in r2.stdout, r2.stdout + r2.stderr
        assert passes(state) == 1 and json.loads((state / "ready.json").read_text())["commit"] == head
        assert json.loads((state / "copyable.json").read_text())["commit"] == head
    land(repo, env, "newworld/places/helstrom/people.jsonl", "{}\n{}\n")           # a place's own file: a pass
    assert "is ready" in again(tmp_path, env).stdout and passes(state) == 2
    rows = [json.loads(ln) for ln in (state / "shared-test-runs.jsonl").read_text().splitlines()] \
        if (state / "shared-test-runs.jsonl").exists() else []
    assert all("carried" in x["verdict"] for x in rows[1:-1])


def test_a_red_main_is_not_judged_again_until_something_a_pass_reads_moves(tmp_path):
    r, state = run(tmp_path, False)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    counted(repo, env)
    again(tmp_path, env)
    assert passes(state) == 1
    land(repo, env, "docs/work-status.jsonl")
    r2 = again(tmp_path, env)
    assert passes(state) == 1 and "is red as" in r2.stdout and not (state / "ready.json").exists()
    assert len((state / "agent-wake-pending").read_text().splitlines()) == 1      # no second wake
    land(repo, env, "newworld/places/helstrom/people.jsonl", "{}\n{}\n")
    again(tmp_path, env)
    assert passes(state) == 2


def test_a_carried_green_verdict_needs_its_checked_game_files_whole(tmp_path):
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    counted(repo, env)
    again(tmp_path, env)
    (state / "seals/a900000000000000/places/plugin/ArgoniaNWPlaces.esp").write_text("rewritten")
    (state / "seals/a900000000000000/manifest.json").write_text(json.dumps({"key": "a900000000000000", "outside": {}, "files": {
        "places/plugin/ArgoniaNWPlaces.esp": "0" * 64}}))
    land(repo, env, "docs/work-status.jsonl")
    again(tmp_path, env)
    assert passes(state) == 2                                                      # the files moved: judged afresh


def test_the_background_job_never_runs_from_the_main_tree():
    """2026-12-15: the job's folder was the main tree, so a pass of three hours stopped the tree the studio serves
    being levelled (level_main.py leaves a tree alone while a job runs from it): four commits behind."""
    s = SH.read_text()
    start = s[s.index('if [ "${1:-}" = --start ]; then'):s.index("# One pass at a time in the test's tree")]
    assert start.index('cd "$state" || exit 1') < start.index('"$repo/tooling/job_guard.sh" run ready-build')


def test_a_start_stops_the_jobs_pass_that_judges_what_main_no_longer_holds(tmp_path):
    """Owner, chat, 2026-12-15: a pass of the old judge ran over two hours while the new one waited behind it: "that
    is so dumb that you let it go rather than stopping it and using the new one". A pass is stale when what a pass
    reads has moved since it started (or it left no word of what it judges); a ledger row never stops one."""
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    judged = ["python3", str(repo / "tooling/judged.py")]
    at = subprocess.run(judged + ["digest", "HEAD"], cwd=repo, env=env, capture_output=True, text=True).stdout.strip()
    f = state / "ready-build.pass"
    assert subprocess.run(judged + ["stale", str(f), "HEAD"], cwd=repo, env=env).returncode == 0        # no word: stale
    f.write_text(f"{at} abc\n")
    assert subprocess.run(judged + ["stale", str(f), "HEAD"], cwd=repo, env=env).returncode == 1
    (repo / "docs").mkdir(exist_ok=True); (repo / "docs/work-status.jsonl").write_text("{}\n")
    git(repo, env, "git add -A && git -c user.email=a@b -c user.name=a commit -qm ledger")
    assert subprocess.run(judged + ["stale", str(f), "HEAD"], cwd=repo, env=env).returncode == 1        # a ledger row
    (repo / "tooling/ready_build.sh").write_text((repo / "tooling/ready_build.sh").read_text() + "# moved\n")
    git(repo, env, "git add -A && git -c user.email=a@b -c user.name=a commit -qm judge")
    assert subprocess.run(judged + ["stale", str(f), "HEAD"], cwd=repo, env=env).returncode == 0        # the judge moved
    s = SH.read_text()
    start = s[s.index('if [ "${1:-}" = --start ]; then'):s.index("# One pass at a time in the test's tree")]
    assert 'judged.py stale "$state/ready-build.pass" origin/main' in start
    assert start.index('ready-build.final') < start.index("judged.py stale") < start.index("job_guard.sh\" stop ready-build")
    # every pass writes ready-build.running, so that mark never spares a pass from the stop: only the update's own does
    assert 'if [ -f "$state/ready-build.running" ] && kill -0 "$(cat "$state/ready-build.running")" 2>/dev/null; then exit 0; fi' not in s
    assert 'if [ -n "${READY_FINAL:-}" ]; then echo $$ > "$state/ready-build.final"' in s
    assert 'echo "$digest $head" > "$state/ready-build.pass"' in s


def test_a_landing_that_moves_what_a_pass_reads_stops_the_pass_at_work_and_starts_one_of_the_newest_main(tmp_path):
    """2026-12-15: the first rule for this spared every pass (each writes ready-build.running), so a stale pass ran on."""
    import shutil
    import time
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = {**ENV(tmp_path, state, repo), "JOB_GUARD_NO_SYSTEMD": "1", "READY_LOCK_WAIT": "0"}
    shutil.copy(SH.parent / "job_guard.sh", repo / "tooling/job_guard.sh")
    for x in ("job_guard.sh", "ready_build.sh"):
        (repo / "tooling" / x).chmod(0o755)
    f = repo / "infra/gpu-box/places_deploy.sh"
    f.write_text('echo $$ >> "$ARGONIA_STATE/passes"; touch "$ARGONIA_STATE/in-pass"; '
                 '[ -f "$ARGONIA_STATE/quick" ] || python3 -c "import time; time.sleep(60)"\n' + f.read_text())
    git(repo, env, "git add -A && git -c user.email=a@b -c user.name=a commit -qm slow && git push -q origin main")
    start = ["bash", str(repo / "tooling/ready_build.sh"), "--start"]
    p = subprocess.run(start, cwd=repo, env=env, capture_output=True, text=True)
    t = time.time()
    while not (state / "in-pass").exists() and time.time() - t < 30:
        time.sleep(0.1)
    logs = "".join(x.read_text() for x in (tmp_path / ".argonia/jobs").glob("ready-build*") if x.is_file())
    assert (state / "passes").exists(), p.stdout + p.stderr + logs
    first = (state / "passes").read_text().split()[0]
    (state / "in-pass").unlink()
    land(repo, env, "docs/work-status.jsonl", "{}\n")                    # a ledger row: the pass at work goes on
    subprocess.run(start, cwd=repo, env=env, capture_output=True, text=True)
    assert os.path.exists(f"/proc/{first}") and passes(state) == 1
    (state / "quick").write_text("")
    land(repo, env, "newworld/places/fen/place.json", '{"id": "fen"}\n')     # something a pass reads
    subprocess.run(start, cwd=repo, env=env, capture_output=True, text=True)
    t = time.time()
    while passes(state) < 2 and time.time() - t < 30:
        time.sleep(0.1)
    assert passes(state) == 2 and not os.path.exists(f"/proc/{first}")


def test_a_red_unit_test_is_not_run_again_while_nothing_that_could_cure_it_has_moved():
    """2026-12-15: a pass that carried its verdict (a ledger row) took 174 s running test_stock_ladder.py, red before,
    again. It runs again when something a pass reads moved, when the changes reach it or when it changed itself."""
    s = SH.read_text()
    assert 'how=--tests-also' in s and '|| how=--tests-carry' in s and 'also+=("$how" "$t")' in s
    g = (SH.parent / "land_gate.py").read_text()
    assert "if t not in tests and t not in paths and (REPO / t).exists():" in g and "red as it was at" in g

def test_a_tools_source_is_not_what_a_pass_reads_but_its_version_and_the_judge_are():
    """Owner, chat, 2026-12-15: "a small change costs a small test". Every step is keyed by its declared output
    version, never its tool's source, so a pass started by a tool change found every step kept and still cost its
    fixed time (602 s and 872 s for 45 s of work, 5eba38478 and 7ca87eb28). The digest follows the keys."""
    sys.path.insert(0, str(SH.parent))
    import judged
    for unread in ("tools/places/draft/doors.py", "tooling/projection.py", "tools/ArgoniaPlugin/SeedForms.cs",
                   "infra/gpu-box/stack.py", "tools/ArgoniaPlugin/ArgoniaPlugin.csproj", "docs/PLAN.md",
                   ".claude/skills/place-doors/SKILL.md", "tools/tests/test_faces.py"):
        assert not judged.reads(unread), unread
    for read in ("tools/output_versions.json", "tooling/ready_build.sh", "infra/gpu-box/places_deploy.sh",
                 "infra/gpu-box/deploy_keys.sh", "tooling/steps.py", "newworld/places/helstrom/people.jsonl",
                 "plugin/Argonia/RecordData.yaml", "papyrus/ARG_Settings.psc", "newworld/story/data/db/person.jsonl",
                 "mods/dependencies.json", "newworld/sources/roads.json", "infra/gpu-box/stack.ps1"):
        assert judged.reads(read), read
