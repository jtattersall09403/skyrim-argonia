"""The projection's calibration on synthetic estimate sequences, and its ledger readers on small fixtures."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import projection as P  # noqa: E402

NOW = 1_800_000_000.0


def seq(slope_of_remaining, start=40.0, n=8, step=2.0):
    """Estimates every `step` hours ending now; remaining changes by `slope_of_remaining` per hour."""
    out = []
    for i in range(n):
        h_ago = (n - 1 - i) * step
        e = start + slope_of_remaining * (n - 1 - i) * step * -1
        out.append({"at": NOW - h_ago * 3600, "central": e, "low": e * 0.8, "high": e * 1.25, "weight": 1.0})
    return out


def run(s):
    cur = s[-1]
    return P.calibrate(s, NOW, cur)


def test_honest_estimator_is_trusted():
    s = seq(-1.0, start=20.0)                # comes down one hour per hour
    c = run(s)
    assert abs(c["k"]) < 0.1 and c["burn"] > 0.9 and c["confidence"] == "high"
    assert 17 < c["p50"] < 24 and c["p_endless"] < 0.01


def test_stuck_estimator_has_no_finite_end():
    c = run(seq(0.0, start=20.0))            # says 20 h left every time
    assert c["k"] > 0.9 and c["confidence"] == "low" and c["p_endless"] > 0.3


def test_slipping_estimator_is_worse_than_stuck():
    stuck, slip = run(seq(0.0)), run(seq(+0.5))
    assert slip["k"] > stuck["k"] and slip["p_endless"] >= stuck["p_endless"]
    assert all(p["burn"] < 0 for p in slip["pairs"])


def test_half_burn_doubles_the_estimate():
    c = run(seq(-0.5, start=20.0, n=12))
    assert 0.4 < c["burn"] < 0.6 and 32 < c["p50"] < 50


def test_prior_rules_a_single_estimate():
    c = run(seq(-1.0, n=1))
    assert abs(c["k"] - P.PRIOR_K) < 1e-6


def write(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_void_walk_events_are_not_evidence(tmp_path):
    log = [{"at": "2026-12-03T20:00:00Z", "state": "open", "still": 10},
           {"at": "2026-12-03T21:00:00Z", "state": "cured", "note": "x"},
           {"at": "2026-12-04T08:00:00Z", "state": "open", "still": 900, "what": "y"}]
    write(tmp_path / "pl" / "walk-faults.jsonl", [{"id": "F001", "state": "open", "log": log},
                                                  {"id": "F002", "state": "open", "log": [
                                                      {"at": "2026-12-04T08:00:00Z", "state": "open", "still": 901}]}])
    rows = P.load_faults(tmp_path, void=[(823, 906)])
    assert len(rows) == 1 and [s for _, s in rows[0]["events"]] == ["open", "cured"]
    assert len(P.load_faults(tmp_path, void=[])) == 2


def test_curve_counts_scope_and_done(tmp_path):
    log = [{"at": "2026-12-03T20:00:00Z", "state": "open", "still": 1},
           {"at": "2026-12-03T21:00:00Z", "state": "cured", "note": "x"},
           {"at": "2026-12-03T22:00:00Z", "state": "seen", "still": 2}]
    write(tmp_path / "pl" / "walk-faults.jsonl", [{"id": "F001", "state": "seen", "log": log}])
    rows = P.load_faults(tmp_path, void=[])
    items = [{"k": 1, "added": P.START, "done": P.ts("2026-12-03T10:00:00Z")}, {"k": 2, "added": P.START, "done": None}]
    c = P.curve(P.START, P.ts("2026-12-03T23:00:00Z"), rows, items)
    assert c[0]["scope"] == 2 + len(P.TAIL_STEPS) and c[0]["done"] == 0
    assert c[-1]["scope"] == 3 + len(P.TAIL_STEPS) and c[-1]["done"] == 2


def test_two_runs_fifteen_minutes_apart_agree(tmp_path):
    """Unchanged ledgers: a run 15 minutes later moves by no more than the 15 minutes."""
    places = tmp_path / "newworld" / "places"
    log = [{"at": "2026-12-03T20:00:00Z", "state": "open", "still": 1},
           {"at": "2026-12-03T23:00:00Z", "state": "cured", "note": "x"}]
    write(places / "pl" / "walk-faults.jsonl", [{"id": f"F{i:03d}", "state": "cured", "log": log} for i in range(3)]
          + [{"id": "F100", "state": "open", "log": log[:1]}])
    t0 = P.ts("2026-12-03T20:00:00Z")
    write(places / "pl" / "timelog.jsonl", [{"t": "cmd", "start": t0 + i * 300, "end": t0 + i * 300 + 200}
                                            for i in range(30)])
    write(tmp_path / "docs" / "owner-items.jsonl",
          [{"kind": "item", "issue": 118, "k": 1, "item": "a", "state": "done", "confirmed_at": "2026-12-03T10:00:00Z"},
           {"kind": "item", "issue": 118, "k": 2, "item": "b", "state": "doing"}])
    (tmp_path / "jobs").mkdir()
    (tmp_path / "stills").mkdir()
    runs = [P.compute(P.ts(t), repo=tmp_path, jobs_dir=tmp_path / "jobs", stills_dir=tmp_path / "stills")
            for t in ("2026-12-04T09:20:00Z", "2026-12-04T09:35:00Z")]
    assert abs(runs[0]["calibrated"]["p50"] - runs[1]["calibrated"]["p50"]) <= 0.25


def test_working_hours_drops_long_gaps():
    iv = [(0, 600), (900, 1200), (1200 + 3600, 1200 + 3900)]
    assert abs(P.working_hours(iv, 0, 10_000) - (1200 + 300) / 3600) < 1e-9


def test_churn_faults_drops_void_events_and_void_only_rows(tmp_path):
    d = tmp_path / "newworld" / "places" / "p"
    d.mkdir(parents=True)
    write(d / "walk-faults.jsonl", [
        {"id": "a", "log": [{"at": "2026-12-03T10:00:00Z", "state": "open"},
                            {"at": "2026-12-04T10:00:00Z", "state": "seen", "void": True}]},
        {"id": "b", "log": [{"at": "2026-12-04T10:00:00Z", "state": "open", "void": True}]}])
    rows = P.churn_faults(tmp_path)
    assert [r["id"] for r in rows] == ["a"]
    assert [s for _, s in rows[0]["events"]] == ["open"]
