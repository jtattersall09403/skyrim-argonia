"""A green preflight seals its build; the lay ships the newest seal as it is, whatever main has done since."""
import json
import shutil
import subprocess
from pathlib import Path

GPU = Path(__file__).resolve().parents[2] / "infra/gpu-box"


def sh(repo, cmd, state, check=True):
    return subprocess.run(["bash", "-c", cmd], cwd=repo, capture_output=True, text=True, check=check,
                          env={"PATH": "/usr/bin:/bin", "HOME": str(state), "ARGONIA_STATE": str(state)})


def repo_with_build(tmp_path):
    repo, state = tmp_path / "repo", tmp_path / "state"
    (repo / "infra/gpu-box").mkdir(parents=True)
    for f in ("places_deploy.sh", "deploy_keys.sh"):
        shutil.copy(GPU / f, repo / "infra/gpu-box" / f)
    (repo / "tooling").mkdir()
    shutil.copy(GPU.parents[1] / "tooling/seal_whole.py", repo / "tooling/seal_whole.py")
    shutil.copy(GPU.parents[1] / "tooling/sums.py", repo / "tooling/sums.py")
    out = repo / "out"
    (out / "places/plugin").mkdir(parents=True)
    (out / "places/plugin/ArgoniaNWPlaces.esp").write_bytes(b"places")
    (out / "places/plugin/build.json").write_text("{}")
    (out / "ArgoniaScenes.esp").write_bytes(b"scenes")
    (out / "world.esm").write_bytes(b"world")
    (tmp_path / "faces/meshes").mkdir(parents=True)
    (tmp_path / "faces/meshes/a.nif").write_bytes(b"face")
    (tmp_path / "checks.txt").write_text("helstrom: 21/21 checks green\n")
    (tmp_path / "faces.json").write_text('{"people": 1, "have": 1, "to_bake": 0, "missing": []}')
    sh(repo, "git init -q && git add -A && git -c user.email=a@b -c user.name=a commit -qm built", state)
    return repo, state


def seal(repo, state, tmp_path, key):
    sha = sh(repo, "git rev-parse HEAD", state).stdout.strip()
    sh(repo, f". infra/gpu-box/deploy_keys.sh; seal_make {key} {sha} {tmp_path}/checks.txt "
             "places/plugin/ArgoniaNWPlaces.esp=out/places/plugin/ArgoniaNWPlaces.esp "
             "places/plugin/build.json=out/places/plugin/build.json ArgoniaScenes.esp=out/ArgoniaScenes.esp "
             f"ArgoniaQuests.esp=out/none.esp derived/argonia-faces={tmp_path}/faces faces.json={tmp_path}/faces.json "
             "world@out/world.esm", state)
    return sha


def test_preflight_seals_and_the_lay_ships_it_after_main_moved_without_rebuilding(tmp_path):
    repo, state = repo_with_build(tmp_path)
    sha = seal(repo, state, tmp_path, "k1")
    m = json.loads((state / "seals/k1/manifest.json").read_text())
    assert m["commit"] == sha and m["checks"] == ["helstrom: 21/21 checks green"]
    assert "derived/argonia-faces/meshes/a.nif" in m["files"] and "ArgoniaQuests.esp" not in m["files"]
    # main moves and out/ is rebuilt over: the seal is its own copy
    (repo / "out/places/plugin/ArgoniaNWPlaces.esp").write_bytes(b"newer places")
    sh(repo, "git -c user.email=a@b -c user.name=a commit -q --allow-empty -m moved", state)
    # the lay (dry): no build tool exists in this repo, so anything it rebuilt would fail
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run", state, check=False)
    assert r.returncode == 0, r.stderr
    assert f"shipping the checked game files k1 (main {sha[:9]})" in r.stdout and "nothing sent" in r.stdout
    # the dry run says what the lay would do: every step runs (nothing laid yet), the faces folder's one file is sent
    assert "step stack: runs" in r.stdout and "folder argonia-faces: 1 to send, 0 to delete" in r.stdout


def test_a_tampered_seal_or_a_changed_world_file_refuses(tmp_path):
    repo, state = repo_with_build(tmp_path)
    seal(repo, state, tmp_path, "k1")
    (state / "seals/k1/ArgoniaScenes.esp").write_bytes(b"tampered")
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run", state, check=False)
    assert r.returncode == 1 and "no longer holds the files it checked" in r.stderr
    seal(repo, state, tmp_path, "k2")
    (repo / "out/world.esm").write_bytes(b"other world")
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run --seal=k2", state, check=False)
    assert r.returncode == 1 and "world" in r.stderr


