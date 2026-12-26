"""The scratch guard, installed in a home of the test's own: which scripts it brings into the admission, and how."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def home(tmp_path):
    lib = tmp_path / ".argonia/lib/heavy_lock"
    lib.mkdir(parents=True)
    (lib / "heavy_lock.py").write_bytes((ROOT / "tools/places/heavy_lock.py").read_bytes())
    site = tmp_path / "site"
    site.mkdir()
    # under the installed guard's own name, found first: the machine's older copy never runs beside the one tested
    (site / "argonia_scratch_guard.py").write_bytes((ROOT / "tooling/scratch_guard.py").read_bytes())
    (site / "sitecustomize.py").write_text("import argonia_scratch_guard\n")
    for d in ("scratch/lane", "state/lane"):
        (tmp_path / ".argonia" / d).mkdir(parents=True)
    return tmp_path


def _env(home):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ARGONIA_", "PYTEST_", "HEAVY_"))}
    return {**env, "HOME": str(home), "PYTHONPATH": str(home / "site"), "ARGONIA_HEAVY_MEM_GB": "12", "ARGONIA_HEAVY_PSI": "0",
            "ARGONIA_HEAVY_PSI_FULL": "0"}


def _go(home, *cmd, **kw):
    return subprocess.Popen([sys.executable, *map(str, cmd)], env=_env(home), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, cwd=kw.pop("cwd", home), **kw)


def _record(home):
    f = home / ".argonia/locks/heavy/estimates.json"
    return json.loads(f.read_text()) if f.exists() else {}


SAY = "import os, sys; print(os.getpid(), sys.stdin.read(), flush=True)"


def test_a_script_of_state_or_scratch_is_measured_in_its_own_process_and_says_nothing_of_it(home):
    for folder in ("scratch", "state"):
        f = home / f".argonia/{folder}/lane/{folder}_x.py"
        f.write_text(SAY)
        p = _go(home, f, "one", stdin=subprocess.PIPE)
        out, err = p.communicate("in", timeout=60)
        assert out.split() == [str(p.pid), "in"] and err == "" and p.returncode == 0
    kinds = set(_record(home))
    assert {"script lane scratch_x.py one", "state_x.py one"} <= kinds
    assert not list((home / ".argonia/locks/heavy/running").iterdir())


def test_a_script_elsewhere_is_brought_in_once_measured_over_a_core_minute(home):
    f = home / "repo_tool.py"
    f.write_text(SAY)
    _go(home, f, stdin=subprocess.PIPE).communicate("", timeout=60)
    assert "repo_tool.py" not in _record(home)
    pool = home / ".argonia/locks/heavy"
    pool.mkdir(parents=True, exist_ok=True)
    (pool / "estimates.json").write_text(json.dumps({"repo_tool.py big": [0.1], "_cpu": {"repo_tool.py big": [1.0]},
                                                     "_dur": {"repo_tool.py big": [61.0]}}))
    _go(home, f, stdin=subprocess.PIPE).communicate("", timeout=60)
    assert "repo_tool.py" in _record(home)


def test_a_file_a_test_wrote_never_queues_for_a_heavy_script_of_its_name(home, tmp_path_factory):
    """test_pages.py stood minutes on its two-line build.py, for the city kit's build.py takes many core-minutes."""
    f = tmp_path_factory.mktemp("other") / "build.py"
    f.write_text(SAY)
    pool = home / ".argonia/locks/heavy"
    pool.mkdir(parents=True, exist_ok=True)
    was = {"build.py big": [3.0], "_cpu": {"build.py big": [1.0]}, "_dur": {"build.py big": [900.0]}}
    (pool / "estimates.json").write_text(json.dumps(was))
    _go(home, f, stdin=subprocess.PIPE).communicate("", timeout=60)
    assert _record(home) == was


def test_a_step_a_landing_waits_on_is_never_queued_for_its_scripts_heavy_verb(home):
    """2026-12-25: `pages.py owe` and `tidy.py remove`, seconds each, waited 600 s in every landing: a script is judged by
    every run of its name, and `pages.py owed` and `tidy.py gc` had taken minutes of processor."""
    (home / "tooling").mkdir()
    pool = home / ".argonia/locks/heavy"
    pool.mkdir(parents=True, exist_ok=True)
    (pool / "estimates.json").write_text(json.dumps({k: [0.1] for k in ("pages.py owed", "tidy.py gc")} | {
        "_cpu": {"pages.py owed": [1.0], "tidy.py gc": [1.0]}, "_dur": {"pages.py owed": [400.0], "tidy.py gc": [90.0]}}))
    for name, verb, asked in (("pages.py", "owe", False), ("tidy.py", "remove", False), ("pages.py", "owed", True)):
        f = home / "tooling" / name
        f.write_text(SAY)
        _go(home, f, verb, "lane", stdin=subprocess.PIPE).communicate("", timeout=60)
        assert any(k.startswith(f"{name} {verb} lane") for k in _record(home)) == asked


def test_the_admission_never_queues_itself(home):
    """2026-12-25: `heavy` run by a lane's own python was brought in as a job of its own, charged 6.5 GB by a kind that
    pooled every command it ran: 39 waits, 3.1 hours of them in a day, each before the command's own."""
    d = home / ".argonia/locks/heavy"
    d.mkdir(parents=True)
    kind = "heavy_lock.py run -- python x.py"
    (d / "estimates.json").write_text(json.dumps({kind: [6.0], "_cpu": {kind: [4.0]}, "_dur": {kind: [900.0]}, "_n": {kind: 1}}))
    f = home / "x.py"
    f.write_text("print('ran')")
    p = _go(home, home / ".argonia/lib/heavy_lock/heavy_lock.py", "run", "--", sys.executable, f)
    out, _ = p.communicate(timeout=60)
    assert "ran" in out
    assert _record(home)["_n"][kind] == 1 and "x.py" in _record(home)["_n"]


