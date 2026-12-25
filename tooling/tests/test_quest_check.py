"""The quest check builds only the places a quest change reaches (tooling/quest_places.py)."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("qp", Path(__file__).resolve().parents[1] / "quest_places.py")
qp = importlib.util.module_from_spec(spec); spec.loader.exec_module(qp)


def test_a_changed_record_reaches_only_the_places_its_placements_point_at(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for p in ("gideon", "helstrom"):   # drafted: a record's placement at a place with no draft counts for nothing
        (tmp_path / "newworld/places" / p).mkdir(parents=True)
        (tmp_path / "newworld/places" / p / "place.json").write_text("{}")
    rec = tmp_path / "newworld/story/quests/main/q.yaml"; rec.parent.mkdir(parents=True)
    rec.write_text("placements:\n- ref: a\n  anchor: {place: gideon, rule: navmesh}\n"
                   "- ref: b\n  formKey: 'helstrom:ref:X/King of the Murkmire.esp:84072C'\n"
                   "- ref: c\n  formKey: 0C3C9F:Skyrim.esm\n")
    got = qp.quest_places(["newworld/story/quests/main/q.yaml\n", "newworld/places/p1/quests.jsonl\n",
                           "newworld/places/p2/land.jsonl\n", "tools/x.py\n"])
    assert got == ["gideon", "helstrom", "p1"]


def test_the_places_of_a_quest_not_built_yet_count_once_all_are_drafted(tmp_path, monkeypatch):
    """`used`: a quest with form ids, or one whose every place is drafted; never one that waits on a place."""
    monkeypatch.chdir(tmp_path)
    recs = tmp_path / "newworld/story/quests/main"; recs.mkdir(parents=True)
    for q, at in (("built", ["old"]), ("next", ["thorn", "ysan"]), ("waits", ["thorn", "toklea"])):
        (recs / f"{q}.yaml").write_text(f"id: quest.main.{q}\nplacements:\n" + "".join(
            f"- ref: r{i}\n  anchor: {{place: {p}}}\n" for i, p in enumerate(at)))
    for p in ("old", "thorn", "ysan", "farm"):
        (tmp_path / "newworld/places" / p).mkdir(parents=True)
        (tmp_path / "newworld/places" / p / "place.json").write_text("{}")
    assert qp.used("quest.main.built/x") == ["old", "thorn", "ysan"]
    assert qp.used("quest.main.built/x", only=("quest.main.next",)) == ["thorn", "ysan"]


def test_a_quest_is_owed_a_read_back_only_when_its_own_form_moved(tmp_path):
    forms, store = tmp_path / "forms", tmp_path / "state/read.json"; forms.mkdir()
    for q in ("quest.main.a", "quest.main.b"):
        (forms / f"{q}.json").write_text(json.dumps({"refs": [{"at": [1, 2, 3]}]}))
    row = lambda q, c, ok: json.dumps({"quest": q, "check": c, "ok": ok})
    said = "\n".join([row("", "seed", True), row("quest.main.a", "read back", True), row("quest.main.a", "matches its design", True),
                      row("quest.main.b", "read back", True), row("quest.main.b", "matches its design", False)])
    assert qp.record_read_back(forms, said, store) == ["quest.main.a"]      # one red quest never holds the other
    assert qp.owed(forms, store) == ["quest.main.b"]
    (forms / "quest.main.a.json").write_text(json.dumps({"refs": [{"at": [1, 2, 4]}]}))   # its spot was moved
    assert qp.owed(forms, store) == ["quest.main.a", "quest.main.b"]


def test_the_quest_check_says_a_plans_problem_and_keeps_its_own_plan(tmp_path):
    tool = Path(__file__).resolve().parents[1]
    tree, home, main = tmp_path / "tree", tmp_path / "home", tmp_path / "main"
    (tree / "tooling").mkdir(parents=True); home.mkdir()
    for f in ("check_my_quests.sh", "quest_places.py", "same_inputs.sh"):
        shutil.copy(tool / f, tree / "tooling" / f)
    (tree / "tooling/gate_files.txt").write_text("")
    (tree / ".gitignore").write_text("out/\n")
    recs = tree / "newworld/story/quests/main"; recs.mkdir(parents=True)
    (recs / "q.yaml").write_text("id: quest.main.q\nplacements:\n- ref: a\n  anchor: {place: thorn}\n")
    (recs.parent / "formids.json").write_text('{"quest.main.q/x": 1}')
    (tree / "newworld/places/thorn").mkdir(parents=True)
    (tree / "newworld/places/thorn/place.json").write_text("{}")
    for root, words in ((tree, "own"), (main, "newer, of other files")):
        shard = root / "out/places/shards/thorn"; shard.mkdir(parents=True)
        (shard / "plan.json").write_text(words)
    os.utime(tree / "out/places/shards/thorn/plan.json", (1, 1))
    heavy = tmp_path / "heavy"
    heavy.write_text("#!/bin/sh\necho 'thorn: navmesh: cannot be joined'\necho 'build thorn: planned in 1 s; 1 problems'\nexit 1\n")
    heavy.chmod(0o755)
    bin_ = tmp_path / "bin"; bin_.mkdir(); (bin_ / "python3").symlink_to(sys.executable)
    git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=tree, check=True, capture_output=True)
    git("init", "-q"); git("add", "-A"); git("commit", "-qm", "x"); git("update-ref", "refs/remotes/origin/main", "HEAD")
    env = {**os.environ, "HOME": str(home), "ARGONIA_MAIN": str(main), "HEAVY": str(heavy), "PATH": f"{bin_}:{os.environ['PATH']}",
           "ARGONIA_STATE": str(tmp_path / "state"), "SAME_INPUTS_DIR": str(tmp_path / "results"), "PYTHONPATH": os.pathsep.join(sys.path)}
    env.pop("READY_TREE", None); env.pop("SAME_INPUTS_RUN", None)
    got = subprocess.run(["bash", "tooling/check_my_quests.sh"], cwd=tree, env=env, capture_output=True, text=True)
    assert got.returncode == 1 and "thorn: navmesh: cannot be joined" in got.stdout, got.stdout + got.stderr
    assert (tree / "out/places/shards/thorn/plan.json").read_text() == "own"
