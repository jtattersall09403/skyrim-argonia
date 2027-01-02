"""The cards a change cures are marked when it reaches main, named once in its commit message (tooling/card_marks.py)."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest  # noqa: E402

import card_marks as CM  # noqa: E402


def sh(cwd, cmd):
    return subprocess.run(["bash", "-c", cmd], cwd=cwd, capture_output=True, text=True, check=True).stdout


G = "git -c user.email=a@b -c user.name=a"


def repo(tmp_path):
    r = tmp_path / "lane"
    (r / "docs").mkdir(parents=True)
    (r / "newworld/places/helstrom").mkdir(parents=True)
    (r / "docs/work-status.jsonl").write_text("")
    (r / "docs/owner-items.jsonl").write_text(json.dumps({"kind": "item", "issue": 118, "k": 31, "state": "doing", "commit": ""}) + "\n")
    rows = [{"id": "F039", "state": "open", "log": None}, {"id": "F040", "state": "open", "log": []},
            {"id": "F065", "state": "open", "look": True, "log": []}]
    (r / "newworld/places/helstrom/walk-faults.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    sh(r, f"git init -q -b main && git add -A && {G} commit -qm base && git init -q --bare ../o.git && "
          "git remote add origin ../o.git && git push -q origin main && git fetch -q origin && git checkout -qb lane/x")
    return r


def start(r, card, lane=None):
    row = {"item": card, "state": "start", "by": "a", "evidence": "a", "at": "2026-12-08T10:00:00Z", **({"lane": lane} if lane else {})}
    with (r / "docs/work-status.jsonl").open("a") as h:
        h.write(json.dumps(row) + "\n")


def test_a_branch_that_started_cards_must_name_each_cured_or_open_with_a_reason(tmp_path):
    r = repo(tmp_path)
    start(r, "fault:helstrom:F039")
    start(r, "fault:helstrom:F040")
    start(r, "fault:helstrom:F065")   # a look only: never to name
    sh(r, f"git add -A && {G} commit -qm 'the door' ")
    bad = CM.check("origin/main", r)
    assert [b.split(":")[0:3] for b in bad] == [["fault", "helstrom", "F039"], ["fault", "helstrom", "F040"]]
    sh(r, f"{G} commit -q --allow-empty -m 'the frame' -m 'Cures: fault:helstrom:F039' -m 'Open: fault:helstrom:F040' "
          "-m 'Guard: none - test' -m 'Skill: none - test'")
    assert len(CM.check("origin/main", r)) == 1          # open with no reason is not named
    sh(r, f"{G} commit -q --allow-empty -m 'more' -m 'Open: fault:helstrom:F040 - the frame still cuts the room'")
    assert CM.check("origin/main", r) == []


def test_the_landing_marks_only_the_cards_named_cured(tmp_path, monkeypatch):
    r = repo(tmp_path)
    monkeypatch.setattr(CM, "_fix_steps", lambda card, cwd: [f"{card}:landed"] if card.startswith("ask:") else [])
    sh(r, f"{G} commit -q --allow-empty -m 'the local map' -m 'Cures: fault:helstrom:F039, ask:helstrom-local-map, item:118.31' "
          "-m 'Guard: none - test' -m 'Skill: none - test'")
    got = CM.mark("origin/main", r)
    assert sorted(got) == ["ask:helstrom-local-map", "fault:helstrom:F039", "item:118.31"]
    rows = {x["id"]: x for x in map(json.loads, (r / "newworld/places/helstrom/walk-faults.jsonl").read_text().splitlines())}
    assert rows["F039"]["state"] == "cured" and rows["F039"]["log"][-1]["cure"]
    assert rows["F040"]["state"] == "open"                  # not named: never marked
    st = [json.loads(x) for x in (r / "docs/work-status.jsonl").read_text().splitlines() if x.strip()]
    done = [x for x in st if x["state"] == "done"]
    assert [x["item"] for x in done] == ["ask:helstrom-local-map:landed"] and done[0]["evidence"].endswith("the local map")
    # a card cured here is fixed, never started: a start row would show it "being worked on" after its fix
    assert [x for x in st if x["state"] == "start"] == []
    item = json.loads((r / "docs/owner-items.jsonl").read_text())
    assert item["commit"] and item["state"] == "doing"
    assert CM.mark("origin/main", r) == ["ask:helstrom-local-map"]   # a fault already cured, an item with its commit: once


def test_land_marks_in_the_same_push_and_the_lane_check_holds_the_rule():
    land = (Path(__file__).resolve().parents[1] / "land.sh").read_text()
    assert "card_marks.py mark origin/main" in land and land.index("card_marks.py mark") < land.index("push -q origin HEAD:main")
    gate = (Path(__file__).resolve().parents[1] / "land_gate.py").read_text()
    assert '"tooling/card_marks.py", "check", base' in gate and "def preflight" in gate


def test_a_change_that_names_no_card_says_so_in_one_line(tmp_path):
    r = repo(tmp_path)
    sh(r, f"{G} commit -q --allow-empty -m 'a tool change'")
    bad = CM.check("origin/main", r)
    assert len(bad) == 1 and bad[0].startswith("no card named")
    sh(r, f"{G} commit -q --allow-empty -m 'more' -m 'Cards: none - the admission code, no card of the board'")
    assert CM.check("origin/main", r) == []


def test_a_card_on_a_cards_line_is_said_and_shown_being_worked_on_never_fixed(tmp_path, capsys, monkeypatch):
    r = repo(tmp_path)
    sh(r, f"{G} commit -q --allow-empty -m 'the map' -m 'Cards: ask:helstrom-local-map'")
    assert CM.cards_line("origin/main", r) == ["ask:helstrom-local-map"]
    assert any("Cards:" in b and "Cures: ask:helstrom-local-map" in b for b in CM.check("origin/main", r))
    CM.mark("origin/main", r)
    st = [json.loads(x) for x in (r / "docs/work-status.jsonl").read_text().splitlines() if x.strip()]
    assert [x["state"] for x in st if x["item"] == "ask:helstrom-local-map"] == ["start"]


def test_a_cure_names_its_guard_and_its_skill_and_a_red_always_a_skill_changed_with_it(tmp_path):
    """Owner, chat, 2026-12-08: "Put something in place that somehow enforces you not to do the 'Cured once, with
    nothing stopping a repeat' thing again"."""
    r = repo(tmp_path)
    sh(r, f"{G} commit -q --allow-empty -m 'the frame' -m 'Cures: fault:helstrom:F039'")
    bad = CM.check("origin/main", r)
    assert any("Guard:" in b for b in bad) and any("Skill:" in b for b in bad)
    sh(r, f"{G} commit -q --amend --allow-empty -m 'the frame' -m 'Cures: fault:helstrom:F039' "
          "-m 'Guard: none - a one-off typo in one row' -m 'Skill: none - nothing a recipe would teach'")
    assert CM.check("origin/main", r) == []
    # a red of the shared test: Skill: none is refused; a skill file named and changed in that commit passes
    sh(r, f"{G} commit -q --allow-empty -m 'red' -m 'Cures: red-abc123' -m 'Guard: none - x' -m 'Skill: none - no'")
    assert any("not accepted for a red" in b for b in CM.check("origin/main", r))
    (r / ".claude/skills/place-doors").mkdir(parents=True)
    (r / ".claude/skills/place-doors/SKILL.md").write_text("a line\n")
    sh(r, f"git add -A && {G} commit -q --amend -m 'red' -m 'Cures: red-abc123' -m 'Guard: none - x' "
          "-m 'Skill: .claude/skills/place-doors/SKILL.md: a raised door takes its mesh link' "
          "-m 'Caused-by: no skill step - the skill is new'")
    assert CM.check("origin/main", r) == []


