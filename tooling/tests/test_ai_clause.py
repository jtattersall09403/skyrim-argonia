"""Every dependency row carries dated evidence of its AI clause, and no row its author forbids for AI use is used."""
import json

from tooling.ai_clause import DEPS, check_rows, hits

GOOD = {"id": "m", "ai_clause": "none found (page read 2026-11-29)",
        "ai_clause_evidence": {"read": "2026-11-29", "method": "Nexus API v1", "quote": "none found"}}


def test_dependencies_have_ai_clause_evidence():
    assert check_rows(json.loads(DEPS.read_text())["mods"]) == []


def test_check_catches_missing_and_bad_evidence():
    assert check_rows([GOOD]) == []
    assert check_rows([{"id": "m", "ai_clause": "not stated"}]) == ["m: no ai_clause_evidence"]
    bad = {**GOOD, "ai_clause_evidence": {"read": "today", "method": "x", "quote": []}}
    assert len(check_rows([bad])) == 2
    quoted = {**GOOD, "ai_clause_evidence": {**GOOD["ai_clause_evidence"], "quote": ["no AI"]}}
    assert check_rows([quoted]) == ["m: words quoted but ai_clause says none"]
    forbid = {**quoted, "ai_clause": "forbids AI use"}
    assert check_rows([forbid]) == ["m: its author forbids AI use, so it may not be used"]


def test_hits_finds_the_clause_not_words_containing_ai():
    text = "[b]NOT TO BE USED IN MODS WHICH MAKE USE OF AI IN ANY CAPACITY.[/b]<br />Contains a fountain and a chair."
    assert hits(text) == ["NOT TO BE USED IN MODS WHICH MAKE USE OF AI IN ANY CAPACITY."]
