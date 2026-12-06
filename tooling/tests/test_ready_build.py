"""tooling/ready_build.sh: main is made ready for the play machine after each arrival; a failure names its faults."""
import json
import subprocess
from pathlib import Path

SH = Path(__file__).resolve().parents[1] / "ready_build.sh"


GREEN = ('d="$ARGONIA_STATE/seals/a900000000000000"; mkdir -p "$d/places/plugin"; printf esp > "$d/places/plugin/ArgoniaNWPlaces.esp"; '
         'h=$(sha256sum "$d/places/plugin/ArgoniaNWPlaces.esp" | cut -c1-16); '
         'echo \'{"all_places": ["camp", "helstrom"]}\' > "$d/places/plugin/build.json"; '
         'echo "{\\"game_files\\": \\"$h\\", \\"places\\": [{\\"place\\": \\"camp\\", \\"checked_against\\": \\"$h\\", \\"checks\\": {\\"streets\\": \\"green\\"}}, '
         '{\\"place\\": \\"helstrom\\", \\"checked_against\\": \\"$h\\", \\"checks\\": {\\"streets\\": \\"HELSTROM\\"}}]}" > "$d/verdicts.json"; '
         'echo "PLACES GAME FILES CHECK OK: build a900000000000000 checked at $d (built from main $(git rev-parse --short HEAD))"')


def run(tmp_path, ok, helstrom="green", extra=""):
    repo, state = tmp_path / "repo", tmp_path / "state"
    (repo / "infra/gpu-box").mkdir(parents=True)
    (repo / "newworld/places/helstrom").mkdir(parents=True)
    (repo / "newworld/places/helstrom/people.jsonl").write_text("{}\n")
    fake = (GREEN.replace("HELSTROM", helstrom)
            if ok else 'echo "FAIL people (2)"; echo "     helstrom.P1 stop off the walking mesh"; '
                       'echo "  helstrom: its checks failed: people (2)" >&2; exit 1')
    (repo / "infra/gpu-box/places_deploy.sh").write_text(extra + fake + "\n")
    (repo / "out/places/plugin").mkdir(parents=True)
    (repo / "out/places/plugin/build.json").write_text('{"esp_sha256": "e1e1", "all_places": ["helstrom"]}')
    (repo / "out/places/shards/helstrom").mkdir(parents=True)
    (repo / "out/places/shards/helstrom/check.json").write_text(
        '{"esp_sha256": "e1e1", "results": {"people": {"ok": false, "n": 2}, "streets": {"ok": true, "n": 0}}}')
    (repo / ".gitignore").write_text("out/\n__pycache__/\n")
    (repo / "tooling").mkdir()
    for f in ("ready_build.sh", "ready_table.py"):
        (repo / "tooling" / f).write_text((SH.parent / f).read_text())
    (repo / "tools/places").mkdir(parents=True)
    (repo / "tools/__init__.py").write_text(""); (repo / "tools/places/__init__.py").write_text("")
    for f in ("verdicts.py", "plugin_places.py"):
        (repo / "tools/places" / f).write_text((SH.parents[1] / "tools/places" / f).read_text())
    env = ENV(tmp_path, state, repo)
    subprocess.run("git init -q -b main && git add -A && git -c user.email=a@b -c user.name=a commit -qm one && "
                   "git init -q --bare ../origin.git && git remote add origin ../origin.git && git push -q origin main "
                   "&& git fetch -q origin", shell=True, cwd=repo, env=env, check=True)
    r = subprocess.run(["bash", "tooling/ready_build.sh"], cwd=repo, env=env, capture_output=True, text=True)
    return r, state


def ENV(tmp_path, state, repo):
    return {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(state), "ARGONIA_MAIN": str(repo),
            "READY_LEVEL": "true"}


def test_a_pass_marks_main_ready(tmp_path):
    r, state = run(tmp_path, True)
    d = json.loads((state / "ready.json").read_text())
    assert r.returncode == 0 and d["build"] == "a900000000000000" and len(d["commit"]) == 40 and "is ready" in r.stdout


def test_a_failure_wakes_with_the_faults_and_keeps_the_last_ready(tmp_path):
    r, state = run(tmp_path, False)
    assert not (state / "ready.json").exists()
    n = json.loads((state / "notices.jsonl").read_text().splitlines()[-1])["what"]
    assert "not ready for the play machine" in n and "stop off the walking mesh" in n and "helstrom:" in n
    assert "ready-build" in (state / "agent-wake-pending").read_text()


