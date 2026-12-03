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
