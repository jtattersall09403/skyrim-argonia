"""tools/questform/worldcheck.py: a hostile a quest stage switches on is judged by its place's spacing rule."""
import json

from tools.questform import worldcheck as W


def _place(tmp_path, rows):
    d = tmp_path / "camp"
    d.mkdir()
    (d / "quests.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return tmp_path


REC = [{"id": "quest.q", "placements": [{"ref": "crab", "kind": "person", "hostile": True, "enabled": False},
                                         {"ref": "bandit", "kind": "person", "hostile": True},
                                         {"ref": "jar", "kind": "thing", "enabled": False}]}]


def test_only_staged_hostiles_are_listed(tmp_path):
    p = _place(tmp_path, [{"id": "quest.q/crab", "quest": "quest.q", "ref": "crab", "pos": [0, 0, 0]},
                          {"id": "quest.q/bandit", "quest": "quest.q", "ref": "bandit", "pos": [0, 0, 0]},
                          {"id": "quest.q/jar", "quest": "quest.q", "ref": "jar", "pos": [0, 0, 0]}])
    assert W.staged(p, REC) == {"camp": ["quest.q/crab"]}


def test_a_staged_hostile_near_people_fails(tmp_path, monkeypatch):
    p = _place(tmp_path, [{"id": "quest.q/crab", "quest": "quest.q", "ref": "crab", "pos": [0, 0, 0]}])
    monkeypatch.setattr(W, "staged", lambda places=None, records=None: {"camp": ["quest.q/crab"]})
    near = {"findings": [{"check": "hostile", "id": "quest.q/crab", "say": "the crab stands 10 m from a bed"},
                         {"check": "hostile", "id": "other", "say": "not ours"}]}
    assert W.findings(p, check=lambda *a, **k: near) == ["FAIL camp: the crab stands 10 m from a bed when its stage switches it on"]
    assert W.findings(p, check=lambda *a, **k: {"findings": []}) == []


def test_reach_judges_mesh_route_and_sight():
    rows = [{"id": "q/jar", "kind": "thing", "space": "exterior", "pos": [0, 0, 0]},
            {"id": "q/far", "kind": "thing", "space": "exterior", "pos": [900, 0, 0]},
            {"id": "q/island", "kind": "person", "space": "exterior", "pos": [50, 0, 0]},
            {"id": "q/walled", "kind": "thing", "space": "exterior", "pos": [-50, 0, 0]}]
    near = {"q/jar": ("t1", [10, 0, 0]), "q/island": ("t9", [50, 0, 0]), "q/walled": ("t2", [-60, 0, 0])}
    by_pos = {tuple(r["pos"]): near.get(r["id"]) for r in rows}
    out = W.judge(rows, "t0", lambda sp, pos, r: by_pos[tuple(pos)], lambda a, b: b != "t9",
                  lambda sp, eye, tgt: "a wall" if tgt[0] < 0 else None)
    assert [o.split(":")[0] for o in out] == ["FAIL q/far", "FAIL q/island", "FAIL q/walled"]


def test_a_door_or_ladder_joins_a_patch_of_mesh():
    adj = {"a": {"b": 0}, "b": {"a": 0}, "c": {}}
    assert W.joined_from("a", adj, []) == {"a", "b"}
    assert W.joined_from("a", adj, [{"b", "c"}]) == {"a", "b", "c"}


def test_a_place_changes_check_runs_the_quest_world_checks_for_its_places(tmp_path, monkeypatch):
    """2026-12-07: a Helstrom change moved MN05's pack to a spot the quests' reach row fails; the place's own check
    was green because it never ran that row."""
    from pathlib import Path
    from tools.questform import worldcheck as W
    seen = []
    monkeypatch.setattr(W, "findings", lambda: ["FAIL helstrom: a hostile too near", "FAIL jal-veesa: another"])
    monkeypatch.setattr(W, "reach_findings", lambda forms, out, only=None: seen.append(only) or [])
    (tmp_path / "plugin").mkdir()
    assert W.main(["--out", str(tmp_path), "--places", "helstrom"]) == 1
    assert seen == [["helstrom"]]
    assert W.main(["--out", str(tmp_path), "--places", "outpost-m6-m66"]) == 0
    s = (Path(__file__).resolve().parents[2] / "tooling/check_my_place.sh").read_text()
    assert "tools.questform.worldcheck" in s and "--places" in s


def test_the_reach_row_takes_the_admission_whoever_calls_it(tmp_path, monkeypatch):
    """2026-12-18: two lanes' quest checks ran the reach row at 1.3-1.5 GB outside the admission."""
    from contextlib import contextmanager
    from tools.places import heavy_lock as H
    from tools.questform import worldcheck as W
    kinds = []

    @contextmanager
    def lock(kind, **k):
        kinds.append(kind)
        yield
    monkeypatch.setattr(H, "heavy_lock", lock)
    monkeypatch.setattr(W, "reach_findings", lambda forms, out, only=None: [])
    (tmp_path / "plugin").mkdir()
    assert W.main(["--out", str(tmp_path), "--only", "reach", "--places", "helstrom"]) == 0
    assert kinds == ["questform worldcheck reach helstrom"]


def test_a_place_with_no_way_in_is_said_never_a_crash(tmp_path, monkeypatch):
    """2026-12-20: Gideon, taken in from the kit, had no arrival.json and the quest seed's reach step crashed on it."""
    from tools.newworld import teleports
    from tools.places import check as C
    from tools.places import quest_spots
    places, forms = tmp_path / "places", tmp_path / "forms"
    (places / "kit").mkdir(parents=True); forms.mkdir()
    (places / "kit/place.json").write_text("{}")
    (places / "kit/quests.jsonl").write_text(json.dumps({"id": "q/r", "quest": "q", "ref": "r", "pos": [1, 2, 3]}) + "\n")
    (forms / "q.json").write_text(json.dumps({"quest": {"id": "q"}}))
    monkeypatch.setattr(quest_spots, "records", lambda: [])
    monkeypatch.setattr(W.spacing, "placements", lambda recs: {("q", "r"): {"kind": "person"}})
    monkeypatch.setattr(C, "load", lambda pid, out: {"navs": {}})
    monkeypatch.setattr(C, "door_pairs", lambda ctx: [])
    monkeypatch.setattr(C, "nav_index", lambda ctx: None)
    monkeypatch.setattr(teleports, "arrival", lambda built, pid: None)
    found = W.reach_findings(forms, tmp_path / "out", places=places)
    assert len(found) == 1 and found[0].startswith("kit: no way in")


def test_a_door_under_the_water_is_reached_by_swimming_and_a_swimmer_needs_no_mesh():
    """Quest 7's wreck is entered by a deck door 10 m down: every thing in her hull read as unreached (2026-12-25)."""
    level = lambda x, y: 0.0  # noqa: E731
    assert W.swims("exterior", [0, 0, -500], level) and not W.swims("exterior", [0, 0, -20], level)
    assert not W.swims("Hold", [0, 0, -500], level)

    class N:
        def __init__(self, fk, space):
            self.fk, self.space = fk, space
    navs = {"out": N("out", "exterior"), "in": N("in", "Hold")}
    cen = {("out", 0): [0, 0, 0], ("in", 0): [10, 0, 850], ("in", 1): [900, 0, 850]}
    refs = [{"fk": "d1", "space": "exterior", "pos": [400, 0, -750], "door": {"to_ref": "d2"}},
            {"fk": "d2", "space": "Hold", "pos": [0, 0, 860], "door": {"to_ref": "d1"}}]
    assert W.swum(("out", 0), {"dump": {"refs": refs}}, cen, navs, level) == [{("out", 0), ("in", 0)}]
    refs[0]["pos"][2] = 5
    assert W.swum(("out", 0), {"dump": {"refs": refs}}, cen, navs, level) == []
