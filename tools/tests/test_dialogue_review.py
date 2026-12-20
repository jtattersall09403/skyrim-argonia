"""The dialogue review's steps on a small tree in a tmp dir."""
import json
from pathlib import Path

import pytest

from tools.dialogue_review import steps
from tools.dialogue_review.__main__ import main


@pytest.fixture
def tree(tmp_path):
    t = tmp_path / "tree"
    (t / "newworld/story/talk/pl").mkdir(parents=True)
    (t / "newworld/story/talk/pl/a.tsv").write_text("t.one\tThe same line.\nt.two\tOnly here.\n")
    (t / "newworld/story/talk/pl/b.tsv").write_text("t.one\tThe same line.\n")
    (t / "newworld/story/quests/main").mkdir(parents=True)
    (t / "newworld/story/quests/main/q1.yaml").write_text(
        "code: Q1\nstages:\n- id: 10\n  journalText: The same line.\n  objectives:\n  - objectiveText: Go there.\n")
    (t / "story/data/quest_lines").mkdir(parents=True)
    (t / "story/data/quest_lines/q1.json").write_text(json.dumps(
        {"topic.q1": {"speaker": "npc.x", "infos": [{"prompt": "Why?", "lines": ["Because.", "The same line."]}]}}))
    (t / "story/data/quest_lines/zz.json").write_text(json.dumps({"topic.zz": {"speaker": "n", "infos": [{"lines": ["No."]}]}}))
    (t / "newworld/story/scenes").mkdir(parents=True)
    (t / "newworld/story/scenes/pl.yaml").write_text(
        "place: pl\nscenes:\n- id: s1\n  lines:\n  - - a.1\n    - Only here.\n  - - a.2\n    - Spoken twice.\n")
    return t


def run_all(tmp_path, tree):
    run = tmp_path / "run"
    main(["collect", "--run", str(run), "--tree", str(tree)])
    main(["fold", "--run", str(run)])
    return run


def test_collect_and_fold(tmp_path, tree, capsys):
    run = run_all(tmp_path, tree)
    out = capsys.readouterr().out
    allj = json.loads((run / "all.json").read_text())
    assert {l["store"] for l in allj} == {"talk", "quest_lines", "quest", "scene"}
    assert not any("zz.json" in l["id"] for l in allj)      # no quest record: not compiled
    folded = json.loads((run / "folded.json").read_text())
    same = [e for e in folded if e["text"] == "The same line."][0]
    assert len(same["copies"]) == 4 and same["key"].startswith("u")
    assert "surplus" in out and "The same line" not in out


def test_resume_skips(tmp_path, tree, capsys):
    run = run_all(tmp_path, tree)
    capsys.readouterr()
    (run / "all.json").write_text("[]")
    main(["collect", "--run", str(run), "--tree", str(tree)])
    assert "skipped" in capsys.readouterr().out and (run / "all.json").read_text() == "[]"


def test_gather_keeps_only_flags_both_readers_agree_on(tmp_path, tree, capsys):
    run = run_all(tmp_path, tree)
    k = json.loads((run / "folded.json").read_text())[0]["key"]
    main(["batch-read", "--run", str(run), "--size", "100"])
    r1 = run / "r1"
    (r1 / "read01.a.out").write_text(f"[{k}] | B01-personification | why\n  u 0002|B02|x\nu0003 | B05 | y\n"
                                     "u0004 | taste | no rule\nu9999 | B03 | y\nnot a row\n")
    (r1 / "read01.b.out").write_text(f"{k} | B01 | other why\nu0002 | B03 | x\n")
    steps.gather(run)
    flags = json.loads((r1 / "flags.json").read_text())
    assert set(flags) == {k} and flags[k][0]["ban"] == "B01"
    single = {(s["key"], s["ban"]) for s in json.loads((r1 / "single.json").read_text())}
    assert single == {("u0002", "B02"), ("u0002", "B03"), ("u0003", "B05")}
    out = capsys.readouterr().out
    assert "1 rows with no listed rule dropped" in out and "unmatched" in out


def test_gather_refuses_a_batch_read_once(tmp_path, tree):
    run = run_all(tmp_path, tree)
    main(["batch-read", "--run", str(run)])
    (run / "r1" / "read01.a.out").write_text("u0001 | B01 | x\n")
    with pytest.raises(SystemExit):
        steps.gather(run)


def test_reader_brief_carries_rules_and_knows(tmp_path, tree):
    run = run_all(tmp_path, tree)
    kn = tmp_path / "knows.md"
    kn.write_text("- Argonian\n- Gideon\n")
    main(["batch-read", "--run", str(run), "--knows", str(kn)])
    t = (run / "r1" / "read01.txt").read_text()
    assert "- B04: Name nothing the player cannot know yet" in t and "- Gideon" in t and "only by them" in t


def test_run_folder_is_durable_and_named_by_the_tool(tmp_path, monkeypatch):
    monkeypatch.setattr(steps, "STATE", tmp_path / "state")
    assert steps.run_dir(None, "gideon") == tmp_path / "state" / "gideon"
    with pytest.raises(SystemExit):
        steps.run_dir(Path.home() / ".argonia/scratch/x/run", None)
    with pytest.raises(SystemExit):
        steps.run_dir(None, None)


