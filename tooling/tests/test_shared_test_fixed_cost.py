"""What a pass costs when nothing is remade (owner, chat, 2026-12-15: "a small change costs a small test"): the key
that judges a step is the key that marks it, a big file is read once, a made folder that did not change is not read
again, a step's kept reads hold nothing that moves by itself, and a pass says where its wall seconds went."""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tooling"))
import step_trace  # noqa: E402
import steps  # noqa: E402
import sums  # noqa: E402

DEPLOY = (ROOT / "infra/gpu-box/places_deploy.sh").read_text()


def test_the_key_that_judges_the_faces_is_the_key_that_marks_them():
    """2026-12-15: the faces' key was judged with five exclusions and marked without them, so it never matched and
    the faces ran every pass, with a dump of the places plugin (181 s to 657 s of wall)."""
    assert "faces_key=$(faces_in)" in DEPLOY and 'key_mark faces "$(faces_in)"' in DEPLOY
    assert len(re.findall(r"made_key faces ", DEPLOY)) == 1
    # every step marked by a key computed inline is marked by the function that judged it
    for name, fn in (("scenes", "scenes_in"), ("quests", "quests_in")):
        assert f'key_mark {name} "$({fn})"' in DEPLOY and f"{name}_key=$({fn})" in DEPLOY


def test_a_big_file_is_summed_once_and_reads_as_sha256sum_prints_it(tmp_path):
    f = tmp_path / "world.esm"
    f.write_bytes(b"w" * (2 << 20))
    sh = f'. {ROOT}/infra/gpu-box/deploy_keys.sh; file_sum {f}; file_sum {f}; sha256sum < {f}; ls "$KEY_DIR/.sums" | wc -l'
    env = dict(os.environ, DEPLOY_KEY_DIR=str(tmp_path / "keys"))
    a, b, c, n = subprocess.run(["bash", "-c", sh], env=env, capture_output=True, text=True, check=True).stdout.splitlines()
    assert a == b == c and n.strip() == "1"
    f.write_bytes(b"x" * (2 << 20))
    d = subprocess.run(["bash", "-c", f". {ROOT}/infra/gpu-box/deploy_keys.sh; file_sum {f}"], env=env, capture_output=True, text=True).stdout.strip()
    assert d != a                                                    # rewritten: read again


def test_a_made_folders_manifest_is_the_old_listing_and_reads_a_file_once(tmp_path, monkeypatch):
    d = tmp_path / "made"
    (d / "textures/a").mkdir(parents=True)
    (d / "textures/a/x.dds").write_bytes(b"1")
    (d / "B.nif").write_bytes(b"2")
    old = subprocess.run("find . -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum", shell=True, cwd=d, capture_output=True, text=True).stdout
    cache = tmp_path / "sums.json"
    assert "\n".join(sums.manifest(cache, str(d), [])) + "\n" == old
    read = []
    monkeypatch.setattr(sums, "sha", lambda p: read.append(p) or "0" * 64)
    sums.manifest(cache, str(d), [])
    assert read == []                                                # nothing moved: nothing read
    (d / "B.nif").write_bytes(b"three")
    sums.manifest(cache, str(d), [])
    assert [Path(p).name for p in read] == ["B.nif"]


def test_a_folder_a_step_listed_is_not_moved_by_code_or_the_interpreters_files(tmp_path, monkeypatch):
    """2026-12-15: the doors cache ran every pass: among its kept reads were the listing of tools/places/draft (moved
    by any new module) and the admission's own file of running jobs."""
    monkeypatch.setenv("DEPLOY_KEY_DIR", str(tmp_path / "k"))
    d = tmp_path / "draft"
    d.mkdir()
    (d / "rows.json").write_text("{}")
    was = steps.file_sha(d)
    (d / "new_tool.py").write_text("")
    (d / "__pycache__").mkdir()
    assert steps.file_sha(d) == was
    (d / "more.json").write_text("{}")
    assert steps.file_sha(d) != was
    log = tmp_path / "reads"
    log.write_text(f"{Path.home()}/.argonia/locks/heavy/running\n{Path.home()}/.argonia/mods/pack.tar\n")
    assert steps.kept_reads(log) == [f"{Path.home()}/.argonia/mods/pack.tar"]


