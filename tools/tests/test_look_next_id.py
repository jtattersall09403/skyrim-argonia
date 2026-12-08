"""A hand-placed piece never takes the LOOK id of a row an earlier look session committed."""
from types import SimpleNamespace

import pytest

import tools.places.look.verbs as V
from tools.places.look.verbs import next_n


@pytest.fixture(autouse=True)
def _no_lane_tag(monkeypatch):
    monkeypatch.setattr(V, "_TAG", [""])


def test_next_n_skips_committed_ids():
    sc = SimpleNamespace(place_id="p", refs={"p.LOOK001PLACE": {}, "p.LOOK002STEPS": {}, "p.LOOK0030000": {}})
    sess: dict = {}
    assert next_n(sc, sess, "PLACE") == 2      # LOOK001PLACE is taken
    assert next_n(sc, sess, "STEPS") == 3      # LOOK003STEPS is free
    copies = {"n": 2}
    assert next_n(sc, copies, "") == 4         # a copy's stem LOOK003 is taken by LOOK0030000


def test_next_n_counts_on_from_the_session():
    sc = SimpleNamespace(place_id="p", refs={})
    sess = {"n": 7}
    assert next_n(sc, sess, "PLACE") == 8
    assert sess["n"] == 8


def test_next_n_skips_ids_taken_in_another_space():
    sc = SimpleNamespace(place_id="p", refs={}, files={"spaces": {"exterior": {"refs": [{"id": "p.LOOK001PLACE"}]}}})
    assert next_n(sc, {}, "PLACE") == 2      # a room's scene still never reuses the exterior's LOOK001PLACE


def test_next_n_reads_every_space_of_the_place_files_when_the_scene_holds_one_room(tmp_path, monkeypatch):
    import tools.places.look.verbs as V
    root = tmp_path / "a" / "b" / "c"
    (tmp_path / "newworld" / "places" / "p" / "spaces" / "exterior").mkdir(parents=True)
    (tmp_path / "newworld" / "places" / "p" / "spaces" / "exterior" / "refs.jsonl").write_text('{"id":"p.LOOK001PLACE"}\n')
    root.mkdir(parents=True)
    monkeypatch.setattr(V, "__file__", str(root / "verbs.py"))
    sc = SimpleNamespace(place_id="p", refs={}, files={"spaces": {"Hut": {"refs": []}}})
    assert next_n(sc, {}, "PLACE") == 2


def test_next_n_skips_an_id_a_removed_row_had_in_the_edit_logs(tmp_path, monkeypatch):
    import tools.places.look.verbs as V
    root = tmp_path / "a" / "b" / "c"
    p = tmp_path / "newworld" / "places" / "p"
    (p / "edits").mkdir(parents=True)
    (p / "agent-edits").mkdir(parents=True)
    (p / "edits" / "autosave.json").write_text('{"ops": [{"op": "ref.move", "id": "p.LOOK001PLACE"}]}')
    (p / "agent-edits" / "agent-1.json").write_text('{"ops": [{"op": "ref.remove", "id": "p.LOOK002PLACE"}]}')
    root.mkdir(parents=True)
    monkeypatch.setattr(V, "__file__", str(root / "verbs.py"))
    sc = SimpleNamespace(place_id="p", refs={})
    assert next_n(sc, {}, "PLACE") == 3      # his saved move of the removed LOOK001 would replay onto a new row


def test_two_lanes_never_mint_the_same_look_id(monkeypatch):
    """Two lanes each numbering from 1 had both minted helstrom.LOOK123PLACE: one form id, two records, a failed write."""
    sc = SimpleNamespace(place_id="helstrom")
    tags = {}
    for br in ("lane/helstrom-batch", "lane/helstrom-ext", "lane/look-ids"):
        monkeypatch.setattr(V, "_TAG", [])
        monkeypatch.setenv("ARGONIA_LANE", br)
        tags[br] = V.look_stem(sc, 123)
    assert len(set(tags.values())) == 3
    assert all(t.startswith("helstrom.LOOK123") and len(t) == len("helstrom.LOOK123") + 2 for t in tags.values())


def test_the_main_tree_and_the_studio_mint_without_a_tag(monkeypatch):
    monkeypatch.setattr(V, "_TAG", [])
    monkeypatch.setenv("ARGONIA_LANE", "main")
    assert V.look_stem(SimpleNamespace(place_id="p"), 1) == "p.LOOK001"
