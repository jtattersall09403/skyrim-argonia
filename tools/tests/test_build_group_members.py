"""A navmesh group's member whose plan no longer stands on the world file is planned with the named place, never
left out of the write (2026-12-20: Gideon's plugin lost Giovesse's group cells and 134 links of its own went stale)."""
from tools.places import build as B
from tools.places import navgroup


def test_a_stale_member_is_planned_too(tmp_path, monkeypatch):
    for q in ("gideon", "giovesse", "south"):
        (tmp_path / "shards" / q).mkdir(parents=True)
        (tmp_path / "shards" / q / "plan.json").write_text("{}")
    monkeypatch.setattr(navgroup, "group", lambda pid, root, ring: ["gideon", "giovesse", "south"])
    monkeypatch.setattr(B, "world_stands", lambda q, sh: q != "giovesse")
    assert B.with_stale_members(tmp_path, tmp_path, ["gideon"]) == ["gideon", "giovesse"]


def test_standing_members_are_not_planned_again(tmp_path, monkeypatch):
    (tmp_path / "shards" / "giovesse").mkdir(parents=True)
    (tmp_path / "shards" / "giovesse" / "plan.json").write_text("{}")
    monkeypatch.setattr(navgroup, "group", lambda pid, root, ring: ["gideon", "giovesse"])
    monkeypatch.setattr(B, "world_stands", lambda q, sh: True)
    assert B.with_stale_members(tmp_path, tmp_path, ["gideon"]) == ["gideon"]


def test_a_member_with_no_plan_anywhere_is_planned_first_not_missed_at_the_write(tmp_path, monkeypatch):
    """2026-12-24: Thorn's build planned for 34 minutes, then refused to write: Ysan, taken in that day, had no plan."""
    (tmp_path / "ysan").mkdir()
    (tmp_path / "ysan" / "place.json").write_text("{}")
    monkeypatch.setattr(navgroup, "group", lambda pid, root, ring: ["thorn", "ysan"])
    monkeypatch.setattr(B, "plan_elsewhere", lambda q, out, root: None)
    assert B.with_stale_members(tmp_path, tmp_path, ["thorn"]) == ["thorn", "ysan"]
    monkeypatch.setattr(B, "plan_elsewhere", lambda q, out, root: tmp_path)
    assert B.with_stale_members(tmp_path, tmp_path, ["thorn"]) == ["thorn"]


def test_a_neighbours_plan_of_other_files_is_dropped_before_the_members_are_counted(tmp_path, monkeypatch):
    sh = tmp_path / "shards/thorn"
    sh.mkdir(parents=True)
    (sh / "plan.json").write_text("{}")
    (sh / "files.json").write_text('{"refs": "old"}')
    monkeypatch.setattr(B, "built_files", lambda d: {"refs": "old"})
    B.of_these_files("thorn", tmp_path, sh)
    assert (sh / "plan.json").exists()
    monkeypatch.setattr(B, "built_files", lambda d: {"refs": "new"})
    B.of_these_files("thorn", tmp_path, sh)
    assert not (sh / "plan.json").exists()


def test_a_neighbours_plan_leaves_this_places_navmesh_inputs(tmp_path, monkeypatch):
    """2026-12-20: planning South Watch's inputs in Giovesse's build left NAV_INPUTS as South Watch's, and Giovesse's
    stored navinputs.pkl held them."""
    monkeypatch.setenv("ARGONIA_NAV_INPUTS_CHILD", "1")
    monkeypatch.setattr(navgroup, "find_inputs", lambda q, files, outs: (None, None))
    monkeypatch.setattr(navgroup, "save_inputs", lambda d, got, files: None)
    monkeypatch.setattr(B, "built_files", lambda d: {})

    def plan(q, pdir, out, no_navmesh, plan_only=False):
        B.NAV_INPUTS[0] = {"touched": ["theirs"]}
        return {"inputs": {"touched": ["theirs"]}}
    monkeypatch.setattr(B, "plan_place", plan)
    B.NAV_INPUTS[0] = {"touched": ["mine"]}
    assert B.neighbour_inputs("south", tmp_path, tmp_path) == {"touched": ["theirs"]}
    assert B.NAV_INPUTS[0] == {"touched": ["mine"]}


def test_a_crash_of_the_writer_ends_with_what_it_was():
    said = "Unhandled exception. System.IO.IOException: gone\n" + "   at A.B()\n" * 200
    assert B.crash_line(said) == "\nUnhandled exception. System.IO.IOException: gone" and B.crash_line("fine\n") == ""
