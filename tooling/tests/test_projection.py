"""The dashboard's ledger readers on small fixtures; no time left is calculated (owner, #128)."""
import json
import time
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import projection as P  # noqa: E402

NOW = 1_800_000_000.0
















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
    items = [{"k": 1, "item": "a", "added": P.START, "done": P.ts("2026-12-03T10:00:00Z")},
             {"k": 2, "item": "b", "added": P.START, "done": None}]
    c = P.curve(P.START, P.ts("2026-12-03T23:00:00Z"), rows, items)
    assert c[0]["scope"] == 2 and c[0]["done"] == 0   # the last steps are no card of the chart
    assert c[-1]["scope"] == 3 and c[-1]["done"] == 2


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
    assert runs[0]["curve"][-1]["scope"] == runs[1]["curve"][-1]["scope"]
    assert runs[0]["session"]["counts"] == runs[1]["session"]["counts"]
    assert not {"calibrated", "bottom_up", "estimates", "finish"} & set(runs[0])   # no time left (owner, #128)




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








def test_work_known_never_falls():
    t0 = P.ts("2026-12-03T00:00:00Z")
    faults = [{"place": "p", "events": [(t0 + 3600, "open"), (t0 + 7200, "not-a-fault")]},
              {"place": "p", "events": [(t0 + 3600, "open"), (t0 + 5400, "cured"), (t0 + 9000, "seen"),
                                        (t0 + 10800, "open")]},
              {"place": "p", "events": [(t0 + 4000, "void")]}]
    c = P.curve(t0, t0 + 6 * 3600, faults, [], step=900)
    assert all(b["scope"] >= a["scope"] for a, b in zip(c, c[1:]))
    assert c[-1]["scope"] == 3 and c[-1]["done"] == 2   # the ruled and the voided rows are closed


def test_publish_batches_stay_under_the_call_limit(tmp_path):
    (tmp_path / "film").mkdir()
    (tmp_path / "index.html").write_text("x")
    for i in range(3):
        (tmp_path / "film" / f"p{i}.mp4").write_bytes(b"0" * (3 * 2 ** 20))
    bs = P.batches(tmp_path, limit=7)
    assert [len(b) for b in bs] == [3, 1] and bs[0][0]["as"] == "index.html"


def test_films_download_through_the_downloads_capability():
    page = P.PAGE.read_text()
    assert 'claude.use("downloads")' in page and "d.save({filename" in page and " download=" not in page


# ---- categories and the work pile -------------------------------------------------------------------------------

def _pile(tmp_path, groups, owner_items=None):
    (tmp_path / "tooling").mkdir(exist_ok=True)
    (tmp_path / "docs").mkdir(exist_ok=True)
    (tmp_path / "tooling" / "work_pile.json").write_text(json.dumps({
        "categories": [{"id": "place", "label": "Place work"}, {"id": "quest", "label": "Quest work"}],
        "faults": "place", "tail": "chain", "owner_items": owner_items or {"default": "tools"}, "groups": groups}))
    return P.load_pile(tmp_path)


def test_pile_groups_expand_to_one_item_each_with_its_category(tmp_path):
    pile = _pile(tmp_path, [{"category": "quest", "each": ["MN01", "MN02"], "labels": {"MN01": "The first"},
                             "steps": [{"id": "quest:{x}:built", "what": "{label} built"},
                                       {"id": "quest:{x}:deployed", "what": "{x} deployed", "like": "deploy"}]}])
    ids = [i["id"] for i in pile["items"]]
    assert ids == ["quest:MN01:built", "quest:MN01:deployed", "quest:MN02:built", "quest:MN02:deployed"]
    assert pile["items"][0]["what"] == "The first built" and {i["category"] for i in pile["items"]} == {"quest"}


def test_owner_items_take_their_category_from_data(tmp_path):
    pile = _pile(tmp_path, [], {"default": "tools", "place": [2, 4], "broken_down": {"67": "quest"}})
    assert [P.item_category(pile, k) for k in (2, 3, 67)] == ["place", "tools", "quest"]


def test_status_rows_and_proven_stations_mark_items_done(tmp_path):
    pile = _pile(tmp_path, [{"category": "quest", "each": ["pg01", "pg02"],
                             "steps": [{"id": "station:{x}", "what": "{x}", "done": {"station": "{x}"}}]},
                            {"category": "quest", "each": ["MN01"], "steps": [{"id": "quest:{x}:fit", "what": "f"}]}])
    pv = tmp_path / "tools" / "questform" / "provingground"
    pv.mkdir(parents=True)
    (pv / "proven.json").write_text(json.dumps({"shapes": {"a": {"station": "pg02"}}}))
    (tmp_path / "docs" / "work-status.jsonl").write_text(
        json.dumps({"item": "quest:MN01:fit", "state": "done", "at": "2026-12-05T10:00:00Z"}) + "\n")
    done = P.pile_done(tmp_path, pile)
    assert set(done) == {"station:pg02", "quest:MN01:fit"}
    (tmp_path / "docs" / "work-status.jsonl").open("a").write(
        json.dumps({"item": "quest:MN01:fit", "state": "open", "at": "2026-12-05T11:00:00Z"}) + "\n")
    assert set(P.pile_done(tmp_path, pile)) == {"station:pg02"}


