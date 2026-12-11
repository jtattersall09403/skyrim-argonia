"""The review's unit is the whole answer: every batch carries a topic's rows together, with the prompt."""
import json

import pytest

from tools.dialogue_review import answers, sample
from tools.dialogue_review.__main__ import main

ROWS = ["My name is Hara-Jeel. The Vicecanon's court sentenced me to three hundred days.",
        "I came up on the barge beside you.",
        "The Vicecanon's court sentenced me for that debt."]
GREET = ["Well met, friend.", "Hello there."]


@pytest.fixture
def tree(tmp_path):
    t = tmp_path / "tree"
    (t / "newworld/story/talk/pl").mkdir(parents=True)
    (t / "newworld/story/talk/topics.json").write_text(json.dumps({"talk.self": "Yourself", "talk.greet-friend": "(greeting)"}))
    (t / "newworld/story/talk/pl/a.tsv").write_text(
        "".join(f"talk.self\t{r}\n" for r in ROWS) + "".join(f"talk.greet-friend\t{g}\n" for g in GREET))
    (t / "newworld/story/quests/main").mkdir(parents=True)
    (t / "newworld/story/quests/main/q1.yaml").write_text("code: Q1\nstages: []\n")
    (t / "story/data/quest_lines").mkdir(parents=True)
    (t / "story/data/quest_lines/q1.json").write_text(json.dumps(
        {"topic.q1": {"speaker": "npc.x", "infos": [{"prompt": "Who are you?", "lines": ROWS}]}}))
    return t


def prep(tmp_path, tree):
    run = tmp_path / "run"
    main(["collect", "--run", str(run), "--tree", str(tree)])
    main(["fold", "--run", str(run), "--tree", str(tree)])
    return run


def test_fold_is_per_answer_and_greetings_are_alternatives(tmp_path, tree):
    run = prep(tmp_path, tree)
    f = json.loads((run / "folded.json").read_text())
    three = [e for e in f if e["rows"] == ROWS]
    assert len(three) == 1 and len(three[0]["copies"]) == 2        # the talk answer and the quest answer fold
    assert {e["prompt"] for e in f if e["rows"] == ROWS} == {"Yourself"}
    assert sorted(e["rows"][0] for e in f if e["rows"][0] in GREET) == sorted(GREET)
    assert all(len(e["rows"]) == 1 for e in f if e["rows"][0] in GREET)


def test_read_batch_carries_every_row_and_the_prompt(tmp_path, tree):
    run = prep(tmp_path, tree)
    main(["batch-read", "--run", str(run), "--size", "100"])
    b = (run / "read01.txt").read_text()
    assert "against the prompt the player chose" in b.replace("\n", " ") and "restates a fact" in b
    line = [l for l in b.splitlines() if "I came up on the barge" in l]
    assert len(line) == 1 and "| Yourself | 1: My name is" in line[0] and "2: I came up" in line[0] and "3: The Vicecanon" in line[0]
    assert not any(l.startswith("u") and "Hello there." in l and "Well met" in l for l in b.splitlines())


def test_rewrite_batch_and_apply_whole_answer(tmp_path, tree):
    run = prep(tmp_path, tree)
    f = json.loads((run / "folded.json").read_text())
    key = [e for e in f if e["rows"] == ROWS][0]["key"]
    (run / "flags.json").write_text(json.dumps({key: [{"ban": "B01", "why": "x"}]}))
    main(["batch-rewrite", "--run", str(run), "--tree", str(tree)])
    e = json.loads((run / "rw01.json").read_text())["entries"][0]
    assert e["rows"] == ROWS and e["prompt"] == "Yourself"
    new = ["My name is Hara-Jeel. The Vicecanon's court sentenced me to three hundred days, and I work them off.",
           "I came up on the barge beside you."]
    (run / "rw01.out.json").write_text(json.dumps({key: new}))
    main(["apply", "--run", str(run), "--tree", str(tree)])
    assert [r for r in (tree / "newworld/story/talk/pl/a.tsv").read_text().splitlines()][:3] == [
        f"talk.self\t{new[0]}", f"talk.self\t{new[1]}", f"talk.greet-friend\t{GREET[0]}"]
    assert json.loads((tree / "story/data/quest_lines/q1.json").read_text())["topic.q1"]["infos"][0]["lines"] == new


def test_apply_refuses_when_the_answer_moved(tmp_path, tree):
    run = prep(tmp_path, tree)
    key = [e for e in json.loads((run / "folded.json").read_text()) if e["rows"] == ROWS][0]["key"]
    a = tree / "newworld/story/talk/pl/a.tsv"
    a.write_text(a.read_text().replace("barge", "boat"))
    (run / "rw01.out.json").write_text(json.dumps({key: ["My name is Hara-Jeel. The Vicecanon's court and three hundred days."]}))
    main(["apply", "--run", str(run), "--tree", str(tree)])
    why = [r["why"] for r in json.loads((run / "refused.json").read_text())]
    assert why == ["moved or changed"]


def test_explain_and_sample_carry_all_rows(tmp_path, tree):
    run = prep(tmp_path, tree)
    lst = tmp_path / "l.tsv"
    lst.write_text("newworld/story/talk/pl/a.tsv:2\towing\n")
    main(["explain-back", "--run", str(run), "--tree", str(tree), "--list", str(lst)])
    b = (run / "eb01.txt").read_text()
    assert "BEFORE: Yourself" in b and "1: My name is" in b and "2: I came up" in b and "3: The Vicecanon" in b
    from tools.dialogue_review import store
    ch = sample.pick(store.collect(tree), 3, [], prompts=store.topic_prompts(tree))
    for _, a in ch:
        assert a["rows"] and (len(a["rows"]) == 3 if a["topic"] in ("talk.self", "topic.q1") else len(a["rows"]) == 1)


def test_repeats_flags_the_restatement(tmp_path, tree, capsys):
    res = answers.run_repeats(tree, tree)
    assert any(r["earlier"] == 1 and r["later"] == 3 for r in res)
    assert not any(r["topic"] == "talk.greet-friend" for r in res)


def test_drift_refuses_fact_drop_and_joiner_loss():
    old = ["I went to Stormhold and sold three crates, but the price fell."]
    c = answers.compare({"u1": (old, ["I went to town. I sold crates. The price fell."])})
    bad = answers.verdict(c)
    assert any("stormhold" in m and "3" in m for m in bad) and any("joining words removed" in m for m in bad)
    ok = answers.compare({"u1": (old, ["I went to Stormhold and sold three crates, but the price fell."])})
    assert answers.verdict(ok) == []
    allowed = answers.compare({"u1": (old, ["I went to town and sold crates, but the price fell."])}, {"u1"})
    assert answers.verdict(allowed) == []


def test_apply_refuses_a_drifting_batch(tmp_path, tree):
    run = prep(tmp_path, tree)
    key = [e for e in json.loads((run / "folded.json").read_text()) if e["rows"] == ROWS][0]["key"]
    (run / "rw01.out.json").write_text(json.dumps({key: ["I am a cutter.", "I came up on the barge beside you.", "I work."]}))
    with pytest.raises(SystemExit):
        main(["apply", "--run", str(run), "--tree", str(tree)])
    assert (tree / "newworld/story/talk/pl/a.tsv").read_text().startswith(f"talk.self\t{ROWS[0]}")
    assert not (run / "changed.json").exists()
