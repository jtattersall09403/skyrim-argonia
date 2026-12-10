"""The walking-mesh tool is built once under a lock, not again when newer than its sources, and a failed build says
its error lines (2026-12-10: two plans built it at once; one failed and the shared test went red with the error
hidden)."""
import os
import subprocess
import types

import pytest

from tools.navmesh import __main__ as N


def test_built_once_and_a_failure_says_its_errors(tmp_path, monkeypatch):
    proj, binp = tmp_path / "ArgoniaNav", tmp_path / "out" / "ArgoniaNav" / "ArgoniaNav"
    proj.mkdir()
    (proj / "A.cs").write_text("class A {}")
    monkeypatch.setattr(N, "NAV_PROJ", proj)
    monkeypatch.setattr(N, "NAV_BIN", binp)
    calls = []

    def fail(cmd, **k):
        calls.append(cmd)
        return types.SimpleNamespace(returncode=1, stdout="obj/x.cs(3,1): error CS0101: twice\n", stderr="")
    monkeypatch.setattr(subprocess, "run", fail)
    with pytest.raises(SystemExit, match="error CS0101"):
        N.build_tool()
    binp.parent.mkdir(parents=True, exist_ok=True)
    binp.write_text("built")
    os.utime(proj / "A.cs", (1000, 1000))
    calls.clear()
    N.build_tool()                       # newer than its sources: not built again
    assert calls == [] and (binp.parent / ".build.lock").exists()
