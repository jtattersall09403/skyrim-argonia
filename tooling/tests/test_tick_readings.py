"""tooling/tick_readings.py: every reading of the tick in one command, each owed thing by name, a ledger row a tick,
and what a tick skipped said first at the next (2026-12-11: for most of a night the tick ran three readings of nine)."""
import json
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tick_readings as T  # noqa: E402

DUTIES = ("speed", "jobs", "lost", "skills", "churn", "gap", "ended", "cures", "reds", "inbox", "walk", "bypass", "memory",
          "shared_test", "lane_reds", "mains_findings", "rulings", "broken", "pages", "places", "gallery", "cloud")
MINE = ("lanes", "ledger", "idle", "orders")


def _fake(monkeypatch, owed_skill=()):
    monkeypatch.setattr(T.C, "lead_duties", lambda now, since, state=None: {n: [] for n in MINE})
    monkeypatch.setattr(T, "agent_alive", lambda i, now: True)
    for n in DUTIES:
        if n == "cures":
            monkeypatch.setattr(T, "duty_cures", lambda since: (["cure rows: nothing owed"], [], []))
        elif n == "shared_test":
            monkeypatch.setattr(T, "duty_shared_test", lambda since: (["no run over its kind's expected time"], [], []))
        elif n == "skills":
            monkeypatch.setattr(T, "duty_skills", lambda: (["lesson owed: x"], list(owed_skill), []))
        else:
            monkeypatch.setattr(T, f"duty_{n}", lambda n=n: ([f"{n} read"], [], []))


def test_every_duty_runs_and_one_owed_across_two_ticks_is_said_first_and_last(tmp_path, monkeypatch):
    led = tmp_path / "tick-ledger.jsonl"
    _fake(monkeypatch, owed_skill=["lesson owed: fault:helstrom:F140, owner skill not set"])
    r = T.readings(now=1000.0, ledger=led)
    assert set(r["duties"]) == set(DUTIES + MINE) and all(d["run"] for d in r["duties"].values())
    r2 = T.readings(now=1000.0 + 1200, ledger=led)
    assert any("across two ticks" in m and "F140" in m for m in r2["missed"])
    assert any("NEVER CLOSED" in m for m in r2["missed"])
    out = T.text(r2)
    assert out.startswith("FIRST, WHAT NOBODY HAS:") and r2["tick"]["open"][0] in out.rsplit("AGAIN, WHAT NOBODY HAS:", 1)[1]


def test_a_duty_that_did_not_run_and_a_skipped_tick_are_said(tmp_path, monkeypatch):
    led = tmp_path / "tick-ledger.jsonl"
    led.write_text(json.dumps({"t": 0.0, "duties": {}}) + "\n")
    _fake(monkeypatch)
    monkeypatch.setattr(T, "duty_gap", lambda: (_ for _ in ()).throw(RuntimeError("no board")))
    r = T.readings(now=4000.0, ledger=led)
    m = " ".join(r["missed"])
    assert "gap: did not run now" in m and "skipped" in m
    assert [x["duty"] for x in r["tick"]["items"]] == ["gap"]          # and it is a line the tick must answer


def test_lines_as_at_the_last_tick_fold_and_changed_ones_print_whole(tmp_path, monkeypatch):
    led = tmp_path / "tick-ledger.jsonl"
    _fake(monkeypatch)
    said = {"v": ["place Thorn, the built place: 87.7 of 90, flat for 6 rows (1.7 h): find out why",
                  "place Ysan, everything: 92 of 100, flat for 2 rows (0.5 h): find"]}
    monkeypatch.setattr(T, "duty_places", lambda: ([f"detail of row{i}x" for i in range(40)], said["v"], []))
    r = T.readings(now=1000.0, ledger=led)
    led.write_text(json.dumps({"t": 1000.0, "seen": T.seen_of(r), "duties": {}}) + "\n")
    T.C.record([x["id"] for x in r["tick"]["items"]], tmp_path, 1000.0, to=AID, how="sent it the two items with the build log's cause")
    said["v"] = [said["v"][0].replace("6 rows (1.7 h)", "7 rows (2.0 h)"), said["v"][1].replace("92 of", "93 of")]
    out = T.text(T.readings(now=2200.0, ledger=led))
    assert "93 of 100" in out and "place Thorn" not in out and "40 lines as at the last tick" in out and "row7x" not in out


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


