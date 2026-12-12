"""The text-review lint step reports the quest-text check's hard hits on the changed lines (the deploy check's
questtext red of 2026-12-12: rewrites opened lines with "Tell me" and "Here is" and nothing caught them before)."""
from tools.argonia_world import quest_text_check as qt
from tools.dialogue_review import steps


def test_lint_reports_an_unanswered_ask_on_a_changed_line(monkeypatch):
    it = qt.Item(quest="quest.x", key="topic.x#main", kind="spoken", text="Tell me when you want it.", info={})
    monkeypatch.setattr(qt, "load", lambda: [it])
    monkeypatch.setattr(qt, "people", lambda: {})
    assert steps.questtext_hits(["Tell me when you want it."])[0].startswith("E3 ")
    assert steps.questtext_hits(["Something else."]) == []
