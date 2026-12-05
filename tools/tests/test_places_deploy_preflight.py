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


def test_the_deploy_lays_and_records_one_staged_copy():
    copy = SRC.index('esp="$stg/places/plugin/ArgoniaNWPlaces.esp"')
    assert copy < SRC.index('"$run" put "$esp"')
    assert 'faults deployed --out "$stg"' in SRC


def test_the_record_is_the_staged_copy_not_what_out_holds_later(tmp_path):
    import hashlib
    import json
    from tools.ingame import faults
    stg = tmp_path / "stg/places/plugin"
    stg.mkdir(parents=True)
    (stg / "ArgoniaNWPlaces.esp").write_bytes(b"laid")
    sha = hashlib.sha256(b"laid").hexdigest()
    (stg / "build.json").write_text(json.dumps({"esp_sha256": sha, "held": ["a", "b"]}))
    row = faults.record_deploy(tmp_path / "stg", deploys=tmp_path / "state/deploys.jsonl")
    assert row["esp_sha256"] == sha and row["places"] == ["a", "b"]


def test_a_record_from_the_machine_reads_hash_and_places_from_the_laid_plugin(tmp_path, monkeypatch):
    import hashlib
    from tools.ingame import faults
    monkeypatch.setattr(faults, "places_in", lambda esp: ["a", "b"])
    out = faults.stage_from_machine(tmp_path / "m", get=lambda p: p.write_bytes(b"laid"))
    row = faults.record_deploy(out, deploys=tmp_path / "state/deploys.jsonl")
    assert row["esp_sha256"] == hashlib.sha256(b"laid").hexdigest() and row["places"] == ["a", "b"]


def test_places_are_read_from_a_plugins_own_records():
    from tools.ingame import faults
    edids = {"ANP_helstrom_X", "ArgoniaHistSapPool_ProvingGround", "ANWKarsh"}
    assert faults.held_of(edids, ["helstrom", "proving-ground", "jal-veesa"]) == ["helstrom", "proving-ground"]


def test_a_game_left_open_is_closed_after_the_stream_guard_and_before_the_push():
    quit_ = SRC.index("Stop-Process -Name SkyrimSE, skse64_loader")
    assert SRC.index("stream_verdict") < quit_ < SRC.index("push --only argonia-skse")


def test_walkfilm_stop_closes_the_game():
    src = (Path(__file__).resolve().parents[2] / "tools/ingame/walkfilm.py").read_text()
    stop = src.index('a.cmd == "stop"')
    assert "quit_game()" in src[stop:src.index('a.cmd == "index"')]


def test_no_changed_face_means_no_creation_kit_run_and_every_step_is_timed():
    bake = SRC.index('"$here/records_jobs.sh" facegen')
    assert 'if [ "$todo" != 0 ]; then' in SRC[SRC.rindex("todo=", 0, bake):bake]
    assert SRC.count('\nmark "') >= 7


def test_stage_and_borders_keyed_and_faces_built_once():
    from pathlib import Path
    s = Path("infra/gpu-box/places_deploy.sh").read_text()
    r = Path("infra/gpu-box/records_jobs.sh").read_text()
    assert "places-deploy-stage.key" in s and "places-deploy-borders.key" in s
    assert "FACES_BUILT=1" in s and "FACES_BUILT" in r