def test_the_landing_writes_each_cure_into_the_one_ledger(tmp_path, monkeypatch):
    r = repo(tmp_path)
    (r / "docs/red-lessons.jsonl").write_text(json.dumps({"id": "red-abc123", "key": "k", "state": "owed"}) + "\n")
    monkeypatch.setattr(CM, "_fix_steps", lambda card, cwd: [])
    sh(r, f"{G} commit -q --allow-empty -m 'fix' -m 'Cures: fault:helstrom:F039, red-abc123' -m 'Guard: none - g' "
          "-m 'Skill: .claude/skills/s/SKILL.md: line' -m 'Came-from: 5fe25bd47 moved the frame'")
    CM.mark("origin/main", r)
    rows = {x["id"]: x for x in map(json.loads, (r / "docs/red-lessons.jsonl").read_text().splitlines())}
    cure = next(x for x in rows.values() if x.get("kind") == "cure")
    assert cure["card"] == "fault:helstrom:F039" and cure["guard"] == "none - g" and cure["came_from"].startswith("5fe25bd47")
    assert rows["red-abc123"]["state"] == "closed" and rows["red-abc123"]["lesson"]["skill"].startswith(".claude/skills")


def test_a_named_skill_is_changed_in_the_commit_its_changed_lines_read_as_recipe_and_its_length_is_kept(tmp_path, monkeypatch):
    """Owner, chat, 2026-12-08: a skill is read whole and rewritten so the recipe prevents the fault, never a line
    added as a patchwork or a history."""
    r = repo(tmp_path)
    (r / ".claude/skills/s").mkdir(parents=True)
    (r / ".claude/skills/s/SKILL.md").write_text("# S\n\nA door stands in its frame.\n")
    sh(r, f"git add -A && {G} commit -qm skill")
    sh(r, "git push -q origin lane/x:main && git fetch -q origin")
    (r / ".claude/skills/s/SKILL.md").write_text("# S\n\nA door stands in its frame. Fixed 2026-12-08 for F039 (#118).\n")
    sh(r, f"git add -A && {G} commit -qm 'door' -m 'Cures: fault:helstrom:F039' -m 'Guard: none - x' "
          "-m 'Skill: .claude/skills/s/SKILL.md - read whole and rewritten so the recipe prevents this: a raised door keeps its frame' "
          "-m 'Caused-by: .claude/skills/s/SKILL.md - \"A door stands in its frame.\"'")
    bad = CM.check("origin/main", r)
    assert any("a date" in b for b in bad) and any("a fault id" in b for b in bad) and any("issue number" in b for b in bad)
    (r / ".claude/skills/s/SKILL.md").write_text("# S\n\nA door stands in its frame; a raised door takes its frame with it.\n")
    sh(r, f"git add -A && {G} commit -q --amend --no-edit")
    assert CM.check("origin/main", r) == []
    monkeypatch.setattr(CM, "_fix_steps", lambda card, cwd: [])
    CM.mark("origin/main", r)
    cure = next(json.loads(x) for x in (r / "docs/red-lessons.jsonl").read_text().splitlines() if '"cure"' in x)
    assert cure["skill_lines"] == [3, 3]


