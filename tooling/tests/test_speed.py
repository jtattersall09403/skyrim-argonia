"""The speed reading: patterns ranked by what they cost, never single jobs (tooling/speed.py)."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import speed as S  # noqa: E402

KNOWN = {"thorn", "gideon", "mine-28-m65"}


def test_a_run_is_of_one_family_whatever_place_lane_or_switch():
    f = lambda k: S.family(k, KNOWN)  # noqa: E731
    assert f("places draft check thorn --no-build") == f("tools.places draft check gideon --only rooms") == f("place draft check thorn") == "places draft check"
    assert f("tools.places.placing batch thorn --from script furnish-thorn rooms") == "places placing batch"
    assert f("tools.places.placing.density mine-28-m65") == "places placing density"
    assert f("look daemon thorn room Hall") == "look daemon" and f("script kits shot.py Bath") == "shot.py"
    assert f("pytest -q test_a.py") == "pytest" and f("tools.kits.economy.blocks gideon --write") == "tools.kits.economy.blocks"


def test_families_are_ranked_by_hours_and_queue_and_a_rerun_on_the_same_files_is_counted():
    run = lambda at, k, cpu, files: {"at": at, "kind": k, "cwd": "/w", "cpu_s": cpu, "files": files}  # noqa: E731
    waits = [{"at": "1", "kind": "places build thorn", "wait_s": 50.0},                       # before the first row a run: its usual cost
             {"at": "5", "kind": "places draft check thorn", "wait_s": 4000.0}]
    runs = [run("3", "places draft check thorn", 100.0, "a"), run("4", "places draft check thorn", 100.0, "a"),
            run("5", "places draft check thorn", 100.0, "b"), run("5", "places rulings", 0.1, "b")]
    top, cpu, wait = S.families(runs, waits, {"_cpu": {"places build thorn": [0.5]}, "_dur": {"places build thorn": [400.0]}}, KNOWN)
    assert [g["name"] for g in top] == ["places draft check", "places build"] and round(cpu) == 500 and wait == 4050
    assert top[0]["again"] == 100.0 and top[0]["of"] == 300.0 and "hold its result" in S.way(top[0]) and top[1]["guessed"] == 1


def test_one_step_written_by_several_lanes_and_a_lanes_own_round_are_said(tmp_path):
    assert S.shared([{"kind": f"script {la} stills.py x"} for la in ("a", "b", "a")] + [{"kind": "script a own.py"}]) == [("stills.py", ["a", "b"], 3)]
    (tmp_path / "ysan.md").write_text("- Round: shoot and read a room: 12.5 min, 8 times: the same six stands\n")
    assert S.told(0, tmp_path) == [("ysan", "shoot and read a room", 8, 100.0, "the same six stands")]
    for i in range(3):
        for ext, t in (("cmd", 1000), ("cwd", 1000), ("rc", 1600)):
            f = tmp_path / f"th-b{i}.{ext}"
            f.write_text("/w/thorn")
            os.utime(f, (t, t))
    assert S.rounds(0, tmp_path) == [("thorn", "th-b", 3, 30.0)]
    (tmp_path / "waits.jsonl").write_text(json.dumps({"at": "2999", "kind": "places build thorn", "wait_s": 10}) + "\n")
    got = S.reading(now=2000.0, heavy=tmp_path, jobs=tmp_path, state=tmp_path)
    assert all(x.startswith("speed: ") for x in got) and "ysan/shoot" in " ".join(got)