def test_no_seal_refuses_and_only_the_newest_two_are_kept(tmp_path):
    repo, state = repo_with_build(tmp_path)
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run", state, check=False)
    assert r.returncode == 1 and "no checked game files" in r.stderr
    for k in ("k1", "k2", "k3"):
        seal(repo, state, tmp_path, k)
    assert sorted(p.name for p in (state / "seals").iterdir()) == ["k2", "k3"]
    assert "seals/k3" in sh(repo, ". infra/gpu-box/deploy_keys.sh; seal_pick", state).stdout


def test_the_record_names_the_seals_commit(tmp_path):
    import hashlib
    from tools.ingame import faults
    plug = tmp_path / "s/places/plugin"
    plug.mkdir(parents=True)
    (plug / "ArgoniaNWPlaces.esp").write_bytes(b"laid")
    (plug / "build.json").write_text(json.dumps({"esp_sha256": hashlib.sha256(b"laid").hexdigest(), "held": ["a"]}))
    row = faults.record_deploy(tmp_path / "s", deploys=tmp_path / "d.jsonl", commit="abc123")
    assert row["commit"] == "abc123"


def test_argonia_esp_is_rebuilt_when_its_source_moves_and_is_sealed_and_laid():
    s = (GPU / "places_deploy.sh").read_text()
    assert 'argonia_key=$(input_key @argonia "${argonia_in[@]}" -- plugin/Argonia' in s
    assert "tooling/argonia_seed_files.py" in s and "plugins.txt" in s and '$esm}' in s
    assert "plugin.sh build" in s
    for key in ("scenes_in()", "quests_in()", "lay_key=$(input_key"):
        line = next(ln for ln in s.splitlines() if ln.lstrip().startswith(key))
        # the scenes and the quests read its records as a view (tools/questform/argonia_view.py), the build its bytes
        assert ('"$argonia"' if key.startswith("lay_key") else '"$(argonia_view)"') in line, key
    assert 'Argonia.esp="$argonia"' in s
    assert 'C:/argonia/ours/Argonia.esp' in s


def test_a_preflight_seals_only_a_commit(tmp_path):
    """tree_foreign names every edit not committed under the keyed paths, but the preflight's own form ids, which
    tree_generated names for it to commit; the preflight refuses on the first and commits the second."""
    repo, state = repo_with_build(tmp_path)
    (repo / "newworld/places/ashgate").mkdir(parents=True)
    (repo / "newworld/story/quests").mkdir(parents=True)
    (repo / "newworld/story/scenes").mkdir(parents=True)
    (repo / "tools").mkdir()
    for f in ("newworld/places/ashgate/formids.json", "newworld/story/quests/formids.json", "newworld/story/scenes/formids.json", "tools/a.py"):
        (repo / f).write_text("{}")
    sh(repo, "git add -A && git -c user.email=a@b -c user.name=a commit -qm more", state)
    src = ". infra/gpu-box/deploy_keys.sh; "
    assert sh(repo, src + "tree_foreign", state).stdout == ""
    (repo / "newworld/places/ashgate/formids.json").write_text('{"a": 1}')
    (repo / "newworld/story/quests/formids.json").write_text('{"a": 1}')
    (repo / "newworld/story/scenes/formids.json").write_text('{"a": 1}')
    assert sh(repo, src + "tree_foreign", state).stdout == ""
    assert sh(repo, src + "tree_generated", state).stdout.split() == [
        "newworld/places/ashgate/formids.json", "newworld/story/quests/formids.json", "newworld/story/scenes/formids.json"]
    (repo / "tools/a.py").write_text("x = 1")
    (repo / "tools/b.py").write_text("y = 1")
    assert sh(repo, src + "tree_foreign", state).stdout.split() == ["tools/a.py", "tools/b.py"]
    s = (GPU / "places_deploy.sh").read_text()
    assert s.index("foreign=$(tree_foreign)") < s.index("refresh --dry-run")
    assert s.index("tooling/lane_commit.sh") < s.index('seal_make "$lay_key"')
    assert s.index("built_from=$(git rev-parse HEAD)") < s.index("refresh --dry-run")
    assert 'seal_make "$lay_key" "$built_from"' in s


def _fake_run(tmp_path, held_files):
    """A run.sh that logs each ps command and reports nothing held, with the machine's manifest as given."""
    run = tmp_path / "run.sh"
    run.write_text("#!/bin/bash\necho \"$@\" >> " + str(tmp_path / "calls.log") + "\n")
    run.chmod(0o755)
    return run