def test_a_walk_row_added_with_the_work_it_checks_is_born_fixed_at_the_landing(tmp_path):
    """F076 and F077 read "not started": rows added with their fix, by a faults.py that did not mark them."""
    r = repo(tmp_path)
    f = r / "newworld/places/helstrom/walk-faults.jsonl"
    new = [{"id": "F077", "state": "open", "unseen": True, "origin": {"kind": "new-scope"}, "log": []},
           {"id": "F078", "state": "open", "unseen": True, "origin": {"kind": "new-scope"}, "log": []},
           {"id": "F079", "state": "open", "still": 12, "origin": {"kind": "seen"}, "log": []}]
    f.write_text(f.read_text() + "".join(json.dumps(x) + "\n" for x in new))
    sh(r, f"git add -A && {G} commit -qm 'the hatch, its walk row' -m 'Open: fault:helstrom:F078 - its ladder still owed'")
    got = CM.mark("origin/main", r)
    assert got == ["fault:helstrom:F077"]
    rows = {x["id"]: x for x in map(json.loads, f.read_text().splitlines())}
    assert rows["F077"]["look"] and "born with its fix" in rows["F077"]["note"]
    assert not rows["F078"].get("look") and not rows["F079"].get("look") and not rows["F039"].get("look")
    assert CM.mark("origin/main", r) == []   # once


