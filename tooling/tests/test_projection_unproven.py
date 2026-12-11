"""A card whose last change is in and only the walk can judge reads "fixed, unproven", never "being fixed": three
cards read being fixed with no fix owed (2026-12-09) and held back the "a full update is ready" wake."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import projection as P  # noqa: E402

T = P.ts("2026-12-09T12:00:00Z")


def card(cid, state="doing"):
    return {"id": cid, "state": state, "line": "being fixed", "category": "place", "reopened": True}


def h(n):
    return T + n * 3600


def test_an_open_landing_after_the_reopening_is_fixed_unproven():
    c = card("ask:door-depth")
    marks = [{"item": "ask:door-depth:seen", "state": "open", "evidence": "reopened: in the game", "at": "2026-12-09T09:00:00Z"}]
    # the Open landing names the card's row; the row's card is the ask (alias)
    lands = {"fault:helstrom:F057": [(h(4), "Open", "until the walk sees the doorways")]}
    out = P.unproven(h(5), [c], marks, [], {"fault:helstrom:F057": "ask:door-depth"}, lands)
    assert out[0]["state"] == "queued" and out[0]["unproven"] and "until the walk sees" in out[0]["line"]
    assert P.column(out[0]) == "waiting_update"


def test_a_reopening_after_the_landing_keeps_it_being_fixed():
    marks = [{"item": "ask:door-depth:seen", "state": "open", "evidence": "reopened", "at": "2026-12-09T18:00:00Z"}]
    lands = {"ask:door-depth": [(h(4), "Open", "x")]}
    assert P.unproven(h(7), [card("ask:door-depth")], marks, [], {}, lands)[0]["state"] == "doing"


def test_a_lane_taking_it_up_after_the_landing_keeps_it_being_fixed():
    marks = [{"item": "ask:door-depth", "state": "start", "by": "door agent", "evidence": "door agent", "at": "2026-12-09T17:00:00Z"}]
    lands = {"ask:door-depth": [(h(4), "Open", "x")]}
    assert P.unproven(h(7), [card("ask:door-depth")], marks, [], {}, lands)[0]["state"] == "doing"
    # the start row the landing itself writes for an Open card is no lane taking it up
    marks[0]["evidence"] = "named in a commit of lane/x"
    assert P.unproven(h(7), [card("ask:door-depth")], marks, [], {}, lands)[0]["state"] == "queued"


def test_a_cure_landing_of_an_item_after_its_rows_reopened_is_fixed_unproven():
    rows = [{"place": "helstrom", "id": "F077", "owner_item": "118.31", "events": [(h(-2), "reopened")]}]
    lands = {"item:118.31": [(h(4), "Cures", "4c0ffee00")]}
    out = P.unproven(h(5), [card("item:118.31")], [], rows, {}, lands)
    assert out[0]["state"] == "queued"
    rows[0]["events"].append((h(4.5), "reopened"))
    assert P.unproven(h(5), [card("item:118.31")], [], rows, {}, lands)[0]["state"] == "doing"


def test_a_card_its_owner_marks_to_judge_next_walk_is_fixed_unproven():
    marks = [{"item": "ask:captive", "state": "judge", "evidence": "needs a clean reading at the next walk's start",
              "at": "2026-12-09T15:00:00Z"},
             {"item": "ask:captive:seen", "state": "open", "evidence": "reopened", "at": "2026-12-09T14:51:50Z"}]
    out = P.unproven(h(5), [card("ask:captive")], marks, [], {}, {})
    assert out[0]["state"] == "queued" and "clean reading" in out[0]["line"]
    # never a card with no landing and no mark
    assert P.unproven(h(5), [card("ask:other")], marks, [], {}, {})[0]["state"] == "doing"


def test_landings_read_cures_and_open_lines():
    import subprocess
    got = P.landings(P.ROOT, days=60)
    assert isinstance(got, dict)
    assert subprocess.run(["git", "-C", str(P.ROOT), "rev-parse", "HEAD"], capture_output=True).returncode == 0


def test_the_judge_verb_needs_its_why():
    import pytest
    import work_status as W
    with pytest.raises(SystemExit):
        W.main(["judge", "ask:captive-and-regard"])


def test_a_card_waiting_on_the_walk_is_on_the_machine_once_its_change_is_in_the_copy():
    """After a whole update every card whose newest fix is in the copied commit is on the machine (2026-12-09: six
    read "waits for the next update" after an update at a0ee843d1 that held them)."""
    c = card("ask:door-depth")
    lands = {"ask:door-depth": [(h(4), "Open", "until the walk sees it", "abc1234")]}
    on = lambda kind, x, t=None: kind == "commit" and x == "abc1234"   # noqa: E731
    out = P.unproven(h(5), [c], [], [], {}, lands, on)[0]
    assert P.column(out) == "on_machine" and "unproven" in out["line"]
    judged = [{"item": "ask:captive", "state": "judge", "evidence": "a clean reading", "at": P.iso(h(3))}]
    at = lambda kind, x, t=None: kind == "time" and t <= h(4)   # noqa: E731
    assert P.column(P.unproven(h(5), [card("ask:captive")], judged, [], {}, {}, at)[0]) == "on_machine"
    assert P.column(P.unproven(h(5), [card("ask:captive")], judged, [], {}, {})[0]) == "waiting_update"


def test_a_card_whose_newest_fix_is_its_rows_cure_is_on_the_machine_and_a_lane_at_it_again_is_said():
    t = T
    pits = [{"id": f"ask:h:{s}", "what": s, "category": "ask", "added": t - 200, "check": s != "landed",
             "needs": ["ask:h:landed"] if s != "landed" else [], "faults": {"place": "pl"} if s == "landed" else {},
             "done": {"landed": t - 150, "deployed": t - 140}.get(s), "card": "ask:h", "title": "Hearings",
             "where": "your ask"} for s in ("landed", "deployed", "seen")]
    row = {"place": "pl", "id": "F072", "what": "a hearing never starts", "log": [],
           "events": [(t - 100, "open"), (t - 50, "cured")]}
    marks = [{"item": "ask:h:landed", "state": "done", "evidence": "abc1234", "at": P.iso(t - 150)},
             {"item": "ask:h:deployed", "state": "done", "evidence": "update", "at": P.iso(t - 140)}]
    held = lambda kind, x, at=None: kind == "fault" and at is not None and at <= t - 10   # noqa: E731
    c = next(x for x in P.board(t, [row], [], pits, marks, machine=held) if x["id"] == "ask:h")
    assert P.column(c) == "on_machine", c
    marks.append({"item": "ask:h", "state": "start", "by": "quest agent", "evidence": "a new ruling", "at": P.iso(t - 20)})
    c = next(x for x in P.board(t, [row], [], pits, marks, machine=held) if x["id"] == "ask:h")
    assert P.column(c) == "on_machine" and "also being changed for the next round by quest agent" in c["line"]


def test_a_walk_row_born_open_against_an_items_row_reopens_the_item():
    """2026-12-09: item 118.33 had its row seen (done); the film's finding F090 was added as a check of that row and the
    item read "not started, nobody has it yet" instead of reopened."""
    t = T
    item = {"k": 33, "item": "two unknown banners at the arrival", "added": t - 900, "done": None, "state": "doing",
            "commit": "", "category": "place"}
    seen = {"place": "helstrom", "id": "F051", "what": "banners", "owner_item": "118.33", "log": [],
            "events": [(t - 800, "open"), (t - 600, "cured"), (t - 500, "seen")]}
    c = next(x for x in P.board(t, [seen], [item], [], []) if x["id"] == "item:118.33")
    assert c["state"] == "done"
    child = {"place": "helstrom", "id": "F090", "what": "a flat black disc on a pole", "card": "fault:helstrom:F051",
             "origin": {"kind": "missed"}, "log": [], "events": [(t - 100, "open")]}
    c = next(x for x in P.board(t, [seen, child], [item], [], []) if x["id"] == "item:118.33")
    assert c["state"] != "done" and c["reopened"] and "F090" in c["line"]



def test_a_judge_mark_is_held_by_its_time_against_the_machines_commit(monkeypatch):
    """2026-12-09: `projection --gap` crashed on machine("time", None, t) (no steps to read)."""
    held = P.machine_holds({"commit": "abc", "at": h(4)})
    assert held("time", None, h(3)) is True and held("time", None, h(5)) is False


def test_a_walk_row_recorded_after_its_items_confirmation_keeps_the_item_off_done():
    """2026-12-11 08:47: walk 3 recorded F131, F132 and F134 against items 118.31 and 118.43, confirmed done before;
    the board read 'still to fix 2' without them, so 'a full update is ready' could fire with fixes unwritten."""
    t = T
    item = {"k": 31, "item": "studio and game mismatches", "added": t - 900, "done": t - 500, "state": "done",
            "commit": "", "category": "place"}
    c = next(x for x in P.board(t, [], [item], [], []) if x["id"] == "item:118.31")
    assert c["state"] == "done"
    row = {"place": "helstrom", "id": "F131", "what": "a mangrove's swap on the wrong shape", "card": "item:118.31",
           "log": [], "events": [(t - 100, "open")]}
    c = next(x for x in P.board(t, [row], [item], [], []) if x["id"] == "item:118.31")
    assert c["state"] != "done"


def test_an_open_landing_fixes_nothing_of_a_walk_row_still_open():
    """2026-12-11: an `Open` landing of item 118.43 (another row ruled no fault) read the item fixed while its row F132
    stood open and unfixed."""
    rows = [{"place": "helstrom", "id": "F132", "card": "item:118.43", "_parent": "item:118.43",
             "events": [(h(-2), "open")]}]
    lands = {"item:118.43": [(h(4), "Open", "F133 ruled no fault")]}
    assert P.unproven(h(5), [card("item:118.43")], [], rows, {}, lands)[0]["state"] == "doing"
    lands = {"item:118.43": [(h(4), "Cures", "4c0ffee00")]}
    assert P.unproven(h(5), [card("item:118.43")], [], rows, {}, lands)[0]["state"] == "queued"


def test_a_later_row_an_agent_has_started_is_being_fixed_until_it_is_cured():
    """2026-12-11: F114 and F115 stood on the later list while the Helstrom agent changed their lean markers; the pile
    read 'still to fix 0' and 'a full update is ready' could fire mid-change."""
    t = T
    row = {"place": "helstrom", "id": "F114", "what": "the camera in Ah-Meesei's head", "log": [],
           "later": {"why": "not plainly broken"}, "events": [(t - 900, "open")]}
    assert not [c for c in P.board(t, [row], [], [], []) if c["id"] == "fault:helstrom:F114"]
    mark = {"item": "fault:helstrom:F114", "state": "start", "by": "the Helstrom agent", "at": "2026-12-09T11:50:00Z"}
    cards = [c for c in P.board(t, [row], [], [], [mark]) if c["id"] == "fault:helstrom:F114"]
    assert cards and cards[0]["state"] == "doing"
