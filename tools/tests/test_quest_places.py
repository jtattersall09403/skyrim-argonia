import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("quest_places", Path(__file__).parents[2] / "tooling/quest_places.py")
qp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qp)


def test_only_files_a_quest_reads_make_a_place_count():
    paths = ["newworld/places/helstrom/walk.jsonl", "newworld/places/helstrom/place.json",
             "newworld/places/outpost-m13-m65/spaces/AshgateHut/refs.jsonl", "newworld/story/quests/main/mn01.yaml",
             "newworld/places/jal-veesa/quests.jsonl"]
    assert qp.quest_places(paths) == ["jal-veesa", "outpost-m13-m65"]


def test_no_place_file_no_place():
    assert qp.quest_places(["tools/questform/compile.py"]) == []


def test_a_record_placing_into_a_place_with_no_draft_counts_only_the_drafted_places(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    rec = Path("newworld/story/quests/main/mn99.yaml")
    rec.parent.mkdir(parents=True)
    rec.write_text("placements:\n- anchor: {place: drafted}\n- anchor: {place: undrafted-ruin}\n")
    Path("newworld/places/drafted").mkdir(parents=True)
    Path("newworld/places/drafted/place.json").write_text("{}")
    assert qp.quest_places([str(rec)]) == ["drafted"]


LOG = """quest.main.mn98: does not fit (check:door-new, check:not-placed)
  check:door-new: ref door.a: a quest never places a door (the gate, bound by its reference once It is drafted at old-ruin-1): point it
  check:not-placed: ref marker.b: not placed yet: set its spot at undrafted-ruin in the place studio's Quests layer
quest.main.mn99: wrote out/quest.main.mn99.json
"""


def _records(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for n in ("98", "99"):
        rec = Path(f"newworld/story/quests/main/mn{n}.yaml")
        rec.parent.mkdir(parents=True, exist_ok=True)
        rec.write_text(f"id: quest.main.mn{n}\n")


def test_a_quest_waiting_on_a_place_not_made_leaves_nothing_to_build(tmp_path, monkeypatch):
    """2026-12-24: four quests no compiler lets into the game files had Helstrom planned and checked whole, three runs
    of 28 to 52 minutes, none reaching a verdict."""
    _records(tmp_path, monkeypatch)
    mine = ["newworld/story/quests/main/mn98.yaml", "story/data/quest_lines/mn98.json",
            "story/design/quests/briefs/quest.main.mn98/a.md", "newworld/places/helstrom/promises.jsonl",
            "tooling/check_my_quests.sh"]
    assert qp.quest_of(mine[1]) == "quest.main.mn98"
    assert qp.left(mine, LOG) == []
    ok, out = qp.rows(LOG)
    assert ok and len(out) == 1 and "2 spots and doors wait on old-ruin-1, undrafted-ruin" in out[0]


def test_anything_the_game_files_read_is_still_built(tmp_path, monkeypatch):
    _records(tmp_path, monkeypatch)
    keep = ["newworld/story/quests/main/mn99.yaml", "tools/questform/compile.py", "newworld/story/talk/x.json",
            "newworld/places/helstrom/people.jsonl", "plugin/Argonia/Spells/x.yaml"]
    assert qp.left(["newworld/story/quests/main/mn98.yaml", *keep], LOG) == keep


def test_a_quest_that_was_built_and_lost_its_spot_is_red_and_is_not_a_wait(tmp_path, monkeypatch):
    _records(tmp_path, monkeypatch)
    built = '{"ids": {"dial:quest.main.mn98:topic:x": "0x800001"}}'
    ok, out = qp.rows(LOG, built)
    assert not ok and "no longer fits" in out[0] and "marker.b" in out[0]
    assert qp.left(["newworld/story/quests/main/mn98.yaml"], LOG, built)


def test_a_fault_of_the_form_is_red_and_says_what_it_is():
    ok, out = qp.rows("quest.main.mn97: does not fit (check:not-placed, check:journal-text)\n"
                      "  check:not-placed: ref a: set its spot at old-ruin in the studio\n  check:journal-text: stage 5 too long\n")
    assert not ok and "journal-text: stage 5 too long" in out[0] and "old-ruin" not in out[0]


def test_the_places_of_the_built_quests_alone_are_used(tmp_path, monkeypatch):
    """2026-12-24: the set's reach check stopped on a place a built quest is placed in and no tree held a plan of."""
    monkeypatch.chdir(tmp_path)
    for n, place in (("98", "ruin-a"), ("99", "ruin-b")):
        rec = Path(f"newworld/story/quests/main/mn{n}.yaml")
        rec.parent.mkdir(parents=True, exist_ok=True)
        rec.write_text(f"id: quest.main.mn{n}\nplacements:\n- anchor: {{place: {place}}}\n")
        Path(f"newworld/places/{place}").mkdir(parents=True)
        Path(f"newworld/places/{place}/place.json").write_text("{}")
    waits = Path("newworld/story/quests/main/mn98.yaml")   # not built, and one of its places is not drafted
    waits.write_text(waits.read_text() + "- anchor: {place: ruin-c}\n")
    assert qp.used('{"dial:quest.main.mn99:x": "0x800001"}') == ["ruin-b"]