def test_curve_keeps_totals_by_category_that_sum_to_all():
    faults = [{"place": "p", "id": "F1", "events": [(NOW - 10, "open")]},
              {"place": "p", "id": "F2", "events": [(NOW - 10, "open"), (NOW - 5, "seen")]}]
    items = [{"k": 1, "item": "x", "added": NOW - 10, "done": None, "category": "tools"}]
    pits = [{"added": NOW - 10, "done": NOW - 1, "category": "quest"},
            {"added": NOW - 10, "done": None, "category": "quest"}]
    c = P.curve(NOW, NOW, faults, items, pile_its=pits, roles={"faults": "place", "tail": "chain"})[-1]
    assert c["by"]["place"] == {"scope": 2, "done": 1, "fixed": 0}
    assert c["by"]["quest"] == {"scope": 2, "done": 1, "fixed": 0}
    assert "chain" not in c["by"]   # the last steps of the whole job: their own row on the page
    for k in ("scope", "done", "fixed"):
        assert c[k] == sum(b[k] for b in c["by"].values())






def test_categories_for_the_filter_come_from_the_data():
    pile = {"categories": [{"id": "place", "label": "Place work"}], "faults": "place", "tail": "chain"}
    cs = P.categories(pile, [{"category": "tools"}], [{"category": "newcat"}])
    assert [c["id"] for c in cs] == ["place", "chain", "tools", "newcat"]


def test_page_data_lists_place_and_quest_films(tmp_path, monkeypatch):
    from tools.ingame import walkfilm
    monkeypatch.setattr(walkfilm, "copy_latest", lambda out, films=None: {
        "ashgate": {"file": "ashgate.mp4", "parts": 1, "quest": None, "starts_in": None, "made": "m", "secs": 5},
        "quest-mn01": {"file": "quest-mn01.mp4", "parts": 2, "quest": "mn01", "starts_in": "ashgate", "made": "m", "secs": 9}})
    monkeypatch.setattr(walkfilm, "quest_title", lambda c: "A Name for the Marsh")
    got = {f["place"]: f for f in P.walk_films(tmp_path / "film", tmp_path)}
    assert got["ashgate"]["group"] == "place" and got["quest-mn01"]["group"] == "quest"
    assert got["quest-mn01"]["name"] == "A Name for the Marsh" and got["quest-mn01"]["parts"] == 2
    assert got["quest-mn01"]["file"] == "film/quest-mn01.mp4"
    assert "Quest walks" in P.PAGE.read_text()


def test_a_look_at_work_made_counts_fixed_and_the_owners_act_is_no_item(tmp_path):
    """A quest's walk is fixed and ready to check once its other steps are done and no fault of its walk is open; an
    ask's look steps once it is landed; the owner's confirmation is never an item; whatever owes a fix is the gap."""
    pile = _pile(tmp_path, [{"category": "quest", "each": ["MN04", "MN05"], "steps": [
        {"id": "quest:{x}:built", "what": "{x} made"},
        {"id": "quest:{x}:walked", "what": "{x} walked", "check": True, "faults": {"quest": "{x}"}},
        {"id": "quest:{x}:confirmed", "what": "{x} confirmed", "owner": True}]}])
    assert [i["id"] for i in pile["items"]] == ["quest:MN04:built", "quest:MN04:walked",
                                                "quest:MN05:built", "quest:MN05:walked"]
    t = NOW
    done = {"quest:MN04:built": t - 50, "quest:MN05:built": t - 50}
    pits = [{**i, "added": t - 100, "done": done.get(i["id"])} for i in pile["items"]]
    pits += [{"id": f"ask:a:{s}", "what": f"a {s}", "category": "ask", "added": t - 100, "check": s != "landed",
              "needs": ["ask:a:landed"] if s != "landed" else [], "faults": {},
              "done": t - 40 if s == "landed" else None} for s in ("landed", "deployed", "seen")]
    pits += [{"id": f"ask:b:{s}", "what": f"b {s}", "category": "ask", "added": t - 100, "check": s != "landed",
              "needs": ["ask:b:landed"] if s != "landed" else [], "faults": {}, "done": None}
             for s in ("landed", "seen")]
    faults = [{"place": "pl", "id": "F001", "what": "w", "quest": "MN05", "events": [(t - 30, "open")]},
              {"place": "pl", "id": "F002", "what": "c", "owner_item": "118.7", "events": [(t - 30, "cured")]}]
    items = [{"k": 7, "item": "seven", "added": t - 100, "done": None, "state": "doing", "commit": "",
              "category": "place"},
             {"k": 8, "item": "eight", "added": t - 100, "done": None, "state": "doing", "commit": "", "category": "place"}]
    c = P.curve(t, t, faults, items, pile_its=pits, roles={"faults": "place", "tail": "chain"})[-1]
    # fixed: MN04 walked, ask a deployed and seen, item 7 (its row F002 cured is a check of it, no card of its own)
    assert c["by"]["quest"]["fixed"] == 1 and c["by"]["ask"]["fixed"] == 2 and c["by"]["place"]["fixed"] == 1
    owed = sorted(g["id"] for g in P.gap(t, faults, items, pits) if g["category"] != "chain")
    assert owed == ["ask:b:landed", "ask:b:seen", "fault:pl:F001", "item:118.8"]   # MN05: its walk's fault open, being worked on
    cards = [x for x in P.board(t, faults, items, pits, []) if x["category"] != "chain"]
    assert len(cards) == c["scope"] and sum(x["state"] == "queued" for x in cards) == c["fixed"]
    assert sum(x["state"] == "done" for x in cards) == c["done"]
    # the fault of MN05's walk cured: its walk is ready to check
    faults[0]["events"].append((t - 1, "cured"))
    assert P.pile_fixed(pits[3], t, {i["id"]: i["done"] for i in pits}, faults)