def test_a_cure_of_a_fault_with_trials_names_its_trials_file(tmp_path):
    """2026-12-10, the owner: the walk runs trials of a fault's cause in the game so the next cure is the right one."""
    r = repo(tmp_path)
    (r / "newworld/places/helstrom/walk-trials-F039.md").write_text("| 1 | ... |\n")
    sh(r, f"git add -A && {G} commit -q -m 'trials' && {G} commit -q --allow-empty -m 'the frame' "
          "-m 'Cures: fault:helstrom:F039' -m 'Guard: none - a one-off' -m 'Skill: none - nothing to teach'")
    assert any("Trials: newworld/places/helstrom/walk-trials-F039.md" in b for b in CM.check("origin/main", r))
    sh(r, f"{G} commit -q --amend --allow-empty -m 'the frame' -m 'Cures: fault:helstrom:F039' -m 'Guard: none - a one-off' "
          "-m 'Skill: none - nothing to teach' -m 'Trials: newworld/places/helstrom/walk-trials-F039.md'")
    assert CM.check("origin/main", r) == []


def test_a_skill_line_naming_a_skill_that_does_not_exist_is_refused(tmp_path):
    """Three cure rows named place-routines after it was renamed: their lessons could not be traced."""
    r = repo(tmp_path)
    (r / "x.txt").write_text("x\n")
    sh(r, f"git add -A && {G} commit -qm 'x' -m 'Cures: fault:helstrom:F088' -m 'Guard: none - x' "
          "-m 'Skill: .claude/skills/place-routines/SKILL.md - read whole and rewritten so the recipe prevents this: y'")
    bad = CM.check("origin/main", r)
    assert any("names a skill that does not exist" in b for b in bad), bad


def test_a_cure_says_which_step_of_its_skill_caused_the_fault_and_rewrites_it_there(tmp_path):
    """Owner, chat, 2026-12-11: "We must do this every time we find one of our skills causing a fault": the step that
    produced the fault is named and rewritten where it stands, never only new recipe added beside it."""
    r = repo(tmp_path)
    (r / ".claude/skills/s").mkdir(parents=True)
    (r / ".claude/skills/s/SKILL.md").write_text("# S\n\n## Fires\n\nA camp fire goes by every hall.\n")
    sh(r, f"git add -A && {G} commit -qm skill")
    sh(r, "git push -q origin lane/x:main && git fetch -q origin")
    sk = "-m 'Skill: .claude/skills/s/SKILL.md - read whole and rewritten so the recipe prevents this: fires go outdoors'"
    (r / ".claude/skills/s/SKILL.md").write_text("# S\n\n## Fires\n\nA camp fire goes by every hall.\n\nA hold has no camp fire.\n")
    sh(r, f"git add -A && {G} commit -qm fire -m 'Cures: fault:helstrom:F039' -m 'Guard: none - x' {sk}")
    assert any("Caused-by" in b for b in CM.check("origin/main", r))                  # no step named
    sh(r, f"{G} commit -q --amend -m fire -m 'Cures: fault:helstrom:F039' -m 'Guard: none - x' {sk} "
          "-m 'Caused-by: .claude/skills/s/SKILL.md - \"A camp fire goes by every hall.\"'")
    assert any("only gains lines" in b for b in CM.check("origin/main", r))           # additions only
    (r / ".claude/skills/s/SKILL.md").write_text("# S\n\n## Fires\n\nA camp fire goes by an outdoor hall, never in a hold.\n")
    sh(r, f"git add -A && {G} commit -q --amend --no-edit")
    assert CM.check("origin/main", r) == []                                           # the step rewritten where it stands
    sh(r, f"{G} commit -q --amend -m fire -m 'Cures: fault:helstrom:F039' -m 'Guard: none - x' {sk} "
          "-m 'Caused-by: .claude/skills/s/SKILL.md - \"A fire goes in the hold.\"'")
    assert any("is not in" in b for b in CM.check("origin/main", r))                  # a step the skill never said
    sh(r, f"{G} commit -q --amend -m fire -m 'Cures: fault:helstrom:F039' -m 'Guard: none - x' {sk} "
          "-m 'Caused-by: .claude/skills/s/SKILL.md - ## Fires'")
    assert CM.check("origin/main", r) == []                                           # by its heading


