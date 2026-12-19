"""The second-red ledger: a lane's second red lane check of a day is owed, with its cause class, until accepted."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lane_reds as R  # noqa: E402


def test_cause_classes():
    assert R.cause(["rebase first (world run)"]) == "main moved"
    assert R.cause(["tests (3 files) (stopped at its budget)"]) == "tool"
    assert R.cause(["place rows changed (helstrom)"]) == "own work found late"


def test_second_red_is_owed_until_accepted(tmp_path):
    R.record("lane-a", ["place rows changed (helstrom)"], tmp_path)
    assert R.owed(tmp_path) == []
    R.record("lane-a", ["rebase first (world run)"], tmp_path)
    o = R.owed(tmp_path)
    assert len(o) == 1 and "lane-a: 2 red lane checks" in o[0] and "main moved" in o[0]
    with (tmp_path / R.LEDGER).open("a") as fh:
        fh.write(json.dumps({"lane": "lane-a", "day": json.loads((tmp_path / R.LEDGER).read_text().splitlines()[0])["day"],
                             "kind": "accept", "why": "x"}) + "\n")
    assert R.owed(tmp_path) == []