def test_owner_items_merged_or_dropped_leave_the_count_and_a_landed_fix_is_fixed(tmp_path):
    """An owner item merged into another, or dropped on his later words, is no work of its own; one `doing` with the
    commit of a landed fix is fixed and ready to check, not in the gap."""
    (tmp_path / "docs").mkdir()
    rows = [{"kind": "item", "issue": P.ISSUE, "k": 1, "item": "doors", "state": "doing", "commit": "abc"},
            {"kind": "item", "issue": P.ISSUE, "k": 2, "item": "doors again", "state": "merged", "into": 1},
            {"kind": "item", "issue": P.ISSUE, "k": 3, "item": "spiral", "state": "dropped", "note": "his words"},
            {"kind": "item", "issue": P.ISSUE, "k": 4, "item": "wildlife", "state": "doing", "commit": ""}]
    (tmp_path / "docs" / "owner-items.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    items = P.load_items(tmp_path)
    assert [i["k"] for i in items] == [1, 4]
    gap = [g["id"] for g in P.gap(NOW, [], [{**i, "added": NOW - 10} for i in items], [])]
    assert "item:118.1" not in gap and "item:118.4" in gap


def _iso(t):
    return P.iso(t)


def test_the_board_moves_a_card_from_not_started_to_doing_to_queued_and_back_when_reopened():
    """A card is doing while an agent's start mark is newer than its last change; a fix made moves it to queued and
    clears the mark; a reopening sends it back, marked reopened, to the lane that last worked it (2026-12-09)."""
    t = NOW
    pits = [{"id": f"ask:a:{s}", "what": s, "category": "ask", "added": t - 100, "check": s != "landed",
             "needs": ["ask:a:landed"] if s != "landed" else [], "faults": {}, "done": None, "card": "ask:a",
             "title": "A thing he asked for", "where": "your ask"} for s in ("landed", "seen")]
    row = {"place": "pl", "id": "F001", "what": "A door hangs in the air. (inspector reading 2, out)",
           "log": [], "events": [(t - 90, "open")]}
    state = lambda cid, marks, faults=(row,): next(c for c in P.board(t, list(faults), [], pits, marks) if c["id"] == cid)
    assert state("ask:a", [])["state"] == "not started"
    marks = [{"item": "ask:a", "state": "start", "by": "the opening agent", "at": _iso(t - 50)},
             {"item": "fault:pl:F001", "state": "start", "by": "helper", "at": _iso(t - 50)}]
    c = state("ask:a", marks)
    assert c["state"] == "doing" and c["line"] == "with the opening agent"
    f = state("fault:pl:F001", marks)
    assert f["state"] == "doing" and f["title"] == "A door hangs in the air"
    pits[0]["done"] = t - 20                                  # the fix landed: queued, the mark spent
    marks.append({"item": "ask:a:landed", "state": "done", "evidence": "abc1234", "at": _iso(t - 20)})
    assert state("ask:a", marks)["state"] == "queued"
    pits[0]["done"] = None                                    # reopened with --redo: back to the lane that last had it
    marks.append({"item": "ask:a:landed", "state": "open", "evidence": "reopened: did not hold", "at": _iso(t - 10)})
    c = state("ask:a", marks)
    assert c["state"] == "doing" and c["reopened"] and "the opening agent" in c["line"]
    marks.append({"item": "ask:a", "state": "start", "by": "the opening agent", "at": _iso(t - 5)})
    assert state("ask:a", marks)["state"] == "doing"
    row["events"].append((t - 40, "cured"))                    # the fault's fix made after the mark
    assert state("fault:pl:F001", marks)["state"] == "queued"
    row["events"].append((t - 30, "reopened"))
    f = state("fault:pl:F001", marks)
    assert f["state"] == "doing" and f["reopened"] and "helper" in f["line"]
    row["events"].append((t - 30, "seen"))
    row["log"] = [{"state": "seen", "still": 9327, "at": _iso(t - 30)}]
    assert state("fault:pl:F001", marks)["line"] == "seen fixed in the game, still 9327"


def test_a_done_card_says_where_it_was_seen():
    assert P.seen_line("Reed-Sill: no Jarl (stills 9162-9169) on main 0354a4cf0") == \
        "seen right in the game, stills 9162-9169"
    assert P.seen_line("Okeeh 9075, Dralin 9113 on main, film outpost-m13-m65-3") == \
        "seen right in the game, film outpost-m13-m65-3"
    assert P.seen_line("plugin.sh rc 0") == "done"


def test_cards_whose_fix_is_on_the_play_machine_wait_for_their_walk_and_are_checked_only_while_a_session_is_live():
    """2026-12-08: 23 cards read "being checked" with the play machine off. A cure on the play machine waits for its
    walk like the rest (said on the card); it is being checked only while a walk session is live."""
    rows = [{"place": "pl", "id": f, "what": "w", "log": [], "events": [(NOW - 50, s)]}
            for f, s in (("F001", "cured"), ("F002", "seen"), ("F003", "cured"))]
    on = lambda kind, x, t=None: kind == "fault" and x["id"] == "F001"   # noqa: E731
    cards = {c["id"]: c for c in P.board(NOW, rows, [], [], [], machine=on)}
    assert cards["fault:pl:F001"]["state"] == "queued" and cards["fault:pl:F001"]["line"] == P.ON_MACHINE
    assert cards["fault:pl:F002"]["state"] == "done" and cards["fault:pl:F003"]["state"] == "queued"
    assert sum(c["state"] == "checking" for c in cards.values()) == 0          # the machine off, no session: none
    n = P.counts([{**c, "column": P.column(c)} for c in cards.values()])
    assert (n["waiting_update"], n["on_machine"], n["checking"]) == (1, 1, 0)
    cards = {c["id"]: c for c in P.board(NOW, rows, [], [], [], machine=on, recording=True)}
    assert cards["fault:pl:F001"]["line"] == "being looked at in the game now"
    assert P.counts([{**c, "column": P.column(c)} for c in cards.values()])["checking"] == 1


def test_the_play_machine_holds_a_fix_by_its_commit_or_its_deployed_step(tmp_path):
    deploys, rec, stills, seals = (tmp_path / n for n in ("deploys.jsonl", "play-machine.json", "stills", "seals"))
    where = dict(record=rec, stills=stills, seals=seals)
    assert P.play_machine(deploys, **where) is None
    deploys.write_text(json.dumps({"at": P.iso(NOW - 100), "commit": "abc"}) + "\n")
    m = P.play_machine(deploys, **where)
    assert m == {"commit": "abc", "at": NOW - 100}
    # the game files the latest still was taken on win over an older places copy: its stamp matched to a checked set
    (seals / "k1").mkdir(parents=True)
    (seals / "k1" / "verdicts.json").write_text(json.dumps({"commit": "def", "game_files": "93b8bf488893da63"}))
    stills.mkdir()
    (stills / "11000-q.json").write_text(json.dumps({"stamp": {"plugin": "93b8bf488893da63" + "0" * 48}}))
    os.utime(stills / "11000-q.json", (NOW - 50, NOW - 50))
    assert P.play_machine(deploys, **where)["commit"] == "def"
    rec.write_text(json.dumps({"commit": "ghi", "at": P.iso(NOW + 10 ** 9)}))   # the update's own record, newest
    assert P.play_machine(deploys, **where)["commit"] == "ghi"
    test = P.machine_holds(m)
    steps = [{"id": "ask:x:landed", "done": NOW - 500}, {"id": "ask:x:deployed", "done": NOW - 150}]
    assert test("pile", steps, NOW - 500) and not test("pile", [{**steps[0]}, {"id": "ask:x:deployed", "done": None}])
    assert not test("pile", steps, NOW - 120)          # a fix made after the update that marked it
    assert test("pile", [{"id": "talk:p:built", "done": NOW - 500}], NOW - 500)   # no deployed step: by its time
    assert not test("pile", [{"id": "talk:p:built", "done": NOW}], NOW)
    # a walk the lead asks for (a seen step alone): nothing to update, on the walk list at once (walk 7, 2026-12-12)
    assert test("pile", [{"id": "ask:final-walk-mn01:seen", "check": True, "done": None}], None)
    assert not P.machine_holds(None)("fault", {})


def test_a_card_judged_not_right_is_being_worked_on_until_a_new_fix_and_on_the_machine_only_with_it():
    """A card whose walk reopened it (or whose walk's fault row is open) is being worked on until a fix made after that
    verdict is in the shared copy; it is on the play machine only once an update made after that fix marked it."""
    steps = [{"id": "ask:c:landed", "card": "ask:c", "done": NOW - 900, "added": NOW - 1000, "category": "ask"},
             {"id": "ask:c:deployed", "card": "ask:c", "done": NOW - 800, "check": True, "added": NOW - 1000,
              "needs": ["ask:c:landed"], "category": "ask"},
             {"id": "ask:c:seen", "card": "ask:c", "done": None, "check": True, "added": NOW - 1000,
              "needs": ["ask:c:landed"], "category": "ask"}]
    marks = [{"item": "ask:c:seen", "state": "done", "evidence": "session", "at": P.iso(NOW - 600)},
             {"item": "ask:c:seen", "state": "open", "evidence": "reopened: still 11069: gaps beside the door",
              "at": P.iso(NOW - 590)}]
    on = P.machine_holds({"commit": "x", "at": NOW})
    c = next(x for x in P.board(NOW, [], [], steps, marks, machine=on) if x["id"] == "ask:c")
    assert c["state"] == "doing" and "gaps beside the door" in c["line"]
    steps[0] = {**steps[0], "done": NOW - 300}                  # the fix made again after the verdict
    c = next(x for x in P.board(NOW, [], [], steps, marks, machine=on) if x["id"] == "ask:c")
    assert c["state"] == "queued"                                # not yet on the machine: its update came before
    steps[1] = {**steps[1], "done": NOW - 200}                  # the next full update
    c = next(x for x in P.board(NOW, [], [], steps, marks, machine=on) if x["id"] == "ask:c")
    assert c["state"] == "queued" and c["line"] == P.ON_MACHINE     # on the machine, no session live: waits for its walk


def test_a_board_refresh_writes_the_board_alone_and_no_history_row(tmp_path, monkeypatch):
    hist = tmp_path / "history.jsonl"
    monkeypatch.setattr(P, "HISTORY", hist)
    monkeypatch.setattr(P, "state", lambda now: {"as_of": P.iso(now), "cards": [], "headline": "h"})
    monkeypatch.setattr(P, "compute", lambda now: (_ for _ in ()).throw(AssertionError("the whole projection ran")))
    monkeypatch.setattr(P, "write_places", lambda out: ((out / P.PLACES_FILE).write_text("{}")))
    assert P.main(["--board-only", "--out", str(tmp_path / "out")]) == 0
    assert not hist.exists() and json.loads((tmp_path / "out" / "board.json").read_text())["headline"] == "h"
    files = json.loads((tmp_path / "out" / "pp-board.json").read_text())
    assert [f["as"] for f in files] == ["board.json", "place-progress.json"]
    assert all(p["as"] not in ("pp-board.json", ".page-build") for b in P.batches(tmp_path / "out") for p in b)


def test_an_owner_item_whose_fault_rows_are_all_seen_waits_for_no_look():
    rows = [{"place": "o", "id": "F015", "what": "w", "owner_item": "118.61", "log": [],
             "events": [(NOW - 90, "cured"), (NOW - 50, "seen")]}]
    items = [{"k": 61, "item": "paths dressed", "added": NOW - 100, "done": None, "state": "doing", "commit": "abc",
              "category": "place"}]
    c = next(x for x in P.board(NOW, rows, items, [], [], machine=lambda *a: True) if x["id"] == "item:118.61")
    assert c["state"] == "done" and "confirmed on its issue at the close" in c["line"]


def test_session_lines_read_only_the_sessions_own_rows():
    now = P.ts("2026-12-16T12:00:00Z")
    c = {"done": 3, "waiting": 12, "doing": 1, "not_started": 2}
    row = lambda h, sid, done: {"at": P.iso(now - h * 3600), "session_id": sid,
                                "session": {"done": done, "waiting": 8, "doing": 2, "not_started": 4}}
    hist = [row(2, "128", 1), row(4, "128", 0), row(2, "129", 5), {"at": P.iso(now - 4 * 3600), "session": c}]
    out = P.session_line_report(c, hist, "129", now)
    assert out[0] == "lines now: done 3, fixed and waiting for its walk 12, still to fix 3, known 18"
    assert out[1].startswith("lines 2 hours back: done 5, fixed and waiting for its walk 8, still to fix 6")
    assert out[2] == "lines 4 hours back: not known"       # before the session's first row
    old = P.session_line_report(c, hist, "128", now)         # a row with no id is the first session's
    assert old[1].startswith("lines 2 hours back: done 1") and old[2].startswith("lines 4 hours back: done 3")


def test_new_session_freezes_the_old_and_starts_fresh(tmp_path, monkeypatch):
    f = tmp_path / "projection-sessions.json"
    monkeypatch.setattr(P, "compute", lambda now: {"tabs": [{"key": "now", "label": "x"}]})
    n = P.new_session("129", P.ts("2026-12-17T00:00:00Z"), path=f)
    d = json.loads(f.read_text())
    assert d["current"] == n and n["cards"] == ["ask:i129-"] and n["issue"] == 129
    assert d["past"][0]["id"] == "128" and d["past"][0]["end"] == "2026-12-17T00:00:00Z"
    assert json.loads((tmp_path / "projection-session-128.json").read_text())["frozen"] == "2026-12-17T00:00:00Z"
    assert P.load_sessions(f)["current"]["id"] == "129"


def test_board_counts_split_by_state_with_the_chain_apart_and_fixed_the_sum():
    cards = [{"category": "place", "state": s, "line": ln} for s, ln in
             [("not started", ""), ("doing", ""), ("queued", ""), ("queued", P.ON_MACHINE),
              ("checking", "being looked at"), ("done", ""), ("done", "")]]
    cards += [{"category": "chain", "state": "not started", "line": ""}]
    b = P.board_counts(cards)
    assert (b["not_started"], b["doing"], b["waiting_update"], b["on_machine"], b["checking_now"], b["done"]) \
        == (1, 1, 1, 1, 1, 2)
    assert b["fixed"] == 3 + 2 and b["chain"] == {"open": 1, "done": 0}
    assert "on_machine" not in P.board_counts(cards, split=False)


def _same_count(faults, items, pits, marks, t):
    c = P.curve(t, t, faults, items, pile_its=pits, marks=marks)[-1]
    cards = P.board(t, faults, items, pits, list(marks))
    work = [k for k in cards if k["category"] != "chain"]
    n = lambda *st: sum(k["state"] in st for k in work)   # noqa: E731
    assert (c["scope"], c["done"], c["fixed"]) == (len(work), n("done"), n("queued", "checking"))
    b = P.board_counts(cards)
    assert b["fixed"] + b["not_started"] + b["doing"] == c["scope"]


def test_the_chart_point_equals_the_boards_columns_on_a_fixture():
    faults = [{"place": "p", "id": "F1", "events": [(NOW - 10, "open")]},
              {"place": "p", "id": "F2", "events": [(NOW - 10, "open"), (NOW - 8, "cured")]},
              {"place": "p", "id": "F3", "events": [(NOW - 10, "open"), (NOW - 5, "seen")]}]
    items = [{"k": 1, "item": "x", "added": NOW - 10, "done": None, "category": "tools"},
             {"k": 2, "item": "y", "added": NOW - 10, "done": NOW - 2, "category": "tools"}]
    pits = [{"id": "a", "added": NOW - 10, "done": NOW - 1, "category": "quest"},
            {"id": "b", "added": NOW - 10, "done": None, "category": "quest"}]
    _same_count(faults, items, pits, [], NOW)


def test_the_chart_point_equals_the_boards_columns_on_the_live_ledgers():
    inp = P.board_inputs(P.ROOT)
    if not inp:
        pytest.skip("no work-status ledger")
    last = max(P.ts(r["at"]) for r in inp["marks"])
    for t in (inp["first"] + 3600, inp["first"] + 86400, last):
        _same_count(inp["faults"], inp["items"], inp["pits"], inp["marks"], t)


def test_a_card_reopened_by_a_walk_and_cured_again_is_fixed_and_waiting():
    """2026-12-08 at b221b130f: ask:guards-no-jarl, landed 12-06, seen 12-07, reopened by a walk 12-07, cured again
    and its landed step marked done 12-08, stayed "being worked on": only the step's first done time was read."""
    t = NOW
    pits = [{"id": f"ask:g:{s}", "what": s, "category": "ask", "added": t - 500, "check": s != "landed",
             "needs": ["ask:g:landed"] if s != "landed" else [], "faults": {}, "card": "ask:g", "title": "Guards",
             "where": "your ask", "done": {"landed": t - 400, "deployed": t - 300, "seen": None}[s]}
            for s in ("landed", "deployed", "seen")]
    marks = [{"item": "ask:g:landed", "state": "done", "evidence": "a", "at": _iso(t - 400)},
             {"item": "ask:g:deployed", "state": "done", "evidence": "b", "at": _iso(t - 300)},
             {"item": "ask:g:seen", "state": "done", "evidence": "c", "at": _iso(t - 200)},
             {"item": "ask:g:seen", "state": "open", "evidence": "reopened: the walk heard the old line", "at": _iso(t - 100)}]
    card = lambda: next(c for c in P.board(t, [], [], pits, marks) if c["id"] == "ask:g")   # noqa: E731
    assert card()["state"] == "doing"
    marks.append({"item": "ask:g:landed", "state": "done", "evidence": "5fe25bd47", "at": _iso(t - 10)})
    assert card()["state"] == "queued"


def test_a_walk_row_that_is_only_a_look_waits_for_its_walk_and_is_never_still_to_fix():
    """2026-12-08: fault:helstrom:F065 and fault:jal-veesa:F049, rows whose one step is the game session's look, showed
    as not started, so the walk's condition (nothing left to fix but the last steps) could never be met."""
    look = {"place": "pl", "id": "F065", "what": "read whether the mark shows", "look": True, "log": [],
            "events": [(NOW - 50, "open")]}
    fix = {"place": "pl", "id": "F066", "what": "a door sunk", "log": [], "events": [(NOW - 50, "open")]}
    cards = {c["id"]: c for c in P.board(NOW, [look, fix], [], [], [])}
    assert cards["fault:pl:F065"]["state"] == "queued" and "waits for its walk" in cards["fault:pl:F065"]["line"]
    assert cards["fault:pl:F066"]["state"] == "not started"
    # an agent who takes it after all (something to fix was found): being worked on
    marks = [{"item": "fault:pl:F065", "state": "start", "by": "a", "at": _iso(NOW - 10)}]
    assert {c["id"]: c for c in P.board(NOW, [look], [], [], marks)}["fault:pl:F065"]["state"] == "doing"


def test_an_items_fix_marked_after_its_rows_were_opened_moves_it_to_waiting(monkeypatch):
    """2026-12-08 at cd334b5a6: item:118.31's `Cures:` landing gave it its commit, yet it read "being worked on": with
    fault rows of its own, only the rows were read and the item's recorded fix never."""
    rows = [{"place": "pl", "id": "F001", "what": "w", "owner_item": "118.31", "log": [], "events": [(NOW - 500, "open")]}]
    items = [{"k": 31, "item": "studio and game differ", "added": NOW - 900, "done": None, "state": "doing",
              "commit": "abc1234", "category": "place"}]
    monkeypatch.setattr(P, "commit_time", lambda sha: NOW - 100)
    cards = {c["id"]: c for c in P.board(NOW, rows, items, [], [])}
    assert cards["item:118.31"]["state"] == "queued"
    monkeypatch.setattr(P, "commit_time", lambda sha: NOW - 900)   # a fix before its rows were opened is no fix of them
    assert {c["id"]: c for c in P.board(NOW, rows, items, [], [])}["item:118.31"]["state"] != "queued"


def test_an_item_the_walk_reopened_after_its_fix_counts_as_being_fixed(monkeypatch, tmp_path):
    """2026-12-10: item:118.8 and item:118.43 read "being looked at in the game" though the walk had reopened both and
    their fixes were in hand; still to fix read 1 with five things being fixed."""
    j = tmp_path / "judged.jsonl"
    at = lambda s: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(NOW - s))   # noqa: E731
    j.write_text(json.dumps({"at": at(200), "card": "item:118.8", "verdict": "reopen", "what": "one way in of nine"}) + "\n")
    v = P.walk_verdicts(j)
    items = [{"k": 8, "item": "no wildlife", "added": NOW - 900, "done": None, "state": "doing", "commit": "abc1234",
              "category": "place", "verdicts": v[8]}]
    monkeypatch.setattr(P, "commit_time", lambda sha: NOW - 500)   # the fix before the reopening
    marks = [{"item": "item:118.8", "state": "start", "by": "the wildlife agent", "evidence": "x", "at": at(100)}]
    card = {c["id"]: c for c in P.board(NOW, [], items, [], marks)}["item:118.8"]
    assert card["state"] == "doing" and card["reopened"]
    monkeypatch.setattr(P, "commit_time", lambda sha: NOW - 50)    # a new fix after it: waits for its walk again
    assert {c["id"]: c for c in P.board(NOW, [], items, [], marks)}["item:118.8"]["state"] == "queued"
    # with fault rows of its own, all cured before the reopening: still being fixed
    monkeypatch.setattr(P, "commit_time", lambda sha: NOW - 500)
    rows = [{"place": "pl", "id": "F001", "what": "w", "owner_item": "118.8", "log": [],
             "events": [(NOW - 800, "open"), (NOW - 600, "cured")]}]
    assert {c["id"]: c for c in P.board(NOW, rows, items, [], marks)}["item:118.8"]["state"] == "doing"
    rows[0]["events"].append((NOW - 50, "cured"))   # a row cured after the reopening: its fix
    assert {c["id"]: c for c in P.board(NOW, rows, items, [], marks)}["item:118.8"]["state"] == "queued"


