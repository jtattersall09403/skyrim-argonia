"""The deploy check's reading of tool changes with no version moved (tools/output_versions.py): 94 were named on
2026-12-26, most of them changes a later bump of the same step had long covered."""
from tools import output_versions as V


def _t(v, checks=None, none=None):
    return {"s": {"version": v, "code": ["tools/s.py"], **({"checks": checks} if checks else {}), **({"none": none} if none else {})}}


def _c(sha, table=None, message="", paths=("tools/s.py",)):
    return {"sha": sha * 9, "at": 1, "message": message, "table": table,
            "paths": [*paths, *(["tools/output_versions.json"] if table else [])]}


def _owed(commits, was, now):
    return [c["sha"][0] for _, c in V.owed(commits, {"was": was, "table": now})]


def test_a_later_bump_covers_every_earlier_change_of_its_step_and_no_later_one():
    assert _owed([_c("a"), _c("b")], _t(1), _t(1)) == ["a", "b"]
    assert _owed([_c("a"), _c("b", _t(2)), _c("c")], _t(1), _t(2)) == ["c"]
    assert _owed([_c("a"), _c("b", _t(1, {"x": 2}))], _t(1), _t(1, {"x": 2})) == []


def test_another_steps_bump_covers_nothing():
    was = {**_t(1), "o": {"version": 1, "code": []}}
    now = {**_t(1), "o": {"version": 2, "code": []}}
    assert _owed([_c("a"), _c("b", now, paths=())], was, now) == ["a"]


def test_a_change_said_to_change_no_output_is_not_owed():
    assert _owed([_c("a", message="x\n\nOutput: none - words only")], _t(1), _t(1)) == []
    assert _owed([_c("a"), _c("b")], _t(1), _t(1, none={"a" * 9: "words only"})) == ["b"]


def test_the_table_gives_every_landed_none_a_reason():
    for step, row in V.table().items():
        for sha, why in (row.get("none") or {}).items() if isinstance(row, dict) else ():
            assert len(sha) == 9 and len(why) >= 20, (step, sha)
