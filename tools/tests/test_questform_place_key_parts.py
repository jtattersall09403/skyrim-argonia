"""A place's own key is found in any part of its form ids (formids.json, formids.1.json, ...)."""
import json

from tools.questform.compile import place_key


def test_place_key_reads_every_part(tmp_path):
    (tmp_path / "p").mkdir()
    (tmp_path / "p" / "formids.json").write_text(json.dumps({"ref:a": 0x10}))
    (tmp_path / "p" / "formids.1.json").write_text(json.dumps({"ref:S/X.esp:84072C": 0x13451}))
    assert place_key("p:ref:a", tmp_path).startswith("000010:")
    assert place_key("p:ref:S/X.esp:84072C", tmp_path).startswith("013451:")
    assert place_key("p:ref:none", tmp_path) is None