def test_an_item_the_walk_saw_right_after_its_fix_is_done(monkeypatch, tmp_path):
    """2026-12-10: item:118.10 had the walk's 'seen' (07:37) yet read 'on the play machine; waits for its walk'."""
    j = tmp_path / "judged.jsonl"
    at = lambda s: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(NOW - s))   # noqa: E731
    j.write_text(json.dumps({"at": at(100), "card": "item:118.10", "verdict": "seen"}) + "\n")
    items = [{"k": 10, "item": "x", "added": NOW - 900, "done": None, "state": "doing", "commit": "abc1234",
              "category": "place", "verdicts": P.walk_verdicts(j)[10]}]
    monkeypatch.setattr(P, "commit_time", lambda sha: NOW - 500)
    assert {c["id"]: c for c in P.board(NOW, [], items, [], [])}["item:118.10"]["state"] == "done"
    monkeypatch.setattr(P, "commit_time", lambda sha: NOW - 50)    # a fix after the look: waits for its walk again
    assert {c["id"]: c for c in P.board(NOW, [], items, [], [])}["item:118.10"]["state"] != "done"


def test_the_showcase_plays_its_parts_as_one_film_and_saves_them_as_one_file():
    page = P.PAGE.read_text()
    assert 'id="showcase"' in page and "MediaSource" in page and 'filename:"argonia-showcase.mp4"' in page
    assert "new Blob(bufs" in page
    assert 'd["showcase"] = showcase_film(out / "film")' in (Path(P.__file__)).read_text()