def test_the_lane_check_refuses_a_guard_with_no_test_file(tmp_path):
    r = repo(tmp_path)
    (r / "tools/tests").mkdir(parents=True)
    (r / "tools/tests/test_x.py").write_text("")
    sh(r, f"git add -A && {G} commit -q -m 'fix' -m 'Cures: fault:helstrom:F039' -m 'Guard: the check catches it' "
          "-m 'Skill: none - no step'")
    assert any("names no test file" in b for b in CM.check("origin/main", r))
    sh(r, f"{G} commit -q --amend --allow-empty -m 'fix' -m 'Cures: fault:helstrom:F039' "
          "-m 'Guard: the check catches it; test tools/tests/test_x.py' -m 'Skill: none - no step'")
    assert CM.check("origin/main", r) == []


def test_a_rewritten_step_whose_line_begins_with_a_flag_counts_as_removed(tmp_path):
    """red-be2414's cure: the rewritten line began "--still N", and its diff line "---still" was read as a header."""
    r = repo(tmp_path)
    (r / ".claude/skills/s").mkdir(parents=True)
    (r / ".claude/skills/s/SKILL.md").write_text("# S\n\nJudge it with `seen <card>\n--still N`. A card unjudged stays.\n")
    sh(r, f"git add -A && {G} commit -qm skill")
    sh(r, "git push -q origin lane/x:main && git fetch -q origin")
    (r / ".claude/skills/s/SKILL.md").write_text("# S\n\nJudge it with `seen <card>\n--still N`. A card unjudged is skipped.\n")
    sh(r, f"git add -A && {G} commit -qm s -m 'Cures: red-x' -m 'Guard: none - x' "
          "-m 'Skill: .claude/skills/s/SKILL.md - read whole and rewritten so the recipe prevents this: y' "
          "-m 'Caused-by: .claude/skills/s/SKILL.md - \"A card unjudged stays.\"'")
    assert not any("only gains lines" in b for b in CM.check("origin/main", r))


def test_an_ask_slug_with_a_colon_is_one_card():
    import card_marks as CM
    assert CM.CARD.findall("ask:tool:update-wipes-mcm-settings, ask:i124-5") == [
        "ask:tool:update-wipes-mcm-settings", "ask:i124-5"]


def _stage_skill(r, text):
    sk = r / ".claude/skills/s/SKILL.md"
    sk.parent.mkdir(parents=True, exist_ok=True)
    sk.write_text("A camp fire goes by every hall.\nA door stands in its frame.\n")
    sh(r, f"git add -A && {G} commit -qm skill")
    sk.write_text(text)
    sh(r, "git add -A")


SKL = "Skill: .claude/skills/s/SKILL.md - read whole and rewritten so the recipe prevents this: x"


