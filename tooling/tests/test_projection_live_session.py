"""While a walk session is live the board reads its record, the one place the walk writes first: the card in hand is
being checked now, the cards still to do wait on the machine, a card judged seen is done, a reopened card is being
fixed (2026-12-09: the page read 78 waiting and none being checked in the middle of a walk)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import projection as P  # noqa: E402

ON = P.ON_MACHINE


def card(cid, state="queued", line=ON):
    return {"id": cid, "state": state, "line": line, "title": cid}


def test_a_live_session_gives_exactly_its_counts():
    cards = [card(f"fault:p:F{i}") for i in range(1, 9)] + [card("fault:p:F9", "queued", "fix made; waits for the play machine's next update"),
                                                             card("fault:p:F10", "done", "accepted as it is on the owner's word")]
    rec = {"session": "s", "steps": [
        {"card": "fault:p:F1", "state": "seen"}, {"card": "fault:p:F2", "state": "seen"},
        {"card": "fault:p:F3", "state": "reopened", "words": "still floating"},
        {"card": "fault:p:F4", "state": "in hand"},
        {"card": "fault:p:F5", "state": "todo"}, {"card": "fault:p:F6", "state": "todo"},
        {"card": "quest:Q", "stage": 1, "state": "seen"}, {"card": "quest:Q", "stage": 2, "state": "todo"},
        {"card": "fault:p:F10", "state": "reopened"}]}
    out = {c["id"]: c for c in P.with_session(cards + [card("quest:Q")], rec)}
    states = [out[c]["state"] for c in ("fault:p:F1", "fault:p:F2", "fault:p:F3", "fault:p:F4", "fault:p:F5", "quest:Q")]
    # owner, 2026-12-09: "being checked in-game now ... should contain all of the items that are assigned to the walk
    # that is currently underway"; the queued column only what this session will not check, with why
    assert states == ["done", "done", "doing", "checking", "checking", "checking"]
    assert "still floating" in out["fault:p:F3"]["line"] and "walker's hands" in out["fault:p:F4"]["line"]
    assert out["fault:p:F10"]["state"] == "done"           # closed on the owner's word: the ledger stands
    assert out["fault:p:F7"]["state"] == "queued" and "not in this walk session" in out["fault:p:F7"]["line"]
    n = P.counts([{**c, "column": P.column(c)} for c in out.values()])
    assert n["checking"] == 4 and n["fixing"] == 1 and n["on_machine"] == 2   # F4, F5, F6, Q; F7 and F8 wait


def test_outside_a_live_session_the_board_is_the_ledgers_alone():
    cards = [card("fault:p:F1")]
    done = {"session": "s", "steps": [{"card": "fault:p:F1", "state": "seen"}]}   # every step judged: over
    assert P.with_session(cards, done) == cards and P.with_session(cards, None) == cards