def test_no_time_left_on_the_page_and_two_tabs():
    page = P.PAGE.read_text()
    for gone in ("no finish", "coming down as it should", "time left is made of", "calibrated", "bottom_up"):
        assert gone not in page
    src = Path(P.__file__).read_text()
    assert "Last week's work" in src and "This session" in src   # the tabs' labels come with their data (P.tab)


def test_a_proven_shape_card_on_the_play_machine_is_done_and_a_new_shape_waits():
    marks = [{"item": "ask:a", "state": "proven", "by": "place-doors", "at": "2026-12-15T10:00:00Z"}]
    cards = [{"id": "ask:a", "state": "queued", "line": P.ON_MACHINE}, {"id": "ask:b", "state": "queued", "line": P.ON_MACHINE},
             {"id": "ask:a2", "state": "queued", "line": "fixed"}]
    out = {c["id"]: c for c in P.proven_done(cards, marks)}
    assert out["ask:a"]["state"] == "done" and "place-doors" in out["ask:a"]["line"]
    assert out["ask:b"]["state"] == "queued"


def test_the_session_tab_counts_only_its_issues_cards_in_four_columns():
    pre = P.SESSION_CARDS[0]   # the current session's cards, whichever session docs/projection-sessions.json holds
    st = {"cards": [{"id": f"{pre}1", "column": "done"}, {"id": f"{pre}2", "column": "on_machine"},
                    {"id": f"{pre}3", "column": "fixing"}, {"id": f"{pre}4", "column": "not_started"},
                    {"id": "ask:other", "column": "done"}]}
    v = P.session_view(P.SESSION_START + 3600, st, [{"at": P.iso(P.SESSION_START - 60), "session": {"done": 9}}])
    assert v["counts"] == {"done": 1, "waiting": 1, "doing": 1, "not_started": 1}
    assert len(v["line"]) == 1   # rows before the session start are last week's


