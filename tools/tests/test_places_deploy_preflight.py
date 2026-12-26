"""places_deploy.sh refreshes a stale places build before anything reaches the play machine."""
from pathlib import Path

SRC = (Path(__file__).resolve().parents[2] / "infra/gpu-box/places_deploy.sh").read_text()


def test_the_refresh_runs_before_the_scenes_and_before_the_machine_is_started():
    refresh = SRC.index("tools.places refresh --dry-run")
    assert refresh < SRC.index("\nquests_part\n")   # the scenes and quests in turn (their early run starts from the refresh)
    assert SRC.index("quests_part() {") < SRC.index("tools/ArgoniaPlugin/plugin.sh scenes") < SRC.index("\nquests_part\n")
    assert refresh < SRC.index('"$run" up')
    assert refresh < SRC.index("records_jobs.sh\" papyrus")


def test_the_skse_pack_is_staged_before_the_machine_and_pushed_before_the_stack_is_laid():
    assert SRC.index("fetch --only argonia-skse") < SRC.index('"$run" up')
    assert SRC.index("push --only argonia-skse") < SRC.index("stack_on_world NewWorld")


def test_a_place_left_out_of_the_plugin_refuses_the_deploy():
    assert "not in the plugin (its plan reads world records that moved)" in SRC


def test_refresh_dry_run_names_a_place_whose_plan_no_longer_stands_on_the_world(tmp_path, monkeypatch, capsys):
    from tools.places import build, refresh, variant
    monkeypatch.setattr(variant, "game_places", lambda pdir: ["x"])
    monkeypatch.setattr(refresh, "current", lambda root, out, pid, sha: (True, ""))
    monkeypatch.setattr(refresh, "ground_behind", lambda pid: False)
    monkeypatch.setattr(build, "world_stands", lambda pid, shard: False)
    refresh.main(["--dry-run", "--places-dir", str(tmp_path / "p" / "q"), "--out", str(tmp_path)])
    assert "its plan reads world records" in capsys.readouterr().out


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
    quit_ = SRC.index("Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | % { $_.Kill(); $_.WaitForExit")
    assert SRC.index("stream_verdict") < quit_ < SRC.index("push --only argonia-skse")


def test_walkfilm_stop_closes_the_game():
    src = (Path(__file__).resolve().parents[2] / "tools/ingame/walkfilm.py").read_text()
    stop = src.index('a.cmd == "stop"')
    assert "quit_game()" in src[stop:src.index('a.cmd == "index"')]


def test_no_changed_face_means_no_creation_kit_run_and_every_step_is_timed():
    bake = SRC.index('"$here/records_jobs.sh" facegen')
    assert '[ "$todo" != 0 ] || { keep_faces; return; }' in SRC[SRC.rindex("todo=", 0, bake):bake]
    assert SRC.count('\nmark "') >= 7


def test_stage_and_borders_keyed_and_faces_built_once():
    from pathlib import Path
    s = Path("infra/gpu-box/places_deploy.sh").read_text()
    r = Path("infra/gpu-box/records_jobs.sh").read_text()
    assert "places-deploy-stage.key" in s and "key_fresh borders" in s
    assert "FACES_BUILT=1" in s and "FACES_BUILT" in r


def _keys(tmp_path, script):
    import subprocess
    return subprocess.run(["bash", "-c", f". infra/gpu-box/deploy_keys.sh; {script}"], capture_output=True, text=True,
                          env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "ARGONIA_STATE": str(tmp_path)}, check=True).stdout