def test_the_commit_message_hook_applies_the_lane_checks_rules(tmp_path):
    r = repo(tmp_path)
    _stage_skill(r, "A fire goes in the hold.\nA door stands in its frame.\n")
    base = "fix\n\nCures: fault:helstrom:F039\n"
    assert CM.message_faults("no cure at all", r) == []
    assert any("Guard:" in b for b in CM.message_faults(base, r))                                   # no Guard line
    g = base + "Guard: none - x\n"
    assert any("add `Skill:" in b for b in CM.message_faults(g, r))                                 # no Skill line
    gs = g + SKL + "\n"
    miss = CM.message_faults(gs, r)
    assert any("Caused-by" in b and "paste: `Caused-by: .claude/skills/s/SKILL.md" in b for b in miss)   # says what to paste
    bad = CM.message_faults(gs + 'Caused-by: .claude/skills/s/SKILL.md - "A camp fires goes by every hall."\n', r)
    assert any("not in" in b and "A camp fire goes by every hall." in b for b in bad)               # the verbatim line shown
    assert CM.message_faults(gs + 'Caused-by: .claude/skills/s/SKILL.md - "A camp fire goes by every hall."\n', r) == []


def test_the_installed_hook_refuses_a_bad_message_and_lets_a_good_one_through(tmp_path):
    r = repo(tmp_path)
    (r / "tooling").mkdir()
    sh(r, f"cp {Path(CM.__file__)} tooling/card_marks.py")
    (r / "t.txt").write_text("x")
    sh(r, "git add -A")
    hook = r / ".git/hooks/commit-msg"
    hook.write_text(f'#!/usr/bin/env bash\npython3 "{Path(CM.__file__)}" msg "$1"\n')
    hook.chmod(0o755)
    p = subprocess.run(["bash", "-c", f"{G} commit -q -m x -m 'Cures: fault:helstrom:F039'"], cwd=r, capture_output=True, text=True)
    assert p.returncode != 0 and "Guard:" in p.stderr
    sh(r, f"{G} commit -q -m x -m 'Cures: fault:helstrom:F039' -m 'Guard: none - x' -m 'Skill: none - nothing to teach'")


def test_a_rebase_reword_is_judged_as_an_amend():
    assert CM.rewrites_head("rebase (reword)") and CM.rewrites_head("commit (amend)")
    assert not CM.rewrites_head("commit") and not CM.rewrites_head("rebase (pick)")


def test_a_cures_card_not_on_the_board_or_in_the_walk_is_refused():
    root = Path(__file__).resolve().parents[2]
    assert CM.unknown(["ask:i131-gideon-cast", "fault:jal-veesa:F001"], root) == []
    bad = CM.unknown(["ask:i131-no-such-card", "fault:jal-veesa:F999"], root)
    assert len(bad) == 2 and "not a card of the board" in bad[0]


def test_a_landing_marks_the_asks_it_names_anywhere_in_its_message(tmp_path, monkeypatch):
    r = repo(tmp_path)
    (r / "docs/owner-items.jsonl").write_text("".join(json.dumps({"kind": "item", "issue": 131, "k": k, "state": "open"}) + "\n" for k in (50, 52, 53)))
    monkeypatch.setattr(CM, "_fix_steps", lambda card, cwd: [f"{card}:landed"] if card.startswith("ask:") else [])
    sh(r, f"echo a > a && git add -A && {G} commit -qm 'How Skyrim makes its assets (#131 items 50, 52); ask:room-look-speed' "
          "-m 'Open: item:131.53 - the kit is not cut yet' -m 'towards #131 item 53'")
    sh(r, f"echo '{{}}' >> docs/asks.jsonl && git add -A && {G} commit -qm 'Owner #131 item 54 recorded, i131-55 started'")   # a record only
    got = CM.mark("origin/main", r)
    assert set(got) == {"ask:i131-50", "ask:i131-52", "item:131.50", "item:131.52", "ask:room-look-speed"}
    assert CM.mentioned("origin/main", r) == {}      # settled: named again, never marked again


