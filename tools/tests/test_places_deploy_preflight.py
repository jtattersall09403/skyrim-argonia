"""places_deploy.sh refreshes a stale places build before anything reaches the play machine."""
from pathlib import Path

SRC = (Path(__file__).resolve().parents[2] / "infra/gpu-box/places_deploy.sh").read_text()


def test_the_refresh_runs_before_the_scenes_and_before_the_machine_is_started():
    refresh = SRC.index("tools.places refresh --dry-run")
    assert refresh < SRC.index("tools/ArgoniaPlugin/plugin.sh scenes")
    assert refresh < SRC.index('"$run" up')
    assert refresh < SRC.index("records_jobs.sh\" papyrus")


def test_the_skse_pack_is_staged_before_the_machine_and_pushed_before_the_stack_is_laid():
    assert SRC.index("fetch --only argonia-skse") < SRC.index('"$run" up')
    assert SRC.index("push --only argonia-skse") < SRC.index("\nstack_on\n")


def test_a_place_left_out_of_the_plugin_refuses_the_deploy():
    assert "not in the plugin (its plan reads world records that moved)" in SRC


def test_refresh_dry_run_names_a_place_whose_plan_no_longer_stands_on_the_world(tmp_path, monkeypatch, capsys):
    from tools.places import build, refresh, variant
    monkeypatch.setattr(variant, "game_places", lambda pdir: ["x"])
    monkeypatch.setattr(refresh, "current", lambda root, out, pid, sha: (True, ""))
    monkeypatch.setattr(refresh, "ground_behind", lambda pid: False)
    monkeypatch.setattr(build, "world_stands", lambda pid, shard: False)
    refresh.main(["--dry-run", "--places-dir", str(tmp_path / "p" / "q"), "--out", str(tmp_path)])
    assert "x: to refresh: its plan reads world records" in capsys.readouterr().out