def test_sync_plan_sends_only_what_changed(tmp_path):
    a = tmp_path / "a"
    (a / "meshes").mkdir(parents=True); (a / "textures").mkdir()
    (a / "meshes/x").write_text("1"); (a / "textures/y").write_text("2"); (a / "bake.json").write_text("{}")
    old = _keys(tmp_path, f"tree_manifest {a} meshes textures")
    assert "bake.json" not in old and "./meshes/x" in old
    (tmp_path / "old").write_text(old)
    (a / "meshes/x").write_text("3"); (a / "meshes/z").write_text("n"); (a / "textures/y").unlink()
    (tmp_path / "new").write_text(_keys(tmp_path, f"tree_manifest {a} meshes textures"))
    plan = _keys(tmp_path, f"sync_plan {tmp_path}/old {tmp_path}/new").split("\n")
    assert plan[:3] == ["put ./meshes/x", "put ./meshes/z", "del ./textures/y"]
    assert _keys(tmp_path, f"sync_plan {tmp_path}/new {tmp_path}/new") == ""


def test_input_key_reads_content_not_path_and_marks(tmp_path):
    f, g = tmp_path / "f", tmp_path / "g"
    f.write_text("same"); g.write_text("same")
    assert _keys(tmp_path, f"input_key {f}") == _keys(tmp_path, f"input_key {g}")
    k = _keys(tmp_path, f"input_key {f}").strip()
    assert _keys(tmp_path, f"key_fresh s {k} && echo fresh || echo stale").strip() == "stale"
    assert _keys(tmp_path, f"key_mark s {k}; key_fresh s {k} && echo fresh").strip() == "fresh"
    f.write_text("changed")
    assert _keys(tmp_path, f"input_key {f}").strip() != k


def test_deploy_keys_steps_and_waits_on_the_real_condition():
    from pathlib import Path
    s = Path("infra/gpu-box/places_deploy.sh").read_text()
    for step in ("key_fresh scenes", "key_fresh seq", "key_fresh borders", "sync_dir \"$bn_dir\"", "argonia-faces meshes textures"):
        assert step in s, step
    assert "Start-Sleep 3" not in s and "Remove-Item C:\\argonia\\ours\\derived-NewWorld" not in s
    assert s.count("faces check |") == 1 and "clock: the machine is" in s
    assert "Start-Sleep 3 }" not in Path("infra/gpu-box/stack.ps1").read_text()


def test_the_build_key_ignores_tests_docs_and_heap_bounds_but_not_inputs(tmp_path):
    import subprocess
    keys = Path(__file__).resolve().parents[2] / "infra/gpu-box/deploy_keys.sh"
    for f in ("tools/a.py", "tools/tests/test_a.py", "tools/test_b.py", "tools/README.md", "tools/ArgoniaPlugin/heap_bound.sh", "tools/ArgoniaPlugin/heap_floor.json",
              "newworld/story/quests/formids.json"):
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_text("1")
    run = lambda c: subprocess.run(["bash", "-c", c], cwd=tmp_path, capture_output=True, text=True, check=True).stdout.strip()
    run("git init -q && git add -A && git -c user.email=a@b -c user.name=a commit -qm x")
    key = lambda: run(f'. {keys}; input_key -- tools newworld "${{KEY_BUILD_NOISE[@]}}"')
    k = key()
    for f in ("tools/tests/test_a.py", "tools/test_b.py", "tools/README.md", "tools/ArgoniaPlugin/heap_bound.sh", "tools/ArgoniaPlugin/heap_floor.json"):
        (tmp_path / f).write_text("2")
        assert key() == k, f
    for f in ("tools/a.py", "newworld/story/quests/formids.json"):
        (tmp_path / f).write_text("2")
        assert key() != k, f
        (tmp_path / f).write_text("1")


def test_a_fast_update_names_the_unbaked_people_and_bakes_only_when_asked():
    """2026-12-23: the bake of a new place's people never stands between a fast update's copy and its walk."""
    i = SRC.index('if [ -n "${PLACES_NO_PROOF:-}" ] && [ -z "${PLACES_BAKE:-}" ]')
    j = SRC.index('else lay_step bake "$lay_key" bake; fi', i)
    assert "unbaked: {pid}" in SRC[i:j] and SRC.index('lay_step stack "$lay_key" lay_stack') < i
