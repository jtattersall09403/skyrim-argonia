"""An agent's save is written one operation to a line (tools/places/look/verbs.py save_text)."""
import json

from tools.places.look.verbs import save_text


def test_a_save_reads_back_whole_with_one_operation_to_a_line():
    save = {"save_id": "agent-1", "name": "Thorn's rooms", "notes": [{"id": "lead-1", "text": "\u00e9"}],
            "ops": [{"op": "ref.remove", "id": f"LAY{n}", "before": {"pos": [1.0, 2.0, 3.0], "rot": [0.0, 0.0, 1.5]}} for n in range(9)]}
    said = save_text(save)
    assert json.loads(said) == save and sum("ref.remove" in ln for ln in said.splitlines()) == 9
    assert json.loads(save_text(dict(save, ops=[]))) == dict(save, ops=[])
