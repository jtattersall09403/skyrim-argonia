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


def test_basis_must_be_recorded():
    from tooling.ai_clause import basis_faults
    rulings = "- 2026-11-24 (#94): use it as planned."
    assert basis_faults([{"id": "m", "notes": "the owner's ruling 2026-11-24 covers it"}], rulings) == []
    bad = basis_faults([{"id": "m", "notes": "the owner's permission held since 2026-09-24 covers it"}], rulings)
    assert bad and "2026-09-24" in bad[0]
    assert basis_faults([{"id": "m", "notes": "the author's permission is held"}], rulings)
    assert basis_faults([{"id": "m", "notes": "the author's permission is held (#12)"}], rulings) == []


def test_permissions_evidence_required_and_panel_marked():
    from tooling.ai_clause import PANEL_UNREAD, perm_faults, perm_lines
    row = {"id": "m", "source": {"nexus": "x", "mod": 1}}
    assert perm_faults([row]) == ["m: no dated permissions_evidence"]
    row["permissions_evidence"] = {"read": "2026-11-29", "description_lines": "none found", "panel": PANEL_UNREAD}
    assert perm_faults([row]) == []
    row["permissions_evidence"]["panel"] = ""
    assert perm_faults([row])
    assert perm_lines("Hello.<br />You may not upload this file elsewhere.") == ["You may not upload this file elsewhere."]
