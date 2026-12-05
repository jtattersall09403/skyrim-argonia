"""The look's `op <file>` (tools/places/look/verbs.py _raw_ops): an op of an unknown kind is refused before it enters
the session, where it would stop every later view and commit."""
import json

import pytest

from tools.places.look import verbs


def test_an_unknown_op_is_refused(tmp_path):
    f = tmp_path / "ops.json"
    f.write_text(json.dumps([{"op": "ref.delete", "id": "x.Y"}]))
    with pytest.raises(ValueError, match="unknown op 'ref.delete'"):
        verbs._raw_ops([str(f)])


def test_a_known_op_passes_with_its_call(tmp_path):
    f = tmp_path / "ops.json"
    f.write_text(json.dumps({"op": "ref.remove", "id": "x.Y"}))
    assert verbs._raw_ops([str(f)]) == [{"op": "ref.remove", "id": "x.Y", "call": "fault"}]