def _round(run, tree, n, flagged: dict, rewrites: dict):
    main(["batch-read", "--run", str(run), "--round", str(n)])
    rd = run / f"r{n}"
    rows = "".join(f"{k} | {b} | w\n" for k, b in flagged.items())
    for t in rd.glob("read[0-9]*.txt"):
        t.with_suffix(".a.out").write_text(rows)
        t.with_suffix(".b.out").write_text(rows)
    main(["gather", "--run", str(run), "--round", str(n)])
    main(["batch-rewrite", "--run", str(run), "--round", str(n)])
    (rd / "rw01.out.json").write_text(json.dumps(rewrites))
    main(["apply", "--run", str(run), "--tree", str(tree), "--round", str(n)])


def test_rounds_read_changed_lines_only_and_stop(tmp_path, tree, capsys):
    run = run_all(tmp_path, tree)
    folded = json.loads((run / "folded.json").read_text())
    only = [e for e in folded if e["text"] == "Only here."][0]["key"]
    same = [e for e in folded if e["text"] == "The same line."][0]["key"]
    _round(run, tree, 1, {only: "B05", same: "B53"}, {only: "Changed here.", same: "Changed once."})
    cmap = json.loads((run / "r1" / "changed_map.json").read_text())
    assert set(cmap) == {only, same} and len(cmap[same]["copies"]) == 4
    assert main_rc(["verdict", "--run", str(run)]) == 3
    _round(run, tree, 2, {only: "B05"}, {only: "Changed again."})
    r2 = (run / "r2" / "read01.txt").read_text()
    assert "Changed here." in r2 and "Spoken twice." not in r2          # only the changed lines are read again
    assert "Changed again." in (tree / "newworld/story/talk/pl/a.tsv").read_text()
    assert main_rc(["verdict", "--run", str(run)]) == 3                # 2 agreed, then 1: shrinking
    _round(run, tree, 3, {only: "B05"}, {})
    assert main_rc(["verdict", "--run", str(run)]) == 0                # 1 then 1: no shrink, stop
    left = json.loads((run / "left.json").read_text())
    assert [(r["key"], r["rule"], r["agreed"]) for r in left] == [(only, "B05", True)]


def main_rc(argv):
    try:
        main(argv)
    except SystemExit as e:
        return e.code
    return 0


def test_apply_to_all_copies_and_moved(tmp_path, tree):
    run = run_all(tmp_path, tree)
    folded = json.loads((run / "folded.json").read_text())
    same = [e for e in folded if e["text"] == "The same line."][0]["key"]
    only = [e for e in folded if e["text"] == "Only here."][0]["key"]
    a = tree / "newworld/story/talk/pl/a.tsv"
    a.write_text("t.new\tNew row.\n" + a.read_text())
    (run / "r1").mkdir()
    (run / "r1" / "rw01.out.json").write_text(json.dumps({f"[{same}]": "Changed once.", only: "Changed too."}))
    main(["apply", "--run", str(run), "--tree", str(tree)])
    ch = json.loads((run / "r1" / "changed.json").read_text())
    assert len(ch) == 4 + 2
    assert "Changed once." in a.read_text() and "Changed too." in a.read_text()
    assert "Changed once." in (tree / "newworld/story/quests/main/q1.yaml").read_text()
    assert "Changed once." in (tree / "story/data/quest_lines/q1.json").read_text()
    main(["apply", "--run", str(run), "--tree", str(tree)])
    assert len(json.loads((run / "r1" / "changed.json").read_text())) == 6


def test_apply_refuses_changed_copy(tmp_path, tree):
    run = run_all(tmp_path, tree)
    key = [e for e in json.loads((run / "folded.json").read_text()) if e["text"] == "Only here."][0]["key"]
    (tree / "newworld/story/talk/pl/a.tsv").write_text("t.two\tSomeone edited this.\n")
    (tree / "newworld/story/scenes/pl.yaml").write_text("place: pl\nscenes:\n- id: s1\n  lines:\n  - - a.1\n    - Edited.\n")
    (run / "r1").mkdir()
    (run / "r1" / "rw01.out.json").write_text(json.dumps({key: "New."}))
    main(["apply", "--run", str(run), "--tree", str(tree)])
    assert len(json.loads((run / "r1" / "refused.json").read_text())) == 2
    assert json.loads((run / "r1" / "changed.json").read_text()) == []


def test_status_prints_counts_only(tmp_path, tree, capsys):
    run = run_all(tmp_path, tree)
    main(["batch-read", "--run", str(run), "--size", "3"])
    assert len(list((run / "r1").glob("read0*.txt"))) == 2
    main(["status", "--run", str(run)])
    out = capsys.readouterr().out
    assert "r1: read batches 2" in out and "Only here" not in out


OWING_QS = ("decides", "severity", "does_what", "for_whom", "how_long", "ends", "pays")
BD_QS = ("judged_by", "how_long", "owed_first", "buyer", "owed_now", "does_what")