def test_an_ask_the_lead_holds_himself_stands_to_the_works_close():
    """ask:i131-58 ("continue all work"), started by the lead of the day before, was owed at every tick of 26 December 2026."""
    cards = [_card("ask:i131-58"), _card("F010")]
    marks = [_start("ask:i131-58", ": the lead (session of 25 December)", 30), _start("F010", "the lead", 30)]
    assert [x.split()[0] for x in T.ended_cards(cards, marks, lambda i: False, NOW)] == ["F010"]


def test_no_card_of_the_running_leads_is_said_to_have_ended():
    """The six of 05:47Z, 26 December 2026, each started by the session that was reading them; a dead session's fault is still said."""
    ids = ["ask:i131-7", "ask:i131-24", "ask:i131-gideon-walk-film", "ask:i131-roads-kit-method", "ask:i131-47", "ask:chat-1224-frame-rates"]
    marks = [_start(i, by, 7) for i in ids for by in ("the lead (session 062e8110, running, unattended 25 December)",)]
    marks += [_start("F011", "lead 062e8110: waits on the update", 7), _start("F012", "lead d3742bf1: waits on the update", 7)]
    got = T.ended_cards([_card(i) for i in [*ids, "F011", "F012"]], marks, lambda i: False, NOW, "062e8110-48d2-4b9d-98fa-08d4472d8c77")
    assert [x.split()[0] for x in got] == ["F012"]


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


def test_the_pictures_not_on_the_page_are_owed_with_the_way_to_send_them(tmp_path, monkeypatch):
    import gallery
    d = tmp_path / "thorn"
    d.mkdir()
    for n in ("a.jpg", "b.jpg"):
        (d / n).write_bytes(b"x")
    (d / "captions.jsonl").write_text("".join(json.dumps({"file": n, "at": "2026-12-25T10:00:00Z"}) + "\n" for n in ("a.jpg", "b.jpg")))
    (tmp_path / gallery.SEEN).write_text('["img/thorn/a.jpg"]')
    monkeypatch.setattr(gallery, "ROOT", str(tmp_path))
    owed = T.duty_gallery()[1]
    assert len(owed) == 1 and "1 pictures not on the owner's page (thorn 1)" in owed[0] and T.GALLERY_PAGE in owed[0]
    gallery.build(str(tmp_path / "out"), str(tmp_path))
    assert T.duty_gallery()[1] == []


# ---- closing the tick ----------------------------------------------------------------------------------------------

AID = "a" + "0" * 16


def _tick(tmp, now, owed, alive=lambda i: True):
    return T.C.settle(owed, now, alive, tmp)


def test_an_id_stays_while_ages_and_figures_move_and_differs_between_things():
    def one(s, d="places"):
        return T.C.identify(d, [s])[0]
    a = one("place Thorn, the built place: 87.7 of 90, flat for 6 rows (1.7 h): find out why; items under 90: Furnishing 83")
    b = one("place Thorn, the built place: 88.1 of 90, flat for 7 rows (2.0 h): find out why; items under 90: Furnishing 85")
    c = one("place Thorn, everything else: 75.7 of 100, flat for 4 rows (1.0 h): find out why")
    assert a["id"] == b["id"] != c["id"] and a["cause"] == b["cause"] and a["value"] != b["value"]
    j, k = one("speed: places build: 32 runs in 6 h, 3.3 processor hours", "speed"), one("speed: places build: 9 runs in 6 h, 1.1 processor hours", "speed")
    assert j["id"] == k["id"] and j["cause"] == k["cause"]
    two = T.C.identify("skills", ["lesson owed: fault:helstrom:F140", "lesson owed: fault:helstrom:F141"])
    assert two[0]["id"] != two[1]["id"]


