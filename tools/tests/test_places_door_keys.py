"""A room with one way in gets `door:<room>` and `door:<room>-in` in formids.json, aliases taking no id of their own."""
import json

from tools.places import build as B


def _ids(tmp_path):
    (tmp_path / "p").mkdir()
    (tmp_path / "formid_blocks.json").write_text(json.dumps({"p": 0}))
    return B.Ids(tmp_path, "p")


def test_door_keys_alias_the_pair(tmp_path):
    ids = _ids(tmp_path)
    out, inn, other = ids("ref:p.out"), ids("ref:p.in"), ids("ref:p.shed")
    S = {"refs": [
        {"fk": out, "space": "exterior", "teleport": {"to": inn}},
        {"fk": inn, "space": "hall", "teleport": {"to": out}},
        {"fk": other, "space": "exterior"},
    ]}
    B.named_keys(S, ids)
    assert B.key_of(B.PLUGIN, ids.ids["door:hall"]) == out
    assert B.key_of(B.PLUGIN, ids.ids["door:hall-in"]) == inn
    nxt = ids("ref:p.next")          # a new key after the aliases still takes the next free id
    assert nxt not in (out, inn, other)
    assert ids.ids["ref:p.next"] == ids.ids["ref:p.shed"] + 1


def test_two_ways_in_get_no_alias(tmp_path):
    ids = _ids(tmp_path)
    a, b, c = ids("ref:a"), ids("ref:b"), ids("ref:c")
    S = {"refs": [{"fk": a, "space": "exterior", "teleport": {"to": c}},
                  {"fk": b, "space": "exterior", "teleport": {"to": c}},
                  {"fk": c, "space": "hall", "teleport": {"to": a}}]}
    B.named_keys(S, ids)
    assert "door:hall" not in ids.ids


def test_a_rows_formid_key_names_it(tmp_path):
    ids = _ids(tmp_path)
    m = ids("ref:p.STATE.HIST")
    B.named_keys({"refs": [{"fk": m, "space": "exterior", "formid_key": "hist-parent"}]}, ids)
    assert B.key_of(B.PLUGIN, ids.ids["ref:hist-parent"]) == m
