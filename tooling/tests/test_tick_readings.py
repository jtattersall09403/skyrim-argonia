"""tooling/tick_readings.py: every reading of the tick in one command, each owed thing by name, a ledger row a tick,
and what a tick skipped said first at the next (2026-12-11: for most of a night the tick ran three readings of nine)."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tick_readings as T  # noqa: E402

DUTIES = ("jobs", "lost", "skills", "churn", "gap", "ended", "cures", "reds", "inbox", "walk", "bypass", "memory",
          "shared_test", "lane_reds", "mains_findings", "rulings", "pages", "places", "gallery")


def _fake(monkeypatch, owed_skill=()):
    for n in DUTIES:
        if n == "cures":
            monkeypatch.setattr(T, "duty_cures", lambda since: (["cure rows: nothing owed"], [], []))
        elif n == "shared_test":
            monkeypatch.setattr(T, "duty_shared_test", lambda since: (["no run over its kind's expected time"], [], []))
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


def test_churn_owes_only_each_places_latest_round_with_cures(monkeypatch):
    out = "\n".join([
        "helstrom             2026-12-07  found  2 (regression 1); cures  3, seen 40, reopened 10; hold 80%, net +28: circling",
        "helstrom             2026-12-11  found  2 (regression 0); cures 16, seen  1, reopened  2; hold 33%, net -3: build not proven",
        "jal-veesa            2026-12-04  found  3 (regression 0); cures 19, seen  5, reopened  6; hold 45%, net -4: churning",
        "jal-veesa            2026-12-10  found  1 (regression 0); cures  0, seen  2, reopened  0; hold -, net -1: churning",
        "outpost-m6-m66       F001 cured 2 times and open again: next order MEASURE THE CAUSE FIRST"])
    monkeypatch.setattr(T, "run", lambda argv, timeout=300: (0, out))
    lines, owed, _ = T.duty_churn()
    assert not any("helstrom" in o for o in owed)              # its latest round is not churning
    assert any("jal-veesa" in o and "2026-12-04" in o for o in owed)   # the latest round with cures
    assert any("F001 cured 2 times" in o for o in owed)


def test_the_cures_reading_owes_each_row_that_fails_the_ledgers_rules(monkeypatch, tmp_path):
    monkeypatch.setattr(T, "run", lambda argv, timeout=300: (1, "cure-x: the guard names the test that proves it\ncure rows checked: 2, failing: 1"))
    monkeypatch.setattr(T, "LESSONS", tmp_path / "none.jsonl")
    lines, owed, _ = T.duty_cures(0.0)
    assert owed and "cure-x" in owed[0]


def test_an_open_walk_record_hours_old_with_the_machine_stopped_is_owed():
    rec = {"steps": [{"state": "todo"}, {"state": "seen"}, {"state": "in hand"}], "updated": "2026-12-12T05:09:17Z"}
    late = 1_797_052_157 + 10 * 3600   # 2026-12-12T05:09:17Z plus ten hours
    assert T.walk_unended(rec, late, "stopped") == [
        "walk record has 2 unjudged steps and no walker: end the session (judge or skip each, then "
        "python3 -m tools.ingame.walklist end) (the lead)"]
    assert T.walk_unended(rec, late, "running") == []
    assert T.walk_unended({"steps": [{"state": "seen"}], "updated": "2026-12-12T05:09:17Z"}, late, "stopped") == []


NOW = 1_800_000_000.0


def _iso(hours_ago):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(NOW - hours_ago * 3600))


def _card(cid, column="fixing"):
    return {"id": cid, "column": column, "title": "T" * 90}


def _start(cid, by, hours_ago):
    return {"item": cid, "state": "start", "by": by, "at": _iso(hours_ago)}


def test_ended_cards_listed_by_agent_state_and_lead_age():
    cards = [_card("a"), _card("b"), _card("c"), _card("d"), _card("e", "done"), _card("f")]
    marks = [_start("a", "research a1111111111111111 (round 2)", 12),
             _start("b", "deliver a2222222222222222", 1),
             _start("c", "with lead: fixing", 7),
             _start("d", "with lead: fixing", 2),
             _start("e", "research a1111111111111111", 12),
             _start("f", "x a1111111111111111 and a2222222222222222", 3)]
    got = T.ended_cards(cards, marks, lambda i: i == "a2222222222222222", NOW)
    ids = [ln.split()[0] for ln in got]
    assert ids == ["a", "c"]   # warm agent b, recent lead d, done e and card f (one id warm) are not listed
    assert got[0].startswith("a  " + "T" * 70 + "  [research a1111111111111111 (round 2)]  12 h")
    assert "by the lead, started 7 h ago" in got[1]


def test_duty_ended_says_zero(monkeypatch):
    import projection as P
    monkeypatch.setattr(P, "state", lambda now: {"cards": []})
    monkeypatch.setattr(P, "load_marks", lambda repo: [])
    assert T.duty_ended() == (["cards whose agent has ended: 0"], [], [])


def test_a_shared_test_run_over_its_kinds_expected_time_is_owed_with_the_part_that_cost_most(tmp_path):
    """Owner, chat, 2026-12-15: "we are PLAGUED by this shared test slowing us down": a slow run is read at the tick
    it happens, with its cause, never found days later."""
    import run_summary
    runs = tmp_path / "shared-test-runs.jsonl"
    row = {"commit": "abc123456", "start": "2026-12-15T10:00:00Z", "seconds": 900, "waited_s": 100, "cpu_s": 400,
           "kind": "a tool, nothing remade", "remade": [], "unmoved": ["menus-build"], "verdict": "ready",
           "parts": [{"part": "refresh", "wall": 5, "wait": 0, "cpu": 3}, {"part": "quests", "wall": 700, "wait": 100, "cpu": 380}]}
    ok = {**row, "commit": "def123456", "cpu_s": 30, "unmoved": [], "parts": []}
    runs.write_text(json.dumps(row) + "\n" + json.dumps(ok) + "\n")
    exp = tmp_path / "expected.json"
    exp.write_text(json.dumps({"a tool, nothing remade": {"cpu_s": 40, "seconds": 60}}))
    got = run_summary.over(0.0, runs, exp)
    assert len(got) == 2 and "step menus-build ran though none of its inputs had moved" in got[0]
    assert "abc123456 (a tool, nothing remade): 400 s of processor against 40 s expected; most in `quests` (380 s)" in got[1]
    assert run_summary.over(4e9, runs, exp) == []                    # only the runs since the last tick


def test_a_page_behind_main_is_owed_at_the_tick(monkeypatch):
    monkeypatch.setattr(T, "run", lambda argv, timeout=300: (0, "pages owed: atlas, explorer"))
    assert [x.split(":")[0] for x in T.duty_pages()[1]] == ["atlas", "explorer"]
    monkeypatch.setattr(T, "run", lambda argv, timeout=300: (0, "pages owed: none"))
    assert T.duty_pages()[1] == []


def _said(tmp, aid, kind, hours, now, command):
    rows = [{"type": "assistant", "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - h * 3600)),
             "message": {"model": "m", "usage": {}, "content": [{"type": "tool_use", "name": "Bash", "input": {"command": c}}]}}
            for h, c in ((5, "ls"), (hours, command), (0.1, "ls"))]
    (tmp / f"agent-{aid}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (tmp / f"agent-{aid}.meta.json").write_text(json.dumps({"agentType": kind, "description": aid}))


def test_a_place_agent_that_has_shown_no_picture_in_two_hours_is_owed_and_others_are_not(tmp_path):
    now, add = time.time(), "python3 tooling/gallery.py add thorn a.png --title T --note N"
    _said(tmp_path, "shows", "place-drafter", 1, now, add)
    _said(tmp_path, "stopped", "place-drafter", 3, now, add)
    _said(tmp_path, "reads", "placing-tool", 1, now, "tail ~/.argonia/state/gallery/thorn/captions.jsonl")
    _said(tmp_path, "quests", "deliver", 1, now, "ls")
    assert [x.split()[0] for x in T.quiet_agents(str(tmp_path), now)] == ["reads", "stopped"]


def test_the_pictures_not_on_the_page_are_owed_with_the_way_to_send_them(tmp_path, monkeypatch):
    import agent_idle
    import gallery
    import place_progress as PP
    d = tmp_path / "thorn"
    d.mkdir()
    for n in ("a.jpg", "b.jpg"):
        (d / n).write_bytes(b"x")
    (d / "captions.jsonl").write_text("".join(json.dumps({"file": n, "at": "2026-12-25T10:00:00Z"}) + "\n" for n in ("a.jpg", "b.jpg")))
    (tmp_path / gallery.SEEN).write_text('["img/thorn/a.jpg"]')
    monkeypatch.setattr(gallery, "ROOT", str(tmp_path))
    monkeypatch.setattr(agent_idle, "newest_session", lambda: None)
    monkeypatch.setattr(PP, "places", lambda: [])
    owed = T.duty_gallery()[1]
    assert len(owed) == 1 and "1 pictures not on the owner's page (thorn 1)" in owed[0] and T.GALLERY_PAGE in owed[0]
    gallery.build(str(tmp_path / "out"), str(tmp_path))
    assert T.duty_gallery()[1] == []
