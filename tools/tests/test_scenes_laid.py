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


def test_place_talk_is_built_into_the_scenes_plugin_not_argonia_esp():
    tools = GPU.parents[1] / "tools/ArgoniaPlugin"
    assert "Talk.Place(" not in (tools / "Generate.cs").read_text()
    s = (tools / "plugin.sh").read_text()
    assert "TALK_DIR=newworld/story/talk" in s and "seed-forms out/ArgoniaScenes.esp" in s
    assert "Talk.ReadBack(" in (tools / "SeedForms.cs").read_text()


def test_rumours_are_built_after_the_places_plugin():
    tools = GPU.parents[1] / "tools/ArgoniaPlugin"
    assert "Talk.Rumours(" not in (tools / "Generate.cs").read_text()
    assert "Talk.SaveWindows(" in (tools / "Generate.cs").read_text()
    s = (tools / "SeedForms.cs").read_text()
    assert "Talk.Rumours(" in s and "Talk.RumoursBack(" in s
