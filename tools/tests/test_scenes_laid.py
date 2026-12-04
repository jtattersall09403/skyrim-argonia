"""The places' scenes plugin (plugin.sh scenes) is built and sent by the places deploy and laid after the places
plugin by stack.ps1, and the LOD run leaves it out with the places plugin. Text checks of the scripts; no machine."""
from pathlib import Path

GPU = Path(__file__).resolve().parents[2] / "infra/gpu-box"


def test_stack_lays_scenes_after_places():
    s = (GPU / "stack.ps1").read_text()
    assert s.index("name = 'ArgoniaNWPlaces.esp'") < s.index("name = 'ArgoniaScenes.esp'")
    assert "$BenchScenes" in s


def test_places_deploy_builds_and_sends_scenes():
    s = (GPU / "places_deploy.sh").read_text()
    assert s.index("plugin.sh scenes") < s.index("C:/argonia/ours/newworld/ArgoniaScenes.esp")


def test_lod_leaves_scenes_out():
    s = (GPU / "lod.ps1").read_text()
    assert "'\\ArgoniaScenes.esp'" in s and "ArgoniaScenes\\.esp" in s
