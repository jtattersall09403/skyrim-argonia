"""tooling/lost_work.py (tick_jobs.py --lost): work whose result was not used, by cause."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lost_work as L  # noqa: E402


def job(d, name, cmd, rc, log, cwd="/t"):
    for ext, text in (("cmd", cmd), ("cwd", cwd), ("rc", rc), ("log", log)):
        (d / f"{name}.{ext}").write_text(text)


def test_causes_are_told_apart(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "JOBS", tmp_path); monkeypatch.setattr(L, "STATE", tmp_path)
    table = "What your change was checked on:\n  judged main at abc1234, game files x\n"
    # 2026-12-07: every quests-only table exited 1 with no red row (an empty places list read as "not ok")
    job(tmp_path, "cmq3", "tooling/check_my_quests.sh", "1", "questform: dry seed, 0 quest(s) refused, 5 build\n" + table)
    job(tmp_path, "cmq5", "tooling/check_my_quests.sh", "1", table + "  NO  quest all quests  8 checks  placements red\n")
    job(tmp_path, "rb1", "tooling/ready_build.sh", "1", "ready-build: FAILED: the tree moved under the run from a to b\n")
    job(tmp_path, "pf", "infra/gpu-box/places_deploy.sh --preflight", "1", "places game-files check refused: the tree is not its commit\n")
    job(tmp_path, "cmq6", "tooling/check_my_quests.sh", "1", "questform: x\n" + table, cwd="/t")
    job(tmp_path, "land1", "make land", "1", "FAILED tests\n")
    # 2026-12-07 19:09: an update stopped on a missing soundtrack pack; another on the main tree behind
    job(tmp_path, "upm3", "tooling/update_play_machine.sh", "1", "fetch failed: soundtrack pack\n")
    job(tmp_path, "upm1", "tooling/update_play_machine.sh", "0", "copied\n")
    # a change refused for its own fault is the change's red, not a refusal to judge
    job(tmp_path, "pg37", "bash tools/ArgoniaPlugin/plugin.sh pg-test pg37", "1",
        "Unhandled exception. QuestForm+Refused: questform quest.pg.pg37: placement: door has no name\n")
    (tmp_path / "places-deploys.jsonl").write_text("".join(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                                                        "esp_sha256": "e", "world_sha256": "w", "commit": "c"}) + "\n"
                                                             for _ in range(2)))
    got = {c: sorted(n for n, _ in items) for c, items in L.lost(time.time() - 3600).items()}
    assert got["failed for the tool's own state"] == ["cmq3", "cmq6"]
    assert got["play machine update failed"] == ["upm3"]
    assert got["voided"] == ["rb1"] and got["refused before judging"] == ["pf"]
    assert len(got["play machine updated with the same game files"]) == 1
    fails = got["failed for the tool's own state"] + got["voided"] + got["refused before judging"]
    assert "cmq5" not in fails and "pg37" not in fails and "land1" not in sum(got.values(), [])
    assert len(got["run again on the same commit"]) == 2   # three runs of one command on one commit


def test_a_quests_only_table_with_green_rows_is_green():
    from tools.places.verdicts import lines
    ok, _ = lines({"commit": "c", "game_files": "g", "places": [],
                   "quests": [{"quest": "all quests", "checks": {"seed": "green"}}]})
    assert ok


def test_shared_test_reds_from_outside_their_commit_are_counted(tmp_path, monkeypatch):
    """2026-12-07 15:12 (rows checked against other game files after a stray run was killed) and 15:26 (a mod pack
    overwritten by an unlanded branch) were missed."""
    runs = tmp_path / "runs"; runs.mkdir()
    (runs / "ready-build-4c3434bcd.log").write_text("  NO  jal-veesa  21 checks  checked against other game files (32)\n")
    (runs / "ready-build-906cbe207.log").write_text("1 failed: argonia-skse\nplaces deploy refused: stack.py fetch argonia-skse\n")
    (runs / "ready-build-6efd392cc.log").write_text("jal-veesa: under its build the world changed: 73 cells\n")
    (runs / "ready-build-aaaaaaaaa.log").write_text("  NO  helstrom  21 checks  streets red 5\n")
    monkeypatch.setattr(L, "JOBS", tmp_path); monkeypatch.setattr(L, "STATE", tmp_path)
    monkeypatch.setenv("READY_RUNS", str(runs))
    got = {c: [n for n, _ in v] for c, v in L.lost(time.time() - 3600).items()}
    assert got["shared test red for a cause outside its commit: rows checked against other game files"] == ["4c3434bcd"]
    assert got["shared test red for a cause outside its commit: a mod pack it fetches"] == ["906cbe207"]
    assert got["shared test red for a cause outside its commit: the world file changed under it"] == ["6efd392cc"]
    assert not any("aaaaaaaaa" in v for v in got.values())
