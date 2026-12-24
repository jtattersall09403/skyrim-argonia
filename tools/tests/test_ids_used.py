"""The scenes' and quests' keys hold the places' form ids their seed looked up, never every id (tools/questform/ids_used.py):
a ref a place gains or renumbers that no seed reads moves nothing; a looked-up person renumbered, or a looked-up key
that appears, moves the key."""
import json

from tools.questform import ids_used


def _place(root, ids, part=None):
    d = root / "p"
    d.mkdir(parents=True, exist_ok=True)
    (d / "formids.json").write_text(json.dumps(ids))
    if part is not None:
        (d / "formids.1.json").write_text(json.dumps(part))
    return root


def test_only_looked_up_keys_move_the_key(tmp_path):
    log, kept = tmp_path / "log", tmp_path / "kept"
    log.write_text("p\tactor:a\np\t_guard\np\tactor:a\n")
    ids_used.keep(log, kept)
    assert kept.read_text() == "p\t_guard\np\tactor:a\n"
    root = _place(tmp_path / "places", {"actor:a": 1, "ref:x": 2})
    base = ids_used.of(kept, root)
    assert ids_used.of(kept, _place(root, {"actor:a": 1, "ref:x": 9, "ref:y": 3})) == base   # unread refs
    assert ids_used.of(kept, _place(root, {"actor:a": 4, "ref:x": 2})) != base               # a read person
    assert ids_used.of(kept, _place(root, {"actor:a": 1}, {"_guard": 5})) != base             # a read key appears


def test_no_kept_list_keys_every_id(tmp_path):
    root = _place(tmp_path / "places", {"ref:x": 2})
    base = ids_used.of(tmp_path / "none", root)
    assert base.startswith("whole ")
    assert ids_used.of(tmp_path / "none", _place(root, {"ref:x": 3})) != base


def test_a_faction_nobody_is_in_has_no_id(tmp_path):
    """outpost-m13-m65's guards went and the talk still named their faction (ARG_Talk_Directions, 0180CF)."""
    root = _place(tmp_path / "places", {"fact:town": 1, "fact:guard": 2, "fact:vendor:p.a:3": 4, "actor:p.a": 5})
    (root / "p" / "people.jsonl").write_text(json.dumps({"id": "p.a", "faction_ranks": [{"faction": "p.town", "rank": 0}]}) + "\n")
    assert ids_used.place_ids(root / "p") == {"fact:town": 1, "fact:vendor:p.a:3": 4, "actor:p.a": 5}
    (root / "p" / "people.jsonl").write_text(json.dumps({"id": "p.a", "faction_ranks": [{"faction": "p.guard", "rank": 0}]}) + "\n")
    assert "fact:guard" in ids_used.place_ids(root / "p")
