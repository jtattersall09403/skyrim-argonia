"""The tick's reading of lessons: a fault class seen twice is read against the skill that should have stopped it
(2026-12-09: shop locks and traders' barter failed in the game though fixed before; the tick read only Cures lines)."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import skill_lessons as S  # noqa: E402

NOW = time.time()


def _row(place, fid, cls, hours_ago, state="open"):
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(NOW - hours_ago * 3600))
    return {"place": place, "id": fid, "class": cls, "state": state, "log": [{"at": at, "state": "open"}]}


def test_a_class_seen_again_with_its_skill_unchanged_is_a_lesson_lost():
    cls = {"shop door locked by day": {"class": "shop door locked by day", "times": 2, "skill": "place-npcs",
                                       "section": "The shop's day"}}
    rows = [_row("helstrom", "F078", "shop door locked by day", 1)]
    d = S.reading(3, cls, rows, NOW, changed=lambda skill, t: False, fx=lambda h: [])
    assert d["lessons"][0]["state"].startswith("LESSON LOST") and len(d["lost_unassigned"]) == 1
    d = S.reading(3, cls, rows, NOW, changed=lambda skill, t: True, fx=lambda h: [])
    assert d["lessons"][0]["state"].startswith("lesson written") and not d["lost_unassigned"]
    cls["shop door locked by day"]["owner"] = "the Helstrom agent"
    d = S.reading(3, cls, rows, NOW, changed=lambda skill, t: False, fx=lambda h: [])
    assert d["lessons"][0]["state"].startswith("LESSON LOST") and not d["lost_unassigned"]   # given to a lane


def test_a_class_no_skill_owns_is_lost_and_a_class_seen_once_is_not_read():
    rows = [_row("jal-veesa", "F052", "trader has no barter option", 1), _row("jal-veesa", "F053", "trader has no barter option", 30)]
    d = S.reading(3, {}, rows, NOW, changed=lambda s, t: True, fx=lambda h: [])
    assert d["lessons"][0]["state"] == "LESSON LOST: no skill owns this class"
    d = S.reading(3, {}, [rows[0]], NOW, changed=lambda s, t: True, fx=lambda h: [])
    assert d["lessons"] == []


def test_unproven_sections_are_listed_with_the_walk_that_proves_them():
    cls = {"x": {"class": "x", "skill": "place-npcs", "section": "The shop's day", "unproven": True,
                 "walk_step": "the walk opens the shop at its hour"}}
    d = S.reading(3, cls, [], NOW, changed=lambda s, t: True, fx=lambda h: [])
    assert d["unproven"][0]["walk"] == "the walk opens the shop at its hour" and "proved by" in S.text(d)


def test_the_classes_file_holds_the_audit():
    c = S.classes()
    assert len(c) >= 40 and "shop door locked by day" in c and c["shop door locked by day"]["skill"]


def test_the_skills_are_one_routed_system(tmp_path):
    sk = tmp_path / ".claude" / "skills"
    for n, body in {"place-system": "# m\n\nopen `place-rooms`.\n", "place-rooms": "# r\n\n## Room names\n\nsee [x](../place-gone/SKILL.md); `place-doors`, Room names; `place-rooms`, No such part.\n",
                    "place-orphan": "# o\n", "world-build": "# w\n\nopen `world-roads`.\n", "world-roads": "# r\n", "world-orphan": "# o\n"}.items():
        (sk / n).mkdir(parents=True)
        (sk / n / "SKILL.md").write_text(body)
    (sk / "README.md").write_text("`place-system` `place-rooms` `world-build` `world-roads` `world-orphan`")
    (sk / "place-rooms/references").mkdir()
    (sk / "place-rooms/references/a.md").write_text("**Goods lie solid.**")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/fault-classes.jsonl").write_text('{"class": "x", "section": "references/a.md, Goods lie solid"}\n{"class": "y", "section": "references/a.md, A part renamed"}\n')
    bad = S.routes(sk)
    assert [b for b in bad if b.startswith("fault class")] == ["fault class 'y': references/a.md has no part 'A part renamed'"]
    assert "place-orphan: no entry in the index (.claude/skills/README.md)" in bad
    assert "place-orphan: its map (place-system) does not route to it" in bad
    assert "world-orphan: its map (world-build) does not route to it" in bad and not any(b.startswith("world-roads") for b in bad)
    assert "place-rooms: links to a skill that does not exist (place-gone)" in bad
    assert "place-rooms: names a skill that does not exist (`place-doors`)" in bad
    assert "place-rooms: routes to place-rooms, 'No such part', which has no such section" in bad
    assert not any("Room names" in b for b in bad)


def test_a_lesson_in_any_skill_the_class_names_counts_and_a_no_fault_row_is_no_sighting():
    """2026-12-10: 'person stop or stock red' read LESSON LOST though place-npcs (its second skill) was rewritten for
    it; 'door or arrival wrong' counted helstrom F108, judged no fault, as a sighting."""
    cls = {"c": {"class": "c", "times": 2, "skill": "place-people, place-npcs", "section": "A shop that works"}}
    rows = [_row("a", "F1", "c", 1), _row("b", "F2", "c", 2)]
    d = S.reading(3, cls, rows, NOW, changed=lambda skill, t: skill == "place-npcs", fx=lambda h: [])
    assert d["lessons"][0]["state"].startswith("lesson written")
    d = S.reading(3, cls, [_row("a", "F1", "c", 30, state="cured"), _row("b", "F2", "c", 1, state="not-a-fault")], NOW,
                  changed=lambda skill, t: False, fx=lambda h: [])
    assert d["lessons"] == []


def test_a_skill_line_naming_a_skill_that_no_longer_exists_is_listed(tmp_path):
    (tmp_path / ".claude/skills/place-npcs").mkdir(parents=True)
    (tmp_path / ".claude/skills/place-npcs/SKILL.md").write_text("x")
    assert S.skill_gone(".claude/skills/place-gone/SKILL.md - read whole", tmp_path) == ".claude/skills/place-gone/SKILL.md"
    assert S.skill_gone(".claude/skills/place-npcs/SKILL.md - read whole", tmp_path) == ""
    d = {"fixes": [{"sha": "79a31dee0", "cures": "fault:helstrom:F039", "skill": "(no Skill line)", "gone": ""}],
         "lessons": [], "unproven": [], "lost_unassigned": []}
    assert "no Skill line: name the skill" in S.text(d)


def test_a_lesson_is_owed_from_a_rows_first_sighting_until_its_class_names_its_skill():
    """2026-12-11: a first-time finding (a carried piece's texture swap landing on the wrong shape, 14 bases) reached
    no skill until the lead asked: an owed lesson needs no second sighting."""
    rows = [_row("helstrom", "F140", "texture swap on another mod's mesh", 1)]
    owed = S.lessons_owed({}, rows, cures=[])
    assert owed and owed[0]["row"] == "fault:helstrom:F140" and owed[0]["owner"] is None
    cls = {"texture swap on another mod's mesh": {"class": "texture swap on another mod's mesh", "skill": "place-adapt"}}
    assert S.lessons_owed(cls, rows, cures=[]) == []
    acc = [{"kind": "cure", "card": "fault:helstrom:F140", "accepted": "a one-off of a mod's file"}]
    assert S.lessons_owed({}, rows, cures=acc) == []
    assert S.lessons_owed({}, [_row("helstrom", "F141", "x", 1, state="seen")], cures=[]) == []
    d = S.reading(3, {}, rows, NOW, changed=lambda s, t: True, fx=lambda h: [])
    assert d["owed_unassigned"] and "lesson owed: fault:helstrom:F140" in S.text(d)


def test_a_renamed_skill_is_followed_and_its_old_references_rewritten(tmp_path):
    (tmp_path / ".claude/skills/place-npcs").mkdir(parents=True)
    (tmp_path / ".claude/skills/place-npcs/SKILL.md").write_text("x")
    les = tmp_path / "red-lessons.jsonl"
    les.write_text('{"kind": "cure", "skill": ".claude/skills/place-routines/SKILL.md - read whole"}\n')
    table = tmp_path / "renames.json"
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/fault-classes.jsonl").write_text(
        '{"class": "x", "skill": "place-routines, place-npcs", "section": "place-routines, The day", '
        '"guard": "place-routines-old.py"}\n')
    assert S.rename("place-routines", "place-npcs", les, table, tmp_path) == 1
    assert ".claude/skills/place-npcs/SKILL.md" in les.read_text()
    c = S.classes(tmp_path / "docs/fault-classes.jsonl")["x"]
    assert (c["skill"], c["section"], c["guard"]) == ("place-npcs", "place-npcs, The day", "place-routines-old.py")
    t = S.renames(table)
    assert S.renamed(".claude/skills/place-routines/SKILL.md - x", t) == ".claude/skills/place-npcs/SKILL.md - x"


def test_a_one_off_owes_no_lesson(tmp_path):
    (tmp_path / "helstrom").mkdir()
    (tmp_path / "helstrom/walk-faults.jsonl").write_text('{"id": "F140", "state": "open", "what": "x"}\n')
    S.one_off("fault:helstrom:F140", "the mod's own mesh, nothing of ours", tmp_path)
    rows = S.rows(tmp_path)
    assert rows[0]["one_off"] and S.lessons_owed({}, rows, cures=[]) == []


def test_a_row_read_and_found_weak_is_owed_by_its_lane_until_its_skill_changes():
    r = _row("tribal-camp-m2-m68", "F023", "fire or light wrong", 1)
    r["lesson_owed"] = {"skill": "place-light", "owner": "Helstrom agent", "at": "2026-12-11T09:00:00Z",
                        "rewrite": "a spot the player acts at is lit at dusk"}
    cls = {"fire or light wrong": {"class": "fire or light wrong", "skill": "place-light"}}
    got = S.lessons_owed(cls, [r], cures=[], changed=lambda s, t: False)
    assert got and got[0]["owner"] == "Helstrom agent" and got[0]["skill"] == "place-light"
    assert S.lessons_owed(cls, [r], cures=[], changed=lambda s, t: True) == []


def test_a_cure_row_written_after_the_fact_gives_a_commit_its_skill(tmp_path):
    """2026-12-11: 79a31dee0 cured F039 with no Skill line; its lesson row, written by `red_lesson.py cure`, was never
    read and the report listed it for six ticks."""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/red-lessons.jsonl").write_text(
        '{"kind": "cure", "id": "cure-fault:helstrom:F039-79a31dee0", "card": "fault:helstrom:F039", '
        '"skill": ".claude/skills/place-doors/SKILL.md (the name a door shows)"}\n')
    got = S.ledger_skill("fault:helstrom:F039, item:118.31", tmp_path)
    assert got.startswith(".claude/skills/place-doors/SKILL.md") and "ledger" in got
    assert S.ledger_skill("fault:helstrom:F040", tmp_path) == ""


def test_a_cure_row_naming_the_commit_gives_a_commit_with_no_card_its_skill(tmp_path):
    """2026-12-15: b3b72d3fc (`Cures: none`) had its lesson written later; only a ledger row by its sha can say so."""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/red-lessons.jsonl").write_text(
        '{"kind": "cure", "id": "cure-none-b3b72d3fc", "card": "none", "cure": "b3b72d3fc1234", '
        '"skill": ".claude/skills/world-build/SKILL.md (3. Make the change at its source)"}\n')
    assert S.ledger_skill("none", tmp_path, "b3b72d3fc").startswith(".claude/skills/world-build/SKILL.md")
    assert S.ledger_skill("none", tmp_path, "c0ffee123") == ""


def test_a_cure_row_saying_no_skill_produced_it_gives_its_commit_that_answer(tmp_path):
    """2026-12-19: bc5eb7a46 (design documents only) had its `none - why` row; the tick still listed it as no Skill line."""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/red-lessons.jsonl").write_text(
        '{"kind": "cure", "id": "cure-ask:i128-62-bc5eb7a46", "card": "ask:i128-62", "cure": "bc5eb7a46", '
        '"skill": "none - no skill step produced a fault"}\n')
    assert S.ledger_skill("ask:i128-62", tmp_path, "bc5eb7a46").startswith("none - no skill step")
    assert S.ledger_skill("ask:i128-62", tmp_path, "c0ffee123") == ""


def test_a_fault_taught_with_a_skill_is_not_owed_and_teach_gives_its_class_a_row(tmp_path):
    """2026-12-12: F138 was taught (quest-write) but its class had no row, so the tick printed it owed for ever."""
    import json as _j
    from tools.ingame import faults as F
    rows = [_row("helstrom", "F138", "quest theft has no consequence", 1, state="cured")]
    assert S.lessons_owed({}, rows, cures=[])
    rows[0]["taught"] = {"skill": ".claude/skills/quest-write/SKILL.md"}
    assert S.lessons_owed({}, rows, cures=[]) == []
    (tmp_path / "docs").mkdir()
    row = {"id": "F001", "class": "quest theft has no consequence", "place": "town"}
    F._own_class(row, "s/SKILL.md", "a_test", tmp_path)
    got = [_j.loads(x) for x in (tmp_path / "docs" / "fault-classes.jsonl").read_text().splitlines()]
    assert got[0]["skill"] == "s" and got[0]["owner"] == "s" and got[0]["guard"] == "a_test"
    assert S.lessons_owed({got[0]["class"]: got[0]}, [_row("town", "F001", got[0]["class"], 1, state="cured")], cures=[]) == []


def _cls_file(tmp_path):
    p = tmp_path / "c.jsonl"
    p.write_text('{"class": "x", "skill": "place-npcs", "unproven": true, "walk_step": "look at it"}\n')
    return p


def test_proved_clears_the_flag_with_evidence_and_refuses_without_a_still(tmp_path):
    import pytest
    p = _cls_file(tmp_path)
    with pytest.raises(SystemExit):
        S.proved("x", "walked it on 2026-12-12 and it looked right", p)
    r = S.proved("x", "2026-12-12 W6 Light Armor still 17849", p, today="2026-12-12")
    assert r["unproven"] is False and r["proved_at"] == "2026-12-12" and "17849" in S.classes(p)["x"]["proved_evidence"]
    S.unproved("x", "recipe rewritten", p)
    assert S.classes(p)["x"]["unproven"] is True and "proved_at" not in S.classes(p)["x"]


def test_demand_is_written_and_a_seen_row_of_an_unproven_class_prints_the_proved_command(tmp_path):
    p = _cls_file(tmp_path)
    S.demand("x", "only Ishaxa remains", p)
    cls = S.classes(p)
    assert cls["x"]["walk_step"] == "only Ishaxa remains"
    note = S.unproven_note("x", cls)
    assert "only Ishaxa remains" in note and 'skill_lessons.py proved "x" --evidence' in note
    assert S.unproven_note("y", cls) == ""
    row = {"place": "p", "id": "F001", "class": "x", "state": "seen",
           "log": [{"at": "2026-12-12T10:00:00Z", "state": "seen", "still": 123}]}
    assert "p:F001" in S.newest_seen("x", [row])
    cls["x"]["unproven"] = True
    d = S.reading(3, cls, [row], NOW, changed=lambda s, t: True, fx=lambda h: [])
    assert "newest seen row: p:F001" in S.text(d)


def test_the_skills_changed_since_the_last_review_are_listed_and_marked(tmp_path):
    import subprocess
    repo, seen = tmp_path / "r", tmp_path / "seen.json"
    f = repo / ".claude" / "skills" / "place-x" / "SKILL.md"
    f.parent.mkdir(parents=True)
    git = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)  # noqa: E731

    def put(text):
        f.write_text(text)
        git("add", "-A")
        git("commit", "-qm", "x")
        git("update-ref", "refs/remotes/origin/main", "HEAD")
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    put("one\n")
    S.changed(True, repo, seen)
    assert S.changed(repo=repo, seen=seen)[1] == []
    put("one\ntwo\n")
    assert S.changed(repo=repo, seen=seen)[1] == [".claude/skills/place-x/SKILL.md: +1 -0"]


def test_the_report_of_three_hours_reads_three_hours_of_fixes(tmp_path):
    """2026-12-26: `--since=3.0.hours` was read by git as some three weeks and `report --hours 3` listed 652 fixes."""
    import os
    import subprocess
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    for card, ago in (("old", 30), ("new", 1)):
        at = f"{int(NOW - ago * 3600)} +0000"
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q",
                        "--allow-empty", "-m", f"x\n\nCures: ask:{card}\nSkill: none - x"], check=True,
                       env={**os.environ, "GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at})
    assert [f["cures"] for f in S.fixes(3.0, tmp_path)] == ["ask:new"]