def test_a_tick_closes_only_when_every_line_is_answered_and_its_reply_is_what_was_done(tmp_path):
    owed = {"places": ["place Thorn: 87 of 90"], "memory": ["grew since the last reading: look draw 1.70 -> 2.56 GB"]}
    t = _tick(tmp_path, 1000.0, owed)
    ids = {x["duty"]: x["id"] for x in t["items"]}
    rc, out = T.C.close(lambda i: True, state=tmp_path)
    assert rc == 1 and all(i in out for i in ids.values()) and "REPLY" not in out
    T.C.record([ids["places"]], tmp_path, to=AID, how="sent it the two short items with the measured cause", told=lambda i: True)
    T.C.record([ids["memory"]], tmp_path, held="the draw's peak is measured by the job pdec25-draw, which runs now")
    rc, out = T.C.close(lambda i: True, state=tmp_path)
    assert rc == 0 and out.endswith("nothing for you")
    assert T.C.last_unclosed(1000.0, tmp_path) == []


def test_an_assignment_goes_stale_unmoved_with_its_agent_ended_or_its_cause_changed(tmp_path):
    owed = {"jobs": ["long job: thorn-c5 running 139 min"], "cloud": ["PR 3 tsonac-exterior head x 1 min ago. QUIET 60 min: read"]}
    ids = [x["id"] for x in _tick(tmp_path, 1000.0, owed)["items"]]

    def give():
        T.C.record(ids, tmp_path, to=AID, how="challenged with the cost of one unit of it", told=lambda i: True)
    give()
    assert _tick(tmp_path, 1000.0 + 1200, owed)["open"] == [ids[1]]                # a woken session is taken over a tick later
    assert _tick(tmp_path, 1000.0 + 2 * 1200, owed)["open"] == [ids[1]]
    t = _tick(tmp_path, 1000.0 + 3 * 1200, owed)
    assert set(t["open"]) == set(ids) and all(x["state"].startswith("STALE with") for x in t["items"])
    give()
    assert all("has ended" in x["state"] for x in _tick(tmp_path, 1000.0 + 4 * 1200, owed, lambda i: False)["items"])


def test_the_lead_cannot_answer_a_line_with_an_excuse_or_an_agent_he_told_nothing(tmp_path):
    i = _tick(tmp_path, 1000.0, {"places": ["place Thorn: 87 of 90"]})["open"]
    for kw in ({"to": "lead", "how": "I will look again next tick"}, {"held": "there was no time for it at all"}, {"evidence": "read"},
               {"to": AID, "how": "sent it the short items", "told": lambda i: False}, {"to": "somebody", "how": "sent it the short items"}):
        with pytest.raises(SystemExit):
            T.C.record(i, tmp_path, **kw)
    with pytest.raises(SystemExit):
        T.C.record(["places-0000"], tmp_path, to="lead", how="read the log of its last build")


def test_a_tick_that_cannot_close_says_why_and_the_next_prints_it_first(tmp_path):
    t = _tick(tmp_path, 1000.0, {"places": ["place Thorn: 87 of 90"]})
    rc, out = T.C.close(lambda i: True, [(t["open"][0], "its agent refused two messages and its transcript cannot be read")], tmp_path)
    assert rc == 1 and "cannot close" in out
    assert "refused two messages" in T.C.last_unclosed(1000.0, tmp_path)[0]


def test_the_leads_own_duties_are_read_from_what_he_did():
    did = [{"t": 100, "tool": "Read", "input": {"file_path": "/s/lead-rulings.md"}}, {"t": 200, "tool": "compacted", "input": {}}]
    assert T.C.unread_ledger(did) and not T.C.unread_ledger([*did, {"t": 300, "tool": "Bash", "input": {"command": "cat ~/lead-rulings.md"}}])
    order = {"t": 1000, "tool": "SendMessage", "input": {"to": AID, "summary": "Thorn", "message": "x" * 1200}}
    asked = {"t": 900, "tool": "Agent", "input": {"subagent_type": "rulings-reader", "prompt": "x"}}
    assert T.C.unread_orders([order], 500) and not T.C.unread_orders([asked, order], 500)
    who = {AID: {"parent": None, "type": "placing-tool", "description": "Thorn", "last": 950},
           "b": {"parent": AID, "type": "deliver", "description": "", "last": 950},
           "c": {"parent": None, "type": "find", "description": "", "last": 950}}
    assert len(T.C.lanes(who, 1000)) == 1


