"""tools/ArgoniaPlugin/bin.sh: the C# tool is built once per content of its sources and no tree runs another tree's
build (2026-12-15: every tool call ran `dotnet build` first, and every tree built over the one shared folder)."""
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / "tools/ArgoniaPlugin/bin.sh"

FAKE = """#!/bin/bash
# a stand-in for dotnet: `build ... -o <dir> ...` writes a dll naming the source it compiled, and counts
echo build >> "$COUNT"
while [ $# -gt 0 ]; do [ "$1" = -o ] && out=$2; shift; done
mkdir -p "$out"; cat tools/ArgoniaPlugin/A.cs > "$out/ArgoniaPlugin.dll"
"""


def tree(tmp_path, name, source):
    t = tmp_path / name
    (t / "tools/ArgoniaPlugin").mkdir(parents=True)
    (t / "tools/ArgoniaPlugin/bin.sh").write_text(BIN.read_text())
    (t / "tools/ArgoniaPlugin/A.cs").write_text(source)
    (t / "tools/ArgoniaPlugin" / "plugin.sh").write_text("# never part of the build\n")
    e = {"PATH": f"{tmp_path / 'fake'}:/usr/bin:/bin", "HOME": str(tmp_path), "COUNT": str(tmp_path / "count"),
         "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@b", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@b"}
    subprocess.run("git init -q && git add -A && git commit -qm one", shell=True, cwd=t, env=e, check=True)
    return t, e


def run(t, e):
    r = subprocess.run(["bash", "tools/ArgoniaPlugin/bin.sh"], cwd=t, env=e, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return Path(r.stdout.strip())


def test_a_build_is_made_once_per_content_of_the_sources_and_shared_by_trees_that_hold_them(tmp_path):
    (tmp_path / "fake").mkdir()
    (tmp_path / "fake/dotnet").write_text(FAKE)
    os.chmod(tmp_path / "fake/dotnet", 0o755)
    a, e = tree(tmp_path, "a", "one")
    b, _ = tree(tmp_path, "b", "one")
    c, _ = tree(tmp_path, "c", "other")
    builds = lambda: len((tmp_path / "count").read_text().split())   # noqa: E731
    d = run(a, e)
    assert builds() == 1 and (d / "ArgoniaPlugin.dll").read_text() == "one"
    assert run(a, e) == d and run(b, e) == d and builds() == 1            # no call builds again; the same sources share
    dc = run(c, e)
    assert dc != d and (dc / "ArgoniaPlugin.dll").read_text() == "other" and builds() == 2
    assert (d / "ArgoniaPlugin.dll").read_text() == "one"                 # another tree's build never lands on this one
    (a / "tools/ArgoniaPlugin" / "plugin.sh").write_text("# changed\n")       # not a source of the build
    assert run(a, e) == d and builds() == 2
    (a / "tools/ArgoniaPlugin/A.cs").write_text("edited")                 # an uncommitted edit is a new content
    de = run(a, e)
    assert de not in (d, dc) and (de / "ArgoniaPlugin.dll").read_text() == "edited" and builds() == 3


def test_no_caller_builds_before_a_call_or_reads_the_shared_folder():
    for f in ("tools/ArgoniaPlugin/" + "plugin.sh", "infra/gpu-box/places_deploy.sh", "tooling/map_check.sh",
              "tooling/fast_places.sh", "tooling/check_my_quests.sh"):
        s = (ROOT / f).read_text()
        assert "dotnet build" not in s and "out/tools/ArgoniaPlugin/ArgoniaPlugin.dll" not in s, f
