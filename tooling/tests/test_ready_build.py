"""tooling/ready_build.sh: main is made ready for the play machine in the test's own tree after each arrival; a pass
wakes no one, a failure wakes with one line."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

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
    assert q.count('"${HEAVY:-$HOME/.argonia/bin/heavy}" "$py" -m tools.places refresh') == 1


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
    # what a quest check asks of the quests: none of this change, and the built ones stand in these two places
    (repo / "tooling").mkdir()
    (repo / "tooling/quest_places.py").write_text("import sys\nif '--used' in sys.argv: print('helstrom p1')\n")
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
    assert "the places the quests stand in could not be made" in out and str(tmp_path / "main") not in out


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


# ---- what each kind of commit costs: the real scripts over a small repository --------------------------------------

# The stand-in for every tool the pass calls, by its module's name. Each reads what the tool it stands for reads, so
# which steps run is decided by the real scripts alone (ready_build.sh, judged.py, places_deploy.sh, deploy_keys.sh,
# steps.py). A place's plan is keyed by its files, its people and its stock, as tools/places/build.py place_key does.
STUB = r'''
import hashlib, json, os, sys
from pathlib import Path
R = Path(os.environ.get("STUB_ROOT") or Path.cwd()); NW = R / "newworld"; OUT = R / "out/places"
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p: open(p).read()
put = lambda p, t: (Path(p).parent.mkdir(parents=True, exist_ok=True), Path(p).write_text(t))
ids = lambda: sorted(d.name for d in (NW / "places").iterdir() if d.is_dir())
def files_of(p):
    own = sorted(f for f in (NW / "places" / p).rglob("*") if f.is_file())
    return own + [f for f in (NW / "sources/people" / f"{p}.json", NW / "sources/stock/places" / f"{p}.json") if f.exists()]
# and the travel network, which no check opens: the place's own question is all that says it moved
plan = lambda p: {str(f.relative_to(NW)): read(f) for f in [*files_of(p), NW / "sources/travel" / f"{p}.json"] if f.exists()}
def ran(step):
    if os.environ.get("ARGONIA_STEPS_LOG"):
        with open(os.environ["ARGONIA_STEPS_LOG"], "a") as h: h.write(json.dumps({"step": step, "ran": True}) + "\n")
def held(p):
    f = OUT / "shards" / p / "plan.json"
    return json.loads(read(f)) if f.exists() else None
stale = lambda: [p for p in ids() if held(p) != plan(p)]
def forms(kind, *out):
    recs = {f.name: read(f) for f in sorted((NW / "story" / kind).glob("*.yaml"))}
    for o in out: put(Path(o) / "all.json", json.dumps(recs))
def main(mod, a):
    if mod == "places":            # refresh
        if "--dry-run" in a:
            for p in ids(): print(f"{p}: {'to refresh: moved' if p in stale() else 'current'}")
            return
        for p in [x for x in a[1:] if x in ids()] or stale():
            ran(f"place {p}"); put(OUT / "shards" / p / "plan.json", json.dumps(plan(p)))
            put(OUT / "shards" / p / "check.json", json.dumps({"results": {"stock": {"ok": True, "n": 0}}, "reads": {"stock": {
                "files": {f"file:{f}": "x" for f in files_of(p)}}}}))
        esp = json.dumps({p: held(p) for p in ids()}); put(OUT / "plugin/ArgoniaNWPlaces.esp", esp)
        put(OUT / "plugin" / "build.json", json.dumps({"esp_sha256": sha(esp.encode()), "all_places": ids()}))
        if os.environ.get("ARGONIA_REFRESH_AFTER_WRITE"): os.system(os.environ["ARGONIA_REFRESH_AFTER_WRITE"])
    elif mod == "faces":
        if a[0] == "inputs":
            for p in ids(): print(p, sha(json.dumps([v for k, v in held(p).items() if "people" in k]).encode()))
        elif a[0] == "whole": print("{}")
    elif mod == "places_view":     # of the places plugin, the rows a quest's records name
        if a[0] != "--moved":
            put(a[a.index("--per-quest") + 1], "{}")
            print(sha("".join(v for p in json.loads(read(a[0])).values() for k, v in p.items() if "quest" in v).encode()))
    elif mod == "ids_used": print("none") if a[0] == "of" else None
    elif mod == "argonia_view": print(sha(read(a[0]).encode()))
    elif mod == "plugin_parts": print(a[0])
    elif mod == "banners": read(NW / "sources/art/faction-banners.json")
    elif mod == "signs": read(NW / "sources/art/trade-marks.json")
    elif mod == "still": read(NW / "sources/own/still_models.json")
    elif mod == "doors": read(NW / "places/sources.jsonl")      # the door readings, kept by what they open
    elif mod == "plugin_places": put(a[3], "{}")
    elif mod == "plugin.sh":
        v = a[0]
        if v == "build": put("out/Argonia.esp", read("plugin/Argonia/RecordData.yaml"))
        elif v == "markers-esp": put("out/ArgoniaMapMarkers.esp", "m")
        elif v == "markers":       # the map data: each place's record in the tables
            read(NW / "story/data/db/place.jsonl"); [read(NW / "places" / p / "place.json") for p in ids()]
        elif v == "scenes-forms": forms("scenes", a[1], a[2])
        elif v == "quests-forms": forms("quests", "out/questform-nw")
        elif v == "scenes": put("out/ArgoniaScenes.esp", "s"); put("out/SEQ/ArgoniaScenes.seq", "s")
        elif v == "quests": put("out/ArgoniaQuests.esp", "q"); put("out/SEQ/ArgoniaQuests.seq", "q"); put("out/questform-nw-verdicts.jsonl", "{}\n")
        elif v == "quests-world": [read(OUT / "shards" / p / "plan.json") for p in ids()]; put("out/questform-nw-verdicts-world.jsonl", "{}\n")
'''
MODULES = {"tools/places/__main__.py": "places", "tools/places/faces.py": "faces", "tools/places/plugin_parts.py": "plugin_parts",
           "tools/places/hist_states.py": "hist", "tools/places/draft/doors.py": "doors", "tools/questform/places_view.py": "places_view",
           "tools/questform/ids_used.py": "ids_used", "tools/questform/argonia_view.py": "argonia_view", "tools/questform/__main__.py": "proven",
           "tools/newworld/world/vmad.py": "vmad", "tools/plugin_stub.py": "plugin.sh",
           **{f"tools/newart/{m}.py": m for m in ("loading_check", "banners", "signs", "still", "eye", "menus", "mapmarkers")}}
# read by the script's own Python: every place green against the plugin in hand
TABLES = {
    "tools/places/refresh.py": "def deploy_faults(o): return []\ndef current(*a): return True, ''\ndef stands(*a): return True\n",
    "tools/places/promises_all.py": "def all_faults(): return []\n",
    "tools/places/worldparts.py": "def stale(*a): return []\n",
    "tools/places/variant.py": "def game_places(p): return sorted(d.name for d in p.iterdir() if d.is_dir())\n",
    "tools/places/build.py": "WORLD_ESM = ''\ndef built_files(*a): return {}\ndef checked_files(*a): return {}\ndef _build_tool(): pass\ndef tool(*a): pass\n",
    "tools/places/verdicts.py": "import hashlib, json\ndef table(out, commit):\n"
        "    h = hashlib.sha256((out / 'plugin/ArgoniaNWPlaces.esp').read_bytes()).hexdigest()[:16]\n"
        "    return {'game_files': h, 'places': [{'place': p, 'checked_against': h, 'checks': {'streets': 'green'}}\n"
        "            for p in json.loads((out / 'plugin' / 'build.json').read_text())['all_places']]}\n"
        "def lines(table, real): return True, []\n"}
DATA = {
    "newworld/places/camp/place.json": '{"id": "camp"}', "newworld/places/camp/refs.jsonl": '{"base": "tent"}\n',
    "newworld/places/fen/place.json": '{"id": "fen"}', "newworld/places/fen/refs.jsonl": '{"base": "hut", "quest": 1}\n',
    "newworld/places/sources.jsonl": '{"id": "a"}\n', "newworld/places/sources_mined.jsonl": '{"id": "m"}\n',
    "newworld/sources/travel/camp.json": "[1]", "newworld/sources/people/camp.json": "[1]", "newworld/sources/stock/places/camp.json": "[1]",
    "newworld/sources/magic/patch.json": "{}", "newworld/sources/research/fen.json": "{}",
    "newworld/sources/roads/levels/r1.json": "[1]", "newworld/sources/ecology/rows.jsonl": "{}\n",
    "newworld/sources/art/faction-banners.json": "{}", "newworld/sources/art/trade-marks.json": "{}",
    "newworld/sources/art/menus.json": "{}", "newworld/sources/own/still_models.json": "{}",
    "newworld/story/data/db/place.jsonl": '{"id": "camp"}\n', "newworld/story/data/db/road.jsonl": "{}\n",
    "newworld/story/scenes/s.yaml": "a", "newworld/story/quests/q.yaml": "a", "newworld/story/talk/camp/t.tsv": "a",
    "newworld/art/map-markers/m.json": "{}", "mods/dependencies.json": '{"mods": [{"id": "argonia-skse", "sha256": "aaaaaaaaaaaa"}]}',
    "mcm/config.json": "{}", "papyrus/A.psc": "s", "plugin/Argonia/RecordData.yaml": "a", "plugin/ArgoniaMapMarkers/RecordData.yaml": "a",
    ".gitignore": "out/\n__pycache__/\n"}


@pytest.fixture(scope="module")
def main_judged(tmp_path_factory):
    """Main judged green once by a whole pass of the real scripts. The tests share it, each landing its own commits on it."""
    tmp = tmp_path_factory.mktemp("kinds")
    w = Kinds(tmp)
    w.build()
    r = w.judge()
    assert "is ready to copy" in r.stdout, (r.stdout + r.stderr)[-6000:]
    return w


class Kinds:
    """A small repository with the real scripts in it, its shared test's tree, and what a pass of a commit ran."""

    def __init__(self, tmp):
        self.tmp, self.repo, self.state = tmp, tmp / "repo", tmp / "state"
        self.world = self.repo / "out/newworld/plugin/ArgoniaNewWorld.esm"
        self.env = {**ENV(tmp, self.state, self.repo), "ARGONIA_DERIVED": str(tmp / "derived"),
                    "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@b", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@b"}

    def put(self, path, text):
        p = self.repo / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def build(self):
        for f in ("infra/gpu-box/places_deploy.sh", "infra/gpu-box/deploy_keys.sh", "tools/output_versions.py", "tools/output_versions.json",
                  "tools/places/heavy_lock.py", *(f"tooling/{n}" for n in ("ready_build.sh", "judged.py", "steps.py", "sums.py", "seal_whole.py",
                                                                          "ready_table.py", "importlog/sitecustomize.py"))):
            self.put(f, (ROOT / f).read_text())
        for f, text in {**DATA, **TABLES}.items():
            self.put(f, text)
        self.put("tools/stub.py", STUB)
        for f, name in MODULES.items():
            self.put(f, f"import sys\nfrom tools import stub\nif __name__ == '__main__': stub.main({name!r}, sys.argv[1:])\n")
        self.put("tools/places/plugin_places.py", "import sys\nfrom tools import stub\ndef all_places(b): return b['all_places']\n"
                 "if __name__ == '__main__': stub.main('plugin_places', sys.argv[1:])\n")
        self.put("tools/places/placed_links.py", "import sys\nfrom tools import stub\n"
                 "if __name__ == '__main__': stub.main('placed_links', sys.argv[1:])\n")
        self.put("tools/ArgoniaPlugin/plugin.sh", 'exec python3 -m tools.plugin_stub "$@"\n')
        self.put("tools/ArgoniaPlugin/bin.sh", "echo out/bin\n")
        for f in ("infra/gpu-box/stack.py", "tooling/update_base.py"):
            self.put(f, "")
        self.put("tooling/argonia_seed_files.py", "print('tools/ArgoniaPlugin/Seq.cs')\n")     # the tool's own files, never content
        self.put("tools/ArgoniaPlugin/Seq.cs", "x")
        self.put("tooling/map_check.sh", 'cd "$1" && python3 -m tools.plugin_stub markers\n')
        for d in {Path(f).parent for f in (*MODULES, *TABLES)} | {Path("tools")}:
            self.put(d / "__init__.py", "")
        home = self.tmp
        for f in (".argonia/venv/bin/python", ".dotnet/dotnet"):
            (home / f).parent.mkdir(parents=True, exist_ok=True)
            (home / f).write_text('#!/bin/bash\n' + ('exec python3 "$@"\n' if "venv" in f else "exit 0\n"))
            (home / f).chmod(0o755)
        (home / ".argonia/mods").mkdir(); (home / ".argonia/mods/built-argonia-skse-aaaaaaaaaaaa.tar").write_text("t")
        (home / "derived/argonia-faces").mkdir(parents=True)
        (home / "derived/argonia-faces/stamps.json").write_text('{"bake:a": 1}')
        self.state.mkdir()
        git(self.repo, self.env, "git init -q -b main && git add -A && git commit -qm one && git init -q --bare ../origin.git && "
                                 "git remote add origin ../origin.git && git push -q origin main && git fetch -q origin && "
                                 "git worktree add -q --detach ../ready origin/main")
        self.world.parent.mkdir(parents=True); self.world.write_text("world")
        ready = self.tmp / "ready"
        (ready / "out/gpu/papyrus").mkdir(parents=True); (ready / "out/gpu/papyrus/A.pex").write_text("p")
        (ready / "out/newworld").symlink_to(self.repo / "out/newworld")

    def judge(self, commit="HEAD"):
        """The verdict of main's newest commit, by the real command."""
        (self.state / "ready-build.steps.jsonl").unlink(missing_ok=True)
        return again(self.tmp, self.env)

    def ran(self):
        """The steps the last judgement ran; None when no pass was made at all."""
        log = self.state / "ready-build.steps.jsonl"
        rows = [json.loads(ln) for ln in log.read_text().splitlines()] if log.exists() else []
        if not any("ran" in r for r in rows if r["step"] == "scenes"):
            return None
        return {r["step"] for r in rows if r["ran"]}

    def rows(self, step):
        """Whether the step ran, each time the last judgement came to it."""
        return [r["ran"] for r in map(json.loads, (self.state / "ready-build.steps.jsonl").read_text().splitlines()) if r["step"] == step]

    def land(self, **files):
        """One commit onto main, the files given by path."""
        for path, text in files.items():
            self.put(path, text)
        git(self.repo, self.env, "git add -A && git commit -qm change && git push -q origin main")

    def selects(self, *args, stand=True):
        """judged.py selects over the last commit, in the test's own tree: (exit code, {step})."""
        if stand:
            git(self.tmp / "ready", self.env, "git reset -q --hard main")    # as a pass stands before it asks
        r = subprocess.run(["python3", str(self.repo / "tooling/judged.py"), "selects", "main~1", "main", "--keys",
                            str(self.tmp / "ready/out/deploy-keys"), *args], cwd=self.tmp / "ready", env=self.env, capture_output=True, text=True)
        return r.returncode, {ln.split(": ")[1] for ln in r.stdout.splitlines()}


def test_one_places_change_costs_that_place_and_what_reads_it(main_judged):
    """Owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as
    possible". A piece added to one place of two: the other place, the scenes, the quests' seed, the map and every made
    file, the faces among them, are kept, and the one check that does read the places runs once (2026-12-25: twice a pass,
    since its key held the path of the plugin, which the early run and the run in turn name differently)."""
    w = main_judged
    w.land(**{"newworld/places/camp/refs.jsonl": '{"base": "tent"}\n{"base": "pot"}\n'})
    code, steps = w.selects()
    assert code == 1 and "place camp" in steps and "place fen" not in steps and not steps & {"scenes", "quests", "faces", "map-check", "signs"}
    r = w.judge()
    # quests-world: the quests' reach and hostiles are judged on the built plans of the places
    assert w.ran() == {"place camp", "quests-world"}, r.stdout + r.stderr
    assert w.rows("quests-world") == [True, False], "once by the early run, and kept in turn"
    # what the check does read moves it: the plugin's bytes, wherever it is read from
    esp = w.tmp / "ready/out/places/plugin/ArgoniaNWPlaces.esp"
    assert hashlib.sha256(esp.read_bytes()).hexdigest() in (w.tmp / "ready/out/deploy-keys/places-plugin.sum").read_text()


def test_a_data_source_costs_the_steps_that_read_it(main_judged):
    """2026-12-14: a row of the mined sources with its tables cost 1,226 s (c88ba319a)."""
    w = main_judged
    # read by one step: that step alone
    w.land(**{"newworld/sources/art/trade-marks.json": '{"a": 1}'})
    assert "signs" in w.selects()[1]
    r = w.judge()
    assert w.ran() == {"signs"}, r.stdout + r.stderr
    # read by a place's plan alone: that place, its check and no other
    w.land(**{"newworld/sources/stock/places/camp.json": "[2]"})
    assert w.selects("--places") == (1, {"check camp stock"})
    # read by the scenes' and the quests' seeds
    w.land(**{"newworld/sources/magic/patch.json": '{"a": 1}'})
    assert w.selects() == (1, {"scenes", "quests"})
    # read by a place's plan and by no check: only the place's own question says so
    w.land(**{"newworld/sources/travel/camp.json": "[2]"})
    assert w.selects() == (0, set()) and w.selects("--places") == (1, {"place camp"})
    w.judge()
    assert w.ran() == {"place camp", "quests-world", "scenes", "quests"}
    (w.state / "main-promise-faults.json").unlink()
    # read by none, with the table made of it: no pass, and the verdict is this commit's
    w.land(**{"newworld/places/sources_mined.jsonl": '{"id": "n"}\n', "newworld/sources/research/fen.json": '{"a": 1}',
              "newworld/sources/research/new/camp.json": "{}", "newworld/story/data/db/road.jsonl": '{"a": 1}\n'})
    assert w.selects("--places") == (0, set())
    r = w.judge()
    head = subprocess.run(["git", "rev-parse", "main"], cwd=w.repo, env=w.env, capture_output=True, text=True).stdout.strip()
    assert w.ran() is None and "no step reads what changed" in r.stdout and "is ready to copy" in r.stdout, r.stdout + r.stderr
    assert json.loads((w.state / "ready.json").read_text())["commit"] == head
    assert (w.state / "main-promise-faults.json").exists()        # the promises read the travel network: asked again


def test_a_seed_runs_for_the_names_its_own_lines_say_and_for_no_other_word_of_a_person(main_judged):
    """2026-12-25: both seeds were keyed on newworld/sources/people whole, of which they take the shown name of whoever
    their lines say, and of whoever a topic is about."""
    w = main_judged
    people = lambda name, other: json.dumps({"people": [{"id": "reed.P1", "name": name}, {"id": "reed.P2", "name": other}]})
    # a place not drafted yet: no place's own question says that its people moved
    src, seeds = "newworld/sources/people/reed.json", {"scenes", "quests"}
    w.land(**{"newworld/story/quests/q.yaml": "Ask for Sesk.", src: people("Sesk", "Okeeh")})
    r = w.judge()
    assert "quests" in w.ran(), r.stdout + r.stderr
    for now, ran in ((people("Sesk", "Teeba"), set()), (people("Seska", "Teeba"), {"quests"})):    # said by no line; by a quest's
        w.land(**{src: now})
        assert w.selects()[1] >= seeds, "the judge is still told that they read the people sources"
        r = w.judge()
        assert w.ran() is not None and w.ran() & seeds == ran, (now, r.stdout + r.stderr)


def test_people_of_gives_whoever_the_texts_say_or_have_a_topic_about(tmp_path):
    """The seeds' digest of the people sources (places_deploy.sh people_of), as Talk.cs PeopleNames and Says take them."""
    sh = (ROOT / "infra/gpu-box/places_deploy.sh").read_text()
    end = 'echo "$KEY_DIR/$n-people.txt"; }'
    fn = sh[sh.index("people_of() {"):sh.index(end) + len(end)]
    src = tmp_path / "newworld/sources/people"
    src.mkdir(parents=True); (tmp_path / "forms").mkdir(); (tmp_path / "talk/fen").mkdir(parents=True)
    (tmp_path / "forms/q.json").write_text(json.dumps({"lines": [{"text": "Ask for Sesk, or for R\u00eal."}]}))    # as json writes it: escaped
    (tmp_path / "talk/fen/t.tsv").write_text("talk.name:fen.P3\tAt the weir with Old\ntalk.fen\tDralin.\n")
    (src / "lookups.json").write_text("[1]")

    def of(*texts, **names):
        (src / "fen.json").write_text(json.dumps({"people": [{"id": f"fen.{k}", "name": v, "backstory": str(names)} for k, v in names.items()]}))
        r = subprocess.run(["bash", "-c", f'set -euo pipefail\n{fn}\ncat "$(people_of quests {" ".join(texts)})"'], cwd=tmp_path,
                           env={**os.environ, "KEY_DIR": str(tmp_path)}, capture_output=True, text=True, check=True)
        return r.stdout
    # and the story's tables that the C# reads of itself (QuestKit.cs Rows) are in both seeds' key
    import re
    data = sh[sh.index("QUEST_DATA=("):sh.index("\n# never newworld/sources/people")]
    cs = "".join((ROOT / f"tools/ArgoniaPlugin/{f}.cs").read_text() for f in ("QuestForm", "QuestFormRead"))
    tables = set(re.findall(r'QuestKit\.Rows\("(\w+)"\)', cs))
    assert tables and all(f"story/data/db/{t}.jsonl" in data.split() + data.replace(")", " ").split() for t in tables), tables
    names = {"P1": "Sesk", "P2": "Old Dralin", "P3": "Keel-Ra", "P4": "Okeeh", "P5": "R\u00eal", "P6": "Guard", "P7": ""}
    row = lambda *who: "".join(json.dumps(["fen", f"fen.{p}", names[p]]) + "\n" for p in who)
    assert of("forms", **names) == row("P1", "P5")
    assert of("forms", "talk", **names) == row("P1", "P2", "P3", "P5")      # a name over two rows; a topic about somebody
    was = of("forms", **names)
    assert of("forms", **{**names, "P4": "Teeba", "P8": "Wuja"}) == was     # said by no line, and somebody new
    assert of("forms", **{**names, "P4": "Sesk"}) != was != of("forms", **{**names, "P1": "Seska"})
    assert "lookups.json" in of("forms", **{**names, "P4": 0})              # a name the C# would stop on: every source's bytes
    (tmp_path / "forms/q.json").write_text("{not json")                     # not to be read: every source's bytes
    whole = of("forms", **names)
    assert "fen.json" in whole and "lookups.json" in whole and of("forms", **{**names, "P4": "Teeba"}) != whole


def _plugin(*groups, masters=("Skyrim.esm",)):
    """A plugin's bytes: each group (type, its records), a record (form id, flags, its fields)."""
    import struct
    import zlib

    def fields(rows):
        return b"".join(s + struct.pack("<H", len(v)) + v for s, v in rows)

    def record(sig, fid, flags, rows):
        body = fields(rows)
        if flags & 0x40000:
            body = struct.pack("<I", len(body)) + zlib.compress(body)
        return sig + struct.pack("<IIIII", len(body), flags, fid, 0, 0) + body
    out = record(b"TES4", 0, 0, [(b"HEDR", b"\0" * 12)] + [x for m in masters for x in ((b"MAST", m.encode() + b"\0"), (b"DATA", b"\0" * 8))])
    for sig, recs in groups:
        body = b"".join(record(sig, *r) for r in recs)
        out += b"GRUP" + struct.pack("<I4sIII", 24 + len(body), sig, 0, 0, 0) + body
    return out


def test_the_faces_key_moves_for_what_a_face_is_made_from_and_for_nothing_else_of_the_places(tmp_path, monkeypatch):
    """2026-12-25: `faces_in` held the places plugin whole, so one piece added to any place ran the faces' build, their
    checks and the bake's dry copy. The key is of what faces.py takes from the plugin and from each person's plan row."""
    from tools.places import faces
    monkeypatch.delenv("FACES_ESP", raising=False)
    monkeypatch.setattr(faces, "ROOT", tmp_path)
    (tmp_path / "plugin").mkdir(); (tmp_path / "shards/camp").mkdir(parents=True); (tmp_path / "newworld/sources/people").mkdir(parents=True)
    (tmp_path / "plugin/build.json").write_text('{"all_places": ["camp"]}')
    person = [(b"EDID", b"ANP_Sesk\0"), (b"VMAD", b"s1"), (b"ACBS", b"c" * 24), (b"SNAM", b"f" * 8), (b"RNAM", b"r" * 4), (b"PKID", b"p" * 4),
              (b"PNAM", b"h" * 4), (b"DOFT", b"o" * 4), (b"NAM9", b"m" * 76)]
    base = {b"NPC_": [(0x01000001, 0x40000, person)], b"HDPT": [(0x01000002, 0, [(b"EDID", b"a")])], b"OTFT": [(0x01000003, 0, [(b"INAM", b"i" * 4)])],
            b"LVLN": [(0x01000004, 0, [(b"LVLO", b"l" * 12)])], b"PACK": [(0x01000005, 0, [(b"EDID", b"k")])],
            b"CELL": [(0x01000006, 0, [(b"DATA", b"d")])], b"QUST": [(0x01000007, 0, [(b"EDID", b"q")])]}
    plan = {"people": {"npcs": [{"id": "camp.P1", "fk": "ArgoniaNWPlaces.esp:000001", "from": "a.esp:000001", "name": "Sesk",
                                 "role": "trader", "look": {"head_parts": ["h"]}, "packages": ["day"]}]},
            "refs": [1]}
    rows = {"people": [{"id": "camp.P1", "race": "ArgonianRace", "sex": "female", "backstory": "a"}]}

    def key(groups=base, plan=plan, rows=rows, **kw):
        (tmp_path / "plugin/ArgoniaNWPlaces.esp").write_bytes(_plugin(*groups.items(), **kw))
        (tmp_path / "shards/camp/plan.json").write_text(json.dumps(plan))
        (tmp_path / "newworld/sources/people/camp.json").write_text(json.dumps(rows))
        return faces.inputs(tmp_path)

    def field(sig, value):
        assert any(s == sig for s, _ in person)
        return {**base, b"NPC_": [(0x01000001, 0x40000, [(s, value if s == sig else v) for s, v in person])]}

    def row(**kw):
        return {**plan, "people": {"npcs": [{**plan["people"]["npcs"][0], **kw}]}}
    was = key()
    assert key() == was
    for other in (b"PACK", b"CELL", b"QUST"):                 # a person's hours, a thing placed or the ground, a quest
        assert key({**base, other: base[other] + [(0x010000FF, 0, [(b"EDID", b"new")])]}) == was, other
    for f in (b"VMAD", b"SNAM", b"PKID"):                      # a person's script, factions and packages
        assert key(field(f, b"zz")) == was, f
    assert key({**base, b"LVLN": [(0x01000004, 0, [(b"LVLO", b"z" * 12)])]}) == was          # only that it is a list
    assert key(plan={**row(packages=["night"]), "refs": [1, 2]}) == was
    assert key(rows={"people": [{**rows["people"][0], "backstory": "b"}]}) == was
    moved = [key(field(f, b"zz")) for f in (b"EDID", b"ACBS", b"RNAM", b"PNAM", b"DOFT", b"NAM9")]       # race, sex, template, head, dress, morphs
    moved += [key({**base, b"NPC_": base[b"NPC_"] + [(0x01000009, 0, person)]}), key({k: v for k, v in base.items() if k != b"LVLN"})]
    moved += [key({**base, k: [(base[k][0][0], 0, [(b"EDID", b"other")])]}) for k in (b"HDPT", b"OTFT")]
    moved += [key({**base, k: [(0x01000010, 0, [(b"EDID", b"new")])]}) for k in (b"RACE", b"TXST", b"CLFM", b"FLST", b"CLAS", b"ARMO", b"ARMA", b"VTYP")]
    moved += [key(plan=row(**{k: "z"})) for k in ("id", "fk", "from", "name", "role", "look")]
    moved += [key(rows={"people": [{**rows["people"][0], k: "z"}]}) for k in ("race", "sex")]
    moved.append(key(masters=("Skyrim.esm", "Argonia.esp")))
    assert all(m != was for m in moved) and len({tuple(m) for m in moved}) == len(moved)
    # the plugin the caller names is the one read, as the build and the bake read it; one that is no plugin has no key
    other = tmp_path / "staged.esp"
    other.write_bytes(_plugin(*field(b"PNAM", b"yy").items()))
    key()
    monkeypatch.setenv("FACES_ESP", str(other))
    assert faces.inputs(tmp_path) != was
    other.write_bytes(b"")
    with pytest.raises(ValueError):
        faces.inputs(tmp_path)


def test_a_world_source_costs_nothing_until_the_world_file_is_made_of_it(main_judged):
    """2026-12-15: a world source and its places cost 10,824 s (e204c71ef). The pass reads the world as the world file,
    never the sources a world rebuild makes it from."""
    w = main_judged
    w.judge()
    w.land(**{"newworld/sources/roads/levels/r1.json": "[2]", "newworld/sources/roads/levels/r2.json": "[1]",
              "newworld/sources/ecology/rows.jsonl": '{"a": 1}\n'})
    # a pass at work on the commit before is not stopped for it, and is for a file a step reads
    at = subprocess.run(["python3", "tooling/judged.py", "digest", "main~1", "--world", str(w.world)], cwd=w.repo, env=w.env,
                        capture_output=True, text=True).stdout.strip()
    old = subprocess.run(["git", "rev-parse", "main~1"], cwd=w.repo, env=w.env, capture_output=True, text=True).stdout.strip()
    f = w.state / "at-work"
    f.write_text(f"{at} {old}\n")
    stale = ["python3", "tooling/judged.py", "stale", str(f), "main", "--world", str(w.world)]
    keys = ["--keys", str(w.tmp / "ready/out/deploy-keys")]
    assert subprocess.run([*stale, *keys], cwd=w.repo, env=w.env).returncode == 1
    assert subprocess.run(stale, cwd=w.repo, env=w.env).returncode == 0                 # nothing to ask: stopped, as before
    r = w.judge()
    assert w.ran() is None and "no step reads what changed" in r.stdout, r.stdout + r.stderr
    # the world file made again of it: the steps that read the world file (Argonia.esp's build among them), and
    # no place, form, banner or sign
    w.world.write_text("world two")
    assert subprocess.run([*stale, *keys], cwd=w.repo, env=w.env).returncode == 0
    r = w.judge()
    assert w.ran() == {"argonia", "markers-check", "map-check", "scenes", "quests", "borders", "vmad", "faces"}, r.stdout + r.stderr


def test_what_is_not_known_to_be_unread_is_a_pass(main_judged):
    w = main_judged
    k = w.tmp / "ready/out/deploy-keys"
    for path, text in (("mods/dependencies.json", DATA["mods/dependencies.json"] + "\n"), ("mcm/config.json", '{"a": 1}'),
                       ("newworld/sources/own/still_models.json", '{"a": 1}'), ("newworld/story/notes.json", "{}"),
                       ("newworld/sources/people/fen.json", "[1]")):        # a new file beside ones that are read
        w.land(**{path: text})
        code, steps = w.selects()
        assert code == 1 and steps, path
    w.land(**{"newworld/sources/research/fen.json": '{"a": 2}'})
    assert w.selects() == (0, set())
    for rec in ("map-check.step.json", "borders.inputs", "quests.reads"):   # a step that left no record: not known
        was = (k / rec).read_text()
        (k / rec).unlink()
        assert w.selects()[0] == 2, rec
        (k / rec).write_text(was)
    s = w.tmp / "ready/tools/places/__main__.py"
    was = s.read_text()
    s.write_text("raise SystemExit(1)\n")                                   # the places could not be asked
    assert w.selects("--places", stand=False)[0] == 2
    s.write_text(was)


@pytest.mark.deploy   # two whole passes, 20 s of processor: the lane check gives twelve test files 120 s between them
def test_a_verdict_is_carried_over_a_source_only_when_green_whole_and_newer_than_every_record(main_judged):
    w = main_judged
    w.judge()
    k, jd = w.tmp / "ready/out/deploy-keys", w.state / "judged.json"

    def red():
        jd.write_text(json.dumps({**json.loads(jd.read_text()), "game": "red"}))

    def broken_set():
        d = w.state / "seals" / json.loads(jd.read_text())["build"]
        (d / "Argonia.esp").write_text("rewritten")

    for n, spoil in enumerate((red, broken_set)):
        w.land(**{"newworld/sources/research/fen.json": f'{{"n": {n}}}'})
        assert w.selects("--places", "--verdict", str(jd)) == (0, set())
        spoil()
        r = w.judge()
        assert w.ran() == set() and "making main at" in r.stdout, (spoil.__name__, r.stdout + r.stderr)
    # a pass that was stopped before its verdict left a step's record: of another commit than the one judged
    t = jd.stat().st_mtime_ns + 10**9
    os.utime(k / "signs.inputs", ns=(t, t))
    assert w.selects("--places", "--verdict", str(jd))[0] == 2
    assert '--places --verdict "$jd"' in SH.read_text()
    os.utime(k / "signs.inputs", ns=(1, 1))


def test_every_step_the_real_scripts_name_is_known_to_the_judge():
    """A step added to the pass is read by `selects` from the scripts themselves; the made files' builds that keep no
    record are covered by UNRECORDED."""
    import re
    sys.path.insert(0, str(SH.parent))
    import judged
    kept, marked, seeds = judged.steps_declared(ROOT)
    deploy = [ln for ln in (ROOT / "infra/gpu-box/places_deploy.sh").read_text().splitlines() if not ln.lstrip().startswith("#")]
    assert {"markers-check", "scenes-forms", "quests-world", "doors-cache", "map-check"} <= kept
    assert {"argonia", "scenes", "quests", "borders", "vmad", "seq", "faces", "banners", "signs", "menus", "papyrus"} <= marked
    assert seeds == {"scenes", "quests"}
    assert len(kept) == sum(bool(re.search(r"\bkeyed [a-z]", ln)) for ln in deploy) + 1      # and the map check's own
    # a build that runs every pass and keeps no record: what it names of the sources is UNRECORDED
    for mod in {m for ln in deploy if "keyed" not in ln for m in re.findall(r"-m (tools\.newart\.\w+|tools\.places\.hist_states) build", ln)}:
        text = (ROOT / (mod.replace(".", "/") + ".py")).read_text()
        for d in re.findall(r'"sources" / "(\w+)"|newworld/sources/(\w+)', text):
            assert judged.UNRECORDED.search(f"newworld/sources/{d[0] or d[1]}/x"), (mod, d)
