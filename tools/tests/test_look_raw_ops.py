"""`look <place> op <file.json>`: a raw op keeps the space it names (a row of a room from the owner's session);
one that names none is in the scene's space."""
import json
from types import SimpleNamespace

from tools.places.look.verbs import hand


def test_a_raw_op_keeps_its_own_space_and_falls_back_to_the_scenes(tmp_path):
    f = tmp_path / "ops.json"
    f.write_text(json.dumps([
        {"op": "ref.move", "id": "p.mat", "space": "EldersHut", "before": {"pos": [0, 0, 0]}, "after": {"pos": [1, 0, 0]}},
        {"op": "ref.move", "id": "p.post", "before": {"pos": [0, 0, 0]}, "after": {"pos": [2, 0, 0]}}]))
    ops = hand(SimpleNamespace(space="exterior"), "op", [str(f)], {})
    assert [o["space"] for o in ops] == ["EldersHut", "exterior"]
    assert all(o["call"] == "fault" for o in ops)
