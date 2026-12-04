"""Real orders of 2026-12-04 that broke or nearly broke a ruling surface it; harmless orders surface nothing."""
import json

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


def test_hook_output_small_and_not_repeated(tmp_path, monkeypatch):
    monkeypatch.setattr(rr, "STATE", tmp_path / "seen.json")
    ev = {"session_id": "s1", "hook_event_name": "PreToolUse", "tool_name": "Agent",
          "tool_input": {"prompt": BREAKING[0][0]}}
    out = json.loads(rr.hook(json.dumps(ev), now=1000.0))
    note = out["hookSpecificOutput"]["additionalContext"]
    assert out["hookSpecificOutput"]["hookEventName"] == "PreToolUse"
    assert len(note.split()) <= 6 * 70
    assert rr.hook(json.dumps(ev), now=1100.0) == ""          # same session, within 30 minutes
    assert rr.hook(json.dumps(ev), now=1000.0 + 31 * 60)      # after 30 minutes, again
    assert rr.hook(json.dumps({**ev, "session_id": "s2"}), now=1100.0)
    assert rr.hook(json.dumps({**ev, "tool_input": {"prompt": HARMLESS[0]}}), now=1.0) == ""
    assert rr.hook("not json") == ""


def test_audit_flags_unindexed_new_section(tmp_path):
    md = tmp_path / "r.md"
    md.write_text("# x\n## 2026-12-01: old\n## 2026-12-09: new ruling (owner, #1)\n")
    rows = [{"id": "a", "date": "2026-12-04"}]
    assert len(rr.audit(rows, md)) == 1
    assert rr.audit(rows + [{"id": "b", "date": "2026-12-09"}], md) == []


def test_index_audit_passes():
    assert rr.audit() == []