def test_an_ask_given_in_chat_during_a_session_counts_in_that_session():
    now = P.SESSION_START + 3600
    item = lambda slug, added: {"id": f"ask:{slug}:landed", "card": f"ask:{slug}", "what": slug, "title": slug,
                                "category": "ask", "added": added, "done": None, "check": False, "needs": []}
    pits = [item("chat-x", now - 60), item("chat-old", P.SESSION_START - 60), item(P.PAST_CARDS[0][4:] + "9", now - 60)]
    cards = {c["id"]: c for c in P.board(now, [], [], pits, [])}
    assert [k for k, c in cards.items() if P.in_session(c)] == ["ask:chat-x"]
    assert "c.session" in P.PAGE.read_text()   # the page's live tab reads the same flag


def test_every_tab_has_one_shape_and_the_page_one_tab_template():
    """Each session's tab is drawn by the page's one template from the one shape (owner, #128, 2026-12-15: "the tabs
    should have exactly the same structure"): two tabs' keys and the sections the template draws cannot differ."""
    import re
    st = {"as_of": "2026-12-15T12:00:00Z", "columns": [], "headline": "h. w", "walk": {}, "cards": [], "last_steps": []}
    pts = [{"t": "2026-12-15T10:00:00Z", "scope": 1, "done": 0, "fixed": 1, "by": {}}]
    a = P.tab("now", "This session", 128, P.ts("2026-12-15T00:00:00Z"), P.ts("2026-12-15T12:00:00Z"), pts, [], None,
              st, card_prefix="ask:i128-")
    b = P.tab("week", "Last week's work", 118, P.ts("2026-12-02T00:00:00Z"), P.ts("2026-12-14T00:00:00Z"), pts, [],
              {"seen": 1, "reopened": 0, "regression": 0}, st)
    assert tuple(a) == tuple(b) == P.TAB_KEYS and set(a["state"]) == set(b["state"]) and set(a["curve"][0]) == set(b["curve"][0])
    page = P.PAGE.read_text()
    assert re.findall(r'data-sec="(\w+)"', page) == ["tiles", "progress", "board"]   # drawn once, inside tabPanel
    assert page.count("function tabPanel(") == 1 and 'role="tabpanel" id="p-' not in page.split("<script>")[0]


