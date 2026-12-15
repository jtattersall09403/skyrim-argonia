"""tooling/steps.py: a step of the shared test runs only when the content of what it reads has moved (owner, chat,
2026-12-15: "it's honestly so crazy how long it takes. Especially when we are only making small changes")."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

READER = """import json, os, sys
from pathlib import Path
# reads one place's row file, lists the places folder, looks for a file that is not there yet
rows = Path("data/places/a/rows.json").read_text()
names = sorted(os.listdir("data/places"))
extra = Path("data/extra.json").read_text() if Path("data/extra.json").exists() else ""
try:
    open("data/wanted.json").read()
except FileNotFoundError:
    pass
Path(sys.argv[1]).open("a").write("ran\\n")
"""


def repo(tmp_path):
    r = tmp_path / "repo"
    for d in ("tooling/importlog", "tools", "data/places/a", "data/places/b"):
        (r / d).mkdir(parents=True)
    (r / "tooling/steps.py").write_text((ROOT / "tooling/steps.py").read_text())
    (r / "tooling/judged.py").write_text((ROOT / "tooling/judged.py").read_text())
    (r / "tooling/importlog/sitecustomize.py").write_text((ROOT / "tooling/importlog/sitecustomize.py").read_text())
    (r / "tools/__init__.py").write_text("")
    (r / "tools/output_versions.py").write_text((ROOT / "tools/output_versions.py").read_text())
    (r / "tools/output_versions.json").write_text(json.dumps({"thing": {"version": 1}}))
    (r / "tools/reader.py").write_text(READER)
    (r / "data/places/a/rows.json").write_text("[1]")
    (r / "data/places/b/rows.json").write_text("[2]")
    (r / "data/notes.md").write_text("prose")
    (r / ".gitignore").write_text("out/\n__pycache__/\n")
    env = {"PATH": os.environ["PATH"], "HOME": str(tmp_path), "DEPLOY_KEY_DIR": str(tmp_path / "keys"),
           "ARGONIA_STEPS_LOG": str(tmp_path / "steps.jsonl"), "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@b",
           "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@b"}
    subprocess.run("git init -q && git add -A && git commit -qm one", shell=True, cwd=r, env=env, check=True)
    return r, env


def step(r, env, *inputs, name="thing"):
    ran = r.parent / "ran.txt"
    n = len(ran.read_text().split()) if ran.exists() else 0
    p = subprocess.run([sys.executable, "tooling/steps.py", "run", name, *inputs, "--", sys.executable, "tools/reader.py",
                        str(ran)], cwd=r, env=env, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return len(ran.read_text().split()) - n == 1, p.stdout + p.stderr


def test_a_step_with_unchanged_inputs_never_runs_and_a_moved_input_runs_it(tmp_path):
    r, env = repo(tmp_path)
    tree = ("--version", "thing", "--tree", "data")
    assert step(r, env, *tree)[0]                                   # never run here: it runs
    ran, said = step(r, env, *tree)
    assert not ran and "inputs unchanged, kept" in said             # nothing moved: kept
    (r / "data/notes.md").write_text("more prose")                  # prose, a test, a ledger: never an input
    (r / "tools/reader.py").write_text(READER + "# a comment\n")    # the tool's source: its version stands for it
    assert not step(r, env, *tree)[0]
    (r / "data/places/b/rows.json").write_text("[3]")               # an uncommitted change to a declared input
    ran, said = step(r, env, *tree)
    assert ran and "stale: 1 input(s) moved: data/places/b/rows.json" in said
    (r / "tools/output_versions.json").write_text(json.dumps({"thing": {"version": 2}}))   # the declared version
    ran, said = step(r, env, *tree)
    assert ran and "version" in said
    rows = [json.loads(ln) for ln in Path(env["ARGONIA_STEPS_LOG"]).read_text().splitlines()]
    assert [x["ran"] for x in rows] == [True, False, False, True, True] and rows[3]["why"] == ["data/places/b/rows.json"]
    assert all("wall" in x and "cpu" in x for x in rows if x["ran"])


def test_a_step_keyed_by_what_it_read_ignores_what_it_never_opened_and_sees_a_new_file(tmp_path):
    r, env = repo(tmp_path)
    reads = ("--version", "thing", "--reads", "--names", "data")
    assert step(r, env, *reads)[0]
    assert not step(r, env, *reads)[0]
    (r / "data/places/b/rows.json").write_text("[3]")               # a file under the folder it never opened
    assert not step(r, env, *reads)[0]
    (r / "data/places/a/rows.json").write_text("[9]")               # the file it opened
    ran, said = step(r, env, *reads)
    assert ran and "data/places/a/rows.json" in said
    (r / "data/wanted.json").write_text("{}")                       # a file it looked for and did not find
    assert step(r, env, *reads)[0]
    (r / "data/places/c").mkdir()                                   # a new place in the folder it listed
    (r / "data/places/c/rows.json").write_text("[4]")
    ran, said = step(r, env, *reads)
    assert ran and "data/places" in said
    (r / "data/extra.json").write_text("{}")                        # a new file it only tested for: caught by its name
    ran, said = step(r, env, *reads)
    assert ran and "name data/extra.json" in said
    assert not step(r, env, *reads)[0]


def test_a_failed_step_keeps_no_key_and_a_file_in_a_temporary_folder_is_keyed_by_its_name(tmp_path):
    r, env = repo(tmp_path)
    bad = subprocess.run([sys.executable, "tooling/steps.py", "run", "bad", "--tree", "data", "--", "false"], cwd=r, env=env)
    assert bad.returncode == 1 and not (tmp_path / "keys/bad.step.json").exists()
    for d in ("t1", "t2"):
        (tmp_path / d).mkdir()
        (tmp_path / d / "staged.esp").write_text("same bytes")
    e = {**env, "TMPDIR": str(tmp_path)}
    key = lambda f: subprocess.run([sys.executable, "tooling/steps.py", "key", "k", "--in", str(f)], cwd=r, env=e,   # noqa: E731
                                   capture_output=True, text=True).stdout
    assert key(tmp_path / "t1/staged.esp") == key(tmp_path / "t2/staged.esp")


def test_the_audit_fails_a_step_that_ran_with_no_input_moved(tmp_path):
    log = tmp_path / "steps.jsonl"
    log.write_text('{"step": "a", "ran": false}\n{"step": "b", "ran": true, "why": ["x"]}\n')
    ok = subprocess.run([sys.executable, str(ROOT / "tooling/steps.py"), "audit", str(log)], capture_output=True, text=True)
    log.write_text(log.read_text() + '{"step": "c", "ran": true, "why": []}\n')
    bad = subprocess.run([sys.executable, str(ROOT / "tooling/steps.py"), "audit", str(log)], capture_output=True, text=True)
    assert ok.returncode == 0 and bad.returncode == 1 and "step c ran though no input" in bad.stdout


def test_a_step_red_on_these_very_inputs_is_red_as_it_was_with_no_run_until_an_input_moves(tmp_path):
    """2026-12-15: the marker check, red on a world file nothing had touched, ran again every pass (31 s of processor,
    133 to 363 s under load)."""
    r, env = repo(tmp_path)
    (r / "tools/failer.py").write_text(
        "import sys\nfrom pathlib import Path\nPath(sys.argv[1]).open('a').write('ran\\n')\n"
        "print('FAIL the marker of ' + Path('data/places/a/rows.json').read_text())\n"
        "sys.exit(0 if Path('data/places/a/rows.json').read_text() == '[cured]' else 3)\n")
    ran = tmp_path / "ran.txt"

    def go():
        n = len(ran.read_text().split()) if ran.exists() else 0
        p = subprocess.run([sys.executable, "tooling/steps.py", "run", "chk", "--version", "thing", "--tree", "data", "--",
                            sys.executable, "tools/failer.py", str(ran)], cwd=r, env=env, capture_output=True, text=True)
        return p.returncode, len(ran.read_text().split()) - n, p.stdout
    assert go()[:2] == (3, 1)
    rc, runs, said = go()
    assert (rc, runs) == (3, 0) and "FAIL the marker of [1]" in said and "red as it was" in said
    (r / "data/places/a/rows.json").write_text("[cured]")
    assert go()[:2] == (0, 1)
    assert go()[:2] == (0, 0)


def test_a_seeds_kept_reads_leave_out_plugins_and_what_no_pass_reads(tmp_path):
    """The scenes' and quests' seeds are keyed on what their Python checks read (reads-keep, reads-sum): never a
    plugin, which enters by its view, and never a ledger (2026-12-15: the quests' last command reads the work
    ledger, which moves at every landing)."""
    r, env = repo(tmp_path)
    (r / "docs").mkdir(); (r / "docs/work-status.jsonl").write_text("{}\n")
    (r / "out").mkdir(); (r / "out/Argonia.esp").write_text("p")
    (r / "newworld/places/p").mkdir(parents=True); (r / "newworld/places/p/quests.jsonl").write_text("{}\n")
    log = tmp_path / "reads.new"
    log.write_text("".join(f"{r / p}\n" for p in ("docs/work-status.jsonl", "out/Argonia.esp", "newworld/places/p/quests.jsonl", "newworld/places/p")))
    run = lambda *a: subprocess.run([sys.executable, "tooling/steps.py", *a], cwd=r, env=env, capture_output=True, text=True)   # noqa: E731
    assert run("reads-sum", "quests").stdout.strip() == "none"               # no list kept: the step runs
    assert run("reads-keep", "quests", str(log)).returncode == 0
    was = run("reads-sum", "quests").stdout
    assert [ln.split()[-1] for ln in was.splitlines()] == ["newworld/places/p", "newworld/places/p/quests.jsonl"]
    (r / "newworld/places/p/walk-faults.jsonl").write_text("{}\n")                 # a walk's ledger in a folder it listed
    (r / "docs/work-status.jsonl").write_text("{}\n{}\n")
    assert run("reads-sum", "quests").stdout == was
    (r / "newworld/places/p/quests.jsonl").write_text("{}\n{}\n")
    assert run("reads-sum", "quests").stdout != was