def test_a_range_of_items_or_another_number_is_no_card(tmp_path):
    r = repo(tmp_path)
    sh(r, f"echo a > a && git add -A && {G} commit -qm 'Rulings on #131 items 47-56 and #131 reconciled; 131 items checked'")
    assert CM.mentioned("origin/main", r) == {}


def test_an_ask_met_by_places_at_their_bar_is_marked_by_the_landing_that_brings_them_there(tmp_path, monkeypatch):
    sys.path.insert(0, str(CM.ROOT / "tooling"))
    import place_progress as P
    monkeypatch.setattr(P, "STATE", tmp_path / "state")
    monkeypatch.setattr(CM, "_fix_steps", lambda card, cwd: [f"{card}:landed"])
    d = tmp_path / "docs" / "place-progress"
    d.mkdir(parents=True)
    (tmp_path / "docs" / "work-status.jsonl").write_text("")
    (d / "places.json").write_text('[{"id": "a", "name": "A", "owner": [], "kit": []}, {"id": "b", "name": "B", "owner": [], "kit": []}]')
    (tmp_path / "docs" / "place-cards.json").write_text('{"both": {"places": ["a", "b"], "items": ["rooms", "main"], "also": {"read": "a cold read"}},'
                                                       ' "rooms": {"places": "all", "items": ["rooms"], "also": {}}}')
    say = lambda p, v: (d / f"{p}.json").write_text(json.dumps({"place": p, "items": {"rooms": {**v, "at": "2026-12-25T00:00:00Z"}}}))   # noqa: E731
    say("a", {"pct": 90})
    say("b", {"pct": 89})
    assert CM.at_the_bar(tmp_path, "now") == []
    say("b", {"none": True})
    assert CM.at_the_bar(tmp_path, "now") == ["ask:rooms"]                 # neither place is on main yet
    for p in "ab":
        (tmp_path / "newworld" / "places" / p).mkdir(parents=True)
        (tmp_path / "newworld" / "places" / p / "place.json").write_text("{}")
    assert CM.at_the_bar(tmp_path, "now") == [] and P.cards(tmp_path)["both"][1] == ["read: a cold read"]
    with pytest.raises(SystemExit):
        P.state_card("both", "reed", "x", "me", 0.0, tmp_path)
    P.state_card("ask:both", "read", "read.md, no fault left", "me", 0.0, tmp_path)
    assert CM.at_the_bar(tmp_path, "now") == ["ask:both"] and CM.at_the_bar(tmp_path, "now") == []   # once
    assert "no fault left (me)" in (tmp_path / "docs" / "work-status.jsonl").read_text()
    say("b", {"pct": 80})
    assert CM.at_the_bar(tmp_path, "later") == ["ask:both (open again)", "ask:rooms (open again)"] and CM.at_the_bar(tmp_path, "later") == []
    last = json.loads((tmp_path / "docs" / "work-status.jsonl").read_text().splitlines()[-1])
    assert last["state"] == "open" and "b rooms 80 of 90" in last["evidence"]
    say("b", {"pct": 90})
    assert CM.at_the_bar(tmp_path, "later") == ["ask:both", "ask:rooms"]


