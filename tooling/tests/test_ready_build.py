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


def run(tmp_path, ok, helstrom="green"):
    repo, state = tmp_path / "repo", tmp_path / "state"
    (repo / "infra/gpu-box").mkdir(parents=True)
    (repo / "newworld/places/helstrom").mkdir(parents=True)
    (repo / "newworld/places/helstrom/people.jsonl").write_text("{}\n")
    fake = (GREEN.replace("HELSTROM", helstrom)
            if ok else 'echo "FAIL people (2)"; echo "     helstrom.P1 stop off the walking mesh"; '
                       'echo "  helstrom: its checks failed: people (2)" >&2; exit 1')
    (repo / "infra/gpu-box/places_deploy.sh").write_text(fake + "\n")
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(state), "ARGONIA_MAIN": str(repo),
           "READY_LEVEL": "true"}
    subprocess.run("git init -q && git add -A && git -c user.email=a@b -c user.name=a commit -qm one", shell=True,
                   cwd=repo, env=env, check=True)
    r = subprocess.run(["bash", str(SH)], cwd=repo, env=env, capture_output=True, text=True)
    return r, state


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
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(state), "ARGONIA_MAIN": str(repo),
           "READY_LEVEL": "true"}
    subprocess.run("git -c user.email=a@b -c user.name=a commit -qm two --allow-empty", shell=True, cwd=repo, env=env)
    r2 = subprocess.run(["bash", str(SH)], cwd=repo, env=env, capture_output=True, text=True)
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
