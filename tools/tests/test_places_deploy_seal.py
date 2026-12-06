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
    out = repo / "out"
    (out / "places/plugin").mkdir(parents=True)
    (out / "places/plugin/ArgoniaNWPlaces.esp").write_bytes(b"places")
    (out / "places/plugin/build.json").write_text("{}")
    (out / "ArgoniaScenes.esp").write_bytes(b"scenes")
    (out / "world.esm").write_bytes(b"world")
    (tmp_path / "faces/meshes").mkdir(parents=True)
    (tmp_path / "faces/meshes/a.nif").write_bytes(b"face")
    (tmp_path / "checks.txt").write_text("helstrom: 21/21 checks green\n")
    sh(repo, "git init -q && git add -A && git -c user.email=a@b -c user.name=a commit -qm built", state)
    return repo, state


def seal(repo, state, tmp_path, key):
    sha = sh(repo, "git rev-parse HEAD", state).stdout.strip()
    sh(repo, f". infra/gpu-box/deploy_keys.sh; seal_make {key} {sha} {tmp_path}/checks.txt "
             "places/plugin/ArgoniaNWPlaces.esp=out/places/plugin/ArgoniaNWPlaces.esp "
             "places/plugin/build.json=out/places/plugin/build.json ArgoniaScenes.esp=out/ArgoniaScenes.esp "
             f"ArgoniaQuests.esp=out/none.esp derived/argonia-faces={tmp_path}/faces world@out/world.esm", state)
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
    assert f"shipping the sealed build k1 (main {sha[:9]})" in r.stdout and "dry run: nothing sent" in r.stdout


def test_a_tampered_seal_or_a_changed_world_file_refuses(tmp_path):
    repo, state = repo_with_build(tmp_path)
    seal(repo, state, tmp_path, "k1")
    (state / "seals/k1/ArgoniaScenes.esp").write_bytes(b"tampered")
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run", state, check=False)
    assert r.returncode == 1 and "no longer holds the files it sealed" in r.stderr
    seal(repo, state, tmp_path, "k2")
    (repo / "out/world.esm").write_bytes(b"other world")
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run --seal=k2", state, check=False)
    assert r.returncode == 1 and "world" in r.stderr


def test_no_seal_refuses_and_only_the_newest_two_are_kept(tmp_path):
    repo, state = repo_with_build(tmp_path)
    r = sh(repo, "bash infra/gpu-box/places_deploy.sh --dry-run", state, check=False)
    assert r.returncode == 1 and "no sealed build" in r.stderr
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
    assert 'argonia_key=$(input_key -- plugin/Argonia tools/ArgoniaPlugin' in s
    assert "plugin.sh build" in s
    for key in ("scenes_key=", "quests_key=", "lay_key="):
        line = next(ln for ln in s.splitlines() if ln.lstrip().startswith(key + "$(input_key"))
        assert '"$argonia"' in line, key
    assert 'Argonia.esp="$argonia"' in s
    assert 'C:/argonia/ours/Argonia.esp' in s


def test_a_preflight_seals_only_a_commit(tmp_path):
    """tree_foreign names every edit not committed under the keyed paths, but the preflight's own form ids, which
    tree_generated names for it to commit; the preflight refuses on the first and commits the second."""
    repo, state = repo_with_build(tmp_path)
    (repo / "newworld/places/ashgate").mkdir(parents=True)
    (repo / "newworld/story/quests").mkdir(parents=True)
    (repo / "tools").mkdir()
    for f in ("newworld/places/ashgate/formids.json", "newworld/story/quests/formids.json", "tools/a.py"):
        (repo / f).write_text("{}")
    sh(repo, "git add -A && git -c user.email=a@b -c user.name=a commit -qm more", state)
    src = ". infra/gpu-box/deploy_keys.sh; "
    assert sh(repo, src + "tree_foreign", state).stdout == ""
    (repo / "newworld/places/ashgate/formids.json").write_text('{"a": 1}')
    (repo / "newworld/story/quests/formids.json").write_text('{"a": 1}')
    assert sh(repo, src + "tree_foreign", state).stdout == ""
    assert sh(repo, src + "tree_generated", state).stdout.split() == [
        "newworld/places/ashgate/formids.json", "newworld/story/quests/formids.json"]
    (repo / "tools/a.py").write_text("x = 1")
    (repo / "tools/b.py").write_text("y = 1")
    assert sh(repo, src + "tree_foreign", state).stdout.split() == ["tools/a.py", "tools/b.py"]
    s = (GPU / "places_deploy.sh").read_text()
    assert s.index("foreign=$(tree_foreign)") < s.index("refresh --dry-run")
    assert s.index("tooling/lane_commit.sh") < s.index('seal_make "$lay_key"')
    assert s.index("built_from=$(git rev-parse HEAD)") < s.index("refresh --dry-run")
    assert 'seal_make "$lay_key" "$built_from"' in s
