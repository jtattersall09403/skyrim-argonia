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
