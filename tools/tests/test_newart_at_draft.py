"""New art owed at a place's draft is found from the place's record, never from anyone's memory: the Xanmeer trial at
a place whose notes name a xanmeer, the Root's chamber and the Eye at Teku-Sul Spire, the carvings at Tailfall Mound,
nothing at a place that needs none."""
from tools.newart import at_draft


def ids(place):
    return sorted(r["id"] for r in at_draft.owed(place))


def test_the_owed_art_follows_the_record():
    assert ids("lilmothiit-ruin-23-m103") == ["tailfall-carvings"]
    assert ids("sunken-ruin-23-m112") == ["overgrown-xanmeer", "root-chamber"]   # the Eye is made (#131 item 36)
    assert "overgrown-xanmeer" in ids("soulrest")
    assert ids("abandoned-village-2-m104") == []
    assert "hall-music" in ids("stormhold") and "hall-music" not in ids("helstrom")   # made at helstrom


def test_every_row_has_its_phase_action_and_an_owner_question_where_judged():
    import json
    rows = json.loads(at_draft.ROWS.read_text())["rows"]
    text = (at_draft.ROOT / "docs/phases/nw-art.md").read_text()
    for r in rows:
        if r.get("skill"):   # made place by place by a skill of its own (hall music), not an action of nw-art.md
            assert (at_draft.ROOT / ".claude/skills" / r["skill"] / "SKILL.md").exists() and r.get("promise"), r["id"]
            continue
        assert f"| {r['action']} |" in text, f"{r['id']}: its action {r['action']} is not a row of nw-art.md"
        assert not r["owner_check"] or "<place>" in r.get("owner_question", "") or r.get("owner_question")
