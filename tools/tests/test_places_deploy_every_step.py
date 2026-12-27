"""The game files check runs every step whatever an earlier one found, and prints every red in one table."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = (ROOT / "infra/gpu-box/places_deploy.sh").read_text()
RJ = (ROOT / "infra/gpu-box/records_jobs.sh").read_text()


def _build_part() -> str:
    return SRC[SRC.index("if [ $from_seal = 0 ]; then"):SRC.index("# the one table of every red this run found")]


def test_no_step_of_the_build_stops_the_run_on_a_red():
    # the only stops left: a signal, no places plugin at all, the plugin moving while copied, a script file gone
    allowed = ("stopped by a signal", "no places plugin at all", "changed while it was copied", "records_jobs.sh papyrus\" >&2; exit 1",
               "reds_out || exit 1", "the tree is not its commit")
    stops = [ln for ln in _build_part().splitlines() if re.search(r"\bexit 1\b", ln) and not ln.lstrip().startswith("#")]
    assert [ln for ln in stops if not any(a in ln for a in allowed)] == []


def test_the_reds_table_comes_before_anything_is_saved_or_sent():
    t = SRC.index("reds_out || exit 1\n")
    assert t < SRC.index("seal_make \"$lay_key\"") and t < SRC.index("lay_key=$(input_key")
    assert SRC.index("[ $dry = 1 ] && { reds_out || exit 1;") < SRC.index("seal_make \"$lay_key\"")


def test_a_place_whose_files_say_what_is_not_built_goes_on_as_it_is_built_and_the_quests_say_so():
    b = _build_part()
    assert 'held="$held $p"' in b and "the steps below run on these places as they are built" in b
    assert "with places left as they were built:$held" in SRC and "tools.places build" not in b.replace("python -m tools.places build {pid}", "")
    assert b.index('held="$held $p"') < b.index("\nquests_part\n")


def test_reds_out_prints_every_red_and_fails(tmp_path):
    fns = SRC[SRC.index("reds=(); red()"):SRC.index("\n}\n", SRC.index("reds_out()")) + 3]
    r = subprocess.run(["bash", "-c", fns + 'red "a: one"; red "b: two"; reds_out'], capture_output=True, text=True)
    assert r.returncode == 1 and "  RED a: one" in r.stderr and "  RED b: two" in r.stderr and "2 reds" in r.stderr
    r = subprocess.run(["bash", "-c", fns + "reds_out"], capture_output=True, text=True)
    assert r.returncode == 0 and r.stderr == ""


def test_the_compile_starts_the_play_machine_only_after_the_stream_check_and_never_for_unchanged_scripts():
    fresh = RJ.index('pex_fresh && { echo "papyrus: unchanged')
    only = RJ.index("PAPYRUS_CHECK_ONLY")
    stream = RJ.index("streaming) echo \"papyrus: not compiled: the owner is streaming")
    up = RJ.index('"$run" up')
    first_use = RJ.index('"$run" ps', fresh)
    assert fresh < only < stream < up < first_use
    assert "trap '\"$run\" stop || true' EXIT" in RJ   # a machine this compile started is stopped after it


def test_a_changed_script_must_land_compiled():
    import sys
    sys.path.insert(0, str(ROOT / "tooling"))
    import land_gate
    assert land_gate.scripts_changed(["papyrus/ARG_Effects.psc"])
    assert land_gate.scripts_changed(["papyrus/generated/X.psc", "docs/a.md"])
    assert land_gate.scripts_changed(["infra/gpu-box/records_jobs.ps1"])
    assert not land_gate.scripts_changed(["papyrus/README.md", "tools/x.py"])


def test_a_made_file_that_fails_to_build_is_a_red_not_the_end_of_the_run():
    """2026-12-08 at 1b18aa360: the signs build stopped the run on a missing module before its one table printed."""
    b = SRC[SRC.index("mark \"preflight"):SRC.index("# the one table of every red this run found")]
    builds = [ln for ln in b.splitlines() if re.match(r'^"\$hs_py" -m tools\.\S+ (build|whole|check)', ln)]
    assert builds and all("|| red" in ln or "&&" in ln for ln in builds), builds


def test_a_step_is_keyed_by_the_place_tools_it_really_imported(tmp_path):
    """2026-12-08: the scenes were made again (420 to 770 s) on every change to tools/places, the look daemon's and the
    admission's among them, which they never import."""
    keys = ROOT / "infra/gpu-box/deploy_keys.sh"
    sh = (f'. {keys}; KEY_DIR={tmp_path}; trace_imports t python3 -c "import tools.places.plugin_places, tools.places.heavy_lock"'
          ' && traced t tools/places && echo --- && traced none tools/places')
    out = subprocess.run(["bash", "-c", sh], cwd=ROOT, capture_output=True, text=True).stdout.split("---")
    got = out[0].split()
    assert "tools/places/plugin_places.py" in got and "tools/places/heavy_lock.py" not in got
    assert "tools/places/look/daemon.py" not in got and out[1].split() == ["tools/places"]
    assert "traced scenes" not in SRC   # the step keys by its declared output version (test_step_keys.py)


def test_the_made_files_checks_run_again_only_when_what_they_read_moved():
    """2026-12-08: the banners' check (68 s) and the signs' check (44 s) ran on every run though nothing they read had
    changed. The faces have no key: each is made once, and their pass takes about a second (test_faces.py)."""
    for name in ("banners", "signs"):
        assert f"key_fresh {name} " in SRC
    assert 'faces build --whole "$stg/faces.json"' in SRC   # the faces count goes into the game files


def test_every_folder_the_lay_copies_is_in_the_set_and_a_missing_one_is_said():
    """The map markers were made for eight days, never put in the set and passed over in silence (#131, 2026-12-27)."""
    held = set(re.findall(r'"\$(\w+_dir)"', next(ln for ln in SRC.splitlines() if ln.lstrip().startswith("ds=(); for d in"))))
    held |= set(re.findall(r'ds\+=\("derived/[\w-]+=\$(\w+_dir)"\)', SRC))
    copied = set(re.findall(r'^(?:!? ?in_set "\$\w+" \|\| )?lay_step .* sync_dir "\$(\w+_dir)"', SRC, re.M))
    assert "mk_dir" in copied and copied <= held
    assert not re.search(r'^\[ ! -d "\$\w+_dir" \] \|\| lay_step', SRC, re.M)
