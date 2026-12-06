"""tooling/walk_queue.py: walks queue in order; done names who is next; list sums the minutes owed."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def test_queue_order_next_done(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WALK_QUEUE", str(tmp_path / "q.json"))
    import walk_queue
    wq = importlib.reload(walk_queue)
    assert wq.main(["add", "--who", "pg", "--walk", "stations", "--build", "proof plugin pg", "--minutes", "14"]) == 0
    assert wq.main(["add", "--who", "ash", "--walk", "outposts", "--build", "any", "--minutes", "34"]) == 0
    wq.main(["next"])
    assert "walking: #1" in capsys.readouterr().out   # a proof walk: the proof plugin, no update named
    wq.main(["next"])   # one walk at a time: the walking one is named again
    assert "walking: #1" in capsys.readouterr().out
    wq.main(["done"])
    out = capsys.readouterr().out
    assert "done: #1 pg" in out and "next: #2" in out and "game files: any" in out
    wq.main(["list"])
    assert "1 walk(s) owed, about 34 min" in capsys.readouterr().out
    assert wq.main(["done"]) == 1   # nothing walking
    log = (tmp_path / "q-log.jsonl").read_text().splitlines()
    assert [ln.split('"event": "')[1][:4] for ln in log] == ["star", "done"]


def test_need_first_and_the_next_walker_woken(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WALK_QUEUE", str(tmp_path / "q.json"))
    import walk_queue
    wq = importlib.reload(walk_queue)
    wq.main(["add", "--who", "a", "--walk", "outposts", "--build", "main at abc1234", "--minutes", "34"])
    wq.main(["add", "--who", "pg", "--walk", "stations", "--build", "proof plugin pg", "--minutes", "14", "--first"])
    capsys.readouterr()
    wq.main(["need"])
    assert capsys.readouterr().out.strip() == ""          # the proving ground's walk is first: no commit needed
    wq.main(["next"])
    wq.main(["done"])
    assert "a walks next: outposts" in (tmp_path / "agent-wake-pending").read_text()
    capsys.readouterr()
    wq.main(["need"])
    assert capsys.readouterr().out.strip() == "abc1234"


def test_place_checks_ride_along(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WALK_QUEUE", str(tmp_path / "q.json"))
    import walk_queue
    wq = importlib.reload(walk_queue)
    assert wq.main(["add", "--who", "mn", "--walk", "MN04", "--build", "any", "--minutes", "40",
                    "--places", "outpost-m6-m66", "tribal-camp-m2-m68"]) == 0
    assert "place checks on the way: outpost-m6-m66, tribal-camp-m2-m68" in capsys.readouterr().out