def test_a_pass_says_which_script_lines_took_its_wall_seconds(tmp_path):
    t = tmp_path / "t"
    t.write_text("+ 100.000000 places_deploy.sh:10 a\n++ 100.500000 deploy_keys.sh:5 sha256sum\n+ 103.000000 places_deploy.sh:11 b\n"
                 "junk line\n+ 110.000000 places_deploy.sh:12 end\n")
    rows = step_trace.slowest(t)
    assert [(r["at"], r["wall"]) for r in rows] == [("places_deploy.sh:11", 7.0), ("deploy_keys.sh:5", 2.5), ("places_deploy.sh:10", 0.5)]
    assert 'PS4=\'+ $EPOCHREALTIME ${BASH_SOURCE##*/}:$LINENO \'' in DEPLOY
    assert "export ARGONIA_STEP_TRACE=" in (ROOT / "tooling/ready_build.sh").read_text()


PLUGIN = (ROOT / "tools/ArgoniaPlugin/plugin.sh").read_text()


def test_the_scenes_and_quests_seeds_are_keyed_on_their_compiled_forms_never_on_whole_folders():
    """2026-12-15: a building style's row, a stock container's and a place's owed-cooks ledger each remade 74 scenes
    and every quest (150 s to 2,900 s): the seeds were keyed on newworld/story, story and newworld/places whole. The
    forms are compiled first, alone, and the seed runs only when the forms or what else it reads moved."""
    for fn, forms in (("scenes_in() {", '"$(forms_of "$forms_dir" scenes scenes rumours)"'), ("quests_in() {", '"$(forms_of out/questform-nw quests)"')):
        line = next(ln for ln in DEPLOY.splitlines() if ln.startswith(fn))
        body = DEPLOY[DEPLOY.index(fn):DEPLOY.index("; }", DEPLOY.index(fn))]
        assert forms in line and "reads_of" in line
        assert not re.search(r"-- .*(?<![/\w])(newworld/story|story|newworld/places)(?![/\w])", body.replace('"${quests_named[@]}"', "")), fn
    assert DEPLOY.index("keyed scenes-forms ") < DEPLOY.index("scenes_key=$(scenes_in)")
    assert DEPLOY.index("keyed quests-forms ") < DEPLOY.index("quests_key=$(quests_in)") < DEPLOY.index("keyed quests-world ")
    assert "SCENES_FORMS=" in DEPLOY and "QUESTS_FORMS_READY=1" in DEPLOY and "QUESTS_WORLD_APART=1" in DEPLOY
    for step in ("scenes-forms", "quests-forms"):      # over the plugin just built, never the main tree's older one
        assert f"ARGONIA_PLACES_DIR=$forms_over keyed {step} " in DEPLOY
    for cmd in ("scenes-forms)", "quests-forms)", "quests-world)"):
        assert f"\n  {cmd}" in PLUGIN, cmd
    # what the C# seed reads beside the forms is declared (Talk.cs, ServiceGate.cs, QuestForm.cs)
    data = DEPLOY[DEPLOY.index("QUEST_DATA=("):DEPLOY.index("\n", DEPLOY.index("QUEST_DATA=(") + 200)]
    for d in ("newworld/story/talk", "newworld/sources/people", "service_gates.json", "place_give.jsonl", "papyrus"):
        assert d in DEPLOY[DEPLOY.index("QUEST_DATA=("):DEPLOY.index("QUEST_DATA=(") + 400], d
    assert data
    # the places' form ids by the keys the seed looked up (tools/questform/ids_used.py), never every place's whole
    assert "formids*.json" not in data
    for fn in ("scenes_in() {", "quests_in() {"):
        assert '"$(ids_of ' in DEPLOY[DEPLOY.index(fn):DEPLOY.index("; }", DEPLOY.index(fn))], fn


def test_the_quest_checks_that_only_read_run_in_one_process():
    """2026-12-15: the read-back and four checks of the quests were five processes, each starting the runtime, opening
    every plugin again and admitted for its own 1.5 to 2.8 GB. `many` (Many.cs) runs them in turn over one opening."""
    q = PLUGIN[PLUGIN.index("\n  quests)"):PLUGIN.index("\n  seed)")]
    assert q.count("tool many ") == 1 and "tool questcheck" not in q and "tool questform-read" not in q
    for c in ("questform-read", "questcheck", "placecheck", "queststarts", "coreholds"):
        assert re.search(rf'many_row "\$tmp/\w+\.txt" {c} ', q), c
    sc = PLUGIN[PLUGIN.index("\n  scenes)"):PLUGIN.index("\n  quests)")]
    assert sc.count("tool many ") == 1 and "tool questcheck" not in sc
    assert 'case "many": return Many.Run(a[1], Dispatch);' in (ROOT / "tools/ArgoniaPlugin/Program.cs").read_text()
    assert "Survey.Keep = true" in (ROOT / "tools/ArgoniaPlugin/Many.cs").read_text()