def test_the_same_call_waits_for_the_first_and_another_does_not(home):
    """2026-12-24 12:21: 12 to 21 `sheet.py check` at once, bayou.json twice, at load 49."""
    f = home / ".argonia/state/lane/sheet.py"
    f.write_text("import sys, time, pathlib\nprint(time.time(), flush=True)\n"
                 "go = pathlib.Path(__file__).with_name('go')\n"
                 "while sys.argv[-1] == 'slow' and not go.exists():\n    time.sleep(0.1)\nprint(time.time())\n")
    (home / "a.json").write_text("")
    first = _go(home, f, "check", home / "a.json", "slow")
    first.stdout.readline()
    same = _go(home, f, "check", "a.json", "slow")                  # the same file by its short name
    other = _go(home, f, "check", "b.json")
    other.communicate(timeout=60)                                   # it ends while the first still runs
    assert first.poll() is None
    f.with_name("go").write_text("")
    out, err = same.communicate(timeout=60)
    assert float(out.split()[0]) >= float(first.communicate(timeout=60)[0].split()[-1])
    assert f"the same call runs already, pid {first.pid}" in err


def test_a_killed_script_holds_nobody_and_what_a_script_starts_never_waits_for_it(home):
    f = home / ".argonia/scratch/lane/again.py"
    f.write_text("import subprocess, sys, os, time\nif os.environ.get('IN'):\n    print('inner'); sys.exit()\n"
                 "print(subprocess.run([sys.executable, *sys.argv], env={**os.environ, 'IN': '1'}, capture_output=True, "
                 "text=True).stdout, flush=True)\ntime.sleep(60)\n")
    p = _go(home, f)
    assert p.stdout.readline().strip() == "inner"
    p.kill()
    p.wait()
    t = time.time()
    q = _go(home, f)
    assert q.stdout.readline().strip() == "inner" and time.time() - t < 30
    q.kill()
    q.wait()


def test_the_session_scratchpad_is_a_lanes_folder_and_a_tool_of_the_venv_is_no_script():
    code = ("import sys; sys.argv = ['x']; import importlib.util as u; s = u.spec_from_file_location('g', sys.orig_argv[-1]);"
            "m = u.module_from_spec(s); s.loader.exec_module(m);"
            "print(bool(m.FOLDERS.match('/tmp/claude-1000/s/2543/scratchpad/m.py')), bool(m.FOLDERS.match('/tmp/x/m.py')),"
            "repr(m._script(['python', sys.prefix + '/bin/x.py'])), m._script(['python', '-X', 'dev', '/a/b.py', '-m']))")
    out = subprocess.run([sys.executable, "-c", code, str(ROOT / "tooling/scratch_guard.py")], capture_output=True, text=True,
                         cwd="/", env={**os.environ, "ARGONIA_HEAVY_HELD": "1"})
    assert out.stdout.split() == ["True", "False", "''", "/a/b.py"], out.stderr


def _tool(home, name, code=SAY):
    f = home / "repo/tools/places" / name
    f.parent.mkdir(parents=True, exist_ok=True)
    for d in (home / "repo/tools", home / "repo/tools/places"):
        (d / "__init__.py").touch()
    f.write_text(code)
    return home / "repo"


def _peaks(home, **kinds):
    pool = home / ".argonia/locks/heavy"
    pool.mkdir(parents=True, exist_ok=True)
    (pool / "estimates.json").write_text(json.dumps({**kinds, "_cpu": {k: [1.0] for k in kinds}, "_dur": {k: [9.0] for k in kinds}}))


def test_a_module_of_ours_comes_in_by_itself_once_a_run_of_its_step_held_over_half_a_gigabyte(home):
    """2026-12-26: the stock rules (2.8 GB at a city), the people's mesh (1.5) and a reach ran outside the admission in six lanes."""
    repo = _tool(home, "owed.py")
    _go(home, "-m", "tools.places.owed", "gideon", stdin=subprocess.PIPE, cwd=repo).communicate("", timeout=60)
    assert _record(home) == {}                                                 # nothing measured says it is heavy
    _peaks(home, **{"tools.places.owed thorn": [0.8]})                         # another place's run of the same step
    p = _go(home, "-m", "tools.places.owed", "gideon", stdin=subprocess.PIPE, cwd=repo)
    out, err = p.communicate("in", timeout=60)
    assert out.split() == [str(p.pid), "in"] and err == "" and "tools.places.owed gideon" in _record(home)
    _tool(home, "asks.py", "from pathlib import Path\nHEAVY = Path.home() / '.argonia' / 'bin' / 'x'  # heavy_lock\n" + SAY)
    _peaks(home, **{"tools.places.asks thorn": [0.8]})
    _go(home, "-m", "tools.places.asks", "gideon", stdin=subprocess.PIPE, cwd=repo).communicate("", timeout=60)
    assert "tools.places.asks gideon" not in _record(home)                     # its own code asks: never twice


def test_a_pytest_run_is_admitted_and_what_it_starts_is_not(home):
    (home / "test_a.py").write_text("import subprocess, sys\ndef test_a():\n    subprocess.run([sys.executable, '-m', 'pytest', '--version'], check=True)\n")
    p = _go(home, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_a.py")
    out, err = p.communicate(timeout=90)
    assert p.returncode == 0, out + err
    assert [k for k in _record(home) if not k.startswith("_")] == ["pytest no:cacheprovider test_a.py"]
