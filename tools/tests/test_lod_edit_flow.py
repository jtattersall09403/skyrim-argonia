"""infra/gpu-box/lod.sh's edit of the made far landscape, run whole against a stand-in for the play machine: only the
edit's files are written, a stopped edit is carried on where it stopped, a made landscape is never made again."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tools.newworld.world import farland as F
from tools.tests import test_farland as T

REPO = Path(__file__).resolve().parents[2]
made = T.made

# the machine: C:\argonia is $M; each step of lod.ps1 appends itself to $M/steps and writes what the real one leaves
RUN = r'''#!/usr/bin/env python3
import hashlib, os, re, shutil, sys, tarfile
from pathlib import Path
M = Path(os.environ["M"]); W = "ArgoniaBlackMarsh"
at = lambda p: M / p.replace("\\", "/").split("argonia/", 1)[1]
cmd, a = sys.argv[1], sys.argv[2:]
mod, edit = M / "ours/derived-NewWorld/argonia-newworld-lod", M / "lod/edit"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
find = lambda root, rel: next((p for p in root.rglob("*") if p.is_file() and str(p.relative_to(root)).replace("/", "\\").lower() == rel.lower()), None)
def step(s):
    with open(M / "steps", "a") as f: f.write(s + "\n")
    if os.environ.get("STOP") == s: print("stopped"); sys.exit(0)
    name = s.split()[0]
    files = [x for x in (edit / "in/files.txt").read_text().splitlines() if x] if (edit / "in/files.txt").exists() else []
    if name == "terrain":
        for f in files:
            if not f.endswith(".bto"):
                p = edit / "terrain" / f.replace("\\", "/"); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b"new " + f.encode())
    if name == "objects":
        (edit / "objects").mkdir(exist_ok=True)
        if not files: (edit / "objects" / f"{W}.4.0.0.bto").write_bytes(b"whole")
        for f in files:
            if f.endswith(".bto"): (edit / "objects" / f.rsplit("\\", 1)[1]).write_bytes(b"new " + f.encode())
    if name == "lay":
        for f in files:
            src = edit / "objects" / f.rsplit("\\", 1)[1] if f.endswith(".bto") else edit / "terrain" / f.replace("\\", "/")
            p = mod / f.replace("\\", "/"); p.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, p)
        (edit / "laid.txt").write_text("\n".join(f.replace("\\", "/") for f in files) + "\n")
        if os.environ.get("SPOIL"): (mod / os.environ["SPOIL"]).write_bytes(b"spoilt")
    if name == "dyndolod": shutil.copytree(M / "lod/out/export", edit / "export")
    if name == "made":
        (M / "lod/logs").mkdir(parents=True, exist_ok=True)
        (M / "lod/logs/made-hashes.txt").write_text("".join(f"{sha(p)}  {str(p.relative_to(mod)).replace('/', chr(92))}\n" for p in sorted(mod.rglob("*")) if p.is_file()))
    print(name + " OK")
if cmd in ("ps", "desktop"):
    c = a[0]
    if m := re.search(r"lod\.ps1 -Step (\w+)", c): step(m[1] + (" -Edit" if "-Edit" in c else ""))
    elif m := re.search(r"Get-FileHash '([^']+)'", c): p = at(m[1]); print(sha(p) if p.exists() else "")
    elif "Remove-Item" in c and "\\lod\\edit" in c:
        shutil.rmtree(edit, ignore_errors=True)
        if "New-Item" in c: edit.mkdir(parents=True)
    elif "Remove-Item" in c and "\\lod\\made " in c: shutil.rmtree(M / "lod/made", ignore_errors=True); (M / "lod/made").mkdir(parents=True)
    elif m := re.search(r"Set-Content (\S+made\.txt) '([^']*)'", c): at(m[1]).write_text(m[2])
    elif m := re.search(r"tar -cf (\S+) \*;", c):
        with tarfile.open(at(m[1]), "w") as t: t.add(mod, ".")
        print(at(m[1]).stat().st_size)
    elif m := re.search(r"tar -cf (\S+) -T (\S+);", c):
        with tarfile.open(at(m[1]), "w") as t:
            for f in at(m[2]).read_text().split("\n"):
                if f: t.add(mod / f, f)
        print(at(m[1]).stat().st_size)
    elif "far.tar" in c and "Exists('G:" in c: print("C:\\argonia\\lod\\far.tar")
elif cmd == "stream": sys.stdout.buffer.write(at(a[0]).read_bytes())
elif cmd == "put":
    d = at(a[-1]); d.mkdir(parents=True, exist_ok=True) if a[-1].endswith("/") else d.parent.mkdir(parents=True, exist_ok=True)
    for s in a[:-1]:
        s = Path(s); dst = d / s.name if d.is_dir() else d
        shutil.copytree(s, dst, dirs_exist_ok=True) if s.is_dir() else shutil.copyfile(s, dst)
elif cmd == "get":
    s, d = at(a[0]), Path(a[1])
    if not s.exists(): sys.exit(1)
    dst = d / s.name if d.is_dir() else d
    shutil.copytree(s, dst, dirs_exist_ok=True) if s.is_dir() else shutil.copyfile(s, dst)
'''
AWS = r'''#!/usr/bin/env bash
echo "$*" >> "$M/aws"
case "$1 $2" in "s3 ls") exit 1 ;;
  "s3 cp") if [ "${@: -2:1}" = - ]; then cat > "$M/stored-$(basename "${@: -1}")"; [ -z "${CUT:-}" ] || truncate -s 100 "$M/stored-$(basename "${@: -1}")"
           else cp "${@: -2:1}" "$M/stored-$(basename "${@: -1}")"; fi ;;
  "s3api head-object") while [ "$1" != --key ]; do shift; done; stat -c %s "$M/stored-$(basename "$2")" ;; esac
'''


@pytest.fixture
def machine(made):
    root, m = made.tmp / "repo", made.tmp / "machine"
    box = root / "infra/gpu-box"
    box.mkdir(parents=True)
    for f in ("lod.sh", "lod-settings.json", "lod-tools.json", "readback.sh", "stream_guard.sh", "lod.ps1", "stack.ps1", "pscheck.ps1", "tidy.ps1"):
        shutil.copyfile(REPO / "infra/gpu-box" / f, box / f)
    s = (box / "lod.sh").read_text().replace("\ncmd=${1:-}; shift || true", "\ndo_preflight() { echo preflight >> \"$M/steps\"; \"$run\" put \"$esm\" C:/argonia/ours/newworld/ >/dev/null; }\ndo_mapcheck() { echo mapcheck >> \"$M/steps\"; }\n"
                                              "do_models() { echo models >> \"$M/steps\"; }\ndotnet() { :; }\ncmd=${1:-}; shift || true")
    (box / "lod.sh").write_text(s.replace('. "$here/stream_guard.sh"\n', "stream_guard() { :; }\n").replace("tools.newworld.maproads", "roads_stand_in"))
    (root / "roads_stand_in.py").write_text("")
    (box / "run.sh").write_text(RUN)
    (root / "tools").symlink_to(REPO / "tools")
    (root / "bin").mkdir()
    (root / "bin/aws").write_text(AWS)
    for f in (box / "run.sh", root / "bin/aws"):
        f.chmod(0o755)
    plug = root / "out/newworld/plugin"
    (plug / "map/LODSettings").mkdir(parents=True)
    (plug / f"map/LODSettings/{T.W}.lod").write_bytes(b"\0" * 16)
    (plug / "map/lodplan.json").write_text('{"bases": []}')
    (plug / "ArgoniaNewWorld.esm").write_bytes(T.world())
    mod = m / "ours/derived-NewWorld/argonia-newworld-lod"
    for f in made.files:
        p = mod / f.replace("\\", "/")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"made " + f.encode())
    (m / "lod").mkdir()
    shutil.copytree(made.tmp / "export", m / "lod/out/export")

    class Box:
        esm, home, laid = plug / "ArgoniaNewWorld.esm", F.Home(root / "out/newworld/lod/made"), mod

        def sh(self, *args, **env):
            (m / "steps").unlink(missing_ok=True)
            p = subprocess.run(["bash", str(box / "lod.sh"), *args], capture_output=True, text=True,
                               env={**os.environ, "M": str(m), "PATH": f"{root}/bin:{os.environ['PATH']}", **env})
            self.steps = (m / "steps").read_text().split("\n")[:-1] if (m / "steps").exists() else []
            return p.returncode, p.stdout + p.stderr

        def files(self):
            return {str(p.relative_to(mod)).replace("/", "\\"): p.read_bytes() for p in mod.rglob("*") if p.is_file()}
        stored = property(lambda self: sorted(p.name for p in m.glob("stored-*")))
    Box.box = box / "lod.sh"
    b = Box()
    F.begin(b.home, [b.esm])
    rc, out = b.sh("made")
    assert rc == 0, out
    b.first = b.home.record()["id"]
    return b


def test_the_make_is_recorded_stored_and_never_run_again(machine):
    assert machine.stored == [f"stored-{machine.home.record()['id']}.tar"]
    for cmd, env in (("run", {}), ("stage", {"NW_LOD": "1"})):
        rc, out = machine.sh(cmd, **env)
        assert rc and "changed by an edit" in out and not machine.steps
    machine.esm.write_bytes(T.world(junk=b"a newer world file"))
    rc, out = machine.sh("moved")
    assert rc == 0 and "as it was made" in out and not machine.steps
    assert machine.sh("check-made")[0] == 0 and machine.steps == ["made"]


def test_an_edit_writes_its_own_files_and_no_other(machine):
    was = machine.files()
    machine.esm.write_bytes(T.world(scale={0x901: 2.0}))
    rc, out = machine.sh("moved")
    assert rc == 3 and "things: 1 cell(s)" in out
    rc, out = machine.sh("edit", "--moved", "--why", "the rock is larger")
    assert rc == 0 and "EDIT OK" in out, out
    assert machine.steps == ["preflight", "objects -Edit", "lay -Edit", "made", "mapcheck"]          # no TexGen, DynDOLOD or terrain run
    now, e = machine.files(), machine.home.record()["edits"][-1]
    assert {f for f in now if now[f] != was[f]} == set(e["files"]) and len(e["files"]) == 3 and e["why"] == "the rock is larger"
    assert f"stored-{e['id']}.tar" in machine.stored
    assert machine.sh("moved")[0] == 0 and machine.sh("check-made")[0] == 0
    rc, out = machine.sh("edit", "--moved", "--why", "again")
    assert rc and "nothing to edit" in out


def test_moved_ground_runs_the_terrain_tool_too(machine):
    machine.esm.write_bytes(T.world(ground={(-30, 7): b"\x01" * 1096}))
    rc, out = machine.sh("edit", "--moved", "--why", "a dip filled")
    assert rc == 0, out
    assert machine.steps == ["preflight", "terrain -Edit", "objects -Edit", "lay -Edit", "made", "mapcheck"]


def test_a_stopped_edit_is_carried_on_from_where_it_stopped(machine):
    machine.esm.write_bytes(T.world(ground={(-30, 7): b"\x01" * 1096}))
    rc, out = machine.sh("edit", "--moved", "--why", "a dip filled", STOP="objects -Edit")
    assert rc and "objects failed" in out
    rc, out = machine.sh("edit", "--moved", "--why", "another")
    assert rc and "a dip filled" in out and not machine.steps
    rc, out = machine.sh("edit", "resume")
    assert rc == 0, out
    assert machine.steps == ["objects -Edit", "lay -Edit", "made", "mapcheck"]


def test_an_edit_given_up_before_it_lays_leaves_every_file(machine):
    was = machine.files()
    machine.esm.write_bytes(T.world(scale={0x901: 2.0}))
    machine.sh("edit", "--moved", "--why", "x", STOP="objects -Edit")
    assert machine.sh("edit", "drop")[0] == 0 and machine.files() == was
    machine.sh("edit", "--moved", "--why", "x", STOP="lay -Edit")
    rc, out = machine.sh("edit", "drop")
    assert rc and "being laid" in out


def test_a_file_changed_outside_the_edit_stops_it_before_it_is_recorded(machine):
    other = next(f for f in machine.files() if f.endswith(".btr"))
    machine.esm.write_bytes(T.world(scale={0x901: 2.0}))
    rc, out = machine.sh("edit", "--moved", "--why", "x", SPOIL=other.replace("\\", "/"))
    assert rc and f"FAULT altered: {other}" in out
    assert not machine.home.record()["edits"]
    rc, out = machine.sh("check-made")
    assert rc and other in out


def test_an_edit_is_refused_when_the_game_files_changed_under_it(machine):
    machine.esm.write_bytes(T.world(scale={0x901: 2.0}))
    machine.sh("edit", "--moved", "--why", "x", STOP="objects -Edit")
    machine.esm.write_bytes(T.world(scale={0x901: 3.0}))
    rc, out = machine.sh("edit", "resume")
    assert rc and "refused" in out and not machine.steps


def test_the_record_is_kept_whole(machine):
    d = json.loads(machine.home.made.read_text())
    assert set(d) == {"id", "made", "over", "corners", "files", "edits"} and d["id"].startswith("far-")


def test_the_trial_edits_the_small_world_twice_and_holds_it_against_the_whole_make(machine):
    """The trial's own order of work; the tools' runs and the comparison of real tiles are stood in for."""
    box = machine.box
    s = box.read_text().replace("WORLD=ArgoniaSmallWorld; ESM=$WORLD.esm", f"WORLD={T.W}; ESM=ArgoniaNewWorld.esm").replace("lod-small", "lod")
    s = s.replace("root=out/newworld-small; src=$root/plugin; plug=$root/play/plugin", "root=out/newworld; src=$root/plugin; plug=$src")
    s = s.replace("; MESM=\"$MWORK\\\\$ESM\"", "; MESM='C:\\argonia\\ours\\newworld\\ArgoniaNewWorld.esm'").replace('MOD="$MWORK\\\\mod"', ":")
    s = s.replace("\ncmd=${1:-}; shift || true", "\ndo_selftest() { echo selftest >> \"$M/steps\"; }\ndo_run() { echo run >> \"$M/steps\"; }\n"
                  "eval \"$(declare -f do_edit | sed '1s/do_edit/do_edit_real/')\"\ndo_edit() { if [ \"$1\" = --crowns ]; then echo crowns >> \"$M/steps\"; else do_edit_real \"$@\"; fi; }\n"
                  "laid_copy() { mkdir -p \"$1\"; }\neval \"$(declare -f farland | sed '1s/farland/farland_real/')\"\n"
                  "farland() { if [ \"$1\" = compare ]; then echo \"compare $(basename \"$2\") $(basename \"$3\")\" >> \"$M/steps\"; else farland_real \"$@\"; fi; }\n"
                  "cmd=${1:-}; shift || true")
    box.write_text(s)
    rc, out = machine.sh("trial")
    assert rc == 0 and "trial OK" in out, out
    assert machine.steps == ["selftest", "collect", "made", "crowns", "preflight", "terrain -Edit", "objects -Edit", "lay -Edit", "made",
                             "preflight", "prepare -Edit", "texgen -Edit", "dyndolod -Edit", "objects -Edit", "lay -Edit", "made",
                             "run", "objects -Edit", "compare edited whole", "unlay"]
    assert machine.stored == [f"stored-{machine.first}.tar"]           # nothing of the small world is stored


def test_a_far_folder_stored_short_is_not_recorded(machine):
    import re
    machine.home.made.unlink()
    F.begin(machine.home, [machine.esm])
    rc, out = machine.sh("made", CUT="1")
    assert rc != 0 and re.search(r"the store holds 100 bytes", out) and not machine.home.made.exists()


def test_catching_up_puts_what_was_built_since_on_the_map_and_does_nothing_when_level(machine):
    plan = '"$PY" -m tools.newworld.world.lodplan build'
    machine.box.write_text(machine.box.read_text().replace(plan, "echo plan >> \"$M/steps\"; :"))
    rc, out = machine.sh("catch-up")
    assert rc == 0 and "nothing to edit" in out and machine.steps == ["plan", "models", "plan"], out
    machine.esm.write_bytes(T.world(scale={0x901: 2.0}))
    rc, out = machine.sh("catch-up", "main at abc")
    assert rc == 0 and "CAUGHT UP" in out and machine.steps[3:] == ["preflight", "objects -Edit", "lay -Edit", "made", "mapcheck"], out
    assert machine.home.record()["edits"][-1]["why"] == "main at abc"