def test_sync_dir_deletes_in_batches_and_refuses_a_large_share(tmp_path):
    state = tmp_path / "state"
    src = tmp_path / "src"
    src.mkdir()
    (src / "keep.nif").write_bytes(b"k")
    keys = state / "deploy-keys/sent"
    keys.mkdir(parents=True)
    old = "".join(f"x  ./{i:03d}.nif\n" for i in range(100)) + "x  ./keep.nif\n"
    run = _fake_run(tmp_path, old)
    lib = f"export run={run}; . {GPU}/deploy_keys.sh; "
    # the machine holds the last manifest: tree_manifest's lines for 100 files and keep.nif
    def go(share, batch):
        (keys / "faces.manifest").write_text(old)
        key = subprocess.run(["bash", "-c", f"sha256sum < {keys}/faces.manifest | cut -c1-16"], capture_output=True, text=True).stdout.strip()
        run.write_text(f"#!/bin/bash\nif [[ \"$2\" == Get-Content* ]]; then echo {key}; fi\necho \"$@\" >> {tmp_path}/calls.log\n")
        (tmp_path / "calls.log").write_text("")
        return subprocess.run(["bash", "-c", lib + f"SYNC_MAX_DEL_SHARE={share} SYNC_DEL_BATCH={batch} sync_dir {src} C:/x faces"],
                              capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": str(state), "ARGONIA_STATE": str(state)})
    r = go(25, 40)
    assert r.returncode != 0 and "refused" in r.stderr
    assert "Remove-Item -LiteralPath" not in (tmp_path / "calls.log").read_text()
    r = go(100, 40)
    calls = [ln for ln in (tmp_path / "calls.log").read_text().splitlines() if "Remove-Item -LiteralPath" in ln]
    assert len(calls) >= 3 and all(ln.count("Remove-Item -LiteralPath") <= 40 for ln in calls)


def test_the_lay_refuses_a_seal_whose_faces_fall_short(tmp_path):
    repo, state = repo_with_build(tmp_path)
    (tmp_path / "faces.json").write_text('{"people": 132, "have": 132, "to_bake": 0, "missing": []}')
    seal(repo, state, tmp_path, "k9")
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run", state, check=False)
    assert r.returncode != 0 and "faces fall short" in r.stderr and "1 heads for 132 people" in r.stdout


def test_a_stale_step_names_the_inputs_that_moved_and_the_key_is_unchanged(tmp_path):
    """input_key's listing lets key_fresh say which inputs moved; the key itself is the same hash as before."""
    import subprocess
    repo = Path(__file__).resolve().parents[2]
    f = tmp_path / "a.txt"
    f.write_text("one")
    sh_ = f'. infra/gpu-box/deploy_keys.sh; KEY_DIR={tmp_path}/k; k=$(input_key {f}); key_mark s $k; ' \
          f'echo two > {f}; k2=$(input_key {f}); key_fresh s $k2; echo rc=$?'
    r = subprocess.run(["bash", "-c", sh_], cwd=repo, capture_output=True, text=True)
    assert "rc=1" in r.stdout and "s: stale: 1 input(s) moved: staged/a.txt" in r.stderr   # a path outside the repository by its name


def test_quests_only_is_retired():
    import subprocess
    repo = Path(__file__).resolve().parents[2]
    r = subprocess.run(["bash", "infra/gpu-box/places_deploy.sh", "--quests-only"], cwd=repo, capture_output=True, text=True)
    assert r.returncode == 2 and "retired" in r.stderr


def test_a_station_only_change_leaves_the_quests_and_scenes_keys_kept(tmp_path):
    """The proving ground's stations and ledger are check inputs, not build inputs: changing them leaves the build key
    as it was; its load-order reader (keyed as a file) and the quest tools still move it."""
    import subprocess
    keys = Path(__file__).resolve().parents[2] / "infra/gpu-box/deploy_keys.sh"
    r = tmp_path / "r"
    pg = r / "tools/questform/provingground"
    pg.mkdir(parents=True)
    (r / "newworld/places/proving-ground").mkdir(parents=True)
    for f, t in ((pg / "stations.py", "a"), (pg / "loadorder.py", "a"), (r / "tools/questform/compile.py", "a"),
                 (r / "newworld/places/proving-ground/quests.jsonl", "a")):
        f.write_text(t)

    def key(change=None):
        if change:
            (r / change).write_text("b")
        sh_ = (f'. {keys}; KEY_DIR={tmp_path}/k; git add -A; git -c user.email=a@b -c user.name=a commit -qm x || true; '
               'input_key tools/questform/provingground/loadorder.py -- tools/questform newworld/places "${PG_CHECK_ONLY[@]}"')
        return subprocess.run(["bash", "-c", sh_], cwd=r, capture_output=True, text=True).stdout.strip()

    subprocess.run(["git", "init", "-q"], cwd=r)
    k0 = key()
    assert key("tools/questform/provingground/stations.py") == k0
    assert key("newworld/places/proving-ground/quests.jsonl") == k0
    assert key("tools/questform/provingground/loadorder.py") != k0
    k1 = key()
    assert key("tools/questform/compile.py") != k1


FAKE_PLACES = '''import sys
a = sys.argv[1:]
if a[:1] == ["refresh"] and "--dry-run" in a:
    print("helstrom: to refresh (its people changed)")
elif a[:1] == ["refresh"]:
    open("refresh-ran", "a").write("x")
    print("helstrom: people.jsonl: helstrom.P1: trainer skill None")
    print("build helstrom: planned in 1 s; 1 problems")
    sys.exit(1)
'''


def test_a_failed_plan_is_the_preflights_failure_and_is_remembered_until_its_inputs_move(tmp_path):
    repo, state = repo_with_build(tmp_path)
    (repo / "tools/places").mkdir(parents=True)
    (repo / "tools/__init__.py").write_text("")
    (repo / "tools/places/__init__.py").write_text("")
    (repo / "tools/places/__main__.py").write_text(FAKE_PLACES)
    (repo / "newworld/places/helstrom").mkdir(parents=True)
    (repo / "newworld/places/helstrom/people.jsonl").write_text("{}\n")
    (repo / ".gitignore").write_text("refresh-ran\n__pycache__/\n")
    sh(repo, "git add -A && git -c user.email=a@b -c user.name=a commit -qm p", state)
    r = sh(repo, "PREFLIGHT_REFRESH_ONLY=1 bash infra/gpu-box/places_deploy.sh --preflight", state, check=False)
    assert r.returncode == 1 and "GAME FILES CHECK OK" not in r.stdout
    assert "helstrom: its plan has problems" in r.stderr and "trainer skill None" in r.stdout
    # again, nothing moved: red from the remembered result, not planned again
    r = sh(repo, "PREFLIGHT_REFRESH_ONLY=1 bash infra/gpu-box/places_deploy.sh --preflight", state, check=False)
    assert r.returncode == 1 and "same faults as last time" in r.stderr and "trainer skill None" in r.stderr
    assert (repo / "refresh-ran").read_text() == "x"
    # its rows move: planned again
    (repo / "newworld/places/helstrom/people.jsonl").write_text('{"id": 1}\n')
    sh(repo, "git -c user.email=a@b -c user.name=a commit -qam rows", state)
    sh(repo, "PREFLIGHT_REFRESH_ONLY=1 bash infra/gpu-box/places_deploy.sh --preflight", state, check=False)
    assert (repo / "refresh-ran").read_text() == "xx"


def test_a_seal_marked_bad_is_never_laid(tmp_path):
    repo, state = repo_with_build(tmp_path)
    seal(repo, state, tmp_path, "k1")
    (state / "seals/k1/bad").write_text("Helstrom's rows are not in its plugin")
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run", state, check=False)
    assert r.returncode == 1 and "marked bad: Helstrom's rows" in r.stderr


FAKE_CHECKS = '''import sys
a = sys.argv[1:]
if a[:1] == ["refresh"] and "--dry-run" in a:
    print("helstrom: to refresh (its people changed)")
    print("tribal-camp-m2-m68: to refresh (its people changed)")
elif a[:1] == ["refresh"]:
    print("FAIL people (2)")
    print("     helstrom.P1: stop off the walking mesh")
    print("FAIL streets (48) (1 accepted)")
    print("check helstrom: 19/21 green in 3 s")
    print("ok   faces")
    print("check tribal-camp-m2-m68: 21/21 green in 1 s")
    sys.exit(1)
'''


def test_a_refusal_names_only_the_places_whose_checks_failed(tmp_path):
    repo, state = repo_with_build(tmp_path)
    (repo / "tools/places").mkdir(parents=True)
    (repo / "tools/__init__.py").write_text("")
    (repo / "tools/places/__init__.py").write_text("")
    (repo / "tools/places/__main__.py").write_text(FAKE_CHECKS)
    (repo / ".gitignore").write_text("__pycache__/\n")
    sh(repo, "git add -A && git -c user.email=a@b -c user.name=a commit -qm p", state)
    r = sh(repo, "PREFLIGHT_REFRESH_ONLY=1 bash infra/gpu-box/places_deploy.sh --preflight", state, check=False)
    assert r.returncode == 1
    assert "helstrom: its checks failed: people (2), streets (48)" in r.stderr and "tribal-camp" not in r.stderr


def test_every_red_place_check_holds_the_game_files_back():
    s = (GPU / "places_deploy.sh").read_text()
    assert 'REFUSE = ("faces",)' not in s and "its checks failed: {', '.join(red)}" in s
    assert "not checked against these game files" in s


def test_the_form_ids_commit_must_reach_origin_in_the_same_step():
    s = (GPU / "places_deploy.sh").read_text()
    i = s.index('-m "places preflight: the form ids its build gave"')
    assert "git diff --quiet origin/main -- $gen" in s[i:i + 600] and "not on origin/main" in s[i:i + 600]


def test_the_world_form_ids_the_check_gives_are_its_own_files():
    """A sign's texture set given a world form id by the places plugin's write refused every later run as foreign."""
    import re
    s = (GPU / "deploy_keys.sh").read_text()
    rx = re.search(r"SEAL_GENERATED='([^']+)'", s).group(1)
    assert re.match(rx, "newworld/sources/world_formids.json") and not re.match(rx, "newworld/sources/other.json")



def test_the_marker_plugin_is_checked_against_the_world_file_sealed_keyed_and_sent():
    """The marker plugin goes onto the play machine only when `plugin.sh markers --check` passes (keyed to the world
    file this update sends), inside the game files' key and the checked game files, sent to ours/newworld."""
    s = (GPU / "places_deploy.sh").read_text()
    assert "plugin.sh markers-esp" in s and "plugin.sh markers --check" in s
    assert 'input_key "$esm" "$esp" "$argonia" "$markers"' in s and 'ArgoniaMapMarkers.esp="$markers"' in s
    assert '"$run" put "$markers" C:/argonia/ours/newworld/ArgoniaMapMarkers.esp' in s
    assert "markers=$seal/ArgoniaMapMarkers.esp" in s


def test_a_seal_made_again_under_its_key_keeps_the_faces_an_update_baked_into_it(tmp_path):
    # the 2026-12-11 red: the shared test sealed the same key again during an update's bake and replaced the folder,
    # so the stamps the bake had just taken were gone when the bake step's check ran
    repo, state = repo_with_build(tmp_path)
    seal(repo, state, tmp_path, "k1")
    faces = state / "seals/k1/derived/argonia-faces"
    (faces / "stamps.json").write_text('{"bake:X": "SIG"}')
    (faces / "meshes/baked.nif").write_bytes(b"baked")
    seal(repo, state, tmp_path, "k1")
    assert (faces / "stamps.json").read_text() == '{"bake:X": "SIG"}' and (faces / "meshes/baked.nif").exists()
    (state / "seals/k1/ArgoniaScenes.esp").write_bytes(b"broken")   # a set no longer whole is made again
    seal(repo, state, tmp_path, "k1")
    assert (state / "seals/k1/ArgoniaScenes.esp").read_bytes() == b"scenes"


def test_the_set_a_mark_names_is_never_pruned(tmp_path):
    """2026-12-23: the set copyable.json named was pruned as the third newest, and a fast update had no base."""
    repo, state = repo_with_build(tmp_path)
    seal(repo, state, tmp_path, "k1")
    (state / "play-machine.json").write_text('{"commit": "x", "build": "k1", "game_files": "g"}')
    for k in ("k2", "k3", "k4"):
        seal(repo, state, tmp_path, k)
    assert sorted(p.name for p in (state / "seals").iterdir()) == ["k1", "k3", "k4"]


def test_a_kits_folder_made_again_since_the_build_is_never_sent(tmp_path):
    repo, state = repo_with_build(tmp_path)
    (tmp_path / "derived/argonia-x/meshes").mkdir(parents=True)
    (tmp_path / "derived/argonia-x/meshes/a.nif").write_bytes(b"one")
    (tmp_path / "kits.list").write_text("argonia-x 0000000000000000\n")
    r = sh(repo, f". infra/gpu-box/deploy_keys.sh; sync_dir() {{ echo SENT; }}; send_kits {tmp_path}/kits.list {tmp_path}/derived",
           state, check=False)
    assert r.returncode == 1 and "made again" in r.stderr and "SENT" not in r.stdout