def test_a_card_judged_by_a_check_waits_for_every_place_the_check_can_judge(tmp_path, monkeypatch):
    sys.path.insert(0, str(CM.ROOT / "tooling"))
    import place_progress as P
    monkeypatch.setattr(P, "STATE", tmp_path / "state")
    monkeypatch.setattr(CM, "_fix_steps", lambda card, cwd: [f"{card}:landed"])
    found = {"a": [], "b": None}
    monkeypatch.setattr(P, "_breaks", lambda check, place, root: found[place])
    (tmp_path / "docs" / "place-progress").mkdir(parents=True)
    (tmp_path / "docs" / "work-status.jsonl").write_text('{"item": "ask:hand:landed", "state": "done"}\n')
    (tmp_path / "docs" / "place-progress" / "places.json").write_text('[{"id": "a", "name": "A", "owner": [], "kit": []}, {"id": "b", "name": "B", "owner": [], "kit": []}]')
    (tmp_path / "docs" / "place-cards.json").write_text('{"whose": {"places": "all", "items": [], "checks": ["whose"], "also": {}},'
                                                       ' "hand": {"places": ["a"], "items": [], "checks": ["whose"], "also": {"read": "a cold read"}}}')
    assert CM.at_the_bar(tmp_path, "now") == []                              # b has no rooms to judge: not known; a hand's mark stands
    found["b"] = ["room 3 shows nothing of its owner"]
    assert "b whose: 1, room 3" in P.cards(tmp_path)["whose"][1][0]
    found["b"] = []
    assert CM.at_the_bar(tmp_path, "now") == ["ask:whose"]


def test_a_cure_matches_its_card_under_both_spellings(tmp_path, monkeypatch):
    """An ask whose slug begins `fault:` is named `Cures: fault:<slug>` too: the landing marks it and writes its cure."""
    assert CM.cards_in("fault:water-models-of-bmv, ask:fault:water-models-of-bmv, fault:helstrom:F039") == [
        "ask:fault:water-models-of-bmv", "ask:fault:water-models-of-bmv", "fault:helstrom:F039"]
    r = repo(tmp_path)
    monkeypatch.setattr(CM, "_fix_steps", lambda card, cwd: [f"{card}:landed"])
    sh(r, f"{G} commit -q --allow-empty -m 'water' -m 'Cures: fault:water-models-of-bmv' -m 'Guard: none - g' -m 'Skill: none - s'")
    assert CM.mark("origin/main", r) == ["ask:fault:water-models-of-bmv"]
    st = [json.loads(x) for x in (r / "docs/work-status.jsonl").read_text().splitlines()]
    assert [x["item"] for x in st] == ["ask:fault:water-models-of-bmv:landed"]
    assert json.loads((r / "docs/red-lessons.jsonl").read_text())["card"] == "ask:fault:water-models-of-bmv"


def test_an_owner_item_recorded_done_closes_the_making_of_its_ask_card_and_never_its_look_in_the_game(tmp_path):
    import projection as P
    r = repo(tmp_path)
    (r / "docs/asks.jsonl").write_text(json.dumps({"slug": "i118-31", "title": "t", "steps": ["landed", "seen"]}) + "\n")
    assert P.item_marks(r) == [] and not CM.settled("ask:i118-31", r)
    (r / "docs/owner-items.jsonl").write_text(json.dumps(
        {"kind": "item", "issue": 118, "k": 31, "state": "done", "commit": "abc123def", "confirm": "url",
         "confirmed_at": "2026-12-30T10:00:00Z"}) + "\n")
    pile = {"items": [{"id": f"ask:i118-31:{s}", "done_by": {}} for s in ("landed", "seen")]}
    assert set(P.pile_done(r, pile)) == {"ask:i118-31:landed"}
    assert all(m["evidence"] == "owner item 118.31 recorded done: abc123def url" for m in P.load_marks(r))
    # the day it was really made stands: the confirming comes later, often after the update that carried it
    (r / "docs/work-status.jsonl").write_text(json.dumps(
        {"item": "ask:i118-31:landed", "state": "done", "evidence": "abc", "at": "2026-12-20T00:00:00Z"}) + "\n")
    assert [m["at"] for m in P.load_marks(r)] == ["2026-12-20T00:00:00Z"]
    # a reopening after it is done opens the step again
    (r / "docs/work-status.jsonl").write_text(json.dumps(
        {"item": "ask:i118-31:landed", "state": "open", "evidence": "reopened: x", "at": "2027-01-01T00:00:00Z"}) + "\n")
    assert P.pile_done(r, pile) == {}
