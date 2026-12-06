"""The bench: a lane's place files are built by the lane's own tools (run in its tree), and a started game is entered
by the start itself (-Coc) with god mode on, never by a console line sent at the main menu."""
import os
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "infra" / "gpu-box" / "bench_deploy.sh"


def test_a_tree_is_built_by_its_own_tools(tmp_path):
    tree = tmp_path / "lane"
    (tree / "tools" / "places").mkdir(parents=True)
    (tree / "tools" / "__init__.py").write_text("")
    (tree / "tools" / "places" / "__init__.py").write_text("")
    (tree / "tools" / "places" / "bench.py").write_text("")
    (tree / "tools" / "places" / "__main__.py").write_text("import os, sys; print('LANE TOOLS', os.getcwd(), *sys.argv[1:])\n")
    (tree / "out").symlink_to((REPO / "out").resolve() if (REPO / "out").exists() else tmp_path / "shared")
    run = tmp_path / "run.sh"
    run.write_text("#!/bin/sh\n[ \"$1\" = streaming ] && echo stopped; exit 0\n")
    run.chmod(0o755)
    env = dict(os.environ, HAND_RUN=str(run), ARGONIA_BENCH_STATE=str(tmp_path / "state"))
    if not (REPO / "out").exists():
        (REPO / "out").symlink_to(tmp_path / "shared")   # pragma: no cover (a checkout always has its out/)
    r = subprocess.run(["bash", str(SCRIPT), "helstrom", "--tree", str(tree)], capture_output=True, text=True, env=env,
                       timeout=60)
    assert f"LANE TOOLS {tree}" in r.stdout, r.stdout + r.stderr


def test_a_started_game_is_entered_by_the_start_with_god_mode():
    s = SCRIPT.read_text()
    start = s.index("stack.ps1 menu -World NewWorld -Hand -Bench")
    assert "-Coc " in s[start:start + 200]
    assert s.index("con bench-god 'tgm'") > start
    assert "enter_cell 20" not in s


def test_a_tree_older_than_the_bench_is_built_by_this_trees_tools():
    s = SCRIPT.read_text()
    old = s.index('[ ! -f "$tree/tools/places/bench.py" ]')
    assert old < s.index('(cd "$tree" &&') and "built by this tree's tools" in s[old:old + 300]


def test_a_newer_world_file_is_laid_with_the_bench_and_the_deployed_pair_restored():
    ps1 = (REPO / "infra" / "gpu-box" / "stack.ps1").read_text()
    lay = ps1.index('Copy-Item $BenchWorld "$Data\\ArgoniaNewWorld.esm"')
    assert ps1.index("if ($BenchWorld -and $Bench -and $Cmd -eq 'play-newworld')") < lay
    assert "'bench: the deployed world file laid back'" in ps1          # every `on` lays ours back
    s = SCRIPT.read_text()
    assert "-BenchWorld C:\\argonia\\bench\\ArgoniaNewWorld.esm" in s
    restore = s[s.index("if [ $mode = restore ]"):]
    assert "DIFFERS" in restore and "exit 1" in restore


def _lane(tmp_path, stamp_place):
    tree = tmp_path / "lane"
    (tree / "tools" / "places").mkdir(parents=True)
    (tree / "tools" / "__init__.py").write_text("")
    (tree / "tools" / "places" / "__init__.py").write_text("")
    (tree / "tools" / "places" / "bench.py").write_text("")
    (tree / "tools" / "places" / "__main__.py").write_text(
        "import json, os, sys, time\n"
        "d = os.path.join('out', 'places', 'bench', 'plugin'); os.makedirs(d, exist_ok=True)\n"
        "open(os.path.join(d, 'ArgoniaNWPlaces.esp'), 'w').write('esp')\n"
        f"json.dump({{'bench': True, 'place': {stamp_place!r}, 'tree': os.path.join(os.getcwd(), 'newworld', 'places'),"
        " 'made': time.strftime('%Y-%m-%dT%H:%M:%S')}, open(os.path.join(d, 'bench.json'), 'w'))\n")
    run = tmp_path / "run.sh"
    puts = tmp_path / "puts.txt"
    run.write_text(f"#!/bin/sh\n[ \"$1\" = streaming ] && echo stopped\n[ \"$1\" = put ] && echo \"PUT $2\" >> {puts}\n"
                   "[ \"$1\" = put ] && case \"$2\" in *.esp) exit 9;; esac\nexit 0\n")
    run.chmod(0o755)
    env = dict(os.environ, HAND_RUN=str(run), ARGONIA_BENCH_STATE=str(tmp_path / "state"))
    return tree, env, puts


def test_the_plugin_sent_is_the_trees_own_of_this_place(tmp_path):
    """Walk 3: each tree's out/ is its own, the bench built into it and sent the main tree's stale plugin of another
    place; the plugin is sent from the tree's out/, with this run's stamp of this place and tree."""
    tree, env, puts = _lane(tmp_path, "tribal-camp-m2-m68")
    r = subprocess.run(["bash", str(SCRIPT), "tribal-camp-m2-m68", "--tree", str(tree), "--coc", "X"],
                       capture_output=True, text=True, env=env, timeout=60)   # the fake machine stops it at the send
    assert f"PUT {tree}/out/places/bench/plugin/ArgoniaNWPlaces.esp" in puts.read_text(), r.stdout + r.stderr


def test_a_plugin_stamped_for_another_place_is_never_sent(tmp_path):
    tree, env, puts = _lane(tmp_path, "jal-veesa")
    r = subprocess.run(["bash", str(SCRIPT), "tribal-camp-m2-m68", "--tree", str(tree), "--coc", "X"],
                       capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode != 0 and "made for jal-veesa" in r.stderr and not puts.exists()


def test_a_relaunch_lays_the_derived_pieces_the_plugin_names():
    """A sign disc's base names the still copy argonia/still/.../wallhanging01.nif: a bench that sends only the plugin
    shows the disc's ties and no disc, so the relaunch lays the derived folders before the game starts."""
    s = SCRIPT.read_text()
    start = s.index("stack.ps1 menu -World NewWorld -Hand -Bench")
    laid = s.index("for d in argonia-still argonia-sway argonia-signs argonia-banners argonia-mcm")
    assert laid < start
    assert "tools.newart.still build" in s[:laid]
    assert "derived-NewWorld\\\\$d\\\\.stamp" in s[laid:start]
