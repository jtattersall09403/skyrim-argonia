"""`look --stage R`: a clean stage round the subject, every placed piece past R left out of the shot."""
from pathlib import Path

from tools.places.look import verbs


def test_take_stage_reads_and_strips_the_radius():
    args, r = verbs.take_stage(["at", "x", "--stage", "3000", "--clear"])
    assert args == ["at", "x", "--clear"] and r == 3000.0
    assert verbs.take_stage(["at", "x"]) == (["at", "x"], None)


def test_stage_is_centred_on_the_subject():
    th = {"lo": [0, 0, 0], "hi": [200, 400, 100]}
    assert verbs.stage_of(2500, th) == {"stage": {"x": 100.0, "y": 200.0, "r": 2500.0}}
    assert verbs.stage_of(None, th) == {} and verbs.stage_of(2500, None) == {}


def test_the_page_leaves_out_what_stands_past_the_stage():
    js = (Path(verbs.__file__).parents[1] / "studio/web/js/objects.js").read_text()
    assert "this.layer.stage" in js and "> st.r ||" in js
    agent = (Path(verbs.__file__).parents[1] / "studio/web/js/agent.js").read_text()
    assert "lay.stage = cam.stage" in agent and "world: lay === studio.ours.world" in agent
    assert "st.world && (this.kind === 'plant'" in js