def _eb(tmp_path, tree, rows):
    run = run_all(tmp_path, tree)
    lst = tmp_path / "l.tsv"
    lst.write_text("\n".join(rows) + "\n")
    main(["explain-back", "--run", str(run), "--tree", str(tree), "--list", str(lst)])
    return run


def test_explain_batch_hides_answers_and_gives_previous(tmp_path, tree):
    run = _eb(tmp_path, tree, ["newworld/story/talk/pl/a.tsv:2\towing"])
    b = (run / "eb01.txt").read_text()
    assert "BEFORE: The same line." in b and "LINE: Only here." in b
    assert "Who decides the punishment?" in b and "labour-and-bondage" not in b
    assert "Who bought the debt?" not in b


def test_explain_check_fails_question_mark_passes_full(tmp_path, tree, capsys):
    run = _eb(tmp_path, tree, ["x1\towing\tText.\tBefore.", "x2\tbought-debt\tOther.\t"])
    full = {q: "a" for q in OWING_QS}
    part = {"judged_by": "a", "how_long": "a", "owed_first": "a", "buyer": "?", "owed_now": "a", "does_what": ""}
    (run / "eb01.out.jsonl").write_text(
        json.dumps({"id": "x1", "answers": full}) + "\n" + json.dumps({"id": "x2", "answers": part}) + "\n")
    main(["explain-check", "--run", str(run)])
    out = capsys.readouterr().out
    assert "passed 1, failed 1 ['x2']" in out
    res = {r["id"]: r["missing"] for r in json.loads((run / "explain.json").read_text())}
    assert res["x1"] == [] and res["x2"] == ["buyer", "does_what"]


def test_explain_check_states(tmp_path, tree, capsys):
    run = _eb(tmp_path, tree, ["y1\towing\tThe  elders SET it.\tHe was taken.", "y2\tbought-debt\tOther.\t",
                              "y3\tbought-debt\tOther.\t"])
    qs = BD_QS
    ok = {q: {"state": "stated", "quote": "other.", "answer": "a"} for q in qs}
    inf = dict(ok, buyer={"state": "inferred", "quote": "", "answer": "a"})
    fake = dict(ok, buyer={"state": "stated", "quote": "not in the text", "answer": "a"})
    full = {q: {"state": "stated", "quote": "he was taken.", "answer": "a"} for q in
            OWING_QS}
    (run / "eb01.out.jsonl").write_text("".join(json.dumps(o) + "\n" for o in (
        {"id": "y1", "answers": full}, {"id": "y2", "answers": inf}, {"id": "y3", "answers": fake})))
    main(["explain-check", "--run", str(run)])
    out = capsys.readouterr().out
    assert "passed 1, failed 2 ['y2', 'y3']" in out
    assert "buyer inferred" in out and "buyer quote-not-in-text" in out
    res = {r["id"]: r["failed"] for r in json.loads((run / "explain.json").read_text())}
    assert res["y1"] == {} and res["y2"] == {"buyer": "inferred"}


def test_explain_inline_rows(tmp_path, tree):
    run = _eb(tmp_path, tree, ["p1\towing\tThe elders set it.\tHe was taken."])
    b = (run / "eb01.txt").read_text()
    assert "BEFORE: He was taken." in b and "LINE: The elders set it." in b


def test_sample_seeded(tmp_path, tree):
    from tools.dialogue_review import sample
    ls = [{"id": f"i{n}", "store": "talk", "speaker": "s", "topic": "talk.greet-friend",
           "text": f"The elders gave a sentence of {n} days of labour."} for n in range(20)]
    a = sample.pick(ls, 1, ["of 3 days"])
    assert a == sample.pick(ls, 1, ["of 3 days"]) and not any("of 3 days" in l["text"] for _, l in a)
    assert sum(k == "owing" for k, _ in a) == 8


def test_sample_classes():
    from tools.dialogue_review import sample
    q = lambda i, st, topic, text: {"id": i, "store": st, "speaker": "npc.x", "topic": topic, "text": text}
    prompt = q("f.json#/t/infos[0]/prompt", "quest_lines", "topic.mn01-where", "Where is the debt of days?")
    obj = q("q.yaml#stages[0]/objectives[0]/objectiveText", "quest", "stage 10 objective", "Go west by the road.")
    journal = q("q.yaml#stages[0]/journalText", "quest", "stage 10", "An Owing of ten days of labour.")
    line = q("f.json#/t/infos[0]/lines[0]", "quest_lines", "topic.mn01-where", "Walk the west road.")
    owing = q("a.tsv:1", "talk", "talk.work", "She is under an Owing.")
    assert not sample.spoken(prompt) and not sample.spoken(journal) and not sample.spoken(obj)
    assert not sample.is_direction(obj) and not sample.is_direction(prompt) and sample.is_direction(line)
    got = sample.pick([prompt, obj, journal, line, owing], 1, [])
    assert [(k, l["id"]) for k, l in got if k == "owing"] == [("owing", "a.tsv:1")]
    assert prompt["id"] not in [l["id"] for _, l in got]
    assert ("direction", obj["id"]) not in [(k, l["id"]) for k, l in got]
