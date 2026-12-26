"""A place's form ids past its block (tools/places/build.py Ids)."""
import json

from tools.places import build as B


def test_a_place_whose_block_is_full_goes_on_in_a_further_block_of_its_own(tmp_path):
    last = B.BLOCK_FIRST + B.BLOCK_SIZE - 1
    (tmp_path / "big").mkdir()
    (tmp_path / "formid_blocks.json").write_text(json.dumps({"big": 0, "other": 1}))
    (tmp_path / "big" / "formids.json").write_text(json.dumps({"ref:a": last - 1}))
    ids = B.Ids(tmp_path, "big")
    assert [ids.local(k) for k in ("ref:b", "ref:c", "ref:d", "ref:a")] == [last, B.BLOCK_FIRST + 2 * B.BLOCK_SIZE, B.BLOCK_FIRST + 2 * B.BLOCK_SIZE + 1, last - 1]
    ids.save()
    assert json.loads((tmp_path / "formid_blocks.json").read_text()) == {"big": 0, "other": 1, "big+1": 2}
    again = B.Ids(tmp_path, "big")
    assert again.local("ref:e") == B.BLOCK_FIRST + 2 * B.BLOCK_SIZE + 2 and B.Ids(tmp_path, "new").local("ref:x") == B.BLOCK_FIRST + 3 * B.BLOCK_SIZE
