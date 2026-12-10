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
    assert st["counts"]["checking"] == 2 and st["walk"]["live"]        # F6 and MN1: the session's cards still to check
    assert st["walk"]["sentence"].startswith("A walk is running: 2 checked, 2 still to check in this session; "
                                             "between cards")
    assert st["walk"]["sentence"] in st["headline"]
    rec = {**REC, "steps": REC["steps"][:1] + [{"card": "fault:helstrom:F6", "state": "in hand"}]}
    st = P.assemble(NOW, CARDS, rec, RULES)
    assert st["counts"]["checking"] == 1 and "now in hand: fault:helstrom:F6" in st["walk"]["sentence"]
    assert st["counts"]["on_machine"] == 1                             # MN1, not in that session's record: waits
    assert P.assemble(NOW, CARDS, None, RULES)["walk"]["sentence"] == "No walk is running."
    assert not str(P.PLAY_UPDATING).startswith(str(Path.home() / ".argonia"))   # never the machine's own flag (conftest)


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


def test_the_known_line_rises_only_by_rows_new_by_the_owners_bar():
    """Owner, 2026-12-09: "the known line ... should only go up for genuinely new things that are genuinely really
    broken"; a fault of delivered work reopens that work's card."""
    t = NOW
    pits = [{"id": f"ask:a:{s}", "card": "ask:a", "what": f"a {s}", "category": "ask", "added": t - 100,
             "check": s != "landed", "needs": ["ask:a:landed"] if s != "landed" else [], "faults": {},
             "done": t - 50 if s == "landed" else None} for s in ("landed", "seen")]
    base = [{"place": "pl", "id": "F001", "what": "old", "events": [(t - 90, "open")]}]
    known = lambda faults: P.curve(t, t, faults, [], pile_its=pits)[-1]["scope"]   # noqa: E731
    k0 = known(base)
    checks = [{"place": "pl", "id": "F002", "what": "listen", "card": "ask:a", "look": True, "events": [(t - 10, "open")]},
              {"place": "pl", "id": "F003", "what": "again", "card": "fault:pl:F001", "events": [(t - 10, "open")]},
              {"place": "pl", "id": "F004", "what": "a stall a little off", "later": {"why": "not broken"},
               "events": [(t - 10, "open")]}]
    assert known(base + checks) == k0                         # checks of cards and the later list add nothing
    new = {"place": "pl", "id": "F005", "what": "a door off its house", "new": {"class": "very-broken", "why": "w"},
           "events": [(t - 10, "open")]}
    assert known(base + checks + [new]) == k0 + 1             # only a new row of the owner's bar adds a card
    cards = {c["id"]: c for c in P.board(t, base + checks + [new], [], pits, [])}
    assert cards["fault:pl:F001"]["reopened"] or cards["fault:pl:F001"]["state"] in ("not started", "doing")
    assert "fault:pl:F002" not in cards and "fault:pl:F003" not in cards and "fault:pl:F004" not in cards


def test_a_walk_row_must_say_where_it_belongs():
    import sys as _s
    _s.path.insert(0, str(Path(P.__file__).resolve().parents[1]))
    from tools.ingame import faults as F
    assert F.belonging("ask:a", None, False, None) is None
    assert "reopens that work's card" in F.belonging("none", None, False, None)
    assert F.belonging("none", "very-broken", False, "") == "--new and --later need --why"
    assert F.belonging("none", None, True, "a stall a little off") is None
    assert F.belonging("ask:a", "very-broken", False, "x")                # --new is for a row of no earlier card


def test_a_card_whose_row_the_walk_reopened_is_fixed_again_by_a_newer_cure_and_keeps_its_last_lane():
    """2026-12-09: ask:new-game-face-then-name read reopened and unassigned: its row F017 was reopened at 08:04 and the
    card cured again at 08:39 (11ec5cd4a); a newer cure is the fix, waiting for the update; a reopening keeps its lane."""
    t = NOW
    pits = [{"id": f"ask:n:{s}", "card": "ask:n", "what": f"n {s}", "category": "ask", "added": t - 500,
             "check": s != "landed", "needs": ["ask:n:landed"] if s != "landed" else [], "faults": {},
             "done": {"landed": t - 400, "deployed": t - 300}.get(s)} for s in ("landed", "deployed", "seen")]
    row = [{"place": "pl", "id": "F017", "what": "Done still asks the name", "card": "ask:n",
            "events": [(t - 350, "cured"), (t - 200, "reopened")]}]
    marks = [{"item": "ask:n", "state": "start", "by": "the opening agent", "evidence": "e", "at": P.iso(t - 450)},
             {"item": "ask:n:landed", "state": "done", "evidence": "first", "at": P.iso(t - 400)}]
    c = next(x for x in P.board(t, row, [], pits, marks) if x["id"] == "ask:n")
    assert c["state"] == "doing" and "the opening agent" in c["line"]            # reopened: its last lane has it
    marks.append({"item": "ask:n:landed", "state": "done", "evidence": "11ec5cd4a", "at": P.iso(t - 100)})
    c = next(x for x in P.board(t, row, [], pits, marks) if x["id"] == "ask:n")
    assert c["state"] == "queued" and "next update" in c["line"]                 # cured again after the reopening


