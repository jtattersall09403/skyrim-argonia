import json
from tools.places import sick_hist as sh


def mk(tmp, place, states):
    d = tmp / place
    d.mkdir(parents=True)
    (d / "states.jsonl").write_text("\n".join(json.dumps(s) for s in states))


def test_real_data_passes():
    assert sh.main() == 0


def test_line_before_sickness_fails(tmp_path):
    mk(tmp_path, "v", [{"id": "hist-sick", "set_by": {"quest": "quest.main.mn06", "stage": 10}}])
    sched = [{"place": "v", "sick_from": {"quest": "quest.main.mn06", "stage": 10}}]
    early = {"id": "a", "place": "v", "at": {"quest": "quest.main.mn04", "stage": 20}}
    late = {"id": "b", "place": "v", "at": {"quest": "quest.main.mn06", "stage": 20}}
    assert sh.faults(sched, [late], tmp_path) == []
    assert len(sh.faults(sched, [early], tmp_path)) == 1


def test_unscheduled_village_and_missing_state_fail(tmp_path):
    mk(tmp_path, "w", [{"id": "hist-healed"}])
    assert sh.faults([{"place": "w", "sick_from": "start"}], [], tmp_path)
    assert sh.faults([], [{"id": "c", "place": "z", "at": "start"}], tmp_path)
