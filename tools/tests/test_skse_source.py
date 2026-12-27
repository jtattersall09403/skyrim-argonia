"""infra/gpu-box/skse_source.py: our SKSE plugins are compiled again by the update when their source differs from
what the recorded pack was built from (a key the build writes, never a hand), and the start proof reads each one's
loaded version from the game's SKSE log."""
import importlib.util
import json
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "skse_source.py"
spec = importlib.util.spec_from_file_location("skse_source", HERE)
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def _repo(tmp_path):
    r = tmp_path / "repo"
    for f, text in (("skse/ArgoniaSignNames/main.cpp", "a"), ("skse/ArgoniaHandState/main.cpp", "h"),
                    ("skse/CMakeLists.txt", "c"),
                    ("mods/dependencies.json", json.dumps({"mods": [{"id": "argonia-skse", "sha256": "ab" * 32}]}))):
        (r / f).parent.mkdir(parents=True, exist_ok=True)
        (r / f).write_text(text)
    g = lambda *a: subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True)   # noqa: E731
    g("init", "-q")
    g("-c", "user.email=t@t", "-c", "user.name=t", "add", ".")
    g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "one")
    return r, g


def test_a_packed_plugin_s_change_makes_the_pack_stale_and_the_hand_plugin_s_does_not(tmp_path):
    r, g = _repo(tmp_path)
    mods = tmp_path / "mods"
    mods.mkdir()
    k1 = S.key("HEAD", r)
    assert "says nothing of the source" in S.stale("HEAD", r, mods)          # a pack from before keys were written
    (mods / f"built-argonia-skse-{'ab' * 6}.from").write_text(k1 + "\n")     # as skse_build.sh pack writes it
    assert S.stale("HEAD", r, mods) is None
    (r / "skse/ArgoniaHandState/main.cpp").write_text("h2")                  # no pack holds the hand plugin
    g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qam", "hand")
    assert S.key("HEAD", r) == k1 and S.stale("HEAD", r, mods) is None
    (r / "skse/ArgoniaSignNames/main.cpp").write_text("a2")                  # the banner lane's change
    g("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qam", "signs")
    assert S.key("HEAD", r) != k1 and "was built from source" in S.stale("HEAD", r, mods)


def test_the_start_proof_reads_each_packed_plugin_s_loaded_version():
    out = ("plugin ArgoniaDodgeBuffer.dll (00000001 ArgoniaDodgeBuffer 00010000) loaded correctly (handle 3)\n"
           "plugin ArgoniaDoorNames.dll (00000001 ArgoniaDoorNames 00010000) loaded correctly (handle 4)\n"
           "plugin ArgoniaSignNames.dll (00000001 ArgoniaSignNames 00020100) loaded correctly (handle 5)\n"
           "plugin ArgoniaNaming.dll (00000001 ArgoniaNaming 00010000) disabled, fatal error occurred while querying plugin\n"
           "plugin ArgoniaLocalMap.dll (00000001 ArgoniaLocalMap 00010000) loaded correctly (handle 7)\n"
           "plugin ArgoniaCatchUp.dll (00000001 ArgoniaCatchUp 00010000) loaded correctly (handle 8)\n"
           "plugin ArgoniaHandState.dll (00000001 ArgoniaHandState 00010000) loaded correctly (handle 6)\n")
    got, missing = S.loaded(out)
    assert got == {"ArgoniaDodgeBuffer": "0.1.0.0", "ArgoniaDoorNames": "0.1.0.0", "ArgoniaSignNames": "0.2.1.0",
                   "ArgoniaLocalMap": "0.1.0.0", "ArgoniaCatchUp": "0.1.0.0"}
    assert missing == ["ArgoniaNaming"]


def test_the_packed_list_is_the_pack_s():
    sh = (HERE.parent / "skse_build.sh").read_text()
    pack = sh[sh.index('if [ "$stage" = pack ]'):sh.index("exit 0\nfi")]
    assert sorted(S.PACKED) == sorted(set(__import__("re").findall(r"Plugins/(Argonia\w+)\.dll", pack)))