def test_the_same_fault_wakes_once(tmp_path):
    r, state = run(tmp_path, False)
    repo = tmp_path / "repo"
    env = ENV(tmp_path, state, repo)
    subprocess.run("git -c user.email=a@b -c user.name=a commit -qm two --allow-empty && git push -q origin main",
                   shell=True, cwd=repo, env=env)
    r2 = subprocess.run(["bash", "tooling/ready_build.sh"], cwd=repo, env=env, capture_output=True, text=True)
    assert "no new notice" in r2.stdout
    assert len((state / "agent-wake-pending").read_text().splitlines()) == 1


def test_a_pass_keeps_its_own_log_and_the_table_it_was_judged_from(tmp_path):
    r, state = run(tmp_path, True)
    d = json.loads((state / "ready.json").read_text())
    assert [p["place"] for p in d["judged"]["places"]] == ["camp", "helstrom"] and Path(d["log"]).exists()
    assert Path(d["log"]).name.startswith("ready-build-") and "ok " in Path(d["log"]).read_text()


def test_a_passed_run_with_a_red_carried_over_place_is_not_ready(tmp_path):
    """Main at c750ef126: Helstrom was carried over, not remade, and its streets check was red; it was called ready."""
    r, state = run(tmp_path, True, helstrom="red 5")
    assert not (state / "ready.json").exists() and "NOT ready" in r.stdout
    assert "streets red 5" in r.stdout


def test_a_main_tree_not_level_with_origin_is_refused(tmp_path):
    """The form-ids commit stayed in the main tree, unpushed, and every later run judged a stale tree."""
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    (state / "ready.json").unlink()
    subprocess.run("git -c user.email=a@b -c user.name=a commit -qm local --allow-empty", shell=True, cwd=repo, env=env)
    r2 = subprocess.run(["bash", "tooling/ready_build.sh"], cwd=repo, env=env, capture_output=True, text=True)
    assert r2.returncode == 1 and "not level with origin" in r2.stdout and not (state / "ready.json").exists()
    assert "could not be levelled" in (state / "notices.jsonl").read_text()


def test_a_script_older_than_origin_s_runs_origin_s(tmp_path):
    r, state = run(tmp_path, True)
    repo = tmp_path / "repo"; env = ENV(tmp_path, state, repo)
    old = tmp_path / "old_ready_build.sh"; old.write_text((repo / "tooling/ready_build.sh").read_text())
    (repo / "tooling/ready_build.sh").write_text(old.read_text() + "# newer\n")
    subprocess.run("git -c user.email=a@b -c user.name=a commit -qam newer && git push -q origin main", shell=True,
                   cwd=repo, env=env, check=True)
    r2 = subprocess.run(["bash", str(old)], cwd=repo, env=env, capture_output=True, text=True)
    assert "older than origin's: running origin's" in r2.stdout and "is ready" in r2.stdout


def test_a_red_run_still_shows_its_table(tmp_path):
    r, state = run(tmp_path, False)
    n = json.loads((state / "notices.jsonl").read_text().splitlines()[-1])["what"]
    assert "the table it was judged on" in n and "helstrom" in n and "people red 2" in n
    t = json.loads((state / "ready-build-last-table.json").read_text())
    assert t["commit"] and t["places"][0]["checks"]["people"] == "red 2"


def test_a_tree_that_moves_under_the_run_is_not_judged(tmp_path):
    """The run said it judged one commit while the tree it read held later files (pg42's rows)."""
    move = 'git -c user.email=a@b -c user.name=a commit -q --allow-empty -m "a later change" >/dev/null; '
    r, state = run(tmp_path, True, extra=move)
    assert r.returncode == 1 and "moved under the run" in r.stdout and not (state / "ready.json").exists()


def test_the_agents_command_parses_and_prints_its_use():
    s = SH.parent / "check_my_place.sh"
    assert subprocess.run(["bash", "-n", str(s)]).returncode == 0
    r = subprocess.run(["bash", str(s)], capture_output=True, text=True)
    assert r.returncode == 2 and "check_my_place.sh <place>" in r.stdout
