"""Real orders of 2026-12-04 that broke or nearly broke a ruling surface it; harmless orders surface nothing."""

import pytest

from tooling import rulings_recall as rr

ROWS = rr.load()
LIVE = {r["id"]: r for r in ROWS if str(r.get("status", "live")).startswith("live")}

# order -> a word that the surfaced ruling's rule or owner words must carry (it names the right ruling)
BREAKING = [
    ("ONE driver session takes every place's stills by list", "hand"),
    ("Run the full gate before landing this lane", "gate"),
    ("Post a long status message to the owner on #118 while the session runs unattended", "terse"),
    ("Redraft the place from scratch so the new layout is clean", "redraft"),
    ("Regenerate the ground for the province so the new rivers come through", "ground"),
    ("Ask the owner whether he wants the lanterns on the left or the right", "ask"),
    ("Test it in game yourself by walking the town after the deploy", "owner"),
    ("Tell the owner the bench did not check the doors in game", "not checked"),
    ("Write a scripted batch that retakes all 350 stills unattended overnight", "hand"),
    ("Hold the change until the owner saves and finalises his studio session", "wait"),
    ("Give every guard the same face from one source NPC to save time", "alike"),
    ("Level the bandits to the player's level so the fight stays hard", "level"),
    ("Rebuild the whole world now so the new place shows up", "rebuild"),
    ("Paint a new trade sign for the smithy", "sign"),
]

HARMLESS = [
    "Fix the typo in the README heading",
    "Rename the variable count to total in pack_cut.py",
    "Add a unit test for the date parser",
    "Summarise yesterday's commits in three lines",
    "Update the ruff config to ignore line length in tests",
    "Read the job log and report the exit code",
]


def text_of(rows):
    return " ".join((r["rule"] + " " + r["words"]).lower() for r in rows)


def test_index_rows_well_formed():
    assert len(ROWS) >= 60
    ids = [r["id"] for r in ROWS]
    assert len(ids) == len(set(ids))
    for r in ROWS:
        assert set(r) >= {"id", "date", "words", "rule", "tags", "triggers", "source", "status"}, r["id"]
        assert r["triggers"] and r["rule"] and r["words"], r["id"]


@pytest.mark.parametrize("order,word", BREAKING)
def test_breaking_order_surfaces_its_ruling(order, word):
    got = rr.recall(order, ROWS)
    assert got, order
    assert len(got) <= rr.MAX
    assert word in text_of(got), (order, [r["id"] for r in got])


@pytest.mark.parametrize("order", HARMLESS)
def test_harmless_order_surfaces_nothing(order):
    assert rr.recall(order, ROWS) == [], [r["id"] for r in rr.recall(order, ROWS)]


def test_audit_flags_unindexed_new_section(tmp_path):
    md = tmp_path / "r.md"
    md.write_text("# x\n## 2026-12-01: old\n## 2026-12-09: new ruling (owner, #1)\n")
    rows = [{"id": "a", "date": "2026-12-04"}]
    assert len(rr.audit(rows, md)) == 1
    assert rr.audit(rows + [{"id": "b", "date": "2026-12-09"}], md) == []


def test_index_audit_passes():
    assert rr.audit() == []


def test_a_row_without_its_source_is_refused_by_line(tmp_path):
    p = tmp_path / "index.jsonl"
    p.write_text('{"id": "A", "rule": "r", "words": "w", "source": "s"}\n{"id": "B", "rule": "r", "words": "w"}\n')
    with pytest.raises(SystemExit, match=r"index.jsonl:2 \(B\): no source"):
        rr.load(p)


def test_a_ruling_that_orders_work_has_its_card(tmp_path, monkeypatch):
    """2026-12-10: three faults and an ask the owner ordered fixed had no card, so the board read 'still to fix: 1'."""
    RR = rr
    md = tmp_path / "rulings.md"
    md.write_text("")
    rows = [{"id": "P-x", "rule": "Sort out the arrival turn in the skill", "words": "This has happened a lot. Sort it out",
             "source": "chat, 2026-12-10", "orders": "ask:arrival-turn-skill", "status": "live"}]
    assert any("--card P-x" in b for b in RR.audit(rows, md, known=set()))
    assert RR.audit(rows, md, known={"arrival-turn-skill"}) == []
    got = []
    monkeypatch.setattr(RR, "asks", lambda path=None: set())
    RR.card("P-x", rows, add=lambda *a: got.append(a))
    assert got[0][0] == "arrival-turn-skill" and got[0][2] == ["landed", "deployed", "seen"]
