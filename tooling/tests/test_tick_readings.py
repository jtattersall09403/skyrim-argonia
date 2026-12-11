"""tooling/tick_readings.py: every reading of the tick in one command, each owed thing by name, a ledger row a tick,
and what a tick skipped said first at the next (2026-12-11: for most of a night the tick ran three readings of nine)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tick_readings as T  # noqa: E402

DUTIES = ("jobs", "lost", "skills", "churn", "gap", "cures", "reds", "inbox", "walk")


def _fake(monkeypatch, owed_skill=()):
    for n in DUTIES:
        if n == "cures":
            monkeypatch.setattr(T, "duty_cures", lambda since: (["cure rows: nothing owed"], [], []))
        elif n == "skills":
            monkeypatch.setattr(T, "duty_skills", lambda: (["lesson owed: x"], list(owed_skill), []))
        else:
            monkeypatch.setattr(T, f"duty_{n}", lambda n=n: ([f"{n} read"], [], []))


def test_every_duty_runs_and_one_owed_across_two_ticks_is_said_first(tmp_path, monkeypatch):
    led = tmp_path / "tick-ledger.jsonl"
    _fake(monkeypatch, owed_skill=["lesson owed: fault:helstrom:F140, owner skill not set"])
    r = T.readings(now=1000.0, ledger=led)
    assert set(r["duties"]) == set(DUTIES) and all(d["run"] for d in r["duties"].values())
    led.write_text(json.dumps({"t": 1000.0, "duties": {n: {"run": True, "owed": r["duties"][n]["owed"]} for n in DUTIES}}) + "\n")
    r2 = T.readings(now=1000.0 + 1200, ledger=led)
    assert any("across two ticks" in m and "F140" in m for m in r2["missed"])
    assert T.text(r2).startswith("MISSED OR OWED ACROSS TWO TICKS, FIRST:")


def test_a_duty_that_did_not_run_and_a_skipped_tick_are_said(tmp_path, monkeypatch):
    led = tmp_path / "tick-ledger.jsonl"
    led.write_text(json.dumps({"t": 0.0, "duties": {"churn": {"run": False, "owed": []}}}) + "\n")
    _fake(monkeypatch)
    monkeypatch.setattr(T, "duty_gap", lambda: (_ for _ in ()).throw(RuntimeError("no board")))
    r = T.readings(now=4000.0, ledger=led)
    m = " ".join(r["missed"])
    assert "churn: did not run at the last tick" in m and "gap: did not run now" in m and "skipped" in m


def test_a_cure_row_with_none_not_accepted_is_owed_by_name(tmp_path):
    p = tmp_path / "red-lessons.jsonl"
    p.write_text("\n".join(json.dumps(x) for x in (
        {"id": "cure-a", "kind": "cure", "card": "fault:helstrom:F1", "cure": "abc1234567", "guard": "a test", "skill": "none - x"},
        {"id": "cure-b", "kind": "cure", "card": "fault:helstrom:F2", "cure": "abc1234567", "guard": "none - y", "skill": "s",
         "accepted": "fine"},
        {"id": "cure-c", "kind": "cure", "card": "fault:helstrom:F3", "cure": "abc1234567", "guard": "t", "skill": "s"})) + "\n")
    rows = T.cure_rows(0.0, p)
    assert [r["id"] for r in rows] == ["cure-a"] and rows[0]["none"] == ["skill"]