def _ask(cid, landed, deployed):
    return [{"id": f"{cid}:{s}", "card": cid, "what": f"{cid} {s}", "category": "ask", "added": NOW - 9000,
             "check": s != "landed", "needs": [f"{cid}:landed"] if s != "landed" else [], "faults": {},
             "done": {"landed": landed, "deployed": deployed}.get(s)} for s in ("landed", "deployed", "seen")]


def test_a_card_whose_reopened_rows_are_all_cured_again_waits_for_the_update_whatever_the_walk_record_says():
    """2026-12-09 13:09: ask:xanmeer-hearings-variety and ask:services-topic read being fixed or being checked though
    every row the walk reopened was cured again after the update: its rows' cures are the card's fix."""
    t = NOW
    pits = _ask("ask:h", t - 8000, t - 6000)
    rows = [{"place": "pl", "id": f"F{n}", "what": "hearing", "card": "ask:h",
             "events": [(t - 8000, "cured"), (t - 5000, "reopened"), (t - 1000 - n, "cured")]} for n in (1, 2)]
    machine = P.machine_holds({"commit": "x", "at": t - 6000})
    cards = P.board(t, rows, [], pits, [], machine=machine)
    c = next(x for x in cards if x["id"] == "ask:h")
    assert P.column(c) == "waiting_update"
    rec = {"session": "s", "steps": [{"card": "fault:pl:F1", "state": "reopened", "words": "never starts"},
                                     {"card": "ask:h", "state": "todo"}, {"card": "fault:pl:F9", "state": "todo"}]}
    st = P.assemble(t, cards, rec, RULES, alias={"fault:pl:F1": "ask:h", "fault:pl:F2": "ask:h"})
    assert next(x for x in st["cards"] if x["id"] == "ask:h")["column"] == "waiting_update"


def test_a_row_of_an_owner_item_is_no_card_and_its_item_is_fixed_while_any_row_owes():
    t = NOW
    items = [{"k": 31, "item": "mismatches", "added": t - 9000, "done": None, "state": "doing", "commit": "",
              "category": "place"}]
    rows = [{"place": "pl", "id": "F57", "what": "doors", "owner_item": "118.31", "events": [(t - 5000, "cured")]},
            {"place": "pl", "id": "F77", "what": "hatch", "card": "fault:pl:F57", "events": [(t - 3000, "reopened")]}]
    cards = {c["id"]: c for c in P.board(t, rows, items, [], [])}
    assert "fault:pl:F57" not in cards and "fault:pl:F77" not in cards
    assert cards["item:118.31"]["state"] in ("not started", "doing")


def test_a_card_seen_in_this_session_is_done():
    t = NOW
    cards = P.board(t, [], [], _ask("ask:w", t - 8000, t - 6000), [], machine=P.machine_holds({"commit": "x", "at": t}))
    rec = {"session": "s", "steps": [{"card": "ask:w", "state": "seen"}, {"card": "ask:z", "state": "todo"}]}
    st = P.assemble(t, cards, rec, RULES)
    assert next(x for x in st["cards"] if x["id"] == "ask:w")["column"] == "done"


def test_the_pages_walk_counts_are_the_records():
    rec = {"session": "s", "started": "x", "steps": [
        {"card": "a", "state": "seen"}, {"card": "b", "state": "reopened"}, {"card": "c", "state": "not judgeable"},
        {"card": "d", "state": "in hand", "title": "the hatch"}, {"card": "e", "state": "todo"}]}
    w = P.walk_summary(rec, [])
    states = [s["state"] for s in rec["steps"]]
    assert w["judged"] == sum(s in ("seen", "reopened", "not judgeable") for s in states) == 3
    assert w["left"] == sum(s in ("todo", "in hand") for s in states) == 2
    assert w["in_hand"] == ["d"] and "now in hand: the hatch" in w["sentence"]
