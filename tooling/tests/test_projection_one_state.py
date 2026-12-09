"""The page is one state, made by one function at one moment (projection.state / assemble): no two figures on it can
come from different moments or different rules (owner, chat, 2026-12-09: "Yet again, the time-taken artifact disagrees
with itself")."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import projection as P  # noqa: E402

NOW = 1_800_000_000.0
RULES = [{"id": "^fault:(?P<place>[^:]+):", "owner": "the {place} place agent"}, {"id": "^quest:", "owner": "the quest agent"}]


def card(cid, state, line="", cat="place", reopened=False):
    return {"id": cid, "state": state, "line": line, "title": cid, "category": cat, "where": "", "reopened": reopened}


CARDS = [card("fault:helstrom:F1", "done", "seen right in the game"),
         card("fault:helstrom:F2", "not started", "reopened: the fix did not hold", reopened=True),
         card("ask:x", "not started", "nobody has it yet", cat="ask"),
         card("fault:helstrom:F3", "doing", "with the door agent: doors"),
         card("fault:helstrom:F4", "queued", "fix made; waits for the play machine's next update"),
         card("fault:helstrom:F5", "queued", P.ON_MACHINE), card("fault:helstrom:F6", "queued", P.ON_MACHINE),
         card("quest:MN1", "queued", P.ON_MACHINE, cat="quest"),
         card("last:0", "not started", "at the very end", cat="chain")]
REC = {"session": "s", "started": "2026-12-09T08:00:00Z", "steps": [
    {"card": "fault:helstrom:F5", "state": "seen"}, {"card": "fault:helstrom:F6", "state": "todo"},
    {"card": "quest:MN1", "stage": 1, "state": "seen"}, {"card": "quest:MN1", "stage": 2, "state": "todo"}]}


def numbers(text):
    return [int(x) for x in re.findall(r"(\d+) [a-z]", text.split(". ")[0])]


def test_the_columns_sum_to_the_total_and_the_headline_and_the_chart_point_say_the_same():
    st = P.assemble(NOW, CARDS, REC, RULES)
    n = st["counts"]
    assert sum(c["n"] for c in st["columns"]) == n["total"] == len(st["cards"]) == 8
    assert numbers(st["headline"]) == [n["done"], n["checking"], n["on_machine"], n["waiting_update"], n["fixing"],
                                       n["not_started"], n["total"]]
    assert st["point"] == {"t": st["as_of"], "scope": n["total"], "done": n["done"],
                           "fixed": n["waiting_update"] + n["on_machine"] + n["checking"]}
    assert [c["id"] for c in st["last_steps"]] == ["last:0"] and all(c["category"] != "chain" for c in st["cards"])
    assert P.board_counts(st["cards"] + st["last_steps"])["done"] == n["done"]   # the history row counts the same way


def test_a_reopened_card_with_an_owner_is_never_not_started_and_one_without_stays_so():
    st = P.assemble(NOW, CARDS, None, RULES)
    by = {c["id"]: c for c in st["cards"]}
    assert by["fault:helstrom:F2"]["column"] == "fixing" and by["fault:helstrom:F2"]["line"] == \
        "being fixed by the Helstrom place agent"
    assert by["ask:x"]["column"] == "not_started"                     # no rule gives it an owner: the lead's tick lists it
    assert by["fault:helstrom:F3"]["line"] == "with the door agent: doors"   # taken by hand: stays as taken


def test_a_live_walk_is_never_shown_as_nothing_being_checked():
    st = P.assemble(NOW, CARDS, REC, RULES)                            # a session live, no card in hand
    assert st["counts"]["checking"] == 0 and st["walk"]["live"]
    assert st["walk"]["sentence"].startswith("A walk is running: 2 checked, 2 still to check; between cards")
    assert st["walk"]["sentence"] in st["headline"]
    rec = {**REC, "steps": REC["steps"][:1] + [{"card": "fault:helstrom:F6", "state": "in hand"}]}
    st = P.assemble(NOW, CARDS, rec, RULES)
    assert st["counts"]["checking"] == 1 and "now checking: fault:helstrom:F6" in st["walk"]["sentence"]
    assert P.assemble(NOW, CARDS, None, RULES)["walk"]["sentence"] == "No walk is running."


def test_the_page_draws_every_figure_from_the_one_state():
    page = (Path(P.__file__).parent / "projection_page.html").read_text()
    assert "LB=D.state" in page and "D.board" not in page and "D.checking" not in page
    assert "LB.headline" in page and "LB.walk.sentence" in page and "pointOf" in page


def test_the_closing_steps_are_only_those_truly_once_at_the_end_and_their_hours_add_up():
    """Owner, 2026-12-09, of "Making the SKSE plugin and the quests into game files": "aren't we doing this already as
    we go along, otherwise how are agents playing it?" Every update makes and copies them; no step of their own."""
    assert len(P.TAIL_STEPS) == 5 and not any("SKSE" in s or "quests into" in s for s in P.TAIL_STEPS)
    import re
    assert any(k == "deploy" and re.search(rx, "tooling/update_play_machine.sh") for k, rx in P.JOB_KINDS)
    assert P.tail_hours({"lod": 7200, "gate": 1800, "deploy": 3600}) == 3.0   # landscape and test side by side, then the update