def test_the_stop_hook_reminds_once_a_tick_and_never_a_session_that_ran_none(tmp_path):
    _tick(tmp_path, 1000.0, {"lanes": ["lane a: talk with it"]})
    T.C.mine(tmp_path, 1010.0)
    mine, other = tmp_path / "s.jsonl", tmp_path / "o.jsonl"
    mine.write_text(json.dumps({"type": "assistant", "timestamp": "1970-01-01T00:16:50.000Z", "message": {"content": [
        {"type": "tool_use", "id": "x", "name": "Bash", "input": {"command": "python3 tooling/tick_readings.py mine"}}]}}) + "\n")
    other.write_text("")

    def hook(f, **k):
        return T.C.stop_hook({"transcript_path": str(f), **k}, lambda i: True, tmp_path)
    assert hook(other) is None and hook(mine, stop_hook_active=True) is None
    assert "OPEN 1" in hook(mine) and hook(mine) is None


def test_a_worktree_nothing_has_moved_in_for_hours_is_no_lane(tmp_path):
    import subprocess
    for n in ("ysan", "ysan-land"):
        subprocess.run(["git", "init", "-q", str(tmp_path / n)], check=True)
        (tmp_path / n / "ids.json").write_text("{}")
    rows, now = ["ysan: 137 rows", "ysan-land: no state file", "the lead has no ledger: x"], time.time()
    assert T.held_trees(rows, now, tmp_path) == rows
    import os
    os.utime(tmp_path / "ysan-land" / "ids.json", (now - 40000, now - 40000))
    assert T.held_trees(rows, now, tmp_path) == [rows[0], rows[2]]


def test_a_card_marked_by_its_step_is_with_the_agent_marked():
    card = [{"id": "ask:x", "column": "fixing", "title": "X"}]
    marks = [{"item": "ask:x", "state": "start", "by": "a1111111111111111", "at": "2026-12-25T10:00:00Z"}, {"item": "ask:x:landed", "state": "start", "by": AID, "at": "2026-12-25T15:30:00Z"}]
    assert T.ended_cards(card, marks, lambda i: i == AID, 1_798_300_000.0) == []


def test_a_kill_for_memory_and_a_tree_left_behind_are_owed_by_their_own_lines(tmp_path):
    (tmp_path / "thorn-c4.pid").write_text("1")
    (tmp_path / "thorn-c4.cwd").write_text("/x/argonia-wt/thorn\n")
    t = int((tmp_path / "thorn-c4.pid").stat().st_mtime) + 60
    k = f"{t}.123 ip kernel: Out of memory: Killed process 665475 (python) total-vm:16797524kB, anon-rss:9254164kB, file-rss:4640kB"
    got = T.memory_kills(0, k, tmp_path)
    assert len(got) == 1 and "8.8 GB" in got[0] and "thorn-c4 (in thorn)" in got[0]
    n = tmp_path / "notices.jsonl"
    n.write_text(json.dumps({"at": "2026-12-25T15:31:11Z", "by": "level_main", "what": "the studio's tree /x is behind origin/main: unlanded files collide"}) + "\n")
    assert "15:31Z" in T.behind(0, n)[0] and T.behind(1_900_000_000, n) == []


