"""The quest dialogue brief (.claude/skills/quest-write/brief.py): every quest record builds its briefs or is refused
by the quest form with a reason, never a crash; a brief with an empty required section fails."""
import importlib.util
import io
import contextlib
import pathlib
import sys

from tools.argonia_world import quest_record

ROOT = pathlib.Path(__file__).resolve().parents[2]
BRIEF = ROOT / ".claude/skills/quest-write/brief.py"


def _module():
    spec = importlib.util.spec_from_file_location("quest_write_brief", BRIEF)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _run(quest: str, out: pathlib.Path) -> tuple[int, str]:
    m, buf = _module(), io.StringIO()
    old = sys.argv
    sys.argv = ["brief.py", quest, str(out)]
    try:
        with contextlib.redirect_stdout(buf):
            rc = m.main()
    finally:
        sys.argv = old
    return rc, buf.getvalue()


def _quests() -> list[str]:
    return sorted(p.stem for p in (ROOT / "newworld/story/quests/main").glob("mn*.yaml"))


def test_every_quest_record_builds_its_briefs_or_is_refused(tmp_path):
    built, refused = [], []
    for code in _quests():
        rc, said = _run(f"quest.main.{code}", tmp_path / code)    # an exception here is the failure
        if "record is not whole" in said or "no YAML view" in said:
            refused.append(code)
            assert rc == 1 and not list((tmp_path / code).glob("*.md")), code
        else:
            built.append(code)
            assert list((tmp_path / code).glob("*-journal.md")), code
    assert "mn01" in built and "mn11" in refused, (built, refused)
    print("built", built, "refused", refused)


def test_no_persona_is_a_bare_string():
    for p in (ROOT / "newworld/story/quests").glob("*/*.yaml"):
        for c in quest_record.load_yaml(p).get("cast") or []:
            assert not isinstance(c, dict) or not isinstance(c.get("persona"), str), (p.name, c["id"])


def test_shared_persona_survives_a_string_persona(monkeypatch):
    monkeypatch.setattr(quest_record, "load_yaml", lambda p: {"cast": [{"id": "npc.x", "persona": "invented. a text"}]})
    assert quest_record.shared_persona("npc.x") is None


def test_an_empty_required_section_fails():
    m = _module()
    whole = ("## What the player cannot see\n- Role: x\n## Surroundings\n- near their spot: the hut\n"
             "## Who you are to talk to\n- situation: y\n## Topics\n### t\n- Intent: z\n")
    assert m.brief_faults(whole, "Anyone", None) == []
    assert m.brief_faults(whole.replace("- near their spot: the hut", "- Not yet built: no measured surroundings"),
                          "Anyone", None) == []   # an unbuilt quest person's stated stance is a filled section
    bare = whole.replace("- situation: y", "- no sheet yet: stop and ask for one").replace(
        "- near their spot: the hut", "")
    faults = m.brief_faults(bare, "Anyone", None)
    assert any("Surroundings" in f and "Anyone" in f for f in faults)
    assert any("Who you are to talk to" in f for f in faults)
    assert any("Your day" in f for f in m.brief_faults(whole, "Anyone", {"id": "x"}))


def test_a_place_person_cast_by_placement_gets_their_sheet_and_notes():
    from tools.argonia_world import personality
    row = personality.source_row("npc.mn05.find-jeelixus")
    assert row and row["name"] == "Jeelixus" and personality.by_cast("npc.mn05.find-jeelixus")