def test_a_page_run_goes_to_the_projects_python_and_a_count_stays(tmp_path):
    import projection as P
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin/python").write_text("")
    assert P.venv_to_run(["--out", "d"], "/usr", tmp_path) == tmp_path / "bin/python"
    assert P.venv_to_run(["--dry-run"], "/usr", tmp_path) is None and P.venv_to_run(["--out=d"], str(tmp_path), tmp_path) is None


def test_a_stills_note_is_read_once_and_a_new_one_joins_what_was_kept(tmp_path):
    for n, t in (("1-a.json", "2026-12-20T10:00:00Z"), ("2-b.json", None)):
        (tmp_path / n).write_text(json.dumps({"taken": t}))
    assert P.load_stills(tmp_path) == [P.ts("2026-12-20T10:00:00Z")]
    (tmp_path / "1-a.json").write_text("not read again")
    (tmp_path / "3-c.json").write_text(json.dumps({"taken": "2026-12-20T09:00:00Z"}))
    (tmp_path / "4-d.json").write_text("{half written")
    assert P.load_stills(tmp_path) == [P.ts("2026-12-20T09:00:00Z"), P.ts("2026-12-20T10:00:00Z")]
    assert "4-d.json" not in json.loads((tmp_path / P.KEPT_STILLS).read_text())