def test_a_kind_has_grown_only_past_every_peak_it_held_by_a_third_and_a_third_of_a_gb():
    import machine_memory as M
    last = {"look draw": 0.25, "export": 0.08, "batch": 1.4, "cold once": 0.57, "early": 0.05, "w.py x": 1.0, "places build a": 0.6, "tools.places draft check a": 0.9}
    est = {"look draw": [2.5, 0.25, 1.7], "export": [0.08, 0.17], "batch": [1.2, 1.4, 1.4, 4.0, 4.2], "cold once": [0.5, 0.57, 3.6], "early": [0.05, 2.0], "w.py x": [1.0, 5.0],
           "places build a": [0.6, 2.7, 2.6], "tools.places draft check a": [0.8, 0.4, 0.9, 1.8, 1.4], "places draft check a": [1.5, 2.1]}
    assert [g.split(": ")[1].split()[0] for g in M.memory(est, {}, last=last)[1]] == ["batch"]


def test_a_duty_whose_program_does_not_finish_did_not_run(tmp_path):
    with pytest.raises(RuntimeError):
        T.run(["tail", "-f", "/dev/null"], timeout=0.2)


def test_the_bypass_reading_leaves_out_what_the_start_up_guard_admitted(tmp_path):
    import machine_memory as M
    (tmp_path / "running").mkdir()
    (tmp_path / "running" / "a").write_text(json.dumps({"pid": 5, "stray": True}))
    (tmp_path / "running" / "b").write_text(json.dumps({"pid": 6, "stray": True, "booked": True}))
    assert M.admitted(tmp_path) == {5}


def test_a_lanes_own_ledger_comes_before_one_that_only_holds_its_name(tmp_path, monkeypatch):
    import os
    import rulings_ledger as R
    monkeypatch.setattr(R, "STATE", tmp_path)
    for n, t in (("coldbrine", 1000), ("furnish-coldbrine", 2000), ("thorn-intake-dec24", 1500), ("old-thorn-intake", 3000)):
        (tmp_path / f"{n}.md").write_text(R.HEADING + "\n")
        os.utime(tmp_path / f"{n}.md", (t, t))
    assert R.ledgers("coldbrine")[0].stem == "coldbrine" and R.ledgers("thorn-intake")[0].stem == "thorn-intake-dec24"


def test_a_broken_row_put_right_is_not_printed_again_while_its_words_stand(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "rulings-for-current-work.md").write_text("## Likely being broken now\n\n- one\n- two\n\n## Read\n- three\n")
    t = _tick(tmp_path, 1000.0, {"broken": T.C.broken(tmp_path, tmp_path)})
    T.C.mine(tmp_path, 1010.0)
    T.C.record([x["id"] for x in t["items"] if x["text"] == "one"], tmp_path, evidence="its row was put right on main and read there")
    assert T.C.broken(tmp_path, tmp_path) == ["two"]


def test_the_clerk_hands_a_line_to_the_lead_who_alone_answers_it_and_his_own(tmp_path):
    """The owner, chat, 2026-12-25: a cheap clerk every 20 minutes, and "it hands me only the lines that need judgement"."""
    owed = {"places": ["place Thorn: 87 of 90", "place Ysan: 80 of 90"], "lanes": ["lane a: talk with it"], "ledger": ["your own ledger"]}
    t = _tick(tmp_path, 1000.0, owed)
    thorn, ysan, lane, _ = (x["id"] for x in t["items"])
    assert set(t["open"]) == {thorn, ysan}                                          # the lead's own never hold the clerk
    with pytest.raises(SystemExit):
        T.C.record([lane], tmp_path, evidence="read its last output and it seems well")
    T.C.record([thorn], tmp_path, ask="two ways to finish its shops, and one of them undoes a ruling")
    T.C.record([ysan], tmp_path, ask="its lane has stopped with work owed", urgent=True)
    rc, out = T.C.close(lambda i: True, state=tmp_path, now=1100.0)
    assert rc == 0 and out.index(ysan) < out.index(thorn) and "URGENT" in out and lane not in out
    t = _tick(tmp_path, 1000.0 + 9 * 1200, owed)
    assert not t["open"] and all("FOR THE LEAD" in x["state"] for x in t["items"][:2])     # printed until he answers
    assert T.C.close(lambda i: True, state=tmp_path, lead=True)[0] == 1                     # not opened
    said = T.C.mine(tmp_path, 12000.0)
    assert said.index(ysan) < said.index(thorn) < said.index(lane)
    assert T.C.close(lambda i: True, state=tmp_path, lead=True, live={"ledger": []}, now=12010.0)[1].startswith("OPEN 3")
    T.C.record([thorn, ysan], tmp_path, to=AID, how="told it which of the two ways, in his words", told=lambda i: True, now=12020.0)
    T.C.record([lane], tmp_path, evidence="looked at its last still and told it what the room lacks", now=12030.0)
    rc, out = T.C.close(lambda i: True, state=tmp_path, lead=True, live={"ledger": []}, now=12040.0)
    assert rc == 0 and "which of the two ways" in out and "what the room lacks" in out
    assert not T.C.lead_open(tmp_path) and not T.C.lead_late(12050.0, tmp_path) and T.C.lead_late(12040.0 + 5000, tmp_path)


