"""What stays of a room or of the open ground when a run lays its own things again (placing/run.py)."""
from tools.places.placing import run


def test_what_an_earlier_run_left_is_not_counted_as_standing(monkeypatch):
    rows = [{"id": "thorn.A", "space": "exterior"}, {"id": "LAY1PLACE", "space": "exterior"}]
    monkeypatch.setattr(run, "_rows", lambda *a: rows)
    assert [r["id"] for r in run._standing("thorn", "exterior", None, {"thorn.LAY1PLACE"})] == ["thorn.A"]