def test_a_done_event_stays_done_while_what_was_read_is_the_same(tmp_path):
    """2026-12-25: a kill of 16:27Z and two quiet pull requests, each answered, were printed as owed again a tick later."""
    pr = "PR 4 thorn-interior head {} {} min ago. QUIET {} min: read its session"
    owed = lambda h, m: {"cloud": [pr.format(h, m, m)], "places": ["place Thorn: 87 of 90"],   # noqa: E731
                         "jobs": ["killed for memory: 16:27Z pid4242 python 3.1 GB: cure it", f"long job: thorn-c5 running {m} min"]}
    t = _tick(tmp_path, 1000.0, owed("abc1", 60))
    T.C.record([x["id"] for x in t["items"]], tmp_path, evidence="read its log and its last words, and nothing is owed")
    for n in (1, 2, 3):
        t = _tick(tmp_path, 1000.0 + n * 1200, owed("abc1", 60 + n * 20))
    assert [x["state"][:4] for x in t["items"]] == ["done", "OPEN", "done", "OPEN"]
    assert _tick(tmp_path, 1000.0 + 4 * 1200, owed("def2", 3))["items"][0]["state"] == "OPEN"


def test_a_line_the_lead_answered_is_never_handed_to_him_again_until_its_words_change(tmp_path):
    """The lead, 2026-12-25: the clerk "hands me the same stale lines every run"."""
    def line(pct, h):
        return {"places": [f"place Ysan, the built place: {pct} of 90, flat for 5 rows ({h} h): find out why this tick; items under 90: "
                           f"Furnishing {pct}; not known: none; owner ysan"]}
    t = _tick(tmp_path, NOW, line(50, 1.0))
    i = t["items"][0]["id"]
    T.C.record([i], tmp_path, NOW, ask="is the lane going the right way with these rooms?")
    T.C.mine(tmp_path, NOW)
    T.C.record([i], tmp_path, NOW, to=AID, how="told to change its method on the rooms", told=lambda a: True)
    for k in range(1, 7):
        t = _tick(tmp_path, NOW + k * 1200, line(50, 1.0 + k))
        assert t["open"] == []
    T.C.close(lambda a: True, state=tmp_path, now=NOW + 7300, lead=True)
    assert "STILL OWED" in (said := T.C.mine(tmp_path, NOW + 7400)) and "told to change its method" in said   # printed, not handed again
    with pytest.raises(SystemExit, match="answered it"):
        T.C.record([i], tmp_path, NOW + 9000, ask="it has not moved for six ticks: what now?")
    for k in range(7, 12):
        t = _tick(tmp_path, NOW + k * 1200, line(60, 1.0))
    assert t["open"] == [i]
    T.C.record([i], tmp_path, NOW + 9000, ask="it has stopped again at another figure: what now?")


def test_a_memory_growth_answered_with_a_measurement_comes_back_only_when_it_has_grown_again(tmp_path):
    def line(gb):
        return {"memory": [f"grew since the last reading: places lanecheck gideon 1.66 -> {gb:.2f} GB"]}
    i = _tick(tmp_path, NOW, line(2.25))["items"][0]["id"]
    T.C.record([i], tmp_path, NOW, evidence="one run alone: 2.2 GB, its rooms and nothing kept after")
    assert _tick(tmp_path, NOW + 1200, line(2.31))["open"] == [] and _tick(tmp_path, NOW + 2400, line(2.60))["open"] == [i]


def test_what_was_done_about_a_speed_line_stands_to_the_next_hour_which_reads_the_number_again(tmp_path):
    line = "speed: places build: {} runs in 6 h, {} processor hours (9% of all)"
    [x] = _tick(tmp_path, 1000.0, {"speed": [line.format(32, 3.3)]})["items"]
    (tmp_path / T.C.LEAD).write_text('{"opened": 1000.0}')
    T.C.record([x["id"]], tmp_path, evidence="the outdoor mesh is held by what a walker meets, landed abc123", now=1100.0)
    [y] = _tick(tmp_path, 1100.0 + 1200, {"speed": [line.format(30, 3.0)]})["items"]
    assert y["state"].startswith("done")
    t = _tick(tmp_path, 1100.0 + 3600, {"speed": [line.format(9, 1.1)]})
    [z] = t["items"]
    assert z["state"].startswith("LEAD'S HOUR OPEN") and [z["id"]] == [f["id"] for f in T.C.fresh(t, None, tmp_path, lead=True)]
    assert "3.3 processor hours" in z["state"] and "a walker meets" in z["state"]


def test_a_line_is_given_only_to_an_agent_a_role_holds_that_has_not_returned(tmp_path, monkeypatch):
    """Ysan's agent had returned at its bar, and three ticks running a line woke it to read 360k and say "unchanged" (2026-12-26)."""
    import place_progress as P
    a, b, c, d = ("a" + x * 16 for x in "1234")
    (tmp_path / "roles.json").write_text(json.dumps({"thorn": f"deliver {a}", "ysan": f"returned (was {b})", "people": f"deliver {c}"}))
    monkeypatch.setattr(P, "TRANSCRIPTS", tmp_path / "t")
    f = tmp_path / "t/p/s/subagents" / f"agent-{c}.jsonl"
    f.parent.mkdir(parents=True)
    turn = lambda tool: json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": tool}]}}) + "\n"      # noqa: E731
    f.write_text(turn("Bash") + turn("SubagentHandback") + json.dumps({"type": "user", "message": {"content": "ok"}}) + "\n")
    monkeypatch.setattr(T, "agent_alive", lambda i, now: True)
    assert T.not_woken(a, 0, tmp_path) is None and T.not_woken("cloud:session_1", 0, tmp_path) is None
    assert "has returned" in T.not_woken(b, 0, tmp_path) and "has returned" in T.not_woken(c, 0, tmp_path)
    assert "no role" in T.not_woken(d, 0, tmp_path)
    f.write_text(f.read_text() + turn("Bash"))                                 # given new work since: it runs
    assert T.not_woken(c, 0, tmp_path) is None
    monkeypatch.setattr(T, "agent_alive", lambda i, now: False)
    assert "idle" in T.not_woken(a, 0, tmp_path)
    with pytest.raises(SystemExit):
        T.act(["assign", "places-1a2b", "--to", b, "--how", "x"], tmp_path)
    assert "Do not reply to this message: answer with the tool" in (Path(T.__file__).parent / "tick-clerk.md").read_text()


def test_every_running_job_is_printed_with_what_it_runs(tmp_path):
    import importlib.util
    import pathlib
    spec = importlib.util.spec_from_file_location(
        "tick_readings_cmds", pathlib.Path(__file__).resolve().parents[2] / "tooling" / "tick_readings.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    (tmp_path / "quick.log").write_text("heavy: admitted for blender -b render.py\nmore\n")
    out = mod.running_commands("quick running 3m, log quiet 0m\nold done rc=0\n", tmp_path)
    assert len(out) == 2 and "quick" in out[1] and "blender -b render.py" in out[1] and "3 min" in out[1]
    assert mod.running_commands("old done rc=0\n", tmp_path) == []
